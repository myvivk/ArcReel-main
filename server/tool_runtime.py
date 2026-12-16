"""Host-independent ArcReel tool handlers and their typed call contract."""

from __future__ import annotations

import asyncio
import copy
import functools
import hashlib
import json
import math
import os
import re
import stat
import time
from collections.abc import Awaitable, Callable, Mapping, Sequence
from dataclasses import dataclass, field, replace
from pathlib import Path, PurePosixPath
from typing import Annotated, Any, Literal

from openai import APIConnectionError
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator
from pydantic.json_schema import SkipJsonSchema

from lib.artifacts.artifact_activation import ArtifactCurrencyResolver, active_artifact_currency_resolver
from lib.backends.providers import CallPurpose
from lib.backends.text_backends.base import (
    TextGenerationRequest as TextBackendRequest,
)
from lib.backends.text_backends.base import (
    TextOutputTruncatedError,
    TextTaskType,
)
from lib.backends.text_generator import TextGenerator
from lib.config.resolver import ConfigResolver, caps_generation_mode, video_bucket_for_request
from lib.db import async_session_factory
from lib.episode.episode_ids import describe_episode_for_agent
from lib.episode.episode_paths import (
    DRAMA_SCRIPT_PLAN_QUARANTINE_FILENAME,
    NARRATION_SCRIPT_PLAN_QUARANTINE_FILENAME,
    REFERENCE_VIDEO_PROMPT_AUTHORING_QUARANTINE_FILENAME,
    REFERENCE_VIDEO_SCRIPT_PLAN_FILENAME,
    REFERENCE_VIDEO_SCRIPT_PLAN_LEGACY_FILENAME,
    REFERENCE_VIDEO_SCRIPT_PLAN_QUARANTINE_FILENAME,
    SCRIPT_PLAN_FILENAMES,
    SCRIPT_PLAN_LEGACY_FILENAMES,
)
from lib.episode.episode_target_duration import (
    EPISODE_TARGET_DURATION_FIELD,
    MAX_EPISODE_TARGET_DURATION,
    MIN_EPISODE_TARGET_DURATION,
    is_valid_episode_target_duration,
)
from lib.generation.generation_batch import (
    GenerationBatchReadModel,
    GenerationBatchRequestedItem,
    GenerationBatchRequestSnapshot,
    build_generation_batch_admission,
)
from lib.generation.generation_queue import (
    ActiveTaskRequestConflict,
    GenerationBatchNotFound,
    GenerationQueue,
    cleanup_fresh_generation_batch,
    get_generation_queue,
    text_task_request_facts,
)
from lib.generation.generation_queue_client import (
    BatchTaskResult,
    TaskSpec,
    WorkerOfflineError,
    enqueue_task_only,
    submit_generation_batch,
    wait_for_task,
)
from lib.generation.generation_result import (
    GenerationAction,
    GenerationBatchResult,
    GenerationProblem,
    GenerationSelectionMode,
    GenerationTargetState,
    encode_generation_problem,
    enqueue_problem,
    migration_problem,
    problem_from_task_failure,
)
from lib.generation.video_request_facts import VideoRequestFactsError, VideoRequestFactsFailure
from lib.i18n import _
from lib.infra.async_thread import run_sync_transaction as _run_sync_transaction
from lib.infra.content_digest import prefixed, prefixed_canonical_json_digest
from lib.infra.data_root_layout import DataRootLayout
from lib.infra.path_safety import safe_join
from lib.infra.schema_guards import is_str
from lib.project.asset_merge import (
    MERGEABLE_ASSET_TYPES,
    AssetMergeEpisodeImpact,
    AssetMergeNotFoundError,
    AssetMergeRejectedError,
    AssetMergeReport,
)
from lib.project.asset_types import ASSET_SPECS
from lib.project.project_manager import ProjectManager
from lib.project.project_migration_failure import (
    MigrationFailureRecord,
    ProjectMigrationError,
    load_migration_failure,
)
from lib.project.project_migration_guard import project_migration_failure
from lib.project.project_migrations import migrate_project_with_verdict
from lib.script.grid.keyframe_parser import shot_scene_text
from lib.script.prompt_quality_review import review_timed_prompt
from lib.script.script_batch_edit import (
    ScriptBatchEditCommand,
    ScriptBatchEditLocation,
    ScriptBatchEditor,
    ScriptBatchEditProblem,
    ScriptBatchEditResult,
    script_revision,
)
from lib.script.script_editor import (
    ScriptEditError,
    insert_segment,
    move_segment,
    patch_field,
    remove_segment,
    resolve_items,
    split_segment,
)
from lib.script.storyboard_sequence import get_storyboard_items
from lib.speech.character_voice import VALID_CHARACTER_VOICE_BINDINGS
from lib.speech.narration_config import (
    POST_PRODUCTION,
    NarrationConfigError,
    NarrationDelivery,
    validate_project_narration_config,
)
from lib.speech.speech_composition import SpeechProblemCode
from lib.workflow.workflow_plan import (
    WorkflowPlan,
    WorkflowPlanRequest,
)
from lib.workflow.workflow_state import WorkflowRequestError
from server.agent_runtime.tool_progress import ProgressReporter
from server.request_types import (
    EPISODE_ID_DESCRIPTION,
    PositiveEpisode,
)
from server.services.admission.prompt_preview import ItemPromptPreview, ScriptItemNotFound, preview_item_prompts
from server.services.admission.video_batch_admission import generation_action_for
from server.services.project.episode_id_records import recorded_episode_ids_on
from server.services.project.narration_settings import NarrationSettingsInput, new_project_narration_fields
from server.services.project.workflow_planner import WorkflowPlanner
from server.services.short_drama_generation import build_factory_messages, episode_speech_estimate
from server.services.tasks.video_caps import (
    capability_request_facts,
    duration_constraints_payload,
)
from server.text_generation import (
    MAX_INSTRUCTIONS_LEN,
    OperationNotAdmittedError,
    PromptOverwriteRequiredError,
    TextGenerationError,
    TextGenerationRequest,
    TextGenerationResult,
    prompt_authoring_preflight,
)
from server.text_generation import (
    generate_episode_script as generate_episode_script_handler,
)


@dataclass(frozen=True, slots=True)
class ToolRequest[RequestT]:
    value: RequestT


@dataclass(frozen=True, slots=True)
class ProjectScope:
    project_name: str
    data_root: Path


type BatchWaiter = Callable[..., Awaitable[tuple[list[BatchTaskResult], list[BatchTaskResult]]]]


@dataclass(frozen=True, slots=True)
class CallerContext:
    """调用方身份与宿主。

    ``source`` 决定长任务阻塞还是即返：``embedded`` 由 ``batch_waiter`` 入队并等到批次终态，
    ``mcp`` 与 Web 的 ``webui`` 提交后立即返回批次句柄、不需要等待器。

    ``report_progress`` 是宿主注入的逐轮进度回调：只有内嵌 Agent 会话会注入（写事件日志
    供用户实时看到质量闸返修）；Web / 远程 MCP / 单测保持 ``None``，行为不变。
    """

    user_id: str
    source: Literal["embedded", "mcp", "webui"]
    batch_waiter: BatchWaiter | None = None
    report_progress: ProgressReporter | None = None
    # 内嵌 Agent 会话的稳定 ID；文本工具用它关联并在会话中断时结算 pending 调用。
    session_id_provider: Callable[[], str | None] | None = None

    @property
    def session_id(self) -> str | None:
        return self.session_id_provider() if self.session_id_provider is not None else None

    def waiting_with(self, **options: Any) -> CallerContext:
        """给等待器绑定额外选项（如 ``on_enqueued`` / ``stop_on_failure``）；没有等待器时原样返回。"""
        if self.batch_waiter is None:
            return self
        return replace(self, batch_waiter=functools.partial(self.batch_waiter, **options))


@dataclass(frozen=True, slots=True)
class Services:
    projects: ProjectManager
    workflow_planner: WorkflowPlanner
    capabilities: ConfigResolver
    queue: GenerationQueue = field(default_factory=get_generation_queue)

    @classmethod
    def defaults(cls, projects: ProjectManager) -> Services:
        """生产缺省协作者：该项目管理器的工作流规划器、读数据库的配置解析器与全局生成队列。"""
        return cls(
            projects=projects,
            workflow_planner=WorkflowPlanner(projects),
            capabilities=ConfigResolver(async_session_factory),
        )


@dataclass(frozen=True, slots=True)
class ToolProblem:
    code: str
    detail: str
    action: str | None = None
    params: dict[str, Any] | None = None

    def model_dump(self, *, mode: str = "python") -> dict[str, Any]:
        del mode
        payload: dict[str, Any] = {"code": self.code, "detail": self.detail}
        if self.action is not None:
            payload["action"] = self.action
        if self.params is not None:
            payload["params"] = self.params
        return payload


@dataclass(frozen=True, slots=True)
class ToolOutcome[ResultT]:
    value: ResultT | None = None
    problem: ToolProblem | None = None


class GenerationBatchToolRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    batch_id: str = Field(min_length=1, description="生成批次 id，取自生成工具返回的 generation_batch.batch_id")


@dataclass(frozen=True, slots=True)
class MediaGenerationSubmission:
    batch: GenerationBatchReadModel
    successes: list[BatchTaskResult] | None = None
    failures: list[BatchTaskResult] | None = None


async def submit_media_generation(
    *,
    scope: ProjectScope,
    caller: CallerContext,
    services: Services,
    operation: str,
    preflight: GenerationBatchResult,
    pending_ids: list[str],
    specs: list[TaskSpec],
    states: dict[str, GenerationTargetState] | None = None,
    admission: dict[str, dict[str, Any]] | None = None,
    dependencies: Mapping[str, str] | None = None,
) -> MediaGenerationSubmission:
    """提交一批媒体生成：远程调用方即返批次句柄，内嵌调用方经 ``caller.batch_waiter`` 等到批次终态。

    ``dependencies`` 记下批内先后：某单元要等同批另一单元的任务成功后才执行（其 ``TaskSpec``
    经 ``dependency_resource_id`` 指向那个单元），前置失败时它不提交给供应商。
    """
    requested, blocked = build_generation_batch_admission(
        preflight=preflight,
        pending_ids=pending_ids,
        states=states,
        admission=admission,
        dependencies=dependencies,
    )
    if caller.source != "embedded":
        batch, _enqueued, _enqueue_failures = await submit_generation_batch(
            project_name=scope.project_name,
            operation=operation,
            requested=requested,
            blocked=blocked,
            specs=specs,
            source=caller.source,
            user_id=caller.user_id,
            queue=services.queue,
        )
        return MediaGenerationSubmission(batch=batch)
    batch_id = await services.queue.create_generation_batch(
        project_name=scope.project_name,
        operation=operation,
        requested=requested,
        blocked=blocked,
        source=caller.source,
        user_id=caller.user_id,
    )
    try:
        waiter = caller.batch_waiter
        if waiter is None:
            raise ValueError("embedded media generation requires a batch waiter")
        if specs:
            successes, failures = await waiter(
                project_name=scope.project_name,
                specs=specs,
                batch_id=batch_id,
                queue=services.queue,
                user_id=caller.user_id,
            )
        else:
            successes, failures = [], []
        settled = await services.queue.get_generation_batch(
            project_name=scope.project_name,
            batch_id=batch_id,
            user_id=caller.user_id,
        )
        return MediaGenerationSubmission(batch=settled, successes=successes, failures=failures)
    except BaseException as failure:
        await cleanup_fresh_generation_batch(
            services.queue,
            project_name=scope.project_name,
            batch_id=batch_id,
            user_id=caller.user_id,
            failure=failure,
        )
        raise


async def get_generation_batch(
    request: ToolRequest[GenerationBatchToolRequest],
    scope: ProjectScope,
    _caller: CallerContext,
    services: Services,
) -> ToolOutcome[Any]:
    try:
        resolver: ArtifactCurrencyResolver | None = None
        try:
            project = await asyncio.to_thread(services.projects.load_project, scope.project_name)
            resolver = active_artifact_currency_resolver(
                services.projects.get_project_path(scope.project_name),
                project,
            )
        except ProjectMigrationError:
            pass
        result = await services.queue.get_generation_batch(
            project_name=scope.project_name,
            batch_id=request.value.batch_id,
            user_id=_caller.user_id,
            resolver=resolver,
        )
    except GenerationBatchNotFound as exc:
        return ToolOutcome(problem=ToolProblem("generation_batch_not_found", str(exc)))
    except Exception as exc:
        return ToolOutcome(problem=ToolProblem("internal_error", f"get_generation_batch 失败: {exc}"))
    return ToolOutcome(value=result)


async def cancel_generation_batch(
    request: ToolRequest[GenerationBatchToolRequest],
    scope: ProjectScope,
    _caller: CallerContext,
    services: Services,
) -> ToolOutcome[Any]:
    try:
        result = await services.queue.cancel_generation_batch(
            project_name=scope.project_name,
            batch_id=request.value.batch_id,
            user_id=_caller.user_id,
        )
    except GenerationBatchNotFound as exc:
        return ToolOutcome(problem=ToolProblem("generation_batch_not_found", str(exc)))
    except Exception as exc:
        return ToolOutcome(problem=ToolProblem("internal_error", f"cancel_generation_batch 失败: {exc}"))
    return ToolOutcome(value=result)


