# 同类短剧官方源码研究：阶段性结论

2026-11-30。已检查适用 AGENTS.md，目标目录无额外指令。只读官方 GitHub 源码与文档，不运行代码或测试，不修改应用、规则、配置和历史产物。以下 SHA 来自默认分支 commit API，源码可见性由 recursive tree 核对。未完成全仓调用链审计的事项明确保留未知。

## waoowaoo

当前名称为创意画布项目，不能沿用旧 StoryToScript 宣传。固定版本：`dfec20e32298ed675050329e4a41477024148399`。[源码树](https://github.com/waooAI/waoowaoo/tree/dfec20e32298ed675050329e4a41477024148399)。

规划剧本与导演镜头：[官方输出契约](https://github.com/waooAI/waoowaoo/blob/dfec20e32298ed675050329e4a41477024148399/docs/architecture/modules/ai-prompt-output-contract.md)规定唯一 Codex app-server Runtime、领域 Skill registry 和主 Agent 单一 typed 输出。此处核验了官方契约，尚未完整走读剧本和镜头专业正文及执行链，不能声称当前仍是旧版固定剧本流水线。

资产一致性：同一契约 APO-06 要求 ready Resource ID、内容版本及任务输入冻结；这是溯源机制，不能证明生成画面身份一致。

视频音频与剪辑：当前树有语音供应商、voice 操作和 FFmpeg 合并模块。已读[音频处理源码](https://github.com/waooAI/waoowaoo/blob/dfec20e32298ed675050329e4a41477024148399/src/lib/video-compose/video-merge-audio.ts)，含响度测量、主音频/BGM 目标及 ducking 参数。[视频合并文件](https://github.com/waooAI/waoowaoo/blob/dfec20e32298ed675050329e4a41477024148399/src/lib/video-compose/video-merge-ffmpeg.ts)仅确认路径，未完成函数级审计。

优点：单一输出权威、专业契约同源、版本冻结、音频工程值得借鉴。局限：契约不等于所有分支已验证，未证明整集时长预算、无后置质量循环或历史媒体完整保护；不宜据此替换 ArcReel 架构。

License：[Elastic License 2.0](https://github.com/waooAI/waoowaoo/blob/dfec20e32298ed675050329e4a41477024148399/LICENSE)。正文限制提供具有实质功能集合的托管服务及绕过许可证功能，不能按宽松商业 SaaS 许可处理。

## 火宝短剧 huobao-drama

找到官方仓库，当前 TypeScript 后端源码可见。固定版本：`24d4c17612e71cf10c8eeb1a8b6439afa73e2c07`。[源码树](https://github.com/chatfire-AI/huobao-drama/tree/24d4c17612e71cf10c8eeb1a8b6439afa73e2c07)。

规划剧本：树中存在 backend/src/agents/tools/script-tools.ts 和 backend/workspace/prompts/script_rewriter.md，本轮未完整走读，不能宣称已验证跨集规划算法。

导演镜头：已读[分镜提示词](https://github.com/chatfire-AI/huobao-drama/blob/24d4c17612e71cf10c8eeb1a8b6439afa73e2c07/backend/workspace/prompts/storyboard_breaker.md)。一个段落对应一个视频任务，8–15 秒，允许内部子镜头；目标时长按字数÷500 字/分钟估计，台词下限按字数÷4.5 字/秒加 2 秒表演余量；视频提示按连续 3 秒片段组织。台词放在对应子镜头动作内。

资产一致性：同一提示词要求角色、场景、道具来自上下文列表，以 @名称 挂接参考素材。这是引用约束，不是视觉一致性保证。

视频音频：已读[媒体生成服务](https://github.com/chatfire-AI/huobao-drama/blob/24d4c17612e71cf10c8eeb1a8b6439afa73e2c07/backend/src/services/generation.ts)，图片/视频共用任务生命周期：适配器提交、同步完成或轮询、下载、回写业务表。视频参数含首尾帧、参考图/视频/音频、generateAudio 与 duration；字段存在不等于所有供应商都支持。

剪辑：已读[FFmpeg 拼接](https://github.com/chatfire-AI/huobao-drama/blob/24d4c17612e71cf10c8eeb1a8b6439afa73e2c07/backend/src/services/ffmpeg-merge.ts)，按镜号排列，优先 videoUrl、兼容 composedVideoUrl；允许选镜头并跳过未生成项。concat 后编码 H.264/AAC，保存合并记录并更新 episode.videoUrl。不是保证整集完整的剪辑器。

优点：任务段与内部镜头区分、同段动作台词绑定、明确资产引用和统一媒体生命周期。不可照搬：固定 3 秒片段可能诱导碎切；字数粗估不能覆盖源稿整集声明；默认完整保存分镜的提示词不证明历史保护；允许缺镜头合并不等于完整交付。未全链证明一次生成可用或不存在其他质量审查与自动返修。

License：[CC BY-NC-SA 4.0](https://github.com/chatfire-AI/huobao-drama/blob/24d4c17612e71cf10c8eeb1a8b6439afa73e2c07/LICENSE)，非商业、署名和相同方式共享要求不能忽略。

## BigBanana AI Director

固定版本：`0766f7dac43f2de3fe2bee736c36ad0ae6cfbcd5`。[当前完整树](https://github.com/shuyu-labs/BigBanana-AI-Director/tree/0766f7dac43f2de3fe2bee736c36ad0ae6cfbcd5)。当前根目录只有 .gitignore、LICENSE、译本、README、docker-compose、docs、images 等，没有前后端业务源码。规划剧本、导演镜头、资产一致性、视频音频、剪辑五阶段均无法核验实际算法、调用与写入。

产品展示可供交互观察，不能认定工程优势。最大缺点是当前不可审计。不得以历史源码、截图、README 宣传或部署文件补齐当前实现；本轮不把历史实现作为推荐依据。

License：[BigBanana Community License 1.0](https://github.com/shuyu-labs/BigBanana-AI-Director/blob/0766f7dac43f2de3fe2bee736c36ad0ae6cfbcd5/LICENSE)。明确非 OSI 许可，商业活动、商业生产内用及 SaaS 等需另行书面授权。许可证存在不代表业务源码已公开。

## 对照 ArcReel 用户要求

| 要求 | 借鉴与保留边界 |
|---|---|
| 视觉叙事有重点 | 同段动作台词绑定可参考，但模板不能证明实际视觉重点。 |
| 镜头不碎 | 参考任务段和内部镜头区分，不复制固定 3 秒片段。 |
| 对白动作并行 | 同段表达不等于机械配时已并行；保留 ArcReel 共享时间预算。 |
| 一次生成交付 | 单一 typed 输出可参考；同一 Turn 不等于一次模型调用或首次产物可用。 |
| 禁止默认后置审查评分自动返修 | 本轮未全链证明任一同行无此机制；未知不构成新增循环的理由。 |
| 机械分镜整集预算 | 不用字数粗估覆盖源稿声明，不删台词、不加速、不新增剧情凑时长。 |
| 历史产物保护 | 版本冻结值得参考，但不证明完整历史保护；不重算或覆盖已有内容。 |

源码、schema、参考素材字段、轮询成功、FFmpeg 导出和精选成片都不能证明商业质量。本轮没有运行模型、代表性样本观察、重复生成、成本或时延测量，也未验证人物跨镜一致性、表演、口型及整集节奏。静态研究不能宣称效果已验证。

本文件是有界源码研究，不是实施方案。优先吸收输入溯源、资产绑定、任务边界和音频工程原则，不复制不兼容时间常数、覆盖策略或受限代码。完整方案见 [ArcReel 创作全流程调研与优化方案](2026-11-30-creative-pipeline-optimization-plan.md)。
