import { useState } from "react";
import { useTranslation } from "react-i18next";
import { FileText, Images, Sparkles } from "lucide-react";

import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";

import { PromptAuthoringSkillTab } from "./PromptAuthoringSkillTab";
import { ReferenceMaterialSkills } from "./ReferenceMaterialSkills";
import { ScriptRewriteSkillTab } from "./ScriptRewriteSkillTab";

type SkillCategory = "script" | "prompt" | "reference";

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
  const [category, setCategory] = useState<SkillCategory>(hasScriptRewrite ? "script" : "prompt");

  return (
    <Tabs value={category} onValueChange={(next) => setCategory(next as SkillCategory)}>
      <TabsList variant="line" aria-label={t("project_skills_tabs_label")}>
        {hasScriptRewrite && (
          <TabsTrigger value="script">
            <FileText data-icon="inline-start" aria-hidden />
            {t("project_skill_tab_script")}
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

      {hasScriptRewrite && (
        <TabsContent value="script" keepMounted className="mt-2">
          <ScriptRewriteSkillTab projectName={projectName} />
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
