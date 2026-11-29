"""从已交付正文提取续集写作证据；只保留原文，不推断新设定。"""

from __future__ import annotations

import hashlib
import re
from pathlib import Path
from typing import Any

from lib.infra.path_safety import safe_join

_SIGNALS = {
    "time": re.compile(r"第[一二三四五六七八九十百\d]+[日天]|停药|早上|今晚|明天|\d{1,2}[:：]\d{2}"),
    "money_and_business": re.compile(
        r"缴费|退费|领药|欠费|经办|签名|差额|一半|[一二三四五六七八九十百千万零两\d]+(?:元|百|千|万)"
    ),
    "identity_and_appearance": re.compile(r"首次|出场|堂弟|父亲|母亲|养女|护士|老板|民警"),
    "professional_claims": re.compile(r"阴干|固化|分钟|工序|修复|注水|不漏|旧补|断口|金线"),
    "authority_and_evidence": re.compile(r"实名|匿名|举报|资格|证书|暂停|申诉|照片|发送|日志|署名|直播"),
    "object_and_injury": re.compile(r"抢|夺|收|塞|折进|拾|捡|松手|纱布|伤|血|碎|断|磁带|钥匙"),
}


def build_continuity_evidence(
    project_dir: Path, episode: int | None, task: str = "", *, planning_context: str | None = None
) -> dict[str, Any]:
    """截取前两集的结束状态与事实候选；匹配命中不等于事实或冲突已确认。"""
    result: dict[str, Any] = {"blocking": False, "sources": [], "warnings": []}
    if episode is None or episode <= 1:
        return result
    for number in range(max(1, episode - 2), episode):
        relative = f"source/short_drama/episodes/episode_{number:02d}.md"
        try:
            path = safe_join(project_dir, relative)
            raw = path.read_bytes()
            text = raw.decode("utf-8-sig")
        except (OSError, UnicodeError, ValueError):
            result["warnings"].append(f"continuity_source_unavailable:{relative}")
            continue
        candidates: dict[str, list[dict[str, Any]]] = {}
        for kind, pattern in _SIGNALS.items():
            matches = [
                {"line": index, "text": line[:240]}
                for index, line in enumerate(text.splitlines(), 1)
                if pattern.search(line)
            ]
            candidates[kind] = matches[-16:]
        result["sources"].append(
            {
                "path": relative,
                "sha256": hashlib.sha256(raw).hexdigest(),
                "ending_excerpt": text[-1800:],
                "ending_truncated": len(text) > 1800,
                "candidates": candidates,
            }
        )
    # 使用调用方选定规划的具名资产作检索词；空字符串表示不继承本集旧规划。
    query = task
    if planning_context is not None:
        query += planning_context
    else:
        try:
            query += safe_join(project_dir, f"source/short_drama/episode-plan/episode_{episode:02d}.plan.md").read_text(
                encoding="utf-8"
            )
        except (OSError, UnicodeError, ValueError):
            result["warnings"].append("retrieval_plan_unavailable")
    terms = set(re.findall(r"\[道具\]\s*[:：]\s*([^｜\n]+)", query))
    history: list[dict[str, Any]] = []
    try:
        directory = safe_join(project_dir, "source/short_drama/episodes")
        paths = sorted(directory.glob("episode_*.md"))
    except (OSError, ValueError):
        paths = []
        result["warnings"].append("history_listing_unavailable")
    budget = 14_000
    for candidate in paths:
        match = re.fullmatch(r"episode_(\d+)\.md", candidate.name)
        if match is None or int(match.group(1)) >= episode:
            continue
        relative = "source/short_drama/episodes/" + candidate.name
        try:
            raw = safe_join(project_dir, relative).read_bytes()
            text = raw.decode("utf-8-sig")
        except (OSError, UnicodeError, ValueError):
            result["warnings"].append(f"history_unavailable:{relative}")
            continue
        for name in re.findall(r"\[道具\]\s*[:：]\s*([^｜\n]+)", text):
            name = name.strip()
            if 1 < len(name) <= 40 and name in query:
                terms.add(name)
        lines = text.splitlines()
        hits: list[dict[str, Any]] = []
        for index, line in enumerate(lines):
            if not any(term.strip() and term.strip() in line for term in terms):
                continue
            excerpt = "\n".join(lines[max(0, index - 1) : index + 2])[:500]
            if len(excerpt) > budget:
                result["warnings"].append("history_retrieval_truncated")
                break
            budget -= len(excerpt)
            hits.append({"line": index + 1, "text": excerpt})
            if len(hits) >= 12:
                break
        if hits:
            history.append({"path": relative, "sha256": hashlib.sha256(raw).hexdigest(), "excerpts": hits})
    result["historical_evidence"] = history
    result["retrieval_terms"] = sorted(terms)
    result["evidence_classes"] = {
        "historical_evidence": "已交付正文原句；包含角色说法，不等于说法已被证实",
        "current_plan": "本集意图，不能覆盖历史事件",
        "unknown": "摘录未覆盖的去向、权限和来源保持未知",
        "conflicts": "不同出处不一致时并列保留，由本次写作避免无依据定论，不另开检查",
    }
    result["opening_basis"] = {
        "source_path": result["sources"][-1]["path"] if result["sources"] else None,
        "instruction": "先承接前集断章，明确本集起始时间、地点、伤势、钱物归属；缺失项保持不确定，不凭空补齐。",
    }
    result["parallel_evidence"] = {
        kind: [
            {"source": source["path"], **item}
            for source in result["sources"]
            for item in source["candidates"].get(kind, [])
        ]
        for kind in _SIGNALS
    }
    result["interpretation"] = "并列证据仅供写作前比较，不自动认定冲突或推导确定状态；不同事件先区分对象与时间。"
    return result
