import { useEffect, useId, useMemo, useState } from "react";
import { useTranslation } from "react-i18next";
import { Loader2 } from "lucide-react";
import { API } from "@/api";
import { Button } from "@/components/ui/button";
import {
  Dialog,
  DialogBody,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { Label } from "@/components/ui/label";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { ProviderModelSelect } from "@/components/shared/ProviderModelSelect";
import { enqueueShotGrid } from "@/actions/generation";
import { useProjectsStore } from "@/stores/projects-store";
import { useShotGridDialogStore, type ShotGridDialogRequest } from "@/stores/shot-grid-dialog-store";
import type { ShotGridLayout, ShotGridPlan, ShotGridVideoModelBudget } from "@/types/shot-grid";
import type { ModelCandidatesResponse } from "@/types/system";
import { errMsg } from "@/utils/async";
import { isResourceBusy, useTasksStore } from "@/stores/tasks-store";
import { refreshAfterWrite } from "@/components/canvas/shared/refreshAfterWrite";

/** 规格 → 行列；与后端 SUPPORTED_LAYOUTS 同一闭集（ADR 0099 D-1）。 */
const LAYOUTS: Record<ShotGridLayout, [rows: number, cols: number]> = {
  "2x2": [2, 2],
  "2x3": [2, 3],
  "3x3": [3, 3],
};

const LAYOUT_BY_SIZE: Record<string, ShotGridLayout> = { "2x2": "2x2", "2x3": "2x3", "3x3": "3x3" };

function layoutOf(plan: ShotGridPlan | null): ShotGridLayout {
  return LAYOUT_BY_SIZE[`${plan?.rows ?? 2}x${plan?.cols ?? 2}`] ?? "2x2";
}

/** 参考素材弹窗设置目标视频模型与宫格规格；画面内容来自已保存的分镜提示词。 */
export function ShotGridDialog({ request, onClose }: { request: ShotGridDialogRequest; onClose: () => void }) {
  const { t } = useTranslation("dashboard");
  const { projectName, scriptFile, episode, shotId, plan, allowConfirmedRegenerate = false } = request;
  const [layout, setLayout] = useState<ShotGridLayout>(() => request.layout ?? layoutOf(plan));
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [videoModel, setVideoModel] = useState("");
  const [globalVideoModel, setGlobalVideoModel] = useState("");
  const [videoCandidates, setVideoCandidates] = useState<ModelCandidatesResponse | null>(null);
  const [budget, setBudget] = useState<ShotGridVideoModelBudget | null>(null);
  const [budgetLoadedKey, setBudgetLoadedKey] = useState<string | null>(null);
  const [switchingModel, setSwitchingModel] = useState(false);
  const [budgetNonce, setBudgetNonce] = useState(0);
  const budgetKey = `${projectName}:${scriptFile}:${shotId}:${budgetNonce}`;
  const budgetLoading = budgetLoadedKey !== budgetKey;
  const project = useProjectsStore((state) => state.currentProjectData);
  const projectRecord = (project ?? {}) as Record<string, unknown>;
  useTasksStore((state) => state.tasks);
  useTasksStore((state) => state.optimisticActive);
  const resourceBusy = isResourceBusy("shot_grid", projectName, plan?.id ?? shotId);

  useEffect(() => {
    const controller = new AbortController();
    void Promise.all([
      API.getModelCandidates({ includeUnconfigured: true, signal: controller.signal }),
      API.getSystemConfig({ signal: controller.signal }),
    ])
      .then(([candidates, config]) => {
        if (controller.signal.aborted) return;
        setVideoCandidates(candidates);
        setGlobalVideoModel(
          config.settings.default_video_backend_r2v || config.settings.default_video_backend || "",
        );
      })
      .catch(() => {
        if (!controller.signal.aborted) setVideoCandidates(null);
      });
    return () => controller.abort();
  }, []);

  useEffect(() => {
    const controller = new AbortController();
    void API.getShotGridVideoModel(projectName, scriptFile, shotId, { signal: controller.signal })
      .then((next) => {
        if (controller.signal.aborted) return;
        setBudget(next);
        setVideoModel((current) => current || next.video_backend || "");
        setError(null);
      })
      .catch((cause) => {
        if (!controller.signal.aborted) setError(errMsg(cause));
      })
      .finally(() => {
        if (!controller.signal.aborted) setBudgetLoadedKey(budgetKey);
      });
    return () => controller.abort();
  }, [projectName, scriptFile, shotId, budgetKey]);

  const videoModelOptions = useMemo(
    () => videoCandidates?.video.buckets.r2v ?? videoCandidates?.video.default ?? [],
    [videoCandidates],
  );
  const effectiveVideoModel =
    videoModel ||
    (typeof projectRecord.video_backend === "string" ? projectRecord.video_backend : "") ||
    globalVideoModel;

  const changeVideoModel = async (next: string) => {
    if (next === videoModel || switchingModel) return;
    setVideoModel(next);
    setSwitchingModel(true);
    setError(null);
    try {
      await API.updateProject(projectName, { video_provider_r2v: next || null });
      if ((await refreshAfterWrite(projectName, t)) === "success") {
        setBudgetNonce((value) => value + 1);
      }
    } catch (cause) {
      setError(errMsg(cause));
    } finally {
      setSwitchingModel(false);
    }
  };

  const [rows, cols] = LAYOUTS[layout];
  const layoutLabelId = useId();
  const overBudget = (value: ShotGridLayout): boolean => {
    if (!budget?.available || budget.max_cells === null) return false;
    const [nextRows, nextCols] = LAYOUTS[value];
    return nextRows * nextCols > budget.max_cells;
  };
  const layoutItems: { value: ShotGridLayout; label: string }[] = [
    { value: "2x2", label: `2×2 · ${t("shot_grid_cells_count", { count: 4 })}` },
    { value: "2x3", label: `2×3 · ${t("shot_grid_cells_count", { count: 6 })}` },
    { value: "3x3", label: `3×3 · ${t("shot_grid_cells_count", { count: 9 })}` },
  ];
  const confirmed = plan?.status === "confirmed";
  const promptLocked = confirmed && !allowConfirmedRegenerate;
  const generating = plan?.status === "generating" || resourceBusy;
  const busy = submitting || switchingModel || budgetLoading;
  const closeBlocked = submitting || switchingModel;
  const cellsOverBudget = budget?.available && budget.max_cells !== null && rows * cols > budget.max_cells;
  const canSubmit = !busy && !generating && !promptLocked && !cellsOverBudget;

  const close = () => {
    if (!closeBlocked) onClose();
  };

  const submit = async () => {
    if (!canSubmit || isResourceBusy("shot_grid", projectName, plan?.id ?? shotId)) return;
    setSubmitting(true);
    setError(null);
    try {
      const saved = await API.saveShotGrid(projectName, {
        script_file: scriptFile,
        episode,
        shot_id: shotId,
        rows,
        cols,
        // 弹窗只改规格；null 保留已有的 legacy 逐格文本，空串会把它清掉。
        prompt: null,
      });
      await enqueueShotGrid(projectName, scriptFile, shotId, saved.id);
      if ((await refreshAfterWrite(projectName, t)) === "success") onClose();
    } catch (cause) {
      setError(errMsg(cause));
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <Dialog
      open
      onOpenChange={(next) => {
        if (!next) void close();
      }}
    >
      <DialogContent size="lg" showCloseButton={!closeBlocked}>
        <DialogHeader>
          <DialogTitle>{t("shot_grid_dialog_title")}</DialogTitle>
          <DialogDescription>{t("shot_grid_dialog_desc")}</DialogDescription>
        </DialogHeader>
        <DialogBody>
          <div className="flex flex-col gap-4">
            <div className="flex flex-col gap-1.5">
              <Label>{t("shot_grid_video_model_label")}</Label>
              <ProviderModelSelect
                value={videoModel}
                options={videoModelOptions}
                providerNames={videoCandidates?.provider_names ?? {}}
                modelNames={videoCandidates?.model_names}
                onChange={(next) => void changeVideoModel(next)}
                allowDefault
                defaultLabel={t("shot_grid_video_model_default")}
                fallbackValue={effectiveVideoModel || undefined}
                fallbackLabel={t("shot_grid_video_model_default")}
                placeholder={t("shot_grid_video_model_placeholder")}
                aria-label={t("shot_grid_video_model_label")}
              />
              <p className="text-xs text-muted-foreground">{t("shot_grid_video_model_hint")}</p>
              {budget?.available ? (
                <p className="text-xs text-muted-foreground">
                  {budget.max_cells === null
                    ? t("shot_grid_reference_budget_unlimited", { asset: budget.asset_count })
                    : t("shot_grid_reference_budget", {
                        max: budget.max_reference_images,
                        asset: budget.asset_count,
                        cells: budget.max_cells,
                      })}
                  {" · "}
                  {t("shot_grid_reference_skill", {
                    skill: budget.reference_skill_label ?? t("shot_grid_reference_skill_default"),
                  })}
                </p>
              ) : null}
              {budget && !budget.available ? (
                <p className="text-xs text-warn">{t("shot_grid_video_model_unavailable")}</p>
              ) : null}
              {budget?.model_changed || budget?.skill_changed ? (
                <p className="text-xs text-warn">{t("shot_grid_model_changed")}</p>
              ) : null}
            </div>

            <div className="flex flex-col gap-1.5">
              <Label id={layoutLabelId}>{t("shot_grid_layout_label")}</Label>
              <Select
                items={layoutItems}
                value={layout}
                onValueChange={(next) => {
                  if (next) setLayout(next);
                }}
                disabled={confirmed || generating || busy}
              >
                <SelectTrigger aria-labelledby={layoutLabelId} className="w-48">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  {layoutItems.map((item) => (
                    <SelectItem key={item.value} value={item.value} disabled={overBudget(item.value)}>
                      {item.label}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
              {confirmed ? <p className="text-xs text-muted-foreground">{t("shot_grid_layout_locked")}</p> : null}
              {generating ? <p className="text-xs text-muted-foreground">{t("shot_grid_generating")}</p> : null}
              {cellsOverBudget ? (
                <p className="text-xs text-warn">
                  {t("shot_grid_budget_exceeded", { cells: rows * cols, max: budget?.max_cells })}
                </p>
              ) : null}
            </div>

            <p className="text-xs text-muted-foreground">{t("shot_grid_from_storyboard_note")}</p>

            {error ? (
              <p role="alert" className="text-xs text-destructive">
                {error}
              </p>
            ) : null}
          </div>
        </DialogBody>
        <DialogFooter>
          <Button variant="outline" disabled={closeBlocked} onClick={close}>
            {t("common:cancel")}
          </Button>
          <Button disabled={!canSubmit} onClick={() => void submit()}>
            {submitting ? <Loader2 aria-hidden data-icon="inline-start" className="animate-spin" /> : null}
            {submitting ? t("shot_grid_submitting") : t("shot_grid_confirm")}
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}

/** 分镜详情上唯一的宿主：按 {@link useShotGridDialogStore} 的请求打开。 */
export function ShotGridDialogHost() {
  const request = useShotGridDialogStore((s) => s.request);
  const close = useShotGridDialogStore((s) => s.close);
  if (!request) return null;
  return (
    <ShotGridDialog
      // 记录每更新一次就重新初始化：不沿用上一次对话框里未提交的输入。
      key={`${request.projectName}:${request.scriptFile}:${request.shotId}:${request.plan?.updated_at ?? "new"}`}
      request={request}
      onClose={close}
    />
  );
}
