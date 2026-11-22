---
name: generate-assets
description: >-
  统一资产生成 skill：接受 `--type=character|scene|prop|product`，或不传自动扫所有 pending（缺 sheet）资源并按类型分发。当用户说“生成角色图”/“生成场景图”/“生成道具图”/“生成商品图”、想为新资产创建参考图、或有资产缺少 *_sheet 时使用。
---

# 生成资产图

先读 `.claude/references/production-quality.md`。生成前核对身份、年龄、时代、服装版型、鞋履和项目画风；生成后查看真实图片，分别检查设定正确和跨视图一致。设定与原文冲突或缺少关键时代边界时先报告缺口，不能用错误资产作为后续一致性锚点。

为项目的角色、场景、道具、商品创建资产图，保证整个视频中视觉元素的一致性。
图像供应商由项目设置选择（不锁定具体 backend）。

> Prompt 编写原则详见 `.claude/references/generation-modes.md` 的"Prompt 语言"章节。

## 共同约定

- 所有资产 `description` 用**具体、完整的叙事式段落**，而不是关键词列表或泛化形容词。必须写出主体轮廓、至少 2-4 个可复现的辨识视觉锚点（形状/位置/颜色/材质/纹理等）及其关系；只写“美丽、神秘、古老、华丽”等评价不合格。优先整合人物圣经、资产标记行和剧情动作/台词中的明确事实；已有描述不得覆盖，禁止为凑细节编造来源没有的关键设定。关键外观资料缺失时列清缺项，请用户补充。
- 类型细则遵循 `lib/prompts/prompt_templates/templates/partials/shared/asset_description_rule.md`；角色写面部、发型、服装和配饰锚点，场景写布局/结构/固定陈设锚点，道具与商品写轮廓、材质、细节和部件位置。
- 用户只需在 project.json 中维护 `description`；最终交给图像 backend 的完整 prompt
  （含布局 / 防崩短语 / 反向提示词）由 `lib/prompts/prompt_builders.py` 在 server 端拼好，
  WebUI 与 Skill 走同一份真相源。
- Pending 判定：Artifact Manifest 中该资产图状态为 `missing`（含登记了文件却读不到）；`stale` 产物复用，不计入待生成。
- 衍生（`本体/衍生`）与本体同批：本体也待生成时，本体图成功后衍生才提交；本体失败则衍生报 `generation_dependency_failed`，不提交。

---

## 角色（character）

### description 编写指南

生成或修改角色 `description` 时，严格遵循共享标准 `lib/prompts/prompt_templates/templates/partials/shared/asset_description_rule.md`。该标准要求依据原始设定写成可直接登记的叙事段落；不把图像布局、白底、灯光或反向提示词混入描述。角色衍生只写相对本体的变化。信息不足时优先依据项目内设定工件补全（短剧项目为 `source/short_drama/character-bible.md` 人物圣经、系列大纲与单集原文标记行）；工件仍缺少关键视觉信息时明确列出缺项，请用户补充，不得按题材编造。

### 输出布局

横版 16:9 三视图，纯白背景：正面 / 正侧（90° 侧视图）/ 背面水平排列。
三个面板中角色面部、发型、服装、配饰需保持完全一致。

> 用户填写 description 时只需关心外貌 / 服装等内容；布局由 builder 注入。

---

## 场景（scene）

### description 编写指南

用连贯段落描述形态、光线、氛围，突出能跨场景识别的独特特征。

**示例**：

> "村口的百年老槐树，树干粗壮需三人合抱，树皮龟裂沧桑。主干上有一道明显的雷击焦痕，从顶部蜿蜒而下。树冠茂密，夏日里洒下斑驳的树影。"

### 输出布局

横版 16:9 单张环境全景建立镜头。

---

## 道具（prop）

### description 编写指南

用连贯段落描述形态、质感、细节，突出能跨场景识别的独特特征。

**示例**：

> "一块翠绿色的祖传玉佩，约拇指大小，玉质温润透亮。表面雕刻着精致的莲花纹样，花瓣层层舒展。玉佩上系着一根红色丝绳，打着传统的中国结。"

### 输出布局

横版 16:9 单张道具资产图，纯净浅灰背景。

---

## 商品（product）

### description 编写指南

用连贯段落描述商品外观、品牌文字、配色、材质、比例与结构。

### 输出布局

横版 16:9 单张商品资产图，纯净浅灰背景、均匀棚拍布光。

---

## 工具调用

