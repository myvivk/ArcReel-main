"""One-pass automatic preparation of an edit timeline, before final-cut rendering."""

from __future__ import annotations

import asyncio
import hashlib
from pathlib import Path
from typing import Any

from lib.artifacts.version_manager import VersionManager
from lib.bgm.library import BgmTrack
from lib.bgm.service import BgmLibraryService
from lib.edit_timeline.errors import EditTimelineError
from lib.edit_timeline.model import RevisionAuthor
from lib.edit_timeline.operations import (
    DeleteBgm,
    InsertBgm,
    SetAudioFades,
    SetReason,
    SetTrim,
    TimelineOperation,
    TrimSpec,
)
from lib.edit_timeline.service import EditTimelineService
from lib.edit_timeline.sources import load_episode_script_units
from lib.edit_timeline.store import EditTimelineStore
from lib.final_cut.basis import version_snapshot
from lib.final_cut.edge_analysis import EdgeAnalysis, analyze_edges
from lib.final_cut.errors import FinalCutError
from lib.final_cut.progress import RenderProgress, RenderProgressReporter, report_progress
from lib.final_cut.seam_plan import SeamPlan, seam_operations
from lib.infra.media_probe import MediaProbeError
from lib.infra.subprocess_deadline import SubprocessDeadlineExceeded
from lib.project.project_manager import ProjectManager


