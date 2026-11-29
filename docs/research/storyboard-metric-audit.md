# Storyboard metric audit

Date: 2026-11-26. Scope: current working tree, including pre-existing uncommitted edits. Read-only code inspection; only this report is written. No tests or generation performed. Numerical statements below describe implementation, not empirically validated speech or video quality. Appendix preserves numerical source lines, including examples and non-metric identifiers so none are silently excluded.

## Findings and narrow recommendations

1. **Active timing parameter mismatch.** `lib/script/short_drama_import.py:455?460` estimates dialogue with `estimate_spoken_seconds(beat.text)` and a one-second floor; actions get two seconds. `lib/script/mechanical_storyboard.py:453` consumes those weights. `server/services/short_drama_workflow.py:281` passes parsed source, episode, registered assets and declared duration, but no project language or rate. Shared rate defaults are zh=5, en/vi=2.5 reading units/second, unknown language=5 (`lib/speech/speech_rate.py:25?33,90?115`). `dialogue_timing.py:20?43` and `prompt_builders_script.py:59,121` instead use project language and override. Recommendation: thread the same effective language/rate into splitting and utterance timing without changing event order, action/dialogue concurrency or declared episode duration. Do not repair saved at values automatically. Example by arithmetic only: 50 Chinese reading units need 10s by default but 12.5s at override 4; current splitter still budgets default speech.

2. **Reserve is per mechanical group, not per visual cut.** `mechanical_storyboard.py:104?136` uses max(spoken + max(1.2, leading+trailing action), all action), not spoken plus all actions. No-dialogue groups sum actions; explicit opening schedule takes precedence. `generate-script/references/writing-rules.md:65` instead prescribes 5 / 5.5?6.5 characters/s and subtracting shot count ?1.2 seconds. Those are prompt instructions, not shared rate policy or mechanical implementation. Recommendation: align that instruction with effective project rate and actual group reserve; never infer serialized action time or add a cut-count penalty.

3. **Speech check is a warning, not admission.** `dialogue_timing.py:11?53` checks finite duration, valid nonnegative at, globally ordered starts, estimated finish within duration+0.05s and same speaker/variant overlap tolerance 0.05s. It skips non-speech and empty text, returns only the first issue, permits different-speaker overlap and does not measure audio. `server/services/admission/prompt_preview.py:355?360` appends a warning; custom mode bypasses this branch. The adjacent motion-prompt check raises separately. Recommendation: label estimates and first-issue coverage clearly; preserve nonblocking timing behavior.

4. **Default authoring has no model review or quality-score retry.** `script_generator.py:453?484` makes the authoring call, parses/indexes results, checks nonempty scene text and reference tokens against the intersection of registered assets and this entry's explicit asset list, then merges. `_authored_visual_failures` at :607 and `_lint_authored_visual_layer` at :680 are retained helpers with no production callers found outside that helper pair. Their motion/continuity/immobility checks must not be reported as active authoring gates. `storyboard_semantic_review.py:52` has no caller found in lib/server. Recommendation: document or remove dead helpers separately; do not reconnect them to default generation.

5. **Skill still instructs post-generation gates.** Generic writing rules :82?110 say eight hard gates, stop before scoring, and structural/quality checks; model-specific rules :212 say fourteen gates and rewrite on failure. These conflict with template `text/drama_prompt_authoring.md` instruction to finish quality in generation without later review/automatic repair. Prompt instructions can affect the agent even where Python gate helpers are dead. Recommendation: convert only conflicting gate/score/rewrite wording to pre-generation guidance; retain factual constraints, concurrent actions, source event order and explicit per-scene asset lists.

6. **Independent review remains active when explicitly invoked.** `server/routers/review.py:16,47` calls `review_storyboard_prompt`; `server/tool_runtime.py:1566,1608` calls timed review. Timed scores have maxima 10/10/25/15/15/10/10/5; legacy blocks 20/20/20/20/10/10. Both classify fail on high severity or score<60, warn below85, otherwise pass (`prompt_quality_review.py:710?733`, `prompt_review.py:184?193`). These heuristic scores are not demonstrated quality measures and are not default generation admission. Timed review uses three visible-change budget per segment, >1 change/s overload, ideal counts 1/2/3/4 by <=4/8/12/>12 seconds, tolerance one segment, <1.5s and >5s deductions. Legacy richness counts Python characters against70; copy/static thresholds and penalties are enumerated below. Recommendation: keep explicit review separate; do not promote scores, character counts or action counts to generation gates.

