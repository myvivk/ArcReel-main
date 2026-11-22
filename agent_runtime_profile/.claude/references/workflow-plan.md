# 工作流计划与动作

`get_workflow_plan` 返回 `schema_version: 2`，包含 `status`、`steps`、`blockers`、`problems`、
`next_action` 和 `next_alternatives`。REST 与 MCP 共用同一序列化。
步骤适用性、顺序、进度和操作准入以服务端为准，不由 Agent 重算。

## 回合边界

通常 Agent 每回合只执行一个动作。`prepare_episode_assets` 是复合动作例外：先登记资产、补齐或优化描述，再汇总待生成资产图 ID 与数量，并调用 `AskUserQuestion` 让当前会话暂停等待用户明确确认；不得只发普通文本请用户确认后结束回合，也不得把确认前工作派给子智能体。确认前不入队。确认后必须在同一会话继续调用 `generate_assets`，等待批次终态并逐 ID 核对，修复并重试可恢复失败；本批确认的所有资产图片完成后，才刷新计划并结束会话。等待用户答复、批次运行中、仍有待处理结果或可重试失败时不得结束会话。用户回复确认后必须从同一 session_id 继续。

其他动作完成后刷新计划、汇报并结束本轮，不依据刷新后的 `next_action` 自动开始下一个动作。`next_action` 只是建议，不构成自动继续的授权。Web 步骤只导航，付费生成先报 ID 与数量并等用户确认。

## 四条状态轴

- 步骤：`completed / ready / active / blocked / pending / skipped`。
- 产物：`current / stale / missing / blocked`；stale 仍可预览、剪辑、导出，不自动重生。
- 任务：队列、运行、成功、失败或中断；任务成功不证明 current。
- 供应商提交：`provider_checkpoint.submitted` 独立表示供应商已收单、可能已经计费。

`status.operations` 表示用户点名操作的结构准入：`admitted / refused / not_applicable`，
拒绝时 `reason` 为稳定码。`blockers` 表示项目整体不可用，`issues` 只陈述内容问题。
`status.content` 包含工厂正文、正式视觉状态、待编写条目和资产缺口，不提供旧路线规划门禁。
`status.artifacts` 枚举各类产物状态。`steps[].tasks` 显示在途任务，不把它们计作 current 产物。

## 受控动作表

`next_action.type` 只能取下表值。使用回执里的 `args`、`requested_ids` 和当前目标集，
不要按旧项目模式改选流程。

| 动作 | 执行方式 |
| --- | --- |
| `none` | 无变更；有 blocker 就展示原因。检查 issues 和完成状态。 |
| `collect_project_input` | 使用 short-drama-factory 完成内容质量闭环并入库七类工件，或 Web 工件目录导入。 |
| `create_episode` | Web 分集页新建工厂集账本，再交付工件。 |
| `prepare_episode_assets` | Agent 用 patch_project 按工厂工件登记角色、场景、道具并写出完整、可辨识的描述；先汇总本集资产图 ID 与数量，用户确认后在同一会话调用 generate_assets，等待并处理整批终态，完成全部图片后才结束会话。 |
| `generate_asset_sheets` | generate_assets 按目标集补齐缺图；先报缺失 ID 与数量，用户确认后入队，并等待整批图片完成后再结束本轮。 |
| `plan_short_drama_storyboards` | plan_short_drama_storyboards 从规范工厂源稿机械生成分镜结构（不调用模型）：新分镜默认全量；部分重切传 regenerate_scene_ids；全量重切或已有媒体先确认。落盘后 image_prompt 为空、条目待编写，下一步走 generate_episode_script。集页入口改为「交给 Agent」。 |
| `author_prompts` | generate_episode_script，独立 fields=["image_prompt"]；输入是上一步落盘的分镜结构。 |
| `generate_storyboards` | 用户点名的工厂单图生成，经 generate_storyboards；可选的人工审阅素材，不参与视频。 |
| `generate_shot_grids` | configure_shot_grid 逐镜定规格，再 generate_shot_grids 出图；K 帧确认留给用户在分镜详情完成。K 帧随视频请求下发并优先占用参考图名额，缺失或未确认时视频准入拒绝。 |
| `generate_videos` | generate_videos；整批准入 admitted 后入队。 |
| `create_edit_timeline` | 按 edit-video 新建本集剪辑时间线，按用户要求剪辑、预览和导出。 |
| `patch_episode_script` | 按问题字段修改视觉状态；get_episode_script 取 revision 后一次 patch_episode_script。 |
| `retry_project_migration` | 展示迁移失败细节，修复后 retry_project_migration；迁移失败前不修改产物。 |
| `retry` | 按回执重试失败目标；先排除在途或已提交任务，避免重复付费。 |
| `fix_input` | 修复回执指出的输入，再刷新计划。 |
| `generate_dependency` | 完成缺失依赖，再刷新计划。 |
| `wait_for_task` | 查询已有 batch 和任务，等待终态，不再入队。 |
| `replan_unit` | 在机械分镜步骤重切目标分镜；内容修改回到工厂返修。 |
| `confirm_request_duration` | 展示逐档位时长与费用，确认后把 confirmed_request_durations 带回原批。 |
| `configure_provider` | Web 设置修复模型与供应商配置，重新查询能力与准入。 |
| `repair_artifact_state` | 按回执修复产物登记或选择；不自动重生已付费媒体。 |
| `retry_artifact_download` | 恢复已完成供应商请求的下载，不重新提交生成。 |

## 请求选择与准入

默认补缺省略 ID 或使用工具的 episode scope。明确点名重做时才使用 selected scope 和 force。
计划空 `requested_ids` 不能传成工具显式空数组。

视频 `admission.decision` 为 `admitted / confirmation_required / blocked`。
后两者一个任务也没建；逐 ID 说明缺口，被同批缺口扣下的目标带
`generation_batch_admission_withheld`。修复后原批重试，不拆小批绕过。
`admission.confirmation.tiers` 给出申请时长档位、目标与费用；确认值只作用于本次请求，不写项目。

## 来源与声音

正式生成要求工厂源稿和视觉来源修订一致，源稿变更后先重新机械分镜。
分镜步骤只产出结构（边界、时长、口播、原文锚、出场资产），`image_prompt` 由下一步按当前视频模型规范编写（每段「视觉锚点 + 一个主要攻防拍」，画面与台词平行推进、每段有戏剧增量）；视频输入固定为资产图 + 提示词 + 已确认 K 帧。

角色声音、参考音频和旁白 TTS 保留。项目选 TTS 时按缺失补齐 narrator 单元音频，
已经 stale 的音频仍复用，只有用户要求时重合成。TTS 不阻塞视频生成；后期配音项目无需 TTS。
剪辑声音和字幕时序读取服务端 presentation，Agent 不自行估算。

## 历史与恢复

历史模式数据不清空、不改模式、不自动转换为工厂工件；只读、迁移和已提交任务恢复保留。
外部 Agent 长任务返回持久 batch，按建议轮询间隔调用 get_generation_batch，终态后读取实际结果。
覆盖回执要求的 revision 必须来自当前输入；冲突后重新读取，不复用过期凭据。
