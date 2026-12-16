"""Portable plugin manifests; transport secrets are host environment references."""

from __future__ import annotations

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

PLUGIN_ID_PATTERN = r"^[a-z][a-z0-9-]{1,63}$"
WorkflowStage = Literal["script", "assets", "storyboard", "prompts", "references", "video"]


class SkillSpec(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str = Field(pattern=PLUGIN_ID_PATTERN)
    path: str
    workflow_files: list[str] = Field(default_factory=list)


class McpSpec(BaseModel):
    model_config = ConfigDict(extra="forbid")
    transport: Literal["builtin", "stdio", "http", "sse"]
    command: str | None = None
    args: list[str] = Field(default_factory=list)
    url: str | None = None
    env_refs: dict[str, str] = Field(default_factory=dict)
    header_refs: dict[str, str] = Field(default_factory=dict)
    tools: list[str] = Field(default_factory=lambda: ["*"])

    @model_validator(mode="after")
    def validate_transport(self) -> McpSpec:
        if self.transport == "stdio" and not self.command:
            raise ValueError("stdio requires command")
        if self.transport in {"http", "sse"}:
            from urllib.parse import urlsplit

            parsed = urlsplit(self.url or "")
            if parsed.scheme not in {"http", "https"} or not parsed.hostname or parsed.username or parsed.password:
                raise ValueError("MCP URL requires http(s), a host and no embedded credentials")
        if not self.tools or any(not tool or "__" in tool for tool in self.tools):
            raise ValueError("Declare tool names or '*'")
        import re

        if any(
            not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", value)
            for value in [*self.env_refs.values(), *self.header_refs.values()]
        ):
            raise ValueError("Credentials must reference host environment variable names")
        if self.url:
            from urllib.parse import parse_qsl, urlsplit

            sensitive = {"token", "api_key", "apikey", "key", "secret", "authorization", "password", "access_token"}
            if any(key.casefold() in sensitive for key, _ in parse_qsl(urlsplit(self.url).query)):
                raise ValueError("Use credential references instead of secrets in URLs")
        return self


class PluginManifest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    schema_version: Literal[1] = 1
    id: str = Field(pattern=PLUGIN_ID_PATTERN)
    name: str = Field(min_length=1, max_length=120)
    version: str = Field(pattern=r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")
    description: str = Field(default="", max_length=2000)
    skills: list[SkillSpec] = Field(default_factory=list)
    workflow_stages: list[WorkflowStage] = Field(default_factory=list)
    mcp: McpSpec | None = None
    requires: list[Annotated[str, Field(pattern=PLUGIN_ID_PATTERN)]] = Field(default_factory=list)
    model_capabilities: list[Literal["text", "image", "video", "audio"]] = Field(default_factory=list)
    consumers: list[Literal["agent", "workflow"]] = Field(default_factory=lambda: ["agent", "workflow"])

    @model_validator(mode="after")
    def validate_contents(self) -> PluginManifest:
        from pathlib import PurePosixPath

        if not self.skills and self.mcp is None:
            raise ValueError("Plugin must provide skills or MCP")
        if self.id in self.requires or len({s.name for s in self.skills}) != len(self.skills):
            raise ValueError("Self-dependency or duplicate skills")
        for skill in self.skills:
            for value in [skill.path, *skill.workflow_files]:
                path = PurePosixPath(value)
                if not value or path.is_absolute() or ".." in path.parts or "\\" in value or ":" in value:
                    raise ValueError("Skill paths must stay inside the plugin")
        return self


class PluginEntry(BaseModel):
    model_config = ConfigDict(extra="forbid")
    manifest: PluginManifest
    builtin: bool = False
    origin: Literal["imported", "created"] = "imported"
    installed: bool = True
    enabled: bool = True
    projection_errors: dict[str, str] = Field(default_factory=dict)
    projects: dict[str, bool] = Field(default_factory=dict)
    versions: list[str] = Field(default_factory=list)


class PluginState(BaseModel):
    model_config = ConfigDict(extra="forbid")
    schema_version: Literal[1] = 1
    revision: int = 0
    entries: dict[str, PluginEntry] = Field(default_factory=dict)


class RuntimePlugin(BaseModel):
    id: str
    version: str
    files: dict[str, str]
    manifest_digest: str


class RuntimeSnapshot(BaseModel):
    revision: int
    consumer: str
    plugins: list[RuntimePlugin]
    digest: str
    project: str
    session_id: str | None
    created_at: str
