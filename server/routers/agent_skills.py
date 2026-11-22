"""参考素材相关 Agent skill 的项目级读写接口。

允许编辑的文件由 ``AGENT_SKILL_FILES`` 白名单收口；写入只改项目内的这一份文件。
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
from lib.prompts.agent_skill_files import (
    MAX_SKILL_CHARS,
    AgentSkillFileError,
    read_agent_skill,
    read_default_agent_skill,
    resolve_skill,
    save_agent_skill,
)
from server.auth import CurrentUser
from server.dependencies import require_project_migration_ok

router = APIRouter(dependencies=[Depends(require_project_migration_ok)])


class SaveAgentSkillRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    skill: Annotated[str, Field(max_length=MAX_SKILL_CHARS, description="完整 skill 文件；空白会被拒绝")]


def _project_dir(project_name: str) -> Path:
    manager = get_project_manager()
    try:
        manager.load_project(project_name)
    except FileNotFoundError as exc:
        raise NotFoundError("project_not_found", name=project_name) from exc
    return manager.get_project_path(project_name)


def _spec(skill_id: str):
    try:
        return resolve_skill(skill_id)
    except AgentSkillFileError as exc:
        raise NotFoundError("agent_skill_not_found", skill=skill_id) from exc


def _payload(skill_id: str, skill: str) -> dict[str, object]:
    spec = _spec(skill_id)
    default = read_default_agent_skill(skill_id)
    return {
        "skill": skill,
        "path": spec.rel_path,
        "default_skill": default,
        "customized": default is not None and skill.strip() != default.strip(),
    }


def _read(project_dir: Path, skill_id: str, *, seed: bool = True) -> str:
    try:
        return read_agent_skill(project_dir, skill_id, seed=seed)
    except AgentSkillFileError as exc:
        raise UnprocessableError("agent_skill_unavailable").with_diagnostic(str(exc)) from exc


@router.get("/projects/{project_name}/agent-skills/{skill_id}")
async def get_agent_skill(project_name: str, skill_id: str, _user: CurrentUser) -> dict[str, object]:
    _spec(skill_id)
    project_dir = await asyncio.to_thread(_project_dir, project_name)
    return _payload(skill_id, await asyncio.to_thread(_read, project_dir, skill_id))


@router.put("/projects/{project_name}/agent-skills/{skill_id}")
async def put_agent_skill(
    project_name: str,
    skill_id: str,
    req: SaveAgentSkillRequest,
    _user: CurrentUser,
) -> dict[str, object]:
    spec = _spec(skill_id)
    project_dir = await asyncio.to_thread(_project_dir, project_name)
    try:
        skill = await asyncio.to_thread(save_agent_skill, project_dir, skill_id, req.skill)
    except AgentSkillFileError as exc:
        raise UnprocessableError("agent_skill_unavailable").with_diagnostic(str(exc)) from exc
    emit_project_change_hint(project_name, changed_paths=[spec.rel_path])
    return {**_payload(skill_id, skill), "success": True}


@router.post("/projects/{project_name}/agent-skills/{skill_id}/reset")
async def reset_agent_skill(project_name: str, skill_id: str, _user: CurrentUser) -> dict[str, object]:
    spec = _spec(skill_id)
    project_dir = await asyncio.to_thread(_project_dir, project_name)
    if await asyncio.to_thread(read_default_agent_skill, skill_id) is None:
        raise UnprocessableError("agent_skill_unavailable").with_diagnostic("内置 profile 没有这份 skill")
    manager = get_project_manager()
    await asyncio.to_thread(manager.force_resync_profile, project_dir, paths=[spec.rel_path])
    skill = await asyncio.to_thread(_read, project_dir, skill_id)
    emit_project_change_hint(project_name, changed_paths=[spec.rel_path])
    return {**_payload(skill_id, skill), "success": True}
