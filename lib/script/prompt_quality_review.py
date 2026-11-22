"""时间段式分镜提示词的确定性质量评测。

评测只读：不改写提示词、不写项目、不入队。真正的阻断仍由现有 lint / motion gate 决定；
这里把同一份文本拆成可解释的维度，给出问题、证据与修复方向，供面板与 Agent 复用。

规则来源：

- ArcReel 的 ``image_prompt`` 规范（``image_prompt_writing_guide.md``、
  ``action_writing_guide.md``）：每段 3–4 秒、只写一个主要攻防拍（最多一个主动作 + 一个反应）、
  画面与台词平行推进、每段有戏剧增量、写清起点到结束、换场写断点、末段收稳定定姿。
- Seedance 2.0 Superprompt 的 LINT 规则（MIT）中与具体供应商无关的部分：
  3 段甜点区、≥5 段会被模型合并、每段动作预算、@ 引用绑定。
- VGIF-Score 的评测维度命名（指令完成度、运动、物理），只借维度语言，不调用其 VLM 流水线。
"""

from __future__ import annotations

import re
from collections.abc import Collection, Mapping
from dataclasses import dataclass

_TIME_SEGMENT = re.compile(
    r"(?m)^[ \t]*(?:\[[^\]\n]+\]\s*)?(\d+(?:\.\d+)?)\s*(?:-|–|—|~|至)\s*(\d+(?:\.\d+)?)\s*秒\s*[：:]\s*(.*)$"
)
# 手写提示词常见的段头变体：「第 0-1 秒：」「【第 0-1 秒】」。规范只认「0-1秒：」，
# 评测前先归一化，否则整段会被当成无时间段正文而直接判 0 分。
_CN_TIME_HEADER = re.compile(
    r"(?m)^[ \t]*(?:【\s*)?第\s*(\d+(?:\.\d+)?)\s*(?:-|–|—|~|至)\s*(\d+(?:\.\d+)?)\s*秒\s*(?:】)?\s*[：:]?[ \t]*"
)
_ANY_TIME_SPAN = re.compile(r"(?<![\d.])(\d+(?:\.\d+)?)\s*(?:-|–|—|~|至)\s*(\d+(?:\.\d+)?)\s*秒\s*[：:]")
_KEYFRAME = re.compile(r"(?<![A-Za-z0-9_])[Kk]\d+")
#: 分段时间段里的制作层标记：视觉只做 K 帧锚点，动作层才计入动作预算。
_VISUAL_LABEL = re.compile(r"视觉\s*[：:]")
_ACTION_LABEL = re.compile(r"动作\s*[：:]")
_SOUND_LABEL = re.compile(r"(?:声音|环境声)\s*[：:]")
_WRAPPER_FIELD = re.compile(r"(?:Action|Camera_Motion|Reference_Images|Avoid|Scene|Composition)\s*[：:]")
_CAMERA_BRACKET = re.compile(
    r"\[(?:推进|拉远|拉近|推近|摇镜|移镜|跟拍|环绕|升降|俯冲|平视|仰视|俯视|特写|中景|近景|远景)[^\]]*\]"
)
_TOKEN = re.compile(r"@\[([^]\n]+)\]")
#: 运镜子句不属于「可见变化」预算：镜头推进/抬升/跟随由组装阶段承载，不应把动作预算挤掉。
_CAMERA_CLAUSE = re.compile(r"\b(?:the\s+)?camera\b.*", re.IGNORECASE)

