# Factory metric audit

Audit date: 2026-11-26. Current workspace, including uncommitted edits; not a claim about deployed project copies. Only this report is written. No tests or validators executed. Scope includes every short-drama-factory file, rewrite-source-episode references and entry skill, and production-quality.md.

## Authority and method

Read supplied AGENTS instructions, change-control, GLOSSARY, general/agent-runtime/providers standards, reimport guidance and ADR 0106/0107/0108. Compared target git diff/stat with baseline. Relevant standard: docs/standards/general.md, rule ?????????????????????????. This audit changes no behavior. Preserve declared duration, project overrides, accompanying actions in parallel, explicit registered assets and one-pass generation.

The register below includes EVERY nonempty line of textual files, not merely Arabic-number matches. Thus timing, Chinese-number counts, hooks, quality thresholds, rounds, proportions, official claims and surrounding qualifications are inspectable by exact file/line. Version numbers, section numbers, story dialogue amounts, parser indexes, CLI exit codes, fixtures and artwork dimensions are not automatically production requirements. Binary assets are listed by hash. This intentionally includes historical material without treating it as active policy.

## Priority findings

1. **P1: Unsupported official 350-character minimum and competing speech budgets.** rewrite-source-episode/references/writing-rules.md:65?73 asserts a Hongguo initial-review red line of 350 spoken characters, uses max(350, round(seconds?4.0)) through ?4.5, and asks to increase 75s to 90s. No primary source, contract, date or counting definition establishes this claim. lib/speech/speech_rate.py:25?31 defaults Chinese to 5 reading units/s, with project overrides. server/services/short_drama_generation.py:105?115 injects the same rate and parallel action rule. Characters excluding punctuation are not equivalent to reading units including CJK punctuation/fullwidth symbols. At default rate 350 units take 70s before independent time; this does not prove 75s necessarily fails. Preserve requested episode duration; do not silently shorten or lengthen it to satisfy an unverified platform minimum.

2. **P1: Active rewrite instructions retain automatic repair.** rewrite-source-episode/SKILL.md:21?25 and references/writing-rules.md:274?279 require one repair for FAIL, then saving even if still failing, and topping up a shortfall within 10 characters. A one-repair cap still authorizes repair. This conflicts with ADR 0106 and factory SKILL.md:25 / generation-contract.md:3: ordinary generation does not authorize independent postgeneration review, gates or repair. This is an instruction conflict, not proof of a backend extra model call on every request.

3. **P1: Validator constants are partly ACTIVE prompt inputs.** server/services/short_drama_generation.py:21?66 AST-parses PROFILES, SENT_MAX=25, CHARACTER_APPEARANCE_MIN=8, conflict/opening/break word lists, BURST_WINDOW_SECONDS=30 and BURST_MIN_PER_MINUTE=2. It does not execute the validator. Therefore scripts cannot be dismissed wholesale as history. Injected 25-character limit competes with dialogue-doctor-anti-ai.md:37?40, where 25 is a reminder; injected 4/8 dialogue-line minima do not establish adequate volume under generation-contract.md:29,37,40. Injected 2 bursts/min competes with platform-data:33's purported 3?4/min empirical standard. Loader wording labels these structural references, mitigating enforcement. E1 net-character ranges and BEAT_SECONDS are NOT selected by this loader; their executable checks are historical/optional rather than default gates.

4. **P1: Platform-data claims facts without primary evidence.** hongguo-platform-data.md:3?7,15?19,27?36,48?64,85?98,120?128 claims optimal 180s, representative 72 episodes, retention collapse after 30s without a burst, 95% viewer preference, five closeups within three minutes, villain wins every five episodes, slaps every 1?2 and at 8/27/50, January-2026 regulations, budget tiers, 40,000 takedowns and an 800-million-view example. Sources are an attribution list of secondary outlets, without primary documents or a capture month despite promising one. The closing disclaimer says numbers are not official. None establishes an official quantitative standard. The six-month freshness rule cannot be applied without a capture date. Line 87 describes compliance rules as word replacements; current screenplay-compliance-rules.md explicitly rejects mechanical replacements. Default automatic inclusion of platform-data itself was not established by the loader.

5. **P1: Production acceptance language can reintroduce default inspection/repair.** production-quality.md:3,7?16,44?48 applies across production stages and requires real-material inspection and repair of major defects, while :24,42 preserves authorization and nonblocking treatment. Universal handoff language conflicts with factory's direct-save generation baseline if interpreted as default gates. Separate an explicitly requested acceptance audit from ordinary generation. Its :39 two-same-deviations stopping rule limits authorized retries; it does not authorize two automatic paid retries. A completed tool status is not quality evidence.

6. **P2: Proportions and timing skeletons disagree.** hongguo-beat-sheet.md:13?18 labels 80-episode acts 20/35/25/20%, but inclusive ranges 1?15/16?45/46?65/66?80 yield 18.75/37.5/25/18.75%. The 100-episode ranges match; 60 and long 30/50 involve rounding. Long 40 matches. Halving episodes is an editorial convention, not exact duration conservation: nominal 180/105 is about 1.714, not 2. A 165?195s skeleton ending at 195 cannot be copied unchanged for 165s; 90s is 50% only of 180s (46.15?54.55% of the range). These are writing references, not measured schedules. The manju long-format section also retains a 4.5 speech basis despite the shared-rate instruction above it.

7. **P2: Adaptation mode must not override source-preserving rewrite.** webnovel-adaptation.md:21?27 demands moving later conflict earlier, fitting paywalls and inventing missing rounds. Rewrite references:13?20 forbids reordering and new facts. These are different creative authorizations; default loader inclusion of webnovel-adaptation is not established. Do not generalize its invention permissions to source rewrite.

8. **P2: Lines and beat counts are not elapsed seconds.** Rewrite references:65?70,264?269 use ceil(seconds/2), a ?1.35 cap, first three content lines, 6?12-character actions and a 25-character dialogue cap. Factory contract:257?261 and episode-format.md:46 require real continuous beat timing finishing within 3s, respecting speech/event order and permitting static state/dialogue overlap. A 25-unit sentence alone takes 5s at default rate, demonstrating why a first-three-line keyword proxy cannot establish a three-second hook. Hook library H01?H40 times and template B1/B2/B3 are examples, not guaranteed action realizability. Rewrite :288 checks 2?4 major rounds universally despite :89?95 assigning one to short format and 1?2 to standard.

9. **P2: Asset length heuristics do not replace declarations.** Validator appearance minimum eight characters and scene caps 2/3 are internal heuristics. Template and rewrite references:254?261 require asset declarations before beats, one prop per line, exact registered names and appearance. Body mentions or minimum character lengths cannot establish registration, valid references or imageability. Preserve explicit declarations rather than infer assets from example prose.

## Active inputs versus history

server/services/short_drama_generation.py:175?222 loads common generation-contract/compliance rules, episode template/dialogue doctor, planning beat sheet/continuity, outline beat sheet/emotion-flow, character bible or ledger rules as appropriate. Hook library and contract are protected complete inputs for episode/plan. It reads project materialized copies: current template files alone do not prove existing projects use them. Review/revise stages are available only with explicit authorization; their existence does not establish default execution.

Factory contract:40?48 agrees with default 5 units/s and accompanying actions in parallel: 180s minus 20s independent time gives 800 units, an algorithm example, not an official word minimum. Live-action long-format 820?1400 net body characters is only an initial internal reference, not a cap, acceptance threshold or duration proof. Header duration remains an episode budget under ADR 0107. No word/line/beat count proves generated performance quality.

Validator scripts retain executable E1 body ranges (350?500 live standard, 260?400 animation; 650?850 live long, 520?680 animation), E12 two-second beat heuristic, appearance minimum eight, scene and line minima, E17/E18 word-window heuristics, and S1 planned payoff +3 episodes, S3 dead/missing-speaker and S6 paywall checks. These are historical/explicit-review checks, apart from selected declarations injected above. Embedded self-tests, README commands, CHANGELOG descriptions and example scripts are not default generation paths and were not executed.

## Official verification limitation

Official-only web searches were attempted for NRTA microdrama classification, Hongguo's alleged 350-character minimum and CAC generated-content marking effective dates. The web tool returned no usable primary results in this session. Therefore official verification is incomplete: do not infer corrected legal tiers/dates, regulatory completeness, absence of a private contractual requirement, platform approval or commercial outcomes. No secondary claim is promoted to verified fact here. Found local evidence consists of a third-party attribution list and an unsupported minimum assertion, insufficient to establish official authority.

## Exhaustive file and line register

Each textual file below includes all nonempty lines, preserving qualifications and examples as well as substantive metrics. Roles indicate reachability, not endorsement of every sentence. Numeric examples and history must not become runtime gates.


### `agent_runtime_profile/.claude/skills/short-drama-factory/.sosoclaw-market.json`

Role: supporting reference; automatic default inclusion not established. SHA-256: `be5cd5527a72092680100afa5f16f8785541e7895ccd5c479b1682fe51367055`.

````text
agent_runtime_profile/.claude/skills/short-drama-factory/.sosoclaw-market.json:1: {
agent_runtime_profile/.claude/skills/short-drama-factory/.sosoclaw-market.json:2:   "slug": "short-drama-factory",
agent_runtime_profile/.claude/skills/short-drama-factory/.sosoclaw-market.json:3:   "version": "3.2.0",
agent_runtime_profile/.claude/skills/short-drama-factory/.sosoclaw-market.json:4:   "title": "爆款短剧工业化编剧引擎 v3.2 · 情绪契约单元链 + 长档3分钟",
agent_runtime_profile/.claude/skills/short-drama-factory/.sosoclaw-market.json:5:   "summary": "纯剧本引擎：一句创意/一部网文 → 标准 60-100 集或长档 30-50 集（约3分钟/集）带付费墙的爆款短剧剧本，情绪契约单元链 + 跨集台账 + 分档机检",
agent_runtime_profile/.claude/skills/short-drama-factory/.sosoclaw-market.json:6:   "intro": "抖音/红果专精商业编剧超级系统：情绪契约贯穿全剧，矛盾按单元跑、单矛盾≤30 集必闭环（换矛不断气）；篇幅可选标准档 / 长档（约 3 分钟，双回合+中段小钩）/ 漫剧档；配连续性台账、网文改编流水线与分档剧本机检。",
agent_runtime_profile/.claude/skills/short-drama-factory/.sosoclaw-market.json:7:   "description": "面向短剧/漫剧编剧与内容团队：一句创意或一部网文，可稳定产出立项单、全剧大纲、付费墙卡点、分集与单集正文。情绪流/剧情流自动分流；情绪流走“情绪契约单元链”——全剧不变的是那口气，矛盾按单元更换（单矛盾硬帽 20~30 集），靠三缝合一实现换矛不断气，二级付费墙天然挂单元接缝。篇幅三档任选：标准档 90~120 秒、长档约 3 分钟（一集两拍、≈90 秒中段小钩，全剧折算 30/40/50 集）、漫剧档 60~90 秒。多集连写有台账防穿帮，全部硬红线由分档脚本机检兜底。只产剧本层，不含分镜/资产/视频制作衔接。",
agent_runtime_profile/.claude/skills/short-drama-factory/.sosoclaw-market.json:8:   "points": [
agent_runtime_profile/.claude/skills/short-drama-factory/.sosoclaw-market.json:9:     "篇幅三档：标准档 90~120 秒 / 长档约 3 分钟（双回合+中段小钩）/ 漫剧档 60~90 秒",
agent_runtime_profile/.claude/skills/short-drama-factory/.sosoclaw-market.json:10:     "长档全剧折算 30/40/50 集，四幕、单元链、三级付费墙同步换算，内容量守恒不注水",
agent_runtime_profile/.claude/skills/short-drama-factory/.sosoclaw-market.json:11:     "立项先判流派：情绪流走情绪契约单元链+每单元一张往返回合表，剧情流走信息阶梯",
agent_runtime_profile/.claude/skills/short-drama-factory/.sosoclaw-market.json:12:     "情绪契约贯穿、矛盾按单元跑：单矛盾≤30 集必闭环（长档 10~15 集），三缝合一换矛不断气",
agent_runtime_profile/.claude/skills/short-drama-factory/.sosoclaw-market.json:13:     "六档证据×六档反驳阶梯，十分钟拉出全剧骨架；跨集台账四账（伏笔/人物/道具/规则）",
agent_runtime_profile/.claude/skills/short-drama-factory/.sosoclaw-market.json:14:     "分档双机检：体量/场景/中段小钩/断章/复读/死人开口/伏笔超期，均带 self-test"
agent_runtime_profile/.claude/skills/short-drama-factory/.sosoclaw-market.json:15:   ],
agent_runtime_profile/.claude/skills/short-drama-factory/.sosoclaw-market.json:16:   "prompt": "用长档（约3分钟一集）立项一部男频赘婿战神短剧，40 集：先给情绪契约与单元划分，再排付费墙，然后连写第 1-2 集",
agent_runtime_profile/.claude/skills/short-drama-factory/.sosoclaw-market.json:17:   "previewText": "第【1】集：【龙王令·开局羞辱】（长档·约3分钟）\n【本集结构】：双回合（回合A 逼跪喝脏水 ➔ 回合B 扣母断腕立威）\n【本集中段小钩】：陈峰举起手机，屏幕亮起一张病危通知单——“林母，缴费截止今晚”，陈峰当着林辰的面按下挂断键。\n【本集断章卡点】：陈峰颤抖着接通电话，那头传来绝望哭嚎：“逆子，你到底得罪了谁？陈家彻底完了！”（黑屏：下滑立即解锁第2集）",
agent_runtime_profile/.claude/skills/short-drama-factory/.sosoclaw-market.json:18:   "previewLabel": "爆款短剧编剧引擎 v3.2 长档单集输出示例（约3分钟·双回合）",
agent_runtime_profile/.claude/skills/short-drama-factory/.sosoclaw-market.json:19:   "logo": "https://prod-ylzapp-public.oss-cn-zhangjiakou.aliyuncs.com/frontend/cp-claw-client/images/icon_common_skill_logo.png",
agent_runtime_profile/.claude/skills/short-drama-factory/.sosoclaw-market.json:20:   "installedAt": 1789300000000
agent_runtime_profile/.claude/skills/short-drama-factory/.sosoclaw-market.json:21: }
````

### `agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg`

Role: supporting reference; automatic default inclusion not established. SHA-256: `bfd2ed2f40f8357ca1e7bbe887ea1aa54d7c413dc625813fdcf15ddea57700a7`.

````text
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:1: <svg xmlns="http://www.w3.org/2000/svg" width="1280" height="320" viewBox="0 0 1280 320" role="img" aria-label="Short-Drama Factory v3.2">
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:2:   <defs>
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:3:     <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:4:       <stop offset="0" stop-color="#0a0d14"/>
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:5:       <stop offset="0.5" stop-color="#121826"/>
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:6:       <stop offset="1" stop-color="#2a1420"/>
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:7:     </linearGradient>
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:8:     <radialGradient id="glowA" cx="0.78" cy="0.3" r="0.6">
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:9:       <stop offset="0" stop-color="#c8395f" stop-opacity="0.30"/>
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:10:       <stop offset="1" stop-color="#c8395f" stop-opacity="0"/>
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:11:     </radialGradient>
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:12:     <radialGradient id="glowB" cx="0.12" cy="0.85" r="0.55">
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:13:       <stop offset="0" stop-color="#f0a92e" stop-opacity="0.22"/>
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:14:       <stop offset="1" stop-color="#f0a92e" stop-opacity="0"/>
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:15:     </radialGradient>
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:16:     <linearGradient id="gold" x1="0" y1="0" x2="1" y2="0">
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:17:       <stop offset="0" stop-color="#ffe6a0"/>
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:18:       <stop offset="1" stop-color="#f0a92e"/>
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:19:     </linearGradient>
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:20:     <linearGradient id="crimson" x1="0" y1="0" x2="1" y2="0">
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:21:       <stop offset="0" stop-color="#ff8aa6"/>
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:22:       <stop offset="1" stop-color="#d6336c"/>
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:23:     </linearGradient>
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:24:     <linearGradient id="bar" x1="0" y1="0" x2="0" y2="1">
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:25:       <stop offset="0" stop-color="#ffe6a0"/>
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:26:       <stop offset="0.5" stop-color="#f0a92e"/>
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:27:       <stop offset="1" stop-color="#d6336c"/>
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:28:     </linearGradient>
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:29:     <filter id="soft" x="-50%" y="-50%" width="200%" height="200%">
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:30:       <feGaussianBlur stdDeviation="16"/>
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:31:     </filter>
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:32:     <filter id="glow" x="-40%" y="-40%" width="180%" height="180%">
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:33:       <feGaussianBlur stdDeviation="6" result="b"/>
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:34:       <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:35:     </filter>
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:36:   </defs>
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:38:   <rect width="1280" height="320" fill="url(#bg)"/>
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:39:   <rect width="1280" height="320" fill="url(#glowA)"/>
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:40:   <rect width="1280" height="320" fill="url(#glowB)"/>
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:42:   <!-- 左侧竖条 -->
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:43:   <rect x="64" y="74" width="7" height="172" rx="3.5" fill="url(#bar)"/>
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:45:   <!-- 主标题 -->
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:46:   <text x="104" y="126" font-family="Segoe UI, Arial, Helvetica, sans-serif" font-size="60" font-weight="800" fill="#ffffff" letter-spacing="1.5">SHORT-DRAMA FACTORY</text>
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:48:   <!-- 中文副标题（金色） -->
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:49:   <text x="106" y="176" font-family="Microsoft YaHei, PingFang SC, Heiti SC, sans-serif" font-size="30" font-weight="700" fill="url(#gold)">短剧工业化编剧引擎 · <tspan fill="#ff8aa6">v3.2</tspan></text>
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:51:   <!-- 核心卖点 -->
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:52:   <text x="106" y="216" font-family="Microsoft YaHei, PingFang SC, Heiti SC, sans-serif" font-size="19" fill="#aab3c2">一句创意 / 一部网文 / 一个脑洞  →  标准 60–100 集 / 长档 30–50 集剧本</text>
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:54:   <!-- 能力胶囊 -->
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:55:   <g filter="url(#glow)">
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:56:     <rect x="104" y="240" width="586" height="34" rx="17" fill="#141a26" stroke="url(#crimson)" stroke-width="1.4"/>
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:57:     <circle cx="128" cy="257" r="4" fill="url(#gold)"/>
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:58:     <text x="144" y="263" font-family="Microsoft YaHei, PingFang SC, Heiti SC, sans-serif" font-size="16" fill="#ffc4d5">情绪契约单元链 · 长档3分钟双回合 · 跨集台账 · 分档机检</text>
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:59:   </g>
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:61:   <!-- 右侧电影胶片 + 播放键装置 -->
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:62:   <g transform="translate(1004,58)">
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:63:     <rect x="0" y="0" width="212" height="204" rx="14" fill="#0f1420" stroke="#2c3346" stroke-width="1.5"/>
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:64:     <!-- 上下齿孔 -->
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:65:     <g fill="#232a3a">
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:66:       <rect x="16" y="14" width="20" height="12" rx="3"/>
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:67:       <rect x="48" y="14" width="20" height="12" rx="3"/>
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:68:       <rect x="80" y="14" width="20" height="12" rx="3"/>
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:69:       <rect x="112" y="14" width="20" height="12" rx="3"/>
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:70:       <rect x="144" y="14" width="20" height="12" rx="3"/>
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:71:       <rect x="176" y="14" width="20" height="12" rx="3"/>
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:72:       <rect x="16" y="178" width="20" height="12" rx="3"/>
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:73:       <rect x="48" y="178" width="20" height="12" rx="3"/>
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:74:       <rect x="80" y="178" width="20" height="12" rx="3"/>
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:75:       <rect x="112" y="178" width="20" height="12" rx="3"/>
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:76:       <rect x="144" y="178" width="20" height="12" rx="3"/>
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:77:       <rect x="176" y="178" width="20" height="12" rx="3"/>
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:78:     </g>
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:79:     <!-- 画面区 -->
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:80:     <rect x="26" y="38" width="160" height="128" rx="8" fill="#161d2b" stroke="#2c3346" stroke-width="1"/>
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:81:     <!-- 播放三角 -->
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:82:     <g filter="url(#glow)">
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:83:       <path d="M92 84 L134 102 L92 120 Z" fill="url(#crimson)"/>
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:84:     </g>
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:85:     <!-- 情绪曲线（下沿） -->
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:86:     <path d="M30 150 L60 132 L86 144 L112 108 L138 128 L166 100 L182 112" fill="none" stroke="url(#gold)" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round"/>
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:87:   </g>
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:89:   <!-- 右下角署名 -->
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:90:   <text x="1006" y="286" font-family="Microsoft YaHei, PingFang SC, Heiti SC, sans-serif" font-size="13" fill="#9aa6bd">情绪流 · 剧情流自动分流　|　红果付费生态</text>
agent_runtime_profile/.claude/skills/short-drama-factory/assets/banner.svg:91: </svg>
````

### `agent_runtime_profile/.claude/skills/short-drama-factory/CHANGELOG.md`

Role: package documentation/history/license, not default generation policy. SHA-256: `500d85a9e0bdb1ff1eceebda3b37453fb9408667c2fece9f105d35490596eb6c`.

````text
agent_runtime_profile/.claude/skills/short-drama-factory/CHANGELOG.md:1: # CHANGELOG
agent_runtime_profile/.claude/skills/short-drama-factory/CHANGELOG.md:3: ## v3.2.0 （2026-09-17）新增长档（约 3 分钟）篇幅制式
agent_runtime_profile/.claude/skills/short-drama-factory/CHANGELOG.md:5: 在 v3.1.2 基线上新增第三档篇幅：标准档（90～120 秒）、**长档（165～195 秒，约 3 分钟）**、漫剧档（60～90 秒）；集数档、单元链、付费墙、机检全部按档折算。**无既有行为破坏**：未标"长档"的剧本仍按原档判定。
agent_runtime_profile/.claude/skills/short-drama-factory/CHANGELOG.md:7: | # | 变更 | 说明 |
agent_runtime_profile/.claude/skills/short-drama-factory/CHANGELOG.md:8: |---|---|---|
agent_runtime_profile/.claude/skills/short-drama-factory/CHANGELOG.md:9: | 1 | **长档单集规格** | 165～195 秒 / 正文体量 实拍 650～850（漫剧 520～680）/ 场景 ≤3 / 对白行 ≥8 / 一集两拍（回合A+回合B）+ ≈90 秒中段小钩 |
agent_runtime_profile/.claude/skills/short-drama-factory/CHANGELOG.md:10: | 2 | **双回合写法** | 回合B 施压与反驳各升一档；每 30 秒一个新增量；中段小钩只抬价不爆点；场景第 2/3 场必须是升级场；配长档特有 6 条崩坏点自检表（中段泄气/假高潮/注水/场景超载/断章疲软/回合打飘） |
agent_runtime_profile/.claude/skills/short-drama-factory/CHANGELOG.md:11: | 3 | **全剧折算** | 内容量守恒 1 长档集 ≈ 2 标准集 → 30/40/50 集三档；四幕占比不变（20/35/25/20）；单元硬帽折半为 10～15 长档集（40 集=3 单元：A 1～13 / B 14～27 / C 28～40） |
agent_runtime_profile/.claude/skills/short-drama-factory/CHANGELOG.md:12: | 4 | **付费墙换算** | 一级 5～8 / 4～6 / 7～10；二级 14～16 / 10～12 / 17～20；三级 27～29 / 20～22 / 34～37（分别对应长档 40/30/50 集） |
agent_runtime_profile/.claude/skills/short-drama-factory/CHANGELOG.md:13: | 5 | **单集机检分档** | `validate_episode.py` 新增 `--format auto\|standard\|long\|manju`（默认 auto：正文含"长档"→long、含"漫剧"→manju）；E1/E3/E9 阈值按档；**新增 E11：长档缺【本集中段小钩】直接 FAIL** |
agent_runtime_profile/.claude/skills/short-drama-factory/CHANGELOG.md:14: | 6 | **全剧机检** | `validate_series.py` 新增长档付费墙区间（30/40/50 集）；`--episodes` 传错档位会报 S6 |
agent_runtime_profile/.claude/skills/short-drama-factory/CHANGELOG.md:15: | 7 | **模板与口径同步** | `templates/episode-format.md` 增"档位表 + 长档模板与时间骨架"；`templates/ledger.md` 增"档位"行；beat-sheet / 往返法 / 改编流水线 / 台账 / SKILL / README 全部同步长档口径 |
agent_runtime_profile/.claude/skills/short-drama-factory/CHANGELOG.md:16: | 8 | **示例** | 新增 `examples/long-format-3min-demo.md`（约 3 分钟双回合单集，正文体量 711 字，机检 PASSED） |
agent_runtime_profile/.claude/skills/short-drama-factory/CHANGELOG.md:18: ### 验证
agent_runtime_profile/.claude/skills/short-drama-factory/CHANGELOG.md:20: - `validate_episode.py --self-test` PASSED（新增 5 条长档回归：长档体量区间、缺中段小钩报 E11、标准档样本按 long 显式机检报 E1/E11、长档 4 场景报 E3）
agent_runtime_profile/.claude/skills/short-drama-factory/CHANGELOG.md:21: - `validate_series.py --self-test` PASSED（新增 2 条长档回归：40 集长档墙落位不报 S6、标准档墙集数按长档核对应报 S6）
agent_runtime_profile/.claude/skills/short-drama-factory/CHANGELOG.md:22: - `examples/long-format-3min-demo.md --format long` PASSED（正文体量 711 字）；`examples/ep01-longwang-demo.md` PASSED（364 字，回归无破坏）
agent_runtime_profile/.claude/skills/short-drama-factory/CHANGELOG.md:24: ## v3.1.2 （2026-09-15）机检漏洞修复
agent_runtime_profile/.claude/skills/short-drama-factory/CHANGELOG.md:26: 全库体检后按用户裁决修复机检/规则缺陷（无方法论变更，均为口径与脚本修正）。
agent_runtime_profile/.claude/skills/short-drama-factory/CHANGELOG.md:28: | # | 问题 | 修复 |
agent_runtime_profile/.claude/skills/short-drama-factory/CHANGELOG.md:29: |---|---|---|
agent_runtime_profile/.claude/skills/short-drama-factory/CHANGELOG.md:30: | 1 | **E4「前3秒冲突」形同虚设**：`CONFLICT_SIGNALS` 含 `△`，任何以动作行开场的剧本恒过 | 移除 `△`，补入 `断裂/炸/烧/血` 等真实冲突词；新增回归用例（△ 开场废镜头必须被拦） |
agent_runtime_profile/.claude/skills/short-drama-factory/CHANGELOG.md:31: | 2 | **E1 体量把字段行算进去**：`【所属阶段】【黄金前3秒钩子】【情绪流变】【本集时长】[场景][人物]` 全计入 | `net_chars()` 改为**只计正文**：对白行 + `△` 动作行 + `【本集断章卡点】`画面；字段行/标记行一律不计 |
agent_runtime_profile/.claude/skills/short-drama-factory/CHANGELOG.md:32: | 3 | **E1 与漫剧体量冲突**：beat-sheet 定漫剧 260～400，E1 死锁 350～500 | E1 **按档**：实拍 350～500 / 漫剧（文本含"漫剧"）260～400 |
agent_runtime_profile/.claude/skills/short-drama-factory/CHANGELOG.md:33: | 4 | **单句字数三处打架**：`≤15` / `12～18` / `≤25` | 统一：**常规 12～18、爆发金句 8～12、硬上限 ≤25**（SKILL/dialogue-doctor/模板/README 对齐） |
agent_runtime_profile/.claude/skills/short-drama-factory/CHANGELOG.md:34: | 5 | **SKILL 模式1 产出仍旧口径**："核心矛盾往返回合表" | 改为"情绪契约单元链 + 每单元一张往返回合表" |
agent_runtime_profile/.claude/skills/short-drama-factory/CHANGELOG.md:35: | 6 | **台账模板写入破损**：`...C(__-__)"一个矛盾≤30集` 引号错位 | 修为 `...C(__-__)  # 一个矛盾≤30集` |
agent_runtime_profile/.claude/skills/short-drama-factory/CHANGELOG.md:36: | 7 | SKILL/README 标题"七交互模式"实际 8 个 | 改为"交互模式（8 个）" |
agent_runtime_profile/.claude/skills/short-drama-factory/CHANGELOG.md:37: | 8 | 钩子库标题"20 大"实际 17 条变体 | 改为"五母型 · 17 变体" |
agent_runtime_profile/.claude/skills/short-drama-factory/CHANGELOG.md:38: | 9 | E9 名不副实（"对白回合"实为"对白行数"） | 文案改为"对白行数 ≥4（攻防结构近似）" |
agent_runtime_profile/.claude/skills/short-drama-factory/CHANGELOG.md:39: | 10 | S4 把 `声音:`/`旁白:` 当人名报噪音告警 | 白名单前缀过滤（声音/旁白/画外音/内心独白/镜头/字幕/提示/音效） |
agent_runtime_profile/.claude/skills/short-drama-factory/CHANGELOG.md:40: | 11 | S1 只认状态精确"埋/养"，写"已埋/未收"漏判 | 宽松匹配：含 埋/养/未收 且非"收"开头即视为待收 |
agent_runtime_profile/.claude/skills/short-drama-factory/CHANGELOG.md:41: | 12 | **S4 同一角色同集多行台词重复告警** | 每集内对已报角色去重（`seen` 集合），一个角色只报一次 |
agent_runtime_profile/.claude/skills/short-drama-factory/CHANGELOG.md:42: | 13 | **CLI 健壮性**：文件不存在时抛裸 traceback；`--episodes` 非整数/`--script-dir` 缺失无提示 | 统一友好错误提示 + 退出码 2（找不到文件/参数错误）；跳过非 UTF-8 剧本 |
agent_runtime_profile/.claude/skills/short-drama-factory/CHANGELOG.md:44: ### 验证
agent_runtime_profile/.claude/skills/short-drama-factory/CHANGELOG.md:46: - `validate_episode.py --self-test` PASSED（新增 4 条回归：字段行零计、△ 开场拦截、漫剧档、>25 字台词）
agent_runtime_profile/.claude/skills/short-drama-factory/CHANGELOG.md:47: - `validate_series.py --self-test` PASSED（新增 3 条回归：S1 宽松状态、S4 噪音名过滤、S4 同名去重）
agent_runtime_profile/.claude/skills/short-drama-factory/CHANGELOG.md:48: - `examples/ep01-longwang-demo.md` 正文体量 364 字（阈值内）PASSED
agent_runtime_profile/.claude/skills/short-drama-factory/CHANGELOG.md:49: - 集成测试：3 集连写 + 台账 `--script-dir` 全链路通过；S1/S3/S5 叙事一致性检查均正确触发
````

### `agent_runtime_profile/.claude/skills/short-drama-factory/examples/ep01-longwang-demo.md`

Role: illustrative example, not an acceptance standard. SHA-256: `d44cc0eb1574b6fb1f942db6de3dc9a0ff445277a90d549e3dda5bfb6d7cf1ec`.

````text
agent_runtime_profile/.claude/skills/short-drama-factory/examples/ep01-longwang-demo.md:1: 第【1】集：【龙王令·开局羞辱】
agent_runtime_profile/.claude/skills/short-drama-factory/examples/ep01-longwang-demo.md:2: 【所属阶段】：第一幕・入局压迫期（第 1/80 集 ｜ 往返第 1 回合・证据档1/反驳档1）
agent_runtime_profile/.claude/skills/short-drama-factory/examples/ep01-longwang-demo.md:3: 【黄金前3秒钩子】：极端羞辱
agent_runtime_profile/.claude/skills/short-drama-factory/examples/ep01-longwang-demo.md:4: 【情绪流变】：当众受辱 ➔ 隐忍握拳 ➔ 亮令反杀 ➔ 绝命断章
agent_runtime_profile/.claude/skills/short-drama-factory/examples/ep01-longwang-demo.md:5: 【本集时长】：105 秒
agent_runtime_profile/.claude/skills/short-drama-factory/examples/ep01-longwang-demo.md:7: [场景]：内景·顶级私人会所·夜｜大理石地面，单侧顶光，酒柜到顶
agent_runtime_profile/.claude/skills/short-drama-factory/examples/ep01-longwang-demo.md:8: [人物]：林辰（隐忍龙王｜三十岁上下，寸头，旧夹克磨白）、陈峰（嚣张富二代｜宽脸浓眉，金表晃眼，定制西装笔挺）、苏清雪（未婚妻｜长发披肩，杏眼含霜，浅色礼裙贴身）
agent_runtime_profile/.claude/skills/short-drama-factory/examples/ep01-longwang-demo.md:9: [道具]：九龙玄铁令｜巴掌大，玄铁冷光，正面铸九条盘龙
agent_runtime_profile/.claude/skills/short-drama-factory/examples/ep01-longwang-demo.md:10: [道具]：酒柜｜整面到顶，玻璃门，摆满洋酒
agent_runtime_profile/.claude/skills/short-drama-factory/examples/ep01-longwang-demo.md:12: △ 巴掌扇来，被反手攥住。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/ep01-longwang-demo.md:13: △ 骨节咯吱作响。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/ep01-longwang-demo.md:14: △ 陈峰搂着苏清雪吐烟。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/ep01-longwang-demo.md:15: △ 保镖环立，铁棍点地。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/ep01-longwang-demo.md:16: 陈峰（吐烟）：跪下，喝了这杯脏水。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/ep01-longwang-demo.md:17: △ 玻璃杯砸在脚边。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/ep01-longwang-demo.md:18: △ 水花溅上裙摆。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/ep01-longwang-demo.md:19: 苏清雪（冷漠）：别不知好歹。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/ep01-longwang-demo.md:20: △ 林辰垂眸不语。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/ep01-longwang-demo.md:21: △ 右拳在身侧收紧。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/ep01-longwang-demo.md:22: △ 指节泛白。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/ep01-longwang-demo.md:23: △ 衣袖绷出褶皱。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/ep01-longwang-demo.md:24: 林辰（极低）：三年前你陈家跪着求我。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/ep01-longwang-demo.md:25: △ 陈峰脸色骤变。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/ep01-longwang-demo.md:26: △ 烟灰抖落手背。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/ep01-longwang-demo.md:27: 陈峰（恼羞）：你找死！废了他双手！
agent_runtime_profile/.claude/skills/short-drama-factory/examples/ep01-longwang-demo.md:28: △ 四名保镖同时暴起。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/ep01-longwang-demo.md:29: △ 铁棍扫向后颈。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/ep01-longwang-demo.md:30: △ 林辰侧身。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/ep01-longwang-demo.md:31: △ 棍风擦过耳廓。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/ep01-longwang-demo.md:32: △ 反手扣住手腕。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/ep01-longwang-demo.md:33: △ 顺势一拧。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/ep01-longwang-demo.md:34: △ 骨裂声脆响。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/ep01-longwang-demo.md:35: △ 铁棍脱手落地。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/ep01-longwang-demo.md:36: △ 保镖倒飞。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/ep01-longwang-demo.md:37: △ 砸碎整面酒柜。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/ep01-longwang-demo.md:38: △ 玻璃碎片迸溅。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/ep01-longwang-demo.md:39: △ 酒水漫过地砖。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/ep01-longwang-demo.md:40: △ 全场死寂。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/ep01-longwang-demo.md:41: △ 陈峰踉跄后退。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/ep01-longwang-demo.md:42: △ 撞翻茶几。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/ep01-longwang-demo.md:43: △ 他抬手指着林辰。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/ep01-longwang-demo.md:44: △ 指尖发抖。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/ep01-longwang-demo.md:45: 陈峰（色厉）：你敢动手？知道我爸是谁？
agent_runtime_profile/.claude/skills/short-drama-factory/examples/ep01-longwang-demo.md:46: △ 林辰抬眼。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/ep01-longwang-demo.md:47: △ 目光钉在他脸上。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/ep01-longwang-demo.md:48: △ 他探手入怀。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/ep01-longwang-demo.md:49: △ 摸出九龙玄铁令。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/ep01-longwang-demo.md:50: △ 令牌拍在桌上。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/ep01-longwang-demo.md:51: △ 酒杯齐齐炸裂。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/ep01-longwang-demo.md:52: △ 九龙图腾泛出冷光。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/ep01-longwang-demo.md:53: △ 陈峰死盯令牌。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/ep01-longwang-demo.md:54: △ 双腿剧烈发抖。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/ep01-longwang-demo.md:55: △ 手机疯狂震动。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/ep01-longwang-demo.md:56: △ 屏幕亮起来电。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/ep01-longwang-demo.md:57: △ 显示父亲二字。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/ep01-longwang-demo.md:58: △ 他颤抖着接通。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/ep01-longwang-demo.md:59: △ 听筒传出哭嚎。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/ep01-longwang-demo.md:60: △ 手机滑落。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/ep01-longwang-demo.md:61: △ 摔在地砖上。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/ep01-longwang-demo.md:62: 林辰（如刀）：传我龙王令，陈氏破产。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/ep01-longwang-demo.md:63: △ 林辰一步踏出。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/ep01-longwang-demo.md:64: △ 皮鞋碾过玻璃。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/ep01-longwang-demo.md:65: △ 他居高临下逼近。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/ep01-longwang-demo.md:66: △ 阴影罩住陈峰。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/ep01-longwang-demo.md:67: △ 画面骤黑。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/ep01-longwang-demo.md:68: △ 只余一声闷响。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/ep01-longwang-demo.md:70: 【本集断章卡点】：陈峰手机落地，屏幕碎裂，来电仍在响。（黑屏：下滑解锁第2集）
````

