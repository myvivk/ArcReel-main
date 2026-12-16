---
status: accepted
---

# Stage factory output on the server without model copying

Date: 2026-12-12.

## Evidence and scope

Session 6ab7c930-2cde-4b88-ac30-980f61be1ee1 generated a long character bible, then copied the whole result into Write. The generator returned text and the orchestration skill explicitly required this transfer. The same weakness affected passing a new episode plan into episode generation.

## Decision

After complete generation, atomically save the original UTF-8 bytes under the existing drafts/short_drama artifact path. Return path, draft_path, output_revision and existing generation metadata instead of the full text. Fail the tool if saving fails. Do not silently regenerate on failure.

Ingestion accepts draft_revision and checks the exact bytes before the existing transactional ingestion. Episode generation accepts episode_plan_revision and reads the exact current draft for the target episode, refusing a mismatched revision or simultaneous text and revision inputs. No latest-draft inference or fallback to an old registered plan is allowed when a revision is supplied. Concurrent generation may replace a draft, but a stale receipt fails rather than ingesting or using the wrong version.

Keep episode_plan_text and external Base64 input for compatibility. The embedded workflow uses revision references. This intentionally changes the generator response from text to a file receipt; external callers should consume the saved receipt or shared filesystem instead of expecting text.

Preserve single-plan selection, the full writing contract, generation parameters, one generation call, plan-and-episode batch ingestion, ledger handoff, source versions and overwrite protection. Do not modify existing artifacts, add review calls, or write directly to registered source files. Supersede only the model-copy transport instructions in ADR 0150 and related documentation.

## Delivery

Static checks only; no tests or generation. Restart the backend and verify materialized skill files and HTTP availability. A normal future generation is needed to confirm the complete provider-to-draft-to-ingestion path.
