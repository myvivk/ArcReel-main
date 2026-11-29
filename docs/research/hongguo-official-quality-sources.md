# Hongguo quality curriculum: source catalog and verification limits

Research date: 2026-11-26. This catalog records four candidate original lesson URLs and readable secondary transcriptions. No code or production rules are changed. No tests or validators were run.

## Evidence status

**No original lesson content, publisher identity, or publication date was independently verified from an accessible official article in this session.** All four original WeChat URLs were requested directly with urllib. Each redirected to a WeChat environment-verification/captcha page (`/mp/wappoc_appmsgcaptcha`), with an environment-abnormal message rather than article content. HTTP 200 on that destination is not successful article retrieval. The captcha does not establish that the article is deleted or unavailable to other readers.

The GitHub API returned the mirror's `SOURCES.md` and lesson transcriptions. Those establish what the mirror records, not that its text is identical to an original or that its attributed account is authenticated. The mirror attributes the series to the WeChat account [mirror label; see source]. **That publisher attribution and every publication timestamp below are mirror claims, not officially confirmed metadata.** Timestamp timezone is not independently established. Retrieval date is separate from attributed publication date.

## Four original-page leads

| Lesson / topic attributed by mirror | Publication timestamp claimed by mirror | Candidate original URL | Direct verification result |
| --- | --- | --- | --- |
| 03 [mirror label; see source] [mirror label; see source] / opening | 2025-12-19 11:30:00 | https://mp.weixin.qq.com/s/DRwpTSOprevZKgdJ5ia9wg | Redirect to environment captcha; original body, publisher and date not verified |
| 05 [mirror label; see source] [mirror label; see source] / rhythm | 2025-12-31 11:30:00 | https://mp.weixin.qq.com/s/l_XKgSAaXseko8zJfjvtxA | Redirect to environment captcha; original body, publisher and date not verified |
| 08 [mirror label; see source] [mirror label; see source] / feasibility | 2026-01-22 11:45:00 | https://mp.weixin.qq.com/s/IEFNcUBgQW-qLFlGK8cdmQ | Redirect to environment captcha; original body, publisher and date not verified |
| 09 [mirror label; see source] [mirror label; see source] / dialogue | 2026-01-27 11:47:36 | https://mp.weixin.qq.com/s/d6D0hFg2Bj1GKqiElUWFQw | Redirect to environment captcha; original body, publisher and date not verified |

These are exact source addresses extracted from the readable mirror index; their location on the WeChat domain alone does not authenticate the attributed publisher.

## Secondary retrieval and provenance

Mirror index, fetched successfully through GitHub API:

https://api.github.com/repos/kunhai-88/hongguo-shortdrama-screenwriting-course/contents/SOURCES.md

