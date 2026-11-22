"""参考素材宫格 API：生成直接使用当前分镜提示词，旧逐格编辑端点保留兼容。"""

from __future__ import annotations

import asyncio
import logging
import shutil
import uuid
from datetime import UTC, datetime

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import FileResponse
from PIL import Image
from pydantic import BaseModel, Field

from lib.artifacts.artifact_activation import (
    active_artifact_currency_resolver,
    register_current_resource_artifact,
)
from lib.artifacts.artifact_manifest import ArtifactBasisDescriptor, ArtifactKey, ArtifactStatus
from lib.artifacts.formal_write import formal_write_transaction
from lib.backends.text_backends.base import TextOutputTruncatedError
from lib.generation.generation_queue import get_generation_queue
from lib.infra.api_errors import BadGatewayError, NotFoundError, UnprocessableError
from lib.infra.async_thread import run_sync_transaction
from lib.infra.path_safety import safe_join
from lib.project.project_manager import get_project_manager
from lib.prompts.reference_material_skill import select_reference_material_skill
from lib.script.factory_episode import require_factory_script
from lib.script.grid.keyframe_parser import (
    parse_scene_shots,
    scene_revision_of,
    shot_scene_text,
)
from lib.script.grid.shot_grid_manager import ShotGridManager
from lib.script.grid.shot_models import ShotGrid
from lib.script.grid.shot_prompt_builder import shot_grid_cells
from lib.script.grid.splitter import split_grid_image
from lib.script.storyboard_sequence import get_storyboard_items
from server.auth import CurrentUser
from server.i18n import Translator
from server.services.shot_grid_config import (
    author_grid_cells,
    save_grid_config,
    save_grid_draft,
    unconfirm_grid,
)
from server.services.shot_grid_model import (
    project_video_backend,
    reference_budget_problem,
    resolve_shot_grid_model_budget,
)
from server.services.tasks.formal_image_commit import get_aspect_ratio

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/projects/{project_name}/shot-grids", tags=["分镜镜头宫格"])

_GENERATING_STATUSES = {"generating", "confirming"}


class _GridSpecRequest(BaseModel):
    """PUT / POST /generate / author-prompt 共用的寻址 + 规格，没有一个文本字段。"""

    script_file: str = Field(min_length=1)
    episode: int = Field(ge=1)
    shot_id: str = Field(min_length=1, max_length=200)
    rows: int = Field(default=2, ge=2, le=3)
    cols: int = Field(default=2, ge=2, le=3)

    @property
    def layout(self) -> tuple[int, int]:
        return self.rows, self.cols


class SaveShotGridRequest(_GridSpecRequest):
    #: 本次出图的逐格镜头文本；``None`` 表示保持原值，``""`` 表示明确清空（ADR 0099 D-4）。
    prompt: str | None = Field(default=None, max_length=12000)


class SaveShotGridDraftRequest(_GridSpecRequest):
    """弹窗里还没点「确定」的逐格文本：只保存成草稿，不触发一次生成（ADR 0099 D-5）。"""

    prompt: str = Field(default="", max_length=12000)


class AuthorShotGridPromptRequest(_GridSpecRequest):
    pass


@router.post("/author-prompt")
async def author_shot_grid_prompt(
    project_name: str, req: AuthorShotGridPromptRequest, user: CurrentUser
) -> dict[str, str]:
    """同步生成逐格镜头文本，不落盘、不入队（ADR 0099 D-5）。

    输入是当前 ``image_prompt.scene`` + 该分镜登记资产（只给名字与类型）+ 项目画风 + 格数；
    输出是纯逐格镜头文本，由前端回填弹窗输入框并立即存成草稿（D-5）；「确定」才保存规格并入队。
    """

    try:
        prompt = await author_grid_cells(
            get_project_manager(),
            project_name,
            script_file=req.script_file,
            episode=req.episode,
            shot_id=req.shot_id,
            rows=req.rows,
            cols=req.cols,
            user_id=user.id,
        )
    except TextOutputTruncatedError as exc:
        # 弹窗只回填文本，没有重试通道；截断与其它模型失败同样按 502 报出。
        raise BadGatewayError("shot_grid_author_failed") from exc
    return {"prompt": prompt}


