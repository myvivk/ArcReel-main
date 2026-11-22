"""分镜提示词编写 skill 的项目级读写。

每个项目在 ``.claude/skills/generate-script/references/`` 保存默认写作规则
（``writing-rules.md``）与可选的模型专用规则；``skill-models.json`` 按项目当前视频模型
**二选一**加载：命中专用规则只加载专用文件，没有匹配时只加载默认文件。两份规则各自独立，
互不拼接。每次编写前逐字读取，修改后下一次立即生效。文件缺失时从内置 profile 的同名文件
播种一次，运行期不再回读 profile 版本。
"""

from __future__ import annotations

import contextlib
import json
import logging
import os
import re
import tempfile
import unicodedata
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

from lib.agent.agent_profile import agent_profile_dir
from lib.infra.path_safety import PathTraversalError, safe_join

#: 项目内默认 skill 的相对路径。与 agent profile 的物化路径保持一致。
SKILL_REL_PATH = ".claude/skills/generate-script/references/writing-rules.md"

#: 模型 → 专用 skill 的清单。服务端按项目当前视频模型选择对应规则；
#: 没有匹配项（或清单缺失/损坏）时回退 ``SKILL_REL_PATH``。
MODEL_SKILL_MANIFEST_REL_PATH = ".claude/skills/generate-script/references/skill-models.json"

_MODEL_SKILLS_REL_DIR = ".claude/skills/generate-script/references"

MAX_SKILL_CHARS = 200_000

logger = logging.getLogger(__name__)


class PromptAuthoringSkillError(RuntimeError):
    """项目 skill 不可用（缺失、为空或读取失败）。"""


class PromptAuthoringSkillMissing(PromptAuthoringSkillError):
    """项目与内置 profile 都没有 skill 文件。"""


class PromptAuthoringSkillEmpty(PromptAuthoringSkillError):
    """skill 文件存在但没有可用的写作规则。"""


@dataclass(frozen=True, slots=True)
class PromptAuthoringSkillSelection:
    """一次编写实际使用的 skill：模型专用规则或默认规则。"""

    rel_path: str
    rule_id: str | None = None
    source: str = "default"


@dataclass(frozen=True, slots=True)
class PromptAuthoringSkillFile:
    """项目内的一份分镜提示词 skill 文件，供设置页分别列出和编辑。"""

    id: str
    label: str
    rel_path: str
    active: bool
    model_aliases: tuple[str, ...] = ()


def normalize_model_name(value: object) -> str:
    """模型名归一化：全角/半角、大小写、空格/下划线/连字符差异都不影响匹配。"""

    if not isinstance(value, str):
        return ""
    text = unicodedata.normalize("NFKC", value).casefold()
    text = re.sub(r"[\s_—–－]+", "-", text)
    return re.sub(r"-{2,}", "-", text).strip("-")


def skill_path(project_dir: Path) -> Path:
    """项目 skill 的绝对路径；``safe_join`` 拒绝越界路径。"""

    return safe_join(project_dir, SKILL_REL_PATH)


def default_skill_path() -> Path:
    """内置 profile 里的默认 skill 路径。"""

    return safe_join(agent_profile_dir(), SKILL_REL_PATH)


def strip_frontmatter(text: str) -> str:
    """去掉 SKILL.md 形式的 YAML frontmatter；写作规则文件通常没有 frontmatter。"""

    if text.startswith("﻿"):
        text = text.lstrip("﻿")
    lines = text.splitlines(keepends=True)
    if not lines or lines[0].strip() != "---":
        return text
    for index in range(1, len(lines)):
        if lines[index].strip() == "---":
            return "".join(lines[index + 1 :]).lstrip("\r\n")
    return text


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
        raise PromptAuthoringSkillError(f"读取分镜提示词编写 skill 失败：{path}：{exc}") from exc
    text = strip_frontmatter(raw).strip()
    if not text:
        raise PromptAuthoringSkillEmpty(f"分镜提示词编写 skill 为空：{path}")
    if len(text) > MAX_SKILL_CHARS:
        raise PromptAuthoringSkillError(
            f"分镜提示词编写 skill 超过 {MAX_SKILL_CHARS} 字（{len(text)} 字）：{path}"
        )
    return text


