---
status: accepted
---

# Expose registered Agent tool schemas without deferred discovery

Date: 2026-12-12.

The raw transcript for session 6ab7c930-2cde-4b88-ac30-980f61be1ee1 contains two successful ToolSearch results: two and five tool_reference blocks. The model nevertheless repeated discovery. The exported trace incorrectly showed empty results because content normalization retained only text fields. The historical provider HTTP payload is unavailable; whether the endpoint ignored references or the model misunderstood them remains unconfirmed.

Set ENABLE_TOOL_SEARCH=false in the embedded CLI environment so registered MCP tools and their schemas are exposed without deferred discovery. Keep AGENT_TOOLSET and the effective plugin catalogue as the existing registration sources; retain permission checks, handlers and production stage boundaries. This trades additional initial schema context for removing discovery protocol dependence across compatible endpoints. Do not introduce another registry or alter generation artifacts.

Preserve non-text result blocks as JSON in the existing string representation used by the trace UI. This fixes observation only and does not alter CLI-to-model messages. Existing normalized event records are not rewritten; raw transcript records retain their original evidence.

This supersedes ADR 0150 only for embedded tool discovery; its artifact index and production handoff decisions remain in force. Backend restart loads the change for subsequently assembled CLI connections; existing model context is not rewritten. Validate through static checks and HTTP availability without tests or content generation. A subsequent normal creation trace is required to confirm model behavior.
