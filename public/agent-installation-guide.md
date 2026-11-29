# ArcReel 外部 Agent 接入任务

你正在帮助用户把当前 Agent 宿主连接到 ArcReel。完成以下步骤后再结束任务；项目创作使用短剧工厂唯一链路，按当前 MCP 工具说明完成工厂生成、七类工件入库、资产、AI 分镜、K 帧确认、独立视频提示词、视频和剪辑导出。

## 1. 安装 ArcReel skills

在当前 Agent 的工作目录运行：

```bash
npx skills add ArcReel/skills
```

确认安装结果同时包含 `setup-arcreel-skills` 与 `video-workflow`。

## 2. 获取接入信息

让用户打开 [ArcReel 设置页的「访问令牌」]({{BASE_URL}}/app/settings?section=access-tokens)，创建一个 `arc-` 前缀的访问令牌（即 API Key）。完整令牌只显示一次；用户可以把它提供给其明确选择的当前 Agent。`setup-arcreel-skills` 会按宿主与工作区的本地配置惯例持久化同一连接，供后续会话与 ArcReel skills 复用。

MCP 端点：

```text
{{BASE_URL}}/mcp
```

## 3. 执行接线

安装完成后立即使用 `setup-arcreel-skills` skill，按其指引配置 MCP 端点、Bearer 访问令牌并验证连通；`video-workflow` 会在后续创作请求中按需触发。

旧版外部 skills 可能引用已移除的普通源文、原生规划、通用草稿或参考单元工具。接线后重新获取 MCP 工具清单，以服务器当前声明为准；内容交稿仅使用 `generate_short_drama_factory` 和 `ingest_short_drama_artifacts`，AI 分镜使用 `plan_short_drama_storyboards`，提示词编写使用 `generate_episode_script`，一次只生成 `image_prompt` 或 `video_prompt`。

生成正文时，同会话新生成的分集规划通过 `generate_short_drama_factory.episode_plan_text` 单独传入，不重复粘贴在 `prompt` 中；省略该字段时使用已入库规划。生成新规划不读取本集旧规划。回执 `context_evidence.plan_selection` 给出本次选用的来源和 hash。

## 4. 完成判据

`list_projects` 调用成功并返回结构化 `projects` 列表，且宿主 MCP 与工作区配置指向同一连接时即完成；空列表也是成功。


## 自动剪辑交付

用户要求提供分镜后自动成片时，可使用 `auto_edit_episode`：指定集 ID、源时间线与必填的 seam_plan，可选传入项目已有配乐。先创建缺少的时间线，用 inspect_timeline_seams 读取全部接缝再形成计划；工具复制时间线，执行接缝决定、本地素材边界分析和成片渲染，保留原版。内嵌 Agent 等待终态并交付下载链接；外部 Agent 使用返回的批次 ID 调用 `get_generation_batch` 跟踪结果。执行进度同步显示在 Web 剪辑视图。

自动剪辑必须先用 `inspect_timeline_seams` 逐接缝读取画面，再把版本绑定的 `seam_plan` 交给 `auto_edit_episode`；更大范围的结构调整仍可使用 `inspect_video_units` 和 `edit_timeline`。`edit_timeline` 的 `set_audio_fades` 操作可设置片段原声淡入淡出；`set_audio_bridge` 可用实际源余量设置 J-cut/L-cut，读取结果的 `source_audio` 给出有效声音区间。自动交付不要求额外全量子智能体审片或成片质量评分，不自动生成收费素材或改写对白。


### 跨分镜自动剪辑

自动剪辑由 Agent 读取脚本与时间线，再用 `inspect_timeline_seams` 分页查看相邻片段的首尾画面，按对白、反应、视线、动作或场景转换形成逐接缝计划。`auto_edit_episode` 的 `seam_plan` 绑定源时间线修订与视频版本；在副本执行切点、声音桥接和转场，随后出片，保留原版。原样导出已有剪法仍用 `render_final_cut`。

接缝查看回执显示已读取数量和下一页；后台任务显示接缝计划执行、素材分析、编码、混音和封装进度。图片不含声音；缺少精确声音依据时保留含对白片段的原声。普通硬切可以自然，不默认添加叠化，也不承诺任意素材都能无痕衔接。


相近机位和景别下的人物或道具位置跳变，不能仅凭对白连贯判定衔接自然。Agent 可以通过 `seam_plan` 的 `left_reframe` / `right_reframe`，或 `edit_timeline` 的 `set_reframe`，在指定源视频区间固定重新取景；参数包括 `source_in`、`source_out`、`zoom`（1–2）、`x` / `y`（0–1）。设置绑定视频版本，保留原声、字幕与总时长，预览、MP4 和剪映草稿均支持；传 null 可清除。应先查看完整作用区间，避免裁掉主体和关键道具，不默认给所有接缝放大。已有媒体不会因代码升级而重算或改写。
