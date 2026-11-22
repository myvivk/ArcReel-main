import { useState } from "react";
import { useTranslation } from "react-i18next";

import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";

import { AgentSkillEditor } from "./AgentSkillEditor";
import { TabHeader } from "./SettingsBlock";

type ReferenceSkill = "storyboard" | "review" | "writing-default" | "writing-model";

/**
 * 「参考素材」：K 帧生成/确认、连续性评测与出图写作规则。
 *
 * K 帧画面内容由「分镜提示词编写 Skill」产出的 image_prompt.scene 提供；出图写作规则
 * 按项目当前视频模型在默认规则与模型专用规则之间二选一加载。各 skill 用二级分栏切换，
 * 避免多个长编辑器纵向堆在一起；`keepMounted` 保留切换前的未保存文本。
 */
export function ReferenceMaterialSkills({ projectName }: { projectName: string }) {
  const { t } = useTranslation("dashboard");
  const [skill, setSkill] = useState<ReferenceSkill>("storyboard");

  return (
    <div className="flex flex-col gap-5">
      <TabHeader
        title={t("reference_material_skill_title")}
        description={t("reference_material_skill_description")}
      />
      <Tabs value={skill} onValueChange={(next) => setSkill(next as ReferenceSkill)}>
        <TabsList aria-label={t("reference_material_skill_title")} className="w-fit">
          <TabsTrigger value="storyboard">{t("reference_tab_storyboard")}</TabsTrigger>
          <TabsTrigger value="review">{t("reference_tab_review")}</TabsTrigger>
          <TabsTrigger value="writing-default">{t("reference_tab_writing_default")}</TabsTrigger>
          <TabsTrigger value="writing-model">{t("reference_tab_writing_model")}</TabsTrigger>
        </TabsList>
        <TabsContent value="storyboard" keepMounted className="mt-1">
          <AgentSkillEditor
            projectName={projectName}
            skillId="generate-storyboard"
            title={t("reference_storyboard_skill_title")}
            description={t("reference_storyboard_skill_description")}
          />
        </TabsContent>
        <TabsContent value="review" keepMounted className="mt-1">
          <AgentSkillEditor
            projectName={projectName}
            skillId="review-reference-material"
            title={t("reference_review_skill_title")}
            description={t("reference_review_skill_description")}
          />
        </TabsContent>
        <TabsContent value="writing-default" keepMounted className="mt-1">
          <AgentSkillEditor
            projectName={projectName}
            skillId="generate-storyboard-rules"
            title={t("reference_writing_default_skill_title")}
            description={t("reference_writing_default_skill_description")}
          />
        </TabsContent>
        <TabsContent value="writing-model" keepMounted className="mt-1">
          <AgentSkillEditor
            projectName={projectName}
            skillId="generate-storyboard-rules-reference-video-2"
            title={t("reference_writing_model_skill_title")}
            description={t("reference_writing_model_skill_description")}
          />
        </TabsContent>
      </Tabs>
    </div>
  );
}