7. **Technical bounds and heuristics must remain distinct.** Mechanical target13.5s and cut penalties8/20 are optimization heuristics, maximum15s is the current mechanical bound (not every provider's universal capability); minimum duration is ceil(content) with floor1, not the legacy window lower bound12. Declared budget search starts ceil(total/15) segments and prefers round(total/13.5). Version14 controls workflow cache reuse, not quality. Reuse additionally requires matching source revision. `short_drama_workflow.py:375?388` exposes declared/actual mismatch only when unequal. Recommendations: retain declared total and source/version protection; distinguish model facts from heuristic targets.

8. **Skill-only numerical quality claims have no matching quality enforcement in default authoring.** Generic: 3?4s beats; 13?15s normally4 (up to5), 9?12s3, 6?8s2, 5s1?2, <=4s1; dramatic increments minimum3/2/1; small reversals<=2, big<=1; opening3?4s. Model-specific:4?15s, reference images<=9 shared with K frames, 3?4 beats, 13s4 beats. These are authored instructions/declared model facts, not evidence of rendered performance. `skill-models.json` selects the variant; project skill loader can seed/read project-local rules (`prompt_authoring_skill.py:125?210,324`). The bundled files alone cannot prove an existing project's exact skill contents. Recommendation: compare actual project skill and selected endpoint capability before changing any numeric claim; never add review as fallback.

## Verification limits and baseline

Existing changes already remove generation-review paths (git diff stat: script_generator 217 changed lines; workflow80). This audit reports current source, not historical behavior. No project.json, generated prompt, audio sample or endpoint execution was supplied; effective project-specific numeric values and empirical speaking speed remain unverified. No claim of generation quality improvement is made. Full numerical inventory below includes source-import legacy budgets, template examples, score deductions and safety bounds; a numeric occurrence alone is not an active gate. References use repository-relative file:line and refer to this working tree.

## Numerical source inventory

### lib/script/dialogue_timing.py

```text
lib/script/dialogue_timing.py:24:     previous_at = -1.0
lib/script/dialogue_timing.py:25:     for index, entry in enumerate(utterances, start=1):
lib/script/dialogue_timing.py:32:         if isinstance(at, bool) or not isinstance(at, (int, float)) or not math.isfinite(at) or at < 0:
lib/script/dialogue_timing.py:43:         if at + required > duration + 0.05:
lib/script/dialogue_timing.py:45:                 f"第 {index} 句口播从 {at:g} 秒起，按项目语速估算需 {required:.2f} 秒，"
lib/script/dialogue_timing.py:48:         if at < previous_ends.get(speaker, 0.0) - 0.05:
```

### lib/speech/speech_rate.py

```text
lib/speech/speech_rate.py:23: #: 默认语速（阅读单位 / 秒）。中文可懂配音常见约 4–6 字 / 秒，取 5 为中位。
lib/speech/speech_rate.py:25: DEFAULT_SPEECH_RATE_UPS: float = 5.0
lib/speech/speech_rate.py:28: #: en / vi 的阅读单位是「词」，正常口语约 2–3 词 / 秒，取 2.5；与 zh 的「字 / 秒」不可
lib/speech/speech_rate.py:31:     "zh": 5.0,
lib/speech/speech_rate.py:32:     "en": 2.5,
lib/speech/speech_rate.py:33:     "vi": 2.5,
lib/speech/speech_rate.py:44: #: 下界不止于拦掉 ≤0，它同时给下游时间表示留出余量：取 1e6 阅读单位（远超任何真实口播
lib/speech/speech_rate.py:45: #: 文本）的假想单段文本，按 0.001 阅读单位 / 秒估算得 1e9 秒，换算成剪映草稿的微秒是 1e15，
lib/speech/speech_rate.py:46: #: 离 int64 上限仍有三个数量级。若下界改为只要求「估算结果是有限数」，可接受语速会低到
lib/speech/speech_rate.py:47: #: 1e-302 量级，此时任何下游乘数（微秒换算即是其一）都能把有限值重新推成 inf 或撑破整数
lib/speech/speech_rate.py:48: #: 类型——要守的是余量而非有限性。0.001 意味着每个阅读单位读满 1000 秒，真实口播远在其上。
lib/speech/speech_rate.py:49: MIN_SPEECH_RATE_UPS: float = 0.001
lib/speech/speech_rate.py:50: MAX_SPEECH_RATE_UPS: float = 20.0
lib/speech/speech_rate.py:54:     """该数值是否落在项目级语速覆盖的硬区间内（``0.001 <= value <= 20``）。
lib/speech/speech_rate.py:59:     JSON 布尔解析出的 ``bool`` 是 ``int`` 子类，``float(True)`` 得 ``1.0`` 会落进合法区间。
lib/speech/speech_rate.py:83:     # bool 是 int 的子类，True 会被当成 1.0；显式排除，避免脏数据把语速压到 1 单位 / 秒。
lib/speech/speech_rate.py:108:     （无阅读单位）一律计 0 秒——它是说话量求和的单项，调用点共用同一换算、不各自重复。
lib/speech/speech_rate.py:111:         return 0.0
lib/speech/speech_rate.py:113:     if units <= 0:
lib/speech/speech_rate.py:114:         return 0.0
```

### lib/infra/text_metrics.py

```text
lib/infra/text_metrics.py:22: # 全角符号区 + SIP 平面 CJK Ext B-H(罕用 / 古籍 / 人名地名生僻字,U+20000-U+323AF)
lib/infra/text_metrics.py:45:         return 0
lib/infra/text_metrics.py:65:     - ``target_units <= 0`` 或 ``text`` 为空 → 返回 0
lib/infra/text_metrics.py:68:     if target_units <= 0 or not text:
lib/infra/text_metrics.py:69:         return 0
lib/infra/text_metrics.py:70:     for count, match in enumerate(_pattern_for(language).finditer(text), start=1):
```

### lib/script/mechanical_storyboard.py

```text
lib/script/mechanical_storyboard.py:6: 规则与取舍见 ``方案设计/10. 机械分镜与分镜提示词分步方案.md``：
lib/script/mechanical_storyboard.py:38: MECHANICAL_STORYBOARD_VERSION = 14
lib/script/mechanical_storyboard.py:41: TARGET_SCENE_SECONDS = 13.5
lib/script/mechanical_storyboard.py:44: MIN_SHOT_SECONDS = 1.2
lib/script/mechanical_storyboard.py:47: _CUT_INSIDE_BLOCK_PENALTY = 8.0
lib/script/mechanical_storyboard.py:49: _CUT_BEFORE_DIALOGUE_PENALTY = 20.0
lib/script/mechanical_storyboard.py:88:     """一集的机械分镜产物；``declared_seconds`` 为源稿标注时长（未知时 0）。"""
lib/script/mechanical_storyboard.py:101: MAX_SCENE_SECONDS = STORY_SCENE_WINDOW_SECONDS[1]
lib/script/mechanical_storyboard.py:117:     if group and group[0] == 1 and opening_schedule:
lib/script/mechanical_storyboard.py:120:         return opening_end + (_group_content_seconds(entries, weights, tail) if tail else 0.0)
lib/script/mechanical_storyboard.py:122:     spoken = 0.0
lib/script/mechanical_storyboard.py:123:     action = 0.0
lib/script/mechanical_storyboard.py:125:         if entries[beat_id - 1][1].kind == "dialogue":
lib/script/mechanical_storyboard.py:126:             spoken += weights[beat_id - 1]
lib/script/mechanical_storyboard.py:128:             action += weights[beat_id - 1]
lib/script/mechanical_storyboard.py:130:         position for position, beat_id in enumerate(group) if entries[beat_id - 1][1].kind == "dialogue"
lib/script/mechanical_storyboard.py:134:     leading_action = sum(weights[beat_id - 1] for beat_id in group[: dialogue_positions[0]])
lib/script/mechanical_storyboard.py:135:     trailing_action = sum(weights[beat_id - 1] for beat_id in group[dialogue_positions[-1] + 1 :])
lib/script/mechanical_storyboard.py:145:     return max(1, math.ceil(_group_content_seconds(entries, weights, group, opening_schedule)))
lib/script/mechanical_storyboard.py:153:     opening_count: int = 0,
lib/script/mechanical_storyboard.py:164:     best = [infinity] * (beat_count + 1)
lib/script/mechanical_storyboard.py:165:     cut_at = [-1] * (beat_count + 1)
lib/script/mechanical_storyboard.py:166:     best[0] = 0.0
lib/script/mechanical_storyboard.py:167:     for end in range(1, beat_count + 1):
lib/script/mechanical_storyboard.py:170:         for start in range(end - 1, -1, -1):
lib/script/mechanical_storyboard.py:171:             if 0 < start < opening_count:
lib/script/mechanical_storyboard.py:175:             group = range(start + 1, end + 1)
lib/script/mechanical_storyboard.py:179:             cost = best[start] + (duration - TARGET_SCENE_SECONDS) ** 2
lib/script/mechanical_storyboard.py:180:             if start > 0:
lib/script/mechanical_storyboard.py:181:                 if entries[start][0] is entries[start - 1][0]:
lib/script/mechanical_storyboard.py:183:                 if entries[start][1].kind == "dialogue":
lib/script/mechanical_storyboard.py:192:     while end > 0:
lib/script/mechanical_storyboard.py:194:         if start < 0:
lib/script/mechanical_storyboard.py:196:         groups.append(list(range(start + 1, end + 1)))
lib/script/mechanical_storyboard.py:213:     minimum_count = max(1, math.ceil(total_seconds / MAX_SCENE_SECONDS))
lib/script/mechanical_storyboard.py:215:     maximum_count = min(beat_count - max(0, opening_count - 1), total_seconds)
lib/script/mechanical_storyboard.py:216:     total_content = _group_content_seconds(entries, weights, range(1, beat_count + 1), opening_schedule) or 1.0
lib/script/mechanical_storyboard.py:220:     for end in range(1, beat_count + 1):
lib/script/mechanical_storyboard.py:225:             if 0 < start < opening_count or any(start < boundary < end for boundary in boundaries):
lib/script/mechanical_storyboard.py:227:             content = _group_content_seconds(entries, weights, range(start + 1, end + 1), opening_schedule)
lib/script/mechanical_storyboard.py:234:     counts = sorted(range(minimum_count, maximum_count + 1), key=lambda count: (abs(count - preferred_count), count))
lib/script/mechanical_storyboard.py:236:         best = [[float("inf")] * (beat_count + 1) for _ in range(count + 1)]
lib/script/mechanical_storyboard.py:237:         cuts = [[-1] * (beat_count + 1) for _ in range(count + 1)]
lib/script/mechanical_storyboard.py:238:         best[0][0] = 0.0
lib/script/mechanical_storyboard.py:239:         for groups in range(1, count + 1):
lib/script/mechanical_storyboard.py:240:             for end in range(groups, beat_count + 1):
lib/script/mechanical_storyboard.py:244:                     if start < groups - 1 or not math.isfinite(best[groups - 1][start]):
lib/script/mechanical_storyboard.py:246:                     cost = (allocated - total_seconds / count) ** 2
lib/script/mechanical_storyboard.py:247:                     if start > 0:
lib/script/mechanical_storyboard.py:248:                         if entries[start][0] is entries[start - 1][0]:
lib/script/mechanical_storyboard.py:250:                         if entries[start][1].kind == "dialogue":
lib/script/mechanical_storyboard.py:252:                     candidate = best[groups - 1][start] + cost
lib/script/mechanical_storyboard.py:260:         for groups in range(count, 0, -1):
lib/script/mechanical_storyboard.py:262:             result.append(list(range(start + 1, end + 1)))
lib/script/mechanical_storyboard.py:269:         total_demand = math.fsum(demands) or 1.0
lib/script/mechanical_storyboard.py:278:             durations[index] += 1
lib/script/mechanical_storyboard.py:297:         if position < 0:
lib/script/mechanical_storyboard.py:299:         if position >= 0:
lib/script/mechanical_storyboard.py:301:     return [name for _position, name in sorted(hits, key=lambda hit: (hit[0], -len(hit[1])))]
lib/script/mechanical_storyboard.py:321:                 if len(part) < 2 or part in _SCENE_STOPWORDS:
lib/script/mechanical_storyboard.py:325:                 for length in range(2, len(part)):
lib/script/mechanical_storyboard.py:336:         position = -1
lib/script/mechanical_storyboard.py:340:             if found >= 0 and (position < 0 or found < position):
lib/script/mechanical_storyboard.py:343:         if position >= 0:
lib/script/mechanical_storyboard.py:369:     for index, group in enumerate(groups, 1):
lib/script/mechanical_storyboard.py:370:         entries_in_group = [flat[beat_id - 1] for beat_id in group]
lib/script/mechanical_storyboard.py:371:         scene_id = f"E{episode}S{index:02d}"
lib/script/mechanical_storyboard.py:394:                 last_prop = current_props[-1]
lib/script/mechanical_storyboard.py:408:         if len(block_locations) == 1:
lib/script/mechanical_storyboard.py:409:             scene_names = [block_locations[0]]
lib/script/mechanical_storyboard.py:412:         elif len(scenes) == 1:
lib/script/mechanical_storyboard.py:415:             scene_names = [block_locations[0]] if block_locations else []
lib/script/mechanical_storyboard.py:455:     opening_end = 0.0
lib/script/mechanical_storyboard.py:457:         weights[beat_id - 1] = max(opening_end, end) - opening_end
lib/script/mechanical_storyboard.py:459:     declared = int(parsed.total_duration or declared_seconds or 0)
lib/script/mechanical_storyboard.py:475:         if len(establishing) == 1:
lib/script/mechanical_storyboard.py:476:             scene_name = establishing[0]
lib/script/mechanical_storyboard.py:477:             if beat_index > 0 and scene_name != previous_scene:
lib/script/mechanical_storyboard.py:480:     if declared > 0:
lib/script/mechanical_storyboard.py:501:         opening_actions = sum(weights[:first_dialogue]) if first_dialogue is not None else 0.0
lib/script/mechanical_storyboard.py:502:         if opening_actions >= 3.0:
lib/script/mechanical_storyboard.py:506:                     scene_id=f"E{episode}S01",
lib/script/mechanical_storyboard.py:511:     for index, (group, duration) in enumerate(zip(groups, durations, strict=True), 1):
lib/script/mechanical_storyboard.py:512:         beats = [entries[beat_id - 1][1] for beat_id in group]
lib/script/mechanical_storyboard.py:515:                 scene_id=f"E{episode}S{index:02d}",
lib/script/mechanical_storyboard.py:519:                 assets=assets[index - 1],
```

### lib/script/short_drama_import.py

```text
lib/script/short_drama_import.py:50:         return self.locations[0] if self.locations else ""
lib/script/short_drama_import.py:64:     total_duration: int = 0
lib/script/short_drama_import.py:74:     "opening_hook": re.compile(r"^【黄金前3秒钩子】[：:]\s*(.+)$"),
lib/script/short_drama_import.py:96: #: 单幕时长由内容节奏决定，档位对齐交给生成期的预检。机械分镜只用上限 15 秒（单镜头
lib/script/short_drama_import.py:98: STORY_SCENE_WINDOW_SECONDS: tuple[int, int] = (12, 15)
lib/script/short_drama_import.py:107:     depth = 0
lib/script/short_drama_import.py:110:             depth += 1
lib/script/short_drama_import.py:112:             depth = max(depth - 1, 0)
lib/script/short_drama_import.py:113:         elif ch in "｜|" and depth == 0:
lib/script/short_drama_import.py:114:             return text[:index], ch, text[index + 1 :]
lib/script/short_drama_import.py:127:     name = re.split(r"[（(]", head, maxsplit=1)[0].strip()
lib/script/short_drama_import.py:135:         inner = match.group(1).strip()
lib/script/short_drama_import.py:138:                 appearance = inner.split(sep, 1)[1].strip()
lib/script/short_drama_import.py:154:     start = 0
lib/script/short_drama_import.py:155:     depth = 0
lib/script/short_drama_import.py:158:             depth += 1
lib/script/short_drama_import.py:160:             depth = max(depth - 1, 0)
lib/script/short_drama_import.py:162:         elif ch in "；;" and depth == 0 and re.match(r"\s*[^｜|；;（）()\n]+[｜|（(]", line[index + 1 :]):
lib/script/short_drama_import.py:164:             start = index + 1
lib/script/short_drama_import.py:181:     if len(separated) > 1:
lib/script/short_drama_import.py:184:     depth = 0
lib/script/short_drama_import.py:188:             depth += 1
lib/script/short_drama_import.py:191:             depth = max(depth - 1, 0)
lib/script/short_drama_import.py:193:         elif ch in "、,，" and depth == 0:
lib/script/short_drama_import.py:197:         elif ch in "｜|" and depth == 0:
lib/script/short_drama_import.py:217:     index = 0
lib/script/short_drama_import.py:222:             lookahead = index + 1
lib/script/short_drama_import.py:224:                 lookahead += 1
lib/script/short_drama_import.py:227:                 index = lookahead + 1
lib/script/short_drama_import.py:230:         index += 1
lib/script/short_drama_import.py:237:     previous_start = 0.0
lib/script/short_drama_import.py:243:             raise ValueError("开场节拍格式应为 B1=0-0.2秒；B2=0-2.2秒；B3=2.2-2.5秒")
lib/script/short_drama_import.py:244:         index, start, end = int(match[1]), float(match[2]), float(match[3])
lib/script/short_drama_import.py:245:         if index != len(schedule) + 1 or not 0 <= start <= end <= 3 or start < previous_start:
lib/script/short_drama_import.py:246:             raise ValueError("开场节拍须从 B1 连续编号、按开始时间排序，并完整安排在0—3秒内")
lib/script/short_drama_import.py:247:         if index == 1 and start != 0:
lib/script/short_drama_import.py:248:             raise ValueError("开场首个节拍须从0秒开始")
lib/script/short_drama_import.py:256:     parsed = ParsedEpisode(episode_number=0, title="")
lib/script/short_drama_import.py:267:             parsed.episode_number = int(episode_match.group(1))
lib/script/short_drama_import.py:268:             raw_title = episode_match.group(2).strip()
lib/script/short_drama_import.py:270:             parsed.title = bracketed_title.group(1).strip() if bracketed_title else raw_title.strip("【】").strip()
lib/script/short_drama_import.py:275:             parsed.opening_schedule = _parse_opening_schedule(opening_schedule.group(1))
lib/script/short_drama_import.py:284:                     parsed.total_duration = int(header_match.group(1))
lib/script/short_drama_import.py:286:                     setattr(parsed, key, header_match.group(1).strip())
lib/script/short_drama_import.py:293:             location = scene_match.group(1).strip()
lib/script/short_drama_import.py:297:                     location, appearance = location.split(sep, 1)
lib/script/short_drama_import.py:314:             for name, appearance in _split_character_entries(person_match.group(1)):
lib/script/short_drama_import.py:324:             for entry in _split_marker_entries(prop_match.group(1)):
lib/script/short_drama_import.py:333:             current.beats.append(_Beat(kind="action", text=line[1:].strip(), raw=raw))
lib/script/short_drama_import.py:380:     return parts[1].strip() if len(parts) >= 2 else str(name).strip()
lib/script/short_drama_import.py:414:     if parsed.total_duration > 0:
lib/script/short_drama_import.py:452: ACTION_BEAT_SECONDS = 2.0
lib/script/short_drama_import.py:459:         return max(1.0, float(estimate_spoken_seconds(beat.text)))
lib/script/short_drama_import.py:470:     if not beats or duration <= 0:
lib/script/short_drama_import.py:476:             beat_id - 1: start
lib/script/short_drama_import.py:478:             if beats[beat_id - 1].kind == "dialogue"
lib/script/short_drama_import.py:482:             (index + opening_count, round(opening_end + start, 3)) for index, start in tail_starts.items()
lib/script/short_drama_import.py:489:     first_dialogue, last_dialogue = dialogue_positions[0], dialogue_positions[-1]
lib/script/short_drama_import.py:490:     edge_count = first_dialogue + len(beats) - last_dialogue - 1
lib/script/short_drama_import.py:491:     available_action = max(0.0, duration - spoken_seconds)
lib/script/short_drama_import.py:492:     edge_seconds = min(ACTION_BEAT_SECONDS, available_action / edge_count) if edge_count else 0.0
lib/script/short_drama_import.py:494:     cursor = 0.0
lib/script/short_drama_import.py:497:             starts[index] = round(cursor, 3)
lib/script/short_drama_import.py:513:       意味着这个人不出镜、声音从画外传来，属于 ADR 0040 明说的「角色画外解说」，不该丢
lib/script/short_drama_import.py:517:     画外音都写，H3 等 ``anchor="shot"`` 的方言据此把发声内联回对应镜头。
lib/script/short_drama_import.py:534:                     entry["speaker_variant"] = variant.group(1)
lib/script/short_drama_import.py:559:             beats.append(_Beat(kind="action", text=line[1:].strip(), raw=raw))
lib/script/short_drama_import.py:610:     starts = _utterance_starts(beats, int(scene.get("duration_seconds") or 0)) if missing_anchors else {}
lib/script/short_drama_import.py:655:     却会让整集被切成「13 + 1」两组——尾组只有一格要多出一张联合图，且断章那一格因此
lib/script/short_drama_import.py:671:         "scene_id": f"E{episode}S{scene_index + 1:02d}",
lib/script/short_drama_import.py:694:                     "beat_id": len(catalog) + 1,
lib/script/short_drama_import.py:748:     口径（D-2 / D-10）：
lib/script/short_drama_import.py:776:             if isinstance(value, bool) or value < 1 or value > len(flat):
lib/script/short_drama_import.py:777:                 raise ValueError(f"scene {index + 1} 含非法 beat id: {value}")
lib/script/short_drama_import.py:778:             entries.append(flat[value - 1])
lib/script/short_drama_import.py:791:                     raise ValueError(f"scene {index + 1} 声明了未登记场景「{text}」；先完成资产步骤或改用登记名")
lib/script/short_drama_import.py:796:                 f"scene {index + 1} 的场景声明 {planned} 与提示词里的场景 token {token_scenes} 不一致；"
lib/script/short_drama_import.py:802:             if len(block_locations) == 1:
lib/script/short_drama_import.py:804:             elif len(scene_candidates) == 1:
lib/script/short_drama_import.py:809:                     f"scene {index + 1} 无法判定本幕场景：提示词需用「场景名@[登记场景名]」指认本幕场景"
lib/script/short_drama_import.py:851:                 str(index): {"start": slot[0], "end": slot[1]} for index, slot in parsed.opening_schedule.items()
lib/script/short_drama_import.py:871:     """由模型规划的 1-based beat id 分组构建剧本，内容字段始终从 Markdown 原稿派生。
lib/script/short_drama_import.py:888:         if not group or any(isinstance(value, bool) or value < 1 or value > len(flat) for value in group):
lib/script/short_drama_import.py:889:             raise ValueError(f"invalid beat ids in scene {index + 1}")
lib/script/short_drama_import.py:890:         if group != list(range(group[0], group[-1] + 1)):
lib/script/short_drama_import.py:891:             raise ValueError(f"scene {index + 1} beat ids must be contiguous")
lib/script/short_drama_import.py:892:         if used and group[0] != used[-1] + 1:
lib/script/short_drama_import.py:895:         entries = [flat[value - 1] for value in group]
lib/script/short_drama_import.py:897:         first_block = entries[0][0]
lib/script/short_drama_import.py:917:     if used != list(range(1, len(flat) + 1)):
lib/script/short_drama_import.py:953:     ``方案设计/10. 机械分镜与分镜提示词分步方案.md``）。
lib/script/short_drama_import.py:964:         if not ids or any(isinstance(value, bool) or value < 1 or value > len(flat) for value in ids):
lib/script/short_drama_import.py:965:             raise ValueError(f"invalid beat ids in scene {index + 1}")
lib/script/short_drama_import.py:966:         if ids != list(range(ids[0], ids[-1] + 1)):
lib/script/short_drama_import.py:967:             raise ValueError(f"scene {index + 1} beat ids must be contiguous")
lib/script/short_drama_import.py:968:         if used and ids[0] != used[-1] + 1:
lib/script/short_drama_import.py:971:         entries = [flat[value - 1] for value in ids]
lib/script/short_drama_import.py:980:                 entries[0][0],
lib/script/short_drama_import.py:986:                 opening_schedule=parsed.opening_schedule if index == 0 else None,
lib/script/short_drama_import.py:989:     if used != list(range(1, len(flat) + 1)):
lib/script/short_drama_import.py:995:     """把现有正式脚本各幕的 ``source_text`` 映射回 1-based beat id 分组。
lib/script/short_drama_import.py:1003:     cursor = 0
lib/script/short_drama_import.py:1007:             raise ValueError(f"第 {index + 1} 个分镜缺少内容锚（source_text），请整体重新分镜")
lib/script/short_drama_import.py:1012:             cursor += 1
lib/script/short_drama_import.py:1024:     提示词编写入口（D-10 第 0 步）用同一判定，不提供第二个口径。
```

### lib/script/script_generator.py

```text
lib/script/script_generator.py:38: from lib.i18n import _ as translate
lib/script/script_generator.py:142:             "提示词先于 K 帧生成，正文不得预写 K0、K1 等关键帧编号，也不要输出 video_prompt。"
lib/script/script_generator.py:239:             project_path: 项目目录路径，如 projects/test0205
lib/script/script_generator.py:242:             video_prompt_spec: 目标视频端点声明的提示词规范（如 ``minimax-h3-local``）；由调用方
lib/script/script_generator.py:245:                 项目里尚未落 ``video_provider_r2v`` 时用它补齐写作侧的目标模型事实。
lib/script/script_generator.py:269:         """编写入口的资产完整性前置（D-10 第 0 步）：与 AI 分镜入口同一判定。
lib/script/script_generator.py:596:         if not isinstance(scenes, list) or not scenes or not isinstance(scenes[0], Mapping):
lib/script/script_generator.py:598:         if str(scenes[0].get(targets.id_field)) != entry_id:
lib/script/script_generator.py:634:             position = order.index(entry_id) if entry_id in order else -1
lib/script/script_generator.py:636:             if position > 0:
lib/script/script_generator.py:637:                 previous_id = order[position - 1]
lib/script/script_generator.py:659:                 if position > 0:
lib/script/script_generator.py:664:                                 f"分镜 {entry_id} 的前一条分镜（{order[position - 1]}）还没有 image_prompt："
lib/script/script_generator.py:686:             raise ValueError(failures[0][1])
lib/script/script_generator.py:732:             # 存量剧本的发声条目没有时序锚点：提示词编写顺带按源稿顺序补齐，H3 方言才能
lib/script/script_generator.py:758:         顺序与视频生成弹窗落盘的位置一致：参考生视频桶（``video_provider_r2v``，提示词编写
lib/script/script_generator.py:762:         for key in ("video_provider_r2v", "video_provider_i2v", "video_backend"):
lib/script/script_generator.py:813:         if any(str(item.get("scene_id")) == f"E{episode}S01" for item in content_scenes):
lib/script/script_generator.py:882:         return fragment_scene_names(scenes.keys(), path.read_text(encoding="utf-8"))
lib/script/script_generator.py:969:             if position == 0:
lib/script/script_generator.py:971:             previous_id = order[position - 1]
lib/script/script_generator.py:1013:         return "9:16"
lib/script/script_generator.py:1021:         with open(path, encoding="utf-8") as f:
lib/script/script_generator.py:1032:             logger.info("Prompt text generation: elapsed_seconds=%.3f", perf_counter() - started)
```

### server/services/short_drama_workflow.py

```text
server/services/short_drama_workflow.py:60:     pending_authoring: int = 0
server/services/short_drama_workflow.py:158:         int(scene.get("duration_seconds") or 0),
server/services/short_drama_workflow.py:279:             declared_seconds = int(getattr(parsed, "total_duration", 0) or 0)
server/services/short_drama_workflow.py:375:     declared = int(getattr(parsed, "total_duration", 0) or 0)
server/services/short_drama_workflow.py:376:     actual = sum(int(scene.get("duration_seconds") or 0) for scene in script.get("scenes", []))
```

### lib/prompts/prompt_builders_script.py

```text
lib/prompts/prompt_builders_script.py:10: # 两段式分层文案（见 ADR 0041）：script_plan（normalize）= 内容、prompt_authoring（drama）= 视觉。
lib/prompts/prompt_builders_script.py:109:                     lines.append(f"  - 第 {utterance_index + 1} 句 [{delivery}] {speaker}{stamp}：{text}")
lib/prompts/prompt_builders_script.py:111:                     lines.append(f"  - 第 {utterance_index + 1} 句 [画外音]{stamp}：{text}")
lib/prompts/prompt_builders_script.py:119:                     and at >= 0
lib/prompts/prompt_builders_script.py:123:                     next_entry = utterances[utterance_index + 1] if utterance_index + 1 < len(utterances) else None
lib/prompts/prompt_builders_script.py:125:                     budget = f"    配时参考（估算，非校验）：需 {needed:.2f} 秒，预计结束 {end:.2f} 秒"
lib/prompts/prompt_builders_script.py:132:                         budget += f"；距下一句或片尾 {gap:+.2f} 秒"
lib/prompts/prompt_builders_script.py:133:                         if gap < 0:
lib/prompts/prompt_builders_script.py:165:     # 否则写作者只看到「通用」，不知道自己在给参考图生视频-2 这类专用模型写。
lib/prompts/prompt_builders_script.py:175:         "- 台词/画外音由 utterances 在视频组装阶段注入；正文不要写台词、(S1) 说话人编号、"
lib/prompts/prompt_builders_script.py:186:             "- 正文引用资产写 @资产名（如 @沈昭），不要自己写「图1」；参考图模式下系统会把资产名渲染成「名称图N」。"
lib/prompts/prompt_builders_script.py:204:     aspect_ratio: str = "16:9",
lib/prompts/prompt_builders_script.py:212:     内容抽取前移到 script_plan（见 ADR 0041）：分镜边界、出场资产、逐字口播 utterances、原文锚
lib/prompts/prompt_builders_script.py:218:     上下文不喂资产外观描述（D-10，2026-10-24 评审拍板）：出场资产在 ``scenes_content`` 里只有
lib/prompts/prompt_builders_script.py:226:         aspect_ratio_label={"9:16": "竖屏构图", "16:9": "横屏构图"}.get(aspect_ratio, f"{aspect_ratio} 构图"),
```

### lib/prompts/prompt_authoring_skill.py

```text
lib/prompts/prompt_authoring_skill.py:35: MAX_SKILL_CHARS = 200_000
lib/prompts/prompt_authoring_skill.py:79:     return re.sub(r"-{2,}", "-", text).strip("-")
lib/prompts/prompt_authoring_skill.py:100:     if not lines or lines[0].strip() != "---":
lib/prompts/prompt_authoring_skill.py:102:     for index in range(1, len(lines)):
lib/prompts/prompt_authoring_skill.py:104:             return "".join(lines[index + 1 :]).lstrip("\r\n")
lib/prompts/prompt_authoring_skill.py:112:         with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
lib/prompts/prompt_authoring_skill.py:125:         raw = path.read_text(encoding="utf-8-sig")
lib/prompts/prompt_authoring_skill.py:166:             _atomic_write(path, default.read_text(encoding="utf-8-sig"))
lib/prompts/prompt_authoring_skill.py:209:             _atomic_write(path, default.read_text(encoding="utf-8-sig"))
lib/prompts/prompt_authoring_skill.py:210:         data = json.loads(path.read_text(encoding="utf-8-sig"))
lib/prompts/prompt_authoring_skill.py:266:         return f"{models[0]} 专用"
lib/prompts/prompt_authoring_skill.py:324:     for index, rule in enumerate(_load_model_skill_rules(project_dir, seed=seed), start=1):
```

### lib/script/prompt_quality_review.py

```text
lib/script/prompt_quality_review.py:9:   ``action_writing_guide.md``）：每段 3–4 秒、只写一个主要攻防拍（最多一个主动作 + 一个反应）、
lib/script/prompt_quality_review.py:11: - Seedance 2.0 Superprompt 的 LINT 规则（MIT）中与具体供应商无关的部分：
lib/script/prompt_quality_review.py:12:   3 段甜点区、≥5 段会被模型合并、每段动作预算、@ 引用绑定。
lib/script/prompt_quality_review.py:25: # 手写提示词常见的段头变体：「第 0-1 秒：」「【第 0-1 秒】」。规范只认「0-1秒：」，
lib/script/prompt_quality_review.py:26: # 评测前先归一化，否则整段会被当成无时间段正文而直接判 0 分。
lib/script/prompt_quality_review.py:31: _KEYFRAME = re.compile(r"(?<![A-Za-z0-9_])[Kk]\d+")
lib/script/prompt_quality_review.py:45: # 会把每段都算成 0 个变化、让超密度的提示词静默通过。与中文表同口径：只用于计数。
lib/script/prompt_quality_review.py:74: # 需要多个步骤或改变人物状态的动作：4 秒级单段通常渲染不完整。
lib/script/prompt_quality_review.py:106: # 英文句号只在后接空白/结尾时切分，避免把 ``00:04.000`` 的小数点当成句界。
lib/script/prompt_quality_review.py:169:     """一条 ``0-4秒：…`` 时间段。"""
lib/script/prompt_quality_review.py:185:         lambda match: f"{match.group(1)}-{match.group(2)}秒：",
lib/script/prompt_quality_review.py:189:     for index, match in enumerate(_TIME_SEGMENT.finditer(normalized), 1):
lib/script/prompt_quality_review.py:190:         body = match.group(3).strip()
lib/script/prompt_quality_review.py:196:                 start=float(match.group(1)),
lib/script/prompt_quality_review.py:197:                 end=float(match.group(2)),
lib/script/prompt_quality_review.py:225:     count = 0
lib/script/prompt_quality_review.py:242:             count += 1
lib/script/prompt_quality_review.py:264:     previous_body = before[-1].body
lib/script/prompt_quality_review.py:265:     current_body = after[0].body
lib/script/prompt_quality_review.py:294:     previous_body = before[-1].body
lib/script/prompt_quality_review.py:295:     first_body = after[0].body
lib/script/prompt_quality_review.py:300:         window = first_body[max(0, index - 6) : index]
lib/script/prompt_quality_review.py:316:     return {"id": dimension_id, "score": max(0, score), "max": maximum, "findings": findings, "advice": advice}
lib/script/prompt_quality_review.py:323:     return number if number > 0 else None
lib/script/prompt_quality_review.py:328:         "score": 0,
lib/script/prompt_quality_review.py:329:         "max": 100,
lib/script/prompt_quality_review.py:330:         "coverage": 1.0,
lib/script/prompt_quality_review.py:334:                 "structure", 0, 10, ["没有可解析的“0-4秒：…”时间段"], ["每个时间段单独一行，从 0 秒起连续覆盖分镜时长"]
lib/script/prompt_quality_review.py:336:             _dimension("segment_budget", 0, 10, ["没有时间段"], ["每段 3–4 秒，按分镜时长拆成 2–5 段"]),
lib/script/prompt_quality_review.py:337:             _dimension("density", 0, 25, ["没有正文"], ["每段只写一个主要突出点"]),
lib/script/prompt_quality_review.py:338:             _dimension("feasibility", 0, 15, ["没有正文"], ["复杂动作拆到独立镜头"]),
lib/script/prompt_quality_review.py:339:             _dimension("staging", 0, 15, ["没有正文"], ["换场写断点词"]),
lib/script/prompt_quality_review.py:340:             _dimension("assets", 0, 10, ["没有资产引用"], ["用 @[登记名] 绑定资产"]),
lib/script/prompt_quality_review.py:341:             _dimension("frame", 0, 10, ["没有末段"], ["末段收在稳定定姿"]),
lib/script/prompt_quality_review.py:342:             _dimension("renderability", 0, 5, ["没有正文"], ["只写看得见的动作与变化"]),
lib/script/prompt_quality_review.py:345:         "advice": ["先按“0-4秒：…”写出至少一个时间段，再逐段压缩到一个主要突出点。"],
lib/script/prompt_quality_review.py:389:     transient_total = 0
lib/script/prompt_quality_review.py:402:         # 3–4 秒一段只承载一个主要攻防拍：一个主动作 + 一个可见结果/反应；
lib/script/prompt_quality_review.py:403:         # 神态、视线、持物变化算作同一拍的一部分，因此按 3 个可见变化给预算。
lib/script/prompt_quality_review.py:404:         budget = 3
lib/script/prompt_quality_review.py:413:             1
lib/script/prompt_quality_review.py:439:     structure_score = 10
lib/script/prompt_quality_review.py:442:         structure_score -= 4
lib/script/prompt_quality_review.py:444:         defects.append({"id": "keyframe_forward_reference", "severity": "high", "message": structure_findings[-1]})
lib/script/prompt_quality_review.py:446:         structure_score -= 3
lib/script/prompt_quality_review.py:448:         defects.append({"id": "wrapper_field", "severity": "medium", "message": structure_findings[-1]})
lib/script/prompt_quality_review.py:450:         structure_score -= 2
lib/script/prompt_quality_review.py:451:         structure_findings.append(f"正文含运镜/景别方括号「{camera_brackets[0]}」；image_prompt 的运镜由组装阶段生成")
lib/script/prompt_quality_review.py:452:         defects.append({"id": "camera_in_prompt", "severity": "medium", "message": structure_findings[-1]})
lib/script/prompt_quality_review.py:454:         structure_score -= 3
lib/script/prompt_quality_review.py:456:         defects.append({"id": "inline_time_segments", "severity": "high", "message": structure_findings[-1]})
lib/script/prompt_quality_review.py:458:         structure_score -= 6
lib/script/prompt_quality_review.py:460:         defects.append({"id": "duration_missing", "severity": "high", "message": structure_findings[-1]})
lib/script/prompt_quality_review.py:462:         cursor = 0.0
lib/script/prompt_quality_review.py:464:             if abs(segment.start - cursor) > 0.2:
lib/script/prompt_quality_review.py:465:                 structure_score -= 6
lib/script/prompt_quality_review.py:469:                 defects.append({"id": "timeline_gap", "severity": "high", "message": structure_findings[-1]})
lib/script/prompt_quality_review.py:472:                 structure_score -= 6
lib/script/prompt_quality_review.py:474:                 defects.append({"id": "timeline_invalid", "severity": "high", "message": structure_findings[-1]})
lib/script/prompt_quality_review.py:477:         if abs(cursor - duration) > 0.25:
lib/script/prompt_quality_review.py:478:             structure_score -= 6
lib/script/prompt_quality_review.py:480:             defects.append({"id": "timeline_coverage", "severity": "high", "message": structure_findings[-1]})
lib/script/prompt_quality_review.py:482:         advice.append("先把时间段写成独立行、从 0 秒连续覆盖到分镜时长，再谈动作密度。")
lib/script/prompt_quality_review.py:484:     segment_score = 10
lib/script/prompt_quality_review.py:488:         ideal = 3
lib/script/prompt_quality_review.py:489:     elif duration <= 4:
lib/script/prompt_quality_review.py:490:         ideal = 1
lib/script/prompt_quality_review.py:491:     elif duration <= 8:
lib/script/prompt_quality_review.py:492:         ideal = 2
lib/script/prompt_quality_review.py:493:     elif duration <= 12:
lib/script/prompt_quality_review.py:494:         ideal = 3
lib/script/prompt_quality_review.py:496:         ideal = 4
lib/script/prompt_quality_review.py:498:     if count > ideal + 1:
lib/script/prompt_quality_review.py:499:         segment_score -= 4
lib/script/prompt_quality_review.py:500:         segment_findings.append(f"{count} 个时间段，{duration_label}建议 {ideal} 段左右（每段 3–4 秒）")
lib/script/prompt_quality_review.py:501:         defects.append({"id": "segment_budget", "severity": "medium", "message": segment_findings[-1]})
lib/script/prompt_quality_review.py:502:     elif count < ideal - 1:
lib/script/prompt_quality_review.py:503:         segment_score -= 3
lib/script/prompt_quality_review.py:505:         defects.append({"id": "segment_budget", "severity": "medium", "message": segment_findings[-1]})
lib/script/prompt_quality_review.py:507:         if segment.duration < 1.5:
lib/script/prompt_quality_review.py:508:             segment_score -= 2
lib/script/prompt_quality_review.py:510:                 f"第{segment.index}段只有 {segment.duration:g} 秒，短于 1.5 秒；除非是硬切插入/单帧反应，否则模型来不及完成一个动作"
lib/script/prompt_quality_review.py:512:             defects.append({"id": "short_segment", "severity": "medium", "message": segment_findings[-1]})
lib/script/prompt_quality_review.py:513:         elif segment.duration > 5:
lib/script/prompt_quality_review.py:514:             segment_score -= 1
lib/script/prompt_quality_review.py:516:                 f"第{segment.index}段 {segment.duration:g} 秒，长于 5 秒上限；建议按 3–4 秒拆分并只保留一个突出点"
lib/script/prompt_quality_review.py:518:             defects.append({"id": "long_segment", "severity": "low", "message": segment_findings[-1]})
lib/script/prompt_quality_review.py:521:             "按分镜时长控制段数：每段 3–4 秒——6–8 秒 2 段、9–12 秒 3 段、13–15 秒通常 4 段（硬切插入可 5 段、单段可短到 1.5 秒）。"
lib/script/prompt_quality_review.py:524:     density_score = 25
lib/script/prompt_quality_review.py:528:         if excess > 0:
lib/script/prompt_quality_review.py:529:             density_score -= min(12, excess * 4)
lib/script/prompt_quality_review.py:536:     rate = total_actions / duration if duration else 0.0
lib/script/prompt_quality_review.py:537:     if rate > 1.0:
lib/script/prompt_quality_review.py:538:         density_score -= 5
lib/script/prompt_quality_review.py:540:             f"全片 {total_actions} 个可见变化 / {duration:g} 秒 = {rate:.1f} 个/秒，建议不超过 1 个/秒"
lib/script/prompt_quality_review.py:543:         defects.append({"id": "density_overload", "severity": "high", "message": density_findings[0]})
lib/script/prompt_quality_review.py:553:         flat_label = "、".join(str(index) for index in flat_by_segment[:4])
lib/script/prompt_quality_review.py:554:         density_score -= min(8, len(flat_by_segment) * 2)
lib/script/prompt_quality_review.py:559:         defects.append({"id": "flat_segment", "severity": "medium", "message": density_findings[-1]})
lib/script/prompt_quality_review.py:566:     feasibility_score = 15
lib/script/prompt_quality_review.py:572:                 feasibility_score -= 5
lib/script/prompt_quality_review.py:575:                     f"第{segment.index}段含换装「{action}」；换装是多步骤动作，4 秒内不可见完成"
lib/script/prompt_quality_review.py:578:                 feasibility_score -= 3
lib/script/prompt_quality_review.py:581:                 feasibility_score -= 3
lib/script/prompt_quality_review.py:585:                 feasibility_score -= 3
lib/script/prompt_quality_review.py:587:                 feasibility_findings.append(f"第{segment.index}段含跨空间移动「{action}」；一个 4 秒段走不完")
lib/script/prompt_quality_review.py:588:         if len(complex_actions) >= 2:
lib/script/prompt_quality_review.py:589:             feasibility_score -= 3
lib/script/prompt_quality_review.py:593:         defects.append({"id": "complex_action", "severity": severity, "message": feasibility_findings[0]})
lib/script/prompt_quality_review.py:597:     staging_score = 15
lib/script/prompt_quality_review.py:600:         if index > 0:
lib/script/prompt_quality_review.py:610:                 staging_score -= 5
lib/script/prompt_quality_review.py:612:                     f"第{segment.index}段开头没有承接或断点，切镜动机不明（「{leading[:24]}…」）；"
lib/script/prompt_quality_review.py:615:         if len(spaces) >= 2:
lib/script/prompt_quality_review.py:616:             staging_score -= 5
lib/script/prompt_quality_review.py:617:             staging_findings.append(f"第{segment.index}段同时出现 {('、'.join(spaces))}；一个 4 秒段内换空间不可渲染")
lib/script/prompt_quality_review.py:618:         previous_spaces = spaces_by_segment[index - 1] if index > 0 else []
lib/script/prompt_quality_review.py:625:             staging_score -= 5
lib/script/prompt_quality_review.py:634:                 staging_score -= 5
lib/script/prompt_quality_review.py:638:             staging_score -= 5
lib/script/prompt_quality_review.py:641:             staging_score -= 5
lib/script/prompt_quality_review.py:644:         defects.append({"id": "staging_conflict", "severity": "high", "message": staging_findings[0]})
lib/script/prompt_quality_review.py:648:     assets_score = 10
lib/script/prompt_quality_review.py:654:                 assets_score -= 5
lib/script/prompt_quality_review.py:658:             assets_score -= 2
lib/script/prompt_quality_review.py:661:         defects.append({"id": "asset_binding", "severity": "high", "message": assets_findings[0]})
lib/script/prompt_quality_review.py:668:     frame_score = 10
lib/script/prompt_quality_review.py:670:     last = segments[-1]
lib/script/prompt_quality_review.py:671:     tail = last.body[-24:]
lib/script/prompt_quality_review.py:673:         frame_score -= 7
lib/script/prompt_quality_review.py:676:         frame_score -= 4
lib/script/prompt_quality_review.py:679:         defects.append({"id": "unstable_end_frame", "severity": "medium", "message": frame_findings[0]})
lib/script/prompt_quality_review.py:683:     render_score = 5
lib/script/prompt_quality_review.py:685:     if transient_total > 1:
lib/script/prompt_quality_review.py:686:         render_score -= 2
lib/script/prompt_quality_review.py:689:         render_score -= 2
lib/script/prompt_quality_review.py:691:     if any(actions > budget + 2 for actions, budget in zip(action_counts, action_budgets, strict=True)):
lib/script/prompt_quality_review.py:692:         render_score -= 1
lib/script/prompt_quality_review.py:695:         labels = "、".join(f"第{index}段「{'/'.join(terms)}」" for index, terms in orientation_by_segment[:4])
lib/script/prompt_quality_review.py:696:         render_score -= min(4, len(orientation_by_segment) * 2)
lib/script/prompt_quality_review.py:698:         defects.append({"id": "unrenderable_orientation", "severity": "medium", "message": render_findings[-1]})
lib/script/prompt_quality_review.py:705:         defects.append({"id": "renderability", "severity": "medium", "message": render_findings[0]})
lib/script/prompt_quality_review.py:710:         _dimension("structure", structure_score, 10, structure_findings, []),
lib/script/prompt_quality_review.py:711:         _dimension("segment_budget", segment_score, 10, segment_findings, []),
lib/script/prompt_quality_review.py:712:         _dimension("density", density_score, 25, density_findings, []),
lib/script/prompt_quality_review.py:713:         _dimension("feasibility", feasibility_score, 15, feasibility_findings, []),
lib/script/prompt_quality_review.py:714:         _dimension("staging", staging_score, 15, staging_findings, []),
lib/script/prompt_quality_review.py:715:         _dimension("assets", assets_score, 10, assets_findings, []),
lib/script/prompt_quality_review.py:716:         _dimension("frame", frame_score, 10, frame_findings, []),
lib/script/prompt_quality_review.py:717:         _dimension("renderability", render_score, 5, render_findings, []),
lib/script/prompt_quality_review.py:720:         max(0, value)
lib/script/prompt_quality_review.py:733:     verdict = "fail" if has_high or score < 60 else "warn" if score < 85 else "pass"
lib/script/prompt_quality_review.py:736:         "max": 100,
lib/script/prompt_quality_review.py:737:         "coverage": 1.0,
```

### lib/script/prompt_review.py

```text
lib/script/prompt_review.py:6: 两种格式分别评测：``【镜头N】`` 旧格式走本模块的六维口径；``0-4秒：…`` 时间段格式走
lib/script/prompt_review.py:71:             "score": 0,
lib/script/prompt_review.py:72:             "max": 100,
lib/script/prompt_review.py:73:             "coverage": 1.0,
lib/script/prompt_review.py:76:                 _dimension("format", 0, 20, ["没有任何【镜头N｜景别】块"], ["先写至少一个镜头块"]),
lib/script/prompt_review.py:77:                 _dimension("richness", 0, 20, ["没有可评的镜头正文"], ["补主体动作、神态与环境"]),
lib/script/prompt_review.py:78:                 _dimension("continuity", 0, 20, ["没有镜头，无法承接"], ["先建立第一个镜头"]),
lib/script/prompt_review.py:79:                 _dimension("assets", 0, 20, ["没有资产引用"], ["用登记名 + 场景 token"]),
lib/script/prompt_review.py:80:                 _dimension("boundary", 0, 10, ["没有正文"], ["台词留在 utterances，提示词只写制作信息"]),
lib/script/prompt_review.py:81:                 _dimension("duration", 0, 10, ["没有镜头，无法配时长"], ["用连续时间段覆盖完整时长"]),
lib/script/prompt_review.py:84:             "advice": ["先写至少一个【镜头1｜景别】块，再补齐动态、调度、画面与光线、声音四层。"],
lib/script/prompt_review.py:105:     format_score = 20 if not format_findings else 10
lib/script/prompt_review.py:113:     richness_score = 20
lib/script/prompt_review.py:117:         chars = diagnostic["chars"] if isinstance(diagnostic["chars"], int) else 0
lib/script/prompt_review.py:119:             richness_score -= 4
lib/script/prompt_review.py:124:             richness_score -= 4
lib/script/prompt_review.py:129:             richness_score -= 4
lib/script/prompt_review.py:134:             richness_score -= 4
lib/script/prompt_review.py:138:     richness_score = max(0, richness_score)
lib/script/prompt_review.py:143:     continuity_score = 20
lib/script/prompt_review.py:145:         continuity_score -= 4
lib/script/prompt_review.py:149:             continuity_score -= 8
lib/script/prompt_review.py:153:             continuity_score -= 8
lib/script/prompt_review.py:156:     continuity_score = max(0, continuity_score)
lib/script/prompt_review.py:161:     assets_score = 20
lib/script/prompt_review.py:163:         assets_score = 8
lib/script/prompt_review.py:168:     boundary_score = 10
lib/script/prompt_review.py:170:         boundary_score = 0
lib/script/prompt_review.py:177:     duration_score = 10 if duration_problem is None else 0
lib/script/prompt_review.py:181:         advice.append("时间轴从 0 秒开始连续衔接，末镜结束时间必须等于分镜时长。")
lib/script/prompt_review.py:184:         _dimension("format", format_score, 20, format_findings, []),
lib/script/prompt_review.py:185:         _dimension("richness", richness_score, 20, richness_findings, []),
lib/script/prompt_review.py:186:         _dimension("continuity", continuity_score, 20, continuity_findings, []),
lib/script/prompt_review.py:187:         _dimension("assets", assets_score, 20, assets_findings, []),
lib/script/prompt_review.py:188:         _dimension("boundary", boundary_score, 10, boundary_findings, []),
lib/script/prompt_review.py:189:         _dimension("duration", duration_score, 10, duration_findings, []),
lib/script/prompt_review.py:193:     verdict = "fail" if has_high or score < 60 else "warn" if score < 85 else "pass"
lib/script/prompt_review.py:196:         "max": 100,
lib/script/prompt_review.py:197:         "coverage": 1.0,
```

### lib/script/shot_prompt_standard.py

```text
lib/script/shot_prompt_standard.py:1: """标准分镜提示词的封闭词表与格式闸（「方案设计/3. AI 分镜方案.md」D-3 / D-10 统一标准）。
lib/script/shot_prompt_standard.py:9:     【镜头1｜中景】平视机位，缓推。沈昭@[沈昭]站在床侧，左手把一张 A4 白纸举到台灯下……
lib/script/shot_prompt_standard.py:94: _MENTION = re.compile(r"(?<!\w)@(?:\[([^\]\r\n]+)\]|([\w\u4e00-\u9fff]+))")
lib/script/shot_prompt_standard.py:104: #: 视频模型只能自行补运动（ADR 0098 D2 的连续镜头要求）。
lib/script/shot_prompt_standard.py:127: BLOCK_MIN_CHARS = 70
lib/script/shot_prompt_standard.py:171: _STATIC_FRAME_DENSITY = 0.05
lib/script/shot_prompt_standard.py:172: _STATIC_FRAME_MIN_CHARS = 80
lib/script/shot_prompt_standard.py:173: _STATIC_FRAME_MIN_HITS = 3
lib/script/shot_prompt_standard.py:176: _COPY_MIN_CHARS = 16
lib/script/shot_prompt_standard.py:177: _COPY_RATIO = 0.9
lib/script/shot_prompt_standard.py:178: _COPY_MIN_RUN = 16
lib/script/shot_prompt_standard.py:181: _COPY_WARN_RATIO = 0.48
lib/script/shot_prompt_standard.py:182: _COPY_WARN_RUN = 10
lib/script/shot_prompt_standard.py:183: _STATIC_WARN_TERMS = 2
lib/script/shot_prompt_standard.py:184: _STATIC_WARN_DENSITY = 0.02
lib/script/shot_prompt_standard.py:185: _STATIC_WARN_MIN_CHARS = 50
lib/script/shot_prompt_standard.py:186: _WARNING_PENALTY = 15
lib/script/shot_prompt_standard.py:188: _MENTION_PROBLEM_PENALTY = 20
lib/script/shot_prompt_standard.py:189: _MENTION_WARNING_PENALTY = 5
lib/script/shot_prompt_standard.py:194: #: 视频 action 的时间段：``0-3秒`` / ``3~6 秒`` / ``9 至 12 秒``。
lib/script/shot_prompt_standard.py:197: #: 动态分镜提示词中，每个镜头块开头的时间段。H3 允许时间段前先放 `[推进]` 这类方括号运镜。
lib/script/shot_prompt_standard.py:199: #: H3 官方方括号运镜；有它时首句不再要求散文机位/运镜。
lib/script/shot_prompt_standard.py:203: #: 组装期字段：台词/说话人编号/参考图编号/H3 切换与声景都必须由视频组装阶段注入，
lib/script/shot_prompt_standard.py:208:     r"\bAt\s+\d{1,2}:\d{2}",
lib/script/shot_prompt_standard.py:219: _KEYFRAME_REFERENCE = re.compile(r"(?<![A-Za-z0-9_])[Kk]\d+")
lib/script/shot_prompt_standard.py:222: #: 镜头标记不能再替正文凑数（2026-10-24 评审拍板）。NFKC 折叠全角标点后再匹配。
lib/script/shot_prompt_standard.py:242:         number = int(mark.group(1))
lib/script/shot_prompt_standard.py:243:         end = marks[position + 1].start() if position + 1 < len(marks) else len(scene)
lib/script/shot_prompt_standard.py:248:         blocks.append(ShotBlock(number=number, shot_size=(mark.group(2) or "").strip(), body=body))
lib/script/shot_prompt_standard.py:264:     return [match.group(0).strip() for match in _DIALOGUE_LINE.finditer(text)]
lib/script/shot_prompt_standard.py:277:     first = matches[0]
lib/script/shot_prompt_standard.py:278:     line_number = text.count("\n", 0, first.start()) + 1
lib/script/shot_prompt_standard.py:279:     snippet = first.group(0).strip()
lib/script/shot_prompt_standard.py:280:     if len(snippet) > 40:
lib/script/shot_prompt_standard.py:281:         snippet = f"{snippet[:40]}…"
lib/script/shot_prompt_standard.py:298:     match = SequenceMatcher(None, left, right, autojunk=False).find_longest_match(0, len(left), 0, len(right))
lib/script/shot_prompt_standard.py:306:     ``score`` 是三项硬闸与提示项的扣分结果（满分 100），只用于纵向比较与阈值标定；
lib/script/shot_prompt_standard.py:348:         return VideoPromptDeltaMetrics(0, 0, (), (), 0.0, 0.0, 0, None, (), "action 为空", 0)
lib/script/shot_prompt_standard.py:355:     camera_terms = tuple(dict.fromkeys(match.group(0) for match in _CAMERA_LANGUAGE.finditer(text)))
lib/script/shot_prompt_standard.py:370:     max_similarity = 0.0
lib/script/shot_prompt_standard.py:371:     max_verbatim_run = 0
lib/script/shot_prompt_standard.py:384:             f"action 出现镜头语言「{camera_terms[0]}」：运镜只由 camera_motion 承载，"
lib/script/shot_prompt_standard.py:389:             f"action 复述静帧（静态外观词占比 {static_density:.0%}："
lib/script/shot_prompt_standard.py:390:             f"{'、'.join(static_terms[:4])}）：长相、服装、光线已由分镜提示词与 K 帧承载，"
lib/script/shot_prompt_standard.py:394:         snippet = copied_sentence if len(copied_sentence) <= 24 else f"{copied_sentence[:24]}…"
lib/script/shot_prompt_standard.py:397:             f"（相似度 {max_similarity:.2f}，最长逐字重合 {max_verbatim_run} 字）：「{snippet}」；"
lib/script/shot_prompt_standard.py:403:         problem = mention.problems[0]
lib/script/shot_prompt_standard.py:408:                 f"疑似复述：最大相似度 {max_similarity:.2f}、最长逐字重合 {max_verbatim_run} 字"
lib/script/shot_prompt_standard.py:409:                 f"（硬阈值 {_COPY_RATIO:.2f} / {_COPY_MIN_RUN} 字）"
lib/script/shot_prompt_standard.py:416:                 f"疑似静帧复述：{'、'.join(static_terms[:4])} 占 {static_density:.0%}"
lib/script/shot_prompt_standard.py:417:                 f"（硬阈值 {_STATIC_FRAME_DENSITY:.0%}）"
lib/script/shot_prompt_standard.py:420:         100
lib/script/shot_prompt_standard.py:421:         - (40 if camera_terms else 0)
lib/script/shot_prompt_standard.py:422:         - (30 if static_failed else 0)
lib/script/shot_prompt_standard.py:423:         - (30 if copy_failed else 0)
lib/script/shot_prompt_standard.py:426:         - (_MENTION_PROBLEM_PENALTY if mention.problems else 0)
lib/script/shot_prompt_standard.py:439:         score=max(0, score),
lib/script/shot_prompt_standard.py:473:     """视频 action 的时间段必须从 0 起连续覆盖分镜时长。
lib/script/shot_prompt_standard.py:475:     只在正文已经写了 ``0-x秒`` 这类时间段时校验；没有时间段的存量文本不判，避免把旧数据
lib/script/shot_prompt_standard.py:482:     if duration <= 0:
lib/script/shot_prompt_standard.py:484:     segments = [(float(m.group(1)), float(m.group(2))) for m in _TIME_SEGMENT.finditer(action)]
lib/script/shot_prompt_standard.py:487:     cursor = 0.0
lib/script/shot_prompt_standard.py:489:         if abs(start - cursor) > 0.2:
lib/script/shot_prompt_standard.py:490:             return f"时间段必须从 0 秒起连续衔接：当前段从 {start:g} 秒开始，上一段停在 {cursor:g} 秒"
lib/script/shot_prompt_standard.py:494:     if abs(cursor - duration) > 0.25:
lib/script/shot_prompt_standard.py:521:             and bool(_GENERIC_AMBIENCE.fullmatch(previous_sound.group(1).strip()))
lib/script/shot_prompt_standard.py:526:             and bool(_GENERIC_AMBIENCE.fullmatch(current_sound.group(1).strip()))
lib/script/shot_prompt_standard.py:541:     每个 ``【镜头N】`` 块必须带连续时间段，时间轴从 0 秒覆盖到分镜时长。块内可以沿用旧的
lib/script/shot_prompt_standard.py:542:     四层标签（主体动态 / 空间调度 / 画面与光线 / 声音），也可以按 H3 / fea_1026 的 action
lib/script/shot_prompt_standard.py:543:     写法：``[推进] 0-3秒：…`` 只写变化，声音可选 ``环境声：`` 行。提示词在 K 帧之前生成，
lib/script/shot_prompt_standard.py:549:         # 不再强制【镜头N】分段：H3 用 [Shot N]，通用模型也可能写成单段。只保留 K 帧前向引用
lib/script/shot_prompt_standard.py:560:             return "每个时间段必须单独一行；不要写成 0-4秒：…4-8秒：… 这种一行连续段落"
lib/script/shot_prompt_standard.py:567:     if duration <= 0:
lib/script/shot_prompt_standard.py:568:         return "分镜时长必须大于 0 秒"
lib/script/shot_prompt_standard.py:570:     cursor = 0.0
lib/script/shot_prompt_standard.py:575:         start, end = float(match.group(1)), float(match.group(2))
lib/script/shot_prompt_standard.py:576:         if abs(start - cursor) > 0.2:
lib/script/shot_prompt_standard.py:578:                 f"镜头{block.number} 的时间段从 {start:g} 秒开始，上一镜停在 {cursor:g} 秒；各镜头必须从 0 秒起连续衔接"
lib/script/shot_prompt_standard.py:582:         # 旧四层写法：四层齐全才放行。H3 / fea_1026 的 action 写法只要求时间段 + 动作变化，
lib/script/shot_prompt_standard.py:594:     if abs(cursor - duration) > 0.25:
lib/script/shot_prompt_standard.py:601:     return list(dict.fromkeys(match.group(1).strip() for match in _TOKEN.finditer(text)))
lib/script/shot_prompt_standard.py:608:         name = (match.group(1) or match.group(2) or "").strip()
lib/script/shot_prompt_standard.py:663:     return split_derivative_reference(asset_name_comparison_key(inner))[0]
lib/script/shot_prompt_standard.py:681:     previous_text = before[-1].body
lib/script/shot_prompt_standard.py:682:     current_text = after[0].body
lib/script/shot_prompt_standard.py:695:         f"上一镜末镜：{previous_text.strip()[:90]}；本镜首镜：{current_text.strip()[:90]}。"
lib/script/shot_prompt_standard.py:708:     if start < 0:
lib/script/shot_prompt_standard.py:710:     prefix = text[max(0, start - 10) : start]
lib/script/shot_prompt_standard.py:730:     previous_text = before[-1].body
lib/script/shot_prompt_standard.py:731:     first_text = after[0].body
lib/script/shot_prompt_standard.py:732:     second_text = after[1].body if len(after) > 1 else ""
lib/script/shot_prompt_standard.py:779:         # 【镜头N】不再是硬要求；H3 用 [Shot N]，通用模型也可单段。这里只做资产 token 检查。
lib/script/shot_prompt_standard.py:781:     if [block.number for block in blocks] != list(range(1, len(blocks) + 1)):
lib/script/shot_prompt_standard.py:782:         return "镜头编号必须从 1 开始连续递增，不重不漏"
lib/script/shot_prompt_standard.py:787:     for block in blocks[1:]:
lib/script/shot_prompt_standard.py:806:     for left, right in itertools.combinations(bodies, 2):
lib/script/shot_prompt_standard.py:807:         if SequenceMatcher(None, left, right, autojunk=False).ratio() >= 0.92:
lib/script/shot_prompt_standard.py:818:     first_sentence = _bare_text(block.body.split("。", 1)[0])
lib/script/shot_prompt_standard.py:866:     left_tokens = {match.group(1).strip() for match in _TOKEN.finditer(left.body)}
lib/script/shot_prompt_standard.py:867:     right_tokens = {match.group(1).strip() for match in _TOKEN.finditer(right.body)}
lib/script/shot_prompt_standard.py:898:     return f"原文锚写明「{anchor.group(0)}」，但提示词出现位移「{hit.group(0)}」；删掉位移，只保留原地反应"
lib/script/shot_prompt_standard.py:905:         inner = match.group(1).strip()
```

### lib/script/source_import.py

```text
lib/script/source_import.py:33: MAX_SOURCE_CHARS = 50_000
lib/script/source_import.py:35: #: 短原文放宽 beat 下限的阈值：梗概类短文本很难写满 10 个 beat。
lib/script/source_import.py:36: SHORT_SOURCE_CHARS = 1_500
lib/script/source_import.py:40: MAX_CONTINUITY_EPISODES = 5
lib/script/source_import.py:42: #: 口播字数预算（阅读单位/秒）。下限保证本集信息量；上限扣掉机械分镜每段约 1.2 秒的
lib/script/source_import.py:43: #: 画面时间后得出（默认语速 5 字/秒，见 ``lib/speech/speech_rate.py``）。
lib/script/source_import.py:44: SPOKEN_MIN_UNITS_PER_SECOND = 4.0
lib/script/source_import.py:45: SPOKEN_MAX_UNITS_PER_SECOND = 4.5
lib/script/source_import.py:49: SPOKEN_MIN_CHARS_FLOOR = 350
lib/script/source_import.py:52: #: 导入稿按 2 秒/拍切，工厂档位的 350~500 固定区间会与 53 拍下限互相矛盾。
lib/script/source_import.py:53: MAX_ACTION_LINE_CHARS = 12
lib/script/source_import.py:55: #: 拍数：机检 E12 下限为 ceil(秒数 / 2)（每拍 2 秒）；提示词上限留 35% 拆拍余量。
lib/script/source_import.py:56: BEAT_SECONDS = 2.0
lib/script/source_import.py:57: MAX_BEATS_RATIO = 1.35
lib/script/source_import.py:61:     """本集拍数下限：每拍按 ``BEAT_SECONDS`` 预算，与机检 E12 同源。"""
lib/script/source_import.py:78:     "黄金前3秒钩子",
lib/script/source_import.py:92:     （如标准档 91 秒、漫剧档 60 秒），写死的下限会高于按秒数算出的上限，区间直接为空。
lib/script/source_import.py:112:         """口播上限：不低于下限；短档（如 75 秒）被红线顶到同一数字时不再留区间。"""
lib/script/source_import.py:128:     label="标准档 90~120 秒",
lib/script/source_import.py:129:     target_seconds=105,
lib/script/source_import.py:130:     min_seconds=90,
lib/script/source_import.py:131:     max_seconds=120,
lib/script/source_import.py:132:     max_scenes=2,
lib/script/source_import.py:133:     min_dialogue_lines=16,
lib/script/source_import.py:138:     label="长档 165~195 秒（约 3 分钟，双回合 + 中段小钩）",
lib/script/source_import.py:139:     target_seconds=180,
lib/script/source_import.py:140:     min_seconds=165,
lib/script/source_import.py:141:     max_seconds=195,
lib/script/source_import.py:142:     max_scenes=3,
lib/script/source_import.py:143:     min_dialogue_lines=24,
lib/script/source_import.py:148:     label="漫剧档 60~90 秒",
lib/script/source_import.py:149:     target_seconds=75,
lib/script/source_import.py:150:     min_seconds=60,
lib/script/source_import.py:151:     max_seconds=90,
lib/script/source_import.py:152:     max_scenes=2,
lib/script/source_import.py:153:     # 350 字红线顶上来后，10 行会被迫写成 35 字/行的超长句；提到 18 行让每句落在常规区间。
lib/script/source_import.py:154:     min_dialogue_lines=18,
lib/script/source_import.py:162:     未设目标时长按标准档 105 秒；``>=150`` 长档、``<=90`` 漫剧档，其余标准档——与
lib/script/source_import.py:168:     if episode_target_duration >= 150:
lib/script/source_import.py:170:     if episode_target_duration <= 90:
lib/script/source_import.py:226:         if type(number) is int and number > 0:
lib/script/source_import.py:292:     """原文 revision：原文 UTF-8 字节的 sha256，与源稿 revision 同一算法。"""
lib/script/source_import.py:294:     return _revision(text.encode("utf-8"))
lib/script/source_import.py:298:     return hashlib.sha256(raw).hexdigest()
lib/script/source_import.py:339:     return f"{ORIGINAL_DIR}/episode_{episode:02d}.txt"
lib/script/source_import.py:343:     return f"{ORIGINAL_DIR}/episode_{episode:02d}.meta.json"
lib/script/source_import.py:355:     text_path = source_dir / "import" / f"episode_{episode:02d}.txt"
lib/script/source_import.py:357:         text = text_path.read_text(encoding="utf-8")
lib/script/source_import.py:360:     meta = _read_meta(source_dir / "import" / f"episode_{episode:02d}.meta.json")
lib/script/source_import.py:383:     path = source_dir / "import" / f"episode_{episode:02d}.txt"
lib/script/source_import.py:384:     raw = text.encode("utf-8")
lib/script/source_import.py:392:     path = source_dir / "import" / f"episode_{episode:02d}.meta.json"
lib/script/source_import.py:393:     payload = json.dumps(meta.as_dict(), ensure_ascii=False, indent=2).encode("utf-8")
lib/script/source_import.py:416:     path = source_dir / "short_drama" / "episodes" / f"episode_{episode:02d}.md"
lib/script/source_import.py:437:     path = source_dir / "short_drama" / "episodes" / f"episode_{episode:02d}.md"
lib/script/source_import.py:445:     raw = markdown.encode("utf-8")
lib/script/source_import.py:466:     截断。篇幅体量与机检规则（E1-E14）不在这里阻断，由 :func:`lib.short_drama_quality.check_episode`
lib/script/source_import.py:489:     dialogue_lines = sum(1 for beat in beats if beat.kind == "dialogue")
lib/script/source_import.py:508:     min_beats = 6 if source_chars < SHORT_SOURCE_CHARS else 10
lib/script/source_import.py:516:             f"（角色台词与旁白/画外音合计；本档 {tier.target_seconds} 秒按约 4 字/秒折算）"
lib/script/source_import.py:521:             "（机械分镜每段还要留约 1.2 秒画面；请延长单集目标时长，而不是压缩剧情）"
lib/script/source_import.py:548:         failures.append("缺少头部字段【黄金前3秒钩子】")
lib/script/source_import.py:551:     if parsed.total_duration <= 0:
lib/script/source_import.py:552:         failures.append("缺少或无法解析头部字段【本集时长】（需写成「【本集时长】：90 秒」）")
```

### server/services/short_drama_generation.py

```text
server/services/short_drama_generation.py:17: _CONTEXT_LIMIT = 48_000
server/services/short_drama_generation.py:18: _FILE_LIMIT = 12_000
server/services/short_drama_generation.py:19: _RULES_LIMIT = 24_000
server/services/short_drama_generation.py:26:     tree = ast.parse(raw.decode("utf-8-sig"))
server/services/short_drama_generation.py:45:                     if len(matched) == 1:
server/services/short_drama_generation.py:46:                         values[matched[0]] = value
server/services/short_drama_generation.py:62:             "sha256": hashlib.sha256(raw).hexdigest(),
server/services/short_drama_generation.py:83:         "规则和预算在同次写作中落实，不输出额外质量报告。单集规划与正文先按 golden-3s-hook-library.md 的案例选择适配钩子，"
server/services/short_drama_generation.py:84:         "实际正文开头须兑现首帧与0—3秒触发结果，给出模板规定的开场节拍，不把坐下、摆物等准备动作放在钩子之前。"
server/services/short_drama_generation.py:101:     project_data = json.loads(project_file.read_text(encoding="utf-8")) if project_file.is_file() else {}
server/services/short_drama_generation.py:121:     plan_relative = f"episode-plan/episode_{episode:02d}.plan.md" if episode is not None else None
server/services/short_drama_generation.py:129:                 selected_plan = raw_plan.decode("utf-8-sig")
server/services/short_drama_generation.py:133:                     "file_sha256": hashlib.sha256(raw_plan).hexdigest(),
server/services/short_drama_generation.py:144:                 sha256=hashlib.sha256(selected_plan.encode("utf-8")).hexdigest(),
server/services/short_drama_generation.py:145:                 hash_basis="normalized_utf8_text",
server/services/short_drama_generation.py:169:                 "hash_basis": "normalized_utf8_text",
server/services/short_drama_generation.py:170:                 "sha256": hashlib.sha256(skill.encode("utf-8")).hexdigest(),
server/services/short_drama_generation.py:194:     hook_files = ["references/golden-3s-hook-library.md"] if artifact_kind in {"episode", "episode_plan"} else []
server/services/short_drama_generation.py:206:             text = raw.decode("utf-8-sig")
server/services/short_drama_generation.py:217:             protected_rules.append(parts[-1])
server/services/short_drama_generation.py:221:                 "sha256": hashlib.sha256(raw).hexdigest(),
server/services/short_drama_generation.py:240:     if episode is not None and episode > 1 and artifact_kind in {"episode", "episode_plan"}:
server/services/short_drama_generation.py:241:         relative_paths.append(f"episodes/episode_{episode - 1:02d}.md")
server/services/short_drama_generation.py:250:         relative_paths.append(f"episodes/episode_{episode:02d}.md")
server/services/short_drama_generation.py:260:             text = raw.decode("utf-8-sig")
server/services/short_drama_generation.py:266:         is_previous = episode is not None and relative == f"episodes/episode_{episode - 1:02d}.md"
server/services/short_drama_generation.py:267:         if truncated and is_previous and limit > 100:
server/services/short_drama_generation.py:268:             head = limit // 3
server/services/short_drama_generation.py:276:                 "sha256": hashlib.sha256(raw).hexdigest(),
server/services/short_drama_generation.py:309:         "version": 16,
```

### agent_runtime_profile/.claude/skills/generate-script/references/skill-models.json

```text
agent_runtime_profile/.claude/skills/generate-script/references/skill-models.json:2:   "version": 1,
agent_runtime_profile/.claude/skills/generate-script/references/skill-models.json:5:       "id": "runninghub-reference-video-2",
agent_runtime_profile/.claude/skills/generate-script/references/skill-models.json:6:       "label": "参考图生视频-2 专用",
agent_runtime_profile/.claude/skills/generate-script/references/skill-models.json:7:       "description": "RunningHub 参考图生视频-2（ce-5）：单镜头参考图生视频，无首帧/尾帧，最多 9 张参考图",
agent_runtime_profile/.claude/skills/generate-script/references/skill-models.json:9:         "参考图生视频-2",
agent_runtime_profile/.claude/skills/generate-script/references/skill-models.json:10:         "参考图生视频 2",
agent_runtime_profile/.claude/skills/generate-script/references/skill-models.json:11:         "参考图生视频－2"
agent_runtime_profile/.claude/skills/generate-script/references/skill-models.json:14:       "file": "writing-rules.reference-video-2.md"
```

### agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.md

```text
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.md:15: - **3–4 秒一段，一段一个主要突出点**：每段只写一个主要攻防拍（一个剧情节拍），并写清「起点状态 → 动作触发 → 结束状态」——模型要知道这一段从哪开始、做到哪结束。13–15 秒通常写 4 段；带硬切插入、门板特写、单帧反应时可以写到 5 段，单段可短到 1.5 秒。9–12 秒写 3 段，6–8 秒写 2 段，5 秒 1–2 段，4 秒及以下 1 段；每段单独一行，格式为 `0-3秒：…`、`3-7秒：…`。
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.md:18: - **只写 3–4 秒镜头里肉眼可判的整体动作**：禁写一切**肉眼难辨的皮肤 / 肌肉 / 眼球细节**（指节泛白、青筋、瞳孔收缩、喉结滚动、睫毛颤动、肩背回收一寸）和**依赖画面外角度的朝向**（侧身、半侧身、侧过脸、侧头、余光）。可见的只有：整只手 / 整条手臂 / 整个肩膀 / 整个头部的朝向与位移。改用屏幕方向能读出的动作：面对 / 背对 / 转身 / 走到 / 退开半步 / 让开 / 停步 / 抬手 / 递出 / 挡在 / 抬眼看向。人物朝向只写「面向谁 / 背对谁 / 退出画面」；要换朝向就写「转身面向…」，不要写「侧身」。
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.md:27: `身体一僵` 仅指**整个上身明显停顿/定住**，不写肩、背、腰的局部细微变化（「肩背回收一寸」「后背绷紧」仍按闸门 2 退回）。`低头/抬头` 写整个头部的可见朝向变化，不写视线下压、眼睑半垂这类细节。
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.md:29: 优先选整只手 / 整条手臂 / 整个肩膀 / 整个头部的动作；词库是起点，不是穷举。负向清单见硬闸门第 2 条。
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.md:36: - **红果式紧凑感**：13–15 秒的分镜至少要有 3 个戏剧增量，9–12 秒至少 2 个，6–8 秒至少 1 个；不允许连续两段都只是说话、对视或环境。冲突动作要落在台词重音上：说「签了」时把协议推过去，说「你确定」时把证据拍下，说「让开」时人已经挡在门口。用打断、抢话、逼近、后退、夺过、拦住、护住、让开、亮出物证制造回合感。
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.md:37: - **增量 ≠ 小反转 ≠ 大反转（硬规则）**：增量是新信息、新威胁、新代价、新阻碍，或让压力升级的可见反应；小反转是这一回合内攻守易位（谁占上风变了，关系没变）；大反转是关系、权力或身份的改变。每段都要有增量；**13–15 秒内小反转最多 2 次、大反转最多 1 次**。不够增量时，用「加价、逼近、拖延、试探、护住、夺走」逐层加压，不要用「对方突然改口 / 让步 / 翻脸」硬掰关系。每次反转前必须有压力累积：先施压、再反弹、再加码，最后才翻。
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.md:46:   反例（画面只给台词做注释，平淡、没有增量）：「0-3秒：视觉：内景卧房，@[林清]看着@[陈峰]。动作：@[林清]抬头看向@[陈峰]。3-7秒：视觉：仍是卧房。动作：@[陈峰]站着不动，面无表情。」
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.md:48:   「0-3秒：视觉：内景卧房，木榻靠墙，纸窗日光从右侧斜落在榻面，@[萧炎]半躺在榻内侧，右手搭在榻沿，食指戴着@[黑色古戒]。动作：@[黑色古戒]戒面暗光一闪，@[萧炎]双眼猛然睁开、眉峰压紧。声音：窗外鸟鸣、布帐轻响、戒面一声极轻的嗡鸣。
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.md:49:   3-7秒：视觉：仍是卧房榻边，木榻与布帐保持不动，中景。动作：@[萧炎]拳头攥紧后一拳砸在榻沿上，木榻随之一震，他下颌绷紧。声音：拳头砸在榻沿的闷响、木榻吱呀一声。
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.md:50:   7-11秒：视觉：硬切，门板近景，旧木门板与铜门环占满画面，门缝下透进一线院光。动作：门缝下的院光被门外脚影遮住一瞬，随后稳定下来。声音：门外脚步声由远及近，停在门外。」
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.md:57: - **动作要可完成**：换装、下床、开门、穿过院子这类多步骤动作不要和别的动作塞进同一段；一个 3–4 秒段只要求完成一个主要动作。必须换空间时用「硬切」写成状态切换，或拆到下一段。
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.md:58: - **时间段连续**：第一段从 `0秒` 开始，后一段起点等于前一段终点，末段终点等于条目的 `duration_seconds`；**每个时间段必须单独一行**，不要写成 `0-4秒：…4-8秒：…` 这种一行连续段落。
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.md:65: - **台词预算**：常规按 5 字/秒估算；情绪爆点 / 强冲突戏可按 5.5–6.5 字/秒估算。无论哪种，都不得超过「幕时长 − 镜头数 × 1.2 秒」；说话多的幕少切镜头，动作多的幕才多切。不要为了保守按 5 字/秒把台词压少，导致画面撑不满。
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.md:72: - **前向引用禁止**：提示词先于参考素材生成，正文不得出现 `K0`、`K1` 等关键帧编号，也不得写“首帧图”“尾帧图”。
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.md:73: - **包装字段禁止**：不要写 `Reference_Images`、`Scene`、`Composition`、`Avoid`、画面比例、模型参数或资产编号；系统会在生成时统一渲染。不要写 `[Shot N]`、`At/cut`、`<Subject N>`、`<Picture N>`、`<d>`、`(S1)`、`Camera_Motion`、`Ambiance_Audio`、`overall_soundscape`、`Dialogue`。
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.md:77: - **image_prompt.composition.lighting**：描述具体的光源、方向、色温（如「左侧窗户透入的暖黄色晨光（约 3500K）」「头顶单点冷白色的吊灯」）；它只用于分镜图取景，不进入动态正文。
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.md:82: 1. **硬闸门**（下面 8 条，任一不过即停，不进入质量项）
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.md:83: 2. **结构**（段数、时长、承接）
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.md:84: 3. **质量项**（评分）
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.md:88: ### 硬闸门（必过，8 条）
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.md:90: 1. `@[...]` 内逐字匹配当前分镜出场资产清单的登记名，动作全在 `]` 之外。**判定：自动**（`_lint_tokens` / `lint_shot_prompt`）。
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.md:91: 2. 无肉眼难辨的皮肤 / 肌肉 / 眼球细节（指节泛白、青筋、瞳孔收缩、喉结滚动、睫毛颤动、肩背回收一寸）和无画面外角度朝向（侧身、半侧身、侧过脸、侧头、余光）。**判定：半自动**（禁词/类别正则初筛 + 人工复核）。
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.md:92: 3. 连续镜头的摄影路径写入 scene；composition 保留静帧取景。不得把时间分段当成切镜，也不逐段堆叠相互冲突的机位。**判定：人工**。
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.md:93: 4. 时间段从 0 秒连续覆盖 `duration_seconds`，每段单独一行。**判定：自动**（`storyboard_motion_prompt_problem`）。
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.md:94: 5. 无 K 编号、包装字段、台词原句。**判定：自动**（`_ASSEMBLY_ONLY` / `dialogue_line_problem`）。
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.md:95: 6. 未新增原文之外的事件、道具、结果（含流血、掉落、碎裂）。**判定：半自动**（道具白名单自动；新事件/结果人工）。
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.md:96: 7. 原文锚写明不动的，无位移（后退、转身、走动、后脚跟抵地）。**判定：半自动**（“原地不动/站定”可启发式初筛；语义人工）。
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.md:97: 8. 每段 ≤ 一个主动作 + 一个反应（动作链 = 施压方 1 个主动作 + 受方 1 个可见反应）。**判定：半自动**（动作计数初筛；语义人工）。
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.md:104: - 每段是否 3–4 秒：13–15 秒通常 4 段、9–12 秒 3 段、6–8 秒 2 段、5 秒 1–2 段、4 秒及以下 1 段。
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.md:110: - 每段的增量是信息 / 威胁 / 代价 / 阻碍，还是小反转 / 大反转？13–15 秒内小反转是否 ≤2、大反转是否 ≤1，反转前是否有压力累积？
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.md:124: - 开篇 ~3–4 秒直接落在冲突顶点或压力动作上：捉奸、甩脸、砸、摔、逼问、亮物证，禁铺垫性远景和介绍。
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.md:125: - 每 3–4 秒一个攻防拍：施压 → 反弹 → 刺探 → 加压，或亮底牌、付代价、护住筹码；每段必须有戏剧增量，
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.md:127: - 每 ~15 秒至少一次增量（新信息 / 新威胁 / 新代价 / 新阻碍）；13–15 秒内小反转最多 2 次、大反转最多 1 次，且每次反转前必须有压力累积。
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.md:136: > 0-3.5秒：视觉：@[外景・萧家测验广场・日]中央，黑色魔石碑立在灰白石砖上，@[测验员]站在碑旁，右掌按在碑面，@[萧炎]在碑前人群包围中，右上方日光压下，中景。动作：@[测验员]一掌拍上碑面，碑面骤然亮起并浮出五道刺眼字迹；@[萧炎]肩背一僵，脚步停住，碑光映亮他的脸。
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.md:138: > 3.5-6.5秒：……@[萧炎]退开半步，后脚跟抵住石砖缝停住，下颌绷紧。……@[萧炎]右手在身侧攥紧，指甲刺进掌心，指节泛白。
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.md:140: 1. **闸门 1**：`@[外景・萧家测验广场・日]`。写 `@` 前没有复制清单，把地点描述、时段一起包进了资产名。若清单登记名是「萧家测验广场」，应写 `@[萧家测验广场]`，把「外景」「日」写在正文。同一类错误：`@[萧炎攥拳]` 把动作写进资产名，应改成 `@[萧炎]攥拳`。
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.md:141: 2. **闸门 3**：`中景`。孤立的景别标签改由 `composition.shot_type` 承载；连续摄影所需的取景变化保留在 scene。
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.md:142: 3. **闸门 7**：`退开半步`、`后脚跟抵住石砖缝停住`。原文锚写「如木桩待在原地」时不得补位移；删掉位移，只保留原文已有的「指甲刺进掌心」「唇角自嘲」。
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.md:143: 4. **闸门 2**：`指节泛白`、`肩背一僵`。前者是肉眼难辨的皮肤细节，改成整体可见动作「右手攥紧」；后者若原文没有对应的整体动作，也删掉或换成整条手臂/整个肩膀的可见变化。
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.md:157: B编号是原文事件，不是镜头编号；可将这些开场事件组织在同一个0—3秒时间段中，不为每个零点几秒的beat单独创建时间段或切镜，但触发与结果的先后、对白起点仍按开场契约保持。
```

### agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.reference-video-2.md

```text
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.reference-video-2.md:1: <!-- 参考图生视频-2 专用写作规则（独立文件）。
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.reference-video-2.md:5: # 分镜提示词编写 · 参考图生视频-2 专用
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.reference-video-2.md:11: 本 skill 只用于 `RunningHub / 参考图生视频-2`（端点 ce-5）：
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.reference-video-2.md:14: - `first_frame=false`、`last_frame=false`：K 帧**不是**首帧/尾帧，只是参考图；不要写“从 K0 开始、到 K3 结束”，也不要指望尾帧作为 last_frame 下发。
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.reference-video-2.md:15: - `max_reference_images=9`：资产图 + K 帧共享 9 个名额；不要引用当前分镜出场清单之外的资产。
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.reference-video-2.md:16: - `durations=4–15 秒`：遵守实际模型时长能力；镜头模式由叙事需要决定，时长不意味着只能连续镜头。
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.reference-video-2.md:29: ### 1. 先选镜头模式，再安排景别与调度
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.reference-video-2.md:36: ### 2. 时间段 = 节拍，不是镜头
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.reference-video-2.md:38: - 保留 `0-3.5秒：` 这类时间段格式，每段单独一行，从 0 秒连续覆盖到 `duration_seconds`。
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.reference-video-2.md:41: - 4–15 秒通常写 3–4 拍；13 秒写 4 拍。拍与拍之间是压力累积，不是“群众又笑了一次”。
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.reference-video-2.md:43: ### 3. 视觉锚点 + 动作增量（每段两行）
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.reference-video-2.md:50: ### 4. 动作链 = 施压方一个主动作 + 受方一个可见反应
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.reference-video-2.md:57: ### 5. 对白回合与反应配时
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.reference-video-2.md:135: - 台词预算：按项目语言及已配置语速估算每句起止，常规中文默认约 5 字/秒；同角色各句不得重叠，成绩或结果播报晚于触发事件。独白可以延续跨节拍，但不得被挤入短段。预算不足只反馈机械分镜或源稿的调整建议，不擅改 at、加速或删台词，不阻断生成。
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.reference-video-2.md:137: ### 6. 每段必须有戏剧增量
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.reference-video-2.md:141: - 13–15 秒至少 3 个戏剧增量，9–12 秒至少 2 个，6–8 秒至少 1 个；不允许连续两段都只是说话、对视或环境。
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.reference-video-2.md:142: - 增量是新信息、新威胁、新代价、新阻碍，或让压力升级的可见反应；小反转是这一回合内攻守易位，大反转是关系/权力/身份改变。13–15 秒内小反转最多 2 次、大反转最多 1 次，且每次反转前必须有压力累积。
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.reference-video-2.md:144: ### 7. 首段先出牌，段与段承接
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.reference-video-2.md:150: ### 8. 末段定姿 = 稳定姿态 + 未释放的压力
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.reference-video-2.md:156: ### 9. 主角必须在镜头里露脸
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.reference-video-2.md:163: ### 10. 画面内文字
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.reference-video-2.md:168: ### 11. 资产与参考图预算
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.reference-video-2.md:172: - 参考图上限 9 张：资产图 + K 帧共享名额。不要为了“多一个角度”临时引用清单外资产。
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.reference-video-2.md:173: - K 帧是参考图，不是时间锚点；正文不要写 `K0/K1/K2/K3`、“首帧图”、“尾帧图”。
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.reference-video-2.md:175: ### 12. 事实边界与可见性
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.reference-video-2.md:187: ### 13. 声音与包装
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.reference-video-2.md:195: 1. `@[...]` 只写登记名，动作在括号外；token 必须属于当前分镜出场清单。
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.reference-video-2.md:196: 2. 不写肉眼难辨的皮肤 / 肌肉 / 眼球细节；不写侧身、侧脸、侧头、余光、瞳孔、喉结。
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.reference-video-2.md:197: 3. 时间段从 0 秒连续覆盖 `duration_seconds`，每段单独一行。
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.reference-video-2.md:198: 4. 不写 K 编号、`[Shot N]`、`<Picture N>`、`Dialogue`、`Camera_Motion`、`画面：`、`环境声：`、台词原句。
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.reference-video-2.md:199: 5. 镜头模式：首行声明连续镜头或剪辑序列，切点、空间、运镜及参考素材服从该选择。
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.reference-video-2.md:200: 6. 主角露脸：整条至少一个节拍能看到主角正面 / 转身面向镜头。
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.reference-video-2.md:201: 7. 景别服务动作：连续镜头有可实现的路线，剪辑序列有明确的视线、轴线和动作承接。
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.reference-video-2.md:202: 8. 群体单动作：群体资产每拍只写一个统一动作。
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.reference-video-2.md:203: 9. 画面内文字：要么精确，要么明确不可读。
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.reference-video-2.md:204: 10. 不新增原文之外的事件、道具、结果（含流血、掉落、碎裂）。
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.reference-video-2.md:205: 11. 每段 ≤ 一个主动作 + 一个可见反应；不串多个主动作。
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.reference-video-2.md:206: 12. 每段有戏剧增量；不允许连续两段只是说话、对视、沉默、走路或环境。
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.reference-video-2.md:207: 13. 首段先出牌；第二段起有承接词；末段收稳定定姿。
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.reference-video-2.md:208: 14. 原文锚写明不动的，不得加位移。
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.reference-video-2.md:212: 1. **硬闸门**：上面 14 条，任一不过就重写。
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.reference-video-2.md:213: 2. **结构**：时间段是否连续、每段是否独立行、段首是否有承接、末段是否稳定。
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.reference-video-2.md:214: 3. **质量**：
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.reference-video-2.md:226: 0-3.5秒：视觉：广场中央，黑色石碑立在石砖上，测验员在碑旁翻名册，主角背对镜头站在碑前，日光从右上方压下。动作：测验员翻过名册一页，碑面亮起刺目白光；主角肩膀一沉，脚步停住。声音：名册翻页的沙沙声、石碑低沉的嗡鸣。
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.reference-video-2.md:227: 3.5-6.5秒：视觉：镜头继续从主角背后缓慢向左环绕，人群在碑外围成半圆，碑光把他的轮廓照白。动作：人群哄笑炸开；主角右手在腿边攥紧，头往下低。声音：人群哄笑、短促的跺脚声。
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.reference-video-2.md:228: 6.5-9.5秒：视觉：镜头继续绕到主角右前方，他的正脸进入画面，背景人群失焦。动作：前排一人抬手直指他；主角抬眼看向镜头，下颌绷紧。声音：抬高的哄笑、衣料摩擦。
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.reference-video-2.md:229: 9.5-13秒：视觉：镜头继续推进到主角近景，他的脸占画面中心，碑光在背后发白。动作：他站定，双手在身侧攥紧，眼神从隐忍转为冷。声音：零碎笑声、石砖上的脚步挪动。
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.reference-video-2.md:232: 这个正例没有写“硬切”，没有写“侧脸”，没有写群体四个人的四个动作；主角在 6.5 秒后露脸，镜头是一条连续环绕。
agent_runtime_profile/.claude/skills/generate-script/references/writing-rules.reference-video-2.md:264: B编号是原文事件，不是镜头编号；可将这些开场事件组织在同一个0—3秒时间段中，不为每个零点几秒的beat单独创建时间段或切镜，但触发与结果的先后、对白起点仍按开场契约保持。
```

