"""只读相邻分镜上下文与实际视频图像证据，不推断未观测的接缝状态。"""

from __future__ import annotations

import base64
import logging
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

from lib.backends.text_backends.base import ImageInput
from lib.infra.media_probe import probe_video_frame_times
from lib.infra.path_safety import try_safe_join
from lib.script.grid.keyframe_parser import shot_scene_text
from lib.video_review.contact_sheet import build_contact_sheets

logger = logging.getLogger(__name__)


def neighboring_scene_context(
    items: Sequence[Any], target_ids: Sequence[str], *, id_field: str = "scene_id"
) -> dict[str, str]:
    """按正式顺序提供前后原文、资产和计划提示词；计划不冒充实际视频状态。"""
    context: dict[str, str] = {}
    wanted = set(target_ids)
    for index, item in enumerate(items):
        if not isinstance(item, Mapping) or str(item.get(id_field, "")) not in wanted:
            continue
        lines = [
            "接缝核对：先区分同场动作、对话反打与换场；逐项核对人物位置/距离/朝向、动作阶段、"
            "手与道具、视线、情绪、对白余音和可剪接点。未知标未核验，不新增生成拦截。"
        ]
        for label, neighbor_index in (("前镜", index - 1), ("后镜", index + 1)):
            if neighbor_index < 0 or neighbor_index >= len(items):
                lines.append(f"{label}：无。")
                continue
            neighbor = items[neighbor_index]
            if not isinstance(neighbor, Mapping):
                lines.append(f"{label}：内容不可读，未核验。")
                continue
            boundary_item = item if label == "前镜" else neighbor
            lines.append(f"{label} ID：{neighbor.get(id_field, '')}")
            lines.append(f"{label}边界显式换段：{boundary_item.get('segment_break') is True}")
            lines.extend(
                f"{label} {field}：{neighbor.get(field, '')}"
                for field in ("scenes", "characters_in_scene", "props", "source_text", "utterances")
            )
            planned = shot_scene_text(neighbor)
            lines.append(f"{label}已保存计划提示词（非实测）：{planned or '尚未编写'}")
            assets = neighbor.get("generated_assets")
            video = assets.get("video_clip") if isinstance(assets, Mapping) else None
            lines.append(f"{label}视频定位（路径不代表已看图）：{video or '无'}")
        lines.append(
            "只写本次目标视觉字段，前后原文只作边界约束，不复制事件、不改相邻产物。"
            "同场继承状态；换场保留事件因果而不强制姿态相同。"
        )
        context[str(item[id_field])] = "\n".join(lines)
    return context


async def previous_video_evidence(
    project_path: Path,
    items: Sequence[Any],
    target_ids: Sequence[str],
    *,
    vision_available: bool,
    id_field: str = "scene_id",
) -> tuple[str, list[ImageInput]]:
    """附前镜当前选中视频的抽帧联系表；无视觉能力时只报告未核验，不切换模型。"""
    images: list[ImageInput] = []
    lines: list[str] = []
    wanted = set(target_ids)
    evidence_by_path: dict[Path, int] = {}
    for index, item in enumerate(items):
        if not isinstance(item, Mapping) or str(item.get(id_field, "")) not in wanted or index == 0:
            continue
        target_id = str(item[id_field])
        if item.get("segment_break") is True:
            lines.append(f"{target_id}：显式换段，不强制继承前镜身体姿态。")
            continue
        previous = items[index - 1]
        if not isinstance(previous, Mapping):
            continue
        assets = previous.get("generated_assets")
        relative = assets.get("video_clip") if isinstance(assets, Mapping) else None
        if not isinstance(relative, str) or not relative:
            lines.append(f"{target_id}：前镜无实际视频，当前仅有计划，实际接出状态未核验。")
            continue
        path = try_safe_join(project_path, relative)
        if path is None or not path.is_file():
            lines.append(f"{target_id}：前镜视频不可读，实际接出状态未核验。")
            continue
        if not vision_available:
            lines.append(f"{target_id}：已存在前镜视频，但当前文本模型不支持视觉输入，实际状态未核验。")
            continue
        if path not in evidence_by_path:
            try:
                before = path.stat()
                times = await probe_video_frame_times(path)
                if not times:
                    lines.append(f"{target_id}：前镜没有可读视频帧，实际状态未核验。")
                    continue
                sheets = await build_contact_sheets(
                    path,
                    unit_id=str(previous.get(id_field, "")),
                    version=0,
                    frames=6,
                    frame_times=times,
                    sample_range=(max(0.0, times[-1] - 1.2), times[-1] + 0.001),
                )
                after = path.stat()
                if (before.st_size, before.st_mtime_ns) != (after.st_size, after.st_mtime_ns):
                    lines.append(f"{target_id}：前镜视频在抽帧期间变化，丢弃本次图像证据，实际状态未核验。")
                    continue
            except Exception:
                logger.warning("前镜视频抽帧不可用：%s", path, exc_info=True)
                lines.append(f"{target_id}：前镜抽帧不可用，实际状态未核验，继续按计划编写。")
                continue
            if not sheets:
                lines.append(f"{target_id}：前镜无抽帧证据，实际状态未核验。")
                continue
            sheet = sheets[-1]
            encoded = base64.b64encode(sheet.jpeg).decode("ascii")
            images.append(ImageInput(url=f"data:image/jpeg;base64,{encoded}"))
            evidence_by_path[path] = len(images)
        lines.append(
            f"附图 {evidence_by_path[path]}：供 {target_id} 参考的前镜 {previous.get(id_field, '')} "
            f"当前选中视频 {relative} 最后约 1.2 秒的按时序抽样，包含末帧。图上 version=0 是抽样标记，"
            "不是历史版本号。重点读最后几个样本，不能用稀疏抽帧证明完整动作或声音。"
        )
    if lines:
        lines.insert(0, "# 相邻实际视频证据（只读，附图编号独立于视频生成参考图编号）")
        lines.append(
            "先对照相邻原文判断是否换场，再用附图判断实际可见状态；计划与实际冲突时明确区分，"
            "不复制前镜偏离原文的错误，不改旧片，不增加准入条件。没有附图不得宣称已看视频。"
        )
    return "\n".join(lines), images