@router.get("/versions")
def list_shot_grid_versions(project_name: str, script_file: str, shot_id: str, request: Request):
    """该分镜的全部参考素材版本，供页面切换旧图/新图。"""

    manager = ShotGridManager(get_project_manager().get_project_path(project_name))
    grids = [grid for grid in manager.list_all() if grid.script_file == script_file and grid.shot_id == shot_id]
    grids.sort(key=lambda grid: grid.updated_at or "", reverse=True)
    root = request.scope.get("root_path", "")
    return {
        "versions": [
            {
                "id": grid.id,
                "status": grid.status,
                "rows": grid.rows,
                "cols": grid.cols,
                "updated_at": grid.updated_at,
                "confirmed_at": grid.confirmed_at,
                "cell_count": len(grid.cells),
                "composite_url": (
                    f"{root}/api/v1/projects/{project_name}/shot-grids/{grid.id}/image" if grid.composite_path else None
                ),
            }
            for grid in grids
        ]
    }


@router.get("")
def get_shot_grid(project_name: str, script_file: str, shot_id: str, request: Request):
    project_manager = get_project_manager()
    project_path = project_manager.get_project_path(project_name)
    script = project_manager.load_script(project_name, script_file)
    items, id_field, _, _, _ = get_storyboard_items(script)
    grid = ShotGridManager(project_path).find(script_file=script_file, shot_id=shot_id, items=items, id_field=id_field)
    if grid is None:
        return None
    result = grid.to_dict()
    shot = next((item for item in items if str(item.get(id_field, "")) == shot_id), None)
    result["stale"] = shot is None or (
        grid.scene_revision is not None and grid.scene_revision != scene_revision_of(shot_scene_text(shot))
    )
    # 视频生成只认脚本里的显式绑定：重切后旧宫格仍留在目录里，但已不绑定到当前分镜。
    # 单独给出绑定状态，界面才能把「提示词改了、K 帧还能用」和「分镜重切、K 帧不可用」分开。
    assets = shot.get("generated_assets") if isinstance(shot, dict) else None
    binding = assets.get("shot_grid") if isinstance(assets, dict) else None
    result["bound"] = isinstance(binding, dict) and binding.get("grid_id") == grid.id
    # 「过期」只回答一件事：这份上图还是不是按当前的输入出的。
    #
    # 产物比对只在宫格已确认时才做：确认会把合成图登记成这一镜的分镜图（``storyboards/<grid>/contact.png``），
    # 那时拿它去比分镜图的规范期望才有意义。未确认的合成图没有对应的规范期望——拿 ``shot_grids/<grid>.png``
    # 去比，只会得到「路径不同 / 基准不同」，把刚出完图的宫格一律判成过期，连带确认入口一起锁死。
    if grid.status == "confirmed" and grid.image_basis:
        project = project_manager.load_project(project_name)
        resolver = active_artifact_currency_resolver(project_manager.get_project_path(project_name), project)
        comparison = resolver.compare(
            ArtifactKey.episode_storyboard(grid.episode, grid.shot_id),
            artifact_path=f"storyboards/{grid.id}/contact.png",
        )
        result["stale"] = result["stale"] or comparison.status in {ArtifactStatus.STALE, ArtifactStatus.BLOCKED}
    if grid.composite_path:
        result["composite_url"] = (
            f"{request.scope.get('root_path', '')}/api/v1/projects/{project_name}/shot-grids/{grid.id}/image"
        )
    return result


@router.get("/video-model")
async def get_shot_grid_video_model(project_name: str, script_file: str, shot_id: str):
    """参考素材弹窗的目标视频模型与参考图预算。

    K 帧与资产图共享每请求参考图名额；弹窗据此限制宫格规格，避免 K 帧把资产图
    全部挤出请求。模型解析失败时返回 ``available=false`` 与问题码，参考素材仍按
    通用口径生成。
    """

    project_manager = get_project_manager()
    project_path = project_manager.get_project_path(project_name)
    project = await asyncio.to_thread(project_manager.load_project, project_name)
    script = await asyncio.to_thread(project_manager.load_script, project_name, script_file)
    items, id_field, _, _, _ = get_storyboard_items(script)
    shot = next((item for item in items if str(item.get(id_field, "")) == shot_id), None)
    if shot is None:
        raise NotFoundError("shot_grid_shot_missing")
    budget = await resolve_shot_grid_model_budget(project=project, project_path=project_path, item=shot)
    grid = ShotGridManager(project_path).find(script_file=script_file, shot_id=shot_id, items=items, id_field=id_field)
    model = budget.model
    provider_id, model_id = project_video_backend(project)
    if model is not None:
        provider_id, model_id = model.provider_id, model.model_id
    skill = await asyncio.to_thread(
        select_reference_material_skill,
        project_path,
        provider_id=provider_id or None,
        model_id=model_id or None,
    )
    return {
        "available": model is not None,
        "video_backend": model.backend if model is not None else None,
        "label": model.label if model is not None else None,
        "max_reference_images": model.max_reference_images if model is not None else None,
        "asset_count": model.asset_count if model is not None else 0,
        "max_cells": model.max_cells if model is not None else None,
        "grid_video_backend": grid.video_backend if grid is not None else None,
        "model_changed": bool(
            grid is not None and grid.video_backend and model is not None and grid.video_backend != model.backend
        ),
        "reference_skill": skill.rel_path,
        "reference_skill_id": skill.rule_id or "default",
        "reference_skill_label": skill.label,
        "skill_changed": bool(grid is not None and grid.reference_skill and grid.reference_skill != skill.rel_path),
        "problem": budget.problem.code if budget.problem is not None else None,
    }


