"""机械分镜：把工厂源稿的 beats 确定性切成分镜段。

本模块只做纯计算：不调用文本模型、不读供应商配置、不写盘。同一份源稿与资产表必须得到
同一份 `MechanicalStoryboard`（分镜 ID、beat 分组、时长、资产清单、描述与原文锚逐字一致）。

规则与取舍见 ``方案设计/10. 机械分镜与分镜提示词分步方案.md``：

- 切点优先 ``[场景]`` 块边界，台词拍不单独成段首；
- 每段时长由内容决定：台词/画外音占音频时间轴，动作变化与台词重叠、不相加；
- 单段不超过 :data:`MAX_SCENE_SECONDS`（视频模型单镜上限），内容更长就多切一段；
- 源稿【本集时长】只作参考，不参与总时长分摊；
- 场景归属在没有提示词 token 可依时按「唯一场景 → beat 文本点名 → 全集唯一 → 首场景 + 告警」
  的确定性顺序判定。
"""

from __future__ import annotations

import math
from collections.abc import Collection, Mapping, Sequence
from dataclasses import dataclass
from typing import Any

from lib.project.asset_types import asset_name_comparison_key
from lib.script.short_drama_import import (
    ACTION_BEAT_SECONDS,
    STORY_SCENE_WINDOW_SECONDS,
    ParsedEpisode,
    SceneAssets,
    _Beat,
    _Block,
    _build_scene_description,
    beat_seconds,
)

#: 机械分镜规则版本：规则或切分口径变化时递增，使既有结构与提示词按新规则重建。
MECHANICAL_STORYBOARD_VERSION = 4

#: 分组时靠近的目标段长（秒）。只影响切点选择，不填充时长。
TARGET_SCENE_SECONDS = 13.5

#: 台词必须给画面留出的最低预算（一个镜头）。
MIN_SHOT_SECONDS = 1.2

#: 同一个块内切分的代价：优先在 [场景] 块边界收口。
_CUT_INSIDE_BLOCK_PENALTY = 8.0
#: 以台词拍开段的代价：台词要跟它前面的动作拍同段。
_CUT_BEFORE_DIALOGUE_PENALTY = 20.0


class StoryboardSplitError(ValueError):
    """源稿无法机械切成合法分镜；消息可直接回喂给创作者。"""


@dataclass(frozen=True, slots=True)
class StoryboardWarning:
    """可肉眼修正、但不阻断落盘的结构告警（如多场景块无法确定性归属）。"""

    code: str
    scene_id: str
    detail: str
    candidates: tuple[str, ...] = ()

    def as_dict(self) -> dict[str, Any]:
        return {
            "code": self.code,
            "scene_id": self.scene_id,
            "detail": self.detail,
            "candidates": list(self.candidates),
        }


@dataclass(frozen=True, slots=True)
class MechanicalScene:
    """一个机械分镜段：结构、时长、描述与出场资产。"""

    scene_id: str
    beat_ids: tuple[int, ...]
    duration_seconds: int
    scene_description: str
    assets: SceneAssets
    segment_break: bool = False


@dataclass(frozen=True, slots=True)
class MechanicalStoryboard:
    """一集的机械分镜产物；``declared_seconds`` 为源稿标注时长（未知时 0）。"""

    scenes: tuple[MechanicalScene, ...]
    warnings: tuple[StoryboardWarning, ...]
    declared_seconds: int
    actual_seconds: int


def _flat_beats(parsed: ParsedEpisode) -> list[tuple[_Block, _Beat]]:
    return [(block, beat) for block in parsed.blocks for beat in block.beats]


#: 单段最大时长（秒）：视频模型单镜头的技术上限。内容更长就多切一段，不压缩内容。
MAX_SCENE_SECONDS = STORY_SCENE_WINDOW_SECONDS[1]


