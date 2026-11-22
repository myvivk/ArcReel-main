"""只读工具：把分镜的参考素材（K 帧/宫格）连同确定性指标交给 Agent 看。

确定性指标负责“图能不能用、相邻格是不是同一画面、接缝有没有明显断裂”；身份、服装、
背景、构图与提示词一致性由 Agent 对照图片判断。工具本身不写项目、不入队、不产生生成费用。
"""

from __future__ import annotations

import asyncio
import base64
import io
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from PIL import Image, ImageOps, UnidentifiedImageError
from pydantic import BaseModel, ConfigDict, Field

from lib.script.grid.shot_grid_manager import ShotGridManager
from lib.script.neighboring_scenes import previous_video_evidence
from lib.script.reference_review import review_reference_material
from lib.script.storyboard_sequence import get_storyboard_items
from server.agent_toolset.declaration import ToolImage
from server.media_tools.context import ScriptFilename, tool_error, tool_problem
from server.tool_runtime import (
    CallerContext,
    ProjectScope,
    Services,
    ToolOutcome,
    ToolRequest,
    migration_gate,
)

_OPERATION = "inspect_reference_materials"
_MAX_IMAGE_SIDE = 768
_JPEG_QUALITY = 85


class InspectReferenceMaterialsRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    script: ScriptFilename = Field(description="剧本纯文件名（不含目录），如 episode_2.json")
    item_id: str = Field(min_length=1, description="分镜条目 ID，如 E2S01")
    include_previous_seam: bool = Field(
        default=True,
        description="是否把上一镜末格作为跨镜接缝参考；首镜没有上一镜时自动忽略",
    )


@dataclass(frozen=True, slots=True)
class ReferenceCell:
    index: int
    prompt: str
    image_path: Path | None
    image: bytes | None


@dataclass(frozen=True, slots=True)
class InspectedReferenceMaterials:
    shot_id: str
    grid_id: str | None
    status: str
    review: dict[str, object]
    cells: tuple[ReferenceCell, ...]
    previous_last_prompt: str | None = None
    previous_grid_image: bytes | None = None
    video_evidence_text: str = ""
    video_evidence_images: tuple[bytes, ...] = ()


def _jpeg(path: Path) -> bytes | None:
    """把单格图片压成 Agent 可看的 JPEG；无法解码时返回 ``None``。"""

    try:
        with Image.open(path) as source:
            image = ImageOps.exif_transpose(source).convert("RGB")
        image.thumbnail((_MAX_IMAGE_SIDE, _MAX_IMAGE_SIDE))
        buffer = io.BytesIO()
        image.save(buffer, format="JPEG", quality=_JPEG_QUALITY)
        return buffer.getvalue()
    except (OSError, UnidentifiedImageError, ValueError):
        return None


def _previous_grid(manager: ShotGridManager, items: list[dict[str, Any]], index: int):
    if index <= 0:
        return None
    previous_assets = items[index - 1].get("generated_assets")
    previous_id = (previous_assets.get("shot_grid") or {}).get("grid_id") if isinstance(previous_assets, dict) else None
    return manager.get(str(previous_id)) if isinstance(previous_id, str) and previous_id else None


