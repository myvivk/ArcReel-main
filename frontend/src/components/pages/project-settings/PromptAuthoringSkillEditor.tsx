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

/**
 * 一份分镜提示词编写 skill 的编辑器。
 *
 * 默认规则与各视频模型的专用规则是并列文件；这里只读写 `skillId` 指定的那一份，
 * 保存后下一次编写立即生效。
 */
export function PromptAuthoringSkillEditor({
  projectName,
  skillId,
  isDefault,
}: {
  projectName: string;
  skillId: string;
  isDefault: boolean;
}) {
  const { t } = useTranslation("dashboard");
  const [skill, setSkill] = useState<ScriptRewriteSkill | null>(null);
  const [text, setText] = useState("");
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const controller = new AbortController();
    voidCall(
      (async () => {
        setLoading(true);
        try {
          const next = await API.getPromptAuthoringSkill(projectName, {
            signal: controller.signal,
            skillId,
          });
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
      const updated = await API.savePromptAuthoringSkill(projectName, next, skillId);
      setSkill(updated);
      setText(updated.skill);
      setError(null);
      useAppStore.getState().pushToast(t("script_rewrite_skill_saved"), "success");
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
      const updated = await API.resetPromptAuthoringSkill(projectName, skillId);
      setSkill(updated);
      setText(updated.skill);
      setError(null);
      useAppStore.getState().pushToast(t("script_rewrite_skill_reset_done"), "success");
    } catch (resetError) {
      const message = errMsg(resetError);
      setError(message);
      useAppStore.getState().pushToast(t("script_rewrite_skill_save_failed", { message }), "error");
    } finally {
      setSaving(false);
    }
  };

  if (loading && !skill) {
    return (
      <p className="flex items-center gap-2 text-sm text-muted-foreground">
        <Loader2 aria-hidden className="size-4 animate-spin" />
        {t("common:loading")}
      </p>
    );
  }

  if (!skill) {
    return error ? (
      <Alert variant="destructive">
        <AlertCircle aria-hidden />
        <AlertDescription>{t("script_rewrite_skill_load_failed", { message: error })}</AlertDescription>
      </Alert>
    ) : null;
  }

  return (
    <SettingsBlock title={t("script_rewrite_skill_path")}>
      <code className="font-mono text-xs break-all text-muted-foreground">{skill.path}</code>
      <Textarea
        mono
        value={text}
        aria-label={t("prompt_authoring_skill_title")}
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
      <p className="text-xs text-muted-foreground">
        {isDefault ? t("prompt_authoring_skill_default_note") : t("prompt_authoring_skill_model_note")}
      </p>
    </SettingsBlock>
  );
}
