"""分镜提示词编写 skill 的项目级读写接口。

项目里同时保存默认规则与各视频模型的专用规则；两份是并列文件，编写时按当前视频模型
二选一加载。设置页列出每一份并分别读写，保存后下一次编写立即生效。
"""

from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Annotated, Any

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, ConfigDict, Field

from lib.infra.api_errors import NotFoundError, UnprocessableError
from lib.project.project_change_hints import emit_project_change_hint
from lib.project.project_manager import get_project_manager
from lib.project.project_schema import resolve_creation_mode
from lib.prompts.model_specs.registry import parse_backend_ref
from lib.prompts.prompt_authoring_skill import (
    MAX_SKILL_CHARS,
    PromptAuthoringSkillError,
    PromptAuthoringSkillFile,
    list_prompt_authoring_skill_files,
    prompt_authoring_skill_customized,
    read_default_prompt_authoring_skill_at,
    read_prompt_authoring_skill_file,
    save_prompt_authoring_skill,
)
from server.auth import CurrentUser
from server.dependencies import require_project_migration_ok

router = APIRouter(dependencies=[Depends(require_project_migration_ok)])


class SavePromptAuthoringSkillRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    skill: Annotated[str, Field(max_length=MAX_SKILL_CHARS, description="完整 skill Markdown；空白会被拒绝")]


def _project_dir(project_name: str) -> tuple[Path, dict[str, Any]]:
    manager = get_project_manager()
    try:
        project = manager.load_project(project_name)
    except FileNotFoundError as exc:
        raise NotFoundError("project_not_found", name=project_name) from exc
    if resolve_creation_mode(project) == "custom":
        raise UnprocessableError("prompt_authoring_unavailable_custom")
    return manager.get_project_path(project_name), project


def _video_ref(project: dict[str, Any]) -> tuple[str, str]:
    """项目当前视频模型；顺序与 ScriptGenerator / 视频弹窗一致。"""

    for key in ("video_provider_r2v", "video_provider_i2v", "video_backend"):
        provider, model = parse_backend_ref(project.get(key))
        if provider and model:
            return provider, model
    return "", ""


def _skill_files(project_dir: Path, project: dict[str, Any]) -> list[PromptAuthoringSkillFile]:
    provider_id, model_id = _video_ref(project)
    return list_prompt_authoring_skill_files(
        project_dir, provider_id=provider_id, model_id=model_id
    )


def _skill_entry(
    files: list[PromptAuthoringSkillFile], skill_id: str | None
) -> PromptAuthoringSkillFile:
    """按 id 选一份 skill；省略 id 时选当前视频模型实际使用的那一份。"""

    if skill_id:
        for entry in files:
            if entry.id == skill_id:
                return entry
        raise UnprocessableError("prompt_authoring_skill_unavailable").with_diagnostic(
            f"未知的分镜提示词 skill：{skill_id}"
        )
    for entry in files:
        if entry.active:
            return entry
    return files[0]


def _read(project_dir: Path, entry: PromptAuthoringSkillFile) -> str:
    try:
        return read_prompt_authoring_skill_file(project_dir, entry)
    except PromptAuthoringSkillError as exc:
        raise UnprocessableError("prompt_authoring_skill_unavailable").with_diagnostic(str(exc)) from exc


def _payload(skill: str, entry: PromptAuthoringSkillFile) -> dict[str, object]:
    default = read_default_prompt_authoring_skill_at(entry.rel_path)
    return {
        "skill": skill,
        "path": entry.rel_path,
        "default_skill": default,
        "customized": default is not None and skill.strip() != default.strip(),
        "id": entry.id,
        "label": entry.label,
        "active": entry.active,
    }


def _list_payload(
    project_dir: Path, files: list[PromptAuthoringSkillFile]
) -> dict[str, object]:
    return {
        "skills": [
            {
                "id": entry.id,
                "label": entry.label,
                "path": entry.rel_path,
                "active": entry.active,
                "customized": prompt_authoring_skill_customized(project_dir, entry.rel_path),
            }
            for entry in files
        ]
    }


@router.get("/projects/{project_name}/prompt-authoring-skills")
async def list_prompt_authoring_skills(
    project_name: str, _user: CurrentUser
) -> dict[str, object]:
    """列出项目内全部写作 skill：默认规则 + 各视频模型的专用规则。"""

    project_dir, project = await asyncio.to_thread(_project_dir, project_name)
    files = await asyncio.to_thread(_skill_files, project_dir, project)
    return await asyncio.to_thread(_list_payload, project_dir, files)


@router.get("/projects/{project_name}/prompt-authoring-skill")
async def get_prompt_authoring_skill(
    project_name: str,
    _user: CurrentUser,
    skill_id: Annotated[
        str | None,
        Query(description="skill id；省略时返回当前视频模型实际使用的那一份"),
    ] = None,
) -> dict[str, object]:
    """读取一份分镜提示词编写 skill（缺失时从内置 profile 播种）。"""

    project_dir, project = await asyncio.to_thread(_project_dir, project_name)
    files = await asyncio.to_thread(_skill_files, project_dir, project)
    entry = _skill_entry(files, skill_id)
    skill = await asyncio.to_thread(_read, project_dir, entry)
    return _payload(skill, entry)


@router.put("/projects/{project_name}/prompt-authoring-skill")
async def put_prompt_authoring_skill(
    project_name: str,
    req: SavePromptAuthoringSkillRequest,
    _user: CurrentUser,
    skill_id: Annotated[
        str | None,
        Query(description="skill id；省略时保存当前视频模型实际使用的那一份"),
    ] = None,
) -> dict[str, object]:
    """保存一份 skill；下一次编写立即使用新内容。"""

    project_dir, project = await asyncio.to_thread(_project_dir, project_name)
    files = await asyncio.to_thread(_skill_files, project_dir, project)
    entry = _skill_entry(files, skill_id)
    try:
        skill = await asyncio.to_thread(
            save_prompt_authoring_skill, project_dir, req.skill, rel_path=entry.rel_path
        )
    except PromptAuthoringSkillError as exc:
        raise UnprocessableError("prompt_authoring_skill_unavailable").with_diagnostic(str(exc)) from exc
    emit_project_change_hint(project_name, changed_paths=[entry.rel_path])
    return {**_payload(skill, entry), "success": True}


@router.post("/projects/{project_name}/prompt-authoring-skill/reset")
async def reset_prompt_authoring_skill(
    project_name: str,
    _user: CurrentUser,
    skill_id: Annotated[
        str | None,
        Query(description="skill id；省略时重置当前视频模型实际使用的那一份"),
    ] = None,
) -> dict[str, object]:
    """把一份 skill 恢复为内置 profile 版本。"""

    project_dir, project = await asyncio.to_thread(_project_dir, project_name)
    files = await asyncio.to_thread(_skill_files, project_dir, project)
    entry = _skill_entry(files, skill_id)
    if await asyncio.to_thread(read_default_prompt_authoring_skill_at, entry.rel_path) is None:
        raise UnprocessableError("prompt_authoring_skill_unavailable").with_diagnostic(
            f"内置 profile 没有对应的分镜提示词编写 skill：{entry.rel_path}"
        )
    manager = get_project_manager()
    await asyncio.to_thread(
        manager.force_resync_profile, project_dir, paths=[entry.rel_path]
    )
    skill = await asyncio.to_thread(_read, project_dir, entry)
    emit_project_change_hint(project_name, changed_paths=[entry.rel_path])
    return {**_payload(skill, entry), "success": True}
