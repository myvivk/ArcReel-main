---
status: accepted
---

# Require authoritative series inputs before dependent generation

Date: 2026-12-12.

The context builder treated the character bible and series outline as optional references. Missing files produced context_missing warnings, allowing outline, plan or episode generation to proceed without prerequisite series facts. Conversely, character-bible generation attempted to read a not-yet-created outline, causing an expected bootstrap state to look like a failure.

Require a stored nonempty character bible for outline generation. Require a stored nonempty character bible and outline for episode planning and episode generation. Reuse required_sources and its existing missing, unreadable, empty and input-budget rejection before any model call. Preserve the sole explicit-or-stored episode plan and the delivered-episode requirement for ledger updates. Do not require an outline when generating the character bible, and do not read it as an optional reference there. Other optional context remains optional; continuity.blocking is not a global dependency verdict.

Expose required_sources in context evidence and advance evidence version to 27. Missing prerequisites return a failed tool result; do not start generation, invent substitute input, add quality review, retry automatically or modify existing artifacts. Preserve full writing inputs, production stage boundaries and registration protection.

Static checks and code inspection only, followed by backend restart and HTTP availability verification. No tests or content generation; normal future creation must confirm end-to-end behavior.
