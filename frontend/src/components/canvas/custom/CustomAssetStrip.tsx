import { useTranslation } from "react-i18next";
import { ChevronDown, ChevronUp, Images, Plus, Trash2 } from "lucide-react";
import { API } from "@/api";
import { Button } from "@/components/ui/button";
import { useProjectsStore } from "@/stores/projects-store";
import type { ProjectData } from "@/types";
import { projectAssetRefs, type CustomAssetRef } from "./custom-shots";

const TYPE_LABEL_KEY: Record<CustomAssetRef["type"], string> = {
  character: "custom_asset_type_character",
  scene: "custom_asset_type_scene",
  prop: "custom_asset_type_prop",
};

const TYPE_ICON: Record<CustomAssetRef["type"], string> = {
  character: "👤",
  scene: "🏞",
  prop: "📦",
};

export interface CustomAssetStripProps {
  projectName: string;
  project: ProjectData | null | undefined;
  collapsed: boolean;
  onToggle: () => void;
  generatingNames: Record<CustomAssetRef["type"], ReadonlySet<string>>;
  onOpenAsset: (type: CustomAssetRef["type"], name: string) => void;
  onDeleteAsset: (type: CustomAssetRef["type"], name: string) => void;
  onNewAsset: () => void;
  usageOf: (type: CustomAssetRef["type"], name: string) => number;
}

/** 顶部项目资产条：角色 / 场景 / 道具横向排列，可收起。 */
export function CustomAssetStrip({
  projectName,
  project,
  collapsed,
  onToggle,
  generatingNames,
  onOpenAsset,
  onDeleteAsset,
  onNewAsset,
  usageOf,
}: CustomAssetStripProps) {
  const { t } = useTranslation("dashboard");
  const fingerprints = useProjectsStore((state) => state.assetFingerprints);
  const assets = projectAssetRefs(project);
  const counts = {
    character: assets.filter((asset) => asset.type === "character").length,
    scene: assets.filter((asset) => asset.type === "scene").length,
    prop: assets.filter((asset) => asset.type === "prop").length,
  };

  return (
    <section className="shrink-0 border-b border-border/60 bg-card/40">
      <div className="flex items-center gap-2 px-4 py-2.5">
        <Images aria-hidden className="size-4 text-muted-foreground" />
        <h2 className="text-sm font-medium text-foreground">{t("custom_assets_title")}</h2>
        <span className="rounded-full bg-muted px-1.5 text-xs text-subtle-foreground">{assets.length}</span>
        <span className="hidden text-xs text-muted-foreground @md:inline">
          {t("custom_assets_counts", {
            characters: counts.character,
            scenes: counts.scene,
            props: counts.prop,
          })}
        </span>
        <span className="flex-1" />
        <Button size="xs" variant="outline" onClick={onNewAsset}>
          <Plus aria-hidden data-icon="inline-start" />
          {t("custom_new_asset")}
        </Button>
        <Button size="icon-xs" variant="ghost" onClick={onToggle} aria-label={t(collapsed ? "custom_expand_assets" : "custom_collapse_assets")}>
          {collapsed ? <ChevronDown aria-hidden /> : <ChevronUp aria-hidden />}
        </Button>
      </div>
      {collapsed ? null : (
        <div className="relative flex gap-2 overflow-x-auto px-4 pb-3">
          {assets.map((asset) => {
            const sheet = asset.sheetPath
              ? API.getFileUrl(projectName, asset.sheetPath, fingerprints[asset.sheetPath] ?? null, { width: 160 })
              : null;
            const generating = generatingNames[asset.type].has(asset.name);
            return (
              <div
                key={`${asset.type}:${asset.name}`}
                className="group relative flex w-28 shrink-0 flex-col rounded-lg border border-border/60 bg-background/40 transition-colors hover:border-primary/40 hover:bg-accent/40"
              >
                <button
                  type="button"
                  onClick={() => onOpenAsset(asset.type, asset.name)}
                  title={asset.name}
                  className="flex w-full flex-col gap-1 p-1.5 text-left"
                >
                  <span className="relative flex aspect-square w-full items-center justify-center overflow-hidden rounded-md bg-muted">
                    {sheet ? (
                      <img src={sheet} alt="" className="size-full object-cover" loading="lazy" decoding="async" />
                    ) : (
                      <span className="text-lg" aria-hidden>
                        {TYPE_ICON[asset.type]}
                      </span>
                    )}
                    <span className="absolute left-1 top-1 rounded bg-background/80 px-1 text-xs text-subtle-foreground">
                      {t(TYPE_LABEL_KEY[asset.type])}
                    </span>
                    {generating ? (
                      <span className="absolute inset-x-0 bottom-0 bg-primary/80 py-0.5 text-center text-xs text-primary-foreground">
                        {t("custom_generating")}
                      </span>
                    ) : null}
                  </span>
                  <span className="truncate text-xs font-medium text-foreground">{asset.name}</span>
                  <span className="truncate text-xs text-muted-foreground">
                    {t(TYPE_LABEL_KEY[asset.type])} · {t("custom_asset_usage", { count: usageOf(asset.type, asset.name) })}
                  </span>
                </button>
                <button
                  type="button"
                  onClick={() => onDeleteAsset(asset.type, asset.name)}
                  aria-label={t("custom_delete_asset_aria", { name: asset.name })}
                  title={t("custom_delete_asset")}
                  className="absolute right-1 top-1 rounded bg-background/85 p-0.5 text-muted-foreground opacity-0 transition-opacity hover:text-destructive focus-visible:opacity-100 group-hover:opacity-100 group-focus-within:opacity-100"
                >
                  <Trash2 aria-hidden className="size-3" />
                </button>
              </div>
            );
          })}
          <button
            type="button"
            onClick={onNewAsset}
            className="flex w-28 shrink-0 flex-col gap-1 rounded-lg border border-dashed border-border/80 bg-background/20 p-1.5 text-left transition-colors hover:border-primary/40 hover:bg-accent/40"
          >
            <span className="flex aspect-square w-full items-center justify-center rounded-md bg-muted/60">
              <Plus aria-hidden className="size-5 text-muted-foreground" />
            </span>
            <span className="text-xs font-medium text-foreground">{t("custom_new_asset")}</span>
            <span className="text-xs text-muted-foreground">{t("custom_asset_types_hint")}</span>
          </button>
        </div>
      )}
    </section>
  );
}
