import { useState, useEffect, useRef } from "react";
import { useTranslation } from "react-i18next";
import { API } from "@/api";
import { Dialog, DialogBody, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from "@/components/ui/dialog";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { Select, SelectContent, SelectGroup, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { SkillCreateDialog } from "./SkillCreateDialog";
import { PluginInstallDialog } from "./PluginInstallDialog";
import type { PluginItem, SkillDraft } from "./plugin-types";

export function PluginDetail({ item, projectName, busy, errorMessage, onClose, onPatch, onInstall, plugins, onSaveSkill }: {
  item: PluginItem; projectName?: string; busy: boolean; errorMessage?: string; onClose: () => void;
  plugins: PluginItem[];
  onSaveSkill: (draft: SkillDraft, editing: boolean) => Promise<boolean>;
  onPatch: (values: Record<string, unknown>) => Promise<boolean>;
  onInstall: (manifest: unknown) => Promise<boolean>;
}) {
  const { t } = useTranslation("dashboard");
  const [editingSkill, setEditingSkill] = useState<SkillDraft | null>(null);
  const [loadingSkill, setLoadingSkill] = useState(false);
  const [skillError, setSkillError] = useState("");
  const draftController = useRef<AbortController | null>(null);
  useEffect(() => () => draftController.current?.abort(), []);
  const [configuring, setConfiguring] = useState(false);
  const [discovery, setDiscovery] = useState("");
  const [connecting, setConnecting] = useState(false);
  const [runs, setRuns] = useState<{ runs: unknown[] } | null>(null);
  const manifest = item.manifest;
  useEffect(() => {
    const request = new AbortController();
    const query = projectName ? `?project=${encodeURIComponent(projectName)}` : "";
    void API.request<{ runs: unknown[] }>(`/plugins/${manifest.id}/runs${query}`, { signal: request.signal }).then((result) => {
      if (!request.signal.aborted) setRuns(result);
    }).catch(() => { if (!request.signal.aborted) setRuns(null); });
    return () => request.abort();
  }, [manifest.id, projectName]);
  const controller = useRef<AbortController | null>(null);
  useEffect(() => () => controller.current?.abort(), [projectName]);
  async function discover() {
    if (!projectName && manifest.mcp?.transport !== "builtin") return;
    controller.current?.abort();
    const request = new AbortController();
    controller.current = request;
    setConnecting(true);
    try { const result = await API.request(`/plugins/${manifest.id}/tools${projectName ? `?project=${encodeURIComponent(projectName)}` : ""}`, { signal: request.signal }); if (!request.signal.aborted) setDiscovery(JSON.stringify(result, null, 2)); }
    catch (reason) { if (!request.signal.aborted) setDiscovery(reason instanceof Error ? reason.message : t("plugins_connection_failed")); }
    finally { if (!request.signal.aborted) setConnecting(false); }
  }
  async function editSkill() {
    draftController.current?.abort();
    const request = new AbortController();
    draftController.current = request;
    setLoadingSkill(true); setSkillError("");
    try {
      const draft = await API.request<SkillDraft>(`/plugins/${manifest.id}/skill`, { signal: request.signal });
      if (!request.signal.aborted) setEditingSkill(draft);
    } catch (reason) {
      if (!request.signal.aborted) setSkillError(reason instanceof Error ? reason.message : t("plugins_load_failed"));
    } finally { if (!request.signal.aborted) setLoadingSkill(false); }
  }
  return <>
    <Dialog open onOpenChange={(open) => { if (!open && !busy) onClose(); }}><DialogContent>
      <DialogHeader><DialogTitle>{t(`skill_name_${manifest.id.replace(/-/g, "_")}`, { defaultValue: manifest.name })}</DialogTitle><DialogDescription>{manifest.description || t("plugins_no_description")}</DialogDescription></DialogHeader>
      <DialogBody><div className="flex flex-col gap-5">
        {(errorMessage || skillError) && <Alert variant="destructive"><AlertDescription>{errorMessage || skillError}</AlertDescription></Alert>}
        <div className="flex flex-wrap gap-2"><Badge variant="outline">{manifest.version === "builtin" ? t("plugins_builtin_version") : manifest.version}</Badge><Badge variant="secondary">{t(item.builtin ? "plugins_builtin" : item.origin === "created" ? "plugins_custom" : "plugins_imported")}</Badge>{manifest.consumers.map((consumer) => <Badge key={consumer} variant="outline">{t(`plugins_consumer_${consumer}`)}</Badge>)}</div>
        {item.reason && <Alert><AlertDescription><p>{t(item.reason.includes("missing_environment") ? "plugins_missing_config" : item.reason.includes("dependency") ? "plugins_missing_dependency" : "plugins_disabled_hint")}</p><details><summary>{t("plugins_diagnostic")}</summary><p className="break-all">{item.reason}</p></details></AlertDescription></Alert>}
        <dl className="grid grid-cols-2 gap-3 text-sm">
          <dt className="text-muted-foreground">{t("plugins_skills")}</dt><dd className="break-all">{manifest.skills.map((skill) => skill.name).join(", ") || "—"}</dd>
          <dt className="text-muted-foreground">MCP</dt><dd>{manifest.mcp?.transport ?? "—"}</dd>
          <dt className="text-muted-foreground">{t("plugins_dependencies")}</dt><dd className="break-all">{manifest.requires.join(", ") || "—"}</dd>
          <dt className="text-muted-foreground">{t("plugins_dependents")}</dt><dd className="break-all">{item.dependents.join(", ") || "—"}</dd>
        </dl>
        {!item.builtin && !projectName && item.versions.length > 1 && <Select value={manifest.version} items={item.versions.map((version) => ({ value: version, label: version }))} onValueChange={(version) => { if (version) void onPatch({ version }); }} disabled={busy}><SelectTrigger aria-label={t("plugins_switch_version")}><SelectValue /></SelectTrigger><SelectContent><SelectGroup>{item.versions.map((version) => <SelectItem key={version} value={version}>{version}</SelectItem>)}</SelectGroup></SelectContent></Select>}
        {manifest.mcp && (projectName || manifest.mcp.transport === "builtin") && <Button variant="outline" disabled={connecting || !item.effective} onClick={() => void discover()}>{t("plugins_discover")}</Button>}
        {discovery && <pre className="whitespace-pre-wrap break-all rounded-lg bg-muted p-3 text-xs">{discovery}</pre>}
        {runs && <details><summary className="cursor-pointer text-sm">{t("plugins_recent_assembly")}</summary><pre className="mt-2 whitespace-pre-wrap break-all rounded-lg bg-muted p-3 text-xs">{runs.runs.length ? JSON.stringify(runs.runs, null, 2) : t("plugins_no_assembly")}</pre></details>}
        <p className="text-sm text-muted-foreground">{t("plugins_activation_hint")}</p>
      </div></DialogBody>
      <DialogFooter>
        {item.origin === "created" && !projectName && <Button variant="outline" disabled={busy || loadingSkill || !item.installed} onClick={() => void editSkill()}>{t("plugins_edit_skill")}</Button>}
        {projectName && item.project_override && <Button variant="outline" disabled={busy} onClick={() => void onPatch({ inherit: true })}>{t("plugins_inherit")}</Button>}
        {!item.builtin && !projectName && <Button variant="outline" disabled={busy || (item.installed && item.dependents.length > 0)} onClick={() => void onPatch({ installed: !item.installed })}>{t(item.installed ? "plugins_uninstall" : "plugins_reinstall")}</Button>}
        {!item.builtin && !projectName && manifest.mcp && manifest.skills.length === 0 && <Button variant="outline" disabled={busy} onClick={() => setConfiguring(true)}>{t("plugins_configure")}</Button>}
        <Button variant="outline" onClick={onClose}>{t("plugins_close")}</Button>
      </DialogFooter>
    </DialogContent></Dialog>
    {editingSkill && <SkillCreateDialog initial={editingSkill} plugins={plugins} busy={busy} errorMessage={errorMessage} onClose={() => setEditingSkill(null)} onSave={onSaveSkill} />}
    {configuring && <PluginInstallDialog initial={manifest} busy={busy} errorMessage={errorMessage} onClose={() => setConfiguring(false)} onInstall={onInstall} />}
  </>;
}
