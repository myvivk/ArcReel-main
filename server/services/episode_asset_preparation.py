"""本集资产准备：仅登记本集身份和补空描述，不提交媒体任务。"""

from __future__ import annotations

import asyncio
import logging
from collections.abc import Mapping, Sequence
from typing import Any

from lib.artifacts.artifact_activation import active_artifact_currency_resolver
from lib.artifacts.artifact_manifest import ArtifactManifestError
from lib.infra.api_errors import ConflictError, NotFoundError
from lib.infra.async_thread import run_sync_transaction
from lib.project.asset_types import (
    ASSET_SPECS,
    asset_name_comparison_key,
    register_missing_assets,
    resolve_asset_key,
)
from lib.project.episode_asset_references import episode_referenced_assets
from lib.project.project_change_hints import project_change_source
from lib.project.project_manager import ProjectManager, find_episode, get_project_manager
from lib.project.story_plan_docs import (
    episode_plan_asset_names,
    marker_asset_names,
)
from lib.references.reference_catalog import split_derivative_reference
from lib.script.script_references import iter_reference_sites
from lib.script.short_drama_source import load_short_drama_source
from server.services.admission.asset_sheet_batch import (
    asset_sheet_statuses,
    load_episode_script,
)
from server.services.asset_ai_fill import (
    apply_asset_fill,
    assets_without_description,
    fill_assets,
)

logger = logging.getLogger(__name__)


#: 资产页 tab 的三类；商品不进本集资产视图（本集剧本不引用商品）。
EPISODE_ASSET_TYPES: tuple[str, ...] = ("character", "scene", "prop")


def referenced_asset_items(
    project: dict[str, Any],
    script: dict[str, Any] | None,
    *,
    source_markdown: str | None = None,
    story_plan_names: Mapping[str, Sequence[str]] | None = None,
) -> list[dict[str, Any]]:
    """本集剧本（工厂源稿 / 正式脚本）与故事规划引用到的资产与它们的资产条目。

    只列本体：衍生资产图是对本体资产图的一次编辑，集页按本体成卡（卡上带衍生数），集范围的
    批量生成由服务端自己展开衍生。抽取口径与一键、批量计划同一份 ``episode_referenced_assets``。
    """

    items: list[dict[str, Any]] = []
    referenced = episode_referenced_assets(
        project,
        script,
        source_markdown=source_markdown,
        story_plan_names=story_plan_names,
    )
    for ref in sorted(referenced, key=lambda asset: (asset.asset_type, asset.name)):
        if ref.owner is not None:
            continue
        spec = ASSET_SPECS.get(ref.asset_type)
        if spec is None:
            continue
        bucket = project.get(spec.bucket_key)
        entry = bucket.get(ref.name) if isinstance(bucket, dict) else None
        if not isinstance(entry, dict):
            continue
        items.append({"asset_type": ref.asset_type, "asset_name": ref.name, "asset": entry})
    return items


def script_asset_names(script: Mapping[str, Any]) -> dict[str, list[str]]:
    """本集脚本在各类型引用数组里写到的名字，按类型去重保序；未登记的也照样列出。

    只认引用数组（``characters_in_scene`` / ``scenes`` / ``props`` 等各骨架的写法由
    ``ASSET_SPECS.reference_list_fields`` 给出），名字因此自带类型、可以据此登记。
    台词说话人与正文 ``@[名称]`` 记号不算：说话人可以是未登记的群演，正文记号只指认本条
    已声明的资产——两者都不构成「要登记这个资产」。

    引用数组写 ``本体/衍生`` 时只登记本体：衍生要有外观变化描述才成立，剧本里写了它也不
    等于要新增一套外观，本体先有条目、衍生再由用户按需添加。
    """

    names: dict[str, list[str]] = {}
    for asset_type in EPISODE_ASSET_TYPES:
        collected: list[str] = []
        seen: set[str] = set()
        for kind, value, _write in iter_reference_sites(
            script, frozenset(ASSET_SPECS[asset_type].reference_list_fields), with_speaker=False
        ):
            if kind != "name":
                continue
            name = split_derivative_reference(value.strip())[0].strip()
            key = asset_name_comparison_key(name)
            if not key or key in seen:
                continue
            seen.add(key)
            collected.append(name)
        names[asset_type] = collected
    return names


