---
status: accepted
---

# Make the existing writing contract assessable without adding a review gate

Date: 2026-12-13.

The user selected explicit checklists and pluggable rules, without opting into independent post-generation inspection or blocking. Preserve ADR 0106 and all eight requirements of ADR 0108.

Add observable criteria and counterexamples for the existing eight requirements in the shared generation contract. Scope them to episode planning and writing. Planning establishes how events will occur; episode text must enact them. Keep this as the single quality-rule source, referenced by the writing skill; do not duplicate it in code, another rubric, a validator or a new plugin.

Reuse existing effective-skill resolution, full-input loading, file hashes and rule budgets. No pipeline changes are needed for editing this checklist. Existing plugin enablement/replacement governs which writing rules are available; disabling a required skill remains a clear failure, not automatic fallback. This does not add arbitrary composable quality-plugin discovery or claim that every installed skill automatically contributes rules.

Do not output checklist scores, pass declarations or self-review reports. Do not add model calls, post-generation inspection, quality blocking or repairs. Loading hashes establish provenance, not quality compliance. Existing artifacts remain unchanged.

Read the source and current diff, preserve all prior contract rules, restart the backend and confirm materialized file hashes and HTTP availability. No tests or content generation; actual writing quality remains unverified.