def _group_content_seconds(
    entries: Sequence[tuple[_Block, _Beat]],
    weights: Sequence[float],
    group: Sequence[int],
) -> float:
    """一组 beat 按内容需要的秒数：台词与动作重叠，取较大者，不相加。

    - 台词 / 画外音占音频时间轴，另留 ``MIN_SHOT_SECONDS`` 纯画面余量；
    - 动作是画面变化，在台词播放的同一段时间里发生，不额外占秒数；
    - 首句前与末句后的动作另留顺序预算；没有台词时，动作拍按 ``ACTION_BEAT_SECONDS`` 累计。
    """

    spoken = 0.0
    action = 0.0
    for beat_id in group:
        if entries[beat_id - 1][1].kind == "dialogue":
            spoken += weights[beat_id - 1]
        else:
            action += weights[beat_id - 1]
    dialogue_positions = [
        position for position, beat_id in enumerate(group) if entries[beat_id - 1][1].kind == "dialogue"
    ]
    if not dialogue_positions:
        return action
    leading_action = sum(weights[beat_id - 1] for beat_id in group[: dialogue_positions[0]])
    trailing_action = sum(weights[beat_id - 1] for beat_id in group[dialogue_positions[-1] + 1 :])
    return max(spoken + max(MIN_SHOT_SECONDS, leading_action + trailing_action), action)


def _group_seconds(
    entries: Sequence[tuple[_Block, _Beat]],
    weights: Sequence[float],
    group: Sequence[int],
) -> int:
    return max(1, math.ceil(_group_content_seconds(entries, weights, group)))


def _content_groups(
    entries: Sequence[tuple[_Block, _Beat]],
    weights: Sequence[float],
    *,
    scene_boundaries: Collection[int] = (),
) -> list[list[int]]:
    """按内容时长切段：每组不超过 ``MAX_SCENE_SECONDS``，尽量靠近目标段长。

    整集声明时长不参与分摊；内容需要多少秒就保留多少秒，段太多的总时长自然变长。
    切点仍优先 ``[场景]`` 块边界、避免台词拍单独开段。
    """

    beat_count = len(entries)
    infinity = float("inf")
    best = [infinity] * (beat_count + 1)
    cut_at = [-1] * (beat_count + 1)
    best[0] = 0.0
    for end in range(1, beat_count + 1):
        for start in range(end - 1, -1, -1):
            if any(start < boundary < end for boundary in scene_boundaries):
                break
            group = range(start + 1, end + 1)
            duration = _group_content_seconds(entries, weights, group)
            if duration > MAX_SCENE_SECONDS:
                continue
            cost = best[start] + (duration - TARGET_SCENE_SECONDS) ** 2
            if start > 0:
                if entries[start][0] is entries[start - 1][0]:
                    cost += _CUT_INSIDE_BLOCK_PENALTY
                if entries[start][1].kind == "dialogue":
                    cost += _CUT_BEFORE_DIALOGUE_PENALTY
            if cost < best[end]:
                best[end] = cost
                cut_at[end] = start
    if best[beat_count] == infinity:
        raise StoryboardSplitError("源稿无法切成合法的分镜段")
    groups: list[list[int]] = []
    end = beat_count
    while end > 0:
        start = cut_at[end]
        if start < 0:
            raise StoryboardSplitError("源稿无法切成合法的分镜段")
        groups.append(list(range(start + 1, end + 1)))
        end = start
    groups.reverse()
    return groups


def _registered_map(registered: Mapping[str, Collection[str]], asset_type: str) -> dict[str, str]:
    return {
        asset_name_comparison_key(str(name)): str(name) for name in registered.get(asset_type, ()) if str(name).strip()
    }


def _mentioned(text: str, names: Mapping[str, str]) -> list[str]:
    """按出现顺序返回文本里点到的登记名；长名优先，避免「林清」命中「林清儿」。"""
    hits: list[tuple[int, str]] = []
    for key, name in names.items():
        position = text.find(name)
        if position < 0:
            position = text.lower().find(key)
        if position >= 0:
            hits.append((position, name))
    return [name for _position, name in sorted(hits, key=lambda hit: (hit[0], -len(hit[1])))]