### lib/prompts/prompt_templates/templates/storyboard/shot_grid.md

```text
lib/prompts/prompt_templates/templates/storyboard/shot_grid.md:46: - 第 1 格是这个分镜的**开始画面**，最后一格是**结束画面**
```

### lib/prompts/prompt_templates/templates/style/07_live_bladerunner.md

```text
lib/prompts/prompt_templates/templates/style/07_live_bladerunner.md:14: 银翼杀手2049风格，极简野蛮主义赛博朋克，只用一种颜色来统治画面，粗野主义巨物建筑，气象级的环境粒子，留白
```

### lib/prompts/prompt_templates/templates/style/19_anim_3d_cg.md

```text
lib/prompts/prompt_templates/templates/style/19_anim_3d_cg.md:2: id: style/anim_3d_cg
lib/prompts/prompt_templates/templates/style/19_anim_3d_cg.md:4: title: 3D 游戏 CG
lib/prompts/prompt_templates/templates/style/19_anim_3d_cg.md:14: 3D、游戏CG，影视级、虚幻引擎渲染
```

### lib/prompts/prompt_templates/templates/style/20_anim_cn_3d.md

```text
lib/prompts/prompt_templates/templates/style/20_anim_cn_3d.md:2: id: style/anim_cn_3d
lib/prompts/prompt_templates/templates/style/20_anim_cn_3d.md:4: title: 国风 3D
lib/prompts/prompt_templates/templates/style/20_anim_cn_3d.md:14: 国风3D、影视级、虚幻引擎渲染
```

