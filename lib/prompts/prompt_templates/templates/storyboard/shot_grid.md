---
id: storyboard/shot_grid
category: storyboard
title: 分镜参考素材宫格
description: 单个分镜的逐镜头关键帧宫格图。布局、风格锚点与纯净性约束由系统拼装，画面直接来自完整分镜提示词，由生图模型选择关键瞬间。
stage: shot_grid
invoked_by:
  kind: generation_task
  name: shot_grid
applies_to: {}
slots:
  reference_images: 参考图类型声明，按随请求发出的参考图序位编号为「图N」；无参考图为空
  asset_descriptions: 按实际参考图图号对应的资产登记描述；缺少描述时省略
  rows: 宫格行数
  cols: 宫格列数
  cell_count: 画格总数
  grid_aspect_ratio: 整张宫格图的比例
  panel_aspect_ratio: 单个画格的比例，由整图比例与行列数算出
  scene_opening: 分镜提示词 scene 的导语段，跨镜头的环境 / 光线 / 氛围基线；无导语为空
  scene: 完整分镜提示词；提供时优先据此直接提取关键瞬间
  reference_skill: 项目内参考素材写作 skill 的出图规则；提供时优先于模板默认取景说明
  anchors: 按时间段解析出的取景锚点（number、shot_size、text）；没有时间段为空
  cells: 逐格内容（number、shot_size、text）
  style: 项目画风
  style_description: 项目风格描述
protected: false
---
{% if reference_images %}
Reference_Images: {{ reference_images }}

{% endif %}
{% if asset_descriptions %}
【参考图对应资产描述】
以下描述补充对应图片的身份与固定外观；外观描述与图片冲突时以对应图片为准。动作、表情、持物、数量及临时状态按本格分镜正文，不因资产描述中的常见动作或持物另加物件、换手或改变站位。
{{ asset_descriptions }}

{% endif %}
你是一位专业的分镜画师。请把下面这一个分镜的关键瞬间画成一张宫格图：每一格是一个关键瞬间，不是一条镜头。

【布局要求】
- 恰好 {{ rows }} 行 {{ cols }} 列，共 {{ cell_count }} 个画格，阅读顺序：从左到右，从上到下
- 整体图片比例：{{ grid_aspect_ratio }}
- 每个画格比例：{{ panel_aspect_ratio }}，所有画格大小完全相同
- 画格之间无边框、无间隙、无留白，紧密排列
- 不得合并画格、不得遗漏画格、不得错位排列

{% if reference_skill %}
【参考素材写作规则】
{{ reference_skill }}
{% else %}
【帧链节奏】
- 第 1 格是这个分镜的**开始画面**，最后一格是**结束画面**
- 中间各格是过程关键帧：前一格的结束 = 后一格的开始
- 相邻格之间必须看得出动作、姿态与视线的延续；断裂处（闪回、时间跳）只在文本明确写出时画成硬切
- 每一格是冻结的单一瞬间：不画镜头运动、先后动作或渐变过程；这些由视频阶段承担
- 格与格之间确实是剪接（换景别、换机位、正反打）时，画成明显的断点，不要把两格硬接成连续运镜

【风格与锚点】
- 所有画格来自同一个分镜；同一时空内保持同一套角色外观、服装、道具、场景、光线方向与时段，跨格一致；明确的剪接点除外
{% if scene_opening %}- 画面基调：{{ scene_opening }}
{% endif %}
{% endif %}
{% if scene %}
【分镜提示词】
{{ scene }}

{% if anchors %}
【逐格取景锚点】
{{ partial("storyboard/shot_grid/lists/anchors") }}
{% endif %}
{% if not reference_skill %}
【关键帧提取规则】
- 从上面的完整分镜提示词直接选取 {{ cell_count }} 个不同的关键瞬间，按时间顺序填满宫格；正文中的镜头数量不等于画格数量
- 有逐格取景锚点时，每一格优先画对应锚点描述的瞬间，不要用别的瞬间替换
- 首格取开始画面，末格取动作完成后的结束画面；中间格优先覆盖标注的关键帧与重要动作转折
- 镜头少于画格时，从已有动作过程中选取不同瞬间，保持原有事件、位置、姿态与视线的承接；不得复制末镜填格，不得新增事件
- 镜头多于画格时，保留首尾与重要转折，不把多个瞬间叠画在一格
- 每格只画一个冻结瞬间；时间、机位与运镜用于理解叙事和取景，声音用于理解情绪，不画时间轴、运动轨迹、声效文字或字幕
- 同一对象的先后状态应选择其中一个明确状态；如分配多格，分别表现不同状态，不在单格中叠加
{% endif %}
{% else %}
【各格内容】
{{ partial("storyboard/shot_grid/lists/cells") }}
{% endif %}

【资产数量与剧情状态】
- 参考图中的同一物件多视图、封面与内页或开合态是外观展示，不等于剧情中有多个实体；按分镜正文规定的实际数量画，不复制额外物件
- 固定外观参考资产图，本格的页面、字迹、读数、开合与握持状态以分镜正文对应时刻为准；空白基础图不要求所有剧情画面保持空白
- 同一物件跨格保持结构、栏目位置与已有内容，不让后出现的文字提前存在或让已写内容无故消失；正文未提供的文字、结构和剧情结果不自行补编
- 只画正文明确的取舍，不将冲突的参考设计各复制成一件，也不在单格叠加前后状态

{{ partial("shared/media_style") }}

{{ partial("storyboard/shot_grid/avoid") }}
