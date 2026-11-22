---
name: generate-script
description: 为机械分镜产物补齐或重写唯一动态提示词 image_prompt，按当前视频模型选择专用规则并检查时序和交接质量；不生产剧本正文。
---

# 编写视觉提示词

先读 `.claude/references/production-quality.md`，检查叙事功能、事件依赖和口播起止预算。预算或分组错误返回源稿/机械分镜，不在提示词里改台词时间掩盖。

先调用 `mcp__arcreel__get_workflow_plan({"episode_id": N})`，使用目标集当前脚本名和 operation 准入。
工厂源稿未入库或资产未准备时进入 Web 对应工厂步骤；尚无分镜结构时先调用
`mcp__arcreel__plan_short_drama_storyboards({"episode_id": N})`（或 Web「机械分镜」），再回来写提示词。
分镜结构由代码确定性落盘，编写提示词不增删、不重排、不改时长与台词。

## 唯一写作 skill

项目内的 `references/skill-models.json` 决定命中的专用规则；未命中时读取 `references/writing-rules.md`，两份规则不拼接。

服务端每次编写前读取命中的规则文件；记录实际文件，修改项目规则后下一次编写生效。Agent 不自行拼最终视频请求。

## 工具调用

- 动态分镜提示词：`mcp__arcreel__generate_episode_script({"episode_id": N, "fields": ["image_prompt"]})`。
- 指定范围：增加 `entry_ids`；只有用户明确要求重写时再增加 `rewrite: true`。
- 默认按 `entry_ids` 一次只写一条；整批一次写完容易撞上文本模型的输出上限。遇到 `text_output_truncated` 时先缩到单条重试，不要要求用户登记更大的输出上限；单条仍截断才建议换输出能力更高的文本模型。
- 仅查看 prompt：增加 `dry_run: true`，不入队、不收费。

`image_prompt.scene` 是参考素材 K 帧与视频共同消费的唯一动态提示词；不要请求、补写或重写 `video_prompt`。
默认只补缺失提示词，已有提示词和其他视觉字段保持原样。

工具写盘前会逐条校验，不通过就带着原因自动返修一次：标准分镜 lint、动态时间轴/承接/资产校验，
以及八维质量评测中的动作密度、复杂动作、跨段换空间。「已通过」仅指这些检查；另外按制作标准核对语义，不将其表述为成片或精品质量验收通过。

仍不通过时工具返回「⛔ 分镜提示词未写入」并附逐条缺陷，**这不是调用失败，也不会结束会话**：

1. 把缺陷逐条原样报给用户（条目 ID + 具体原因，不要概括成“有些问题”）。
2. 核对当前授权范围与预算；已授权的失败项按 `production-quality.md` 返修，只有超出授权或涉及受保护产物覆盖时才请求确认。
3. 用 `entry_ids` 点名失败项并传 `rewrite: true` 重试；已有提示词遵守覆盖确认流程。同类偏差连续两次停止盲试，报告最早偏离层及后续动作。
4. 用户拒绝就停在这里；本次没有写盘，已有提示词与媒体不受影响。

覆盖已有字段时工具返回 `prompt_overwrite_required` 和影响清单。向用户展示清单，按已有授权取得
同意后，将回执 revision 作为 `overwrite_revision` 重试；输入变化则重新读取，不复用旧令牌。

正文、台词、原稿锚、备注、尾帧和已生成媒体不由此步骤改写。用户要求改剧情时，回到工厂返修并入库，
随后重新机械分镜与提示词。Agent 不自行编写最终 JSON 或直接写正式脚本。

内嵌 Agent 等待工具终态；外部 Agent 使用 `get_generation_batch` 轮询回执句柄。
汇报实际成功、失败与阻断目标，按返回问题码处理，不将入队成功写成编写完成。