### lib/prompts/prompt_templates/templates/style/21_anim_kyoto.md

```text
lib/prompts/prompt_templates/templates/style/21_anim_kyoto.md:14: 商业动画画风，柔和光影效果，轻柔的赛璐珞上色，柔和的漫射光线，清晰干净的细轮廓线条，参考京都动画作品，参考石立太一动画作品，2d动画
```

### lib/prompts/prompt_templates/templates/style/23_anim_us_3d.md

```text
lib/prompts/prompt_templates/templates/style/23_anim_us_3d.md:2: id: style/anim_us_3d
lib/prompts/prompt_templates/templates/style/23_anim_us_3d.md:4: title: 美式 3D 动画
lib/prompts/prompt_templates/templates/style/23_anim_us_3d.md:14: 美式3D动画电影风格、影视级、虚幻引擎渲染
```

### lib/prompts/prompt_templates/templates/style/24_anim_ink_wushan.md

```text
lib/prompts/prompt_templates/templates/style/24_anim_ink_wushan.md:14: 硬核传统2D水墨，视觉特点：保留生猛的毛笔枯笔笔触，张力拉满。参考《雾山五行》风格
```

### lib/prompts/prompt_templates/templates/style/25_anim_ink_papercut.md

```text
lib/prompts/prompt_templates/templates/style/25_anim_ink_papercut.md:14: 硬核传统2D水墨/剪纸，视觉特点：保留生猛的毛笔枯笔笔触，色彩借鉴中国传统重彩，战斗动作如中国武术般行云流水，张力拉满。参考《雾山五行》风格
```