# 英文正文的动作词表：手写或历史提示词可能是英文，中文词表命中不了，
# 会把每段都算成 0 个变化、让超密度的提示词静默通过。与中文表同口径：只用于计数。
_ACTION_EN = re.compile(
    r"\b(?:opens?|closes?|turns?|steps?|walks?|runs?|moves?|pushes?|pulls?|slams?|raises?|lifts?|"
    r"lowers?|sits?|stands?|rises?|leans?|reaches?|grabs?|holds?|releases?|drops?|falls?|fades?|"
    r"glows?|flashes?|snaps?|looks?|stares?|gazes?|nods?|shakes?|smiles?|frowns?|clenches?|"
    r"tightens?|relaxes?|breathes?|exhales?|inhales?|swings?|creaks?|rustles?|pauses?|stops?|"
    r"settles?|slides?|places?|sets?|takes?|gives?|hands?|catches?|throws?|strikes?|hits?|"
    r"knocks?|crouches?|kneels?|bows?|drifts?|shifts?|trembles?|stills?)\b",
    re.IGNORECASE,
)
_TRANSIENT_EN = re.compile(
    r"\b(?:glow|glows|glowing|fade|fades|fading|flash|flashes|flashing|shimmer|shimmers|"
    r"flicker|flickers|spark|sparks|glimmer|glimmers)\b",
    re.IGNORECASE,
)
# 评测用动作词表：比编写闸更宽，只用于统计「这一段要模型完成多少变化」，不参与阻断。
_ACTION = re.compile(
    "抬|落|放|递|接|抓|握|攥|捏|推|拉|转|砸|撑|回头|回身|走|跑|跳|退|靠近|离开|站起|起身|坐下|"
    "跪|蹲|蹲下|趴|爬|翻身|弯腰|低头|俯身|直起|迈步|下地|"
    "开口|说|喊|问|答|点头|摇头|看向|望向|盯|瞥|瞪|扫视|扫向|打量|端详|睁|闭|眨|皱眉|咬|抿|笑|哭|泣|颤|喘|"
    "亮|灭|打开|关上|碎|裂|落下|倒下|停住|顿住|顿|僵住|松开|收回|抽出|掀|撕|摔|"
    "变|显出|露出|浮现|消失|逼近|后退|转身|沉默|回应|拒绝|打断|愣|怔|目光|眼神|视线|"
    "神色|神情|表情|面色|嘴角|唇|眉心|呼吸|手指|指尖|肩膀|身体|身子|身形|"
    "冷笑|怒|惊|惧|悲|痛|慌|急|忧|焦|迟疑|犹豫|坚定|不甘|失落|疲惫|"
    "钻入|吐出|一闪|涌入|铺出|相候|穿过|摆动|让出|引路|换衣|换衫|穿衣|脱衣|爬下床|下床|"
    "结印|盘坐|侧身|活动|转向|绷紧|压紧|骤怒|苦笑|捏拳|"
    "拽|扯|踢|踹|抛|扔|拖|扛|抱起|抱住|搂住|扶起|扶住|按住|按下|压下|压低|"
    "拍在|拍向|拍桌|敲|捂住|擦|抹|塞|拔|插|挥|招手|摆手|指向|背起|背对"
)
# 需要多个步骤或改变人物状态的动作：4 秒级单段通常渲染不完整。
_COMPLEX_ACTION = re.compile(
    "(?<!已)换上衣衫|(?<!已)换衣衫|(?<!已)换衣服|(?<!已)换衣|(?<!已)换衫|(?<!已)换装|"
    "穿衣|脱衣|更衣|爬下床|下床|穿过后院|穿过院|穿过大厅|穿过走廊|跑|跳|打斗|拥抱|接吻|上马|下马|翻窗|破门|"
    r"\b(?:stands? up|gets? up|pushes? himself upright|pulls? himself up|"
    r"walks? (?:to|through|across)|runs?|climbs?)\b",
    re.IGNORECASE,
)
_TRANSIENT = re.compile("一闪|即寂|微光|白气|烟雾|雾气|火花|闪光|光柱|翻飞")
#: 依赖画面外角度或肉眼难辨的朝向/微动作：视频模型没有机位信息，读不出来就会原地扭动或丢掉。
_UNRENDERABLE_ORIENTATION = re.compile("侧身|半侧身|侧过脸|侧脸|侧头|偏头|扭身|别开脸|余光|瞳孔|喉结")
#: 可见的攻防增量：亮底牌/物证、施压与反弹、关系或权力变化、能改变局面的反应。
#: 只用来提示「这一段是不是太平」，不替代人工判断；对白驱动的分镜尤其要求画面同时出牌。
_DRAMATIC_INCREMENT = re.compile(
    "亮出|拿出|掏出|递上|拍在|推到|翻开|撕开|揭开|指认|点开|举起|晃了晃|露出|发现|认出|听见|"
    "落款|照片|录音|协议|合同|账本|证据|"
    "逼|拦|挡|抓|拽|夺|抢|按住|压住|推|拉|扯|撕|摔|砸|甩|指|逼近|上前|凑近|后退|退开|撞|跪|"
    "护住|捂住|挡在|扣住|攥住|攥|掐|抵住|顶住|让开|背对|避开|别开脸|改口|打断|抢话|对上|对视|"
    "抬眼|看向|望向|盯住|扫向|循声|转头|侧头|侧过脸|回头|遮住|压在|停在|拉开门|推开门|推门|"
    "睁开|睁眼|睁|压紧|绷紧|绷|震|吐出一口气|呼气|吸气|"
    "脸色|面色|神色|僵|愣|怔|皱眉|咬牙|抿唇|红了|白了|抖|颤|呼吸|喉结|眼神|目光"
)
_BREAK_MARKER = re.compile(
    r"硬切|黑场|光转|闪回|跳切|\b(?:hard cut|cut to|black(?:out)?|flashback|fade to)\b", re.IGNORECASE
)
#: 纯承接/转折词不是可见变化；它们单独成句时（「接着，…」）不能算一拍。
_TRANSITION_ONLY = re.compile(
    r"^(?:接着|随即|随后|然后|于是|继续|承接|紧接着|跟着|下一瞬|下一秒|又|仍|仍然|"
    r"then|next|afterwards|immediately|suddenly|at once)$",
    re.IGNORECASE,
)
# 按分句数变化：一个分句是一个可见节拍，比逐词统计更接近模型实际要完成的工作量。
# 英文句号只在后接空白/结尾时切分，避免把 ``00:04.000`` 的小数点当成句界。
_CLAUSE_BREAK = re.compile(r"[，。；！？,;!?]+|\.(?=\s|$)")
# 起手状态句不算新变化：闭目盘坐、双手结印、侧身相候都是已固定的画面状态。
_STATIC_CLAUSE = re.compile(
    r"^(?:闭目|盘坐|结印|站立|站着|坐着|坐在|躺在|仰躺|侧躺|卧在|趴在|跪在|蹲在|靠在|倚在|"
    r"相候|等候|沉默|看着|望向|保持|"
    r"(?:standing|sitting|seated|waiting|looking|watching|holding|lying|kneeling|silent|still)\b)",
    re.IGNORECASE,
)

