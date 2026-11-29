# 短剧写作候选有界核对

访问日期：2026-11-28。目标：寻找能交付红果竖屏短剧专业级剧本的候选；本记录核对六个公开仓库及当前工厂相关规则，以仓库 README、LICENSE、写作源码和样例为一手来源。不安装、不执行仓库脚本或测试、不修改应用代码，不修改当前生成方法。

## 候选核对表

| 候选 | 可核实功能与写作源码 | 可读剧本与样例证据 | 质量评估及商业证据 | 许可证 |
|---|---|---|---|---|
| zenstory-ai/drama-skills | README 列出从改编到剪辑的技能；写作源码和 script-craft 参考要求具体诉求、阻拦策略、局势变化、选择代价与可拍动作，单集以 Markdown 交付，审查按需另行发起。[Z1][Z2][Z6] | 已打开《让你管账号》EP001 正文，有场次、动作、对白；这是单集样例，不能据此声称有完整商业长剧。README 展示竖屏样片，但本次未播放逐帧核验。[Z3][Z1] | 有公开评估设计和回归说明；盲评实际作品、收据、报告及可信 seal 放在忽略目录，无法仅凭公开说明独立复核成绩。README 的工作室产线经历属于作者自述；已核对材料未提供红果作品页或商业验收凭证。[Z4][Z1] | LICENSE 正文为 MIT。[Z5] |
| eternityspring/shuohao-skills | novel-script 将梗概写成场次与动作/台词节拍流，输出结构化剧本、台词本与报告；源码明确采用时长、单句长度、钩子位置及资产对账等确定性门槛，并要求失败后修改。[S1][S2] | 已打开《渡口》完整 JSON 文件，包含逐场动作与台词；skill 标明其为全六集样例。可供阅读比较，不等于六集实际演出效果已验证。[S3][S2] | “实战使用”是 README 自述；所谓质量门主要检查格式、数量、时长估算和引用，不能验证人物可信度、戏剧感染力或平台接受度。未在已核对材料中发现可复核专业盲评或红果上线凭证；付费工具介绍也不是剧本商业成功证据。[S1][S2] | LICENSE 正文为 Apache-2.0；根目录另列 NOTICE。[S4][S1] |
| egguy886/write-screenplay-skill | README 声称支持国内/出海、横竖屏；SKILL 源码确有画幅选择、对白与动作合流、空间地图、跨段连戏及长篇资产账本规则。[E1][E2] | 已核对 SKILL 中的输出模板；模板含占位符，不能算完整成品剧本。本次未核实到可读的完整成品剧本样例。[E2] | “专业商业”“零穿帮”“实拍验证”等是作者定位或自述；已核对材料未提供可复核评估报告、明确对应的作品上线页或商业验收记录。README 标 v5.0、SKILL 标 v6.3，存在文档版本口径差异。[E1][E2] | LICENSE 正文为 MIT。[E3] |

## 判断与限制

现有证据不足以把任何一个候选认定为“已验证可交付红果专业级剧本”。drama-skills 与 shuohao-skills 有可直接阅读的剧本材料；write-screenplay-skill 已核实的是规则体系，完整成品证据仍有缺口。这个判断针对证据充分性，不是对三个项目文学质量的评分。

样例存在、规则详细、确定性检查通过、作者产线自述、平台商业验收是不同证据层级。这里未用 star 数推断质量，未把估算时长或钩子标签当成质量证明，也未运行任何评估。没有发现证据只表示本次读取范围内未核实，不等于该证据绝对不存在。

本次读取 main 分支网页，未固定提交，后续内容可能变化；部分 GitHub 目录页/API 读取失败，改用已知路径的 raw 正文。未穷举所有历史提交、分支及站外社交材料。drama-skills 评估说明还特别限定其原著评估输入的收录用途，不能仅凭根 MIT 许可证推断所有原著、样片和第三方素材都可任意商用。[Z4]

## 当前工厂与其他候选

| 候选 | 已核对的一手材料 | 可借鉴的部分 | 接入边界 |
|---|---|---|---|
| wsf73/short-drama-factory | README、SKILL、CHANGELOG 与 craft-quality-layer 原文。[W1][W2][W3] | 因果推进、选择代价、潜台词、场面调度、情绪落差与关系变化；工艺层明确是生成前和写作中的方法，不是写后评分门。[W3] | 仓库整体还含审查、机检、医生修订步骤，不能整套覆盖本项目已确认的一次写作流程；“v4.4”等是作者版本口径，不能证明文学质量。 |
| 0xsline/short-drama | SKILL、对手设计和节奏曲线参考。[X1][X2][X3] | 对手具备实际资源与阻力，情绪起伏与冲突变化，各集的承接和阶段兑现。[X2][X3] | 固定数字、频次、分数与默认题材设定都只能看作作者方法，不能冒称红果标准或未经适配地重新引入当前工厂。 |
| chengbenchao/short-drama-script | 仓库 README 与 SKILL 原文。[C1][C2] | 小说改编中的内容提取、场次组织和交付格式。 | 已核对材料不足以证明作品精彩或通过红果商业验收；格式规则不替代人物与戏剧写作。 |

