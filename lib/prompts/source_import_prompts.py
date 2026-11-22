"""原文导入与可改编性评估的提示词。"""

from __future__ import annotations

from dataclasses import dataclass

from lib.script.source_import import SourceImportTier, max_beats_for, min_beats_for


@dataclass(frozen=True, slots=True)
class SourceImportPromptContext:
    tier: SourceImportTier
    project_title: str
    style: str
    aspect_ratio: str
    episode: int
    episode_title: str
    total_episodes: int | None
    speech_rate: float | None
    source_text: str
    registered_characters: tuple[str, ...]
    registered_scenes: tuple[str, ...]
    registered_props: tuple[str, ...]
    previous_characters: tuple[str, ...]
    previous_scenes: tuple[str, ...]
    previous_props: tuple[str, ...]


def build_source_readiness_prompt(text: str, tier: SourceImportTier) -> str:
    """评估原文是否有足够、明确的叙事素材可改编为一集短剧。"""

    return "\n".join(
        [
            "# 角色",
            "你是短剧工厂的原文准入审稿人。只评估原文是否足以改编，不写剧本，不续写原文。",
            "# 目标",
            f"评估素材能否撑起一集约 {tier.target_seconds} 秒的竖屏短剧。先找主线爽点，再判断爽点能不能装进本档；与爽点无关的背景、支线和重复解释可以直接忽略，不计入口播。",
            "参考红果方向：尽快进入人物困境/冲突；事件有因果、目标、阻碍、行动和结果；结尾有可发展的悬念。这些是审稿维度，不是固定字数或每隔固定秒数必须反转的硬规则。不得因原文是叙述体、对白少或没有引号而判不合格。",
            "只根据原文明确提供的事实判断，不得脑补人物、动机、事件、因果、反转或结局。区分「原文明示」和「缺失/含糊」。",
            "",
            "# 评估维度（先找爽点，再算口播）",
            "1. **主线爽点**：本集最值得拍的 1~2 个爽点是什么（当众打脸/身份揭露/废物逆袭/护短/反差/信息差），原文哪一段是信号。",
            "2. **怎么放大**：按「先压→再翻→给见证者→给代价→留钩子」给出具体放大点；只能使用原文已有的动作、台词与非语言反应，不新增台词或事件事实。",
            "3. **可以忽略**：哪些背景说明、支线、重复解释、同义描写与爽点无关，改编时直接删，不要转旁白。给出大致字数。",
            "4. **口播**：只算「保留并放大主线爽点所需」的对白与必要旁白。① 对白字数；② 必要的心理/旁白字数；③ 与爽点无关的叙述字数（可忽略，不计入口播）。不要把③算进口播。",
            f"5. **节奏与时长**：本档 {tier.target_seconds} 秒，口播下限约 {tier.min_spoken_chars} 字、上限约 {tier.max_spoken_chars} 字。判断「①+②」能否装进本档；装不下时先删③，仍装不下才建议延长时长或拆集。",
            f"6. **内容容量**：只数原文里**可各拍一次的独立内容拍**——一句原有台词算一拍，一个原有动作/状态变化算一拍；同一句台词拆成多句、同一反应换人重复、同一信息换词再说，都不算新拍。据此估算「不拆句、不重复反应」能支撑的画面秒数（台词按 4 字/秒、动作拍按 2 秒）。与本档 {tier.target_seconds} 秒对比，算出缺口拍数与缺口秒数。原文可拍内容低于目标的 60% 时必须判为容量不足，并在 issues 里给 CAPACITY；60%~90% 判为内容偏薄。",
            "7. **改编建议**：保留并放大哪个爽点、删哪些无关内容、补哪些原文已暗示的现场反应；不要建议逐段保留原文，也不要建议新增台词或事件。",
            "",
            "# 判定标准",
            "ready=true 只有在素材足以支持一集连贯改编时成立：至少识别主角/核心人物及关系（可明确或合理唯一推断）、本集具体事件/目标、阻力或冲突、至少一个可拍摄的行动/变化、行动造成的结果或后续悬念。不是要求每项都以显式标签出现。",
            "若只有世界观/人物介绍、情节方向、摘要结论，缺少具体事件或因果链；若核心人物/关系/动机相互矛盾；或只能靠另起一条剧情线才能写成连贯一集，则 ready=false。",
            "若可拍内容低于本档时长的 60%（容量不足），也判 ready=false，并在 issues 里给 code=CAPACITY 的一项：problem 写清原文可拍拍数/秒数、目标秒数、所需拍数与缺口；suggestion 必须给出三选一：缩短本集目标时长、补充原文事件/台词、接受低密度且禁止拆句或重复反应凑拍。",
            "ready=true 时 issues 必须为空；ready=false 时至少给一项 issue，每项对应一个缺失维度。",
            "",
            "# 口播体检的写法",
            "- 口播只统计「保留爽点所需」的①对白与②必要旁白；③无关叙述单列为「可忽略」，不计入口播。",
            f"- 若①+②低于下限 {tier.min_spoken_chars}：warning 写「口播：保留爽点所需对白 X 字 + 必要旁白 Y 字 = Z 字，低于本档下限 {tier.min_spoken_chars} 字；建议把原文已有叙述转成画外音、把已有冲突写成现场反应，或延长时长，不得编台词。」",
            f"- 若①+②超过上限 {tier.max_spoken_chars}：warning 写「口播：保留爽点所需对白 X 字 + 必要旁白 Y 字 = Z 字，超过本档上限 {tier.max_spoken_chars} 字；先删无关背景与重复反应，不要删爽点；仍超再延长时长或拆集。」",
            "- 不要写「可转旁白 1400 字」这种把全部叙述算进口播的数；无关叙述要单列并明确「可忽略」。",
            "- 不得只写「超过下限」或「内容不够丰满」；必须带数字。",
            "",
            "# 输出格式（严格 JSON，不要 Markdown 围栏或额外文字）",
            '{"ready":true|false,'
            '"summary":"不超过 60 字。第一句写主要问题：无硬性问题就写「无硬性问题：口播 X 字在区间内」；有问题就写「主要问题：...」。第二句点名主爽点。",'
            '"issues":[{"code":"维度短码","problem":"缺什么原文事实","suggestion":"建议补充/澄清的原文信息"}],'
            '"capacity":{"supported_beats":N,"supported_seconds":N,"reason":"一句结论，带拍数与秒数"},'
            '"warnings":["维度名：一句结论（带数字），不超过 80 字"],'
            '"evidence":["一条原文事实，不超过 40 字"]}',
            "",
            "# 硬性要求",
            "- summary 必须先说主要问题，再说主爽点；没有硬性问题时明确写「无硬性问题」。容量不足时必须写「主要问题：原文内容不足...」，不得写「无硬性问题」。",
            "- warnings 给 3~6 条，每条以维度名开头：主线爽点 / 怎么放大 / 可忽略 / 口播 / 节奏与时长 / 内容容量 / 改编建议。",
            "- 内容容量那条必须写出：可拍拍数、可支撑秒数、目标秒数、所需拍数、缺口拍数与缺口秒数。",
            "- 口播那条必须写出：对白多少字、必要旁白多少字、本档下限和上限、差多少或超多少；无关叙述另列「可忽略」。",
            "- evidence 给 3~6 条，每条只写一个事实，不写解释。",
            "- 不要把所有内容塞进 summary 或一条 warning。",
            "",
            "# 原文",
            text,
        ]
    )


