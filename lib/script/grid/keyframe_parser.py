"""分镜提示词 scene 的镜头序列解析、K 引用边界与视频提示词分段。

真相源只有一处：``image_prompt.scene``（ADR 0098 D-A）。宫格出图与视频提示词编写都从这里
现解析，不再有第二份可编辑的逐格文本（D-1 / D-3）。

scene 形态：可选导语 + 镜头序列，``【镜头N｜景别】正文``，一格一镜；整集批量与单分镜同一
个解析出口。

容错口径（0098 D-A）：镜头序号不连续按出现序重排、重复序号留首、景别可缺省；scene 里没有
任何镜头标记时抛 ``ValueError``（0098 D-F：旧单帧格式全部废弃，不兜底）。

本模块另外承载两个纯函数族，供视频提示词使用：

- :func:`keyframe_reference_problems`：正文里的 ``K{n}`` 不得越界（D-17）；
- :func:`split_action_segments` / :func:`join_action_segments`：``0-2秒：…`` 的分段与回写
  （11.8），规范与编辑器同一只手，不会出现"规范要求分段、界面却是一整块"。
"""

from __future__ import annotations

import hashlib
import logging
import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any

from lib.script.shot_prompt_standard import dialogue_lines

logger = logging.getLogger(__name__)

#: scene 指纹长度：只留前 12 位十六进制，够辨识「分镜提示词已变更」，不把整段摘要写进记录。
SCENE_REVISION_LENGTH = 12

#: scene 的镜头标记：``【镜头N｜景别】``，景别可缺省（``【镜头N】``）；也接受 H3 的
#: ``[Shot N]``（无景别字段，切换信息写在该段正文里）。分隔符兼容全角｜与半角 |。
_SHOT_MARK = re.compile(
    r"【\s*镜头\s*(\d+)\s*(?:[｜|]\s*([^】\n]*?)\s*)?】|\[Shot\s*(\d+)\]",
    re.IGNORECASE,
)

#: H3 的镜头切换前缀：``At 00:03.000, cut to 近景：``；抽 K 帧只要切换后的静态画面。
_H3_CUT_PREFIX = re.compile(
    r"^\s*At\s+\d{1,2}:\d{2}(?::\d{2})?(?:\.\d+)?\s*,\s*cut\s+to\s*[^：:\n]{0,16}[：:]\s*",
    re.IGNORECASE,
)

#: 宫格镜头提示词的逐格标记：``第N格（景别）：``，括号与冒号兼容全角/半角，景别可缺省。
_CELL_MARK = re.compile(r"^[ \t]*第\s*(\d+)\s*格\s*(?:[（(]\s*([^）)\n]*?)\s*[）)])?\s*[：:][ \t]*")

#: 正文里的 K 引用：``K0`` / ``K12``；小写 ``k4`` 同样算引用（写错的大小写不该绕过边界检查）。
_KEYFRAME_REF = re.compile(r"[Kk](\d+)")

#: 视频提示词的时间段标记：``0-2秒：``，兼容半角冒号、空格与小数秒。
_SEGMENT_MARK = re.compile(r"^[ \t]*(\d+(?:\.\d+)?)\s*[-–]\s*(\d+(?:\.\d+)?)\s*秒\s*[：:][ \t]*", re.MULTILINE)

#: 关键瞬间标记：``关键帧：`` / ``【关键帧】``，写在镜头正文开头。
_KEYFRAME_PREFIX = re.compile(r"^\s*(?:【\s*关键帧\s*】|关键帧\s*[：:])\s*")

#: 时间段标记（任意位置）：``0-3秒：``，兼容半角冒号、空格与小数秒。前面的字符不能是数字或小数点，
#: 否则 ``12-14秒`` 会在 ``2-14秒`` 处被误切。
_SEGMENT_ANYWHERE = re.compile(r"(?<![\d.])(\d+(?:\.\d+)?)\s*[-–—]\s*(\d+(?:\.\d+)?)\s*秒\s*[：:]")


def _split_keyframe(body: str) -> tuple[str, bool]:
    """摘掉正文开头的关键帧标记，返回 ``(正文, 是否关键帧)``。"""
    if not _KEYFRAME_PREFIX.match(body):
        return body, False
    return _KEYFRAME_PREFIX.sub("", body, count=1).lstrip(), True


def _leading_span(text: str) -> tuple[float, float] | None:
    """镜头正文开头的手写时间段 ``0-5秒：``；没有时返回 ``None``。"""
    match = _SEGMENT_MARK.match(text)
    if match is None:
        return None
    return (float(match.group(1)), float(match.group(2)))


