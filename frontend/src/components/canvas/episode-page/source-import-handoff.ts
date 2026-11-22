import type { TFunction } from "i18next";

export interface SourceImportHandoff {
  /** 集名连同集 ID 的指称（`episodeAgentRef`）。 */
  episodeRef: string;
  /** 本集原文是否已保存到服务端。 */
  saved: boolean;
  /** 本集是否已有剧本（决定是首次生成还是重写）。 */
  hasScript: boolean;
}

/**
 * 导入原文的「交给 Agent 重写」预填词。
 *
 * 为什么不在这里直接调模型：这条链路的产出要过红果节奏机检（E1/E4/E12/E17/E18），
 * 一次不成需要看具体缺陷再返修，直连调用只会把失败原样抛给用户。交给 Agent 后，
 * 缺陷由 Agent 读懂、返修、复跑，用户只需要看结果。
 */
export function sourceImportHandoffText(t: TFunction, handoff: SourceImportHandoff): string {
  const lines = [
    t(handoff.hasScript ? "dashboard:source_import_agent_rewrite" : "dashboard:source_import_agent_generate", {
      episodeRef: handoff.episodeRef,
    }),
  ];
  if (!handoff.saved) {
    lines.push(t("dashboard:source_import_agent_unsaved_warning"));
  }
  // 直接执行：档位由项目设置决定、机检细节由 skill 处理，不必先讲一遍分析再等确认。
  lines.push(t("dashboard:source_import_agent_rules"));
  return lines.join("\n");
}