def build_source_import_prompt(ctx: SourceImportPromptContext, skill: str) -> str:
    """组装改写提示词：项目上下文 + 原文 + 项目内唯一 skill。

    写作规则全部来自 ``skill``（项目内的 writing-rules.md）。本函数不再追加任何写作
    规范，避免代码里的规则和用户配置互相打架；``skill`` 由调用方在生成前逐次读取。
    """

    tier = ctx.tier
    min_beats = min_beats_for(tier.target_seconds)
    max_beats = max_beats_for(tier.target_seconds)
    target_spoken_chars = max(tier.min_spoken_chars, round(tier.target_seconds * 4.3))
    aspect_ratio = ctx.aspect_ratio or "9:16"
    aspect_label = "竖屏" if aspect_ratio == "9:16" else "横屏" if aspect_ratio == "16:9" else f"{aspect_ratio} 构图"
    lines: list[str] = [
        "# 任务",
        f"严格按本消息末尾的「原文改剧本 skill」生成第 {ctx.episode} 集剧本。",
        "skill 是唯一写作规则：不要使用任何其他写作规范，也不要在 skill 之外新增要求。",
        "只输出剧本 Markdown 本身：不要解释、不要前言后记、不要代码块围栏。",
        "",
        "# 项目上下文",
        f"- 剧名：{ctx.project_title or '（未命名项目）'}",
        f"- 风格：{ctx.style or '（未设置，按短剧写实风格）'}",
        f"- 画面比例：{aspect_ratio}（{aspect_label}）",
        f"- 目标集：第 {ctx.episode} 集" + (f"「{ctx.episode_title}」" if ctx.episode_title else ""),
        f"- 篇幅档位：{tier.label}；提示词目标 {tier.target_seconds} 秒（{tier.min_seconds}~{tier.max_seconds} 秒）",
        f"- 单集场景上限：{tier.max_scenes} 个；台词行下限：{tier.min_dialogue_lines} 行",
        f"- 拍数参考：{min_beats}~{max_beats} 拍；口播参考：{tier.min_spoken_chars}~{target_spoken_chars} 字"
        f"（硬上限 {tier.max_spoken_chars} 字）",
    ]
    if ctx.total_episodes is not None:
        lines.append(f"- 全剧规划：{ctx.total_episodes} 集")
    if ctx.speech_rate is not None:
        lines.append(f"- 口播语速：{ctx.speech_rate:g} 字/秒（用于估算说话时长）")
    lines += [
        "",
        "# 连续性",
        "已登记人物：" + ("；".join(ctx.registered_characters) or "（无）"),
        "已登记场景：" + ("；".join(ctx.registered_scenes) or "（无）"),
        "已登记道具：" + ("；".join(ctx.registered_props) or "（无）"),
        "前序集人物声明：" + ("；".join(ctx.previous_characters) or "（无）"),
        "前序集场景声明：" + ("；".join(ctx.previous_scenes) or "（无）"),
        "前序集道具声明：" + ("；".join(ctx.previous_props) or "（无）"),
        "",
        "# 原文（唯一故事事实来源）",
        ctx.source_text,
        "",
        "# 原文改剧本 skill（唯一写作规则，必须逐条遵守）",
        skill.strip(),
    ]
    return "\n".join(lines)