@dataclass(frozen=True, slots=True)
class ShotFrame:
    """一个镜头（宫格的一格）：序号按出现序从 1 起，景别可缺省，正文是该瞬间的描述。

    ``keyframe`` 表示这条镜头被作者标成了关键瞬间（梦境→现实、入场、失态、断章）。
    宫格取格时优先保留它们，而不是按镜头序平均切。

    ``span`` 是作者手写的时间段（``0-5秒：`` 的起止秒）。分段切镜时标记本身不会留在
    ``text`` 里，必须单独保留，否则下游投影只能按正文长度重排时间码。
    """

    number: int
    shot_size: str
    text: str
    keyframe: bool = False
    span: tuple[float, float] | None = None


@dataclass(frozen=True, slots=True)
class SceneShots:
    """scene 的解析结果：导语段（可空）与镜头序列（至少一个）。

    ``stripped_dialogue_lines`` 记录读取历史脏脚本时被剥离的台词行；新生成路径由质量闸
    直接拒绝含台词行的提示词，不会走到这里。
    """

    opening: str
    shots: tuple[ShotFrame, ...]
    stripped_dialogue_lines: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class ActionSegment:
    """视频提示词里的一段：时间段（秒）与该段写的动作。"""

    start: float
    end: float
    text: str


def _clean_lines(parts: list[str]) -> str:
    """逐格正文的拼合：逐行去两端空白，丢掉空行，保留原有换行结构。"""

    return "\n".join(part.strip() for part in parts if part.strip())


def strip_scene_dialogue_lines(scene: str) -> tuple[str, list[str]]:
    """按历史脏数据安全剥离台词行，返回（干净文本, 被剥离的行）。

    旧版 AI 分镜可能把``台词：…``写进 ``image_prompt``；这些行并入前一格后会被宫格/K 帧
    继承。新生成路径由质量闸拒绝，此处只保护已落盘的存量脚本——不改历史文件，读取时
    剥离并留下诊断信息。
    """

    stripped = dialogue_lines(scene)
    if not stripped:
        return scene, []
    clean_lines = [line for line in scene.splitlines() if not _is_dialogue_line(line)]
    return "\n".join(clean_lines), stripped


def _is_dialogue_line(line: str) -> bool:
    return bool(dialogue_lines(line))


def parse_scene_shots(scene: str, *, warnings: list[str] | None = None) -> SceneShots:
    """解析分镜提示词 scene 为导语段与镜头序列。

    历史脏数据里的台词行在读取时剥离（见 :func:`strip_scene_dialogue_lines`），并通过
    ``warnings`` 与日志留下诊断信息；新生成路径不会依赖这条兜底。

    Raises:
        ValueError: scene 为空。镜头标记 ``【镜头N】`` / ``[Shot N]`` 可缺省；缺省时整段视为一个镜头。
    """

    text = scene.strip()
    if not text:
        raise ValueError("image_prompt.scene must not be empty")
    text, stripped = strip_scene_dialogue_lines(text)
    if stripped:
        message = f"分镜提示词含 {len(stripped)} 行台词，已按历史脏数据剥离：" + " / ".join(stripped[:3])
        logger.warning("%s", message)
        if warnings is not None:
            warnings.append(message)
    marks = list(_SHOT_MARK.finditer(text))
    if not marks:
        # 不再强制镜头标记：优先按连续时间段 0-6秒： 切镜，没有时间段时整段视为一个镜头。
        segments = list(_SEGMENT_MARK.finditer(text))
        if segments:
            segment_shots: list[ShotFrame] = []
            for position, segment in enumerate(segments):
                end = segments[position + 1].start() if position + 1 < len(segments) else len(text)
                body, keyframe = _split_keyframe(_clean_lines([text[segment.end() : end]]))
                if body:
                    segment_shots.append(
                        ShotFrame(
                            number=len(segment_shots) + 1,
                            shot_size="",
                            text=body,
                            keyframe=keyframe,
                            span=(float(segment.group(1)), float(segment.group(2))),
                        )
                    )
            if segment_shots:
                return SceneShots(
                    opening=text[: segments[0].start()].strip(),
                    shots=tuple(segment_shots),
                    stripped_dialogue_lines=tuple(stripped),
                )
        return SceneShots(
            opening="",
            shots=(ShotFrame(number=1, shot_size="", text=text),),
            stripped_dialogue_lines=tuple(stripped),
        )
    opening = text[: marks[0].start()].strip()
    shots: list[ShotFrame] = []
    seen: set[int] = set()
    for position, mark in enumerate(marks):
        number = int(mark.group(1) or mark.group(3))
        if number in seen:
            continue
        end = marks[position + 1].start() if position + 1 < len(marks) else len(text)
        body, keyframe = _split_keyframe(_clean_lines([text[mark.end() : end]]))
        body = _H3_CUT_PREFIX.sub("", body, count=1).strip()
        if not body:
            continue
        seen.add(number)
        shots.append(
            ShotFrame(
                number=len(shots) + 1,
                shot_size=(mark.group(2) or "").strip(),
                text=body,
                keyframe=keyframe,
                span=_leading_span(body),
            )
        )
    if not shots:
        raise ValueError("分镜提示词的镜头序列没有可用的画面描述")
    return SceneShots(opening=opening, shots=tuple(shots), stripped_dialogue_lines=tuple(stripped))