### `agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md`

Role: illustrative example, not an acceptance standard. SHA-256: `948637f01a6d75b9b6e3f553023953b714f4f614749cf0865c982e71fc3b8272`.

````text
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:1: 第【1】集：【龙王令·开局羞辱】（长档·约3分钟）
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:2: 【所属阶段】：第一幕・入局压迫期（第 1/40 集 ｜ 单元A ｜ 往返第 1 回合・证据档1/反驳档1）
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:3: 【黄金前3秒钩子】：极端羞辱
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:4: 【情绪流变】：当众受辱 ➔ 隐忍握拳 ➔ 反手断腕 ➔ 亮令屠城 ➔ 绝命断章
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:5: 【本集时长】：180 秒（约 720 字）
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:6: 【本集结构】：双回合（回合A 逼跪喝脏水 ➔ 回合B 扣母断腕立威）
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:8: [场景]：内景·顶级私人会所包厢·夜｜大理石地面，单侧顶光，酒柜到顶
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:9: [场景]：内景·会所走廊·夜｜红毯压边，壁灯昏黄，尽头一扇铜门
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:10: [人物]：林辰（隐忍龙王｜三十岁上下，寸头，旧夹克磨白）、陈峰（嚣张富二代｜宽脸浓眉，金表晃眼，定制西装笔挺）、苏清雪（未婚妻｜长发披肩，杏眼含霜，浅色礼裙贴身）、刀疤（陈峰打手｜方脸横肉，左颊刀疤，黑色背心）
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:11: [道具]：九龙玄铁令｜巴掌大，玄铁冷光，正面铸九条盘龙
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:12: [道具]：退婚书｜对折两次，纸角卷起，签名栏空白
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:13: [道具]：铁棍｜小臂长，缠黑色胶带，尾端磨亮
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:15: △ 巴掌扇来，被反手攥住。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:16: △ 骨节咯吱作响。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:17: △ 两名保镖按住双肩。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:18: △ 脸被压上沙发扶手。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:19: △ 陈峰搂着苏清雪吐烟。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:20: △ 四名保镖环立如墙。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:21: 陈峰（吐烟）：跪下，喝了这杯脏水。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:22: △ 玻璃杯砸在脚边。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:23: △ 水花溅上裤脚。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:24: 陈峰：十万救命钱，当场转你。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:25: △ 苏清雪把退婚书推来。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:26: △ 笔尖抵住他指尖。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:27: 苏清雪（别过脸）：签了，钱我替你要。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:28: △ 林辰垂眸不语。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:29: △ 指节一节节发白。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:30: 林辰（极低）：三年前我救过你父亲。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:31: △ 陈峰仰头大笑。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:32: 陈峰（大笑）：救命？你配吗？
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:33: △ 他抄起酒瓶。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:34: △ 瓶身砸碎在茶几边。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:35: △ 玻璃碴溅了一地。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:36: 陈峰（恼羞）：你找死，废了他！
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:37: △ 巴掌擦过脸颊。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:38: △ 血珠从唇角渗出。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:39: △ 血滴落袖口暗纹。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:40: △ 苏清雪手指一抖。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:41: △ 退婚书滑落半张。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:42: 陈峰：签完，再磕三个头。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:43: △ 林辰缓缓抬头。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:45: 【本集中段小钩】：陈峰举起手机，屏幕亮起一张病危通知单——"林母，缴费截止今晚"，陈峰当着林辰的面按下挂断键。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:47: 陈峰（咬牙笑）：你妈的氧气管，我一句话就停。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:48: 苏清雪（起身）：陈峰！那是人命！
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:49: △ 陈峰把手机怼到他眼前。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:50: △ 屏幕熄灭。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:51: 陈峰：让他跪下来叫我爷。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:52: △ 林辰眼神冷得像淬铁。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:53: 林辰（一顿）：你再说一遍。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:54: 刀疤（狞笑）：小子，别逼爷动手。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:55: △ 他抡起铁棍。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:56: △ 棍风砸向后颈。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:57: △ 林辰侧身半步。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:58: △ 反手扣住棍身。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:59: △ 顺势一拧。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:60: △ 棍身贴着腕骨转向。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:61: △ 骨裂声起。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:62: △ 刀疤惨叫跪倒。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:63: △ 铁棍滚到陈峰脚边。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:64: △ 陈峰撞翻茶几。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:65: 陈峰（后退）：你敢动手？
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:66: △ 他抬手指着林辰。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:67: △ 指尖抖得不成样子。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:68: 陈峰：你知道我爸是谁吗！
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:69: △ 林辰一步踏出。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:70: △ 皮鞋碾过玻璃碴。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:71: △ 他探手入怀。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:72: △ 摸出九龙玄铁令。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:73: △ 令牌拍在桌上。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:74: △ 酒杯齐齐炸裂。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:75: △ 酒水漫过桌沿。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:76: △ 九龙图腾泛出冷光。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:77: △ 全场死寂。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:78: 林辰（如刀）：传我龙王令。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:79: △ 走廊尽头亮起壁灯。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:80: △ 四名黑衣卫单膝跪地。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:81: △ 铜门被人推开一条缝。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:82: 林辰：十分钟，陈氏破产。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:83: △ 陈峰死盯令牌。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:84: △ 双腿剧烈发抖。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:85: △ 手机在掌心震动。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:86: △ 屏幕亮起来电。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:87: △ 显示父亲二字。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:88: △ 铃声在死寂里刺耳。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:89: △ 他颤抖着接通。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:90: △ 听筒传出哭嚎。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:91: △ 手机滑落。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:92: △ 摔在大理石上。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:93: △ 屏幕碎成蛛网。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:94: △ 苏清雪后退半步。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:95: △ 她攥紧手包带子。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:96: △ 林辰抖了抖袖口。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:97: △ 血珠甩在地砖上。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:98: △ 陈峰扯松领带。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:99: △ 喉结滚了两下。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:100: △ 刀疤蜷着身子。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:101: △ 单手撑地不起。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:102: △ 墙上挂钟走针。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:103: △ 滴答声格外清楚。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:104: △ 走廊传来脚步。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:105: △ 门缝里的光晃了晃。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:106: △ 林辰居高临下逼近。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:107: △ 阴影罩住陈峰整张脸。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:108: △ 陈峰瘫坐在地。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:109: △ 画面骤黑。
agent_runtime_profile/.claude/skills/short-drama-factory/examples/long-format-3min-demo.md:111: 【本集断章卡点】：陈峰颤抖着接通电话，那头传来绝望哭嚎："逆子，你到底得罪了谁？陈家彻底完了！"林辰一步踏出，居高临下逼近。（黑屏：下滑立即解锁第2集）
````

### `agent_runtime_profile/.claude/skills/short-drama-factory/LICENSE`

Role: package documentation/history/license, not default generation policy. SHA-256: `d7d8a34a23e119bc5ccf6eab451ade58a379a8a217a8b25525ad11599e84c938`.

````text
agent_runtime_profile/.claude/skills/short-drama-factory/LICENSE:1: MIT License
agent_runtime_profile/.claude/skills/short-drama-factory/LICENSE:3: Copyright (c) 2026 lixiaoxiao9888-create (老李)
agent_runtime_profile/.claude/skills/short-drama-factory/LICENSE:5: Permission is hereby granted, free of charge, to any person obtaining a copy
agent_runtime_profile/.claude/skills/short-drama-factory/LICENSE:6: of this software and associated documentation files (the "Software"), to deal
agent_runtime_profile/.claude/skills/short-drama-factory/LICENSE:7: in the Software without restriction, including without limitation the rights
agent_runtime_profile/.claude/skills/short-drama-factory/LICENSE:8: to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
agent_runtime_profile/.claude/skills/short-drama-factory/LICENSE:9: copies of the Software, and to permit persons to whom the Software is
agent_runtime_profile/.claude/skills/short-drama-factory/LICENSE:10: furnished to do so, subject to the following conditions:
agent_runtime_profile/.claude/skills/short-drama-factory/LICENSE:12: The above copyright notice and this permission notice shall be included in all
agent_runtime_profile/.claude/skills/short-drama-factory/LICENSE:13: copies or substantial portions of the Software.
agent_runtime_profile/.claude/skills/short-drama-factory/LICENSE:15: THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
agent_runtime_profile/.claude/skills/short-drama-factory/LICENSE:16: IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
agent_runtime_profile/.claude/skills/short-drama-factory/LICENSE:17: FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
agent_runtime_profile/.claude/skills/short-drama-factory/LICENSE:18: AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
agent_runtime_profile/.claude/skills/short-drama-factory/LICENSE:19: LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
agent_runtime_profile/.claude/skills/short-drama-factory/LICENSE:20: OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
agent_runtime_profile/.claude/skills/short-drama-factory/LICENSE:21: SOFTWARE.
````

### `agent_runtime_profile/.claude/skills/short-drama-factory/README.md`

Role: package documentation/history/license, not default generation policy. SHA-256: `d3e775c907da76607e5e8a5e367c1aaeaccbf7e192a4f71cf0c376c9b7aa0e3e`.

````text
agent_runtime_profile/.claude/skills/short-drama-factory/README.md:1: <img src="assets/banner.svg" alt="Short-Drama Factory v3.2 · 抖音/红果爆款短剧工业化编剧超级系统" width="100%">
agent_runtime_profile/.claude/skills/short-drama-factory/README.md:3: <p align="center">
agent_runtime_profile/.claude/skills/short-drama-factory/README.md:4: <a href="#核心方法论情绪契约单元链"><img src="https://img.shields.io/badge/version-v3.2.0-gold?style=for-the-badge" alt="version"></a>
agent_runtime_profile/.claude/skills/short-drama-factory/README.md:5: <a href="#篇幅三档"><img src="https://img.shields.io/badge/%E7%AF%87%E5%B9%85-%E6%A0%87%E5%87%86%20%2F%20%E9%95%BF%E6%A1%A33%E5%88%86%E9%92%9F%20%2F%20%E6%BC%AB%E5%89%A7-ff69b4?style=for-the-badge" alt="lengths"></a>
agent_runtime_profile/.claude/skills/short-drama-factory/README.md:6: <a href="#能力"><img src="https://img.shields.io/badge/%E7%BA%AF%E5%89%A7%E6%9C%AC%E5%BC%95%E6%93%8E-8%E4%B8%AA%E6%A8%A1%E5%BC%8F-8a2be2?style=for-the-badge" alt="modes"></a>
agent_runtime_profile/.claude/skills/short-drama-factory/README.md:7: <a href="#能力"><img src="https://img.shields.io/badge/%E7%BB%93%E6%9E%84-60%2F80%2F100%E9%9B%86%20%2B%20%E9%95%BF%E6%A1%A330%2F40%2F50%E9%9B%86-6f42c1?style=for-the-badge" alt="structure"></a>
agent_runtime_profile/.claude/skills/short-drama-factory/README.md:8: <a href="#能力"><img src="https://img.shields.io/badge/%E6%9C%BA%E6%A3%80-%E5%88%86%E6%A1%A3%E5%8F%8C%E8%84%9A%E6%9C%AC-2ea44f?style=for-the-badge" alt="validate"></a>
agent_runtime_profile/.claude/skills/short-drama-factory/README.md:9: <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue?style=for-the-badge" alt="license"></a>
agent_runtime_profile/.claude/skills/short-drama-factory/README.md:10: </p>
agent_runtime_profile/.claude/skills/short-drama-factory/README.md:12: <h1 align="center">Short-Drama Factory v3.2</h1>
agent_runtime_profile/.claude/skills/short-drama-factory/README.md:13: <p align="center"><b>抖音 / 红果 爆款短剧工业化编剧超级系统</b></p>
agent_runtime_profile/.claude/skills/short-drama-factory/README.md:15: > **一句创意进，一部带付费墙的爆款剧本出。**
agent_runtime_profile/.claude/skills/short-drama-factory/README.md:16: > 情绪契约贯穿全剧，矛盾按单元跑——单矛盾绝不烧过 30 集；篇幅可选标准 / 长档（约 3 分钟）/ 漫剧。
agent_runtime_profile/.claude/skills/short-drama-factory/README.md:17: > 只产剧本层，不碰分镜 / 资产 / 视频制作。
agent_runtime_profile/.claude/skills/short-drama-factory/README.md:19: 纯剧本引擎：把一句创意、一部网文、一个脑洞，稳定转化为符合红果付费生态的爆款短剧剧本。
agent_runtime_profile/.claude/skills/short-drama-factory/README.md:21: ## 篇幅三档
agent_runtime_profile/.claude/skills/short-drama-factory/README.md:23: | 档位 | 单集时长 | 正文体量（实拍 / 漫剧） | 单集拍数 | 全剧集数档 |
agent_runtime_profile/.claude/skills/short-drama-factory/README.md:24: |---|---|---|---|---|
agent_runtime_profile/.claude/skills/short-drama-factory/README.md:25: | 标准档（默认） | 90～120 秒 | 350～500 / 260～400 | 1 拍 | 60 / 80 / 100 |
agent_runtime_profile/.claude/skills/short-drama-factory/README.md:26: | **长档** | **165～195 秒（约 3 分钟）** | **650～850 / 520～680** | **2 拍 + 中段小钩** | **30 / 40 / 50** |
agent_runtime_profile/.claude/skills/short-drama-factory/README.md:27: | 漫剧档 | 60～90 秒 | 260～400 | 1 拍 | 60 / 80 / 100 |
agent_runtime_profile/.claude/skills/short-drama-factory/README.md:29: > 长档不是把标准档注水拉长：一集必须装**两个往返回合**（回合A/回合B，施压与反驳各升一档）+ ≈90 秒处一个**中段小钩**（新信息/新威胁，只抬价不爆点）；全剧按内容量守恒折算（1 长档集 ≈ 2 标准集），四幕、单元链、付费墙同步换算。
agent_runtime_profile/.claude/skills/short-drama-factory/README.md:31: ## 核心方法论：情绪契约单元链
agent_runtime_profile/.claude/skills/short-drama-factory/README.md:33: 全剧锚定的不是某一条矛盾，而是**情绪契约**——观众每集要续期的那口气。矛盾只是单元载具，按单元更换：
agent_runtime_profile/.claude/skills/short-drama-factory/README.md:35: - **单矛盾硬帽 20～30 集必须闭环**（长档折半 10～15 集；60 集 = 2～3 单元 / 80 集 = 3 单元 / 100 集 = 3～4 单元）；
agent_runtime_profile/.claude/skills/short-drama-factory/README.md:36: - **三缝合一换矛盾**：旧单元残渣生新矛盾（火种埋钩）/ 对手换层不换欲 / 弧光随单元升级——换矛不断气；
agent_runtime_profile/.claude/skills/short-drama-factory/README.md:37: - **每单元一张往返回合表**：六档证据阶梯 × 六档反驳成本阶梯在单元内跑满，单元间靠情绪契约接力；
agent_runtime_profile/.claude/skills/short-drama-factory/README.md:38: - **付费墙挂单元接缝**：换矛盾点即天然强付费点；中点攻守转换对位第一付费墙。
agent_runtime_profile/.claude/skills/short-drama-factory/README.md:40: ## 能力
agent_runtime_profile/.claude/skills/short-drama-factory/README.md:42: 1. **流派智能分流**（`references/emotion-flow-roundtrip.md`）：立项先判情绪流 ⇄ 剧情流，情绪流走契约单元链，剧情流走信息阶梯；含下沉题材批量生成器。
agent_runtime_profile/.claude/skills/short-drama-factory/README.md:43: 2. **篇幅三档 + 长档双回合**（`references/hongguo-beat-sheet.md`）：标准 90～120 秒 / **长档约 3 分钟（一集两拍 + 中段小钩）** / 漫剧 60～90 秒；长档全剧折算 30/40/50 集并同步四幕与三级付费墙。
agent_runtime_profile/.claude/skills/short-drama-factory/README.md:44: 3. **跨集连续性台账**（`references/continuity-ledger.md` + `templates/ledger.md` + `/连写 N-M`）：伏笔/人物/道具/规则四账，无台账不开写，多集连写不穿帮。
agent_runtime_profile/.claude/skills/short-drama-factory/README.md:45: 4. **网文改编流水线**（`references/webnovel-adaptation.md`）：抽取→砍并→章集映射→回合化→入系统，兑现"网文→剧本"。
agent_runtime_profile/.claude/skills/short-drama-factory/README.md:46: 5. **人物圣经**（`references/character-bible.md`）：欲望/秘密/弧光/语言指纹四件套 + 功能位配额，先于大纲建档。
agent_runtime_profile/.claude/skills/short-drama-factory/README.md:47: 6. **机制级仿写**（`references/mechanism-imitation.md`）：结构可仿、表达不可抄的三层拆解与换皮规程；题材扩至 12+ 赛道（`genre-map.md`）。
agent_runtime_profile/.claude/skills/short-drama-factory/README.md:48: 7. **红线机器化**（`scripts/`）：单集**分档**机检（正文体量 标准 350～500 / 长档 650～850 / 漫剧 260～400 · 场景 ≤2（长档 ≤3）· 前 3 秒冲突 · 断章存在 · **长档中段小钩** · 单句硬上限 ≤25 · 复读检测 · 合规红线）+ 全剧台账机检（伏笔超期 / 死人开口 / 断章缺失扫描 / 付费墙落位（标准 60/80/100 + 长档 30/40/50 两套区间）/ 四账齐全），均含 self-test。
agent_runtime_profile/.claude/skills/short-drama-factory/README.md:50: ## 交互模式（8 个）
agent_runtime_profile/.claude/skills/short-drama-factory/README.md:52: `/立项大纲` `/全剧大纲`（`/长档大纲 40集`）`/分集规划` `/写剧本 第N集`（`/写剧本 长档 第N集`、`/写长档 第N集`）`/剧本医生` `/极速短剧` `/合规审核` + **`/连写 N-M`**（`/连写 长档 1-10`，带台账批量生产）。
agent_runtime_profile/.claude/skills/short-drama-factory/README.md:54: ## 快速开始
agent_runtime_profile/.claude/skills/short-drama-factory/README.md:56: ```bash
agent_runtime_profile/.claude/skills/short-drama-factory/README.md:57: # 安装到技能目录后直接对话："写短剧" "立项：赘婿战神" "/长档大纲 40集" "/连写 1-5"
agent_runtime_profile/.claude/skills/short-drama-factory/README.md:58: python3 scripts/validate_episode.py --self-test
agent_runtime_profile/.claude/skills/short-drama-factory/README.md:59: python3 scripts/validate_episode.py examples/long-format-3min-demo.md --format long
agent_runtime_profile/.claude/skills/short-drama-factory/README.md:60: python3 scripts/validate_series.py --self-test
agent_runtime_profile/.claude/skills/short-drama-factory/README.md:61: ```
agent_runtime_profile/.claude/skills/short-drama-factory/README.md:63: ## 结构
agent_runtime_profile/.claude/skills/short-drama-factory/README.md:65: ```text
agent_runtime_profile/.claude/skills/short-drama-factory/README.md:66: short-drama-factory/
agent_runtime_profile/.claude/skills/short-drama-factory/README.md:67: ├── SKILL.md                    # 入口：档位表+流派/档位两道门+8模式+9红线+执行顺序
agent_runtime_profile/.claude/skills/short-drama-factory/README.md:68: ├── references/                 # 11 个权威库（往返法/台账/改编/圣经/仿写/题材/结构+长档/钩子/断章/台词/合规）
agent_runtime_profile/.claude/skills/short-drama-factory/README.md:69: ├── templates/                  # 台账空表（含档位行）+ 单集排版（标准/长档双模板）
agent_runtime_profile/.claude/skills/short-drama-factory/README.md:70: ├── scripts/                    # 单集分档机检 + 全剧台账机检
agent_runtime_profile/.claude/skills/short-drama-factory/README.md:71: ├── examples/ep01-longwang-demo.md · examples/long-format-3min-demo.md
agent_runtime_profile/.claude/skills/short-drama-factory/README.md:72: ```
agent_runtime_profile/.claude/skills/short-drama-factory/README.md:74: MIT License
````

### `agent_runtime_profile/.claude/skills/short-drama-factory/references/character-bible.md`

Role: default input for applicable artifact/stage; internal examples remain illustrative. SHA-256: `ded83fd42479f6af3558dc042683cae9fab6566b95bc86bf804c9f4a8f278164`.

````text
agent_runtime_profile/.claude/skills/short-drama-factory/references/character-bible.md:1: # 人物圣经（Character Bible）
agent_runtime_profile/.claude/skills/short-drama-factory/references/character-bible.md:3: > v3.0 恢复 v1.x 人物体系并升级：**先建圣经，后出大纲**。任何具名角色拿到台词前必须在圣经建档并入人物账（`continuity-ledger.md` §一.2）。
agent_runtime_profile/.claude/skills/short-drama-factory/references/character-bible.md:5: ---
agent_runtime_profile/.claude/skills/short-drama-factory/references/character-bible.md:7: ## 一、 单角色四件套（缺一不得建档）
agent_runtime_profile/.claude/skills/short-drama-factory/references/character-bible.md:9: | 件 | 要求 | 反例 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/character-bible.md:10: |---|---|---|
agent_runtime_profile/.claude/skills/short-drama-factory/references/character-bible.md:11: | 1. 欲望（Want） | 一句话、可被镜头拍到（"要回女儿的名分"） | "想要幸福"（不可拍） |
agent_runtime_profile/.claude/skills/short-drama-factory/references/character-bible.md:12: | 2. 秘密/软肋（Secret） | 最怕被谁知道什么；决定其在往返回合里的反驳底线 | 无秘密=无拉扯资本 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/character-bible.md:13: | 3. 弧光档位 | 情绪流角色弧光=**打法随单元升级**：单元A被动自证→单元B主动入局→单元C掌控规则（单元素内再分 坚不认→质疑→崩溃/反杀 小弧）；标好在哪单元哪回合变 | 80 集性格原地不动 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/character-bible.md:14: | 4. 语言指纹 | 遮名字能认出是谁：口头禅/句长/称谓习惯/市井or书面（对应 dialogue-doctor 维度1） | 全员播音腔 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/character-bible.md:16: ## 二、 建档模板
agent_runtime_profile/.claude/skills/short-drama-factory/references/character-bible.md:18: ```text
agent_runtime_profile/.claude/skills/short-drama-factory/references/character-bible.md:19: 【角色】：林辰（男，28，明：上门赘婿/暗：龙王）
agent_runtime_profile/.claude/skills/short-drama-factory/references/character-bible.md:20: 【外形】：三十岁上下，寸头，锁骨有旧疤，洗得发白的旧夹克，左手常插兜
agent_runtime_profile/.claude/skills/short-drama-factory/references/character-bible.md:21: 【欲望】：护住妻女，等一个"配得上说出身份"的时机
agent_runtime_profile/.claude/skills/short-drama-factory/references/character-bible.md:22: 【秘密/软肋】：女儿非他血脉的误会（第 28 集被反派利用）
agent_runtime_profile/.claude/skills/short-drama-factory/references/character-bible.md:23: 【弧光】：隐忍(回合1-3)→中点入局(回合4)→掌控(回合5-6)；终点：不再等时机，当众亮令
agent_runtime_profile/.claude/skills/short-drama-factory/references/character-bible.md:24: 【语言指纹】：≤10 字短句、反问收尾、从不自称"我"用"本少/我"随身份切换
agent_runtime_profile/.claude/skills/short-drama-factory/references/character-bible.md:25: 【功能位】：主角 ｜【出场】：第1集 ｜【状态机】：见台账
agent_runtime_profile/.claude/skills/short-drama-factory/references/character-bible.md:26: ```
agent_runtime_profile/.claude/skills/short-drama-factory/references/character-bible.md:28: `【外形】` 段是单集 `[人物]` 行中「｜」后外观的**唯一来源**，须写成可原样复制的连续短语（30~60 字，不用分点、不用省略号）；机检 E14 用 `--bible` 逐字比对，改写或漏抄都会 FAIL。
agent_runtime_profile/.claude/skills/short-drama-factory/references/character-bible.md:30: ## 三、 全员名册与功能位配额
agent_runtime_profile/.claude/skills/short-drama-factory/references/character-bible.md:32: - 一部 80 集情绪流标配：**主角 1 + 核心施压反派 1 + 换层反派 3～4（手下/堂主/家主/终极）+ 情感锚点 1～2（被护者/白月光）+ 助力工具人 ≤2 + 反转棋子 1**；
agent_runtime_profile/.claude/skills/short-drama-factory/references/character-bible.md:33: - 具名角色总数 ≤12：短剧观众记不住第 13 张脸，多余的降群演；
agent_runtime_profile/.claude/skills/short-drama-factory/references/character-bible.md:34: - 每个换层反派必须携带"证据升档职能"：TA 出现=往证据阶梯推一档，不推档的反派不立；
agent_runtime_profile/.claude/skills/short-drama-factory/references/character-bible.md:35: - 反派语言指纹要求：**市井刻薄+傲慢黑话**（红线5），且每层反派的恶要同一种逻辑（贪/势/妒选一），换人不换欲。
````

### `agent_runtime_profile/.claude/skills/short-drama-factory/references/cliffhanger-master-formulas.md`

Role: supporting reference; automatic default inclusion not established. SHA-256: `6f6cdc7fcb28d5781b4182c03a0eeec0d9af831f7b091157ed2033b45bcedfa7`.

````text
agent_runtime_profile/.claude/skills/short-drama-factory/references/cliffhanger-master-formulas.md:1: # 红果爆款绝命断章与付费滑屏卡点公式库
agent_runtime_profile/.claude/skills/short-drama-factory/references/cliffhanger-master-formulas.md:3: 短剧的灵魂在于“卡点（Cliffhanger）”。一个顶级的卡点能让观众产生生理性的下滑冲动。本模块总结了短剧 4 大核心断章公式。
agent_runtime_profile/.claude/skills/short-drama-factory/references/cliffhanger-master-formulas.md:5: ---
agent_runtime_profile/.claude/skills/short-drama-factory/references/cliffhanger-master-formulas.md:7: ## 一、 四大核心断章公式
agent_runtime_profile/.claude/skills/short-drama-factory/references/cliffhanger-master-formulas.md:9: ### 公式 1：【身份掉马前一秒】（好奇心拉爆）
agent_runtime_profile/.claude/skills/short-drama-factory/references/cliffhanger-master-formulas.md:10: * **原理**：核心人物的隐藏马甲（龙王、首富、前妻、真千金）即将被反派或全场识破，在揭开的刹那切断。
agent_runtime_profile/.claude/skills/short-drama-factory/references/cliffhanger-master-formulas.md:11: * **卡点动作与文案**：
agent_runtime_profile/.claude/skills/short-drama-factory/references/cliffhanger-master-formulas.md:12:   * 反派夺过合同，看到最后一页盖着的九龙玄天印，瞳孔骤缩：“这印章……怎么会是你？！”（黑屏）
agent_runtime_profile/.claude/skills/short-drama-factory/references/cliffhanger-master-formulas.md:13:   * 总裁不耐烦地撕开 DNA 检测报告，当看清“亲生女儿”四个大字的一刹那，整个人僵死在原地。（黑屏）
agent_runtime_profile/.claude/skills/short-drama-factory/references/cliffhanger-master-formulas.md:15: ### 公式 2：【物理危机绝命悬停】（生存悬念拉爆）
agent_runtime_profile/.claude/skills/short-drama-factory/references/cliffhanger-master-formulas.md:16: * **原理**：致命危险已经爆发，在伤害即将造成的前 0.1 秒强行切断。
agent_runtime_profile/.claude/skills/short-drama-factory/references/cliffhanger-master-formulas.md:17: * **卡点动作与文案**：
agent_runtime_profile/.claude/skills/short-drama-factory/references/cliffhanger-master-formulas.md:18:   * 呼啸的货车车灯刺眼亮起，直直撞向女主，男主飞身扑出双手刚够到女主衣角的瞬间！（黑屏）
agent_runtime_profile/.claude/skills/short-drama-factory/references/cliffhanger-master-formulas.md:19:   * 锋利的匕首刺破主角胸口布料，鲜血刚渗出一滴，主角嘴角突然扬起一抹诡异冷笑。（黑屏）
agent_runtime_profile/.claude/skills/short-drama-factory/references/cliffhanger-master-formulas.md:21: ### 公式 3：【反差金句霸道落地】（情绪高潮留白）
agent_runtime_profile/.claude/skills/short-drama-factory/references/cliffhanger-master-formulas.md:22: * **原理**：在全场嘲讽压抑到极致时，主角突然抛出一句震碎三观的霸道台词，全场陷入死寂。
agent_runtime_profile/.claude/skills/short-drama-factory/references/cliffhanger-master-formulas.md:23: * **卡点动作与文案**：
agent_runtime_profile/.claude/skills/short-drama-factory/references/cliffhanger-master-formulas.md:24:   * 反派狂笑：“整个江南省，谁能救你？”林辰缓缓抬眼：“江南省？不好意思，整个天下，都是我的！”（全场震惊停格，黑屏）
agent_runtime_profile/.claude/skills/short-drama-factory/references/cliffhanger-master-formulas.md:25:   * 恶婆婆：“你净身出户，一分钱也别想拿走！”女主冷笑拿出房产证：“老太太，你看清楚，这栋别墅写的是我林晚的名字，现在，请你们全家滚出去！”（黑屏）
agent_runtime_profile/.claude/skills/short-drama-factory/references/cliffhanger-master-formulas.md:27: ### 公式 4：【生死/利益绝境二选一】（极致纠结与道德困境）
agent_runtime_profile/.claude/skills/short-drama-factory/references/cliffhanger-master-formulas.md:28: * **原理**：反派逼迫主角在两个同样惨烈的代价中做出抉择，时间倒数读秒。
agent_runtime_profile/.claude/skills/short-drama-factory/references/cliffhanger-master-formulas.md:29: * **卡点动作与文案**：
agent_runtime_profile/.claude/skills/short-drama-factory/references/cliffhanger-master-formulas.md:30:   * “左边是你亲妈的氧气管，右边是你妹妹的大学录取通知书，你只有十秒钟选！”（伴随秒表滴答声，黑屏）
agent_runtime_profile/.claude/skills/short-drama-factory/references/cliffhanger-master-formulas.md:31:   * “签了认罪书，你身败名裂；不签，你女儿今晚就得死在手术台上！”（黑屏）
agent_runtime_profile/.claude/skills/short-drama-factory/references/cliffhanger-master-formulas.md:33: ---
agent_runtime_profile/.claude/skills/short-drama-factory/references/cliffhanger-master-formulas.md:35: ## 二、 断章规范格式
agent_runtime_profile/.claude/skills/short-drama-factory/references/cliffhanger-master-formulas.md:37: 在每集剧本末尾，必须单列一段标准的【本集断章卡点】：
agent_runtime_profile/.claude/skills/short-drama-factory/references/cliffhanger-master-formulas.md:39: ```text
agent_runtime_profile/.claude/skills/short-drama-factory/references/cliffhanger-master-formulas.md:40: 【本集断章卡点】：陈峰颤抖着接通父亲的电话，电话那头传来绝望的哭嚎：“逆子，你到底得罪了谁？陈家彻底完了！” 林辰一步踏出，俯视陈峰。（黑屏：下滑立即解锁第XX集）
agent_runtime_profile/.claude/skills/short-drama-factory/references/cliffhanger-master-formulas.md:41: ```
````

### `agent_runtime_profile/.claude/skills/short-drama-factory/references/continuity-ledger.md`

Role: default input for applicable artifact/stage; internal examples remain illustrative. SHA-256: `bfde7d6f2b1ac14ca881513fd37f9e515a7be61c879e4dbd3a3b94e2643ca61c`.

````text
agent_runtime_profile/.claude/skills/short-drama-factory/references/continuity-ledger.md:1: # 跨集连续性台账（Continuity Ledger）
agent_runtime_profile/.claude/skills/short-drama-factory/references/continuity-ledger.md:3: > ★权威（v3.0 新增）：多集连写不崩的唯一保障。**无台账不开写**：`/分集规划`、`/写剧本`、`/连写` 每集写前必读台账、写后必更新。台账是唯一事实源，剧本正文与台账冲突时，先停下向用户确认哪边改。
agent_runtime_profile/.claude/skills/short-drama-factory/references/continuity-ledger.md:5: ---
agent_runtime_profile/.claude/skills/short-drama-factory/references/continuity-ledger.md:7: ## 一、 四类账（一个项目一份，模板见 `templates/ledger.md`）
agent_runtime_profile/.claude/skills/short-drama-factory/references/continuity-ledger.md:9: ### 1. 伏笔账（草蛇灰线登记表）
agent_runtime_profile/.claude/skills/short-drama-factory/references/continuity-ledger.md:10: | ID | 伏笔内容 | 埋于第几集 | 拟收第几集 | 状态(埋/养/收/废) | 备注 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/continuity-ledger.md:11: |---|---|---|---|---|---|
agent_runtime_profile/.claude/skills/short-drama-factory/references/continuity-ledger.md:12: | FB-01 | 染血旧怀表 | 3 | 28 | 养 | 林家旧账物证 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/continuity-ledger.md:14: - 每集分集规划时**必须登记本集新埋伏笔**（ID 连续编号）；
agent_runtime_profile/.claude/skills/short-drama-factory/references/continuity-ledger.md:15: - 回收时改状态"收"并记录收法；超过拟定回收集 3 集未收 → `validate_series.py` 报超期；
agent_runtime_profile/.claude/skills/short-drama-factory/references/continuity-ledger.md:16: - 伏笔密度参考：每 10 集至少 2 埋 1 收，只埋不收观众无感，秒埋秒收无回味。
agent_runtime_profile/.claude/skills/short-drama-factory/references/continuity-ledger.md:18: ### 2. 人物账（存活与关系状态机）
agent_runtime_profile/.claude/skills/short-drama-factory/references/continuity-ledger.md:19: | 角色 | 首次出场 | 当前状态(存活/死/失踪/身份) | 与主角关系现值 | 最后变动集 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/continuity-ledger.md:20: |---|---|---|---|---|
agent_runtime_profile/.claude/skills/short-drama-factory/references/continuity-ledger.md:22: - **死人不能再开口**（含回忆闪回外的直接对白）；状态变化必须有集号与触发事件；
agent_runtime_profile/.claude/skills/short-drama-factory/references/continuity-ledger.md:23: - 新角色入册必须同步 `character-bible.md` 建档，未建档不得给台词。
agent_runtime_profile/.claude/skills/short-drama-factory/references/continuity-ledger.md:25: ### 3. 道具状态账
agent_runtime_profile/.claude/skills/short-drama-factory/references/continuity-ledger.md:26: | 道具 | 持有者 | 当前状态 | 变动集 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/continuity-ledger.md:27: |---|---|---|---|
agent_runtime_profile/.claude/skills/short-drama-factory/references/continuity-ledger.md:28: | 九龙玄铁令 | 林辰 | 第12集当众拍出后归位怀中 | 12 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/continuity-ledger.md:30: - 关键道具（参与卡点/付费墙/反转的）每次易手、损毁、出示都记一行；
agent_runtime_profile/.claude/skills/short-drama-factory/references/continuity-ledger.md:31: - 断章用到道具特写的，写前必须核对道具当前持有者。
agent_runtime_profile/.claude/skills/short-drama-factory/references/continuity-ledger.md:33: ### 4. 世界观规则账
agent_runtime_profile/.claude/skills/short-drama-factory/references/continuity-ledger.md:34: | 规则 | 确立集 | 引用集 | 是否被违反 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/continuity-ledger.md:35: |---|---|---|---|
agent_runtime_profile/.claude/skills/short-drama-factory/references/continuity-ledger.md:37: - 重生/系统/规则怪谈类必立：能力边界、代价、禁忌各成一行；
agent_runtime_profile/.claude/skills/short-drama-factory/references/continuity-ledger.md:38: - 角色每次使用设定能力，引用登记一次；违反规则 → 机检 FAIL。
agent_runtime_profile/.claude/skills/short-drama-factory/references/continuity-ledger.md:40: ---
agent_runtime_profile/.claude/skills/short-drama-factory/references/continuity-ledger.md:42: ## 二、 读写规程（/连写 模式主循环）
agent_runtime_profile/.claude/skills/short-drama-factory/references/continuity-ledger.md:44: ```text
agent_runtime_profile/.claude/skills/short-drama-factory/references/continuity-ledger.md:45: for N in 集数区间:
agent_runtime_profile/.claude/skills/short-drama-factory/references/continuity-ledger.md:46:   1. 读台账（四类全读）
agent_runtime_profile/.claude/skills/short-drama-factory/references/continuity-ledger.md:47:   2. 读第 N 集分集规划 + 往返表定位本集处在第几回合、证据/反驳第几档
agent_runtime_profile/.claude/skills/short-drama-factory/references/continuity-ledger.md:48:   3. 写单集剧本（含前3秒、往返回合一拍、断章；长档 = 双回合 + 中段小钩）
agent_runtime_profile/.claude/skills/short-drama-factory/references/continuity-ledger.md:49:   4. 跑 validate_episode.py，FAIL 即修
agent_runtime_profile/.claude/skills/short-drama-factory/references/continuity-ledger.md:50:   5. 更新台账：新伏笔/人物变动/道具易手/规则引用 逐条落账
agent_runtime_profile/.claude/skills/short-drama-factory/references/continuity-ledger.md:51:   6. 每写完 5 集跑一次 validate_series.py
agent_runtime_profile/.claude/skills/short-drama-factory/references/continuity-ledger.md:52: ```
agent_runtime_profile/.claude/skills/short-drama-factory/references/continuity-ledger.md:54: - 台账更新不是可选项：第 5 步没做，本集视为未完成；
agent_runtime_profile/.claude/skills/short-drama-factory/references/continuity-ledger.md:55: - 单集内"上集衔接"以台账为准，不凭记忆复述前情。
agent_runtime_profile/.claude/skills/short-drama-factory/references/continuity-ledger.md:57: ---
agent_runtime_profile/.claude/skills/short-drama-factory/references/continuity-ledger.md:59: ## 三、 长档（约 3 分钟/集）项目的台账差异
agent_runtime_profile/.claude/skills/short-drama-factory/references/continuity-ledger.md:61: - 台账头部"档位"行标长档，总集数填 **30/40/50**；集区间按 **「1 长档集 ≈ 2 标准集」** 折算填写；
agent_runtime_profile/.claude/skills/short-drama-factory/references/continuity-ledger.md:62: - 单元划分同步折半：**一单元 10～15 长档集**（40 集=3 单元：A 1～13 / B 14～27 / C 28～40）；
agent_runtime_profile/.claude/skills/short-drama-factory/references/continuity-ledger.md:63: - 长档一集内含 `回合A + 回合B` 两拍 + 一个中段小钩；回合尾断章仍**按回合记**，不按集记；
agent_runtime_profile/.claude/skills/short-drama-factory/references/continuity-ledger.md:64: - 付费墙与四幕区间按 `hongguo-beat-sheet.md` §二/§四.3 的长档表填；
agent_runtime_profile/.claude/skills/short-drama-factory/references/continuity-ledger.md:65: - 全剧机检传长档总集数：`python3 scripts/validate_series.py <台账.md> --episodes 40`，传错（如 80）会误报 S6。
````

