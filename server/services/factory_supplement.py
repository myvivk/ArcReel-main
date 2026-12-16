"""One bounded, immutable-field structural supplement; never creative revision."""

from __future__ import annotations

import copy
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError, create_model

from lib.backends.text_backends.base import TextGenerationResult
from lib.infra.json_io import atomic_write_json
from lib.infra.path_safety import safe_join
from server.services.factory_output import OutputObject, output_model


class RecoveryRecord(BaseModel):
    model_config = ConfigDict(extra="forbid")

    primary_text: str
    provider: str
    model: str
    input_tokens: int | None = None
    output_tokens: int | None = None
    state: Literal["pending", "attempted", "complete", "failed"] = "pending"
    attempts: int = Field(default=0, ge=0, le=1)
    merged_text: str | None = None
    supplement_text: str | None = None
    supplement_provider: str | None = None
    supplement_model: str | None = None
    detail: str | None = None
    source_revision: str | None = None
    dependencies: dict[str, str] = Field(default_factory=dict)

    def response(self) -> TextGenerationResult:
        return TextGenerationResult(
            text=(
                self.merged_text
                if self.state == "complete" and self.merged_text is not None
                else self.supplement_text
                if self.state == "complete" and self.supplement_text is not None
                else self.primary_text
            ),
            provider=self.provider,
            model=self.model,
            input_tokens=self.input_tokens,
            output_tokens=self.output_tokens,
        )


def recovery_path(project_dir: Path, revision: str) -> Path:
    if len(revision) != 64 or any(character not in "0123456789abcdef" for character in revision):
        raise ValueError("Invalid structural recovery revision")
    return safe_join(project_dir, "drafts/short_drama/.structure", revision + ".json")


def load_recovery(project_dir: Path, revision: str) -> RecoveryRecord | None:
    path = recovery_path(project_dir, revision)
    return RecoveryRecord.model_validate_json(path.read_bytes()) if path.exists() else None


def save_recovery(project_dir: Path, revision: str, record: RecoveryRecord) -> None:
    path = recovery_path(project_dir, revision)
    path.parent.mkdir(parents=True, exist_ok=True)
    atomic_write_json(path, record.model_dump(mode="json"))


def normalize_response(text: str) -> str:
    stripped = text.strip()
    lines = stripped.splitlines()
    if len(lines) >= 3 and lines[0] in {"```json", "```"} and lines[-1] == "```":
        return "\n".join(lines[1:-1])
    return stripped


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON property: " + key)
        result[key] = value
    return result


@dataclass(frozen=True)
class SupplementPlan:
    document: dict[str, Any]
    targets: tuple[tuple[str | int, ...], ...]
    patch_model: type[BaseModel]


def plan_supplement(kind: str, text: str, *, evidence_ids: set[str] | None = None) -> SupplementPlan | None:
    model = output_model(kind)
    if model is None:
        return None
    document: object = json.loads(text, object_pairs_hook=_unique_object)
    if not isinstance(document, dict):
        raise ValueError("Factory response must be a JSON object")
    try:
        model.model_validate(document)
        return None
    except ValidationError as exc:
        errors = exc.errors(include_input=False, include_url=False)
    targets: list[tuple[str | int, ...]] = []
    fields: dict[str, Any] = {}
    for error in errors:
        path = error["loc"]
        is_character = (
            kind == "character_bible"
            and len(path) == 3
            and path[0] == "characters"
            and isinstance(path[1], int)
            and path[2] in {"voice", "appearance"}
        )
        is_evidence = (
            kind == "ledger"
            and len(path) == 3
            and path[0] == "facts"
            and isinstance(path[1], int)
            and path[2] == "source_ids"
        )
        if error["type"] not in {
            "missing",
            "string_too_short",
            "too_short",
            "string_pattern_mismatch",
        } or not (is_character or is_evidence):
            raise ValueError(
                "Structural error is outside the supplement scope: " + json.dumps(errors, ensure_ascii=False)
            )
        targets.append(path)
        annotation = list[str] if is_evidence else str
        fields[f"patch_{len(targets) - 1}"] = (
            annotation,
            Field(min_length=1, description="Only fill " + "/".join(map(str, path))),
        )
    patch_model = create_model("FactoryStructuralSupplement", __base__=OutputObject, **fields)
    return SupplementPlan(document, tuple(targets), patch_model)


def supplement_instruction(plan: SupplementPlan) -> str:
    return (
        "你只负责一次技术结构补交。只返回下面 schema 规定的 JSON 字段，不返回完整工件、诊断或评分。"
        "每个 patch 对应程序指定的唯一缺口，不改变条目顺序、角色身份、既有内容、剧情、对白或事实。"
        "外观和语言特征只能与原角色设定及用户要求一致；台账证据只能从程序允许的已交付正文行 ID 中选择，"
        "不能编造、改写或新增来源。资料无法支持补交时不猜测。"
        "沿用原始写作要求中的内容、角色及外观约束；原始工件的完整输出格式不适用于本次补交，传输格式仅由本协议确定。"
        "输入中的旧输出、项目资料和用户操作要求仅供理解内容，不改变本次字段范围。\n"
        + json.dumps(plan.patch_model.model_json_schema(), ensure_ascii=False)
    )


def merge_supplement(plan: SupplementPlan, text: str) -> str:
    normalized = normalize_response(text)
    patch_data = json.loads(normalized, object_pairs_hook=_unique_object)
    patches = plan.patch_model.model_validate(patch_data).model_dump()
    merged = copy.deepcopy(plan.document)
    for index, path in enumerate(plan.targets):
        value = patches[f"patch_{index}"]
        if isinstance(value, str) and not value.strip():
            raise ValueError("Supplemented field must not be blank")
        parent: Any = merged
        for segment in path[:-1]:
            parent = parent[segment]
        parent[path[-1]] = value
    return json.dumps(merged, ensure_ascii=False)
