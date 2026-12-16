"""Plugin catalogue, versioned installation and project skill projection.

All mutations share a cross-process lock. Disabled skill trees are retained outside
SDK discovery and restored before profile sync so user edits and tombstones keep
their existing meaning. The registry remains authoritative during projection.
"""

from __future__ import annotations

import contextlib
import hashlib
import io
import json
import logging
import os
import shutil
import stat
import tempfile
import zipfile
from collections.abc import Callable
from pathlib import Path
from typing import Any, Literal

import portalocker

from lib.agent.agent_profile import agent_profile_dir
from lib.agent.profile_frontmatter import parse_profile_metadata
from lib.infra.api_errors import ApiError, ConflictError, UnprocessableError
from lib.infra.data_root_layout import DataRootLayout, list_project_dirs
from lib.infra.path_safety import safe_join
from lib.plugins.models import (
    McpSpec,
    PluginEntry,
    PluginManifest,
    PluginState,
    RuntimeSnapshot,
    SkillSpec,
    WorkflowStage,
)

logger = logging.getLogger(__name__)

BUILTIN_WORKFLOW_STAGES: dict[str, list[WorkflowStage]] = {
    "short-drama-factory": ["script"],
    "short-drama-writing": ["script"],
    "rewrite-source-episode": ["script"],
    "generate-assets": ["assets"],
    "generate-script": ["prompts"],
    "review-prompt": ["prompts"],
    "generate-storyboard": ["references"],
    "review-reference-material": ["references"],
    "generate-video": ["video"],
    "generate-narration-audio": ["video"],
    "edit-video": ["video"],
}


class PluginUnavailable(UnprocessableError):
    def __init__(self, plugin_id: str, reason: str) -> None:
        super().__init__("plugin_unavailable", plugin=plugin_id)
        self.with_diagnostic(reason)


