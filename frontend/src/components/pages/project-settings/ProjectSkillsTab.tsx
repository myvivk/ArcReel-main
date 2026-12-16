import { useState } from "react";
import { useTranslation } from "react-i18next";
import { FileText, Images, Sparkles } from "lucide-react";

import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";

import { PluginCenter } from "../settings/plugins/PluginCenter";
import { AgentSkillEditor } from "./AgentSkillEditor";
import { PromptAuthoringSkillTab } from "./PromptAuthoringSkillTab";
import { ReferenceMaterialSkills } from "./ReferenceMaterialSkills";
import { ScriptRewriteSkillTab } from "./ScriptRewriteSkillTab";

type SkillCategory = "plugins" | "script" | "prompt" | "reference";

/**
 * 「技能」分页的分类布局。
 *
 * 写作、分镜提示词与参考素材各自是独立的一整块编辑器，直接纵向堆叠会让一页出现三四个
 * 长文本框。这里按用途分栏，保留各自的滚动位置与未保存文本（`keepMounted`），
 * 切换分类不会丢掉正在编辑的内容。
 */
export function ProjectSkillsTab({
  projectName,
  creationMode,
}: {
  projectName: string;
  creationMode: string;
}) {
  const { t } = useTranslation("dashboard");
  const hasScriptRewrite = creationMode === "source_import";
  const hasFactory = creationMode === "ai_original";
  const hasScript = hasScriptRewrite || hasFactory;
  const [category, setCategory] = useState<SkillCategory>(hasScript ? "script" : "prompt");

  return (
    <Tabs value={category} onValueChange={(next) => setCategory(next as SkillCategory)}>
      <TabsList variant="line" aria-label={t("project_skills_tabs_label")}>
        <TabsTrigger value="plugins">{t("plugins_title")}</TabsTrigger>
        {hasScript && (
          <TabsTrigger value="script">
            <FileText data-icon="inline-start" aria-hidden />
            {t(hasFactory ? "factory_skill_title" : "project_skill_tab_script")}
          </TabsTrigger>
        )}
        <TabsTrigger value="prompt">
          <Sparkles data-icon="inline-start" aria-hidden />
          {t("project_skill_tab_prompt")}
        </TabsTrigger>
        <TabsTrigger value="reference">
          <Images data-icon="inline-start" aria-hidden />
          {t("project_skill_tab_reference")}
        </TabsTrigger>
      </TabsList>
      <TabsContent value="plugins" keepMounted className="mt-2"><PluginCenter projectName={projectName} /></TabsContent>

      {hasScript && (
        <TabsContent value="script" keepMounted className="mt-2">
          {hasFactory ? (
            <AgentSkillEditor
              projectName={projectName}
              skillId="short-drama-factory"
              title={t("factory_skill_title")}
              description={t("factory_skill_description")}
            />
          ) : <ScriptRewriteSkillTab projectName={projectName} />}
        </TabsContent>
      )}
      <TabsContent value="prompt" keepMounted className="mt-2">
        <PromptAuthoringSkillTab projectName={projectName} />
      </TabsContent>
      <TabsContent value="reference" keepMounted className="mt-2">
        <ReferenceMaterialSkills projectName={projectName} />
      </TabsContent>
    </Tabs>
  );
}