class PatchUpdateOperation(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    op: Literal["update"]
    id: str = Field(min_length=1, description="要修改的条目 id（segment_id / scene_id / shot_id / unit_id）")
    fields: dict[str, Any] = Field(
        min_length=1, description="字段路径到新值的映射；嵌套字段用点号路径，如 image_prompt.scene"
    )


class PatchInsertOperation(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    op: Literal["insert"]
    after_id: str | None = Field(
        default=None,
        min_length=1,
        description="新条目插在这个 id 之后；省略或为 null 时插到最前（空脚本的第一条即如此）",
    )
    item: dict[str, Any] = Field(description="新条目的完整内容；id 由系统分配，取本集现有最大序号的下一个号")


class PatchRemoveOperation(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    op: Literal["remove"]
    id: str = Field(min_length=1, description="要删除的条目 id")


class PatchMoveOperation(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    op: Literal["move"]
    id: str = Field(min_length=1, description="要移动的条目 id；条目内容与已生成的媒体随条目一起移动")
    after_id: str | None = Field(
        default=None,
        min_length=1,
        description="移到这个 id 之后；省略或为 null 时移到最前",
    )


class PatchSplitOperation(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    op: Literal["split"]
    id: str = Field(min_length=1, description="要拆分的条目 id；第一段沿用该 id，其余段分配新 id")
    parts: list[dict[str, Any]] = Field(min_length=2, description="拆分后的各段完整内容，按顺序排列，至少两段")


PatchEpisodeScriptOperation = Annotated[
    PatchUpdateOperation | PatchInsertOperation | PatchMoveOperation | PatchRemoveOperation | PatchSplitOperation,
    Field(discriminator="op"),
]


class PatchEpisodeScriptRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    script: str = Field(
        min_length=1, description="剧本纯文件名（不含目录），如 episode_1.json；单集单文件，多集编辑每集一次调用"
    )
    base_revision: str | SkipJsonSchema[None] = Field(
        default=None,
        description=(
            "基线 revision：不知道就省略（不给这个字段），服务端按当前 revision 执行；"
            "千万不要填占位文字或凭空编造，格式不符会被整批拒绝。"
            "要校验并发就传 get_episode_script 返回的原样 revision（sha256-v1: 前缀 + 64 位十六进制），"
            "与当前 revision 不一致时整批以 revision_conflict 拒绝，须重新读取后重试"
        ),
    )
    operations: list[PatchEpisodeScriptOperation] = Field(
        min_length=1,
        description=(
            "按顺序执行的编辑操作，整批原子提交：update / insert / move / remove / split。"
            'update 的结构固定为 {"op": "update", "id": "<条目id>", "fields": {"<字段路径>": "<新值>"}}：'
            "条目 id 写进 id（值如 E66S1，键名就叫 id，不是 unit_id），要改的字段全部写进 fields 映射；"
            "把字段平铺在 operation 上会被整批拒绝"
        ),
    )

    @field_validator("script")
    @classmethod
    def _validate_script(cls, value: str) -> str:
        if "/" in value or "\\" in value or value in (".", ".."):
            raise ValueError(f"script 必须是纯文件名，禁止路径分隔符: {value!r}")
        return value

    @field_validator("base_revision")
    @classmethod
    def _validate_base_revision(cls, value: str | None) -> str | None:
        if value is None:
            return None
        if re.fullmatch(r"sha256-v1:[0-9a-f]{64}", value) is None:
            raise ValueError(
                "base_revision 不是合法 revision：须原样传 get_episode_script 返回的 revision"
                "（sha256-v1: 前缀 + 64 位十六进制），不要自行编造或拼接；"
                "请先调用 get_episode_script 读取本集当前 revision，再原样传入"
            )
        return value


_SPEECH_PROBLEM_CODES = frozenset(code.value for code in SpeechProblemCode)
_REGENERATION_FIELDS = frozenset({"image_prompt"})


class ScriptSpeechProblem(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    code: str
    unit_id: str | None
    locations: tuple[ScriptBatchEditLocation, ...] = ()
    reason: str
    action: str


class ScriptSpeechAdmission(BaseModel):
    """剧本编辑因发声组合被拒时，被点名单元的发声准入；与 ``SpeechAdmission.to_dict()`` 同形。"""

    model_config = ConfigDict(extra="forbid", frozen=True)

    allowed: Literal[False] = False
    unit_id: str | None
    mode: None = None
    problems: tuple[ScriptSpeechProblem, ...]


class ScriptPatchResult(ScriptBatchEditResult):
    """``patch_episode_script`` 的结果：剧本批量编辑结果，加上给 Agent 的后续动作提示。

    - ``regeneration_required_ids``：提交成功且改了 image_prompt 的条目，须紧接着重新生成对应参考素材 / 视频；
    - ``speech_admission``：首个问题属于发声组合时，被点名单元的全部发声问题。
    未绑定 mention 的提示沿用 ``warnings``。
    """

    regeneration_required_ids: tuple[str, ...] = ()
    speech_admission: ScriptSpeechAdmission | None = None


def _regeneration_required_ids(operations: list[PatchEpisodeScriptOperation]) -> tuple[str, ...]:
    return tuple(
        dict.fromkeys(
            operation.id
            for operation in operations
            if isinstance(operation, PatchUpdateOperation)
            and any(field.split(".", 1)[0] in _REGENERATION_FIELDS for field in operation.fields)
        )
    )


def _speech_admission(result: ScriptBatchEditResult) -> ScriptSpeechAdmission | None:
    if not result.problems or result.problems[0].code not in _SPEECH_PROBLEM_CODES:
        return None
    unit_id = result.problems[0].unit_id
    return ScriptSpeechAdmission(
        unit_id=unit_id,
        problems=tuple(
            ScriptSpeechProblem(
                code=problem.code,
                unit_id=problem.unit_id,
                locations=problem.locations,
                reason=problem.reason,
                action=problem.next_action,
            )
            for problem in result.problems
            if problem.unit_id == unit_id
        ),
    )


def _script_patch_result(request: PatchEpisodeScriptRequest, result: ScriptBatchEditResult) -> ScriptPatchResult:
    return ScriptPatchResult(
        **dict(result),
        regeneration_required_ids=_regeneration_required_ids(request.operations) if result.success else (),
        speech_admission=_speech_admission(result),
    )


def _prompt_overwrite_problem(exc: PromptOverwriteRequiredError) -> ToolProblem:
    return ToolProblem("prompt_overwrite_required", str(exc), params={"prompt_overwrite": exc.overwrite})


def truncation_problem(exc: TextOutputTruncatedError) -> ToolProblem:
    """文本模型输出被截断：各文本任务同一个问题码，出路是登记最大输出长度（自定义模型）或换一个文本模型。"""
    return ToolProblem(
        "text_output_truncated",
        str(exc),
        action=GenerationAction.CONFIGURE_PROVIDER,
        params={"provider_id": exc.provider_id or exc.provider, "model": exc.model, "custom_model": exc.custom_model},
    )


def video_facts_problem(failure: VideoRequestFactsFailure, detail: str) -> ToolProblem:
    """视频请求事实解析不出：问题码与参数原样透出，修复指引与批量准入同一映射（多为配置供应商）。"""
    return ToolProblem(
        failure.code,
        detail,
        action=generation_action_for(failure.action),
        params=failure.parameters(),
    )


def _not_admitted_problem(exc: OperationNotAdmittedError) -> ToolProblem:
    """准入不成立的拒绝：``params.reason`` 与制作状态 ``operations`` 里同一操作的理由码一致。"""
    return ToolProblem(
        "operation_not_admitted",
        str(exc),
        action=GenerationAction.FIX_INPUT,
        params={"operation": exc.operation, "reason": exc.reason.value if exc.reason is not None else None},
    )


async def _run_text_generation(
    operation: str,
    call: Awaitable[TextGenerationResult],
) -> ToolOutcome[TextGenerationResult]:
    try:
        return ToolOutcome(value=await call)
    except PromptOverwriteRequiredError as exc:
        return ToolOutcome(problem=_prompt_overwrite_problem(exc))
    except OperationNotAdmittedError as exc:
        return ToolOutcome(problem=_not_admitted_problem(exc))
    except TextOutputTruncatedError as exc:
        return ToolOutcome(problem=truncation_problem(exc))
    except TextGenerationError as exc:
        return ToolOutcome(problem=ToolProblem("generation_refused", str(exc)))
    except Exception as exc:
        return ToolOutcome(problem=ToolProblem("internal_error", f"{operation} 失败: {exc}"))


_TEXT_EPISODE_SCRIPT = "text_episode_script"
#: 嵌入式宿主在本进程内提交、并在本进程内等待的文本任务：worker 沿用提交方的数据根与服务。
#: 只在内存里，不进任务载荷；没有登记的任务（MCP 提交、重启后的存量任务）按当前配置解析。
_TEXT_TASK_SERVICES: dict[str, tuple[ProjectScope, Services]] = {}


def _queued_generation_problem(problem: ToolProblem) -> GenerationProblem:
    try:
        action = GenerationAction(problem.action) if problem.action is not None else GenerationAction.RETRY
    except ValueError:
        action = GenerationAction.RETRY
    if problem.code == "generation_refused" and problem.action is None:
        action = GenerationAction.FIX_INPUT
    return GenerationProblem(code=problem.code, detail=problem.detail, action=action, params=problem.params or {})


async def _submit_text_task(
    *,
    task_type: str,
    operation: str,
    unit_id: str,
    payload: dict[str, Any],
    scope: ProjectScope,
    caller: CallerContext,
    services: Services,
    conflict_resource_ids: Sequence[str] = (),
) -> ToolOutcome[Any]:
    """提交一个文本任务。``conflict_resource_ids`` 是与 ``unit_id`` 互斥的其他占用槽：其中有在途任务时一律冲突；
    ``unit_id`` 上的在途任务只在请求事实不同时冲突，相同时并入它。"""
    active = await services.queue.get_active_tasks_for_resources(
        project_name=scope.project_name,
        task_type=task_type,
        resource_ids=list(dict.fromkeys([unit_id, *conflict_resource_ids])),
        user_id=caller.user_id,
    )
    conflicting = next(
        (
            task
            for task in active
            if task.get("resource_id") != unit_id
            or text_task_request_facts(task.get("payload")) != text_task_request_facts(payload)
        ),
        None,
    )
    if conflicting is not None:
        return ToolOutcome(
            problem=ToolProblem(
                "generation_active_task_conflict",
                "generation_active_task_conflict",
                action=GenerationAction.WAIT_FOR_TASK,
                params={"task_id": conflicting["task_id"], "status": conflicting["status"]},
            )
        )
    snapshot = GenerationBatchRequestSnapshot(
        selection=GenerationSelectionMode.EXPLICIT,
        requested=[GenerationBatchRequestedItem(unit_id=unit_id)],
    )
    batch_id = await services.queue.create_generation_batch(
        project_name=scope.project_name,
        operation=operation,
        requested=snapshot,
        blocked=[],
        source=caller.source,
        user_id=caller.user_id,
    )
    try:
        enqueue = await enqueue_task_only(
            project_name=scope.project_name,
            task_type=task_type,
            media_type="text",
            resource_id=unit_id,
            payload=payload,
            source=caller.source,
            user_id=caller.user_id,
            batch_id=batch_id,
            batch_unit_id=unit_id,
            queue=services.queue,
        )
        registered_services = caller.source == "embedded" and not enqueue.get("deduped")
        if registered_services:
            _TEXT_TASK_SERVICES[enqueue["task_id"]] = (scope, services)
        try:
            batch = await services.queue.get_generation_batch(
                project_name=scope.project_name, batch_id=batch_id, user_id=caller.user_id
            )
            if caller.source != "embedded":
                return ToolOutcome(value=batch)
            task = await wait_for_task(enqueue["task_id"], queue=services.queue)
        finally:
            if registered_services:
                _TEXT_TASK_SERVICES.pop(enqueue["task_id"], None)
        if task["status"] == "cancelled":
            problem = problem_from_task_failure(task.get("error_message"), cancelled=True)
            return ToolOutcome(problem=ToolProblem(**problem.model_dump(mode="json")))
        if task["status"] == "failed":
            problem = problem_from_task_failure(task.get("error_message"))
            return ToolOutcome(problem=ToolProblem(**problem.model_dump(mode="json")))
        result = task.get("result") or {}
        return ToolOutcome(value=TextGenerationResult(**result))
    except BaseException as exc:
        await cleanup_fresh_generation_batch(
            services.queue,
            project_name=scope.project_name,
            batch_id=batch_id,
            user_id=caller.user_id,
            failure=exc,
        )
        if isinstance(exc, WorkerOfflineError):
            return ToolOutcome(problem=ToolProblem(**enqueue_problem(str(exc)).model_dump(mode="json")))
        if isinstance(exc, ActiveTaskRequestConflict):
            return ToolOutcome(
                problem=ToolProblem(
                    "generation_active_task_conflict",
                    "generation_active_task_conflict",
                    action=GenerationAction.WAIT_FOR_TASK,
                    params={"task_id": exc.existing_task_id},
                )
            )
        raise


async def _execute_text_handler(
    operation: str,
    handler: Callable[..., Awaitable[TextGenerationResult]],
    request: TextGenerationRequest,
    scope: ProjectScope,
    services: Services,
) -> ToolOutcome[TextGenerationResult]:
    return await _run_text_generation(
        operation,
        handler(
            request,
            project_name=scope.project_name,
            projects=services.projects,
            config_resolver=services.capabilities,
        ),
    )


_TextInstructions = Annotated[
    str,
    Field(
        max_length=MAX_INSTRUCTIONS_LEN,
        description=(
            "用户对本次生成的附加指令原文（可选）；原样注入 prompt 末尾的「附加指令」分节，"
            f"遵循强度由正文表达，缺省/空白视同未传，最长 {MAX_INSTRUCTIONS_LEN} 字符"
        ),
    ),
]
_DRY_RUN_DESCRIPTION = "仅返回 prompt，不调用模型"


class GenerateEpisodeScriptRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    episode_id: PositiveEpisode = Field(description=EPISODE_ID_DESCRIPTION)
    instructions: _TextInstructions | SkipJsonSchema[None] = None
    entry_ids: list[Annotated[str, Field(min_length=1)]] | SkipJsonSchema[None] = Field(
        default=None,
        description="本次编写的范围（分镜 / 单元 id）；省略时为全部待编写条目。点名只划定范围，不授权覆盖已有内容",
    )
    rewrite: bool = Field(
        default=False,
        description=(
            "显式重写范围内条目的本次提示词字段；省略时补缺，已有的本次字段保留。"
            "分镜类（segments/scenes/shots）必须与 fields 同用：省略 fields 时本次写的是 image_prompt，"
            "光一句 rewrite=true 等于「没说改哪层就改分镜提示词」，服务端直接拒绝"
        ),
    )
    fields: list[Literal["image_prompt"]] | SkipJsonSchema[None] = Field(
        default=None,
        description="仅编写动态分镜提示词 image_prompt；省略时使用同一默认值",
    )
    overwrite_revision: str | SkipJsonSchema[None] = Field(
        default=None,
        description=(
            "用户听完丢失清单并同意覆盖后，才传入的令牌：提示词重写取 prompt_overwrite.revision，不覆盖已有内容时不必给"
        ),
    )
    dry_run: bool = Field(default=False, description=_DRY_RUN_DESCRIPTION)

    def text_request(self) -> TextGenerationRequest:
        return TextGenerationRequest(
            episode=self.episode_id,
            instructions=self.instructions,
            entry_ids=tuple(self.entry_ids or ()),
            rewrite=self.rewrite,
            fields=tuple(self.fields or ()),
            overwrite_revision=self.overwrite_revision,
            dry_run=self.dry_run,
        )


async def generate_episode_script(
    request: ToolRequest[GenerateEpisodeScriptRequest],
    scope: ProjectScope,
    _caller: CallerContext,
    services: Services,
) -> ToolOutcome[Any]:
    text_request = request.value.text_request()
    if text_request.dry_run:
        return await _execute_text_handler(
            "generate_episode_script", generate_episode_script_handler, text_request, scope, services
        )
    try:
        await asyncio.to_thread(
            functools.partial(
                prompt_authoring_preflight,
                services.projects.get_project_path(scope.project_name),
                text_request.episode,
                entry_ids=text_request.entry_ids,
                rewrite=text_request.rewrite,
                fields=text_request.fields,
                overwrite_revision=text_request.overwrite_revision,
            )
        )
    except PromptOverwriteRequiredError as exc:
        return ToolOutcome(problem=_prompt_overwrite_problem(exc))
    except OperationNotAdmittedError as exc:
        return ToolOutcome(problem=_not_admitted_problem(exc))
    except TextGenerationError as exc:
        return ToolOutcome(problem=ToolProblem("generation_refused", str(exc)))
    except Exception as exc:
        return ToolOutcome(problem=ToolProblem("internal_error", f"generate_episode_script 失败: {exc}"))
    return await _submit_text_task(
        task_type=_TEXT_EPISODE_SCRIPT,
        operation="generate_episode_script",
        unit_id=f"episode-{text_request.episode}",
        payload=text_request.to_payload(),
        scope=scope,
        caller=_caller,
        services=services,
    )


class ImportShortDramaArtifactItem(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    path: str = Field(description="source/short_drama/ 下的七类标准相对路径")
    draft_revision: str | None = Field(default=None, description="生成回执 output_revision；核对暂存原文版本")
    content_base64: str | None = Field(
        default=None,
        description=(
            "可选：工件原始字节的 Base64 编码。省略时读取项目 drafts/short_drama/<path> 的暂存原文；"
            "内嵌 Agent 应省略本字段，使用生成工具保存的原文与版本。"
        ),
    )


class RewriteSourceEpisodeRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    episode_id: PositiveEpisode = Field(description=EPISODE_ID_DESCRIPTION)
    confirm_artifacts: bool = Field(
        default=False,
        description="本集已有分镜图或视频时，用户确认这些产物会变为过期后才传 true",
    )


def _diagnostic_text(exc: object) -> str:
    """把 ``with_diagnostic`` 附加的内容压成一段可读文本。

    机检失败时诊断是字符串列表（逐条缺陷）；其他场景可能是结构化 dict（如原文可改编性
    评估的 not-ready 明细）。Agent 要转述给用户，所以只保留人能读懂的部分，不倾倒整份结构。
    """

    diagnostic = getattr(exc, "diagnostic", None)
    if diagnostic is None:
        return ""
    if isinstance(diagnostic, str):
        return diagnostic.strip()
    if isinstance(diagnostic, list):
        parts = [str(item).strip() for item in diagnostic if str(item).strip()]
        return "；".join(parts)
    if isinstance(diagnostic, Mapping):
        issues = diagnostic.get("issues")
        if isinstance(issues, list):
            parts = []
            for item in issues:
                if isinstance(item, Mapping):
                    problem = item.get("problem") or item.get("message") or ""
                    suggestion = item.get("suggestion") or ""
                    parts.append(f"{problem}（{suggestion}）" if suggestion else str(problem))
            return "；".join(part for part in parts if part)
        summary = diagnostic.get("summary")
        if isinstance(summary, str):
            return summary
    return ""


async def rewrite_source_episode(
    request: ToolRequest[RewriteSourceEpisodeRequest],
    scope: ProjectScope,
    caller: CallerContext,
    services: Services,
) -> ToolOutcome[Any]:
    """按已保存的原文重写本集剧本：与 Web「重新导入」同一个实现。

    原文从服务端读取（不接收调用方传入的正文）：Agent 侧改原文应走 ``put`` 语义的保存工具，
    两处各写一份正文会让「用户看到的是哪一版原文」失去唯一真相。
    """

    from lib.infra.api_errors import ApiError
    from server.services import source_import as source_import_service

    project_name = scope.project_name
    episode = int(request.value.episode_id)
    try:
        original = await source_import_service.load_original(
            projects=services.projects,
            project_name=project_name,
            episode=episode,
        )
        text = (original.text or "").strip()
        if not text:
            return ToolOutcome(
                problem=ToolProblem(
                    "source_import_text_missing",
                    f"第 {episode} 集还没有保存原文，先让用户粘贴原文或把它保存到项目再重写。",
                )
            )
        result = await source_import_service.import_source_episode(
            projects=services.projects,
            project_name=project_name,
            episode=episode,
            text=text,
            expected_revision=original.revision,
            confirm_artifacts=request.value.confirm_artifacts,
            user_id=caller.user_id,
        )
    except ApiError as exc:
        # 机检未过时把逐条缺陷原样带出去：这是用户唯一能据此决定「补原文还是降档」的信息。
        # 只回一个错误码，Agent 无从转述，用户只会看到「失败了」。
        detail = _diagnostic_text(exc)
        message = f"{exc.key}: {detail}" if detail else str(exc)
        return ToolOutcome(problem=ToolProblem(exc.key, message, params=dict(exc.params) or None))
    except Exception as exc:
        return ToolOutcome(problem=ToolProblem("internal_error", f"重写剧本失败：{exc}"))
    return ToolOutcome(
        value={
            "episode": episode,
            "path": result.path,
            "revision": result.revision,
            "markdown_chars": len(result.markdown),
            "warnings": [dict(item) for item in result.quality_warnings],
        }
    )


class IngestShortDramaArtifactsRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    artifacts: list[ImportShortDramaArtifactItem] = Field(min_length=1, description="原样导入的短剧工厂 Markdown 工件")


async def ingest_short_drama_artifacts_tool(
    request: ToolRequest[IngestShortDramaArtifactsRequest],
    scope: ProjectScope,
    _caller: CallerContext,
    services: Services,
) -> ToolOutcome[Any]:
    from lib.short_drama_ingest import (
        ShortDramaArtifactError,
        decode_artifact_content,
        ingest_short_drama_artifacts,
        read_draft_artifact,
    )

    def _load_payload() -> list[tuple[str, bytes]]:
        project_dir = services.projects.get_project_path(scope.project_name)
        payload: list[tuple[str, bytes]] = []
        for item in request.value.artifacts:
            if _caller.source == "embedded" and (item.content_base64 is not None or item.draft_revision is None):
                raise ShortDramaArtifactError("Embedded factory ingestion requires generated path and draft_revision")
            raw = (
                decode_artifact_content(None, item.content_base64)
                if item.content_base64 is not None
                else read_draft_artifact(project_dir, item.path)
            )
            if item.draft_revision is not None and hashlib.sha256(raw).hexdigest() != item.draft_revision:
                raise ShortDramaArtifactError(f"Draft revision changed: {item.path}")
            payload.append((item.path, raw))
        return payload

    diagnostics: list[str] = []
    try:
        await asyncio.to_thread(services.projects.load_project, scope.project_name)
        payload = await asyncio.to_thread(_load_payload)
        from server.services.factory_execution import validate_generated_handoff

        expected_revisions = (
            await asyncio.to_thread(
                validate_generated_handoff, services.projects.get_project_path(scope.project_name), payload
            )
            if _caller.source == "embedded"
            else None
        )
        result = await _run_sync_transaction(
            ingest_short_drama_artifacts,
            services.projects,
            scope.project_name,
            payload,
            expected_revisions=expected_revisions,
            validate_handoff=(
                functools.partial(
                    validate_generated_handoff, services.projects.get_project_path(scope.project_name), payload
                )
                if _caller.source == "embedded"
                else None
            ),
            diagnostics=diagnostics,
        )
    except FileNotFoundError as exc:
        return ToolOutcome(problem=ToolProblem("project_not_found", str(exc)))
    except ShortDramaArtifactError as exc:
        return ToolOutcome(problem=ToolProblem("short_drama_import_refused", str(exc)))
    return ToolOutcome(
        value={
            "imported": len(result),
            "artifacts": [item.as_dict(include_content=False) for item in result],
            "quality_warnings": diagnostics,
            "quality_blocking": False,
            "validation": {
                "executor": "server",
                "checks": ["request_schema", "artifact_writability", "unique_paths", "package_completeness"],
                "draft_revision_checked": [
                    item.path for item in request.value.artifacts if item.draft_revision is not None
                ],
                "quality_review_performed": False,
            },
        }
    )


class PlanShortDramaStoryboardsRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    episode_id: PositiveEpisode = Field(description=EPISODE_ID_DESCRIPTION)
    #: 已废弃：机械分镜没有规划强度；保留字段只为兼容旧调用方，服务端不读取。
    planning_strength: int | None = Field(default=None, ge=1, le=3)
    force_regenerate: bool = Field(
        default=False,
        description="全量重切分镜；已有分镜时覆盖前必须先取得用户同意",
    )
    regenerate_scene_ids: list[Annotated[str, Field(min_length=1)]] = Field(
        default_factory=list,
        description="只把这些分镜的提示词清回待编写并重切结构；空数组表示整体分镜",
    )
    confirm_artifacts: bool = Field(
        default=False,
        description="本集已有分镜图或视频时，用户确认这些产物会变为过期后才传 true",
    )


#: 工作流动作与工具问题的稳定映射；Agent 据此把拒绝转成下一步输入，而不是猜错误文案。
_STORYBOARD_PROBLEM_ACTIONS = {
    "short_drama_source_missing": "collect_project_input",
    "short_drama_assets_not_ready": "prepare_episode_assets",
    "short_drama_reimport_confirmation_required": "confirm_artifact_overwrite",
    "short_drama_source_conflict": "refresh_plan",
    "short_drama_script_conflict": "refresh_plan",
}


async def plan_short_drama_storyboards(
    request: ToolRequest[PlanShortDramaStoryboardsRequest],
    scope: ProjectScope,
    _caller: CallerContext,
    services: Services,
) -> ToolOutcome[Any]:
    """机械分镜 / 重新分镜：与 Web 按钮共用 ``import_short_drama_episode``。

    分镜结构（边界、时长、出场资产、逐字口播、原文锚）由代码确定性生成，不调用文本模型；
    ``image_prompt`` 留空并置待编写，交给 ``generate_episode_script`` 作为下一步编写。

    新分镜：空 ``regenerate_scene_ids``、``force_regenerate=false``。
    部分重切：传 ``regenerate_scene_ids``，未选分镜与媒体原样保留。
    全量重切：``force_regenerate=true``；已有媒体时还须 ``confirm_artifacts=true``。
    """
    from lib.script.short_drama_source import load_short_drama_source
    from server.services.short_drama_workflow import (
        ShortDramaWorkflowError,
        import_short_drama_episode,
    )

    value = request.value
    try:
        source = await asyncio.to_thread(
            load_short_drama_source, services.projects, scope.project_name, value.episode_id
        )
        if source is None:
            return ToolOutcome(
                problem=ToolProblem(
                    "short_drama_source_missing",
                    "本集还没有工厂 Markdown 源稿；请先完成七类工件入库",
                    action="collect_project_input",
                )
            )
        result = await import_short_drama_episode(
            project_name=scope.project_name,
            episode=value.episode_id,
            markdown=source.markdown,
            projects=services.projects,
            expected_source_revision=source.revision,
            confirm_artifacts=value.confirm_artifacts,
            force_regenerate=value.force_regenerate,
            regenerate_scene_ids=value.regenerate_scene_ids,
        )
    except ShortDramaWorkflowError as exc:
        return ToolOutcome(
            problem=ToolProblem(
                exc.code,
                exc.detail,
                action=_STORYBOARD_PROBLEM_ACTIONS.get(exc.code),
                params=exc.params,
            )
        )
    except FileNotFoundError as exc:
        return ToolOutcome(problem=ToolProblem("project_not_found", str(exc)))
    except Exception as exc:
        return ToolOutcome(problem=ToolProblem("short_drama_import_failed", str(exc)))
    return ToolOutcome(value=result.as_dict())


_FACTORY_TRANSPORT_FAILURES: dict[tuple[str, str, str, int | None, str], float] = {}
_FACTORY_RETRY_COOLDOWN_SECONDS = 300
_FACTORY_ACTIVE_PROJECTS: set[str] = set()


class ShortDramaFactoryGenRequest(BaseModel):
    """短剧工厂文本生成请求：把某一类工厂工件的写作交给文本模型。

    Agent 传目标与任务指令，服务端装配项目规则和系列上下文。当前会话的未入库规划通过
    ``episode_plan_text`` 显式传入，本工具经 ``TextGenerator`` 用 COMPLEX 档文本模型产出该工件
    Markdown 原文并返回；不解析、不转写为 ArcReel JSON。
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    prompt: str = Field(description="写作目标、用户简报和任务指令；不要在此粘贴本集规划或重复规则")
    episode_plan_text: str | None = Field(
        default=None,
        description="仅正文 episode 使用：本次唯一选定的完整分集规划。传入同会话新规划时不读取磁盘旧规划；省略则沿用已入库规划",
    )
    episode_plan_revision: str | None = Field(
        default=None, description="仅正文使用：传本次新规划的 output_revision，服务端读取暂存规划并核对版本，不传全文"
    )
    user_requirements: str | None = Field(
        default=None, description="用户已明确提出的创作与删改要求，忠实传递；优先于项目默认规则和旧规划呈现建议"
    )
    system_prompt: str | None = Field(
        default=None, description="可选的补充文风与格式；服务端装入系统消息，但不覆盖共用创作契约与用户明确要求"
    )
    artifact: str | None = Field(
        default=None, description="工件类型标签（如 episode_plan / episode_NN），仅用于记账与回显"
    )
    artifact_kind: (
        Literal["workflow", "episode", "episode_plan", "character_bible", "series_outline", "ledger", "report"] | None
    ) = Field(default=None, description="明确的工件类型，服务端据此选择规则和上下文；省略时兼容旧 artifact 标签")
    episode: int | None = Field(
        default=None, ge=1, description="目标集号；正文选择唯一规划，新建规划不继承本集旧规划；读取前集连续性"
    )
    stage: Literal["write", "review", "revise", "compliance"] = Field(
        default="write", description="当前阶段；服务端按阶段加载对应项目参考规则"
    )
    max_output_tokens: int | None = Field(default=None, ge=1, description="可选输出上限；缺省按模型登记上限")


async def generate_short_drama_factory(
    request: ToolRequest[ShortDramaFactoryGenRequest],
    scope: ProjectScope,
    _caller: CallerContext,
    _services: Services,
) -> ToolOutcome[Any]:
    project_key = str(_services.projects.get_project_path(scope.project_name))
    if project_key in _FACTORY_ACTIVE_PROJECTS:
        return ToolOutcome(
            problem=ToolProblem("factory_busy", "Factory generation is already running for this project")
        )
    _FACTORY_ACTIVE_PROJECTS.add(project_key)
    try:
        if request.value.artifact_kind == "workflow":
            return await _run_short_drama_factory(request, scope, _caller, _services)
        return await _generate_short_drama_factory(request, scope, _caller, _services)
    finally:
        _FACTORY_ACTIVE_PROJECTS.discard(project_key)


async def _generate_short_drama_factory(
    request: ToolRequest[ShortDramaFactoryGenRequest],
    scope: ProjectScope,
    _caller: CallerContext,
    _services: Services,
    *,
    workflow_step: bool = False,
) -> ToolOutcome[Any]:
    """工厂文本生成：写作交文本模型（核心原则①），Agent 不自己写正文。

    经 ``TextGenerator``（``TextTaskType.FACTORY`` → COMPLEX 档，复用用户配置的强文本模型）
    产出工厂工件 Markdown；记账 purpose 复用 ``SCRIPT_GENERATION``。
    """
    value = request.value
    artifact_episode = re.search(r"episode[_-](\d+)", value.artifact or "")
    episode = value.episode or (int(artifact_episode.group(1)) if artifact_episode else None)
    tag = (value.artifact or "").lower().replace("-", "_")
    kind = value.artifact_kind or next(
        (name for name in ("character_bible", "series_outline", "episode_plan", "ledger", "report") if name in tag),
        "episode",
    )
    failure_key = (scope.project_name, _caller.session_id or _caller.user_id, kind, episode, value.stage)
    now = time.monotonic()
    for key, deadline in list(_FACTORY_TRANSPORT_FAILURES.items()):
        if deadline <= now:
            del _FACTORY_TRANSPORT_FAILURES[key]
    if failure_key in _FACTORY_TRANSPORT_FAILURES:
        return ToolOutcome(
            problem=ToolProblem(
                "factory_transport_cooldown",
                _("factory_transport_cooldown"),
                params={"retry_after_seconds": math.ceil(_FACTORY_TRANSPORT_FAILURES[failure_key] - now)},
            )
        )
    from lib.short_drama_ingest import (
        ShortDramaArtifactError,
        read_draft_artifact,
        validate_artifact_writability,
    )

    project_dir = _services.projects.get_project_path(scope.project_name)
    plan_text = value.episode_plan_text
    if _caller.source == "embedded" and plan_text is not None:
        return ToolOutcome(
            problem=ToolProblem(
                "invalid_request", "Embedded episode writing requires episode_plan_revision, not copied text"
            )
        )
    if value.episode_plan_revision is not None:
        if kind != "episode" or episode is None or plan_text is not None:
            return ToolOutcome(
                problem=ToolProblem(
                    "invalid_request", "episode_plan_revision requires episode and excludes episode_plan_text"
                )
            )
        try:
            plan_raw = await asyncio.to_thread(
                read_draft_artifact, project_dir, f"episode-plan/episode_{episode:02d}.plan.md"
            )
            if hashlib.sha256(plan_raw).hexdigest() != value.episode_plan_revision:
                raise ShortDramaArtifactError("Draft plan revision changed")
            plan_text = plan_raw.decode("utf-8")
        except ShortDramaArtifactError as exc:
            return ToolOutcome(problem=ToolProblem("short_drama_import_refused", str(exc)))
    if kind in {"episode", "episode_plan", "report"} and episode is None:
        return ToolOutcome(problem=ToolProblem("invalid_request", "episode is required for this artifact"))
    task = value.prompt
    requirements = value.user_requirements
    task_sources: list[dict[str, Any]] = []
    if _caller.source == "embedded":
        from sqlalchemy import select

        from lib.db.models.session_event import AgentSessionEventLogEntry

        if not _caller.session_id:
            return ToolOutcome(problem=ToolProblem("factory_input_unavailable", "Original task session is unavailable"))
        async with async_session_factory() as db:
            rows = (
                (
                    await db.execute(
                        select(AgentSessionEventLogEntry)
                        .where(
                            AgentSessionEventLogEntry.session_id == _caller.session_id,
                            AgentSessionEventLogEntry.user_id == _caller.user_id,
                            AgentSessionEventLogEntry.entry_type == "user",
                        )
                        .order_by(AgentSessionEventLogEntry.seq)
                    )
                )
                .scalars()
                .all()
            )
        original_messages = []
        for row in rows:
            if row.payload.get("subtype"):
                continue
            content = row.payload.get("content")
            if isinstance(content, list):
                content = "\n".join(
                    block.get("text", "")
                    for block in content
                    if isinstance(block, dict) and block.get("type") == "text"
                )
            if not isinstance(content, str) or not content.strip():
                continue
            if content.strip() in {"继续", "继续执行", "继续生成"}:
                continue
            task_sources.append(
                {
                    "session_id": _caller.session_id,
                    "seq": row.seq,
                    "sha256": hashlib.sha256(content.encode("utf-8")).hexdigest(),
                }
            )
            original_messages.append(f"用户原始消息 seq={row.seq}：\n{content}")
        if not original_messages:
            return ToolOutcome(problem=ToolProblem("factory_input_unavailable", "Original user task is unavailable"))
        requirements = "\n\n".join(original_messages)
        if "【执行模式】factory_workflow" in original_messages[-1] and not workflow_step:
            return ToolOutcome(
                problem=ToolProblem("factory_workflow_required", "Use artifact_kind=workflow for this factory task")
            )
        if len(requirements) > 48000:
            return ToolOutcome(
                problem=ToolProblem(
                    "factory_input_unavailable",
                    "Original task exceeds input budget; no automatic summarization performed",
                )
            )
        task = f"Generate artifact_kind={kind}, episode={episode}, stage={value.stage}. Only deliver this artifact."
        if kind in {"episode_plan", "episode"}:
            task += " Use the registered series outline; do not redesign series acts or paywalls in this episode task."
    try:
        context, writing_system, context_evidence = await asyncio.to_thread(
            build_factory_messages,
            _services.projects.get_project_path(scope.project_name),
            episode,
            value.stage,
            kind,
            task,
            episode_plan_text=plan_text,
            style_notes=value.system_prompt,
            user_requirements=requirements,
        )
    except ValueError as exc:
        return ToolOutcome(problem=ToolProblem("factory_input_unavailable", str(exc)))
    context_evidence["original_task_sources"] = task_sources
    context_evidence["task_origin"] = "session_user_messages" if _caller.source == "embedded" else "external_request"
    from server.services.factory_execution import FactoryReceipt, resume_generation, save_generation, source_revision
    from server.services.factory_output import ledger_evidence_index, output_instruction, render_output

    structured_instruction, output_schema = output_instruction(kind) if value.stage == "write" else ("", None)
    writing_system += structured_instruction
    context_evidence["output_contract"] = {"version": 1, "schema": output_schema, "renderer": "factory_markdown_v1"}
    if output_schema is not None:
        context_evidence["messages"]["system"] = {
            "characters": len(writing_system),
            "sha256": hashlib.sha256(writing_system.encode("utf-8")).hexdigest(),
        }

    delivered_body = ""
    previous_ledger = ""
    evidence_index: dict[str, str] = {}
    if kind == "ledger" and output_schema is not None:

        def ledger_inputs() -> tuple[str, str]:
            body = safe_join(project_dir, "source/short_drama", f"episodes/episode_{episode:02d}.md")
            ledger_path = safe_join(project_dir, "source/short_drama", "ledger.md")
            return body.read_text(encoding="utf-8"), ledger_path.read_text(
                encoding="utf-8"
            ) if ledger_path.exists() else ""

        delivered_body, previous_ledger = await asyncio.to_thread(ledger_inputs)
        evidence_index = ledger_evidence_index(delivered_body)
        evidence_block = json.dumps(evidence_index, ensure_ascii=False)
        writing_system += "\n\n# 正文证据行索引（完整且权威；只能选择 ID，不得自行抄写或合成引用）\n" + evidence_block
        context += "\n\n# 正文证据行索引（来源版本见 input_manifest；只能引用这些 ID）\n" + evidence_block
        context_evidence["ledger_evidence_index"] = {
            "source": f"source/short_drama/episodes/episode_{episode:02d}.md",
            "source_revision": hashlib.sha256(delivered_body.encode("utf-8")).hexdigest(),
            "lines": len(evidence_index),
            "ids_sha256": hashlib.sha256(evidence_block.encode("utf-8")).hexdigest(),
        }
        context_evidence["messages"]["system"] = {
            "characters": len(writing_system),
            "sha256": hashlib.sha256(writing_system.encode("utf-8")).hexdigest(),
        }
        context_evidence["messages"]["user"] = {
            "characters": len(context),
            "sha256": hashlib.sha256(context.encode("utf-8")).hexdigest(),
        }

    input_revision = hashlib.sha256(
        json.dumps(
            [context, writing_system, value.max_output_tokens, _caller.session_id, _caller.user_id], ensure_ascii=False
        ).encode("utf-8")
    ).hexdigest()
    try:
        resumed = await asyncio.to_thread(resume_generation, project_dir, input_revision)
    except ShortDramaArtifactError as exc:
        return ToolOutcome(problem=ToolProblem("short_drama_import_refused", str(exc)))
    if resumed is not None:
        return ToolOutcome(value=resumed)
    path = {
        "character_bible": "character-bible.md",
        "series_outline": "series-outline.md",
        "ledger": "ledger.md",
        "episode_plan": f"episode-plan/episode_{episode:02d}.plan.md" if episode else "",
        "episode": f"episodes/episode_{episode:02d}.md" if episode else "",
        "report": f"compliance/episode_{episode:02d}.compliance.md"
        if value.stage == "compliance" and episode
        else (f"reports/episode_{episode:02d}.machine.md" if episode else ""),
    }[kind]
    previous_revision = await asyncio.to_thread(source_revision, project_dir, path)
    dependencies = {
        source["path"]: source.get("file_sha256", source.get("sha256"))
        for source in context_evidence.get("sources", [])
        if source.get("path", "").startswith(("source/", ".claude/"))
        and source.get("file_sha256", source.get("sha256"))
    }
    from server.services.factory_supplement import (
        RecoveryRecord,
        load_recovery,
        merge_supplement,
        normalize_response,
        plan_supplement,
        save_recovery,
        supplement_instruction,
    )

    recovery = None
    if output_schema is not None:
        try:
            recovery = await asyncio.to_thread(load_recovery, project_dir, input_revision)
        except (OSError, ValueError) as exc:
            return ToolOutcome(problem=ToolProblem("factory_output_invalid", str(exc)))
        if recovery is not None:
            if recovery.dependencies != dependencies or recovery.source_revision != previous_revision:
                return ToolOutcome(
                    problem=ToolProblem("factory_output_invalid", "Recovery inputs or destination changed")
                )
            if recovery.state in {"failed", "attempted"}:
                return ToolOutcome(
                    problem=ToolProblem(
                        "factory_output_invalid",
                        recovery.detail or "The single structural supplement was already attempted; no automatic retry",
                        params={
                            "structural_supplement_attempts": recovery.attempts,
                            "recovery_revision": input_revision,
                        },
                    )
                )
    generator = None
    try:
        if recovery is not None:
            result = recovery.response()
        else:
            generator = await TextGenerator.create(
                TextTaskType.FACTORY,
                scope.project_name,
                purpose=CallPurpose.SCRIPT_GENERATION,
            )
            result = await generator.generate(
                TextBackendRequest(
                    prompt=context,
                    system_prompt=writing_system,
                    max_output_tokens=value.max_output_tokens,
                ),
                project_name=scope.project_name,
                session_id=_caller.session_id,
                input_manifest=context_evidence,
                require_complete=True,
            )
    except APIConnectionError as exc:
        _FACTORY_TRANSPORT_FAILURES[failure_key] = time.monotonic() + _FACTORY_RETRY_COOLDOWN_SECONDS
        causes = []
        cause: BaseException | None = exc
        while cause is not None and len(causes) < 8:
            causes.append(type(cause).__name__)
            cause = cause.__cause__ or cause.__context__
        return ToolOutcome(
            problem=ToolProblem(
                "factory_transport_failed",
                _("factory_transport_failed"),
                params={
                    "cause_types": causes,
                    "retry_after_seconds": _FACTORY_RETRY_COOLDOWN_SECONDS,
                    "cooldown_scope": "application_duplicate_request_guard",
                    "provider_recovery_time_known": False,
                    "cause_chain_is_attempt_count": False,
                },
            )
        )
    except TextOutputTruncatedError as exc:
        return ToolOutcome(
            problem=ToolProblem(
                "text_output_truncated",
                f"工厂文本生成被模型输出上限截断（provider={exc.provider}, model={exc.model}）；"
                "请缩小单批体量或调高文本模型输出上限后重试。",
            )
        )
    raw = result.text.encode("utf-8")
    if output_schema is not None:
        try:
            if recovery is None:
                recovery = RecoveryRecord(
                    primary_text=result.text,
                    provider=result.provider,
                    model=result.model,
                    input_tokens=result.input_tokens,
                    output_tokens=result.output_tokens,
                    source_revision=previous_revision,
                    dependencies=dependencies,
                )
                await _run_sync_transaction(save_recovery, project_dir, input_revision, recovery)
            structured_text = normalize_response(result.text)
            patch_plan = plan_supplement(kind, structured_text, evidence_ids=set(evidence_index))
            if patch_plan is not None:
                if recovery.attempts != 0:
                    raise ValueError("Structural supplement limit exhausted")
                recovery.state = "attempted"
                recovery.attempts = 1
                await _run_sync_transaction(save_recovery, project_dir, input_revision, recovery)
                supplement_system = supplement_instruction(patch_plan)
                supplement_prompt = (
                    context
                    + "\n\n# 原始写作要求（内容约束保留，完整工件输出格式由补交协议替代）\n"
                    + writing_system
                    + "\n\n# 原始用户内容要求（不改变补交字段范围）\n"
                    + (requirements or "")
                    + "\n\n# 原始结构对象（保留全部有效字段）\n"
                    + json.dumps(patch_plan.document, ensure_ascii=False)
                )
                if generator is None:
                    generator = await TextGenerator.create(
                        TextTaskType.FACTORY, scope.project_name, purpose=CallPurpose.SCRIPT_GENERATION
                    )
                supplement = await generator.generate(
                    TextBackendRequest(
                        prompt=supplement_prompt,
                        system_prompt=supplement_system,
                        max_output_tokens=value.max_output_tokens,
                    ),
                    project_name=scope.project_name,
                    session_id=_caller.session_id,
                    input_manifest={
                        "purpose": "structural_supplement",
                        "attempt": 1,
                        "primary_input_revision": input_revision,
                        "allowed_paths": [list(path) for path in patch_plan.targets],
                        "schema": patch_plan.patch_model.model_json_schema(),
                    },
                    require_complete=True,
                )
                recovery.supplement_text = supplement.text
                recovery.supplement_provider = supplement.provider
                recovery.supplement_model = supplement.model
                await _run_sync_transaction(save_recovery, project_dir, input_revision, recovery)
                recovery.merged_text = merge_supplement(patch_plan, supplement.text)
                structured_text = recovery.merged_text
            rendered = render_output(
                kind,
                structured_text,
                delivered_body=delivered_body,
                previous_ledger=previous_ledger,
                evidence_index=evidence_index,
            )
            raw = rendered.encode("utf-8")
            recovery.merged_text = structured_text
            recovery.state = "complete"
            await _run_sync_transaction(save_recovery, project_dir, input_revision, recovery)
            context_evidence["structural_recovery"] = {
                "attempts": recovery.attempts,
                "recovery_revision": input_revision,
                "primary_output_sha256": hashlib.sha256(recovery.primary_text.encode("utf-8")).hexdigest(),
                "content_revision_performed": False,
            }
        except (ValueError, APIConnectionError, TextOutputTruncatedError) as exc:
            if recovery is not None:
                recovery.state = "failed"
                recovery.detail = str(exc)
                await _run_sync_transaction(save_recovery, project_dir, input_revision, recovery)
            return ToolOutcome(
                problem=ToolProblem(
                    "factory_output_invalid",
                    str(exc),
                    params={
                        "structural_supplement_attempts": recovery.attempts if recovery is not None else 0,
                        "recovery_revision": input_revision,
                    },
                )
            )
    try:
        checks = await asyncio.to_thread(validate_artifact_writability, path, raw)
    except ShortDramaArtifactError as exc:
        return ToolOutcome(problem=ToolProblem("short_drama_import_refused", str(exc)))
    result_value = {
        "path": path,
        "draft_path": "drafts/short_drama/" + path,
        "validation": {"executor": "server", "checks": checks, "quality_review_performed": False},
        "model": result.model,
        "provider": result.provider,
        "truncated": result.truncated,
        "artifact": value.artifact,
        "context_evidence": context_evidence,
        "output_revision": hashlib.sha256(raw).hexdigest(),
        "next_action": (
            {
                "tool": "generate_short_drama_factory",
                "artifact_kind": "episode",
                "episode": episode,
                "episode_plan_revision": hashlib.sha256(raw).hexdigest(),
            }
            if kind == "episode_plan" and value.stage == "write"
            else {
                "tool": "ingest_short_drama_artifacts",
                "paths": [f"episode-plan/episode_{episode:02d}.plan.md", path] if kind == "episode" else [path],
                "use_each_artifact_output_revision": True,
            }
        ),
        **(
            {
                "speech_estimate": episode_speech_estimate(
                    raw.decode("utf-8"), _services.projects.get_project_path(scope.project_name)
                )
            }
            if kind == "episode"
            else {}
        ),
    }
    selected_plan_revision = None
    if kind == "episode":
        if plan_text is not None:
            selected_plan_revision = hashlib.sha256(plan_text.encode("utf-8")).hexdigest()
        else:
            selected_plan_revision = (context_evidence.get("plan_selection") or {}).get("file_sha256")
    try:
        await _run_sync_transaction(
            save_generation,
            project_dir,
            raw,
            FactoryReceipt(
                input_revision=input_revision,
                path=path,
                output_revision=hashlib.sha256(raw).hexdigest(),
                plan_revision=selected_plan_revision,
                source_revision=previous_revision,
                dependencies=dependencies,
                result=result_value,
            ),
        )
    except ShortDramaArtifactError as exc:
        return ToolOutcome(problem=ToolProblem("short_drama_import_refused", str(exc)))
    return ToolOutcome(value=result_value)


async def _run_short_drama_factory(
    request: ToolRequest[ShortDramaFactoryGenRequest],
    scope: ProjectScope,
    caller: CallerContext,
    services: Services,
) -> ToolOutcome[Any]:
    """Advance the established factory sequence without model-directed orchestration."""
    from lib.infra.run_trace import trace_call
    from lib.short_drama_ingest import validate_artifact_writability
    from server.services.factory_execution import load_receipt, source_revision

    value = request.value
    if value.episode is None or value.stage != "write":
        return ToolOutcome(problem=ToolProblem("invalid_request", "workflow requires episode and stage=write"))
    if value.episode_plan_text is not None or value.episode_plan_revision is not None:
        return ToolOutcome(problem=ToolProblem("invalid_request", "workflow selects and passes its own sole plan"))
    episode = value.episode
    project_dir = services.projects.get_project_path(scope.project_name)
    completed: list[dict[str, Any]] = []

    def stored_revision(path: str) -> str | None:
        revision = source_revision(project_dir, path)
        if revision is not None:
            validate_artifact_writability(path, safe_join(project_dir, "source/short_drama", path).read_bytes())
        return revision

    def delivered(outcome: ToolOutcome[Any]) -> dict[str, Any]:
        assert outcome.problem is None
        assert outcome.value is not None
        return outcome.value

    def stopped(step: str, outcome: ToolOutcome[Any]) -> ToolOutcome[Any]:
        assert outcome.problem is not None
        return ToolOutcome(
            problem=replace(
                outcome.problem,
                params={**(outcome.problem.params or {}), "stopped_step": step, "completed_steps": completed},
            )
        )

    async def generate(kind: str, plan_revision: str | None = None) -> ToolOutcome[Any]:
        step_value = ShortDramaFactoryGenRequest.model_validate(
            {
                **value.model_dump(),
                "artifact_kind": kind,
                "artifact": kind,
                "episode_plan_revision": plan_revision,
            }
        )
        async with trace_call(
            "tool", "generate_short_drama_factory", step_value.model_dump(), interface="Factory workflow"
        ) as span:
            outcome = await _generate_short_drama_factory(
                ToolRequest(step_value), scope, caller, services, workflow_step=True
            )
            span["output"] = outcome.value if outcome.problem is None else outcome.problem.model_dump()
            if outcome.problem is not None:
                span["status"] = "failed"
        if outcome.problem is None:
            completed.append(
                {"step": kind, "path": delivered(outcome)["path"], "revision": delivered(outcome)["output_revision"]}
            )
        return outcome

    async def ingest(receipts: list[dict[str, Any]]) -> ToolOutcome[Any]:
        ingest_value = IngestShortDramaArtifactsRequest(
            artifacts=[
                ImportShortDramaArtifactItem(path=item["path"], draft_revision=item["output_revision"])
                for item in receipts
            ]
        )
        async with trace_call(
            "tool", "ingest_short_drama_artifacts", ingest_value.model_dump(), interface="Factory workflow"
        ) as span:
            outcome = await ingest_short_drama_artifacts_tool(ToolRequest(ingest_value), scope, caller, services)
            span["output"] = outcome.value if outcome.problem is None else outcome.problem.model_dump()
            if outcome.problem is not None:
                span["status"] = "failed"
        if outcome.problem is None:
            completed.append({"step": "ingest", "artifacts": delivered(outcome)["artifacts"]})
        return outcome

    for kind, path in (("character_bible", "character-bible.md"), ("series_outline", "series-outline.md")):
        if await asyncio.to_thread(stored_revision, path) is not None:
            completed.append({"step": kind, "path": path, "reused_stored": True})
            continue
        generated = await generate(kind)
        if generated.problem is not None:
            return stopped(kind, generated)
        registered = await ingest([delivered(generated)])
        if registered.problem is not None:
            return stopped("ingest_" + kind, registered)
    body_path = f"episodes/episode_{episode:02d}.md"
    body_revision = await asyncio.to_thread(stored_revision, body_path)
    if body_revision is None:
        plan = await generate("episode_plan")
        if plan.problem is not None:
            return stopped("episode_plan", plan)
        body = await generate("episode", delivered(plan)["output_revision"])
        if body.problem is not None:
            return stopped("episode", body)
        registered = await ingest([delivered(plan), delivered(body)])
        if registered.problem is not None:
            return stopped("ingest_episode", registered)
        body_revision = delivered(body)["output_revision"]
    else:
        if await asyncio.to_thread(stored_revision, f"episode-plan/episode_{episode:02d}.plan.md") is None:
            return ToolOutcome(
                problem=ToolProblem("factory_input_unavailable", "Stored episode has no registered plan")
            )
        completed.append({"step": "episode", "path": body_path, "revision": body_revision, "reused_stored": True})
    ledger_revision = await asyncio.to_thread(stored_revision, "ledger.md")
    ledger_receipt = await asyncio.to_thread(load_receipt, project_dir, ledger_revision) if ledger_revision else None
    if (
        ledger_receipt is None
        or ledger_receipt.path != "ledger.md"
        or ledger_receipt.dependencies.get("source/short_drama/" + body_path) != body_revision
    ):
        ledger = await generate("ledger")
        if ledger.problem is not None:
            return stopped("ledger", ledger)
        registered = await ingest([delivered(ledger)])
        if registered.problem is not None:
            return stopped("ingest_ledger", registered)
    else:
        completed.append({"step": "ledger", "path": "ledger.md", "revision": ledger_revision, "reused_stored": True})
    return ToolOutcome(
        value={"status": "completed", "episode": episode, "steps": completed, "quality_review_performed": False}
    )


class NoArguments(BaseModel):
    """不带参数的工具请求。"""

    model_config = ConfigDict(extra="forbid", frozen=True)


class SourceTextRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    path: str = Field(
        description="源文的项目相对路径，须位于 source/ 下，如 source/episode_1.txt；取自 list_source_files"
    )


class EpisodeScriptRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    script: str = Field(description="剧本纯文件名（不含目录），如 episode_1.json")


class ProjectFileRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    path: str = Field(
        description="业务文件的项目相对路径，如 project.json、scripts/episode_1.json；取自 list_project_files"
    )


class ProjectContent(BaseModel):
    revision: str
    project: dict[str, Any]


class EpisodeScriptContent(BaseModel):
    revision: str
    script_filename: str
    script: dict[str, Any]


class ProjectFileEntry(BaseModel):
    path: str
    size: int
    etag: str


class SourceFilesContent(BaseModel):
    revision: str
    files: list[ProjectFileEntry]


class SourceTextContent(BaseModel):
    revision: str
    etag: str
    path: str
    text: str


class ProjectFilesContent(BaseModel):
    revision: str
    files: list[ProjectFileEntry]


class ProjectFileContent(BaseModel):
    revision: str
    etag: str
    path: str
    content: Any


_EPISODE_DIR_RE = re.compile(r"episode_[1-9][0-9]*\Z")
BUSINESS_FILE_MAX_BYTES = 50 * 1024 * 1024
_SCRIPT_PLAN_BUSINESS_FILENAMES = frozenset(
    {
        *SCRIPT_PLAN_FILENAMES.values(),
        *(name for names in SCRIPT_PLAN_LEGACY_FILENAMES.values() for name in names),
        REFERENCE_VIDEO_SCRIPT_PLAN_FILENAME,
        REFERENCE_VIDEO_SCRIPT_PLAN_LEGACY_FILENAME,
        DRAMA_SCRIPT_PLAN_QUARANTINE_FILENAME,
        NARRATION_SCRIPT_PLAN_QUARANTINE_FILENAME,
        REFERENCE_VIDEO_SCRIPT_PLAN_QUARANTINE_FILENAME,
        REFERENCE_VIDEO_PROMPT_AUTHORING_QUARANTINE_FILENAME,
    }
)


def _business_path_parts(value: str) -> tuple[str, ...]:
    if not is_str(value) or not value or "\\" in value or "\x00" in value:
        raise ValueError("path 必须是项目内业务文件的 POSIX 相对路径")
    pure = PurePosixPath(value)
    parts = pure.parts
    if pure.is_absolute() or ".." in parts or any(part.startswith(".") for part in parts):
        raise ValueError("path 不在业务文件白名单内")
    allowed = (
        parts == ("project.json",)
        or (len(parts) == 2 and parts[0] == "source" and pure.suffix.lower() in {".txt", ".md"})
        or (len(parts) == 2 and parts[0] == "scripts" and pure.suffix.lower() == ".json")
        or (
            len(parts) == 3
            and parts[0] == "drafts"
            and _EPISODE_DIR_RE.fullmatch(parts[1]) is not None
            and parts[2] in _SCRIPT_PLAN_BUSINESS_FILENAMES
        )
    )
    if not allowed:
        raise ValueError("path 不在业务文件白名单内")
    return parts


def _resolve_business_file(project_dir: Path, relative: str) -> Path:
    parts = _business_path_parts(relative)
    lexical = project_dir
    for part in parts:
        lexical /= part
        if lexical.is_symlink():
            raise ValueError("symbolic links are not allowed")
    return safe_join(project_dir, *parts, require_file=True)


class _BusinessFileTooLargeError(ValueError):
    pass


def _read_business_file(project_dir: Path, relative: str) -> tuple[bytes, Path]:
    parts = _business_path_parts(relative)
    path = project_dir.joinpath(*parts)
    if os.open not in os.supports_dir_fd:
        resolved = _resolve_business_file(project_dir, relative)
        with resolved.open("rb") as handle:
            opened = os.fstat(handle.fileno())
            current = os.lstat(resolved)
            if not stat.S_ISREG(opened.st_mode) or not stat.S_ISREG(current.st_mode):
                raise ValueError("path 必须指向普通文件")
            if (opened.st_dev, opened.st_ino) != (current.st_dev, current.st_ino):
                raise ValueError("path 在安全校验后发生变化")
            raw = handle.read(BUSINESS_FILE_MAX_BYTES + 1)
    else:
        directory_flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
        directory_fd = os.open(project_dir, directory_flags)
        try:
            for part in parts[:-1]:
                child_fd = os.open(part, directory_flags, dir_fd=directory_fd)
                os.close(directory_fd)
                directory_fd = child_fd
            file_fd = os.open(parts[-1], os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW, dir_fd=directory_fd)
            try:
                if not stat.S_ISREG(os.fstat(file_fd).st_mode):
                    raise ValueError("path 必须指向普通文件")
                with os.fdopen(file_fd, "rb", closefd=False) as handle:
                    raw = handle.read(BUSINESS_FILE_MAX_BYTES + 1)
            finally:
                os.close(file_fd)
        except FileNotFoundError:
            raise
        except OSError as exc:
            raise ValueError("path 必须指向无 symlink 的普通文件") from exc
        finally:
            os.close(directory_fd)
    if len(raw) > BUSINESS_FILE_MAX_BYTES:
        raise _BusinessFileTooLargeError(f"文件超过 {BUSINESS_FILE_MAX_BYTES} 字节读取上限")
    return raw, path


def _decode_business_file(project_dir: Path, relative: str) -> tuple[Any, str, str, int]:
    raw, path = _read_business_file(project_dir, relative)
    etag = prefixed(hashlib.sha256(raw).hexdigest())
    text = raw.decode("utf-8")
    if path.suffix.lower() == ".json":
        content = json.loads(text)
        revision = prefixed_canonical_json_digest(content)
    else:
        content = text
        revision = etag
    return content, revision, etag, len(raw)


def _business_file_entries(
    project_dir: Path,
    *,
    source_only: bool = False,
) -> list[ProjectFileEntry]:
    candidates = [] if source_only else [project_dir / "project.json"]
    for dirname in ("source",) if source_only else ("source", "scripts"):
        directory = project_dir / dirname
        if directory.is_dir() and not directory.is_symlink():
            candidates.extend(directory.iterdir())
    drafts = project_dir / "drafts"
    if not source_only and drafts.is_dir() and not drafts.is_symlink():
        for episode_dir in drafts.iterdir():
            if episode_dir.is_dir() and not episode_dir.is_symlink() and _EPISODE_DIR_RE.fullmatch(episode_dir.name):
                candidates.extend(episode_dir.iterdir())

    entries: list[ProjectFileEntry] = []
    for candidate in candidates:
        try:
            relative = candidate.relative_to(project_dir).as_posix()
            raw, _path = _read_business_file(project_dir, relative)
            etag = prefixed(hashlib.sha256(raw).hexdigest())
            size = len(raw)
        except (FileNotFoundError, OSError, TypeError, ValueError):
            continue
        entries.append(ProjectFileEntry(path=relative, size=size, etag=etag))
    return sorted(entries, key=lambda entry: entry.path)


def _file_problem(name: str, exc: BaseException) -> ToolProblem:
    if isinstance(exc, FileNotFoundError):
        return ToolProblem("file_not_found", f"{name} 文件不存在")
    if isinstance(exc, (json.JSONDecodeError, UnicodeError)):
        return ToolProblem("invalid_content", f"{name} 文件不是有效的 UTF-8 JSON/文本")
    if isinstance(exc, _BusinessFileTooLargeError):
        return ToolProblem("file_too_large", str(exc))
    if isinstance(exc, (TypeError, ValueError)):
        return ToolProblem("unsafe_path", str(exc))
    return ToolProblem("internal_error", f"{name} 失败: {exc}")


def _get_project_content_sync(project_name: str, projects: ProjectManager) -> ProjectContent:
    project = projects.load_project(project_name)
    return ProjectContent(revision=prefixed_canonical_json_digest(project), project=project)


async def get_project_content(
    _request: ToolRequest[NoArguments],
    scope: ProjectScope,
    _caller: CallerContext,
    services: Services,
) -> ToolOutcome[ProjectContent]:
    try:
        content = await asyncio.to_thread(_get_project_content_sync, scope.project_name, services.projects)
    except FileNotFoundError as exc:
        return ToolOutcome(problem=ToolProblem("project_not_found", f"项目未找到或缺 project.json: {exc}"))
    except Exception as exc:
        return ToolOutcome(problem=ToolProblem("internal_error", f"get_project_content 失败: {exc}"))
    return ToolOutcome(value=content)


async def get_episode_script(
    request: ToolRequest[EpisodeScriptRequest],
    scope: ProjectScope,
    _caller: CallerContext,
    services: Services,
) -> ToolOutcome[EpisodeScriptContent]:
    """读一集剧本并签发 revision；迁移失败的项目不签发 revision，返回完整的迁移 problem。"""
    filename = request.value.script
    if not filename or "/" in filename or "\\" in filename or filename in {".", ".."}:
        return ToolOutcome(problem=ToolProblem("invalid_request", "script 必须是纯文件名"))
    try:
        failure = await asyncio.to_thread(project_migration_failure, scope.project_name, services.projects)
        if failure is not None:
            return ToolOutcome(problem=_migration_tool_problem(failure))
        script = await asyncio.to_thread(services.projects.load_script_readonly, scope.project_name, filename)
    except FileNotFoundError as exc:
        return ToolOutcome(problem=ToolProblem("file_not_found", str(exc)))
    except (TypeError, ValueError) as exc:
        return ToolOutcome(problem=ToolProblem("invalid_request", str(exc)))
    except Exception as exc:
        return ToolOutcome(problem=ToolProblem("internal_error", f"get_episode_script 失败: {exc}"))
    return ToolOutcome(
        value=EpisodeScriptContent(revision=script_revision(script), script_filename=filename, script=script)
    )


class PromptPreviewRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    script: str = Field(min_length=1, description="剧本纯文件名（不含目录），如 episode_1.json")
    item_id: str = Field(min_length=1, description="分镜条目 id（segment_id / scene_id / shot_id / unit_id），如 E1S01")


async def get_prompt_preview(
    request: ToolRequest[PromptPreviewRequest],
    scope: ProjectScope,
    _caller: CallerContext,
    services: Services,
) -> ToolOutcome[ItemPromptPreview]:
    """渲染一个条目当前会送进图像 / 视频模型的最终提示词文本。

    与执行路径共用同一渲染出口，结果逐字等于本次生成实际发出的提示词。只读：不向供应商
    发请求、不产生费用、不写产物清单。``unavailable`` 是稳定的机器可读原因码，两个 host
    原样透传，UI 侧的成品文案由 REST 路由按请求语言渲染。
    """
    filename = request.value.script
    if "/" in filename or "\\" in filename or filename in {".", ".."}:
        return ToolOutcome(problem=ToolProblem("invalid_request", "script 必须是纯文件名"))
    try:
        if problem := await migration_gate(scope, services):
            return ToolOutcome(problem=problem)
        preview = await preview_item_prompts(
            scope.project_name, filename, request.value.item_id, projects=services.projects
        )
    except ScriptItemNotFound:
        return ToolOutcome(problem=ToolProblem("item_not_found", f"剧本中不存在分镜 {request.value.item_id}"))
    except FileNotFoundError as exc:
        return ToolOutcome(problem=ToolProblem("file_not_found", str(exc)))
    except (TypeError, ValueError) as exc:
        return ToolOutcome(problem=ToolProblem("invalid_request", str(exc)))
    except Exception as exc:
        return ToolOutcome(problem=ToolProblem("internal_error", f"get_prompt_preview 失败: {exc}"))
    return ToolOutcome(value=preview)


class ReviewPromptRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    text: str | None = Field(
        default=None,
        description="直接评测的提示词正文；与 script + item_id 二选一。传入时 duration_seconds 必填。",
    )
    script: str | None = Field(
        default=None, description="剧本纯文件名（不含目录），如 episode_2.json；从项目读取时使用。"
    )
    item_id: str | None = Field(default=None, description="分镜条目 id，如 E2S01；与 script 一起使用。")
    duration_seconds: float | None = Field(
        default=None,
        gt=0,
        description="分镜时长（秒）。text 模式必填；item 模式省略时从剧本读取。",
    )
    registered_names: list[str] = Field(
        default_factory=list, description="已登记资产名清单；item 模式省略时从项目补全。"
    )
    character_names: list[str] = Field(default_factory=list, description="已登记角色名；item 模式省略时从项目补全。")
    prop_names: list[str] = Field(default_factory=list, description="已登记道具名；item 模式省略时从项目补全。")
    scene_names: list[str] = Field(default_factory=list, description="已登记场景名；item 模式省略时从项目补全。")
    previous_text: str | None = Field(default=None, description="上一条分镜的提示词正文；item 模式省略时自动取上一条。")
    has_dialogue: bool = Field(
        default=False,
        description=(
            "该提示词所在镜头是否有台词。有台词时每段动作预算收紧为一个主动作加一个反应；"
            "item 模式会自动读取脚本里的 utterances。"
        ),
    )

    @model_validator(mode="after")
    def _require_source(self) -> ReviewPromptRequest:
        has_text = bool(self.text and self.text.strip())
        has_item = bool(self.script and self.item_id)
        if has_text == has_item:
            raise ValueError("text 与 script + item_id 必须二选一")
        if has_text and self.duration_seconds is None:
            raise ValueError("text 模式必须提供 duration_seconds")
        return self


async def review_prompt(
    request: ToolRequest[ReviewPromptRequest],
    scope: ProjectScope,
    _caller: CallerContext,
    services: Services,
) -> ToolOutcome[dict[str, object]]:
    """评测时间段式分镜提示词：动作密度、可行性、空间调度、资产绑定与首尾帧。

    只读：不改写提示词、不写项目、不入队。``text`` 模式评测任意文本；``script + item_id``
    模式从项目读取该条提示词、时长、出场资产与上一条承接文本。
    """
    value = request.value
    try:
        if value.text and value.text.strip():
            return ToolOutcome(
                value=review_timed_prompt(
                    value.text,
                    duration_seconds=value.duration_seconds,
                    registered_names=value.registered_names,
                    character_names=value.character_names,
                    registered_props=value.prop_names,
                    scene_names=value.scene_names,
                    previous_text=value.previous_text,
                    has_dialogue=value.has_dialogue,
                )
            )
        filename = value.script or ""
        if "/" in filename or "\\" in filename or filename in {".", ".."}:
            return ToolOutcome(problem=ToolProblem("invalid_request", "script 必须是纯文件名"))
        if problem := await migration_gate(scope, services):
            return ToolOutcome(problem=problem)
        projects = services.projects
        script = await asyncio.to_thread(projects.load_script, scope.project_name, filename)
        project = await asyncio.to_thread(projects.load_project, scope.project_name)
        items, id_field, _, _, _ = get_storyboard_items(script)
        index = next((i for i, item in enumerate(items) if str(item.get(id_field, "")) == value.item_id), None)
        if index is None:
            return ToolOutcome(problem=ToolProblem("item_not_found", f"剧本中不存在分镜 {value.item_id}"))
        item = items[index]
        previous_text = value.previous_text
        if previous_text is None and index > 0:
            previous_text = shot_scene_text(items[index - 1])
        characters = {str(name) for name in (project.get("characters") or {})}
        props = {str(name) for name in (project.get("props") or {})}
        scenes = {str(name) for name in (project.get("scenes") or {})}
        prop_descriptions = {
            str(name): str(record.get("description") or "")
            for name, record in (project.get("props") or {}).items()
            if isinstance(record, dict)
        }
        cast_names = {
            str(name)
            for field in ("characters_in_scene", "props")
            for name in (item.get(field) or [])
            if isinstance(name, str) and name.strip()
        }
        duration = value.duration_seconds if value.duration_seconds is not None else item.get("duration_seconds")
        result = review_timed_prompt(
            shot_scene_text(item),
            duration_seconds=duration,
            registered_names=value.registered_names or characters | props | scenes,
            character_names=value.character_names or characters,
            registered_props=value.prop_names or props,
            scene_names=value.scene_names or scenes,
            previous_text=previous_text,
            has_dialogue=bool(item.get("utterances")) or value.has_dialogue,
            cast_names=cast_names,
            prop_descriptions=prop_descriptions,
        )
    except FileNotFoundError as exc:
        return ToolOutcome(problem=ToolProblem("file_not_found", str(exc)))
    except (TypeError, ValueError) as exc:
        return ToolOutcome(problem=ToolProblem("invalid_request", str(exc)))
    except Exception as exc:
        return ToolOutcome(problem=ToolProblem("internal_error", f"review_prompt 失败: {exc}"))
    return ToolOutcome(value=result)


async def list_source_files(
    _request: ToolRequest[NoArguments],
    scope: ProjectScope,
    _caller: CallerContext,
    services: Services,
) -> ToolOutcome[SourceFilesContent]:
    try:
        project_dir = services.projects.get_project_path(scope.project_name)
        files = await asyncio.to_thread(
            _business_file_entries,
            project_dir,
            source_only=True,
        )
        revision = prefixed_canonical_json_digest([entry.model_dump() for entry in files])
        return ToolOutcome(value=SourceFilesContent(revision=revision, files=files))
    except Exception as exc:
        return ToolOutcome(problem=_file_problem("list_source_files", exc))


async def get_source_text(
    request: ToolRequest[SourceTextRequest],
    scope: ProjectScope,
    _caller: CallerContext,
    services: Services,
) -> ToolOutcome[SourceTextContent]:
    path = request.value.path
    try:
        project_dir = services.projects.get_project_path(scope.project_name)
        if not path.startswith("source/"):
            raise ValueError("path 必须指向 source/ 下的文本文件")
        content, revision, etag, _size = await asyncio.to_thread(_decode_business_file, project_dir, path)
        if not isinstance(content, str):
            raise ValueError("source 文件必须是文本")
        return ToolOutcome(value=SourceTextContent(revision=revision, etag=etag, path=path, text=content))
    except Exception as exc:
        return ToolOutcome(problem=_file_problem("get_source_text", exc))


async def list_project_files(
    _request: ToolRequest[NoArguments],
    scope: ProjectScope,
    _caller: CallerContext,
    services: Services,
) -> ToolOutcome[ProjectFilesContent]:
    try:
        files = await asyncio.to_thread(
            _business_file_entries,
            services.projects.get_project_path(scope.project_name),
        )
        revision = prefixed_canonical_json_digest([entry.model_dump() for entry in files])
        return ToolOutcome(value=ProjectFilesContent(revision=revision, files=files))
    except Exception as exc:
        return ToolOutcome(problem=_file_problem("list_project_files", exc))


async def read_project_file(
    request: ToolRequest[ProjectFileRequest],
    scope: ProjectScope,
    _caller: CallerContext,
    services: Services,
) -> ToolOutcome[ProjectFileContent]:
    path = request.value.path
    try:
        project_dir = services.projects.get_project_path(scope.project_name)
        content, revision, etag, _size = await asyncio.to_thread(_decode_business_file, project_dir, path)
        return ToolOutcome(value=ProjectFileContent(revision=revision, etag=etag, path=path, content=content))
    except Exception as exc:
        return ToolOutcome(problem=_file_problem("read_project_file", exc))


class CreateProjectToolRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    name: str = Field(description="项目唯一标识，只能包含字母、数字和连字符；后续工具以它寻址项目")
    title: str = Field(default="", description="用户可见的项目标题")
    content_mode: Literal["drama"] = Field(default="drama", description="短剧工厂项目")
    generation_mode: Literal["storyboard"] = Field(
        default="storyboard", description="工厂制作：AI 分镜、参考素材和视频"
    )
    aspect_ratio: str = Field(default="9:16", description="画面比例，如 9:16、16:9")
    default_duration: int | None = Field(
        default=None, gt=0, description="默认单镜时长（秒）；缺省不写入，由视频模型能力决定；广告/短片项目不可用"
    )
    narration_delivery: NarrationDelivery = Field(
        default=POST_PRODUCTION,
        description=(
            "旁白交付方式：post_production 后期配音（画外音文字随字幕交付，创作者自行配音）、"
            "use_tts 由 ArcReel 生成 TTS 旁白配音；创建后用户可在项目设置里修改"
        ),
    )
    audio_backend: str | SkipJsonSchema[None] = Field(
        default=None,
        description="TTS 模型，形如 provider/model；仅 use_tts 使用，省略时取全局默认音频模型",
    )
    narration_voice: str | SkipJsonSchema[None] = Field(
        default=None, description="旁白音色 id；仅 use_tts 使用，省略时取全局默认音色"
    )
    narration_speed: float | None = Field(
        default=None,
        description="配音语速倍率（正数）；仅 use_tts 使用，省略时取全局默认，null 表示不向供应商传语速",
    )


async def list_projects(
    _request: ToolRequest[NoArguments],
    _caller: CallerContext,
    services: Services,
) -> ToolOutcome[list[dict[str, Any]]]:
    def _list() -> list[dict[str, Any]]:
        result = []
        for name in sorted(services.projects.list_projects()):
            try:
                project = services.projects.load_project(name)
            except (FileNotFoundError, ValueError):
                continue
            result.append(
                {
                    "name": name,
                    "title": project.get("title", ""),
                    "content_mode": project.get("content_mode"),
                    "generation_mode": project.get("generation_mode"),
                }
            )
        return result

    try:
        return ToolOutcome(value=await asyncio.to_thread(_list))
    except Exception as exc:
        return ToolOutcome(problem=ToolProblem("internal_error", f"list_projects 失败: {exc}"))


_NARRATION_CONFIG_PROBLEMS = {
    "narration_tts_model_required": "use_tts 需要 TTS 模型：传 audio_backend（provider/model），或先让用户配置音频供应商",
    "narration_tts_model_invalid": "audio_backend 不是可用的 TTS 模型，需为音频供应商下的 provider/model",
    "narration_tts_voice_required": "use_tts 需要非空的 narration_voice",
    "narration_tts_speed_invalid": "narration_speed 必须是正的有限数值或 null",
}


async def create_project(
    request: ToolRequest[CreateProjectToolRequest],
    _caller: CallerContext,
    services: Services,
) -> ToolOutcome[dict[str, Any]]:
    value = request.value
    try:
        narration = await new_project_narration_fields(
            NarrationSettingsInput(
                delivery=value.narration_delivery,
                audio_backend=value.audio_backend,
                narration_voice=value.narration_voice,
                narration_speed=value.narration_speed,
                provided=frozenset(value.model_fields_set & {"audio_backend", "narration_voice", "narration_speed"}),
            ),
            resolver=services.capabilities,
        )
    except NarrationConfigError as exc:
        return ToolOutcome(problem=ToolProblem("invalid_request", _NARRATION_CONFIG_PROBLEMS[exc.code]))

    def _create() -> dict[str, Any]:
        name = services.projects.normalize_project_name(value.name)
        services.projects.create_project(name, content_mode=value.content_mode, publish=False)
        try:
            project = services.projects.create_project_metadata(
                name,
                value.title,
                content_mode=value.content_mode,
                aspect_ratio=value.aspect_ratio,
                default_duration=value.default_duration,
                narration=narration,
            )
        except Exception:
            services.projects.delete_project_directory(name)
            raise
        return {"name": name, "project": project}

    try:
        return ToolOutcome(value=await _run_sync_transaction(_create))
    except FileExistsError as exc:
        return ToolOutcome(problem=ToolProblem("project_exists", str(exc)))
    except ValueError as exc:
        return ToolOutcome(problem=ToolProblem("invalid_request", str(exc)))
    except Exception as exc:
        return ToolOutcome(problem=ToolProblem("internal_error", f"create_project 失败: {exc}"))


async def get_workflow_plan(
    request: ToolRequest[WorkflowPlanRequest],
    scope: ProjectScope,
    _caller: CallerContext,
    services: Services,
) -> ToolOutcome[WorkflowPlan]:
    try:
        plan = await services.workflow_planner.get_plan(
            scope.project_name,
            request.value,
            user_id=_caller.user_id,
            queue=services.queue,
            config_resolver=services.capabilities,
        )
    except WorkflowRequestError as exc:
        return ToolOutcome(problem=ToolProblem("invalid_request", str(exc)))
    except Exception as exc:
        return ToolOutcome(problem=ToolProblem("internal_error", f"get_workflow_plan 失败: {exc}"))
    return ToolOutcome(value=plan)


async def get_video_capabilities(
    _request: ToolRequest[NoArguments],
    scope: ProjectScope,
    _caller: CallerContext,
    services: Services,
) -> ToolOutcome[dict[str, Any]]:
    try:
        project = await asyncio.to_thread(services.projects.load_project, scope.project_name)
        generation_type = video_bucket_for_request(caps_generation_mode(project), "reference")
        payload = await services.capabilities.video_capabilities_for_project(project, generation_type=generation_type)
        payload["duration_constraints"] = duration_constraints_payload(
            await capability_request_facts(
                project,
                generation_type=generation_type,
                config_resolver=services.capabilities,
            )
        )
    except FileNotFoundError as exc:
        return ToolOutcome(problem=ToolProblem("project_not_found", f"项目未找到或缺 project.json: {exc}"))
    except VideoRequestFactsError as exc:
        failure = exc.failure
        return ToolOutcome(
            problem=ToolProblem(
                failure.code,
                f"无法解析视频模型能力: {failure.summary()}",
                action=failure.action,
                params=failure.parameters(),
            )
        )
    except ValueError as exc:
        return ToolOutcome(problem=ToolProblem("capabilities_unresolved", f"无法解析视频模型能力: {exc}"))
    except Exception as exc:
        return ToolOutcome(problem=ToolProblem("internal_error", f"get_video_capabilities 失败: {exc}"))
    return ToolOutcome(value=payload)


def _script_edit_failure(
    request: PatchEpisodeScriptRequest,
    current: dict[str, Any],
    *,
    code: str,
    reason: str,
    next_action: str,
    operation_index: int | None = None,
    unit_id: str | None = None,
    location: tuple[str | int, ...] = (),
) -> ScriptBatchEditResult:
    revision = script_revision(current)
    episode = current.get("episode")
    return ScriptBatchEditResult(
        success=False,
        script=request.script,
        episode=episode if isinstance(episode, int) and not isinstance(episode, bool) else None,
        before_revision=revision,
        revision=revision,
        problems=(
            ScriptBatchEditProblem(
                code=code,
                operation_index=operation_index,
                unit_id=unit_id,
                locations=(ScriptBatchEditLocation(path=location),) if location else (),
                reason=reason,
                next_action=next_action,
            ),
        ),
    )


def _project_patch_operations(
    script: dict[str, Any],
    operations: list[PatchEpisodeScriptOperation],
) -> tuple[list[dict[str, Any]], list[int], frozenset[int]]:
    """Project public structural ops onto the existing transactional command."""
    preview = copy.deepcopy(script)
    projected: list[dict[str, Any]] = []
    source_indexes: list[int] = []
    fresh_insert_indexes: set[int] = set()

    def append(operation: dict[str, Any], source_index: int, *, fresh_insert: bool = False) -> None:
        if fresh_insert:
            fresh_insert_indexes.add(len(projected))
        projected.append(operation)
        source_indexes.append(source_index)

    for index, operation in enumerate(operations):

        def apply(
            action: Callable[[], Any],
            *,
            location: tuple[str | int, ...],
            unit_id: str | None = None,
            operation_index: int = index,
        ) -> Any:
            try:
                return action()
            except ScriptEditError as exc:
                exc.params.update(operation_index=operation_index, location=location, unit_id=unit_id)
                raise

        if isinstance(operation, PatchUpdateOperation):
            item_id = operation.id
            for field, value in operation.fields.items():
                if field.split(".", 1)[0] == "video_prompt":
                    raise ScriptEditError(
                        "video_prompt 已退役且只用于读取历史数据；请修改唯一动态分镜提示词 image_prompt",
                        operation_index=index,
                        location=("fields", *field.split(".")),
                        unit_id=item_id,
                    )
                apply(
                    lambda field=field, value=value, item_id=item_id: patch_field(preview, item_id, field, value),
                    location=("fields", *field.split(".")),
                    unit_id=item_id,
                )
            append(operation.model_dump(mode="python"), index)
            continue

        if isinstance(operation, PatchInsertOperation):
            insert_after_id = operation.after_id
            new_item = operation.item
            apply(
                lambda insert_after_id=insert_after_id, new_item=new_item: insert_segment(
                    preview, insert_after_id, new_item
                ),
                location=("after_id",),
                unit_id=insert_after_id,
            )
            items, id_field, _kind = resolve_items(preview)
            anchor = (
                -1
                if insert_after_id is None
                else next(i for i, item in enumerate(items) if str(item.get(id_field)) == insert_after_id)
            )
            append(
                {"op": "insert_after", "after_id": insert_after_id, "item": copy.deepcopy(items[anchor + 1])},
                index,
                fresh_insert=True,
            )
            continue

        if isinstance(operation, PatchMoveOperation):
            item_id = operation.id
            move_after_id = operation.after_id
            items, id_field, _kind = resolve_items(preview)
            if not any(str(item.get(id_field)) == item_id for item in items):
                raise ScriptEditError(
                    f"未找到 id={item_id!r} 的分镜", operation_index=index, location=("id",), unit_id=item_id
                )
            apply(
                lambda item_id=item_id, move_after_id=move_after_id: move_segment(preview, item_id, move_after_id),
                location=("after_id",),
                unit_id=item_id,
            )
            append({"op": "move_after", "id": item_id, "after_id": move_after_id}, index)
            continue

        if isinstance(operation, PatchRemoveOperation):
            item_id = operation.id
            apply(lambda item_id=item_id: remove_segment(preview, item_id), location=("id",), unit_id=item_id)
            append(operation.model_dump(mode="python"), index)
            continue

        item_id = operation.id
        parts = operation.parts
        items, id_field, _kind = resolve_items(preview)
        original_index = next(
            (i for i, item in enumerate(items) if str(item.get(id_field)) == item_id),
            None,
        )
        if original_index is None:
            raise ScriptEditError(
                f"未找到 id={item_id!r} 的分镜",
                operation_index=index,
                location=("id",),
                unit_id=item_id,
            )
        previous_id = str(items[original_index - 1].get(id_field)) if original_index else None
        apply(
            lambda item_id=item_id, parts=parts: split_segment(preview, item_id, parts),
            location=("parts",),
            unit_id=item_id,
        )
        items, id_field, _kind = resolve_items(preview)
        anchor = next(i for i, item in enumerate(items) if str(item.get(id_field)) == item_id)
        generated = items[anchor : anchor + len(parts)]
        append({"op": "remove", "id": item_id}, index)
        split_after_id = previous_id
        for part_index, item in enumerate(generated):
            append(
                {"op": "insert_after", "after_id": split_after_id, "item": copy.deepcopy(item)},
                index,
                fresh_insert=part_index > 0,
            )
            split_after_id = str(item[id_field])

    return projected, source_indexes, frozenset(fresh_insert_indexes)


def _remap_operation_indexes(result: ScriptBatchEditResult, source_indexes: list[int]) -> ScriptBatchEditResult:
    if not result.problems:
        return result
    remapped: list[ScriptBatchEditProblem] = []
    for problem in result.problems:
        internal_index = problem.operation_index
        public_index = (
            source_indexes[internal_index]
            if internal_index is not None and 0 <= internal_index < len(source_indexes)
            else internal_index
        )
        locations: list[ScriptBatchEditLocation] = []
        for location in problem.locations:
            path = location.path
            if len(path) >= 2 and path[0] == "operations" and isinstance(path[1], int):
                path = (path[0], public_index if public_index is not None else path[1], *path[2:])
            locations.append(location.model_copy(update={"path": path}))
        remapped.append(problem.model_copy(update={"operation_index": public_index, "locations": tuple(locations)}))
    return result.model_copy(update={"problems": tuple(remapped)})


def _patch_episode_script_sync(
    request: ToolRequest[PatchEpisodeScriptRequest],
    scope: ProjectScope,
    services: Services,
) -> ToolOutcome[ScriptBatchEditResult]:
    try:
        current = services.projects.load_script(scope.project_name, request.value.script)
    except FileNotFoundError:
        return ToolOutcome(problem=ToolProblem("script_not_found", f"剧本不存在: {request.value.script}"))
    except Exception as exc:
        return ToolOutcome(problem=ToolProblem("internal_error", f"patch_episode_script 失败: {exc}"))

    # 省略 revision 时以当前服务端版本执行；显式提供时保持并发冲突保护。
    requested_revision = request.value.base_revision
    expected_revision = requested_revision if requested_revision is not None else script_revision(current)

    if requested_revision is not None and requested_revision != script_revision(current):
        return ToolOutcome(
            value=_script_edit_failure(
                request.value,
                current,
                code="revision_conflict",
                reason="revision_mismatch",
                next_action="refresh_script",
            )
        )

    try:
        projected, source_indexes, fresh_insert_indexes = _project_patch_operations(current, request.value.operations)
    except ScriptEditError as exc:
        latest = services.projects.load_script(scope.project_name, request.value.script)
        if requested_revision is not None and requested_revision != script_revision(latest):
            return ToolOutcome(
                value=_script_edit_failure(
                    request.value,
                    latest,
                    code="revision_conflict",
                    reason="revision_mismatch",
                    next_action="refresh_script",
                )
            )
        raw_operation_index = exc.params.get("operation_index")
        operation_index = raw_operation_index if isinstance(raw_operation_index, int) else None
        raw_location = exc.params.get("location")
        operation_location = raw_location if isinstance(raw_location, tuple) else ()
        raw_unit_id = exc.params.get("unit_id")
        unit_id = raw_unit_id if isinstance(raw_unit_id, str) else None
        return ToolOutcome(
            value=_script_edit_failure(
                request.value,
                current,
                code="operation_invalid",
                reason="operation_invalid",
                next_action="fix_operation",
                operation_index=operation_index,
                unit_id=unit_id,
                location=("operations", operation_index, *operation_location) if operation_index is not None else (),
            )
        )

    command = ScriptBatchEditCommand.model_validate(
        {
            "script": request.value.script,
            "expected_revision": expected_revision,
            "operations": projected,
        }
    )
    result = ScriptBatchEditor(services.projects).execute(
        scope.project_name,
        command,
        fresh_insert_indexes=fresh_insert_indexes,
    )
    return ToolOutcome(value=_remap_operation_indexes(result, source_indexes))


async def patch_episode_script(
    request: ToolRequest[PatchEpisodeScriptRequest],
    scope: ProjectScope,
    _caller: CallerContext,
    services: Services,
) -> ToolOutcome[ScriptPatchResult]:
    outcome = await _run_sync_transaction(_patch_episode_script_sync, request, scope, services)
    if outcome.value is None:
        return ToolOutcome(problem=outcome.problem)
    return ToolOutcome(value=_script_patch_result(request.value, outcome.value))


ASSET_TABLES = tuple(spec.bucket_key for spec in ASSET_SPECS.values())
MERGEABLE_ASSET_TABLES = tuple(ASSET_SPECS[asset_type].bucket_key for asset_type in MERGEABLE_ASSET_TYPES)
PROJECT_SETTINGS = (
    EPISODE_TARGET_DURATION_FIELD,
    "source_language",
    "narration_voice",
    "narration_speed",
    "character_voice_binding",
)
EPISODE_META_FIELDS = ("title",)

_SOURCE_LANGUAGE_VALUES = ("zh", "en", "vi")


class ToolMessage(BaseModel):
    message: str


class PatchProjectRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    table: str | None = Field(
        default=None,
        description=f"（资产 upsert 分支，与 entries 同时给出）资产表，取值 {list(ASSET_TABLES)} 之一",
        json_schema_extra={"enum": [*ASSET_TABLES, None]},
    )
    entries: dict[str, Any] | None = Field(
        default=None,
        description=(
            "（资产 upsert 分支）{ 名称: { description, voice_style 等字段 } } 映射，至少一条；名称不存在则新增、"
            "存在则合并改字段。角色条目可带 derivatives: { 衍生名: { description } }，登记本体之外的另一套外观，"
            "按衍生名合并（同名改描述、新名加入、未提及的保留），description 写相对本体的变化"
        ),
    )
    settings: dict[str, Any] | None = Field(
        default=None,
        description=f"（settings 写入分支）顶层字段映射，键须在白名单 {list(PROJECT_SETTINGS)} 内，值为 null 时清除该字段",
    )

    @model_validator(mode="after")
    def _validate_shape(self) -> PatchProjectRequest:
        has_upsert = self.table is not None or self.entries is not None
        branches = (has_upsert, self.settings is not None)
        if sum(branches) > 1:
            raise ValueError("table/entries 与 settings 二选一,不能同时给出多个")
        if not any(branches):
            raise ValueError("必须提供 table+entries(资产 upsert)或 settings(顶层字段)之一")
        if has_upsert:
            if self.table is None or self.entries is None:
                raise ValueError("资产 upsert 分支必须同时提供 table 和 entries")
            if self.table not in ASSET_TABLES:
                raise ValueError(f"table 必须是 {list(ASSET_TABLES)} 之一")
            if not self.entries:
                raise ValueError("entries 必须是非空 { 名称: 字段对象 } 映射")
        if self.settings is not None and not self.settings:
            raise ValueError("settings 必须是非空 { 字段名: 值 } 映射")
        return self


class PatchProjectResult(ToolMessage):
    operation: Literal["assets", "settings"]
    changes: dict[str, Any]


class PatchEpisodeMetaRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    script: str = Field(description="剧本纯文件名（不含目录），如 episode_1.json")
    field: Literal["title"] = Field(description=f"要编辑的剧本顶层字段，白名单 {list(EPISODE_META_FIELDS)}")
    value: str = Field(description="新值；title 须为非空字符串，首尾空白会被裁剪")

    @field_validator("script")
    @classmethod
    def _validate_script(cls, value: str) -> str:
        if not value or "/" in value or "\\" in value or value in (".", ".."):
            raise ValueError(f"script 必须是纯文件名，禁止路径分隔符: {value!r}")
        return value

    @field_validator("value")
    @classmethod
    def _validate_value(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("title 必须是非空字符串")
        return value.strip()


class PatchEpisodeMetaResult(ToolMessage):
    script: str
    field: str
    value: str


class RenameAssetRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    table: str = Field(
        description=f"资产表，取值 {list(ASSET_TABLES)} 之一", json_schema_extra={"enum": list(ASSET_TABLES)}
    )
    old_name: str = Field(description="现有资产名")
    new_name: str = Field(description="新资产名；与同表既有资产冲突（按 NFC 归一判定）时整体拒绝")

    @field_validator("table")
    @classmethod
    def _validate_table(cls, value: str) -> str:
        if value not in ASSET_TABLES:
            raise ValueError(f"table 必须是 {list(ASSET_TABLES)} 之一")
        return value


class RenameAssetResult(ToolMessage):
    table: str
    old_name: str
    new_name: str
    episodes: int
    references: int
    files: int


class MergeAssetRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    table: str = Field(
        description=f"资产表，取值 {list(MERGEABLE_ASSET_TABLES)} 之一",
        json_schema_extra={"enum": list(MERGEABLE_ASSET_TABLES)},
    )
    source: str = Field(description="被并方：合并后从资产表删除")
    target: str = Field(description="保留方：同表的另一个资产，原样保留")
    as_derivative: bool = Field(
        default=False,
        description="仅 characters：true 时把 source 并为 target 的衍生，衍生名取 source 的名字，"
        "描述取 source 的描述，衍生资产图待生成",
    )
    dry_run: bool = Field(default=False, description="true 时只返回按集列出的影响，不做任何更改")

    @field_validator("table")
    @classmethod
    def _validate_table(cls, value: str) -> str:
        if value not in MERGEABLE_ASSET_TABLES:
            raise ValueError(f"table 必须是 {list(MERGEABLE_ASSET_TABLES)} 之一")
        return value


class MergeAssetEpisodeImpact(BaseModel):
    episode_id: int
    script_plan: int
    script: int
    draft: int
    prompt_text: int
    speaker: int
    storyboards: int
    videos: int


class MergeAssetResult(ToolMessage):
    table: str
    source: str
    target: str
    as_derivative: bool
    dry_run: bool
    references: int
    aliases_added: list[str]
    derivative_created: str | None
    derivatives_moved: list[str]
    derivatives_folded: list[str]
    episodes: list[MergeAssetEpisodeImpact]


class RetryProjectMigrationResult(ToolMessage):
    workflow_plan: WorkflowPlan


def _unexpected(name: str, exc: BaseException) -> ToolProblem:
    return ToolProblem("internal_error", f"{name} 失败: {exc}")


def _migration_tool_problem(failure: MigrationFailureRecord) -> ToolProblem:
    payload = migration_problem(failure).model_dump(mode="json")
    return ToolProblem(
        code=str(payload["code"]),
        detail=str(payload["detail"]),
        action=str(payload["action"]),
        params=payload.get("params"),
    )


async def migration_gate(scope: ProjectScope, services: Services) -> ToolProblem | None:
    failure = await asyncio.to_thread(project_migration_failure, scope.project_name, services.projects)
    return _migration_tool_problem(failure) if failure is not None else None


def _text_result_payload(value: TextGenerationResult) -> dict[str, Any]:
    """任务结果里的文本回执：``warnings`` 与 ``new_assets`` 只在非空时写入，读侧按 ``result.warnings`` 渲染。"""
    payload: dict[str, Any] = {"message": value.message}
    if value.warnings:
        payload["warnings"] = list(value.warnings)
    return payload


async def execute_queued_text_task(task: dict[str, Any], *, services: Services | None = None) -> dict[str, Any]:
    """只执行工厂提示词任务，源稿生成由工厂任务服务负责。"""
    if task["task_type"] != _TEXT_EPISODE_SCRIPT:
        raise ValueError(f"unsupported text task_type: {task['task_type']}")
    payload = task.get("payload") or {}
    registered = _TEXT_TASK_SERVICES.pop(str(task["task_id"]), None)
    if registered is not None:
        scope, services = registered
    else:
        scope = ProjectScope(project_name=str(task["project_name"]), data_root=DataRootLayout.current().root)
        services = services or Services.defaults(ProjectManager(scope.data_root))
    request = TextGenerationRequest(
        episode=payload["episode"],
        instructions=payload.get("instructions"),
        dry_run=bool(payload.get("dry_run")),
        entry_ids=tuple(payload.get("entry_ids") or ()),
        rewrite=bool(payload.get("rewrite")),
        fields=tuple(payload.get("fields") or ()),
        overwrite_revision=payload.get("overwrite_revision"),
    )
    outcome = await _execute_text_handler(
        "generate_episode_script", generate_episode_script_handler, request, scope, services
    )
    if outcome.problem is not None:
        raise RuntimeError(encode_generation_problem(_queued_generation_problem(outcome.problem)))
    if outcome.value is None:
        raise RuntimeError("text task returned no result")
    return _text_result_payload(outcome.value)


def _coerce_numeric_string(value: str, parser: Callable[[str], int | float], message: str) -> int | float:
    try:
        return parser(value.strip())
    except ValueError:
        raise ValueError(message) from None


def _coerce_setting_value(key: str, value: Any) -> Any:
    if key == EPISODE_TARGET_DURATION_FIELD:
        if value is None:
            return None
        message = (
            f"{EPISODE_TARGET_DURATION_FIELD} 必须是 {MIN_EPISODE_TARGET_DURATION}-"
            f"{MAX_EPISODE_TARGET_DURATION} 秒的整数或 null,收到 {value!r}"
        )
        if isinstance(value, str):
            value = _coerce_numeric_string(value, int, message)
        if not is_valid_episode_target_duration(value):
            raise ValueError(message)
        return value
    if key == "source_language":
        if value is not None and (not isinstance(value, str) or value not in _SOURCE_LANGUAGE_VALUES):
            raise ValueError(f"source_language 必须是 {list(_SOURCE_LANGUAGE_VALUES)} 之一或 null,收到 {value!r}")
        return value
    if key == "brief":
        if value is not None and not isinstance(value, str):
            raise ValueError(f"brief 必须是字符串或 null,收到 {value!r}")
        return value
    if key == "character_voice_binding":
        if value is not None and (not isinstance(value, str) or value not in VALID_CHARACTER_VOICE_BINDINGS):
            raise ValueError(
                f"character_voice_binding 必须是 {sorted(VALID_CHARACTER_VOICE_BINDINGS)} 之一或 null,收到 {value!r}"
            )
        return value
    if key == "narration_voice":
        if value is not None and (not isinstance(value, str) or not value.strip()):
            raise ValueError(f"narration_voice 必须是非空字符串或 null,收到 {value!r}")
        return value
    if key == "narration_speed":
        if value is None:
            return None
        if isinstance(value, str):
            value = _coerce_numeric_string(value, float, f"narration_speed 必须是正的有限数值或 null,收到 {value!r}")
        is_number = isinstance(value, (int, float)) and not isinstance(value, bool)
        try:
            is_valid = is_number and math.isfinite(value) and value > 0
        except OverflowError:
            is_valid = False
        if not is_valid:
            raise ValueError(f"narration_speed 必须是正的有限数值或 null,收到 {value!r}")
        return value
    raise ValueError(f"settings 字段 {key!r} 缺类型校验")


def _format_settings(changes: dict[str, tuple[str, Any]]) -> str:
    set_items = [(key, value) for key, (operation, value) in changes.items() if operation == "set"]
    cleared = [key for key, (operation, _) in changes.items() if operation == "clear"]
    unchanged = [key for key, (operation, _) in changes.items() if operation == "noop"]
    parts = []
    if set_items:
        parts.append("已更新 " + ", ".join(f"{key}={value}" for key, value in set_items))
    if cleared:
        parts.append("已清除 " + ", ".join(cleared))
    if unchanged:
        parts.append("无变更 " + ", ".join(unchanged))
    icon = "ℹ️" if not set_items and not cleared else "✅"
    return f"{icon} settings: {'; '.join(parts) if parts else '无变更'}"


def _format_upsert(table: str, result: dict[str, Any]) -> str:
    added = sorted(result.get("added") or [])
    merged = sorted(result.get("merged") or [])
    noop = sorted(result.get("noop") or [])
    dropped_fields = result.get("dropped_fields") or {}
    dropped_legacy = result.get("dropped_legacy") or {}
    parts = []
    if added:
        parts.append(f"新增 {len(added)} 个: {', '.join(added)}")
    if merged:
        parts.append(f"合并改字段 {len(merged)} 个: {', '.join(merged)}")
    if noop:
        parts.append(f"无可写字段已跳过 {len(noop)} 个: {', '.join(noop)}")
    lines = [
        f"{'ℹ️' if not added and not merged else '✅'} {table}: {'; '.join(parts) if parts else '无变更（所有条目均无可写字段）'}"
    ]
    if dropped_fields:
        detail = "; ".join(f"{name}: {', '.join(fields)}" for name, fields in sorted(dropped_fields.items()))
        lines += [
            f"⚠️  以下字段不在 Agent 可编辑范围,已忽略 → {detail}",
            "   说明: reference_image 由用户上传/系统管理;",
            "   character_sheet / scene_sheet / prop_sheet 由资产生成流水线回写,不可手动设置。",
        ]
    if dropped_legacy:
        detail = "; ".join(f"{name}: {', '.join(fields)}" for name, fields in sorted(dropped_legacy.items()))
        lines.append(f"ℹ️  以下历史字段已废弃,本次未持久化 → {detail}")
    return "\n".join(lines)


def _patch_project_sync(
    request: ToolRequest[PatchProjectRequest],
    scope: ProjectScope,
    services: Services,
) -> ToolOutcome[PatchProjectResult]:
    value = request.value
    try:
        if value.settings is not None:
            coerced = {}
            for key, field_value in value.settings.items():
                if key not in PROJECT_SETTINGS:
                    raise ValueError(f"settings 字段 {key!r} 不在白名单 {list(PROJECT_SETTINGS)} 内")
                coerced[key] = _coerce_setting_value(key, field_value)
            diagnostics: dict[str, tuple[str, Any]] = {}

            def mutate_settings(project_data: dict[str, Any]) -> None:
                for key, field_value in coerced.items():
                    current = project_data.get(key)
                    if field_value is None:
                        diagnostics[key] = ("clear", None) if key in project_data else ("noop", None)
                        project_data.pop(key, None)
                    elif current == field_value:
                        diagnostics[key] = ("noop", current)
                    else:
                        diagnostics[key] = ("set", field_value)
                        project_data[key] = field_value
                try:
                    validate_project_narration_config(project_data)
                except NarrationConfigError as exc:
                    raise ValueError(
                        f"项目的旁白交付方式是 TTS 配音，TTS 快照必须完整，本次修改被拒绝（{exc.code}）"
                    ) from exc

            services.projects.update_project(scope.project_name, mutate_settings)
            return ToolOutcome(
                value=PatchProjectResult(
                    message=_format_settings(diagnostics), operation="settings", changes=diagnostics
                )
            )
        assert value.table is not None
        assert value.entries is not None
        changes = services.projects.upsert_assets(scope.project_name, value.table, value.entries)
        return ToolOutcome(
            value=PatchProjectResult(message=_format_upsert(value.table, changes), operation="assets", changes=changes)
        )
    except Exception as exc:
        return ToolOutcome(problem=_unexpected("patch_project", exc))


async def patch_project(
    request: ToolRequest[PatchProjectRequest],
    scope: ProjectScope,
    _caller: CallerContext,
    services: Services,
) -> ToolOutcome[PatchProjectResult]:
    return await _run_sync_transaction(_patch_project_sync, request, scope, services)


def _patch_episode_meta_sync(
    request: ToolRequest[PatchEpisodeMetaRequest],
    scope: ProjectScope,
    services: Services,
) -> ToolOutcome[PatchEpisodeMetaResult]:
    value = request.value
    try:
        with services.projects.locked_script(scope.project_name, value.script) as script:
            script[value.field] = value.value
    except Exception as exc:
        return ToolOutcome(problem=_unexpected("patch_episode_meta", exc))
    return ToolOutcome(
        value=PatchEpisodeMetaResult(
            message=f"✅ 已更新分集{value.field}为「{value.value}」",
            script=value.script,
            field=value.field,
            value=value.value,
        )
    )


async def patch_episode_meta(
    request: ToolRequest[PatchEpisodeMetaRequest],
    scope: ProjectScope,
    _caller: CallerContext,
    services: Services,
) -> ToolOutcome[PatchEpisodeMetaResult]:
    return await _run_sync_transaction(_patch_episode_meta_sync, request, scope, services)


def _merge_episode_line(project: Mapping[str, Any], impact: AssetMergeEpisodeImpact) -> str:
    counts = (
        ("脚本规划", impact.script_plan),
        ("正式脚本", impact.script),
        ("草稿", impact.draft),
        ("提示词正文", impact.prompt_text),
        ("说话人", impact.speaker),
    )
    references = "、".join(f"{label} {count} 处" for label, count in counts if count) or "无引用改写"
    return (
        f"- {describe_episode_for_agent(project, impact.episode)}：{references}；"
        f"过期分镜图 {impact.storyboards} 张、视频 {impact.videos} 段"
    )


def _merge_asset_message(project: Mapping[str, Any], report: AssetMergeReport) -> str:
    how = f"并为 {report.target!r} 的衍生" if report.as_derivative else f"并入 {report.target!r}"
    head = (
        f"预览：把 {report.table} 资产 {report.source!r} {how}，将改写 {report.references} 处引用。"
        if report.dry_run
        else f"已把 {report.table} 资产 {report.source!r} {how}，改写 {report.references} 处引用。"
    )
    lines = [head, *(_merge_episode_line(project, impact) for impact in report.episodes)]
    if report.aliases_added:
        lines.append("追加为保留方别名：" + "、".join(report.aliases_added))
    if report.derivative_created is not None:
        lines.append(f"新建衍生 {report.derivative_created!r}，资产图待生成")
    if report.derivatives_moved:
        lines.append("迁到保留方名下的衍生：" + "、".join(report.derivatives_moved))
    if report.derivatives_folded:
        lines.append("与保留方已有衍生同名、并入已有衍生：" + "、".join(report.derivatives_folded))
    lines.append(
        "被并方的描述、资产图及版本历史、声音设置、原图与参考音频不保留。"
        if report.dry_run
        else "被并方的描述、资产图及版本历史、声音设置、原图与参考音频已删除。"
    )
    return "\n".join(lines)


async def merge_asset(
    request: ToolRequest[MergeAssetRequest],
    scope: ProjectScope,
    _caller: CallerContext,
    services: Services,
) -> ToolOutcome[MergeAssetResult]:
    value = request.value

    def _merge() -> tuple[AssetMergeReport, dict[str, Any]]:
        report = services.projects.merge_asset(
            scope.project_name,
            value.table,
            value.source,
            value.target,
            as_derivative=value.as_derivative,
            dry_run=value.dry_run,
        )
        return report, services.projects.load_project(scope.project_name)

    try:
        report, project = await _run_sync_transaction(_merge)
    except AssetMergeNotFoundError as exc:
        return ToolOutcome(problem=ToolProblem("invalid_request", f"{value.table} 中不存在名为 {exc.name!r} 的资产"))
    except AssetMergeRejectedError as exc:
        return ToolOutcome(problem=ToolProblem("invalid_request", str(exc)))
    except Exception as exc:
        return ToolOutcome(problem=_unexpected("merge_asset", exc))
    return ToolOutcome(
        value=MergeAssetResult(
            message=_merge_asset_message(project, report),
            table=value.table,
            source=report.source,
            target=report.target,
            as_derivative=report.as_derivative,
            dry_run=report.dry_run,
            references=report.references,
            aliases_added=list(report.aliases_added),
            derivative_created=report.derivative_created,
            derivatives_moved=list(report.derivatives_moved),
            derivatives_folded=list(report.derivatives_folded),
            episodes=[
                MergeAssetEpisodeImpact(
                    episode_id=impact.episode,
                    script_plan=impact.script_plan,
                    script=impact.script,
                    draft=impact.draft,
                    prompt_text=impact.prompt_text,
                    speaker=impact.speaker,
                    storyboards=impact.storyboards,
                    videos=impact.videos,
                )
                for impact in report.episodes
            ],
        )
    )


async def rename_asset(
    request: ToolRequest[RenameAssetRequest],
    scope: ProjectScope,
    _caller: CallerContext,
    services: Services,
) -> ToolOutcome[RenameAssetResult]:
    value = request.value
    try:
        report = await _run_sync_transaction(
            services.projects.rename_asset,
            scope.project_name,
            value.table,
            value.old_name,
            value.new_name,
        )
    except Exception as exc:
        return ToolOutcome(problem=_unexpected("rename_asset", exc))
    message = (
        f"已把 {value.table} 资产 {report.old_name!r} 重命名为 {report.new_name!r}:"
        f"更新 {report.episodes} 集共 {report.references} 处引用,迁移 {report.files} 个关联文件。"
    )
    return ToolOutcome(
        value=RenameAssetResult(
            message=message,
            table=value.table,
            old_name=report.old_name,
            new_name=report.new_name,
            episodes=report.episodes,
            references=report.references,
            files=report.files,
        )
    )


async def retry_project_migration(
    _request: ToolRequest[NoArguments],
    scope: ProjectScope,
    _caller: CallerContext,
    services: Services,
) -> ToolOutcome[RetryProjectMigrationResult]:
    project_dir = services.projects.get_project_path(scope.project_name)
    try:
        failure = await _run_sync_transaction(
            migrate_project_with_verdict,
            project_dir,
            recorded_episode_ids=recorded_episode_ids_on(asyncio.get_running_loop()),
        )
        if failure is not None:
            return ToolOutcome(problem=_migration_tool_problem(failure))
        plan = await services.workflow_planner.get_plan(
            scope.project_name,
            WorkflowPlanRequest(),
            user_id=_caller.user_id,
            queue=services.queue,
            config_resolver=services.capabilities,
        )
    except Exception as exc:
        try:
            residual = load_migration_failure(project_dir)
        except (FileNotFoundError, ValueError, OSError):
            residual = None
        return ToolOutcome(
            problem=_migration_tool_problem(residual) if residual else _unexpected("retry_project_migration", exc)
        )
    return ToolOutcome(
        value=RetryProjectMigrationResult(
            message="✅ 数据升级已完成，项目解除阻断。当前制作计划：\n" + plan.model_dump_json(),
            workflow_plan=plan,
        )
    )


__all__ = [
    "ASSET_TABLES",
    "EPISODE_META_FIELDS",
    "MERGEABLE_ASSET_TABLES",
    "PROJECT_SETTINGS",
    "CallerContext",
    "CreateProjectToolRequest",
    "EpisodeScriptContent",
    "EpisodeScriptRequest",
    "GenerateEpisodeScriptRequest",
    "GenerationBatchToolRequest",
    "MergeAssetRequest",
    "NoArguments",
    "PatchEpisodeMetaRequest",
    "PatchEpisodeScriptRequest",
    "PatchProjectRequest",
    "ProjectContent",
    "ProjectFileContent",
    "ProjectFileEntry",
    "ProjectFileRequest",
    "ProjectFilesContent",
    "ProjectScope",
    "PromptPreviewRequest",
    "RenameAssetRequest",
    "ScriptPatchResult",
    "ScriptSpeechAdmission",
    "ScriptSpeechProblem",
    "Services",
    "SourceFilesContent",
    "SourceTextContent",
    "SourceTextRequest",
    "TextGenerationError",
    "TextGenerationRequest",
    "TextGenerationResult",
    "ToolOutcome",
    "ToolProblem",
    "ToolRequest",
    "cancel_generation_batch",
    "create_project",
    "generate_episode_script",
    "get_episode_script",
    "get_generation_batch",
    "get_project_content",
    "get_prompt_preview",
    "get_source_text",
    "get_video_capabilities",
    "get_workflow_plan",
    "list_project_files",
    "list_projects",
    "list_source_files",
    "merge_asset",
    "patch_episode_meta",
    "patch_episode_script",
    "patch_project",
    "read_project_file",
    "rename_asset",
    "retry_project_migration",
]
