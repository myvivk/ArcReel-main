"""Form-authored skills use the same immutable packages as imported plugins."""

from __future__ import annotations

import io
import json
import zipfile
from pathlib import Path
from typing import Annotated, Any

import yaml
from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

from lib.agent.profile_frontmatter import parse_profile_metadata
from lib.infra.path_safety import safe_join
from lib.plugins.models import PLUGIN_ID_PATTERN, PluginManifest, SkillSpec, WorkflowStage
from lib.plugins.registry import PluginRegistry, PluginUnavailable


class SkillDraft(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: str = Field(pattern=PLUGIN_ID_PATTERN)
    name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]
    description: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=2000)]
    version: str = Field(pattern=r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")
    body: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200_000)]
    requires: list[Annotated[str, Field(pattern=PLUGIN_ID_PATTERN)]] = Field(default_factory=list)
    workflow_stages: list[WorkflowStage] = Field(default_factory=list)

    @model_validator(mode="after")
    def check_dependencies(self) -> SkillDraft:
        if self.id in self.requires:
            raise ValueError("A skill cannot depend on itself")
        if len(self.render_skill()) > 200_000:
            raise ValueError("Skill instructions and metadata together must not exceed 200000 characters")
        return self

    def render_skill(self) -> str:
        metadata = yaml.safe_dump(
            {"name": self.id, "description": self.description}, allow_unicode=True, sort_keys=False
        )
        return f"---\n{metadata}---\n\n{self.body}\n"


def save_custom_skill(draft: SkillDraft, *, update: bool = False) -> dict[str, Any]:
    path = f"skills/{draft.id}"
    manifest = PluginManifest(
        id=draft.id,
        name=draft.name,
        version=draft.version,
        description=draft.description,
        skills=[SkillSpec(name=draft.id, path=path, workflow_files=[f"{path}/SKILL.md"])],
        requires=draft.requires,
        workflow_stages=draft.workflow_stages,
    )
    skill = draft.render_skill()
    archive = io.BytesIO()
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED) as package:
        package.writestr("plugin.json", json.dumps(manifest.model_dump(mode="json"), ensure_ascii=False))
        package.writestr(f"{path}/SKILL.md", skill)
    return PluginRegistry().install(manifest, archive.getvalue(), operation="edit" if update else "create")


def read_custom_skill(plugin_id: str) -> SkillDraft:
    registry = PluginRegistry()
    entry = registry.state().entries.get(plugin_id)
    if entry is None or entry.origin != "created" or len(entry.manifest.skills) != 1 or entry.manifest.mcp:
        raise PluginUnavailable(plugin_id, "not_a_custom_skill")
    spec = entry.manifest.skills[0]
    path: Path = safe_join(registry.source(entry), spec.path, "SKILL.md")
    metadata = parse_profile_metadata(path)
    lines = path.read_text(encoding="utf-8-sig").splitlines(keepends=True)
    end = next(index for index in range(1, len(lines)) if lines[index].rstrip("\r\n") == "---")
    return SkillDraft(
        id=entry.manifest.id,
        name=entry.manifest.name,
        version=entry.manifest.version,
        description=metadata.description,
        body="".join(lines[end + 1 :]),
        requires=entry.manifest.requires,
        workflow_stages=entry.manifest.workflow_stages,
    )
