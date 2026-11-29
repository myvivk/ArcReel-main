"""
Prompt 工具函数

提供结构化 Prompt 到 YAML 格式的转换功能。
"""

import logging
import re
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, replace
from typing import TYPE_CHECKING, Any, Literal, get_args

import yaml

from lib.project.asset_types import (
    asset_name_comparison_key,
    normalize_asset_bucket,
    normalize_asset_name,
)
from lib.prompts.model_specs import VideoPromptSpec, camera_bracket, camera_phrase
from lib.prompts.prompt_style import normalize_style_value
from lib.prompts.prompt_templates.builtin import builtin_templates
from lib.prompts.reference_image_numbering import REFERENCE_IMAGES_KEY
from lib.references.text_parser import mention_spans, split_speech_line
from lib.script.grid.keyframe_selection import selected_shot_indices
from lib.script.script_models import CameraMotion, ShotType

if TYPE_CHECKING:
    from lib.script.storyboard_sequence import StoryboardVideoSlots

logger = logging.getLogger(__name__)

# 提示词 YAML 的行宽上限。PyYAML 默认 80 列，超宽的纯量会在 ASCII 空格处折成多行——
# 英文 / 越南语提示词几乎每个值都超 80 列，折行会把原文塞进换行再喂给供应商。取一个任何
# 提示词都达不到的值，值内容与作者所写逐字一致。
_PROMPT_YAML_WIDTH = 1_000_000


def _dump_prompt_yaml(ordered: Mapping[str, Any]) -> str:
    """提示词各段共用的 YAML 序列化：键序保持插入序、Unicode 原样、块式布局、不折行。"""
    return yaml.dump(
        dict(ordered),
        allow_unicode=True,
        default_flow_style=False,
        sort_keys=False,
        width=_PROMPT_YAML_WIDTH,
    )


# 提示词正文里的排除项行：``Avoid:`` 顶行起，前缀后是本行的排除项措辞。识别按前缀而非整行——
# 纯文本回贴带回来的可能是任一历史版本的完整声明（如不含 Logo 的旧行），整行比对只认得出被写死
# 的那一版。冒号后只吃空格与制表符，换行不进前缀。
_AVOID_LINE = re.compile(r"^Avoid:[ \t]*(.*)$")

# 排除项拼接与追加到负向节点字面值时的分隔符。
_AVOID_SEPARATOR = "，"

# 正文里连续空行的塌缩上限：删掉 Avoid 行后留下的空行按此并成一个，与模版引擎对自身产生的连续
# 换行所做的塌缩同一口径。
_BLANK_RUN = re.compile(r"\n{3,}")

# 预设选项：真相源是 lib.script.script_models 的 Literal 词表，此处派生避免双写漂移
SHOT_TYPES: list[str] = list(get_args(ShotType))
CAMERA_MOTIONS: list[str] = list(get_args(CameraMotion))


def image_prompt_to_yaml(
    image_prompt: dict, project_style: str, *, reference_images: str = "", style_description: str = ""
) -> str:
    """
    将 imagePrompt 结构转换为 YAML 格式字符串

    Args:
        image_prompt: segment 中的 image_prompt 对象，结构为：
            {
                "scene": "场景描述",
                "composition": {
                    "shot_type": "镜头类型",
                    "lighting": "光线描述",
                    "ambiance": "氛围描述"
                }
            }
        project_style: 项目级风格设置（从 project.json 读取）
        reference_images: 参考图类型声明行的值（``lib.prompts.reference_image_numbering``），非空时作为
            ``Reference_Images`` 键插在风格块与 ``Scene`` 之间
        style_description: 项目风格描述

    Returns:
        YAML 格式字符串，键序 Style / Visual style / Reference_Images / Scene / Composition / Avoid
    """
    ordered: dict[str, Any] = {"Scene": image_prompt["scene"]}
    ordered["Composition"] = {
        "shot_type": image_prompt["composition"]["shot_type"],
        "lighting": image_prompt["composition"]["lighting"],
        "ambiance": image_prompt["composition"]["ambiance"],
    }
    return (
        builtin_templates.render(
            "storyboard/image",
            style=normalize_style_value(project_style),
            style_description=normalize_style_value(style_description),
            reference_images=yaml_section({REFERENCE_IMAGES_KEY: reference_images}) if reference_images else "",
            structured_body=_dump_prompt_yaml(ordered).rstrip(),
            text_body="",
        )
        + "\n"
    )


def require_storyboard_scene(image_prompt: Mapping[str, Any]) -> str:
    """Return the trimmed ``scene`` of a structured storyboard prompt, or raise ``ValueError``.

    Single criterion for what counts as a usable ``scene``: the enqueue guard
    (``TaskSpec.from_request``) and the rendering projection below both call it, so a prompt
    accepted at submission is exactly one the renderer can project.
    """

    scene = image_prompt.get("scene")
    if not isinstance(scene, str) or not scene.strip():
        raise ValueError("image_prompt.scene must be a non-empty string")
    return scene.strip()


def project_storyboard_image_prompt(image_prompt: object, project_style: str) -> tuple[str | dict[str, Any], str]:
    """Project one script prompt into the canonical semantics shared by rendering and currency."""

    if isinstance(image_prompt, str):
        prompt = image_prompt.strip()
        if not prompt:
            raise ValueError("image_prompt must not be empty")
        return prompt, project_style
    if not isinstance(image_prompt, Mapping):
        raise ValueError("image_prompt must be a string or object")
    scene = require_storyboard_scene(image_prompt)
    raw_composition = image_prompt.get("composition")
    composition = raw_composition if isinstance(raw_composition, Mapping) else {}
    return (
        {
            "scene": scene,
            "composition": {
                "shot_type": str(composition.get("shot_type") or "Medium Shot"),
                "lighting": str(composition.get("lighting") or ""),
                "ambiance": str(composition.get("ambiance") or ""),
            },
        },
        project_style,
    )


def video_prompt_to_yaml(video_prompt: dict, *, negative_style: str = "avoid") -> str:
    """
    将 videoPrompt 结构转换为 YAML 格式字符串

    Args:
        video_prompt: segment 中的 video_prompt 对象，结构为：
            {
                "action": "动作描述",
                "camera_motion": "摄像机运动",
                "ambiance_audio": "环境音效描述",
                "dialogue": [{"speaker": "角色名", "line": "台词"}],
                "voice_profiles": [{"Speaker": "角色名", "Voice_Style": "声音风格"}]
            }

    Returns:
        YAML 格式字符串，以 ``Avoid`` 反向约束键收尾
    """
    dialogue = [{"Speaker": d["speaker"], "Line": d["line"]} for d in video_prompt.get("dialogue", [])]
    voice_profiles = video_prompt.get("voice_profiles") or []

    ordered: dict[str, Any] = {}
    # Voice_Profiles 是集中声明段，须在顶部：调用方已按 dialogue speaker ∩ 非空 voice_style
    # 角色资产派生好列表，此处只负责按序注入，不做二次过滤。
    if voice_profiles:
        ordered["Voice_Profiles"] = voice_profiles
    ordered["Action"] = video_prompt["action"]
    ordered["Camera_Motion"] = video_prompt["camera_motion"]
    ordered["Ambiance_Audio"] = video_prompt.get("ambiance_audio", "")

    # 仅在有对话时添加 Dialogue 字段
    if dialogue:
        ordered["Dialogue"] = dialogue
    # 旁白（画外音 / 说书原文 / 口播）：只有本次请求决定把旁白交给视频模型时才出现在这里。
    raw_narration = video_prompt.get("narration")
    narration = (
        [line for line in raw_narration if isinstance(line, str) and line.strip()]
        if isinstance(raw_narration, list)
        else []
    )
    if narration:
        ordered["Narration"] = narration
    return (
        builtin_templates.render(
            "storyboard/video", body=_dump_prompt_yaml(ordered).rstrip(), video_prompt_negative=negative_style
        )
        + "\n"
    )


def _render_shot_sequence_prompt(prompt: dict[str, Any]) -> str:
    shots = prompt.get("shot_sequence")
    if not isinstance(shots, list) or not shots:
        raise ValueError("prompt.shot_sequence must be a non-empty array")
    lines: list[str] = []
    for index, raw_shot in enumerate(shots, start=1):
        if not isinstance(raw_shot, Mapping):
            continue
        title = str(raw_shot.get("title") or f"镜头{index}").strip()
        lines.append(f"{title}：")
        fields = (
            ("时间线", "timeline"),
            ("景别", "shot_size"),
            ("焦段", "lens"),
            ("角度", "angle"),
            ("构图", "composition"),
            ("参考图", "references"),
            ("画面描述", "description"),
            ("运镜", "camera_motion"),
            ("声音/对白", "audio"),
        )
        for label, key in fields:
            value = raw_shot.get(key)
            if isinstance(value, list):
                value = ", ".join(str(entry) for entry in value if str(entry).strip())
            if value is not None and str(value).strip():
                lines.append(f"{label}：{str(value).strip()}")
        lines.append("")
    rendered = "\n".join(lines).strip()
    if not rendered:
        raise ValueError("prompt.shot_sequence must contain a valid shot")
    return rendered


def normalize_video_prompt(prompt: object, *, negative_style: str = "avoid") -> str:
    """Normalize the exact text sent to a video provider."""

    if isinstance(prompt, str):
        if not prompt.strip():
            raise ValueError("prompt must not be empty")
        body, _ = split_avoid_lines(prompt)
        return builtin_templates.render("storyboard/video", body=body.rstrip(), video_prompt_negative=negative_style)
    if not isinstance(prompt, dict):
        raise ValueError("prompt must be a string or object")
    if "shot_sequence" in prompt:
        return builtin_templates.render(
            "storyboard/video",
            body=_render_shot_sequence_prompt(prompt).rstrip(),
            video_prompt_negative=negative_style,
        )
    if not is_structured_video_prompt(prompt):
        raise ValueError("prompt must be a string or include action/camera_motion")

    action_text = str(prompt.get("action", "")).strip()
    if not action_text:
        raise ValueError("prompt.action must not be empty")
    dialogue = prompt.get("dialogue", [])
    if dialogue is None:
        dialogue = []
    if not isinstance(dialogue, list):
        raise ValueError("prompt.dialogue must be an array")

    normalized_dialogue = []
    for item in dialogue:
        if not isinstance(item, dict):
            continue
        speaker = str(item.get("speaker", "") or "").strip()
        line = str(item.get("line", "") or "").strip()
        if speaker or line:
            normalized_dialogue.append({"speaker": speaker, "line": line})

    raw_narration = prompt.get("narration")
    normalized_narration = (
        [line.strip() for line in raw_narration if isinstance(line, str) and line.strip()]
        if isinstance(raw_narration, list)
        else []
    )

    normalized_prompt: dict[str, Any] = {
        "action": action_text,
        "camera_motion": str(prompt.get("camera_motion", "") or "") or "Static",
        "ambiance_audio": str(prompt.get("ambiance_audio", "") or ""),
        "dialogue": normalized_dialogue,
        "voice_profiles": prompt.get("voice_profiles") or [],
        "narration": normalized_narration,
    }
    return video_prompt_to_yaml(normalized_prompt, negative_style=negative_style).rstrip()


@dataclass(frozen=True, slots=True)
class VideoReferenceLabel:
    """随请求实际发出的一张参考图：正文标签与类型，编号（图N）即它在序列中的位置。"""

    label: str
    kind: Literal["character", "scene", "prop", "product", "keyframe", "frame", "extra"] = "extra"
    source_shot: int | None = None


