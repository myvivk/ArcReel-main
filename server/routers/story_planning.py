"""短剧工厂系列工件的只读阅读接口。"""

import asyncio
import json
from typing import Annotated

from fastapi import APIRouter, Depends

from lib.infra.api_errors import UnprocessableError
from lib.project.project_manager import ProjectManager, get_project_manager
from lib.project.project_schema import resolve_creation_mode
from lib.short_drama_ingest import load_short_drama_artifacts
from server.dependencies import require_project_migration_ok

router = APIRouter(dependencies=[Depends(require_project_migration_ok)])
Manager = Annotated[ProjectManager, Depends(get_project_manager)]


def _reject_source_import(project: dict[str, object]) -> None:
    """导入原文与自定义创作都没有故事规划工件与消费方；路由层直接 422，防地址栏直达。"""

    mode = resolve_creation_mode(project)
    if mode == "source_import":
        raise UnprocessableError("story_planning_unavailable_source_import")
    if mode == "custom":
        raise UnprocessableError("story_planning_unavailable_custom")


@router.get("/projects/{project_name}/story-planning")
async def get_story_planning(project_name: str, pm: Manager) -> dict[str, object]:
    project = await asyncio.to_thread(pm.load_project, project_name)
    _reject_source_import(project)
    if project.get("content_mode") != "drama":
        return {"character_bible": None, "series_outline": None, "ledger": None, "episode_plans": []}
    artifacts = await asyncio.to_thread(load_short_drama_artifacts, pm, project_name)
    series = {artifact.path: artifact.as_dict() for artifact in artifacts if artifact.episode is None}
    plans = [artifact.as_dict() for artifact in artifacts if artifact.kind == "episode-plan"]
    return {
        "character_bible": series.get("character-bible.md"),
        "series_outline": series.get("series-outline.md"),
        "ledger": series.get("ledger.md"),
        "episode_plans": plans,
    }


@router.get("/projects/{project_name}/story-planning/context/{episode}")
async def get_story_context(project_name: str, episode: int, pm: Manager) -> dict[str, str]:
    project = await asyncio.to_thread(pm.load_project, project_name)
    _reject_source_import(project)
    if project.get("content_mode") == "drama":
        artifacts = await asyncio.to_thread(load_short_drama_artifacts, pm, project_name)
        selected = [
            artifact
            for artifact in artifacts
            if artifact.episode is None
            or (artifact.kind == "episode-plan" and artifact.episode == episode)
            or (artifact.kind == "episode" and artifact.episode in {episode - 1, episode})
        ]
        index = {
            "version": 1,
            "target_episode": episode,
            "purpose": "orchestration_artifact_index_only",
            "artifacts": [
                {**artifact.as_dict(include_content=False), "path": "source/short_drama/" + artifact.path}
                for artifact in selected
            ],
        }
        context = (
            "【工厂工件索引：只表示存在与版本，不包含正文或写作指令】\n"
            + json.dumps(index, ensure_ascii=False, indent=2)
            + "\n系列事实、唯一规划与历史正文由生成服务按当前工件装配；"
            "不要据工件名推断剧情，不复述旧工件作为新任务要求，也不为补全本索引而逐份读取。"
        )
        return {"context": context}
    return {"context": ""}
