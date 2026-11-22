export type ShotGridStatus = "draft" | "generating" | "completed" | "confirmed" | "failed";

/** 开放的宫格规格（D-1）：2×2（默认）/ 2×3 / 3×3。 */
export type ShotGridLayout = "2x2" | "2x3" | "3x3";

export interface ShotGridCell {
  index: number;
  /** 本次出图实际使用的逐格文本，只作留证，不可编辑。 */
  prompt: string;
  time_ratio: number;
  /** 景别（全景 / 中景 / 特写…）。 */
  continuity_notes: string;
  image_path: string | null;
  confirmed: boolean;
}

export interface ShotGridPlan {
  id: string;
  episode: number;
  script_file: string;
  shot_id: string;
  rows: number;
  cols: number;
  cells: ShotGridCell[];
  /** 历史逐格镜头文本；当前生成直接使用分镜提示词，不读取该字段。 */
  prompt?: string;
  /** 出图时 `image_prompt.scene` 的指纹；与当前 scene 不一致时提示重新生成。 */
  scene_revision?: string | null;
  composite_path: string | null;
  composite_url?: string;
  status: ShotGridStatus;
  task_id?: string | null;
  created_at: string;
  updated_at: string;
  error_message: string | null;
  cell_paths?: string[];
  confirmed_at?: string | null;
  video_aspect_ratio?: "9:16" | "16:9" | null;
  /** 出图时解析出的目标视频模型 `provider/model`；与项目当前模型不一致时提示重做。 */
  video_backend?: string | null;
  /** 出图时实际使用的参考素材写作 skill 相对路径。 */
  reference_skill?: string | null;
  stale?: boolean;
  /** 该宫格是否是脚本里当前分镜的显式绑定；重切后的旧宫格仍在记录里但为 false，不能生成视频。 */
  bound?: boolean;
}

/** 参考素材弹窗的目标视频模型与参考图预算；K 帧与资产图共享每请求参考图名额。 */
export interface ShotGridVideoModelBudget {
  available: boolean;
  video_backend: string | null;
  label: string | null;
  max_reference_images: number | null;
  asset_count: number;
  /** K 帧优先可用的参考图总名额；资产图使用剩余名额，null 表示无上限。 */
  max_cells: number | null;
  /** 宫格上一次生成时使用的目标模型。 */
  grid_video_backend: string | null;
  model_changed: boolean;
  /** 当前视频模型命中的出图 skill；默认规则为 default。 */
  reference_skill: string;
  reference_skill_id: string;
  reference_skill_label: string | null;
  /** 宫格上一次使用的 skill 与当前选择不一致。 */
  skill_changed: boolean;
  /** 模型解析失败时的问题码；不影响通用口径出图。 */
  problem: string | null;
}

export interface ShotGridVersion {
  id: string;
  status: ShotGridStatus;
  rows: number;
  cols: number;
  updated_at: string | null;
  confirmed_at: string | null;
  cell_count: number;
  composite_url: string | null;
}

/** PUT 保存规格与逐格镜头文本；`prompt` 为 `null` 时保持原值（D-4）。 */
export interface SaveShotGridPayload {
  script_file: string;
  episode: number;
  shot_id: string;
  rows: number;
  cols: number;
  prompt: string | null;
}

/** PUT 只保存逐格文本草稿：不动生成状态与既成宫格图（D-5）。 */
export interface SaveShotGridDraftPayload {
  script_file: string;
  episode: number;
  shot_id: string;
  rows: number;
  cols: number;
  prompt: string;
}