def read_default_prompt_authoring_skill() -> str | None:
    """读取内置 profile 的默认 skill；没有时返回 ``None``。"""

    return read_default_prompt_authoring_skill_at(SKILL_REL_PATH)


def read_default_prompt_authoring_skill_at(rel_path: str) -> str | None:
    """读取内置 profile 里指定相对路径的 skill；没有时返回 ``None``。"""

    path = safe_join(agent_profile_dir(), rel_path)
    if not path.is_file():
        return None
    return _read_text(path)


def _read_skill_file(project_dir: Path, rel_path: str, *, seed: bool) -> str:
    """读取项目内的一份 skill；缺失时从内置 profile 的同名文件播种一次。"""

    path = safe_join(project_dir, rel_path)
    try:
        if not path.is_file():
            if not seed:
                raise PromptAuthoringSkillMissing(f"项目还没有配置分镜提示词编写 skill：{path}")
            default = safe_join(agent_profile_dir(), rel_path)
            if not default.is_file():
                raise PromptAuthoringSkillMissing(
                    f"项目与内置 profile 都没有分镜提示词编写 skill；请创建 {path}"
                )
            _atomic_write(path, default.read_text(encoding="utf-8-sig"))
    except PromptAuthoringSkillError:
        raise
    except (OSError, UnicodeError) as exc:
        raise PromptAuthoringSkillError(f"初始化分镜提示词编写 skill 失败：{path}：{exc}") from exc
    return _read_text(path)


def read_prompt_authoring_skill(project_dir: Path, *, seed: bool = True) -> str:
    """读取项目的默认 skill；缺失时从内置 profile 播种一次。"""

    return _read_skill_file(project_dir, SKILL_REL_PATH, seed=seed)


def manifest_path(project_dir: Path) -> Path:
    """项目内模型 skill 清单的绝对路径。"""

    return safe_join(project_dir, MODEL_SKILL_MANIFEST_REL_PATH)


def default_manifest_path() -> Path:
    """内置 profile 里模型 skill 清单的路径。"""

    return safe_join(agent_profile_dir(), MODEL_SKILL_MANIFEST_REL_PATH)


def _string_list(value: object) -> list[str]:
    if not isinstance(value, list):
        return []
    return [item for item in value if isinstance(item, str) and item.strip()]


def _load_model_skill_rules(project_dir: Path, *, seed: bool) -> list[Mapping[str, object]]:
    """读取模型 skill 清单；缺失时可从 profile 播种，损坏时回退空清单。"""

    path = manifest_path(project_dir)
    try:
        if not path.is_file():
            if not seed:
                return []
            default = default_manifest_path()
            if not default.is_file():
                return []
            _atomic_write(path, default.read_text(encoding="utf-8-sig"))
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        logger.warning("读取分镜提示词模型 skill 清单失败，回退默认 skill：%s：%s", path, exc)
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
    """清单项指向的文件相对路径；非法/越界项返回 ``None``。"""

    file_name = rule.get("file")
    if not isinstance(file_name, str) or not file_name.strip():
        return None
    rel_path = f"{_MODEL_SKILLS_REL_DIR}/{file_name.strip().replace('\\', '/')}"
    try:
        safe_join(project_dir, rel_path)
    except (PathTraversalError, TypeError):
        logger.warning("分镜提示词模型 skill 路径越界，已跳过：%r", rel_path)
        return None
    return rel_path


def _rule_id(rule: Mapping[str, object]) -> str | None:
    rule_id = rule.get("id")
    return rule_id.strip() if isinstance(rule_id, str) and rule_id.strip() else None


def _rule_label(rule: Mapping[str, object]) -> str:
    label = rule.get("label")
    if isinstance(label, str) and label.strip():
        return label.strip()
    models = _string_list(rule.get("models"))
    if models:
        return f"{models[0]} 专用"
    file_name = rule.get("file")
    return str(file_name) if isinstance(file_name, str) and file_name.strip() else "模型专用规则"


