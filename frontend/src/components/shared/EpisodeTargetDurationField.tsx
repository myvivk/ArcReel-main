import { useId } from "react";
import { useTranslation } from "react-i18next";
import { cn } from "cn";
import { Input } from "@/components/ui/input";

/**
 * 单集目标时长（秒）的项目级选择：按篇幅档位给卡片，而不是让人填一个裸数字。
 *
 * 与「默认时长」是两个尺度：那个是单个分镜 / 视频单元的默认秒数（受视频模型档位约束，
 * 落在模型配置栏内），这个是整集成片的期望体量，驱动脚本规划决定本集拆多少个单元。
 * 两者同为软偏好，可被内容需要覆盖；超出目标只提示、不阻断确认与后续生成。
 *
 * 为什么是档位卡片：这个数字不是自由参数，它决定短剧工厂走哪套篇幅制式——
 * `derive_tier`（后端）与 `formatForDuration`（前端）用同一条分界线：``>=150`` 长档、
 * ``<=90`` 漫剧档、其余标准档。填裸数字时这条线在界面上完全不可见，用户填 149 和 150
 * 得到的是两套完全不同的制式（正文体量、拍数下限、是否需要中段小钩都不同），却看不出区别。
 * 卡片把档位显式化，并保留「自定义」承接仍然想要精确秒数的场合。
 */

/** 硬区间（闭区间，秒）：与后端 lib.episode.episode_target_duration 的 is_valid_episode_target_duration 同一把尺。 */
const EPISODE_TARGET_DURATION_MIN = 10;
const EPISODE_TARGET_DURATION_MAX = 600;

/** 档位分界线：与后端 ``lib.script.source_import.derive_tier`` 逐字一致。 */
const LONG_TIER_THRESHOLD = 150;
const MANJU_TIER_THRESHOLD = 90;

export type EpisodeDurationTier = "manju" | "standard" | "long";

/** 秒数落在哪个篇幅档位；null（不设目标）按标准档。 */
export function durationTierFor(seconds: number | null): EpisodeDurationTier {
  if (seconds === null) return "standard";
  if (seconds >= LONG_TIER_THRESHOLD) return "long";
  if (seconds <= MANJU_TIER_THRESHOLD) return "manju";
  return "standard";
}

/** 该值是否可提交（null = 未设目标，合法）。 */
export function isValidEpisodeTargetDuration(value: number | null): boolean {
  if (value === null) return true;
  return (
    Number.isInteger(value) &&
    value >= EPISODE_TARGET_DURATION_MIN &&
    value <= EPISODE_TARGET_DURATION_MAX
  );
}

/** 卡片预设：每个档位给一个代表值，点选即写入该秒数。 */
const TIER_PRESETS: readonly { tier: EpisodeDurationTier; seconds: number }[] = [
  { tier: "manju", seconds: 75 },
  { tier: "standard", seconds: 105 },
  { tier: "long", seconds: 180 },
];

export interface EpisodeTargetDurationFieldProps {
  value: number | null;
  onChange: (next: number | null) => void;
}

function cardClass(selected: boolean): string {
  return cn(
    "flex cursor-pointer flex-col gap-0.5 rounded-lg border px-3 py-2.5 text-left transition-colors has-focus-visible:ring-3 has-focus-visible:ring-ring/50",
    selected
      ? "border-primary/50 bg-primary/10 text-foreground"
      : "border-border text-subtle-foreground hover:text-foreground",
  );
}

export function EpisodeTargetDurationField({ value, onChange }: EpisodeTargetDurationFieldProps) {
  const { t } = useTranslation("dashboard");
  const idBase = useId();
  const activeTier = durationTierFor(value);
  // 预设值之外的一切取值都算自定义，包括「不设目标」（null）。
  const isPreset = TIER_PRESETS.some((preset) => preset.seconds === value);
  const custom = !isPreset;

  return (
    <div className="flex flex-col gap-1.5">
      <fieldset>
        <legend className="text-xs font-medium text-muted-foreground">
          {t("episode_target_duration_label")}
        </legend>
        <div className="mt-1.5 flex flex-wrap gap-2.5">
          {TIER_PRESETS.map((preset) => {
            const selected = !custom && value === preset.seconds;
            return (
              <label key={preset.tier} className={cardClass(selected)}>
                <input
                  type="radio"
                  name={`${idBase}-duration`}
                  value={preset.seconds}
                  checked={selected}
                  onChange={() => onChange(preset.seconds)}
                  className="sr-only"
                />
                <span className="text-sm">
                  {t(`episode_target_duration_tier_${preset.tier}`)}
                </span>
                <span className="text-xs text-muted-foreground">
                  {t("episode_target_duration_tier_seconds", { seconds: preset.seconds })}
                </span>
              </label>
            );
          })}
          <label className={cardClass(custom)}>
            <input
              type="radio"
              name={`${idBase}-duration`}
              value="custom"
              checked={custom}
              onChange={() => onChange(value ?? EPISODE_TARGET_DURATION_MIN)}
              className="sr-only"
            />
            <span className="text-sm">{t("episode_target_duration_tier_custom")}</span>
            <span className="text-xs text-muted-foreground">
              {custom && value !== null
                ? t("episode_target_duration_tier_seconds", { seconds: value })
                : t("episode_target_duration_tier_custom_hint")}
            </span>
          </label>
        </div>
      </fieldset>

      {custom ? (
        <div className="flex items-center gap-2">
          <Input
            id={`${idBase}-custom`}
            type="number"
            inputMode="numeric"
            min={0}
            max={EPISODE_TARGET_DURATION_MAX}
            step={1}
            value={value ?? ""}
            onChange={(event) => {
              const raw = event.target.value.trim();
              onChange(raw === "" ? null : Number(raw));
            }}
            className="w-28"
            aria-label={t("episode_target_duration_tier_custom")}
          />
          <span className="text-xs text-muted-foreground">{t("episode_target_duration_unit")}</span>
        </div>
      ) : null}

      {!isValidEpisodeTargetDuration(value) ? (
        <p className="text-xs text-destructive">
          {t("episode_target_duration_out_of_range", {
            min: EPISODE_TARGET_DURATION_MIN,
            max: EPISODE_TARGET_DURATION_MAX,
          })}
        </p>
      ) : (
        <p className="text-xs text-muted-foreground">
          {t(`episode_target_duration_tier_${activeTier}_desc`)}
        </p>
      )}
    </div>
  );
}