_REFERENCE_KIND_DESCRIPTIONS: dict[str, str] = {
    "character": "角色参考图",
    "scene": "场景参考图",
    "prop": "道具参考图",
    "product": "商品参考图",
    "extra": "补充参考图",
}

#: Ref2VA 的 ``<Subject N>`` 定义用语：官方把「可复用的可见内容」定义为 Subject，
#: 只有真正作为构图锚点的图才保留 ``<Picture N>``。键与上面的类型一一对应。
_REFERENCE_KIND_SUBJECT_NOUNS: dict[str, str] = {
    "character": "character",
    "scene": "location",
    "prop": "prop",
    "product": "product",
    "extra": "reference element",
}

#: Ref2VA 的 ``retention_analysis`` 关系标记（官方固定英文值）。
_RETENTION_FULL = "fully_preserved"

_SUBJECT_MARKER = re.compile(r"<Subject (\d+)>")
_PICTURE_MARKER = re.compile(r"<Picture (\d+)>")
_SHOT_MARKER = re.compile(r"\[Shot (\d+)\]")

_SEGMENT_HEAD = re.compile(r"(\d+(?:\.\d+)?)\s*[-–—]\s*(\d+(?:\.\d+)?)\s*秒\s*[：:]")


def _format_marker(seconds: float) -> str:
    total = max(0.0, float(seconds))
    minutes = int(total // 60)
    return f"{minutes:02d}:{total - minutes * 60:06.3f}"


def _action_segments(action: str) -> list[tuple[float, float, str]]:
    """把 ``0-3秒：…`` 正文拆成时间段；开头有非时间段文本即整体放弃（不猜）。"""

    matches = list(_SEGMENT_HEAD.finditer(action))
    if not matches or action[: matches[0].start()].strip():
        return []
    segments: list[tuple[float, float, str]] = []
    for index, match in enumerate(matches):
        end = matches[index + 1].start() if index + 1 < len(matches) else len(action)
        body = action[match.end() : end].strip().strip("；;，,").strip()
        segments.append((float(match.group(1)), float(match.group(2)), body))
    return segments


def _label_connector(label: str) -> str:
    return ": " if label.isascii() else "："


def _is_english(language: str | None) -> bool:
    return bool(language) and language.strip().casefold().startswith(("en", "english"))


#: 英文正文句首的常用限定词：``At 00:04.000, cut to The camera...`` 里的 ``The`` 要小写。
_ENGLISH_LEAD_IN_WORDS = frozenset({"The", "A", "An", "She", "He", "They", "It", "His", "Her", "Its", "Their"})


def _english_continuation(text: str) -> str:
    """把英文段首的限定词改成小写，接在 ``cut to`` 后面；其余文本原样返回。"""

    head, sep, rest = text.partition(" ")
    if head in _ENGLISH_LEAD_IN_WORDS:
        return f"{head[:1].lower()}{head[1:]}{sep}{rest}"
    return text


def _camera_sentence(motion: str, language: str | None) -> str:
    phrase = camera_phrase(motion, "English" if _is_english(language) else "中文")
    if not phrase:
        return ""
    if _is_english(language):
        return f"{phrase[:1].upper()}{phrase[1:]}."
    return f"{phrase}。"


def _spec_body(
    prompt: dict[str, Any] | str,
    spec: VideoPromptSpec,
    language: str | None,
    placements: Mapping[int, Sequence[str]] | None = None,
) -> str:
    """按 spec 的正文单位投影 ``action``（含运镜落点）；文本形态原样作正文。

    ``placements`` 是「段号 → 该段要内联的台词行」，只由 ``anchor="shot"`` 的方言传入；
    其余方言传 ``None``，行为与旧版逐字一致。
    """

    if isinstance(prompt, str):
        return prompt.strip()
    action = str(prompt.get("action") or "").strip()
    camera = str(prompt.get("camera_motion") or "").strip()
    raw_shot_cameras = prompt.get("shot_cameras")
    shot_cameras: list[str | None] = (
        [value if isinstance(value, str) and value else None for value in raw_shot_cameras]
        if isinstance(raw_shot_cameras, list)
        else []
    )

    if spec.body.unit == "seconds":
        lines = [line for line in action.splitlines() if line.strip()]
        if spec.camera.mode == "bracket":
            rendered: list[str] = []
            for index, line in enumerate(lines):
                motion = (shot_cameras[index] if index < len(shot_cameras) else None) or camera
                bracket = camera_bracket(motion) if motion else ""
                rendered.append(f"{bracket} {line}".strip() if bracket else line)
            return "\n".join(rendered)
        if camera and spec.camera.mode in {"inline", "natural"}:
            sentence = _camera_sentence(camera, language)
            if sentence:
                return f"{action} {sentence}".strip()
        return action

    segments = _action_segments(action)
    if not segments:
        segments = [(0.0, 0.0, action)]
    blocks: list[str] = []
    for index, (start, _end, text) in enumerate(segments, start=1):
        header = spec.body.open.format(n=index) if spec.body.open else ""
        if spec.body.unit == "shots_en" and prompt.get("continuous_shot") is True:
            header = "[Shot 1] " if index == 1 else ""
            block = f"{header}At {_format_marker(start)}, within the same continuous shot, {text}"
        elif spec.body.unit == "prose":
            block = text
        elif spec.body.unit == "shots_en":
            # ``first_no_time`` 控制首段是否省略时间码；官方 H3 的 [Shot 1] 不带时间码。
            english_body = _is_english(language) or str(
                getattr(spec, "authoring_language", "") or ""
            ).casefold().startswith("en")
            if (index == 1 and spec.body.first_no_time) or spec.body.time != "marker":
                block = f"{header} {_english_continuation(text) if english_body and index > 1 else text}".strip()
            else:
                cut = "cut to " if _is_english(language) else ""
                block = (
                    f"{header} At {_format_marker(start)}, {cut}{_english_continuation(text) if english_body else text}"
                )
        else:
            block = f"{header}{text}"
        inline = placements.get(index) if placements else None
        if inline:
            block = f"{block} {' '.join(inline)}"
        blocks.append(block)
    body = " ".join(blocks) if spec.body.unit == "prose" else "\n".join(blocks)

    if spec.camera.mode == "bracket":
        rendered = []
        for index, line in enumerate(body.splitlines()):
            motion = (shot_cameras[index] if index < len(shot_cameras) else None) or camera
            bracket = camera_bracket(motion) if motion else ""
            rendered.append(f"{bracket} {line}".strip() if bracket else line)
        return "\n".join(rendered)
    if camera and spec.camera.mode in {"inline", "natural"}:
        sentence = _camera_sentence(camera, language)
        if sentence:
            body = f"{body} {sentence}"
    return body


def _spec_sound(prompt: dict[str, Any] | str, spec: VideoPromptSpec) -> str:
    if isinstance(prompt, str):
        return ""
    ambiance = str(prompt.get("ambiance_audio") or "").strip()
    if not ambiance:
        return ""
    if spec.sound.mode == "section":
        # H3 的 overall_soundscape 是英文段：作者给的逐镜声景按中文标点拼接，
        # 这里统一成英文句读，避免英文正文里混进「；」「。」。
        ambiance = ambiance.replace("；", "; ").replace("。", ". ")
        ambiance = re.sub(r"\.\s*;", ";", ambiance)
        ambiance = re.sub(r"(?:\.\s*){2,}", ". ", ambiance).strip()
        if ambiance and not ambiance.endswith("."):
            ambiance += "."
    return f"{spec.sound.label}{_label_connector(spec.sound.label)}{ambiance}"


def _subject_positions(references: Sequence[VideoReferenceLabel]) -> dict[int, int]:
    """参考图位置 → ``<Subject N>`` 编号。

    官方 Ref2VA 把角色 / 场景 / 道具这类可复用内容定义为 ``<Subject N>``，把真正作为
    构图锚点的关键帧定义为 ``<Picture N>``；两套编号互不相同。这里按参考图的实际下发
    顺序给非关键帧资产编 Subject 号，编号即正文里的指认。
    """

    return {
        position: index
        for index, position in enumerate(
            (position for position, reference in enumerate(references, start=1) if reference.kind != "keyframe"),
            start=1,
        )
    }


#: H3 正文里的定时切换标记：``[Shot 2] At 00:03.400, cut to``。
_SHOT_AT_MARKER = re.compile(r"\[Shot (\d+)\]\s+At\s+(\d{1,2}):(\d{2}(?:\.\d+)?)")


def _first_dialogue_anchor(numbered: str) -> tuple[int, float] | None:
    """第一条 ``<d>`` 台词所在的镜头号与起始秒；没有台词返回 ``None``。

    用来给 H3 补一句「第一句台词之前不许说话」：模型看到画面里有老者，容易自己加人声，
    只写台词行不写起始静默约束时，开头会冒出剧本里没有的说话声。
    """

    first = numbered.find("<d>")
    if first < 0:
        return None
    matches = list(_SHOT_AT_MARKER.finditer(numbered[:first]))
    if not matches:
        return None
    match = matches[-1]
    times = list(re.finditer(r"\bAt\s+(\d{1,2}):(\d{2}(?:\.\d+)?)", numbered[:first]))
    timing = times[-1] if times else None
    seconds = (
        int(timing.group(1)) * 60 + float(timing.group(2))
        if timing is not None
        else int(match.group(2)) * 60 + float(match.group(3))
    )
    return int(match.group(1)), seconds


def _keyframe_shot_numbers(
    keyframe_entries: Sequence[tuple[int, str]],
    shot_count: int,
) -> list[int]:
    """关键帧 ``K{n}`` → 它锚定的 ``[Shot N]`` 段号。

    本项目的分镜提示词按 3–4 秒一段写，一段对应一张 K 帧；``K0`` 就是 [Shot 1] 的
    开场构图，``K1`` 进入 [Shot 2]。宫格格数多于正文段数时，尾格是最后一镜的定格，
    因此按最后一个 ``[Shot N]`` 收口，不声明不存在的段。标签不是 ``K{n}`` 时按出现序退回。
    """

    last_shot = max(1, shot_count)
    if len(keyframe_entries) < last_shot:
        return [index + 1 for index in selected_shot_indices(last_shot, len(keyframe_entries))]
    numbers: list[int] = []
    for index, (_position, label) in enumerate(keyframe_entries, start=1):
        match = re.fullmatch(r"\s*[Kk](\d+)\s*", label)
        numbers.append(min(int(match.group(1)) + 1 if match is not None else index, last_shot))
    return numbers


def _speaker_subject_label(speaker: str, references: Sequence[VideoReferenceLabel] | None) -> str:
    """说话人若在同一请求的参考图里，台词前挂 ``<Subject N>``；否则只留名字。

    官方 §5.4：参考主体自己发声时写 ``<Subject N> (Sx)``；``<Picture N>`` 只留给构图锚点。
    """

    if not speaker or not references:
        return speaker
    subject_positions = _subject_positions(references)
    for position, reference in enumerate(references, start=1):
        if reference.kind != "keyframe" and reference.label == speaker:
            subject = subject_positions.get(position)
            return f"<Subject {subject}>" if subject is not None else speaker
    return speaker


@dataclass(frozen=True, slots=True)
class _DialogueLine:
    """一条待落位的台词：渲染好的 `<d>` 文本 + 可选的段号 / 秒级锚点。"""

    speaker: str
    text: str
    at: float | None = None
    shot: int | None = None
    #: 画外发声：角色不在这句台词的画面里。提示词按旁白的写法标 off-screen，不做口型。
    off_screen: bool = False


@dataclass(frozen=True, slots=True)
class _NarrationLine:
    """一条待落位的旁白：原始文本 + 可选的段号 / 秒级锚点。

    旁白没有画面里的说话人，``speaker`` 只用来在提示词里说明「这句是画外传来谁的声音」——
    它不参与口型，也不进 H3 的 ``(S1) says`` 编号。``text`` 保存**未渲染**的原文，
    ``<d>`` 包装由渲染那一处只做一次。
    """

    text: str
    speaker: str | None = None
    at: float | None = None
    shot: int | None = None


def _as_seconds(value: object) -> float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    seconds = float(value)
    return seconds if seconds >= 0 else None


def _as_shot(value: object) -> int | None:
    if isinstance(value, bool) or not isinstance(value, int):
        return None
    return value if value >= 1 else None


def _dialogue_speaker_key(entry: Mapping[str, Any]) -> str:
    speaker = normalize_asset_name(str(entry.get("speaker") or "").strip())
    variant = str(entry.get("speaker_variant") or "").strip()
    return f"{speaker}:member:{variant}" if variant else speaker


def _dialogue_speaker_ids(prompt: object) -> dict[str, int]:
    """按实际发声顺序给说话人分配稳定编号；同一角色跨镜头复用同一 ``(Sx)``。

    这是 MiniMax H3 的官方口径（Prompting Guidance §4.4 / Ref2VA §5.4）：编号属于说话人而不是
    台词行，同一角色说几句都是同一个 ``(Sx)``；不发声的角色不占编号。
    """

    if not isinstance(prompt, Mapping):
        return {}
    dialogue = prompt.get("dialogue")
    if not isinstance(dialogue, list):
        return {}
    ids: dict[str, int] = {}
    for entry in dialogue:
        if not isinstance(entry, Mapping):
            continue
        if not str(entry.get("line") or "").strip():
            continue
        speaker = _dialogue_speaker_key(entry)
        if speaker and speaker not in ids:
            ids[speaker] = len(ids) + 1
    return ids


def _dialogue_lines(
    prompt: dict[str, Any] | str,
    language: str | None,
    references: Sequence[VideoReferenceLabel] | None,
    *,
    audio_speakers: Sequence[str] = (),
    speaker_ids: Mapping[str, int] | None = None,
) -> list[_DialogueLine]:
    """把 ``dialogue`` 渲染成 H3 台词行；保留 ``at`` / ``shot`` 锚点供内联使用。

    说话人编号按角色稳定复用；``audio_speakers`` 非空时，每一句台词都在 ``<d>`` 之前
    写明 ``using the voice timbre referenced from <Audio N>``（官方 §5.4 的写法）。
    只在角色第一次开口或换人时补一次不够：同一角色连说两句时，H3 会把上一句的音色
    或相邻角色的音色延续到下一句，后一句就换了人。
    """

    if isinstance(prompt, str):
        return []
    ids = dict(speaker_ids) if speaker_ids is not None else _dialogue_speaker_ids(prompt)
    audio_index = {normalize_asset_name(speaker): index for index, speaker in enumerate(audio_speakers, 1)}
    dialogue = prompt.get("dialogue")
    if not isinstance(dialogue, list):
        return []
    language_tag = "English" if _is_english(language) else "Chinese"
    lines: list[_DialogueLine] = []
    for entry in dialogue:
        if not isinstance(entry, Mapping):
            continue
        line = str(entry.get("line") or "").strip()
        if not line:
            continue
        speaker = str(entry.get("speaker") or "").strip()
        off_screen = entry.get("off_screen") is True
        speaker_key = normalize_asset_name(speaker)
        speaker_id = ids.get(_dialogue_speaker_key(entry))
        audio_number = audio_index.get(speaker_key)
        # 官方 Ref2VA §5.4：音色写在 <d> 之前的说话人短语里，模型才会在生成这一句时
        # 取对应的参考音频；写在 <d> 之后对已经生成的声音没有约束力。
        audio_phrase = (
            f", using the voice timbre referenced from <Audio {audio_number}>" if audio_number is not None else ""
        )
        spoken = f"<d>[{language_tag}] {line}</d>"
        identity = _speaker_subject_label(speaker, references)
        variant = str(entry.get("speaker_variant") or "").strip()
        if variant:
            identity = f"the distinct member {variant} of {identity}"
        if speaker_id is not None:
            identity = f"{identity} (S{speaker_id})".strip()
        head = f"{identity} " if identity else ""
        if off_screen:
            # 官方的画外音写法：说话人保留稳定编号，写明是 off-screen voiceover，并要求画面里
            # 的角色闭口——否则 H3 会把画外台词演成画面人物的口型。
            text = (
                f"{head}says in an off-screen voiceover{audio_phrase}: {spoken}"
                " The on-screen character does not articulate or lip-sync this voiceover;"
                " use eyes, gaze, and posture for the authored inner reaction, not speech mouth movements;"
                " keep the mouth at rest except for explicitly authored non-speech actions,"
                " then return it to rest. Do not turn those actions into speech mouth movements."
            )
        else:
            text = f"{head}says{audio_phrase}: {spoken}"
        at = _as_seconds(entry.get("at"))
        if at is not None:
            text = f"At {_format_marker(at)}, {text}"
        lines.append(
            _DialogueLine(
                speaker=speaker,
                text=text,
                at=at,
                shot=_as_shot(entry.get("shot")),
                off_screen=off_screen,
            )
        )
    return lines


def _anchor_index(
    item: _DialogueLine | _NarrationLine,
    segments: Sequence[tuple[float, float, str]],
) -> int | None:
    """一条台词落在第几段：显式 ``at`` → 显式 ``shot`` → 说话人最后出现的段。

    没有锚点的老数据只能靠“说话人在正文里最后出现的那一段”兜底：台词通常在这句动作之后
    出口，取最后一段比取第一段更接近实际说话时刻；要精确对位请在 utterance 上补 ``at``。

    人物可见性冲突由上游调整构图或声源，不在渲染时改变显式时间。
    """

    count = len(segments)
    if item.at is not None:
        at = item.at
        index = next(
            (index for index, (start, end, _text) in enumerate(segments, start=1) if start <= at < end),
            None,
        )
        if index is None:
            # 时间码落在段外：取最近段，不丢台词。
            index = min(range(1, count + 1), key=lambda i: abs(segments[i - 1][0] - at))
    elif item.shot is not None and 1 <= item.shot <= count:
        index = item.shot
    elif not item.speaker:
        return None
    else:
        mentions = [index for index, (_s, _e, text) in enumerate(segments, start=1) if item.speaker in text]
        return mentions[-1] if mentions else None

    return index


def _place_dialogue(
    lines: Sequence[_DialogueLine],
    segments: Sequence[tuple[float, float, str]],
) -> tuple[dict[int, list[str]], list[_DialogueLine]]:
    """把台词分到各分镜段；落不了位的（无锚点、说话人没出现在正文）留给兜底段落。

    台词始终服从作者时间；画面与声源冲突由上游返修，不静默移动台词。
    """

    placed: dict[int, list[str]] = {}
    pending: list[_DialogueLine] = []
    if not segments:
        return placed, list(lines)
    for item in lines:
        index = _anchor_index(item, segments)
        if index is None:
            pending.append(item)
            continue
        placed.setdefault(index, []).append(item.text)
    return placed, pending


def _spec_dialogue(
    prompt: dict[str, Any] | str,
    spec: VideoPromptSpec,
    language: str | None,
    references: Sequence[VideoReferenceLabel] | None = None,
) -> str:
    if isinstance(prompt, str):
        return ""
    if spec.dialogue.mode == "h3":
        # H3 只认原句位置的 <d>[语言] 原文</d>；台词另起一段或写成 YAML 都会被当成旁白文本。
        return "\n".join(item.text for item in _dialogue_lines(prompt, language, references))
    dialogue = prompt.get("dialogue")
    if not isinstance(dialogue, list):
        return ""
    entries = [
        (str(entry.get("speaker") or "").strip(), str(entry.get("line") or "").strip())
        for entry in dialogue
        if isinstance(entry, Mapping) and str(entry.get("line") or "").strip()
    ]
    if not entries:
        return ""
    if spec.dialogue.mode == "block":
        return yaml_section({"Dialogue": [{"Speaker": speaker, "Line": line} for speaker, line in entries]})
    lines: list[str] = []
    for speaker, line in entries:
        quoted = f"{spec.dialogue.open_quote}{line}{spec.dialogue.close_quote}"
        if _is_english(language):
            lines.append(f"{speaker} says: {quoted}")
        else:
            lines.append(f"{speaker}说：{quoted}")
    return "\n".join(lines)


def _spec_exclusion(spec: VideoPromptSpec) -> str:
    """配乐 / 排除项的那一行；``avoid`` 交给模版，这里只处理 section 与 sentence。"""

    if spec.music.mode == "section":
        return f"{spec.music.label}: {spec.music.empty_value}"
    if spec.music.mode == "sentence" and spec.music.text.strip():
        return spec.music.text.strip()
    return ""


def _video_reference_declaration(references: Sequence[VideoReferenceLabel]) -> str:
    """``Reference_Images`` 行：按类型分组编号，关键帧合并成区间并带上 K 号。"""

    if not references:
        return ""
    groups: list[tuple[str, list[int]]] = []
    keyframes: list[tuple[int, str]] = []
    for position, reference in enumerate(references, start=1):
        if reference.kind == "keyframe":
            keyframes.append((position, reference.label))
            continue
        description = _REFERENCE_KIND_DESCRIPTIONS.get(reference.kind, "补充参考图")
        for existing, positions in groups:
            if existing == description:
                positions.append(position)
                break
        else:
            groups.append((description, [position]))
    parts = [
        f"{'、'.join(f'图{position}' for position in positions)}为{description}" for description, positions in groups
    ]
    if keyframes:
        positions = [position for position, _label in keyframes]
        labels = [label for _position, label in keyframes]
        span = f"图{positions[0]}" if len(positions) == 1 else f"图{positions[0]}–图{positions[-1]}"
        k_span = labels[0] if len(labels) == 1 else f"{labels[0]}–{labels[-1]}"
        parts.append(f"{span}为关键帧 {k_span}")
    return "Reference_Images: " + "；".join(parts) + "。"


def _figure_marker(position: int) -> str:
    """中文方言的参考图记号：``图N``。"""

    return f"图{position}"


def _picture_marker(position: int) -> str:
    """MiniMax H3 本地权重的参考图记号：``<Picture N>``（编号即实际连线顺序）。"""

    return f"<Picture {position}>"


def _apply_reference_numbers(
    text: str,
    references: Sequence[VideoReferenceLabel],
    *,
    marker: Callable[[int], str] = _figure_marker,
    keep_name: bool = True,
) -> str:
    """把 ``@名称`` / ``名称@[名称]`` 就地换成「名称图N」；名字只留一次，编号紧跟。

    旧式裸 ``@名称`` 会把后面连着的汉字一并吞进 mention（解析器按 CJK 连续段识别），
    这类 mention 按已登记标签做最长前缀匹配，只替换命中的名字，其余原样保留。
    """

    labels = [
        (reference.label, position)
        for position, reference in enumerate(references, start=1)
        if reference.kind != "keyframe"
    ]
    by_key = {asset_name_comparison_key(label): (label, position) for label, position in labels}
    ordered = sorted(labels, key=lambda item: -len(item[0]))
    spans = mention_spans(text)
    if not spans:
        return text
    parts: list[str] = []
    last = 0
    for start, end, name in spans:
        prefix = text[last:start]
        consumed, rest, number = name, "", None
        hit = by_key.get(asset_name_comparison_key(name))
        if hit is not None:
            consumed, number = hit[0], hit[1]
        else:
            for label, position in ordered:
                if name.startswith(label):
                    consumed, rest, number = label, name[len(label) :], position
                    break
        stripped = prefix.rstrip()
        trailing = prefix[len(stripped) :]
        if number is None:
            parts.append(prefix)
            if not stripped.endswith(name):
                parts.append(name)
        elif stripped.endswith(consumed):
            if keep_name:
                parts.append(prefix)
            else:
                # <Subject N> 的指认已经写进 subject_definitions，正文里名字可以省掉：
                # 「萧炎<Subject 1>」在 H3 里读起来像两个主体，不如直接 <Subject 1>。
                parts.append(stripped[: -len(consumed)] + trailing)
            parts.append(f"{marker(number)}{rest}")
        else:
            parts.append(prefix)
            parts.append(f"{consumed}{marker(number)}{rest}" if keep_name else f"{marker(number)}{rest}")
        last = end
    parts.append(text[last:])
    return "".join(parts)


def _number_video_references(
    text: str,
    references: Sequence[VideoReferenceLabel],
    *,
    pictures: bool = False,
    audio_speakers: Sequence[str] = (),
    speaker_ids: Mapping[str, int] | None = None,
) -> str:
    if pictures:
        subject_positions = _subject_positions(references)

        def marker(position: int) -> str:
            subject = subject_positions.get(position)
            return f"<Subject {subject}>" if subject is not None else _picture_marker(position)

        numbered = _apply_reference_numbers(text, references, marker=marker, keep_name=False)
        declaration = _picture_reference_declaration(references, audio_speakers, speaker_ids, numbered=numbered)
        keyframes = [(position, ref.label) for position, ref in enumerate(references, 1) if ref.kind == "keyframe"]
        shot_numbers = [int(number) for number in _SHOT_MARKER.findall(numbered)] or [1]
        fallback_shots = _keyframe_shot_numbers(keyframes, max(shot_numbers))
        picture_bindings: dict[int, list[str]] = {}
        for (position, _label), fallback_shot in zip(keyframes, fallback_shots, strict=True):
            shot = references[position - 1].source_shot or fallback_shot
            picture_bindings.setdefault(shot, []).append(f"<Picture {position}>")

        def bind_shot(match: re.Match[str]) -> str:
            pictures_for_shot = picture_bindings.get(int(match.group(2)))
            if not pictures_for_shot:
                return match.group(0)
            return (
                f"{match.group(1)} Use {', '.join(pictures_for_shot)} as this shot's composition "
                "and selected-state references in the listed order; preserve their framing and "
                "subject placement at the corresponding state, without borrowing another shot's "
                "keyframe. The authored action determines the opening and motion between states. "
            )

        numbered = re.sub(
            r"(?m)^(\[Shot (\d+)\](?: At \d{2}:\d{2}(?:\.\d+)?,)?)[ \t]*",
            bind_shot,
            numbered,
        )
        if declaration and "subject_definitions:" not in numbered:
            # 官方 Ref2VA 的六个段落按序排列：subject_definitions / summary /
            # retention_analysis / detailed_description / overall_soundscape / non_diegetic_music。
            numbered = f"{declaration}\n\n{numbered}"
        return numbered
    numbered = _apply_reference_numbers(text, references)
    declaration = _video_reference_declaration(references)
    if declaration and "Reference_Images:" not in numbered:
        numbered = f"{declaration}\n{numbered}"
    return numbered


def _marker_shots(text: str, marker: str) -> list[int]:
    """正文里某个参考记号出现在第几个 ``[Shot N]`` 段；按出现顺序去重。

    ``retention_analysis`` 记的是可见内容的出现位置，所以先剥掉 ``<d>`` 里的台词，
    并把画外音的说话人标签一并去掉：``<Subject 2> (S2) says in an off-screen voiceover``
    不代表这个人该镜出镜。画内的 ``(Sx) says`` 保留——说话人就在画面里。
    """

    visible = re.sub(r"<Subject \d+> \(S\d+\) says in an off-screen voiceover[^:]*:", "", text)
    visible = re.sub(r"<d>.*?</d>", "", visible, flags=re.DOTALL)
    hits: list[int] = []
    current: int | None = None
    for match in re.finditer(r"\[Shot (\d+)\]|" + re.escape(marker), visible):
        if match.group(0).startswith("[Shot"):
            current = int(match.group(1))
        elif current is not None and current not in hits:
            hits.append(current)
    return hits


def _subject_retention_text(reference: VideoReferenceLabel, position: int) -> str:
    """``<Subject N>`` 行里被保留的可见特征；只写该类型必然存在的维度，不编造细节。"""

    source = f"<Picture {position}>"
    if reference.kind == "character":
        return f"the character's identity, hairstyle, build, and costume from {source} are retained."
    if reference.kind == "scene":
        return f"the location's layout, furnishings, and lighting from {source} are retained."
    if reference.kind == "prop":
        return f"the prop's shape, material, and markings from {source} are retained."
    if reference.kind == "product":
        return f"the product's shape, material, and visible surface details from {source} are retained."
    return f"the visible details from {source} are retained."


def _picture_reference_declaration(
    references: Sequence[VideoReferenceLabel],
    audio_speakers: Sequence[str] = (),
    speaker_ids: Mapping[str, int] | None = None,
    *,
    numbered: str = "",
) -> str:
    """H3 本地权重的 Ref2VA 六段式声明（官方 ``h3-prompt-writing`` skill）。

    与官方格式逐项对齐：

    - 角色 / 场景 / 道具是可复用内容，定义为 ``<Subject N>``，源图只在定义里以
      ``<Picture P>`` 引用；只有关键帧保留独立的 ``<Picture N>`` 条目。
    - ``summary`` 用方括号任务类型开头，只复述参考关系，不引入新标签。
    - ``retention_analysis`` 为每个 Subject / Picture / Audio 各写一行，关系标记用官方
      固定英文值；画面出现位置从已经渲染好的正文里取，不靠猜。
    - ``detailed_description`` 段头在正文之前；``Audio N`` 只做音色参考，不复制原信号。
    """

    ids = speaker_ids or {}
    subject_positions = _subject_positions(references)
    keyframe_entries: list[tuple[int, str]] = []
    subject_lines: list[str] = []
    for position, reference in enumerate(references, start=1):
        if reference.kind == "keyframe":
            keyframe_entries.append((position, reference.label))
            continue
        subject = subject_positions[position]
        noun = _REFERENCE_KIND_SUBJECT_NOUNS.get(reference.kind, "reference element")
        source = f"<Picture {position}>"
        subject_lines.append(
            f"<Subject {subject}> is the {noun} {reference.label} shown in {source}, "
            f"preserving the identity and visible details of {source}."
        )
    shot_numbers = sorted({int(number) for number in _SHOT_MARKER.findall(numbered)}) or [1]
    keyframe_shots = _keyframe_shot_numbers(keyframe_entries, shot_numbers[-1])
    keyframe_shots = [
        references[position - 1].source_shot or shot
        for (position, _label), shot in zip(keyframe_entries, keyframe_shots, strict=True)
    ]
    for index, (position, label) in enumerate(keyframe_entries):
        shot = keyframe_shots[index]
        relation = (
            f"the composition and selected-state reference assigned exclusively to [Shot {shot}]; "
            "preserve its shot scale, viewpoint, and subject placement at that state, "
            "without forcing it onto the opening or ending"
        )
        subject_lines.append(f"<Picture {position}> is the storyboard keyframe {label}, {relation}.")
    for audio_position, speaker in enumerate(audio_speakers, start=1):
        sid = ids.get(normalize_asset_name(speaker))
        subject = _speaker_subject_label(speaker, references)
        suffix = f" (S{sid})" if sid is not None else ""
        subject_lines.append(f"<Audio {audio_position}> is the voice-timbre reference for {subject}{suffix}.")
    if not subject_lines:
        return ""

    # 本地权重走参考图模式：K 帧由 reference_image 下发，不是 first_frame/last_frame，
    # 所以任务类型是 reference generation，不是 keyframe completion。
    task_types = ["reference generation"]
    if audio_speakers:
        task_types.append("audio reference")
    summary_parts: list[str] = []
    if subject_positions:
        subject_labels = ", ".join(
            f"<Subject {subject}>" for _position, subject in sorted(subject_positions.items(), key=lambda item: item[1])
        )
        summary_parts.append(f"The target video is a {len(shot_numbers)}-shot sequence featuring {subject_labels}.")
    else:
        summary_parts.append(f"The target video is a {len(shot_numbers)}-shot sequence.")
    if keyframe_entries:
        summary_parts.append(
            "Storyboard-to-shot assignments are fixed: retain each assigned image's composition "
            "within its own shot, never swap or reorder shot assignments. The images reference "
            "selected states, while the authored description determines the opening state, "
            "action order, and camera path."
        )
    if re.search(r"硬切|\bhard[ -]cut\b", numbered, re.IGNORECASE):
        summary_parts.append(
            "At each explicitly authored hard-cut boundary, make an instantaneous edit at its "
            "stated time; do not replace that hard cut with a dissolve, fade, morph, or blended "
            "overlap of subjects and backgrounds. Preserve any other explicitly authored transitions."
        )
    if audio_speakers:
        audio_bindings: list[str] = []
        for audio_position, speaker in enumerate(audio_speakers, 1):
            label = _speaker_subject_label(speaker, references)
            speaker_id = ids.get(normalize_asset_name(speaker))
            who = f"{label} (S{speaker_id})" if speaker_id is not None else label
            audio_bindings.append(f"<Audio {audio_position}> guides {who}")
        summary_parts.append(
            "The speaking characters use the referenced voice timbres without replaying the reference audio; "
            + "; ".join(audio_bindings)
            + "."
        )
    if ids:
        speaker_labels = [
            f"{_speaker_subject_label(name.partition(':member:')[0], references)}"
            f"{(' member ' + name.partition(':member:')[2]) if ':member:' in name else ''} (S{speaker_id})"
            for name, speaker_id in sorted(ids.items(), key=lambda item: item[1])
        ]
        if len(speaker_labels) == 1:
            summary_parts.append(f"{speaker_labels[0]} is the only speaking character.")
        elif len(speaker_labels) == 2:
            summary_parts.append(f"{speaker_labels[0]} and {speaker_labels[1]} are the only speaking characters.")
        else:
            summary_parts.append(
                f"{', '.join(speaker_labels[:-1])}, and {speaker_labels[-1]} are the only speaking characters."
            )
    if ids:
        summary_parts.append(
            "For each dialogue line, only its assigned speaker articulates it; visible listeners "
            "remain silent and do not lip-sync that line. When the camera shows a listener during "
            "another character's line, preserve the assigned voice source and show only the authored "
            "listening reaction. Off-screen voiceover follows its explicit non-lip-sync instructions. "
            "Allow authored non-speech mouth actions without turning them into dialogue."
        )
    if (first_dialogue := _first_dialogue_anchor(numbered)) is not None:
        shot_number, start_seconds = first_dialogue
        if start_seconds > 0.05:
            summary_parts.append(
                f"No character speaks before {_format_marker(start_seconds)}; the first spoken line "
                f"begins at {_format_marker(start_seconds)} in [Shot {shot_number}]."
            )
        summary_parts.append(
            "Speak only the lines enclosed in <d>...</d> at their stated times; "
            "do not add any other speech, dialogue, narration, or voice-over."
        )
    summary = (f"[{' + '.join(task_types)}] " + " ".join(summary_parts)).rstrip()

    retention_lines: list[str] = []
    for position, reference in enumerate(references, start=1):
        if reference.kind == "keyframe":
            continue
        subject = subject_positions[position]
        shots = _marker_shots(numbered, f"<Subject {subject}>")
        appearance = (
            "appears in " + ", ".join(f"[Shot {number}]" for number in shots)
            if shots
            else "appears in the target video"
        )
        retention_lines.append(
            f"<Subject {subject}> ({appearance}): {_RETENTION_FULL} - {_subject_retention_text(reference, position)}"
        )
    for index, (position, _label) in enumerate(keyframe_entries):
        shot = keyframe_shots[index]
        retention_lines.append(
            f"<Picture {position}>: reference - a selected state within [Shot {shot}]; "
            "preserve subject identity and scene continuity without forcing the pictured state "
            "onto the opening or ending. Follow the authored action before and after this state."
        )
    for audio_position, speaker in enumerate(audio_speakers, start=1):
        label = _speaker_subject_label(speaker, references)
        speaker_id = ids.get(normalize_asset_name(speaker))
        who = f"{label} (S{speaker_id})" if speaker_id is not None else label
        retention_lines.append(
            f"<Audio {audio_position}>: reference - {who} follows <Audio {audio_position}>'s "
            "voice timbre and measured delivery without copying the original signal."
        )

    if keyframe_entries:
        anchors = ", ".join(f"<Picture {position}>" for position, _label in keyframe_entries)
        lead = (
            f"The storyboard references ({anchors}) depict selected states in their associated shots, "
            "with fixed shot membership and composition, not fixed first or last frames. "
            "Begin with the authored opening state and perform "
            "the described actions leading into and out of each reference state."
        )
        if len(shot_numbers) == 1:
            lead += " Connect the states through the authored continuous camera path without cuts."
    else:
        lead = "The target video depicts the following shots using the referenced subjects."

    blocks = [
        "subject_definitions:\n" + "\n".join(subject_lines),
        "summary:\n" + summary,
        "retention_analysis:\n" + "\n".join(retention_lines),
        "detailed_description:\n" + lead,
    ]
    return "\n\n".join(blocks)


def _prepare_video_prompt(
    prompt: object,
    item: Mapping[str, Any] | None,
    *,
    content_mode: str,
    voice_characters: dict[str, Any] | None,
    include_narration: bool = False,
) -> dict[str, Any] | str:
    """发声声明合并后的提示词形态（结构或文本）。

    ``include_narration`` 为真时把旁白（画外音 / 说书原文 / 广告口播）一并并进提示词：
    目标模型有原生音轨时，旁白由视频模型念出，不再依赖 TTS 或后期配音；无声模型保持
    ``False``，旁白仍走 TTS / 字幕。旁白文本按 ``narration`` 键进入结构形态，渲染出口
    再按模型规范把它投影成台词行。
    """

    narrative = _narration_entries(item, content_mode) if include_narration else []
    if isinstance(prompt, dict):
        prompt = strip_voice_profiles(prompt)
        if content_mode == "drama" and "shot_sequence" not in prompt:
            if isinstance(item, Mapping) and "utterances" in item:
                prepared = build_drama_video_prompt(prompt, item.get("utterances"), characters=voice_characters)
            else:
                prepared = build_drama_video_prompt_from_legacy_dialogue(prompt, characters=voice_characters)
        else:
            prepared = dict(prompt)
        if narrative:
            prepared["narration"] = narrative
        return prepared
    if isinstance(prompt, str):
        lines = [entry.text for entry in narrative]
        if content_mode == "drama":
            return _attach_drama_speech_text(prompt, item, characters=voice_characters, narration=lines)
        if lines:
            return _attach_text_narration(prompt, lines)
        return prompt
    raise TypeError("video prompt must be a string or object")


#: 旁白段的段头：显式声明「画外、画面里没有人说这些」。H3 会把带说话人编号的台词演成
#: 对口型，所以旁白不能写成 ``(S1) says``；但旁白本身仍要逐字念出来。
_NARRATION_HEAD = "Narration (off-screen voice-over, no character on screen speaks these lines):"


def _narration_line_text(
    entry: "_NarrationLine", spec: VideoPromptSpec, language: str | None, *, inline: bool = False
) -> str:
    """一条旁白的渲染文本：H3 用 ``<d>`` 标出逐字朗读，其余方言按需带上画外说话人。

    ``inline`` 为真时这句会嵌进某一分镜段落，所以「画外」必须写在这句自己身上——片尾段头
    的声明罩不到正文里的内联行。
    """

    speaker_note = f"{entry.speaker}, " if entry.speaker else ""
    if spec.dialogue.mode == "h3":
        language_tag = "English" if _is_english(language) else "Chinese"
        prefix = f"({speaker_note}off-screen voice-over) " if inline else ""
        if entry.at is not None:
            prefix = f"At {_format_marker(entry.at)}, {prefix}"
        return f"{prefix}<d>[{language_tag}] {entry.text}</d>"
    if entry.speaker:
        return f"({speaker_note}off-screen) {entry.text}"
    if inline:
        return f"(off-screen voice-over) {entry.text}"
    return entry.text


def _narration_entries_from(prompt: dict[str, Any] | str) -> list["_NarrationLine"]:
    """结构形态里 ``narration`` 键的原始条目；文本形态的旁白已写进正文，不再重复。

    这里取的是**未渲染**的原始文本，渲染由调用方只做一次——内联与兜底两条路各渲染一次，
    同一个条目两边都走就会把 ``<d>`` 标签套两层。
    """

    if isinstance(prompt, str):
        return []
    raw = prompt.get("narration")
    if not isinstance(raw, list):
        return []
    return [entry for entry in raw if isinstance(entry, _NarrationLine) and entry.text.strip()]


def _spec_narration(
    prompt: dict[str, Any] | str,
    spec: VideoPromptSpec,
    language: str | None,
    pending: Sequence["_NarrationLine"] | None = None,
) -> str:
    """旁白段：交给视频模型念的画外音 / 说书原文 / 口播。

    ``pending`` 是落不进具体分镜段的旁白（没有锚点，或方言不支持内联）；``None`` 表示
    调用方还没做过内联，这时取全部旁白。已内联的旁白不能在这里再出现一次，否则模型会把
    同一句念两遍。
    """

    entries = _narration_entries_from(prompt) if pending is None else list(pending)
    if not entries:
        return ""
    spoken = "\n".join(_narration_line_text(entry, spec, language) for entry in entries)
    return f"{_NARRATION_HEAD}\n{spoken}"


def _render_spec_prompt(
    prompt: object,
    item: Mapping[str, Any] | None,
    *,
    content_mode: str,
    voice_characters: dict[str, Any] | None,
    slots: "StoryboardVideoSlots | None",
    asset_links: str,
    audio_speakers: tuple[str, ...],
    spec: VideoPromptSpec,
    references: Sequence[VideoReferenceLabel] | None,
    language: str | None,
    include_narration: bool = False,
) -> str:
    """按模型 spec 渲染最终提示词（非 generic 方言）。"""

    prepared = _prepare_video_prompt(
        prompt,
        item,
        content_mode=content_mode,
        voice_characters=voice_characters,
        include_narration=include_narration,
    )
    placements: dict[int, list[str]] = {}
    has_dialogue = False
    segments: list[tuple[float, float, str]] = []
    speaker_ids: dict[str, int] = {}
    if spec.reference.style == "pictures":
        # 说话人编号与音色定义共用同一份映射；只在 H3 本地权重的 <Picture>/<Audio> 方言里有意义。
        speaker_ids = _dialogue_speaker_ids(prepared)
    # 有些本地工作流的 ref_audio 槽位与官方 <Audio N> 差一位；请求里的音频顺序不动，
    # 只把提示词里的说话人→<Audio N> 映射反过来。
    audio_ref_speakers = (
        tuple(reversed(audio_speakers)) if spec.audio_reference_order == "reverse" else tuple(audio_speakers)
    )
    if spec.dialogue.anchor == "shot" and isinstance(prepared, Mapping):
        segments = _action_segments(str(prepared.get("action") or "").strip())
    if spec.dialogue.mode == "h3":
        lines = _dialogue_lines(
            prepared,
            language,
            references,
            audio_speakers=audio_ref_speakers if spec.reference.style == "pictures" else (),
            speaker_ids=speaker_ids,
        )
        has_dialogue = bool(lines)
        # anchor="shot" 的方言把台词内联进说这句话的分镜段；落不了位的仍走正文后的兜底段落。
        if spec.dialogue.anchor == "shot" and lines and segments:
            placements, lines = _place_dialogue(lines, segments)
        dialogue = "\n".join(item.text for item in lines)
    else:
        dialogue = _spec_dialogue(prepared, spec, language, references)
        has_dialogue = bool(dialogue)
    # 旁白与台词走同一套落位：有 ``at`` / ``shot`` 锚点的内联进对应分镜段，这决定了它在
    # 视频的哪一秒响；没有锚点的只能整段附在片尾（模型自行安排在末镜之后）。
    narration_entries = _narration_entries_from(prepared)
    pending_narration: list[_NarrationLine] = list(narration_entries)
    if spec.dialogue.anchor == "shot" and narration_entries and segments:
        pending_narration = []
        for entry in narration_entries:
            index = _anchor_index(entry, segments)
            if index is None:
                pending_narration.append(entry)
                continue
            placements.setdefault(index, []).append(_narration_line_text(entry, spec, language, inline=True))
    # 已内联的旁白不再出现在片尾兜底段；只有真正落不了位的那部分才需要兜底。
    narration = _spec_narration(prepared, spec, language, pending_narration)
    body = _spec_body(prepared, spec, language, placements=placements)
    sound = _spec_sound(prepared, spec)
    if spec.reference.style == "pictures" and not sound:
        # Ref2VA 六段式必须包含 overall_soundscape。作者没有写声景时给一句底噪描述，
        # 不能整段丢掉——丢掉后模型对房间底噪和动作音效完全没有概念。
        sound = (
            f"{spec.sound.label}: Use only ambience appropriate to the depicted location and "
            "diegetic sounds from the described actions; do not invent additional speech."
        )
    if spec.reference.style == "pictures" and placements:
        # 声音段也写一遍语音边界：H3 只看正文里的 <d> 仍可能把第一句提前，甚至替画面里的
        # 老者自行加话。把「第一条台词之前不许说话、只念列出的台词」写进声景段。
        first_index = min(placements)
        first_anchor = _first_dialogue_anchor(body)
        start_seconds = (
            first_anchor[1]
            if first_anchor is not None
            else segments[first_index - 1][0]
            if 1 <= first_index <= len(segments)
            else 0.0
        )
        if start_seconds > 0.05:
            sound = (
                f"{sound.rstrip()} No speech before {_format_marker(start_seconds)}; the first spoken "
                f"line begins at {_format_marker(start_seconds)}."
            )
        sound = f"{sound.rstrip()} Speak only the <d> lines at their stated times; do not add any other speech."
    # H3 的台词属于正文的一部分，紧跟分镜段落之后；放到声景后面会被当成另一段描述。
    ordered = [body, dialogue, sound] if spec.dialogue.mode == "h3" else [body, sound, dialogue]
    sections = [*ordered, narration, _spec_exclusion(spec)]
    # 无声镜头：台词与旁白段都为空时补一句「谁都不出声」。H3 的 native 音轨在没有台词边界时
    # 会自己编人声；把「闭口、不出声」写进请求，至少不让模型面对一片空白。文本形态的
    # 正文无从判断有没有台词（台词可能已经写进正文），不追加，避免把有声镜头说成无声。
    if (
        spec.silent_clause
        and isinstance(prepared, Mapping)
        and not has_dialogue
        and not narration
        and content_mode == "drama"
    ):
        sections.append(spec.silent_clause)
    rendered = "\n\n".join(section for section in sections if section)

    instruction = ""
    if spec.reference.style != "pictures" and slots is not None:
        instruction = _storyboard_slot_declaration(slots, references)
    if spec.reference.style == "pictures":
        # 图片与音频的编号声明 + 台词行里的 <Audio N> 已经一起写进正文，末尾不再重复。
        audio = ""
    else:
        audio = "\n".join(
            f"{speaker}: use the voice in reference audio {index} (音频{index})."
            for index, speaker in enumerate(audio_speakers, 1)
        )
    # 资产描述块是中文 Markdown 链接，H3 不认；本地权重规范把它关掉，靠 <Picture N> 定义段指认。
    optional = (asset_links, audio, instruction) if spec.include_asset_links else (audio, instruction)
    for section in optional:
        if section and section not in rendered:
            rendered = f"{rendered.rstrip()}\n\n{section}"
    if references or (spec.reference.style == "pictures" and audio_ref_speakers):
        if isinstance(prepared, Mapping) and references and segments:
            priorities = prepared.get("keyframe_priority_indices")
            priorities = [value for value in priorities if type(value) is int] if isinstance(priorities, list) else []
            selected = iter(
                selected_shot_indices(len(segments), sum(ref.kind == "keyframe" for ref in references), priorities)
            )
            references = [
                replace(ref, source_shot=1 if prepared.get("continuous_shot") is True else next(selected) + 1)
                if ref.kind == "keyframe"
                else ref
                for ref in references
            ]
        return _number_video_references(
            rendered,
            references or (),
            pictures=spec.reference.style == "pictures",
            audio_speakers=audio_ref_speakers if spec.reference.style == "pictures" else (),
            speaker_ids=speaker_ids,
        )
    return _strip_video_mentions(rendered)


_DIALOGUE_ONLY_AUDIO_CONSTRAINT = (
    "Audio: speak only the dialogue lines given above. Do not add narration, voice-over, "
    "extra speakers, or any unlisted human voice. Keep only diegetic sound effects explicitly described."
)

#: 本次请求已带上旁白时的同一条音轨约束：只禁「没列出来的」人声，旁白段本身是列出来的。
_LISTED_VOICE_AUDIO_CONSTRAINT = (
    "Audio: speak only the dialogue and narration lines given above. Do not add extra speakers "
    "or any unlisted human voice. Keep only diegetic sound effects explicitly described."
)


def _append_dialogue_only_audio_constraint(
    rendered: str,
    item: Mapping[str, Any] | None,
    content_mode: str,
    include_narration: bool = False,
) -> str:
    """给带角色台词的视频提示词补一条音轨约束。

    参考图生视频模型在提示词只写动作、没有显式台词边界时，容易自行补旁白/第二个人声；
    这条约束不保证模型服从，但把「只念列出的台词」写成请求的一部分，至少不留给它空白。

    ``include_narration`` 为真时旁白本就在请求里（``narration`` 段），约束只禁未列出的人声，
    否则会把刚写进去的旁白又压回去。
    """
    constraint = _LISTED_VOICE_AUDIO_CONSTRAINT if include_narration else _DIALOGUE_ONLY_AUDIO_CONSTRAINT
    if constraint in rendered:
        return rendered
    has_dialogue = False
    if content_mode == "drama" and isinstance(item, Mapping):
        utterances = item.get("utterances")
        has_dialogue = isinstance(utterances, list) and any(
            isinstance(entry, Mapping) and entry.get("kind") == "dialogue" for entry in utterances
        )
    if not (has_dialogue or include_narration):
        return rendered
    return f"{rendered.rstrip()}\n\n{constraint}"


#: 自定义创作手写提示词的常见时间段写法：``0—4s（探索）：`` / ``0-4秒：``。
#: 目标模型规范只认 ``0-4秒：``，这里先归一化，正文才能被拆成 [Shot N] 段。
_CUSTOM_TIME_HEAD_RE = re.compile(
    r"(?m)^[ \t]*(\d+(?:\.\d+)?)\s*[-–—]\s*(\d+(?:\.\d+)?)\s*(?:s|秒)\s*(?:（[^）]*）|\([^)]*\))?\s*[：:][ \t]*"
)
#: 手写正文里同样常见的段头变体：「第 0-1 秒：」「【第 0-1 秒】」。
#: 规范只认「0-1秒：」，先归一化再拆段。
_CUSTOM_CN_TIME_HEAD_RE = re.compile(
    r"(?m)^[ \t]*(?:【\s*)?第\s*(\d+(?:\.\d+)?)\s*[-–—~至]\s*(\d+(?:\.\d+)?)\s*秒\s*(?:】)?\s*[：:]?[ \t]*"
)


def build_custom_video_action(prompt: str, *, style: str | None = None) -> dict[str, str]:
    """把自定义创作的手写正文投影成目标模型规范能消费的 ``action``。

    手写正文常见 ``0—4s（探索）：…`` 的写法，规范只认 ``0-4秒：``；同时把时间段之前的
    镜头设计前言并进第一段，避免 ``_action_segments`` 因开头非时间段文本而整段放弃。
    项目画风以 ``Style: …`` 补在正文末尾。无时间段时保持整段，交给规范按单镜头投影。
    """

    text = prompt.strip()
    style_text = (style or "").strip()
    if style_text and style_text not in text:
        # 画风放在正文最前：有分镜段时它随前言并入 Shot 1，不会落到最后一镜的末尾。
        text = f"Style: {style_text}\n{text}"
    normalized = _CUSTOM_CN_TIME_HEAD_RE.sub(
        lambda match: f"{match.group(1)}-{match.group(2)}秒：",
        text,
    )
    normalized = _CUSTOM_TIME_HEAD_RE.sub(
        lambda match: f"{match.group(1)}-{match.group(2)}秒：",
        normalized,
    )
    matches = list(_SEGMENT_HEAD.finditer(normalized))
    if matches:
        first = matches[0]
        preamble = normalized[: first.start()].strip()
        if preamble:
            header = normalized[first.start() : first.end()]
            rest = normalized[first.end() :]
            normalized = f"{header}{preamble} {rest}".rstrip()
    return {"action": normalized.strip(), "camera_motion": ""}


def custom_storyboard_image_prompt(project: Mapping[str, Any], item: Mapping[str, Any]) -> object:
    """自定义创作生成分镜图时实际使用的正文。

    自定义创作只有一份手写提示词：图像模型直接消费完整正文，视频侧同样用这份正文。
    """

    return item.get("image_prompt")


def apply_custom_video_style(prompt: object, style: str | None) -> object:
    """把项目画风写进自定义创作的视频提示词正文。

    工厂路线的画风由 AI 写进提示词；自定义模式是手写的，项目画风不会自动出现在正文里。
    这里在正文末尾补一行 ``Style: …``，位置在 ``Avoid:`` 负向约束之前，预览与执行同一口径。
    正文已是结构化对象、或已经写着同一段画风时不改动。
    """

    if not isinstance(prompt, str):
        return prompt
    style_text = (style or "").strip()
    if not style_text or style_text in prompt:
        return prompt
    return f"{prompt.rstrip()}\n\nStyle: {style_text}"


def render_storyboard_video_prompt(
    prompt: object,
    item: Mapping[str, Any] | None = None,
    *,
    content_mode: str,
    voice_characters: dict[str, Any] | None,
    slots: "StoryboardVideoSlots | None" = None,
    asset_links: str = "",
    audio_speakers: tuple[str, ...] = (),
    spec: VideoPromptSpec | None = None,
    references: Sequence[VideoReferenceLabel] | None = None,
    language: str | None = None,
    include_narration: bool = False,
    custom_style: str | None = None,
    custom_mode: bool = False,
) -> str:
    """分镜生视频最终提示词文本的唯一出口。

    执行路径、批量准入、执行敏感摘要与预览接口共用本函数，四处产出逐字同构由此在结构上
    成立，而非各写一份靠约定对齐。``prompt`` 取条目当前唯一动态分镜提示词 ``image_prompt``，
    ``item`` 供 drama 取分镜级 ``utterances``（``None`` 视同无 utterances 字段）。

    文本形态下条目正文即模版的正文槽位；drama 的发声序列仍由脚本规划的
    ``utterances`` 决定——正文不承载台词，台词与声音风格由本函数按同一门控追加到正文之后。

    ``include_narration`` 决定旁白（画外音 / 说书原文 / 口播）是否进本次请求。目标模型有原生
    音轨时打开：旁白由视频模型念出，不再依赖 TTS 或后期配音；无声模型保持关闭。

    ``spec`` 为模型提示词规范：``None`` 或 ``generic`` 时走现状逐字口径；其余按规范投影
    正文单位、运镜、声音、台词与排除项。``references`` 是本次请求实际发出的参考图序列
    （编号即其位置），非空时正文 ``@名称`` 渲染成「名称图N」并加 ``Reference_Images`` 行。
    ``custom_style`` 只由自定义创作传入：手写正文末尾补项目画风，避免视频 prompt 丢风格。
    ``custom_mode`` 为真时把纯文本手写正文先投影成时间分段 ``action``，目标模型的
    ``[Shot N]`` / ``At`` 方言才能生效；generic 规范仍按纯文本逐字下发。
    """

    if custom_mode and isinstance(prompt, str) and spec is not None and not spec.is_generic:
        # 结构化方言由 action 构造器把画风并入 Shot 1；不要再在正文末尾补第二份。
        prompt = build_custom_video_action(prompt, style=custom_style)
    else:
        prompt = apply_custom_video_style(prompt, custom_style)

    if spec is not None and not spec.is_generic:
        if isinstance(prompt, str) and spec.reference.style == "pictures":
            # 文本形态的正文已经按旧口径渲染过一遍（编号写死成「图N」），再套 H3 的
            # <Picture N> 只会把编号说错；退回逐字口径，保证入队快照与实发文本一致。
            spec = None
        else:
            rendered = _render_spec_prompt(
                prompt,
                item,
                content_mode=content_mode,
                voice_characters=voice_characters,
                slots=slots,
                asset_links=asset_links,
                audio_speakers=audio_speakers,
                spec=spec,
                references=references,
                language=language,
                include_narration=include_narration,
            )
            # H3 本地权重的 Ref2VA 六段式已经是完整的官方结构：只念 <d> 里的台词、
            # 参考音频只作音色参考都写在对应段落里，末尾不再追加自造的 Audio 约束行。
            constrained = (
                rendered
                if spec.reference.style == "pictures"
                else _append_dialogue_only_audio_constraint(rendered, item, content_mode, include_narration)
            )
            return normalize_video_prompt(constrained, negative_style=spec.negative_style)

    prompt = _prepare_video_prompt(
        prompt,
        item,
        content_mode=content_mode,
        voice_characters=voice_characters,
        include_narration=include_narration,
    )
    negative_style = spec.negative_style if spec is not None else "avoid"
    rendered = normalize_video_prompt(prompt, negative_style=negative_style)
    instruction = _storyboard_slot_declaration(slots, references) if slots is not None else ""
    audio = "\n".join(
        f"{speaker}: use the voice in reference audio {index} (音频{index})."
        for index, speaker in enumerate(audio_speakers, 1)
    )
    for section in (asset_links, audio, instruction):
        if section and section not in rendered:
            rendered = f"{rendered.rstrip()}\n\n{section}"
    if references:
        result = normalize_video_prompt(_number_video_references(rendered, references), negative_style=negative_style)
    else:
        # 视频模型没有「按名字绑参考图」的通道：参考图由 K 帧槽位直接下发。正文里的
        # ``@[名称]`` 去掉引用语法；前面已经写了同名裸名时不再重复补名。
        result = normalize_video_prompt(_strip_video_mentions(rendered), negative_style=negative_style)
    return normalize_video_prompt(
        _append_dialogue_only_audio_constraint(result, item, content_mode, include_narration),
        negative_style=negative_style,
    )


def _strip_video_mentions(text: str) -> str:
    """去掉视频提示词里的 ``@[名称]`` 记号，保留正文里的裸名。

    分镜提示词的常见写法是 ``沈昭@[沈昭]``（裸名 + 引用记号）：记号直接删掉即可，不能把
    名字再补一遍，否则会变成「沈昭沈昭」。记号前没有同名裸名时补回名字，避免丢主体。
    """

    spans = mention_spans(text)
    if not spans:
        return text
    parts: list[str] = []
    last = 0
    for start, end, name in spans:
        prefix = text[last:start]
        parts.append(prefix)
        if not prefix.rstrip().endswith(name):
            parts.append(name)
        last = end
    parts.append(text[last:])
    return "".join(parts)


def _reference_only_slot_declaration(
    slots: "StoryboardVideoSlots",
    references: Sequence[VideoReferenceLabel] | None,
) -> str:
    """参考图模式：资产图排在 K 帧之前，位置必须按实际请求序列说清楚。"""

    keyframes = [
        (position, reference)
        for position, reference in enumerate(references or (), start=1)
        if reference.kind == "keyframe"
    ]
    asset_count = sum(1 for reference in references or () if reference.kind != "keyframe")
    fallback_keys = [f"K{frame.keyframe_index}" for _, frame in slots.frames if frame.keyframe_index is not None]
    if keyframes:
        key_labels = [reference.label for _position, reference in keyframes]
        frame_positions = [position for position, _reference in keyframes]
    else:
        key_labels = fallback_keys
        frame_positions = list(range(asset_count + 1, asset_count + 1 + len(fallback_keys)))
    if len(key_labels) == 1:
        key_range = key_labels[0]
    elif key_labels:
        key_range = f"{key_labels[0]}–{key_labels[-1]}"
    else:
        key_range = ""
    parts: list[str] = []
    if asset_count:
        if key_range:
            frame_span = (
                f"image {frame_positions[0]}"
                if len(frame_positions) == 1
                else f"images {frame_positions[0]}–{frame_positions[-1]}"
            )
            parts.append(
                f"Reference images 1–{asset_count} are asset reference images; "
                f"the keyframes {key_range} are supplied as {frame_span}, in that order."
            )
        else:
            parts.append(f"Reference images 1–{asset_count} are asset reference images.")
    elif key_range:
        parts.append(f"The reference images are {key_range} in their supplied order.")
    else:
        parts.append("The supplied images are reference images in supplied order.")
    if key_range and asset_count:
        parts.append(
            "If asset reference images conflict with this shot's keyframes, prioritize the keyframes; "
            "use asset reference images only for details not established by the keyframes."
        )
    if slots.continues_previous:
        if key_range:
            parts.append(
                "The previous shot's ending frame is not supplied as a reference; continue the action from K0."
            )
        else:
            parts.append("The previous shot's ending frame is not supplied as a reference.")
    parts.append(
        "No separate opening or ending frame is supplied; preserve character, setting and action continuity "
        "across the references."
    )
    return " ".join(parts)


def _storyboard_slot_declaration(
    slots: "StoryboardVideoSlots",
    references: Sequence[VideoReferenceLabel] | None = None,
) -> str:
    """Describe precisely the frame references assigned to the request's slots."""

    if not slots.cell_count and not slots.reference_only:
        return ""
    if slots.reference_only:
        return _reference_only_slot_declaration(slots, references)
    parts: list[str] = []
    if slots.continues_previous:
        parts.append("The first frame is the ending frame of the previous shot; continue from it.")
        if slots.cell_count > 1:
            parts.append("K0 is the opening frame of this shot.")
    else:
        parts.append("K0 is the opening frame of this shot, supplied as the first frame.")
    if slots.references:
        keys = [f"K{frame.keyframe_index}" for frame in slots.references]
        key_range = keys[0] if len(keys) == 1 else f"{keys[0]}–{keys[-1]}"
        parts.append(
            f"The reference images are {key_range} in their supplied order: "
            + (
                "the consecutive keyframes from the opening through to the penultimate moment."
                if slots.continues_previous
                else "the consecutive keyframes that follow."
            )
        )
    if slots.end is not None:
        parts.append(f"The final keyframe K{slots.end.keyframe_index} is supplied as the last frame.")
    parts.append("Follow this temporal order and preserve character, setting and action continuity.")
    return " ".join(parts)


def _narration_entries(item: Mapping[str, Any] | None, content_mode: str) -> list[_NarrationLine]:
    """按承载字段取旁白条目，带上时间锚点与画外说话人。

    与 :func:`narration_lines` 同一批字段，多带 ``at`` / ``shot``：有锚点时渲染层会把旁白
    内联进对应分镜段，没有锚点时只能放在片尾整段朗读——那条路模型不知道它该在第几秒响。
    """

    if not isinstance(item, Mapping):
        return []
    if content_mode == "drama":
        raw = item.get("utterances")
        if not isinstance(raw, list):
            legacy = item.get("voiceover")
            if not isinstance(legacy, list):
                return []
            return [_NarrationLine(text=line.strip()) for line in legacy if isinstance(line, str) and line.strip()]
        entries: list[_NarrationLine] = []
        for entry in raw:
            if isinstance(entry, Mapping):
                kind, text = entry.get("kind"), entry.get("text")
                at, shot, speaker = entry.get("at"), entry.get("shot"), entry.get("speaker")
            elif hasattr(entry, "kind"):
                kind, text = getattr(entry, "kind", None), getattr(entry, "text", None)
                at, shot, speaker = (
                    getattr(entry, "at", None),
                    getattr(entry, "shot", None),
                    getattr(entry, "speaker", None),
                )
            else:
                continue
            if kind != "voiceover" or not isinstance(text, str) or not text.strip():
                continue
            entries.append(
                _NarrationLine(
                    text=text.strip(),
                    speaker=speaker.strip() if isinstance(speaker, str) and speaker.strip() else None,
                    at=_as_seconds(at),
                    shot=_as_shot(shot),
                )
            )
        return entries
    return [_NarrationLine(text=line) for line in narration_lines(item, content_mode)]


def narration_lines(item: Mapping[str, Any] | None, content_mode: str) -> list[str]:
    """条目里交给视频模型念的旁白文本，按创作品种取各自的承载字段。

    - ``drama``：``utterances`` 中 ``kind == "voiceover"`` 的条目（无说话人的画外音 / 内心解说）；
    - ``narration``：``novel_text``（逐字小说原文，即说书旁白）；
    - ``ad``：``voiceover_text``（口播文案）。

    这三个字段与 ``lib.speech.speech_composition`` 的骨架适配器读取的是同一批承载字段，
    区别只在这里不做发声准入判定、只取文本：渲染提示词时准入已在更上游判过。脏数据一律
    跳过（非字符串、空串、非列表），不 ``str()`` 强转，避免把坏类型写进提示词。
    """
    if not isinstance(item, Mapping):
        return []
    if content_mode == "drama":
        raw = item.get("utterances")
        if not isinstance(raw, list):
            # 存量剧本（utterances 迁移前）：旁白还在场景级 ``voiceover`` 列表里。准入的适配器
            # 同样读这个键，渲染这边不跟上就会「准入说有旁白、提示词里却没有」，读侧据此误判
            # 旁白已由视频交付。
            legacy = item.get("voiceover")
            if not isinstance(legacy, list):
                return []
            return [line.strip() for line in legacy if isinstance(line, str) and line.strip()]
        lines: list[str] = []
        for entry in raw:
            if isinstance(entry, Mapping):
                kind, text = entry.get("kind"), entry.get("text")
            elif hasattr(entry, "kind"):
                kind, text = getattr(entry, "kind", None), getattr(entry, "text", None)
            else:
                continue
            if kind == "voiceover" and isinstance(text, str) and text.strip():
                lines.append(text.strip())
        return lines
    if content_mode == "narration":
        novel_text = item.get("novel_text")
        if not isinstance(novel_text, str):
            return []
        return [line.strip() for line in novel_text.splitlines() if line.strip()]
    if content_mode == "ad":
        voiceover = item.get("voiceover_text")
        if not isinstance(voiceover, str):
            return []
        return [line.strip() for line in voiceover.splitlines() if line.strip()]
    if content_mode == "video_units":
        # 参考生视频单元的正文：``@[ ]：{画外音}`` / ``@{画外音}`` 是说话人为空的发声记号，
        # 准入适配器把它们记为旁白；正文其余行是画面描述，不进旁白。
        text = item.get("text")
        if not isinstance(text, str):
            return []
        return _video_unit_narration_lines(text)
    return []


def _video_unit_narration_lines(text: str) -> list[str]:
    """从参考生视频单元正文里取无说话人的发声记号文本（与准入适配器同一判据）。

    只认 ``@{画外音}``：说话人为空的记号。``@[ ]：{…}`` 是「没指定说话人」的违约形态，
    准入会把它判为阻塞，那样的单元根本走不到渲染，这里也不当成旁白。
    """

    lines: list[str] = []
    for line in text.splitlines():
        for part in split_speech_line(line):
            if isinstance(part, str) or part.speaker:
                continue
            spoken = part.text.strip()
            if spoken:
                lines.append(spoken)
    return lines


def _attach_text_narration(text: str, lines: Sequence[str]) -> str:
    """把旁白追加到文本形态提示词正文之后；正文里已带着同样的旁白行时不重复追加。"""

    body = "\n".join(f"旁白：{line}" for line in lines)
    if not body or body in text:
        return text
    return f"{text.rstrip()}\n\n{body}\n"


def _attach_drama_speech_text(
    text: str,
    item: Mapping[str, Any] | None,
    *,
    characters: dict[str, Any] | None,
    narration: Sequence[str] = (),
) -> str:
    """把 drama 的发声声明段追加到文本形态 video_prompt 正文之后。

    与结构形态共用 ``utterances_to_dialogue`` 与 ``_build_voice_profiles``，键名沿用
    ``video_prompt_to_yaml`` 的 ``Voice_Profiles`` / ``Dialogue``，两种形态对模型同一套词表。
    无台词、或无声门控下无声音风格可注入时不追加任何内容。两个声明段各自按内容判重：
    「结构化 → 文本」以当前渲染结果为初值，正文里已带着它们，整体判前缀会漏判而叠出第二份。
    """
    utterances = item.get("utterances") if isinstance(item, Mapping) else None
    dialogue = utterances_to_dialogue(utterances)
    sections: list[str] = []
    if characters is not None:
        voice_profiles = _build_voice_profiles(dialogue, characters)
        if voice_profiles:
            sections.append(yaml_section({"Voice_Profiles": voice_profiles}))
    if dialogue:
        sections.append(
            yaml_section({"Dialogue": [{"Speaker": entry["speaker"], "Line": entry["line"]} for entry in dialogue]})
        )
    sections.extend(f"旁白：{line}" for line in narration)
    pending = [section for section in sections if section not in text]
    if not pending:
        return text
    return f"{text.rstrip()}\n\n" + "\n".join(pending) + "\n"


def split_avoid_lines(text: str) -> tuple[str, str]:
    """把提示词正文里的排除项行拆出来，返回 ``(正文, 排除项文本)``。

    正文里的 ``Avoid:`` 行是各通道共享的排除项声明，由模版按产出媒体注入。多数供应商没有负向
    参数，这些行只能留在正文里当措辞；ComfyUI 端点有负向提示词的节点绑定，故要把它们从正文
    拆出来单独填。两侧共用这一份识别：正文该删哪些行的判据只有一条，通道之间不会一边删一边留。

    正文按行去掉全部排除项行后，连续空行塌缩成一个、首尾空白去掉——被删的行常自带前后空行，
    不塌缩会在正文中间留下一段空白。排除项文本按出现顺序以「，」拼接，逐行去掉前缀后的措辞
    原样保留，空措辞的行不进拼接（它只是个孤零零的 ``Avoid:``）。
    """
    kept: list[str] = []
    avoided: list[str] = []
    for line in text.split("\n"):
        match = _AVOID_LINE.match(line)
        if match is None:
            kept.append(line)
            continue
        phrase = match.group(1).strip()
        if phrase:
            avoided.append(phrase)
    body = _BLANK_RUN.sub("\n\n", "\n".join(kept)).strip()
    return body, _AVOID_SEPARATOR.join(avoided)


def append_avoid_text(literal: str, avoid_text: str) -> str:
    """把拆出的排除项文本追加到负向节点的字面值之后。

    追加而不覆盖：workflow 作者写在负向节点里的措辞是这份 workflow 的一部分（触发词、质量
    词），抹掉它等于改写作者的底稿。字面值为空时直接写入，不留一个前导分隔符。
    """
    if not literal.strip():
        return avoid_text
    if not avoid_text:
        return literal
    return f"{literal}{_AVOID_SEPARATOR}{avoid_text}"


def yaml_section(ordered: dict[str, Any]) -> str:
    """渲染一个可独立追加到文本形态提示词的 YAML 段（无尾随换行）。

    键名与缩进沿用 ``image_prompt_to_yaml`` / ``video_prompt_to_yaml``：发声声明段、参考图类型
    声明行在结构形态与文本形态下逐字同形，文本形态才能按内容判重。
    """
    return _dump_prompt_yaml(ordered).rstrip()


def strip_voice_profiles(video_prompt: dict[str, Any]) -> dict[str, Any]:
    """剥离入参自带的 ``voice_profiles`` 键。

    ``Voice_Profiles`` 声明段由编排层从角色资产机械派生，剧本 JSON / 调用方请求体均不
    承载它——两处注入点（worker 执行路径、SDK 入队路径）在决定是否调用
    :func:`build_drama_video_prompt` 之前都须先过一遍本函数，drama 之外的 content_mode
    或缺 ``utterances`` 的条目才不会让调用方自带（或剧本残留）的 ``voice_profiles`` 绕过
    C 类（真无声）门控直接进入 YAML。
    """
    return {k: v for k, v in video_prompt.items() if k != "voice_profiles"}


def build_drama_video_prompt(
    video_prompt: dict[str, Any],
    utterances: object,
    *,
    characters: dict[str, Any] | None,
) -> dict[str, Any]:
    """drama video_prompt 的 dialogue 与 Voice_Profiles 唯一注入出口。

    worker 执行路径与 SDK 入队路径共用本函数，两处注入点的产出同构由此在结构上成立，而非
    各写一份靠约定对齐。

    ``characters`` 为 ``None`` 表示不注入 Voice_Profiles（C 类真无声模型）。无论注入
    与否都先剥离入参自带的 ``voice_profiles``：该声明段由编排层从角色资产机械派生，剧本
    JSON 不承载它，剧本中的残留值不得绕过 C 类门控进入 YAML。
    """
    prompt = strip_voice_profiles(video_prompt)
    dialogue = utterances_to_dialogue(utterances)
    return _attach_voice_profiles(prompt, dialogue, characters=characters)


def build_drama_video_prompt_from_legacy_dialogue(
    video_prompt: dict[str, Any],
    *,
    characters: dict[str, Any] | None,
) -> dict[str, Any]:
    """legacy drama 场景（utterances 迁移前的旧剧本，台词仍留在 ``video_prompt.dialogue``、
    无分镜级 ``utterances`` 字段）的 Voice_Profiles 注入出口。

    ``load_script`` 按原始 JSON 读盘、不过 pydantic，这类存量剧本不会被
    ``DramaScene._migrate_legacy`` 自动补齐 ``utterances``；调用方须按 ``"utterances" not
    in item`` 识别后改走本函数，而非 :func:`build_drama_video_prompt`——旧结构的
    ``dialogue`` 已是 ``{speaker, line}`` 目标形态，无需 :func:`utterances_to_dialogue`
    转换，直接派生 Voice_Profiles。
    """
    prompt = strip_voice_profiles(video_prompt)
    dialogue = prompt.get("dialogue")
    if not isinstance(dialogue, list):
        dialogue = []
    return _attach_voice_profiles(prompt, dialogue, characters=characters)


def _attach_voice_profiles(
    prompt: dict[str, Any], dialogue: list[dict[str, Any]], *, characters: dict[str, Any] | None
) -> dict[str, Any]:
    prompt["dialogue"] = dialogue
    if characters is not None:
        voice_profiles = _build_voice_profiles(dialogue, characters)
        if voice_profiles:
            prompt["voice_profiles"] = voice_profiles
    return prompt


def _build_voice_profiles(dialogue: list[Any], characters: dict[str, Any]) -> list[dict[str, str]]:
    """从 dialogue speakers 与角色资产派生 Voice_Profiles 声明段。

    仅收录角色资产存在且 ``voice_style`` 非空者，一个 speaker 一条（按 dialogue 中首次
    出现的顺序去重）；speaker 未命中角色资产或资产 ``voice_style`` 为空，静默跳过
    （不建面向用户的提示通道，调用方按需记 logger）。

    speaker 与角色表 key 可能是 NFC/NFD 中的任一形态（存量剧本/桶无需迁移），按
    ``lib.project.asset_types`` 的比对坐标系归一后索引与去重，``Speaker`` 展示值保留 dialogue 原文。

    ``characters`` 来自明文 project.json，用户手编或外部脚本可能写成非 dict，逐层做类型
    收窄而非直接下标（同 ``lib.config.resolver._safe_dict`` 的取向）。
    """
    characters = normalize_asset_bucket(characters)
    seen: set[str] = set()
    profiles: list[dict[str, str]] = []
    for entry in dialogue:
        speaker = entry.get("speaker") if isinstance(entry, dict) else None
        if not isinstance(speaker, str) or not speaker:
            continue
        speaker_key = normalize_asset_name(speaker)
        if speaker_key in seen:
            continue
        seen.add(speaker_key)
        character = characters.get(speaker_key)
        if not isinstance(character, dict):
            logger.debug("Voice_Profiles 跳过：speaker %r 未命中角色资产", speaker)
            continue
        voice_style = character.get("voice_style")
        if isinstance(voice_style, str) and voice_style.strip():
            profiles.append({"Speaker": speaker, "Voice_Style": voice_style.strip()})
        else:
            logger.debug("Voice_Profiles 跳过：角色 %r 的 voice_style 为空", speaker)
    return profiles


def utterances_to_dialogue(utterances: object) -> list[dict[str, Any]]:
    """drama 口型音轨出口：从有序 ``utterances`` 取 dialogue-kind 条目，转成 video YAML 的
    ``{speaker, line}`` 列表（保留时序）。

    voiceover-kind 不进视频提示词（无 speaker，留给字幕 / TTS）。对脏数据稳健：非 list 整体、
    非 dict/object 元素、非 dialogue 条目一律跳过；dialogue 须 speaker 与 line 同时非空才进口型音轨，
    缺 speaker 的脏 dialogue（契约要求 dialogue 必带非空 speaker）不重新喂给 lip-sync / video prompt。

    兼容两种条目形态：原始 JSON ``dict`` 与已实例化的 Pydantic ``Utterance`` 模型对象（取同名属性）。
    speaker / text 用 ``isinstance(_, str)`` 显式取值，非字符串（如数字）按空处理、不 ``str()`` 强转，
    避免脏类型被静默字符串化进 YAML。

    条目若带 ``at``（秒）或 ``shot``（分镜段号）锚点则原样保留，供 ``anchor="shot"`` 的方言把台词
    内联回原句位置；不带锚点的老数据行为不变。
    """
    dialogue: list[dict[str, Any]] = []
    if not isinstance(utterances, list):
        return dialogue
    for entry in utterances:
        at_val: object = None
        shot_val: object = None
        off_screen_val: object = False
        variant_val: object = None
        if isinstance(entry, dict):
            kind = entry.get("kind")
            speaker_val = entry.get("speaker")
            text_val = entry.get("text")
            at_val = entry.get("at")
            shot_val = entry.get("shot")
            off_screen_val = entry.get("off_screen")
            variant_val = entry.get("speaker_variant")
        elif hasattr(entry, "kind"):
            kind = getattr(entry, "kind", None)
            speaker_val = getattr(entry, "speaker", None)
            text_val = getattr(entry, "text", None)
            at_val = getattr(entry, "at", None)
            shot_val = getattr(entry, "shot", None)
            off_screen_val = getattr(entry, "off_screen", False)
            variant_val = getattr(entry, "speaker_variant", None)
        else:
            continue

        if kind != "dialogue":
            continue

        speaker = speaker_val.strip() if isinstance(speaker_val, str) else ""
        line = text_val.strip() if isinstance(text_val, str) else ""
        if not (speaker and line):
            continue
        item: dict[str, Any] = {"speaker": speaker, "line": line}
        if isinstance(variant_val, str) and variant_val.strip():
            item["speaker_variant"] = variant_val.strip()
        at = _as_seconds(at_val)
        if at is not None:
            item["at"] = at
        shot = _as_shot(shot_val)
        if shot is not None:
            item["shot"] = shot
        if off_screen_val is True:
            item["off_screen"] = True
        dialogue.append(item)
    return dialogue


def is_structured_image_prompt(image_prompt) -> bool:
    """
    检查 image_prompt 是否为结构化格式

    Args:
        image_prompt: image_prompt 字段值

    Returns:
        True 如果是结构化格式（dict），False 如果是旧的字符串格式
    """
    return isinstance(image_prompt, dict) and "scene" in image_prompt


def is_structured_video_prompt(video_prompt) -> bool:
    """
    检查 video_prompt 是否为结构化格式

    Args:
        video_prompt: video_prompt 字段值

    Returns:
        True 如果是结构化格式（dict），False 如果是旧的字符串格式
    """
    return isinstance(video_prompt, dict) and "action" in video_prompt


def validate_shot_type(shot_type: str) -> bool:
    """验证镜头类型是否为预设选项"""
    return shot_type in SHOT_TYPES


def validate_camera_motion(camera_motion: str) -> bool:
    """验证摄像机运动是否为预设选项"""
    return camera_motion in CAMERA_MOTIONS
