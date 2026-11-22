"""参考素材（单分镜宫格）的配置与逐格文本生成：HTTP 路由与 Agent 工具共用同一份判定。

落盘口径（ADR 0099 D-4 / D-5）不变：配置只在调用方明确保存时写入；AI 生成的逐格文本由调用方
决定是否落盘——路由回填弹窗输入框，Agent 拿回执后再决定配置哪一镜。

失败以 ``lib.infra.api_errors`` 的领域异常抛出，错误码就是 i18n key：路由由 app 级 handler
翻成 HTTP 状态与本地化文案，Agent 工具按 ``DEFAULT_LOCALE`` 转述给模型。
"""

from __future__ import annotations

import asyncio
import logging
import re
from datetime import UTC, datetime
from typing import Any

from pydantic import BaseModel, Field, ValidationError

from lib.artifacts.artifact_registration import forget_current_resource_artifact
from lib.infra.api_errors import (
    BadGatewayError,
    BadRequestError,
    ConflictError,
    NotFoundError,
    UnprocessableError,
)
from lib.project.project_manager import ProjectManager
from lib.script.factory_episode import require_factory_script
from lib.script.grid.keyframe_parser import (
    ShotFrame,
    format_grid_prompt,
    parse_grid_prompt_cells,
    parse_scene_shots,
    scene_revision_of,
    shot_scene_text,
)
from lib.script.grid.shot_grid_manager import ShotGridManager
from lib.script.grid.shot_models import ShotGrid
from lib.script.grid.shot_prompt_builder import keyframe_cell_problem, shot_grid_cells
from lib.script.shot_prompt_standard import dialogue_line_problem
from lib.script.storyboard_sequence import get_storyboard_items

logger = logging.getLogger(__name__)

#: 开放给用户的宫格规格（ADR 0099 D-1）：2×2（默认）/ 2×3 / 3×3。
SUPPORTED_LAYOUTS = {(2, 2), (2, 3), (3, 3)}

_GENERATING_STATUSES = {"generating", "confirming"}

_AUTHORED_SYSTEM_PROMPT = """你是分镜画师的提示词编辑助理。用户给你一个分镜的画面描述（镜头序列）和这一镜要画的格数，你为每一格写一段帧链中的关键帧画面：第 1 格是开始画面，最后一格是结束画面，中间各格是过程关键帧，后一格必须承接前一格的姿态、位置与视线。每一格都是冻结的单一瞬间，不是一条镜头：不要写镜头运动、先后动作或渐变过程，这些由视频阶段承担。只输出结构化结果，不写任何解释。"""

_AUTHORED_USER_TEMPLATE = """【分镜画面】
{scene}

【出场资产】（只写名字，不要描述外观，外观由参考图承担）
{assets}

【项目画风】
{style}

【任务】
把上面这个分镜拆成 {count} 个关键瞬间，一格一个，按画面里的时间顺序排列。
要求：
- 恰好 {count} 个画面，一个不多一个不少
- 景别从「远景、全景、中景、近景、特写」中选，同一分镜内要有明显变化
- 每格是一个关键瞬间：正文承接上一格的姿态/位置/视线（第一格写起始状态），只描述本格主体状态、环境、光线，用叙述句
- 每格是冻结的单一瞬间：不写镜头运动（推/拉/摇/移/跟/升/降/环绕/变焦），不写先后动作（然后/随后/最后/先…再…），不写渐变过程（逐渐/渐渐/慢慢/缓缓）
- 只写这一帧能同时看见的身体姿态、表情、手/持物、环境与光线；镜头运动与动作过程留给视频阶段
- 相邻格不要同景别、同机位、同姿态；每次换格都要有可见变化
- 最后一格收在稳定状态（动作完成后的定姿），不要停在过程里
- 资产直接写名字，不要写 @[] 之类的引用记号
- 每个出场资产至少出现一次（用资产名点名）；漏掉任何一个都算不合格
- 不得增删事件，所有格必须在同一时空里连续发生；明确的剪接点写成断点，不硬接成连续动作
"""