def atomic_plugin_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(dir=path.parent, suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(value, stream, ensure_ascii=False, indent=2)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(name, path)
    finally:
        with contextlib.suppress(FileNotFoundError):
            os.unlink(name)


def plugin_project_path(project: Path, *parts: str | Path) -> Path:
    logical = project
    for part in Path(*parts).parts:
        logical = logical / part
        if logical.is_symlink():
            raise PluginUnavailable("runtime", "project_plugin_path_is_symlink")
    return safe_join(project, *parts)


class PluginRegistry:
    def __init__(self, layout: DataRootLayout | None = None) -> None:
        self.layout = layout or DataRootLayout.current()
        self.root = self.layout.plugins_dir
        self.state_path = self.root / "registry.json"

    def lock(self):
        self.root.mkdir(parents=True, exist_ok=True)
        return portalocker.Lock(str(self.root / "registry.lock"), timeout=30)

    def state(self) -> PluginState:
        try:
            state = PluginState.model_validate_json(self.state_path.read_text(encoding="utf-8-sig"))
        except FileNotFoundError:
            state = PluginState()
        core = PluginManifest(
            id="arcreel",
            name="ArcReel MCP",
            version="1.0.0",
            description="ArcReel project and production tools",
            mcp=McpSpec(transport="builtin"),
        )
        builtins = [core]
        skills_root = agent_profile_dir() / ".claude/skills"
        if skills_root.is_dir():
            for directory in sorted(skills_root.iterdir()):
                if not directory.is_dir():
                    continue
                entry_file = directory / "SKILL.md"
                if not entry_file.is_file():
                    entry_file = directory / "SKILL.drama.md"
                if not entry_file.is_file():
                    continue
                text = entry_file.read_text(encoding="utf-8-sig")
                metadata = parse_profile_metadata(entry_file)
                builtins.append(
                    PluginManifest(
                        id=directory.name,
                        name=directory.name,
                        version="builtin",
                        description=metadata.description,
                        skills=[SkillSpec(name=directory.name, path=f".claude/skills/{directory.name}")],
                        workflow_stages=BUILTIN_WORKFLOW_STAGES.get(directory.name, []),
                        requires=["short-drama-factory"]
                        if directory.name == "short-drama-writing"
                        else (["arcreel"] if "mcp__arcreel" in text else []),
                    )
                )
        for manifest in builtins:
            existing = state.entries.get(manifest.id)
            if existing is None:
                state.entries[manifest.id] = PluginEntry(manifest=manifest, builtin=True, versions=[manifest.version])
            elif existing.builtin:
                existing.manifest = manifest
        return state

    def _save(self, state: PluginState) -> None:
        state.revision += 1
        atomic_plugin_json(self.state_path, state.model_dump(mode="json"))

    def reason(
        self,
        state: PluginState,
        plugin_id: str,
        project: str | None = None,
        consumer: str | None = None,
        visiting: frozenset[str] = frozenset(),
        check_projection: bool = True,
    ) -> str | None:
        entry = state.entries.get(plugin_id)
        if entry is None or not entry.installed:
            return f"not_installed:{plugin_id}"
        if not entry.enabled:
            return f"globally_disabled:{plugin_id}"
        if project is not None and not entry.projects.get(project, True):
            return f"project_disabled:{plugin_id}"
        if check_projection and project is not None and project in entry.projection_errors:
            return f"projection_failed:{plugin_id}"
        if check_projection and project is None and entry.projection_errors:
            return f"projection_failed:{plugin_id}"
        if consumer and consumer not in entry.manifest.consumers:
            return f"consumer_not_supported:{consumer}"
        if plugin_id in visiting:
            return f"dependency_cycle:{plugin_id}"
        mcp = entry.manifest.mcp
        if mcp:
            for reference in [*mcp.env_refs.values(), *mcp.header_refs.values()]:
                if not os.environ.get(reference):
                    return f"missing_environment:{reference}"
        for dependency in entry.manifest.requires:
            reason = self.reason(state, dependency, project, None, visiting | {plugin_id}, True)
            if reason:
                return f"dependency:{dependency}:{reason}"
        return None

    def require(self, plugin_id: str, project: str | None = None, consumer: str | None = None) -> PluginEntry:
        state = self.state()
        reason = self.reason(state, plugin_id, project, consumer)
        if reason:
            raise PluginUnavailable(plugin_id, reason)
        return state.entries[plugin_id]

    def source(self, entry: PluginEntry) -> Path:
        if entry.builtin:
            return agent_profile_dir()
        return self.root / "packages" / entry.manifest.id / entry.manifest.version

    def catalogue(self, project: str | None = None) -> dict[str, Any]:
        state = self.state()
        items = []
        for plugin_id, entry in state.entries.items():
            reason = self.reason(state, plugin_id, project)
            items.append(
                {
                    **entry.model_dump(mode="json"),
                    "effective": reason is None,
                    "project_loaded": (
                        all(
                            (self.layout.projects_dir / project / ".claude/skills" / skill.name / "SKILL.md").is_file()
                            for skill in entry.manifest.skills
                        )
                        if project and entry.manifest.skills
                        else None
                    ),
                    "reason": reason,
                    "project_enabled": entry.projects.get(project, True) if project else None,
                    "project_override": project in entry.projects if project else False,
                    "dependents": [
                        key
                        for key, other in state.entries.items()
                        if other.installed and plugin_id in other.manifest.requires
                    ],
                }
            )
        return {"revision": state.revision, "items": items}

    def runtime_history(self, plugin_id: str, project: str | None = None) -> list[dict[str, Any]]:
        from pydantic import ValidationError

        records = []
        directory = self.root / "runs"
        files = sorted(directory.glob("*.json"), key=lambda path: path.stat().st_mtime, reverse=True)
        for path in files[:200]:
            try:
                snapshot = RuntimeSnapshot.model_validate_json(path.read_text(encoding="utf-8"))
            except (OSError, ValidationError):
                continue
            if project and snapshot.project != project:
                continue
            plugin = next((item for item in snapshot.plugins if item.id == plugin_id), None)
            if plugin:
                records.append(
                    {
                        "project": snapshot.project,
                        "session_id": snapshot.session_id,
                        "created_at": snapshot.created_at,
                        "revision": snapshot.revision,
                        "version": plugin.version,
                        "files": plugin.files,
                        "digest": snapshot.digest,
                    }
                )
            if len(records) == 10:
                break
        return records

    def configure(
        self,
        plugin_id: str,
        *,
        enabled: bool | None = None,
        project: str | None = None,
        inherit: bool = False,
        installed: bool | None = None,
        version: str | None = None,
    ) -> dict[str, Any]:
        with self.lock():
            state = self.state()
            entry = state.entries.get(plugin_id)
            if entry is None:
                raise PluginUnavailable(plugin_id, "not_installed")
            if inherit and project:
                entry.projects.pop(project, None)
            if enabled is not None:
                if project:
                    entry.projects[project] = enabled
                else:
                    entry.enabled = enabled
            if installed is not None:
                if entry.builtin and not installed:
                    raise ConflictError("plugin_builtin_uninstall")
                references = [
                    key for key, item in state.entries.items() if item.installed and plugin_id in item.manifest.requires
                ]
                if not installed and references:
                    raise ConflictError("plugin_in_use").with_diagnostic(references)
                entry.installed = installed
            if version is not None:
                if entry.builtin or version not in entry.versions:
                    raise PluginUnavailable(plugin_id, "version_not_installed")
                manifest_file = self.root / "packages" / plugin_id / version / "plugin.json"
                entry.manifest = PluginManifest.model_validate_json(manifest_file.read_text(encoding="utf-8"))
            self._save(state)
            self._project_all(state)
        return self.catalogue(project)

    def install(
        self,
        manifest: PluginManifest,
        archive: bytes | None = None,
        *,
        operation: Literal["install", "create", "edit"] = "install",
    ) -> dict[str, Any]:
        if manifest.mcp and manifest.mcp.transport == "builtin":
            raise PluginUnavailable(manifest.id, "builtin_transport_is_reserved")
        with self.lock():
            state = self.state()
            existing = state.entries.get(manifest.id)
            if operation == "create" and existing is not None:
                raise ConflictError("plugin_collision")
            if operation == "edit" and (
                existing is None
                or not existing.installed
                or existing.origin != "created"
                or len(existing.manifest.skills) != 1
                or existing.manifest.mcp is not None
            ):
                raise PluginUnavailable(manifest.id, "not_a_custom_skill")
            if existing and existing.builtin:
                raise ConflictError("plugin_collision")
            if existing and {skill.name for skill in existing.manifest.skills} != {
                skill.name for skill in manifest.skills
            }:
                raise ConflictError("plugin_collision")
            for other_id, other in state.entries.items():
                if other_id != manifest.id:
                    names = {skill.name for skill in other.manifest.skills}
                    if names & {skill.name for skill in manifest.skills}:
                        raise ConflictError("plugin_collision")
            destination = self.root / "packages" / manifest.id / manifest.version
            if destination.exists():
                raise ConflictError("plugin_version_exists")
            destination.parent.mkdir(parents=True, exist_ok=True)
            staging = Path(tempfile.mkdtemp(prefix="install-", dir=self.root))
            try:
                if archive is not None:
                    self._extract(archive, staging)
                for skill in manifest.skills:
                    if not safe_join(staging, skill.path, "SKILL.md").is_file():
                        raise PluginUnavailable(manifest.id, "missing_SKILL.md")
                    metadata = parse_profile_metadata(safe_join(staging, skill.path, "SKILL.md"))
                    if metadata.name != skill.name:
                        raise PluginUnavailable(manifest.id, "skill_name_must_match_manifest")
                    for project_dir in list_project_dirs(self.layout.projects_dir):
                        target = safe_join(project_dir, ".claude/skills", skill.name)
                        if existing is None and target.exists():
                            raise ConflictError("plugin_collision")
                    for relative in skill.workflow_files:
                        if not safe_join(staging, relative).is_file():
                            raise PluginUnavailable(manifest.id, "missing_workflow_file")
                atomic_plugin_json(staging / "plugin.json", manifest.model_dump(mode="json"))
                staging.replace(destination)
            finally:
                if staging.exists():
                    shutil.rmtree(staging)
            entry = existing or PluginEntry(manifest=manifest, enabled=False)
            if operation == "create":
                entry.origin = "created"
            entry.manifest = manifest
            entry.installed = True
            entry.versions = list(dict.fromkeys([*entry.versions, manifest.version]))
            state.entries[manifest.id] = entry
            self._save(state)
            self._project_all(state)
        return self.catalogue()

    @staticmethod
    def _extract(archive: bytes, destination: Path) -> None:
        with zipfile.ZipFile(io.BytesIO(archive)) as package:
            infos = package.infolist()
            if len(infos) > 1000 or sum(item.file_size for item in infos) > 50 * 1024 * 1024:
                raise ValueError("Plugin exceeds 1000 files or 50 MiB unpacked")
            for item in infos:
                if item.flag_bits & 1:
                    raise ValueError("Encrypted archives are not supported")
                if stat.S_ISLNK(item.external_attr >> 16) or "\\" in item.filename or ":" in item.filename:
                    raise ValueError("Symlinks and non-portable paths are not supported")
                target = safe_join(destination, item.filename)
                if item.is_dir():
                    target.mkdir(parents=True, exist_ok=True)
                else:
                    target.parent.mkdir(parents=True, exist_ok=True)
                    with package.open(item) as source, target.open("wb") as output:
                        shutil.copyfileobj(source, output)

    def install_archive(self, archive: bytes) -> dict[str, Any]:
        if len(archive) > 10 * 1024 * 1024:
            raise ValueError("Plugin archive exceeds 10 MiB")
        with zipfile.ZipFile(io.BytesIO(archive)) as package:
            infos = package.infolist()
            if len(infos) > 1000 or sum(item.file_size for item in infos) > 50 * 1024 * 1024:
                raise ValueError("Plugin archive is too large")
            if package.getinfo("plugin.json").file_size > 200_000:
                raise ValueError("Plugin manifest is too large")
            manifest = PluginManifest.model_validate_json(package.read("plugin.json"))
        return self.install(manifest, archive)

    def _project_all(self, state: PluginState) -> None:
        for project in list_project_dirs(self.layout.projects_dir):
            self._project(project, state)
        atomic_plugin_json(self.state_path, state.model_dump(mode="json"))

    def _project(self, project: Path, state: PluginState) -> None:
        for plugin_id, entry in state.entries.items():
            try:
                self._project_entry(project, state, plugin_id, entry)
            except (ApiError, OSError, ValueError):
                logger.exception("Plugin projection failed: plugin=%s project=%s", plugin_id, project.name)
                entry.projection_errors[project.name] = "projection_failed"
            else:
                entry.projection_errors.pop(project.name, None)

    def _project_entry(self, project: Path, state: PluginState, plugin_id: str, entry: PluginEntry) -> None:
        enabled = self.reason(state, plugin_id, project.name, check_projection=False) is None
        for skill in entry.manifest.skills:
            target = plugin_project_path(project, ".claude/skills", skill.name)
            retained = plugin_project_path(project, ".arcreel/disabled-skills", skill.name)
            if target.is_symlink() or retained.is_symlink():
                raise PluginUnavailable(plugin_id, "skill_directory_is_symlink")
            if not enabled:
                if target.exists():
                    if retained.exists():
                        raise ConflictError("plugin_projection_conflict")
                    retained.parent.mkdir(parents=True, exist_ok=True)
                    target.replace(retained)
                continue
            if retained.exists():
                if target.exists():
                    raise ConflictError("plugin_projection_conflict")
                target.parent.mkdir(parents=True, exist_ok=True)
                retained.replace(target)
            if not entry.builtin:
                marker = plugin_project_path(project, ".arcreel/plugin-files", plugin_id, f"{skill.name}.json")
                previous: dict[str, str] = json.loads(marker.read_text(encoding="utf-8")) if marker.is_file() else {}
                current: dict[str, str] = {}
                source = safe_join(self.source(entry), skill.path)
                for file in source.rglob("*"):
                    if not file.is_file():
                        continue
                    relative = file.relative_to(source).as_posix()
                    dest = safe_join(target, relative)
                    content = file.read_bytes()
                    current[relative] = hashlib.sha256(content).hexdigest()
                    if dest.is_file():
                        digest = hashlib.sha256(dest.read_bytes()).hexdigest()
                        if digest != current[relative] and digest != previous.get(relative):
                            continue
                    if not dest.exists() and relative in previous:
                        continue
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    if not dest.is_file() or dest.read_bytes() != content:
                        dest.write_bytes(content)
                for relative, digest in previous.items():
                    dest = safe_join(target, relative)
                    if (
                        relative not in current
                        and dest.is_file()
                        and hashlib.sha256(dest.read_bytes()).hexdigest() == digest
                    ):
                        dest.unlink()
                atomic_plugin_json(marker, current)

    def sync_profile(self, project: Path, sync: Callable[[], Any]) -> Any:
        with self.lock():
            state = self.state()
            # Restore retained files before manifest decisions; hide again even if sync fails.
            for entry in state.entries.values():
                if not entry.builtin:
                    for skill in entry.manifest.skills:
                        target = plugin_project_path(project, ".claude/skills", skill.name)
                        retained = plugin_project_path(project, ".arcreel/disabled-skills", skill.name)
                        if target.exists() and not retained.exists():
                            retained.parent.mkdir(parents=True, exist_ok=True)
                            target.replace(retained)
                    continue
                for skill in entry.manifest.skills:
                    retained = plugin_project_path(project, ".arcreel/disabled-skills", skill.name)
                    target = plugin_project_path(project, ".claude/skills", skill.name)
                    if retained.exists():
                        if target.exists():
                            raise ConflictError("plugin_projection_conflict")
                        target.parent.mkdir(parents=True, exist_ok=True)
                        retained.replace(target)
            try:
                return sync()
            finally:
                self._project(project, state)
                atomic_plugin_json(self.state_path, state.model_dump(mode="json"))

    def snapshot(self, project: Path, consumer: str = "agent") -> dict[str, Any]:
        with self.lock():
            return self._snapshot(project, consumer)

    def _snapshot(self, project: Path, consumer: str) -> dict[str, Any]:
        state = self.state()
        items = []
        for plugin_id, entry in state.entries.items():
            if self.reason(state, plugin_id, project.name, consumer):
                continue
            files = {}
            for skill in entry.manifest.skills:
                directory = plugin_project_path(project, ".claude/skills", skill.name)
                if directory.is_dir():
                    files.update(
                        {
                            f"{skill.name}/{file.relative_to(directory).as_posix()}": hashlib.sha256(
                                file.read_bytes()
                            ).hexdigest()
                            for file in directory.rglob("*")
                            if file.is_file()
                        }
                    )
            items.append(
                {
                    "id": plugin_id,
                    "version": entry.manifest.version,
                    "files": files,
                    "manifest_digest": hashlib.sha256(entry.manifest.model_dump_json().encode()).hexdigest(),
                }
            )
        result = {"revision": state.revision, "consumer": consumer, "plugins": items}
        return {**result, "digest": hashlib.sha256(json.dumps(result, sort_keys=True).encode()).hexdigest()}


def require_skill(project: Path, skill_name: str, consumer: str = "workflow") -> None:
    registry = PluginRegistry(DataRootLayout.for_project_dir(project))
    state = registry.state()
    for plugin_id, entry in state.entries.items():
        if any(skill.name == skill_name for skill in entry.manifest.skills):
            reason = registry.reason(state, plugin_id, project.name, consumer)
            if reason:
                raise PluginUnavailable(plugin_id, reason)
            return
    raise PluginUnavailable(skill_name, "skill_not_registered")