@router.get("/{grid_id}")
def get_shot_grid_by_id(project_name: str, grid_id: str, request: Request):
    """按宫格 ID 读取完整记录，供页面在生成中回显上一版。"""

    grid = ShotGridManager(get_project_manager().get_project_path(project_name)).get(grid_id)
    if grid is None:
        return None
    result = grid.to_dict()
    if grid.composite_path:
        result["composite_url"] = (
            f"{request.scope.get('root_path', '')}/api/v1/projects/{project_name}/shot-grids/{grid.id}/image"
        )
    return result


@router.get("/{grid_id}/image")
def get_shot_grid_image(project_name: str, grid_id: str, t: Translator):
    project_path = get_project_manager().get_project_path(project_name)
    grid = ShotGridManager(project_path).get(grid_id)
    if grid is None or not grid.composite_path:
        raise HTTPException(status_code=404, detail=t("shot_grid_missing"))
    image_path = safe_join(project_path, grid.composite_path)
    if not image_path.is_file():
        raise HTTPException(status_code=404, detail=t("shot_grid_missing"))
    return FileResponse(image_path, media_type="image/png")


@router.put("/draft")
def save_shot_grid_draft(project_name: str, req: SaveShotGridDraftRequest):
    """把弹窗里未提交的逐格文本存成草稿，AI 生成返回与关闭弹窗时调用（ADR 0099 D-5）。

    只写 ``prompt``：``status`` / ``composite_path`` / ``task_id`` / ``image_basis`` / ``cells``
    与 ``scene_revision`` 全部保持原样，已出的宫格图不会被「看一眼再关闭」清掉；「确定并生成」
    才把规格与文本作为一次提交（``PUT`` + ``POST /generate``）。
    """

    grid = save_grid_draft(
        get_project_manager(),
        project_name,
        script_file=req.script_file,
        episode=req.episode,
        shot_id=req.shot_id,
        rows=req.rows,
        cols=req.cols,
        prompt=req.prompt,
    )
    return grid.to_dict()


@router.put("")
def save_shot_grid(project_name: str, req: SaveShotGridRequest):
    """保存宫格规格与逐格镜头文本，在「确定」入队前落盘（ADR 0099 D-4）。

    同规格保存保留已有结果和实际出图留证；改规格才重置。手写格数必须精确匹配。
    """

    grid = save_grid_config(
        get_project_manager(),
        project_name,
        script_file=req.script_file,
        episode=req.episode,
        shot_id=req.shot_id,
        rows=req.rows,
        cols=req.cols,
        prompt=req.prompt,
    )
    return grid.to_dict()


