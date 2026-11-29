"""Agent entry point for one queued automatic editing and final-cut delivery task."""

from __future__ import annotations

from dataclasses import replace
from typing import Any

from pydantic import BaseModel, ConfigDict, Field
from pydantic.json_schema import SkipJsonSchema

from lib.edit_timeline.errors import EditTimelineError
from lib.edit_timeline.model import RevisionAuthor
from lib.edit_timeline.service import EditTimelineService
from lib.edit_timeline.sources import load_episode_script_units
from lib.edit_timeline.store import EditTimelineStore
from lib.final_cut.basis import BURNED_SUBTITLES, NO_SUBTITLES
from lib.final_cut.errors import FinalCutError
from lib.final_cut.seam_plan import SeamPlan, seam_operations
from lib.final_cut.service import FinalCutService
from lib.generation.generation_batch import GenerationBatchReadModel
from lib.jianying_draft.basis import DraftNarration
from server.agent_toolset.envelope import json_value
from server.media_tools.context import tool_error, tool_problem
from server.media_tools.final_cuts import FinalCutToolResult, final_cut_download_url
from server.media_tools.render_submission import submit_render_task
from server.services.tasks.render_tasks import final_cut_task_request
from server.tool_runtime import CallerContext, ProjectScope, Services, ToolOutcome, ToolProblem, ToolRequest


class AutoEditEpisodeRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    episode: int = Field(ge=1, description="要自动剪辑并交付成片的集 ID")
    seam_plan: SeamPlan = Field(
        description="主 Agent 看过所有接缝后的一次剪辑计划；保留也须记录理由。先 inspect_timeline_seams，再提交，不需要用户手动操作"
    )
    timeline: str | SkipJsonSchema[None] = Field(
        default=None,
        min_length=1,
        description="源时间线；须与 seam_plan.timeline 相同，省略取 seam_plan.timeline。先用 create_timeline 创建缺少的时间线",
    )
    name: str = Field(default="自动成片", min_length=1, max_length=30, description="新时间线名称；同名时自动加序号")
    bgm_id: str | SkipJsonSchema[None] = Field(
        default=None, min_length=1, description="可选，list_bgm 返回的现有配乐；省略保留已有配乐"
    )
    narration: DraftNarration | SkipJsonSchema[None] = Field(
        default=None, description="旁白版本，省略遵循项目设置；不会自动购买或生成缺失配音"
    )
    burn_subtitles: bool = Field(default=True)


class AutoEditToolResult(FinalCutToolResult):
    auto_edit: dict[str, Any]


type AutoEditValue = AutoEditToolResult | GenerationBatchReadModel


async def auto_edit_episode(
    request: ToolRequest[AutoEditEpisodeRequest], scope: ProjectScope, caller: CallerContext, services: Services
) -> ToolOutcome[AutoEditValue]:
    value = request.value
    service = EditTimelineService(services.projects)
    author = RevisionAuthor(
        kind="arcreel_agent" if caller.source == "embedded" else "external_agent", user_id=caller.user_id
    )
    try:
        timelines = await service.list_timelines(scope.project_name, episode=value.episode)
        used = {item.name for item in timelines}
        name = value.name
        suffix = 2
        while name in used:
            name = f"{value.name} {suffix}"
            suffix += 1
        source_id = value.timeline or value.seam_plan.timeline
        if source_id != value.seam_plan.timeline:
            return tool_problem("源时间线与接缝计划不一致", code="revision_conflict")
        source = await service.read(scope.project_name, source_id)
        if (
            source.revision != value.seam_plan.revision
            or {c.unit_id: c.video_version for c in source.clips} != value.seam_plan.video_versions
        ):
            return tool_problem("接缝计划的时间线修订或视频版本已变化，请重新读取", code="revision_conflict")
        document = EditTimelineStore(services.projects, scope.project_name).find(source_id)
        if document.latest.number != source.revision:
            return tool_problem("时间线已变化，请重新读取接缝", code="revision_conflict")
        script = load_episode_script_units(services.projects, scope.project_name, source.timeline.episode)
        seam_operations(value.seam_plan, source, document.latest.content, script)
        if source.timeline.episode != value.episode:
            return tool_problem("源时间线不属于指定集", code="episode_not_found")
        timeline = await service.copy(scope.project_name, source_id, revision=source.revision, name=name, author=author)
        check = await FinalCutService(services.projects).check(
            scope.project_name,
            timeline.timeline.id,
            revision=timeline.revision,
            narration=value.narration,
            subtitles=BURNED_SUBTITLES if value.burn_subtitles else NO_SUBTITLES,
        )
        render_request = final_cut_task_request(
            episode=check.episode, timeline_id=check.timeline_id, revision=check.revision, variant=check.variant
        )
        render_request = replace(
            render_request,
            payload={
                **render_request.payload,
                "auto_edit": {
                    "bgm_id": value.bgm_id,
                    "author_kind": author.kind,
                    "episode": value.episode,
                    "name": timeline.timeline.name,
                    "seam_plan": value.seam_plan.model_copy(
                        update={"timeline": timeline.timeline.id, "revision": timeline.revision}
                    ).model_dump(mode="json"),
                },
            },
        )
        submission = await submit_render_task(
            render_request, operation="auto_edit_episode", scope=scope, caller=caller, services=services
        )
    except (EditTimelineError, FinalCutError) as exc:
        return tool_problem(str(exc), code=exc.code, params=exc.params or None)
    except Exception as exc:
        return tool_error("auto_edit_episode", exc)
    if isinstance(submission, ToolProblem):
        return ToolOutcome(problem=submission)
    if submission.problem:
        return ToolOutcome(problem=submission.problem)
    if submission.result is None:
        return ToolOutcome(value=submission.batch)
    result = submission.result
    return ToolOutcome(
        value=AutoEditToolResult(
            final_cut=result["final_cut"],
            batch_id=submission.batch.batch_id,
            download_url=final_cut_download_url(
                scope.project_name, result["file_path"], result["final_cut"]["version"]
            ),
            auto_edit=result.get("auto_edit", {}),
        )
    )


def auto_edit_projection(value: AutoEditValue) -> dict[str, Any]:
    return {"generation_batch": json_value(value)} if isinstance(value, GenerationBatchReadModel) else json_value(value)


def auto_edit_summary(value: AutoEditValue) -> str | None:
    if isinstance(value, GenerationBatchReadModel):
        return None
    return f"自动成片已完成：{value.final_cut.acceptance.video_duration} 秒；下载：{value.download_url}"
