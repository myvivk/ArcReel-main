---
name: generate-storyboard
description: 用户点名生成或重做工厂分镜的独立视觉图时使用。参考素材 K 帧需在分镜详情中生成并确认，作为视频请求的参考图输入。
---

# 生成分镜图

先读 `.claude/references/production-quality.md`。确认前用 `inspect_reference_materials` 核对真实图片，检查时代与服装正确性、状态前后关系、空间终点和跨镜接缝；通过后才确认绑定，confirmed 本身不是语义验收。

通过生成队列创建工厂分镜图，画面比例来自项目设置。只接受来源一致的工厂机械分镜结构。
参考素材 K 帧是视频请求的参考图输入：视频固定消费「资产图 + 动态分镜提示词 + 已确认 K 帧」，
K 帧缺失或未确认时视频准入拒绝。视频直接复用动态分镜提示词，不再另写视频提示词。

> 生成模式规格详见 `.claude/references/generation-modes.md`。

> 出图写作规则按项目当前视频模型选择，见 `references/writing-rules.md` 与
> `references/skill-models.json`；服务端每次出图前读取命中的那一份，不拼接。

## 两个入口

| 入口 | 工具 | 范围 | 用途 |
| --- | --- | --- | --- |
| 整集分镜图 | `generate_storyboards` | 整集 / 点名 `scene_id` | 分镜图、联系图 |
| 单镜 K 帧 | `configure_shot_grid` + `generate_shot_grids` | 单镜 `shot_id` | 视频参考素材 |

整集入口见下面的「工具调用」表；单镜入口见「参考素材 K 帧（单镜）」。

## 工具调用

**重要：生成分镜图必须调用下列 MCP 工具入队。此 skill 不提供任何 Python/Shell 脚本，不得用 BASH 调 `python .../scripts/*.py`。**

通过 MCP 工具入队：

| 操作 | 工具 |
|------|------|
| 提交所有缺失分镜图 | `mcp__arcreel__generate_storyboards({"script": "episode_1.json"})` |
| 重新生成指定 ID | `mcp__arcreel__generate_storyboards({"script": "episode_1.json", "segment_ids": ["E1S05"]})` |
| 重新生成多个 ID | `mcp__arcreel__generate_storyboards({"script": "episode_1.json", "segment_ids": ["E1S01", "E1S02"]})` |

> **选择规则**：`segment_ids` 传工厂 scene_id；未传则提交所有缺失项。
>
> **依赖**：generation worker 必须在线（图像/视频两条独立通道），worker 负责实际生成与速率控制。

## 参考素材 K 帧（单镜）

参考素材走单镜入口，不是整集分镜图：

| 操作 | 工具 |
|------|------|
| 只写宫格规格（逐格文本是 legacy 留证） | `mcp__arcreel__configure_shot_grid({"script":"episode_1.json","shot_id":"E1S01","rows":2,"cols":2})` |
| 按当前 `image_prompt.scene` 出图 | `mcp__arcreel__generate_shot_grids({"script":"episode_1.json","shot_ids":["E1S01"]})` |

**参考素材出图只读当前 `image_prompt.scene`（ADR 0100）**；`configure_shot_grid` 的 `prompt` 是
legacy 留证，不参与出图。要改画面，先改 `image_prompt.scene`（`generate_episode_script` 或
`patch_episode_script`），再 `generate_shot_grids`。不要用 `configure_shot_grid` 的逐格文本改画面，
那不会影响生成的 K 帧。

- 已确认的宫格不能由工具重做：先在分镜详情点「取消确认」，再调 `generate_shot_grids`。
  工具不会替你取消确认，也不会静默跳过一个已确认的宫格；用户点不了时如实说明入口在分镜详情的参考素材小节。
- **用户只点名一个分镜时，直接传 `shot_ids` 只处理该分镜**；工具的按目标规划只校验点名分镜
  自己的提示词与资产。
- 如果 `get_workflow_plan` 的 `operations.generate_shot_grids` 因其他分镜缺提示词显示
  `refused`，不要为了解锁一个分镜去写整集提示词；先处理点名分镜自己的 `problem.code`。
- 用户没有点名单镜、要补整集参考素材时，才按计划先补齐提示词再整批提交。

## 工作流程

1. **加载项目和剧本** — 确认所有角色都有 `character_sheet` 图像
2. **生成分镜图** — MCP 工具校验工厂来源和资产引用，按相邻关系串联依赖任务
3. **审核检查点** — 展示每张分镜图，用户可批准、要求重新生成，或要求编辑；连续性判据见
   `review-reference-material/references/continuity-rubric.md`
