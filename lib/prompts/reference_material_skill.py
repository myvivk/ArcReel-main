"""参考素材出图写作 skill 的项目级选择与读取。

项目在 ``.claude/skills/generate-storyboard/references/`` 保存默认出图规则
（``writing-rules.md``）与可选的模型专用规则；``skill-models.json`` 按项目当前视频模型
**二选一**加载：命中专用规则只加载专用文件，没有匹配时只加载默认文件。两份规则各自独立，
互不拼接。每次出图前逐字读取，修改后下一次立即生效。文件缺失时从内置 profile 的同名文件
播种一次，运行期不再回读 profile 版本。
"""

from __future__ import annotations

import contextlib
import json
import logging
import os
import tempfile
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

from lib.agent.agent_profile import agent_profile_dir
from lib.infra.path_safety import PathTraversalError, safe_join
from lib.prompts.prompt_authoring_skill import normalize_model_name, strip_frontmatter

#: 项目内默认出图规则的相对路径。
SKILL_REL_PATH = ".claude/skills/generate-storyboard/references/writing-rules.md"

#: 模型 → 专用出图规则的清单。服务端按项目当前视频模型选择；没有匹配项（或清单缺失/
#: 损坏）时回退 ``SKILL_REL_PATH``。
MODEL_SKILL_MANIFEST_REL_PATH = ".claude/skills/generate-storyboard/references/skill-models.json"

_MODEL_SKILLS_REL_DIR = ".claude/skills/generate-storyboard/references"

MAX_SKILL_CHARS = 200_000

logger = logging.getLogger(__name__)


class ReferenceMaterialSkillError(RuntimeError):
    """项目 skill 不可用（缺失、为空或读取失败）。"""


@dataclass(frozen=True, slots=True)
class ReferenceMaterialSkillSelection:
    """一次出图实际使用的 skill：模型专用规则或默认规则。"""

    rel_path: str
    rule_id: str | None = None
    label: str | None = None
    source: str = "default"


def _atomic_write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=path.name + ".", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp_name, path)
    except BaseException:
        with contextlib.suppress(OSError):
            os.unlink(tmp_name)
        raise


def _read_text(path: Path) -> str:
    try:
        raw = path.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError) as exc:
        raise ReferenceMaterialSkillError(f"读取参考素材写作 skill 失败：{path}：{exc}") from exc
    text = strip_frontmatter(raw).strip()
    if not text:
        raise ReferenceMaterialSkillError(f"参考素材写作 skill 为空：{path}")
    if len(text) > MAX_SKILL_CHARS:
        raise ReferenceMaterialSkillError(f"参考素材写作 skill 超过 {MAX_SKILL_CHARS} 字（{len(text)} 字）：{path}")
    return text


def _read_skill_file(project_dir: Path, rel_path: str) -> str:
    """读取项目内的一份 skill；缺失时从内置 profile 的同名文件播种一次。"""

    path = safe_join(project_dir, rel_path)
    try:
        if not path.is_file():
            default = safe_join(agent_profile_dir(), rel_path)
            if not default.is_file():
                raise ReferenceMaterialSkillError(f"项目与内置 profile 都没有参考素材写作 skill：{path}")
            _atomic_write(path, default.read_text(encoding="utf-8-sig"))
    except ReferenceMaterialSkillError:
        raise
    except (OSError, UnicodeError) as exc:
        raise ReferenceMaterialSkillError(f"初始化参考素材写作 skill 失败：{path}：{exc}") from exc
    return _read_text(path)


def _string_list(value: object) -> list[str]:
    if not isinstance(value, list):
        return []
    return [item for item in value if isinstance(item, str) and item.strip()]