### lib/prompts/prompt_templates/templates/style/30_anim_zzz.md

```text
lib/prompts/prompt_templates/templates/style/30_anim_zzz.md:14: 次世代高精三渲二 (Next-Gen Cel-Shading 3D) Zenless Zone Zero style，极致干净的赛璐璐线条，结合3D的平滑运镜。面部阴影经过极其严格的法线调整，保证任何角度都唯美
```

### lib/prompts/prompt_templates/templates/style/36_anim_90s_retro.md

```text
lib/prompts/prompt_templates/templates/style/36_anim_90s_retro.md:2: id: style/anim_90s_retro
lib/prompts/prompt_templates/templates/style/36_anim_90s_retro.md:4: title: 90 年代日漫
lib/prompts/prompt_templates/templates/style/36_anim_90s_retro.md:14: 参考渡边信一郎作品风格，参考神山健治作品，90年代日本复古动漫风格，上世纪九十年代日漫风格的动漫，层次感，线条清晰，迷人氛围
```

### lib/prompts/prompt_templates/templates/text/drama_prompt_authoring.md

```text
lib/prompts/prompt_templates/templates/text/drama_prompt_authoring.md:20:   aspect_ratio: 画面比例（如 16:9）
lib/prompts/prompt_templates/templates/text/drama_prompt_authoring.md:49: 当前正在生成第 {{ episode }} 集。每个分镜产出一条视觉层，`scene_id` 必须逐字等于上方分镜内容里的 scene_id（含拆分 / 编辑后缀，如 `_1`），不增不减不改；不要输出口播 / 时长 / 资产等非视觉字段。每个分镜只填写唯一的动态分镜提示词 `image_prompt`；不要输出 `video_prompt`。
```

