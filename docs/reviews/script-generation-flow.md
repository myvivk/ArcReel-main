# 剧本生成与手动编辑链路审阅

日期：2026-12-03。依据当前工作区代码走读，包含已有未提交的编剧规则与生成装配变更。本文件描述实际路径；不代表已运行真实生成或确认成稿质量。

## 1. Review 范围与行为变更

问题：集页的工厂 Markdown 剧本仅以 pre 展示，原创与原文改编都没有手动修改剧本入口。证据：`frontend/src/components/canvas/episode-page/FactoryEpisodeSourceView.tsx`；`server/routers/short_drama.py` 原来只有源稿 GET 与分镜 reimport POST。底层 `lib/script/short_drama_source.py` 已提供锁内 revision 比对与原子写入。

本次最小变更：剧本页增加编辑、保存、取消；新增同一路径 PUT，复用底层保存函数。请求必须携带开始编辑时的 expected_revision，空白正文拒绝保存，版本冲突返回 409；失败保留草稿。只修改本集 Markdown，不调用模型，不修改原文、规划、系列台账、资产、分镜或媒体。后续机械分镜仍须显式执行。已有项目内容不自动重算。

依据：ADR 0106、0108；保留单一规划来源、用户要求优先、对白动作并行、一次写作交付和已有产物覆盖保护。本次没有修改生成算法、编剧 skill 或已有生成物。新增接口沿用 app 挂载的鉴权，要求 CurrentUser；项目与集存在性按现有短剧源稿入口检查。

## 2. 总流程

从集页「剧本」入口开始，按项目创作模式进入以下两条路径。两条路径保存的剧本都可以手动编辑。

### AI 原创

1. 填写创意简报，交给内嵌 Agent。
2. Agent 使用 `short-drama-factory` skill 编排生成任务。
3. 首批先补齐人物圣经与全剧大纲；已有系列沿用现有资料。
4. 按「本集规划 → 本集正文 → 更新台账」调用文本生成工具。
5. 原样暂存生成结果到 `drafts/short_drama/`。
6. 调用工件入库工具，保存正式剧本及配套工件。
7. 剧本页读取并展示已保存的 Markdown。

### 导入原文

1. 输入或保存本集原文。
2. 执行生成前容量评估；通过后继续改编。
3. 加载 `rewrite-source-episode` 的项目写作规则。
4. 调用文本模型，一次生成本集改编剧本。
5. 保存原文、剧本与导入信息。
6. 剧本页读取并展示已保存的 Markdown。

### 两条路径汇合后的操作

| 操作 | 流程 | 是否自动执行 |
| --- | --- | --- |
| 手动编辑（可选） | 编辑正文 → 携带开始编辑时的 revision 保存源稿 | 用户点击保存才执行 |
| 更新分镜 | 显式点击 AI 分镜 → 从已保存源稿机械切分 | 生成或保存剧本不会自动执行 |
| 后续制作 | 编写分镜提示词 → 生成图像、视频 | 按对应制作入口分别执行 |

手动编辑是可选操作，不是进入分镜的前置要求。下面第 3、4 节分别展开两条生成路径的实际调用与 skill 装配。

## 3. AI 原创工厂：逐步调用

| 顺序 | 实际入口或模块 | 权威输入与处理 | 输出与写入边界 |
| --- | --- | --- | --- |
| 1 | `frontend/src/components/canvas/shared/ShortDramaGenerateDialog.tsx` | `buildOriginalShortDramaPrompt` 固化目标集、总集数、题材、简报、基调、档位；续写沿用已有系列；项目时长决定默认档位 | 交给内嵌 Agent 的任务，不直接生成正文 |
| 2 | 项目 `.claude/skills/short-drama-factory/SKILL.md` | Agent 按技能编排；已有目标直接执行，必要时查询项目或工件清单 | 首批补人物圣经和大纲，再按规划、正文、台账顺序调用工具 |
| 3 | `server/tool_runtime.py::generate_short_drama_factory` | 从 episode/artifact 推断集与工件类型，接受 stage、prompt、episode_plan_text、system_prompt、user_requirements | 调用 `build_factory_messages`，不由编排 Agent 自写正文 |
| 4 | `server/services/short_drama_generation.py::_build_factory_context` | 装配项目规则、系列背景、已确认事实、前集资料和唯一分集规划；记录来源、裁剪与 hash | context_evidence；必要规则缺失或装不全时在生成前报错 |
| 5 | 同模块 `build_factory_messages` | system 放用户明确要求、共用契约、本次任务与补充文风；user 放选定规划、系列背景、辅助参考 | 两层实际模型消息；任务全文只注入一次 |
| 6 | `TextGenerator.create(TextTaskType.FACTORY)` | 经项目配置选择强文本模型；purpose 为 SCRIPT_GENERATION；`require_complete=True`，输出上限使用后端默认 | 返回 Markdown；截断返回 text_output_truncated，不当完整正文入库 |
| 7 | 工具回执 | text、provider、model、artifact、context_evidence、output_revision；正文另有 speech_estimate | 纯对白估时为非阻断信息，解析不可用不触发返修，不等于实测片长 |
| 8 | Agent Write | 原样保存工具返回文本 | 项目 `drafts/short_drama/`，不直接写正式 source 或原生分镜 JSON |
| 9 | `ingest_short_drama_artifacts` → `lib/short_drama_ingest.py` | 每项提交暂存路径；检查交付路径、版本和必要工件；首批补系列资料，每集交规划与正文，台账随批更新 | 正式 `source/short_drama/`；只有入库成功才报告落库完成 |
| 10 | `useFactoryEpisodeSource` → `API.getShortDramaSource` → GET short-drama-source | 读取当前集正式源稿及 revision | 显示 Markdown；响应还含资产缺描述信息与 readiness，不代表新增模型审查 |