4. **更新剧本** — 正式生成 / 重新生成后更新 `storyboard_image` 路径和场景状态；
   `edit_images` 的编辑产物走版本历史，不改 `image_prompt`，也不改正式 `storyboard_image`

## 审核检查点：编辑 vs 重新生成

先按 `review-reference-material/references/continuity-rubric.md` 打分：低于 60 的维度如果是局部问题
（手、背景杂物、单格光线）走编辑；如果是构图、身份、接缝或跨格问题走重新生成。

- **只想改局部**（如某个分镜的手部畸形、背景杂物、光线偏差），且构图/角色一致性满意 →
  用 `mcp__arcreel__edit_images({"resource_type": "storyboard", "script_file": "episode_1.json", "edits": [{"id": "E1S05", "instruction": "去掉背景里多余的路人"}]})`
  保底图微调，不影响 `image_prompt`，一次可批量下发多个分镜
- **想推翻构图或角色/参考图关系**，或 `image_prompt` 本身要改 → 用
  `patch_episode_script` 改 `image_prompt` 后，紧接着调 `generate_storyboards` 重新生成
- 编辑不会更新 `image_prompt`——编辑后再触发 `generate_storyboards` 仍按原 `image_prompt`
  重画，编辑效果只能从版本历史找回

## 角色一致性机制

MCP 工具自动处理以下参考图传入，无需手动指定：
- **character_sheet**：场景中出场角色的资产图，保持外貌一致
- **scene_sheet / prop_sheet**：场景中出现的场景 / 道具资产图
- **上一张分镜图**：相邻片段默认引用，排在参考图列表最后，只参考构图与色调
- 当片段标记 `segment_break=true` 时，跳过上一张分镜图参考

参考图对模型是按顺序排列的图数组，prompt 用「图N」指认角色 / 场景 / 道具资产图，
上一张分镜图最后：
- 生成端在 `Style` 与 `Scene` 之间插一行 `Reference_Images` 类型声明，例如
  `图1、图2为角色参考图；图3为场景参考图；图4为上一分镜图，只参考构图与色调。`
- `image_prompt.scene` 里用 `@[登记名]` 指认资产（衍生形态写 `@[角色/衍生]`），生成端按上述编号把它换成对应的「图N」；
  该名字须同时写进条目的引用字段（`characters_in_scene` / `scenes` / `props`），参考图只由引用字段决定，`@[]` 不会额外带图
- 未登记或不在引用字段里的 `@[名称]` 按名字原样发送；`generate_episode_script` / `patch_episode_script` 的回执 `warnings` 会列出这类引用，按提示补登记或补引用字段后重新生成

## Prompt 模板

生成端按项目 style、参考图列表与条目 `image_prompt` 渲染最终 prompt（`get_prompt_preview` 可查看逐字文本）：

```
Style: [项目 style]
Reference_Images: 图1、图2为角色参考图；图3为场景参考图；图4为上一分镜图，只参考构图与色调。
Scene: [image_prompt.scene，其中 @[登记名] 已换成对应的图N]
Composition:
  shot_type: [image_prompt.composition.shot_type]
  lighting: [image_prompt.composition.lighting]
  ambiance: [image_prompt.composition.ambiance]
Avoid: 水印、多余文字、Logo
```

> 画面比例通过 API 参数设置，不写入 prompt。

没有上一分镜图（首镜）或 `segment_break=true` 时，`Reference_Images` 行省略最后一句，只保留角色 /
场景 / 道具参考图。例如：

```
Reference_Images: 图1、图2为角色参考图；图3为场景参考图。
```

## 生成前检查

- [ ] 所有角色都有已批准的 character_sheet 图像
- [ ] 场景视觉描述完整
- [ ] 角色动作已指定
- [ ] `image_prompt.scene` 里的 `@[名称]` 都已登记，且写进了该条目的 `characters_in_scene` / `scenes` / `props`
- [ ] 点名分镜的资产可用；缺资产时先补资产，不要用裸名硬生成

## 错误处理

结果结构与逐 ID 问题码见 `.claude/references/generation-results.md`。

- 单场景失败不影响批次，工具返回 `requested / succeeded / failed / blocked` 的逐 ID 结果
- 按每一项自带的 `problem.code` 与 `problem.action` 决定重试还是先改输入，不要读文本猜
- 不传 `segment_ids` 即只补缺；已失效但可用的旧分镜图会被复用，不自动重生
- 可重试的场景用 `mcp__arcreel__generate_storyboards({"script": "...", "segment_ids": [...]})` 点名重做

**分工**：`problem.code` 管生成失败（资产缺失、来源不一致、准入拒绝）；连续性判据管生成成功但画面质量不达标。
两者不互相替代——生成成功不等于连续性通过，连续性返修也不需要重跑准入。