#: 时间段式提示词的段首承接：接住上一段末状态，或写明确断点。段与段之间没有承接，
#: 模型就得自己补「怎么从榻上到门口」这类中间过程，切镜看起来就毫无理由。
_CONTINUITY_TIMED = re.compile(
    "承接|仍|又|继续|随即|接着|随后|转身|回身|起身|站起|坐下|俯身|直起|走近|走到|走出|退开|后退|"
    "上前|凑近|靠近|绕过|跨过|跨出|迈出|放下|抬起|收回|松开|接过|递|抽出|推开|拉开|打开|关上|合上|"
    "撑|扶|按住|压住|盯|望|看向|扫向|循声|闻声|转头|侧头|回头|"
    r"\b(?:still|again|continues?|then|next|afterwards|immediately|suddenly|turns?|rises?|"
    r"stands? up|sits? up|leans?|reaches?|walks?|steps?|pushes?|pulls?|opens?|"
    r"looks? (?:toward|at)|hearing)\b",
    re.IGNORECASE,
)
# 用于判断「同一段里换了空间」：门内外的阈值词也算。
_SPACE = re.compile(
    r"后院|前院|院中|庭院|大厅|门外|屋外|房内|卧房|房间|走廊|楼梯|广场|山崖|门口|门边|门侧|房门|"
    r"\b(?:bedroom|room|hall|courtyard|corridor|hallway)\b",
    re.IGNORECASE,
)
# 用于判断「空间是否登记为场景资产」：只认有名字的实体空间，门口/门外是过渡位，不要求登记。
#: 需要登记为场景资产的实体空间；门口/门外/院子/庭院是过渡位或同一场景的延伸，不强制登记。
_NAMED_SPACE = re.compile(
    r"后院|前院|大厅|广场|山崖|卧房|走廊|楼梯|房间|书房|客厅|卧室|"
    r"\b(?:bedroom|hall|room|corridor|hallway)\b",
    re.IGNORECASE,
)
_STABLE_END = re.compile(
    r"停步|站定|停下|落座|坐下|收势|定住|停住|驻足|回望|抬头|低头|睁眼|闭眼|看向|望向|沉默|"
    r"\b(?:stops?|stands? still|pauses?|settles?|looks? back|turns? back|comes? to rest|"
    r"stops? mid-step|holds? still)\b",
    re.IGNORECASE,
)
_ONGOING = re.compile(
    r"穿过|走过|跑过|前行|迈步|离开|进入|推门|出屋|摆动|让出|引路|"
    r"\b(?:walks?|runs?|moves?|enters?|leaves?|steps?|crosses?|through)\b",
    re.IGNORECASE,
)
_ABSTRACT = (
    "气氛紧张",
    "画面唯美",
    "光影神秘",
    "人物站着",
    "一位人物",
    "一处场景",
    "美丽的",
    "帅气的",
    "cinematic",
    "beautiful",
    "mysterious",
    "atmospheric",
)


@dataclass(frozen=True, slots=True)
class TimedSegment:
    """一条 ``0-4秒：…`` 时间段。"""

    index: int
    start: float
    end: float
    body: str

    @property
    def duration(self) -> float:
        return self.end - self.start


def timed_segments(text: str) -> list[TimedSegment]:
    """按行首时间段切分；时间段必须单独一行，行内后续内容都算该段正文。"""

    normalized = _CN_TIME_HEADER.sub(
        lambda match: f"{match.group(1)}-{match.group(2)}秒：",
        text,
    )
    segments: list[TimedSegment] = []
    for index, match in enumerate(_TIME_SEGMENT.finditer(normalized), 1):
        body = match.group(3).strip()
        if not body:
            continue
        segments.append(
            TimedSegment(
                index=index,
                start=float(match.group(1)),
                end=float(match.group(2)),
                body=body,
            )
        )
    return segments


def _action_layer(body: str) -> str:
    """取「动作：」之后的正文；没有动作层时退回整段。

    视觉锚点负责与 K 帧对齐，不计入动作预算，也不参与「平段」判断；否则一句详细的
    空间/光线锚点会被误算成好几个动作，把本来能用的提示词判成过密。
    """

    if (action := _ACTION_LABEL.search(body)) is not None:
        text = body[action.end() :]
        if (sound := _SOUND_LABEL.search(text)) is not None:
            text = text[: sound.start()]
        return text.strip()
    if _VISUAL_LABEL.search(body) is not None:
        # 只有视觉层、没有动作层的段：视觉内容不伪装成动作。
        return ""
    return body.strip()


