"""Durable factory generation receipts and technical handoff checks."""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any

from pydantic import BaseModel, ConfigDict

from lib.infra.json_io import atomic_write_json
from lib.infra.path_safety import safe_join
from lib.short_drama_ingest import ShortDramaArtifactError, read_draft_artifact, save_draft_artifact


class FactoryReceipt(BaseModel):
    model_config = ConfigDict(extra="forbid")

    input_revision: str
    path: str
    output_revision: str
    plan_revision: str | None = None
    source_revision: str | None = None
    dependencies: dict[str, str] = {}
    result: dict[str, Any]


def source_revision(project_dir: Path, path: str) -> str | None:
    target = safe_join(project_dir, "source/short_drama", path)
    return hashlib.sha256(target.read_bytes()).hexdigest() if target.exists() else None


def _receipt_path(project_dir: Path, key: str) -> Path:
    if len(key) != 64 or any(character not in "0123456789abcdef" for character in key):
        raise ShortDramaArtifactError("Invalid factory receipt revision")
    return safe_join(project_dir, "drafts/short_drama/.execution", key + ".json")


def load_receipt(project_dir: Path, key: str) -> FactoryReceipt | None:
    path = _receipt_path(project_dir, key)
    if not path.exists():
        return None
    try:
        return FactoryReceipt.model_validate_json(path.read_bytes())
    except (OSError, ValueError) as exc:
        raise ShortDramaArtifactError("Factory execution receipt is unreadable") from exc


def resume_generation(project_dir: Path, input_revision: str) -> dict[str, Any] | None:
    receipt = load_receipt(project_dir, input_revision)
    if receipt is None:
        return None
    raw = read_draft_artifact(project_dir, receipt.path)
    if hashlib.sha256(raw).hexdigest() != receipt.output_revision:
        raise ShortDramaArtifactError("Saved factory draft changed; refusing automatic regeneration")
    current = source_revision(project_dir, receipt.path)
    if current not in {receipt.source_revision, receipt.output_revision}:
        raise ShortDramaArtifactError("Stored artifact changed since generation")
    _validate_dependencies(project_dir, receipt)
    return {**receipt.result, "resumed": True}


def _validate_dependencies(project_dir: Path, receipt: FactoryReceipt) -> None:
    for relative, revision in receipt.dependencies.items():
        path = safe_join(project_dir, relative)
        current = hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None
        own_source = relative == "source/short_drama/" + receipt.path
        if current != revision and not (own_source and current == receipt.output_revision):
            raise ShortDramaArtifactError("Factory input changed since generation: " + relative)


def save_generation(project_dir: Path, raw: bytes, receipt: FactoryReceipt) -> None:
    # Persist the recovery pointer first: an interrupted save must refuse a
    # missing/mismatched draft rather than silently call the model again.
    data = receipt.model_dump(mode="json")
    for key in (receipt.output_revision, receipt.input_revision):
        path = _receipt_path(project_dir, key)
        path.parent.mkdir(parents=True, exist_ok=True)
        atomic_write_json(path, data)
    save_draft_artifact(project_dir, receipt.path, raw)


def validate_generated_handoff(project_dir: Path, payload: list[tuple[str, bytes]]) -> dict[str, str | None]:
    """Check generation identity, sole plan and source versions, never quality."""
    submitted = {path: hashlib.sha256(raw).hexdigest() for path, raw in payload}
    expected: dict[str, str | None] = {}
    for path, raw in payload:
        revision = hashlib.sha256(raw).hexdigest()
        receipt = load_receipt(project_dir, revision)
        if receipt is None or receipt.path != path or receipt.output_revision != revision:
            raise ShortDramaArtifactError("Generated artifact receipt is missing or mismatched: " + path)
        _validate_dependencies(project_dir, receipt)
        if receipt.plan_revision is not None:
            plan_path = path.replace("episodes/episode_", "episode-plan/episode_").replace(".md", ".plan.md")
            if submitted.get(plan_path) != receipt.plan_revision:
                raise ShortDramaArtifactError("Submitted plan differs from the sole plan used for writing: " + path)
        current = source_revision(project_dir, path)
        if current not in {receipt.source_revision, revision}:
            raise ShortDramaArtifactError("Stored artifact changed since generation: " + path)
        expected[path] = current
    return expected