### lib/prompts/prompt_templates/templates/partials/shared/action_writing_guide.md

```text
lib/prompts/prompt_templates/templates/partials/shared/action_writing_guide.md:1: 这段文字是 K0→Kn 的**运动增量**，不是第二遍画面。分镜提示词与已确认的 K 帧已经固定了主体长相、服装、构图、景别、机位、光线与环境状态；action 只写这些状态之间**怎么变**。
lib/prompts/prompt_templates/templates/partials/shared/action_writing_guide.md:5: - **不复述定格画面**：分镜镜头块已经固定在某一帧上的姿态与状态（「低头看向左手腕」「从床沿坐起」）只写时间上的变化量；K0→Kn 之间新增的动作（入画、落座、递物）写触发、过程与落点，不连静止外观一起重写。
lib/prompts/prompt_templates/templates/partials/shared/action_writing_guide.md:9: - 按该分镜的 duration_seconds 拆成连续时间段，每段 3–4 秒，格式统一写作 `0-3秒：...`、`3-7秒：...`，每个时间段单独一行（换行分隔），覆盖完整时长且不重叠；短分镜至少写一段 `0-<时长>秒：...`。首段从 K0 的可见状态起，末段落到 Kn 的可见状态。
lib/prompts/prompt_templates/templates/partials/shared/action_writing_guide.md:10: - 每段只写一个主要攻防拍，并按「起点状态 → 动作触发 → 结束状态」组织，让这一段从哪开始、做到哪结束都清楚。有台词的分镜按台词驱动收紧：每段一个主动作 + 一个反应就是硬上限，次要动作拍删掉或后移到下一镜，台词由 utterances 承载；无台词的动作镜同样只保留一个主动作，更长的分镜随时长递增段数（13–15 秒通常 4 段，硬切插入可 5 段、单段可短到 1.5 秒），而非叠加多条并行动作。
lib/prompts/prompt_templates/templates/partials/shared/action_writing_guide.md:13:    正例：「0-3秒：@林清抬头的瞬间，眼尾由松转紧，指尖从信纸边缘松开又压回去。3-6秒：窗外的雨势变密，桌面雨痕影子向桌角缓慢拉长。」——每段只写状态之间新增的变化，不复述静帧。
lib/prompts/prompt_templates/templates/partials/shared/action_writing_guide.md:14:    反例（复述静帧）：「0-3秒：@林清坐在窗边，左手撑着下巴，桌上摊着信封与怀表，半边脸笼在蓝灰色阴影里。」——这是分镜提示词已经定格的画面，没有写任何变化。
lib/prompts/prompt_templates/templates/partials/shared/action_writing_guide.md:15:    反例（复述运镜）：「3-6秒：镜头缓慢推近，切到 @林清 的近景。」——运镜属于 camera_motion，action 不写。
lib/prompts/prompt_templates/templates/partials/shared/action_writing_guide.md:17: - **输出前自检**：逐段核对——每段是否只写变化；有没有复述静帧或运镜；首段是否接 K0、末段是否落到 Kn；时间段是否从 0 起连续覆盖 duration_seconds；每个 K 间隔是否至少保留一个必要动作；每段是否有攻防增量、画面是否有来路和去处、有没有连续两段只是对视/沉默/环境；**有资产的角色/道具是否都用了 `@资产名`、名字能否解析到已登记资产（有没有写成「她 / 他 / 身影」）**；声音是否只在 ambiance_audio；台词是否没有进入 action。
```