def select_prompt_authoring_skill(
    project_dir: Path,
    *,
    provider_id: str | None = None,
    model_id: str | None = None,
    seed: bool = True,
) -> PromptAuthoringSkillSelection:
    """按当前视频模型选择项目内的写作 skill；没有匹配项时返回默认 skill。

    清单由项目自己维护（``skill-models.json``），服务端只按 ``provider/model`` 做匹配。
    模型名别名、全半角、空格/连字符差异由 :func:`normalize_model_name` 吸收；清单项
    路径越界或文件缺失时不会让生成失败——越界项跳过，文件缺失时由调用方回退默认。
    """

    for rule in _load_model_skill_rules(project_dir, seed=seed):
        if not _rule_matches(rule, provider_id or "", model_id or ""):
            continue
        rel_path = _rule_rel_path(project_dir, rule)
        if rel_path is None:
            continue
        return PromptAuthoringSkillSelection(
            rel_path=rel_path,
            rule_id=_rule_id(rule),
            source="model",
        )
    return PromptAuthoringSkillSelection(rel_path=SKILL_REL_PATH)


def list_prompt_authoring_skill_files(
    project_dir: Path,
    *,
    provider_id: str | None = None,
    model_id: str | None = None,
    seed: bool = True,
) -> list[PromptAuthoringSkillFile]:
    """列出项目内的默认规则与全部模型专用规则，并标出当前模型实际使用的那一份。

    默认规则固定排第一；清单项按声明顺序排列，同一文件只列一次。设置页据此分别编辑
    每一份 skill，而不是只看到当前模型选中的那一份。
    """

    selection = select_prompt_authoring_skill(
        project_dir, provider_id=provider_id, model_id=model_id, seed=seed
    )
    files = [
        PromptAuthoringSkillFile(
            id="default",
            label="",
            rel_path=SKILL_REL_PATH,
            active=selection.rel_path == SKILL_REL_PATH,
        )
    ]
    seen = {SKILL_REL_PATH}
    for index, rule in enumerate(_load_model_skill_rules(project_dir, seed=seed), start=1):
        rel_path = _rule_rel_path(project_dir, rule)
        if rel_path is None or rel_path in seen:
            continue
        seen.add(rel_path)
        files.append(
            PromptAuthoringSkillFile(
                id=_rule_id(rule) or f"rule-{index}",
                label=_rule_label(rule),
                rel_path=rel_path,
                active=selection.rel_path == rel_path,
                model_aliases=tuple(_string_list(rule.get("models"))),
            )
        )
    return files


def find_prompt_authoring_skill_file(
    project_dir: Path,
    skill_id: str,
    *,
    provider_id: str | None = None,
    model_id: str | None = None,
    seed: bool = True,
) -> PromptAuthoringSkillFile:
    """按 id 找一份 skill；找不到时抛 :class:`PromptAuthoringSkillError`。"""

    for entry in list_prompt_authoring_skill_files(
        project_dir, provider_id=provider_id, model_id=model_id, seed=seed
    ):
        if entry.id == skill_id:
            return entry
    raise PromptAuthoringSkillError(f"未知的分镜提示词 skill：{skill_id}")


def read_prompt_authoring_skill_file(
    project_dir: Path,
    entry: PromptAuthoringSkillFile,
    *,
    seed: bool = True,
) -> str:
    """读取一份 skill 文件的原文；缺失时从内置 profile 的同名文件播种。"""

    return _read_skill_file(project_dir, entry.rel_path, seed=seed)


def prompt_authoring_skill_customized(
    project_dir: Path,
    rel_path: str,
    *,
    seed: bool = True,
) -> bool:
    """项目内这份 skill 是否与内置 profile 版本不同。"""

    try:
        current = _read_skill_file(project_dir, rel_path, seed=seed)
    except PromptAuthoringSkillError:
        return False
    default = read_default_prompt_authoring_skill_at(rel_path)
    return default is not None and current.strip() != default.strip()


