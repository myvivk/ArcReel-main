import { useCallback, useEffect, useMemo, useState, type CSSProperties } from "react";
import { useTranslation } from "react-i18next";
import { useLocation } from "wouter";
import {
  CheckCircle2,
  Clapperboard,
  Loader2,
  PenLine,
  Play,
  Plus,
  Scissors,
  Sparkles,
} from "lucide-react";
import { API } from "@/api";
import { enqueueCharacter, enqueueProp, enqueueScene, enqueueStoryboard, enqueueVideo } from "@/actions/generation";
import { episodeEditViewPath } from "@/app-routes";
import { CustomAssetStrip } from "./CustomAssetStrip";
import { AssetPickerDialog, GenerateAllDialog, NewAssetDialog } from "./CustomDialogs";
import { CustomShotDetail } from "./CustomShotDetail";
import { CustomShotRail } from "./CustomShotRail";
import {
  customImagePrompt,
  imagePromptText,
  projectAssetRef,
  sceneAssetNames,
  videoPromptTimelineSeconds,
  type CustomAssetRef,
} from "./custom-shots";
import { useModelCapabilities } from "@/hooks/useModelCapabilities";
import { AssetEditorSheet } from "@/components/canvas/lorebook/AssetEditorSheet";
import { ProjectAssetDeleteDialog } from "@/components/canvas/lorebook/ProjectAssetDeleteDialog";
import { useAssetSheetStatus, useSheetStatusByName } from "@/components/canvas/lorebook/useAssetSheetStatus";
import { Button } from "@/components/ui/button";
import {
  AlertDialog,
  AlertDialogAction,
  AlertDialogBody,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
} from "@/components/ui/alert-dialog";
import { useActiveResourceIds } from "@/stores/tasks-store";
import { useCostStore } from "@/stores/cost-store";
import { useAppStore } from "@/stores/app-store";
import type { AssetSheetType, CostBreakdown, DramaScene, EpisodeScript, ProjectData } from "@/types";
import { errMsg } from "@/utils/async";
import { formatCost } from "@/utils/cost-format";

type AssetType = CustomAssetRef["type"];

interface CustomStudioPageProps {
  projectName: string;
  episode: number;
  projectData: ProjectData | null;
  script: EpisodeScript | null;
  scriptFile: string | undefined;
  onRefreshProject: () => Promise<boolean>;
}

function addCost(acc: Record<string, number>, breakdown: CostBreakdown | undefined) {
  for (const [currency, amount] of Object.entries(breakdown ?? {})) {
    acc[currency] = (acc[currency] ?? 0) + amount;
  }
}

/** 把镜头时长拉到模型支持的档位里：取离目标最近的档位。 */
function closestDuration(target: number, options: readonly number[]): number {
  return options.reduce((best, value) =>
    Math.abs(value - target) < Math.abs(best - target) ? value : best,
  );
}

/** 这一镜下一次生成实际需要的提示词：已有画面时用视频提示词，否则用单帧画面提示词。 */
function generationPromptOf(scene: DramaScene): string {
  return (
    scene.generated_assets?.storyboard_image ? imagePromptText(scene) : customImagePrompt(scene)
  ).trim();
}

