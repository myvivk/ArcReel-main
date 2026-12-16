---
status: accepted
---

# Validate factory artifact writability on the server

Date: 2026-12-12.

Standalone series artifacts previously bypassed the package-level nonempty check. Episode ingestion did not invoke the parser later used by production readers. A character-bible reference also promised E14 failure despite the default workflow deliberately not running quality inspection.

Validate all generated drafts and submitted artifacts for standard path, UTF-8 and nonempty text. For episode artifacts, reuse the downstream parser and require the parsed episode number to match the artifact path and a nonempty body. Reject malformed explicit opening schedules according to that existing parser; do not add speech estimates, word-count thresholds, writing-quality scores, asset-registration requirements or repair loops. Existing source reads remain compatible and are not retroactively validated or rewritten.

Generation and ingestion receipts identify the server as executor and distinguish writability checks from quality review. Ingestion retains package completeness, duplicate detection, revision checks and transactional writes. Replace the misleading E14 guarantee with the existing pre-generation appearance requirement. Preserve ADR 0106 and the writing contract; no new model calls or automatic retries.

Validate through static inspection and static checks, backend restart, profile materialization and HTTP availability. Do not run tests or generate content; subsequent normal use must confirm provider output and end-to-end ingestion behavior.
