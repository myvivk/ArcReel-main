import { useEffect, useState } from "react";
import { useTranslation } from "react-i18next";
import { AlertCircle, Loader2 } from "lucide-react";

import { API, type ScriptRewriteSkill } from "@/api";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";
import { useAppStore } from "@/stores/app-store";
import { errMsg, voidCall } from "@/utils/async";

import { SettingsBlock, TabHeader } from "./SettingsBlock";

/**
 * 「技能」：导入原文项目唯一的剧本改写 skill。
 *
 * 服务端每次生成前重新读取项目内的这份文件，所以保存后下一次生成立即生效；
 * 这里只编辑这一份，不再在别处维护第二份写作规则。
 */
export function ScriptRewriteSkillTab({ projectName }: { projectName: string }) {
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
          const next = await API.getScriptRewriteSkill(projectName, { signal: controller.signal });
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
  }, [projectName]);

  const save = async () => {
    const next = text.trim();
    if (!next) {
      useAppStore.getState().pushToast(t("script_rewrite_skill_empty"), "error");
      return;
    }
    setSaving(true);
    try {
      const updated = await API.saveScriptRewriteSkill(projectName, next);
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
      const updated = await API.resetScriptRewriteSkill(projectName);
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

  return (
    <div className="flex flex-col gap-6">
      <TabHeader
        title={t("script_rewrite_skill_title")}
        description={t("script_rewrite_skill_description")}
      />

      {loading && !skill ? (
        <p className="flex items-center gap-2 text-sm text-muted-foreground">
          <Loader2 aria-hidden className="size-4 animate-spin" />
          {t("common:loading")}
        </p>
      ) : skill ? (
        <SettingsBlock title={t("script_rewrite_skill_path")}>
          <code className="font-mono text-xs break-all text-muted-foreground">{skill.path}</code>
          <Textarea
            mono
            value={text}
            aria-label={t("script_rewrite_skill_title")}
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
          <p className="text-xs text-muted-foreground">{t("script_rewrite_skill_note")}</p>
        </SettingsBlock>
      ) : error ? (
        <Alert variant="destructive">
          <AlertCircle aria-hidden />
          <AlertDescription>{t("script_rewrite_skill_load_failed", { message: error })}</AlertDescription>
        </Alert>
      ) : null}
    </div>
  );
}
