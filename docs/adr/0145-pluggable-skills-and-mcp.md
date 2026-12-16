---
status: accepted
---

# 技能与 MCP 统一插件管理，运行时按有效配置装配

2026-12-04，用户要求先推送已有代码，再将技能与 MCP 拆成可安装、可启停的插件，同时供内嵌 Agent 与代码编排使用。此前 `OptionsAssembler` 固定创建 ArcReel MCP，`AssistantService` 要求所有内置技能存在，直接生成入口按固定路径读取规则，没有共同的有效状态或依赖检查。

## 决策

- 新增 `lib/plugins`，统一管理清单、版本、依赖、全局启停、项目覆盖和技能文件投影。`server/plugins` 只负责 SDK 与 MCP 协议适配；核心库不依赖服务端、Web 框架或 Agent SDK。
- 以 `schema_version: 1` 定义包兼容性。包可包含 Skill、MCP 或二者；声明消费者、工具白名单、所需模型能力和明确的代码读取文件。模型配置仍由现有供应商及模型系统管理，不把模型和凭证写进技能。
- 内置技能自动登记为内置插件，ArcReel 工具继续只在现有工具集声明一次。内置能力默认启用，保留现有制作流程；安装的第三方包默认停用。第一版从 ZIP 安装技能包，从配置添加 stdio、HTTP 或 SSE MCP。
- 数据根 `plugins/` 保存登记、不可覆盖的版本包与连接装配快照，复用现有数据根备份。凭证保存为后端环境变量引用，不在包里保存原文。安装不会调用模型或执行插件程序；启用 stdio MCP 后建立连接会启动所配置的程序，因此安装源和程序须可信。
- 技能停用时从 `.claude/skills` 移至项目 `.arcreel/disabled-skills`，保留用户定制。同步内置 profile 前恢复内置保留文件，避免把停用误判为主动删除；导入技能在 profile 同步期间单独保留，防止全量 reset 丢失定制。同步后重新应用有效状态。升级只更新未修改文件，用户编辑和主动删除保留。
- 安装、配置和投影共用跨进程锁，登记原子写入。投影失败按项目登记为不可用，保留原文件，不以启用按钮状态宣称已加载。升级使用新版本号，回滚切换已安装版本，卸载保留版本包、项目文件和生成物。
- Agent 按需发现和读取已启用技能，MCP 按有效清单装配。PreToolUse 在实际调用前检查当前启停、依赖、消费者和工具权限，覆盖旧会话；ArcReel 工具调用入口同时检查远程及内嵌调用。
- 空闲会话在插件修订变化后通过原有 SessionActor 断开并自动重连，保留会话历史；运行中的会话不因配置变化被强制中断。停用立即拒绝后续调用，已发出的请求不自动取消。旧连接遇到包版本变化时拒绝混用，新一轮重连加载配置。
- 代码编排按明确能力选择插件：既有正文、改写与分镜提示词的技能读取入口共用启停检查；新编排可调用 `read_workflow_inputs` 读取声明文件，或 `use_external_mcp` 发现和调用外部 MCP。Skill 的停用约束消费该 Skill 的入口；不消费该 Skill 的确定性业务服务仍保留自身职责。
- 装配快照记录项目、会话、修订、插件版本、清单摘要和实际技能文件摘要；沿用已有执行记录展示工具、输入、模型与结果，不增加生成后的质量审查。

## 保留与限制

保留 ADR 0106、0108 的生成前规则、规划单一来源、完整必要输入和一次生成交付；保留制作步骤读写范围、来源和覆盖保护。已有内容、资产、时长预算与媒体不变，不自动重新生成。插件中心与现有端点市场职责分离，暂不接入远程插件市场和供应商实现插件。

按项目要求只做代码走读、静态检查和手动服务可用性确认，不新增、修改或运行测试。首次推送前已有全量静态检查受历史测试类型诊断、临时前端脚本和未使用导出影响，这些不作为本次插件实现通过验收的证据。

## 自建技能编辑入口

2026-12-04，用户补充要求支持自定义创建技能。已有插件中心只有 ZIP 导入和 MCP 配置，普通用户无法直接编写技能。新增技能表单与创建、读取和更新接口，名称、适用场景、正文、版本及可选依赖组成请求；服务端以 YAML 序列化元数据，自动生成标准 `SKILL.md` 和清单，复用不可覆盖版本包安装器及原有启停投影。

首次创建与导入保持相同的默认停用行为，`origin=created` 区分自建技能。创建在安装锁内拒绝已有标识，编辑只接受自建技能并要求新版本，保留安装状态、启停选择、版本回滚和项目定制保护。接口不允许自建技能覆盖内置或导入插件，不调用模型、不代写正文、不自动执行新技能。登记旧数据缺少 `origin` 时按导入插件兼容，无需重置已有配置。

## 按制作步骤分类

2026-12-04，用户要求插件中心按「剧本 → 资产 → 分镜 → 编写分镜提示词 → 编写参考图 → 视频」分类。此前页面只按 Skill/MCP 和启用状态筛选，技能平铺，且内部标识不能代表实际职责：`generate-script` 编写分镜提示词，`generate-storyboard` 生成参考图，不应分别误归剧本和机械分镜。

插件清单新增可选 `workflow_stages` 数组，取值为 `script`、`assets`、`storyboard`、`prompts`、`references`、`video`。旧包默认空数组，无需迁移；自建技能表单支持多选，保存、读取、版本包及回滚沿用原安装链路保留分类。内置技能按当前职责显式登记，不根据标识或描述关键词猜测。分类仅为展示元数据，不参与权限、依赖或制作编排。

全局与项目插件中心共用六步筛选和有序分组；通用、未声明分类的技能与纯 MCP 工具分别展示。多步骤技能在各所属分组出现，仍操作同一插件。机械分镜由现有项目流程完成，没有独立技能时说明现状，不将参考图技能冒充机械分镜。保留搜索、状态筛选、详情、启停、导入与项目覆盖，不修改项目内容或触发生成。

## Trace-driven runtime corrections (2026-12-05)

Trace 27c8d6d9 recorded three connection failures, a timeout, and a cancelled fifth generation. Preserve the selected-plan source, complete writing contract, one-pass generation, existing artifacts, and unrelated working-tree changes.

- Registered, enabled plugins are mandatory for business skills in workflow reads and Agent calls. Unmanaged skills are rejected. SDK primitives remain runtime infrastructure rather than business plugins.
- Preserve provider timeouts (connect 10s, read 300s, write 30s, pool 10s) and at most two native backend attempts; timeout remains non-retryable. Record safe host, provider/model, timeout, status, effective output limit and exception type chain without credentials or response bodies.
- After an exhausted connection/timeout failure, block the same project/session/artifact/episode/stage for 300 seconds independent of prompt changes. Non-session callers use user identity. The process-local cooldown resets on restart; it is not a distributed circuit breaker.
- Honor an explicit positive output limit within the registered model ceiling; preserve the default ceiling and complete-output rejection. This replaces silently discarding the caller's limit, not the complete-input contract or the universal default.
- Link question_answer entries to AskUserQuestion by tool_use_id in the trace view and Markdown export. Include recorded structured answers; never infer authorization from missing historical answers.

Use static checks and service HTTP availability only. Do not generate content or add post-generation review/repair.
