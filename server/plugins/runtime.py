from __future__ import annotations

import asyncio
import fnmatch
import os
import re
from contextlib import AsyncExitStack
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from uuid import uuid4

import httpx
from claude_agent_sdk import McpServerConfig
from mcp import ClientSession, StdioServerParameters
from mcp.client.sse import sse_client
from mcp.client.stdio import stdio_client
from mcp.client.streamable_http import streamable_http_client

from lib.infra.async_thread import run_sync_transaction
from lib.infra.data_root_layout import DataRootLayout
from lib.plugins.registry import PluginRegistry, PluginUnavailable, atomic_plugin_json


def external_mcp_config(registry: PluginRegistry, plugin_id: str, project: str) -> McpServerConfig:
    entry = registry.require(plugin_id, project)
    spec = entry.manifest.mcp
    if spec is None or spec.transport == "builtin":
        raise PluginUnavailable(plugin_id, "external_mcp_required")
    if spec.transport == "stdio":
        return {
            "type": "stdio",
            "command": spec.command or "",
            "args": spec.args,
            "env": {key: os.environ[reference] for key, reference in spec.env_refs.items()},
        }
    headers = {key: os.environ[reference] for key, reference in spec.header_refs.items()}
    if spec.transport == "sse":
        return {"type": "sse", "url": spec.url or "", "headers": headers}
    return {"type": "http", "url": spec.url or "", "headers": headers}


def deny_plugin_call(
    project: Path, tool_name: str, arguments: dict[str, Any], expected_versions: dict[str, str] | None = None
) -> str | None:
    registry = PluginRegistry(DataRootLayout.for_project_dir(project))
    state = registry.state()
    if tool_name.startswith("mcp__"):
        parts = tool_name.split("__", 2)
        if len(parts) != 3:
            return "invalid_mcp_tool"
        plugin_id, tool = parts[1:]
        reason = registry.reason(state, plugin_id, project.name, "agent")
        if reason:
            return reason
        if (
            expected_versions is not None
            and expected_versions.get(plugin_id) != state.entries[plugin_id].manifest.version
        ):
            return "plugin_configuration_changed"
        spec = state.entries[plugin_id].manifest.mcp
        if spec is None or not any(fnmatch.fnmatchcase(tool, name) for name in spec.tools):
            return "tool_not_allowed"
    skill_names: set[str] = set()
    if tool_name == "Skill":
        skill_names.add(str(arguments.get("skill", "")).split(":")[-1])
    for key in ("file_path", "path", "command", "pattern"):
        value = str(arguments.get(key, "")).replace("\\", "/")
        if ".arcreel/disabled-skills" in value or ".arcreel/plugin-files" in value:
            return "retained_plugin_files_are_not_runtime_inputs"
        skill_names.update(re.findall(r"(?:\.claude/skills|/skills)/([a-z][a-z0-9-]+)", value))
    registered_skills = {skill.name for entry in state.entries.values() for skill in entry.manifest.skills}
    if skill_names - registered_skills:
        return "skill_not_registered"
    for plugin_id, entry in state.entries.items():
        if skill_names & {skill.name for skill in entry.manifest.skills}:
            reason = registry.reason(state, plugin_id, project.name, "agent")
            if reason:
                return reason
            if expected_versions is not None and expected_versions.get(plugin_id) != entry.manifest.version:
                return "plugin_configuration_changed"
    return None


async def record_snapshot(project: Path, session_id: str | None) -> dict[str, Any]:
    registry = PluginRegistry(DataRootLayout.for_project_dir(project))
    snapshot = await asyncio.to_thread(registry.snapshot, project)
    snapshot["session_id"] = session_id
    snapshot["project"] = project.name
    snapshot["created_at"] = datetime.now(UTC).isoformat()
    path = registry.root / "runs" / f"{uuid4().hex}.json"
    await run_sync_transaction(atomic_plugin_json, path, snapshot)
    return snapshot


async def use_external_mcp(
    project: Path, plugin_id: str, tool: str | None = None, arguments: dict[str, Any] | None = None
) -> dict[str, Any]:
    """Code workflows share the same configuration and activation checks as Agent calls."""
    registry = PluginRegistry(DataRootLayout.for_project_dir(project))
    entry = registry.require(plugin_id, project.name, "workflow")
    spec = entry.manifest.mcp
    if spec is None or spec.transport == "builtin":
        raise PluginUnavailable(plugin_id, "external_mcp_required")
    if tool is not None and not any(fnmatch.fnmatchcase(tool, name) for name in spec.tools):
        raise PluginUnavailable(plugin_id, "tool_not_allowed")
    headers = {key: os.environ[reference] for key, reference in spec.header_refs.items()}
    async with asyncio.timeout(60), AsyncExitStack() as stack:
        if spec.transport == "stdio":
            reader, writer = await stack.enter_async_context(
                stdio_client(
                    StdioServerParameters(
                        command=spec.command or "",
                        args=spec.args,
                        env={key: os.environ[reference] for key, reference in spec.env_refs.items()},
                    )
                )
            )
        elif spec.transport == "sse":
            reader, writer = await stack.enter_async_context(sse_client(spec.url or "", headers=headers))
        else:
            client = await stack.enter_async_context(httpx.AsyncClient(headers=headers, timeout=30))
            reader, writer, _ = await stack.enter_async_context(
                streamable_http_client(spec.url or "", http_client=client)
            )
        session = await stack.enter_async_context(ClientSession(reader, writer))
        await session.initialize()
        current = registry.require(plugin_id, project.name, "workflow")
        if current.manifest != entry.manifest:
            raise PluginUnavailable(plugin_id, "configuration_changed")
        if tool is None:
            result = await session.list_tools()
            return {
                "tools": [
                    item.model_dump(mode="json")
                    for item in result.tools
                    if any(fnmatch.fnmatchcase(item.name, name) for name in spec.tools)
                ]
            }
        result = await session.call_tool(tool, arguments or {})
        return result.model_dump(mode="json")
