/** 自定义创作工作台的镜头字段与展示辅助。 */
import type { DramaScene, ProjectData } from "@/types";
import { isStructuredImagePrompt } from "@/utils/prompt-shape";

/** 景别与运镜的取值：存进剧本的标题字段，展示时按语言翻译。 */
export const CUSTOM_SHOT_SIZES = ["extreme_wide", "wide", "medium", "close", "extreme_close"] as const;
export const CUSTOM_CAMERA_MOTIONS = [
  "static",
  "push_in",
  "pull_out",
  "pan",
  "tracking",
  "tilt",
  "orbit",
] as const;

export function imagePromptText(scene: DramaScene): string {
  const prompt = scene.image_prompt;
  if (typeof prompt === "string") return prompt;
  return isStructuredImagePrompt(prompt) ? prompt.scene : "";
}

/** 视频提示词时间线覆盖到的最大秒数；没有可识别的时间段时为 null。 */
export function videoPromptTimelineSeconds(videoPrompt: string): number | null {
  const segmentRe = /(\d+(?:\.\d+)?)\s*[-–—]\s*(\d+(?:\.\d+)?)\s*(?:s|秒)/g;
  let maxEnd = 0;
  for (const match of videoPrompt.matchAll(segmentRe)) {
    const end = Number(match[2]);
    if (Number.isFinite(end)) maxEnd = Math.max(maxEnd, end);
  }
  return maxEnd > 0 ? maxEnd : null;
}

/** 生成分镜图实际使用的画面提示词：自定义创作直接使用完整手写正文。 */
export function customImagePrompt(scene: DramaScene): string {
  return imagePromptText(scene).trim();
}

/** 左侧镜号与详情标题：优先手写标题，其次视觉描述，最后取提示词首句。 */
export function sceneTitle(scene: DramaScene): string {
  const title = scene.title?.trim();
  if (title) return title;
  const description = scene.scene_description?.trim();
  if (description) return description;
  const prompt = imagePromptText(scene).trim();
  if (!prompt) return "";
  const firstLine = prompt.split(/\r?\n/)[0] ?? prompt;
  return firstLine.length > 42 ? `${firstLine.slice(0, 42)}…` : firstLine;
}

export function sceneAssetNames(scene: DramaScene): { characters: string[]; scenes: string[]; props: string[] } {
  return {
    characters: scene.characters_in_scene ?? [],
    scenes: scene.scenes ?? [],
    props: scene.props ?? [],
  };
}

export function sceneAssetCount(scene: DramaScene): number {
  const names = sceneAssetNames(scene);
  return names.characters.length + names.scenes.length + names.props.length;
}

export type CustomAssetRef = {
  type: "character" | "scene" | "prop";
  name: string;
  description: string;
  sheetPath: string | null;
};

/** 项目资产按类型摊平，供资产条与引用选择器共用。 */
export function projectAssetRefs(project: ProjectData | null | undefined): CustomAssetRef[] {
  if (!project) return [];
  const out: CustomAssetRef[] = [];
  for (const [name, entry] of Object.entries(project.characters ?? {})) {
    out.push({
      type: "character",
      name,
      description: entry.description ?? "",
      sheetPath: entry.character_sheet || null,
    });
  }
  for (const [name, entry] of Object.entries(project.scenes ?? {})) {
    out.push({
      type: "scene",
      name,
      description: entry.description ?? "",
      sheetPath: entry.scene_sheet || null,
    });
  }
  for (const [name, entry] of Object.entries(project.props ?? {})) {
    out.push({
      type: "prop",
      name,
      description: entry.description ?? "",
      sheetPath: entry.prop_sheet || null,
    });
  }
  return out;
}

export function projectAssetRef(
  project: ProjectData | null | undefined,
  type: CustomAssetRef["type"],
  name: string,
): CustomAssetRef | null {
  if (!project) return null;
  if (type === "character") {
    const entry = project.characters?.[name];
    return entry
      ? { type, name, description: entry.description ?? "", sheetPath: entry.character_sheet || null }
      : null;
  }
  if (type === "scene") {
    const entry = project.scenes?.[name];
    return entry ? { type, name, description: entry.description ?? "", sheetPath: entry.scene_sheet || null } : null;
  }
  const entry = project.props?.[name];
  return entry ? { type, name, description: entry.description ?? "", sheetPath: entry.prop_sheet || null } : null;
}