#: 引用字段名 → 资产类型标签，喂给 AI 时只给名字与类型。
_REFERENCE_TYPE_LABELS = {"product": "商品", "character": "角色", "scene": "场景", "prop": "道具"}

#: 逐格景别只接受这五档；与用户提示里的词表一致，避免模型返回“大远景”等未要求档位。
_AUTHORED_SHOT_SIZES = ("远景", "全景", "中景", "近景", "特写")


class _AuthoredFrame(BaseModel):
    """AI 产出的一格：景别与自包含的关键帧画面描述。"""

    shot_size: str = Field(default="", max_length=40)
    description: str = Field(min_length=1, max_length=4000)


class _AuthoredGridPrompt(BaseModel):
    frames: list[_AuthoredFrame] = Field(min_length=1)


def assert_layout(rows: int, cols: int) -> None:
    """宫格规格只接受 2×2 / 2×3 / 3×3（ADR 0099 D-1）。"""

    if (rows, cols) not in SUPPORTED_LAYOUTS:
        raise BadRequestError("shot_grid_layout_invalid")


def _storyboard_shot(projects: ProjectManager, project_name: str, *, script_file: str, episode: int, shot_id: str):
    """这一集这一镜的剧本条目与全集分镜表；不是工厂派生状态或找不到分镜时拒绝。

    分镜表一并返回，供 ``ShotGridManager.find`` 按脚本绑定选出当前宫格记录——同一分镜
    可能留着多份历史快照，只按最新文件取会读到过期记录。
    """

    script = projects.load_script(project_name, script_file)
    require_factory_script(
        projects.get_project_path(project_name), projects.load_project(project_name), script, episode
    )
    items, id_field, char_field, scene_field, prop_field = get_storyboard_items(script)
    shot = next((item for item in items if str(item.get(id_field, "")) == shot_id), None)
    if script.get("episode") != episode or shot is None:
        raise NotFoundError("shot_grid_shot_missing")
    return shot, items, (id_field, char_field, scene_field, prop_field)


def _now() -> str:
    return datetime.now(UTC).isoformat()


def save_grid_config(
    projects: ProjectManager,
    project_name: str,
    *,
    script_file: str,
    episode: int,
    shot_id: str,
    rows: int,
    cols: int,
    prompt: str | None,
) -> ShotGrid:
    """保存宫格规格与逐格镜头文本，在入队前落盘（ADR 0099 D-4）。

    同规格保存保留已有结果和实际出图留证；改规格才重置。手写格数必须精确匹配。
    """

    shot, items, (id_field, _, _, _) = _storyboard_shot(
        projects, project_name, script_file=script_file, episode=episode, shot_id=shot_id
    )
    scene_revision = scene_revision_of(shot_scene_text(shot))
    assert_layout(rows, cols)
    manager = ShotGridManager(projects.get_project_path(project_name))
    grid = manager.find(script_file=script_file, shot_id=shot_id, items=items, id_field=id_field)
    if grid is None:
        # 首次保存：记录按本次规格新建，逐格文本与留证照常落盘——新建分支不能吞掉 prompt，
        # 否则弹窗里写好的逐格文本在「确定」这一步被丢掉，出图只能回退去解析 scene。
        grid = ShotGrid.create(episode=episode, script_file=script_file, shot_id=shot_id, rows=rows, cols=cols)
        saved_prompt = prompt or ""
    else:
        saved_prompt = prompt if prompt is not None else grid.prompt
        frames = parse_grid_prompt_cells(saved_prompt)
        if saved_prompt.strip() and len(frames) != rows * cols:
            raise UnprocessableError("shot_grid_cells_invalid", count=rows * cols)
        if (grid.rows, grid.cols) == (rows, cols) and saved_prompt == grid.prompt:
            return grid
        if grid.status == "confirmed" and (grid.rows, grid.cols) != (rows, cols):
            raise ConflictError("shot_grid_spec_locked")
        if grid.status in _GENERATING_STATUSES:
            raise ConflictError("shot_grid_busy")
        if (grid.rows, grid.cols) == (rows, cols):
            grid.prompt = saved_prompt
            grid.updated_at = _now()
            manager.save(grid)
            return grid

    frames = parse_grid_prompt_cells(saved_prompt)
    if saved_prompt.strip() and len(frames) != rows * cols:
        raise UnprocessableError("shot_grid_cells_invalid", count=rows * cols)
    grid.rows, grid.cols = rows, cols
    grid.prompt = saved_prompt
    grid.scene_revision = scene_revision
    # 逐格文本是唯一输入：服务端解析并回填留证（正文进 prompt、景别进 continuity_notes）。
    grid.cells = shot_grid_cells(frames, grid.rows, grid.cols) if frames else []
    grid.status = "draft"
    grid.composite_path = None
    grid.task_id = None
    grid.image_basis = None
    grid.error_message = None
    grid.confirmed_at = None
    grid.updated_at = _now()
    manager.save(grid)
    return grid


