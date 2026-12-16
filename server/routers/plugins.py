"""Plugin management endpoints; installation never executes package code."""

from __future__ import annotations

import asyncio
import logging
import zipfile
from pathlib import Path
from typing import Any

from fastapi import APIRouter, Request
from pydantic import BaseModel, ConfigDict

from lib.infra.api_errors import BadGatewayError, BadRequestError, NotFoundError
from lib.infra.async_thread import run_sync_transaction
from lib.plugins.custom_skills import SkillDraft, read_custom_skill, save_custom_skill
from lib.plugins.models import PluginManifest
from lib.plugins.registry import PluginRegistry
from lib.project.project_manager import get_project_manager
from server.agent_toolset.declaration import tool_description
from server.agent_toolset.toolset import AGENT_TOOLSET
from server.auth import CurrentUser
from server.plugins.runtime import use_external_mcp

logger = logging.getLogger(__name__)
router = APIRouter()


class PluginPatch(BaseModel):
    model_config = ConfigDict(extra="forbid")
    enabled: bool | None = None
    inherit: bool = False
    project: str | None = None
    installed: bool | None = None
    version: str | None = None


class ToolCall(BaseModel):
    model_config = ConfigDict(extra="forbid")
    project: str
    tool: str
    arguments: dict[str, Any]


def project_dir(project: str) -> Path:
    manager = get_project_manager()
    path = manager.get_project_path(project)
    if not (path / "project.json").is_file():
        raise NotFoundError("project_not_found", name=project)
    return path


@router.get("/plugins")
async def list_plugins(_user: CurrentUser, project: str | None = None) -> dict[str, Any]:
    if project:
        await asyncio.to_thread(project_dir, project)
    return await asyncio.to_thread(PluginRegistry().catalogue, project)


@router.post("/plugins/skills", status_code=201)
async def create_skill(draft: SkillDraft, _user: CurrentUser) -> dict[str, Any]:
    return await run_sync_transaction(save_custom_skill, draft)


@router.get("/plugins/{plugin_id}/skill")
async def get_custom_skill(plugin_id: str, _user: CurrentUser) -> SkillDraft:
    return await asyncio.to_thread(read_custom_skill, plugin_id)


@router.put("/plugins/{plugin_id}/skill")
async def update_custom_skill(plugin_id: str, draft: SkillDraft, _user: CurrentUser) -> dict[str, Any]:
    if draft.id != plugin_id:
        raise BadRequestError("plugin_invalid")
    return await run_sync_transaction(save_custom_skill, draft, update=True)


@router.post("/plugins/mcp")
async def add_mcp(manifest: PluginManifest, _user: CurrentUser) -> dict[str, Any]:
    if manifest.skills or manifest.mcp is None:
        raise BadRequestError("plugin_invalid")
    return await run_sync_transaction(PluginRegistry().install, manifest)


@router.post("/plugins/install")
async def install_plugin(request: Request, _user: CurrentUser) -> dict[str, Any]:
    data = bytearray()
    async for chunk in request.stream():
        data.extend(chunk)
        if len(data) > 10 * 1024 * 1024:
            raise BadRequestError("plugin_invalid")
    try:
        return await run_sync_transaction(PluginRegistry().install_archive, bytes(data))
    except (ValueError, KeyError, zipfile.BadZipFile) as exc:
        raise BadRequestError("plugin_invalid") from exc


@router.patch("/plugins/{plugin_id}")
async def patch_plugin(plugin_id: str, patch: PluginPatch, _user: CurrentUser) -> dict[str, Any]:
    if patch.inherit and (not patch.project or patch.enabled is not None):
        raise BadRequestError("plugin_invalid")
    if patch.project:
        await asyncio.to_thread(project_dir, patch.project)
        if patch.installed is not None or patch.version is not None:
            raise BadRequestError("plugin_invalid")
    return await run_sync_transaction(PluginRegistry().configure, plugin_id, **patch.model_dump())


@router.get("/plugins/{plugin_id}/tools")
async def mcp_tools(plugin_id: str, _user: CurrentUser, project: str | None = None) -> dict[str, Any]:
    path = await asyncio.to_thread(project_dir, project) if project else None
    if plugin_id == "arcreel":
        await asyncio.to_thread(PluginRegistry().require, plugin_id, project, "workflow")
        return {
            "tools": [
                {
                    "name": declaration.name,
                    "description": tool_description(declaration),
                    "inputSchema": declaration.input_schema,
                }
                for declaration in AGENT_TOOLSET
            ]
        }
    if path is None:
        raise BadRequestError("plugin_invalid")
    try:
        return await use_external_mcp(path, plugin_id)
    except (TimeoutError, ExceptionGroup, OSError) as exc:
        logger.exception("MCP discovery failed for %s", plugin_id)
        raise BadGatewayError("plugin_connection_failed") from exc


@router.get("/plugins/{plugin_id}/runs")
async def plugin_runs(plugin_id: str, _user: CurrentUser, project: str | None = None) -> dict[str, Any]:
    if project:
        await asyncio.to_thread(project_dir, project)
    return {"runs": await asyncio.to_thread(PluginRegistry().runtime_history, plugin_id, project)}


@router.post("/plugins/{plugin_id}/call")
async def mcp_call(plugin_id: str, call: ToolCall, _user: CurrentUser) -> dict[str, Any]:
    path = await asyncio.to_thread(project_dir, call.project)
    try:
        return await use_external_mcp(path, plugin_id, call.tool, call.arguments)
    except (TimeoutError, ExceptionGroup, OSError) as exc:
        logger.exception("MCP call failed for %s", plugin_id)
        raise BadGatewayError("plugin_connection_failed") from exc