def read_prompt_authoring_skill_file_for_model(
    project_dir: Path,
    *,
    provider_id: str | None = None,
    model_id: str | None = None,
    seed: bool = True,
) -> tuple[str, PromptAuthoringSkillSelection]:
    """读取当前模型实际选中的那一份 skill 原文。

    命中专用规则时只读专用文件，否则只读默认文件；两份规则不会拼在一起。
    """

    selection = select_prompt_authoring_skill(
        project_dir, provider_id=provider_id, model_id=model_id, seed=seed
    )
    if selection.source == "model":
        try:
            return _read_skill_file(project_dir, selection.rel_path, seed=seed), selection
        except PromptAuthoringSkillMissing as exc:
            logger.warning("模型专用分镜提示词 skill 不可用，回退默认 skill：%s", exc)
    return _read_skill_file(project_dir, SKILL_REL_PATH, seed=seed), selection


def read_prompt_authoring_skill_for_model(
    project_dir: Path,
    *,
    provider_id: str | None = None,
    model_id: str | None = None,
    seed: bool = True,
) -> str:
    """按当前视频模型读取写作规则：命中专用规则只返回专用文件，否则只返回默认文件。

    两份规则是并列关系，不拼接、互不覆盖。每次编写前都重新选择、重新读盘：切换项目
    模型后下一次编写立即生效，不需要重启。
    """

    selection = select_prompt_authoring_skill(
        project_dir, provider_id=provider_id, model_id=model_id, seed=seed
    )
    if selection.source == "model":
        try:
            return _read_skill_file(project_dir, selection.rel_path, seed=seed)
        except PromptAuthoringSkillMissing as exc:
            logger.warning("模型专用分镜提示词 skill 不可用，回退默认 skill：%s", exc)
    return _read_skill_file(project_dir, SKILL_REL_PATH, seed=seed)


def save_prompt_authoring_skill(
    project_dir: Path, text: str, *, rel_path: str = SKILL_REL_PATH
) -> str:
    """保存项目 skill；内容为空或超长时拒绝。

    ``rel_path`` 缺省写默认 skill；设置页按当前视频模型保存时传入模型专用 skill 的路径。
    """

    cleaned = strip_frontmatter(text.strip()).strip()
    if not cleaned:
        raise PromptAuthoringSkillEmpty("分镜提示词编写 skill 不能为空")
    if len(cleaned) > MAX_SKILL_CHARS:
        raise PromptAuthoringSkillError(
            f"分镜提示词编写 skill 超过 {MAX_SKILL_CHARS} 字（{len(cleaned)} 字）"
        )
    path = safe_join(project_dir, rel_path)
    try:
        _atomic_write(path, cleaned + "\n")
    except OSError as exc:
        raise PromptAuthoringSkillError(f"保存分镜提示词编写 skill 失败：{path}：{exc}") from exc
    return cleaned


__all__ = [
    "MAX_SKILL_CHARS",
    "MODEL_SKILL_MANIFEST_REL_PATH",
    "SKILL_REL_PATH",
    "PromptAuthoringSkillEmpty",
    "PromptAuthoringSkillError",
    "PromptAuthoringSkillFile",
    "PromptAuthoringSkillMissing",
    "PromptAuthoringSkillSelection",
    "default_manifest_path",
    "default_skill_path",
    "find_prompt_authoring_skill_file",
    "list_prompt_authoring_skill_files",
    "manifest_path",
    "normalize_model_name",
    "prompt_authoring_skill_customized",
    "read_default_prompt_authoring_skill",
    "read_default_prompt_authoring_skill_at",
    "read_prompt_authoring_skill",
    "read_prompt_authoring_skill_file",
    "read_prompt_authoring_skill_file_for_model",
    "read_prompt_authoring_skill_for_model",
    "save_prompt_authoring_skill",
    "select_prompt_authoring_skill",
    "skill_path",
    "strip_frontmatter",
]
