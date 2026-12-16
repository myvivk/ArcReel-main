import { useEffect, useId, useRef, useState } from "react";
import { useTranslation } from "react-i18next";
import { Puzzle, Search, Upload, Plus, RefreshCw, Cable, BookOpen, Settings2 } from "lucide-react";
import { API } from "@/api";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { LoadingState } from "@/components/shared/LoadingState";
import { Empty, EmptyHeader, EmptyTitle, EmptyDescription } from "@/components/ui/empty";
import { ToggleGroup, ToggleGroupItem } from "@/components/ui/toggle-group";
import { SkillCreateDialog } from "./SkillCreateDialog";
import { PluginDetail } from "./PluginDetail";
import { PluginInstallDialog } from "./PluginInstallDialog";
import type { PluginCatalogue, PluginItem, SkillDraft } from "./plugin-types";
import { WORKFLOW_STAGES } from "./plugin-types";

export function PluginCenter({ projectName }: { projectName?: string }) {
  const { t } = useTranslation("dashboard");
  const [catalogue, setCatalogue] = useState<PluginCatalogue | null>(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [search, setSearch] = useState("");
  const [kind, setKind] = useState("all");
  const [stage, setStage] = useState("all");
  const [status, setStatus] = useState("installed");
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [adding, setAdding] = useState(false);
  const [creatingSkill, setCreatingSkill] = useState(false);
  const [refresh, setRefresh] = useState(0);
  const fileInput = useRef<HTMLInputElement>(null);
  const controller = useRef<AbortController | null>(null);
  const searchId = useId();
  const query = projectName ? `?project=${encodeURIComponent(projectName)}` : "";

  useEffect(() => {
    const request = new AbortController();
    controller.current = request;
    void API.request<PluginCatalogue>(`/plugins${query}`, { signal: request.signal }).then((result) => {
      if (!request.signal.aborted) { setCatalogue(result); setError(""); setBusy(false); }
    }).catch((reason: unknown) => {
      if (!request.signal.aborted) { setError(reason instanceof Error ? reason.message : t("plugins_load_failed")); setBusy(false); }
    });
    return () => { request.abort(); controller.current?.abort(); };
  }, [query, refresh, t]);

  async function mutate(operation: (signal: AbortSignal) => Promise<unknown>) {
    controller.current?.abort();
    const request = new AbortController();
    controller.current = request;
    setBusy(true); setError("");
    try {
      await operation(request.signal);
      if (request.signal.aborted) return false;
      const result = await API.request<PluginCatalogue>(`/plugins${query}`, { signal: request.signal });
      if (!request.signal.aborted) setCatalogue(result);
      return !request.signal.aborted;
    } catch (reason: unknown) {
      if (!request.signal.aborted) setError(reason instanceof Error ? reason.message : t("plugins_action_failed"));
      return false;
    } finally {
      if (!request.signal.aborted) setBusy(false);
    }
  }

  function patch(item: PluginItem, values: Record<string, unknown>) {
    return mutate((signal) => API.request(`/plugins/${item.manifest.id}`, {
      method: "PATCH", body: JSON.stringify({ ...values, ...(projectName ? { project: projectName } : {}) }), signal,
    }));
  }

  async function saveSkill(draft: SkillDraft, editing: boolean) {
    const saved = await mutate((signal) => API.request(editing ? `/plugins/${draft.id}/skill` : "/plugins/skills", {
      method: editing ? "PUT" : "POST", body: JSON.stringify(draft), signal,
    }));
    if (saved && !editing) { setKind("skill"); setStage("all"); setStatus("installed"); setSearch(draft.id); }
    return saved;
  }

  const items = catalogue?.items.filter((item) => {
    const manifest = item.manifest;
    return `${manifest.name} ${manifest.description} ${manifest.id}`.toLowerCase().includes(search.toLowerCase())
      && (kind === "all" || (kind === "skill" ? manifest.skills.length > 0 : manifest.mcp !== null))
      && (stage === "all" || (manifest.skills.length > 0 && (stage === "general" ? !manifest.workflow_stages?.length : manifest.workflow_stages?.some((value) => value === stage))))
      && (status === "all" || (status === "installed" ? item.installed : status === "enabled" ? item.effective : item.installed && !item.effective && item.enabled && item.project_enabled !== false));
  }) ?? [];
  const selected = catalogue?.items.find((item) => item.manifest.id === selectedId);
  const groups = [
    ...WORKFLOW_STAGES.map((value, index) => ({
      id: value,
      title: `plugins_stage_${value}`,
      step: index + 1,
      items: items.filter((item) => item.manifest.skills.length > 0 && item.manifest.workflow_stages?.includes(value)),
    })),
    { id: "general", title: "plugins_stage_general", step: null, items: items.filter((item) => kind !== "mcp" && item.manifest.skills.length > 0 && !item.manifest.workflow_stages?.length) },
    { id: "mcp", title: "plugins_mcp_tools", step: null, items: items.filter((item) => item.manifest.mcp !== null && (kind === "mcp" || item.manifest.skills.length === 0)) },
  ].filter((group) => (stage === "all" || group.id === stage) && ((group.step !== null && kind !== "mcp") || group.items.length > 0));

  return <div className="@container flex min-w-0 flex-col gap-5">
    <div className="flex flex-wrap items-start justify-between gap-3">
      <div className="flex flex-col gap-1"><h2 className="text-lg font-medium">{t("plugins_title")}</h2><p className="max-w-2xl text-sm text-muted-foreground">{t(projectName ? "plugins_project_description" : "plugins_description")}</p></div>
      <div className="flex flex-wrap gap-2">
        <Button variant="outline" disabled={busy} onClick={() => setRefresh((value) => value + 1)}><RefreshCw data-icon="inline-start" />{t("plugins_refresh")}</Button>
        {!projectName && <><Button variant="outline" disabled={busy} onClick={() => setCreatingSkill(true)}><BookOpen data-icon="inline-start" />{t("plugins_create_skill")}</Button><Button variant="outline" disabled={busy} onClick={() => fileInput.current?.click()}><Upload data-icon="inline-start" />{t("plugins_import")}</Button><Button disabled={busy} onClick={() => setAdding(true)}><Plus data-icon="inline-start" />{t("plugins_add_mcp")}</Button></>}
      </div>
    </div>
    <input ref={fileInput} type="file" accept=".zip" className="sr-only" aria-label={t("plugins_import")} onChange={(event) => {
      const file = event.target.files?.[0];
      event.target.value = "";
      if (file) void mutate((signal) => API.request("/plugins/install", { method: "POST", body: file, headers: { "Content-Type": "application/zip" }, signal }));
    }} />
    {error && <Alert variant="destructive"><AlertDescription>{error}</AlertDescription></Alert>}
    <div className="flex flex-wrap items-center justify-between gap-3">
      <ToggleGroup value={[kind]} onValueChange={(values) => { if (values[0]) { setKind(String(values[0])); setStage("all"); } }} aria-label={t("plugins_kind")}>
        <ToggleGroupItem value="all"><Puzzle data-icon="inline-start" />{t("plugins_all")}</ToggleGroupItem>
        <ToggleGroupItem value="skill"><BookOpen data-icon="inline-start" />{t("plugins_skills")}</ToggleGroupItem>
        <ToggleGroupItem value="mcp"><Cable data-icon="inline-start" />MCP</ToggleGroupItem>
      </ToggleGroup>
      <div className="flex items-center gap-2"><Search aria-hidden className="size-4 text-muted-foreground" /><label htmlFor={searchId} className="sr-only">{t("plugins_search")}</label><Input id={searchId} value={search} onChange={(event) => setSearch(event.target.value)} placeholder={t("plugins_search")} /></div>
    </div>
    {kind !== "mcp" && <div className="flex flex-col gap-2">
      <p className="text-sm text-muted-foreground">{t("plugins_workflow_stages")}</p>
      <ToggleGroup className="max-w-full flex-wrap" size="sm" value={[stage]} onValueChange={(values) => { if (values[0]) setStage(String(values[0])); }} aria-label={t("plugins_workflow_stages")}>
        <ToggleGroupItem value="all">{t("plugins_all")}</ToggleGroupItem>
        {WORKFLOW_STAGES.map((value, index) => <ToggleGroupItem key={value} value={value}>{index + 1}. {t(`plugins_stage_${value}`)}</ToggleGroupItem>)}
        <ToggleGroupItem value="general">{t("plugins_stage_general")}</ToggleGroupItem>
      </ToggleGroup>
    </div>}
    <ToggleGroup size="sm" value={[status]} onValueChange={(values) => { if (values[0]) setStatus(String(values[0])); }} aria-label={t("plugins_status_filter")}>
      {(["installed", "enabled", "issues", "all"] as const).map((value) => <ToggleGroupItem key={value} value={value}>{t(`plugins_filter_${value}`)}</ToggleGroupItem>)}
    </ToggleGroup>
    {!catalogue ? <LoadingState variant="pane" />
      : items.length === 0 && (stage === "all" || stage === "general") ? <Empty><EmptyHeader><EmptyTitle>{t("plugins_empty")}</EmptyTitle><EmptyDescription>{t("plugins_empty_description")}</EmptyDescription></EmptyHeader></Empty>
        : <div className="flex flex-col gap-6">{groups.map((group) => <section key={group.id} className="flex flex-col gap-3" aria-label={t(group.title)}>
          <div className="flex items-center gap-2"><h3 className="font-medium">{group.step !== null ? `${group.step}. ` : ""}{t(group.title)}</h3><Badge variant="outline">{group.items.length}</Badge></div>
          {group.items.length === 0 ? <p className="text-sm text-muted-foreground">{t(group.id === "storyboard" && !catalogue.items.some((item) => item.manifest.skills.length > 0 && item.manifest.workflow_stages?.includes("storyboard")) ? "plugins_storyboard_no_skill" : "plugins_stage_empty")}</p> : <div className="grid grid-cols-1 gap-3 @xl:grid-cols-2 @4xl:grid-cols-3">{group.items.map((item) => {
          const Icon = item.manifest.mcp ? Cable : BookOpen;
          return <article key={item.manifest.id} className="flex min-w-0 flex-col gap-4 rounded-xl border border-border bg-card p-4">
            <div className="flex items-start gap-3"><div className="rounded-lg bg-muted p-2.5 text-primary"><Icon aria-hidden className="size-5" /></div><div className="min-w-0 flex-1"><h3 className="truncate font-medium">{t(`skill_name_${item.manifest.id.replace(/-/g, "_")}`, { defaultValue: item.manifest.name })}</h3><p className="text-xs text-muted-foreground">{item.manifest.version === "builtin" ? t("plugins_builtin_version") : item.manifest.version}</p></div><Badge variant={item.effective ? "secondary" : "outline"}>{t(!item.installed ? "plugins_uninstalled" : item.effective ? "plugins_enabled" : (item.enabled && item.project_enabled !== false) ? "plugins_unavailable" : "plugins_disabled")}</Badge></div>
            <p className="line-clamp-2 min-h-10 text-sm text-muted-foreground">{item.manifest.id === "arcreel" ? t("plugins_core_description") : item.manifest.description || t("plugins_no_description")}</p>
            <div className="mt-auto flex flex-wrap items-center justify-between gap-2"><span className="text-xs text-muted-foreground">{t(item.builtin ? "plugins_builtin" : item.origin === "created" ? "plugins_custom" : "plugins_imported")}</span><div className="flex gap-2"><Button size="sm" variant="ghost" onClick={() => setSelectedId(item.manifest.id)}><Settings2 data-icon="inline-start" />{t("plugins_details")}</Button><Button size="sm" variant="outline" disabled={busy || !item.installed || (!!projectName && !item.enabled)} onClick={() => void patch(item, { enabled: !(projectName ? item.project_enabled : item.enabled) })}>{t((projectName ? item.project_enabled : item.enabled) ? "plugins_disable" : "plugins_enable")}</Button></div></div>
          </article>;
        })}</div>}
        </section>)}</div>}
    {selected && <PluginDetail plugins={catalogue?.items ?? []} onSaveSkill={saveSkill} item={selected} projectName={projectName} busy={busy} errorMessage={error} onClose={() => setSelectedId(null)} onPatch={(values) => patch(selected, values)} onInstall={(manifest) => mutate((signal) => API.request("/plugins/mcp", { method: "POST", body: JSON.stringify(manifest), signal }))} />}
    {creatingSkill && <SkillCreateDialog plugins={catalogue?.items ?? []} busy={busy} errorMessage={error} onClose={() => setCreatingSkill(false)} onSave={saveSkill} />}
    {adding && <PluginInstallDialog busy={busy} errorMessage={error} onClose={() => setAdding(false)} onInstall={(manifest) => mutate((signal) => API.request("/plugins/mcp", { method: "POST", body: JSON.stringify(manifest), signal }))} />}
  </div>;
}