def parse_grid_prompt_cells(prompt: str) -> list[ShotFrame]:
    """解析宫格镜头提示词（``ShotGrid.prompt``）为逐格文本。

    标准形态是每行以 ``第N格（景别）：`` 开头（AI 产出与弹窗输入框的约定形态），标记行的
    续行并入该格；正文里没有任何 ``第N格`` 标记时按朴素形态处理——每个非空行即一格，
    景别缺省。序号不连续按出现序重排、重复序号留首、正文为空的格丢弃。prompt 为空时返回
    空列表（保存允许空提示词，出图守卫据此拒绝）。
    """

    text = prompt.strip()
    if not text:
        return []
    marked: list[tuple[int, str, list[str]]] = []
    for line in text.splitlines():
        mark = _CELL_MARK.match(line)
        if mark is not None:
            marked.append((int(mark.group(1)), (mark.group(2) or "").strip(), [line[mark.end() :]]))
        elif marked and line.strip():
            marked[-1][2].append(line)
    if not marked:
        return [
            ShotFrame(number=number, shot_size="", text=body)
            for number, body in enumerate((line.strip() for line in text.splitlines() if line.strip()), start=1)
        ]
    frames: list[ShotFrame] = []
    seen: set[int] = set()
    for number, shot_size, parts in marked:
        if number in seen:
            continue
        body, keyframe = _split_keyframe(_clean_lines(parts))
        if not body:
            continue
        seen.add(number)
        frames.append(ShotFrame(number=len(frames) + 1, shot_size=shot_size, text=body, keyframe=keyframe))
    return frames


def format_grid_prompt(frames: Sequence[ShotFrame]) -> str:
    """把镜头序列写回宫格镜头提示词的逐格形态：``第N格（景别）：正文``。

    :func:`parse_grid_prompt_cells` 的逆操作：AI 产出的结构化帧按它规整后回填弹窗输入框，
    序号只数真正写出的格、从 1 起，正文为空的格丢弃——与解析口径一致，同一个序列写出的
    文本因此唯一（PUT 的幂等判定逐字比它）。
    """

    lines: list[str] = []
    number = 0
    for frame in frames:
        text = frame.text.strip()
        if not text:
            continue
        number += 1
        shot_size = frame.shot_size.strip()
        prefix = f"第{number}格（{shot_size}）" if shot_size else f"第{number}格"
        lines.append(f"{prefix}：{text}")
    return "\n".join(lines)


def shot_scene_text(shot: Mapping[str, Any]) -> str:
    """分镜条目上的 ``image_prompt.scene`` 正文；结构化与纯文本两种形态同一出口。"""

    image_prompt = shot.get("image_prompt")
    if isinstance(image_prompt, Mapping):
        value = image_prompt.get("scene", "")
        return value if isinstance(value, str) else ""
    return image_prompt if isinstance(image_prompt, str) else ""


def scene_revision_of(scene_text: str) -> str:
    """``image_prompt.scene`` 的指纹：SHA-256 前 12 位。"""

    return hashlib.sha256(scene_text.encode("utf-8")).hexdigest()[:SCENE_REVISION_LENGTH]


def keyframe_reference_problems(text: str, cell_count: int) -> list[str]:
    """正文里越界的 K 引用，按出现序去重返回（``["K4", "K9"]``）。

    ``K0`` 合法，``K{cell_count - 1}`` 是最后一格；``n >= cell_count`` 的那一帧并不存在，
    写进正文只会变成"声明了不存在的参考图"（D-17）。越界即拒，不给\"忽略这一条\"的降级。
    """

    seen: set[str] = set()
    problems: list[str] = []
    for match in _KEYFRAME_REF.finditer(text):
        index = int(match.group(1))
        if index < cell_count:
            continue
        token = f"K{index}"
        if token in seen:
            continue
        seen.add(token)
        problems.append(token)
    return problems