def _count_changes(body: str) -> int:
    """按分句数可见变化：起手静态状态与纯断点词不计，纯瞬态效果算一个。"""

    count = 0
    for clause in _CLAUSE_BREAK.split(body):
        clause = clause.strip()
        if not clause or _BREAK_MARKER.fullmatch(clause) or _TRANSITION_ONLY.fullmatch(clause):
            continue
        bare = _TOKEN.sub("", clause)
        bare = _CAMERA_CLAUSE.sub("", bare).strip()
        if not bare or _STATIC_CLAUSE.match(bare):
            continue
        without_transient = _TRANSIENT.sub("", bare)
        without_transient = _TRANSIENT_EN.sub("", without_transient)
        if (
            _ACTION.search(without_transient)
            or _ACTION_EN.search(without_transient)
            or _TRANSIENT.search(bare)
            or _TRANSIENT_EN.search(bare)
        ):
            count += 1
    return count


_HANDOVER = re.compile(
    r"托|端|接|递|放|拿|捧|提|拎|抱|握|抓|举|\b(?:hands?|takes?|places?|sets?|passes?|offers?|holds?|picks? up)\b",
    re.IGNORECASE,
)


def _timed_handoff_problem(
    previous_text: str,
    current_text: str,
    *,
    character_names: Collection[str],
) -> str | None:
    """时间段格式的幕间承接：首段要接住上一段末段的人物，或写断点/承接。"""

    before = timed_segments(previous_text)
    after = timed_segments(current_text)
    if not before or not after:
        return None
    previous_body = before[-1].body
    current_body = after[0].body
    characters = {name for name in character_names if name}
    previous_cast = {name for name in characters if name in previous_body}
    current_cast = {name for name in characters if name in current_body}
    # 上一镜末段没有登记角色（环境镜 / 手写正文没绑 @）时没有可承接的人物，
    # 不应反向要求本镜首段凭空点名角色。
    if not previous_cast:
        return None
    if previous_cast & current_cast or _BREAK_MARKER.search(current_body) or "承接" in current_body:
        return None
    return (
        "首段没有接住上一条末段；"
        f"上一段在场人物：{'、'.join(sorted(previous_cast))}，本段一个都没出现；"
        "让首段出现上一段的人物/视线/声源并写「承接」，或在首段写断点词"
    )


def _timed_prop_problem(
    previous_text: str,
    current_text: str,
    *,
    registered_props: Collection[str],
) -> str | None:
    """时间段格式的持物接续：上一段没有的道具，本段首次出现要有进入动作。"""

    before = timed_segments(previous_text)
    after = timed_segments(current_text)
    if not before or not after:
        return None
    previous_body = before[-1].body
    first_body = after[0].body
    for name in registered_props:
        if not name or name in previous_body or name not in first_body:
            continue
        index = first_body.find(name)
        window = first_body[max(0, index - 6) : index]
        if not _HANDOVER.search(window):
            return (
                f"道具「{name}」在上一段末段不存在，本段首段也没有进入动作；"
                "需要写“托入 / 接过 / 递来 / 放到”等可见动作，不能让它凭空已经在手里"
            )
    return None


def _dimension(
    dimension_id: str,
    score: int,
    maximum: int,
    findings: list[str],
    advice: list[str],
) -> dict[str, object]:
    return {"id": dimension_id, "score": max(0, score), "max": maximum, "findings": findings, "advice": advice}


def _positive_float(value: object) -> float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    number = float(value)
    return number if number > 0 else None


def _empty_result(duration: float | None) -> dict[str, object]:
    return {
        "score": 0,
        "max": 100,
        "coverage": 1.0,
        "verdict": "fail",
        "dimensions": [
            _dimension(
                "structure", 0, 10, ["没有可解析的“0-4秒：…”时间段"], ["每个时间段单独一行，从 0 秒起连续覆盖分镜时长"]
            ),
            _dimension("segment_budget", 0, 10, ["没有时间段"], ["每段 3–4 秒，按分镜时长拆成 2–5 段"]),
            _dimension("density", 0, 25, ["没有正文"], ["每段只写一个主要突出点"]),
            _dimension("feasibility", 0, 15, ["没有正文"], ["复杂动作拆到独立镜头"]),
            _dimension("staging", 0, 15, ["没有正文"], ["换场写断点词"]),
            _dimension("assets", 0, 10, ["没有资产引用"], ["用 @[登记名] 绑定资产"]),
            _dimension("frame", 0, 10, ["没有末段"], ["末段收在稳定定姿"]),
            _dimension("renderability", 0, 5, ["没有正文"], ["只写看得见的动作与变化"]),
        ],
        "defects": [{"id": "empty_timed_prompt", "severity": "blocker", "message": "分镜提示词为空"}],
        "advice": ["先按“0-4秒：…”写出至少一个时间段，再逐段压缩到一个主要突出点。"],
        "segments": [],
        "repair": [],
        "duration_seconds": duration,
    }