def unconfirm_grid(
    projects: ProjectManager,
    project_name: str,
    *,
    grid_id: str,
) -> ShotGrid:
    """取消确认并把该宫格从分镜的绑定里摘掉，保留图片供查看、再次确认或重做。

    HTTP 路由与 Agent 工具共用这一份判定：已确认的宫格会锁住规格、也会挡住重做入口，
    「谁有权解锁」在两处必须一致，否则 Agent 改完提示词仍然出不了图。
    """

    manager = ShotGridManager(projects.get_project_path(project_name))
    grid = manager.get(grid_id)
    if grid is None:
        raise NotFoundError("shot_grid_missing")
    if grid.status in _GENERATING_STATUSES:
        raise ConflictError("shot_grid_busy")
    if grid.status != "confirmed":
        return grid

    def mark_unconfirmed(current: ShotGrid) -> None:
        if current.to_dict() != grid.to_dict():
            raise ConflictError("shot_grid_busy")
        current.status = "completed"
        current.confirmed_at = None
        current.updated_at = _now()
        for cell in current.cells:
            cell.confirmed = False

    def unbind() -> None:
        removed_binding: list[bool] = []

        def forget(_script_path) -> None:
            if removed_binding:
                forget_current_resource_artifact(
                    projects.get_project_path(project_name),
                    resource_type="storyboards",
                    resource_id=grid.shot_id,
                    script_file=grid.script_file,
                )

        with projects.locked_script(project_name, grid.script_file, validate=False, on_commit=forget) as script:
            items, id_field, _, _, _ = get_storyboard_items(script)
            shot = next((item for item in items if str(item.get(id_field, "")) == grid.shot_id), None)
            if shot is None:
                raise NotFoundError("shot_grid_shot_missing")
            assets = shot.setdefault("generated_assets", {})
            binding = assets.get("shot_grid", {})
            if binding.get("grid_id") and binding.get("grid_id") != grid_id:
                raise ConflictError("shot_grid_busy")
            if binding.get("grid_id") == grid_id:
                assets.pop("shot_grid", None)
                if assets.get("storyboard_image") == grid.composite_path:
                    assets.pop("storyboard_image", None)
                    removed_binding.append(True)
            projects.update_scene_status(shot)

    return manager.update_formal(grid_id, mark_unconfirmed, on_commit=unbind) or grid