@router.post("/generate")
async def generate_shot_grid(project_name: str, script_file: str, shot_id: str, user: CurrentUser, t: Translator):
    """按已保存规格入队，画面直接取当前分镜提示词。"""

    project_manager = get_project_manager()
    project_path = project_manager.get_project_path(project_name)
    manager = ShotGridManager(project_path)
    script = project_manager.load_script(project_name, script_file)
    items, id_field, _, _, _ = get_storyboard_items(script)
    # 与取消确认、工作流共用选择器：重新生成会留下 confirmed 历史快照，按最新文件取会重跑错记录。
    grid = manager.find(script_file=script_file, shot_id=shot_id, items=items, id_field=id_field)
    if grid is None:
        raise HTTPException(status_code=404, detail=t("shot_grid_missing"))
    project = project_manager.load_project(project_name)
    require_factory_script(project_path, project, script, grid.episode)
    if grid.status == "generating":
        return {"task_id": grid.task_id, "status": grid.status}

    # 单分镜与批量统一：当前分镜提示词是画面来源，历史逐格 prompt 不再覆盖它。
    shot = next((item for item in items if str(item.get(id_field, "")) == shot_id), None)
    if shot is None:
        raise HTTPException(status_code=404, detail=t("shot_grid_shot_missing"))
    # K 帧与资产图共享每请求参考图名额：超出上限时资产图会被裁掉，先按目标模型拦下。
    budget = await resolve_shot_grid_model_budget(project=project, project_path=project_path, item=shot)
    if budget.model is not None and (problem := reference_budget_problem(budget.model, grid.rows * grid.cols)):
        raise UnprocessableError("shot_grid_reference_budget_exceeded").with_diagnostic(problem)
    scene_text = shot_scene_text(shot)
    if not scene_text.strip():
        raise HTTPException(status_code=400, detail=t("shot_grid_scene_missing"))
    try:
        frames = list(parse_scene_shots(scene_text).shots)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=t("shot_grid_scene_not_sequence")) from exc
    if not frames:
        raise HTTPException(status_code=422, detail=t("shot_grid_scene_not_sequence"))
    # 重新生成前把上一版 confirmed 快照成历史记录；当前记录随后会被清空，但旧图必须还能看。
    if grid.status == "confirmed" and grid.composite_path:
        source = project_path / grid.composite_path
        if source.is_file():
            snapshot = ShotGrid.from_dict(grid.to_dict())
            snapshot.id = f"shot_grid_{uuid.uuid4().hex[:12]}"
            snapshot.composite_path = f"shot_grids/{snapshot.id}.png"
            shutil.copyfile(source, project_path / snapshot.composite_path)
            snapshot.updated_at = datetime.now(UTC).isoformat()
            manager.save(snapshot)

    grid.cells = shot_grid_cells(frames, grid.rows, grid.cols)
    grid.video_backend = budget.model.backend if budget.model is not None else None
    grid.composite_path = None
    grid.image_basis = None
    grid.error_message = None
    grid.confirmed_at = None
    grid.status = "draft"
    grid.updated_at = datetime.now(UTC).isoformat()
    manager.save(grid)

    queue = get_generation_queue()
    task = await queue.enqueue_task(
        project_name=project_name,
        task_type="shot_grid",
        media_type="image",
        resource_id=grid.id,
        payload={"shot_grid_id": grid.id, "script_file": script_file},
        script_file=script_file,
        source="webui",
        user_id=user.id,
    )

    def mark_submitted(current: ShotGrid) -> None:
        if current.status in {"draft", "failed", "generating"}:
            current.status = "generating"
            current.task_id = task["task_id"]
            current.error_message = None
            current.updated_at = datetime.now(UTC).isoformat()

    manager.update_formal(grid.id, mark_submitted)
    return {"task_id": task["task_id"], "status": task["status"]}


@router.get("/tasks/{task_id}")
async def get_shot_grid_task(project_name: str, task_id: str, t: Translator):
    task = await get_generation_queue().get_task(task_id)
    if task is None or task.get("task_type") != "shot_grid" or task.get("project_name") != project_name:
        raise HTTPException(status_code=404, detail=t("shot_grid_missing"))
    if task.get("status") in {"failed", "cancelled"}:
        # 排队期间取消的任务不会启动 worker；轮询消费终态时补齐宫格状态，允许原稿不变地重试。
        manager = ShotGridManager(get_project_manager().get_project_path(project_name))

        def reconcile(current: ShotGrid):
            if current.task_id == task_id and current.status == "generating":
                current.status = "failed"
                current.error_message = task.get("error_message") or t("shot_grid_generation_failed")
                current.updated_at = datetime.now(UTC).isoformat()

        await run_sync_transaction(manager.update_formal, str(task["resource_id"]), reconcile)
    return task