### `agent_runtime_profile/.claude/skills/short-drama-factory/references/dialogue-doctor-anti-ai.md`

Role: default input for applicable artifact/stage; internal examples remain illustrative. SHA-256: `cfcd110e55edb24198b0224093812e4ab69eb092e7f4bcdf1d35614ec7c2afc6`.

````text
agent_runtime_profile/.claude/skills/short-drama-factory/references/dialogue-doctor-anti-ai.md:1: # 短剧剧本医生台词七维诊断与去 AI 说明书反灌输手册
agent_runtime_profile/.claude/skills/short-drama-factory/references/dialogue-doctor-anti-ai.md:3: 本模块专用于对剧本台词进行外科手术式精修，彻底拔除 AI 生成中常见的“说明书味、播音腔、假大空与反向灌输”。
agent_runtime_profile/.claude/skills/short-drama-factory/references/dialogue-doctor-anti-ai.md:5: ---
agent_runtime_profile/.claude/skills/short-drama-factory/references/dialogue-doctor-anti-ai.md:7: ## 一、 七维台词诊断与重构维度
agent_runtime_profile/.claude/skills/short-drama-factory/references/dialogue-doctor-anti-ai.md:9: ### 维度 1：角色辨识度与语言指纹 (Voice Print)
agent_runtime_profile/.claude/skills/short-drama-factory/references/dialogue-doctor-anti-ai.md:10: * **诊断核心**：遮住人名，能否一眼看出是谁在说话？
agent_runtime_profile/.claude/skills/short-drama-factory/references/dialogue-doctor-anti-ai.md:11: * **重构法则**：
agent_runtime_profile/.claude/skills/short-drama-factory/references/dialogue-doctor-anti-ai.md:12:   * 恶霸/反派：用短促施压词、命令句、市井俚语（“老子”、“听懂没有”、“跪下说话”）；
agent_runtime_profile/.claude/skills/short-drama-factory/references/dialogue-doctor-anti-ai.md:13:   * 隐忍主角：表达克制但论证完整，追问、举证和谈判说清对象、条件与后果；关键抉择再用短句收束（“你确定？”、“最后一次机会”）；
agent_runtime_profile/.claude/skills/short-drama-factory/references/dialogue-doctor-anti-ai.md:14:   * 谋士/管家：用恭敬短句、利落干脆（“属下明白”、“三分钟内办妥”）。
agent_runtime_profile/.claude/skills/short-drama-factory/references/dialogue-doctor-anti-ai.md:15: * **红线**：严禁全员文绉绉、全员哲学教授。
agent_runtime_profile/.claude/skills/short-drama-factory/references/dialogue-doctor-anti-ai.md:17: 语言指纹只影响表达风格，不替代当前问答对象或事实依据。数字、编号和口头禅有叙事用途才出现；不强迫每句都使用。条件式事件、人物说法与已确认规则的关系，以 `generation-contract.md` 的事实层级和触发条件为准。
agent_runtime_profile/.claude/skills/short-drama-factory/references/dialogue-doctor-anti-ai.md:19: ### 维度 2：反向灌输死刑法 (Anti-Exposition)
agent_runtime_profile/.claude/skills/short-drama-factory/references/dialogue-doctor-anti-ai.md:20: * **病灶表现**：角色对着对手念出对方本来就清楚的背景（如“三年前你害死了我爸，侵占了我们林家三千万财产…”）。
agent_runtime_profile/.claude/skills/short-drama-factory/references/dialogue-doctor-anti-ai.md:21: * **外科手术改写法**：
agent_runtime_profile/.claude/skills/short-drama-factory/references/dialogue-doctor-anti-ai.md:22:   * ❌ *原错误台词*：“三年前你害死了我爸，侵占了我们林家三千万财产，今天我一定要让你血债血偿！”
agent_runtime_profile/.claude/skills/short-drama-factory/references/dialogue-doctor-anti-ai.md:23:   * ✅ *改写后台词*：林辰将染血的旧怀表拍在桌上，冷冷盯着他：“三年前林家老宅的那场火，火候挺旺啊，赵董。”（通过物证与反讽带出旧账，不念设定）。
agent_runtime_profile/.claude/skills/short-drama-factory/references/dialogue-doctor-anti-ai.md:25: ### 维度 3：攻防对白回合制 (Conflict & Subtext)
agent_runtime_profile/.claude/skills/short-drama-factory/references/dialogue-doctor-anti-ai.md:26: * **诊断核心**：拒绝单方面说教，每轮对话围绕目标、阻力与结果推进，可用“施压 ➔ 反弹 ➔ 刺探 ➔ 反击”组织；不是每句台词都完成四步，也不要求所有题材以绝杀收尾。
agent_runtime_profile/.claude/skills/short-drama-factory/references/dialogue-doctor-anti-ai.md:27: * **结构示例**：
agent_runtime_profile/.claude/skills/short-drama-factory/references/dialogue-doctor-anti-ai.md:28:   * 反派（施压）：“十万块，签了这份谅解书。”
agent_runtime_profile/.claude/skills/short-drama-factory/references/dialogue-doctor-anti-ai.md:29:   * 主角（反刺探）：“十万？你儿子的命，就值这点？”
agent_runtime_profile/.claude/skills/short-drama-factory/references/dialogue-doctor-anti-ai.md:30:   * 反派（恼羞）：“你别给脸不要脸！”
agent_runtime_profile/.claude/skills/short-drama-factory/references/dialogue-doctor-anti-ai.md:31:   * 主角（绝杀）：“回去告诉你主子，明早九点，我亲自去收他的命。”
agent_runtime_profile/.claude/skills/short-drama-factory/references/dialogue-doctor-anti-ai.md:33: * **与中观层挂线**：这场戏的攻防四拍就是 `emotion-flow-roundtrip.md` 往返回合的缩时版——施压=本集证据落档一拍，绝杀=反驳升档一拍；单场内解决不了就该留到下一回合（断章），不许一场戏把六档烧完。
agent_runtime_profile/.claude/skills/short-drama-factory/references/dialogue-doctor-anti-ai.md:35: ### 维度 4：单句字数限额 (Length Limit)
agent_runtime_profile/.claude/skills/short-drama-factory/references/dialogue-doctor-anti-ai.md:36: * **短剧台词铁律**：
agent_runtime_profile/.claude/skills/short-drama-factory/references/dialogue-doctor-anti-ai.md:37:   * 常规对白：单句以可自然表演的完整意思为单位，长短交替；12～18字仅作短句参考；
agent_runtime_profile/.claude/skills/short-drama-factory/references/dialogue-doctor-anti-ai.md:38:   * 爆发金句：控制在 **8 ～ 12 字**（短促有力，如“今天，神仙也救不了你”）；
agent_runtime_profile/.claude/skills/short-drama-factory/references/dialogue-doctor-anti-ai.md:39:   * 较长解释拆成自然的说话回合，25字是可读性提醒，不因限字删掉因果，也不把一句完整话拆成连续口号。
agent_runtime_profile/.claude/skills/short-drama-factory/references/dialogue-doctor-anti-ai.md:41: ---
agent_runtime_profile/.claude/skills/short-drama-factory/references/dialogue-doctor-anti-ai.md:43: ## 二、 剧本医生实战改写案例库
agent_runtime_profile/.claude/skills/short-drama-factory/references/dialogue-doctor-anti-ai.md:45: | 场景题材 | AI 常见机器感台词 (病灶) | 剧本医生暴改后台词 (爆款) | 诊断依据 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/dialogue-doctor-anti-ai.md:46: |---|---|---|---|
agent_runtime_profile/.claude/skills/short-drama-factory/references/dialogue-doctor-anti-ai.md:47: | **战神/打脸** | “你不过是一个区区江城首富，在我华夏龙王眼里，连一只蝼蚁都不如，我一通电话就能让你破产！” | “江城首富？（轻蔑冷笑）给你三分钟，问问你背后的主子，见我该行什么礼。” | 剔除自夸，增加冷冽压迫感与神秘威慑。 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/dialogue-doctor-anti-ai.md:48: | **女频/虐渣** | “顾沉舟，我为你付出了整整五年的青春，甚至为你捐了一颗肾，你怎么能这么对我？” | （把带血的离婚协议撕成两半砸在脸上）“顾沉舟，这五年算我瞎了眼。从今天起，你欠我的，一笔一笔还！” | 删减委屈抱怨，强化决裂与反击行动。 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/dialogue-doctor-anti-ai.md:49: | **真假千金** | “爸爸妈妈，虽然我才是你们的亲生女儿，但如果姐姐不高兴，我可以回到乡下去住的。” | （低头擦拭眼泪，手指却悄悄捏紧名牌包挂件）“姐姐说的对，我这种乡下长大的，哪配叫你们一声爸妈……” | 注入绿茶潜台词与以退为进的茶言茶语。 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/dialogue-doctor-anti-ai.md:51: ## 对白驱动与下游口播
agent_runtime_profile/.claude/skills/short-drama-factory/references/dialogue-doctor-anti-ai.md:53: 对峙型短剧以对白承担目标、条件、质疑、证据解释、反驳、让步和决策；画面承担可见事实、反应与状态变化。每个主要场景形成连续攻防，不靠长串微动作代替回应。主角克制不等于少言，反派不能只会威胁。观众通过对白理解争议和结果，而非朗读设定。
agent_runtime_profile/.claude/skills/short-drama-factory/references/dialogue-doctor-anti-ai.md:55: 先安排有信息增量的口播回合，再把必要动作嵌入同一时段。后续分镜按实际对白估算音频时间，动作可与对白并行；不把每次推纸、看人、转核桃另写成占时段落。保留独立开场、关键操作和落点的画面时间。
agent_runtime_profile/.claude/skills/short-drama-factory/references/dialogue-doctor-anti-ai.md:57: 体量参考与同次写作方法统一遵守 `generation-contract.md`，不另立字数或句数指标。写对白时保留问题、回应对象与下一选择：删去问句不能留下孤立答案，克制不能省掉作决定所需的依据；有效内容不足时补缺失的交锋与行动结果，不加重复狠话或背景灌输。
````

### `agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md`

Role: default input for applicable artifact/stage; internal examples remain illustrative. SHA-256: `0033bfee6c7fc6dc8b75f675acdde7662737c8dbf6de6ab650eefc9294ca077d`.

````text
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:1: # 情绪流单元链往返法引擎（Emotion-Flow Roundtrip Engine）
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:3: > ★权威（v3.0·2026-09-15 按粉丝意见修订）：情绪流的锚是**情绪契约**（观众每集要续期的那种情绪体验），**不是钉死的单一矛盾**。本文件管两件事：①一个矛盾单元内如何 6 回合高烈度拉扯（中观层）；②60～100 集全剧如何用 2～3 个单元串成链、情绪不变换战场（宏观层）。**单个矛盾硬拉超过 30 集=剧本废稿**。
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:5: ---
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:7: ## 一、 流派判定二分法（立项第一道门，判错全白写）
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:9: | | 情绪流 | 剧情流 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:10: |---|---|---|
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:11: | 代表 | 大众看到的"无脑爽剧"几乎全是 | 悬疑、规则怪谈、强情节智斗 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:12: | 全剧锚点 | **情绪契约不变**（如"让欺压我们的人低头"）；矛盾按单元跑，一单元 20～30 集闭环后**换矛盾不换情绪** | 信息阶梯推进，矛盾随真相转移 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:13: | 快节奏本质 | **情绪叠情绪**，不是事件叠事件 | 事件叠事件（每事件改写信息格局） |
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:14: | 观众动力 | 憋屈→期待释放 的循环加压；单元闭环前观众要的就是"这口气什么时候吐" | 好奇→解谜→新谜 的信息牵引 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:15: | 骨架工具 | 本文件§二往返公式 + §二·五单元链 | 事件链+信息阶梯（`hongguo-beat-sheet.md`） |
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:16: | 判定问句 | "能不能用一句话说清观众追的是哪种情绪？"能→情绪流 | "观众追的是'接下来发生什么'还是'他什么时候信/认/跪'？"后者→情绪流 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:18: 混合剧：主线走情绪流（情绪契约贯穿），支线走剧情流（信息推进调味）。
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:20: ---
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:22: ## 二、 单一矛盾往返法核心公式（单元内用，一单元一个矛盾）
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:24: ```text
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:25: 找准本单元核心执念（一句话：谁，坚决不信/不认/不服的那件事）
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:26: → 外界施压（证据/人证/压力升级一档）
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:27: → 主角反驳/自证（代价或策略升级一档）
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:28: → 形成往返回合（几集一回合，全单元 6 回合上下）
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:29: → 层层递进直至：心理防线崩溃 或 真相反转闭环 → 单元收束
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:30: ```
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:32: 四条铁律：
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:33: 1. **单元时长帽**：一个矛盾最多烧 20～30 集（6 回合×3～5 集；**长档按内容量折算为 10～15 集**）。到点必须闭环——要么真相落地要么防线崩塌，**不许拖着再拉一个阶梯**；拖过 30 集观众从"憋屈"变"疲劳"，剧本废（2026-09-15 粉丝意见，采纳为硬规）；
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:34: 2. **换矛盾不换情绪**：下一单元换新矛盾、新对手、新战场，但兑现的必须是同一份情绪契约（见§二·五）；
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:35: 3. **每回合双升档**：证据烈度升一档 + 反驳成本升一档，两档都不升=废回合；
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:36: 4. **快节奏=情绪叠情绪**：回合内不塞新事件凑数，把本回合情绪打穿比推进剧情重要。
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:38: ---
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:40: ## 二·五、 单元链法（60～100 集情绪流的全剧骨架）
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:42: **情绪契约**：立项时一句话说死的观众情绪体验，贯穿全剧不换。例：
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:43: - 《被造谣后我以身入局》＝"让诬陷我的人当众跪着道歉"；
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:44: - 赘婿战神＝"让看不起我的人一个个高攀不起"。
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:46: **单元链结构**（80 集标准）：
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:48: | | 单元 A（1～25） | 单元 B（26～52） | 单元 C（53～80） |
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:49: |---|---|---|---|
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:50: | 矛盾 | 执念1（如造谣构陷） | 执念2（如身份被窃/财产侵吞） | 执念3（终极对手总清算） |
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:51: | 对手 | 前台反派（造谣者） | 换层升级（幕后+制度帮凶） | 终极反派（契约总根源） |
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:52: | 闭环 | 反杀+当众认罪 | 夺回实体利益 | 彻底翻盘+情绪封顶 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:53: | 情绪 | 憋屈→吐气 | 憋屈2.0（更亲更狠） | 大爽大释放 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:55: 三缝合一规则（单元接缝处理，做不好=断追）：
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:56: 1. **旧单元残渣生出新矛盾**：A 闭环时的爽点余温里必须埋 B 的火种（反杀时当众暴露出更大的黑手/被吞掉的更贵的东西），观众情绪无缝续期，付费墙不塌；
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:57: 2. **对手换层不换欲**：新对手是旧对手背后的层级（造谣者→指使人→吃人的规则），贪/势/妒同一种逻辑，情绪烈度天然升档；
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:58: 3. **主角弧光跟着单元走**：A 被动自证→B 主动设局→C 掌控规则，每个单元换一次打法（对应§五攻守转换从"全剧中点"改挂"单元 B 开局"）。
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:60: **60 集=2～3 单元；80 集=3 单元；100 集=3～4 单元**。付费墙重排：一级墙≈单元A中点（10～15），二级墙≈A/B 接缝（28～32，断在"新矛盾露头、主角还没接招"），三级墙≈C 开局前最低谷。**每单元内部各跑一张§六回合表**。
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:62: ---
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:64: ## 三、 证据烈度六档阶梯（施压方模板）
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:66: 外界向主角执念砸的证据，按可抵赖程度递减分六档。**任何执念题材按序拉一遍即得 6 回合骨架**：
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:68: | 档 | 证据类型 | 可抵赖性 | 观众预期 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:69: |---|---|---|---|
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:70: | 1 | 道听途说/旁人告知 | 极高（"他们懂什么"） | 起步：执念合理 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:71: | 2 | 可抵赖的物证（随身物品等） | 高（"物在≠人在"） | 微皱 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:72: | 3 | 看似铁证但有程序/外观漏洞（体貌吻合的遗体） | 中（"外观不能定论"） | 着急 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:73: | 4 | 权威技术证据（DNA/鉴定）但可质疑程序 | 中低（"样本污染，复检！"） | 憋屈峰值 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:74: | 5 | 多重证据合围（人证+记录+轨迹全吻合） | 低（"仍未见确凿死讯"） | 怒其不醒 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:75: | 6 | 不可推翻的专属铁证 + **主角亲历确证**（亲自验看专属特征） | 零 | 防线崩溃/闭环 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:77: **实例 A（《错位的母爱》·执念=母亲不信女儿已死）**：回合1旁人告知→回合2随身物品→回合3体貌吻合遗体→回合4DNA（要求复检）→回合5人证通话轨迹全合围→回合6亲自验看专属身体特征，防线瓦解。——恰好六档逐档走完。
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:78: **实例 B（《被造谣后我以身入局》·反向使用）**：反派施压同样按 1→5 走（当众控诉→编造细节引站队→抱假孩子索赔→伪造亲子鉴定），但主角在第 4 拍攻守转换，第 6 档换成**主角亮官方身份证明**反杀闭环。——证明阶梯双方可用。
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:80: **单元帽提醒**：两案例都是 6 回合≈20 集量级的**单元级**结构——这正是"一个矛盾只能烧一个单元"的证据；把它们硬拉 80 集不换矛盾，就是在写第 7、8、9 回合重复阶梯，观众必疲（参§二铁律 1）。
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:82: ---
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:84: ## 四、 反驳成本六档阶梯（自证方模板）
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:86: 主角每回合的反驳必须比上一回合付出更多或冒更大风险，**反驳话术禁止复读**（validate_episode 复读检测对应）：
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:88: | 档 | 反驳形态 | 代价 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:89: |---|---|---|
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:90: | 1 | 口头否认（"不可能"） | 零 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:91: | 2 | 质疑证据效力（"说明不了什么"） | 零，但开始得罪施压方 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:92: | 3 | 挑战权威程序（"样本污染，复检"） | 消耗人情/金钱 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:93: | 4 | 对抗体制/求助更高层（复检、找律师、公开对质） | 社会成本 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:94: | 5 | 赌上一切（当众立誓、押上财产/名分/自由） | 不可逆风险 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:95: | 6 | 无牌可打 → 崩溃 或 最后一搏（以身入局/反守为攻） | 剧情转折点 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:97: **增量铁律**：第 N 回合的反驳必须含 新信息/新行动/新代价 至少其一；只重复第 N-1 回合话术的回合直接作废重写。
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:99: ---
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:101: ## 五、 攻守转换（防疲劳阀；全剧挂单元B开局，单元内可小转换）
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:103: 一味挨打到第 4 回合观众就疲了。标准做法（实例 B 第 4 回合）：
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:105: ```text
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:106: 被动反驳 ×3 回合 → 【转换：主角改变策略】假意认下/以身入局/主动设局
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:107: → 反派误判得逞、变本加厉（施压方反成暴露方）
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:108: → 主角收集反证 → 闭环反杀
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:109: ```
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:111: - 单元A（被动憋屈期）：可以不大转换，但**代价必须见血**（卖房自证、当众下跪要说法），用自毁式执念加压；
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:112: - **全剧级攻守转换放在单元 B 开局**：A 单元反杀成功后，主角从"自证者"变"追债者"，主动查向幕后——这一转换本身就是 A/B 接缝的引擎；
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:113: - 单元内小转换（如§二·五 B 单元中段）按实例 B 打：转换点≈该单元第 4 回合，且转换瞬间必须可断章（付费墙对位见§二·五）。
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:115: ---
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:117: ## 六、 回合表输出格式（情绪流项目 /全剧大纲 必产：**每单元一张**）
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:119: ```text
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:120: 【情绪契约】：一句话（观众每集要续的那口气）
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:121: 【单元 A】执念=____ ｜对手=____ ｜闭环=____
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:122:   【回合 1】（第 1-3 集）：证据=档1 ____ ｜反驳=档1 ____ ｜回合尾断章：____
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:123:   【回合 2】（第 4-6 集）：证据=档2 ____ ｜反驳=档2 ____ ｜回合尾断章：____
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:124:   …（6 回合，总长 ≤25~30 集）
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:125:   【A 闭环+火种】（第 __ 集）：反杀兑现情绪 ｜但当场暴露 ____ → 单元B矛盾立项
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:126: 【单元 B】执念=____ ｜对手=____（A 的对手背后一层）｜打法=主动入局
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:127:   …同构 6 回合，证据/反驳阶梯可从档2起步（主角已会战）
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:128: 【单元 C】执念=____ ｜终极清算 ｜弧光封顶
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:129: ```
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:131: 与付费墙挂线：单元内墙断在"回合末尾+证据刚升档+反驳未出口"的缝上；二级墙断在 A/B 接缝"新矛盾露头"瞬间（详见 `hongguo-beat-sheet.md` §二）。
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:133: **长档项目（约 3 分钟/集）**：回合表填法不变，只把集区间按「1 长档集 ≈ 2 标准集」折算（同一回合跨的集数减半，如回合1 由 1-3 集变为 1-2 集）；单元硬帽同步折半为 10～15 长档集。长档一集内同时容纳施压拍与反驳拍，故单集正文必须写出"回合A ➔ 中点小钩 ➔ 回合B"三段（见 `hongguo-beat-sheet.md` §四）。
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:135: ---
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:137: ## 七、 下沉题材批量生成器（六档阶梯模板套用示范）
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:139: 任何"一方死活不认、另一方反复自证"的题材都能 10 分钟拉出 6 回合：
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:141: **身份错位**（执念：明明是男生，对方偏说是女生）：
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:142: 口头条约争执→体检单据被指造假→同性衣物在其房中发现→医院旧档案疑遭涂改→当事人当众自证反被解读→决定性生物证据落地。
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:144: **邻里噪音**（楼下非说你家吵）：
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:145: **注意：单一噪音指控最多烧 25～30 集，硬拉到 60 集即废稿（粉丝意见 2026-09-15）。** 60 集应拆三单元，情绪契约="让不信我的人亲耳听见真相"：A 单元（1-22）噪音构陷→六档阶梯→第22集示证翻案收小尾；B 单元（23-44）反查发现"被针对"另有利益动机（开发商逼迁/老徐收好处），新矛盾新对手换层；C 单元（45-60）真凶浮出：楼栋结构病害+物业隐瞒维修基金，从自证变成全楼维权。每单元内部各跑一张六档表。
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:147: **健身房退卡**（商家坚决不退）：
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:148: 合同条款扯皮→口头承诺录音→会员卡被暗停→市监投诉被"合规"驳回→集体受害者联署→监管现场检查一锤定音。
agent_runtime_profile/.claude/skills/short-drama-factory/references/emotion-flow-roundtrip.md:150: 生成口诀：**契约一句话 → 单元切两三块 → 每单元：执念一句话 → 证据升六档 → 反驳付六次代价 → 闭环留火种 → 换矛盾不换情绪**。
````

### `agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md`

Role: default input for applicable artifact/stage; internal examples remain illustrative. SHA-256: `59dabecf466044bc221007c0a8fe3552b372f06a5b33097bf09106f344c91b92`.

