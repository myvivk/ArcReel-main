"""Explicit workflow consumption of registered plugin skill inputs."""

from __future__ import annotations

from pathlib import Path

from lib.infra.data_root_layout import DataRootLayout
from lib.infra.path_safety import safe_join
from lib.infra.run_trace import record_skill_load
from lib.plugins.input_scope import plugin_input_scope
from lib.plugins.registry import PluginRegistry, PluginUnavailable


def read_workflow_inputs(project: Path, plugin_id: str) -> dict[str, str]:
    with plugin_input_scope(project):
        registry = PluginRegistry(DataRootLayout.for_project_dir(project))
        entry = registry.require(plugin_id, project.name, "workflow")
        inputs: dict[str, str] = {}
        for skill in entry.manifest.skills:
            source_root = safe_join(registry.source(entry), skill.path)
            for relative in skill.workflow_files:
                source = safe_join(registry.source(entry), relative)
                try:
                    inside_skill = source.relative_to(source_root)
                except ValueError as exc:
                    raise PluginUnavailable(plugin_id, "workflow_file_outside_declared_skill") from exc
                path = safe_join(project, ".claude/skills", skill.name, inside_skill)
                try:
                    text = path.read_text(encoding="utf-8-sig")
                except (OSError, UnicodeError) as exc:
                    raise PluginUnavailable(plugin_id, "workflow_file_unavailable") from exc
                if not text.strip() or len(text) > 200_000:
                    raise PluginUnavailable(plugin_id, "workflow_file_empty_or_too_large")
                record_skill_load(str(path), text)
                inputs[relative] = text
        return inputs
