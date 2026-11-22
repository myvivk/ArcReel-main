"""原文改剧本 skill 的项目级读写接口。

skill 是项目内的一份 Markdown 文件，服务端每次生成剧本时逐字读取；保存后下一次生成
立即生效。写入只改这一份文件，不复制到代码或全局配置。
"""

from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Depends
from pydantic import BaseModel, ConfigDict, Field

from lib.infra.api_errors import NotFoundError, UnprocessableError
from lib.project.project_change_hints import emit_project_change_hint
from lib.project.project_manager import get_project_manager
from lib.project.project_schema import resolve_creation_mode
from lib.prompts.script_rewrite_skill import (
    MAX_SKILL_CHARS,
    SKILL_REL_PATH,
    ScriptRewriteSkillError,
    read_default_script_rewrite_skill,
    read_script_rewrite_skill,
    save_script_rewrite_skill,
)
from server.auth import CurrentUser
from server.dependencies import require_project_migration_ok

router = APIRouter(dependencies=[Depends(require_project_migration_ok)])


class SaveScriptRewriteSkillRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    skill: Annotated[str, Field(max_length=MAX_SKILL_CHARS, description="完整 skill Markdown；空白会被拒绝")]


def _project_dir(project_name: str) -> Path:
    manager = get_project_manager()
    try:
        project = manager.load_project(project_name)
    except FileNotFoundError as exc:
        raise NotFoundError("project_not_found", name=project_name) from exc
    if resolve_creation_mode(project) != "source_import":
        raise UnprocessableError("source_import_mode_required")
    return manager.get_project_path(project_name)


def _read(project_dir: Path, *, seed: bool = True) -> str:
    try:
        return read_script_rewrite_skill(project_dir, seed=seed)
    except ScriptRewriteSkillError as exc:
        raise UnprocessableError("source_import_skill_unavailable").with_diagnostic(str(exc)) from exc


def _payload(skill: str) -> dict[str, object]:
    default = read_default_script_rewrite_skill()
    return {
        "skill": skill,
        "path": SKILL_REL_PATH,
        "default_skill": default,
        "customized": default is not None and skill.strip() != default.strip(),
    }


@router.get("/projects/{project_name}/script-rewrite-skill")
async def get_script_rewrite_skill(project_name: str, _user: CurrentUser) -> dict[str, object]:
    """读取项目当前使用的唯一原文改剧本 skill（缺失时从内置 profile 播种）。"""

    project_dir = await asyncio.to_thread(_project_dir, project_name)
    return _payload(await asyncio.to_thread(_read, project_dir))


@router.put("/projects/{project_name}/script-rewrite-skill")
async def put_script_rewrite_skill(
    project_name: str,
    req: SaveScriptRewriteSkillRequest,
    _user: CurrentUser,
) -> dict[str, object]:
    """保存项目 skill；下一次生成立即使用新内容。"""

    project_dir = await asyncio.to_thread(_project_dir, project_name)
    try:
        skill = await asyncio.to_thread(save_script_rewrite_skill, project_dir, req.skill)
    except ScriptRewriteSkillError as exc:
        raise UnprocessableError("source_import_skill_unavailable").with_diagnostic(str(exc)) from exc
    emit_project_change_hint(project_name, changed_paths=[SKILL_REL_PATH])
    return {**_payload(skill), "success": True}


@router.post("/projects/{project_name}/script-rewrite-skill/reset")
async def reset_script_rewrite_skill(project_name: str, _user: CurrentUser) -> dict[str, object]:
    """恢复为内置 profile 的默认 skill。"""

    project_dir = await asyncio.to_thread(_project_dir, project_name)
    if await asyncio.to_thread(read_default_script_rewrite_skill) is None:
        raise UnprocessableError("source_import_skill_unavailable").with_diagnostic(
            "内置 profile 没有默认的原文改剧本 skill"
        )
    manager = get_project_manager()
    await asyncio.to_thread(manager.force_resync_profile, project_dir, paths=[SKILL_REL_PATH])
    skill = await asyncio.to_thread(_read, project_dir)
    emit_project_change_hint(project_name, changed_paths=[SKILL_REL_PATH])
    return {**_payload(skill), "success": True}