def save_grid_draft(
    projects: ProjectManager,
    project_name: str,
    *,
    script_file: str,
    episode: int,
    shot_id: str,
    rows: int,
    cols: int,
    prompt: str,
) -> ShotGrid:
    """把弹窗里还没点「确定」的逐格文本存成草稿（ADR 0099 D-5）。

    只写 ``prompt``：``status`` / ``composite_path`` / ``task_id`` / ``image_basis`` / ``cells``
    与 ``scene_revision`` 全部保持原样——草稿决定「下次打开弹窗回填什么」，不是一次提交，
    因此既不会清掉已出的宫格图，也不会让「分镜提示词已变更」的提示提前消失。规格只在记录
    尚不存在时按弹窗当前选择新建：已有记录的 ``rows/cols`` 与既成宫格图的切分口径绑定，
    不能在草稿里被悄悄改掉。
    """

    _, items, (id_field, _, _, _) = _storyboard_shot(
        projects, project_name, script_file=script_file, episode=episode, shot_id=shot_id
    )
    assert_layout(rows, cols)
    manager = ShotGridManager(projects.get_project_path(project_name))
    grid = manager.find(script_file=script_file, shot_id=shot_id, items=items, id_field=id_field)
    if grid is None:
        grid = ShotGrid.create(episode=episode, script_file=script_file, shot_id=shot_id, rows=rows, cols=cols)
        grid.prompt = prompt
        grid.updated_at = _now()
        manager.save(grid)
        return grid
    if grid.prompt == prompt:
        return grid

    def write_prompt(current: ShotGrid) -> None:
        current.prompt = prompt
        current.updated_at = _now()

    return manager.update_formal(grid.id, write_prompt) or grid


def _shot_asset_entries(
    shot: dict[str, Any], char_field: str | None, scene_field: str, prop_field: str
) -> list[tuple[str, str]]:
    """这一分镜登记的资产名单（名字 + 类型），按字段序。"""

    entries: list[tuple[str, str]] = []
    for field_name, asset_type in (
        ("products_in_shot", "product"),
        (char_field, "character"),
        (scene_field, "scene"),
        (prop_field, "prop"),
    ):
        if not field_name:
            continue
        names = shot.get(field_name)
        if not isinstance(names, list):
            continue
        entries.extend(
            (name.strip(), asset_type)
            for name in names
            if isinstance(name, str) and name.strip()
        )
    return entries


def _shot_asset_lines(entries: list[tuple[str, str]]) -> str:
    """资产名 + 类型；外观由参考图承担，不把登记描述喂给逐格作者。"""

    lines = [f"- {name}（{_REFERENCE_TYPE_LABELS[asset_type]}）" for name, asset_type in entries]
    return "\n".join(lines) if lines else "- （这一分镜没有登记资产）"


def _asset_aliases(name: str) -> tuple[str, ...]:
    """资产覆盖检查的别名：全名 + 以 ``・`` / ``/`` 分段后的长片段。

    ``外景・萧家演武广场・日`` 允许模型写成「萧家演武广场」；``萧炎/少年`` 允许写「萧炎」。
    单字片段（如「日」）不参与匹配，避免误判。
    """

    aliases = {name}
    for part in re.split(r"[・/]", name):
        part = part.strip()
        if len(part) >= 2:
            aliases.add(part)
    return tuple(aliases)


def _missing_asset_names(asset_names: list[str], text: str) -> list[str]:
    """返回没有出现在文本里的资产名。"""

    return [name for name in asset_names if not any(alias in text for alias in _asset_aliases(name))]


#: 逐格提示词是单 shot 粒度：首次 + 最多两次带原因重试（rows/cols/输入固定）。
_AUTHORED_GRID_ATTEMPTS = 3


def _serialize_authored_frames(frames: list[_AuthoredFrame], count: int, asset_names: list[str]) -> str:
    """模型必须提供恰好指定数量的完整关键帧，不截断、不补写；逐项校验后再格式化。"""

    if len(frames) != count or any(not frame.description.strip() for frame in frames):
        raise ValueError(f"模型需返回 {count} 个非空关键帧")
    descriptions: list[str] = []
    for index, frame in enumerate(frames, start=1):
        if frame.shot_size.strip() not in _AUTHORED_SHOT_SIZES:
            raise ValueError(
                f"第{index}格景别「{frame.shot_size.strip() or '空'}」不合法；"
                f"只能是 {'/'.join(_AUTHORED_SHOT_SIZES)}"
            )
        if problem := keyframe_cell_problem(frame.description):
            raise ValueError(f"第{index}格{problem}")
        if problem := dialogue_line_problem(frame.description, label=f"第{index}格"):
            raise ValueError(problem)
        descriptions.append(frame.description)
    missing = _missing_asset_names(asset_names, "\n".join(descriptions))
    if missing:
        raise ValueError(f"缺少资产：{'、'.join(missing)}；每个出场资产至少出现一次")
    return format_grid_prompt(
        [
            ShotFrame(number=index + 1, shot_size=frame.shot_size, text=frame.description)
            for index, frame in enumerate(frames)
        ]
    )