def source_markdown_asset_names(manager: ProjectManager, project_name: str, episode: int) -> dict[str, list[str]]:
    """本集剧本（工厂源稿）``[人物]/[场景]/[道具]`` 标记行写到的名字，按类型去重保序。

    工厂源稿是逐集的定稿脚本：标记行形如 ``名称｜外观描述``，名字自带类型、未登记的也照样
    列出，外观描述同时是生成描述的主素材。没有本集源稿时返回三类空列表。
    """

    source = load_short_drama_source(manager, project_name, episode)
    if source is None:
        return {asset_type: [] for asset_type in EPISODE_ASSET_TYPES}
    return marker_asset_names(source.markdown)


def merge_asset_names(*groups: Mapping[str, Sequence[str]]) -> dict[str, list[str]]:
    """按类型合并多份名字；去重（比较键）保序，先给的来源排在前面。"""

    merged: dict[str, list[str]] = {asset_type: [] for asset_type in EPISODE_ASSET_TYPES}
    for group in groups:
        for asset_type, names in group.items():
            if asset_type not in merged:
                continue
            seen = {asset_name_comparison_key(name) for name in merged[asset_type]}
            for name in names:
                key = asset_name_comparison_key(name)
                if not key or key in seen:
                    continue
                seen.add(key)
                merged[asset_type].append(name)
    return merged


def episode_asset_names(
    manager: ProjectManager,
    project_name: str,
    episode: int,
    script: Mapping[str, Any] | None,
) -> dict[str, list[str]]:
    """本集抽取到的资产名：正式脚本引用数组 + 本集工厂源稿标记行 + 本集分集规划。

    合并顺序即优先级：正式脚本给出本集实际用到的名字；工厂源稿标记行补上剧本里还没落进引用
    数组的名字（标记行已带外观描述）；分集规划按 ``第 N 集`` 只取本集那一节，补上剧本尚未点名
    但本集规划已定义的角色 / 场景 / 道具。

    """

    source = load_short_drama_source(manager, project_name, episode)
    if script is None and source is None:
        return {asset_type: [] for asset_type in EPISODE_ASSET_TYPES}
    script_names = script_asset_names(script) if script is not None and source is None else {}
    project_path = manager.get_project_path(project_name)
    groups: list[Mapping[str, Sequence[str]]] = [
        script_names,
        marker_asset_names(source.markdown) if source is not None else {},
        episode_plan_asset_names(project_path, episode=episode),
    ]
    return merge_asset_names(*groups)


def episode_assets_plan(manager: ProjectManager, project_name: str, episode: int) -> dict[str, Any]:
    """一键的本批清单预估（只读、不落盘）：将处理多少资产、预计多少次文本 / 图像模型调用。

    - 文本模型：只给**描述为空**的资产生成描述，已有描述的一律不动、不占调用；
    - 图像模型：资产图未就绪（缺图或过期）的资产各一张；仍缺描述的进不了队列，不计。

    预估与实际共用 :func:`episode_asset_names` 的抽取口径，故弹窗里报的数就是点「确定」后
    要跑的数。
    """

    project = manager.load_project(project_name)
    script = load_episode_script(manager, project_name, episode)
    names = episode_asset_names(manager, project_name, episode, script)
    by_type = dict.fromkeys(EPISODE_ASSET_TYPES, 0)
    try:
        resolver = active_artifact_currency_resolver(manager.get_project_path(project_name), project)
    except ArtifactManifestError:
        logger.warning("episode assets plan: artifact manifest unreadable for project %s", project_name)
        resolver = None
    status_by_unit = {
        (row["asset_type"], row["name"]): row["status"] for row in asset_sheet_statuses(project, resolver)
    }
    text_calls = 0
    image_calls = 0
    for asset_type, group in names.items():
        spec = ASSET_SPECS.get(asset_type)
        bucket = project.get(spec.bucket_key) if spec is not None else None
        for name in group:
            key = resolve_asset_key(bucket, name) if isinstance(bucket, dict) else None
            entry = bucket.get(key) if isinstance(bucket, dict) and key is not None else None
            has_description = isinstance(entry, dict) and bool(str(entry.get("description") or "").strip())
            missing_image = status_by_unit.get((asset_type, key or name), "missing") != "current"
            if not has_description or missing_image:
                by_type[asset_type] += 1
            if not has_description:
                text_calls += 1
            if missing_image:
                image_calls += 1
    return {
        "total": sum(by_type.values()),
        "by_type": by_type,
        "text_calls": text_calls,
        "image_calls": image_calls,
    }