/** 自定义创作固定工作台：顶部资产、左侧镜号、右侧单镜详情。 */
export function CustomStudioPage({
  projectName,
  episode,
  projectData,
  script,
  scriptFile,
  onRefreshProject,
}: CustomStudioPageProps) {
  const { t } = useTranslation("dashboard");
  const [, setLocation] = useLocation();
  const pushToast = useAppStore((state) => state.pushToast);
  const scenes = useMemo<DramaScene[]>(
    () => (script && script.content_mode === "drama" ? (script.scenes ?? []) : []),
    [script],
  );
  const [selectedShotId, setSelectedShotId] = useState<string | null>(null);
  const [assetsCollapsed, setAssetsCollapsed] = useState(false);
  const [editor, setEditor] = useState<{ type: AssetType; name: string } | null>(null);
  const [deleteAsset, setDeleteAsset] = useState<{ type: AssetType; name: string } | null>(null);
  const [assetDeleting, setAssetDeleting] = useState(false);
  const [newAssetOpen, setNewAssetOpen] = useState(false);
  const [pickerOpen, setPickerOpen] = useState(false);
  const [generateAllOpen, setGenerateAllOpen] = useState(false);
  const [deleteTarget, setDeleteTarget] = useState<string | null>(null);
  const [structureBusy, setStructureBusy] = useState(false);
  const [savingScene, setSavingScene] = useState(false);

  const selected = useMemo(() => {
    if (!scenes.length) return null;
    return scenes.find((scene) => scene.scene_id === selectedShotId) ?? scenes[0];
  }, [scenes, selectedShotId]);
  const selectedIndex = selected ? scenes.findIndex((scene) => scene.scene_id === selected.scene_id) : -1;
  const nextShotId =
    selectedIndex >= 0 && selectedIndex < scenes.length - 1 ? scenes[selectedIndex + 1].scene_id : null;

  const selectedSceneId = selected?.scene_id ?? null;
  /** 切镜后把左侧选中项滚进可见范围。 */
  useEffect(() => {
    if (!selectedSceneId) return;
    const node = document.getElementById(`custom-rail-${selectedSceneId}`);
    node?.scrollIntoView({ block: "nearest" });
  }, [selectedSceneId]);

  const videoBusy = useActiveResourceIds("video", projectName);
  const storyboardBusy = useActiveResourceIds("storyboard", projectName);
  const generatingCharacters = useActiveResourceIds("character", projectName);
  const generatingScenes = useActiveResourceIds("scene", projectName);
  const generatingProps = useActiveResourceIds("prop", projectName);
  const generatingNames = { character: generatingCharacters, scene: generatingScenes, prop: generatingProps };

  const assetRows = useAssetSheetStatus(projectName);
  const editorType: AssetSheetType = editor?.type ?? "character";
  const editorStatus = useSheetStatusByName(assetRows, editorType);

  const debouncedFetchCost = useCostStore((state) => state.debouncedFetch);
  const costData = useCostStore((state) => state.costData);
  useEffect(() => {
    debouncedFetchCost(projectName);
  }, [debouncedFetchCost, projectName]);

  // 自定义模式的视频固定走参考图路径（storyboard + frame_mode=reference → r2v 桶）；
  // 时长与参考图能力必须按这条路径查，不能按默认 i2v 桶报可选项。
  const capabilities = useModelCapabilities({ projectName, usesReferenceImages: true });
  const durationOptions = capabilities.supportedDurations;
  const videoBlockedReason = capabilities.loading
    ? t("custom_capabilities_loading")
    : capabilities.videoModelUnresolved
      ? capabilities.videoModelError || t("custom_video_model_unavailable")
      : capabilities.maxReferenceImages === 0
        ? t("custom_video_model_no_reference")
        : null;

  /** 这一镜引用里还没有资产图的资产名；没有资产图时后端会拒绝生成分镜图。 */
  const missingAssetSheetsOf = useCallback(
    (scene: DramaScene): string[] => {
      const names = sceneAssetNames(scene);
      return [
        ...names.characters.map((name) => ({ type: "character" as const, name })),
        ...names.scenes.map((name) => ({ type: "scene" as const, name })),
        ...names.props.map((name) => ({ type: "prop" as const, name })),
      ]
        .filter(({ type, name }) => !projectAssetRef(projectData, type, name)?.sheetPath)
        .map(({ name }) => name);
    },
    [projectData],
  );

  const costByShot = useMemo(() => {
    const map = new Map<string, CostBreakdown>();
    for (const ep of costData?.episodes ?? []) {
      for (const segment of ep.segments) {
        map.set(segment.segment_id, segment.estimate.video);
      }
    }
    return map;
  }, [costData]);

  const target = projectData?.episode_target_duration ?? 90;
  const totalDuration = scenes.reduce((sum, scene) => sum + (Number(scene.duration_seconds) || 0), 0);
  const doneVideos = scenes.filter((scene) => Boolean(scene.generated_assets?.video_clip)).length;
  const assetCount =
    Object.keys(projectData?.characters ?? {}).length +
    Object.keys(projectData?.scenes ?? {}).length +
    Object.keys(projectData?.props ?? {}).length;
  const percent = Math.min(100, Math.round((totalDuration / Math.max(1, target)) * 100));
  const remaining = target - totalDuration;
  const pending = scenes.filter((scene) => !scene.generated_assets?.video_clip);
  const pendingWithPrompt = pending.filter((scene) => generationPromptOf(scene).length > 0);

  const pendingCost = useMemo(() => {
    const total: Record<string, number> = {};
    for (const scene of pendingWithPrompt) addCost(total, costByShot.get(scene.scene_id));
    return total;
  }, [pendingWithPrompt, costByShot]);
  const pendingCostText = Object.keys(pendingCost).length ? formatCost(pendingCost) : null;

  const episodeTitle =
    script?.title?.trim() ||
    projectData?.episodes?.find((entry) => entry.episode === episode)?.title?.trim() ||
    t("custom_default_episode_title", { episode });

  const aspectRatio =
    typeof projectData?.aspect_ratio === "string" ? projectData.aspect_ratio : "9:16";

  // 自定义创作走参考图模式（r2v 桶）：优先用服务端实际解析到的模型，取不到时回退项目配置。
  const videoModelLabel =
    capabilities.resolvedVideoBackend ||
    projectData?.video_provider_r2v?.trim() ||
    projectData?.video_backend?.trim() ||
    t("custom_model_follow");

  /** 单镜字段保存：PATCH 剧本后刷新项目，失败时由调用方在正文里标记未保存。 */
  const saveScene = useCallback(
    async (sceneId: string, patch: Record<string, unknown>): Promise<boolean> => {
      if (!scriptFile) return false;
      setSavingScene(true);
      try {
        await API.updateScene(projectName, sceneId, scriptFile, patch);
        const ok = await onRefreshProject();
        return ok !== false;
      } catch (error) {
        pushToast(t("custom_save_failed", { message: errMsg(error) }), "error");
        return false;
      } finally {
        setSavingScene(false);
      }
    },
    [onRefreshProject, projectName, pushToast, scriptFile, t],
  );

  const runStructure = useCallback(
    async (work: () => Promise<void>) => {
      if (structureBusy) return;
      setStructureBusy(true);
      try {
        await work();
      } catch (error) {
        pushToast(errMsg(error), "error");
      } finally {
        setStructureBusy(false);
      }
    },
    [pushToast, structureBusy],
  );

  const addShot = useCallback(async () => {
    if (!scriptFile) return;
    await runStructure(async () => {
      const result = await API.insertScriptItem(projectName, scriptFile);
      const inserted = result.item && "scene_id" in result.item ? result.item : null;
      // 空白分镜默认 8 秒，但视频模型未必支持；建好后先落到离 8 秒最近的档位，
      // 避免用户点生成时才在 worker 里撞 assert_duration_supported。
      if (
        inserted &&
        durationOptions?.length &&
        !durationOptions.includes(inserted.duration_seconds)
      ) {
        await API.updateScene(projectName, inserted.scene_id, scriptFile, {
          duration_seconds: closestDuration(inserted.duration_seconds || 8, durationOptions),
        });
      }
      await onRefreshProject();
      if (inserted) setSelectedShotId(inserted.scene_id);
    });
  }, [durationOptions, onRefreshProject, projectName, runStructure, scriptFile]);

  const duplicateShot = useCallback(
    async (scene: DramaScene) => {
      if (!scriptFile) return;
      await runStructure(async () => {
        const result = await API.insertScriptItem(projectName, scriptFile, { afterId: scene.scene_id });
        const newId = result.item && "scene_id" in result.item ? result.item.scene_id : null;
        if (newId) {
          await API.updateScene(projectName, newId, scriptFile, {
            title: scene.title ?? "",
            shot_size: scene.shot_size ?? "",
            camera_motion: scene.camera_motion ?? "",
            duration_seconds: durationOptions?.length
              ? closestDuration(scene.duration_seconds, durationOptions)
              : scene.duration_seconds,
            image_prompt: imagePromptText(scene) || undefined,
            characters_in_scene: scene.characters_in_scene ?? [],
            scenes: scene.scenes ?? [],
            props: scene.props ?? [],
          });
        }
        await onRefreshProject();
        if (newId) setSelectedShotId(newId);
      });
    },
    [durationOptions, onRefreshProject, projectName, runStructure, scriptFile],
  );

  const moveShot = useCallback(
    async (scene: DramaScene, direction: "up" | "down") => {
      if (!scriptFile) return;
      const index = scenes.findIndex((item) => item.scene_id === scene.scene_id);
      if (index < 0) return;
      const afterId =
        direction === "up"
          ? index >= 2
            ? scenes[index - 2].scene_id
            : null
          : index + 1 < scenes.length
            ? scenes[index + 1].scene_id
            : null;
      if (direction === "down" && index >= scenes.length - 1) return;
      await runStructure(async () => {
        await API.moveScriptItem(projectName, scriptFile, scene.scene_id, afterId);
        await onRefreshProject();
      });
    },
    [onRefreshProject, projectName, runStructure, scenes, scriptFile],
  );

  const confirmDelete = useCallback(async () => {
    const sceneId = deleteTarget;
    if (!sceneId || !scriptFile) return;
    if (scenes.length <= 1) {
      pushToast(t("custom_at_least_one_shot"), "info");
      setDeleteTarget(null);
      return;
    }
    const index = scenes.findIndex((scene) => scene.scene_id === sceneId);
    const nextSelection = scenes[index - 1]?.scene_id ?? scenes[index + 1]?.scene_id ?? null;
    await runStructure(async () => {
      await API.removeScriptItem(projectName, sceneId, scriptFile);
      await onRefreshProject();
      setSelectedShotId(nextSelection);
    });
    setDeleteTarget(null);
  }, [deleteTarget, onRefreshProject, projectName, pushToast, runStructure, scenes, scriptFile, t]);

  const generateForShot = useCallback(
    async (scene: DramaScene, durationSeconds?: number) => {
      const hasStoryboard = Boolean(scene.generated_assets?.storyboard_image);
      const prompt = hasStoryboard ? imagePromptText(scene).trim() : customImagePrompt(scene).trim();
      if (!prompt) {
        setSelectedShotId(scene.scene_id);
        pushToast(t(hasStoryboard ? "custom_prompt_required" : "custom_image_prompt_required"), "warning");
        return;
      }
      const missingSheets = missingAssetSheetsOf(scene);
      if (missingSheets.length) {
        pushToast(t("custom_missing_asset_sheets", { names: missingSheets.join("、") }), "warning");
        return;
      }
      const duration = durationSeconds ?? scene.duration_seconds;
      if (hasStoryboard) {
        if (videoBlockedReason) {
          pushToast(videoBlockedReason, "warning");
          return;
        }
        if (durationOptions?.length && !durationOptions.includes(duration)) {
          pushToast(
            t("custom_unsupported_duration", { seconds: duration, options: durationOptions.join(" / ") }),
            "warning",
          );
          return;
        }
        const timeline = videoPromptTimelineSeconds(prompt);
        const timelineDuration = timeline !== null ? Math.ceil(timeline) : null;
        if (timelineDuration !== null && timelineDuration !== duration) {
          pushToast(
            t("custom_timeline_mismatch_generate", { timeline: timelineDuration, duration }),
            "warning",
          );
          return;
        }
      }
      try {
        if (hasStoryboard) {
          await enqueueVideo(projectName, scene.scene_id, scriptFile ?? "", duration);
        } else {
          await enqueueStoryboard(projectName, scene.scene_id, prompt, scriptFile ?? "");
        }
      } catch (error) {
        pushToast(t("custom_generate_failed", { message: errMsg(error) }), "error");
      }
    },
    [durationOptions, missingAssetSheetsOf, projectName, pushToast, scriptFile, t, videoBlockedReason],
  );

  const generateStoryboard = useCallback(
    async (scene: DramaScene, imagePrompt?: string) => {
      const prompt = (imagePrompt ?? customImagePrompt(scene)).trim();
      if (!prompt) {
        pushToast(t("custom_image_prompt_required"), "warning");
        return;
      }
      const missingSheets = missingAssetSheetsOf(scene);
      if (missingSheets.length) {
        pushToast(t("custom_missing_asset_sheets", { names: missingSheets.join("、") }), "warning");
        return;
      }
      try {
        await enqueueStoryboard(projectName, scene.scene_id, prompt, scriptFile ?? "");
      } catch (error) {
        pushToast(t("custom_generate_failed", { message: errMsg(error) }), "error");
      }
    },
    [missingAssetSheetsOf, projectName, pushToast, scriptFile, t],
  );

  const useLastCell = useCallback(
    async (file: File, nextId: string) => {
      if (!scriptFile) return;
      await API.uploadShotMedia(projectName, scriptFile, nextId, "storyboard", file);
      await onRefreshProject();
      setSelectedShotId(nextId);
    },
    [onRefreshProject, projectName, scriptFile],
  );

  const uploadStoryboard = useCallback(
    async (scene: DramaScene, file: File) => {
      if (!scriptFile) return;
      try {
        await API.uploadShotMedia(projectName, scriptFile, scene.scene_id, "storyboard", file);
        await onRefreshProject();
      } catch (error) {
        pushToast(t("custom_upload_failed", { message: errMsg(error) }), "error");
      }
    },
    [onRefreshProject, projectName, pushToast, scriptFile, t],
  );

  const generateAll = useCallback(async () => {
    let submitted = 0;
    const failures: string[] = [];
    for (const scene of pendingWithPrompt) {
      try {
        if (scene.generated_assets?.storyboard_image) {
          await enqueueVideo(projectName, scene.scene_id, scriptFile ?? "", scene.duration_seconds);
        } else {
          await enqueueStoryboard(
            projectName,
            scene.scene_id,
            customImagePrompt(scene).trim(),
            scriptFile ?? "",
          );
        }
        submitted += 1;
      } catch (error) {
        failures.push(`${scene.scene_id}: ${errMsg(error)}`);
      }
    }
    if (submitted) pushToast(t("custom_generate_all_submitted", { count: submitted }), "success");
    if (failures.length) pushToast(t("custom_generate_all_failed", { message: failures[0] }), "error");
  }, [pendingWithPrompt, projectName, pushToast, scriptFile, t]);

  const openGenerateAll = () => {
    if (capabilities.loading) {
      pushToast(t("custom_capabilities_loading"), "info");
      return;
    }
    const missingPrompt = pending.find((scene) => !generationPromptOf(scene));
    if (missingPrompt) {
      setSelectedShotId(missingPrompt.scene_id);
      pushToast(
        t(
          missingPrompt.generated_assets?.storyboard_image
            ? "custom_batch_missing_prompt"
            : "custom_batch_missing_image_prompt",
          { id: missingPrompt.scene_id },
        ),
        "warning",
      );
      return;
    }
    for (const scene of pending) {
      const missingSheets = missingAssetSheetsOf(scene);
      if (missingSheets.length) {
        setSelectedShotId(scene.scene_id);
        pushToast(
          t("custom_batch_missing_sheet", { id: scene.scene_id, names: missingSheets.join("、") }),
          "warning",
        );
        return;
      }
      if (
        scene.generated_assets?.storyboard_image &&
        durationOptions?.length &&
        !durationOptions.includes(scene.duration_seconds)
      ) {
        setSelectedShotId(scene.scene_id);
        pushToast(
          t("custom_batch_unsupported_duration", {
            id: scene.scene_id,
            seconds: scene.duration_seconds,
            options: durationOptions.join(" / "),
          }),
          "warning",
        );
        return;
      }
      if (scene.generated_assets?.storyboard_image) {
        const timeline = videoPromptTimelineSeconds(imagePromptText(scene));
        const timelineDuration = timeline !== null ? Math.ceil(timeline) : null;
        if (timelineDuration !== null && timelineDuration !== scene.duration_seconds) {
          setSelectedShotId(scene.scene_id);
          pushToast(
            t("custom_batch_timeline_mismatch", {
              id: scene.scene_id,
              timeline: timelineDuration,
              duration: scene.duration_seconds,
            }),
            "warning",
          );
          return;
        }
      }
    }
    if (videoBlockedReason) {
      pushToast(videoBlockedReason, "warning");
      return;
    }
    if (!pending.length) return;
    setGenerateAllOpen(true);
  };

  const updateTarget = async (value: number) => {
    try {
      await API.updateProject(projectName, { episode_target_duration: value });
      await onRefreshProject();
    } catch (error) {
      pushToast(t("custom_save_failed", { message: errMsg(error) }), "error");
    }
  };

  const openAsset = (type: AssetType, name: string) => setEditor({ type, name });

  const generateAsset = useCallback(
    async (type: AssetType, name: string) => {
      try {
        if (type === "character") await enqueueCharacter(projectName, name);
        else if (type === "scene") await enqueueScene(projectName, name);
        else await enqueueProp(projectName, name);
      } catch (error) {
        pushToast(errMsg(error), "error");
      }
    },
    [projectName, pushToast],
  );

  const createAsset = useCallback(
    async (type: AssetType, name: string, generate: boolean) => {
      await onRefreshProject();
      if (generate) await generateAsset(type, name);
      pushToast(t("custom_asset_created", { name }), "success");
    },
    [generateAsset, onRefreshProject, pushToast, t],
  );

  const usageOf = (type: AssetType, name: string) =>
    scenes.filter((scene) => {
      if (type === "character") return (scene.characters_in_scene ?? []).includes(name);
      if (type === "scene") return (scene.scenes ?? []).includes(name);
      return (scene.props ?? []).includes(name);
    }).length;

  const editorAssets =
    editor === null
      ? {}
      : editor.type === "character"
        ? (projectData?.characters ?? {})
        : editor.type === "scene"
          ? (projectData?.scenes ?? {})
          : (projectData?.props ?? {});

  const targetOptions = Array.from(new Set([60, 90, 120, target])).sort((left, right) => left - right);

  if (!script || script.content_mode !== "drama") {
    return (
      <div className="flex h-full items-center justify-center text-sm text-muted-foreground">
        {t("custom_script_missing")}
      </div>
    );
  }

  return (
    <div className="flex h-full min-h-0 flex-col overflow-hidden">
      <header className="shrink-0 border-b border-border/60 bg-card/30 px-4 py-3">
        <div className="flex flex-wrap items-start gap-3">
          <div className="min-w-0 flex-1">
            <div className="flex flex-wrap items-center gap-2">
              <h1 className="truncate text-xl font-semibold text-foreground">{episodeTitle}</h1>
              <span className="inline-flex items-center gap-1 rounded-full border border-primary/40 bg-primary/10 px-2 py-0.5 text-xs font-medium text-primary">
                <PenLine aria-hidden className="size-3" />
                {t("creation_mode_custom")}
              </span>
            </div>
            <div className="mt-1 flex flex-wrap items-center gap-1.5 text-xs text-muted-foreground">
              <span>{t("custom_shot_count", { count: scenes.length })}</span>
              <span aria-hidden>·</span>
              <span>{t("custom_seconds", { value: totalDuration })}</span>
              <span aria-hidden>·</span>
              <span>{t("custom_asset_count", { count: assetCount })}</span>
              <span aria-hidden>·</span>
              <span>
                {t("custom_videos_done", { done: doneVideos, total: scenes.length })}
              </span>
            </div>
          </div>
          <div className="flex flex-wrap items-center gap-2">
            <label className="flex items-center gap-1.5 text-xs text-muted-foreground">
              {t("custom_target_duration")}
              <select
                value={target}
                onChange={(event) => void updateTarget(Number(event.target.value))}
                className="h-8 rounded-lg border border-input bg-transparent px-2 text-sm text-foreground outline-none focus-visible:border-ring focus-visible:ring-3 focus-visible:ring-ring/50"
              >
                {targetOptions.map((value) => (
                  <option key={value} value={value}>
                    {t("custom_seconds", { value })}
                  </option>
                ))}
              </select>
            </label>
            <Button size="sm" variant="outline" onClick={() => setLocation(episodeEditViewPath(episode))}>
              <Scissors aria-hidden data-icon="inline-start" />
              {t("custom_edit_film")}
            </Button>
            <Button size="sm" variant="outline" onClick={() => setLocation(episodeEditViewPath(episode))}>
              <Play aria-hidden data-icon="inline-start" />
              {t("custom_preview_film")}
            </Button>
            <Button
              size="sm"
              variant={pending.length ? "default" : "outline"}
              onClick={openGenerateAll}
              disabled={structureBusy || !pending.length}
            >
              {pending.length ? <Sparkles aria-hidden data-icon="inline-start" /> : <CheckCircle2 aria-hidden data-icon="inline-start" />}
              {pending.length
                ? pendingCostText
                  ? t("custom_generate_all_cost", { cost: pendingCostText })
                  : t("custom_generate_all")
                : t("custom_all_videos_ready")}
            </Button>
          </div>
        </div>
        <div className="mt-3">
          <div className="flex items-center justify-between text-xs text-muted-foreground">
            <span>{t("custom_duration_progress")}</span>
            <b className="num font-medium text-subtle-foreground">
              {t("custom_duration_value", { duration: totalDuration, target })}
            </b>
          </div>
          <div className="mt-1 h-1.5 overflow-hidden rounded-full bg-muted">
            <div
              className="h-full w-(--custom-progress) rounded-full bg-primary transition-all"
              style={{ "--custom-progress": `${percent}%` } as CSSProperties}
            />
          </div>
          <p className="mt-1 text-xs text-muted-foreground">
            {remaining > 0
              ? t("custom_duration_remaining", { remaining })
              : t("custom_duration_exceeded", { over: Math.abs(remaining) })}
          </p>
        </div>
      </header>

      <CustomAssetStrip
        projectName={projectName}
        project={projectData}
        collapsed={assetsCollapsed}
        onToggle={() => setAssetsCollapsed((value) => !value)}
        generatingNames={generatingNames}
        onOpenAsset={openAsset}
        onDeleteAsset={(type, name) => setDeleteAsset({ type, name })}
        onNewAsset={() => setNewAssetOpen(true)}
        usageOf={usageOf}
      />

      <div className="flex min-h-0 flex-1">
        <CustomShotRail
          projectName={projectName}
          scenes={scenes}
          selectedId={selected?.scene_id ?? null}
          onSelect={setSelectedShotId}
          onAdd={() => void addShot()}
          adding={structureBusy}
          videoBusy={videoBusy}
          storyboardBusy={storyboardBusy}
          aspectRatio={aspectRatio}
        />
        {selected ? (
          <CustomShotDetail
            key={selected.scene_id}
            projectName={projectName}
            episode={episode}
            project={projectData}
            scriptFile={scriptFile ?? ""}
            scene={selected}
            index={scenes.findIndex((scene) => scene.scene_id === selected.scene_id)}
            total={scenes.length}
            aspectRatio={aspectRatio}
            videoBusy={videoBusy.has(selected.scene_id)}
            storyboardBusy={storyboardBusy.has(selected.scene_id)}
            saving={savingScene || structureBusy}
            cost={costByShot.get(selected.scene_id)}
            videoModelLabel={videoModelLabel}
            durationOptions={durationOptions}
            videoBlockedReason={videoBlockedReason}
            onSave={(patch) => saveScene(selected.scene_id, patch)}
            onPrev={() => {
              const index = scenes.findIndex((scene) => scene.scene_id === selected.scene_id);
              if (index > 0) setSelectedShotId(scenes[index - 1].scene_id);
            }}
            onNext={() => {
              const index = scenes.findIndex((scene) => scene.scene_id === selected.scene_id);
              if (index >= 0 && index < scenes.length - 1) setSelectedShotId(scenes[index + 1].scene_id);
            }}
            onMoveUp={() => void moveShot(selected, "up")}
            onMoveDown={() => void moveShot(selected, "down")}
            onDuplicate={() => void duplicateShot(selected)}
            onDelete={() => setDeleteTarget(selected.scene_id)}
            onPickAssets={() => setPickerOpen(true)}
            onOpenAsset={openAsset}
            onGenerateVideo={(durationSeconds) => void generateForShot(selected, durationSeconds)}
            onGenerateStoryboard={(imagePrompt) => void generateStoryboard(selected, imagePrompt)}
            onUploadStoryboard={(file) => uploadStoryboard(selected, file)}
            onRestoreVideo={onRefreshProject}
            nextShotId={nextShotId}
            onUseLastCell={useLastCell}
          />
        ) : (
          <div className="flex min-w-0 flex-1 flex-col items-center justify-center gap-3 bg-background text-sm text-muted-foreground">
            <Clapperboard aria-hidden className="size-8" />
            <p>{t("custom_no_shots")}</p>
            <Button onClick={() => void addShot()} disabled={structureBusy}>
              <Plus aria-hidden data-icon="inline-start" />
              {t("custom_add_shot")}
            </Button>
          </div>
        )}
      </div>

      <NewAssetDialog
        open={newAssetOpen}
        onOpenChange={setNewAssetOpen}
        projectName={projectName}
        onCreated={createAsset}
      />

      <ProjectAssetDeleteDialog
        open={deleteAsset !== null}
        onOpenChange={(open) => {
          if (!open) setDeleteAsset(null);
        }}
        projectName={projectName}
        assetType={deleteAsset?.type ?? "character"}
        name={deleteAsset?.name ?? ""}
        busy={assetDeleting || structureBusy}
        onDeletingChange={setAssetDeleting}
      />

      <AssetPickerDialog
        open={pickerOpen}
        onOpenChange={setPickerOpen}
        project={projectData}
        value={{
          characters: selected?.characters_in_scene ?? [],
          scenes: selected?.scenes ?? [],
          props: selected?.props ?? [],
        }}
        onConfirm={(next) => {
          if (!selected) return;
          void saveScene(selected.scene_id, {
            characters_in_scene: next.characters,
            scenes: next.scenes,
            props: next.props,
          });
        }}
      />

      <GenerateAllDialog
        open={generateAllOpen}
        onOpenChange={setGenerateAllOpen}
        scenes={pendingWithPrompt}
        cost={pendingCost}
        onConfirm={generateAll}
      />

      <AlertDialog open={deleteTarget !== null} onOpenChange={(open) => !open && setDeleteTarget(null)}>
        <AlertDialogContent>
          <AlertDialogHeader>
            <AlertDialogTitle>{t("custom_delete_title")}</AlertDialogTitle>
            <AlertDialogDescription>{t("custom_delete_desc")}</AlertDialogDescription>
          </AlertDialogHeader>
          <AlertDialogBody />
          <AlertDialogFooter>
            <AlertDialogCancel disabled={structureBusy}>{t("common:cancel")}</AlertDialogCancel>
            <AlertDialogAction variant="destructive" disabled={structureBusy} onClick={() => void confirmDelete()}>
              {structureBusy ? <Loader2 aria-hidden className="animate-spin" /> : null}
              {t("custom_delete_confirm")}
            </AlertDialogAction>
          </AlertDialogFooter>
        </AlertDialogContent>
      </AlertDialog>

      {editor ? (
        <AssetEditorSheet
          projectName={projectName}
          assetType={editor.type}
          assets={editorAssets}
          name={editor.name}
          onNameChange={(name) => {
            if (name === null) setEditor(null);
            else setEditor({ type: editor.type, name });
          }}
          order={Object.keys(editorAssets)}
          statusByName={editorStatus}
          generatingNames={generatingNames[editor.type]}
          readOnly={false}
          onGenerate={(name) => void generateAsset(editor.type, name)}
        />
      ) : null}
    </div>
  );
}
