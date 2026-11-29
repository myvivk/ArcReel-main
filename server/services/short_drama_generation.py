"""短剧工厂逐次装配项目规则与有界系列上下文。"""

from __future__ import annotations

import ast
import hashlib
import json
import re
from pathlib import Path
from typing import Any

from lib.agent.agent_profile import agent_profile_dir
from lib.episode.episode_target_duration import project_episode_target_duration
from lib.infra.path_safety import safe_join
from lib.infra.text_metrics import count_reading_units
from lib.prompts.agent_skill_files import AgentSkillFileError, read_agent_skill
from lib.script.short_drama_continuity import build_continuity_evidence
from lib.script.short_drama_import import parse_short_drama_episode
from lib.speech.speech_rate import project_speech_rate_override, speech_rate_units_per_second

_CONTEXT_LIMIT = 48_000
_FILE_LIMIT = 12_000
_RULES_LIMIT = 24_000


def _machine_contract() -> tuple[str, dict[str, Any]]:
    """只提取旧校验器的定性词表，不注入数值质量配额或执行脚本。"""
    path = agent_profile_dir() / ".claude/skills/short-drama-factory/scripts/validate_episode.py"
    raw = path.read_bytes()
    tree = ast.parse(raw.decode("utf-8-sig"))
    names = {
        "OPEN_BAN_WORDS",
        "CONFLICT_SIGNALS",
        "BREAK_WORDS",
    }
    values: dict[str, Any] = {}
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for target in node.targets:
                targets = target.elts if isinstance(target, ast.Tuple) else [target]
                matched = [item.id for item in targets if isinstance(item, ast.Name) and item.id in names]
                if matched:
                    value = ast.literal_eval(node.value)
                    if len(matched) == 1:
                        values[matched[0]] = value
                    elif isinstance(value, tuple):
                        values.update(zip(matched, value, strict=True))
    return (
        "生成前写作规格（只指导写作，不执行生成后检查）：\n"
        "正文净字数只计对白内容、△动作内容与断章画面，去除空白及标点；人物、场景、道具声明和其他头部字段不计。"
        "体量与展开方法统一遵守 references/generation-contract.md，不以压缩主语、对象和结果换字数。\n"
        "项目档位与时长沿用已有设置，旧校验器的字数、句数和频率不作为写作配额。\n"
        "动作一句写清谁对什么做什么及可见结果；同目的微动作合并，只保留改变信息、权力、位置或持物的动作。"
        "不按两秒一行或最低动作行数凑拍；减少旁支以控制体量，不删主语凑字数。"
        "开头立即出现有效施压或反击，每个节奏窗口推进冲突，不靠情绪词或重复动作凑数。"
        "人物外观沿用圣经，道具一件一行，换场明确，长档包含中段新信息与结尾实际后果。"
        "拍数和字数是体量参考，不证明成片时长。默认不机检、不合规复审、不重写。\n"
        + json.dumps(values, ensure_ascii=False),
        {
            "path": "application:short-drama-factory/scripts/validate_episode.py",
            "sha256": hashlib.sha256(raw).hexdigest(),
            "truncated": False,
        },
    )


def episode_speech_estimate(text: str, project_dir: Path) -> dict[str, Any]:
    """仅提供纯对白的制作估时；不可解析时不影响原文交付。"""
    try:
        parsed = parse_short_drama_episode(text)
    except ValueError:
        return {"status": "unavailable", "reason": "episode_not_parseable"}
    dialogues = [beat.text for block in parsed.blocks for beat in block.beats if beat.kind == "dialogue"]
    if not dialogues:
        return {"status": "unavailable", "reason": "no_dialogue"}
    project_file = project_dir / "project.json"
    try:
        settings = json.loads(project_file.read_text(encoding="utf-8")) if project_file.is_file() else {}
    except (OSError, UnicodeError, ValueError):
        return {"status": "unavailable", "reason": "project_settings_unavailable"}
    language = settings.get("source_language") if isinstance(settings, dict) else None
    language = language if isinstance(language, str) else None
    rate = speech_rate_units_per_second(language, project_speech_rate_override(settings))
    units = sum(count_reading_units(line, language) for line in dialogues)
    return {
        "status": "estimated",
        "basis": "parsed_dialogue_only",
        "reading_units": units,
        "units_per_second": rate,
        "spoken_seconds": round(units / rate, 3),
        "declared_duration_seconds": parsed.total_duration or None,
        "includes_independent_actions_or_pauses": False,
    }