#: 场景名常见写法「内景・地点・日」「外景/地点/夜」：按这些分隔符取地点别名。
_SCENE_SEPARATORS = ("・", "·", "|", "｜", "/", "／", "-", "—", "–", " ")
#: 只表示景别/时段的片段不能拿来指认场景，否则「内景」「夜」会命中所有段。
_SCENE_STOPWORDS = frozenset({"内景", "外景", "日", "夜", "晨", "昏", "白天", "夜晚", "傍晚", "清晨"})


def _scene_aliases(name: str) -> list[str]:
    """一个登记场景名的可匹配别名：全名、地点片段，以及片段的首尾子串。

    工厂场景名常写成「内景・萧家大厅・日」，正文却只写「大厅」；首尾子串让「大厅」
    能指认到「萧家大厅」，同时跳过「内景」「夜」这类会命中所有段的景别/时段词。
    """
    aliases = [name]
    for separator in _SCENE_SEPARATORS:
        if separator in name:
            for part in name.split(separator):
                part = part.strip()
                if len(part) < 2 or part in _SCENE_STOPWORDS:
                    continue
                if part not in aliases:
                    aliases.append(part)
                for length in range(2, len(part)):
                    for candidate in (part[:length], part[-length:]):
                        if candidate not in _SCENE_STOPWORDS and candidate not in aliases:
                            aliases.append(candidate)
    return aliases


def _scene_mentions(text: str, scenes: Mapping[str, str]) -> list[str]:
    """按出现顺序返回文本里点到的登记场景；场景名带景别/时段时按地点片段匹配。"""
    hits: list[tuple[int, int, str]] = []
    for name in scenes.values():
        position = -1
        matched_alias = ""
        for alias in _scene_aliases(name):
            found = text.find(alias)
            if found >= 0 and (position < 0 or found < position):
                position = found
                matched_alias = alias
        if position >= 0:
            hits.append((position, -len(matched_alias), name))
    return [name for _position, _length, name in sorted(hits)]


def _derive_assets(
    entries: Sequence[tuple[_Block, _Beat]],
    groups: Sequence[Sequence[int]],
    registered: Mapping[str, Collection[str]],
    episode: int,
) -> tuple[list[SceneAssets], list[StoryboardWarning]]:
    """按幕确定性解析出场资产与场景；无法判定场景时给告警而不是中断。"""
    characters = _registered_map(registered, "character")
    props = _registered_map(registered, "prop")
    scenes = _registered_map(registered, "scene")
    flat = list(entries)
    resolved: list[SceneAssets] = []
    warnings: list[StoryboardWarning] = []
    for index, group in enumerate(groups, 1):
        entries_in_group = [flat[beat_id - 1] for beat_id in group]
        beats = [beat for _block, beat in entries_in_group]
        scene_id = f"E{episode}S{index:02d}"
        found_characters: list[str] = []
        found_props: list[str] = []
        for beat in beats:
            visual_text = " ".join(part for part in (beat.text, beat.stage or "") if part)
            for name in _mentioned(visual_text, characters):
                if name not in found_characters:
                    found_characters.append(name)
            if beat.kind == "dialogue" and beat.speaker:
                speaker_key = asset_name_comparison_key(beat.speaker)
                name = characters.get(speaker_key)
                if name and name not in found_characters:
                    found_characters.append(name)
            for name in _mentioned(visual_text, props):
                if name not in found_props:
                    found_props.append(name)
            for name in props.values():
                suffix = name[-2:]
                declared = any(name in block.props for block, _beat in entries_in_group)
                unique = sum(candidate.endswith(suffix) for candidate in props.values()) == 1
                if declared and len(name) > 2 and suffix in visual_text and unique and name not in found_props:
                    found_props.append(name)

        block_locations: list[str] = []
        for block, _beat in entries_in_group:
            for location in block.locations:
                if location and location not in block_locations:
                    block_locations.append(location)
        text_places: list[str] = []
        for beat in beats:
            visual_text = " ".join(part for part in (beat.text, beat.stage or "") if part)
            for name in _scene_mentions(visual_text, scenes):
                if name not in text_places:
                    text_places.append(name)

        if len(block_locations) == 1:
            scene_names = [block_locations[0]]
        elif text_places:
            scene_names = text_places
        elif len(scenes) == 1:
            scene_names = [next(iter(scenes.values()))]
        else:
            scene_names = [block_locations[0]] if block_locations else []
            candidates = tuple(block_locations or scenes.values())
            if candidates:
                warnings.append(
                    StoryboardWarning(
                        code="scene_attribution_ambiguous",
                        scene_id=scene_id,
                        detail=f"第 {index} 段无法从文本判定场景，已取首场景；请核对本段场景归属",
                        candidates=candidates,
                    )
                )

        resolved.append(
            SceneAssets(
                scenes=tuple(dict.fromkeys(scene_names)),
                characters_in_scene=tuple(found_characters),
                props=tuple(found_props),
            )
        )
    return resolved, warnings


