"""参考素材与视频请求共用的镜头抽样规则。"""

from collections.abc import Sequence


def selected_shot_indices(total: int, count: int, priorities: Sequence[int] = ()) -> list[int]:
    """按时间顺序选择零基镜头索引，保留首尾并优先保留显式关键瞬间。"""
    if total <= 0 or count <= 0:
        return []
    if total <= count:
        return list(range(total)) + [total - 1] * (count - total)
    if count == 1:
        return [0]
    picked = {0, total - 1}
    for index in priorities:
        if len(picked) >= count:
            break
        if 0 <= index < total:
            picked.add(index)
    remaining = [index for index in range(total) if index not in picked]
    needed = count - len(picked)
    for slot in range(needed):
        picked.add(remaining[int(slot * len(remaining) / needed)])
    return sorted(picked)
