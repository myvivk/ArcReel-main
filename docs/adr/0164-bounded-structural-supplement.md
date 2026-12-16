---
status: accepted
---

# Bounded structural supplement

Date: 2026-12-13.

The user explicitly authorized implementation of a bounded structural supplement after discussing missing fields, immutable valid content and a maximum of one supplementary model call. ADR 0163 previously stopped every malformed structured response. That default unnecessarily discarded recoverable partial delivery. This decision supersedes only that stop-immediately behavior for the narrow cases below; ADR 0106's prohibition on automatic quality review, creative revision and full regeneration remains intact.

The server first strips an exact outer JSON fence without altering values. JSON syntax errors, duplicate properties, unknown fields, wrong types, missing core identity, missing episode sections and creative inconsistencies do not trigger model recovery. A strict schema must otherwise validate. Eligible missing/empty fields are an existing character's appearance or voice, and an existing ledger fact's evidence_quotes. Core names, identities, facts, story text and list order remain frozen. Only these recognized paths are translated into required patch_N fields; the model cannot select a path or replace the whole artifact. Extra/missing patch keys fail. The server deep-copies the original document and assigns only the approved leaves, then runs full schema, rendering and exact evidence checks. A real quotation does not prove entailment; there is no semantic review or score.

Persist the original response, source/dependency versions, patch response, merged representation and attempt state under drafts/short_drama/.structure, keyed by complete input revision. Mark attempted before invoking the model. An interrupted or exhausted attempt is not retried by another identical tool call or restart. Pending records reuse the primary response; completed records reuse merged JSON. Changed dependencies/destination refuse recovery. There is a remaining unavoidable gap if the process dies before its primary response can be persisted. Writes settle through run_sync_transaction.

The supplementary call uses the existing configured generator and original output cap, with a separate minimal system protocol and complete reference context. Record it as structural_supplement with allowed paths, schema and primary input revision in the existing model trace. Do not use response_schema because the current backend's structural fallback can make another model call. Normal backend transport retry policy is unchanged; there is only one logical supplemental generation invocation. Schema/evidence failures or a transport/truncation failure stop without another patch, preserving the record. No valid persisted project artifact is changed by deployment.

Update the embedded writing skill and tool receipt contract to distinguish this authorized technical exception from prohibited creative repair. Preserve workflow sequence, sole planning source, Markdown rendering, original-byte ingestion, source/version/overwrite protection and ledger history retention. First-generation success needs no supplement. Independent non-write stages remain unchanged.

Validation: code inspection, Ruff/format/type/diff checks, source/materialized rule hashes and HTTP service availability after a backend restart. No tests, harness generation, paid model calls, media regeneration or edits to existing creative artifacts. Actual provider compliance and recovery success rate remain unverified.
