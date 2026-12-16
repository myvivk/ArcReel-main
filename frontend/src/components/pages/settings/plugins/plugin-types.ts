export const WORKFLOW_STAGES = ["script", "assets", "storyboard", "prompts", "references", "video"] as const;
export type WorkflowStage = typeof WORKFLOW_STAGES[number];

export interface PluginManifest {
  schema_version: 1;
  id: string;
  name: string;
  version: string;
  description: string;
  skills: { name: string; path: string; workflow_files: string[] }[];
  workflow_stages?: WorkflowStage[];
  mcp: { transport: "builtin" | "stdio" | "http" | "sse"; command?: string | null; args: string[]; url?: string | null; env_refs: Record<string, string>; header_refs: Record<string, string>; tools: string[] } | null;
  requires: string[];
  consumers: ("agent" | "workflow")[];
}

export interface PluginItem {
  manifest: PluginManifest;
  builtin: boolean;
  origin: "imported" | "created";
  installed: boolean;
  enabled: boolean;
  effective: boolean;
  project_loaded: boolean | null;
  project_enabled: boolean | null;
  project_override: boolean;
  versions: string[];
  reason: string | null;
  dependents: string[];
}

export interface PluginCatalogue { revision: number; items: PluginItem[] }

export interface SkillDraft {
  id: string;
  name: string;
  description: string;
  version: string;
  body: string;
  requires: string[];
  workflow_stages?: WorkflowStage[];
}
