"""源稿道具身份与局部指代；状态不另建资产，歧义不猜测。"""

from __future__ import annotations

import re
from collections.abc import Collection

from lib.project.asset_types import asset_name_comparison_key

_STATE_PREFIX = re.compile(r"^(?:(?:一|这|那)[只个本支件把张])?(?:倒扣|倒置|打开|翻开|摊开|合上|关上|握着|拿着)(?:的)?")
_PART_NAMES: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("记录本", ("登记栏", "登记页", "记录本", "记录页")),
    ("磁带机", ("磁带仓", "带仓", "磁带盘", "卷带盘")),
    ("杯", ("杯子", "杯盖", "杯壁", "杯身", "杯底")),
    ("卡", ("卡面", "卡纸", "红层", "蓝层")),
)
_CONTEXT_NAMES: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("记录本", re.compile(r"(?:碰|问|看|拿|翻|拍|把)(?:这本|那本)?记录|记录(?=已经|上|里)")),
    ("卡", re.compile(r"(?:碰|问|看|拿|拍|把)(?:这张|那张)?卡(?!住|顿|壳)|(?:这张|那张)卡")),
)


def resolve_prop_name(name: str, names: Collection[str], *, declared: Collection[str] = ()) -> str | None:
    """优先声明的完整身份；只移除有限状态前缀，不剥离颜色、材质等身份特征。"""
    keys = {asset_name_comparison_key(value): value for value in names}
    declarations = {asset_name_comparison_key(value) for value in declared}
    key = asset_name_comparison_key(name)
    if key in declarations and key in keys:
        return keys[key]
    base = _STATE_PREFIX.sub("", name, count=1)
    base_key = asset_name_comparison_key(base)
    if base != name and base_key in keys:
        return keys[base_key]
    return keys.get(key)


def canonical_prop_names(names: Collection[str], *, declared: Collection[str] = ()) -> tuple[str, ...]:
    """把历史状态名映射回本集声明身份，不删除资产或图片。"""
    return tuple(dict.fromkeys(resolve_prop_name(name, names, declared=declared) or name for name in sorted(names)))


def mentioned_props(text: str, names: Collection[str], *, declared: Collection[str] = ()) -> list[str]:
    """完整名称、唯一简称和功能部件指代；多个候选时不任意选择。"""
    canonical = canonical_prop_names(names, declared=declared)
    hits: list[tuple[int, str]] = []
    for name in canonical:
        aliases = {name}
        for original in names:
            if resolve_prop_name(original, names, declared=declared) == name:
                aliases.add(original)
        suffix = name[-2:]
        if len(name) > 2 and sum(other.endswith(suffix) for other in canonical) == 1:
            aliases.add(suffix)
        for ending, parts in _PART_NAMES:
            if name.endswith(ending) and sum(other.endswith(ending) for other in canonical) == 1:
                aliases.update(parts)
        positions = [text.find(alias) for alias in aliases if alias in text]
        for ending, pattern in _CONTEXT_NAMES:
            if name.endswith(ending) and sum(other.endswith(ending) for other in canonical) == 1:
                positions.extend(match.start() for match in pattern.finditer(text))
        if positions:
            hits.append((min(positions), name))
    return [name for _position, name in sorted(hits)]
