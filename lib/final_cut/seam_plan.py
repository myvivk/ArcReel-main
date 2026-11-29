"""Version-bound editorial decisions for adjacent timeline clips, before rendering."""

from __future__ import annotations

from itertools import pairwise
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, FiniteFloat

from lib.edit_timeline.errors import EditTimelineError
from lib.edit_timeline.model import EditTimelineContent
from lib.edit_timeline.operations import (
    ReframeSpec,
    SetAudioBridge,
    SetReason,
    SetReframe,
    SetTransition,
    SetTrim,
    TimelineOperation,
    TransitionSpec,
    TrimSpec,
)
from lib.edit_timeline.readout import EditTimelineReadout
from lib.edit_timeline.sources import EpisodeScriptUnits


class _PlanValue(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class SpeechRange(_PlanValue):
    start: FiniteFloat = Field(ge=0, description="已确认发声的源视频起点，秒")
    end: FiniteFloat = Field(gt=0, description="已确认发声的源视频终点，秒")


class SpeechTiming(_PlanValue):
    clip: str = Field(min_length=1)
    provenance: str = Field(
        min_length=1, max_length=300, description="实际声音对齐或用户提供的精确时序来源；不能用静音或剧本估时冒充"
    )
    ranges: list[SpeechRange] = Field(
        min_length=1, description="该片段全部对白和画外音的已确认范围，不只填写准备保留的句子"
    )


class SeamDecision(_PlanValue):
    left: str = Field(min_length=1, description="前片段 ID")
    right: str = Field(min_length=1, description="紧接的后片段 ID")
    intent: Literal["keep", "dialogue", "reaction", "action", "eyeline", "scene_change"]
    visual_status: Literal["unassessed", "match", "shot_change", "jump_cut", "unresolved"] = Field(
        default="unassessed",
        description="基于实际画面的结果：未判断、匹配、合理换镜、仍有跳切、未解决；对白连贯不能单独证明视觉匹配",
    )
    reason: str = Field(
        min_length=1, max_length=180, description="基于实际边界画面及剧情的剪辑理由；保留时也说明依据和限制"
    )
    left_out: FiniteFloat | None = Field(default=None, ge=0, description="前片段新的源视频出点，秒；省略保留")
    right_in: FiniteFloat | None = Field(default=None, ge=0, description="后片段新的源视频入点，秒；省略保留")
    picture: Literal["preserve", "cut", "transition"] = Field(
        default="preserve", description="保留原转场、直接切或使用指定转场；自然切镜不要求画面相似"
    )
    transition: TransitionSpec | None = None
    left_reframe: ReframeSpec | None = Field(
        default=None, description="前片段局部重新取景，保留声音与时长；须看全作用区间，避免裁掉人物或关键道具"
    )
    right_reframe: ReframeSpec | None = Field(
        default=None, description="后片段局部重新取景，形成有依据的景别变化；不能代替对白和动作检查"
    )
    left_audio_tail: FiniteFloat | None = Field(
        default=None, ge=0, le=2, description="前镜原声延续，秒；须有真实源余量且对白不重叠"
    )
    right_audio_lead: FiniteFloat | None = Field(
        default=None, ge=0, le=2, description="后镜原声提前，秒；须有真实源余量且对白不重叠"
    )


class SeamPlan(_PlanValue):
    timeline: str = Field(min_length=1, description="查看接缝时的源时间线 ID")
    revision: int = Field(ge=1)
    video_versions: dict[str, int] = Field(
        description="inspect_timeline_seams 返回的全部视频单元版本；不能省略或混用版本"
    )
    decisions: list[SeamDecision] = Field(description="按播放顺序覆盖所有相邻片段，每个接缝一次，允许有依据地保留")
    speech_timing: list[SpeechTiming] = Field(
        default_factory=list, description="可选的精确声音依据；缺省时不能裁掉含对白片段的原声音频"
    )


def _invalid(detail: str) -> EditTimelineError:
    return EditTimelineError("operation_invalid", detail)


def seam_operations(
    plan: SeamPlan,
    readout: EditTimelineReadout,
    content: EditTimelineContent,
    script: EpisodeScriptUnits,
) -> list[TimelineOperation]:
    """Validate references and preserved audio, then compile one ordinary editing batch."""
    expected = list(pairwise(clip.id for clip in readout.clips))
    if [(item.left, item.right) for item in plan.decisions] != expected:
        raise _invalid("接缝计划必须按顺序覆盖当前时间线的全部相邻片段，不能重复或遗漏")
    views = {clip.id: clip for clip in readout.clips}
    originals = {clip.id: clip for clip in content.clips}
    units = {unit.unit_id: unit for unit in script.units}
    timings = {item.clip: item for item in plan.speech_timing}
    if len(timings) != len(plan.speech_timing) or not timings.keys() <= views.keys():
        raise _invalid("声音时序的片段引用重复或不存在")
    operations: list[TimelineOperation] = []
    edits: dict[str, dict[str, float]] = {}
    reasons: dict[str, list[str]] = {}
    reframes: dict[str, ReframeSpec] = {}
    for decision in plan.decisions:
        if (decision.picture == "transition") != (decision.transition is not None):
            raise _invalid("指定转场时必须同时提供 transition，其余画面策略不接受 transition")
        if decision.intent == "keep" and (
            decision.left_out is not None
            or decision.right_in is not None
            or decision.left_audio_tail is not None
            or decision.right_audio_lead is not None
            or decision.picture != "preserve"
            or decision.left_reframe is not None
            or decision.right_reframe is not None
        ):
            raise _invalid("keep 决策只记录保留理由；调整切点或声音时选择对应叙事意图")
        for clip_id, spec in ((decision.left, decision.left_reframe), (decision.right, decision.right_reframe)):
            if spec is not None:
                if clip_id in reframes and reframes[clip_id] != spec:
                    raise _invalid(f"{clip_id} 的两处接缝提出冲突的重新取景，请合并为同一决定")
                reframes[clip_id] = spec
        if decision.left_out is not None:
            edits.setdefault(decision.left, {})["out"] = decision.left_out
        if decision.right_in is not None:
            edits.setdefault(decision.right, {})["in"] = decision.right_in
        if decision.left_audio_tail is not None:
            edits.setdefault(decision.left, {})["tail"] = decision.left_audio_tail
        if decision.right_audio_lead is not None:
            edits.setdefault(decision.right, {})["lead"] = decision.right_audio_lead
        if decision.picture != "preserve":
            operations.append(SetTransition(op="set_transition", clip=decision.left, transition=decision.transition))
        reasons.setdefault(decision.left, []).append(decision.reason)
    for clip_id, timing in timings.items():
        duration = views[clip_id].source_duration
        if duration is None or any(span.end <= span.start or span.end > duration + 0.001 for span in timing.ranges):
            raise _invalid(f"{clip_id} 的声音时序范围无效")
    positions: dict[str, float] = {}
    total = 0.0
    for view in readout.clips:
        positions[view.id] = total
        change = edits.get(view.id, {})
        old_in = view.trim.source_in if view.trim else 0.0
        old_out = view.trim.source_out if view.trim else view.source_duration
        if old_out is None:
            raise _invalid(f"{view.id} 缺少可用源视频")
        total += change.get("out", old_out) - change.get("in", old_in) + view.hold
    for clip_id, view in views.items():
        change = edits.get(clip_id, {})
        original = originals[clip_id]
        if view.source_duration is None or view.video_version is None:
            raise _invalid(f"{clip_id} 缺少可用源视频")
        old_in = view.trim.source_in if view.trim else 0.0
        old_out = view.trim.source_out if view.trim else view.source_duration
        source_in = round(change.get("in", old_in), 3)
        source_out = round(change.get("out", old_out), 3)
        if source_in < old_in - 0.001 or source_out > old_out + 0.001 or source_out - source_in < 0.1:
            raise _invalid(f"{clip_id} 的接缝裁切只能收紧现有区间且至少保留 0.1 秒")
        lead = change.get("lead", original.source_audio_lead_us / 1_000_000)
        tail = change.get("tail", original.source_audio_tail_us / 1_000_000)
        if ("lead" in change and lead > source_in + 0.001) or (
            "tail" in change and source_out + tail > view.source_duration + 0.001
        ):
            raise _invalid(f"{clip_id} 的声音桥接超出真实源余量")
        unit = units[view.unit_id]
        if unit.subtitle_text or unit.has_narrator:
            audible_in = max(0.0, source_in - min(lead, positions[clip_id]))
            audible_out = min(view.source_duration, source_out + tail, source_in + total - positions[clip_id])
            timing = timings.get(clip_id)
            if timing is None:
                protected_in = view.source_audio.source_in if view.source_audio else old_in
                protected_out = view.source_audio.source_out if view.source_audio else old_out
                if audible_in > protected_in + 0.001 or audible_out < protected_out - 0.001:
                    raise _invalid(
                        f"{clip_id} 含对白或画外音：需保留原声区间，或提供实际精确声音时序，不能按静音猜测删词"
                    )
            elif any(span.start < audible_in - 0.001 or span.end > audible_out + 0.001 for span in timing.ranges):
                raise _invalid(f"{clip_id} 的裁切会删除已确认的发声区间")
        if source_in != old_in or source_out != old_out:
            if original.hold_us:
                raise _invalid(f"{clip_id} 已有尾部定格，接缝计划保留该区间；需单独明确编辑定格")
            operations.append(
                SetTrim(op="set_trim", clip=clip_id, trim=TrimSpec(source_in=source_in, source_out=source_out))
            )
        if "lead" in change or "tail" in change:
            operations.append(SetAudioBridge(op="set_audio_bridge", clip=clip_id, lead=lead, tail=tail))
    for clip_id, spec in reframes.items():
        view = views[clip_id]
        old_in = view.trim.source_in if view.trim else 0.0
        old_out = view.trim.source_out if view.trim else view.source_duration
        change = edits.get(clip_id, {})
        end = change.get("out", old_out)
        if (
            end is None
            or spec.source_in < change.get("in", old_in) - 0.001
            or spec.source_out > end + 0.001
            or spec.source_out - spec.source_in < 0.1
        ):
            raise _invalid(f"{clip_id} 的重新取景范围必须位于计划执行后的有效画面区间内，且至少 0.1 秒")
    operations.extend(SetReframe(op="set_reframe", clip=clip_id, reframe=spec) for clip_id, spec in reframes.items())
    for clip_id, entries in reasons.items():
        operations.append(SetReason(op="set_reason", clip=clip_id, reason="；".join(entries)[:200]))
    return operations
