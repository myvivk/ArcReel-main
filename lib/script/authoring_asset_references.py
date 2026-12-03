"""提示词编写的已有资产引用补充；不修改分镜结构或资产登记。"""

import re
from collections.abc import Mapping, Sequence
from typing import Any

from lib.project.episode_asset_references import ReferencedAsset
from lib.script.shot_prompt_standard import reference_tokens

REFERENCE_FIELDS = {"character": "characters_in_scene", "scene": "scenes", "prop": "props"}


def supplement_authoring_references(
    entry: Mapping[str, Any],
    candidates: Sequence[ReferencedAsset],
    *,
    prompt_text: str | None = None,
    project: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """输入阶段按本镜正式名提及补充；输出阶段只按显式引用补充，原引用保留。"""
    result = dict(entry)
    by_name: dict[str, list[ReferencedAsset]] = {}
    for ref in candidates:
        by_name.setdefault(ref.name, []).append(ref)
        if project is not None and prompt_text is None and ref.owner is None:
            bucket_key = {"character": "characters", "scene": "scenes", "prop": "props"}.get(ref.asset_type)
            bucket = project.get(bucket_key, {}) if bucket_key else {}
            record = bucket.get(ref.name, {}) if isinstance(bucket, Mapping) else {}
            aliases = record.get("aliases", []) if isinstance(record, Mapping) else []
            if isinstance(aliases, list):
                for alias in aliases:
                    if isinstance(alias, str) and alias.strip() and alias.strip() != ref.name:
                        by_name.setdefault(alias.strip(), []).append(ref)
    if prompt_text is None:
        text = "\n".join(str(entry.get(field) or "") for field in ("source_text", "scene_description"))
        speakers = [
            str(voice.get("speaker") or "") for voice in (entry.get("utterances") or []) if isinstance(voice, Mapping)
        ]
        pattern = "|".join(re.escape(name) for name in sorted(by_name, key=lambda name: (-len(name), name)))
        names: list[str] = list(
            dict.fromkeys([*([match.group(0) for match in re.finditer(pattern, text)] if pattern else []), *speakers])
        )
    else:
        names = list(dict.fromkeys(reference_tokens(prompt_text)))
    for name in names:
        matches = by_name.get(name, [])
        if len(matches) != 1:
            continue
        ref = matches[0]
        field = REFERENCE_FIELDS.get(ref.asset_type)
        if field is None:
            continue
        result[field] = list(dict.fromkeys([*(result.get(field) or []), ref.name]))
    return result
