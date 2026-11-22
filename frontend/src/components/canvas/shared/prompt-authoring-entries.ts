/** 弹窗清单里的一个条目：是否待编写、动态分镜提示词是否已有内容。 */
export interface PromptAuthoringEntry {
  id: string;
  pending: boolean;
  hasContent: boolean;
}

/** 各条目形态的数组键、id 字段与视觉层字段；参考生视频单元的正文即视觉层。 */
const ENTRY_SHAPES: readonly { key: string; idField: string; fields: readonly string[] }[] = [
  { key: "scenes", idField: "scene_id", fields: ["image_prompt"] },
];

function filled(value: unknown): boolean {
  if (typeof value === "string") return value.trim().length > 0;
  if (value && typeof value === "object") return Object.keys(value).length > 0;
  return Boolean(value);
}

/** 弹窗条目当前可用于评测与优化的正文与时长。 */
export interface PromptAuthoringEntryContent {
  text: string;
  durationSeconds: number | null;
}

/** 取一条分镜的提示词正文与时长；没有提示词时返回空串。 */
export function promptAuthoringEntryContent(script: unknown, id: string): PromptAuthoringEntryContent {
  if (!script || typeof script !== "object") return { text: "", durationSeconds: null };
  const record = script as Record<string, unknown>;
  const shape = ENTRY_SHAPES.find((candidate) => Array.isArray(record[candidate.key]));
  if (!shape) return { text: "", durationSeconds: null };
  const items = record[shape.key] as unknown[];
  for (const raw of items) {
    if (!raw || typeof raw !== "object") continue;
    const item = raw as Record<string, unknown>;
    if (item[shape.idField] !== id) continue;
    const prompt = item.image_prompt;
    const text =
      typeof prompt === "string"
        ? prompt.trim()
        : prompt && typeof prompt === "object" && typeof (prompt as { scene?: unknown }).scene === "string"
          ? ((prompt as { scene: string }).scene ?? "").trim()
          : "";
    const duration = item.duration_seconds;
    return {
      text,
      durationSeconds: typeof duration === "number" && Number.isFinite(duration) ? duration : null,
    };
  }
  return { text: "", durationSeconds: null };
}

/** 从正式脚本取出弹窗清单（剧本顺序）。 */
export function promptAuthoringEntries(script: unknown): PromptAuthoringEntry[] {
  if (!script || typeof script !== "object") return [];
  const record = script as Record<string, unknown>;
  const shape = ENTRY_SHAPES.find((candidate) => Array.isArray(record[candidate.key]));
  if (!shape) return [];
  const items = record[shape.key] as unknown[];
  return items.flatMap((raw) => {
    if (!raw || typeof raw !== "object") return [];
    const item = raw as Record<string, unknown>;
    const id = item[shape.idField];
    if (typeof id !== "string" || !id) return [];
    return [
      {
        id,
        pending: item.pending_authoring === true,
        hasContent: shape.fields.some((field) => filled(item[field])),
      },
    ];
  });
}
