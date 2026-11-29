"""Read-only paired boundary evidence for the main editing Agent."""

from __future__ import annotations

import asyncio
import hashlib
from dataclasses import dataclass
from itertools import pairwise
from pathlib import Path
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, FiniteFloat

from lib.artifacts.version_manager import VersionManager
from lib.edit_timeline.errors import EditTimelineError
from lib.edit_timeline.readout import ClipView
from lib.edit_timeline.service import EditTimelineService
from lib.edit_timeline.sources import load_episode_script_units
from lib.final_cut.basis import version_snapshot
from lib.infra.ffmpeg import FfmpegUnavailableError
from lib.infra.media_probe import MediaProbeError, probe_video_frame_times
from lib.video_review.contact_sheet import ContactSheet, ContactSheetError, build_contact_sheets
from lib.video_review.signals import SignalDetectionError, VideoSignals, signals_for
from server.agent_toolset.declaration import ToolImage
from server.media_tools.context import tool_error, tool_problem
from server.tool_runtime import CallerContext, ProjectScope, Services, ToolOutcome, ToolRequest


class InspectTimelineSeamsRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    timeline: str = Field(min_length=1)
    revision: int = Field(ge=1, description="read_timeline 的当前修订；分页期间保持不变")
    offset: int = Field(default=0, ge=0, description="从第几个接缝开始，零起点")
    count: int = Field(default=3, ge=1, le=4, description="一次最多四个接缝，按 next_offset 分页")
    window: FiniteFloat = Field(default=2, ge=0.25, le=5, description="前镜末尾和后镜开头各查看几秒；不足时取实际范围")
    frames: int = Field(
        default=4, ge=2, le=6, description="每侧均匀抽帧预算，另保留范围首末帧；按需缩小 window 细看切点"
    )


@dataclass(frozen=True, slots=True)
class SeamInspection:
    data: dict[str, Any]
    sheets: tuple[ContactSheet, ...]