def split_episode(
    parsed: ParsedEpisode,
    episode: int,
    *,
    registered: Mapping[str, Collection[str]],
    declared_seconds: int | None = None,
) -> MechanicalStoryboard:
    """把一集源稿机械切成完整分镜；输入非法时抛 :class:`StoryboardSplitError`。

    每段时长由内容决定：台词/画外音占音频时间轴，动作变化与台词重叠，不相加；
    单段不超过 ``MAX_SCENE_SECONDS``，内容更长就多切一段。``declared_seconds``
    （源稿【本集时长】）只作参考回传，不参与分摊，也不再要求总时长与之相等。
    """

    entries = _flat_beats(parsed)
    if not entries:
        raise StoryboardSplitError("源稿没有可分镜的动作或台词")
    weights = [beat_seconds(beat) for _block, beat in entries]
    declared = int(parsed.total_duration or declared_seconds or 0)
    scene_names = _registered_map(registered, "scene")
    scene_boundaries: set[int] = set()
    previous_scene: str | None = None
    for beat_index, (_block, beat) in enumerate(entries):
        if beat.kind != "action":
            continue
        establishing = [
            name
            for name in scene_names.values()
            if any(
                beat.text.startswith(alias + separator)
                for alias in _scene_aliases(name)
                for separator in ("，", ",", "：", ":")
            )
        ]
        if len(establishing) == 1:
            scene_name = establishing[0]
            if beat_index > 0 and scene_name != previous_scene:
                scene_boundaries.add(beat_index)
            previous_scene = scene_name
    groups = _content_groups(entries, weights, scene_boundaries=scene_boundaries)
    durations = [_group_seconds(entries, weights, group) for group in groups]
    assets, warnings = _derive_assets(entries, groups, registered, episode)
    scenes: list[MechanicalScene] = []
    for index, (group, duration) in enumerate(zip(groups, durations, strict=True), 1):
        beats = [entries[beat_id - 1][1] for beat_id in group]
        scenes.append(
            MechanicalScene(
                scene_id=f"E{episode}S{index:02d}",
                beat_ids=tuple(group),
                duration_seconds=duration,
                scene_description=_build_scene_description(beats),
                assets=assets[index - 1],
            )
        )
    return MechanicalStoryboard(
        scenes=tuple(scenes),
        warnings=tuple(warnings),
        declared_seconds=declared,
        actual_seconds=sum(scene.duration_seconds for scene in scenes),
    )


__all__ = [
    "ACTION_BEAT_SECONDS",
    "MECHANICAL_STORYBOARD_VERSION",
    "MIN_SHOT_SECONDS",
    "TARGET_SCENE_SECONDS",
    "MechanicalScene",
    "MechanicalStoryboard",
    "StoryboardSplitError",
    "StoryboardWarning",
    "split_episode",
]
