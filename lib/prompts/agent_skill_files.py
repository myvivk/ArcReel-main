"""项目内 Agent skill 文件的读写（参考素材相关）。

与 ``writing-rules.md`` 不同，这些是完整的 Agent skill / 评测清单文件：读写的都是文件原文，
保留 frontmatter，不抽取写作规则。修改后由 Agent 在下一次读取时生效。
"""

from __future__ import annotations

import contextlib
import os
import tempfile
from dataclasses import dataclass
from pathlib import Path

from lib.agent.agent_profile import agent_profile_dir
from lib.infra.path_safety import safe_join
from lib.infra.run_trace import record_skill_load
from lib.plugins.input_scope import plugin_input_scope
from lib.plugins.registry import require_skill

MAX_SKILL_CHARS = 200_000


@dataclass(frozen=True, slots=True)
class AgentSkillFile:
    skill_id: str
    rel_path: str


#: 允许在项目设置里编辑的参考素材 skill。id 同时是 API 路径参数。
AGENT_SKILL_FILES: dict[str, AgentSkillFile] = {
    "short-drama-factory": AgentSkillFile(
        "short-drama-factory",
        ".claude/skills/short-drama-factory/SKILL.md",
    ),
    "generate-storyboard": AgentSkillFile(
        "generate-storyboard",
        ".claude/skills/generate-storyboard/SKILL.md",
    ),
    "review-reference-material": AgentSkillFile(
        "review-reference-material",
        ".claude/skills/review-reference-material/references/continuity-rubric.md",
    ),
    # 参考素材出图写作规则：默认规则与模型专用规则都可在项目设置里分别编辑。
    "generate-storyboard-rules": AgentSkillFile(
        "generate-storyboard-rules",
        ".claude/skills/generate-storyboard/references/writing-rules.md",
    ),
    "generate-storyboard-rules-reference-video-2": AgentSkillFile(
        "generate-storyboard-rules-reference-video-2",
        ".claude/skills/generate-storyboard/references/writing-rules.reference-video-2.md",
    ),
}


class AgentSkillFileError(RuntimeError):
    """skill 文件不可用。"""


def resolve_skill(skill_id: str) -> AgentSkillFile:
    spec = AGENT_SKILL_FILES.get(skill_id)
    if spec is None:
        raise AgentSkillFileError(f"未知的参考素材 skill：{skill_id}")
    return spec


def skill_path(project_dir: Path, spec: AgentSkillFile) -> Path:
    return safe_join(project_dir, spec.rel_path)


def default_skill_path(spec: AgentSkillFile) -> Path:
    return safe_join(agent_profile_dir(), spec.rel_path)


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
        text = path.read_text(encoding="utf-8-sig").strip()
    except (OSError, UnicodeError) as exc:
        raise AgentSkillFileError(f"读取 skill 失败：{path}：{exc}") from exc
    if not text:
        raise AgentSkillFileError(f"skill 为空：{path}")
    if len(text) > MAX_SKILL_CHARS:
        raise AgentSkillFileError(f"skill 超过 {MAX_SKILL_CHARS} 字（{len(text)} 字）：{path}")
    record_skill_load(str(path), text)
    return text


def read_agent_skill(project_dir: Path, skill_id: str, *, seed: bool = True) -> str:
    with plugin_input_scope(project_dir):
        require_skill(project_dir, resolve_skill(skill_id).rel_path.split("/")[2])
        spec = resolve_skill(skill_id)
        path = skill_path(project_dir, spec)
        try:
            if not path.is_file():
                if not seed:
                    raise AgentSkillFileError(f"项目还没有这份 skill：{path}")
                default = default_skill_path(spec)
                if not default.is_file():
                    raise AgentSkillFileError(f"项目与内置 profile 都没有这份 skill：{path}")
                _atomic_write(path, default.read_text(encoding="utf-8-sig"))
        except AgentSkillFileError:
            raise
        except (OSError, UnicodeError) as exc:
            raise AgentSkillFileError(f"初始化 skill 失败：{path}：{exc}") from exc
        return _read_text(path)


def read_default_agent_skill(skill_id: str) -> str | None:
    spec = resolve_skill(skill_id)
    path = default_skill_path(spec)
    if not path.is_file():
        return None
    return _read_text(path)


def save_agent_skill(project_dir: Path, skill_id: str, text: str) -> str:
    spec = resolve_skill(skill_id)
    cleaned = text.strip()
    if not cleaned:
        raise AgentSkillFileError("skill 不能为空")
    if len(cleaned) > MAX_SKILL_CHARS:
        raise AgentSkillFileError(f"skill 超过 {MAX_SKILL_CHARS} 字（{len(cleaned)} 字）")
    path = skill_path(project_dir, spec)
    try:
        _atomic_write(path, cleaned + "\n")
    except OSError as exc:
        raise AgentSkillFileError(f"保存 skill 失败：{path}：{exc}") from exc
    return cleaned


__all__ = [
    "AGENT_SKILL_FILES",
    "MAX_SKILL_CHARS",
    "AgentSkillFile",
    "AgentSkillFileError",
    "read_agent_skill",
    "read_default_agent_skill",
    "resolve_skill",
    "save_agent_skill",
    "skill_path",
]
