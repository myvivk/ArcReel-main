import { useId, useState } from "react";
import { useTranslation } from "react-i18next";
import { Dialog, DialogBody, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from "@/components/ui/dialog";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Checkbox } from "@/components/ui/checkbox";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { FieldRow } from "../CustomProviderFieldRow";
import type { PluginItem, SkillDraft } from "./plugin-types";
import { WORKFLOW_STAGES, type WorkflowStage } from "./plugin-types";

export function SkillCreateDialog({ initial, plugins, busy, errorMessage, onClose, onSave }: {
  initial?: SkillDraft;
  plugins: PluginItem[];
  busy: boolean;
  errorMessage?: string;
  onClose: () => void;
  onSave: (draft: SkillDraft, editing: boolean) => Promise<boolean>;
}) {
  const { t } = useTranslation("dashboard");
  const fieldId = useId();
  const [id, setId] = useState(() => initial?.id ?? `custom-${Array.from(crypto.getRandomValues(new Uint8Array(4)), (value) => value.toString(16).padStart(2, "0")).join("")}`);
  const [name, setName] = useState(initial?.name ?? "");
  const [description, setDescription] = useState(initial?.description ?? "");
  const [version, setVersion] = useState(initial ? "" : "1.0.0");
  const [body, setBody] = useState(initial?.body ?? "");
  const [requires, setRequires] = useState<string[]>(initial?.requires ?? []);
  const [stages, setStages] = useState<WorkflowStage[]>(initial?.workflow_stages ?? []);
  const valid = /^[a-z][a-z0-9-]{1,63}$/.test(id) && /^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$/.test(version)
    && name.trim().length > 0 && description.trim().length > 0 && body.trim().length > 0;
  const dependencies = plugins.filter((item) => item.installed && item.manifest.id !== id);

  async function save() {
    const saved = await onSave({ id, name, description, version, body, requires, workflow_stages: stages }, !!initial);
    if (saved) onClose();
  }

  return <Dialog open onOpenChange={(open) => { if (!open && !busy) onClose(); }}>
    <DialogContent>
      <DialogHeader>
        <DialogTitle>{t(initial ? "plugins_edit_skill" : "plugins_create_skill")}</DialogTitle>
        <DialogDescription>{t(initial ? "plugins_edit_skill_hint" : "plugins_create_skill_hint")}</DialogDescription>
      </DialogHeader>
      <DialogBody><div className="flex flex-col gap-4">
        {errorMessage && <Alert variant="destructive"><AlertDescription>{errorMessage}</AlertDescription></Alert>}
        <FieldRow label={t("plugins_name")} htmlFor={`${fieldId}-name`}>
          <Input id={`${fieldId}-name`} value={name} maxLength={120} disabled={busy} onChange={(event) => setName(event.target.value)} />
        </FieldRow>
        <FieldRow label={t("plugins_id")} htmlFor={`${fieldId}-id`} hint={<p className="text-xs text-muted-foreground">{t("plugins_skill_id_hint")}</p>}>
          <Input id={`${fieldId}-id`} value={id} maxLength={64} disabled={busy || !!initial} spellCheck={false} onChange={(event) => setId(event.target.value)} />
        </FieldRow>
        <FieldRow label={t("plugins_skill_description")} htmlFor={`${fieldId}-description`}>
          <Textarea id={`${fieldId}-description`} value={description} maxLength={2000} disabled={busy} placeholder={t("plugins_skill_description_hint")} onChange={(event) => setDescription(event.target.value)} />
        </FieldRow>
        <FieldRow label={t("plugins_version")} htmlFor={`${fieldId}-version`} hint={<p className="text-xs text-muted-foreground">{t("plugins_version_hint")}</p>}>
          <Input id={`${fieldId}-version`} value={version} maxLength={64} disabled={busy} placeholder={initial?.version} onChange={(event) => setVersion(event.target.value)} />
        </FieldRow>
        <div className="flex flex-col gap-2">
          <label htmlFor={`${fieldId}-body`} className="text-sm font-medium">{t("plugins_skill_body")}</label>
          <Textarea id={`${fieldId}-body`} className="min-h-48" value={body} maxLength={200000} disabled={busy} placeholder={t("plugins_skill_body_hint")} onChange={(event) => setBody(event.target.value)} />
        </div>
        <fieldset className="flex flex-col gap-2" disabled={busy}>
          <legend className="mb-2 text-sm font-medium">{t("plugins_workflow_stages")}</legend>
          <p className="text-xs text-muted-foreground">{t("plugins_workflow_stages_hint")}</p>
          <div className="grid grid-cols-2 gap-2">
            {WORKFLOW_STAGES.map((stage) => <div key={stage} className="flex items-center gap-2">
              <Checkbox id={`${fieldId}-stage-${stage}`} disabled={busy} checked={stages.includes(stage)} onCheckedChange={(checked) => setStages((current) => checked ? [...current, stage] : current.filter((value) => value !== stage))} />
              <label htmlFor={`${fieldId}-stage-${stage}`} className="text-sm">{t(`plugins_stage_${stage}`)}</label>
            </div>)}
          </div>
        </fieldset>
        <details>
          <summary className="cursor-pointer text-sm">{t("plugins_skill_dependencies")}</summary>
          <div className="mt-3 flex flex-col gap-2">
            {dependencies.map((item) => <div key={item.manifest.id} className="flex items-center gap-2">
              <Checkbox id={`${fieldId}-dep-${item.manifest.id}`} disabled={busy} checked={requires.includes(item.manifest.id)} onCheckedChange={(checked) => setRequires((current) => checked ? [...current, item.manifest.id] : current.filter((value) => value !== item.manifest.id))} />
              <label htmlFor={`${fieldId}-dep-${item.manifest.id}`} className="text-sm">{t(`skill_name_${item.manifest.id.replace(/-/g, "_")}`, { defaultValue: item.manifest.name })}</label>
            </div>)}
          </div>
        </details>
      </div></DialogBody>
      <DialogFooter>
        <Button variant="outline" disabled={busy} onClick={onClose}>{t("plugins_close")}</Button>
        <Button disabled={busy || !valid} onClick={() => void save()}>{t(initial ? "plugins_save_skill_version" : "plugins_create_skill")}</Button>
      </DialogFooter>
    </DialogContent>
  </Dialog>;
}
