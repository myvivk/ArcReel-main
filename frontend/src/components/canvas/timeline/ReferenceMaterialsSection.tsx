import { useCallback, useEffect, useId, useRef, useState } from "react";
import { useTranslation } from "react-i18next";
import { ArrowRight, Check, ChevronDown, Copy, History, ImagePlus, Images, Loader2, Settings2, Sparkles, X } from "lucide-react";
import { enqueueStoryboard } from "@/actions/generation";
import { API, type FileUrlWidth } from "@/api";
import {
  AlertDialog,
  AlertDialogAction,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
} from "@/components/ui/alert-dialog";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Dialog, DialogBody, DialogContent, DialogHeader, DialogTitle } from "@/components/ui/dialog";
import { DropdownMenu, DropdownMenuContent, DropdownMenuItem, DropdownMenuTrigger } from "@/components/ui/dropdown-menu";
import { Popover, PopoverContent, PopoverTitle, PopoverTrigger } from "@/components/ui/popover";
import type { ImagePrompt } from "@/types";
import type { ShotGridLayout, ShotGridPlan, ShotGridVersion } from "@/types/shot-grid";
import { useProjectsStore } from "@/stores/projects-store";
import { useAppStore } from "@/stores/app-store";
import { isResourceBusy, useTasksStore } from "@/stores/tasks-store";
import { useShotGridDialogStore } from "@/stores/shot-grid-dialog-store";
import { isStructuredImagePrompt } from "@/utils/prompt-shape";
import { ShotGridDialogHost } from "./ShotGridDialog";
import { refreshAfterWrite } from "@/components/canvas/shared/refreshAfterWrite";
import { errMsg } from "@/utils/async";

interface ReferenceMaterialsSectionProps {
  projectName: string;
  scriptFile?: string;
  episode?: number;
  shotId: string;
  /** 当前分镜的完整动态提示词；自定义生图按整段 image_prompt 提交。 */
  imagePrompt?: ImagePrompt | string | null;
  /** 自定义生图产物（generated_assets.storyboard_image）；与宫格产物分开显示。 */
  storyboardImagePath?: string | null;
  /** 当前分镜图是否取自已确认的 K 帧宫格；false 时自定义生图是当前审阅素材。 */
  usesGrid?: boolean;
  aspectRatio?: "9:16" | "16:9";
  readOnly?: boolean;
  disabled?: boolean;
  saveFirst?: boolean;
  beforeGenerate: () => Promise<boolean>;
  onPlanChange: (plan: ShotGridPlan | null) => void;
  onBusyChange: (busy: boolean) => void;
  /** 确认状态切换后项目快照刷新失败时置真：视频提示词入口要等刷新成功再放行。 */
  onNeedsRefreshChange?: (needsRefresh: boolean) => void;
}

const GRID_COLUMNS: Record<number, string> = { 2: "grid-cols-2", 3: "grid-cols-3" };
const LAYOUTS: Record<ShotGridLayout, [rows: number, cols: number]> = {
  "2x2": [2, 2],
  "2x3": [2, 3],
  "3x3": [3, 3],
};
const TERMINAL_TASK_STATUSES = new Set(["completed", "succeeded", "failed", "cancelled"]);