def _format_seconds(value: float) -> str:
    """时间段里的秒数：整秒不写小数点，非整秒最多两位。"""

    rounded = round(value, 2)
    if rounded == int(rounded):
        return str(int(rounded))
    return f"{rounded:.2f}".rstrip("0").rstrip(".")


def _segment_windows(duration_seconds: float, count: int) -> list[tuple[float, float]]:
    """把总时长均分给各段：4 格 / 8 秒 → 每段 2 秒，末段收口到总时长。"""

    if count <= 0:
        return []
    step = duration_seconds / count
    return [
        (round(index * step, 2), round(duration_seconds if index == count - 1 else (index + 1) * step, 2))
        for index in range(count)
    ]


def split_action_segments(action: str, duration_seconds: float, cell_count: int) -> list[ActionSegment] | None:
    """把 ``0-2秒：…`` 形态的正文切成逐段；切不出来时返回 ``None``（编辑器退化为单框）。

    - 段数按当前宫格格数对齐：多出来的段并进末段（不静默丢字），不足的段留空；
    - 时间段按 :func:`_segment_windows` 均分重排，正文不动（改时长不丢内容）；
    - 没有任何时间段标记时返回 ``None``——存量条目不强转、不清空（11.8 退化）。
    """

    if cell_count <= 0:
        return None
    text = action.strip()
    if not text:
        return None
    marks = list(_SEGMENT_MARK.finditer(text))
    if not marks:
        return None

    texts: list[str] = []
    for position, mark in enumerate(marks):
        end = marks[position + 1].start() if position + 1 < len(marks) else len(text)
        texts.append(_clean_lines(text[mark.end() : end].splitlines()))
    if len(texts) > cell_count:
        texts = [*texts[: cell_count - 1], "\n".join(part for part in texts[cell_count - 1 :] if part)]
    texts.extend([""] * (cell_count - len(texts)))
    windows = _segment_windows(duration_seconds, cell_count)
    return [ActionSegment(start=start, end=end, text=body) for (start, end), body in zip(windows, texts, strict=True)]


def join_action_segments(segments: Sequence[ActionSegment], duration_seconds: float) -> str:
    """把逐段正文写回 ``0-2秒：…`` 形态，时间段按当前时长重排。

    与 :func:`split_action_segments` 同一出口：来回一遍正文不漂移，只有时间段跟着时长走。
    """

    lines: list[str] = []
    for index, segment in enumerate(segments):
        start, end = (
            _segment_windows(duration_seconds, len(segments))[index]
            if duration_seconds > 0
            else (segment.start, segment.end)
        )
        body = segment.text.strip()
        lines.append(f"{_format_seconds(start)}-{_format_seconds(end)}秒：{body}")
    return "\n".join(lines)


def format_action_segments(action: str) -> str:
    """把 ``0-3秒：…`` 的时间段正文规范成一行一段；没有时间段标记时原样返回。

    模型常把多个时间段写进同一行，而编辑器与视频输入都按行识别时间段。这里只补行分隔、统一
    段头写法，不改段落正文、不重排时间；段数与总时长是否连续不在这里判定。
    """

    text = action.strip()
    if not text:
        return text
    marks = list(_SEGMENT_ANYWHERE.finditer(text))
    if not marks:
        return text
    lines: list[str] = []
    prefix = text[: marks[0].start()].strip()
    if prefix:
        lines.append(prefix)
    for position, mark in enumerate(marks):
        end = marks[position + 1].start() if position + 1 < len(marks) else len(text)
        body = " ".join(text[mark.end() : end].split())
        if not body:
            continue
        start = _format_seconds(float(mark.group(1)))
        finish = _format_seconds(float(mark.group(2)))
        lines.append(f"{start}-{finish}秒：{body}")
    return "\n".join(lines) if len(lines) > (1 if prefix else 0) else text


__all__ = [
    "SCENE_REVISION_LENGTH",
    "ActionSegment",
    "SceneShots",
    "ShotFrame",
    "format_action_segments",
    "format_grid_prompt",
    "join_action_segments",
    "keyframe_reference_problems",
    "parse_grid_prompt_cells",
    "parse_scene_shots",
    "scene_revision_of",
    "shot_scene_text",
    "split_action_segments",
    "strip_scene_dialogue_lines",
]
