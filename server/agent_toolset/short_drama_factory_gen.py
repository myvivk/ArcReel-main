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
        "完整工厂创作使用 artifact_kind=workflow、episode 与 stage=write，一次执行既定生成及入库顺序。"
        "workflow 自动复用已入库工件，保留已有正文；失败返回 stopped_step/completed_steps 并停止，不重试或返修。"
        "批量按集号升序逐集调用 workflow，失败即结束本批。其余 artifact_kind 仅用于独立工件任务。"
        "短剧工厂文本生成：把某一类工厂工件的写作交给用户配置的强文本模型。"
        "传入工件类型 artifact_kind、任务 prompt、目标 episode 与可选 system_prompt，服务端自动加载项目编剧技能和有界系列上下文。"
        "新建 episode_plan 不继承本集旧规划；正文用 episode_plan_revision 引用同会话新规划的 output_revision，省略则只用已入库规划，不复制全文。"
        "工具经 TextGenerator 用 COMPLEX 档文本模型产出本步结构化工件，服务端校验字段并确定性渲染 Markdown，原子暂存到 drafts/short_drama/，不返回全文，不调用 Write 搬运。"
        "回执 path 用于入库，draft_path 是暂存位置，context_evidence 列出来源与裁剪，output_revision 是输出版本，入库时传 draft_revision。正文 speech_estimate 仅按实际对白和项目语速估时，不含独立动作停顿；不可用时不得按全文字数替算，不作为交付门禁或自动改稿依据。无需预读参考规则、全部历史或工具源码；仅按回执补读具体必需项目资料。正文由 "
        "ingest_short_drama_artifacts 原样落盘。"
        " 正文实际使用 short-drama-writing 与共用契约，不向写作模型注入编排手册。"
        " ledger 必须传目标 episode 并在正文入库后调用；第 1 集无台账时先同批入库规划与正文，无需初始化台账；服务端读取已交付正文，不用 prompt 概括替代事实。"
        " context_evidence 记录每份输入用途、版本、被排除章节、插件状态及实际消息 hash。"
        " prompt 仅表达当前任务，不把旧工件摘要或逐字呈现重写成新的创作要求；系列事实由服务端按用途投影。"
        " 生成失败即停止本轮并报告原始回执；不得重试确定性输入错误、跳过规划、搜索替代写作路径或修改规则文件。"
        " 相同会话和完整输入的重复调用复用持久化暂存回执，不重新生成；resumed 表示复用，next_action 标明交接步骤。"
        " 服务端仅对已有角色缺少外观/语言特征、台账缺少引用执行最多一次字段补交；有效字段冻结，不改剧情或正文，不追加质量审核。"
        " 补交次数和原始响应持久化；最终失败后 Agent 不再次调用工具尝试补交。"
        " Transport failures exhaust the backend retry budget: stop and report diagnostics and cooldown;"
        " never drop requirements, switch models, or retry in a loop. Explicit max_output_tokens is honored within model limits."
    ),
    request_model=ShortDramaFactoryGenRequest,
    migration=BLOCKED,
    domain_key="script",
    handler=generate_short_drama_factory,
)

__all__ = ["GENERATE_SHORT_DRAMA_FACTORY"]