def _load_model_skill_rules(project_dir: Path) -> list[Mapping[str, object]]:
    """读取模型 skill 清单；缺失时可从 profile 播种，损坏时回退空清单。"""

    path = safe_join(project_dir, MODEL_SKILL_MANIFEST_REL_PATH)
    try:
        if not path.is_file():
            default = safe_join(agent_profile_dir(), MODEL_SKILL_MANIFEST_REL_PATH)
            if not default.is_file():
                return []
            _atomic_write(path, default.read_text(encoding="utf-8-sig"))
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        logger.warning("读取参考素材模型 skill 清单失败，回退默认 skill：%s：%s", path, exc)
        return []
    if not isinstance(data, dict):
        return []
    rules = data.get("rules")
    if not isinstance(rules, list):
        return []
    return [rule for rule in rules if isinstance(rule, Mapping)]


def _rule_matches(rule: Mapping[str, object], provider_id: str, model_id: str) -> bool:
    """清单项是否匹配当前视频模型；模型名做归一化比较，供应商可选。"""

    providers = _string_list(rule.get("providers"))
    if providers:
        provider_key = normalize_model_name(provider_id)
        if not provider_key or provider_key not in {normalize_model_name(item) for item in providers}:
            return False
    model_key = normalize_model_name(model_id)
    if not model_key:
        return False
    models = {normalize_model_name(item) for item in _string_list(rule.get("models"))}
    if model_key in models:
        return True
    prefixes = [normalize_model_name(item) for item in _string_list(rule.get("model_prefixes"))]
    return any(prefix and model_key.startswith(prefix) for prefix in prefixes)


def _rule_rel_path(project_dir: Path, rule: Mapping[str, object]) -> str | None:
    file_name = rule.get("file")
    if not isinstance(file_name, str) or not file_name.strip():
        return None
    rel_path = f"{_MODEL_SKILLS_REL_DIR}/{file_name.strip().replace('\\', '/')}"
    try:
        safe_join(project_dir, rel_path)
    except (PathTraversalError, TypeError):
        logger.warning("参考素材模型 skill 路径越界，已跳过：%r", rel_path)
        return None
    return rel_path


def _rule_label(rule: Mapping[str, object]) -> str | None:
    label = rule.get("label")
    return label.strip() if isinstance(label, str) and label.strip() else None


def select_reference_material_skill(
    project_dir: Path,
    *,
    provider_id: str | None = None,
    model_id: str | None = None,
) -> ReferenceMaterialSkillSelection:
    """按当前视频模型选择参考素材出图 skill；没有匹配项时返回默认 skill。"""

    for rule in _load_model_skill_rules(project_dir):
        if not _rule_matches(rule, provider_id or "", model_id or ""):
            continue
        rel_path = _rule_rel_path(project_dir, rule)
        if rel_path is None:
            continue
        rule_id = rule.get("id")
        return ReferenceMaterialSkillSelection(
            rel_path=rel_path,
            rule_id=rule_id.strip() if isinstance(rule_id, str) and rule_id.strip() else None,
            label=_rule_label(rule),
            source="model",
        )
    return ReferenceMaterialSkillSelection(rel_path=SKILL_REL_PATH)


def read_reference_material_skill_for_model(
    project_dir: Path,
    *,
    provider_id: str | None = None,
    model_id: str | None = None,
) -> tuple[str, ReferenceMaterialSkillSelection]:
    """读取当前模型实际选中的那一份 skill 原文。

    命中专用规则时只读专用文件，否则只读默认文件；两份规则不会拼在一起。专用文件缺失
    时回退默认文件并保留命中结果，便于调用方判断实际使用的文件。
    """

    selection = select_reference_material_skill(project_dir, provider_id=provider_id, model_id=model_id)
    if selection.source == "model":
        try:
            return _read_skill_file(project_dir, selection.rel_path), selection
        except ReferenceMaterialSkillError as exc:
            logger.warning("模型专用参考素材 skill 不可用，回退默认 skill：%s", exc)
    return _read_skill_file(project_dir, SKILL_REL_PATH), ReferenceMaterialSkillSelection(rel_path=SKILL_REL_PATH)


__all__ = [
    "MAX_SKILL_CHARS",
    "MODEL_SKILL_MANIFEST_REL_PATH",
    "SKILL_REL_PATH",
    "ReferenceMaterialSkillError",
    "ReferenceMaterialSkillSelection",
    "read_reference_material_skill_for_model",
    "select_reference_material_skill",
]
