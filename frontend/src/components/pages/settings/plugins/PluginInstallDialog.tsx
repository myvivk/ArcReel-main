import { useId, useState } from "react";
import { useTranslation } from "react-i18next";
import { Dialog, DialogBody, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from "@/components/ui/dialog";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { ToggleGroup, ToggleGroupItem } from "@/components/ui/toggle-group";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { FieldRow } from "../CustomProviderFieldRow";
import type { PluginManifest } from "./plugin-types";

export function PluginInstallDialog({ busy, initial, errorMessage, onClose, onInstall }: {
  busy: boolean; initial?: PluginManifest; errorMessage?: string; onClose: () => void;
  onInstall: (manifest: unknown) => Promise<boolean>;
}) {
  const { t } = useTranslation("dashboard");
  const id = useId();
  const [name, setName] = useState(initial?.name ?? "");
  const [pluginId, setPluginId] = useState(initial?.id ?? "");
  const [version, setVersion] = useState(initial ? "" : "1.0.0");
  const [transport, setTransport] = useState(initial?.mcp?.transport ?? "http");
  const [address, setAddress] = useState(initial?.mcp?.url ?? initial?.mcp?.command ?? "");
  const [args, setArgs] = useState(JSON.stringify(initial?.mcp?.args ?? []));
  const [refs, setRefs] = useState(JSON.stringify(transport === "stdio" ? initial?.mcp?.env_refs ?? {} : initial?.mcp?.header_refs ?? {}));
  const [tools, setTools] = useState((initial?.mcp?.tools ?? ["*"]).join(", "));
  const [error, setError] = useState("");
  async function submit() {
    try {
      const manifest = {
        schema_version: 1, id: pluginId, name, version, description: initial?.description ?? "",
        skills: [], requires: initial?.requires ?? [], consumers: ["agent", "workflow"],
        mcp: { transport, ...(transport === "stdio" ? { command: address, args: JSON.parse(args) as unknown, env_refs: JSON.parse(refs) as unknown } : { url: address, header_refs: JSON.parse(refs) as unknown }), tools: tools.split(",").map((tool) => tool.trim()).filter(Boolean) },
      };
      if (await onInstall(manifest)) onClose();
    } catch {
      setError(t("plugins_json_invalid"));
    }
  }
  return <Dialog open onOpenChange={(open) => { if (!open && !busy) onClose(); }}>
    <DialogContent><DialogHeader><DialogTitle>{t(initial ? "plugins_configure" : "plugins_add_mcp")}</DialogTitle><DialogDescription>{t("plugins_mcp_description")}</DialogDescription></DialogHeader>
      <DialogBody><div className="flex flex-col gap-4">
        {(error || errorMessage) && <Alert variant="destructive"><AlertDescription>{error || errorMessage}</AlertDescription></Alert>}
        <FieldRow label={t("plugins_name")} htmlFor={`${id}-name`}><Input id={`${id}-name`} value={name} onChange={(event) => setName(event.target.value)} /></FieldRow>
        <FieldRow label={t("plugins_id")} htmlFor={`${id}-id`}><Input id={`${id}-id`} value={pluginId} disabled={!!initial} onChange={(event) => setPluginId(event.target.value)} placeholder="my-tools" /></FieldRow>
        <FieldRow label={t("plugins_version")} htmlFor={`${id}-version`} hint={<p className="text-xs text-muted-foreground">{t("plugins_version_hint")}</p>}><Input id={`${id}-version`} value={version} onChange={(event) => setVersion(event.target.value)} /></FieldRow>
        <FieldRow label={t("plugins_transport")} group><ToggleGroup value={[transport]} onValueChange={(values) => { if (values[0]) setTransport(String(values[0]) as typeof transport); }} aria-label={t("plugins_transport")}>{["http", "sse", "stdio"].map((value) => <ToggleGroupItem key={value} value={value}>{value}</ToggleGroupItem>)}</ToggleGroup></FieldRow>
        <FieldRow label={t(transport === "stdio" ? "plugins_command" : "plugins_url")} htmlFor={`${id}-address`}><Input id={`${id}-address`} spellCheck={false} value={address} onChange={(event) => setAddress(event.target.value)} /></FieldRow>
        {transport === "stdio" && <FieldRow label={t("plugins_arguments")} htmlFor={`${id}-args`}><Textarea id={`${id}-args`} mono value={args} onChange={(event) => setArgs(event.target.value)} /></FieldRow>}
        <FieldRow label={t("plugins_secret_refs")} htmlFor={`${id}-refs`} hint={<p className="text-xs text-muted-foreground">{t("plugins_secret_hint")}</p>}><Textarea id={`${id}-refs`} mono value={refs} onChange={(event) => setRefs(event.target.value)} placeholder={transport === "stdio" ? '{"API_KEY":"MY_MCP_API_KEY"}' : '{"Authorization":"MY_MCP_AUTHORIZATION"}'} /></FieldRow>
        <FieldRow label={t("plugins_allowed_tools")} htmlFor={`${id}-tools`}><Input id={`${id}-tools`} value={tools} onChange={(event) => setTools(event.target.value)} /></FieldRow>
      </div></DialogBody>
      <DialogFooter><Button variant="outline" disabled={busy} onClick={onClose}>{t("plugins_close")}</Button><Button disabled={busy || !pluginId || !name || !address || !version} onClick={() => void submit()}>{t("plugins_install")}</Button></DialogFooter>
    </DialogContent>
  </Dialog>;
}