def register_episode_assets(
    project_name: str, episode: int, *, manager: ProjectManager | None = None
) -> tuple[dict[str, list[str]], list[dict[str, str]]]:
    """把本集抽取到、还没登记的名字补进资产表并落盘，返回 ``(本次登记, 冲突)``。

    登记在项目锁里重读项目后做（:meth:`ProjectManager.update_project`），已登记的条目一律
    不动——描述与资产图是用户资产；名字被别的类型占着时跳过并记进冲突，不中断这一批。
    """

    manager = manager or get_project_manager()
    if not manager.project_exists(project_name):
        raise NotFoundError("project_not_found", name=project_name)
    project = manager.load_project(project_name)
    if find_episode(project, episode) is None:
        raise NotFoundError("episode_not_found", episode=episode)
    script = load_episode_script(manager, project_name, episode)
    # 仅登记本集显式范围；系列资料只提供描述上下文。
    names = episode_asset_names(manager, project_name, episode, script)
    if script is None and not any(names.values()):
        # 既没有正式脚本、工厂源稿与故事规划也抽不出名字：本集无剧本可依。
        raise ConflictError("episode_assets_no_script", episode=episode)
    registered: dict[str, list[str]] = {}
    conflicts: list[dict[str, str]] = []

    def _mutate(current: dict[str, Any]) -> None:
        new_assets, new_conflicts = register_missing_assets(current, names)
        registered.update(new_assets)
        conflicts.extend(new_conflicts)

    with project_change_source("webui"):
        manager.update_project(project_name, _mutate)
    return registered, conflicts


async def fill_episode_asset_descriptions(
    project_name: str, episode: int, *, manager: ProjectManager | None = None
) -> tuple[list[dict[str, str]], list[dict[str, str]], list[dict[str, Any]]]:
    """为本集引用到的空描述生成内容，返回 ``(已更新, 生成失败, 资料缺口)``。

    生成依据是「人物圣经/正式设定 > 工厂源稿标记行 > 剧本动作与台词 > 故事规划」（D-35）：
    按 ``shared/asset_description_rule`` 写成角色、场景、道具或商品的完整视觉描述。
    只处理空 description；已有项目描述必须保留，不自动覆盖。

    N 个资产并发调模型、但只在一次项目锁里批量写回：逐条落盘会互相覆盖，也会把项目写 N 遍。
    """

    manager = manager or get_project_manager()
    project = await asyncio.to_thread(manager.load_project, project_name)

    def _read_names():
        script = load_episode_script(manager, project_name, episode)
        return episode_asset_names(manager, project_name, episode, script)

    names = await asyncio.to_thread(_read_names)
    if not any(names.values()):
        return [], [], []
    targets = assets_without_description(project, names)
    if not targets:
        return [], [], []
    fills, failed = await fill_assets(
        project, manager.get_project_path(project_name), targets, project_name, episode=episode
    )
    warnings = [
        {"asset_type": asset_type, "name": name, "missing_information": fill.missing_information}
        for (asset_type, name), fill in fills.items()
        if fill.missing_information
    ]
    if not fills:
        return [], failed, warnings
    filled: list[dict[str, str]] = []

    def _mutate(current: dict[str, Any]) -> None:
        for (asset_type, asset_name), fill in fills.items():
            spec = ASSET_SPECS.get(asset_type)
            if spec is None:
                continue
            bucket = current.get(spec.bucket_key)
            if not isinstance(bucket, dict):
                continue
            entry = bucket.get(asset_name)
            if not isinstance(entry, dict):
                continue
            if "description" in apply_asset_fill(entry, asset_type, asset_name, fill):
                filled.append({"asset_type": asset_type, "name": asset_name})

    with project_change_source("webui"):
        await run_sync_transaction(manager.update_project, project_name, _mutate)
    return filled, failed, warnings


async def prepare_episode_assets(
    project_name: str, episode: int, *, manager: ProjectManager | None = None
) -> dict[str, Any]:
    """服务端顺序执行登记和描述准备；失败停止。"""
    manager = manager or get_project_manager()
    registered, conflicts = await run_sync_transaction(register_episode_assets, project_name, episode, manager=manager)
    if conflicts:
        return {
            "ready": False,
            "registered": registered,
            "conflicts": conflicts,
            "description_filled": [],
            "description_fill_failed": [],
        }
    filled, failed, warnings = await fill_episode_asset_descriptions(project_name, episode, manager=manager)
    return {
        "ready": not failed,
        "registered": registered,
        "conflicts": [],
        "description_filled": filled,
        "description_fill_failed": failed,
        "description_warnings": warnings,
    }