async def inspect_reference_materials(
    request: ToolRequest[InspectReferenceMaterialsRequest],
    scope: ProjectScope,
    _caller: CallerContext,
    services: Services,
) -> ToolOutcome[InspectedReferenceMaterials]:
    """读取一个分镜的参考素材，返回确定性评测与逐格图片。"""

    try:
        if problem := await migration_gate(scope, services):
            return ToolOutcome(problem=problem)
        projects = services.projects
        script = await asyncio.to_thread(projects.load_script, scope.project_name, request.value.script)
        project = await asyncio.to_thread(projects.load_project, scope.project_name)
        project_path = projects.get_project_path(scope.project_name)
        items, id_field, _, _, _ = get_storyboard_items(script)
        index = next(
            (position for position, item in enumerate(items) if str(item.get(id_field, "")) == request.value.item_id),
            None,
        )
        if index is None:
            return tool_problem(f"剧本中不存在分镜 {request.value.item_id}", code="item_not_found")
        item = items[index]
        assets = item.get("generated_assets") if isinstance(item.get("generated_assets"), dict) else {}
        grid_id = (assets.get("shot_grid") or {}).get("grid_id") if isinstance(assets, dict) else None
        manager = ShotGridManager(project_path)
        grid = manager.get(str(grid_id)) if isinstance(grid_id, str) and grid_id else None
        if grid is None:
            candidates = [
                candidate
                for candidate in manager.list_all()
                if candidate.shot_id == request.value.item_id
                and candidate.script_file == request.value.script
                and candidate.status in {"completed", "confirmed"}
            ]
            candidates.sort(key=lambda candidate: candidate.updated_at or "", reverse=True)
            grid = candidates[0] if candidates else None
        cells = list(grid.cells) if grid is not None else []
        cell_prompts = [cell.prompt for cell in cells]
        cell_paths = [project_path / cell.image_path if cell.image_path else None for cell in cells]
        previous_last_prompt = None
        previous_last_image = None
        if request.value.include_previous_seam:
            previous = _previous_grid(manager, items, index)
            if previous is not None and previous.cells:
                previous_last_prompt = previous.cells[-1].prompt
                if previous.cells[-1].image_path:
                    previous_last_image = project_path / previous.cells[-1].image_path
        characters = {str(name) for name in (project.get("characters") or {})}
        props = {str(name) for name in (project.get("props") or {})}
        scenes = {str(name) for name in (project.get("scenes") or {})}
        review = review_reference_material(
            cell_prompts=cell_prompts,
            cell_files_exist=[bool(path and path.is_file()) for path in cell_paths],
            rows=grid.rows if grid is not None else 0,
            cols=grid.cols if grid is not None else 0,
            status=grid.status if grid is not None else "missing",
            previous_last_cell=previous_last_prompt,
            registered_names=characters | props | scenes,
            character_names=characters,
            prop_names=props,
            cell_image_paths=cell_paths,
            previous_last_image_path=previous_last_image,
        )
        inspected_cells: list[ReferenceCell] = []
        for position in range(len(cells)):
            path = cell_paths[position]
            inspected_cells.append(
                ReferenceCell(
                    index=position + 1,
                    prompt=cell_prompts[position],
                    image_path=path,
                    image=_jpeg(path) if path is not None else None,
                )
            )
        inspected = tuple(inspected_cells)
        evidence_text = ""
        evidence_images: tuple[bytes, ...] = ()
        if request.value.include_previous_seam:
            evidence_text, video_images = await previous_video_evidence(
                project_path, items, [request.value.item_id], vision_available=True, id_field=id_field
            )
            evidence_images = tuple(
                base64.b64decode(image.url.partition(",")[2]) for image in video_images if image.url
            )
        return ToolOutcome(
            value=InspectedReferenceMaterials(
                shot_id=request.value.item_id,
                grid_id=grid.id if grid is not None else None,
                status=str(review.get("status", "reference_missing")),
                review=review,
                cells=inspected,
                previous_last_prompt=previous_last_prompt,
                previous_grid_image=_jpeg(previous_last_image) if previous_last_image is not None else None,
                video_evidence_text=evidence_text,
                video_evidence_images=evidence_images,
            )
        )
    except FileNotFoundError as exc:
        return tool_problem(str(exc), code="file_not_found")
    except Exception as exc:
        return tool_error(_OPERATION, exc)


def inspect_reference_materials_projection(value: InspectedReferenceMaterials) -> dict[str, Any]:
    image_number = 0
    cells: list[dict[str, Any]] = []
    for cell in value.cells:
        image_number += 1 if cell.image else 0
        cells.append(
            {
                "index": cell.index,
                "prompt": cell.prompt,
                "image": image_number if cell.image else None,
            }
        )
    seam_images: list[dict[str, object]] = []
    if value.previous_grid_image:
        image_number += 1
        seam_images.append({"kind": "previous_grid", "image": image_number, "evidence": "计划参考，非视频实测"})
    for evidence_index, _image in enumerate(value.video_evidence_images, 1):
        image_number += 1
        seam_images.append({"kind": "previous_video", "image": image_number, "evidence_index": evidence_index})
    return {
        "inspect_reference_materials": {
            "shot_id": value.shot_id,
            "grid_id": value.grid_id,
            "status": value.status,
            "previous_last_prompt": value.previous_last_prompt,
            "seam_evidence": seam_images,
            "video_evidence_text": value.video_evidence_text,
            "review": value.review,
            "cells": cells,
        }
    }


def inspect_reference_materials_images(value: InspectedReferenceMaterials) -> list[ToolImage]:
    images = [ToolImage(data=cell.image, mime_type="image/jpeg") for cell in value.cells if cell.image]
    if value.previous_grid_image:
        images.append(ToolImage(data=value.previous_grid_image, mime_type="image/jpeg"))
    images.extend(ToolImage(data=image, mime_type="image/jpeg") for image in value.video_evidence_images)
    return images


def inspect_reference_materials_summary(value: InspectedReferenceMaterials) -> str:
    score = value.review.get("score")
    verdict = value.review.get("verdict")
    return (
        f"{value.shot_id} 参考素材 {len(value.cells)} 格，确定性评测 {score}/100（{verdict}）；"
        "语义维度（身份、服装、背景、构图、提示词一致性）需要你对照图片判断"
    )


__all__ = [
    "InspectReferenceMaterialsRequest",
    "InspectedReferenceMaterials",
    "ReferenceCell",
    "inspect_reference_materials",
    "inspect_reference_materials_images",
    "inspect_reference_materials_projection",
    "inspect_reference_materials_summary",
]