async def inspect_timeline_seams(
    request: ToolRequest[InspectTimelineSeamsRequest],
    scope: ProjectScope,
    _caller: CallerContext,
    services: Services,
) -> ToolOutcome[SeamInspection]:
    value = request.value
    try:
        service = EditTimelineService(services.projects)
        readout = await service.read(scope.project_name, value.timeline)
        if readout.revision != value.revision:
            return tool_problem("时间线已变化，请按最新修订读取接缝", code="revision_conflict")
        clips = readout.clips
        pairs = list(pairwise(clips))
        if value.offset > len(pairs):
            return tool_problem("接缝分页超出范围", code="operation_invalid")
        script = await asyncio.to_thread(
            load_episode_script_units, services.projects, scope.project_name, readout.timeline.episode
        )
        units = {unit.unit_id: unit for unit in script.units}
        root = services.projects.get_project_path(scope.project_name)
        versions = VersionManager(root)
        selected = pairs[value.offset : value.offset + value.count]
        unique = {clip.unit_id: clip for pair in selected for clip in pair}
        limiter = asyncio.Semaphore(3)

        async def inspect_unit(clip: ClipView) -> tuple[tuple[float, ...], VideoSignals, Path]:
            async with limiter:
                if clip.video_version is None:
                    raise MediaProbeError(f"{clip.unit_id} 没有可用视频")
                snapshot = await asyncio.to_thread(
                    version_snapshot, root, versions, script.video_resource_type, clip.unit_id, clip.video_version
                )
                if snapshot is None:
                    raise MediaProbeError(f"{clip.unit_id} 缺少版本快照")
                path = snapshot[0]
                times = await probe_video_frame_times(path)
                # Cache structural signals by immutable video version.
                cached_id = hashlib.sha256(clip.unit_id.encode()).hexdigest()
                signals, _ = await signals_for(
                    path,
                    times,
                    cache_file=root
                    / ".cache"
                    / "seam_signals"
                    / script.video_resource_type
                    / f"{cached_id}_v{clip.video_version}.json",
                )
                return times, signals, path

        metadata = dict(
            zip(unique, await asyncio.gather(*(inspect_unit(clip) for clip in unique.values())), strict=True)
        )

        async def side(clip: ClipView, position: str) -> tuple[dict[str, Any], tuple[ContactSheet, ...]]:
            times, signals, filename = metadata[clip.unit_id]
            source_in = clip.trim.source_in if clip.trim else 0.0
            source_out = clip.trim.source_out if clip.trim else clip.source_duration
            if source_out is None:
                raise MediaProbeError(f"{clip.unit_id} 时长不可用")
            start, end = (
                (max(source_in, source_out - value.window), source_out)
                if position == "left"
                else (source_in, min(source_out, source_in + value.window))
            )
            async with limiter:
                sheets = await build_contact_sheets(
                    Path(filename),
                    unit_id=f"{clip.id} {clip.unit_id} {position}",
                    version=clip.video_version or 1,
                    frames=value.frames,
                    frame_times=times,
                    signals=signals,
                    sample_range=(start, end),
                )
            unit = units.get(clip.unit_id)
            return {
                "clip": clip.id,
                "unit_id": clip.unit_id,
                "version": clip.video_version,
                "source_in": source_in,
                "source_out": source_out,
                "hold": clip.hold,
                "reframe": clip.reframe.model_dump() if clip.reframe else None,
                "images_show": "original_source_frames_before_reframe",
                "source_audio": clip.source_audio.model_dump() if clip.source_audio else None,
                "source_audio_fades": [clip.source_fade_in, clip.source_fade_out],
                "dialogue": unit.subtitle_text if unit else "",
                "has_narrator": unit.has_narrator if unit else False,
                "speech_timing": "unknown",
                "sample_range": [start, end],
                "source_frame_boundaries": sorted({round(t, 6) for t in times if start <= t <= end} | {end}),
                "internal_cuts": [t for t in signals.cuts if start <= t < end],
                "black": [[s.start, s.end] for s in signals.black if s.end > start and s.start < end],
                "freeze": [[s.start, s.end] for s in signals.freeze if s.end > start and s.start < end],
            }, sheets

        sides = await asyncio.gather(
            *(side(clip, position) for pair in selected for clip, position in zip(pair, ("left", "right"), strict=True))
        )
        image_number = 0
        sheets: list[ContactSheet] = []
        seams: list[dict[str, Any]] = []
        for index, pair in enumerate(selected):
            entries: list[dict[str, Any]] = []
            for data, images in sides[index * 2 : index * 2 + 2]:
                data["images"] = [
                    {"image": image_number + i + 1, "times": [frame.time_seconds for frame in sheet.frames]}
                    for i, sheet in enumerate(images)
                ]
                image_number += len(images)
                sheets.extend(images)
                entries.append(data)
            seams.append(
                {
                    "index": value.offset + index,
                    "timeline_time": pair[1].start,
                    "transition": pair[0].transition_to_next.model_dump() if pair[0].transition_to_next else None,
                    "left": entries[0],
                    "right": entries[1],
                }
            )
        current = await service.read(scope.project_name, value.timeline)
        video_versions = {clip.unit_id: clip.video_version for clip in clips}
        if (
            current.revision != readout.revision
            or {c.unit_id: c.video_version for c in current.clips} != video_versions
        ):
            return tool_problem("查看期间时间线或视频版本变化，请重新读取", code="revision_conflict")
        next_offset = value.offset + len(selected)
        return ToolOutcome(
            value=SeamInspection(
                data={
                    "timeline": value.timeline,
                    "revision": readout.revision,
                    "video_versions": video_versions,
                    "total_seams": len(pairs),
                    "completed_seams": next_offset,
                    "next_offset": next_offset if next_offset < len(pairs) else None,
                    "seams": seams,
                    "audio_notice": "图片不包含声音，剧本文本不是精确声音时序；缺少实际声音依据时保留含对白片段的原声。FREEZE 和 BLACK 仅为提示，不自动删除。",
                },
                sheets=tuple(sheets),
            )
        )
    except EditTimelineError as exc:
        return tool_problem(str(exc), code=exc.code, params=exc.params or None)
    except (MediaProbeError, ContactSheetError, SignalDetectionError, FfmpegUnavailableError) as exc:
        return tool_problem(f"无法读取接缝画面：{exc}", code="video_unreadable")
    except Exception as exc:
        return tool_error("inspect_timeline_seams", exc)


def seam_inspection_projection(value: SeamInspection) -> dict[str, Any]:
    return {"timeline_seams": value.data}


def seam_inspection_images(value: SeamInspection) -> list[ToolImage]:
    return [ToolImage(data=sheet.jpeg, mime_type="image/jpeg") for sheet in value.sheets]


def seam_inspection_summary(value: SeamInspection) -> str:
    return f"接缝画面已读取：{value.data['completed_seams']}/{value.data['total_seams']}；共 {len(value.sheets)} 张边界联系表"
