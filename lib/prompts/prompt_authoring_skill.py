"""项目分镜写作统一读取 writing-rules.md，模型能力由目标模型事实提供。"""

from __future__ import annotations

import contextlib
import os
import re
import tempfile
import unicodedata
from dataclasses import dataclass
from pathlib import Path

from lib.agent.agent_profile import agent_profile_dir
from lib.infra.path_safety import safe_join
from lib.infra.run_trace import record_skill_load
from lib.plugins.input_scope import plugin_input_scope
from lib.plugins.registry import require_skill

#: 项目内默认 skill 的相对路径。与 agent profile 的物化路径保持一致。
SKILL_REL_PATH = ".claude/skills/generate-script/references/writing-rules.md"

#: 历史清单路径，仅保留兼容导出；写作入口不再读取。
MODEL_SKILL_MANIFEST_REL_PATH = ".claude/skills/generate-script/references/skill-models.json"

MAX_SKILL_CHARS = 200_000


class PromptAuthoringSkillError(RuntimeError):
    """项目 skill 不可用（缺失、为空或读取失败）。"""


class PromptAuthoringSkillMissing(PromptAuthoringSkillError):
    """项目与内置 profile 都没有 skill 文件。"""


class PromptAuthoringSkillEmpty(PromptAuthoringSkillError):
    """skill 文件存在但没有可用的写作规则。"""


@dataclass(frozen=True, slots=True)
class PromptAuthoringSkillSelection:
    """一次编写实际使用的统一项目规则。"""

    rel_path: str
    rule_id: str | None = None
    source: str = "default"


@dataclass(frozen=True, slots=True)
class PromptAuthoringSkillFile:
    """设置页列出的统一项目写作规则。"""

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
        raise PromptAuthoringSkillError(f"分镜提示词编写 skill 超过 {MAX_SKILL_CHARS} 字（{len(text)} 字）：{path}")
    record_skill_load(str(path), text)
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
    with plugin_input_scope(project_dir):
        require_skill(project_dir, "generate-script")
        path = safe_join(project_dir, rel_path)
        try:
            if not path.is_file():
                if not seed:
                    raise PromptAuthoringSkillMissing(f"项目还没有配置分镜提示词编写 skill：{path}")
                default = safe_join(agent_profile_dir(), rel_path)
                if not default.is_file():
                    raise PromptAuthoringSkillMissing(f"项目与内置 profile 都没有分镜提示词编写 skill；请创建 {path}")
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


def select_prompt_authoring_skill(
    project_dir: Path,
    *,
    provider_id: str | None = None,
    model_id: str | None = None,
    seed: bool = True,
) -> PromptAuthoringSkillSelection:
    """所有模型使用同一项目规则，保留参数兼容现有入口。"""

    return PromptAuthoringSkillSelection(rel_path=SKILL_REL_PATH)


def list_prompt_authoring_skill_files(
    project_dir: Path,
    *,
    provider_id: str | None = None,
    model_id: str | None = None,
    seed: bool = True,
) -> list[PromptAuthoringSkillFile]:
    """设置页只展示实际用于生成的统一规则。"""

    return [PromptAuthoringSkillFile(id="default", label="", rel_path=SKILL_REL_PATH, active=True)]


def find_prompt_authoring_skill_file(
    project_dir: Path,
    skill_id: str,
    *,
    provider_id: str | None = None,
    model_id: str | None = None,
    seed: bool = True,
) -> PromptAuthoringSkillFile:
    """按 id 找一份 skill；找不到时抛 :class:`PromptAuthoringSkillError`。"""

    for entry in list_prompt_authoring_skill_files(project_dir, provider_id=provider_id, model_id=model_id, seed=seed):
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
    """读取统一项目规则及其来源。"""

    return (
        _read_skill_file(project_dir, SKILL_REL_PATH, seed=seed),
        PromptAuthoringSkillSelection(rel_path=SKILL_REL_PATH),
    )


def read_prompt_authoring_skill_for_model(
    project_dir: Path,
    *,
    provider_id: str | None = None,
    model_id: str | None = None,
    seed: bool = True,
) -> str:
    """每次编写读取同一项目文件，模型不改变写作规范。"""

    return _read_skill_file(project_dir, SKILL_REL_PATH, seed=seed)


def save_prompt_authoring_skill(project_dir: Path, text: str, *, rel_path: str = SKILL_REL_PATH) -> str:
    """保存项目 skill；内容为空或超长时拒绝。

    ``rel_path`` 只接受统一规则路径。
    """

    if rel_path != SKILL_REL_PATH:
        raise PromptAuthoringSkillError("分镜提示词统一使用 writing-rules.md")
    cleaned = strip_frontmatter(text.strip()).strip()
    if not cleaned:
        raise PromptAuthoringSkillEmpty("分镜提示词编写 skill 不能为空")
    if len(cleaned) > MAX_SKILL_CHARS:
        raise PromptAuthoringSkillError(f"分镜提示词编写 skill 超过 {MAX_SKILL_CHARS} 字（{len(cleaned)} 字）")
    require_skill(project_dir, "generate-script")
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