### 本地已有内容

本地 `.sosoclaw-market.json` 记录同名 short-drama-factory v3.2.0 的安装信息，当前配置源 SKILL 已由项目改为 v4.0.0，不能把安装标签当作实际运行版本，也不能仅凭同名认定确切上游提交。当前 `generation-contract.md` 已覆盖开场、人物、对白、升级、因果、兑现、体量和表演，并有事实层级、条件一致性及示例；ADR 0108 记录到 v17 的输入调整。不能因为新候选有相似标题就声称本项目缺少整套写作规则。

本地参考目录没有上游独立的 craft-quality-layer、conflict-modes、protective-counterexamples 文件；但共同契约已覆盖其中部分概念，缺文件不等于缺方法，更不能直接推出它是现有剧本不精彩的原因。本次未完整评阅当前稿件、未读取本次生成调用的完整装配回执，不能将原因归结为某一模型、参数或规则未加载。

### 建议

优先阅读 drama-skills 的实际写作条目与完整单集示例，结合 short-drama-factory 的工艺层和 0xsline 的对手、情绪节奏参考，筛选当前题材真正需要的方法。保留本项目一次写作、单一规划、完整上下文和历史产物保护；不整包替换、不叠加相互矛盾规则，也不把显式审查工具变为默认写后关卡。

“专业级”应在实际正文中体现：人物有具体诉求与可理解的选择，阻力改变行动，交流有策略和关系变化，前一结果推动下一行动，本集兑现成果，结尾问题来自已发生的后果，动作对白可表演。以上是本项目拟采用的内容判断口径，不是红果官方数值门槛或商业表现保证。

只完成本轮调研，未安装候选、改写 skill 或配置、修改生成代码、重生成或改动已有剧本和媒体。未运行测试、独立模型审查或自动返修。

## 一手来源

以下 URL 均于 2026-11-28 访问；正文中的“未发现”限定于这些材料。

- [Z1] README：https://github.com/zenstory-ai/drama-skills
- [Z2] 写作源码：https://raw.githubusercontent.com/zenstory-ai/drama-skills/main/skills/short-drama-write/SKILL.md
- [Z3] 单集正文：https://github.com/zenstory-ai/drama-skills/blob/main/examples/creator-first/EP001/剧本.md
- [Z4] 评估说明：https://raw.githubusercontent.com/zenstory-ai/drama-skills/main/evaluations/README.md
- [Z5] 许可证：https://github.com/zenstory-ai/drama-skills/blob/main/LICENSE
- [S1] README：https://github.com/eternityspring/shuohao-skills
- [S2] 写作源码：https://raw.githubusercontent.com/eternityspring/shuohao-skills/main/skills/novel-script/SKILL.md
- [S3] 六集样例：https://raw.githubusercontent.com/eternityspring/shuohao-skills/main/skills/novel-script/examples/渡口-script.json
- [S4] 许可证：https://raw.githubusercontent.com/eternityspring/shuohao-skills/main/LICENSE
- [E1] 中文 README：https://raw.githubusercontent.com/egguy886/write-screenplay-skill/main/README.zh-CN.md
- [E2] 写作源码：https://github.com/egguy886/write-screenplay-skill/blob/main/SKILL.md
- [E3] 许可证：https://raw.githubusercontent.com/egguy886/write-screenplay-skill/main/LICENSE

- [W1] 仓库与 README：https://github.com/wsf73/short-drama-factory
- [W2] 编排声明：https://raw.githubusercontent.com/wsf73/short-drama-factory/main/SKILL.md
- [W3] 生成前工艺层：https://raw.githubusercontent.com/wsf73/short-drama-factory/main/references/craft-quality-layer.md
- [X1] 编剧 skill：https://raw.githubusercontent.com/0xsline/short-drama/main/SKILL.md
- [X2] 对手设计：https://raw.githubusercontent.com/0xsline/short-drama/main/references/villain-design.md
- [X3] 节奏曲线：https://raw.githubusercontent.com/0xsline/short-drama/main/references/rhythm-curve.md
- [C1] 仓库：https://github.com/chengbenchao/short-drama-script
- [C2] 写作规则：https://raw.githubusercontent.com/chengbenchao/short-drama-script/main/SKILL.md

- [Z6] 中文短剧剧作方法：https://raw.githubusercontent.com/zenstory-ai/drama-skills/main/skills/short-drama-write/references/script-craft.md
