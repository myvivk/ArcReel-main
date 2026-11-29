import { useShallow } from "zustand/react/shallow";
import { useTasksStore } from "@/stores/tasks-store";
import { RenderTaskProgress } from "@/components/shared/RenderTaskProgress";

/** Agent and Web submissions share the same persisted queue and live task snapshots. */
export function ActiveRenderTasks({ projectName, timelineId, episode }: { projectName: string; timelineId: string; episode: number }) {
  const tasks = useTasksStore(useShallow((state) => state.tasks.filter((task) => {
    if (task.project_name !== projectName || task.task_type !== "render_final_cut" ||
        (task.status !== "queued" && task.status !== "running")) return false;
    if (task.payload.timeline_id === timelineId) return true;
    const automatic = task.payload.auto_edit;
    return typeof automatic === "object" && automatic !== null && "episode" in automatic && automatic.episode === episode;
  })));
  if (tasks.length === 0) return null;
  return <div className="relative flex max-h-48 shrink-0 flex-col gap-2 overflow-y-auto px-4 pb-2">
    {tasks.map((task) => <RenderTaskProgress key={task.task_id} task={task} />)}
  </div>;
}
