---
name: generate-assets
description: >-
  资产准备、新建或恢复资产登记、缺图补齐、局部编辑与重新生成均使用本 skill。统一资产生成 skill：接受 `--type=character|scene|prop|product`，或不传自动扫所有 pending（缺 sheet）资源并按类型分发。当用户说“生成角色图”/“生成场景图”/“生成道具图”/“生成商品图”、想为新资产创建参考图、或有资产缺少 *_sheet 时使用。
---

# 资产准备与生图

## 职责

服务端控制资产范围、身份登记、描述准备、图片任务依赖、落盘与状态。描述模型只完成指定资产的视觉描述；图像模型只按服务端装配输入出图。Agent 传递用户范围、收集批次授权并报告结构化结果。

## 本集资产准备

1. 调用 `mcp__arcreel__prepare_episode_assets({"episode_id": N})`。服务端仅登记本集显式清单项、补空描述，保留已有内容；系列设定仅作描述依据。以 ready 判断准备结果。为 false 时报告 conflicts、unregistered 或 description_fill_failed 并结束；不自行 patch_project 补救、重试或扩充资产。
2. ready 为 true 时汇总 pending_ids 与数量，并呈现 description_warnings 中的资料缺口；缺口不代表已完成视觉核验，不自行补造或追加审查。registered 只表示本次新增登记，description_filled 只表示本次补描述，两者都不当作本集资产总数。无待生成项则报告复用结果并结束；有待生成项使用 AskUserQuestion 等待本批付费确认，沿用同一会话。
3. 确认后调用 `mcp__arcreel__generate_assets({"episode_id": N})`。由服务端选择缺图项、处理本体依赖并保存产物。等待批次终态，逐 ID 报告 succeeded / failed / blocked / skipped；失败停止并报告，不自动返修或追加调用。刷新工作流后结束，不接管分镜。

确认是授权边界，等待是执行状态。任务成功只证明技术完成，图片内容质量标为未验证；普通生成不调用审查工具或逐张模型审图。
下一步只报告工作流返回的动作及实际确认要求；本次授权只到资产时结束，不把授权范围解释成下一工具固定要求再次确认。

## 指定资产与已有产物修改

指定类型或名称时，使用 list_pending_assets 查询；按已登记 description 和用户确认范围调用 generate_assets。点名 names 会重生，须明确覆盖与费用影响。缺描述时报告缺口，不临场创建无依据资产或变体。

用户明确要求修改已有描述或图片时，读取 references/art-direction.md，限定获准目标及保留项；局部编辑使用 edit_images，整体重生使用 generate_assets。用户明确要求独立审查时才执行其中的实图验收部分。编辑图片不会自动更新 description。

## 生成输入

资产描述的类型规范为服务端 shared/asset_description_rule；服务端注入人物圣经、源稿、规划与画风，并装配布局、防崩与反向提示词。Agent 不重写这些计算。实际供应商和参数由项目配置选择。