Readable mirror article endpoints (decode the API response's base64 `content` field):

- Lesson 03: https://api.github.com/repos/kunhai-88/hongguo-shortdrama-screenwriting-course/contents/lessons/lesson-03/article.md
- Lesson 05: https://api.github.com/repos/kunhai-88/hongguo-shortdrama-screenwriting-course/contents/lessons/lesson-05/article.md
- Lesson 08: https://api.github.com/repos/kunhai-88/hongguo-shortdrama-screenwriting-course/contents/lessons/lesson-08/article.md
- Lesson 09: https://api.github.com/repos/kunhai-88/hongguo-shortdrama-screenwriting-course/contents/lessons/lesson-09/article.md

These are mutable third-party repository endpoints, not official Hongguo publications or immutable archival citations. The raw GitHub domain failed DNS resolution in this session; the API route worked. No long quotations are reproduced here.

Additional user-supplied discovery lead: https://www.juben.pro/a/1-1788.html (lesson 09). It is not used as independent primary verification or as evidence of official acceptance policy.

## Six quality dimensions: conditional secondary paraphrases

**Everything in this section summarizes the readable mirror, pending comparison with accessible originals.** Use the formulation [mirror label; see source]the mirror's transcription attributes this advice to the interview[mirror label; see source], not [mirror label; see source]Hongguo officially requires[mirror label; see source]. Even if authenticated later, distinguish an invited practitioner's advice from a platform-wide acceptance rule.

| Dimension | Conditional paraphrase of mirror content | Lesson and section locator | What this does not establish |
| --- | --- | --- | --- |
| 1. Opening clarity and audience investment | Establish recognizable character identity, a concrete main goal and immediate predicament through events; connect the predicament to the intended audience rather than spend the opening only explaining background. | 03: [mirror label; see source]; [mirror label; see source]; [mirror label; see source]; [mirror label; see source] | A universal three-second pass/fail rule, mandatory humiliation, or a fixed number of closeups |
| 2. Rhythm and meaningful progression | Sustain emotional change and useful information; develop conflict with consequences and escalation, while allowing relief and relationship moments. Rhythm varies with genre and need not be uniformly fast. | 03: [mirror label; see source]; [mirror label; see source]. 05: whole-series phases, genre variations, [mirror label; see source] and [mirror label; see source] | Required bursts per minute, mandatory reversals at fixed seconds, or universal act percentages/paywalls |
| 3. Dialogue function and character voice | Dialogue should advance events, reveal relationships and distinguish characters. Concision means removing redundancy while preserving useful information, not mechanically shortening every sentence. Language should fit identity, situation, period and audience comprehension. | 09: [mirror label; see source]; [mirror label; see source]; [mirror label; see source]; genre-specific language; [mirror label; see source] | A per-line character cap, required number of dialogue lines, minimum spoken-character total, or fixed speech rate |
| 4. Performable expression and viewpoint | Prefer interaction and visible behavior when they can carry meaning; keep internal monologue and voiceover auxiliary. Establish emotional reactions through observable context and avoid unexplained knowledge or an omniscient writing perspective. | 09: [mirror label; see source]; [mirror label; see source]; [mirror label; see source]. 08: [mirror label; see source]; [mirror label; see source] | A ban on all narration, permission to invent facts, or a mandated serial action-then-dialogue timing model |
| 5. Values, legal context and presentation | The mirror frames values/ethics, policy/legal issues and presentation intensity as subjects for editorial consideration before production. | 08: [mirror label; see source]; [mirror label; see source]; [mirror label; see source] | A complete or current legal code, guaranteed platform approval, or an independently verified official prohibited-topic list |
| 6. Production feasibility and cast economy | Consider budget, available locations, scheduling, difficult scenes and special elements while writing. Give supporting roles useful functions and account for audience comprehension when adding characters. Make narrative meaning filmable within the production's actual resources. | 08: [mirror label; see source]; [mirror label; see source]; [mirror label; see source]; [mirror label; see source] | Universal scene/cast ceilings, fixed shooting days or budget, or automatic rejection solely on numeric counts |

## Numeric statements: retain their scope

The following are **secondary interview descriptions or examples only**. They are not independently verified official requirements and are not converted into generation rules.

| Mirror statement / context | Supported classification of the mirror's wording | Unsupported conversion to avoid |
| --- | --- | --- |
| Lesson 03 describes a short-drama episode as usually only 500[mirror label; see source]800 characters in an interview paragraph contrasting short episodes with lengthy exposition. | Descriptive practitioner advice about script length; not a defined counting method or acceptance minimum. | [mirror label; see source]At least 500 characters[mirror label; see source], [mirror label; see source]500[mirror label; see source]800 spoken characters[mirror label; see source], or [mirror label; see source]a three-minute episode must contain 500[mirror label; see source]800 characters[mirror label; see source] |
| Lesson 03 analyzes one opening using 0[mirror label; see source]20, 20[mirror label; see source]90, 90[mirror label; see source]120 and 120[mirror label; see source]140-second segments. | Timing breakdown of a named example in the mirror. | A universal opening schedule or mandatory 140-second duration |
| Lesson 05 gives series phases and a single-episode timing illustration. Its introduction names a 90-second example, while section labels mention first 30 seconds, middle minute and final 30 seconds. | Illustrative interview structure; as transcribed, the time labels are not a clean additive 90-second schedule. Original wording/context needs checking. | A precise mechanical timing algorithm, or silently correcting the example and calling the correction official |
| Lesson 08 describes shooting time/budget and gives cast-size/new-character suggestions in the context of a mainstream 80-episode production. | Contextual production estimates and recommendations attributed to an interviewee. | Universal platform cast limits, schedule guarantees, or hard acceptance thresholds |
| Lesson 09 suggests trying to remove one third of a passage and checking whether core information remains. | An editing exercise conditional on retaining information. | Mandatory one-third deletion, a dialogue quota or an automatic postgeneration repair policy |

No verified official evidence here establishes a 350-character spoken minimum, a default 180-second optimum, a 25-character sentence maximum, a two-second-per-line budget, fixed burst density or an official quantitative scoring gate. This is an evidence limitation, not proof that no private contract or other official document can contain requirements.

## Citation use and remaining verification

A defensible present citation says: [mirror label; see source]A third-party transcription of lesson 09 attributes character-appropriate, useful dialogue advice to the interview; the linked WeChat original could not be inspected.[mirror label; see source] It must retain that qualification when reused. None of the six dimensions above may currently be presented as independently verified original wording or official mandatory acceptance policy.

Completing primary verification requires an accessible original showing the title, account/publisher and publication date, followed by comparison of the relevant body passages. For numerical claims, also establish the speaker, production context, counting definition and whether wording describes an example, a recommendation or an actual acceptance condition. No new search was performed after the user's stop instruction.

Only this catalog was added for this follow-up. The earlier metric audit and all code, skill rules and generated artifacts remain unchanged by this follow-up.