### 3.1 规划选择

正文显式传 `episode_plan_text` 时完整使用请求版本，不再加载磁盘旧规划；省略时使用已入库规划，不自动选 drafts。新规划 write 阶段不继承本集旧规划。选择结果与 hash 记录到 `context_evidence.plan_selection`。同会话生成而尚未入库的新规划必须通过专用字段传入，不重复拼到 prompt。

### 3.2 工厂 skill 与参考文件的实际装配

配置源位于 `agent_runtime_profile/.claude/skills/short-drama-factory/`；实际生成读取项目 `.claude/skills/short-drama-factory/`。配置源不等于当前项目实际文件，review 应核对项目版本与 context_evidence 的 hash。项目自定义规则不应被强制覆盖。

| 文件或规则 | 装配条件 | 职责 |
| --- | --- | --- |
| `SKILL.md` | 工厂编排；服务端也读取项目技能 | 工具顺序、交付边界、用户要求传递；不替代文本模型写作 |
| `references/generation-contract.md` | 公共规则，规划与正文完整保护 | 八项创作要求、事实边界、同次写作与制作交接；进入 system |
| `references/audiovisual-writing-rules.md` | episode、episode_plan | 声画动作与对白组织、数值与示例；完整保护并进入 system |
| `references/screenplay-compliance-rules.md` | 公共参考；compliance stage 也选择 | 生成前合规规则；加载文件不等于默认执行独立合规审查 |
| `references/golden-3s-hook-library.md` | episode、episode_plan | 开场案例，完整保护；迁移组织方法，不借用案例剧情事实 |
| `templates/episode-format.md` | episode | 正文格式，完整保护 |
| `references/dialogue-doctor-anti-ai.md` | episode，或 review/revise | 正文生成前对白参考；文件名含 doctor 不代表默认写后精修 |
| `references/hongguo-beat-sheet.md` | episode_plan、series_outline | 分集规划与全剧结构参考 |
| `references/continuity-ledger.md` | episode_plan、ledger，或 review | 连续性与台账参考 |
| `references/character-bible.md` | character_bible | 人物圣经结构与人物设计参考 |
| `references/emotion-flow-roundtrip.md` | series_outline | 情绪流与全剧结构参考 |
| `templates/ledger.md` | ledger | 台账格式 |
| `_machine_contract()` | 规划、正文的上下文装配 | 读取 profile 中 `scripts/validate_episode.py` 的结构参考；不是运行该脚本，不是写后测试或审查 |

默认 stage 为 write。review、revise、compliance 是显式任务分支，不是默认生成必经节点。默认不生成 reports 和 compliance 工件，不自动调用医生精修、评分或返修。

### 3.3 正式工件

- 系列：`source/short_drama/character-bible.md`、`series-outline.md`、`ledger.md`。
- 分集规划：`source/short_drama/episode-plan/episode_NN.plan.md`。
- 正文：`source/short_drama/episodes/episode_NN.md`，NN 至少两位。
- 历史可选报告：`reports/episode_NN.machine.md`、`compliance/episode_NN.compliance.md`；默认流程不要求生成。

## 4. 原文改编：独立路径

| 顺序 | 入口或模块 | 实际行为 |
| --- | --- | --- |
| 1 | `SourceImportPanel.tsx` | 原文与剧本两个视图；原文可独立保存，修改原文不自动重生成剧本 |
| 2 | `server/routers/source_import.py` | POST source-import/validate 仅评估；PUT source-import/original 仅保存原文；POST source-import 执行改编 |
| 3 | `server/services/source_import.py::import_source_episode` | 限定 source_import 模式，检查集、原文非空与密度；读取原文和剧本基线 revision，检查媒体覆盖确认 |
| 4 | `_assess_source_readiness` | 生成前模型容量评估；可复用缓存，评估不通过则不调用正文生成。它是当前实际链路的一次额外生成前调用 |
| 5 | `collect_previous_episode_context`、`_prompt_context` | 装配前集、项目档位、已登记资产及本集原文 |
| 6 | `read_script_rewrite_skill` | 每次逐字读取项目 `.claude/skills/rewrite-source-episode/references/writing-rules.md`；缺失才从 profile 播种一次，之后项目文件为唯一来源 |
| 7 | `build_source_import_prompt` → `_generate_import_script` | 使用上述写作规则一次生成工厂单集格式；不会走原创工厂的规划、人物圣经和台账生成顺序 |
| 8 | `_save_import` | 事务提交前再次核对基线；保存原文、剧本及相应导入信息；返回 model、warnings、quality_warnings |
| 9 | 剧本页 | 切到剧本视图；告警仅本次响应展示，不按告警自动返修 |

