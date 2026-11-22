---
name: rewrite-source-episode
description: 按项目内的「原文改剧本」skill 重写本集剧本。用户说「按原文生成剧本」「重新导入」「原文改了重写」「这段原文怎么改成短剧」时使用。写作规则只有一份：项目内的 references/writing-rules.md，服务端生成时直接读取。
---

# 原文改剧本

原文改剧本只有一个 skill：项目内的
`.claude/skills/rewrite-source-episode/references/writing-rules.md`。

服务端在生成剧本时逐字读取这份文件作为提示词，**修改后下一次生成立即生效**，不需要重启。
不要再在别处维护第二份写作规则，也不要由 Agent 自己改写剧本正文。

## 执行

调用 `mcp__arcreel__rewrite_source_episode({"episode_id": N})`。原文由服务端读取；
本集已有分镜图或视频时，按工具回执确认产物过期后再重试。

## 机检结果

- 回执里只有 WARN（E15/E17/E18 等）时，**直接继续下一步，不重写整集**。
- 只有 FAIL 才返修；同一 FAIL 最多修一次，修完仍 FAIL 就按现有稿落盘并说明，不无限重试。
- E17/E18 不达标时按 `references/writing-rules.md` 的“取舍优先级”第 4 条接受低密度，不新增冲突。

需要修改写法时，只改 `references/writing-rules.md`；改完直接重跑本工具即可。
