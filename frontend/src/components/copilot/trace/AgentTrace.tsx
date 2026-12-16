import { createPortal } from "react-dom";
import { useEffect, useMemo, useRef, useState } from "react";
import { ChevronRight, CircleCheck, CircleHelp, CircleX, Copy, Download, Loader2 } from "lucide-react";
import { useTranslation } from "react-i18next";
import { API } from "@/api";
import { Button } from "@/components/ui/button";
import { useProjectsStore } from "@/stores/projects-store";
import { useAppStore } from "@/stores/app-store";
import { copyText } from "@/utils/clipboard";
import { downloadBlob } from "@/utils/download";
import { voidCall } from "@/utils/async";
import { buildTraceMarkdown, traceMarkdownFilename } from "./trace-markdown";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { Badge } from "@/components/ui/badge";
import { Sheet, SheetBody, SheetContent, SheetHeader, SheetTitle } from "@/components/ui/sheet";
import { useAssistantStore } from "@/stores/assistant-store";
import { collectTrace, type TraceNode } from "./trace-data";

function payload(value: unknown): string {
  return typeof value === "string" ? value : JSON.stringify(value, null, 2);
}

export function AgentTrace({ actionsTarget, flow = false }: { actionsTarget: HTMLElement | null; flow?: boolean }) {
  const { t } = useTranslation("dashboard");
  const entries = useAssistantStore((state) => state.entries);
  const draft = useAssistantStore((state) => state.draftTurn);
  const status = useAssistantStore((state) => state.sessionStatus);
  const sessionId = useAssistantStore((state) => state.currentSessionId);
  const project = useProjectsStore((state) => state.currentProjectName);
  const [exporting, setExporting] = useState(false);
  const exportRequest = useRef<AbortController | null>(null);
  useEffect(() => () => {
    exportRequest.current?.abort();
    exportRequest.current = null;
  }, [project, sessionId]);
  const exportLog = async (mode: "copy" | "download") => {
    if (!project || !sessionId || exportRequest.current) return;
    const request = new AbortController();
    exportRequest.current = request;
    setExporting(true);
    try {
      const snapshot = await API.listAssistantEntries(project, sessionId, -1, { signal: request.signal });
      request.signal.throwIfAborted();
      const exportedAt = new Date().toISOString();
      const markdown = buildTraceMarkdown(snapshot, project, exportedAt);
      if (mode === "copy") {
        await copyText(markdown);
        request.signal.throwIfAborted();
        useAppStore.getState().pushToast(t("agent_trace_copy_success"), "success");
      } else {
        downloadBlob(new Blob([markdown], { type: "text/markdown;charset=utf-8" }), traceMarkdownFilename(sessionId, exportedAt));
      }
    } catch {
      if (!request.signal.aborted) useAppStore.getState().pushToast(t(mode === "copy" ? "agent_trace_copy_error" : "agent_trace_download_error"), "error");
    } finally {
      if (exportRequest.current === request) {
        exportRequest.current = null;
        setExporting(false);
      }
    }
  };
  const [selected, setSelected] = useState<{ session: string | null; id: string } | null>(null);
  const nodes = useMemo(() => collectTrace(entries, draft, status === "running"), [entries, draft, status]);
  const visibleNodes = flow ? nodes.filter((node) => node.kind !== "model_message") : nodes;
  const nodeNumbers = new Map(visibleNodes.map((node, index) => [node.id, index + 1]));
  const detail = selected?.session === sessionId ? nodes.find((node) => node.id === selected?.id) : undefined;
  const byParent = new Map<string, TraceNode[]>();
  const ids = new Set(visibleNodes.map((node) => node.id));
  for (const node of visibleNodes) {
    const parent = node.parentId && ids.has(node.parentId) ? node.parentId : "root";
    byParent.set(parent, [...(byParent.get(parent) ?? []), node]);
  }
  const renderNodes = (parent: string, seen: Set<string>) => (byParent.get(parent) ?? []).map((node) => {
    if (seen.has(node.id)) return null;
    const nextSeen = new Set(seen).add(node.id);
    const Icon = node.status === "running" ? Loader2 : node.status === "completed" ? CircleCheck : node.status === "failed" ? CircleX : CircleHelp;
    return <li key={node.id} className={flow ? "relative min-w-0 border-l border-border pb-4 pl-4 last:pb-0" : "min-w-0"}>
      {flow && <span aria-hidden className="absolute -left-1 top-4 size-2 rounded-full border border-border bg-background" />}
      <button type="button" onClick={() => setSelected({ session: sessionId, id: node.id })}
        className={flow ? `flex w-full items-start gap-2 rounded-lg border p-3 text-left shadow-sm hover:bg-muted focus-visible:outline-2 focus-visible:outline-ring ${node.status === "running" ? "border-primary bg-primary/5" : node.status === "failed" ? "border-destructive/50" : "border-border bg-card"}` : "flex w-full items-start gap-2 rounded-md px-2 py-2 text-left hover:bg-muted focus-visible:outline-2 focus-visible:outline-ring"}>
        <Icon aria-hidden className={node.status === "running" ? "mt-0.5 size-4 shrink-0 animate-spin text-primary" : node.status === "failed" ? "mt-0.5 size-4 shrink-0 text-destructive" : "mt-0.5 size-4 shrink-0 text-muted-foreground"} />
        <span className="min-w-0 flex-1">
          <span className="block break-all text-xs font-medium">{flow && <span className="mr-2 font-mono text-muted-foreground">{nodeNumbers.get(node.id)}</span>}{node.name}</span>
          {flow && node.parentId && ids.has(node.parentId) && <span className="mt-1 block text-xs text-muted-foreground">{t("agent_flow_child", { number: nodeNumbers.get(node.parentId) })}</span>}
          <span className="mt-1 flex flex-wrap items-center gap-2 text-xs text-muted-foreground">
            <span>{t(`agent_trace_kind_${node.kind}`)}</span>
            <span>{node.source === "sdk" ? "SDK" : t("agent_trace_internal")}</span>
            <span>{t(`agent_trace_status_${node.status}`)}</span>
            {node.timestamp && <time dateTime={node.timestamp}>{new Date(node.timestamp).toLocaleTimeString()}</time>}
            {node.elapsedMs !== undefined && <span>{(node.elapsedMs / 1000).toFixed(2)} s</span>}
            {node.observation?.total !== undefined && <span>{node.observation.completed ?? 0} / {node.observation.total}</span>}
          </span>
        </span>
        <ChevronRight aria-hidden className="mt-0.5 size-4 shrink-0 text-muted-foreground" />
      </button>
      {byParent.has(node.id) && <ol className={flow ? "ml-2 mt-3 pl-2" : "ml-4 border-l border-border pl-2"}>{renderNodes(node.id, nextSeen)}</ol>}
    </li>;
  });
  return <section className="relative flex min-h-0 flex-1 flex-col" aria-label={t(flow ? "agent_flow_tab" : "agent_trace_tab")}>
    {actionsTarget && createPortal(<>
      <Button variant="ghost" size="icon-sm" aria-label={t("agent_trace_copy_all")} title={t("agent_trace_copy_all")} disabled={exporting || !project || !sessionId} onClick={() => voidCall(exportLog("copy"))}>
        <Copy aria-hidden />
      </Button>
      <Button variant="ghost" size="icon-sm" aria-label={t("agent_trace_download_md")} title={t("agent_trace_download_md")} disabled={exporting || !project || !sessionId} onClick={() => voidCall(exportLog("download"))}>
        <Download aria-hidden />
      </Button>
    </>, actionsTarget)}
    <div className="flex shrink-0 flex-wrap items-center gap-2 px-3 py-2">
      <Badge variant="secondary">{flow ? t("agent_flow_total", { count: visibleNodes.length }) : nodes.length}</Badge>
      {flow && ["running", "completed", "failed", "unknown"].map((state) => <Badge key={state} variant="outline">{t(`agent_trace_status_${state}`)} {visibleNodes.filter((node) => node.status === state).length}</Badge>)}
      <p className="w-full text-xs text-muted-foreground">{t(flow ? "agent_flow_hint" : "agent_trace_hint")}</p>
    </div>
    <div className="relative min-h-0 flex-1 overflow-y-auto px-2 pb-3">
      {nodes.length ? <ol>{renderNodes("root", new Set())}</ol> : <p className="p-4 text-sm text-muted-foreground">{t("agent_trace_empty")}</p>}
    </div>
    <Sheet open={Boolean(detail)} onOpenChange={(open) => { if (!open) setSelected(null); }}>
      <SheetContent>
        <SheetHeader><SheetTitle>{detail?.name ?? t("agent_trace_tab")}</SheetTitle></SheetHeader>
        <SheetBody>
          {detail && <div className="flex flex-col gap-5">
            <dl className="grid grid-cols-2 gap-2 text-sm">
              <dt>{t("agent_trace_status")}</dt><dd>{t(`agent_trace_status_${detail.status}`)}</dd>
              <dt>{t("agent_trace_interface")}</dt><dd className="break-all">{detail.endpoint ?? t("agent_trace_unrecorded")}</dd>
              <dt>{t("agent_trace_model")}</dt><dd className="break-all">{detail.model ?? t("agent_trace_unrecorded")}</dd>
              <dt>{t("agent_trace_provider")}</dt><dd>{detail.provider ?? t("agent_trace_unrecorded")}</dd>
              <dt>{t("agent_trace_started")}</dt><dd>{detail.timestamp ? new Date(detail.timestamp).toLocaleString() : t("agent_trace_unrecorded")}</dd>
              <dt>{t("agent_trace_duration")}</dt><dd>{detail.elapsedMs === undefined ? t("agent_trace_unrecorded") : `${(detail.elapsedMs / 1000).toFixed(2)} s`}</dd>
              <dt>{t("agent_trace_id")}</dt><dd className="break-all">{detail.id}</dd>
              <dt>{t("agent_trace_parent")}</dt><dd className="break-all">{detail.parentId ?? "—"}</dd>
            </dl>
            {detail.source === "sdk" && <Alert><AlertDescription>{t("agent_trace_sdk_hint")}</AlertDescription></Alert>}
            {([ ["agent_trace_input", detail.input], ["agent_trace_output", detail.output], ["agent_trace_error", detail.error] ] as const).map(([label, value]) => <section key={label}>
              <h3 className="mb-2 text-sm font-medium">{t(label)}</h3>
              <pre className="whitespace-pre-wrap break-all rounded-md bg-muted p-3 text-xs leading-6">{value === undefined ? t("agent_trace_unrecorded") : payload(value)}</pre>
            </section>)}
          </div>}
        </SheetBody>
      </SheetContent>
    </Sheet>
  </section>;
}
