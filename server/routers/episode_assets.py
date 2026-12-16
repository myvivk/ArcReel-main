"""本集资产 HTTP 适配：准备由共用服务执行，生图由批次服务执行。"""

from __future__ import annotations

import asyncio
import logging
from typing import Any

from fastapi import APIRouter, HTTPException

from lib.generation.generation_queue import get_generation_queue
from lib.infra.api_errors import ApiError, NotFoundError
from lib.project.project_manager import get_project_manager
from lib.project.story_plan_docs import (
    episode_plan_asset_names,
)
from lib.script.short_drama_source import ShortDramaSourceConflict, load_short_drama_source
from server.auth import CurrentUser
from server.i18n import Translator
from server.services.admission.asset_sheet_batch import (
    DESCRIPTION_REQUIRED_CODES,
    AssetSheetScope,
    asset_unit_view,
    load_asset_sheet_batch_plan,
    submit_asset_sheet_batch,
)
from server.services.episode_asset_preparation import (
    episode_assets_plan,
    prepare_episode_assets,
    referenced_asset_items,
)

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/projects/{name}/episodes/{episode}/generate-assets")
async def generate_episode_assets(name: str, episode: int, user: CurrentUser, _t: Translator) -> dict[str, Any]:
    """顺序准备本集资产并提交图片；准备失败停止，仅检查可生成性。"""

    try:
        prepared = await prepare_episode_assets(name, episode)
        if not prepared["ready"]:
            return {
                **prepared,
                "batch_id": None,
                "members": [],
                "without_description": prepared["description_fill_failed"],
            }
        _project, plan = await load_asset_sheet_batch_plan(
            get_project_manager(),
            get_generation_queue(),
            project_name=name,
            scope=AssetSheetScope(episode_id=episode),
            user_id=user.id,
        )
        if plan.unregistered_assets or any(item.state == "blocked" for item in plan.preflight.items):
            return {
                **prepared,
                "ready": False,
                "batch_id": None,
                "members": [],
                "without_description": [],
                "unregistered": [{"asset_type": ref.asset_type, "name": ref.name} for ref in plan.unregistered_assets],
                "problems": [item.model_dump(mode="json") for item in plan.preflight.items],
            }
        batch, enqueued = await submit_asset_sheet_batch(
            plan,
            project_name=name,
            queue=get_generation_queue(),
            source="webui",
            user_id=user.id,
        )
    except (HTTPException, ApiError):
        raise
    except Exception as exc:
        logger.exception("Failed to generate episode assets: project=%s episode=%s", name, episode)
        raise HTTPException(status_code=500, detail=_t("internal_server_error")) from exc

    task_by_unit = {task.unit_id: task for task in enqueued if task.unit_id is not None}
    members = [
        {
            **asset_unit_view(plan, member.unit_id),
            "task_id": task_by_unit[member.unit_id].task_id if member.unit_id in task_by_unit else None,
            "deduped": member.deduped,
            "status": member.status,
            "problem_code": member.problem.code if member.problem is not None else None,
        }
        for member in batch.members
    ]
    return {
        "batch_id": batch.batch_id,
        "members": members,
        **prepared,
        "without_description": [
            {key: member[key] for key in ("unit_id", "asset_type", "name", "derivative")}
            for member in members
            if member["problem_code"] in DESCRIPTION_REQUIRED_CODES
        ],
    }


@router.get("/projects/{name}/episodes/{episode}/referenced-assets")
async def get_episode_referenced_assets(name: str, episode: int, _t: Translator) -> dict[str, Any]:
    """本集剧本引用到的已登记项目资产与一键的本批清单预估。

    ``assets`` 是「本集引用 ∩ 已登记」，未登记的名字要等登记后才进得来；
    ``plan`` 是本批清单的**预估**（只读、不落盘）：将处理多少资产、预计多少次文本 / 图像模型
    调用——弹窗据此把范围与花费摆给用户确认。项目或集不存在 404；没有本集剧本（正式脚本与
    工厂源稿都没有）时 ``has_script`` 为 False、列表为空。
    """

    def _sync() -> dict[str, Any]:
        manager = get_project_manager()
        if not manager.project_exists(name):
            raise NotFoundError("project_not_found", name=name)
        project = manager.load_project(name)
        entry = next((item for item in project.get("episodes", []) if item.get("episode") == episode), None)
        if entry is None:
            raise NotFoundError("episode_not_found", episode=episode)
        script_file = entry.get("script_file")
        script: dict[str, Any] | None = None
        if isinstance(script_file, str) and script_file:
            try:
                script = manager.load_script_readonly(name, script_file)
            except FileNotFoundError:
                # 集登记了剧本名但文件不在（还没生成或已删掉）：按没有正式脚本处理。
                script = None
        # 抽取输入 = 本集剧本（工厂源稿）+ 故事规划，与一键、批量计划同一口径（方案 §2.2）。
        try:
            source = load_short_drama_source(manager, name, episode)
        except ShortDramaSourceConflict:
            logger.warning("referenced assets: conflicting short drama source for project %s ep %s", name, episode)
            source = None
        story_plan_names = episode_plan_asset_names(manager.get_project_path(name), episode=episode)
        return {
            "episode": episode,
            "has_script": script is not None or source is not None,
            "assets": referenced_asset_items(
                project,
                script,
                source_markdown=source.markdown if source is not None else None,
                story_plan_names=story_plan_names,
            ),
            "plan": episode_assets_plan(manager, name, episode),
        }

    try:
        return await asyncio.to_thread(_sync)
    except (HTTPException, ApiError):
        raise
    except Exception as exc:
        logger.exception("Failed to load episode referenced assets: project=%s episode=%s", name, episode)
        raise HTTPException(status_code=500, detail=_t("internal_server_error")) from exc