def review_timed_prompt(
    text: str,
    *,
    duration_seconds: object,
    registered_names: Collection[str] = (),
    character_names: Collection[str] = (),
    registered_props: Collection[str] = (),
    scene_names: Collection[str] = (),
    previous_text: str | None = None,
    has_dialogue: bool = False,
    cast_names: Collection[str] = (),
    prop_descriptions: Mapping[str, str] | None = None,
) -> dict[str, object]:
    """评测一条时间段式提示词；返回总分、八维明细、缺陷、建议与逐段预算。

    ``has_dialogue`` 为真时按台词驱动收紧动作预算：每段最多一个主动作加一个反应，
    剧情信息由 ``utterances`` 承载。无台词的纯动作镜同样每段只保留一个主要攻防拍。

    ``flat_segment`` 检查每段是否有可见的攻防增量（亮物证、施压、反弹、关系/权力变化、
    能改变局面的反应）；只在对视、沉默、环境里打转的段会被标出，避免画面与台词平行却平淡。

    ``unrenderable_orientation`` 检查依赖画面外角度或肉眼难辨的写法（侧身 / 半侧身 / 侧过脸 /
    侧头 / 余光 / 瞳孔 / 喉结）：视频模型没有机位信息，这些朝向读不出来。

    ``cast_names`` / ``prop_descriptions`` 保留为调用方兼容参数：静态落位、服装与道具
    比例由资产图/K 帧承载，不再作为正文评分项。
    """

    segments = timed_segments(text)
    duration = _positive_float(duration_seconds)
    if not segments:
        return _empty_result(duration)

    per_segment: list[dict[str, object]] = []
    action_counts: list[int] = []
    action_budgets: list[int] = []
    complex_by_segment: list[list[str]] = []
    transient_total = 0
    spaces_by_segment: list[list[str]] = []
    flat_by_segment: list[int] = []
    orientation_by_segment: list[tuple[int, list[str]]] = []
    for segment in segments:
        action_text = _action_layer(segment.body)
        changes = _count_changes(action_text)
        complex_actions = list(dict.fromkeys(_COMPLEX_ACTION.findall(action_text)))
        transients = list(dict.fromkeys(_TRANSIENT.findall(action_text)))
        orientations = list(dict.fromkeys(_UNRENDERABLE_ORIENTATION.findall(action_text)))
        if orientations:
            orientation_by_segment.append((segment.index, orientations))
        spaces = list(dict.fromkeys(_SPACE.findall(segment.body)))
        # 3–4 秒一段只承载一个主要攻防拍：一个主动作 + 一个可见结果/反应；
        # 神态、视线、持物变化算作同一拍的一部分，因此按 3 个可见变化给预算。
        budget = 3
        # 只在有台词的分镜里查「平」：空镜/纯动作镜的氛围段不该被这条启发式误伤。
        flat = has_dialogue and not _DRAMATIC_INCREMENT.search(action_text)
        if flat:
            flat_by_segment.append(segment.index)
        action_counts.append(changes)
        action_budgets.append(budget)
        complex_by_segment.append(complex_actions)
        transient_total += sum(
            1
            for clause in _CLAUSE_BREAK.split(action_text)
            if _TRANSIENT.search(clause) or _TRANSIENT_EN.search(clause)
        )
        spaces_by_segment.append(spaces)
        per_segment.append(
            {
                "index": segment.index,
                "start": segment.start,
                "end": segment.end,
                "chars": len(segment.body),
                "actions": changes,
                "action_budget": budget,
                "dialogue_driven": has_dialogue,
                "complex_actions": complex_actions,
                "transient_effects": transients,
                "spaces": spaces,
                "dramatic_increment": not flat,
                "unrenderable_orientation": orientations,
            }
        )

    defects: list[dict[str, object]] = []
    advice: list[str] = []
    repair: list[str] = []

    structure_score = 10
    structure_findings: list[str] = []
    if _KEYFRAME.search(text):
        structure_score -= 4
        structure_findings.append("出现 K 帧编号；提示词先于 K 帧生成，不能前向引用")
        defects.append({"id": "keyframe_forward_reference", "severity": "high", "message": structure_findings[-1]})
    if _WRAPPER_FIELD.search(text):
        structure_score -= 3
        structure_findings.append("出现 Action / Camera_Motion / Avoid 等包装字段；系统会在组装阶段生成")
        defects.append({"id": "wrapper_field", "severity": "medium", "message": structure_findings[-1]})
    if camera_brackets := _CAMERA_BRACKET.findall(text):
        structure_score -= 2
        structure_findings.append(f"正文含运镜/景别方括号「{camera_brackets[0]}」；image_prompt 的运镜由组装阶段生成")
        defects.append({"id": "camera_in_prompt", "severity": "medium", "message": structure_findings[-1]})
    if len(_ANY_TIME_SPAN.findall(text)) > len(segments):
        structure_score -= 3
        structure_findings.append("多个时间段写在同一行；每个时间段必须单独一行")
        defects.append({"id": "inline_time_segments", "severity": "high", "message": structure_findings[-1]})
    if duration is None:
        structure_score -= 6
        structure_findings.append("分镜时长无效，无法校验时间轴")
        defects.append({"id": "duration_missing", "severity": "high", "message": structure_findings[-1]})
    else:
        cursor = 0.0
        for segment in segments:
            if abs(segment.start - cursor) > 0.2:
                structure_score -= 6
                structure_findings.append(
                    f"第{segment.index}段从 {segment.start:g} 秒开始，上一段停在 {cursor:g} 秒；时间轴必须连续"
                )
                defects.append({"id": "timeline_gap", "severity": "high", "message": structure_findings[-1]})
                break
            if segment.end <= segment.start:
                structure_score -= 6
                structure_findings.append(f"第{segment.index}段结束不晚于开始")
                defects.append({"id": "timeline_invalid", "severity": "high", "message": structure_findings[-1]})
                break
            cursor = segment.end
        if abs(cursor - duration) > 0.25:
            structure_score -= 6
            structure_findings.append(f"时间轴只覆盖到 {cursor:g} 秒，分镜时长 {duration:g} 秒")
            defects.append({"id": "timeline_coverage", "severity": "high", "message": structure_findings[-1]})
    if structure_findings:
        advice.append("先把时间段写成独立行、从 0 秒连续覆盖到分镜时长，再谈动作密度。")

    segment_score = 10
    segment_findings: list[str] = []
    count = len(segments)
    if duration is None:
        ideal = 3
    elif duration <= 4:
        ideal = 1
    elif duration <= 8:
        ideal = 2
    elif duration <= 12:
        ideal = 3
    else:
        ideal = 4
    duration_label = f"{duration:g} 秒" if duration is not None else "未知时长"
    if count > ideal + 1:
        segment_score -= 4
        segment_findings.append(f"{count} 个时间段，{duration_label}建议 {ideal} 段左右（每段 3–4 秒）")
        defects.append({"id": "segment_budget", "severity": "medium", "message": segment_findings[-1]})
    elif count < ideal - 1:
        segment_score -= 3
        segment_findings.append(f"{count} 个时间段，{duration_label}建议 {ideal} 段左右；段太少会让单段动作过载")
        defects.append({"id": "segment_budget", "severity": "medium", "message": segment_findings[-1]})
    for segment in segments:
        if segment.duration < 1.5:
            segment_score -= 2
            segment_findings.append(
                f"第{segment.index}段只有 {segment.duration:g} 秒，短于 1.5 秒；除非是硬切插入/单帧反应，否则模型来不及完成一个动作"
            )
            defects.append({"id": "short_segment", "severity": "medium", "message": segment_findings[-1]})
        elif segment.duration > 5:
            segment_score -= 1
            segment_findings.append(
                f"第{segment.index}段 {segment.duration:g} 秒，长于 5 秒上限；建议按 3–4 秒拆分并只保留一个突出点"
            )
            defects.append({"id": "long_segment", "severity": "low", "message": segment_findings[-1]})
    if segment_findings:
        advice.append(
            "按分镜时长控制段数：每段 3–4 秒——6–8 秒 2 段、9–12 秒 3 段、13–15 秒通常 4 段（硬切插入可 5 段、单段可短到 1.5 秒）。"
        )

    density_score = 25
    density_findings: list[str] = []
    for segment, actions, budget in zip(segments, action_counts, action_budgets, strict=True):
        excess = actions - budget
        if excess > 0:
            density_score -= min(12, excess * 4)
            budget_reason = "本镜有台词，一个主动作加一个反应" if has_dialogue else "动作镜上限"
            density_findings.append(
                f"第{segment.index}段 {segment.start:g}-{segment.end:g} 秒有 {actions} 个可见变化，"
                f"预算 {budget} 个（{budget_reason}），超出 {excess} 个"
            )
    total_actions = sum(action_counts)
    rate = total_actions / duration if duration else 0.0
    if rate > 1.0:
        density_score -= 5
        density_findings.append(
            f"全片 {total_actions} 个可见变化 / {duration:g} 秒 = {rate:.1f} 个/秒，建议不超过 1 个/秒"
        )
    if density_findings:
        defects.append({"id": "density_overload", "severity": "high", "message": density_findings[0]})
        if has_dialogue:
            advice.append(
                "本镜有台词：每段只保留一个主要突出点（一个主动作 + 一个反应），其余动作后移到下一镜"
                "或交给台词节奏；剧情信息由 utterances 承载。"
            )
        else:
            advice.append("每段只写一个主要突出点，按“起点状态 → 动作触发 → 结束状态”组织；超出的动作后移或删掉。")
        repair.append("逐段删减动作：每段只保留一个主要突出点，动作结束状态写清楚。")
    if flat_by_segment:
        flat_label = "、".join(str(index) for index in flat_by_segment[:4])
        density_score -= min(8, len(flat_by_segment) * 2)
        density_findings.append(
            f"第{flat_label}段没有可见的攻防增量（新信息 / 新威胁 / 新代价 / 关系变化）："
            "画面只在对视、沉默或环境里打转，观众拿不到新东西"
        )
        defects.append({"id": "flat_segment", "severity": "medium", "message": density_findings[-1]})
        advice.append(
            "把平淡段改成攻防拍：让画面出牌（亮物证、递协议、逼问、逼近、夺过、拦住、护住、让开、改口），"
            "或与相邻段合并；每段都要有来路和去处。"
        )
        repair.append("删掉只做注释的画面，换成由台词压力触发、并改变对方/空间/力量关系的攻防动作。")

    feasibility_score = 15
    feasibility_findings: list[str] = []
    feasibility_high = False
    for segment, complex_actions in zip(segments, complex_by_segment, strict=True):
        for action in complex_actions:
            if action in {"换上衣衫", "换衣衫", "换衣服", "换衣", "换衫", "换装", "穿衣", "脱衣", "更衣"}:
                feasibility_score -= 5
                feasibility_high = True
                feasibility_findings.append(
                    f"第{segment.index}段含换装「{action}」；换装是多步骤动作，4 秒内不可见完成"
                )
            elif action in {"爬下床", "下床"}:
                feasibility_score -= 3
                feasibility_findings.append(f"第{segment.index}段含「{action}」；下床过程至少占一个完整动作")
            elif action in {"跑", "跳", "打斗", "拥抱", "接吻", "上马", "下马", "翻窗", "破门"}:
                feasibility_score -= 3
                feasibility_high = True
                feasibility_findings.append(f"第{segment.index}段含高复杂度动作「{action}」")
            else:
                feasibility_score -= 3
                feasibility_high = True
                feasibility_findings.append(f"第{segment.index}段含跨空间移动「{action}」；一个 4 秒段走不完")
        if len(complex_actions) >= 2:
            feasibility_score -= 3
            feasibility_findings.append(f"第{segment.index}段同时有 {len(complex_actions)} 个复杂动作")
    if feasibility_findings:
        severity = "high" if feasibility_high else "medium"
        defects.append({"id": "complex_action", "severity": severity, "message": feasibility_findings[0]})
        advice.append("换装、下床、穿院这类多步骤动作拆到独立镜头；必须留在本镜时用「硬切」写成状态切换。")
        repair.append("复杂动作拆镜或用硬切处理，不要求模型在一个连续镜头里完成换装/穿院。")

    staging_score = 15
    staging_findings: list[str] = []
    for index, (segment, spaces) in enumerate(zip(segments, spaces_by_segment, strict=True)):
        if index > 0:
            leading = next(
                (
                    _TOKEN.sub("", clause).strip()
                    for clause in _CLAUSE_BREAK.split(segment.body)
                    if _TOKEN.sub("", clause).strip()
                ),
                "",
            )
            if leading and not (_CONTINUITY_TIMED.search(leading) or _BREAK_MARKER.search(leading)):
                staging_score -= 5
                staging_findings.append(
                    f"第{segment.index}段开头没有承接或断点，切镜动机不明（「{leading[:24]}…」）；"
                    "用上一段末状态开头（仍/随即/循声/起身/推开），或写硬切/光转/黑场"
                )
        if len(spaces) >= 2:
            staging_score -= 5
            staging_findings.append(f"第{segment.index}段同时出现 {('、'.join(spaces))}；一个 4 秒段内换空间不可渲染")
        previous_spaces = spaces_by_segment[index - 1] if index > 0 else []
        if (
            previous_spaces
            and spaces
            and set(spaces) != set(previous_spaces)
            and not _BREAK_MARKER.search(segment.body)
        ):
            staging_score -= 5
            staging_findings.append(
                f"第{segment.index}段从 {('、'.join(previous_spaces))} 切到 {('、'.join(spaces))}，"
                "段首没有硬切/光转等断点词"
            )
    named_spaces = list(dict.fromkeys(_NAMED_SPACE.findall(text)))
    if scene_names:
        for space in named_spaces:
            if not any(space in str(name) for name in scene_names):
                staging_score -= 5
                staging_findings.append(f"空间「{space}」没有登记为场景资产；模型没有参考图，画面会漂移")
    if previous_text:
        if problem := _timed_handoff_problem(previous_text, text, character_names=character_names):
            staging_score -= 5
            staging_findings.append(problem)
        if problem := _timed_prop_problem(previous_text, text, registered_props=registered_props):
            staging_score -= 5
            staging_findings.append(problem)
    if staging_findings:
        defects.append({"id": "staging_conflict", "severity": "high", "message": staging_findings[0]})
        advice.append("换场写「硬切 / 光转 / 黑场」；未登记的空间先登记，或改成「门外 / 门口」这类过渡位。")
        repair.append("换场补断点词；未登记空间改成已登记场景或过渡位。")

    assets_score = 10
    assets_findings: list[str] = []
    registered = {str(name) for name in registered_names}
    if registered:
        for token in dict.fromkeys(_TOKEN.findall(text)):
            if token not in registered:
                assets_score -= 5
                assets_findings.append(f"@{token} 不是已登记资产名；动作、状态不能包进 @[...]")
    for name in character_names:
        if name in text and f"@[{name}]" not in text and f"@{name}" not in text:
            assets_score -= 2
            assets_findings.append(f"角色「{name}」出现但没有 @ 绑定；模型会自己造脸")
    if assets_findings:
        defects.append({"id": "asset_binding", "severity": "high", "message": assets_findings[0]})
        advice.append("资产引用只写正式登记名：@[萧炎]，动作写在 ] 之外；首次出现必须绑定。")
        repair.append("修正 @ 绑定：只写登记名，动作与状态放到括号外。")

    # 静态落位、服装与道具比例由资产图/K 帧承载，正文只检查动作是否绑定了资产图。
    # 本镜出场但没参与动作的角色不强制写进正文：写进来只会变成静态画面复述。

    frame_score = 10
    frame_findings: list[str] = []
    last = segments[-1]
    tail = last.body[-24:]
    if _ONGOING.search(tail) and not _STABLE_END.search(tail):
        frame_score -= 7
        frame_findings.append("末段停在行走/移动过程中，没有稳定定姿；参考素材与尾帧无法确定取哪一帧")
    elif not _STABLE_END.search(last.body):
        frame_score -= 4
        frame_findings.append("末段没有明确的结束状态；补一个停步/站定/回望等稳定定姿")
    if frame_findings:
        defects.append({"id": "unstable_end_frame", "severity": "medium", "message": frame_findings[0]})
        advice.append("末段收在稳定定姿（停步、站定、回望、落座），不要停在半途的动作里。")
        repair.append("末段补稳定定姿，方便抽取尾帧。")

    render_score = 5
    render_findings: list[str] = []
    if transient_total > 1:
        render_score -= 2
        render_findings.append(f"全片有 {transient_total} 个瞬态效果（一闪/微光/白气等），会与主动作竞争")
    if any(term in text for term in _ABSTRACT):
        render_score -= 2
        render_findings.append("含空泛占位描写；换成具体可见的动作、表情或光影变化")
    if any(actions > budget + 2 for actions, budget in zip(action_counts, action_budgets, strict=True)):
        render_score -= 1
        render_findings.append("单段动作过多，模型会丢掉细节或产生抖动")
    if orientation_by_segment:
        labels = "、".join(f"第{index}段「{'/'.join(terms)}」" for index, terms in orientation_by_segment[:4])
        render_score -= min(4, len(orientation_by_segment) * 2)
        render_findings.append(f"{labels} 写了依赖画面外角度或肉眼难辨的朝向/微动作；视频模型没有机位信息，读不出来")
        defects.append({"id": "unrenderable_orientation", "severity": "medium", "message": render_findings[-1]})
        advice.append(
            "把侧身/半侧身/侧过脸/侧头/余光改成屏幕方向能读出的动作：面对、背对、转身、走到、退开半步、"
            "让开、停步、抬手、递出、挡在、抬眼看向。"
        )
        repair.append("替换不可渲染的朝向或微动作，只保留镜头能直接看到的动作。")
    if render_findings:
        defects.append({"id": "renderability", "severity": "medium", "message": render_findings[0]})
        advice.append("每段最多保留一个瞬态效果；把抽象修辞换成看得见的动作。")
        repair.append("删掉与主动作竞争的瞬态效果，抽象词改成具体动作。")

    dimensions = [
        _dimension("structure", structure_score, 10, structure_findings, []),
        _dimension("segment_budget", segment_score, 10, segment_findings, []),
        _dimension("density", density_score, 25, density_findings, []),
        _dimension("feasibility", feasibility_score, 15, feasibility_findings, []),
        _dimension("staging", staging_score, 15, staging_findings, []),
        _dimension("assets", assets_score, 10, assets_findings, []),
        _dimension("frame", frame_score, 10, frame_findings, []),
        _dimension("renderability", render_score, 5, render_findings, []),
    ]
    score = sum(
        max(0, value)
        for value in (
            structure_score,
            segment_score,
            density_score,
            feasibility_score,
            staging_score,
            assets_score,
            frame_score,
            render_score,
        )
    )
    has_high = any(defect["severity"] in {"blocker", "high"} for defect in defects)
    verdict = "fail" if has_high or score < 60 else "warn" if score < 85 else "pass"
    return {
        "score": score,
        "max": 100,
        "coverage": 1.0,
        "verdict": verdict,
        "dimensions": dimensions,
        "defects": defects,
        "advice": advice,
        "segments": per_segment,
        "repair": list(dict.fromkeys(repair)),
        "duration_seconds": duration,
    }
