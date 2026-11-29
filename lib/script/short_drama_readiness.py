"""只读制作交接诊断；建议不参与生成和入库准入。"""

from __future__ import annotations

import hashlib
import re
from typing import Any


def review_short_drama_readiness(markdown: str) -> dict[str, Any]:
    """保守诊断保留原文行号；未发现问题不代表内容质量达标。"""
    lines = markdown.splitlines()
    locations: list[int] = []
    first_action: int | None = None
    findings: list[dict[str, Any]] = []
    names = re.findall(r"\[人物\]\s*[:：]\s*([^（(｜\n]+)", markdown)
    action_count = 0
    for number, line in enumerate(lines, 1):
        if re.match(r"\s*\[场景\]", line):
            locations.append(number)
        if line.lstrip().startswith("△"):
            action_count += 1
            if first_action is None:
                first_action = number
            text = line.lstrip().removeprefix("△").strip()
            if names and re.match(r"^(?:举|按|拱身|侧肩|护住|攥|摸出|推|抄住)", text):
                findings.append(
                    {
                        "code": "action_subject_review",
                        "line": number,
                        "evidence": line,
                        "review": "核对动作主体、对象和持物前后态；当前行可能依赖跨行推断。",
                    }
                )
    if len(locations) > 1 and first_action is not None and max(locations) < first_action:
        findings.append(
            {
                "code": "scene_transition_review",
                "line": locations[-1],
                "evidence": lines[locations[-1] - 1],
                "review": "多个场景集中列在正文前；核对正文换场位置和机械分镜场景归属。",
            }
        )
    return {
        "source_revision": hashlib.sha256(markdown.encode("utf-8")).hexdigest(),
        "review_version": 1,
        "blocking": False,
        "coverage": ["scene_declarations", "selected_implicit_actions"],
        "not_assessed": ["story_quality", "originality", "platform_compliance", "physical_feasibility"],
        "action_lines": action_count,
        "findings": findings,
    }
