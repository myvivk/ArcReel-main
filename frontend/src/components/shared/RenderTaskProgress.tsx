import { useTranslation } from "react-i18next";
import { cn } from "cn";
import { Check, Circle, Loader2, XCircle } from "lucide-react";
import { Progress } from "@/components/ui/progress";
import { useNowTick } from "@/hooks/useNowTick";
import { formatElapsedMs } from "@/utils/task-elapsed";
import type { RenderStage, TaskItem } from "@/types/task";

const STAGES: readonly RenderStage[] = ["prepare", "inspect", "compose", "video", "audio", "mux", "verify", "publish"];

const AUTO_STAGES: readonly RenderStage[] = ["prepare", "seams", "analyze", "edit", "prepare_render", "inspect", "compose", "video", "audio", "mux", "verify", "publish"];

/** Stage facts remain visible on failure; only measured work gets a percentage. */
export function RenderTaskProgress({ task, compact = false }: { task: TaskItem; compact?: boolean }) {
  const { t } = useTranslation("dashboard");
  const progress = task.status === "queued" ? null : task.progress;
  if (task.task_type !== "render_final_cut") return null;
  const automatic = progress?.workflow === "auto_edit" || Boolean(task.payload.auto_edit);
  const automaticPayload = task.payload.auto_edit;
  const name = typeof automaticPayload === "object" && automaticPayload !== null && "name" in automaticPayload && typeof automaticPayload.name === "string"
    ? automaticPayload.name : null;
  const stages = automatic ? AUTO_STAGES : STAGES;
  const stageIndex = progress ? stages.indexOf(progress.stage) : -1;
  const succeeded = task.status === "succeeded";
  const active = task.status === "running";
  const fraction = progress?.duration_seconds && progress.processed_seconds != null
    ? Math.min(1, Math.max(0, progress.processed_seconds / progress.duration_seconds)) : null;
  const percent = fraction !== null ? Math.floor(fraction * 100) : null;
  const title = t(`render_progress_status_${task.status}`);

  return (
    <section aria-label={title} className="flex min-w-0 flex-col gap-2 rounded-md border p-3">
      <div role="status" aria-live="polite" aria-atomic="true" className="flex flex-wrap items-center gap-2 text-sm">
        {active && <Loader2 aria-hidden className="size-3.5 animate-spin" />}
        <span className="font-medium">{automatic ? `${t("render_progress_auto")} · ${title}` : title}</span>
        {name && <span className="truncate">{name}</span>}
        {progress && <span>{t(`render_progress_stage_${progress.stage}`)}</span>}
        {active && <StageElapsed startedAt={progress?.stage_started_at ?? task.started_at ?? task.queued_at} />}
      </div>
      {!compact && (
        <ol className="flex flex-wrap gap-x-3 gap-y-1 text-xs">
          {stages.map((stage, index) => {
            const done = succeeded || index < stageIndex;
            const current = index === stageIndex && !succeeded;
            const Icon = done ? Check : current && task.status === "failed" ? XCircle : current && active ? Loader2 : Circle;
            return (
              <li key={stage} aria-current={current ? "step" : undefined}
                className={cn("flex items-center gap-1 text-muted-foreground", current && "text-foreground", current && task.status === "failed" && "text-destructive")}>
                <Icon aria-hidden className={cn("size-3", current && active && "animate-spin")} />
                {t(`render_progress_stage_${stage}`)}
                <span className="sr-only">{done ? t("render_progress_done") : current ? title : t("render_progress_pending")}</span>
              </li>
            );
          })}
        </ol>
      )}
      {progress && !succeeded && (
        <div className="flex flex-col gap-1 text-xs text-muted-foreground">
          {(progress.stage === "inspect" || progress.stage === "analyze" || progress.stage === "seams") && progress.total != null && (
            <span>{t("render_progress_items", { completed: progress.completed ?? 0, total: progress.total })}
              {progress.unit_id && ` · ${progress.unit_id}`}</span>
          )}
          {Boolean(progress.active_units?.length) && <span>{t("render_progress_active_units", { units: progress.active_units?.join("、") })}</span>}
          {progress.stage === "video" && progress.segment != null && (
            <span>{t("render_progress_segment", { current: progress.segment, total: progress.segments })}</span>
          )}
          {percent !== null && (
            <>
              <span>{t("render_progress_measured", { processed: progress.processed_seconds?.toFixed(1), duration: progress.duration_seconds?.toFixed(1), percent })}</span>
              <Progress value={percent} aria-label={t(`render_progress_stage_${progress.stage}`)} />
            </>
          )}
          {active && percent === null && <span>{t("render_progress_unmeasured")}</span>}
          {active && stageIndex >= 0 && stageIndex < stages.length - 1 && (
            <span>{t("render_progress_next", { stage: t(`render_progress_stage_${stages[stageIndex + 1]}`) })}</span>
          )}
        </div>
      )}
      {task.status === "queued" && <p className="text-xs text-muted-foreground">{t("render_progress_queue_hint")}</p>}
      {task.status === "failed" && <p role="alert" className="text-xs text-destructive">{task.error_message ?? t("edit_render_task_failed_unknown")}</p>}
      {active && !compact && <p className="text-xs text-muted-foreground">{t("render_progress_background")}</p>}
    </section>
  );
}

function StageElapsed({ startedAt }: { startedAt: string }) {
  const { t } = useTranslation("dashboard");
  const now = useNowTick();
  const started = Date.parse(startedAt);
  if (!Number.isFinite(started)) return null;
  return <span className="ml-auto tabular-nums text-xs text-muted-foreground">{t("render_progress_elapsed", { time: formatElapsedMs(Math.max(0, now - started), t) })}</span>;
}
