"""工厂文本生成工具：把剧本/工件写作交给用户配置的强文本模型。

短剧工厂的写作（核心原则①「写作交文本模型」）由本工具经 ``TextGenerator`` 完成，
Agent 只负责目标编排、暂存与落盘，不自己写正文。
"""

from __future__ import annotations

from server.agent_toolset.declaration import BLOCKED, ToolDeclaration
from server.tool_runtime import ShortDramaFactoryGenRequest, generate_short_drama_factory

GENERATE_SHORT_DRAMA_FACTORY = ToolDeclaration(
    name="generate_short_drama_factory",
    description=(
        "短剧工厂文本生成：把某一类工厂工件的写作交给用户配置的强文本模型。"
        "传入工件类型 artifact_kind、任务 prompt、目标 episode 与可选 system_prompt，服务端自动加载项目编剧技能和有界系列上下文。"
        "新建 episode_plan 不继承本集旧规划；episode 正文用 episode_plan_text 单独传入同会话新规划，省略则只用已入库规划，不在 prompt 重复粘贴规划。"
        "工具经 TextGenerator 用 COMPLEX 档文本模型产出该工件 Markdown 原文并返回；"
        "回执 text 是原文，context_evidence 列出来源与裁剪，output_revision 是输出版本。正文 speech_estimate 仅按实际对白和项目语速估时，不含独立动作停顿；不可用时不得按全文字数替算，不作为交付门禁或自动改稿依据。无需预读参考规则、全部历史或工具源码；仅按回执补读具体必需项目资料。正文由 "
        "ingest_short_drama_artifacts 原样落盘。"
    ),
    request_model=ShortDramaFactoryGenRequest,
    migration=BLOCKED,
    domain_key="script",
    handler=generate_short_drama_factory,
)

__all__ = ["GENERATE_SHORT_DRAMA_FACTORY"]