````text
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:1: # 剧本创作与制作交接契约
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:3: 这是项目内部创作规则，不是平台官方标准，不承诺商业表现。所有要求在同一次生成前及写作中落实；正文返回后直接保存，不自动机检、独立合规审核、精修、返修或重生成。独立审查或改稿仅在用户明确要求时执行。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:5: ## 一、事实与任务
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:7: 按工件类型使用相关材料。已交付正文直接发生的事件优先于台账摘要、本集规划和大纲；角色说法不自动等于事实。不同正文冲突时保留出处，不静默选最新版本。检索未命中不代表未发生。没有依据的来源、机构权限、道具去向保持未知，不临时造规则填空。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:9: 本集先承接前集未完成动作或危机；跳时跳场说明角色离开的理由。确定起始时间、地点、人物知情范围、伤势、钱款和关键持物。金额区分应付、实付、欠额与钱卡归属；日期、经过天数和集号分开。前集按钮、照片或录音交代结果或主动暂缓理由。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:11: ### 规划来源与创作展开边界
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:13: 生成新规划时，沿用已确认系列事实和用户目标，但不把本集旧规划、示例对白或旧分段预算当成必须复制的内容。正文只使用本次明确选定的一个规划版本；同会话的新规划通过 episode_plan_text 提供，未提供时才使用已入库规划。不能把任务里、磁盘上、草稿中的不同版本混合成一个计划。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:15: 固定的是世界观、人物身份动机、既定事件与成果、信息揭示边界；可展开的是合理阻碍、对白交锋、核实行动、选择依据和后果呈现。规划摘要和参考措辞不是逐字台词，粗略时间分配不授权用停顿或空镜填充。保持事实不等于压缩故事，扩展表达也不授权新增幕后机制、提前揭晓或改变历史正文。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:17: ### 事实层级与触发条件
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:19: 已确认的世界规则、前集实际事件和用户明确的剧情约束优先于规划中的建议对白、人物说法、表演修辞与粗略预算。规划不是新的事实授权来源：其中新增的禁令、权限、处罚、证据或因果若没有既定依据，不自动当成已成立设定继承。可以保留未知或人物不确定的看法，不用一句导师式台词把未定解释写成世界法则；不反向改写历史稿件。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:21: 对已有条件先分清主体、动作、对象、完成标准和后果。提出问题、得到回答、核实回答和完成登记是不同动作；禁止做某事与未能完成某事也不同。写本集行为与结果时保持原条件，不把“未询问”悄悄换成“未得到答案”，不把“未获许可”换成“没有登记”。同一事件若已满足或避开触发条件，不能为了兑现预定结尾仍让它按原条件受罚。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:23: 人物主动性不等于每段都必须完整执行正确流程。需要写失误时，可以在原有条件允许的位置安排尚未完成的尝试、注意力转移和有动机的选择；不能先让角色完成关键动作，又声称他没有做过。规划要求的结果与既定条件不相容时，保持既定条件与已知事实，不擅自升级规则或强行因果；本次写作可保留后果原因未知，不编造已证实结论。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:25: 语言指纹规定语气、措辞与节奏，服从当前对话意图、人物知情范围和问答对象。“先报数字”“常提规则”等人物偏好只在有叙事用途时使用，不要求每句强塞时间、编号或口头禅。看见一个东西、听见一项主张、角色认定某事和已证实某事分别处理。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:27: ## 二、规划与正文共用的质量要求
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:29: 以下八项是本项目对标优质短剧的内部写作要求，规划和正文共同使用，不冒称红果官方量化门槛。已有档位、题材、人物事实和用户简报优先；不能把打脸、身份暴涨或四步攻防机械套到所有题材。模板负责格式，本契约负责内容；其他材料中的最低行数、短句建议和拍数不能替代这里的质量要求。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:31: 1. **开场吸引力**：按第七节在真实正文中兑现异常或冲突及具体问题，不用坐下、摆物、环境介绍消耗开场。选型服从已确认事实，不提前揭露后半集答案。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:32: 2. **人物驱动**：每场明确人物当下目标、阻力和选择。主角主动询问、争取、核实或应对；违规、让步和误判有具体压力、信息局限或利益取舍，不能为触发剧情突然失去判断力。对手回避、阻拦和放行也有动机。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:33: 3. **对白推进**：对白承担追问、解释、举证、反驳、条件、让步和决定。每轮有效交换改变信息、关系或下一步行动；可有必要确认和沉默，但不连续用重复问答、短句口号或故作神秘代替推进。克制不等于少言，专业证据说清证明什么、不能证明什么。不要求每句台词都走完施压、反弹、刺探、反击。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:34: 4. **冲突升级**：长档按已选结构形成有区别的往返回合，后一回合增加阻力、代价或选择难度，不能只换人、重复电话或叠加异象。中段新信息必须改变后续选择，不能把一个来电或停笔拉成整段。悬疑可用核实、抵抗、被带偏形成往返，不强迫弱势角色无依据反杀。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:35: 5. **因果完整**：先建立条件和证据，再写人物判断、操作与后果。被打断后仍应体现人物为何中断原流程、为何不能立即恢复。未收到的信息不能当成已知，未报出的内容不能直接写入记录；引用证据有对象和证明范围。人物说法不自动等于事实。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:36: 6. **悬疑兑现**：本集实际完成一项任务或确认一项重要事实，取得可保留成果；下一问题由已兑现结果产生，不能始终用回避解释或延迟答案吊住观众。揭晓只在已授权的信息范围内，不随意撤销成果或临时造规则。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:37: 7. **有效体量**：篇幅由有效对白、事件变化和必要表演共同承担。较长档位增加有效交换和升级，不靠重复反应、空镜、慢语速或固定停顿填满。字数、对白行数和头部时长均不证明质量，不为达数新增无关剧情。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:38: 8. **表演可见**：动作提供可见证据、阻碍、选择和后果，与对白及声音并行。只保留改变信息、关系、位置或持物的动作，同目的微动作合并；不能反复看、停、抬眼而局面不变。写清主体、对象、接触、易手和起止状态，供下游安排镜头，不预写运镜。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:40: 对白驱动的长档必须由足量有效交流承载。先按目标时长扣除确实不能说话的独立操作、必要停顿及首尾余量，再用与机械分镜相同的阅读单位和项目语速安排对白量；伴随动作与对白并行，不能再扣一遍动作时间。默认中文每秒5个阅读单位，不能用较慢的旧参考减少对白。不要将固定字数范围视为足以支撑三分钟的承诺。例如180秒中若只有20秒必须独立留白，其余160秒按默认语速对应约800个阅读单位的对白；这是预算算法示例，不是红果官方字数门槛，也不要求每个题材固定800字。人物克制仍要表达完整意思，不以全员四五字短句代替论证。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:42: ### 长档体量与表演展开
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:44: 实拍长档（165～195 秒）以 820～1400 字正文作为本项目内部起始参考；计对白内容、△动作内容与断章画面，不计人物名、表演括注、场景/人物/道具声明、头部字段、标记、空白和标点，重复的断章描述不重复充量。它不是平台官方规范、硬下限或时长证明；已有项目明确规格和用户要求优先。该正文范围不构成字数上限或完成标准，不能因落入范围就停止展开必要对白。对白量按本节时间预算计算，动作描写和断章描述不能抵充对白时长。漫剧沿用自身档位，不随实拍长档扩量。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:46: 规划把体量落实在两个有区别的往返回合及中段改变选择的小钩里：每回合写清试探、针对性回应、人物据此调整和可见结果，不只列两件事。正文在已确认事件内展开，让合规、让步或失败有足够的交流和行动承接，不增加新剧情、规则、线索或揭示填字数。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:48: 连续规则说明或信息对白中，让人物边听边完成与当前目标有关的操作，呈现接受、质疑、核实或被打断的结果，动作与对白可并行。关键选择前后写出依据与后果，独处段通过已有对象上的核实和处置推进。动作承担证据、阻力或选择，按戏剧需要穿插，不机械规定每2～4句插一行，也不靠摸纸边、悬手、缩手等同义微动作补量。保留悬疑留白和克制表演，同时写全理解人物选择所必需的交流。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:50: ### 同一次写作中的执行方式
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:52: 规划先按实际事件展开回合，再分配时间，不先画满时间表再给每格填一句梗概。每个主要段落明确：人物要取得什么、对方或环境怎样阻拦、人物先尝试什么、收到哪项回应后改变做法、最终取得什么或付出什么。把这些写在原有规划的事件与台词要点内，不另增用户步骤、评分表或报告。较长段落须有足以承载时间的交换与变化，单一来电、等待或抬眼不扩写成整段。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:54: 正文从一个具体意图开始写对白：一方追问、提出条件或采取行动，另一方针对该对象回应；人物再用新证据、替代办法或让步推进。被拒绝后没有新依据，不重复同一个问题；回答必须承接实际问出的内容。沉默可以改变关系，但不能连续用含糊话回避本来需要交代的因果。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:56: 人物犯错或让步时写清他原本想守住什么，再写已有压力、误判或任务冲突使他改变选择；尝试可以在完成关键动作前被打断，不强制先完整执行正确流程。仅有一句“先别问”不等于完成施压；正文要呈现他为何接受、此刻追求什么、因此忽略了什么。不能为了触发反噬让角色忘掉刚被强调的流程，也不为补动机另造幕后能力或制度。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:58: 写关键操作时同时建立前提与对象：接听是否结束、回放针对哪段录音、登记内容从何得知、当前证据证明什么。必要转换用简短动作或对白表达，不能让接听、挂断、回放等不同状态无依据跳转；也不为交代设备而写无关技术说明。人物的判断只能推进到现有证据支持的结论，不能把不同编号、传闻或相似外观直接说成已经证实的替换事实。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:60: 发现异象后，让人物以一个有目的的核实、抵抗或补救尝试检验当前判断，再由结果推动下一行动。异象数量不能替代主角行动；每增加一项表现都要改变判断或选择，而非只让她再看、再僵住一次。长线谜底可以保留，但本集已安排的任务和证据须有实际兑现。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:62: 对白预算不足时，在已确认事件与揭示边界内展开双方的立场、依据、针对性反驳、交换条件、核实、让步与选择后果，让每轮获得新信息或改变关系；不把一句拒绝反复问答，不为凑字增加无关剧情。有效内容不足时，在已确认事实内展开缺失的回应、选择和验证，削减重复解释与无目的微动作；不得把空白预算交给慢动作、停顿、重复异象或下游分镜填充。保持原文事件与揭示边界，不修改历史成稿。以上组织直接体现在本次输出中，不输出推敲过程，不另开生成后的检查、改稿或重生成调用。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:64: ### 正反例：把要求写成可执行的戏
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:66: 以下均为虚构教学片段，不是当前项目设定或备选剧情。只迁移写法；示例的道具、权限、人物、机制、数字和后果不能带入项目。每例“已知”是演示成立的前提，真实写作必须从项目已有事实取得相应依据；没有依据不能借示例补造。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:68: #### 1. 开场：冲突直接发生，背景随行动交代
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:70: 已知：职场争议戏，主角有两版合同，签名页对应的正文不同。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:72: 反例：先写她走进办公室、放包、倒水、看合同，再说“合同有问题”。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:74: 正例：
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:75: > △ 她将两版合同并排推到主管面前，签名页对齐，正文条款却不同。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:76: > 她：这是我签的。这份是谁换的？
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:77: > 主管伸手拿走其中一份：先开会，散会再说。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:78: > △ 她按住文件，没有松手。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:80: 体现：先有可见争议，再有追问和阻拦；不是用一句“气氛紧张”当钩子，也不靠大段解释来历。示例不规定几秒内必须说完全部台词。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:82: #### 2. 有效交锋：拒绝之后带着新依据推进
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:84: 已知：主角要查本人签收记录，对方以无权限拒绝；本人签名已在项目中建立。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:86: 反例：“给我看。”“不能看。”“为什么？”“就是不能。”“让我看一下。”
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:88: 正例：
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:89: > 主角：我要核对我的签收记录。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:90: > 值班员：内部记录，不给外人看。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:91: > 主角指向单据：签收人是我。我不看别人的，只核这一个编号。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:92: > 值班员：那你把原件拿出来。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:93: > 主角：原件在你手里。你不出示，我就不能确认这次签收。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:95: 体现：每轮改变对象、条件或选择；不是把同一句请求换词重复。权限和处理后果须已有事实支持，不把示例当通用制度。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:97: #### 3. 犯错诱因：尝试正确做法，再因具体判断改选
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:99: 已知：设备维修戏，主角必须先保存日志再重启；项目已建立故障正在持续写入大量记录，另有完整性未知的缓存可供后续核实。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:101: 反例：同事说“先别保存，快重启”，主角立刻照做，日志丢失。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:103: 正例：
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:104: > 主角点开导出：先留日志。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:105: > 同事指着仍在增长的记录：等全部导完，刚才那段会不会被覆盖？
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:106: > 主角改选故障时间段：只留这两分钟。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:107: > △ 导出进度没有前进，计数仍在增加。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:108: > 主角取消导出：先停机，我从缓存找。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:110: 体现：观众看见他努力保住目标、理解有限，并作出有理由但可能错误的取舍。后续是否丢失、能否找回由项目既定结果决定；真实项目没有建立缓存来源时不能照搬，更不能断言必可恢复。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:112: #### 4. 问答衔接：当前回答必须有当前问题
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:114: 反例：
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:115: > 甲：你看到谁进库房？
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:116: > 乙：十点二十。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:118: 正例一：
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:119: > 甲：你看到谁进库房？
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:120: > 乙：没看清脸，只看见他推着空车。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:121: > 甲：几点？
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:122: > 乙：十点二十。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:124: 正例二（已有事实不允许新增目击信息时）：
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:125: > 甲：你几点到库房？
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:126: > 乙：十点二十。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:128: 体现：补齐或改写提问来保留已知信息，不用新增目击事实强接答案。后续改稿若删问句，不能孤立保留其答案。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:130: #### 5. 操作与证据：先建立来源，不跳状态、不越界推理
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:132: 已知：刚结束一通已录音电话，主角准备核对末句。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:134: 反例：对方还在说话，下一行直接写“她回放，确认有人替换了录音”。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:136: 正例：
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:137: > △ 对方挂断，通话计时停止。她选中刚结束的记录，回放末句。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:138: > △ 扬声器里的内容与她刚听到的不同。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:139: > 她：我听到的不是这一句。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:140: > △ 她记下该条记录的编号，准备找另一份已有记录核对。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:142: 体现：结束接听、选定对象、回放、发现差异、保留证据依次成立。差异不直接证明谁改了、怎样改了；没有第二份记录时只保留待核实，不能凭空生成证据。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:144: #### 6. 异常后的主角行动：每次核实改变下一选择
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:146: 已知：两份已有签收单显示同一货物在不同地点签收；收货人身份未知。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:148: 反例：“怎么回事？”她看单据、看门、再次低头，发现第二个怪现象，又惊住。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:150: 正例：
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:151: > 主角先对齐单据编号：不是两批，是同一批。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:152: > △ 她查看两处签收时间，随后拨给已登记的送货人。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:153: > 主角：你先别说地址。签收时对方拿了什么凭证？
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:155: 体现：从排除“两批货”这个普通解释，推进到核实收货资格。回应必须来自已有或本集允许建立的事实；不自动追加第三张怪单据、陌生人或新能力。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:157: #### 7. 长档升级：增加阻碍与选择，不增加重复气氛
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:159: 已知：角色需要核对一项记录，项目已安排“取得记录，但来源可靠性受到质疑”的转折。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:161: 反例：给“等待电话接通、对方说一句话、人物停笔”安排很长时间，靠沉默和多次看表填满。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:163: 正例（示例另假设纸质记录和电子记录均已建立）：
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:164: > 主角：我只核这一笔。其余记录你遮住。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:165: > △ 对方盖住无关条目，把纸质签收簿转向他。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:166: > 主角：编号对了，签收时间为什么比电子记录早？
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:167: > 对方：我能给你看，不能替两份记录解释。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:168: > △ 主角停下原先的确认动作，保留两处时间差异。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:169: > 主角：那我现在只能确认记录不一致，不能确认货到了。我去问当班的人。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:171: 体现：先争取到有限查看，再遇到可靠性问题，最后改变判断和行动。扩展长档应把这种取得、受阻和改选写充分，不是将同一通电话或拒绝写两遍。真实项目没有两份记录或当班人线索时，不照搬核实渠道，也不靠新增渠道硬凑时长。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:173: #### 8. 本集兑现与断章：给一个答案，再抬出新问题
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:175: 已知：本集目标是确认包裹是否交给本人；已知签名可与本人其他签收记录比对，签名差异本身不足以认定冒领者。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:177: 反例：到结尾仍说“这个包裹不简单”，人物反复问“到底怎么回事”，没有取得任何结果。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:179: 正例（示例假设投递照片已经存在）：
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:180: > 主角对着电话：这张签收单，是你签的吗？
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:181: > 收件人：不是。那天我根本没收到包裹。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:182: > △ 主角把这通回答与签收记录对应保存。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:183: > 同伴：有人冒领？
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:184: > 主角：还不能这么说。先核对签收时间和人。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:185: > △ 他重新打开已有的投递照片，准备与收件人核对。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:187: 体现：本集得到一项明确回答并保留依据，下一步追查因此成立。本人否认不是已经证明盗窃，长线保密也不等于本集什么都不回答。照片未在项目中建立时不能凭空加入，实际断章须使用本集已有物证承载具体问题。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:189: #### 9. 触发条件：动作完成标准不能偷换
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:191: 已知：仓库规定“未经授权开柜才触发警报”，项目已明确口头批准属于有效授权。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:193: 反例：管理员已说“可以开”，主角照做；随后作者以“没登记批准”为由让同一未授权警报触发。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:195: 正例：
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:196: > 主角伸手去拿钥匙：那我先开柜？
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:197: > 管理员：先等授权回复。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:198: > △ 项目中已建立的紧急任务催促主角，他看向仍无回复的终端。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:199: > 主角收回等待的手，拿起钥匙：我先处理，后果我担。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:200: > △ 他未经授权开柜，警报触发。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:202: 体现：有目标、等待与选择，但没有先取得授权；后果与原条件一致。真实项目若已授权，就不能照样写未授权处罚，必须保留该事实；示例不授权添加终端、任务或新处罚。询问未发生、询问未获回答、回答未核实也须分别处理，不能用其中一个替换另一个。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:204: #### 10. 人物语言指纹：风格不改变回应对象
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:206: 已知：人物习惯先说数字，当前对方在问箱子是否已锁，人物刚确认锁扣已合。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:208: 反例：
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:209: > 甲：箱子锁了吗？
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:210: > 乙：九点四十。门口有两个人。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:212: 正例：
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:213: > 甲：箱子锁了吗？
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:214: > 乙：锁了。我九点四十确认过锁扣。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:216: 体现：先回答锁的状态，数字仅在已有事实且对当前判断有用时补充；没有时间依据就只答状态。风格不授权答非所问或新增时间事实，不能把人物圣经中的偏好当作逐句格式。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:218: #### 11. 人物说法与规划建议：不自动升级成制度事实
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:220: 已知：前文仅建立“某房间暂不对外开放”，并未建立门禁处罚机制。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:222: 反例：规划写“负责人说，第二次敲门就会失去资格”；正文把它作为既定世界规则，并据此执行惩罚。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:224: 正例：
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:225: > 主角：今天还能申请进去吗？
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:226: > 负责人挡在门前：今天不开放。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:227: > 主角：那我向谁确认开放时间？
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:229: 体现：沿用确有依据的限制，展开争取和阻力，不为神秘感另造次数、权限或处罚。若用户已确认负责人在说谎，按人物说法呈现，不把谎言自动当作规则；未确认时也不能擅自认定他撒谎。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:231: ## 三、证据、交易与成果
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:233: 证据明确来源、对象、时间及证明范围；签名不直接证明犯罪或作者身份，专业问答不直接证明物权。每项交换说明谁给什么、换什么、何时生效及拒绝后果。入场、请柬、座次、背书分别处理，条件变化有触发原因，断章不另造入场方法。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:235: 本集取得一项实际成果，并使下一步选择发生变化。成果不能用新造制度随意撤销。缺页明确影响哪件事，拿回残缺日志仍有用途。主角接受任务有交换目标和可保留成果，对手放行、归还、直播或暴露信息有自身动机。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:237: 近期阻碍和断章换机制，不反复窗口红字、署名被抢、按钮停住。新悬念建立在本集兑现后的新后果上，不靠延迟既有答案。非必要线索和旁支不占整场。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:239: ## 四、专业与制度因果
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:241: 专业陈述约束后续操作，材料、工序、耗时与验证目标一致。承诺不漏就有对应验证；不能说需阴干三天又让同工艺十五分钟投入使用。不同方法先明确区别。未经核实的专业细节保持简化，不创造精确技术结论。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:243: 机构行为区分行为人、权限、依据和处理状态。实名身份不公开不是匿名，举报受理不等于处罚，修复技能、资格证明与活动准入不混同。医疗缴费、退费、领药、停药分别建立因果。既有情节出现过某程序，不代表程序权限已经可信。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:245: ## 五、制作交接
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:247: 格式遵守 `templates/episode-format.md`。稳定资产全局声明一次，各场只描述变化。声音使用稳定说话人的对白行，设备内声音标注画外与来源，不能埋在动作句里。正文换场点名地点，动作前后持物、双手占用、损坏、伤势及服装承接。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:249: 容器与物件尺寸、开关和取放路径可实现；物件转手、落地拾起、收纳及重新包扎有必要依据。关键文字用对白说明并明确所属单据，制作层可安排插镜或后期文字。源稿提供剧情事实和表演依据，下游负责景别、剪辑与视频提示词，不补写剧情或改变对白。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:251: ## 六、体量与风险
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:253: 生成前按项目篇幅给各场分配对白、并行动作与必要独立操作预算。头部时长是制作预算，不是已验证成片时长；不能靠平均切镜、下游补戏或拉长停顿掩盖内容不足。当前机检规格是体量参考，不是行数指标或质量证明。合规结合行为、语境与后果，避免直观血腥与持续伤害；替换词不能代替风险判断或改变谁做了什么。内部策略不冒称平台审核结论。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:255: ## 七、前三秒钩子在写作时兑现
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:257: 单集规划与正文使用 `golden-3s-hook-library.md` 的40个分时示例。规划从已有事实比较适配候选，保留主选 ID、简短事实依据与排除理由；正文沿用已确认选择，不临时另造异常、身份、制度或对白。规则怪谈优先比较该类示例，不硬套羞辱或身份暴涨。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:259: 正文前几个 beat 就承载钩子，不先写人物坐下、摆笔、整理设备等准备动作。首帧只需给出已成立状态，冲突或异常须在0—3秒内可见或可听，并留下与本集主线有关的具体问题；需要观众读一整页、听完背景或等角色走到道具前才懂的方案不采用。一个触发配一个结果，不能靠堆多个异象增加强度，不把后半集首次发现或结尾答案搬到开场。
agent_runtime_profile/.claude/skills/short-drama-factory/references/generation-contract.md:261: 按模板输出 `【开场节拍】`，明确正文开头连续 B1…Bn 的开始和结束时间，允许静态首帧与对白并行，但不能把实际走动、布置等动作假写成静态状态，也不能压缩正常语速。最后一个开场 beat 在3秒内完成；后续纠正、解释、入场从已兑现的钩子之后承接。这里只在同次写作中安排，不新增写后评分、自动改稿或重生成调用。格式与时间由制作链消费，不能只在头部口头声称已有钩子。
````

### `agent_runtime_profile/.claude/skills/short-drama-factory/references/genre-map.md`

Role: supporting reference; automatic default inclusion not established. SHA-256: `6f40fd4a44b029bab498ede453aad2227f9a2eab5b782ebf505e1d742ccd99ce`.

````text
agent_runtime_profile/.claude/skills/short-drama-factory/references/genre-map.md:1: # 短剧赛道题材全图（Genre Map · 男频/女频/中性 12+ 赛道）
agent_runtime_profile/.claude/skills/short-drama-factory/references/genre-map.md:3: > v3.0 扩容：v2.0 仅 4 条赛道。本图为 `/立项大纲` Step 0 的赛道锚定权威，每条含：底层心理、情绪契约与单元执念模板（情绪流用）、标准爽点密度、代表套路链。立项单四件套之"执念一句话"= **单元A 执念**，全剧锚另填"情绪契约一句话"。
agent_runtime_profile/.claude/skills/short-drama-factory/references/genre-map.md:5: ---
agent_runtime_profile/.claude/skills/short-drama-factory/references/genre-map.md:7: ## 一、 男频（核心情绪：尊严翻盘、碾压、护短、补偿）
agent_runtime_profile/.claude/skills/short-drama-factory/references/genre-map.md:9: | 赛道 | 底层心理 | 一句话执念模板 | 爽点密度 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/genre-map.md:10: |---|---|---|---|
agent_runtime_profile/.claude/skills/short-drama-factory/references/genre-map.md:11: | 战神/龙王归来 | 权力补偿 | 他不信/不跪：你们口中废物真是你们的王 | 每集1小爽(打脸)，每回合1大爽(跪拜) |
agent_runtime_profile/.claude/skills/short-drama-factory/references/genre-map.md:12: | 万亿神豪 | 金钱跃迁 | 不认：你买得起的东西我买不起？ | 消费碾压连击，付费墙断在"亮卡前一瞬" |
agent_runtime_profile/.claude/skills/short-drama-factory/references/genre-map.md:13: | 赘婿隐忍 | 尊严延迟兑现 | 不服：今天你们踩我，明天我踩你们全家 | 憋屈:释放≈3:1，中点前密集憋屈 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/genre-map.md:14: | 出狱/归乡复仇 | 因果清算 | 不认：我坐的牢你们忘了？ | 每出一个旧敌=一档证据 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/genre-map.md:15: | 逆袭打脸（职场/鉴宝/医术） | 专业碾压 | 不信：你这行我玩剩下的 | 每集1个专业名场面 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/genre-map.md:16: | 规则怪谈（男频向） | 智斗掌控 | **剧情流**：不遵守就死，遵守到最后一格赢 | 每3集揭一条规则，规则=武器 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/genre-map.md:18: ## 二、 女频（核心情绪：解恨、代偿、被爱证明、手撕伪善）
agent_runtime_profile/.claude/skills/short-drama-factory/references/genre-map.md:20: | 赛道 | 底层心理 | 执念模板 | 爽点密度 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/genre-map.md:21: |---|---|---|---|
agent_runtime_profile/.claude/skills/short-drama-factory/references/genre-map.md:22: | 重生虐渣 | 重来掌控 | 不饶：上一世的账这一世一笔一笔收 | 每集撕一层伪装 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/genre-map.md:23: | 真假千金 | 身份正名 | 不认：我血里的身份轮不到你们盖章 | 掉马节奏：三档掉马（小圈层→家族→天下） |
agent_runtime_profile/.claude/skills/short-drama-factory/references/genre-map.md:24: | 带球跑/追妻火葬场 | 高傲者低头 | 不给：当年你爱答不理 | 男频结构反转：施压方=男主，观众爽点是"他跪" |
agent_runtime_profile/.claude/skills/short-drama-factory/references/genre-map.md:25: | 大女主复仇/事业线 | 能力自证 | 不让：位置是我拿命换的 | 商战/技艺回合化，每回合赢一单 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/genre-map.md:26: | 手撕婆媳/绿茶 | 清算伪善 | 忍够：你们作的每个谣我都记着 | 反灌输：谣言档档升级，反击集集见效 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/genre-map.md:27: | 极致虐恋先虐后甜 | 情感确认 | 不信：他说的爱是有期限的骗局 | 付费墙断在"误会证据档4" |
agent_runtime_profile/.claude/skills/short-drama-factory/references/genre-map.md:29: ## 三、 中性/合家欢
agent_runtime_profile/.claude/skills/short-drama-factory/references/genre-map.md:31: | 赛道 | 底层心理 | 执念模板 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/genre-map.md:32: |---|---|---|
agent_runtime_profile/.claude/skills/short-drama-factory/references/genre-map.md:33: | 萌宝神助攻 | 亲情+爽感 | 不认：我爸不认识我，我认识我爸 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/genre-map.md:34: | 中老年/家庭伦理（下沉市场） | 公道回报 | 不甘：我养大的孩子不认我 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/genre-map.md:35: | 悬疑脑洞 | 解谜 | **剧情流**：不闭环不罢休 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/genre-map.md:36: | 年代/逆袭 | 时代补偿 | 不信：这个时代亏欠我的我亲手拿回 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/genre-map.md:38: ---
agent_runtime_profile/.claude/skills/short-drama-factory/references/genre-map.md:40: ## 四、 赛道×流派速查
agent_runtime_profile/.claude/skills/short-drama-factory/references/genre-map.md:42: - 情绪流主场：男频前 5、女频全部、萌宝、家庭伦理、年代 → 走 `emotion-flow-roundtrip.md`；
agent_runtime_profile/.claude/skills/short-drama-factory/references/genre-map.md:43: - 剧情流主场：规则怪谈、悬疑脑洞、部分智斗职场 → 走 `hongguo-beat-sheet.md` §四；
agent_runtime_profile/.claude/skills/short-drama-factory/references/genre-map.md:44: - 立项单必须写：`赛道=__ ｜流派=__ ｜执念一句话=__ ｜爽点密度=__`，四项缺一不进 Step 1。
````

### `agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md`

Role: default input for applicable artifact/stage; internal examples remain illustrative. SHA-256: `31bae5a3c49ad3270188da6337b65ebee81905dd967b8748df6aacc82ddad38a`.

````text
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:1: # 前三秒钩子：适配规则与40个分时示例
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:3: 这是内部创作案例库。示例是机制参考，不是平台统计、成功案例证明或流量承诺。目标是首帧可读、三秒内出现可感知的不对劲、威胁或关系变化，并留下一个与本集主线有关的问题。吸引力仍需真实成片与观众反馈判断。
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:5: ## 生成前如何选择
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:7: 先从本集事实列出当前危机、触发动作、可见后果、已登记人物/道具，以及不能提前揭示的答案。对照下表至少比较三个有依据的候选，按事实适配、三秒可读、与主线因果连接、制作可行性选一个；分集规划仅保留简短适配结论，不输出推理过程。没有足够适配候选时说明限制，不为凑三个增加事件。正文生成沿用已确认选择，不能临时换成另一套规则。
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:9: | 当前剧情条件 | 优先机制 | 不适配时排除 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:10: | --- | --- | --- |
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:11: | 规则怪谈，操作或言语触发设备异常 | H01、H03、H04、H07、H09 | 原文没有对应触发关系；异常只是普通设备故障，观众看不出差别 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:12: | 悬疑调查，现有证据出现矛盾 | H05、H06、H08、H10、H13 | 必须读长段文字；提前泄露本集最后答案 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:13: | 密闭空间、被跟踪或身份冒用 | H02、H11、H12、H14、H15、H16 | 原文没有异象、跟踪者或权限，不凭空造一个 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:14: | 家庭、婚恋或职场关系破裂 | H17—H22 | 只有辱骂，没有具体关系或损失变化 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:15: | 身份、权力或交易反转 | H23—H28 | 要靠旁白解释身份；凭空增加权威或财产 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:16: | 即时危机与两难选择 | H29—H34 | 靠无依据伤害、事故或倒计时制造刺激 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:17: | 轻喜剧、误会、日常失控 | H35—H40 | 破坏本集基调或提前把危机变成笑话 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:19: 正文首批 beat 就是选定钩子。角色已在工位、物品已在桌面等起始状态放进声明或首帧静态锚点，不先安排坐下、整理衣服、摆笔、走近、抬头等耗时铺垫。钩子不能只存在于头部说明。
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:21: ## 分时案例
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:23: 表中时间是创作安排示例，不是模型能力档位。已有异常、人物关系、物证与对白才可使用；将示例套到项目时保持本集事实。每例只用一个主要触发和一个短结果，不叠加三四个反转。
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:25: ### 悬疑与规则怪谈（H01—H16）
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:27: | ID / 机制 | 0—1秒：已在发生什么 | 1—3秒：可见或可听的变化 | 观众要追问什么 / 适用前提 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:28: | --- | --- | --- | --- |
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:29: | H01 错词联动 | 从报时或规定短句直接开口，异常设备同框可辨 | 错词落下，设备立即做一次明显不合常理的变化 | 为什么说错一个词就触发它？原文须有因果；适合电台、口令、值班规则 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:30: | H02 镜像不同步 | 人物已停住，镜中倒影尚在移动 | 本人不动，倒影独自转头 | 镜中是谁？原文须允许镜像异象，不能跨题材硬加 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:31: | H03 自己的录音 | 手指已按下回放，不先拍寻找设备 | 设备传出本人尚未说过的一句短话，人物停口 | 谁录的？只适合本集已允许该录音，不挪用后半集首次发现 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:32: | H04 禁令与即时回应 | 手已停在禁止触碰的按钮前，禁令短而清晰 | 人物尚未触碰，按钮自己按下或应答 | 谁替他做了？原文须有自主动作，不临时造规则 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:33: | H05 缺席者出现在物证 | 合照或监控中已出现一个应缺席的人 | 现实中的空座与画面中的人形成直接对照 | 他什么时候来的？前文须建立缺席或空座 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:34: | H06 记录先于行为 | 登记页已打开，显示一条极短的完成记录 | 人物尚未执行对应动作，手停在记录旁 | 是谁提前登记？准确文字须短且可制作 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:35: | H07 正常走时被打断 | 钟面可辨，秒针正常迈过一格 | 秒针反跳、错位或停在不可能的位置，机械声突出 | 这里的时间出了什么事？只用原文已规定的异常 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:36: | H08 同一物证两个版本 | 两份单据的同一关键位置已并列 | 一个日期、签名或金额明显互斥 | 哪份是真的？不能塞整页供观众阅读 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:37: | H09 电话与现场同步 | 电话里出现一个短声，现场同一物件在画面内 | 现实中的物件立即响应，人物意识到关联 | 来电者在哪里？原文须有同步，不借此新增监控能力 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:38: | H10 已封存物被使用 | 封条完整、物件已在眼前 | 装置却显示刚被启用的明确迹象 | 谁绕过封存？不能用含糊红灯代替可理解证据 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:39: | H11 门外声音与门内人 | 门内人物清楚入镜，门外叫声已响起 | 门外传来同一个人的声音，门内人并未开口 | 门外是谁？声音身份需已有依据 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:40: | H12 脚步没有主人 | 人物停步，走廊余下空间可见 | 脚步声继续逼近，画面没有第二个人 | 声音从哪来？保持来源未知，不凭空显出怪物 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:41: | H13 时间戳矛盾 | 人物与屏幕时间同框，短数字可读 | 记录显示一个尚未到来的时刻或相斥日期 | 记录来自何时？世界观须支持，非真实业务常识结论 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:42: | H14 身份被抢先使用 | 本人刚到门口，门禁短句已可读 | 门禁提示本人已在内部，人物停在外面 | 里面是谁？身份识别规则须在故事中成立 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:43: | H15 有人提前知道动作 | 人物已面对电话或对讲机 | 对方先说出他接下来正要做的一件小事 | 对方怎么看见的？不能添加原文没有的预知能力 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:44: | H16 消失处仍有痕迹 | 人物正盯着一个空位或空架 | 声音、温度反应或压痕证明那里刚有东西 | 它去了哪里？痕迹须具体可拍，不能只写恐惧表情 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:46: ### 情感与关系（H17—H22）
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:48: | ID / 机制 | 0—1秒 | 1—3秒 | 问题 / 前提 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:49: | --- | --- | --- | --- |
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:50: | H17 物件易主 | 主角认得的戒指、手链或钥匙已在另一人手里 | 熟悉的人替对方戴好或收走 | 他们是什么关系？物件归属须先有事实依据 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:51: | H18 公开划清关系 | 主角已站在关系现场，对方直接开口 | 对方一句短话否认关系，周围反应可见 | 他为什么否认？不靠长篇背景说明 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:52: | H19 救急交换被改条件 | 救急所需的钱或文件已近在手边 | 对方收回，提出一个明确且难接受的条件 | 主角会答应吗？条件与对手动机成立 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:53: | H20 最亲近的人替对手作证 | 两方已对峙，证人就在中间 | 证人站向对方并说一句具体证词 | 为什么背叛？不把一句指控当已证实事实 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:54: | H21 欢迎变驱逐 | 主角持邀请物已在门口 | 邀请被收走，熟悉的人关上入口 | 谁改变了条件？门和权限保持已设定规则 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:55: | H22 交付对象错位 | 主角递出的物品正被接走 | 收件人叫出另一个名字或转交给意外对象 | 这东西到底给谁？不靠重名混乱凑反转 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:57: ### 身份、权力与交易（H23—H28）
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:59: | ID / 机制 | 0—1秒 | 1—3秒 | 问题 / 前提 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:60: | --- | --- | --- | --- |
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:61: | H23 命令被更高权限打断 | 一方的命令已在执行 | 已建立的权威到场，短句叫停 | 谁掌握真正权力？不得临时发明机构权限 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:62: | H24 赶走的人被迎入 | 主角已被挡在入口 | 有权限的人越过拦阻者迎接他 | 他是什么身份？不是无铺垫万人跪拜 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:63: | H25 签字前发现代价 | 笔已停在签名处，关键条款可辨 | 主角指出一项具体损失或交换条件 | 签还是不签？条款要短，专业效果不夸大 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:64: | H26 付款对象反转 | 收款界面或现金交付已开始 | 收款方出乎在场人预期 | 为什么付给他？钱款来源与归属须明确 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:65: | H27 被轻视者掌握入口 | 对手正在拒绝一个请求 | 门、文件或流程只对被轻视者回应 | 为什么只有他能办？不能虚构系统万能权限 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:66: | H28 交易物不完整 | 双方已准备交接 | 打开的容器缺少最关键部分 | 谁扣下了它？尺寸与取放结构真实可用 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:68: ### 即时危机与选择（H29—H34）
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:70: | ID / 机制 | 0—1秒 | 1—3秒 | 问题 / 前提 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:71: | --- | --- | --- | --- |
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:72: | H29 即将失去的支点 | 主角已经抓住松动的扶手或绳索 | 支点再松一截，退路可见 | 怎么脱险？不用直观伤害延长刺激 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:73: | H30 两个目标只能保一个 | 两件重要物或两条出口同时可见 | 一边关闭，人物必须作出选择 | 他先救哪一个？代价来自本集已建立目标 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:74: | H31 最后机会被拿走 | 主角手已接近出口、车票或证据 | 对手先一步拿走或锁住 | 他如何拿回来？不突然增加超能力 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:75: | H32 求救被熟人中断 | 求救已经接通 | 熟人伸手按断，给出一句短而具体的理由 | 他是保护还是阻止？动机须能在本集兑现 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:76: | H33 计划被现场事实推翻 | 主角已按计划准备行动 | 目标位置出现不该出现的人或物 | 计划哪里泄露了？不新增无依据的事故 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:77: | H34 近在眼前却不能碰 | 主角所需物已在眼前 | 一个具体限制阻止触碰，损失正在发生 | 如何绕过限制？限制须来自原文，不临时造制度 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:79: ### 轻喜剧与误会（H35—H40）
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:81: | ID / 机制 | 0—1秒 | 1—3秒 | 问题 / 前提 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:82: | --- | --- | --- | --- |
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:83: | H35 强势宣言立即失效 | 人物已说出一句自信短话 | 眼前事实立刻拆台 | 他怎么圆回来？不让后果破坏人物基本能力 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:84: | H36 想藏的物件被亮出 | 人物正把某件物品遮住 | 旁人误操作让它显露 | 被谁看见了？暴露物必须属于原剧情 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:85: | H37 认错对象 | 人物已把一句话说给错误对象 | 真正对象从旁边回应 | 怎么解释？视觉上让观众先看懂认错 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:86: | H38 正式场合闯入私事 | 会议、仪式或面试已经开始 | 已设定的私人物件或称呼突然打断 | 身份会暴露吗？不能临时编怀孕、亲属等事实 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:87: | H39 交换结果拿反 | 两人已经各拿一件物 | 打开后发现内容对调 | 谁会先发现？物件外观与交换路径可解释 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:88: | H40 逃避反而撞上 | 人物已躲在选定位置 | 想躲的人恰好面对他 | 怎么脱身？不先花三秒走路或找藏身处 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:90: ## 规划与正文的交接
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:92: 分集规划输出简短选型表：主选 ID、最接近的替代 ID、适配的原文事实、排除理由、首帧信息、三秒内的结果、继续看的具体问题、不能提前揭示的后半集答案。没有事实支持的候选直接排除，不强行打分排名。
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:94: 正文 `【黄金前3秒钩子】` 写主选 ID 与实际触发/结果，不只写「悬疑型」。用 `【开场节拍】` 将开头连续的 B1、B2…（只数 △动作行与对白行）排到0—3秒，格式见模板。对白时长使用正常语速，不能用压缩读字完成预算；允许首帧静态状态与开场对白同时开始。起身、摆物、解释设备等不承担钩子的内容后移或省去，不能把结尾揭晓提前冒充开场。
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:96: ## 《零点整》的适配示范
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:98: 原文已有「报时把本台读成本站 → 秒针错位」因果，主选 H01；H07 可作为视觉手段，不能另加第二种异常。H03 自己声音回放属于本集后半段发现，应排除作开场；H06 红字记录同样保留到后半段。这样保住剧情的信息阶梯。
agent_runtime_profile/.claude/skills/short-drama-factory/references/golden-3s-hook-library.md:100: 首帧直接是正在报时的沈砚与可辨的00:00挂钟，笔与记录本已摆好；对白从0秒开始。错词触发只一次清楚的跳针和机械声，三秒内留下「这次口误触发了什么」的问题。纠正、本台重读、老周入场及规则解释放在之后。此方案是后续创作依据，不授权覆盖已有源稿。
````

### `agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md`

Role: default input for applicable artifact/stage; internal examples remain illustrative. SHA-256: `00ab92382b0f055a89ffca4a6b531ba8053b1c19ff7cd275c585159b0016cbfb`.

````text
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:1: # 红果/抖音 全剧架构、节奏曲线与付费卡点排布（标准 60/80/100 集 · 长档 30/40/50 集）
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:3: > ★权威（v3.0 扩容）：v2.0 只有 80 集单模板；v3.0 扩为 60/80/100 三档变体，并新增"情绪契约+单元链+每单元一张往返回合表"挂线（情绪流项目专用，详见 `emotion-flow-roundtrip.md`）与漫剧/竖屏动画适配位。
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:4: >
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:5: > **v3.2（2026-09-17 升级）**：新增**长档（约 3 分钟）**篇幅制式——单集 165～195 秒、一集装双往返回合 + ≈90 秒中段小钩；全剧按内容量守恒折算为 **30/40/50 集**三档，四幕、单元链、付费墙同步换算。详见 §三、§四。
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:7: ---
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:9: ## 一、 三档结构总表（以 80 集为基准，另两档按占比折算）
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:11: | 幕 | 80集 | 60集 | 100集 | 核心任务 | 情绪核心 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:12: |---|---|---|---|---|---|
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:13: | 一幕·入局极限压迫 | 1～15 (20%) | 1～12 | 1～20 | 核爆钩、阶层对立、隐忍受辱、首轮小反击 | 憋屈➔震惊➔期待 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:14: | 二幕·升级与纠缠 | 16～45 (35%) | 13～34 | 21～55 | 单元循环/往返回合主体区 | 爽感➔步步紧逼 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:15: | 三幕·风暴与危机 | 46～65 (25%) | 35～49 | 56～80 | 终极反派反扑、底牌失效、最大信任危机 | 虐心➔紧迫➔窒息 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:16: | 四幕·决战与封神 | 66～80 (20%) | 50～60 | 81～100 | 底牌全开、伏笔全收、极致释放 | 狂爽➔情感释放 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:18: **长档（约 3 分钟/集）集数折算**：内容量守恒 **1 长档集 ≈ 2 标准集**，集数减半、四幕占比不变（20 / 35 / 25 / 20），即 **30 / 40 / 50 集**三档，详见 §四.3。
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:20: ## 二、 付费墙三级卡点（四档换算）
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:22: | 卡点 | 80集 | 60集 | 100集 | 长档40集 | 长档30集 | 长档50集 | 断法 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:23: |---|---|---|---|---|---|---|---|
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:24: | 一级（黄金） | 10～15 | 8～11 | 13～19 | 5～8 | 4～6 | 7～10 | 首次露顶级底牌/中点攻守转换，反派大祸临头前一瞬 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:25: | 二级 | 28～32 | 21～24 | 35～40 | 14～16 | 10～12 | 17～20 | 核心身世/大阴谋初现、重要配角倒戈 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:26: | 三级 | 55～58 | 41～44 | 68～73 | 27～29 | 20～22 | 34～37 | 全剧最低谷、生死二选一 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:28: **付费墙三法则**（不变）：①前置蓄水（付费集前 2～3 集疯狂拉高反派嚣张与主角隐忍成本）；②断在反击前 0.5 秒/掉马一瞬间，严禁断在爽完之后；③付费后下一集前 15 秒必须兑现，严禁挂羊头。
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:30: **与单元链挂线（情绪流必做，2026-09-15 修订）**：单一矛盾一单元烧 20～30 集必须闭环，严禁拉满全剧；一级墙≈单元A内攻守小转换或首次亮底牌前；二级墙≈**A/B 单元接缝**（旧矛盾闭环当场暴露新矛盾、主角还没接招的瞬间）；三级墙≈单元C开局前全剧最低谷（主角赢了每场、输了全局式的至暗）。免费区必须完成：情绪契约确立+单元A 档1/2 两回合，让观众记住"他要讨的那口气是什么"。80集标配三单元；单元间对手换层不换欲。
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:32: - **长档换算**：集区间按"1 长档集 ≈ 2 标准集"折算即可，不必逐档对号，只需守住两条不变量——**中点转换落在一级墙区间内**、**三级墙落在单元C开局前的至暗**；台账"单元划分"行同步折半（40集=3单元：A 1～13 / B 14～27 / C 28～40）。
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:33: - **长档免费区更短**：长档单集信息量大，情绪契约确立+档1 回合必须在第 1～2 集内完成，拖到第 5 集才立契约=免费区废掉。
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:34: - **中段小钩不得当付费墙**：小钩只抬价，付费点必须是完整断章公式（掉马前 0.5 秒/绝境二选一）。
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:36: ## 三、 单集体量（档位结构参考）
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:38: | 档位 | 时长 | 正文体量（实拍 / 漫剧） | 场景 | 单集拍数 | 对白行 | 机检 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:39: |---|---|---|---|---|---|---|
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:40: | **标准档**（默认） | 90～120 秒 | 350～500 / 260～400 | ≤2 | 1 拍（施压→反驳/升级） | ≥4 | `--format standard` |
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:41: | **长档** | **165～195 秒（约 3 分钟）** | **实拍见共同契约 / 漫剧520～680** | **≤3** | **2 拍 + 中段小钩** | **≥8** | `--format long` |
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:42: | 漫剧档 | 60～90 秒 | 260～400 | ≤2 | 1 拍 | ≥4 | `--format manju` |
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:44: - 正文体量与计量口径统一遵守 `generation-contract.md`；旧校验器字数区间不覆盖共同契约。默认生成直接交付，不执行表中机检命令，仅用户明确要求独立审查时使用校验器。
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:45: - 对白体量按共同契约及生成上下文提供的项目语速预算，沿用机械分镜的阅读单位口径；默认中文5阅读单位/秒。动作与对白并行，只有不能同时说话的必要操作单独留时，不再使用独立的3.5～4.5字/秒基准。
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:46: - 标准档每集结构：前3秒钩 → 本集往返回合一拍（施压→反驳/升级）→ 情绪顶点 → 断章卡点（黑屏+下滑解锁文案）；
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:47: - 标准档单集三幕时间比例：铺垫 30% → 冲突危机 50% → 转折卡点 20%；
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:48: - **长档不是把标准档注水拉长**：一集必须装两个往返回合 + 一个中段小钩（写法见 §四）；用标准档单拍结构硬凑 3 分钟 → 不符合双回合写作要求。
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:50: ## 四、 长档（约 3 分钟）单集写法
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:52: > 触发指令：`/全剧大纲 长档 40集`、`/写剧本 长档 第N集`、`/写长档 第N集`、`/连写 长档 1-10`。
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:53: > 一句话原则：**多出来的 90 秒由"升级"填满，不由"重复"填满。**
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:55: ### 1. 时间骨架（165～195 秒 · 正文体量见共同契约）
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:57: | 段 | 秒位 | 内容 | 硬指标 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:58: |---|---|---|---|
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:59: | 钩子 | 0～8 | 黄金前 3 秒直接切入冲突顶点 | 与标准档同标准，禁铺垫 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:60: | 回合A | 8～80 | 施压 ➔ 反驳（第一拍） | 反驳必须带代价或新信息 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:61: | 中段小钩 | ≈90（全集 50%） | 新信息/新威胁/反转半步，抬价 | **必设**，防 90 秒滑走 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:62: | 回合B | 95～170 | 升级施压 ➔ 升级反驳/翻盘未遂 | 施压与反驳各升一档，禁复读回合A |
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:63: | 顶点+断章 | 170～195 | 情绪顶点落地 + 四大断章公式 | 断章必须比标准档更狠 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:65: ### 2. 双回合硬规则（六条）
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:67: 1. **中点必设小钩**：≈90 秒处必须出现新信息或新威胁；写在原有【本集中段小钩】位置并实际改变后续选择，不增加写后检查。
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:68: 2. **回合B 双升级**：施压升级（新证据/新代价/新人证）+ 反驳升级（策略/身份/底牌前移），照抄回合A 话术=废稿。
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:69: 3. **每 30 秒一个新增量**：新信息、新行动、新代价三者至少一现；连续 30 秒无新增量即注水。
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:70: 4. **中段小钩不是断章**：小钩只做"抬价 + 新悬念"，全集最高潮必须留在集尾断章；小钩写成高潮=集尾塌方。
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:71: 5. **场景 ≤3 且必须是升级场**：第 2/3 场要换空间、换对手或换压力等级；平移到隔壁房间继续同一段对话不算一场。
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:72: 6. **断章优先级**：长档压强更大，优先公式1（身份掉马前一秒）或公式4（绝境二选一）；用公式3（金句落地）时必须配全场静默反应镜头。
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:74: ### 3. 全剧折算（内容量守恒，1 长档集 ≈ 2 标准集）
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:76: 四幕占比不变（20 / 35 / 25 / 20），集数减半：
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:78: | 幕 | 长档 40 集 | 长档 30 集 | 长档 50 集 | 任务 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:79: |---|---|---|---|---|
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:80: | 一幕·入局压迫 | 1～8 | 1～6 | 1～10 | 核爆钩+阶层对立+首轮小反击 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:81: | 二幕·升级纠缠 | 9～22 | 7～16 | 11～28 | 双回合主体区 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:82: | 三幕·风暴危机 | 23～32 | 17～23 | 29～38 | 反扑+底牌失效+最大信任危机 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:83: | 四幕·决战封神 | 33～40 | 24～30 | 39～50 | 底牌全开、伏笔全收、极致释放 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:85: **单元链折算**：单矛盾硬帽同步折半为**一单元 10～15 长档集**（30 集=2～3 单元 / 40 集=3 单元 / 50 集=3～4 单元）；40 集标准划分示例——A 1～13 / B 14～27 / C 28～40。付费墙见 §二；台账"单元划分"行按此填（`continuity-ledger.md` §三）。
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:87: ### 4. 长档特有崩坏点（写前自检）
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:89: | 崩坏点 | 症状 | 修法 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:90: |---|---|---|
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:91: | 中段泄气 | 90 秒后开始复述回合A | 回合B 强制双升级 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:92: | 假高潮 | 中段小钩写得比集尾断章更炸 | 小钩只抬价，爆点后移 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:93: | 注水凑字 | 为凑 850 字加无新增量对白 | 每 30 秒一个新增量 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:94: | 场景超载 | 塞到 5～6 场，全是过场 | 锁 ≤3，砍过场场，只留升级场 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:95: | 断章疲软 | 3 分钟拉完只想收尾 | 换公式1/公式4，加静默反应镜头 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:96: | 回合打飘 | 两个回合打的是不同矛盾 | 情绪流项目：两回合必须打同一执念（同一单元内） |
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:98: ## 五、 剧情流变体（不套往返表时）
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:100: 悬疑/规则怪谈/智斗：二幕改为**信息阶梯循环**——每 3～5 集一个"新线索→误判→翻案→更大谜团"单元；付费墙改断在"真相即将揭晓的一半"（如亲子鉴定撕开封条露一角）。三幕危机必须是"信息体系本身被证伪"，而非单纯武力压迫。**长档变体**：一集内走完"新线索→误判"两步，翻案留给下一集，中段小钩即"误判坐实"的那半秒。
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:102: ## 六、 漫剧/竖屏动画适配位（本包用户向）
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:104: - 漫剧单集可压至 60～90 秒、正文体量 260～400（配音语速略高、无实拍转场损耗），机检 `--format manju`；
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:105: - **漫剧长档**：140～170 秒、正文体量 520～680（语速取 4.5 上限、动画同景多机位省转场），场景 ≤3，双回合与中段小钩规则完全同实拍；
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:106: - 场景 ≤2（长档 ≤3）不变，但动画允许"同景多机位"不算换场景；
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-beat-sheet.md:107: - 回合表/付费墙逻辑完全同实拍，不动。
````