export function ReferenceMaterialsSection({
  projectName, scriptFile, episode, shotId, imagePrompt, storyboardImagePath, usesGrid = false,
  aspectRatio = "9:16", readOnly, disabled,
  saveFirst, beforeGenerate, onPlanChange, onBusyChange, onNeedsRefreshChange,
}: ReferenceMaterialsSectionProps) {
  const { t } = useTranslation("dashboard");
  const titleId = useId();
  const fingerprints = useProjectsStore((state) => state.assetFingerprints);
  const revision = useProjectsStore((state) => state.projectSnapshotRevisions[projectName] ?? 0);
  useTasksStore((state) => state.tasks);
  useTasksStore((state) => state.optimisticActive);
  const scopeKey = `${projectName}:${scriptFile}:${shotId}`;
  const [reloadKey, setReloadKey] = useState(0);
  const [result, setResult] = useState<{ key: string; plan: ShotGridPlan | null; error: string | null }>({
    key: "", plan: null, error: null,
  });
  const [submitting, setSubmitting] = useState(false);
  const [customSubmitting, setCustomSubmitting] = useState(false);
  const [needsRefresh, setNeedsRefresh] = useState(false);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const [previewCell, setPreviewCell] = useState<ShotGridPlan["cells"][number] | null>(null);
  const [previewCopied, setPreviewCopied] = useState(false);
  const [regenerateRequest, setRegenerateRequest] = useState<{ layout?: ShotGridLayout } | null>(null);
  const [versions, setVersions] = useState<ShotGridVersion[]>([]);
  const [fallbackPlan, setFallbackPlan] = useState<ShotGridPlan | null>(null);
  /** 正在就地预览的历史宫格版本；为空时显示当前版本。 */
  const [previewPlan, setPreviewPlan] = useState<ShotGridPlan | null>(null);
  const [versionOpen, setVersionOpen] = useState(false);
  const operation = useRef<AbortController | null>(null);
  const loading = useRef<AbortController | null>(null);
  const plan = result.key === scopeKey ? result.plan : null;
  const error = result.key === scopeKey ? result.error : null;
  const resourceBusy = isResourceBusy("shot_grid", projectName, plan?.id ?? shotId);
  const busy = submitting || resourceBusy || plan?.status === "generating";

  useEffect(() => () => operation.current?.abort(), [scopeKey]);

  const updatePlan = useCallback((next: ShotGridPlan | null) => {
    setResult({ key: scopeKey, plan: next, error: null });
    onPlanChange(next);
  }, [scopeKey, onPlanChange]);

  useEffect(() => useShotGridDialogStore.subscribe((state, previous) => {
    if (previous.request && !state.request) setReloadKey((value) => value + 1);
  }), []);

  useEffect(() => {
    if (!scriptFile) return;
    const controller = new AbortController();
    loading.current?.abort();
    loading.current = controller;
    let timer: number | undefined;
    const load = async () => {
      try {
        let next = await API.getShotGrid(projectName, scriptFile, shotId, { signal: controller.signal });
        if (controller.signal.aborted) return;
        if (next?.status === "generating" && next.task_id) {
          const task = await API.getShotGridTask(projectName, next.task_id, { signal: controller.signal });
          if (controller.signal.aborted) return;
          if (TERMINAL_TASK_STATUSES.has(task.status)) {
            next = await API.getShotGrid(projectName, scriptFile, shotId, { signal: controller.signal });
            if (controller.signal.aborted) return;
            if (next?.status === "generating" && ["failed", "cancelled"].includes(task.status)) {
              next = { ...next, status: "failed", error_message: task.error_message || t("shot_materials_failed") };
            }
          }
        }
        updatePlan(next);
        if (next?.status === "generating") timer = window.setTimeout(() => void load(), 1500);
      } catch (cause) {
        if (controller.signal.aborted) return;
        setResult((previous) => ({
          key: scopeKey, plan: previous.key === scopeKey ? previous.plan : null, error: errMsg(cause),
        }));
        timer = window.setTimeout(() => void load(), 3000);
      }
    };
    void load();
    return () => {
      controller.abort();
      window.clearTimeout(timer);
    };
  }, [projectName, scriptFile, shotId, scopeKey, revision, reloadKey, updatePlan, t]);

  useEffect(() => {
    if (!scriptFile) return;
    const controller = new AbortController();
    void API.listShotGridVersions(projectName, scriptFile, shotId, { signal: controller.signal })
      .then((next) => {
        if (!controller.signal.aborted) setVersions(next);
      })
      .catch(() => {
        if (!controller.signal.aborted) setVersions([]);
      });
    return () => controller.abort();
  }, [projectName, scriptFile, shotId, reloadKey, plan?.id, plan?.status]);

  useEffect(() => {
    if (!plan || (plan.status !== "generating" && plan.status !== "failed")) {
      setFallbackPlan(null);
      return;
    }
    const candidate =
      versions.find((version) => version.status === "confirmed" && version.id !== plan.id) ??
      versions.find((version) => version.status === "confirmed");
    if (!candidate) {
      setFallbackPlan(null);
      return;
    }
    const controller = new AbortController();
    void API.getShotGridById(projectName, candidate.id, { signal: controller.signal })
      .then((next) => {
        if (!controller.signal.aborted) setFallbackPlan(next);
      })
      .catch(() => {
        if (!controller.signal.aborted) setFallbackPlan(null);
      });
    return () => controller.abort();
  }, [projectName, plan?.id, plan?.status, versions]);

  useEffect(() => {
    onBusyChange(busy);
    return () => onBusyChange(false);
  }, [busy, onBusyChange]);

  useEffect(() => {
    onNeedsRefreshChange?.(needsRefresh);
  }, [needsRefresh, onNeedsRefreshChange]);

  const generate = async (layout?: ShotGridLayout) => {
    if (!scriptFile || episode === undefined || readOnly || disabled || busy) return;
    if (saveFirst && !(await beforeGenerate())) return;
    if (isResourceBusy("shot_grid", projectName, plan?.id ?? shotId)) return;
    if (plan?.status === "confirmed") {
      setRegenerateRequest({ layout });
      return;
    }
    useShotGridDialogStore.getState().open({
      projectName,
      scriptFile,
      episode,
      shotId,
      plan,
      layout,
    });
  };

  const configure = async () => {
    if (!scriptFile || episode === undefined || readOnly || disabled || busy) return;
    // 已确认的宫格先确认「会作废 K 帧」，确认后仍进配置弹窗：直接使用当前分镜提示词，规格锁定。
    if (plan?.status === "confirmed") {
      void generate();
      return;
    }
    if (saveFirst && !(await beforeGenerate())) return;
    useShotGridDialogStore.getState().open({
      projectName,
      scriptFile,
      episode,
      shotId,
      plan,
    });
  };

  const customPromptText =
    typeof imagePrompt === "string"
      ? imagePrompt.trim()
      : isStructuredImagePrompt(imagePrompt)
        ? imagePrompt.scene.trim()
        : "";

  /** 自定义模式生图：完整 image_prompt 原样提交，不改写成单帧。 */
  const customGenerate = async () => {
    if (!scriptFile || episode === undefined || readOnly || disabled || busy || customSubmitting) return;
    if (!customPromptText) {
      useAppStore.getState().pushToast(t("custom_image_prompt_required"), "warning");
      return;
    }
    if (saveFirst && !(await beforeGenerate())) return;
    const prompt = typeof imagePrompt === "string"
      ? imagePrompt
      : (imagePrompt as unknown as Record<string, unknown>);
    setCustomSubmitting(true);
    try {
      await enqueueStoryboard(projectName, shotId, prompt, scriptFile);
    } catch (cause) {
      useAppStore.getState().pushToast(t("generate_storyboard_failed", { message: errMsg(cause) }), "error");
    } finally {
      setCustomSubmitting(false);
    }
  };

  const confirmRegenerate = () => {
    const request = regenerateRequest;
    if (!request || !scriptFile || episode === undefined) return;
    setRegenerateRequest(null);
    useShotGridDialogStore.getState().open({
      projectName,
      scriptFile,
      episode,
      shotId,
      plan,
      allowConfirmedRegenerate: true,
    });
  };

  const confirmMaterials = async () => {
    if (!plan || readOnly || disabled || busy || isResourceBusy("shot_grid", projectName, plan.id)) return;
    const controller = new AbortController();
    operation.current?.abort();
    operation.current = controller;
    setSubmitting(true);
    try {
      const response = await API.confirmShotGrid(projectName, plan.id);
      if (controller.signal.aborted) return;
      loading.current?.abort();
      updatePlan(response.grid);
      setReloadKey((value) => value + 1);
      setNeedsRefresh(true);
      if (await refreshAfterWrite(projectName, t) === "success" && !controller.signal.aborted) {
        setNeedsRefresh(false);
      }
    } catch (cause) {
      if (!controller.signal.aborted) setResult({ key: scopeKey, plan, error: errMsg(cause) });
    } finally {
      if (!controller.signal.aborted) setSubmitting(false);
    }
  };

  const unconfirmMaterials = async () => {
    if (!plan || readOnly || disabled || busy || isResourceBusy("shot_grid", projectName, plan.id)) return;
    const controller = new AbortController();
    operation.current?.abort();
    operation.current = controller;
    setSubmitting(true);
    try {
      const response = await API.unconfirmShotGrid(projectName, plan.id);
      if (controller.signal.aborted) return;
      loading.current?.abort();
      updatePlan(response.grid);
      setReloadKey((value) => value + 1);
      setNeedsRefresh(true);
      if (await refreshAfterWrite(projectName, t) === "success" && !controller.signal.aborted) {
        setNeedsRefresh(false);
      }
    } catch (cause) {
      if (!controller.signal.aborted) setResult({ key: scopeKey, plan, error: errMsg(cause) });
    } finally {
      if (!controller.signal.aborted) setSubmitting(false);
    }
  };

  /** 历史宫格版本就地预览：选中的是当前记录就回到当前。 */
  const selectVersion = async (version: ShotGridVersion) => {
    if (version.id === plan?.id) {
      setPreviewPlan(null);
      return;
    }
    try {
      setPreviewPlan(await API.getShotGridById(projectName, version.id));
    } catch {
      // 读不到这一版时保持当前显示，不改预览
    }
  };

  const retryRefresh = async () => {
    if (submitting) return;
    setSubmitting(true);
    try {
      if (await refreshAfterWrite(projectName, t) === "success") {
        setNeedsRefresh(false);
        setReloadKey((value) => value + 1);
      }
    } finally {
      setSubmitting(false);
    }
  };

  const copyPreviewPrompt = async () => {
    if (!previewCell?.prompt) return;
    try {
      await navigator.clipboard.writeText(previewCell.prompt);
      setPreviewCopied(true);
      window.setTimeout(() => setPreviewCopied(false), 1500);
    } catch {
      // 剪贴板不可用时保持按钮原状，不打断预览。
    }
  };
  const imageUrl = (path: string, width: FileUrlWidth = 1280) =>
    API.getFileUrl(projectName, path, fingerprints[path] ?? null, { width });
  // 预览历史版本时，下面的宫格区域改用那一版的规格与画面。
  const shownPlan = previewPlan ?? plan;
  // 宫格与自定义生图是两个产物：路径落在当前宫格里时不再重复展示。
  const gridPaths = new Set(
    [shownPlan?.composite_path, ...(shownPlan?.cells ?? []).map((cell) => cell.image_path)]
      .filter((path): path is string => Boolean(path)),
  );
  const customStoryboardPath = storyboardImagePath && !gridPaths.has(storyboardImagePath)
    ? storyboardImagePath
    : null;
  // 审阅区只展示当前这一份产物：只要这一镜有可用的宫格记录（已确认或待确认），就优先展示
  // K 帧——视频只消费已确认 K 帧，自定义生图不替代它。没有宫格记录时才展示自定义生图。
  const hasGridPlan = Boolean(plan && plan.bound !== false);
  const gridIsCurrent = usesGrid || hasGridPlan || !customStoryboardPath;
  const customIsCurrent = !gridIsCurrent && Boolean(customStoryboardPath);
  // 宫格记录没有版本号，按时间正序编号，和视频的 v1/v2 保持一致。
  const orderedVersions = [...versions].sort((a, b) => (a.updated_at ?? "").localeCompare(b.updated_at ?? ""));
  const versionNumber = (id?: string | null) =>
    orderedVersions.findIndex((version) => version.id === id) + 1;
  const formatVersionTime = (value: string | null) =>
    value ? new Date(value).toLocaleString() : "";
  const cellRatio = (shownPlan?.video_aspect_ratio ?? aspectRatio).replace(":", " / ");
  const columns = GRID_COLUMNS[shownPlan?.cols ?? 2] ?? "grid-cols-2";
  const cellWidth = 200;
  const cellHeight = Math.round(cellWidth * (9 / 16));
  const gridWidth = (shownPlan?.cols ?? 2) * cellWidth;
  const gridHeight = (shownPlan?.rows ?? 2) * cellHeight;
  const describeCell = (cell: ShotGridPlan["cells"][number]) =>
    cell.prompt.trim() || cell.continuity_notes.trim();
  const showCells = Boolean(shownPlan?.cells.some((cell) => cell.image_path));
  // 还没有画面时的占位尺寸：与生成后的宫格区域一致，完成后布局不跳。
  const placeholderRows = shownPlan?.rows ?? 2;
  const placeholderCols = shownPlan?.cols ?? 2;
  const placeholderHeightClass = aspectRatio === "9:16"
    ? "h-28"
    : placeholderRows === 3 ? "h-84" : placeholderRows === 1 ? "h-28" : "h-56";
  const placeholderWidthClass = placeholderCols === 3 ? "max-w-150" : placeholderCols === 1 ? "max-w-50" : "max-w-100";
  // 未绑定优先于「过期」：过期只说明输入变了，绑定丢失意味着这份宫格已不属于当前分镜，
  // 不能再按「可继续用当前 K 帧」引导。
  const statusLabel = plan?.bound === false
    ? t("shot_materials_unbound")
    : plan?.stale
      ? plan?.status === "confirmed" ? t("shot_materials_stale_confirmed") : t("shot_materials_stale")
      : plan?.status === "confirmed" ? t("shot_materials_confirmed")
      : plan?.status === "completed" ? t("shot_materials_ready")
        : plan?.status === "generating" ? t("shot_grid_generating")
          : plan?.status === "failed" ? t("shot_materials_failed") : t("shot_materials_not_generated");
  const showFallback = Boolean(
    !previewPlan
      && fallbackPlan
      && (plan?.status === "generating" || plan?.status === "failed")
      && fallbackPlan.composite_path,
  );

  return (
    <section aria-labelledby={titleId} className="flex min-w-0 flex-col gap-2">
      <div className="flex min-h-7 flex-wrap items-center gap-2">
        <span className="flex text-muted-foreground"><Images aria-hidden className="size-3.5" /></span>
        <h3 id={titleId} className="text-xs font-medium text-muted-foreground">{t("shot_reference_materials")}</h3>
        <span className="flex-1" />
        {versions.length > 0 && gridIsCurrent && (
          <Popover open={versionOpen} onOpenChange={setVersionOpen}>
            <PopoverTrigger render={<Button variant="ghost" size="xs" />}>
              <History aria-hidden data-icon="inline-start" />
              {t("media_versions_label")}
              <ChevronDown
                aria-hidden
                data-icon="inline-end"
                className="transition-transform group-aria-expanded/button:rotate-180"
              />
            </PopoverTrigger>
            <PopoverContent align="end" className="w-64">
              <PopoverTitle>{t("history_versions")}</PopoverTitle>
              <div className="flex flex-col gap-0.5">
                {orderedVersions.map((version, index) => (
                  <button
                    key={version.id}
                    type="button"
                    onClick={() => {
                      setVersionOpen(false);
                      void selectVersion(version);
                    }}
                    aria-current={version.id === shownPlan?.id || undefined}
                    className="focus-ring flex items-center gap-2 rounded-md px-2 py-1.5 text-left hover:bg-muted"
                  >
                    <span className="num text-xs font-medium">v{index + 1}</span>
                    <span className="min-w-0 flex-1 truncate text-xs text-subtle-foreground">
                      {formatVersionTime(version.updated_at)}
                    </span>
                    <span className="num text-xs text-subtle-foreground">{version.rows}×{version.cols}</span>
                    {version.id === plan?.id ? (
                      <Badge variant="secondary">{t("current_version_badge")}</Badge>
                    ) : null}
                  </button>
                ))}
              </div>
            </PopoverContent>
          </Popover>
        )}
      </div>
      {/* 常态不再占一行说明：只有过期或失败这类要用户处理的状态才提示。 */}
      {gridIsCurrent && (plan?.stale || plan?.bound === false || plan?.status === "failed") ? (
        <p
          role="status"
          className={plan?.stale || plan?.bound === false ? "text-xs text-warn" : "text-xs text-muted-foreground"}
        >
          {statusLabel}
        </p>
      ) : null}
      {error || plan?.error_message ? <p role="alert" className="text-xs text-destructive">{error || plan?.error_message}</p> : null}
      {needsRefresh && (
        <Button type="button" variant="outline" size="xs" disabled={submitting}
          onClick={() => void retryRefresh()}>{t("common:refresh")}</Button>
      )}
      {/* 参考素材的按钮都跟在说明文字后面：生成/重做、「取消确认」，以及紧跟生成按钮的规格菜单。 */}
      {!readOnly && (
        <div className="flex flex-wrap items-center gap-2">
          <div className="flex items-center gap-1">
            <Button type="button" size="xs" className="min-w-29"
              disabled={!scriptFile || episode === undefined || disabled || busy}
              onClick={() => void configure()}>
              {busy ? <Loader2 aria-hidden data-icon="inline-start" className="animate-spin" /> : <Sparkles aria-hidden data-icon="inline-start" />}
              {t("shot_configure_materials")}
            </Button>
            <DropdownMenu>
              <DropdownMenuTrigger
                render={
                  <Button
                    type="button"
                    variant="ghost"
                    size="icon-xs"
                    aria-label={t("shot_configure_advanced")}
                    title={t("shot_configure_advanced")}
                    disabled={!scriptFile || episode === undefined || disabled || busy}
                  />
                }
              >
                <Settings2 aria-hidden />
              </DropdownMenuTrigger>
              <DropdownMenuContent align="end">
                {(Object.keys(LAYOUTS) as ShotGridLayout[]).map((item) => (
                  <DropdownMenuItem key={item} disabled={busy} onClick={() => void generate(item)}>
                    {`${plan?.rows ?? 2}x${plan?.cols ?? 2}` === item ? (
                      <Check aria-hidden />
                    ) : (
                      <span className="size-3.5" aria-hidden />
                    )}
                    {item.replace("x", "×")}
                  </DropdownMenuItem>
                ))}
              </DropdownMenuContent>
            </DropdownMenu>
          </div>
          <Button
            type="button"
            variant="outline"
            size="xs"
            disabled={!scriptFile || episode === undefined || disabled || busy || customSubmitting || !customPromptText}
            title={!customPromptText ? t("custom_image_prompt_required") : undefined}
            onClick={() => void customGenerate()}
          >
            {customSubmitting ? (
              <Loader2 aria-hidden data-icon="inline-start" className="animate-spin" />
            ) : (
              <ImagePlus aria-hidden data-icon="inline-start" />
            )}
            {t("shot_custom_generate_storyboard")}
          </Button>
          {gridIsCurrent && plan?.status === "completed" && (
            <Button type="button" size="xs" disabled={disabled || busy || plan.stale}
              onClick={() => void confirmMaterials()}>
              {submitting ? <Loader2 aria-hidden data-icon="inline-start" className="animate-spin" /> : <Check aria-hidden data-icon="inline-start" />}
              {t("shot_confirm_materials")}
            </Button>
          )}
          {gridIsCurrent && plan?.status === "confirmed" && (
            <Button type="button" variant="outline" size="xs" disabled={disabled || busy}
              onClick={() => void unconfirmMaterials()}>
              {submitting ? <Loader2 aria-hidden data-icon="inline-start" className="animate-spin" /> : <X aria-hidden data-icon="inline-start" />}
              {t("shot_unconfirm_materials")}
            </Button>
          )}
        </div>
      )}
      {customIsCurrent && customStoryboardPath ? (
        <div className="flex flex-col gap-1.5">
          <span className="text-xs font-medium text-muted-foreground">{t("shot_custom_image_label")}</span>
          <p className="text-xs text-subtle-foreground">{t("shot_custom_image_current_hint")}</p>
          <button
            type="button"
            aria-label={t("shot_custom_image_label")}
            onClick={() => setPreviewUrl(imageUrl(customStoryboardPath))}
            className="focus-ring w-fit max-w-full overflow-hidden rounded-md border border-border bg-muted/20"
          >
            <img
              src={imageUrl(customStoryboardPath, 1280)}
              alt={t("shot_custom_image_label")}
              className="max-h-56 w-auto max-w-full object-contain"
            />
          </button>
        </div>
      ) : null}
      <div hidden={!gridIsCurrent}>
      {fallbackPlan && showFallback && fallbackPlan.composite_path ? (
        <div className="w-fit max-w-full rounded-md border border-border bg-muted/20 p-2">
          <p className="mb-2 text-xs text-muted-foreground">
            {t(plan?.status === "failed" ? "shot_materials_previous_after_failure" : "shot_materials_previous_while_generating")}
          </p>
          <button
            type="button"
            aria-label={t("shot_materials_preview_open")}
            onClick={() => { if (fallbackPlan.composite_path) setPreviewUrl(imageUrl(fallbackPlan.composite_path)); }}
            className="focus-ring block overflow-hidden rounded-md border border-border bg-background"
          >
            <img
              src={imageUrl(fallbackPlan.composite_path)}
              alt={t("shot_materials_preview")}
              className="max-h-56 w-auto max-w-full object-contain"
            />
          </button>
        </div>
      ) : null}
      {previewPlan && (
        <div className="flex flex-wrap items-center gap-2">
          <span className="rounded-sm bg-warn/12 px-1.5 py-0.5 text-xs font-medium text-warn">
            {t("media_previewing_version", { version: versionNumber(previewPlan.id) })}
          </span>
          <Button variant="ghost" size="xs" onClick={() => setPreviewPlan(null)}>
            {t("media_preview_back_to_current")}
          </Button>
        </div>
      )}
      {showFallback ? null : showCells && shownPlan ? (
        aspectRatio === "9:16" ? (
          <div className="flex max-w-full items-stretch gap-2 overflow-x-auto pb-1">
            {shownPlan.cells.map((cell, index) => (
              <div key={cell.index} className="flex shrink-0 items-center gap-2">
                <button
                  type="button"
                  aria-label={t("shot_keyframe", { index: cell.index })}
                  title={describeCell(cell)}
                  onClick={() => {
                    if (cell.image_path) {
                      setPreviewUrl(imageUrl(cell.image_path));
                      setPreviewCell(cell);
                      setPreviewCopied(false);
                    }
                  }}
                  className="focus-ring relative w-[140px] overflow-hidden rounded-lg border border-border bg-muted/40 p-1.5 text-left shadow-sm"
                >
                  <div className="overflow-hidden rounded-md bg-background" style={{ aspectRatio: cellRatio }}>
                    {cell.image_path ? (
                      <img src={imageUrl(cell.image_path, 640)} alt={t("shot_keyframe", { index: cell.index })}
                        className="size-full object-contain" />
                    ) : null}
                    <span className="absolute left-1.5 top-1.5 rounded bg-black/65 px-1.5 py-0.5 text-[10px] font-medium text-white">K{cell.index}</span>
                  </div>
                  <div className="px-2 py-1.5">
                    <p className="line-clamp-2 text-[11px] leading-4 text-muted-foreground">{describeCell(cell)}</p>
                  </div>
                </button>
                {index < shownPlan.cells.length - 1 ? <ArrowRight aria-hidden className="shrink-0 text-muted-foreground" /> : null}
              </div>
            ))}
          </div>
        ) : (
          <div
            className={`grid ${columns} gap-2 overflow-hidden rounded-md border border-border bg-muted/20 p-2`}
            style={{ width: gridWidth, maxWidth: "100%" }}
          >
            {shownPlan.cells.map((cell) => (
              <button
                key={cell.index}
                type="button"
                aria-label={t("shot_keyframe", { index: cell.index })}
                title={describeCell(cell)}
                onClick={() => {
                  if (cell.image_path) {
                    setPreviewUrl(imageUrl(cell.image_path));
                    setPreviewCell(cell);
                    setPreviewCopied(false);
                  }
                }}
                className="focus-ring min-w-0 overflow-hidden rounded-md border border-border bg-muted/40 text-left"
              >
                <div className="relative overflow-hidden bg-background" style={{ aspectRatio: cellRatio }}>
                  {cell.image_path ? (
                    <img src={imageUrl(cell.image_path, 640)} alt={t("shot_keyframe", { index: cell.index })}
                      className="size-full object-contain" />
                  ) : null}
                  <span className="absolute left-1.5 top-1.5 rounded bg-black/65 px-1.5 py-0.5 text-[10px] font-medium text-white">K{cell.index}</span>
                </div>
                <div className="px-2 py-1.5">
                  <p className="line-clamp-2 text-[11px] leading-4 text-muted-foreground">{describeCell(cell)}</p>
                </div>
              </button>
            ))}
          </div>
        )
      ) : shownPlan?.composite_path ? (
        <button type="button" aria-label={t("shot_materials_preview_open")}
          onClick={() => { if (shownPlan.composite_path) { setPreviewCell(null); setPreviewCopied(false); setPreviewUrl(imageUrl(shownPlan.composite_path)); } }}
          className="focus-ring relative block overflow-hidden rounded-md border border-border bg-muted/20"
          style={{ width: gridWidth, height: gridHeight, maxWidth: "100%", maxHeight: "100%" }}>
          <img src={imageUrl(shownPlan.composite_path)} alt={t("shot_materials_preview")} className="size-full object-contain" />
        </button>
      ) : (
        // 还没有画面时保留与宫格等大的占位，生成完成后布局不跳动。
        <div
          className={`grid w-full place-items-center rounded-md border border-dashed border-border bg-muted/20 p-2 text-muted-foreground ${placeholderHeightClass} ${placeholderWidthClass}`}
        >
          <span className="flex flex-col items-center gap-2">
            <Images aria-hidden className="size-5" />
            <span className="text-xs">{t("media_not_generated")}</span>
          </span>
        </div>
      )}
      </div>
      <Dialog
        open={previewUrl !== null}
        onOpenChange={(open) => {
          if (!open) {
            setPreviewUrl(null);
            setPreviewCell(null);
            setPreviewCopied(false);
          }
        }}
      >
        <DialogContent size="viewer">
          <DialogHeader>
            <DialogTitle>
              {previewCell ? t("shot_keyframe", { index: previewCell.index }) : t("shot_materials_preview")}
            </DialogTitle>
          </DialogHeader>
          <DialogBody className="@container flex min-h-0 flex-col">
            <div className="flex min-h-0 flex-1 flex-col @md:flex-row @md:items-stretch">
              <div className="flex min-h-0 min-w-0 flex-1 items-center justify-center overflow-hidden bg-muted/10 p-4">
                {previewUrl ? (
                  <img src={previewUrl} alt={t("shot_materials_preview")} className="h-full w-full object-contain" />
                ) : null}
              </div>
              {previewCell ? (
                <aside className="relative flex max-h-56 w-full shrink-0 flex-col gap-3 overflow-y-auto border-t border-border bg-background p-5 @md:max-h-none @md:w-96 @md:border-l @md:border-t-0">
                  <div className="flex items-center justify-between gap-3">
                    <span className="text-sm font-medium">{t("shot_materials_preview_desc")}</span>
                    <span className="rounded-md border border-border bg-muted/40 px-2 py-0.5 text-xs text-muted-foreground">
                      {previewCell.continuity_notes || "—"}
                    </span>
                  </div>
                  <p className="whitespace-pre-wrap text-sm leading-6 text-foreground/90">
                    {previewCell.prompt || t("shot_materials_preview_empty")}
                  </p>
                  <Button
                    type="button"
                    variant="outline"
                    size="xs"
                    className="self-start"
                    disabled={!previewCell.prompt}
                    onClick={() => void copyPreviewPrompt()}
                  >
                    {previewCopied ? <Check aria-hidden data-icon="inline-start" /> : <Copy aria-hidden data-icon="inline-start" />}
                    {previewCopied ? t("common:copied") : t("common:copy")}
                  </Button>
                </aside>
              ) : null}
            </div>
          </DialogBody>
        </DialogContent>
      </Dialog>
      <AlertDialog
        open={regenerateRequest !== null}
        onOpenChange={(open) => {
          if (!open) setRegenerateRequest(null);
        }}
      >
        <AlertDialogContent>
          <AlertDialogHeader>
            <AlertDialogTitle>{t("shot_materials_regenerate_guard")}</AlertDialogTitle>
          </AlertDialogHeader>
          <AlertDialogFooter>
            <AlertDialogCancel>{t("common:cancel")}</AlertDialogCancel>
            <AlertDialogAction variant="destructive" onClick={() => void confirmRegenerate()}>
              {t("common:confirm")}
            </AlertDialogAction>
          </AlertDialogFooter>
        </AlertDialogContent>
      </AlertDialog>
      <ShotGridDialogHost />
    </section>
  );
}