### lib/prompts/prompt_templates/templates/partials/shared/asset_description_rule.md

```text
lib/prompts/prompt_templates/templates/partials/shared/asset_description_rule.md:3: 每项描述都要回答：主体是什么、整体轮廓/比例如何、最容易辨认的 2-4 个具体视觉锚点是什么、颜色/材质/纹理与局部细节如何、这些特征位于何处。视觉锚点应具体到可观察、可复现的形态，例如不对称发缝、眉尾缺口、固定色块、独特轮廓、裂纹走向、磨损位置、雕刻图案或窗格结构；不要只写“漂亮、神秘、古老、华丽、气场强、很有特色”等不可绘制的评价。来源没有给出的锚点不得伪装成原设定事实。
```

### lib/prompts/prompt_templates/templates/partials/shared/image_prompt_writing_guide.md

```text
lib/prompts/prompt_templates/templates/partials/shared/image_prompt_writing_guide.md:6: - **3–4 秒一段，一段一个主要突出点**：每段只写一个主要攻防拍（一个剧情节拍），并写清「起点状态 → 动作触发 → 结束状态」——模型要知道这一段从哪开始、做到哪结束。13–15 秒通常写 4 段；带硬切插入、门板特写、单帧反应时可以写到 5 段，单段可短到 1.5 秒。9–12 秒写 3 段，6–8 秒写 2 段，5 秒 1–2 段，4 秒及以下 1 段；每段单独一行，格式为 `0-3秒：…`、`3-7秒：…`。
lib/prompts/prompt_templates/templates/partials/shared/image_prompt_writing_guide.md:8: - **按台词时间点切段，不要说完再演**：`utterances` 的 `at` 是这句台词在本分镜内的发声时刻。每句台词必须落在同一段内，段首比台词提前约 0.5–1 秒起势，让台词说出口时动作正在发生；不要把动作全部堆在台词之前或之后，也不要让一段只有台词、没有同步动作。
lib/prompts/prompt_templates/templates/partials/shared/image_prompt_writing_guide.md:13: - **红果式紧凑感**：13–15 秒的分镜至少要有 3 个戏剧增量，9–12 秒至少 2 个，6–8 秒至少 1 个；不允许连续两段都只是说话、对视或环境。冲突动作要落在台词重音上：说「签了」时把协议推过去，说「你确定」时把证据拍下，说「让开」时人已经挡在门口。用打断、抢话、逼近、后退、夺过、拦住、护住、让开、亮出物证制造回合感。
lib/prompts/prompt_templates/templates/partials/shared/image_prompt_writing_guide.md:21:   反例（画面只给台词做注释，平淡、没有增量）：「0-3秒：视觉：内景卧房，@[林清]看着@[陈峰]。动作：@[林清]抬头看向@[陈峰]。3-7秒：视觉：仍是卧房。动作：@[陈峰]站着不动，面无表情。」
lib/prompts/prompt_templates/templates/partials/shared/image_prompt_writing_guide.md:23:   「0-3秒：视觉：内景卧房，木榻靠墙，纸窗日光从右侧斜落在榻面，@[萧炎]半躺在榻内侧，右手搭在榻沿，食指戴着@[黑色古戒]。动作：@[黑色古戒]戒面暗光一闪，@[萧炎]双眼猛然睁开、眉峰压紧。声音：窗外鸟鸣、布帐轻响、戒面一声极轻的嗡鸣。
lib/prompts/prompt_templates/templates/partials/shared/image_prompt_writing_guide.md:24:   3-7秒：视觉：仍是卧房榻边，木榻与布帐保持不动，中景。动作：@[萧炎]拳头攥紧后一拳砸在榻沿上，木榻随之一震，他下颌绷紧。声音：拳头砸在榻沿的闷响、木榻吱呀一声。
lib/prompts/prompt_templates/templates/partials/shared/image_prompt_writing_guide.md:25:   7-11秒：视觉：硬切，门板近景，旧木门板与铜门环占满画面，门缝下透进一线院光。动作：门缝下的院光被门外脚影遮住一瞬，随后稳定下来。声音：门外脚步声由远及近，停在门外。」
lib/prompts/prompt_templates/templates/partials/shared/image_prompt_writing_guide.md:32: - **动作要可完成**：换装、下床、开门、穿过院子这类多步骤动作不要和别的动作塞进同一段；一个 3–4 秒段只要求完成一个主要动作。必须换空间时用「硬切」写成状态切换，或拆到下一段。
lib/prompts/prompt_templates/templates/partials/shared/image_prompt_writing_guide.md:33: - **时间段连续**：第一段从 `0秒` 开始，后一段起点等于前一段终点，末段终点等于条目的 `duration_seconds`；**每个时间段必须单独一行**，不要写成 `0-4秒：…4-8秒：…` 这种一行连续段落。
lib/prompts/prompt_templates/templates/partials/shared/image_prompt_writing_guide.md:40: - **台词预算**：常规按 5 字/秒估算；情绪爆点 / 强冲突戏可按 5.5–6.5 字/秒估算。无论哪种，都不得超过「幕时长 − 镜头数 × 1.2 秒」；说话多的幕少切镜头，动作多的幕才多切。
lib/prompts/prompt_templates/templates/partials/shared/image_prompt_writing_guide.md:47: - **前向引用禁止**：提示词先于参考素材生成，正文不得出现 `K0`、`K1` 等关键帧编号，也不得写“首帧图”“尾帧图”。
lib/prompts/prompt_templates/templates/partials/shared/image_prompt_writing_guide.md:48: - **包装字段禁止**：不要写 `Reference_Images`、`Scene`、`Composition`、`Avoid`、画面比例、模型参数或资产编号；系统会在生成时统一渲染。不要写 `[Shot N]`、`At/cut`、`<Subject N>`、`<Picture N>`、`<d>`、`(S1)`、`Camera_Motion`、`Ambiance_Audio`、`overall_soundscape`、`Dialogue`。
lib/prompts/prompt_templates/templates/partials/shared/image_prompt_writing_guide.md:52: - **image_prompt.composition.lighting**：描述具体的光源、方向、色温（如「左侧窗户透入的暖黄色晨光（约 3500K）」「头顶单点冷白色的吊灯」）；它只用于分镜图取景，不进入动态正文。
lib/prompts/prompt_templates/templates/partials/shared/image_prompt_writing_guide.md:58: - 每段是否 3–4 秒：13–15 秒通常 4 段（硬切插入可 5 段、单段可短到 1.5 秒）、9–12 秒 3 段、6–8 秒 2 段、5 秒 1–2 段、4 秒及以下 1 段；每段单独一行、从 0 秒连续覆盖 `duration_seconds`。
```

### lib/prompts/prompt_templates/templates/partials/asset/sheet/layout/character.md

```text
lib/prompts/prompt_templates/templates/partials/asset/sheet/layout/character.md:1: 横版 16:9 角色参考图，纯白背景：左侧头肩特写，右侧正面 / 正侧（90° 侧视图）/ 背面三张等高全身视图。
```

### lib/prompts/prompt_templates/templates/partials/asset/sheet/style/character.md

```text
lib/prompts/prompt_templates/templates/partials/asset/sheet/style/character.md:1: 16:9 horizontal professional character reference sheet on a pure white seamless studio background.
lib/prompts/prompt_templates/templates/partials/asset/sheet/style/character.md:7: 角色设定参考图。左侧为正脸头肩特写，右侧依次并列展示正面、90 度侧面、背面三张等高全身视图。特写和三张全身视图必须是同一角色，面部、发型、体型、服装及配饰完全一致。
```

### lib/prompts/prompt_templates/templates/partials/shared/pacing/drama.md

```text
lib/prompts/prompt_templates/templates/partials/shared/pacing/drama.md:2: - 开篇 ~3–4 秒直接落在冲突顶点或压力动作上：捉奸、甩脸、砸、摔、逼问、亮物证，禁铺垫性远景和介绍。
lib/prompts/prompt_templates/templates/partials/shared/pacing/drama.md:3: - 每 3–4 秒一个攻防拍：施压 → 反弹 → 刺探 → 绝杀，或亮底牌、付代价、关系反转；每段必须有戏剧增量，
lib/prompts/prompt_templates/templates/partials/shared/pacing/drama.md:5: - 每 ~15 秒至少一次关系或压力反转；每 ~30 秒至少一个新增量（新信息 / 新威胁 / 新代价），否则判注水。
```
