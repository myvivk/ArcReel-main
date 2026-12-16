---
status: accepted
---

# Display observed execution flow beside Trace

Date: 2026-12-12.

Add an Execution flow tab next to Trace in the copilot. Reuse the live trace collector, session scoping, detail sheet and export actions. Display tool, skill and runtime model nodes with status counts, chronological connectors and explicit parent-call nesting. Exclude SDK model output messages from execution-node counts while preserving them in Trace.

Counts describe observed nodes and grow during execution. Connectors show recorded order, not inferred causal dependencies or a predefined DAG; nesting uses explicit parent IDs only. SDK and runtime observations can describe different layers of the same operation and are not billable-call counts. Do not invent pending steps, merge by timing, change orchestration, run generation or rewrite artifacts.

Use static frontend checks and restart the frontend, verifying served modules, page and proxy HTTP availability. No tests. Full interactive review and future real-time execution behavior remain separate verification concerns.