### `agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md`

Role: supporting reference; automatic default inclusion not established. SHA-256: `12cd5b5152bd251525b3ddc7c6ae6b749edf8ea54a5f77a4492b5e7709c00e40`.

````text
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:1: # 红果平台硬数据（单集时长 / 集数 / 流派 / 审核红线）
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:3: > 本文件只陈述**平台事实**，不重复全剧结构：四幕配比、付费墙区间、长档双回合写法见
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:4: > [`hongguo-beat-sheet.md`](hongguo-beat-sheet.md)。本文件回答的是「红果这个平台现在实际
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:5: > 在播什么、审什么」，用于选题、定档与合规判断。
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:6: >
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:7: > **数据有保鲜期**。下表标注了抓取月份；超过六个月就应当按 §6 重新核对，不要当作当期事实。
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:9: ---
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:11: ## 一、 单集规格（决定档位选择）
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:13: | 项 | 数值 | 对本引擎的含义 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:14: |---|---|---|
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:15: | 单集时长 | 平均 2～3 分钟，**180 秒是最优区间** | 长档（165～195 秒）是该平台的主力制式，标准档 105 秒偏短 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:16: | 集数 | 平均 60～100 集，**72 集**是 AI 短剧热榜代表值 | 全剧集数档取 60 / 80 / 100；长档取 30 / 40 / 50 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:17: | 竖屏比例 | 9:16 | 与项目 `aspect_ratio` 一致 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:19: **结论**：用户说「做红果短剧」而没有指定时长的，**默认按长档（165～195 秒）**而不是标准档。
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:20: 标准档仍适用于漫剧与快节奏女频短条目。
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:22: ---
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:24: ## 二、 单集内部节奏（180 秒时间骨架）
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:26: 红果实测的单集推进节律，可作为长档写法的对照基准：
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:28: | 秒位 | 任务 | 判据 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:29: |---|---|---|
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:30: | 0～3 | **冲突锚定**：捉奸 / 甩脸 / 耳光 / 砸 / 摔 / 撞 | 必须直接落在冲突顶点，禁铺垫 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:31: | 3～15 | 建立场景与人物关系 | 不得只做背景介绍 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:32: | 15～30 | **第一次情绪爆破** | 30 秒内没有爆点，完播率断崖 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:33: | 30～90 | 推进冲突，**每分钟 3～4 个情绪爆点** | 连续 30 秒无新增量即判注水 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:34: | ≈90 | **中段小钩**（新信息 / 新威胁，只抬价不爆点） | 与长档机检 E11 同一项 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:35: | 90～150 | 反转 + 第二爆点 | 压强不得低于前半 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:36: | 150～180 | 卡点铺陈 → **断章** | 断在反击前 0.5 秒，禁断在爽完之后 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:38: 「情绪爆点」在本引擎的口径：**一拍照面里出现可见的冲突动作或威胁**（巴掌、砸、撕、掐、
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:39: 指认、逼近、亮出底牌、喝斥、跪下、滚、骨裂、渗血…）。单纯的情绪词（怒、惊、悲）不算——
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:40: 情绪必须落成动作，这与「能演的不说」是同一条原则。
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:42: 机检 `E17` / `E18` 用的就是这张表。
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:44: ---
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:46: ## 三、 主角与反派设计（第 1 集的硬要求）
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:48: **5 个特写镜头人格锚定**：第 1 集必须在**前 3 分钟内**用 5 个特写完成主角的五项锚定——
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:49: 核心标签（标志动作）、反差点、标志性能力 / 武器、情感软肋、决心或目标。缺任何一项，人物
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:50: 立不住。
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:52: > ⚠️ **本引擎的分工边界**：工厂剧本层**禁止写景别与运镜**（`source_import_prompts.py` 规则 11），
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:53: > 所以这条无法在剧本机检里校验。落地位置是**分镜提示词层**：机械分镜后，第 1 集的分镜提示词
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:54: > 必须让这 5 种功能各有一个近景 / 特写镜头承载。写分镜提示词时按这五项逐条对位，不要只在
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:55: > 剧本里写「他很隐忍」。
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:57: **反派设计三条**：
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:59: | 项 | 数值 / 规则 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:60: |---|---|
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:61: | 恶行强度 | 极致恶；约 95% 观众期待其速死 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:62: | 胜利节奏 | **阶段性胜利**：每 5 集让反派赢一次，制造焦虑缺口 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:63: | 打脸频率 | 每 1～2 集一次小打脸；第 8 / 27 / 50 集一次大打脸 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:64: | 死法 | 不一次清算干净；观众期待「折磨式」回收 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:66: 反派打脸频率与付费墙区间是两套坐标，不要混填（付费墙见 `hongguo-beat-sheet.md` §二）。
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:68: ---
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:70: ## 四、 爽点与七宗罪映射
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:72: 红果爽点按七宗罪驱动，选题阶段用来确认「本剧在卖哪一种快感」：
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:74: | 宗罪 | 短剧映射 | 典型题材 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:75: |---|---|---|
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:76: | 贪婪 | 逆袭暴富 / 突然有钱 | 战神归来、龙王 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:77: | 色欲 | 性张力 / 暧昧拉扯 | 甜宠青梅、偏执霸总 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:78: | 虚荣 | 打脸炫富 / 当众羞辱前任 | 离婚追妻火葬场 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:79: | 暴怒 | 正义复仇 / 反向羞辱 | 重生复仇、老年觉醒 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:81: 一条主线只锚定**一种**主罪，其余作为副味；四条同时要 = 情绪散焦。
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:83: ---
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:85: ## 五、 平台审核红线（2026 年 1 月新规）
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:87: 与 `screenplay-compliance-rules.md` 的敏感词库并读：那份管**表达层**替换，这份管**题材层**一票否决。
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:89: - **三级备案制**（广电总局 2025.2 通知，2026.1 落地）：< 100 万 / 100～300 万 / ≥ 300 万 三档分级；
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:90: - **人工 + AI 双层审核**，核心红线是历史观、演员权益、未成年保护；
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:91: - **AIGC 标识强制**：AI 生成短剧必须明示标识，不得伪装真人实拍；
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:92: - 已下架数据：2026.2 单月下架未备案违规作品 4 万+；
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:93: - **婚恋题材**：不得正当化出轨 / 小三 / 婚内强迫；
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:94: - **复仇题材**：不得出现具体犯罪手法教学（下毒细节、设套害人的可复制步骤）；
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:95: - **老年题材**：不得过度描写「反子女虐待」，不得宣扬养生骗局，不得借老人之口涉医涉政；
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:96: - **涉政、涉医（养生骗局）**：严禁；
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:97: - **裸露 / 暴力 / 自杀**：分级审核；
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:98: - **宗教呈现**：属高风险区（有 8 亿播放作品因「宗教不当呈现」下架的实例）。
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:100: 写复仇与打脸时最容易踩的是第二、三条：**写「结果」不写「方法」**——可以写反派被清算，
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:101: 不可以写怎么下毒、怎么设套。
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:103: ---
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:105: ## 六、 月度核对（数据保鲜）
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:107: 本文件超过六个月即视为过期。核对时只更新会变的四类：在播爆款、流派占比、审核红线、单集时长
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:108: 区间；§二 的节奏表与 §三 的设计原则属方法层，变动很慢。
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:110: 核对方式（需要联网）：
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:112: 1. 检索「红果短剧排行榜 <当前月>」「短剧 平台 审核 <当前年>」；
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:113: 2. 只增量写入有出处的新事实，并更新顶部抓取月份；
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:114: 3. 无出处或只有二手转述的数字不写入——本文件宁可留空，不做估算。
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:116: ---
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:118: ## 七、 数据来源与局限
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:120: 平台侧数字来自公开行业报道与第三方监测，**不是官方口径**，量级可信、精确度不可信。因此：
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:122: - 不要向用户把这些数字当作精确结论转述；
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:123: - 不要用它们做付费墙定价或商业测算；
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:124: - 方法层（节奏、锚定、红线分类）比数字层稳定，优先遵循方法层。
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:126: 来源：行业媒体报道（人人都是产品经理、36 氪、QuestMobile、DataEye）、腾讯新闻《红果短剧编剧
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:127: 第一课》。初始数据集由 [A-cat-with-carrots/OnlyShot](https://github.com/A-cat-with-carrots/OnlyShot)
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:128: （MIT）的 `references/red-fruit-data.md` 整理而来，已按本引擎的档位与分工重写；署名见仓库根
agent_runtime_profile/.claude/skills/short-drama-factory/references/hongguo-platform-data.md:129: `NOTICE`。
````

### `agent_runtime_profile/.claude/skills/short-drama-factory/references/mechanism-imitation.md`

Role: supporting reference; automatic default inclusion not established. SHA-256: `6066a6f08ed43cf342af61826f397757f9e6c5f9d98bd78790afc6bfb70cd63c`.

````text
agent_runtime_profile/.claude/skills/short-drama-factory/references/mechanism-imitation.md:1: # 机制级仿写与版权边界（Mechanism-Level Imitation）
agent_runtime_profile/.claude/skills/short-drama-factory/references/mechanism-imitation.md:3: > v3.0 恢复 v1.x 核心能力：**仿的是机制，不是表达**。给用户"拆解爆款→为我所用"的标准操作路径，同时划死版权红线。
agent_runtime_profile/.claude/skills/short-drama-factory/references/mechanism-imitation.md:5: ---
agent_runtime_profile/.claude/skills/short-drama-factory/references/mechanism-imitation.md:7: ## 一、 三层拆解法（拆一部对标爆款）
agent_runtime_profile/.claude/skills/short-drama-factory/references/mechanism-imitation.md:9: | 层 | 内容 | 可否借用 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/mechanism-imitation.md:10: |---|---|---|
agent_runtime_profile/.claude/skills/short-drama-factory/references/mechanism-imitation.md:11: | 机制层 | 情绪流/剧情流选型、执念设定类型、六档证据阶梯的排法、付费墙落位、回合节奏（几集一压）、断章公式选型 | ✅ 自由使用（思想/方法不受版权保护） |
agent_runtime_profile/.claude/skills/short-drama-factory/references/mechanism-imitation.md:12: | 结构层 | 人物功能位配置（赘婿+隐忍龙王+势利丈母娘）、场景类型（婚礼羞辱/年会排位）、反转类型（亲子鉴定错位） | ✅ 可借用，但需换皮换参 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/mechanism-imitation.md:13: | 表达层 | 具体台词、角色名、专有设定名词（"九龙玄铁令"类）、情节的独特串联顺序、原文描写 | ❌ 不可搬，搬=抄袭风险 |
agent_runtime_profile/.claude/skills/short-drama-factory/references/mechanism-imitation.md:15: ## 二、 仿写操作规程
agent_runtime_profile/.claude/skills/short-drama-factory/references/mechanism-imitation.md:17: 1. **只写机制笔记**：拆对标剧时产出物必须是抽象表（执念=___，档1～6=各一类型，中点=第__集），**禁止粘贴原剧本台词与桥段原文进笔记**；
agent_runtime_profile/.claude/skills/short-drama-factory/references/mechanism-imitation.md:18: 2. **换皮三连**：换题材外壳（都市→年代/古风）、换人物阶层（财阀→军阀/商会）、换物证载体（黑卡→地契/芯片），三层至少动两层；
agent_runtime_profile/.claude/skills/short-drama-factory/references/mechanism-imitation.md:19: 3. **独创造血**：六档阶梯中至少 2 档必须是本项目原创场景（非对标剧有的），否则整剧"像"到危险区；
agent_runtime_profile/.claude/skills/short-drama-factory/references/mechanism-imitation.md:20: 4. **相似度自检**：成稿后过一遍——角色名重合？金句句式重合？独特桥段顺序重合？任一为是即回炉。
agent_runtime_profile/.claude/skills/short-drama-factory/references/mechanism-imitation.md:22: ## 三、 边界声明
agent_runtime_profile/.claude/skills/short-drama-factory/references/mechanism-imitation.md:24: 本文件方法论用于合法创作参考。最终剧本的独创性责任在用户；引擎发现用户直接粘贴他人剧本原文要求"改成短剧"时，应提示版权风险并拒绝逐句改写，仅提供机制级重排建议。
````

### `agent_runtime_profile/.claude/skills/short-drama-factory/references/screenplay-compliance-rules.md`

Role: default input for applicable artifact/stage; internal examples remain illustrative. SHA-256: `563bf3bbf4d5e621f473110e44e01e7276e6b92c871c554a89fed622ee88f0fa`.

````text
agent_runtime_profile/.claude/skills/short-drama-factory/references/screenplay-compliance-rules.md:1: # 短剧内容风险与呈现审查
agent_runtime_profile/.claude/skills/short-drama-factory/references/screenplay-compliance-rules.md:3: 本文件是项目内部创作策略，不能代表红果、抖音或监管机构的完整、最新审核标准，不能据此承诺上线审核通过。具体平台要求需要单独核验来源与适用日期。写作前读取，写作中落实，交付检查只核对执行偏差。
agent_runtime_profile/.claude/skills/short-drama-factory/references/screenplay-compliance-rules.md:5: ## 创作约束
agent_runtime_profile/.claude/skills/short-drama-factory/references/screenplay-compliance-rules.md:7: - 对暴力与伤害交代必要的剧情后果，以阻挡、物件反应、环境声音和角色反应表达；避免直观血腥、持续折磨、伤口细节与伤势特写。“血顺腕”或持续按压不能只靠替换动词消除风险。
agent_runtime_profile/.claude/skills/short-drama-factory/references/screenplay-compliance-rules.md:8: - 避免宣扬人口贩卖、强迫关系、恶意物化和歧视。区分反派行为、作品立场与情节后果，不能把“反派所为”直接作为通过理由。
agent_runtime_profile/.claude/skills/short-drama-factory/references/screenplay-compliance-rules.md:9: - 涉及军警、公职、司法、医院和医疗业务，核对制度与业务因果；缺乏依据时不编造办理权限、医疗操作或业务记录。签名、缴费、退费、领药和停药分别建立事实，不能直接互相推出。
agent_runtime_profile/.claude/skills/short-drama-factory/references/screenplay-compliance-rules.md:10: - 祠堂、牌位等元素服务于人物关系与文化环境；涉及超自然或特殊设定时明确虚构语境，避免宣传有害迷信或可模仿伤害方法。
agent_runtime_profile/.claude/skills/short-drama-factory/references/screenplay-compliance-rules.md:11: - 胁迫、羞辱和犯罪情节控制密度与呈现强度，保留人物动机和反抗过程，不将刺激性词语当作质量指标。
agent_runtime_profile/.claude/skills/short-drama-factory/references/screenplay-compliance-rules.md:13: ## 语义保真与返修
agent_runtime_profile/.claude/skills/short-drama-factory/references/screenplay-compliance-rules.md:15: 合规调整需要重审整句、行为、语境与后果。保留谁做了什么、受害者是谁、事件顺序和因果；“我给你兜的”不能无依据改成“我替你背的”。不使用替换词表机械洗稿，不用更隐晦的人身威胁替代明确威胁并声称合规。
agent_runtime_profile/.claude/skills/short-drama-factory/references/screenplay-compliance-rules.md:17: 报告引用被审原文和版本，分别写明风险证据、已处理项、残留疑问及内部审查结论。未核验的平台要求明确标记待核验；未执行的检查不写通过。检查问题如实保存后继续生产，不自动返修、不增加生成阻断。
````

### `agent_runtime_profile/.claude/skills/short-drama-factory/references/webnovel-adaptation.md`

Role: supporting reference; automatic default inclusion not established. SHA-256: `8ea3951007be7a50308e25919d5e9e598cc48333bebecd0e20636e16ed4d57aa`.

````text
agent_runtime_profile/.claude/skills/short-drama-factory/references/webnovel-adaptation.md:1: # 网文→短剧改编流水线（Webnovel Adaptation Pipeline）
agent_runtime_profile/.claude/skills/short-drama-factory/references/webnovel-adaptation.md:3: > v3.0 新增：兑现"一部网文→剧本"能力。核心原则：**短剧不是网文的缩写，是网文里最爽那条情绪线的放大**。砍掉一切不服务单一执念/单一爽点的内容。
agent_runtime_profile/.claude/skills/short-drama-factory/references/webnovel-adaptation.md:5: ---
agent_runtime_profile/.claude/skills/short-drama-factory/references/webnovel-adaptation.md:7: ## 一、 五步流水线
agent_runtime_profile/.claude/skills/short-drama-factory/references/webnovel-adaptation.md:9: ### Step 1 抽取（读原著/大纲，产三张表）
agent_runtime_profile/.claude/skills/short-drama-factory/references/webnovel-adaptation.md:10: 1. **情绪线表**：全书所有"打脸/反杀/掉马/重逢/碾压"名场面，按出现顺序列出（只记事件功能，不记细节）；
agent_runtime_profile/.claude/skills/short-drama-factory/references/webnovel-adaptation.md:11: 2. **人物功能表**：每个角色的功能位（主角/施压反派/助力/棋子/白月光），同名不同功能的合并，同功能多人的删减；
agent_runtime_profile/.claude/skills/short-drama-factory/references/webnovel-adaptation.md:12: 3. **流派判定**：全书情绪体验能不能浓缩成**一句话情绪契约**（如"让看不起我的人高攀不起"）？能→情绪流改编（契约贯穿、原著各卷冲突映射为单元链，每单元一张往返表，见 `emotion-flow-roundtrip.md` §二·五）；不能（悬疑解谜向）→剧情流改编（走信息阶梯）。注意：网文一卷≈短剧一个单元（20～30集），拿一卷的矛盾硬拉全书=两头不讨好。
agent_runtime_profile/.claude/skills/short-drama-factory/references/webnovel-adaptation.md:14: ### Step 2 砍并（做减法的硬规则）
agent_runtime_profile/.claude/skills/short-drama-factory/references/webnovel-adaptation.md:15: - 支线砍：不直接影响主情绪线的支线全部删，支线信息并入主线道具/台词；
agent_runtime_profile/.claude/skills/short-drama-factory/references/webnovel-adaptation.md:16: - 人物并：功能重复的角色合并成一人（三个前任工具人并成一个）；出场即死的降到"具名龙套"，不占人物账；
agent_runtime_profile/.claude/skills/short-drama-factory/references/webnovel-adaptation.md:17: - 时间线压：网文百万字常见"修炼/攒钱/旅途"水段全部跳过，只保留**关系质变的节点场**；
agent_runtime_profile/.claude/skills/short-drama-factory/references/webnovel-adaptation.md:18: - 保留铁律：每删一段，检查是否伤及"下一爽点的前置蓄水"，伤了则改为"一句台词带过"。
agent_runtime_profile/.claude/skills/short-drama-factory/references/webnovel-adaptation.md:20: ### Step 3 映射（章→集）
agent_runtime_profile/.claude/skills/short-drama-factory/references/webnovel-adaptation.md:21: - 计量：**1 集 = 1 个关系质变节点**（不是 1 章！网文节奏 3 章一爽点≈短剧 1 集一爽点对不上，要重排）；**长档：1 长档集 = 2 个质变节点**（双回合），折算后总集数按内容量守恒取半（30/40/50 集）；
agent_runtime_profile/.claude/skills/short-drama-factory/references/webnovel-adaptation.md:22: - 一集只装：一次施压+一次反驳/反击 或 一次蓄力+一次兑现，装不下就拆集，不足就并集；
agent_runtime_profile/.claude/skills/short-drama-factory/references/webnovel-adaptation.md:23: - 卷末高潮 → 对位付费墙集（一级/二级/三级），强改前后节奏去凑卡点位置，**不反过来让卡点迁就原文顺序**；
agent_runtime_profile/.claude/skills/short-drama-factory/references/webnovel-adaptation.md:24: - 原著前 1/4 通常信息量不足 15 集（长档约 7～8 集）：用"补冲突"（把原著第 20 章的羞辱提前到第 3 章位）或"造回合"（把一次性误会拆成六档证据阶梯）。
agent_runtime_profile/.claude/skills/short-drama-factory/references/webnovel-adaptation.md:26: ### Step 4 单元化+回合化（情绪流改编核心工序）
agent_runtime_profile/.claude/skills/short-drama-factory/references/webnovel-adaptation.md:27: 先切单元（每单元 20～30 集、长档 10～15 集、闭环留火种、对手换层），再把各单元名场面往六档阶梯上挂：原著场面够档就映射，缺档就按同逻辑自造（自造内容必须走 `mechanism-imitation.md` 边界，不得搬其他书表达）。产出单元链+每单元一张往返回合表。
agent_runtime_profile/.claude/skills/short-drama-factory/references/webnovel-adaptation.md:29: ### Step 5 入系统
agent_runtime_profile/.claude/skills/short-drama-factory/references/webnovel-adaptation.md:30: 改编结果落地为本包标准件：立项单（流派+赛道+执念一句话）→ 人物圣经 → 往返回合表+付费墙 → 分集规划 → 单集撰写（全部走台账与机检）。
agent_runtime_profile/.claude/skills/short-drama-factory/references/webnovel-adaptation.md:32: ---
agent_runtime_profile/.claude/skills/short-drama-factory/references/webnovel-adaptation.md:34: ## 二、 改编红线
agent_runtime_profile/.claude/skills/short-drama-factory/references/webnovel-adaptation.md:36: 1. **人设三观可洗白，核心执念不可改**：原著主角的"不信/不认/不服"是情绪资产，改编必须原样保留或等价替换；
agent_runtime_profile/.claude/skills/short-drama-factory/references/webnovel-adaptation.md:37: 2. **名场面对白不整段照搬**（版权+节奏双重原因）：保留事件结构与金句功能，表达重写；
agent_runtime_profile/.claude/skills/short-drama-factory/references/webnovel-adaptation.md:38: 3. **原著党依赖的"世界观说明"改成视觉化冲突**：设定禁止旁白交代（反向灌输死刑法同样适用于改编）；
agent_runtime_profile/.claude/skills/short-drama-factory/references/webnovel-adaptation.md:39: 4. 篇幅超 200 章的网文，第一版只改**前 1/3 + 全书最强 20 个名场面**，剩余留第二季素材，禁一次改完。
````

### `agent_runtime_profile/.claude/skills/short-drama-factory/scripts/__pycache__/validate_episode.cpython-312.pyc`

Role: supporting reference; automatic default inclusion not established. SHA-256: `013e8d2a3137b81d642bf7bfbb3f3ebcb012cd6a51104f393d14530d7759bcf2`.

Binary asset (50504 bytes); no textual production metric assessed.

### `agent_runtime_profile/.claude/skills/short-drama-factory/scripts/__pycache__/validate_series.cpython-312.pyc`

Role: supporting reference; automatic default inclusion not established. SHA-256: `c21946af34712513c51bc06f9d6d99af362b9168d438c9d6ea5dd597c425ee0d`.

Binary asset (18134 bytes); no textual production metric assessed.

### `agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py`

Role: historical/optional validator; selected declarations partly injected; fixtures are examples. SHA-256: `9108b9965c08c37921c3e8b91c8f7e2b906bd127e3f9be36ff5708e67c55f935`.

````text
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:1: #!/usr/bin/env python3
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:2: """short-drama-factory v3.2 单集剧本机检（分档）
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:4: 用法:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:5:     python3 validate_episode.py <单集剧本.md> [--format auto|standard|long|manju] [--prev 前集.md ...]
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:6:     python3 validate_episode.py --self-test
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:8: 档位 profile (--format; 默认 auto = 按正文自检: 含"长档"→long, 含"漫剧"→manju, 否则 standard):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:9:     standard  标准档 90~120 秒   正文体量 实拍 350~500 / 漫剧 260~400   场景 <=2   对白行 >=4
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:10:     long      长档   165~195 秒  正文体量 实拍 650~850 / 漫剧 520~680   场景 <=3   对白行 >=8   必设【本集中段小钩】
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:11:     manju     漫剧档 60~90 秒    正文体量 260~400                       场景 <=2   对白行 >=4
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:13: 检查项 (FAIL=拦截必须修复, WARN=告警复核):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:14:     E1  剧本文本体量(对白+动作行+断章画面, 不含【】字段行/[场景][人物])  FAIL(超区间)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:15:           标准档 实拍 350~500 / 漫剧 260~400 ；长档 实拍 650~850 / 漫剧 520~680
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:16:     E2  单句台词(常规 12~18 字 / 爆发金句 8~12) 硬上限 25 字   WARN(逐句 >25)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:17:     E3  场景数 <=2 ([场景] 标记计数)                FAIL(>2)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:18:     E4  黄金前3秒: 首个动作/台词行含冲突信号词       FAIL(无)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:19:     E5  开篇禁词(起床/拉窗帘/太阳升起/走在路上等)     WARN
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:20:     E6  断章卡点: 存在【本集断章卡点】且含黑屏/悬念   FAIL(缺)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:21:     E7  情绪流变词: 存在【情绪流变】链条(-> 或 ➔)    WARN(缺)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:22:     E8  复读检测: 主角台词与前集传入(--prev)重复     WARN(重复句)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:23:     E9  对白行数: >= 本档位下限(标准/漫剧 4 行, 长档 8 行)  WARN(不足)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:24:     E10 合规红线词(断肢/开膛/下蛊等一票否决直观描写)  FAIL
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:25:     E11 长档中段小钩: 存在【本集中段小钩】(long 档)      FAIL(长档缺)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:26:     E12 密度拍数: ceil(本集秒数 / 2) 拍（△ 动作或对白）      FAIL(不足)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:27:     E13 道具行: 每行一个「名称｜外观」，同集不重复，未入戏 WARN   FAIL/WARN
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:28:     E14 角色外观: [人物] 每个角色须带 ≥8 字外观，必要时与人物圣经一致 FAIL
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:29:     E17 爆点密度: 每 30 秒窗口至少 1 个可见冲突动作，且每分钟 >=2 个   WARN
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:30:           口径见 references/hongguo-platform-data.md §二：爆点必须落成动作，
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:31:           只有情绪词（怒/惊/悲）不算——情绪要演出来，这与「能演的不说」同一原则
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:32:     E18 爆点前倾: 末窗爆点 >= 前半全部窗口(防集尾才发力)                WARN
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:33: 退出码: 0=通过(可含WARN), 1=FAIL, 2=用法错误
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:34: """
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:36: import math
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:37: import re
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:38: import sys
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:40: # 剧本文本体量阈值(仅计正文: 对白行 + △动作行 + 断章卡点画面描述)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:41: NET_MIN, NET_MAX = 350, 500  # 实拍短剧
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:42: NET_MIN_ANIME, NET_MAX_ANIME = 260, 400  # 漫剧/竖屏动画
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:43: NET_LONG_MIN, NET_LONG_MAX = 650, 850  # 长档(约3分钟) 实拍
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:44: NET_LONG_ANIME_MIN, NET_LONG_ANIME_MAX = 520, 680  # 长档 漫剧/竖屏动画
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:45: SENT_MAX = 25  # 单句台词硬上限(常规 12~18)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:46: BEAT_SECONDS = 2.0  # E12：每拍按 2 秒预算
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:47: CHARACTER_APPEARANCE_MIN = 8  # E14：挡住只有状态标签的 [人物] 行
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:49: # 档位 profile（体量区间另按 profile + 是否漫剧解析，见 net_band()）
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:50: PROFILES = {
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:51:     "auto": {"scenes": 2, "lines": 4, "midhook": False, "label": "自动分档"},
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:52:     "standard": {"scenes": 2, "lines": 4, "midhook": False, "label": "标准档 90~120 秒"},
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:53:     "long": {"scenes": 3, "lines": 8, "midhook": True, "label": "长档 约3分钟"},
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:54:     "manju": {"scenes": 2, "lines": 4, "midhook": False, "label": "漫剧档 60~90 秒"},
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:55: }
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:57: OPEN_BAN_WORDS = [
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:58:     "早晨起床",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:59:     "起床",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:60:     "拉窗帘",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:61:     "太阳升起",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:62:     "醒过来",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:63:     "走在路上",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:64:     "整理衣服",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:65:     "开车上班",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:66:     "喝咖啡闲聊",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:67:     "悠闲的清晨",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:68:     "阳光明媚的早晨",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:69: ]
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:71: # 注: 不含 "△" —— 动作行本身不等于冲突, 否则任何以动作开场的剧本恒过 E4
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:72: CONFLICT_SIGNALS = [
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:73:     "！?",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:74:     "！",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:75:     "枪",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:76:     "刀",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:77:     "巴掌",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:78:     "扔",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:79:     "砸",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:80:     "吼",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:81:     "冷笑",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:82:     "逼",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:83:     "跪",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:84:     "撕",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:85:     "拍在",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:86:     "顶在",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:87:     "推",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:88:     "踹",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:89:     "骂",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:90:     "羞辱",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:91:     "退婚",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:92:     "病危",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:93:     "签字",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:94:     "死",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:95:     "滚",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:96:     "住手",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:97:     "救",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:98:     "断裂",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:99:     "炸",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:100:     "烧",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:101:     "血",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:102: ]
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:104: BREAK_WORDS = ["断章", "卡点", "黑屏", "悬念"]
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:106: #: E17/E18 爆点口径（references/hongguo-platform-data.md §二）：一拍里出现**可见的冲突动作或威胁**。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:107: #: 刻意不收单纯的「怒 / 惊 / 悲 / 急」——情绪必须落成动作才算爆点，否则任何含「怒」的行都会
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:108: #: 被算成爆点，密度门就失去区分度（实测：收「怒」时 EP2 首拍「脸上骤怒」会被误判命中）。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:109: BURST_SIGNALS = re.compile(
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:110:     r"耳光|巴掌|掐|攥住|抓住|揪|推倒|踹|踢|砸|摔|撕|扯|夺|抢|扇|抽|抡|"
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:111:     r"碎裂|迸溅|渗血|流血|骨裂|折断|一拧|反手|扣住|"
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:112:     r"刀|枪|剑|刃|逼问|威胁|冷笑|吼|喝问|质问|"
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:113:     r"跪下|跪着|滚|废了|找死|住手|放开|顶在|抵住|拖|拽|按在|压在|爆炸|炸|崩"
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:114: )
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:115: #: 爆点密度门：每 30 秒一个评估窗口，窗口内至少 1 个爆点；整集每分钟至少 2 个。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:116: #: 红果实测是「每分钟 3～4 个」，这里取 2 作硬底线——再高会把单拍结构合理的剧本误判。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:117: BURST_WINDOW_SECONDS = 30
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:118: BURST_MIN_PER_MINUTE = 2
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:120: REDLINE_WORDS = [
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:121:     "断肢",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:122:     "开膛",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:123:     "破肚",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:124:     "身首异处",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:125:     "凌迟",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:126:     "活埋",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:127:     "注射死刑",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:128:     "吸毒",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:129:     "制毒",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:130:     "自杀方法",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:131:     "下蛊害人",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:132:     "蛊毒害人",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:133:     "真实的国家机关",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:134: ]
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:137: def _is_dialogue(line):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:138:     """对白行: 角色名(可选括号提示): 台词  —— 不以[ △ 【开头"""
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:139:     s = line.strip()
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:140:     if not s or s.startswith(("[", "△", "【", "#", ">")):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:141:         return None
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:142:     m = re.match(r"^([\u4e00-\u9fa5A-Za-z0-9]{1,8})(（[^）]*）|\([^)]*\))?\s*[:：]\s*(.+)$", s)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:143:     return m.group(3) if m else None
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:146: def _issue(code, message, line=None):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:147:     """与 ``lib.short_drama_quality.QualityIssue.render()`` 同格式。"""
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:148:     return f"{code} 第{line}行 {message}" if line else f"{code} {message}"
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:151: def _declared_character_names(text):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:152:     """``[人物]`` 行里声明的角色名（去掉括号内的身份/外观）。"""
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:153:     names = []
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:154:     for line in text.splitlines():
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:155:         if not line.strip().startswith("[人物]"):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:156:             continue
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:157:         for token in re.split(r"[、，,]", line.split("：", 1)[-1]):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:158:             name = token.split("（")[0].strip()
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:159:             if name:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:160:                 names.append(name)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:161:     return names
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:164: #: 有施动者意味的词：动作行里出现它，就不算「只有标签」。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:165: _AGENT_WORDS = ("他", "她", "它", "众人", "门外", "画外", "有人", "一只手", "指", "掌", "拳")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:168: def _has_agent(body):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:169:     return any(word in body for word in _AGENT_WORDS)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:172: def net_chars(text):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:173:     """剧本文本体量: 仅计
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:174:         - 对白行台词
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:175:         - △ 动作指示行内容
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:176:         - 【本集断章卡点】画面描述
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:177:     剔除: 【所属阶段】【黄金前3秒钩子】【情绪流变】【本集时长】等字段行,
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:178:           以及 [场景]/[人物] 标记行(结构性元数据, 非剧本正文)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:179:     """
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:180:     total = 0
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:181:     for line in text.splitlines():
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:182:         s = line.strip()
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:183:         if not s:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:184:             continue
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:185:         d = _is_dialogue(s)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:186:         if d is not None:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:187:             body = d
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:188:         elif s.startswith("△"):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:189:             body = re.sub(r"^△\s*", "", s)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:190:         elif s.startswith("【本集断章卡点】"):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:191:             body = re.sub(r"^【本集断章卡点】\s*[:：]?\s*", "", s)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:192:         else:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:193:             continue  # 字段行【】/标记行[]/普通行 一律不计
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:194:         body = re.sub(r"[\s，。！？；：、…—\-·“”\"'‘’（）()《》!?.]", "", body)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:195:         total += len(body)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:196:     return total
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:199: def is_anime(text):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:200:     """漫剧/竖屏动画项目: 文本含 '漫剧' 即按漫剧体量档判 E1"""
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:201:     return "漫剧" in text
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:204: def is_long(text):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:205:     """长档项目: 文本含 '长档' 即按长档体量判 E1/E3/E9/E11"""
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:206:     return "长档" in text
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:209: def resolve_profile(text, profile="auto"):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:210:     """auto 档按正文自检: 含"长档"→long, 含"漫剧"→manju, 否则 standard"""
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:211:     if profile != "auto":
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:212:         return profile if profile in PROFILES else "standard"
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:213:     if is_long(text):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:214:         return "long"
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:215:     if is_anime(text):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:216:         return "manju"
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:217:     return "standard"
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:220: def net_band(text, profile):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:221:     """按档位 + 是否漫剧返回正文体量区间"""
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:222:     if profile == "long":
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:223:         return (NET_LONG_ANIME_MIN, NET_LONG_ANIME_MAX) if is_anime(text) else (NET_LONG_MIN, NET_LONG_MAX)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:224:     if profile == "manju":
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:225:         return NET_MIN_ANIME, NET_MAX_ANIME
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:226:     return (NET_MIN_ANIME, NET_MAX_ANIME) if is_anime(text) else (NET_MIN, NET_MAX)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:229: def scene_count(text):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:230:     return len(re.findall(r"^\[场景\]|^【场景】|^##?\s*场景", text, re.M))
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:233: def resolve_declared_seconds(text, profile):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:234:     match = re.search(r"^【本集时长】[：:]\s*(\d+)\s*秒", text, re.M)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:235:     if match:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:236:         return int(match.group(1))
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:237:     return {"standard": 105, "long": 180, "manju": 75}.get(profile, 105)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:240: def _read_text(path):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:241:     """按 UTF-8 读文本；缺文件或编码不对返回 None，由调用方决定怎么报错。"""
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:242:     try:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:243:         with open(path, encoding="utf-8") as handle:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:244:             return handle.read()
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:245:     except (FileNotFoundError, UnicodeDecodeError):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:246:         return None
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:249: def _read_bible(path):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:250:     if not path:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:251:         return None
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:252:     try:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:253:         with open(path, encoding="utf-8") as handle:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:254:             return handle.read()
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:255:     except (FileNotFoundError, UnicodeDecodeError):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:256:         print(f"[-] 找不到或无法读取人物圣经: {path}")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:257:         raise SystemExit(2) from None
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:260: def _bible_section(bible, name):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:261:     """人物圣经里 ``【角色】：名字`` 起、到下一个角色段前的整段；没有该角色返回 None。"""
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:262:     lines = bible.splitlines()
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:263:     start = None
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:264:     sections = []
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:265:     for index, line in enumerate(lines):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:266:         match = re.match(r"^\s*【角色】[：:]\s*(.+)$", line)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:267:         if match:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:268:             raw_name = re.split(r"[（(]", match.group(1), maxsplit=1)[0].strip()
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:269:             if start is not None:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:270:                 sections.append("\n".join(lines[start:index]))
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:271:             start = index if raw_name == name else None
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:272:     if start is not None:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:273:         sections.append("\n".join(lines[start:]))
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:274:     return sections[0] if sections else None
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:277: def beat_count(text):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:278:     return sum(bool(line.strip().startswith("△") or _is_dialogue(line)) for line in text.splitlines())
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:281: def burst_windows(text, seconds):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:282:     """按 ``BURST_WINDOW_SECONDS`` 均分全集的窗口，返回每个窗口的爆点计数。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:284:     窗口按拍数等比切分而不是按行号：一台词三行只算一拍，按行切会让对白密集的段落被高估。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:285:     没有拍时返回空列表，E17 由调用方跳过（空剧本的拍数问题由 E12 报）。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:286:     """
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:287:     beats = [line.strip() for line in text.splitlines() if line.strip().startswith("△") or _is_dialogue(line)]
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:288:     if not beats or seconds <= 0:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:289:         return []
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:290:     count = max(1, round(seconds / BURST_WINDOW_SECONDS))
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:291:     return [
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:292:         sum(
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:293:             1
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:294:             for beat in beats[len(beats) * index // count : len(beats) * (index + 1) // count]
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:295:             if BURST_SIGNALS.search(beat)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:296:         )
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:297:         for index in range(count)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:298:     ]
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:301: def _split_character_entries(value):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:302:     entries, current, depth = [], [], 0
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:303:     for char in value:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:304:         if char in "（(":
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:305:             depth += 1
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:306:         elif char in "）)":
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:307:             depth = max(0, depth - 1)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:308:         if char in "、,，" and depth == 0:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:309:             token = "".join(current).strip()
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:310:             if token:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:311:                 entries.append(token)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:312:             current = []
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:313:         else:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:314:             current.append(char)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:315:     token = "".join(current).strip()
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:316:     if token:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:317:         entries.append(token)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:318:     return entries
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:321: def _character_entry(token):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:322:     name = re.split(r"[（(]", token, maxsplit=1)[0].strip()
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:323:     match = re.search(r"[（(]([^）)]*)[）)]", token)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:324:     appearance = ""
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:325:     if match:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:326:         inner = match.group(1)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:327:         for separator in ("｜", "|"):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:328:             if separator in inner:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:329:                 appearance = inner.split(separator, 1)[1].strip()
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:330:                 break
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:331:     return name, appearance
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:334: def _split_prop_line(value):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:335:     """``铁门｜锈迹、半掩`` → ``("铁门", "｜", "锈迹、半掩")``；缺分隔符时第三项为空。"""
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:336:     name, separator, appearance = value.partition("｜")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:337:     if not separator:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:338:         name, separator, appearance = value.partition("|")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:339:     return name.strip(), separator, appearance.strip()
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:342: def _declared_asset_names(text):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:343:     """``[人物]`` / ``[场景]`` 声明的名字，用于 E13 重名告警。"""
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:344:     characters, scenes = set(), set()
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:345:     for line in text.splitlines():
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:346:         stripped = line.strip()
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:347:         person_match = re.match(r"^\[人物\][：:]\s*(.+)$", stripped)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:348:         if person_match:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:349:             characters.update(
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:350:                 name
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:351:                 for name, _ in (_character_entry(token) for token in _split_character_entries(person_match.group(1)))
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:352:                 if name
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:353:             )
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:354:         scene_match = re.match(r"^\[场景\][：:]\s*(.+)$", stripped)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:355:         if scene_match:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:356:             scenes.add(_split_prop_line(scene_match.group(1))[0])
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:357:     return characters, scenes
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:360: def first_content_lines(text, n=3):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:361:     out = []
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:362:     for line in text.splitlines():
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:363:         s = line.strip()
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:364:         # 结构性元数据行一律不进「前3秒内容」：头部字段（【】）与场景/人物/道具声明（[]）。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:365:         # 曾只列到 [人物]，漏了 [道具]，导致道具外观行被当成首个内容行、E4 在道具名里找冲突词
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:366:         # 必然误判；按首字符跳过比逐项枚举更不容易再漏下一类声明。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:367:         if not s or s.startswith(("#", ">", "第", "[", "【")):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:368:             continue
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:369:         out.append(s)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:370:         if len(out) >= n:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:371:             break
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:372:     return out
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:375: def validate(text, prev_texts=(), profile="auto", bible=None, net_range=None):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:376:     """``net_range`` 覆盖 E1 的正文体量区间（供原文导入按单集目标时长推导）。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:378:     None 时沿用本脚本的档位区间，短剧工厂交付链路行为不变。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:379:     """
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:380:     profile = resolve_profile(text, profile)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:381:     prof = PROFILES[profile]
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:382:     fails, warns = [], []
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:383:     nc = net_chars(text)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:384:     lo, hi = net_range if net_range is not None else net_band(text, profile)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:385:     if not (lo <= nc <= hi):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:386:         kind = "漫剧" if is_anime(text) else "实拍"
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:387:         fails.append(f"E1 [{profile}] 剧本文本体量 {nc} 不在 {lo}~{hi} 区间（{kind}档）")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:389:     for line in text.splitlines():
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:390:         d = _is_dialogue(line)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:391:         if d:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:392:             clean = re.sub(r"[\s，。！？；：、…—]", "", d)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:393:             if len(clean) > SENT_MAX:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:394:                 warns.append(f"E2 单句台词 {len(clean)} 字(>{SENT_MAX}): {clean[:18]}…")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:396:     sc = scene_count(text)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:397:     if sc > prof["scenes"]:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:398:         fails.append(f"E3 [{profile}] 场景数 {sc} >{prof['scenes']}")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:399:     if sc == 0:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:400:         warns.append("E3 未检出 [场景] 标记，无法核对场景数")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:402:     head = "".join(first_content_lines(text))
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:403:     banned_hit = any(w in head for w in OPEN_BAN_WORDS)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:404:     if banned_hit or not any(w in head for w in CONFLICT_SIGNALS):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:405:         fails.append("E4 前3秒无冲突/命中开篇废镜头词(须直接切入冲突顶点，禁铺垫)")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:406:     warns.extend(f"E5 开篇疑似废镜头禁词「{w}」" for w in OPEN_BAN_WORDS if w in head)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:408:     if not re.search(r"【本集断章卡点】|\[本集断章", text):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:409:         fails.append("E6 缺【本集断章卡点】段")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:410:     else:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:411:         seg = re.search(r"【本集断章卡点】(.{0,200})", text, re.S)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:412:         if seg and not any(w in seg.group(1) for w in ["黑屏", "悬念", "下滑", "解锁"]):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:413:             warns.append("E6 断章卡点缺黑屏/下滑解锁落点词")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:415:     if not re.search(r"【情绪流变】.*(->|➔|➔|→)", text):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:416:         warns.append("E7 缺【情绪流变】链条(应标: 遭受刁难 ➔ … ➔ 绝命断章)")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:418:     rounds = 0
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:419:     my_lines = [d for d in (_is_dialogue(line) for line in text.splitlines()) if d]
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:420:     rounds = len(my_lines)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:421:     if prof["midhook"] and not re.search(r"【本集中段小钩】|\[本集中段小钩", text):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:422:         fails.append("E11 长档缺【本集中段小钩】(≈90 秒处必设新信息/新威胁，防滑走)")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:423:     if rounds < prof["lines"]:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:424:         warns.append(f"E9 [{profile}] 对白行仅 {rounds} 行(<{prof['lines']})，攻防结构不足")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:426:     seconds = resolve_declared_seconds(text, profile)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:427:     required_beats = math.ceil(seconds / BEAT_SECONDS)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:428:     actual_beats = beat_count(text)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:429:     if actual_beats < required_beats:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:430:         fails.append(
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:431:             _issue(
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:432:                 "E12",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:433:                 f"拍数 {actual_beats} < {required_beats}（{seconds} 秒 ÷ {BEAT_SECONDS:g} 秒/拍），"
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:434:                 f"缺 {required_beats - actual_beats} 拍；一句概括不算拍，拆成连续动作",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:435:             )
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:436:         )
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:438:     prop_entries = {}
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:439:     body_lines = [line.strip() for line in text.splitlines() if line.strip()]
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:440:     character_names, scene_names = _declared_asset_names(text)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:441:     for line_number, line in enumerate(text.splitlines(), start=1):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:442:         stripped = line.strip()
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:443:         prop_match = re.match(r"^\[道具\][：:]\s*(.+)$", stripped)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:444:         if prop_match:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:445:             name, separator, appearance = _split_prop_line(prop_match.group(1))
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:446:             if not separator or not name or not appearance:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:447:                 fails.append(
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:448:                     _issue(
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:449:                         "E13",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:450:                         f"道具行缺少有效名称或「｜」后的外观描述：{name or prop_match.group(1).strip()}",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:451:                         line_number,
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:452:                     )
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:453:                 )
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:454:                 continue
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:455:             if name in prop_entries:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:456:                 fails.append(_issue("E13", f"道具「{name}」在本集中重复登记", line_number))
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:457:             prop_entries[name] = line_number
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:458:             if name in character_names or name in scene_names:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:459:                 warns.append(_issue("E13", f"道具「{name}」与角色或场景重名，导入时会记录资产冲突", line_number))
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:460:             if not any(name in body for body in body_lines if not body.startswith(("[道具]", "[人物]", "[场景]"))):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:461:                 warns.append(_issue("E13", f"道具「{name}」已登记但未在动作或台词中出现", line_number))
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:463:         person_match = re.match(r"^\[人物\][：:]\s*(.+)$", stripped)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:464:         if person_match:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:465:             for token in _split_character_entries(person_match.group(1)):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:466:                 name, appearance = _character_entry(token)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:467:                 if not name:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:468:                     continue
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:469:                 if len(appearance) < CHARACTER_APPEARANCE_MIN:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:470:                     fails.append(
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:471:                         _issue(
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:472:                             "E14",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:473:                             f"[人物] 行外观缺失或过短：{name}；"
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:474:                             "每位出场角色须带「｜」后的完整外形，并从人物圣经原样抄入（30~60 字）",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:475:                             line_number,
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:476:                         )
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:477:                     )
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:478:                 elif bible is not None:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:479:                     section = _bible_section(bible, name)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:480:                     if section is None:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:481:                         fails.append(_issue("E14", f"人物圣经里没有 {name}，外观抄无可抄", line_number))
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:482:                     elif re.sub(r"\s", "", appearance) not in re.sub(r"\s", "", section):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:483:                         fails.append(_issue("E14", f"{name} 的外观不是从人物圣经原样抄入（被改写或漏抄）", line_number))
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:485:     for prev in prev_texts:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:486:         prev_set = {re.sub(r"\s", "", p) for p in (_is_dialogue(line) for line in prev.splitlines()) if p}
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:487:         for d in my_lines:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:488:             dd = re.sub(r"\s", "", d)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:489:             if dd in prev_set and len(dd) >= 8:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:490:                 warns.append(f"E8 台词与前集复读: {dd[:16]}…")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:492:     fails.extend(f"E10 合规一票否决类直观描写「{w}」" for w in REDLINE_WORDS if w in text)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:494:     # E16 场景行唯一：同一场景重复登记会把场景数算虚，导入时被判超限。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:495:     declared_scenes = [
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:496:         line.strip().split("：", 1)[-1].split("｜", 1)[0].strip()
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:497:         for line in text.splitlines()
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:498:         if line.strip().startswith("[场景]")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:499:     ]
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:500:     duplicated = {name for name in declared_scenes if name and declared_scenes.count(name) > 1}
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:501:     if duplicated:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:502:         fails.append(f"E16 [场景] 行重复登记同一场景: {'、'.join(sorted(duplicated))}")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:504:     # E15 动作行可拍性：只写标签、没有「谁 + 做什么 + 可见结果」的动作行，下游画面只能靠猜。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:505:     label_lines = [
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:506:         body
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:507:         for body in (
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:508:             re.sub(r"^△\s*", "", line.strip()).strip("。 ")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:509:             for line in text.splitlines()
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:510:             if line.strip().startswith("△")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:511:         )
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:512:         if body
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:513:         and len(body) < 8
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:514:         and not any(n in body for n in _declared_character_names(text))
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:515:         and not _has_agent(body)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:516:     ]
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:517:     if label_lines:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:518:         warns.append(f"E15 动作行偏短、多半只有标签没有可见结果: {'；'.join(label_lines[:3])}")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:520:     # E17/E18 爆点密度（references/hongguo-platform-data.md §二）：红果实测每分钟 3～4 个，
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:521:     # 这里只卡底线 2 个/分钟 + 每 30 秒窗口不空窗。判 WARN 不判 FAIL：爆点是平台侧留存指标，
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:522:     # 不是剧本结构的硬约束；硬拦会让存量合格剧本无法交付。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:523:     windows = burst_windows(text, seconds)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:524:     if windows:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:525:         silent = [index for index, hits in enumerate(windows) if hits == 0]
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:526:         if silent:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:527:             spans = "、".join(
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:528:                 f"{index * BURST_WINDOW_SECONDS}~{(index + 1) * BURST_WINDOW_SECONDS} 秒" for index in silent
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:529:             )
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:530:             warns.append(
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:531:                 f"E17 爆点空窗：{spans} 内没有任何可见冲突动作或威胁；"
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:532:                 "补一个看得见的施压/反击动作，不要用情绪词（怒/惊/悲）代替"
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:533:             )
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:534:         total = sum(windows)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:535:         per_minute = total / (seconds / 60) if seconds else 0.0
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:536:         if per_minute < BURST_MIN_PER_MINUTE:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:537:             warns.append(
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:538:                 f"E18 爆点密度 {total} 个 / {seconds} 秒 = {per_minute:.1f} 个/分钟，低于 {BURST_MIN_PER_MINUTE} 下限；"
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:539:                 "红果实测每分钟 3~4 个，动作段与台词段需交替推进"
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:540:             )
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:541:         # 末窗独大：只用到集尾才发力，前段全靠说明。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:542:         if len(windows) >= 2 and windows[-1] >= max(1, sum(windows[:-1])):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:543:             warns.append("E18 爆点后置：末窗爆点不少于前半全部窗口之和；压强要逐步抬起，不要把冲突堆到集尾")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:545:     return fails, warns, nc
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:548: GOOD = """第【1】集：【龙王令·开局羞辱】
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:549: 【黄金前3秒钩子】：极端羞辱
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:550: 【情绪流变】：当众受辱 ➔ 隐忍握拳 ➔ 亮令反杀 ➔ 绝命断章
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:551: 【本集时长】：105 秒
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:552: [场景]：内景·顶级私人会所·夜
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:553: [人物]：林辰（隐忍龙王｜三十岁上下，寸头，旧夹克磨白）、陈峰（嚣张富二代｜宽脸浓眉，金表晃眼，定制西装笔挺）、苏清雪（未婚妻｜长发披肩，杏眼含霜，浅色礼裙贴身）
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:554: [道具]：九龙玄铁令｜巴掌大，玄铁冷光，正面铸九条盘龙
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:555: [道具]：酒柜｜整面到顶，玻璃门，摆满洋酒
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:557: △ 巴掌扇来，被反手攥住。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:558: △ 骨节咯吱作响。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:559: △ 陈峰搂着苏清雪吐烟。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:560: △ 保镖环立，铁棍点地。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:561: 陈峰（吐烟）：跪下，喝了这杯脏水。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:562: △ 玻璃杯砸在脚边。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:563: △ 水花溅上裙摆。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:564: 苏清雪（冷漠）：别不知好歹。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:565: △ 林辰垂眸不语。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:566: △ 右拳在身侧收紧。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:567: △ 指节泛白。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:568: △ 衣袖绷出褶皱。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:569: 林辰（极低）：三年前你陈家跪着求我。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:570: △ 陈峰脸色骤变。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:571: △ 烟灰抖落手背。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:572: 陈峰（恼羞）：你找死！废了他双手！
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:573: △ 四名保镖同时暴起。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:574: △ 铁棍扫向后颈。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:575: △ 林辰侧身。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:576: △ 棍风擦过耳廓。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:577: △ 反手扣住手腕。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:578: △ 顺势一拧。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:579: △ 骨裂声脆响。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:580: △ 铁棍脱手落地。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:581: △ 保镖倒飞。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:582: △ 砸碎整面酒柜。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:583: △ 玻璃碎片迸溅。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:584: △ 酒水漫过地砖。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:585: △ 全场死寂。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:586: △ 陈峰踉跄后退。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:587: △ 撞翻茶几。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:588: △ 他抬手指着林辰。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:589: △ 指尖发抖。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:590: 陈峰（色厉）：你敢动手？知道我爸是谁？
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:591: △ 林辰抬眼。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:592: △ 目光钉在他脸上。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:593: △ 他探手入怀。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:594: △ 摸出九龙玄铁令。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:595: △ 令牌拍在桌上。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:596: △ 酒杯齐齐炸裂。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:597: △ 九龙图腾泛出冷光。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:598: △ 陈峰死盯令牌。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:599: △ 双腿剧烈发抖。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:600: △ 手机疯狂震动。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:601: △ 屏幕亮起来电。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:602: △ 显示父亲二字。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:603: △ 他颤抖着接通。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:604: △ 听筒传出哭嚎。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:605: △ 手机滑落。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:606: △ 摔在地砖上。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:607: 林辰（如刀）：传我龙王令，陈氏破产。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:608: △ 林辰一步踏出。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:609: △ 皮鞋碾过玻璃。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:610: △ 他居高临下逼近。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:611: △ 阴影罩住陈峰。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:612: △ 画面骤黑。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:613: △ 只余一声闷响。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:615: 【本集断章卡点】：陈峰手机落地，屏幕碎裂，来电仍在响。（黑屏：下滑解锁第2集）
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:616: """
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:618: BAD = """第【1】集
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:619: 清晨，林辰起床拉开窗帘，太阳升起。他在路上慢慢走。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:620: 陈峰：林辰，你要知道，三年前你害死了我父亲，侵占了我们家三千万的财产，今天我一定要让你血债血偿，把我的东西全部还回来！
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:621: 林辰：好的。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:622: △ 他把断肢捡起来。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:623: """
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:626: def self_test():
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:627:     ok = 1
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:628:     f, w, nc = validate(GOOD)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:629:     if f:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:630:         print("FAIL self-test: GOOD 样例不应 FAIL:", f)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:631:         ok = 0
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:632:     if nc < 100:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:633:         print("FAIL self-test: GOOD 净字数异常", nc)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:634:         ok = 0
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:635:     f, w, _ = validate(BAD)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:636:     if not any("E1" in x for x in f):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:637:         print("FAIL self-test: BAD 应报 E1 或字数异常")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:638:         ok = 0
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:639:     if not any("E4" in x for x in f):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:640:         print("FAIL self-test: BAD 应报 E4 前3秒无冲突")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:641:         ok = 0
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:642:     if not any("E6" in x for x in f):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:643:         print("FAIL self-test: BAD 应报 E6 缺断章")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:644:         ok = 0
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:645:     if not any("E10" in x for x in f):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:646:         print("FAIL self-test: BAD 应报 E10 红线词")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:647:         ok = 0
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:648:     if not any("E5" in x for x in w):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:649:         print("FAIL self-test: BAD 应报 E5 开篇禁词")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:650:         ok = 0
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:651:     # 回归：新增三项硬闸的最小样本（体量/场景不在本组断言范围）
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:652:     compact = (
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:653:         "第【1】集\n【本集时长】：4 秒\n[场景]：内景·仓库·夜\n"
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:654:         "[人物]：甲（隐退杀手｜短发、旧夹克，右眉有疤）\n[道具]：铁门｜锈迹斑斑、门轴下垂\n"
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:655:         "△ 甲推开铁门，冷笑。\n甲：滚开。\n【本集断章卡点】：门外传来巨响。（黑屏）\n"
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:656:     )
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:658:     def new_gate_fails(sample):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:659:         fails, _, _ = validate(sample)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:660:         return [x for x in fails if x.startswith(("E12", "E13", "E14"))]
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:662:     if new_gate_fails(compact):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:663:         print("FAIL self-test: E12-E14 合法样本不应 FAIL:", new_gate_fails(compact))
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:664:         ok = 0
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:665:     if not any("E12" in x for x in new_gate_fails(compact.replace("△ 甲推开铁门，冷笑。\n甲：滚开。", "甲：滚开。"))):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:666:         print("FAIL self-test: 拍数不足应报 E12")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:667:         ok = 0
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:668:     if not any("E13" in x for x in new_gate_fails(compact.replace("｜锈迹斑斑、门轴下垂", ""))):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:669:         print("FAIL self-test: 缺道具外观应报 E13")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:670:         ok = 0
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:671:     if not any(
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:672:         "E14" in x for x in new_gate_fails(compact.replace("（隐退杀手｜短发、旧夹克，右眉有疤）", "（隐退杀手）"))
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:673:     ):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:674:         print("FAIL self-test: 缺人物外观应报 E14")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:675:         ok = 0
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:676:     bible = "【角色】：甲\n外形：短发、旧夹克，右眉有疤\n"
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:677:     if new_gate_fails(compact) or [x for x in validate(compact, bible=bible)[0] if x.startswith(("E12", "E13", "E14"))]:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:678:         print("FAIL self-test: 外观与圣经一致时不应报 E14")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:679:         ok = 0
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:680:     if not any("被改写" in x for x in validate(compact.replace("右眉有疤", "左眉有疤"), bible=bible)[0]):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:681:         print("FAIL self-test: 外观被改写应报 E14")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:682:         ok = 0
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:684:     # 回归1: 字段行不应灌入 E1 体量
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:685:     hdr_only = "第【1】集\n【所属阶段】：第X幕・（第 1/80 集 ｜ 往返第 N 回合）\n【黄金前3秒钩子】：极端羞辱型（婚礼当众）\n【情绪流变】：受辱 ➔ 隐忍 ➔ 反杀 ➔ 绝命断章\n【本集时长】：108 秒\n[场景]：内景·会所·夜\n[人物]：林辰（隐忍龙王｜三十岁上下，寸头）、陈峰（嚣张富二代｜宽脸浓眉）\n"
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:686:     if net_chars(hdr_only) != 0:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:687:         print("FAIL self-test: 纯字段/标记行应计 0 字，实得", net_chars(hdr_only))
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:688:         ok = 0
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:690:     # 回归2: 以 △ 开场的废镜头剧本，E4 必须拦截
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:691:     boring = "第【1】集\n【本集时长】：4 秒\n[场景]：内景·客厅·日\n[人物]：甲（长子｜圆脸、短发，穿深色短袍）、乙（管家｜窄脸、长发束起，灰色制服）\n△ 他慢慢走进客厅，端起茶杯喝了一口。\n△ 他看了看窗外。\n甲：今天天气不错。\n乙：是啊。\n甲：那先这样。\n乙：好。\n【本集断章卡点】：两人告别。（黑屏）\n"
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:692:     f, w, _ = validate(boring)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:693:     if not any("E4" in x for x in f):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:694:         print("FAIL self-test: △ 开场的废镜头剧本应报 E4")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:695:         ok = 0
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:697:     # 回归3: 漫剧档体量(260~400)与 75 秒拍数应可用
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:698:     anime = (
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:699:         "第【1】集：漫剧\n【情绪流变】：受辱 ➔ 隐忍 ➔ 反杀 ➔ 绝命断章\n[场景]：内景·堂·日\n"
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:700:         "[人物]：甲（长子｜圆脸、短发，眉尾有疤）、乙（管家｜窄脸、长发束起，灰色制服）\n"
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:701:         + "".join(f"△ 第{i}掌落下，发麻。\n" for i in range(34))
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:702:         + "甲：你确定要这么做？\n乙：我确定。\n甲：那就别怪我。\n乙：来吧。\n"
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:703:         "【本集断章卡点】：灯灭人散，只余一击。（黑屏：下滑解锁）\n"
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:704:     )
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:705:     f, w, nc = validate(anime)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:706:     if any("E1" in x for x in f):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:707:         print("FAIL self-test: 漫剧档不应报 E1 区冲突:", [x for x in f if "E1" in x], "体量", nc)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:708:         ok = 0
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:709:     if any("E12" in x for x in f):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:710:         print("FAIL self-test: 漫剧档 75 秒 38 拍不应报 E12:", [x for x in f if "E12" in x])
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:711:         ok = 0
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:713:     # 回归4: 台词硬上限 25
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:714:     longline = "第【1】集\n【本集时长】：4 秒\n[场景]：内景\n[人物]：甲（长子｜圆脸、短发，眉尾有疤）\n△ 拍桌。\n甲：这是超过二十五个字的长复合句用来触发告警检查是否生效一二三四五六七八。\n【本集断章卡点】：黑屏（黑屏）\n"
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:715:     f, w, _ = validate(longline)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:716:     if not any("E2" in x for x in w):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:717:         print("FAIL self-test: >25 字台词应报 E2")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:718:         ok = 0
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:720:     # 回归5: 长档（约3分钟）—— 双回合 + 中段小钩 + 体量 650~850，auto 档自检
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:721:     long_body = "".join(f"△ 巴掌第{i}次扇落。\n" for i in range(82)) + "".join(
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:722:         f"林辰：第{i}句话说完就走。\n" for i in range(8)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:723:     )
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:724:     long_good = (
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:725:         "第【1】集：长档样例（长档·约3分钟）\n【本集时长】：180 秒\n"
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:726:         "[场景]：内景·会所·夜\n[场景]：内景·走廊·夜\n[人物]：林辰（隐忍龙王｜三十岁上下，寸头）、陈峰（嚣张富二代｜宽脸浓眉，金表晃眼）\n"
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:727:         + long_body
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:728:         + "【本集中段小钩】：手机亮起病危通知单，缴费截止今晚，对面按下挂断键。\n"
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:729:         + "△ 林辰反手拧腕，骨裂声起，铁棍滚落。\n"
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:730:         + "【本集断章卡点】：电话那头传来绝望哭嚎，陈峰双腿发抖。（黑屏：下滑解锁第2集）\n"
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:731:     )
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:732:     f, w, nc = validate(long_good)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:733:     if f:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:734:         print("FAIL self-test: 长档样例不应 FAIL:", f, "体量", nc)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:735:         ok = 0
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:736:     if not (NET_LONG_MIN <= nc <= NET_LONG_MAX):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:737:         print(f"FAIL self-test: 长档样例体量 {nc} 应在 {NET_LONG_MIN}~{NET_LONG_MAX}")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:738:         ok = 0
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:739:     # 长档缺中段小钩 → E11
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:740:     f, _, _ = validate(long_good.replace("【本集中段小钩】", "【中段】"))
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:741:     if not any("E11" in x for x in f):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:742:         print("FAIL self-test: 长档缺中段小钩应报 E11")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:743:         ok = 0
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:744:     # 显式 --format long 检标准档样本 → E1 + E11
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:745:     f, w, _ = validate(GOOD, profile="long")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:746:     if not any("E1" in x for x in f):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:747:         print("FAIL self-test: 标准档样本按 long 显式机检应报 E1")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:748:         ok = 0
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:749:     if not any("E11" in x for x in f):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:750:         print("FAIL self-test: 标准档样本按 long 显式机检应报 E11")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:751:         ok = 0
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:752:     # 长档场景上限 3：4 场应报 E3
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:753:     f, _, _ = validate(long_good + "[场景]：内景·车库·夜\n[场景]：内景·天台·夜\n")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:754:     if not any("E3" in x for x in f):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:755:         print("FAIL self-test: 长档 4 场景应报 E3")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:756:         ok = 0
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:758:     # 回归6: E17/E18 爆点密度。合格样本（GOOD）不得报爆点问题；
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:759:     # 全片无冲突动作、只有情绪词与说明的样本，必须同时报空窗与密度不足。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:760:     f, w, _ = validate(GOOD)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:761:     if [x for x in w if x.startswith(("E17", "E18"))]:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:762:         print("FAIL self-test: GOOD 样例不应报 E17/E18:", [x for x in w if x.startswith(("E17", "E18"))])
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:763:         ok = 0
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:764:     flat = (
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:765:         "第【1】集\n【本集时长】：60 秒\n[场景]：内景·书房·日\n"
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:766:         "[人物]：甲（长子｜圆脸、短发，穿深色短袍）\n"
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:767:         + "".join(f"△ 第{i}次他坐在窗边，望着院子出神，神色复杂。\n" for i in range(30))
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:768:         + "【本集断章卡点】：天色转暗。（黑屏）\n"
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:769:     )
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:770:     f, w, _ = validate(flat)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:771:     if not any("E17" in x for x in w):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:772:         print("FAIL self-test: 全片无冲突动作应报 E17 空窗")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:773:         ok = 0
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:774:     if not any("E18" in x for x in w):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:775:         print("FAIL self-test: 爆点密度为 0 应报 E18")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:776:         ok = 0
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:777:     # 情绪词不算爆点：只有「怒/惊/悲」的行不得把空窗填掉。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:778:     if sum(burst_windows("△ 他骤然怒了。\n△ 他惊住。\n", 60)):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:779:         print("FAIL self-test: 单纯情绪词不应计为爆点")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:780:         ok = 0
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:782:     print("[+] self-test PASSED" if ok else "[-] self-test FAILED")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:783:     return 0 if ok else 1
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:786: def parse_args(args):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:787:     """返回 (path, profile, prev_paths, bible_path)；用法错误抛 SystemExit(2)"""
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:788:     path, profile, prevs, bible = None, "auto", [], None
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:789:     i = 0
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:790:     while i < len(args):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:791:         a = args[i]
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:792:         if a == "--prev":
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:793:             i += 1
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:794:             while i < len(args) and not args[i].startswith("--"):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:795:                 prevs.append(args[i])
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:796:                 i += 1
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:797:             continue
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:798:         if a == "--bible":
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:799:             if i + 1 >= len(args):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:800:                 print("[-] --bible 需要人物圣经路径")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:801:                 raise SystemExit(2)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:802:             bible = args[i + 1]
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:803:             i += 1
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:804:         elif a == "--long":
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:805:             profile = "long"
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:806:         elif a == "--manju":
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:807:             profile = "manju"
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:808:         elif a == "--format" or a.startswith("--format="):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:809:             val = a.split("=", 1)[1] if "=" in a else (args[i + 1] if i + 1 < len(args) else "")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:810:             if "=" not in a:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:811:                 i += 1
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:812:             if val not in PROFILES:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:813:                 print(f"[-] --format 只接受 {'/'.join(PROFILES)}，收到「{val}」")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:814:                 raise SystemExit(2)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:815:             profile = val
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:816:         elif a.startswith("--"):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:817:             print(f"[-] 未知参数「{a}」")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:818:             raise SystemExit(2)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:819:         elif path is None:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:820:             path = a
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:821:         i += 1
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:822:     return path, profile, prevs, bible
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:825: def main():
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:826:     args = sys.argv[1:]
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:827:     if not args:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:828:         print(__doc__)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:829:         return 2
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:830:     if args[0] == "--self-test":
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:831:         return self_test()
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:832:     try:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:833:         path, profile, prevs, bible_path = parse_args(args)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:834:     except SystemExit as e:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:835:         return e.code or 2
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:836:     if not path:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:837:         print(__doc__)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:838:         return 2
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:839:     # 友好处理缺文件/编码错误（避免裸 traceback）
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:840:     text = _read_text(path)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:841:     if text is None:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:842:         print(f"[-] 找不到或无法读取剧本文件: {path}")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:843:         return 2
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:844:     prev_texts = []
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:845:     for p in prevs:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:846:         prev_text = _read_text(p)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:847:         if prev_text is None:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:848:             print(f"[-] 找不到或无法读取前集文件: {p}")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:849:             return 2
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:850:         prev_texts.append(prev_text)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:851:     profile = resolve_profile(text, profile)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:852:     bible = _read_bible(bible_path)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:853:     fails, warns, nc = validate(text, prev_texts, profile, bible)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:854:     print(f"== {path}  [{profile} {PROFILES[profile]['label']}]  正文体量≈{nc} ==")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:855:     for x in fails:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:856:         print("[-] FAIL:", x)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:857:     for x in warns:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:858:         print("[!] WARN:", x)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:859:     if fails:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:860:         print("结果: FAILED（修复后重跑）")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:861:         return 1
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:862:     print("结果: PASSED" + ("（含 WARN 请复核）" if warns else ""))
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:863:     return 0
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:866: if __name__ == "__main__":
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_episode.py:867:     sys.exit(main())
````

### `agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py`

Role: historical/optional validator; selected declarations partly injected; fixtures are examples. SHA-256: `00abd1c021ae93637837dcd8497fab50f7a1b7be6871cd5f943605baa8543775`.

````text
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:1: #!/usr/bin/env python3
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:2: """short-drama-factory v3.2 全剧台账机检
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:4: 用法:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:5:     python3 validate_series.py <台账.md> [--episodes 80] [--script-dir 剧本目录]
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:6:     python3 validate_series.py --self-test
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:8: 台账为 markdown 表格文件（templates/ledger.md 格式），四类账：
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:9:     伏笔账 / 人物账 / 道具账 / 世界观规则账
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:11: 总集数 --episodes 决定付费墙区间：标准档 60/80/100 集；长档（约3分钟/集）30/40/50 集
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:12: （1 长档集 ≈ 2 标准集，墙集数减半，见 references/hongguo-beat-sheet.md §二/§四）。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:14: 检查项:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:15:     S1  伏笔"拟收"超期: 状态含 埋/养/未收 且 当前集>拟收+3      WARN
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:16:     S2  伏笔废置: 状态"废"但正文未给废弃说明列               WARN
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:17:     S3  死人开口: 人物账状态含 死/失踪 但剧本目录中其后集数该角色有对白行  FAIL
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:18:     S4  人物无档案: 剧本目录出现【角色】名册外人名            WARN(需--script-dir)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:19:     S5  断章缺失扫描: --script-dir 时逐集查【本集断章卡点】    FAIL(缺)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:20:     S6  付费墙落位: 三档总集数下墙集区间内无"墙"标记行         WARN
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:21:     S7  台账必备四表齐全                                      FAIL(缺表)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:22: 退出码: 0=通过, 1=FAIL, 2=用法错误
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:23: """
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:25: import pathlib
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:26: import re
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:27: import sys
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:29: WALL_RANGES = {
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:30:     60: [(8, 11), (21, 24), (41, 44)],
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:31:     80: [(10, 15), (28, 32), (55, 58)],
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:32:     100: [(13, 19), (35, 40), (68, 73)],
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:33:     # 长档（约 3 分钟/集）：集数减半，墙集区间同步折算
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:34:     30: [(4, 6), (10, 12), (20, 22)],
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:35:     40: [(5, 8), (14, 16), (27, 29)],
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:36:     50: [(7, 10), (17, 20), (34, 37)],
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:37: }
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:38: TABLE_KEYS = {"伏笔": "伏笔账", "人物": "人物账", "道具": "道具账", "规则": "世界观规则账"}
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:41: def _rows(text, section_kw):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:42:     """取某账小节后的 markdown 表格数据行"""
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:43:     m = re.search(r"#+.*?" + section_kw + r".*?\n(.*?)(?=\n#+\s|\Z)", text, re.S)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:44:     if not m:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:45:         return None
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:46:     rows = []
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:47:     for line in m.group(1).splitlines():
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:48:         s = line.strip()
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:49:         if s.startswith("|") and not re.match(r"^\|[\s\-:|]+\|$", s):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:50:             cells = [c.strip() for c in s.strip("|").split("|")]
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:51:             rows.append(cells)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:52:     return rows[1:] if rows else []  # 去表头
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:55: def validate_ledger(text, total_eps=80, scripts=None):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:56:     fails, warns = [], []
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:57:     # S7 四表存在
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:58:     fails.extend(f"S7 台账缺「{kw}」表" for kw in TABLE_KEYS.values() if not re.search(r"#+.*?" + kw, text))
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:59:     # 当前集 = 台账"最后更新集"或剧本最大集数
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:60:     mm = re.search(r"当前集[:：]\s*(\d+)", text)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:61:     cur = int(mm.group(1)) if mm else (max(scripts) if scripts else total_eps)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:63:     # S1/S2 伏笔账
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:64:     fb = _rows(text, "伏笔") or []
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:65:     for r in fb:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:66:         if len(r) < 5:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:67:             continue
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:68:         plan, state = r[3], r[4].strip()
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:69:         try:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:70:             pn = int(plan)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:71:         except ValueError:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:72:             warns.append(f"S1 伏笔「{r[1][:12]}」拟收集数非数字: {plan}")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:73:             continue
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:74:         # 状态宽松匹配: 埋/养/未收 归为待收; "收"开头视为已收
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:75:         is_open = ("埋" in state or "养" in state or "未收" in state) and not state.startswith("收")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:76:         if is_open and cur > pn + 3:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:77:             warns.append(f"S1 伏笔「{r[1][:12]}」超期未收(拟收{pn}集,现{cur}集,状态{state})")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:78:         if state.startswith("废") and (len(r) < 6 or not r[5]):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:79:             warns.append(f"S2 伏笔「{r[1][:12]}」标废但未写原因")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:81:     # S3 死人开口
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:82:     dead = {}
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:83:     for r in _rows(text, "人物") or []:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:84:         if len(r) < 3:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:85:             continue
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:86:         if re.search(r"死|殒|失踪", r[2]):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:87:             mm2 = re.search(r"(\d+)", r[4] if len(r) > 4 else r[2])
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:88:             dead[r[0].strip()] = int(mm2.group(1)) if mm2 else cur
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:89:     if scripts:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:90:         for ep in sorted(scripts):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:91:             for name, at in dead.items():
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:92:                 if ep > at:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:93:                     body = scripts[ep]
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:94:                     if re.search(r"^" + re.escape(name[:4]) + r"(\(|（|[:：])", body, re.M):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:95:                         fails.append(f"S3 「{name}」第{at}集后状态死亡/失踪，但第{ep}集有对白")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:97:     # S4 名册外角色
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:98:     roster = {r[0].strip() for r in (_rows(text, "人物") or []) if len(r) > 0}
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:99:     if scripts and roster:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:100:         NOISE = {
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:101:             "第",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:102:             "场景",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:103:             "人物",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:104:             "本集",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:105:             "所属",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:106:             "黄金",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:107:             "情绪",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:108:             "备注",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:109:             "接上",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:110:             "声音",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:111:             "旁白",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:112:             "画外音",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:113:             "内心独白",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:114:             "镜头",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:115:             "字幕",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:116:             "提示",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:117:             "音效",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:118:         }
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:119:         for ep in sorted(scripts):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:120:             seen = set()
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:121:             for m2 in re.finditer(
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:122:                 r"^([\u4e00-\u9fa5A-Za-z0-9]{1,8})(?:（[^）]*）|\([^)]*\))?\s*[:：]", scripts[ep], re.M
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:123:             ):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:124:                 nm = m2.group(1)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:125:                 if nm in NOISE or nm in seen:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:126:                     continue
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:127:                 seen.add(nm)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:128:                 if nm not in roster and not any(nm in x or x in nm for x in roster):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:129:                     warns.append(f"S4 第{ep}集台词角色「{nm}」不在人物账名册")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:131:     # S5 断章缺失
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:132:     if scripts:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:133:         fails.extend(
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:134:             f"S5 第{ep}集缺【本集断章卡点】"
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:135:             for ep in sorted(scripts)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:136:             if not re.search(r"【本集断章卡点】|\[本集断章", scripts[ep])
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:137:         )
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:139:     # S6 付费墙标记
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:140:     ranges = WALL_RANGES.get(total_eps, WALL_RANGES[80])
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:141:     # 收集台账中"墙+集数"标记: 如 "一级墙 第12集" 或 "第12集(墙)"
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:142:     marks = []
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:143:     for m in re.finditer(r"墙[^\n]{0,12}?(\d+)\s*[-~至]?\s*(\d+)?", text):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:144:         marks.append(int(m.group(1)))
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:145:         if m.group(2):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:146:             marks.append(int(m.group(2)))
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:147:     for lo, hi in ranges:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:148:         if not any(lo <= x <= hi for x in marks):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:149:             warns.append(f"S6 未见付费墙落在第{lo}~{hi}集区间(三档各需一条'X级墙 第N集'标记)")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:150:     return fails, warns, cur
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:153: LEDGER_GOOD = """# 台账：demo 项目
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:154: 当前集: 30
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:156: ## 伏笔账
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:157: | ID | 内容 | 埋于 | 拟收 | 状态 | 备注 |
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:158: |---|---|---|---|---|---|
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:159: | FB-01 | 旧怀表 | 3 | 28 | 收 | 已当众展开 |
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:160: | FB-02 | 神秘来电 | 12 | 31 | 养 | 反派内讧线 |
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:162: ## 人物账
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:163: | 角色 | 首出 | 状态 | 关系 | 变动集 | 备注 |
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:164: |---|---|---|---|---|---|
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:165: | 林辰 | 1 | 存活 | 主角 | 30 | |
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:166: | 陈峰 | 1 | 死亡 | 敌 | 25 | 第25集坠楼 |
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:168: ## 道具账
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:169: | 道具 | 持有 | 状态 | 变动集 |
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:170: |---|---|---|---|
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:171: | 玄铁令 | 林辰 | 怀中 | 12 |
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:173: ## 世界观规则账
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:174: | 规则 | 确立集 | 引用集 | 违反 |
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:175: |---|---|---|---|
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:176: | 龙王令只一次 | 12 | 25 | 否 |
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:178: 付费墙落位: 一级墙 第12集(中点转换) / 二级墙 第30集 / 三级墙 第56集
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:179: """
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:181: EP_GOOD = """第【3】集
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:182: [场景]：内景·大堂
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:183: △ 巴掌甩到半空停住。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:184: 陈峰：签了它。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:185: 林辰：你确定？
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:186: 【本集断章卡点】：门外齐跪，"参见殿下"喊到一半——（黑屏）
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:187: """
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:188: EP_BAD = """第【4】集
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:189: [场景]：内景·大堂
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:190: △ 对峙。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:191: 林辰：滚。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:192: 陈峰：好。
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:193: """
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:196: def self_test():
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:197:     ok = 1
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:198:     scripts = {3: EP_GOOD, 4: EP_BAD}
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:199:     f, w, _cur = validate_ledger(LEDGER_GOOD, 80, scripts)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:200:     if not any("S5" in x and "第4集" in x for x in f):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:201:         print("FAIL self-test: 第4集缺断章应报 S5:", f)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:202:         ok = 0
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:203:     if any("S1" in x for x in w):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:204:         print("FAIL self-test: 未超期不应报 S1:", w)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:205:         ok = 0
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:206:     # 死人开口: 给第30集加陈峰对白
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:207:     scripts2 = {
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:208:         3: EP_GOOD,
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:209:         4: EP_BAD,
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:210:         30: "第【30】集\n[场景]：内景·大宅\n△ 对峙。\n陈峰（阴笑）：我回来了。\n【本集断章卡点】：灯灭。（黑屏）\n",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:211:     }
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:212:     f2, _, _ = validate_ledger(LEDGER_GOOD, 80, scripts2)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:213:     if not any("S3" in x for x in f2):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:214:         print("FAIL self-test: 死人开口应报 S3:", f2)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:215:         ok = 0
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:216:     if any("S5" in x and "第30集" in x for x in f2):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:217:         print("FAIL self-test: 第30集有断章不该报 S5")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:218:         ok = 0
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:219:     f3, _, _ = validate_ledger("空台账", 80)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:220:     if len([x for x in f3 if x.startswith("S7")]) < 4:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:221:         print("FAIL self-test: 空台账应报 4 条 S7:", f3)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:222:         ok = 0
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:224:     # 回归: S1 状态宽松(已埋/未收 也算待收) + S4 噪音名过滤
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:225:     led2 = LEDGER_GOOD.replace(
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:226:         "| FB-02 | 神秘来电 | 12 | 31 | 养 | 反派内讧线 |", "| FB-02 | 神秘来电 | 12 | 8 | 已埋 | 反派内讧线 |"
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:227:     )
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:228:     _f4, w4, _ = validate_ledger(led2, 80, scripts)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:229:     if not any(("S1" in x and "FB" not in x) or "神秘来电" in x for x in w4):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:230:         print("FAIL self-test: 状态'已埋'超期应报 S1:", w4)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:231:         ok = 0
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:232:     ep_noise = {
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:233:         5: "第【5】集\n[场景]：内景\n△ 拍桌。\n声音：轰鸣。\n林辰：谁？\n陈峰：我。\n【本集断章卡点】：黑屏（黑屏）\n"
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:234:     }
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:235:     _, w5, _ = validate_ledger(LEDGER_GOOD, 80, ep_noise)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:236:     if any("「声音」" in x for x in w5):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:237:         print("FAIL self-test: '声音:' 旁白不应报 S4:", w5)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:238:         ok = 0
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:240:     # 回归: S4 同集同角色多行台词只报一次(去重)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:241:     ep_dup = {
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:242:         9: "第【9】集\n[场景]：内景\n△ 对峙。\n陌生人：你是谁？\n陌生人：说话！\n陌生人：再不说我动手了。\n林辰：别急。\n【本集断章卡点】：黑屏（黑屏）\n"
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:243:     }
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:244:     _, w6, _ = validate_ledger(LEDGER_GOOD, 80, ep_dup)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:245:     dup_cnt = sum(1 for x in w6 if "「陌生人」" in x)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:246:     if dup_cnt != 1:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:247:         print(f"FAIL self-test: S4 同名角色应只报 1 次，实得 {dup_cnt}", w6)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:248:         ok = 0
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:250:     # 回归: 长档付费墙区间（40 集长档：一级 5~8 / 二级 14~16 / 三级 27~29）
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:251:     led_long = LEDGER_GOOD.replace(
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:252:         "付费墙落位: 一级墙 第12集(中点转换) / 二级墙 第30集 / 三级墙 第56集",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:253:         "付费墙落位: 一级墙 第6集(中点转换) / 二级墙 第15集 / 三级墙 第28集",
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:254:     )
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:255:     _, w7, _ = validate_ledger(led_long, 40)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:256:     if any("S6" in x for x in w7):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:257:         print("FAIL self-test: 长档 40 集墙落位不应报 S6:", w7)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:258:         ok = 0
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:259:     _, w8, _ = validate_ledger(LEDGER_GOOD, 40)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:260:     if not any("S6" in x for x in w8):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:261:         print("FAIL self-test: 标准档墙集数按长档 40 集核对应报 S6:", w8)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:262:         ok = 0
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:264:     print("[+] self-test PASSED" if ok else "[-] self-test FAILED")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:265:     return 0 if ok else 1
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:268: def main():
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:269:     args = sys.argv[1:]
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:270:     if not args:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:271:         print(__doc__)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:272:         return 2
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:273:     if args[0] == "--self-test":
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:274:         return self_test()
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:275:     try:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:276:         led = pathlib.Path(args[0]).read_text(encoding="utf-8")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:277:     except FileNotFoundError:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:278:         print(f"[-] 找不到台账文件: {args[0]}")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:279:         return 2
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:280:     except UnicodeDecodeError:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:281:         print(f"[-] 台账不是 UTF-8 文本: {args[0]}")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:282:         return 2
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:283:     total = 80
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:284:     if "--episodes" in args:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:285:         try:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:286:             total = int(args[args.index("--episodes") + 1])
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:287:         except (IndexError, ValueError):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:288:             print("[-] --episodes 需要一个整数")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:289:             return 2
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:290:     scripts = None
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:291:     if "--script-dir" in args:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:292:         try:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:293:             d = pathlib.Path(args[args.index("--script-dir") + 1])
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:294:         except IndexError:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:295:             print("[-] --script-dir 需要一个目录路径")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:296:             return 2
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:297:         if not d.is_dir():
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:298:             print(f"[-] 剧本目录不存在: {d}")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:299:             return 2
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:300:         scripts = {}
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:301:         for p in sorted(d.glob("*.md")):
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:302:             m = re.search(r"(\d+)", p.stem)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:303:             if m:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:304:                 try:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:305:                     scripts[int(m.group(1))] = p.read_text(encoding="utf-8")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:306:                 except UnicodeDecodeError:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:307:                     print(f"[-] 跳过非 UTF-8 剧本: {p}")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:308:     fails, warns, cur = validate_ledger(led, total, scripts)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:309:     print(f"== {args[0]}  总集数={total} 当前集={cur} ==")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:310:     for x in fails:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:311:         print("[-] FAIL:", x)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:312:     for x in warns:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:313:         print("[!] WARN:", x)
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:314:     if fails:
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:315:         print("结果: FAILED")
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:316:         return 1
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:317:     print("结果: PASSED" + ("（含 WARN）" if warns else ""))
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:318:     return 0
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:321: if __name__ == "__main__":
agent_runtime_profile/.claude/skills/short-drama-factory/scripts/validate_series.py:322:     sys.exit(main())
````

### `agent_runtime_profile/.claude/skills/short-drama-factory/SKILL.md`

Role: default input for applicable artifact/stage; internal examples remain illustrative. SHA-256: `57c91bd31824a45aaa09bda4ef791a21e91768f76b22ae51b96e290a2d370d73`.

````text
agent_runtime_profile/.claude/skills/short-drama-factory/SKILL.md:1: ---
agent_runtime_profile/.claude/skills/short-drama-factory/SKILL.md:2: name: short-drama-factory
agent_runtime_profile/.claude/skills/short-drama-factory/SKILL.md:3: version: 4.0.0
agent_runtime_profile/.claude/skills/short-drama-factory/SKILL.md:4: updated: 2026-11-22
agent_runtime_profile/.claude/skills/short-drama-factory/SKILL.md:5: description: 原创短剧工厂，编排强文本模型生成系列工件、分集规划、剧本和台账并原样入库。写作规则与历史由工具自动装配，默认不执行后检或自动返修。
agent_runtime_profile/.claude/skills/short-drama-factory/SKILL.md:6: ---
agent_runtime_profile/.claude/skills/short-drama-factory/SKILL.md:8: # 短剧工厂
agent_runtime_profile/.claude/skills/short-drama-factory/SKILL.md:10: ## 编排边界
agent_runtime_profile/.claude/skills/short-drama-factory/SKILL.md:12: 本技能读一次即可。Agent 负责明确任务、调用生成工具、暂存与交付；强文本模型负责写作，服务端负责装配规则和系列上下文。
agent_runtime_profile/.claude/skills/short-drama-factory/SKILL.md:14: 正常创作不读取或搜索应用的 server/、lib/、测试、数据库结构、工具实现或开发文档，不以检查源码理解接口。使用工具声明中的参数和回执即可；工具未加载时按工具名发现，不扫描文件寻找实现。
agent_runtime_profile/.claude/skills/short-drama-factory/SKILL.md:16: 不逐份读取 references、templates、examples 或全部历史正文，不重复拼入 prompt。生成工具每次自动读取项目保存的技能、对应规则和系列资料。只有回执明确缺少或裁剪了本任务必需的具体项目资料时，最多补读该份已定位资料；正常缺失的待生成工件直接生成，不搜索仓库。工具调用确实失败时依据错误处理，不猜测源码行为。
agent_runtime_profile/.claude/skills/short-drama-factory/SKILL.md:18: ## 默认流程
agent_runtime_profile/.claude/skills/short-drama-factory/SKILL.md:20: 1. 从用户简报和当前目标确定 episode、artifact_kind 与任务。用户已给目标时直接使用；必要时仅查询一次项目或工件清单，确认已有系列工件，不逐份打开。
agent_runtime_profile/.claude/skills/short-drama-factory/SKILL.md:21: 2. 调用 `generate_short_drama_factory`。已有系列沿用设置；首批缺少人物圣经、大纲时先生成。按分集规划 → 正文 → 更新台账顺序调用，本会话新生成但尚未入库的分集规划，在生成正文时通过 `episode_plan_text` 传入完整原文，不粘贴到 prompt；服务端只使用该版本，不加载磁盘旧规划。其他尚未入库的系列工件仍通过任务说明交接。
agent_runtime_profile/.claude/skills/short-drama-factory/SKILL.md:22: 3. 将工具返回原文用 Write 原样暂存到项目 `drafts/short_drama/`，不手工改写，不重复读取已在当前会话中的原文。
agent_runtime_profile/.claude/skills/short-drama-factory/SKILL.md:23: 4. 本批完成立即调用 `ingest_short_drama_artifacts`，每项只传 path。路径、版本或缺件错误按回执修正交付参数，不研究实现。
agent_runtime_profile/.claude/skills/short-drama-factory/SKILL.md:25: 默认不执行机检、独立合规审核、医生精修、返修或重新生成，不请求质量确认。用户明确要求审查或修改时才使用对应 stage。供应商余额、鉴权等实际调用错误如实报告，不能伪造生成结果。
agent_runtime_profile/.claude/skills/short-drama-factory/SKILL.md:27: ## 生成接口
agent_runtime_profile/.claude/skills/short-drama-factory/SKILL.md:29: 工具：`generate_short_drama_factory`
agent_runtime_profile/.claude/skills/short-drama-factory/SKILL.md:31: - `episode`：目标集正整数。
agent_runtime_profile/.claude/skills/short-drama-factory/SKILL.md:32: - `artifact_kind`：episode_plan / episode / ledger / character_bible / series_outline / report。
agent_runtime_profile/.claude/skills/short-drama-factory/SKILL.md:33: - `stage`：默认 write；仅用户明确要求时用 review / revise / compliance。
agent_runtime_profile/.claude/skills/short-drama-factory/SKILL.md:34: - `prompt`：当前目标、用户简报、已确认的项目档位和总集数，以及同会话尚未入库的系列工件。不要在此重复粘贴分集规划、规则或历史。
agent_runtime_profile/.claude/skills/short-drama-factory/SKILL.md:35: - `episode_plan_text`：仅正文 episode 使用。本次明确选定的完整分集规划；同会话新规划必须通过此字段传入。省略时沿用已入库规划，不自动读取 drafts 或猜测最新文件。生成新规划时不传此字段，也不继承本集旧规划与旧分段预算。
agent_runtime_profile/.claude/skills/short-drama-factory/SKILL.md:36: - `artifact`：可选记账标签，如 episode_08。
agent_runtime_profile/.claude/skills/short-drama-factory/SKILL.md:38: 例如续写第8集规划：
agent_runtime_profile/.claude/skills/short-drama-factory/SKILL.md:40: ```json
agent_runtime_profile/.claude/skills/short-drama-factory/SKILL.md:41: {"episode":8,"artifact_kind":"episode_plan","stage":"write","artifact":"episode_plan_08","prompt":"沿用本项目已有系列与档位，生成第8集规划，承接前集并明确本集兑现目标。"}
agent_runtime_profile/.claude/skills/short-drama-factory/SKILL.md:42: ```
agent_runtime_profile/.claude/skills/short-drama-factory/SKILL.md:44: 回执 `text` 是原文，`context_evidence` 是实际上下文来源及缺失/裁剪提示，`plan_selection` 记录唯一规划的来源与 hash，`output_revision` 是输出版本。不期待 readiness 字段，不为核对回执去搜索实现。候选检索不等于事实已确认。
agent_runtime_profile/.claude/skills/short-drama-factory/SKILL.md:46: ## 工件与交付
agent_runtime_profile/.claude/skills/short-drama-factory/SKILL.md:48: 系列工件：character-bible.md、series-outline.md、ledger.md。
agent_runtime_profile/.claude/skills/short-drama-factory/SKILL.md:49: 本集：episode-plan/episode_NN.plan.md、episodes/episode_NN.md。
agent_runtime_profile/.claude/skills/short-drama-factory/SKILL.md:50: 历史可选报告：reports/episode_NN.machine.md、compliance/episode_NN.compliance.md；默认不生成。
agent_runtime_profile/.claude/skills/short-drama-factory/SKILL.md:52: NN 至少两位。首批提交缺失的系列工件，每集同批提交规划和正文，并随批提交更新台账。正式源稿只通过入库工具保存，不写正式 source 或原生 JSON。只有入库成功才汇报落库完成。
agent_runtime_profile/.claude/skills/short-drama-factory/SKILL.md:54: ## 写作规则归属
agent_runtime_profile/.claude/skills/short-drama-factory/SKILL.md:56: 单集规划与正文生成前，工具完整加载 `references/golden-3s-hook-library.md` 的40个分时示例。规划按已确认剧情选型，正文直接兑现0—3秒冲突并输出 `【开场节拍】`；缺少案例库时不能降级为自由发挥。此安排在本次写作内完成，不另开生成后审查或返修。
agent_runtime_profile/.claude/skills/short-drama-factory/SKILL.md:58: `references/generation-contract.md` 是规划与正文共用、完整加载的创作与交接契约，八项质量要求覆盖开场、人物、对白、升级、因果、兑现、体量和表演；其“同一次写作中的执行方式”及十一组正反例说明如何展开回合、选择诱因、操作前提与核实行动，规划和正文都必须直接体现；示例只迁移写法，不把示例事实带入项目；不以字数、句数或头部时长代替质量。`templates/episode-format.md` 是输出格式。它们由服务端交给强文本模型，编排 Agent 不必再打开。项目设置保存的技能与规则按实际项目版本读取。
agent_runtime_profile/.claude/skills/short-drama-factory/SKILL.md:60: 立项、全剧大纲、分集、单集、连写均使用上述工件类型表达任务。档位和总集数沿用用户及已有项目设置，不能用默认结构覆盖。剧本之外的资产、机械分镜、提示词和视频属于后续独立步骤，不在写作时调用。
agent_runtime_profile/.claude/skills/short-drama-factory/SKILL.md:62: ## 保留事实与展开内容
agent_runtime_profile/.claude/skills/short-drama-factory/SKILL.md:64: 系列世界观、人物身份动机、已成立事件、信息揭示边界及成果不能因写作优化被推翻。规划的摘要、示例对白和粗略分段不是逐字剧本；正文应在这些事实边界内充分展开阻碍、有效对白、核实、选择与后果，不把“严格依据规划”执行成照抄或缩写提纲。问答必须有对应前提，人物登记的信息必须先得到；不增加新机制来修补缺口。
agent_runtime_profile/.claude/skills/short-drama-factory/SKILL.md:66: 这些要求在同次写作中落实，不另开审查、评分、自动返修或历史稿件修改。
agent_runtime_profile/.claude/skills/short-drama-factory/SKILL.md:68: 写作时遵守共同契约的事实层级和触发条件：世界规则不被规划建议或人物话语改写，动作完成标准不偷换，语言指纹服从当前问答意图。主动性不要求人物先完成本应遗漏的动作。示例用于跨题材迁移，不针对单个项目添加规则或自动修改已有设定。
````

### `agent_runtime_profile/.claude/skills/short-drama-factory/templates/episode-format.md`

Role: default input for applicable artifact/stage; internal examples remain illustrative. SHA-256: `1e4efd613c755b0d536d7fd81faed30c0a5083d8443b801771cb2b8a70235aec`.

````text
agent_runtime_profile/.claude/skills/short-drama-factory/templates/episode-format.md:1: # 剧本源稿与制作交接格式
agent_runtime_profile/.claude/skills/short-drama-factory/templates/episode-format.md:3: 创作约束以 `references/generation-contract.md` 为准；本模板只定义交付格式。正文直接交付，不执行生成后机检、审核或自动返修。
agent_runtime_profile/.claude/skills/short-drama-factory/templates/episode-format.md:5: ```text
agent_runtime_profile/.claude/skills/short-drama-factory/templates/episode-format.md:6: 第【N】集：【集名】（已选档位）
agent_runtime_profile/.claude/skills/short-drama-factory/templates/episode-format.md:7: 【所属阶段】：沿用已确认系列结构
agent_runtime_profile/.claude/skills/short-drama-factory/templates/episode-format.md:8: 【黄金前3秒钩子】：H编号，依据本集事实的触发、可感知结果与继续看的问题
agent_runtime_profile/.claude/skills/short-drama-factory/templates/episode-format.md:9: 【开场节拍】：B1=0-0.2秒；B2=0-2.2秒；B3=2.2-2.5秒
agent_runtime_profile/.claude/skills/short-drama-factory/templates/episode-format.md:10: 【情绪流变】：情绪变化，不写操作步骤
agent_runtime_profile/.claude/skills/short-drama-factory/templates/episode-format.md:11: 【本集时长】：目标秒数（目标值，不冒称已验证）
agent_runtime_profile/.claude/skills/short-drama-factory/templates/episode-format.md:12: 【本集结构】：本集兑现及后续新问题
agent_runtime_profile/.claude/skills/short-drama-factory/templates/episode-format.md:14: [场景]：内景·地点·日｜稳定可见的环境
agent_runtime_profile/.claude/skills/short-drama-factory/templates/episode-format.md:15: [人物]：角色名（本集状态｜人物圣经中的外观）
agent_runtime_profile/.claude/skills/short-drama-factory/templates/episode-format.md:16: [道具]：道具全名｜稳定外观及必要起始状态
agent_runtime_profile/.claude/skills/short-drama-factory/templates/episode-format.md:18: △ 首帧已成立的地点、人物与关键物状态，不先安排准备动作。
agent_runtime_profile/.claude/skills/short-drama-factory/templates/episode-format.md:19: 角色名（表演提示）：触发冲突的短对白。
agent_runtime_profile/.claude/skills/short-drama-factory/templates/episode-format.md:20: △ 与该对白有原文因果的即时可见结果，留下本集要追问的问题。
agent_runtime_profile/.claude/skills/short-drama-factory/templates/episode-format.md:21: 另一角色：钩子兑现后针对冲突反驳、追问或提出证据。
agent_runtime_profile/.claude/skills/short-drama-factory/templates/episode-format.md:22: △ 关键证据被展示或交换，明确参与者与结果。
agent_runtime_profile/.claude/skills/short-drama-factory/templates/episode-format.md:23: 角色名：说明证据如何改变条件，并作出选择。
agent_runtime_profile/.claude/skills/short-drama-factory/templates/episode-format.md:25: 【本集中段小钩】：长档使用，明确改变后续选择的新信息。
agent_runtime_profile/.claude/skills/short-drama-factory/templates/episode-format.md:27: △ 下一已登记地点，人物及持物承接前场结束状态。
agent_runtime_profile/.claude/skills/short-drama-factory/templates/episode-format.md:28: 角色名：承接前场结果，推动新的攻防。
agent_runtime_profile/.claude/skills/short-drama-factory/templates/episode-format.md:30: 【本集断章卡点】：正文已经建立且仍可见的画面与新后果。
agent_runtime_profile/.claude/skills/short-drama-factory/templates/episode-format.md:31: ```
agent_runtime_profile/.claude/skills/short-drama-factory/templates/episode-format.md:33: ## 解析与声音约定
agent_runtime_profile/.claude/skills/short-drama-factory/templates/episode-format.md:35: - 人物和道具的稳定外观全局登记一次，新增资产补登记；同名资产不因场景变化重复定义。
agent_runtime_profile/.claude/skills/short-drama-factory/templates/episode-format.md:36: - 资产登记和分镜引用只取显式 `[人物]` / `[场景]` / `[道具]` 清单。正文或描述里出现的清单外物件、角色、地点不补登记、不追加引用、不要求用户补齐；保持原文叙事，不因此改写正文。开合、倒扣等状态不另建资产身份。
agent_runtime_profile/.claude/skills/short-drama-factory/templates/episode-format.md:37: - `[场景]` 可先统一列出，正文换场动作行明确点名已登记地点，不只写“切下一场”。
agent_runtime_profile/.claude/skills/short-drama-factory/templates/episode-format.md:38: - 每句可听声音使用独立的“说话人（状态）：台词”行；说话人名称跨集一致，表演提示放括号内。
agent_runtime_profile/.claude/skills/short-drama-factory/templates/episode-format.md:39: - 电话使用“已知角色（画外·手机内）：原话”；身份未知时使用稳定声音名。录音使用“录音男声（画外·播放器内）：原话”，不要只把声音埋在动作行中，不把设备内声音写成现场角色出镜。
agent_runtime_profile/.claude/skills/short-drama-factory/templates/episode-format.md:40: - 动作和对白按原文顺序承接，动作可与口播并行；独立操作需要顺序时间时写清先后。声明时长作为整集制作预算，下游结合实际口播和动作内容分配；不能平均切镜、压缩对白或补写剧情来凑时长。
agent_runtime_profile/.claude/skills/short-drama-factory/templates/episode-format.md:41: - 关键文字说明所属物件，用对白传达必要推理；不依赖视频生成准确的小字。不得在断章新增正文没有的屏幕消息、交易条件或物件位置。
agent_runtime_profile/.claude/skills/short-drama-factory/templates/episode-format.md:42: - 不预写镜号、宫格、K帧或视频运镜；这些由后续分镜与提示词负责。剧情、对白、资产身份和关键状态由源稿确定。
agent_runtime_profile/.claude/skills/short-drama-factory/templates/episode-format.md:44: ## 开场节拍
agent_runtime_profile/.claude/skills/short-drama-factory/templates/episode-format.md:46: 上面 B1—B3 的秒数只是格式示例，必须按实际正文、正常语速与单个动作可实现时间填写。B编号只数正文中的 `△` 动作行与独立对白行，不数标题、标记行或头部字段；从B1连续编号，覆盖实际钩子的全部开头 beat，最后一个结束不超过3秒。开始时间可重叠以表达首帧静态状态与对白并行，不代表人物可以同时完成有先后关系的操作。
agent_runtime_profile/.claude/skills/short-drama-factory/templates/episode-format.md:48: 钩子库的选型结果在分集规划中说明；正文只保存已选方案、开场节拍和可制作内容，不输出候选评分或检查报告。开场所需的背景与初始道具摆放放在声明和首帧状态中；不能在选定钩子之前插入额外动作行。相同源稿的开场节拍应在机械分镜和后续分镜提示词中保持，不由制作步骤临时另编剧情。
````

### `agent_runtime_profile/.claude/skills/short-drama-factory/templates/ledger.md`

Role: default input for applicable artifact/stage; internal examples remain illustrative. SHA-256: `afbbe843dd8bb03779298f8a36ff66eb0ff82deda3ddf238fb3377fae5717254`.

````text
agent_runtime_profile/.claude/skills/short-drama-factory/templates/ledger.md:1: # 台账：《项目名》
agent_runtime_profile/.claude/skills/short-drama-factory/templates/ledger.md:2: 当前集: 0
agent_runtime_profile/.claude/skills/short-drama-factory/templates/ledger.md:3: 总集数: 80
agent_runtime_profile/.claude/skills/short-drama-factory/templates/ledger.md:4: 档位: 标准档    # 标准档 60/80/100 集（90～120 秒）｜ 长档 30/40/50 集（165～195 秒）｜ 漫剧档 60～90 秒
agent_runtime_profile/.claude/skills/short-drama-factory/templates/ledger.md:5: 流派: 情绪流/剧情流
agent_runtime_profile/.claude/skills/short-drama-factory/templates/ledger.md:6: 情绪契约: （一句话，全剧不变的那口气）
agent_runtime_profile/.claude/skills/short-drama-factory/templates/ledger.md:7: 单元划分: A(1-__) / B(__-__) / C(__-__)  # 一个矛盾≤30集（长档按内容量折半：一单元 10～15 集）
agent_runtime_profile/.claude/skills/short-drama-factory/templates/ledger.md:9: ## 伏笔账
agent_runtime_profile/.claude/skills/short-drama-factory/templates/ledger.md:10: | ID | 内容 | 埋于 | 拟收 | 状态 | 备注 |
agent_runtime_profile/.claude/skills/short-drama-factory/templates/ledger.md:11: |---|---|---|---|---|---|
agent_runtime_profile/.claude/skills/short-drama-factory/templates/ledger.md:12: | FB-01 |  |  |  | 埋 |  |
agent_runtime_profile/.claude/skills/short-drama-factory/templates/ledger.md:14: ## 人物账
agent_runtime_profile/.claude/skills/short-drama-factory/templates/ledger.md:15: | 角色 | 首出 | 状态 | 关系现值 | 变动集 | 备注 |
agent_runtime_profile/.claude/skills/short-drama-factory/templates/ledger.md:16: |---|---|---|---|---|---|
agent_runtime_profile/.claude/skills/short-drama-factory/templates/ledger.md:17: |  | 1 | 存活 |  |  |  |
agent_runtime_profile/.claude/skills/short-drama-factory/templates/ledger.md:19: ## 道具账
agent_runtime_profile/.claude/skills/short-drama-factory/templates/ledger.md:20: | 道具 | 持有 | 状态 | 变动集 |
agent_runtime_profile/.claude/skills/short-drama-factory/templates/ledger.md:21: |---|---|---|---|
agent_runtime_profile/.claude/skills/short-drama-factory/templates/ledger.md:22: |  |  |  |  |
agent_runtime_profile/.claude/skills/short-drama-factory/templates/ledger.md:24: ## 世界观规则账
agent_runtime_profile/.claude/skills/short-drama-factory/templates/ledger.md:25: | 规则 | 确立集 | 引用集 | 违反 |
agent_runtime_profile/.claude/skills/short-drama-factory/templates/ledger.md:26: |---|---|---|---|
agent_runtime_profile/.claude/skills/short-drama-factory/templates/ledger.md:27: |  |  |  | 否 |
agent_runtime_profile/.claude/skills/short-drama-factory/templates/ledger.md:29: ## 往返回合表（情绪流项目必填·每单元一张）
agent_runtime_profile/.claude/skills/short-drama-factory/templates/ledger.md:30: > 长档项目：集区间按「1 长档集 ≈ 2 标准集」折算；长档一集内含两拍（回合A/回合B）+ 中段小钩，回合尾断章仍按回合记。
agent_runtime_profile/.claude/skills/short-drama-factory/templates/ledger.md:31: | 回合 | 集区间 | 证据档/内容 | 反驳档/内容 | 回合尾断章 |
agent_runtime_profile/.claude/skills/short-drama-factory/templates/ledger.md:32: |---|---|---|---|---|
agent_runtime_profile/.claude/skills/short-drama-factory/templates/ledger.md:33: | 1 | 1-3 | 档1： | 档1： |  |
agent_runtime_profile/.claude/skills/short-drama-factory/templates/ledger.md:35: ## 付费墙落位
agent_runtime_profile/.claude/skills/short-drama-factory/templates/ledger.md:36: 一级墙 第__集（中点转换/首次亮底牌前0.5秒）
agent_runtime_profile/.claude/skills/short-drama-factory/templates/ledger.md:37: 二级墙 第__集
agent_runtime_profile/.claude/skills/short-drama-factory/templates/ledger.md:38: 三级墙 第__集
````

### `agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md`

Role: source rewrite instruction/reference. SHA-256: `fa087f1f8f30404d195ecbb8a527d251b42b0ec96e50fac482b9de5c6ab4a132`.

````text
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:1: <!-- 本文件是原文改剧本的唯一写作 skill。服务端在生成剧本时逐字读取这份项目内文件；修改后下一次生成立即生效。 -->
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:3: # 原文改剧本
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:5: 原文是唯一故事事实来源。但**忠实的是情节功能，不是逐字复刻**：原文一个事件承担什么功能
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:6: （主角被当众轻视、权威公布结果、关系出现裂缝），就忠实这个功能；在功能范围内用原文已有的
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:7: 素材重新组织节奏，不算乱写；跳出功能去编新冲突，才算乱写。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:9: ## 忠实原文：可以做什么、不可以做什么
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:11: ### 1. 取舍优先级（从高到低）
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:13: 1. **不可动**：原文的事件顺序、因果链、最终结果、人物关系、身份与世界观设定。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:14: 2. **可动（表达层）**：原文已有的台词和动作可以拆句、拆拍、调整表述顺序；意思不变，不新增事实。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:15: 3. **密度不够时按这个顺序补**：
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:16:    1) 先铺原文已有的非语言反应（表情、后退、沉默、手部动作、围观者反应）；
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:17:    2) 再用原文已有的对白拆成来回（问答、追问、打断，每个来回要有新增量）；
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:18:    3) 再把连接件压缩、非爆点段落快进；
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:19:    4) 三条做完仍不达标，**保留原文结构，接受这一集密度偏低**，不注水。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:20: 4. **任何时候都不做**：为了达标新增台词、新增冲突、新增人物、新增动作结果，或把后文冲突前置。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:22: ### 2. 判断标准：什么算“原文已有”
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:24: - **原文已写**：可以直接拆拍、铺拍、换表述顺序。例：原文写“指甲刺进掌心”，可以拆成
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:25:   “手指收紧”“指甲压进掌心”“指节发白”三拍，因为三拍都在演同一个动作。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:26: - **原文直接引起**：可以由已有事件直接推出、不需要新增因果的非语言反应。例：原文写“人群哄笑”，
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:27:   可以写“前排一人笑弯了腰”“有人抬手戳指”；但不能新增“某人喊出原文没有的台词”或“有人冲上来推搡”。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:28: - **原文只有一句反应**：可以拆成“起—停—变”三拍，只要每拍都在同一功能内推进。例：原文写
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:29:   “他看了她一眼”，可以拆成“抬眼”“目光停住”“移开视线”；不能新增“他转身离开”“她追上去”。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:30: - **原文没有的**：不能写。哪怕它更爽、更符合节奏，也不能补。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:32: **铺拍不是注水**：铺拍是同一功能内每拍都有新增量（新压力、新反应、新关系变化、新信息）；
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:33: 注水是同一信息换词重复、没有新增量的反应堆叠。每段只写一个主要攻防拍，同一冲突最多 3 个来回。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:35: ### 3. 负面清单（集中在这里，其他章节不再重复）
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:37: - 不许新增原文没有的台词，包括围观者嘲讽、反派狠话、主角金句。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:38: - 不许替角色说原文没有的心里话；内心独白只能来自原文已有心理活动。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:39: - 不许新增原文没有的动作结果（流血、拍击、掉落、碎裂、退步、转身离开等）。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:40: - 不许把后文的冲突前置，或调换关键事件顺序（例：把测验员的公布挪到群嘲之后）。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:41: - 不许给反派加原文没有的惩罚、损失或代价。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:42: - 不许新增原文没有的具名人物、道具、设定或剧情线。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:43: - 不许改变本集最终结果、人物关系或身份揭示。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:45: ## 连续性与资产名
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:47: 同名人物 / 场景 / 道具必须沿用项目上下文里的登记名与外观，不得改名、不得改设定。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:48: 本集新出现的资产写成「名字｜外观」，外观具体到可出图（年龄、发型、服装、材质、光线）。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:50: **群演/围观者的说话人规则：**
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:52: - 项目已登记集体名（如「围观少年甲乙丙丁」）时，`[人物]`、台词说话人、动作引用都照抄这个完整登记名。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:53:   不要把它拆成「围观少年甲」「围观少年乙」等未登记的新名字；登记名本身含「甲乙丙丁」时，照抄完整名，不算自造。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:54: - 需要在画面里区分不同个体时，用外观/位置写在动作行或神态括号里，不要新建说话人。例：
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:55:   - 登记名是「围观少年」：`围观少年（粗布短衣）：“……”`、`围观少年（灰褐束发）：“……”`
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:56:   - 登记名本身是「围观少年甲乙丙丁」：`围观少年甲乙丙丁（前排粗布短衣者）：“……”`
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:57:   - 动作行：`△ 左侧灰褐束发的少年笑弯了腰。`
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:58:   外观/位置描述只写在 `@[...]` 外，不能写进资产名。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:59: - 项目没有登记群演名时，先在资产步骤登记一个集体名；不得用未登记名字做说话人。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:61: ## 一、先定篇幅
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:63: | 单集时长 | 档位 | 口播字数 | 拍数 | 场景上限 | 台词行下限 |
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:64: | --- | --- | --- | --- | --- | --- |
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:65: | ≤90 秒 | 漫剧档 | 350 字起（75 秒档 350；90 秒档 360~405） | 38~61 | 2 | 18 |
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:66: | 91~149 秒 | 标准档 | 420~472（105 秒档） | 53~70 | 2 | 16 |
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:67: | ≥150 秒 | 长档 | 720~810（180 秒档） | 90~121 | 3 | 24 |
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:69: 口径：口播下限 = `max(350, round(秒数 × 4.0))`，上限 = `max(下限, round(秒数 × 4.5))`；
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:70: 拍数下限 = `ceil(秒数 / 2)`，上限 = `int(秒数 / 2 × 1.35)`。口播 = 角色台词 + 内心独白 + 旁白。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:72: **红果初审红线：单集口播不低于 350 字。** 75 秒档按 4 字/秒只有 300 字，与红线冲突；
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:73: 装不下 350 字时优先把本集目标时长提高到 90 秒，不得把口播压到 300 字，也不得靠旁白灌水。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:75: ## 二、抓爽点、放大爆点
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:77: ### 1. 只标三类东西
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:79: | 类型 | 判据 | 处理 |
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:80: | --- | --- | --- |
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:81: | **爆点** | 有对抗、羞辱、反转、揭露、代价、关系变化的瞬间 | 放大：给动作、反应、停顿，占足拍数 |
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:82: | **连接件** | 只交代因果、时间、地点、人物关系 | 压成一句台词、一个动作或一个转场 |
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:83: | **噪音** | 重复解释、环境铺陈、无关支线、同义描写 | 删 |
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:85: ### 爆点密度（红果口径）
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:87: | 档位 | 可见爆点 | 主要回合（大爆点） |
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:88: | --- | --- | --- |
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:89: | 长档 180 秒 | 每 30 秒至少 1 个，全集 6 个起步，目标 **9~12 个**（每分钟 3~4 个） | 2~4 个 |
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:90: | 标准档 105 秒 | 每 30 秒至少 1 个，全集 4 个起步，目标 5~7 个 | 1~2 个 |
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:91: | 漫剧档 75~90 秒 | 每 30 秒至少 1 个，全集 3 个起步，目标 4~5 个 | 1 个 |
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:93: **可见爆点**是一拍照面里看得见的冲突动作或威胁：推、砸、扇、掐、指认、亮底牌、碎裂、逼问、跪下。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:94: **主要回合**是承担剧情转折的大爆点：施压→反驳、揭露、代价、关系反转。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:95: 两者不是一回事：一个主要回合通常包含 2~4 个可见爆点。主要回合按上表 1~4 个，
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:96: 可见爆点的**目标**按档位 3~12 个——不能用主要回合的数量代替爆点密度。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:97: 密度是目标，不是新增冲突的授权：原文素材不足时按“取舍优先级”第 3、4 条处理。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:99: 判断标准：删掉这个事件，观众是否还看得懂？看得懂就删或压；看不懂才留，并且留得短。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:101: **不要平均压缩。** 每个事件都砍一半，结果是每段都不够爽。正确做法是主要回合放大、连接件快进，
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:102: 但**每 30 秒尽量有一个可见爆点**，不能为了压缩把中间段变成纯对话或纯过场。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:103: 密度不达标时按“取舍优先级”第 3 条依次补；第 3 条做完仍不够，就保留原文结构、接受密度偏低，
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:104: 不得为凑数新增冲突、台词或动作。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:106: ### 爽点放大（改编的核心）
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:108: 抓到一个爽点后，不要只写一句就过。按这个顺序把它撑成一场戏：
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:110: 1. **先压**：用原文已有的施压事件，让主角被当众轻视、逼问、羞辱，把观众的憋屈拉满；
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:111: 2. **再翻**：只用原文已有的可见动作、证据或结果推翻对方的认知；原文没有反转就不硬造反转，落到“取舍优先级”第 4 条；
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:112: 3. **给见证者**：让围观者退半步、变脸、窃窃私语——只写原文已暗示的反应；
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:113: 4. **给代价**：只写原文已有的结果；原文没写反派付出代价时，不得新增惩罚或损失；
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:114: 5. **留钩子**：只能使用原文已有的未解问题或信息，不得凭空发明新威胁。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:116: 可以补写：原文已暗示的非语言反应（围观者指认、后退、哄笑、变脸），以及原文已有动作的分解拍。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:117: 不要补写：新的台词、新的冲突事实、新的剧情线/人物/动作结果，或改变本集最终结果与事件顺序。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:119: | 爽点类型 | 原文信号 | 放大手法 |
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:120: | --- | --- | --- |
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:121: | 当众打脸 | 被轻视、羞辱、误判 | 用原文已有的反派台词把话说满，再用已有结果推翻；给围观者反应 |
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:122: | 身份揭露 | 隐藏身份、底牌、证据 | 让对方按旧信息行动，揭晓时给全场静默 |
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:123: | 废物逆袭 | 被判定不行、低于预期 | 先压到最低，再给原文已有的超出预期结果；不硬造二次反转 |
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:124: | 护短/被看见 | 有人当众支持主角 | 让支持者承担原文已有的代价，主角用已有行动回应 |
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:126: **表中的“放大手法”只能用原文已有的台词、动作和结果；原文没有的步骤跳过，不要硬补。**
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:128: **三个放大器**：见证者（围观者变脸）、代价（反派丢面子/位置/筹码）、对比（别人难、主角易）。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:129: **两个雷区**：反派降智（已见识实力还无脑挑衅）、反差透支（单集多次「全场震惊」）。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:131: ### 2. 一句话主爽点
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:133: 这一集观众要看的那个瞬间是什么？
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:135: - **对比**：别人历尽千辛，主角轻松做到；
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:136: - **反差**：表面低、实际高；表面顺从、实际掌控；
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:137: - **信息差**：对方按旧信息行动，观众知道新信息，撞上真相时引爆。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:139: 一条主线只锚定一种。原文没有明显爽点时，把原文已有的情绪转折放大成爽点
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:140: （憋屈→反击、误会→揭开、被轻视→被看见），不要平铺直叙；但不得硬造原文没有的反转或打脸。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:142: ### 3. 集内节奏
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:144: 以下秒位是节奏目标；每个节点的具体事件只能从原文已有素材里选，原文没有就空着、前移已有节拍，
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:145: 或按“取舍优先级”第 4 条接受密度偏低，不要硬编。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:147: **180 秒（长档）**
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:149: | 秒位 | 任务 |
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:150: | --- | --- |
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:151: | 0~3 | 冲突锚定：第一拍就是可见对抗；优先外力施压（推、砸、扇、掐、指认、逼问、亮底牌），不要用主角自己倒下/吐血/晕倒开场 |
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:152: | 3~15 | 建场与人物关系；不做背景讲解 |
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:153: | 15~30 | 第一次爆破：可见冲突动作 |
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:154: | 55~65 | 第一个小爽点：小赢、被看见、反派愣住 |
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:155: | 85~95 | 反转 + 中段小钩：隐藏信息揭露、反派起疑、第三方介入；只抬价不爆点 |
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:156: | 115~125 | 第二个爽点：大赢、打脸、联盟成立 |
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:157: | 145~160 | 终极钩子：反派狠话、主角亮底牌、神秘动作 |
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:158: | 160~180 | 卡点铺陈 → 断章，断在回答释放前 |
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:160: **105 秒**：0~3 冲突锚定 → 15~30 第一次爆破 → 55~65 第一个小爽点 → 85~95 反转并断章；
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:161: 全集 4 个起步、目标 5~7 个可见爆点。**75~90 秒**：0~3 冲突锚定 → 25~32 爆破 → 结尾断章；
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:162: 全集 3 个起步、目标 4~5 个可见爆点。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:164: 节奏围绕爽点组织：把一句话的羞辱扩成一场戏、把原文已有的反应铺足拍数；
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:165: 事件顺序与因果不动，不能把后文冲突前置。保留核心人物、关系、设定与本集最终结果。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:167: **秒位表是节奏目标，不是必须新增的事件。** 原文没有的节点不要编；该位置没有素材时按“取舍优先级”
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:168: 第 4 条接受密度偏低，或把已有节拍重新分配到有素材的秒位。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:170: ## 三、台词与画面平行推进
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:172: 台词和画面是**配合关系，不是串行关系**。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:174: | 错误 | 正确 |
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:175: | --- | --- |
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:176: | 先演完一段动作，再让角色说话 | 台词说出口时，动作正在发生 |
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:177: | 台词解释画面，画面复述台词 | 台词负责信息/冲突/潜台词，画面负责同时的动作/反应/持物/空间压迫/关系变化 |
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:178: | `△ 他很生气` + `角色："我很生气"` | `△ 他掌心压裂桌角，木屑弹起` + `角色（盯着碎片）："再说一遍。"` |
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:179: | 每句台词配一个无关动作 | 动作由上一句台词或上一段动作触发，并改变对方、空间或力量关系，逼出下一句台词 |
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:181: 下表正例只示意“台词与画面同时发生”的写法；实际写作时，动作必须是原文已有或直接引起的，不能照抄示例里的新事件。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:183: 写每一句台词时先问：**这句话说出口的同时，画面里谁在动、谁在变？**
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:184: 把答案写进台词的神态括号，或紧邻的 `△` 行；不要把动作全部堆在台词前后。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:186: **潜台词优先**：嘴上说 A，手上做 B（说没事，却把东西往身后藏；说恭喜，却把杯子捏出裂纹）。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:187: 听者反应要改变局面（前进、后退、撞到椅背、手停在半空、护住某物、改口），不能只是沉默或面无表情。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:189: ## 四、原文叙述怎么处理
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:191: 原文是小说/叙述体时，**不要把整段叙述都转成旁白**——这是口播爆预算最常见的原因。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:193: 按顺序判断每一句叙述：
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:195: 1. **能落成可见动作的**（原文已写或由已有事件直接引起）→ `△` 行（谁做了什么、环境随之怎么变）。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:196: 2. **心理活动、内心独白、回忆** → 只有画面无法承载、且承担剧情信息时，才用
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:197:    `角色名（内心独白）："……"`。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:198: 3. **环境、时间、前情交代** → 优先改成物证、动作或原文已有的对话；确实需要时才用
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:199:    `旁白（画外音）："……"`。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:200: 4. **纯设定说明** → 用原文已有的物证/动作/对话承载，不新增道具或事件，不写成旁白。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:202: ### 内心独白的核对方法
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:204: 每写一句 `角色名（内心独白）`，都要能在原文找到对应的心理叙述；不能从情绪反推具体台词。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:206: | 原文情况 | 可以怎么写 | 不能怎么写 |
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:207: | --- | --- | --- |
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:208: | 原文有直接心理描写或内心独白 | 压缩成 `（内心独白）`，意思不变 | 加原文没有的判断、指控、回忆或威胁 |
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:209: | 原文只有叙述句「他想/他感到/他明白……」 | 只写叙述里已经说出的内容 | 替他把原因、对象、下一步计划补具体 |
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:210: | 原文只有外在动作/表情（苦笑、沉默、低头） | 用可见动作/表情演，或改成旁白概述 | 补一句第一人称的具体心里话 |
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:211: | 原文没有依据 | 不写 | 编一句听起来很爽的内心台词 |
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:213: 例：原文只写“他心中有些委屈”，可以写“有些委屈”，不能补“总有一天，我要你们跪着求我”。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:214: 逐句核对：把内心独白还原成原文的一句话；找不到对应句，就删掉或改成动作/旁白。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:216: 旁白总量计入口播预算。**口播下限优先由角色对白承担**；旁白只补画面无法承载的信息，
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:217: 不得靠旁白顶满字数。角色台词只写原文里他真正说出口的话。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:219: ### 对白扩写的边界
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:221: 可以：把原文一句对白拆成问答、追问、打断、短句来回；增加原文已暗示的反应、重复、反问；
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:222: 内容必须来自原文台词，不得改变意思。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:224: 不可以：新增原文没有的台词（包括围观者的嘲讽）、替角色说出原文没有的心里话、
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:225: 新增原文没有的动作/结果、另起一条剧情线、改变事件顺序或本集最终结果。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:226: 群演只能拆用原文已有的群体反应，说话人统一写已登记人物名。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:227: 同一冲突最多 3 个来回，每个来回必须有新增量（新信息/新威胁/新代价）。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:228: 单句常规 10~18 字，硬上限 25 字；每集最多 1 句可截图金句，且必须有原文依据。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:230: ## 五、格式契约
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:232: ```text
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:233: 第【N】集：本集标题
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:234: 【所属阶段】：第X幕・（第 N/总集数 集 ｜ 本集定位）
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:235: 【黄金前3秒钩子】：原文已有冲突/危机/信息差
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:236: 【情绪流变】：A ➔ B ➔ C ➔ 断章
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:237: 【本集时长】：__ 秒（约 __~__ 拍）
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:238: 【本集结构】：双回合（仅长档）
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:239: 【本集中段小钩】：原文已有信息（仅长档）
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:240: [场景]：内景/外景・地点・日/夜｜空间、材质、光线、时间
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:241: [人物]：名（状态标签｜外观）、名（状态标签｜外观）
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:242: [道具]：名称｜外观
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:243: [道具]：名称｜外观（一个道具一行，不合并）
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:244: △ 谁 + 做什么 + 可见结果
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:245: 角色名（神态，可写同时发生的动作）："台词。"
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:246: 角色名（内心独白）："……"
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:247: 旁白（画外音）："……"
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:248: 【本集断章卡点】：黑屏定格在…… + 观众此刻想知道什么
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:249: ```
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:251: 硬规则：
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:253: - 第一行集号正确；头部字段只用上面这些，不自造 `【…】`。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:254: - `[场景]` 1~档位上限行，`[人物]`、`[道具]` 紧接头部、在全部动作/台词之前；
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:255:   `｜` 后的外观必填，写到可出图（年龄、发型、服装、材质、光线）。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:256: - **`[道具]` 一行一个，必须写成 `名称｜外观`**；不得把多个道具塞进一行，不得把外观写进括号里。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:257:   道具名必须逐字使用项目上下文里的登记名（登记名是「测验魔石碑」就写「测验魔石碑」，不是「魔石碑」；
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:258:   登记名是「青草根」就写「青草根」，不是「青草」），并且正文的动作或台词里必须再次出现这个完整登记名。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:259: - **群演说话人用完整登记名**：`[人物]`、台词说话人、动作引用都写项目里的集体登记名（如「围观少年甲乙丙丁」）；
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:260:   需要区分个体时，用神态括号或动作行写外观/位置（「前排粗布短衣者」「左侧灰褐束发的少年」），
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:261:   不要自造「围观少年甲」「围观少年乙」等未登记名字。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:262: - **每句内心独白都要能还原到原文的心理叙述**；原文只有情绪/动作时，改成可见动作或旁白，
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:263:   不补第一人称的具体台词（核对方法见“四、原文叙述怎么处理”）。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:264: - **前 3 个内容行（跳过头部、`[场景]`、`[人物]`、`[道具]`）必须含原文已有的冲突信号**：
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:265:   喊、喝止、指认、宣判、拍案、质问、羞辱、嘲笑等；原文以公布结果开场时，把公布句放进前 3 行，
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:266:   不要先用环境、光效、抬眼、走路做铺垫。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:267: - 动作行 `△` 一行一拍，单行 6~12 字，只写一个可见动作及其直接结果；
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:268:   不写心理、不写镜头语言（景别、角度、运镜、转场）。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:269: - 台词一行一句，角色名开头；只有原文真正说出口的话用普通台词，其余用画外音格式；单句硬上限 25 字。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:270: - 结尾必须有【本集断章卡点】，断在回答释放前；**卡点句本身必须出现「黑屏」**
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:271:   （写「黑屏定格在……」；用「下滑解锁」也可以），不能只写“画面定格”。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:272: - 禁止 JSON、代码围栏、解释性段落、下一集内容。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:274: ## 六、机检与返修（不要卡生成）
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:276: - 只有 FAIL 项需要返修；E15/E17/E18 等 WARN 随稿回带，不重写整集。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:277: - 同一 FAIL 最多修一次；修完仍 FAIL 就按现有稿落盘并说明，不无限重试。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:278: - E17/E18 不达标时按取舍优先级第 4 条接受低密度；不新增冲突、台词或动作。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:279: - 口播略低于下限（10 字以内）时，优先补原文已有的台词或旁白；补不到就按 WARN 落盘，不为 10 字重写整集。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:281: ## 七、输出前自检
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:283: - [ ] 不可动的四条（事件顺序、因果、最终结果、人物关系）没有动。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:284: - [ ] 补密度用的是取舍优先级第 3 条的顺序：先已有非语言反应，再拆已有对白，再压缩连接件，最后接受低密度；没有为达标新增冲突。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:285: - [ ] 负面清单逐条检查：没有新增台词/心里话/动作结果/前置冲突/反派惩罚/具名人物。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:286: - [ ] 铺拍每拍有新增量，不是同义重复注水。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:287: - [ ] 可见爆点密度达到目标（长档 6 个起步、目标 9~12；标准档 4 个起步、目标 5~7；漫剧档 3 个起步、目标 4~5）；达不到时已按第 4 条接受低密度。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:288: - [ ] 主要回合 2~4 个；连接件已压缩，噪音已删；新增的非语言反应都服务于已有爽点，没有新增冲突或台词。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:289: - [ ] 前 3 个内容行（跳过头部/场景/人物/道具声明）含原文已有的冲突信号；不是环境、光效、抬眼铺垫。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:290: - [ ] `[道具]` 一行一个 `名称｜外观`，名称逐字等于登记名，且正文里再次出现完整登记名。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:291: - [ ] 【本集断章卡点】句本身含「黑屏」（黑屏定格在……）或「下滑解锁」。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:292: - [ ] 机检只剩 WARN（E15/E17/E18）时没有重写整集。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:293: - [ ] 每 30 秒尽量有可见爆点；没有素材的位置没有硬编；爆点是动作/威胁，不是情绪词。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:294: - [ ] 每句台词都有同时发生的动作或反应；没有「先演完再说话」。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:295: - [ ] 动作有来路和去处；听者反应改变了局面。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:296: - [ ] 旁白只补画面无法承载的信息，没有整段转旁白。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:297: - [ ] 台词回合 ≤3，每个回合有新增量；没有替角色说心里话。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:298: - [ ] 每句台词都能在原文找到依据；没有新增台词、动作事实，没有调换关键事件顺序。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:299: - [ ] 群演说话人使用完整登记名；需要区分个体时用外观/位置，没有自造未登记的甲/乙/丙/丁。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:300: - [ ] 每句内心独白都能还原到原文的心理叙述；原文只有情绪/动作时已改成可见动作，没有补具体台词。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:301: - [ ] 口播落在本档区间；拍数达到下限。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:302: - [ ] `[场景]/[人物]/[道具]` 在全部 beat 之前，外观完整。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:303: - [ ] 结尾断在回答释放前，画面落点具体。
agent_runtime_profile/.claude/skills/rewrite-source-episode/references/writing-rules.md:304: - [ ] 没有镜头语言、JSON、代码围栏、自造头部字段。
````

### `agent_runtime_profile/.claude/skills/rewrite-source-episode/SKILL.md`

Role: source rewrite instruction/reference. SHA-256: `466c0d71a06035edceed406bb7a0b7137a1e419a64d27f57b19bc5e98b50a9e7`.

````text
agent_runtime_profile/.claude/skills/rewrite-source-episode/SKILL.md:1: ---
agent_runtime_profile/.claude/skills/rewrite-source-episode/SKILL.md:2: name: rewrite-source-episode
agent_runtime_profile/.claude/skills/rewrite-source-episode/SKILL.md:3: description: 按项目内的「原文改剧本」skill 重写本集剧本。用户说「按原文生成剧本」「重新导入」「原文改了重写」「这段原文怎么改成短剧」时使用。写作规则只有一份：项目内的 references/writing-rules.md，服务端生成时直接读取。
agent_runtime_profile/.claude/skills/rewrite-source-episode/SKILL.md:4: ---
agent_runtime_profile/.claude/skills/rewrite-source-episode/SKILL.md:6: # 原文改剧本
agent_runtime_profile/.claude/skills/rewrite-source-episode/SKILL.md:8: 原文改剧本只有一个 skill：项目内的
agent_runtime_profile/.claude/skills/rewrite-source-episode/SKILL.md:9: `.claude/skills/rewrite-source-episode/references/writing-rules.md`。
agent_runtime_profile/.claude/skills/rewrite-source-episode/SKILL.md:11: 服务端在生成剧本时逐字读取这份文件作为提示词，**修改后下一次生成立即生效**，不需要重启。
agent_runtime_profile/.claude/skills/rewrite-source-episode/SKILL.md:12: 不要再在别处维护第二份写作规则，也不要由 Agent 自己改写剧本正文。
agent_runtime_profile/.claude/skills/rewrite-source-episode/SKILL.md:14: ## 执行
agent_runtime_profile/.claude/skills/rewrite-source-episode/SKILL.md:16: 调用 `mcp__arcreel__rewrite_source_episode({"episode_id": N})`。原文由服务端读取；
agent_runtime_profile/.claude/skills/rewrite-source-episode/SKILL.md:17: 本集已有分镜图或视频时，按工具回执确认产物过期后再重试。
agent_runtime_profile/.claude/skills/rewrite-source-episode/SKILL.md:19: ## 机检结果
agent_runtime_profile/.claude/skills/rewrite-source-episode/SKILL.md:21: - 回执里只有 WARN（E15/E17/E18 等）时，**直接继续下一步，不重写整集**。
agent_runtime_profile/.claude/skills/rewrite-source-episode/SKILL.md:22: - 只有 FAIL 才返修；同一 FAIL 最多修一次，修完仍 FAIL 就按现有稿落盘并说明，不无限重试。
agent_runtime_profile/.claude/skills/rewrite-source-episode/SKILL.md:23: - E17/E18 不达标时按 `references/writing-rules.md` 的“取舍优先级”第 4 条接受低密度，不新增冲突。
agent_runtime_profile/.claude/skills/rewrite-source-episode/SKILL.md:25: 需要修改写法时，只改 `references/writing-rules.md`；改完直接重跑本工具即可。
````

### `agent_runtime_profile/.claude/references/production-quality.md`

Role: cross-stage production instruction, subject to authorization. SHA-256: `872f7291e42442e2f8ddc3240aa1d75e36530440722f37152294aa71b3e802ce`.

````text
agent_runtime_profile/.claude/references/production-quality.md:1: # 短剧精品制作与偏差返修
agent_runtime_profile/.claude/references/production-quality.md:3: 执行工厂剧本、资产、分镜、参考素材、视频或剪辑时读取。本文件是内部制作标准，不是红果审核条款；平台要求以当前合作模式的正式文档或合同为准。字数、固定秒数反转、机器分数不能替代叙事与视听验收，也不能保证爆款、流量或收益。
agent_runtime_profile/.claude/references/production-quality.md:5: ## 每阶段交接
agent_runtime_profile/.claude/references/production-quality.md:7: 逐目标记录：源稿修订、目标与版本、实际使用的规则文件、输入依据、检查项、证据、结论和下一步。结论为「通过 / 返修 / 未验证」。未验证项不能写成通过。生成任务 completed、素材 confirmed 和静态评分仅是技术状态。
agent_runtime_profile/.claude/references/production-quality.md:9: | 阶段 | 交接前必须确认 | 未通过时返回 |
agent_runtime_profile/.claude/references/production-quality.md:10: | --- | --- | --- |
agent_runtime_profile/.claude/references/production-quality.md:11: | 原文与剧本 | 主角目标、阻碍、选择及代价清楚；事件有因果，人物动机成立；台词有区别和潜台词；删掉重复解释；单集推进与结尾期待匹配 | 工厂源稿或人物设定 |
agent_runtime_profile/.claude/references/production-quality.md:12: | 资产 | 身份、年龄感、时代、服装版型与鞋履符合设定；全角色材质风格统一；角色有辨识度；原文事实与改编选择区分清楚 | 资产描述或资产图 |
agent_runtime_profile/.claude/references/production-quality.md:13: | 分镜与最终请求 | 每镜叙事功能明确，空间与视线可读；动作有前态、触发、后态；镜头节拍与剪辑分开；逐句时间可容纳，事件先于结果播报；独白与对白归属正确 | 源稿分组、时长或分镜提示词 |
agent_runtime_profile/.claude/references/production-quality.md:14: | K 帧 | 对照设定检查正确性，再对照资产检查一致性；入场路线、退场终点、接触前后态和光向明确；文字准确或留给后期 | 资产或整套参考素材 |
agent_runtime_profile/.claude/references/production-quality.md:15: | 视频 | 逐时间点核对事件、身份、服装、物理接触、视线、空间、文字、动作完成和口型；检查镜间接缝 | 最早出错的输入层，或视频生成 |
agent_runtime_profile/.claude/references/production-quality.md:16: | 声音与剪辑 | 实际听辨对白完整度、归属、发音、音色、表演、同步和混音；检查动作与台词重音、反应留白、字幕可读性及整集情绪曲线 | 声音、镜头或剪辑 |
agent_runtime_profile/.claude/references/production-quality.md:18: 精品要求：节奏来自目标受阻、信息与关系变化，而非固定频率堆动作；镜头、表演和声音共同强化情绪，保留必要的反应与留白；美术、摄影、表演与声音在整集内统一。以本项目目标受众与已确认参考作品比较开场理解、动机、台词辨识、因果兑现、视听一致性和继续观看的理由，逐项举出具体证据。缺少观众反馈时，只能报告制作验收结果，不能宣称已达到爆款市场表现。
agent_runtime_profile/.claude/references/production-quality.md:20: ## 生成前
agent_runtime_profile/.claude/references/production-quality.md:22: 新分镜先声明镜头模式（连续镜头或剪辑序列），按叙事功能决定，不强制一镜到底。连续镜头说明站位、路线和主体交接；剪辑说明切点和视线/动作承接。K 帧按关键状态取景，不用人物近景替代脚步、接触、退场等动作。群体资产与发声个体分离：仅在源稿明确指示“一人/另一人”等个体时保留 speaker_variant，speaker 仍引用原资产；未区分时不推断个体。独立说话人编号不等于独立配音资产，当前音色引用仍沿用群体资产配置。
agent_runtime_profile/.claude/references/production-quality.md:24: 已有产物的质量评估与口播估算只作非阻断提醒，不追溯新增准入门槛。用户要求按现有内容继续生成时直接沿用，不强制返修，不改写产物；质量建议与生成权限分别处理。
agent_runtime_profile/.claude/references/production-quality.md:26: 1. 核对源稿、分镜、资产和 K 帧属于同一修订。检查目标视频模型实际能力与命中的专用规则，不把一种模型策略推广为全模型硬限制。
agent_runtime_profile/.claude/references/production-quality.md:27: 2. 按项目语言和配置语速估算每句起止，显式区分独白、对白和画外发声。预算不足先调整源稿或分组；提示词阶段不擅改台词、时长和剧情。
agent_runtime_profile/.claude/references/production-quality.md:28: 3. 用 `mcp__arcreel__get_prompt_preview` 查看最终请求，并与保存的执行请求对照，检查镜头数量、时间、声源和图号。预览缺失时记录未验证，不以 dry_run 的编写输入代替实发请求。
agent_runtime_profile/.claude/references/production-quality.md:29: 4. 检查参考图与最终请求是否互相矛盾。错误角色图不能靠重复「保持一致」通过，结果图不能替代动作过程。
agent_runtime_profile/.claude/references/production-quality.md:31: ## 偏差返修
agent_runtime_profile/.claude/references/production-quality.md:33: 按「时间点 / 版本 → 期望 → 实际 → 最早偏离层 → 修复动作 → 重验项」逐条记录。
agent_runtime_profile/.claude/references/production-quality.md:35: - 设定错误：修源设定，再更新受影响资产、K 帧和后续请求。
agent_runtime_profile/.claude/references/production-quality.md:36: - 口播放不下、顺序错误：回到源稿与机械分镜；保持事件依赖，重新编排，不能靠移动台词或加速来掩盖。
agent_runtime_profile/.claude/references/production-quality.md:37: - 提示词清楚而参考图错误：修对应联合参考素材；提示词本身错误则先返修提示词。
agent_runtime_profile/.claude/references/production-quality.md:38: - 作者提示词正确、最终请求改变镜头或顺序：报告链路缺陷并停止该目标提交，保留输入证据，不让模型反复抽样抵消代码问题。
agent_runtime_profile/.claude/references/production-quality.md:39: - 输入一致、成片仍偏离：保留失败版本，按已授权范围生成候选，逐版重验；连续两次同类偏差停止盲目重试，检查模型适配或降低单元复杂度。付费次数服从已授权预算。
agent_runtime_profile/.claude/references/production-quality.md:40: - 纯剪辑或混音问题：在新时间线修订或新版本处理，保留原始素材与历史版本。
agent_runtime_profile/.claude/references/production-quality.md:42: 用户仅要求分析、保留原产物或禁止修改时，只输出返修单，不改写、替换、重选或重新生成任何现有产物。对新任务执行返修时遵守授权范围与工具的覆盖确认、费用和修订令牌要求。
agent_runtime_profile/.claude/references/production-quality.md:44: ## 生成后与交付
agent_runtime_profile/.claude/references/production-quality.md:46: 用 inspect_reference_materials、inspect_video_units 及可用音频能力检查真实素材。联系表不能证明没有漏词、错音或音画不同步；没有听辨能力则声音为未验证，明确交给人工验收。不要把静态相似度等同身份、时代或剧情通过。
agent_runtime_profile/.claude/references/production-quality.md:48: 交付须列出：已通过的制作维度、仍未验证的维度、各返修目标和最终版本。关键剧情缺失、因果颠倒、身份或时代错误、口播不完整、严重肢体/接触错误均需返修，不能用平均分抵消。整集还需核对开场承诺、推进、情绪回收与结尾期待；片段只评其在整集中的功能。未完成关键视听验收时，交付状态为待验收，不能标为精品验收通过。
agent_runtime_profile/.claude/references/production-quality.md:50: ## 资产状态的下游交接
agent_runtime_profile/.claude/references/production-quality.md:52: 新分镜编写、K 帧生成与评测、视频生成前，读取 `.claude/references/asset-state-handoff.md`，核对实际实体数量、固定外观和剧情状态。数量与状态必须进入当前分镜 `image_prompt.scene`，再核对最终请求与真实图片；只保存在交接说明里不算已传入生成。已有产物仍按本文的授权与非追溯约定处理。
````
