import { useEffect, useState } from "react";
import { useTranslation } from "react-i18next";
import { AlertCircle, Loader2 } from "lucide-react";

import { API, type PromptAuthoringSkillEntry } from "@/api";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { errMsg, voidCall } from "@/utils/async";

import { PromptAuthoringSkillEditor } from "./PromptAuthoringSkillEditor";
import { TabHeader } from "./SettingsBlock";

/**
 * 「分镜提示词编写」：项目内并列保存的写作规则。
 *
 * 默认规则与各视频模型的专用规则各自是一份文件，服务端编写时按当前视频模型只加载其中
 * 一份。设置页把它们全部列出来分别编辑，并标出当前模型实际使用的那一份。
 */
export function PromptAuthoringSkillTab({ projectName }: { projectName: string }) {
  const { t } = useTranslation("dashboard");
  const [entries, setEntries] = useState<PromptAuthoringSkillEntry[] | null>(null);
  const [active, setActive] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const controller = new AbortController();
    voidCall(
      (async () => {
        setLoading(true);
        try {
          const next = await API.getPromptAuthoringSkills(projectName, { signal: controller.signal });
          if (controller.signal.aborted) return;
          setEntries(next.skills);
          setActive(next.skills.find((entry) => entry.active)?.id ?? next.skills[0]?.id ?? null);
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

  const labelOf = (entry: PromptAuthoringSkillEntry) =>
    entry.id === "default"
      ? t("prompt_authoring_skill_default_tab")
      : entry.label || entry.path.split("/").pop() || entry.id;

  return (
    <div className="flex flex-col gap-6">
      <TabHeader
        title={t("prompt_authoring_skill_title")}
        description={t("prompt_authoring_skill_description")}
      />

      {loading && !entries ? (
        <p className="flex items-center gap-2 text-sm text-muted-foreground">
          <Loader2 aria-hidden className="size-4 animate-spin" />
          {t("common:loading")}
        </p>
      ) : entries && entries.length > 0 ? (
        <Tabs value={active ?? entries[0].id} onValueChange={setActive}>
          <TabsList aria-label={t("prompt_authoring_skill_tabs_label")}>
            {entries.map((entry) => (
              <TabsTrigger key={entry.id} value={entry.id}>
                {labelOf(entry)}
                {entry.active && (
                  <span className="rounded-full bg-primary/10 px-1.5 py-0.5 text-xs font-normal text-primary">
                    {t("prompt_authoring_skill_active_badge")}
                  </span>
                )}
              </TabsTrigger>
            ))}
          </TabsList>
          {entries.map((entry) => (
            <TabsContent key={entry.id} value={entry.id} keepMounted className="mt-2">
              <PromptAuthoringSkillEditor
                projectName={projectName}
                skillId={entry.id}
                isDefault={entry.id === "default"}
              />
            </TabsContent>
          ))}
        </Tabs>
      ) : error ? (
        <Alert variant="destructive">
          <AlertCircle aria-hidden />
          <AlertDescription>{t("script_rewrite_skill_load_failed", { message: error })}</AlertDescription>
        </Alert>
      ) : null}
    </div>
  );
}
