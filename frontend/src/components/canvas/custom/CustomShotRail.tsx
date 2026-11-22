import { useTranslation } from "react-i18next";
import { Plus } from "lucide-react";
import { cn } from "cn";
import { API } from "@/api";
import { Button } from "@/components/ui/button";
import { useProjectsStore } from "@/stores/projects-store";
import type { DramaScene } from "@/types";
import { imagePromptText, sceneAssetCount, sceneTitle } from "./custom-shots";

export interface CustomShotRailProps {
  projectName: string;
  scenes: DramaScene[];
  selectedId: string | null;
  onSelect: (id: string) => void;
  onAdd: () => void;
  adding?: boolean;
  videoBusy: ReadonlySet<string>;
  storyboardBusy: ReadonlySet<string>;
  aspectRatio: string;
}

/** 左侧镜号：缩略图、标题、时长与资产 / 提示词 / 视频三段状态。列表独立滚动。 */
export function CustomShotRail({
  projectName,
  scenes,
  selectedId,
  onSelect,
  onAdd,
  adding,
  videoBusy,
  storyboardBusy,
  aspectRatio,
}: CustomShotRailProps) {
  const { t } = useTranslation("dashboard");
  const fingerprints = useProjectsStore((state) => state.assetFingerprints);
  const totalDuration = scenes.reduce((sum, scene) => sum + (Number(scene.duration_seconds) || 0), 0);

  return (
    <aside
      aria-label={t("custom_shots_title")}
      className="flex w-[264px] shrink-0 flex-col border-r border-border/60 bg-sidebar/40"
    >
      <div className="flex shrink-0 items-center gap-2 border-b border-border/40 px-3 py-2.5">
        <b className="text-sm font-medium text-foreground">{t("custom_shots_title")}</b>
        <span className="text-xs text-muted-foreground">
          {t("custom_shots_meta", { count: scenes.length, duration: totalDuration })}
        </span>
        <span className="flex-1" />
        <Button size="icon-xs" variant="ghost" onClick={onAdd} disabled={adding} aria-label={t("custom_add_shot")}>
          <Plus aria-hidden />
        </Button>
      </div>

      <div className="relative min-h-0 flex-1 overflow-y-auto px-2 py-2">
        <ul className="flex flex-col gap-0.5">
          {scenes.map((scene) => {
            const active = scene.scene_id === selectedId;
            const busy = videoBusy.has(scene.scene_id) || storyboardBusy.has(scene.scene_id);
            const video = Boolean(scene.generated_assets?.video_clip);
            const promptReady = imagePromptText(scene).trim().length > 0;
            const poster = scene.generated_assets?.video_thumbnail || scene.generated_assets?.storyboard_image;
            const posterUrl = poster
              ? API.getFileUrl(projectName, poster, fingerprints[poster] ?? null, { width: 160 })
              : null;
            return (
              <li key={scene.scene_id}>
                <button
                  type="button"
                  id={`custom-rail-${scene.scene_id}`}
                  onClick={() => onSelect(scene.scene_id)}
                  aria-current={active || undefined}
                  className={cn(
                    "flex w-full min-w-0 items-stretch gap-2 rounded-lg border p-1.5 text-left transition-colors",
                    active
                      ? "border-primary/25 bg-primary/10"
                      : "border-transparent hover:bg-muted/60",
                  )}
                >
                  <span
                    className={cn(
                      "relative shrink-0 overflow-hidden rounded-sm bg-muted",
                      aspectRatio === "9:16" ? "h-16 w-10" : "h-16 w-28",
                    )}
                  >
                    {posterUrl ? (
                      <img src={posterUrl} alt="" className="size-full object-cover" loading="lazy" decoding="async" />
                    ) : null}
                    {video ? (
                      <span className="absolute inset-0 flex items-center justify-center bg-background/30 text-xs text-foreground">
                        ▶
                      </span>
                    ) : null}
                  </span>
                  <span className="flex min-w-0 flex-1 flex-col gap-0.5 py-0.5">
                    <span className="flex items-center gap-1.5">
                      <span className={cn("num text-xs font-medium", active ? "text-primary" : "text-subtle-foreground")}>
                        {scene.scene_id}
                      </span>
                      <span className="num ml-auto text-xs text-muted-foreground">{scene.duration_seconds}s</span>
                    </span>
                    <span className="line-clamp-1 text-xs text-foreground">
                      {sceneTitle(scene) || t("custom_untitled_shot")}
                    </span>
                    <span className="flex flex-wrap items-center gap-1 text-xs text-muted-foreground">
                      <span className={cn("size-1.5 rounded-full", video ? "bg-good" : busy ? "bg-primary" : "bg-warn")} />
                      {t("custom_rail_status", {
                        assets: sceneAssetCount(scene),
                        prompt: promptReady ? t("custom_prompt_written") : t("custom_prompt_pending"),
                        video: video
                          ? t("custom_video_ready")
                          : busy
                            ? t("custom_generating")
                            : t("custom_video_pending"),
                      })}
                    </span>
                  </span>
                </button>
              </li>
            );
          })}
        </ul>
      </div>

      <div className="shrink-0 border-t border-border/40 p-2">
        <Button variant="outline" size="sm" className="w-full" onClick={onAdd} disabled={adding}>
          <Plus aria-hidden data-icon="inline-start" />
          {t("custom_add_shot")}
        </Button>
      </div>
    </aside>
  );
}