@router.post("/{grid_id}/confirm")
def confirm_shot_grid(project_name: str, grid_id: str, request: Request, t: Translator):
    project_manager = get_project_manager()
    project_path = project_manager.get_project_path(project_name)
    manager = ShotGridManager(project_path)
    grid = manager.get(grid_id)
    if grid is None:
        raise HTTPException(status_code=404, detail=t("shot_grid_missing"))
    if grid.status not in {"completed", "confirmed"} or not grid.composite_path:
        raise HTTPException(status_code=409, detail=t("shot_grid_not_ready"))
    # 不再拿 GET 的 stale 当确认门槛：它表达的是「输入相对出图时变了」，其中提示词这一条由下方切分事务
    # 里的 scene_revision 复核兜住；资产变化不该阻止用户确认一张已经出好的图。

    composite = safe_join(project_path, grid.composite_path)
    count = grid.rows * grid.cols
    if len(grid.cells) != count or [cell.index for cell in grid.cells] != list(range(count)):
        raise HTTPException(status_code=422, detail=t("shot_grid_cells_invalid", count=count))
    # 单格对齐的比例：优先用生图时冻结的画布比例（16:9 / 9:16），存量记录回退到项目当前比例。
    video_aspect_ratio = grid.video_aspect_ratio or get_aspect_ratio(
        project_manager.load_project(project_name), "storyboards"
    )
    cells_dir = safe_join(project_path, f"storyboards/{grid.id}")
    storyboard = cells_dir / "contact.png"
    composite_rel = storyboard.relative_to(project_path).as_posix()
    outputs = [cells_dir / f"{index}.png" for index in range(count)]
    paths = [output.relative_to(project_path).as_posix() for output in outputs]
    basis = ArtifactBasisDescriptor.from_dict(grid.image_basis) if grid.image_basis else None

    def register(_script_path):
        if not register_current_resource_artifact(
            project_path,
            resource_type="storyboards",
            resource_id=grid.shot_id,
            script_file=grid.script_file,
            artifact_path=composite_rel,
            basis=basis,
        ):
            raise HTTPException(status_code=422, detail=t("shot_grid_register_failed"))

    def bind():
        with formal_write_transaction(storyboard, *outputs):
            try:
                with Image.open(composite) as image:
                    image.load()
                    if image.width < grid.cols or image.height < grid.rows:
                        raise ValueError("contact sheet dimensions are smaller than its layout")
                    cells_dir.mkdir(parents=True, exist_ok=True)
                    split_cells = split_grid_image(image, grid.rows, grid.cols, video_aspect_ratio, edge_margin=0.0)
                    for cell_image, output in zip(split_cells, outputs, strict=True):
                        cell_image.save(output, format="PNG")
                    if composite != storyboard:
                        shutil.copyfile(composite, storyboard)
            except (OSError, ValueError) as exc:
                raise HTTPException(status_code=422, detail=t("shot_grid_split_failed")) from exc
            with project_manager.locked_script(
                project_name, grid.script_file, validate=False, on_commit=register
            ) as script:
                items, id_field, _, _, _ = get_storyboard_items(script)
                shot = next((item for item in items if str(item.get(id_field, "")) == grid.shot_id), None)
                if shot is None:
                    raise HTTPException(status_code=404, detail=t("shot_grid_shot_missing"))
                if grid.scene_revision and grid.scene_revision != scene_revision_of(shot_scene_text(shot)):
                    raise HTTPException(status_code=409, detail=t("shot_grid_not_ready"))
                assets = shot.setdefault("generated_assets", {})
                assets["storyboard_image"] = composite_rel
                assets["shot_grid"] = {
                    "grid_id": grid.id,
                    "layout": f"{grid.rows}x{grid.cols}",
                    "rows": grid.rows,
                    "cols": grid.cols,
                    "composite_path": composite_rel,
                    "cell_paths": paths,
                    "confirmed_at": grid.confirmed_at,
                }
                project_manager.update_scene_status(shot)

    def mark_confirmed(current: ShotGrid):
        if current.to_dict() != grid.to_dict():
            raise HTTPException(status_code=409, detail=t("shot_grid_busy"))
        current.status = "confirmed"
        current.composite_path = composite_rel
        current.confirmed_at = datetime.now(UTC).isoformat()
        current.updated_at = current.confirmed_at
        grid.confirmed_at = current.confirmed_at
        for cell, path in zip(current.cells, paths, strict=True):
            cell.confirmed = True
            cell.image_path = path

    manager.update_formal(grid_id, mark_confirmed, on_commit=bind)
    return {"success": True, "grid": get_shot_grid(project_name, grid.script_file, grid.shot_id, request)}


@router.post("/{grid_id}/unconfirm")
def unconfirm_shot_grid(project_name: str, grid_id: str, request: Request, t: Translator):
    """解除确认和当前分镜绑定，保留图片供查看、再次确认或重做。

    判定在 ``server.services.shot_grid_config.unconfirm_grid``：Agent 的 ``unconfirm_shot_grid``
    工具走同一份实现，两处「谁能解锁」不会分叉。
    """

    project_manager = get_project_manager()
    grid = unconfirm_grid(project_manager, project_name, grid_id=grid_id)
    return {"success": True, "grid": get_shot_grid(project_name, grid.script_file, grid.shot_id, request)}