async def author_grid_cells(
    projects: ProjectManager,
    project_name: str,
    *,
    script_file: str,
    episode: int,
    shot_id: str,
    rows: int,
    cols: int,
    user_id: str,
) -> str:
    """生成逐格镜头文本，不落盘、不入队（ADR 0099 D-5）。

    输入是当前 ``image_prompt.scene`` + 该分镜登记资产（只给名字与类型）+ 项目画风 + 格数；
    输出是纯逐格镜头文本。落盘只发生在调用方明确保存时——AI 生成了但用户取消，不会留下半截状态。

    ``TextOutputTruncatedError`` 原样上抛：HTTP 侧统一翻成 author_failed，Agent 入口按
    ``text_output_truncated`` 报出模型与出路。
    """

    from lib.backends.providers import CallPurpose
    from lib.backends.text_backends.base import (
        TextGenerationRequest,
        TextTaskType,
    )
    from lib.backends.text_generator import TextGenerator

    shot, _, (_, char_field, scene_field, prop_field) = _storyboard_shot(
        projects, project_name, script_file=script_file, episode=episode, shot_id=shot_id
    )
    assert_layout(rows, cols)
    scene_text = shot_scene_text(shot)
    if not scene_text.strip():
        raise BadRequestError("shot_grid_scene_missing")
    try:
        parse_scene_shots(scene_text)
    except ValueError as exc:
        raise BadRequestError("shot_grid_scene_not_sequence") from exc

    project = await asyncio.to_thread(projects.load_project, project_name)
    count = rows * cols
    generator = await TextGenerator.create(
        TextTaskType.SCRIPT, project_name, purpose=CallPurpose.SCRIPT_GENERATION, user_id=user_id
    )
    asset_entries = _shot_asset_entries(shot, char_field, scene_field, prop_field)
    asset_names = [name for name, _ in asset_entries]
    base_prompt = _AUTHORED_USER_TEMPLATE.format(
        scene=scene_text.strip(),
        assets=_shot_asset_lines(asset_entries),
        style=(project.get("style") or "").strip() or "（未设置）",
        count=count,
    )
    rejection: str | None = None
    last_error: Exception | None = None
    for attempt in range(1, _AUTHORED_GRID_ATTEMPTS + 1):
        prompt = (
            base_prompt
            if rejection is None
            else (f"{base_prompt}\n\n上一轮输出未通过校验：{rejection}。请修正后重新输出 {count} 个关键帧。")
        )
        try:
            result = await generator.generate(
                TextGenerationRequest(
                    prompt=prompt,
                    system_prompt=_AUTHORED_SYSTEM_PROMPT,
                    response_schema=_AuthoredGridPrompt,
                ),
                project_name=project_name,
            )
        except Exception as exc:
            logger.exception("shot grid author-prompt failed")
            raise BadGatewayError("shot_grid_author_failed") from exc
        try:
            authored = _AuthoredGridPrompt.model_validate_json(result.text)
            return _serialize_authored_frames(authored.frames, count, asset_names)
        except (ValidationError, ValueError) as exc:
            last_error = exc
            rejection = str(exc)
            logger.warning(
                "shot grid author-prompt rejected attempt %d/%d for %s: %s",
                attempt,
                _AUTHORED_GRID_ATTEMPTS,
                shot_id,
                exc,
            )
            continue
    raise BadGatewayError("shot_grid_author_failed") from last_error


__all__ = [
    "SUPPORTED_LAYOUTS",
    "assert_layout",
    "author_grid_cells",
    "save_grid_config",
    "save_grid_draft",
]
