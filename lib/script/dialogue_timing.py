"""口播时间预算的非阻断提醒；不参与生成准入，不修改源稿。"""

from __future__ import annotations

import math
from collections.abc import Mapping

from lib.speech.speech_rate import estimate_spoken_seconds, project_speech_rate_override


def dialogue_timing_problem(project: Mapping[str, object], item: Mapping[str, object]) -> str | None:
    """按项目语速检查显式起点、片尾预算和同一说话人的时间重叠。"""

    utterances = item.get("utterances")
    duration = item.get("duration_seconds")
    if not isinstance(utterances, list) or not utterances:
        return None
    if isinstance(duration, bool) or not isinstance(duration, (int, float)) or not math.isfinite(duration):
        return "口播预算缺少有限的分镜时长，请返回机械分镜修复"
    language = project.get("source_language")
    language = language if isinstance(language, str) else None
    override = project_speech_rate_override(project)
    previous_ends: dict[str, float] = {}
    previous_at = -1.0
    for index, entry in enumerate(utterances, start=1):
        if not isinstance(entry, Mapping) or entry.get("kind") not in {"dialogue", "voiceover"}:
            continue
        text = entry.get("text")
        if not isinstance(text, str) or not text.strip():
            continue
        at = entry.get("at")
        if isinstance(at, bool) or not isinstance(at, (int, float)) or not math.isfinite(at) or at < 0:
            return f"第 {index} 句口播缺少有效的 at 起点，请返回机械分镜补齐，不能让视频模型自行猜测"
        if at < previous_at:
            return f"第 {index} 句口播时间倒序，请在源稿与机械分镜层修复，不能在视频组装时重排"
        previous_at = at
        speaker = entry.get("speaker")
        speaker = speaker.strip() if isinstance(speaker, str) and speaker.strip() else "旁白"
        variant = entry.get("speaker_variant")
        if isinstance(variant, str) and variant.strip():
            speaker = f"{speaker}（{variant.strip()}）"
        required = estimate_spoken_seconds(text, language, override)
        if at + required > duration + 0.05:
            return (
                f"第 {index} 句口播从 {at:g} 秒起，按项目语速估算需 {required:.2f} 秒，"
                f"超出 {duration:g} 秒分镜；请调整源稿、拆分单元或校准实际语速后重新编排"
            )
        if at < previous_ends.get(speaker, 0.0) - 0.05:
            return (
                f"第 {index} 句与「{speaker}」上一句的口播预算重叠；"
                "请回到机械分镜校准起止时间，不能靠切镜或静默移动台词修复"
            )
        previous_ends[speaker] = at + required
    return None