入队走 MCP 工具：

| 操作 | 工具 |
|------|------|
| 列出所有/某类 pending | `mcp__arcreel__list_pending_assets({"type": "character"})`（type 可省略） |
| 列出本集引用的 pending | `mcp__arcreel__list_pending_assets({"episode_id": 3})` |
| 生成本集引用的全部 pending（含商品与衍生） | `mcp__arcreel__generate_assets({"episode_id": 3})` |
| 生成所有 pending（四类各一轮） | `mcp__arcreel__generate_assets({})` |
| 生成某类全部 pending | `mcp__arcreel__generate_assets({"type": "character"})` |
| 生成指定多个 | `mcp__arcreel__generate_assets({"type": "prop", "names": ["玉佩", "密信"]})` |
| 生成单个 | `mcp__arcreel__generate_assets({"type": "scene", "names": ["村口老槐树"]})` |
| 生成单个商品 | `mcp__arcreel__generate_assets({"type": "product", "names": ["保温杯"]})` |
| 生成衍生 | `mcp__arcreel__generate_assets({"type": "character", "names": ["张三/战损"]})` |

`episode_id` 不与 `type` / `names` 同用；「本集引用了哪些资产」由服务端计算，与 Web 集层同一份名单。

结果按 `requested / succeeded / failed / blocked / skipped` 逐 ID 返回，ID 形如 `character/张三`（衍生为 `character/张三/战损`）；
已失效但可复用的旧图进入 `skipped`，不会自动重生；
按每一项自带的 `problem.code` 与 `problem.action` 决定下一步，不要解析文本。
结构详见 `.claude/references/generation-results.md`。

## 工作流程

1. **加载项目元数据** — 从 Artifact Manifest 找出资产图状态为 `missing` 的资产，并检查本集资产描述是否过短、泛化或缺少辨识视觉锚点。
2. **完善描述** — 对空描述或质量不足的描述，先读取人物圣经、源稿标记行、相关动作/台词和故事规划；用 `patch_project` 写入完整的叙事式视觉描述。已有描述只有在用户授权资产准备流程优化时才可改写；改写必须保留已确认事实，不得用无依据细节凑长度。
3. **确认暂停** — 汇总将要生成/重生成的资产图 ID、数量、描述优化项及媒体过期影响；使用 `AskUserQuestion` 在当前会话等待用户明确确认。不要仅发一条“请确认”的普通文本后结束回合。
4. **入队生成任务** — 收到确认答案后，在同一会话调用 `mcp__arcreel__generate_assets`；只提交资产名，server 按项目 description 渲染（`lib.prompts.prompt_builders` 注入布局 / 防崩 / 反向）。声明了原图却读不到时生成被拒（`asset_original_missing`），让用户重新上传原图或清掉原图字段。
5. **等待并核对** — 等待批次终态，按 requested / succeeded / failed / blocked / skipped 逐 ID 检查；修复可恢复失败后重试。批次运行中或仍有未处理结果时保持会话，不结束会话。
6. **审核检查点** — 展示每张资产图，用户可批准、要求重新生成，或要求编辑。
7. **更新 project.json** — 更新 `character_sheet` / `scene_sheet` / `prop_sheet` / `product_sheet` 路径

## 审核检查点：编辑 vs 重新生成

用户对资产图提意见时先判断诉求类型，选错路径会推翻已满意的部分或丢掉预期外的改动：

- **只想改局部**（换发色、去掉杂物、调整光线氛围等），且构图和整体设计满意 → 用
  `mcp__arcreel__edit_images({"resource_type": "character", "edits": [{"id": "张三", "instruction": "把头发改成红色"}]})`
  保底图微调，一次可对同类型多个资产批量下发
- **想推翻构图/整体设计重来**，或本来就要改 description（进而改变后续按 description
  重新生成的结果）→ 用 `generate_assets` 按更新后的 description 重新生成整图
- 编辑不会更新 `description` / prompt——编辑后再触发 `generate_assets` 仍按原 description
  重画，编辑效果只能从版本历史找回

## 质量检查

- **角色**：三个面板（正面 / 正侧 / 背面）的面部、发型、服装、配饰完全一致
- **场景**：整体构图和标志性特征突出、光线氛围合适
- **道具**：主体清晰、细节符合描述、特殊纹理清晰可见
- **商品**：参考图中的品牌、文字、配色、材质、比例与结构保持一致，不保留手部、模特及其他出镜人物
