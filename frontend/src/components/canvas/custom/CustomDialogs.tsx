import { useState } from "react";
import { useTranslation } from "react-i18next";
import { Loader2, Plus } from "lucide-react";
import { cn } from "cn";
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
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import type { DramaScene, ProjectData } from "@/types";
import { errMsg } from "@/utils/async";
import { formatCost } from "@/utils/cost-format";
import type { CustomAssetRef } from "./custom-shots";
import { projectAssetRefs, sceneTitle } from "./custom-shots";

type AssetType = CustomAssetRef["type"];

const ASSET_TYPES: AssetType[] = ["character", "scene", "prop"];

const TYPE_LABEL_KEY: Record<AssetType, string> = {
  character: "custom_asset_type_character",
  scene: "custom_asset_type_scene",
  prop: "custom_asset_type_prop",
};

export interface NewAssetDialogProps {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  projectName: string;
  onCreated: (type: AssetType, name: string, generate: boolean) => Promise<void> | void;
}

/** 「新建资产」：登记一个角色 / 场景 / 道具条目，可选创建后立即生成资产图。 */
export function NewAssetDialog({ open, onOpenChange, projectName, onCreated }: NewAssetDialogProps) {
  const { t } = useTranslation("dashboard");
  const [type, setType] = useState<AssetType>("character");
  const [name, setName] = useState("");
  const [description, setDescription] = useState("");
  const [generate, setGenerate] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const reset = () => {
    setType("character");
    setName("");
    setDescription("");
    setGenerate(true);
    setError(null);
  };

  const close = () => {
    if (saving) return;
    reset();
    onOpenChange(false);
  };

  const submit = async () => {
    const trimmed = name.trim();
    if (!trimmed) {
      setError(t("custom_asset_name_required"));
      return;
    }
    if (generate && !description.trim()) {
      setError(t("custom_asset_description_required"));
      return;
    }
    setSaving(true);
    setError(null);
    try {
      await API.addProjectAsset(projectName, type, { name: trimmed, description: description.trim() });
      await onCreated(type, trimmed, generate);
      reset();
      onOpenChange(false);
    } catch (err) {
      setError(errMsg(err));
    } finally {
      setSaving(false);
    }
  };

  return (
    <Dialog
      open={open}
      onOpenChange={(next) => {
        if (!next) close();
      }}
    >
      <DialogContent>
        <DialogHeader>
          <DialogTitle>{t("custom_new_asset")}</DialogTitle>
          <DialogDescription>{t("custom_new_asset_hint")}</DialogDescription>
        </DialogHeader>
        <DialogBody>
          <div className="flex flex-col gap-4">
          <div className="flex gap-2">
            {ASSET_TYPES.map((value) => (
              <button
                key={value}
                type="button"
                onClick={() => setType(value)}
                className={cn(
                  "flex-1 rounded-lg border px-3 py-2 text-sm transition-colors",
                  type === value
                    ? "border-primary/60 bg-primary/10 text-foreground"
                    : "border-border text-subtle-foreground hover:bg-accent",
                )}
              >
                {t(TYPE_LABEL_KEY[value])}
              </button>
            ))}
          </div>
          <label className="flex flex-col gap-1.5 text-sm">
            <span className="font-medium text-foreground">{t("custom_asset_name")}</span>
            <Input value={name} onChange={(event) => setName(event.target.value)} maxLength={60} />
          </label>
          <label className="flex flex-col gap-1.5 text-sm">
            <span className="font-medium text-foreground">{t("custom_asset_description")}</span>
            <Textarea
              value={description}
              onChange={(event) => setDescription(event.target.value)}
              placeholder={t("custom_asset_description_placeholder")}
              className="min-h-24"
            />
          </label>
          <label className="flex items-center gap-2 text-sm text-subtle-foreground">
            <input type="checkbox" checked={generate} onChange={(event) => setGenerate(event.target.checked)} />
            {t("custom_asset_generate_now")}
          </label>
          {error ? (
            <p role="alert" className="text-sm text-destructive">
              {error}
            </p>
          ) : null}
          </div>
        </DialogBody>
        <DialogFooter>
          <Button variant="ghost" onClick={close} disabled={saving}>
            {t("common:cancel")}
          </Button>
          <Button onClick={() => void submit()} disabled={saving}>
            {saving ? <Loader2 aria-hidden className="animate-spin" /> : <Plus aria-hidden />}
            {t("custom_create")}
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}

export interface AssetPickerDialogProps {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  project: ProjectData | null | undefined;
  value: { characters: string[]; scenes: string[]; props: string[] };
  onConfirm: (next: { characters: string[]; scenes: string[]; props: string[] }) => void;
}

/** 引用资产：勾选本镜引用的角色 / 场景 / 道具。 */
export function AssetPickerDialog({ open, onOpenChange, project, value, onConfirm }: AssetPickerDialogProps) {
  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent>
        {open ? (
          <AssetPickerBody project={project} value={value} onConfirm={onConfirm} onClose={() => onOpenChange(false)} />
        ) : null}
      </DialogContent>
    </Dialog>
  );
}

