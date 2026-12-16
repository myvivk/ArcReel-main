"""原文改剧本 skill 的项目级读写。

写作规则不再写在生成代码里。每个项目在
``.claude/skills/rewrite-source-episode/references/writing-rules.md`` 保存唯一一份 skill；
服务端每次生成剧本时逐字读取它，因此用户修改后下一次生成立即生效。

文件缺失时从内置 profile 的同名文件初始化一次（种子），之后项目内的这份文件就是唯一真相；
运行期不会再回读 profile 版本。
"""

from __future__ import annotations

import contextlib
import os
import tempfile
from pathlib import Path

from lib.agent.agent_profile import agent_profile_dir
from lib.infra.path_safety import safe_join
from lib.infra.run_trace import record_skill_load
from lib.plugins.input_scope import plugin_input_scope
from lib.plugins.registry import require_skill

#: 项目内 skill 的相对路径。与 agent profile 的物化路径保持一致。
SKILL_REL_PATH = ".claude/skills/rewrite-source-episode/references/writing-rules.md"

#: 单份 skill 的长度上限：防止误把整本小说贴进配置。
MAX_SKILL_CHARS = 200_000


class ScriptRewriteSkillError(RuntimeError):
    """项目 skill 不可用（缺失、为空或读取失败）。"""


class ScriptRewriteSkillMissing(ScriptRewriteSkillError):
    """项目与内置 profile 都没有 skill 文件。"""


class ScriptRewriteSkillEmpty(ScriptRewriteSkillError):
    """skill 文件存在但没有可用的写作规则。"""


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
        raise ScriptRewriteSkillError(f"读取原文改剧本 skill 失败：{path}：{exc}") from exc
    text = strip_frontmatter(raw).strip()
    if not text:
        raise ScriptRewriteSkillEmpty(f"原文改剧本 skill 为空：{path}")
    if len(text) > MAX_SKILL_CHARS:
        raise ScriptRewriteSkillError(f"原文改剧本 skill 超过 {MAX_SKILL_CHARS} 字（{len(text)} 字）：{path}")
    record_skill_load(str(path), text)
    return text


def read_default_script_rewrite_skill() -> str | None:
    """读取内置 profile 的默认 skill；没有时返回 ``None``。"""

    path = default_skill_path()
    if not path.is_file():
        return None
    return _read_text(path)


def read_script_rewrite_skill(project_dir: Path, *, seed: bool = True) -> str:
    """读取项目 skill；缺失时从内置 profile 播种一次。

    ``seed=False`` 时只读，不创建文件（用于预览/诊断）。
    """
    with plugin_input_scope(project_dir):
        require_skill(project_dir, "rewrite-source-episode")
        path = skill_path(project_dir)
        try:
            if not path.is_file():
                if not seed:
                    raise ScriptRewriteSkillMissing(f"项目还没有配置原文改剧本 skill：{path}")
                default = default_skill_path()
                if not default.is_file():
                    raise ScriptRewriteSkillMissing(f"项目与内置 profile 都没有原文改剧本 skill；请创建 {path}")
                _atomic_write(path, default.read_text(encoding="utf-8-sig"))
        except ScriptRewriteSkillError:
            raise
        except (OSError, UnicodeError) as exc:
            raise ScriptRewriteSkillError(f"初始化原文改剧本 skill 失败：{path}：{exc}") from exc
        return _read_text(path)


def save_script_rewrite_skill(project_dir: Path, text: str) -> str:
    """保存项目 skill；内容为空或超长时拒绝。"""

    cleaned = strip_frontmatter(text.strip()).strip()
    if not cleaned:
        raise ScriptRewriteSkillEmpty("原文改剧本 skill 不能为空")
    if len(cleaned) > MAX_SKILL_CHARS:
        raise ScriptRewriteSkillError(f"原文改剧本 skill 超过 {MAX_SKILL_CHARS} 字（{len(cleaned)} 字）")
    require_skill(project_dir, "rewrite-source-episode")
    path = skill_path(project_dir)
    try:
        _atomic_write(path, cleaned + "\n")
    except OSError as exc:
        raise ScriptRewriteSkillError(f"保存原文改剧本 skill 失败：{path}：{exc}") from exc
    return cleaned


__all__ = [
    "MAX_SKILL_CHARS",
    "SKILL_REL_PATH",
    "ScriptRewriteSkillEmpty",
    "ScriptRewriteSkillError",
    "ScriptRewriteSkillMissing",
    "default_skill_path",
    "read_default_script_rewrite_skill",
    "read_script_rewrite_skill",
    "save_script_rewrite_skill",
    "skill_path",
    "strip_frontmatter",
]
