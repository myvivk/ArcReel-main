import { useEffect, useState } from "react";
import { useTranslation } from "react-i18next";
import { AlertCircle, Loader2 } from "lucide-react";

import { API, type ScriptRewriteSkill } from "@/api";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";
import { useAppStore } from "@/stores/app-store";
import { errMsg, voidCall } from "@/utils/async";

import { SettingsBlock } from "./SettingsBlock";

/** 一个可编辑的参考素材 Agent skill（完整文件原文，保留 frontmatter）。 */
export function AgentSkillEditor({
  projectName,
  skillId,
  title,
  description,
}: {
  projectName: string;
  skillId: string;
  title: string;
  description: string;
}) {
  const { t } = useTranslation("dashboard");
  const [skill, setSkill] = useState<ScriptRewriteSkill | null>(null);
  const [text, setText] = useState("");
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const controller = new AbortController();
    setLoading(true);
    voidCall(
      (async () => {
        try {
          const next = await API.getAgentSkill(projectName, skillId, { signal: controller.signal });
          if (controller.signal.aborted) return;
          setSkill(next);
          setText(next.skill);
          setError(null);
        } catch (loadError) {
          if (controller.signal.aborted) return;
          setError(errMsg(loadError));
        } finally {
          if (!controller.signal.aborted) setLoading(false);
        }
      })(),
    );
    return () => controller.abort();
  }, [projectName, skillId]);

  const save = async () => {
    const next = text.trim();
    if (!next) {
      useAppStore.getState().pushToast(t("script_rewrite_skill_empty"), "error");
      return;
    }
    setSaving(true);
    try {
      const updated = await API.saveAgentSkill(projectName, skillId, next);
      setSkill(updated);
      setText(updated.skill);
      setError(null);
      useAppStore.getState().pushToast(t("agent_skill_saved"), "success");
    } catch (saveError) {
      const message = errMsg(saveError);
      setError(message);
      useAppStore.getState().pushToast(t("script_rewrite_skill_save_failed", { message }), "error");
    } finally {
      setSaving(false);
    }
  };

  const reset = async () => {
    setSaving(true);
    try {
      const updated = await API.resetAgentSkill(projectName, skillId);
      setSkill(updated);
      setText(updated.skill);
      setError(null);
      useAppStore.getState().pushToast(t("agent_skill_reset_done"), "success");
    } catch (resetError) {
      const message = errMsg(resetError);
      setError(message);
      useAppStore.getState().pushToast(t("script_rewrite_skill_save_failed", { message }), "error");
    } finally {
      setSaving(false);
    }
  };

  return (
    <SettingsBlock title={title}>
      <p className="text-sm text-muted-foreground">{description}</p>
      {loading && !skill ? (
        <p className="flex items-center gap-2 text-sm text-muted-foreground">
          <Loader2 aria-hidden className="size-4 animate-spin" />
          {t("common:loading")}
        </p>
      ) : skill ? (
        <>
          <code className="font-mono text-xs break-all text-muted-foreground">{skill.path}</code>
          <Textarea
            mono
            value={text}
            aria-label={title}
            spellCheck={false}
            onChange={(event) => setText(event.target.value)}
            className="max-h-[60cqh] min-h-64"
          />
          {error && <p className="text-sm text-destructive">{error}</p>}
          <div className="flex flex-wrap gap-2">
            <Button
              onClick={() => voidCall(save())}
              disabled={saving || !text.trim() || text.trim() === skill.skill.trim()}
            >
              {saving && <Loader2 aria-hidden data-icon="inline-start" className="animate-spin" />}
              {saving ? t("script_rewrite_skill_saving") : t("script_rewrite_skill_save")}
            </Button>
            <Button variant="outline" onClick={() => voidCall(reset())} disabled={saving || !skill.default_skill}>
              {t("script_rewrite_skill_reset")}
            </Button>
          </div>
          <p className="text-xs text-muted-foreground">{t("reference_material_skill_note")}</p>
        </>
      ) : error ? (
        <Alert variant="destructive">
          <AlertCircle aria-hidden />
          <AlertDescription>{t("script_rewrite_skill_load_failed", { message: error })}</AlertDescription>
        </Alert>
      ) : null}
    </SettingsBlock>
  );
}
