# 分镜视频输入固定为资产图 + 唯一动态分镜提示词

> **已被 [ADR 0105](0105-storyboard-video-reference-materials.md) 取代（2026-11-16）：**
> confirmed K 帧重新成为视频输入；本 ADR 保留为历史决策记录。

> 修订 `方案设计/6. 视频输入组织方案.md` 的请求契约。K 帧/宫格不再是视频输入，视频也不要求
> confirmed 宫格；分镜图与 K 帧保留为可选的人工审阅素材。

## 背景

原契约把 confirmed ShotGrid 的 K0…Kn 与资产图一起塞进 `reference_images`，K 帧优先占用
`max_reference_images`。实际运行中暴露三个问题：

1. K 帧与资产图共享参考图名额。9 张上限下，4 张 K 帧会挤掉后面的角色/场景/道具资产图。
2. `<Picture N>` 关键帧锚点把构图锁死，模型倾向于复现关键帧，而不是按提示词演剧情。
3. 视频准入要求 confirmed 宫格，用户必须先做一遍与成片无关的参考素材确认。
   H3 本地权重还要求正文英文与六段式声景，旧链路的中文 action 与官方口径不一致。

## 决策

视频请求只有一种输入：

```text
prompt = 当前 image_prompt 按目标视频模型规范渲染的文本
reference_images = 角色资产图 → 场景资产图 → 道具资产图
```

- 不下发 `start_image` / `end_image` / K 帧 / 上一镜末帧；`frame_mode` 仍固定为 `reference`，
  表示走 r2v 能力桶，不代表下发关键帧。
- 资产图只按模型 `max_reference_images` 裁剪，超限给 warning；提示词里的 `@登记名` 按实际
  下发顺序替换成模型要求的标签（H3 为 `<Subject N>`）。
- 视频准入不再要求 confirmed 宫格；分镜图/K 帧仍可在分镜详情里手动生成、确认，只作审阅。
- 提示词写作按项目当前视频模型进行：H3 本地权重命中 `minimax-h3-local` 写作规范，正文用项目
  语言（默认中文）、逐段时间、声景单独成行；六段式由确定性组装生成，不由写作模型直接产出。

## 产物依据（Artifact Manifest）

storyboard 视觉依据新增 `kind_version=4`：`frames` 只含 `asset_sheet` 行，不含 `grid_cell` /
`storyboard` / `end_frame_snapshot`；`storyboard_image` 与 `end_frame_image` 必须为空。
K 帧/宫格变化不再使成片 stale；提示词、实际下发的资产图、声音输入与模型配置仍参与时效。

## 影响

- 执行、批量准入、预览共用同一份资产图序列与渲染出口，逐字同构。
- `StoryboardVideoSlots` 仍保留给参考素材生成/旧产物读取，视频路径不再调用它。
- 历史 v1–v3 成片按原依据重算；新请求一律写 v4。

## 验收

1. 视频请求的 `reference_images` 只含资产图，数量不超过模型上限。
2. 提示词里不再出现 `<Picture N>` 关键帧或 `K0…Kn` 引用。
3. 未生成/未确认宫格时，视频准入仍通过。
4. H3 本地权重下，新写的提示词正文为英文，渲染结果为官方 Ref2VA 六段式。