`rewrite-source-episode` 与 `short-drama-factory` 是两种创作模式的技能，不应假定两者的所有参考文件同时加载。项目设置 `ScriptRewriteSkillTab.tsx` 提供改编规则编辑；该编辑修改的是后续生成规则，不是本集正文。

当前实现还保留 `_machine_issues` 等生成后非阻断告警，以及短档默认口播预算提示。这些属于现状记录，值得单独 review 是否与最新生成约束一致；本次没有扩大范围修改它们，不能描述为已撤销。

## 5. 手动编辑与保存

入口：集页「剧本」视图右上角，原创和原文改编共用 `ScriptEditor`，编辑、保存与取消通过 `EpisodeHeaderActions` 显示在页头操作栏。点击「编辑剧本」时保存正文与 revision 快照。保存请求：

```http
PUT /api/v1/projects/{project_name}/episodes/{episode}/short-drama-source
Content-Type: application/json

{"markdown":"完整剧本 Markdown","expected_revision":"开始编辑时的 SHA256"}
```

实际 API 前缀以 `frontend/src/api.ts` 的请求基址和 app 路由挂载为准；业务路径是 `/projects/{project_name}/episodes/{episode}/short-drama-source`。

服务端 `_require_source_episode` 校验项目与集，`save_short_drama_source` 在项目源稿写锁内比较当前 SHA256 并原子保存。仅允许携带现有 revision 的更新；不提供无条件覆盖。空白正文拒绝，冲突返回 409。保存失败显示错误并保留输入，取消不提交，保存中禁用重复提交和取消。离开编辑组件时取消在途客户端请求；这不能撤销服务端已经提交的写入。

保存后重新读取源稿，并经 `refreshAfterWrite` 刷新项目。该操作不对全文做创作质量评分或自动修正。允许保存尚未符合机械分镜格式的草稿；后续分镜仍按实际解析与覆盖保护处理。原文视图切换可能卸载剧本编辑器，未保存草稿不跨页面或视图持久化。

旧版路径 `source/short_drama/episode_N.md` 仍可只读兼容；当前集页按标准 episodes 路径识别工厂身份，本次没有改动历史迁移。不得将旧路径的只读兼容宣称为已实现完整编辑迁移。

## 6. 剧本之后的交接

剧本入库和手动保存均不等于机械分镜已更新。显式 AI 分镜入口经 `reimportShortDramaSource` 调用 POST short-drama-source/reimport，携带源稿 revision、媒体确认与可选重切范围；后端 `server/services/short_drama_workflow.py` 基于已保存正文机械切分。保留原文、声明时长、对白动作并行和已有媒体保护。

`generate-script` 属于之后的分镜提示词编写技能，不能等同于原创正文工厂；服务端相关入口为 `server/text_generation.py`、`lib/script/script_generator.py` 与 `lib/prompts/prompt_builders_script.py`。分镜提示词之后才是参考图、视频和剪辑。本文不把这些下游调用列为本集正文生成的必经模型调用，也未触发任何重切、重生成或媒体调用。

## 7. Review 重点与验证边界

1. 手动修改只保存正文是否符合产品预期；修改后分镜、规划、台账不自动同步，这是本次明确保留的边界。
2. 原创与改编两种模式的规则来源、调用次数和入库方式不同，是否需要后续单独统一，须另立范围。
3. 原文改编现有生成后告警与容量门槛应独立 review，不把历史注释当成最新生成政策。
4. 草稿跨页面保护、旧路径迁移与多人协作合并不在此次实现范围；冲突保护只拒绝覆盖，不自动合并。
5. 文档来自代码走读，默认流程描述不保证 Agent 每次实际执行都无偏差；运行证据以工具调用、context_evidence 和入库结果为准。

本次验证仅做静态检查与服务可用性确认，不运行测试，不提交实际剧本或调用收费生成。静态通过和服务启动不能证明生成质量改善。

### 本次检查结果

- Ruff、定向 ESLint、git diff --check 通过。
- tsc --noEmit 未通过：错误均位于现有测试源码，包括 generation/api 参数类型、音色桩缺 voice_mode、PromptAuthoringDialog 桩的 defaultFields；没有执行或修改这些测试。
- 前后端旧服务进程树已结束，后台隐藏启动。后端保持 Windows Proactor 事件循环。
- 后端 `/health` 返回 200、status=ok；OpenAPI 返回 200，已登记新增源稿 PUT 操作。
- 前端 `http://localhost:5173/` 返回 200；经前端代理请求 `/api/v1/projects` 返回 401，说明已到达后端鉴权，尚未验证登录态数据访问和真实保存。
- 后端启动日志显示 profile 物化完成、errors=0，应用 startup complete。本次没有修改 skill，物化成功不代表生成质量变化。
- 未提交实际正文编辑、未运行真实生成、未验证浏览器交互。现有剧本、分镜和媒体均未由本次操作重写。
