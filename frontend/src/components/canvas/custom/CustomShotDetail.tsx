import { useMemo, useRef, useState } from "react";
import { useTranslation } from "react-i18next";
import {
  ArrowDown,
  ArrowLeft,
  ArrowRight,
  ArrowUp,
  Copy,
  History,
  Image as ImageIcon,
  Layers,
  Loader2,
  PenLine,
  Play,
  Plus,
  Sparkles,
  Trash2,
  Upload,
  Video,
  X,
  ZoomIn,
} from "lucide-react";
import { cn } from "cn";
import { API } from "@/api";
import { Button } from "@/components/ui/button";
import {
  Dialog,
  DialogBody,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { MentionTextarea } from "@/components/shared/mentions/MentionTextarea";
import { ReviewPanel } from "@/components/canvas/timeline/ReviewPanel";
import { VersionTimeMachine } from "@/components/canvas/timeline/VersionTimeMachine";
import { buildMentionCandidates, SHOT_MENTION_KINDS } from "@/components/shared/mentions/mention-candidates";
import { useAppStore } from "@/stores/app-store";
import { useProjectsStore } from "@/stores/projects-store";
import type { CostBreakdown, DramaScene, ProjectData } from "@/types";
import { errMsg } from "@/utils/async";
import { formatCost } from "@/utils/cost-format";
import { buildMentionLookup } from "@/utils/reference-mentions";
import {
  CUSTOM_CAMERA_MOTIONS,
  CUSTOM_SHOT_SIZES,
  imagePromptText,
  projectAssetRef,
  sceneAssetNames,
  videoPromptTimelineSeconds,
  type CustomAssetRef,
} from "./custom-shots";

type AssetType = CustomAssetRef["type"];

const TYPE_LABEL_KEY: Record<AssetType, string> = {
  character: "custom_asset_type_character",
  scene: "custom_asset_type_scene",
  prop: "custom_asset_type_prop",
};

interface ShotDraft {
  title: string;
  shotSize: string;
  cameraMotion: string;
  duration: number;
  /** 手写提示词：视频用完整时间线，画面自动取第一段作为单帧提示词。 */
  prompt: string;
}

function draftOf(scene: DramaScene): ShotDraft {
  return {
    title: scene.title ?? "",
    shotSize: scene.shot_size ?? "",
    cameraMotion: scene.camera_motion ?? "",
    duration: Number(scene.duration_seconds) || 4,
    prompt: imagePromptText(scene),
  };
}

export interface CustomShotDetailProps {
  projectName: string;
  /** 当前集号；分镜提示词评测按集读取已保存的提示词。 */
  episode: number;
  project: ProjectData | null | undefined;
  /** 当前剧集剧本文件名；提示词预览接口需要它。 */
  scriptFile: string;
  scene: DramaScene;
  index: number;
  total: number;
  aspectRatio: string;
  /** 本镜有视频 / 分镜图任务在跑。 */
  videoBusy: boolean;
  storyboardBusy: boolean;
  saving?: boolean;
  cost?: CostBreakdown;
  videoModelLabel?: string;
  /** 当前视频模型支持的时长档位；null/空数组表示未知或由端点固定。 */
  durationOptions?: number[] | null;
  /** 视频模型不可用 / 未配置参考图能力时的原因；非空时禁用视频生成。 */
  videoBlockedReason?: string | null;
  onSave: (patch: Record<string, unknown>) => Promise<boolean>;
  onPrev: () => void;
  onNext: () => void;
  onMoveUp: () => void;
  onMoveDown: () => void;
  onDuplicate: () => void;
  onDelete: () => void;
  onPickAssets: () => void;
  onOpenAsset: (type: AssetType, name: string) => void;
  onGenerateVideo: (durationSeconds: number) => void;
  onGenerateStoryboard: (imagePrompt: string) => void;
  onUploadStoryboard: (file: File) => Promise<void>;
  /** 版本恢复后的项目刷新（状态写入已由版本接口完成）。 */
  onRestoreVideo?: () => Promise<unknown> | void;
  /** 下一镜 ID；用于把当前联系表的最后一格作为下一镜的画面。 */
  nextShotId?: string | null;
  onUseLastCell?: (file: File, nextShotId: string) => Promise<void> | void;
}

function SaveHint({ state }: { state: "idle" | "saving" | "saved" | "error" }) {
  const { t } = useTranslation("dashboard");
  if (state === "idle") return null;
  return (
    <span
      className={cn(
        "inline-flex items-center gap-1 text-xs",
        state === "error" ? "text-destructive" : "text-muted-foreground",
      )}
    >
      {state === "saving" ? <Loader2 aria-hidden className="size-3 animate-spin" /> : <span className="size-1.5 rounded-full bg-good" />}
      {state === "saving"
        ? t("custom_saving")
        : state === "saved"
          ? t("custom_saved")
          : t("custom_save_failed_short")}
    </span>
  );
}

/** 从联系表裁出右下角最后一格，作为下一镜的画面。 */
async function cropLastCell(url: string, rows: number, cols: number): Promise<File> {
  const response = await fetch(url);
  if (!response.ok) throw new Error(`HTTP ${response.status}`);
  const bitmap = await createImageBitmap(await response.blob());
  const cellWidth = Math.floor(bitmap.width / cols);
  const cellHeight = Math.floor(bitmap.height / rows);
  const canvas = document.createElement("canvas");
  canvas.width = cellWidth;
  canvas.height = cellHeight;
  const context = canvas.getContext("2d");
  if (!context) throw new Error("canvas unavailable");
  context.drawImage(
    bitmap,
    (cols - 1) * cellWidth,
    (rows - 1) * cellHeight,
    cellWidth,
    cellHeight,
    0,
    0,
    cellWidth,
    cellHeight,
  );
  const blob = await new Promise<Blob | null>((resolve) => canvas.toBlob(resolve, "image/png"));
  if (!blob) throw new Error("canvas export failed");
  return new File([blob], "last_cell.png", { type: "image/png" });
}

/** 右侧单镜详情：固定头部 + 独立滚动正文 + 固定生成条。 */
export function CustomShotDetail({
  projectName,
  episode,
  project,
  scriptFile,
  scene,
  index,
  total,
  aspectRatio,
  videoBusy,
  storyboardBusy,
  saving,
  cost,
  videoModelLabel,
  durationOptions,
  videoBlockedReason,
  onSave,
  onPrev,
  onNext,
  onMoveUp,
  onMoveDown,
  onDuplicate,
  onDelete,
  onPickAssets,
  onOpenAsset,
  onGenerateVideo,
  onGenerateStoryboard,
  onUploadStoryboard,
  onRestoreVideo,
  nextShotId,
  onUseLastCell,
}: CustomShotDetailProps) {
  const { t } = useTranslation("dashboard");
  const pushToast = useAppStore((state) => state.pushToast);
  const fingerprints = useProjectsStore((state) => state.assetFingerprints);
  const [draft, setDraft] = useState<ShotDraft>(() => draftOf(scene));
  const [saveState, setSaveState] = useState<"idle" | "saving" | "saved" | "error">("idle");
  const [uploading, setUploading] = useState(false);
  const [restoringVideo, setRestoringVideo] = useState(false);
  const [gridLayout, setGridLayout] = useState(4);
  const [usingLastCell, setUsingLastCell] = useState(false);
  const [previewOpen, setPreviewOpen] = useState(false);
  const [storyboardPreviewOpen, setStoryboardPreviewOpen] = useState(false);
  const [preview, setPreview] = useState<{ text: string | null; unavailable: string | null; warnings: string[] } | null>(null);
  const [previewLoading, setPreviewLoading] = useState(false);
  const [previewError, setPreviewError] = useState<string | null>(null);
  const fileRef = useRef<HTMLInputElement>(null);
  const refs = sceneAssetNames(scene);

  // 外部更新（Agent、恢复脚本等）改了提示词时，若用户没有编辑草稿，就把草稿同步过来；
  // 避免页面继续展示旧提示词并在下一次保存时把它写回去。
  const scenePromptText = imagePromptText(scene);
  const [lastScenePrompt, setLastScenePrompt] = useState(scenePromptText);
  if (scenePromptText !== lastScenePrompt) {
    setLastScenePrompt(scenePromptText);
    if (draft.prompt.trim() === lastScenePrompt.trim()) {
      setDraft((current) => ({ ...current, prompt: scenePromptText }));
    }
  }

  const commit = async (patch: Record<string, unknown>) => {
    if (!Object.keys(patch).length) return true;
    setSaveState("saving");
    const ok = await onSave(patch);
    setSaveState(ok ? "saved" : "error");
    return ok;
  };

  const saveTextField = (field: keyof ShotDraft, value: string) => {
    setDraft((current) => ({ ...current, [field]: value }));
  };

  const commitText = async (field: "title" | "prompt"): Promise<boolean> => {
    const value = draft[field].trim();
    if (field === "prompt" && !value) return false;
    if (value === (field === "title" ? (scene.title ?? "") : imagePromptText(scene)).trim()) return true;
    // 剧本字段名是 image_prompt，草稿里叫 prompt；不要直接把草稿键名当接口字段发出去。
    return commit({ [field === "prompt" ? "image_prompt" : "title"]: value });
  };

  const flushDuration = async (): Promise<boolean> => {
    if (draft.duration === scene.duration_seconds) return true;
    return commit({ duration_seconds: draft.duration });
  };

  /** 生成分镜画面：直接使用完整手写提示词。 */
  const generateStoryboard = async () => {
    if (!promptReady || busy || storyboardBlockedReason) return;
    if (!(await commitText("prompt"))) return;
    if (!(await flushDuration())) return;
    onGenerateStoryboard(draft.prompt.trim());
  };

  /** 生成视频：需要视频提示词；画风与画面提示词不影响这次入队。 */
  const generateVideo = async () => {
    if (!promptReady || busy || videoBlocked) return;
    if (timelineMismatch) {
      pushToast(
        t("custom_timeline_mismatch_generate", {
          timeline: timelineDuration,
          duration: draft.duration,
        }),
        "warning",
      );
      return;
    }
    if (!(await commitText("prompt"))) return;
    if (!(await flushDuration())) return;
    onGenerateVideo(draft.duration);
  };

  /** 把联系表最后一格裁出来，作为下一镜的画面。 */
  const handleUseLastCell = async () => {
    if (!storyboardUrl || !onUseLastCell) return;
    if (!nextShotId) {
      pushToast(t("custom_last_cell_no_next"), "warning");
      return;
    }
    setUsingLastCell(true);
    try {
      const file = await cropLastCell(storyboardUrl, gridLayout, gridLayout);
      await onUseLastCell(file, nextShotId);
      pushToast(t("custom_last_cell_done", { id: nextShotId }), "success");
    } catch (error) {
      pushToast(t("custom_last_cell_failed", { message: errMsg(error) }), "error");
    } finally {
      setUsingLastCell(false);
    }
  };

  /** 新视频可能因生成期间提示词/时长变化被归档成历史版本；这里一键切到最新版。 */
  const activateLatestVideo = async () => {
    if (!onRestoreVideo || restoringVideo || busy) return;
    setRestoringVideo(true);
    try {
      const data = await API.getVersions(projectName, "videos", scene.scene_id);
      const latest = Math.max(0, ...data.versions.map((item) => item.version));
      if (!latest || latest <= data.current_version) {
        pushToast(t("custom_video_already_latest"), "info");
        return;
      }
      await API.restoreVersion(projectName, "videos", scene.scene_id, latest);
      await onRestoreVideo();
      pushToast(t("custom_video_switched_latest", { version: latest }), "success");
    } catch (error) {
      pushToast(errMsg(error), "error");
    } finally {
      setRestoringVideo(false);
    }
  };

  /** 读取执行期同一渲染出口的最终文本，让用户看到真正会发给视频模型的提示词。 */
  const openPromptPreview = async () => {
    if (!scriptFile) return;
    setPreviewOpen(true);
    setPreviewLoading(true);
    setPreviewError(null);
    setPreview(null);
    try {
      const result = await API.previewScriptItemPrompts(projectName, scene.scene_id, scriptFile, {});
      setPreview(result.video);
    } catch (error) {
      setPreviewError(errMsg(error));
    } finally {
      setPreviewLoading(false);
    }
  };

  const removeAsset = (type: AssetType, name: string) => {
    void commit({
      characters_in_scene: type === "character" ? refs.characters.filter((item) => item !== name) : refs.characters,
      scenes: type === "scene" ? refs.scenes.filter((item) => item !== name) : refs.scenes,
      props: type === "prop" ? refs.props.filter((item) => item !== name) : refs.props,
    });
  };

  const lookup = useMemo(() => buildMentionLookup(project), [project]);
  const candidates = useMemo(
    () => buildMentionCandidates(project, refs),
    [project, refs],
  );
  const imageRefs = useMemo(
    () =>
      [
        ...refs.characters.map((name) => projectAssetRef(project, "character", name)),
        ...refs.scenes.map((name) => projectAssetRef(project, "scene", name)),
        ...refs.props.map((name) => projectAssetRef(project, "prop", name)),
      ].filter((asset): asset is CustomAssetRef => asset !== null),
    [project, refs],
  );

  const generated = scene.generated_assets;
  const storyboard = generated?.storyboard_image ?? null;
  const video = generated?.video_clip ?? null;
  const poster = generated?.video_thumbnail ?? storyboard;
  const fileUrl = (path: string | null | undefined, width?: 160 | 320 | 640) =>
    path ? API.getFileUrl(projectName, path, fingerprints[path] ?? null, width ? { width } : undefined) : null;
  const storyboardUrl = fileUrl(storyboard);
  const posterUrl = fileUrl(poster);
  const videoUrl = fileUrl(video);
  const busy = videoBusy || storyboardBusy;
  const promptReady = draft.prompt.trim().length > 0;
  const supportedDurations = durationOptions && durationOptions.length > 0 ? durationOptions : null;
  const durationInvalid = Boolean(supportedDurations && !supportedDurations.includes(draft.duration));
  const timelineSeconds = videoPromptTimelineSeconds(draft.prompt);
  const timelineDuration = timelineSeconds !== null ? Math.ceil(timelineSeconds) : null;
  const timelineMismatch = timelineDuration !== null && timelineDuration !== draft.duration;
  const timelineDurationSupported =
    timelineDuration === null || !supportedDurations || supportedDurations.includes(timelineDuration);
  const missingAssetSheets = imageRefs.filter((asset) => !asset.sheetPath).map((asset) => asset.name);
  const assetsReady = missingAssetSheets.length === 0;
  const storyboardBlockedReason = assetsReady
    ? null
    : t("custom_missing_asset_sheets", { names: missingAssetSheets.join("、") });
  const videoBlocked =
    videoBlockedReason ||
    storyboardBlockedReason ||
    (durationInvalid && supportedDurations
      ? t("custom_unsupported_duration", {
          seconds: draft.duration,
          options: supportedDurations.join(" / "),
        })
      : null);

  const upload = async (file: File) => {
    if (uploading) return;
    setUploading(true);
    try {
      await onUploadStoryboard(file);
    } finally {
      setUploading(false);
      if (fileRef.current) fileRef.current.value = "";
    }
  };

  return (
    <section className="flex min-w-0 flex-1 flex-col bg-background" aria-label={`${scene.scene_id} 详情`}>
      {/* 固定头部 */}
      <header className="flex shrink-0 flex-wrap items-center gap-2 border-b border-border/60 px-4 py-2.5">
        <span className="num rounded-md bg-primary/15 px-1.5 py-0.5 text-xs font-medium text-primary">
          {scene.scene_id}
        </span>
        <span className="inline-flex items-center gap-1 rounded-md border border-border/60 px-1.5 py-0.5 text-xs text-subtle-foreground">
          <ImageIcon aria-hidden className="size-3" />
          {t("custom_asset_chip", { count: refs.characters.length + refs.scenes.length + refs.props.length })}
        </span>
        <span
          className={cn(
            "inline-flex items-center gap-1 rounded-md border px-1.5 py-0.5 text-xs",
            promptReady
              ? "border-good/40 bg-good/10 text-good"
              : "border-border/60 text-subtle-foreground",
          )}
        >
          <PenLine aria-hidden className="size-3" />
          {promptReady ? t("custom_prompt_written") : t("custom_prompt_pending")}
        </span>
        <span className="inline-flex items-center gap-1 rounded-md border border-border/60 px-1.5 py-0.5 text-xs text-subtle-foreground">
          <Layers aria-hidden className="size-3" />
          {t("custom_reference_chip", { count: imageRefs.length })}
        </span>
        <span
          className={cn(
            "inline-flex items-center gap-1 rounded-md border px-1.5 py-0.5 text-xs",
            video
              ? "border-good/40 bg-good/10 text-good"
              : busy
                ? "border-primary/40 bg-primary/10 text-primary"
                : "border-border/60 text-subtle-foreground",
          )}
        >
          <Video aria-hidden className="size-3" />
          {video
            ? t("custom_video_ready")
            : busy
              ? t("custom_generating")
              : t("custom_video_pending")}
        </span>
        <span className="flex-1" />
        <span className="num text-xs text-muted-foreground">
          {index + 1} / {total}
        </span>
        <Button size="icon-xs" variant="ghost" onClick={onPrev} disabled={index <= 0} aria-label={t("custom_prev_shot")}>
          <ArrowLeft aria-hidden />
        </Button>
        <Button
          size="icon-xs"
          variant="ghost"
          onClick={onNext}
          disabled={index >= total - 1}
          aria-label={t("custom_next_shot")}
        >
          <ArrowRight aria-hidden />
        </Button>
        <span aria-hidden className="mx-1 h-4 w-px bg-border" />
        <Button size="icon-xs" variant="ghost" onClick={onMoveUp} disabled={index <= 0} aria-label={t("custom_move_up")}>
          <ArrowUp aria-hidden />
        </Button>
        <Button
          size="icon-xs"
          variant="ghost"
          onClick={onMoveDown}
          disabled={index >= total - 1}
          aria-label={t("custom_move_down")}
        >
          <ArrowDown aria-hidden />
        </Button>
        <Button size="icon-xs" variant="ghost" onClick={onDuplicate} aria-label={t("custom_duplicate_shot")}>
          <Copy aria-hidden />
        </Button>
        <Button size="icon-xs" variant="ghost" onClick={onDelete} aria-label={t("custom_delete_shot")}>
          <Trash2 aria-hidden />
        </Button>
      </header>

      {/* 独立滚动正文 */}
      <div className="relative min-h-0 flex-1 overflow-y-auto px-4 py-4">
        <div className="flex flex-col gap-5">
          <section className="flex flex-col gap-3">
            <div className="flex flex-wrap items-end gap-3">
              <label className="flex min-w-0 flex-[1_1_18rem] flex-col gap-1 text-xs">
                <span className="text-subtle-foreground">{t("custom_title_label")}</span>
                <input
                  value={draft.title}
                  onChange={(event) => saveTextField("title", event.target.value)}
                  onBlur={() => void commitText("title")}
                  placeholder={t("custom_title_placeholder")}
                  className="h-8 rounded-lg border border-input bg-transparent px-2.5 text-sm text-foreground outline-none focus-visible:border-ring focus-visible:ring-3 focus-visible:ring-ring/50"
                />
              </label>
              <label className="flex flex-col gap-1 text-xs">
                <span className="text-subtle-foreground">{t("custom_shot_size")}</span>
                <select
                  value={draft.shotSize}
                  onChange={(event) => {
                    const value = event.target.value;
                    setDraft((current) => ({ ...current, shotSize: value }));
                    void commit({ shot_size: value });
                  }}
                  className="h-8 rounded-lg border border-input bg-transparent px-2 text-sm text-foreground outline-none focus-visible:border-ring focus-visible:ring-3 focus-visible:ring-ring/50"
                >
                  <option value="">{t("custom_unspecified")}</option>
                  {CUSTOM_SHOT_SIZES.map((value) => (
                    <option key={value} value={value}>
                      {t(`custom_shot_size_${value}`)}
                    </option>
                  ))}
                </select>
              </label>
              <label className="flex flex-col gap-1 text-xs">
                <span className="text-subtle-foreground">{t("custom_camera_motion")}</span>
                <select
                  value={draft.cameraMotion}
                  onChange={(event) => {
                    const value = event.target.value;
                    setDraft((current) => ({ ...current, cameraMotion: value }));
                    void commit({ camera_motion: value });
                  }}
                  className="h-8 rounded-lg border border-input bg-transparent px-2 text-sm text-foreground outline-none focus-visible:border-ring focus-visible:ring-3 focus-visible:ring-ring/50"
                >
                  <option value="">{t("custom_unspecified")}</option>
                  {CUSTOM_CAMERA_MOTIONS.map((value) => (
                    <option key={value} value={value}>
                      {t(`custom_camera_motion_${value}`)}
                    </option>
                  ))}
                </select>
              </label>
              <label className="flex flex-col gap-1 text-xs">
                <span className="text-subtle-foreground">{t("custom_duration_label")}</span>
                <span className="flex items-center gap-1">
                  {supportedDurations ? (
                    <select
                      value={String(draft.duration)}
                      onChange={(event) => {
                        const value = Number(event.target.value);
                        setDraft((current) => ({ ...current, duration: value }));
                        void commit({ duration_seconds: value });
                      }}
                      className="num h-8 rounded-lg border border-input bg-transparent px-2 text-sm text-foreground outline-none focus-visible:border-ring focus-visible:ring-3 focus-visible:ring-ring/50"
                    >
                      {durationInvalid ? (
                        <option value={draft.duration} disabled>
                          {draft.duration}
                        </option>
                      ) : null}
                      {supportedDurations.map((value) => (
                        <option key={value} value={value}>
                          {value}
                        </option>
                      ))}
                    </select>
                  ) : (
                    <input
                      type="number"
                      min={1}
                      max={60}
                      value={draft.duration}
                      onChange={(event) => {
                        const value = Math.max(1, Math.min(60, Number(event.target.value) || 1));
                        setDraft((current) => ({ ...current, duration: value }));
                      }}
                      onBlur={() => {
                        if (draft.duration !== scene.duration_seconds) void commit({ duration_seconds: draft.duration });
                      }}
                      className="num h-8 w-16 rounded-lg border border-input bg-transparent px-2 text-sm text-foreground outline-none focus-visible:border-ring focus-visible:ring-3 focus-visible:ring-ring/50"
                    />
                  )}
                  <span className="text-muted-foreground">{t("custom_seconds_unit")}</span>
                </span>
              </label>
            </div>
            {durationInvalid && supportedDurations ? (
              <p className="text-xs text-warn">
                {t("custom_duration_unsupported_hint", { options: supportedDurations.join(" / ") })}
              </p>
            ) : null}
            {timelineMismatch ? (
              <div className="flex flex-wrap items-center gap-2 text-xs text-warn">
                <span>
                  {t("custom_timeline_mismatch", {
                    timeline: timelineDuration,
                    duration: draft.duration,
                  })}
                </span>
                {timelineDurationSupported ? (
                  <Button
                    size="xs"
                    variant="outline"
                    onClick={() => {
                      setDraft((current) => ({ ...current, duration: timelineDuration }));
                      void commit({ duration_seconds: timelineDuration });
                    }}
                  >
                    {t("custom_use_timeline_duration", { seconds: timelineDuration })}
                  </Button>
                ) : null}
              </div>
            ) : null}
          </section>

          <section className="flex flex-col gap-2">
            <div className="flex items-center gap-2">
              <ImageIcon aria-hidden className="size-3.5 text-muted-foreground" />
              <h2 className="text-sm font-medium text-foreground">{t("custom_assets_section")}</h2>
              <span className="text-xs text-muted-foreground">{t("custom_asset_ref_count", { count: imageRefs.length })}</span>
              <span className="flex-1" />
              <Button size="xs" variant="outline" onClick={onPickAssets}>
                <Plus aria-hidden data-icon="inline-start" />
                {t("custom_reference_assets")}
              </Button>
            </div>
            <div className="flex flex-wrap gap-1.5">
              {imageRefs.length === 0 ? (
                <span className="text-xs text-muted-foreground">{t("custom_no_assets")}</span>
              ) : (
                imageRefs.map((asset) => {
                  const thumb = fileUrl(asset.sheetPath, 160);
                  return (
                    <span
                      key={`${asset.type}:${asset.name}`}
                      className="inline-flex items-center gap-1.5 rounded-md border border-border/60 bg-card/50 py-0.5 pl-0.5 pr-1"
                    >
                      <button
                        type="button"
                        onClick={() => onOpenAsset(asset.type, asset.name)}
                        className="flex items-center gap-1.5 text-xs text-foreground"
                      >
                        <span className="flex size-6 items-center justify-center overflow-hidden rounded-sm bg-muted">
                          {thumb ? <img src={thumb} alt="" className="size-full object-cover" /> : null}
                        </span>
                        <span className="max-w-32 truncate">{asset.name}</span>
                        <span className="text-xs text-muted-foreground">{t(TYPE_LABEL_KEY[asset.type])}</span>
                      </button>
                      <button
                        type="button"
                        onClick={() => removeAsset(asset.type, asset.name)}
                        aria-label={t("custom_remove_asset", { name: asset.name })}
                        className="text-muted-foreground hover:text-foreground"
                      >
                        <X aria-hidden className="size-3" />
                      </button>
                    </span>
                  );
                })
              )}
            </div>
            {missingAssetSheets.length ? (
              <p className="text-xs text-warn">
                {t("custom_missing_asset_sheets", { names: missingAssetSheets.join("、") })}
              </p>
            ) : null}
          </section>

          <section className="flex flex-col gap-2">
            <div className="flex items-center gap-2">
              <PenLine aria-hidden className="size-3.5 text-muted-foreground" />
              <h2 className="text-sm font-medium text-foreground">{t("custom_prompt_section")}</h2>
              <span className="text-xs text-muted-foreground">{t("custom_prompt_manual")}</span>
              <span className="flex-1" />
              <span className="num text-xs text-muted-foreground">{draft.prompt.length} / 800</span>
            </div>
            <div onBlur={() => void commitText("prompt")}>
              <MentionTextarea
                ariaLabel={t("custom_prompt_section")}
                value={draft.prompt}
                onChange={(next) => saveTextField("prompt", next)}
                lookup={lookup}
                candidates={candidates}
                kinds={SHOT_MENTION_KINDS}
                projectName={projectName}
                placeholder={t("custom_prompt_placeholder")}
                maxLength={800}
                className="min-h-36"
              />
            </div>
            <div className="flex items-center gap-2 text-xs text-muted-foreground">
              <span>{t("custom_prompt_hint")}</span>
              <span className="flex-1" />
              <SaveHint state={saveState} />
            </div>
            {scenePromptText.trim() ? (
              <>
                <span className="text-xs text-muted-foreground">{t("custom_prompt_review_hint")}</span>
                <ReviewPanel
                  kind="storyboard"
                  projectName={projectName}
                  episode={episode}
                  shotId={scene.scene_id}
                  revision={scenePromptText}
                />
              </>
            ) : null}
          </section>

          <section className="flex flex-col gap-2">
            <div className="flex items-center gap-2">
              <Layers aria-hidden className="size-3.5 text-muted-foreground" />
              <h2 className="text-sm font-medium text-foreground">{t("custom_reference_section")}</h2>
              <span className="flex-1" />
              <input
                ref={fileRef}
                type="file"
                accept="image/*"
                className="hidden"
                onChange={(event) => {
                  const file = event.target.files?.[0];
                  if (file) void upload(file);
                }}
              />
              <Button
                size="xs"
                variant="outline"
                onClick={() => void generateStoryboard()}
                disabled={!promptReady || busy || uploading || !assetsReady}
                title={!promptReady ? t("custom_prompt_required") : (storyboardBlockedReason ?? undefined)}
              >
                {storyboardBusy ? (
                  <Loader2 aria-hidden className="animate-spin" data-icon="inline-start" />
                ) : (
                  <Sparkles aria-hidden data-icon="inline-start" />
                )}
                {storyboardBusy
                  ? t("custom_generating")
                  : storyboard
                    ? t("custom_regenerate_frame")
                    : t("custom_generate_frame_from_prompt")}
              </Button>
              <Button size="xs" variant="outline" onClick={() => fileRef.current?.click()} disabled={uploading}>
                {uploading ? <Loader2 aria-hidden className="animate-spin" data-icon="inline-start" /> : <Upload aria-hidden data-icon="inline-start" />}
                {t("custom_upload")}
              </Button>
            </div>
            <div className="flex flex-wrap gap-2">
              {imageRefs.map((asset) => {
                const thumb = fileUrl(asset.sheetPath, 320);
                return (
                  <button
                    key={`ref-${asset.type}:${asset.name}`}
                    type="button"
                    onClick={() => onOpenAsset(asset.type, asset.name)}
                    className="relative h-20 w-20 overflow-hidden rounded-md border border-border/60 bg-muted"
                    title={asset.name}
                  >
                    {thumb ? <img src={thumb} alt="" className="size-full object-cover" /> : null}
                  </button>
                );
              })}
              <button
                type="button"
                onClick={() => fileRef.current?.click()}
                className="flex h-20 w-20 flex-col items-center justify-center gap-1 rounded-md border border-dashed border-border/70 text-xs text-muted-foreground hover:border-primary/40 hover:text-foreground"
              >
                <Upload aria-hidden className="size-4" />
                {t("custom_upload")}
              </button>
              {storyboardUrl ? (
                <button
                  type="button"
                  onClick={() => setStoryboardPreviewOpen(true)}
                  className="group relative h-20 w-20 overflow-hidden rounded-md border border-primary/30"
                  title={t("custom_preview_storyboard")}
                  aria-label={t("custom_preview_storyboard")}
                >
                  <img src={storyboardUrl} alt="" className="size-full object-cover" />
                  <span className="absolute right-1 top-1 rounded bg-background/80 p-0.5 text-foreground opacity-0 transition-opacity group-hover:opacity-100 group-focus-within:opacity-100">
                    <ZoomIn aria-hidden className="size-3" />
                  </span>
                  <span className="absolute inset-x-0 bottom-0 bg-background/75 py-0.5 text-center text-xs text-foreground">
                    {t("custom_storyboard_image")}
                  </span>
                </button>
              ) : storyboardBusy ? (
                <span className="flex h-20 w-20 flex-col items-center justify-center gap-1 rounded-md border border-primary/30 bg-primary/10 text-xs text-primary">
                  <Loader2 aria-hidden className="size-4 animate-spin" />
                  {t("custom_generating")}
                </span>
              ) : null}
            </div>
            <p className="text-xs text-muted-foreground">{t("custom_reference_hint")}</p>
            <div className="flex flex-wrap items-center gap-2 text-xs text-muted-foreground">
              <span>{t("custom_contact_sheet_layout")}</span>
              <select
                value={gridLayout}
                onChange={(event) => setGridLayout(Number(event.target.value))}
                className="h-7 rounded-md border border-input bg-transparent px-1.5 text-xs text-foreground outline-none focus-visible:border-ring focus-visible:ring-3 focus-visible:ring-ring/50"
                aria-label={t("custom_contact_sheet_layout")}
              >
                {[2, 3, 4].map((value) => (
                  <option key={value} value={value}>
                    {value}×{value}
                  </option>
                ))}
              </select>
              <Button
                size="xs"
                variant="outline"
                onClick={() => void handleUseLastCell()}
                disabled={!storyboardUrl || !nextShotId || usingLastCell || busy}
              >
                {usingLastCell ? (
                  <Loader2 aria-hidden className="animate-spin" data-icon="inline-start" />
                ) : (
                  <ImageIcon aria-hidden data-icon="inline-start" />
                )}
                {usingLastCell ? t("custom_generating") : t("custom_use_last_cell")}
              </Button>
              {!nextShotId ? (
                <span className="text-xs text-muted-foreground">{t("custom_last_cell_no_next")}</span>
              ) : null}
            </div>
          </section>

          <section className="flex flex-col gap-2">
            <div className="flex items-center gap-2">
              <Video aria-hidden className="size-3.5 text-muted-foreground" />
              <h2 className="text-sm font-medium text-foreground">{t("custom_video_section")}</h2>
              <span className="text-xs text-muted-foreground">
                {video ? t("custom_video_plays") : t("custom_video_not_generated")}
              </span>
              <span className="flex-1" />
              {onRestoreVideo ? (
                <VersionTimeMachine
                  projectName={projectName}
                  resourceType="videos"
                  resourceId={scene.scene_id}
                  onRestore={onRestoreVideo}
                  busy={busy || !!saving || restoringVideo}
                  onRestoringChange={setRestoringVideo}
                  checkBusy={() => busy || !!saving}
                  iconOnly
                />
              ) : null}
              <Button size="xs" variant="ghost" onClick={() => void openPromptPreview()} disabled={!scriptFile}>
                <PenLine aria-hidden data-icon="inline-start" />
                {t("custom_view_video_prompt")}
              </Button>
            </div>
            <div className="overflow-hidden rounded-lg border border-border/60 bg-black/40">
              {videoUrl ? (
                // eslint-disable-next-line jsx-a11y/media-has-caption -- 生成画面暂无字幕源，成片字幕在剪辑时间线叠加
                <video src={videoUrl} poster={posterUrl ?? undefined} controls preload="metadata" playsInline className="aspect-video w-full" />
              ) : (
                <div className="relative flex aspect-video w-full flex-col items-center justify-center gap-1">
                  {posterUrl ? (
                    <img src={posterUrl} alt="" className="absolute inset-0 size-full object-cover" />
                  ) : null}
                  <span className="absolute inset-0 bg-background/60" aria-hidden />
                  <Video aria-hidden className="relative size-6 text-muted-foreground" />
                  <b className="relative text-sm text-foreground">{t("custom_no_video")}</b>
                  <span className="relative max-w-md px-4 text-center text-xs text-muted-foreground">
                    {t("custom_no_video_hint")}
                  </span>
                  {busy ? (
                    <span className="relative mt-1 inline-flex items-center gap-1 rounded-full bg-primary/15 px-2 py-0.5 text-xs text-primary">
                      <Loader2 aria-hidden className="size-3 animate-spin" />
                      {t("custom_generating")}
                    </span>
                  ) : null}
                </div>
              )}
            </div>
            <div className="flex flex-wrap items-center gap-2 text-xs text-muted-foreground">
              <span>
                {t("custom_model")}{" "}
                <b className="font-medium text-subtle-foreground">{videoModelLabel || t("custom_model_follow")}</b>
              </span>
              <span aria-hidden>·</span>
              <span>
                {t("custom_duration_label")} <b className="font-medium text-subtle-foreground">{draft.duration}s</b>
              </span>
              <span aria-hidden>·</span>
              <span>
                {t("custom_aspect")} <b className="font-medium text-subtle-foreground">{aspectRatio}</b>
              </span>
              <span aria-hidden>·</span>
              <span>
                {t("custom_cost")} <b className="font-medium text-subtle-foreground">{formatCost(cost)}</b>
              </span>
              <span className="flex-1" />
              {onRestoreVideo ? (
                <Button
                  size="xs"
                  variant="outline"
                  onClick={() => void activateLatestVideo()}
                  disabled={restoringVideo || busy}
                >
                  <History aria-hidden data-icon="inline-start" />
                  {restoringVideo ? t("custom_generating") : t("custom_use_latest_video")}
                </Button>
              ) : null}
            </div>
          </section>
        </div>
      </div>

      {/* 固定生成条 */}
      <footer className="flex shrink-0 flex-wrap items-center gap-2 border-t border-border/60 bg-card/40 px-4 py-2.5">
        <span className="inline-flex items-center gap-1 text-xs text-subtle-foreground">
          {video ? (
            <>
              <span className="size-1.5 rounded-full bg-good" />
              {t("custom_video_generated_seconds", { seconds: scene.duration_seconds })}
            </>
          ) : busy ? (
            <>
              <Loader2 aria-hidden className="size-3 animate-spin" />
              {t("custom_generating")}
            </>
          ) : (
            <>
              <span className="size-1.5 rounded-full bg-warn" />
              {t("custom_video_none")}
            </>
          )}
        </span>
        {storyboard ? (
          !promptReady ? (
            <span className="text-xs text-warn">{t("custom_prompt_required")}</span>
          ) : videoBlocked ? (
            <span className="max-w-[30rem] truncate text-xs text-warn" title={videoBlocked}>
              {videoBlocked}
            </span>
          ) : null
        ) : !promptReady ? (
          <span className="text-xs text-warn">{t("custom_prompt_required")}</span>
        ) : storyboardBlockedReason ? (
          <span className="max-w-[30rem] truncate text-xs text-warn">{storyboardBlockedReason}</span>
        ) : null}
        <span className="flex-1" />
        <Button size="sm" variant="outline" onClick={onPickAssets} disabled={!!saving}>
          <ImageIcon aria-hidden data-icon="inline-start" />
          {t("custom_change_assets")}
        </Button>
        {storyboard ? (
          <Button
            size="sm"
            onClick={() => void generateVideo()}
            disabled={!promptReady || busy || !!saving || Boolean(videoBlocked)}
            title={!promptReady ? t("custom_prompt_required") : (videoBlocked ?? undefined)}
          >
            {busy ? <Loader2 aria-hidden className="animate-spin" data-icon="inline-start" /> : <Play aria-hidden data-icon="inline-start" />}
            {busy
              ? t("custom_generating")
              : video
                ? t("custom_regenerate_video")
                : t("custom_generate_video")}
          </Button>
        ) : (
          <Button
            size="sm"
            onClick={() => void generateStoryboard()}
            disabled={!promptReady || busy || !!saving || !assetsReady}
            title={!promptReady ? t("custom_prompt_required") : (storyboardBlockedReason ?? undefined)}
          >
            {busy ? <Loader2 aria-hidden className="animate-spin" data-icon="inline-start" /> : <Sparkles aria-hidden data-icon="inline-start" />}
            {busy ? t("custom_generating") : t("custom_generate_storyboard")}
          </Button>
        )}
      </footer>

      <Dialog
        open={storyboardPreviewOpen && Boolean(storyboardUrl)}
        onOpenChange={setStoryboardPreviewOpen}
      >
        <DialogContent size="viewer">
          <DialogHeader>
            <DialogTitle>{t("custom_storyboard_image")}</DialogTitle>
          </DialogHeader>
          <DialogBody>
            {storyboardUrl ? <img src={storyboardUrl} alt="" className="size-full object-contain" /> : null}
          </DialogBody>
        </DialogContent>
      </Dialog>

      <Dialog open={previewOpen} onOpenChange={setPreviewOpen}>
        <DialogContent size="lg">
          <DialogHeader>
            <DialogTitle>{t("custom_video_prompt_title")}</DialogTitle>
            <DialogDescription>{t("custom_video_prompt_note")}</DialogDescription>
          </DialogHeader>
          <DialogBody>
            {previewLoading ? (
              <div className="flex items-center gap-2 text-sm text-muted-foreground">
                <Loader2 aria-hidden className="size-4 animate-spin" />
                {t("custom_generating")}
              </div>
            ) : previewError ? (
              <p role="alert" className="text-sm text-destructive">
                {t("custom_video_prompt_failed", { message: previewError })}
              </p>
            ) : preview?.text ? (
              <pre className="relative max-h-[60vh] overflow-auto whitespace-pre-wrap break-words rounded-md border border-border/60 bg-muted/30 p-3 font-mono text-xs leading-relaxed text-foreground">
                {preview.text}
              </pre>
            ) : (
              <p className="text-sm text-muted-foreground">{preview?.unavailable ?? t("custom_video_prompt_empty")}</p>
            )}
            {preview?.warnings?.length ? (
              <ul className="mt-3 flex flex-col gap-1 text-xs text-warn">
                {preview.warnings.map((warning) => (
                  <li key={warning}>{warning}</li>
                ))}
              </ul>
            ) : null}
            <p className="mt-3 text-xs text-muted-foreground">
              {t("custom_model")}：<b className="font-medium text-subtle-foreground">{videoModelLabel || t("custom_model_follow")}</b>
            </p>
          </DialogBody>
        </DialogContent>
      </Dialog>
    </section>
  );
}