def build_factory_context(
    project_dir: Path,
    episode: int | None,
    stage: str = "write",
    artifact_kind: str = "episode",
    task: str = "",
    episode_plan_text: str | None = None,
) -> tuple[str, dict[str, Any]]:
    """只读装配；必要写作输入完整保留，缺口和裁剪显式回传，不执行写后审核。"""
    parts: list[str] = [
        "当前写作任务：\n" + task,
        "本次创作契约：以 references/generation-contract.md 统一处理对白驱动、事实、成果与制作交接，"
        "以 templates/episode-format.md 统一输出格式。先在同次写作中确定本集承接、场景攻防与成果，"
        "规划与正文共用创作契约中的八项质量要求：开场、人物、对白、升级、因果、兑现、体量、表演。"
        "对白承载剧情，动作与声音并行；每轮对话形成推进，不要求每句台词完成整轮攻防。"
        "规则和预算在同次写作中落实，不输出额外质量报告。单集规划与正文先按 golden-3s-hook-library.md 的案例选择适配钩子，"
        "实际正文开头须兑现首帧与0—3秒触发结果，给出模板规定的开场节拍，不把坐下、摆物等准备动作放在钩子之前。"
        "只输出目标工件，不生成检查报告或发起返修。",
    ]
    if artifact_kind == "episode_plan":
        parts.append(
            "本次规划按创作契约的同次写作方法先展开有效事件，再给时间预算。"
            "在原有事件与台词要点内具体写出目标、阻拦、首次尝试、回应、改变选择与结果，"
            "不能用时段标题或一句气氛描述替代完整回合，不另输出评分或审核报告。"
        )
    elif artifact_kind == "episode":
        parts.append(
            "本次正文把规划摘要写成真实对话与行动：每轮回应有对象、人物选择有诱因、"
            "操作有前提和结果。写清原本目标和改变做法的诱因，不强制先完成本应遗漏的关键动作；"
            "异象后用主动核实或应对推进，不把提纲复述、更多异象或重复反应当作完整长档。"
            "不另输出检查报告，不修改已有工件。"
        )
    project_file = project_dir / "project.json"
    project_data = json.loads(project_file.read_text(encoding="utf-8")) if project_file.is_file() else {}
    project_settings = project_data if isinstance(project_data, dict) else {}
    if artifact_kind in {"episode", "episode_plan"}:
        asset_identities = {
            bucket: {
                name: {"description": asset.get("description", ""), "aliases": asset.get("aliases", [])}
                for name, asset in project_settings.get(bucket, {}).items()
                if isinstance(asset, dict)
            }
            for bucket in ("characters", "scenes", "props")
            if isinstance(project_settings.get(bucket), dict)
        }
        if any(asset_identities.values()):
            parts.append(
                "已有资产身份目录（仅用于同一实体复用，不表示本集必须出场）：\n"
                + json.dumps(asset_identities, ensure_ascii=False)
                + "\n同一人物、地点或道具沿用目录中的正式登记名，声明和正文保持对应；"
                "重写台词、同义称呼、状态变化或更详细描述不产生新资产。"
                "只有剧情确实出现不同实体时才声明新资产，不把本集未出场资产混入清单。"
            )
    language = project_settings.get("source_language")
    language = language if isinstance(language, str) else None
    rate = speech_rate_units_per_second(language, project_speech_rate_override(project_settings))
    parts.append(
        f"本次项目对白制作估时参考：{rate:g}阅读单位/秒；"
        "中文阅读单位按汉字及CJK标点/全角符号计，英文和越南文按词计。"
        "这个数值仅供制作估时，不据此推出最低对白字数、密度或质量结论；伴随动作与对白共享时间。"
        "先完整展开当前事件中的诉求、回应、依据、条件变化与选择结果，再组织必要表演。"
        "仅实际发声的对白正文参与口播估时，动作、人物名、表演括注和头部说明不参与；正文总字数不能代替对白预算。"
        "在本次写作中按用户或选定规划的目标时长安排交流规模：纯对白估时加确实不能并行的独立动作、必要停顿与首尾余量。"
        "伴随动作不重复扣时；规划阅读单位只是参考，不是必须达到或压回的字数配额。"
        "充分展开指完整呈现有效交锋，不是无限增加回合；同一问题已被拒答后，下一轮以已有依据改变条件、策略或行动，"
        "不再用同义追问与同义回避拉长。保留既定事件、成果和揭示边界，不靠加速、吞台词、虚标头部时长或写后压缩适配。"
        "在既定事件和揭示边界内展开双方回应、依据、反驳、交换与选择后果，"
        "不能把对白不足留给分镜延长停顿或重复动作。只在本次写作内落实，不增加写后审核。"
    )
    sources: list[dict[str, Any]] = []
    warnings: list[str] = []
    if episode_plan_text is not None and artifact_kind != "episode":
        raise ValueError("episode_plan_text is only supported for episode writing")
    selected_plan: str | None = None
    plan_selection: dict[str, Any] | None = None
    plan_relative = f"episode-plan/episode_{episode:02d}.plan.md" if episode is not None else None
    if artifact_kind == "episode":
        if episode_plan_text is not None:
            selected_plan = episode_plan_text
            plan_selection = {"path": "request:episode_plan_text", "source": "request"}
        elif plan_relative is not None:
            try:
                raw_plan = safe_join(project_dir, "source/short_drama", plan_relative).read_bytes()
                selected_plan = raw_plan.decode("utf-8-sig")
                plan_selection = {
                    "path": "source/short_drama/" + plan_relative,
                    "source": "stored",
                    "file_sha256": hashlib.sha256(raw_plan).hexdigest(),
                }
            except (OSError, UnicodeError, ValueError):
                warnings.append(f"context_missing:{plan_relative}")
        if selected_plan is not None:
            if not selected_plan.strip():
                raise ValueError("Selected episode plan must not be empty")
            if len(selected_plan) > _CONTEXT_LIMIT:
                raise ValueError("Selected episode plan exceeds the complete-reference budget")
            assert plan_selection is not None
            plan_selection.update(
                sha256=hashlib.sha256(selected_plan.encode("utf-8")).hexdigest(),
                hash_basis="normalized_utf8_text",
                truncated=False,
            )
            sources.append(plan_selection)
            parts.append("本次唯一选定的分集规划（事实与揭示边界保留，具体对白和行动须充分展开）：\n" + selected_plan)
        else:
            warnings.append("episode_plan_unavailable")
    elif artifact_kind == "episode_plan" and stage == "write":
        parts.append(
            "本次生成新规划：不继承本集旧规划或旧分段预算；沿用已确认系列事实、人物动机和用户目标重新组织有效事件。"
        )
    dialogue_budget = None
    if artifact_kind in {"episode", "episode_plan"} and stage == "write":
        duration = project_episode_target_duration(project_settings)
        if selected_plan is not None:
            endpoints = re.findall(
                r"(?m)^\|[^|\n]+\|\s*\d+(?:\.\d+)?\s*[—–-]\s*(\d+(?:\.\d+)?)\s*\|",
                selected_plan,
            )
            if endpoints:
                duration = round(max(float(value) for value in endpoints))
        if duration is not None:
            target = max(1, round((duration - min(20, duration / 4)) * rate))
            lower = max(1, target - round(8 * rate))
            upper = target + round(4 * rate)
            dialogue_budget = {
                "target_seconds": duration,
                "target_reading_units": target,
                "min_reading_units": lower,
                "max_reading_units": upper,
            }
            parts.append(f"本集纯对白目标约{target}阅读单位，范围{lower}–{upper}，不含人物名、动作和表演括注。")
    input_parts_count = len(parts)
    try:
        skill = read_agent_skill(project_dir, "short-drama-factory", seed=False)
    except AgentSkillFileError:
        warnings.append("project_factory_skill_unavailable")
    else:
        parts.append("项目固定编剧规则：\n" + skill[:_FILE_LIMIT])
        if len(skill) > _FILE_LIMIT:
            warnings.append("project_factory_skill_truncated")
        sources.append(
            {
                "path": ".claude/skills/short-drama-factory/SKILL.md",
                "truncated": len(skill) > _FILE_LIMIT,
                "hash_basis": "normalized_utf8_text",
                "sha256": hashlib.sha256(skill.encode("utf-8")).hexdigest(),
            }
        )
    try:
        machine_rules, machine_evidence = _machine_contract()
    except (OSError, UnicodeError, SyntaxError, ValueError, TypeError):
        warnings.append("machine_contract_unavailable")
    else:
        if artifact_kind in {"episode", "episode_plan"}:
            parts.append(machine_rules)
            sources.append(machine_evidence)
    stage_files = {
        "write": [],
        "review": ["references/dialogue-doctor-anti-ai.md", "references/continuity-ledger.md"],
        "revise": ["references/dialogue-doctor-anti-ai.md"],
        "compliance": ["references/screenplay-compliance-rules.md"],
    }
    artifact_files = {
        "episode": ["templates/episode-format.md", "references/dialogue-doctor-anti-ai.md"],
        "episode_plan": ["references/hongguo-beat-sheet.md", "references/continuity-ledger.md"],
        "character_bible": ["references/character-bible.md"],
        "series_outline": ["references/hongguo-beat-sheet.md", "references/emotion-flow-roundtrip.md"],
        "ledger": ["templates/ledger.md", "references/continuity-ledger.md"],
    }
    hook_files = ["references/golden-3s-hook-library.md"] if artifact_kind in {"episode", "episode_plan"} else []
    protected_paths = set(hook_files)
    if artifact_kind in {"episode", "episode_plan"}:
        protected_paths.add("references/generation-contract.md")
    protected_rules: list[str] = []
    common_files = ["references/generation-contract.md", "references/screenplay-compliance-rules.md"]
    for relative in dict.fromkeys(
        hook_files + common_files + artifact_files.get(artifact_kind, []) + stage_files.get(stage, [])
    ):
        try:
            path = safe_join(project_dir, ".claude/skills/short-drama-factory", relative)
            raw = path.read_bytes()
            text = raw.decode("utf-8-sig")
        except (OSError, UnicodeError, ValueError) as exc:
            if relative in protected_paths:
                raise ValueError(f"Required writing input is unavailable: {relative}") from exc
            warnings.append(f"stage_rules_unavailable:{relative}")
            continue
        truncated = len(text) > _FILE_LIMIT
        if relative in protected_paths and truncated:
            raise ValueError(f"Required writing input exceeds the complete-reference budget: {relative}")
        parts.append(f"阶段规则 {relative}：\n{text[:_FILE_LIMIT]}")
        if relative in protected_paths:
            protected_rules.append(parts[-1])
        sources.append(
            {
                "path": ".claude/skills/short-drama-factory/" + relative,
                "sha256": hashlib.sha256(raw).hexdigest(),
                "truncated": truncated,
            }
        )
        if truncated:
            warnings.append(f"stage_rules_truncated:{relative}")
    rule_parts = parts[input_parts_count:]
    parts = parts[:input_parts_count]
    planning_context = selected_plan if artifact_kind == "episode" else None
    if artifact_kind == "episode_plan" and stage == "write":
        planning_context = ""
    continuity = build_continuity_evidence(project_dir, episode, task, planning_context=planning_context)
    warnings.extend(continuity["warnings"])
    parts.append(
        "续集交接证据（原文候选，不是已确认的状态表；先处理前集结尾，核对不同集的时间和业务记录。"
        "冲突不能用新版本覆盖旧事实；在本次写作中明确人物发现差异或保留不确定性，"
        "不改历史正文、不另开审核或返修调用）：\n" + json.dumps(continuity, ensure_ascii=False)
    )
    relative_paths: list[str] = []
    if episode is not None and episode > 1 and artifact_kind in {"episode", "episode_plan"}:
        relative_paths.append(f"episodes/episode_{episode - 1:02d}.md")
    if (
        plan_relative is not None
        and artifact_kind != "episode"
        and not (artifact_kind == "episode_plan" and stage == "write")
    ):
        relative_paths.append(plan_relative)
    relative_paths.extend(["ledger.md", "character-bible.md"])
    if episode is not None and stage != "write":
        relative_paths.append(f"episodes/episode_{episode:02d}.md")
    relative_paths.append("series-outline.md")
    remaining = _CONTEXT_LIMIT - len(selected_plan or "")
    for relative in relative_paths:
        try:
            path = safe_join(project_dir, "source/short_drama", relative)
            if not path.is_file():
                warnings.append(f"context_missing:{relative}")
                continue
            raw = path.read_bytes()
            text = raw.decode("utf-8-sig")
        except (OSError, UnicodeError, ValueError):
            warnings.append(f"context_unavailable:{relative}")
            continue
        limit = min(_FILE_LIMIT, remaining)
        truncated = len(text) > limit
        is_previous = episode is not None and relative == f"episodes/episode_{episode - 1:02d}.md"
        if truncated and is_previous and limit > 100:
            head = limit // 3
            included = text[:head] + "\n[前集正文中段已裁剪，以下为末段]\n" + text[-(limit - head) :]
        else:
            included = text[:limit]
        remaining -= min(len(text), limit)
        sources.append(
            {
                "path": "source/short_drama/" + relative,
                "sha256": hashlib.sha256(raw).hexdigest(),
                "truncated": truncated,
            }
        )
        if truncated:
            warnings.append(f"context_truncated:{relative}")
        parts.append(f"系列工件 {relative}（只读事实依据）：\n{included}")
    # 为共同质量契约和开场案例预留完整输入预算，其他规则不能挤占它们。
    reserved = sum(len(rule) for rule in protected_rules)
    if reserved > _RULES_LIMIT:
        raise ValueError("Required writing inputs must fit completely in the writing context")
    remaining_rules = _RULES_LIMIT - reserved
    for rule in rule_parts:
        if rule in protected_rules:
            parts.append(rule)
            continue
        included = rule[:remaining_rules]
        if included:
            parts.append(included)
        if len(included) < len(rule):
            warnings.append("rules_context_truncated")
        remaining_rules -= len(included)
    parts.append(
        "最终写作要求：按创作契约和格式模板直接完成目标工件；原文证据优先于规划，"
        "固定事实包括世界观、人物身份动机、既定事件、揭示边界与成果；规划摘要、措辞和粗略分段预算不是逐字剧本。"
        "正文以唯一选定规划为依据，充分展开对白攻防、阻碍、核实与选择后果，不把保持事实误解为照抄或缩写提纲。"
        "问答保留对应前提，删去问题不能留下孤立回答；对话中的新信息必须在操作与登记前明确建立。"
        "已有规则的主体、动作、完成标准与后果保持一致，不把提问、获答、核实和登记互相替换；"
        "规划建议和人物台词不自动成为世界规则，语言指纹服从当前问答意图。"
        "不把未知补成事实，不让下游补写剧情。保持对话攻防与可制作状态一致，不执行生成后检查。"
    )
    parts.append("上下文裁剪或缺失已列入回执；编排者补读所需内容。项目规则是内部约束，不能保证商业表现或平台审核通过。")
    return "\n\n".join(parts), {
        "version": 19,
        "artifact_kind": artifact_kind,
        "stage": stage,
        "sources": sources,
        "warnings": warnings,
        "continuity": continuity,
        "plan_selection": plan_selection,
        "dialogue_budget": dialogue_budget,
    }
