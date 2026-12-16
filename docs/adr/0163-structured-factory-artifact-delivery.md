---
status: accepted
---

# Structured factory artifact delivery

Date: 2026-12-13.

The user explicitly requested structured repair after trace 483144ab showed role leakage, omitted production identities and unsupported ledger states. Preserve ADR 0106, the eight requirements of ADR 0108, established stage order, sole-plan selection and existing Markdown readers.

Write-stage character bible, series outline, episode plan, episode and ledger generation now receive artifact-specific JSON schemas in their actual system message. Pydantic rejects missing/unknown fields and invalid shapes. The bible has character facts, motives, arc conditions and knowledge fields, with no scheduling fields. Outline and planning have their own named sections. Episode output separates template headers, explicit declarations, ordered beat lines and ending. The ledger has categorized changes with status and verbatim episode evidence; unknown/conflicting states remain expressible. Old ledger history is preserved by the server instead of asking the model to copy it.

The server deterministically renders validated fields to the existing Markdown paths. Rendering changes representation, not the supplied narrative. Revisions, temporary bytes, source registration and speech estimates use rendered Markdown. Record schema and rendered-format identity in context evidence and update the actual message hash. Existing project content is not migrated. Independent review/revise/compliance stages retain their existing output contract.

The schema is supplied in the prompt, with strict local validation, rather than response_schema: current OpenAI native structured fallback may add a second model call after malformed output. Preserve one generation and no automatic repair. Invalid structure, absent content or evidence not occurring in the delivered body returns factory_output_invalid and stops. There is no semantic score, quality gate, model review or regeneration. This does not guarantee that a valid field contains no out-of-role prose or that a genuine quote entails the stated fact.

Ledger changes are append-only evidence blocks after prior history. This preserves historical bytes but allows growth; it does not pretend to resolve or compact conflicting history. Model output is JSON; the public saved artifact remains Markdown, replacing the previous direct Markdown response representation under the user's structured-repair authorization.

Validation is static inspection, Ruff/type checks, actual prompt assembly inspection and backend restart with HTTP availability. No tests or content generation. Generation-time schema adherence, creative quality and downstream complete production remain unverified.

The immediate-stop policy for eligible missing fields is superseded by [ADR 0164](0164-bounded-structural-supplement.md), under explicit user authorization for one technical supplement. Creative review, revision and regeneration remain prohibited by default.
