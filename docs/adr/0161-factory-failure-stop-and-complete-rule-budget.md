---
status: accepted
---

# Factory failure stop and complete rule budget

Date: 2026-12-13.

Session 5f68d38e-6910-490e-a736-b1b1b283525d generated and stored the character bible and outline, then failed episode planning twice before reaching the writing model. The required generation contract contains 12,283 characters, exceeding the ordinary 12,000-character reference cap while fitting the existing 32,000-character aggregate rule budget. The orchestrator subsequently attempted episode writing without a plan and investigated alternate routes instead of stopping.

Required factory rules now use the existing aggregate rule budget as their individual cap. The aggregate check remains authoritative; no rule is shortened and no model input limit is removed. Preserve the sole plan, stored series prerequisites, batch plan/body ingestion, delivered-body ledger prerequisite, version and overwrite protections, and single-pass writing without quality review or repair.

Embedded generation tool failures end the current turn through SDK PostToolUse and PostToolUseFailure hooks. Structured problem responses and MCP error responses stop execution; successful calls continue normally. This prevents model-directed retries and fallback exploration after a failed factory generation. Remote consumers retain their existing tool error envelope and receive explicit stop instructions in the shared tool declaration. This is not a replacement workflow scheduler or a guarantee about remote agents obeying instructions.

The frontend task handoff uses the implemented episode_plan_revision and server staging receipt contract, replacing obsolete episode_plan_text copying and Write instructions. Existing project content is unchanged; no generation is triggered by deployment.

Follow-up: generation and ingestion failures both terminate the embedded turn. Persist generation receipts under drafts/short_drama/.execution, keyed by complete input digest and output revision. Identical inputs within the same session reuse a matching draft, including after service restart; changed or missing drafts fail closed. Input identity includes actual writing messages, output cap, session and user. Changed user instructions produce a different input identity rather than being ignored. A project-level in-process exclusion prevents concurrent factory generation from overwriting shared drafts.

Embedded ingestion requires generated paths and draft revisions, rejects manually copied Base64, checks the body against the exact plan used for writing, and checks recorded source/rule dependencies. Recheck handoffs under the existing project registration lock and retain optimistic destination revision checks. External content ingestion remains supported. Legacy drafts without execution receipts must not be treated as newly verified generations. No historical artifacts are migrated or regenerated.

The receipt is a recoverable handoff record. A thin artifact_kind=workflow entry now executes the existing generator and ingestion handlers in the established order for one episode. The frontend marks complete creation tasks with factory_workflow and the embedded generator rejects manual substep calls for these marked tasks. Internal calls pass an implementation-only workflow_step flag. Independent artifact work remains supported for other tasks. The workflow reuses stored series artifacts and bodies, completes missing ledger handoff, stops on the first failed outcome, records internal tool spans, and returns completed only after the final handoff. No generation or registration algorithm is replaced. Batch callers proceed in ascending episode order and stop on the first failure.

Exact continuation-only user messages (继续 / 继续执行 / 继续生成) do not change writing requirements, preserving receipt identity for recovery. Other user-message changes intentionally invalidate reuse. A crash before the generation result is durably saved cannot recover provider output. This entry does not claim to control unrelated tools or arbitrary remote agent behavior.

Validation uses static inspection and checks only, followed by backend and frontend restarts and HTTP availability checks. No tests or paid generation. Runtime hook behavior and the complete creative workflow still require observation in a future authorized generation; availability does not establish creative quality or end-to-end reliability.
