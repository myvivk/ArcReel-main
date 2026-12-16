import type { EntriesResponse, Turn } from "@/types/assistant";
import { collectTrace } from "./trace-data";

/** Choose a fence longer than every backtick run in the payload. Never truncate. */
function fenced(value: unknown): string {
  const text = typeof value === "string" ? value : JSON.stringify(value ?? null, null, 2);
  const longest = (text.match(/`+/g) ?? []).reduce((longest, run) => Math.max(longest, run.length), 2);
  const fence = "`".repeat(longest + 1);
  return `${fence}${typeof value === "string" ? "text" : "json"}\n${text}\n${fence}`;
}

export function buildTraceMarkdown(snapshot: EntriesResponse, project: string, exportedAt: string): string {
  const draft: Turn | null = snapshot.draft ? { type: "assistant", content: snapshot.draft.content } : null;
  const nodes = collectTrace(snapshot.entries, draft, snapshot.status === "running");
  const lines = ["# Agent Trace", "", "## Session", "", fenced({
    project, session_id: snapshot.session_id, status: snapshot.status,
    exported_at: exportedAt, snapshot: true, entry_count: snapshot.entries.length,
    call_record_count: nodes.length, draft_rev: snapshot.draft_rev,
    record_counts: {
      sdk_model_messages: nodes.filter((node) => node.source === "sdk" && node.kind === "model_message").length,
      runtime_model_spans: nodes.filter((node) => node.source === "runtime" && node.kind === "model").length,
      sdk_tool_observations: nodes.filter((node) => node.source === "sdk" && node.kind !== "model_message").length,
      canonical_tool_executions: nodes.filter((node) => node.source === "runtime" && node.kind === "tool" && node.endpoint === "MCP tools/call").length,
    },
  }), "", "This is a point-in-time snapshot. Missing fields were not recorded. SDK model_message records are output messages, not provider requests. Record counts are not billable call counts. SDK tool durations use event timestamp differences; runtime spans use local timers. Runtime spans do not necessarily represent individual HTTP attempts. The CLI provider request payload, timing and retry history are not captured here.", "", "## Call details", ""];
  for (const [index, node] of nodes.entries()) {
    lines.push(`### ${index + 1}`, "", fenced({
      id: node.id, parent_id: node.parentId ?? null, name: node.name, kind: node.kind,
      canonical_id: node.canonicalId ?? null,
      execution_metadata: node.observation ?? null,
      source: node.source, status: node.status, timestamp: node.timestamp ?? null,
      elapsed_ms: node.elapsedMs ?? null, interface: node.endpoint ?? null,
      duration_basis: node.durationBasis ?? null,
      duration_unavailable_reason: node.durationUnavailableReason ?? null,
      input_unavailable_reason: node.inputUnavailableReason ?? null,
      sdk_message_id: node.messageId ?? null,
      model: node.model ?? null, provider: node.provider ?? null,
    }), "", "#### Input", "", fenced(node.input), "", "#### Output", "", fenced(node.output),
    "", "#### Error", "", fenced(node.error), "");
  }
  lines.push("## Complete session events", "", "Original events retain start/end transitions, sequence numbers and explicit parent IDs.", "");
  for (const entry of snapshot.entries) lines.push(`### Event ${entry.seq}`, "", fenced(entry), "");
  lines.push("## In-flight draft", "", fenced(snapshot.draft), "");
  return lines.join("\n");
}

export function traceMarkdownFilename(sessionId: string, exportedAt: string): string {
  return `agent-trace-${sessionId.replace(/[^a-zA-Z0-9_-]/g, "_")}-${exportedAt.replace(/[:.]/g, "-")}.md`;
}
