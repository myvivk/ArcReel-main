import type { TFunction } from "i18next";
import type { ReferenceReviewResponse, StoryboardScoreRow } from "@/types/review";

interface PromptAuthoringHandoff {
  /** 集名连同集 ID 的指称（`episodeAgentRef`）。 */
  episodeRef: string;
  /** 已成文的范围：「全部待编写的 N 条」或逐条 ID。 */
  scopeLabel: string;
  rewrite: boolean;
  instructions: string;
}

/** 提示词编写「交给 Agent」时预填进输入框的文本；弹窗与制作进度面板共用。 */
export function promptAuthoringHandoffText(t: TFunction, handoff: PromptAuthoringHandoff): string {
  const lines = [
    t("dashboard:prompt_authoring_agent_prefill", { episodeRef: handoff.episodeRef, scope: handoff.scopeLabel }),
    t("dashboard:prompt_authoring_agent_prefill_image"),
    handoff.rewrite
      ? t("dashboard:prompt_authoring_agent_prefill_rewrite")
      : t("dashboard:prompt_authoring_agent_prefill_fill"),
  ];
  const instructions = handoff.instructions.trim();
  if (instructions) {
    lines.push(t("dashboard:prompt_authoring_agent_prefill_instructions", { instructions }));
  }
  return lines.join("\n");
}

interface PromptOptimizationHandoff {
  /** 集名连同集 ID 的指称（`episodeAgentRef`）。 */
  episodeRef: string;
  /** 要优化的分镜 ID。 */
  entryId: string;
  durationSeconds: number | null;
  promptText: string;
  review: StoryboardScoreRow | null;
  verdictLabel: string;
  /** 维度 ID 的本地化名称。 */
  dimensionLabel: (id: string) => string;
}

/** 提示词优化「交给 Agent」时预填进输入框的文本：原提示词 + 评测缺陷 + 返修要求。 */
export function promptOptimizationHandoffText(t: TFunction, handoff: PromptOptimizationHandoff): string {
  const lines = [
    t("dashboard:prompt_authoring_optimize_agent_prefill", {
      episodeRef: handoff.episodeRef,
      entryId: handoff.entryId,
    }),
    t("dashboard:prompt_authoring_optimize_agent_prefill_tool"),
    t("dashboard:prompt_authoring_optimize_agent_prefill_original", { prompt: handoff.promptText }),
  ];
  if (handoff.review) {
    lines.push(
      t("dashboard:prompt_authoring_optimize_agent_prefill_review", {
        score: handoff.review.score,
        max: handoff.review.max,
        verdict: handoff.verdictLabel,
      }),
    );
    const findings = [
      ...handoff.review.dimensions.flatMap((dimension) =>
        dimension.findings.map((finding) => `${handoff.dimensionLabel(dimension.id)}：${finding}`),
      ),
      ...handoff.review.defects.map((defect) => `[${defect.severity}] ${defect.message}`),
    ];
    if (findings.length) {
      lines.push(t("dashboard:prompt_authoring_optimize_agent_prefill_findings", { findings: findings.join("\n") }));
    }
    if (handoff.review.advice.length) {
      lines.push(
        t("dashboard:prompt_authoring_optimize_agent_prefill_advice", {
          advice: handoff.review.advice.join("\n"),
        }),
      );
    }
  }
  lines.push(
    t("dashboard:prompt_authoring_optimize_agent_prefill_rules", {
      duration: handoff.durationSeconds ?? "?",
    }),
  );
  lines.push(t("dashboard:prompt_authoring_optimize_agent_prefill_confirm"));
  return lines.join("\n");
}

interface ReferenceRerenderHandoff {
  /** 集名连同集 ID 的指称（`episodeAgentRef`）。 */
  episodeRef: string;
  shotId: string;
  scriptFile: string;
  /** 该分镜的参考素材评测结果；读不到时为 null。 */
  review: ReferenceReviewResponse | null;
  verdictLabel: string;
  /** 维度 ID 的本地化名称。 */
  dimensionLabel: (id: string) => string;
}

/**
 * 参考素材重出「交给 Agent」时预填进输入框的文本。
 *
 * 只重出、不改提示词：K 帧按当前 `image_prompt.scene` 重画。K 帧是同一张联合图切出来的，
 * 单格修补会因为与其余三格不连贯而失去意义，`edit_images` 也不接受宫格资源类型，所以
 * 「图有问题就改图」在这个产物上没有可用的局部编辑通路——能选的只有「按原提示词重出」
 * 和「先改提示词再重出」两种。
 *
 * 与只读评测预填的区别：这个要动付费生成，所以明确要求先确认再执行。
 */
export function referenceRerenderHandoffText(t: TFunction, handoff: ReferenceRerenderHandoff): string {
  const lines = [
    t("dashboard:review_reference_rerender_prefill", {
      episodeRef: handoff.episodeRef,
      shotId: handoff.shotId,
      scriptFile: handoff.scriptFile,
    }),
  ];
  if (handoff.review) {
    lines.push(
      t("dashboard:prompt_authoring_optimize_agent_prefill_review", {
        score: handoff.review.score,
        max: handoff.review.max,
        verdict: handoff.verdictLabel,
      }),
    );
    const findings = [
      ...handoff.review.dimensions.flatMap((dimension) =>
        dimension.findings.map((finding) => `${handoff.dimensionLabel(dimension.id)}：${finding}`),
      ),
      ...handoff.review.defects.map((defect) => `[${defect.severity}] ${defect.message}`),
    ];
    if (findings.length) {
      lines.push(t("dashboard:prompt_authoring_optimize_agent_prefill_findings", { findings: findings.join("\n") }));
    }
    if (handoff.review.advice.length) {
      lines.push(
        t("dashboard:prompt_authoring_optimize_agent_prefill_advice", { advice: handoff.review.advice.join("\n") }),
      );
    }
  }
  lines.push(t("dashboard:review_reference_rerender_prefill_rules"));
  lines.push(t("dashboard:review_reference_rerender_prefill_confirm"));
  return lines.join("\n");
}