/** 弹层每次打开重新挂载，勾选状态从外部当前引用初始化，不需要 effect 同步。 */
function AssetPickerBody({
  project,
  value,
  onConfirm,
  onClose,
}: {
  project: ProjectData | null | undefined;
  value: { characters: string[]; scenes: string[]; props: string[] };
  onConfirm: AssetPickerDialogProps["onConfirm"];
  onClose: () => void;
}) {
  const { t } = useTranslation("dashboard");
  const [draft, setDraft] = useState(value);

  const toggle = (type: AssetType, name: string) => {
    setDraft((current) => {
      const field = type === "character" ? "characters" : type === "scene" ? "scenes" : "props";
      const selected = current[field].includes(name);
      return {
        ...current,
        [field]: selected ? current[field].filter((item) => item !== name) : [...current[field], name],
      };
    });
  };

  const assets = projectAssetRefs(project);
  const groups = ASSET_TYPES.map((type) => ({
    type,
    items: assets.filter((asset) => asset.type === type),
  }));

  return (
    <>
      <DialogHeader>
        <DialogTitle>{t("custom_reference_assets")}</DialogTitle>
        <DialogDescription>{t("custom_reference_assets_hint")}</DialogDescription>
      </DialogHeader>
      <DialogBody>
        <div className="relative flex max-h-[60vh] flex-col gap-4 overflow-y-auto">
          {groups.map((group) => (
            <section key={group.type} className="flex flex-col gap-2">
              <h3 className="text-xs font-medium text-subtle-foreground">{t(TYPE_LABEL_KEY[group.type])}</h3>
              {group.items.length === 0 ? (
                <p className="text-xs text-muted-foreground">{t("custom_asset_group_empty")}</p>
              ) : (
                <div className="grid grid-cols-2 gap-1.5">
                  {group.items.map((asset) => {
                    const selected =
                      group.type === "character"
                        ? draft.characters.includes(asset.name)
                        : group.type === "scene"
                          ? draft.scenes.includes(asset.name)
                          : draft.props.includes(asset.name);
                    return (
                      <button
                        key={asset.name}
                        type="button"
                        onClick={() => toggle(group.type, asset.name)}
                        className={cn(
                          "flex min-w-0 items-center gap-2 rounded-md border px-2 py-1.5 text-left text-sm transition-colors",
                          selected
                            ? "border-primary/60 bg-primary/10 text-foreground"
                            : "border-border text-subtle-foreground hover:bg-accent",
                        )}
                      >
                        <span className="flex size-4 shrink-0 items-center justify-center rounded-sm border border-border">
                          {selected ? "✓" : ""}
                        </span>
                        <span className="truncate">{asset.name}</span>
                      </button>
                    );
                  })}
                </div>
              )}
            </section>
          ))}
        </div>
      </DialogBody>
      <DialogFooter>
        <Button variant="ghost" onClick={onClose}>
          {t("common:cancel")}
        </Button>
        <Button
          onClick={() => {
            onConfirm(draft);
            onClose();
          }}
        >
          {t("custom_confirm")}
        </Button>
      </DialogFooter>
    </>
  );
}

export interface GenerateAllDialogProps {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  scenes: DramaScene[];
  /** 每镜视频预估费用；没有估价时为空。 */
  cost?: Record<string, number> | null;
  onConfirm: () => Promise<void> | void;
}

/** 批量生成前确认范围与预计费用。 */
export function GenerateAllDialog({ open, onOpenChange, scenes, cost, onConfirm }: GenerateAllDialogProps) {
  const { t } = useTranslation("dashboard");
  const [submitting, setSubmitting] = useState(false);
  const costEntries = Object.entries(cost ?? {});
  const costText = costEntries.length
    ? formatCost(Object.fromEntries(costEntries.map(([currency, amount]) => [currency, amount])))
    : null;

  return (
    <Dialog open={open} onOpenChange={(next) => !submitting && onOpenChange(next)}>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>{t("custom_generate_all_title", { count: scenes.length })}</DialogTitle>
          <DialogDescription>
            {costText
              ? t("custom_generate_all_desc_cost", { count: scenes.length, cost: costText })
              : t("custom_generate_all_desc", { count: scenes.length })}
          </DialogDescription>
        </DialogHeader>
        <DialogBody>
          <div className="relative flex max-h-[45vh] flex-col gap-1.5 overflow-y-auto">
            {scenes.map((scene) => (
              <div key={scene.scene_id} className="flex items-center gap-2 text-sm">
                <span className="num w-14 shrink-0 text-xs text-muted-foreground">{scene.scene_id}</span>
                <span className="truncate text-subtle-foreground">
                  {sceneTitle(scene) || t("custom_untitled_shot")}
                </span>
                <span className="num ml-auto text-xs text-muted-foreground">{scene.duration_seconds}s</span>
              </div>
            ))}
          </div>
        </DialogBody>
        <DialogFooter>
          <Button variant="ghost" onClick={() => onOpenChange(false)} disabled={submitting}>
            {t("common:cancel")}
          </Button>
          <Button
            disabled={submitting}
            onClick={() => {
              setSubmitting(true);
              void Promise.resolve(onConfirm())
                .then(() => onOpenChange(false))
                .finally(() => setSubmitting(false));
            }}
          >
            {submitting ? <Loader2 aria-hidden className="animate-spin" /> : null}
            {t("custom_confirm_generate")}
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}
