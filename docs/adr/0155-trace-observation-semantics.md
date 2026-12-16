---
status: accepted
---

# Distinguish SDK output messages from model request spans

Date: 2026-12-12.

The trace collector classified every SDK assistant message with a model as a model call despite lacking provider request input or request timing. Several messages can belong to one response, so counting these records cannot reconcile billing or measure model latency.

Classify those observations as model_message, preserve available SDK message IDs, and export explicit reasons for missing request input and duration. Label SDK tool timing as event_timestamp_difference and runtime timing as runtime_span. Do not clamp reversed timestamps into a successful zero duration. Export separate observation counts and explain that neither total record counts nor runtime spans imply individual billable HTTP attempts.

Preserve existing event data and trace IDs, including the legacy call_record_count field for compatibility. Do not fabricate request input from user text, infer model duration from adjacent messages, correlate calls by similar names or timestamps, or expose credentials. CLI request payloads, individual HTTP attempts, retries and billing remain outside this capture boundary; complete reconciliation needs separate request-boundary instrumentation. Historical exports gain accurate semantics when exported again but missing data cannot be recovered.

Static frontend checks and frontend restart with HTTP availability verification only; no tests or generation.
