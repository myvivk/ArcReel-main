import type { ExecutionTrace, TimelineEntry, Turn } from "@/types/assistant";

export interface TraceNode {
  id: string;
  parentId?: string | null;
  kind: string;
  name: string;
  status: string;
  timestamp?: string;
  elapsedMs?: number;
  input?: unknown;
  output?: unknown;
  error?: string;
  model?: string;
  provider?: string;
  endpoint?: string;
  source: "runtime" | "sdk";
}

function fromRuntime(trace: ExecutionTrace): TraceNode {
  return { id: trace.id, parentId: trace.parent_id, kind: trace.kind, name: trace.name,
    status: trace.status, timestamp: trace.timestamp, elapsedMs: trace.elapsed_ms,
    input: trace.input, output: trace.output, error: trace.error,
    model: trace.kind === "model" ? trace.name : undefined,
    provider: trace.provider, endpoint: trace.interface, source: "runtime" };
}

/** Explicit runtime spans and SDK calls share the existing persistent event stream. */
export function collectTrace(entries: TimelineEntry[], draft: Turn | null, active: boolean): TraceNode[] {
  const nodes = new Map<string, TraceNode>();
  const results = new Map<string, TimelineEntry>();
  for (const entry of entries) {
    if (entry.subtype === "execution_trace" && entry.trace) {
      nodes.set(entry.trace.id, fromRuntime(entry.trace));
    }
    if (entry.type === "tool_result" && entry.tool_use_id) results.set(entry.tool_use_id, entry);
  }
  const visit = (content: Turn["content"], timestamp?: string, parentId?: string | null) => {
    for (const block of content) {
      if (block.type !== "tool_use" || !block.id) continue;
      const name = block.name ?? "tool";
      const result = results.get(block.id);
      const end = result?.timestamp ? Date.parse(result.timestamp) : NaN;
      const start = timestamp ? Date.parse(timestamp) : NaN;
      const skillPath = name === "Read" && typeof block.input?.file_path === "string"
        && /[\\/]\.claude[\\/]skills[\\/]/.test(block.input.file_path) ? block.input.file_path : undefined;
      nodes.set(block.id, { id: block.id, parentId, name: skillPath ?? name,
        kind: name === "Skill" || skillPath ? "skill" : "tool",
        status: result ? (result.is_error ? "failed" : "completed") : active ? "running" : "unknown",
        input: block.input, output: result?.content, timestamp,
        elapsedMs: Number.isFinite(end - start) ? Math.max(0, end - start) : undefined,
        endpoint: name.startsWith("mcp__") ? "MCP tools/call" : "Claude Agent SDK", source: "sdk" });
      if (block.sub_turns) for (const turn of block.sub_turns) visit(turn.content, turn.timestamp, block.id);
    }
  };
  for (const entry of entries) {
    if (entry.type === "assistant" && Array.isArray(entry.content)) {
      if (entry.model) {
        const id = `message:${entry.uuid ?? entry.seq}`;
        nodes.set(id, { id, parentId: entry.parent_tool_use_id, kind: "model", name: entry.model,
          model: entry.model, status: "completed", timestamp: entry.timestamp,
          output: entry.content, endpoint: "Claude Agent SDK", source: "sdk" });
      }
      visit(entry.content, entry.timestamp, entry.model ? `message:${entry.uuid ?? entry.seq}` : entry.parent_tool_use_id);
    }
    if (entry.subtype === "skill_invocation" && !entry.tool_use_id) {
      const id = `skill:${entry.seq}`;
      nodes.set(id, { id, kind: "skill", name: entry.skill_name ?? "Skill", status: "completed",
        input: entry.skill_args, timestamp: entry.timestamp, source: "sdk" });
    }
  }
  if (draft) visit(draft.content, draft.timestamp);
  return [...nodes.values()].map((node) => node.status === "running" && !active
    ? { ...node, status: "unknown" } : node)
    .sort((a, b) => (a.timestamp ?? "").localeCompare(b.timestamp ?? ""));
}
