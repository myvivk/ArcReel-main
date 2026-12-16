---
status: accepted
---

# Ledger evidence uses server-owned source identifiers

Date: 2026-12-13.

Trace f7d41b93 failed because a ledger model fabricated a quotation absent from the complete delivered episode. User authorized unifying generation and validation sources. Supersede evidence_quotes in ADR 0163/0164 with source_ids. Number nonempty delivered Markdown lines before the model request, include the index in the actual prompt and input identity, record source revision and index digest, and retain this same in-memory snapshot for validation and rendering. Resolve IDs to original lines in code. Invalid IDs fail; missing ID lists may use the existing single bounded supplement. All other fact fields remain frozen. No semantic review, creative repair or new retry loop.

Existing Markdown, historical artifacts, workflow order, source dependency checks and version protection remain unchanged. Quotes are rendered from the same source index used at generation. Valid IDs do not prove a fact is entailed by its evidence. Static checks and backend restart/HTTP confirmation only; no tests or generation. Actual model adherence remains unverified.