async def prepare_auto_edit(
    projects: ProjectManager,
    project_name: str,
    timeline_id: str,
    *,
    revision: int,
    author: RevisionAuthor,
    bgm_id: str | None = None,
    seam_plan: SeamPlan | None = None,
    progress: RenderProgressReporter | None = None,
) -> tuple[int, dict[str, Any], dict[str, int]]:
    """Preserve narrative order, existing trims and dialogue; write one editing revision."""
    service = EditTimelineService(projects)
    document = await asyncio.to_thread(lambda: EditTimelineStore(projects, project_name).find(timeline_id))
    if document.latest.number != revision:
        raise EditTimelineError(
            "revision_conflict", "自动剪辑开始前时间线已被修改，请重新提交", latest_revision=document.latest.number
        )
    script = await asyncio.to_thread(load_episode_script_units, projects, project_name, document.episode)
    units = {unit.unit_id: unit for unit in script.units}
    project_dir = projects.get_project_path(project_name)
    versions = VersionManager(project_dir)
    paths: dict[str, tuple[Path, int]] = {}
    for clip in document.latest.content.clips:
        if clip.unit_id in paths:
            continue
        version = await asyncio.to_thread(versions.get_current_version, script.video_resource_type, clip.unit_id)
        snapshot = await asyncio.to_thread(
            version_snapshot, project_dir, versions, script.video_resource_type, clip.unit_id, version
        )
        if snapshot is None:
            raise FinalCutError(
                "final_cut_blocked", "自动剪辑缺少可用视频", issues=[{"code": "video_missing", "unit_id": clip.unit_id}]
            )
        paths[clip.unit_id] = (snapshot[0], version)
    if seam_plan is not None:
        if (
            seam_plan.timeline != timeline_id
            or seam_plan.revision != revision
            or seam_plan.video_versions != {unit: version for unit, (_, version) in paths.items()}
        ):
            raise EditTimelineError("revision_conflict", "接缝计划与执行素材版本不一致，请重新读取")
        readout = await service.read(project_name, timeline_id)
        operations = seam_operations(seam_plan, readout, document.latest.content, script)
        await report_progress(
            progress, RenderProgress(stage="seams", workflow="auto_edit", completed=0, total=len(seam_plan.decisions))
        )
        if operations:
            edited = await service.edit(
                project_name,
                timeline_id,
                base_revision=revision,
                summary="按剧情、反应和动作关系执行逐接缝剪辑计划",
                operations=operations,
                author=author,
            )
            revision = edited.revision
            document = await asyncio.to_thread(lambda: EditTimelineStore(projects, project_name).find(timeline_id))
        await report_progress(
            progress,
            RenderProgress(
                stage="seams", workflow="auto_edit", completed=len(seam_plan.decisions), total=len(seam_plan.decisions)
            ),
        )
    await report_progress(
        progress, RenderProgress(stage="analyze", workflow="auto_edit", completed=0, total=len(paths))
    )
    analyzed: dict[str, EdgeAnalysis] = {}
    notes: list[dict[str, str]] = []
    cached_count: list[int] = [0]
    done: list[int] = [0]
    limiter = asyncio.Semaphore(3)
    reporting = asyncio.Lock()
    active: set[str] = set()

    async def inspect(unit_id: str) -> None:
        path, version = paths[unit_id]
        async with limiter:
            async with reporting:
                active.add(unit_id)
                await report_progress(
                    progress,
                    RenderProgress(
                        stage="analyze",
                        workflow="auto_edit",
                        completed=done[0],
                        total=len(paths),
                        active_units=tuple(sorted(active)),
                    ),
                )
            try:
                unit = units.get(unit_id)
                measure_edges = (
                    unit is not None
                    and not unit.subtitle_text
                    and not unit.has_narrator
                    and any(
                        clip.unit_id == unit_id and clip.trim is None and not clip.hold_us
                        for clip in document.latest.content.clips
                    )
                )
                result, cached = await analyze_edges(
                    path,
                    project_dir
                    / ".cache"
                    / "auto_edit"
                    / script.video_resource_type
                    / f"{hashlib.sha256(unit_id.encode()).hexdigest()}_v{version}.json",
                    detect_edges=measure_edges,
                )
                analyzed[unit_id] = result
                cached_count[0] += int(cached)
            except (OSError, ValueError, MediaProbeError, SubprocessDeadlineExceeded) as exc:
                notes.append({"unit_id": unit_id, "code": "analysis_unavailable", "detail": str(exc)})
            async with reporting:
                active.discard(unit_id)
                done[0] += 1
                await report_progress(
                    progress,
                    RenderProgress(
                        stage="analyze",
                        workflow="auto_edit",
                        completed=done[0],
                        total=len(paths),
                        unit_id=unit_id,
                        active_units=tuple(sorted(active)),
                    ),
                )

    try:
        async with asyncio.TaskGroup() as group:
            for unit_id in paths:
                group.create_task(inspect(unit_id))
    except ExceptionGroup as exc:
        raise exc.exceptions[0] from exc
    await report_progress(progress, RenderProgress(stage="edit", workflow="auto_edit"))
    operations: list[TimelineOperation] = []
    trims: list[dict[str, object]] = []
    for clip in document.latest.content.clips:
        analysis = analyzed.get(clip.unit_id)
        unit = units.get(clip.unit_id)
        if analysis is not None and analysis.has_audio and not (clip.source_fade_in_us or clip.source_fade_out_us):
            operations.append(SetAudioFades(op="set_audio_fades", clip=clip.id, fade_in=0.012, fade_out=0.012))
        if analysis is None or unit is None or clip.trim is not None or clip.hold_us or unit.has_narrator:
            continue
        if unit.subtitle_text:
            if analysis.black:
                notes.append(
                    {
                        "unit_id": clip.unit_id,
                        "code": "speech_edges_preserved",
                        "detail": "含口播素材保留完整原区间；黑边可能承载轻声或画外对白，需有精确声音依据再决定切点",
                    }
                )
            continue
        start, end = analysis.safe_range()
        if start <= 0 and end >= analysis.duration:
            continue
        operations.extend(
            [
                SetTrim(op="set_trim", clip=clip.id, trim=TrimSpec(source_in=start, source_out=end)),
                SetReason(op="set_reason", clip=clip.id, reason="清理实测无声黑色边帧，保留对白、动作与原顺序"),
            ]
        )
        trims.append({"clip_id": clip.id, "unit_id": clip.unit_id, "source_in": start, "source_out": end})
    readout = await service.read(project_name, timeline_id)
    track: BgmTrack | None = None
    if bgm_id:
        tracks = await BgmLibraryService(projects).list(project_name)
        track = next((item for item in tracks if item.id == bgm_id), None)
        if track is None:
            raise FinalCutError(
                "final_cut_blocked",
                "所选配乐不在项目里，请选择现有配乐",
                issues=[{"code": "bgm_missing", "bgm_id": bgm_id}],
            )
        if track.duration < 1.0:
            notes.append({"code": "bgm_too_short", "detail": "所选配乐不足一秒，保留原配乐，不循环极短片段"})
            track = None
        else:
            operations.extend(DeleteBgm(op="delete_bgm", clip=item.id) for item in document.latest.content.bgm)
        # Trimming shortens the picture; build music placements after the edit has a fixed duration.
    for unit_id, (_, version) in paths.items():
        current = await asyncio.to_thread(versions.get_current_version, script.video_resource_type, unit_id)
        if current != version:
            raise EditTimelineError("revision_conflict", "分析期间视频版本发生变化，请重新提交", unit_id=unit_id)
    if operations:
        edited = await service.edit(
            project_name,
            timeline_id,
            base_revision=revision,
            summary="自动清理无声黑边并处理原声接缝，保留对白和分镜顺序",
            operations=operations,
            author=author,
        )
        revision = edited.revision
        duration = edited.duration
    else:
        duration = readout.duration
    if track is not None:
        assert bgm_id is not None
        music: list[TimelineOperation] = []
        start = 0.0
        while track.duration >= 1.0 and start < duration - 0.001:
            length = max(1.0, min(track.duration, duration - start))
            music.append(
                InsertBgm(
                    op="insert_bgm",
                    bgm_id=bgm_id,
                    start=round(start, 3),
                    source_out=round(length, 3),
                    volume=0.12,
                    fade_in=min(0.5, length / 2),
                    fade_out=min(0.5, length / 2),
                )
            )
            start += length
        if music:
            edited = await service.edit(
                project_name,
                timeline_id,
                base_revision=revision,
                summary="自动铺设现有配乐并保留对白原声",
                operations=music,
                author=author,
            )
            revision = edited.revision
    return (
        revision,
        {
            "trimmed_clips": trims,
            "seam_decisions": [item.model_dump(mode="json") for item in seam_plan.decisions] if seam_plan else [],
            "seam_planning": "agent" if seam_plan else "legacy_edge_only",
            "unresolved_seams": [
                {"left": d.left, "right": d.right, "reason": d.reason}
                for d in seam_plan.decisions
                if d.visual_status in ("jump_cut", "unresolved")
            ]
            if seam_plan
            else [],
            "unassessed_seams": [
                {"left": d.left, "right": d.right} for d in seam_plan.decisions if d.visual_status == "unassessed"
            ]
            if seam_plan
            else [],
            "analyzed_units": len(analyzed),
            "speech_preserved_units": [
                unit.unit_id
                for unit in script.units
                if unit.unit_id in paths and (unit.subtitle_text or unit.has_narrator)
            ],
            "cached_units": cached_count[0],
            "default_audio_edge_fade_ms": 12,
            "audio_faded_clips": [operation.clip for operation in operations if isinstance(operation, SetAudioFades)],
            "notes": notes,
            "bgm_id": bgm_id if track is not None else None,
        },
        {unit: version for unit, (_, version) in paths.items()},
    )
