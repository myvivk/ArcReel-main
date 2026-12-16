"""Artifact-specific output contracts and deterministic Markdown rendering."""

from __future__ import annotations

import json
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, create_model


class OutputObject(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class Character(OutputObject):
    name: str = Field(min_length=1)
    identity: str = Field(min_length=1)
    appearance: str = Field(min_length=1, pattern=r"\S")
    desire: str = Field(min_length=1)
    secret: str = Field(min_length=1)
    arc_direction_and_trigger: str = Field(min_length=1)
    voice: str = Field(min_length=1, pattern=r"\S")
    relationships: str = Field(min_length=1)
    knowledge_and_reveal_conditions: str = Field(min_length=1)


class CharacterBible(OutputObject):
    title: str = Field(min_length=1)
    characters: list[Character] = Field(min_length=1)


class LedgerFact(OutputObject):
    category: str = Field(pattern="^(伏笔|人物|道具|世界规则|承接待办)$")
    subject: str = Field(min_length=1)
    status: str = Field(pattern="^(已发生|人物说法|未知|冲突)$")
    statement: str = Field(min_length=1)
    source_ids: list[str] = Field(min_length=1, description="只能选择本次输入中存在的正文行 ID")


class Ledger(OutputObject):
    title: str = Field(min_length=1)
    facts: list[LedgerFact] = Field(min_length=1)


class Episode(OutputObject):
    header: str = Field(min_length=1, description="模板全部集头字段，保持现有 Markdown 格式")
    scenes: list[str] = Field(min_length=1, description="每项是一条完整 [场景] 声明")
    characters: list[str] = Field(min_length=1, description="每项是一条完整 [人物] 声明，包含隐身出镜角色")
    props: list[str] = Field(description="每项是一条完整 [道具] 声明")
    beats: list[str] = Field(min_length=1, description="按原文顺序逐条输出动作、对白或中段小钩标记")
    ending: str = Field(min_length=1, description="模板本集断章卡点行")


_SECTIONS = {
    "series_outline": {
        "mainline": "一句话主线",
        "relationships": "人物关系",
        "conflict_progression": "冲突升级",
        "acts_and_units": "四幕与单元",
        "outcomes_and_costs": "阶段成果与代价",
        "reveal_order": "伏笔与揭示顺序",
        "paywalls_and_continuation": "付费墙与续写空间",
    },
    "episode_plan": {
        "target_and_duration": "阶段与目标时长",
        "opening_selection": "开场钩子选型",
        "starting_state": "起始与承接",
        "audience_information": "必要观众信息及呈现",
        "rounds_and_choices": "回合事件与选择变化",
        "midpoint": "中段信息",
        "duration_allocation": "时长预算与承载",
        "cast_and_props": "实际出场与道具",
        "outcomes": "兑现成果",
        "ending_state": "唯一断章状态",
        "reveal_boundaries": "揭示边界",
        "next_episode": "下一集承接",
    },
}


def output_model(kind: str) -> type[BaseModel] | None:
    fixed = {"character_bible": CharacterBible, "episode": Episode, "ledger": Ledger}
    if kind in fixed:
        return fixed[kind]
    if kind not in _SECTIONS:
        return None
    fields: dict[str, Any] = {"title": (str, Field(min_length=1))}
    fields.update({name: (str, Field(min_length=1, description=label)) for name, label in _SECTIONS[kind].items()})
    return create_model("Factory_" + kind, __base__=OutputObject, **fields)


def output_instruction(kind: str) -> tuple[str, dict[str, Any] | None]:
    model = output_model(kind)
    if model is None:
        return "", None
    schema = model.model_json_schema()
    return (
        "\n\n# 本步结构化交付协议\n"
        "交付且仅交付符合下列 schema 的 JSON 对象，不使用代码围栏。"
        "此前 Markdown 模板规定内容与渲染格式；本协议规定传输结构，服务端逐字段保留原文并渲染 Markdown。"
        "每个字段只承担其名称与说明所定义的职责，不添加其他字段，不把其他步骤的内容塞进合法字段。"
        "人物圣经只定义角色条件，不安排四幕、集号与付费墙。"
        "台账只输出本集新增或变化的事实，每项 source_ids 只能选本次服务端提供的已交付正文行 ID；旧历史由服务端保留。"
        "证据只能证明原文实际表达的范围，矛盾标为冲突、未给出的状态保持未知。\n"
        "服务端只对已有角色缺少外观或语言特征、台账缺少证据引用提供至多一次字段补交；"
        "有效字段保持不变，不补写正文、改写剧情或修正已有事实。\n" + json.dumps(schema, ensure_ascii=False),
        schema,
    )


def ledger_evidence_index(delivered_body: str) -> dict[str, str]:
    """Number immutable source lines; the model selects IDs, never rewrites quotes."""
    lines = [line.strip() for line in delivered_body.splitlines() if line.strip()]
    return {f"L{index:04d}": line for index, line in enumerate(lines, start=1)}


def render_output(
    kind: str,
    text: str,
    *,
    delivered_body: str = "",
    previous_ledger: str = "",
    evidence_index: dict[str, str] | None = None,
) -> str:
    model = output_model(kind)
    if model is None:
        return text
    output = model.model_validate_json(text)
    if isinstance(output, Episode):
        for prefix, lines in (("[场景]：", output.scenes), ("[人物]：", output.characters), ("[道具]：", output.props)):
            if any(not line.startswith(prefix) or "\n" in line for line in lines):
                raise ValueError("Invalid episode declaration: " + prefix)
        if any("\n" in beat for beat in output.beats):
            raise ValueError("Episode beats must be individual lines")
        return "\n\n".join(
            [
                output.header,
                "\n".join(output.scenes + output.characters + output.props),
                "\n".join(output.beats),
                output.ending,
            ]
        )
    if isinstance(output, CharacterBible):
        parts = ["# 人物圣经 ·" + output.title]
        for character in output.characters:
            parts.append("## " + character.name)
            for label, value in zip(
                ("角色", "外形", "欲望", "秘密/软肋", "弧光", "语言指纹", "关系", "知情与揭示条件"),
                (
                    character.identity,
                    character.appearance,
                    character.desire,
                    character.secret,
                    character.arc_direction_and_trigger,
                    character.voice,
                    character.relationships,
                    character.knowledge_and_reveal_conditions,
                ),
                strict=True,
            ):
                parts.append(f"【{label}】：{value}")
        return "\n\n".join(parts)
    if isinstance(output, Ledger):
        evidence_index = evidence_index or ledger_evidence_index(delivered_body)
        parts = [previous_ledger.rstrip()] if previous_ledger.strip() else ["# 台账 ·" + output.title]
        parts.append("## 本集有据变更")
        for fact in output.facts:
            if not fact.source_ids or any(source_id not in evidence_index for source_id in fact.source_ids):
                raise ValueError("Ledger source id does not exist in delivered episode")
            parts.append(f"### {fact.category}：{fact.subject}\n状态：{fact.status}\n{fact.statement}")
            parts.extend(f"依据 {source_id}：{evidence_index[source_id]}" for source_id in fact.source_ids)
        return "\n\n".join(parts)
    data = output.model_dump()
    return "\n\n".join(
        ["# " + data["title"], *[f"## {label}\n\n{data[name]}" for name, label in _SECTIONS[kind].items()]]
    )
