---
status: accepted
---

# Receive OpenAI-compatible free text through streaming transport

Date: 2026-12-12.

Episode-plan requests at 23:14 and 23:16 ended with APIConnectionError / RemoteProtocolError after approximately 120 and 104 seconds despite a configured 900-second read timeout. Non-streaming completion waited for the full response. This suggests a gateway/upstream disconnect, not exhaustion of the local read timeout; the exact remote cause is unconfirmed.

For native OpenAI-compatible free-text requests, request SSE with usage and collect content server-side. Require a finish_reason before success; normalize httpx stream transport failures to APIConnectionError so existing bounded retry and factory diagnostics apply. Preserve length-based truncation detection, leading-think removal, output budgets, input messages and provider selection. Keep structured schema and Instructor paths unchanged. Close streams on success, failure and cancellation. Never persist partial output or automatically fall back to another transport after a refused request.

This affects native free-text users of this backend, not only factory writing. Endpoints must support streaming and stream_options.include_usage. Missing usage remains unknown rather than zero. Streaming does not guarantee that a gateway emits early data or that idle disconnects disappear; no live supplier request was authorized for verification.

Clarify factory receipts and skill instructions: cause_types is an exception chain, not attempt count; the 300-second cooldown guards duplicate application requests and is not provider recovery guidance. No prompts or creative requirements are removed. No quality review or repair loop is added.

Ruff and static type checks, backend restart, profile materialization and HTTP availability only. No tests or content generation. Actual upstream streaming behavior remains unverified until normal generation.
