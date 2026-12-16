"""资产字段 AI 补全：上下文搜集、提示词构造、模型回执解析与字段写回。

单资产端点（资产详情的「生成描述」）与集页一键链路（登记后补描述再出图）共用这一份，
两处不得各写一套提示词或写回规则。

输入包括源稿标记、场次摘录和系列设定。来源优先级由共享资产描述规范定义；
episode 仅聚焦本集摘录，不改变来源优先级。
"""

from __future__ import annotations

import asyncio
import json
import logging
import re
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from lib.backends.providers import CallPurpose
from lib.backends.text_backends.base import (
    TextGenerationRequest as BackendTextGenerationRequest,
)
from lib.backends.text_backends.base import (
    TextOutputTruncatedError,
    TextTaskType,
)
from lib.backends.text_generator import TextGenerator
from lib.infra.run_trace import trace_call
from lib.project.asset_types import (
    ALIASES_FIELD,
    ASSET_SPECS,
    DERIVATIVES_FIELD,
    record_asset_aliases,
    resolve_asset_key,
)
from lib.project.story_plan_docs import collect_story_plan, story_plan_sections
from lib.prompts.prompt_templates import TemplateError
from lib.references.reference_catalog import split_derivative_reference
from lib.script.short_drama_import import parse_short_drama_episode
from lib.script.short_drama_source import short_drama_source_relative_path

logger = logging.getLogger(__name__)

#: 本集摘录的预算；其他集只是补充，给得更少，避免把本集的定稿细节挤掉。
EPISODE_EXCERPT_LIMIT = 6
EPISODE_EXCERPT_CHARS = 6000
OTHER_EXCERPT_LIMIT = 4
OTHER_EXCERPT_CHARS = 4000

#: 批量补全时的并发上限：文本模型调用是 IO 密集，但一次补太多会打满供应商配额。
FILL_CONCURRENCY = 4


class AssetFillResponse(BaseModel):
    """AI 资产字段补全回执；已有 description 不在此流程中改写。"""

    description: str = ""
    voice_style: str = ""
    aliases: list[str] = Field(default_factory=list)
    missing_information: list[str] = Field(default_factory=list)


class _VisualAssetOutput(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    description: str
    aliases: list[str]
    missing_information: list[str]


class _CharacterAssetOutput(_VisualAssetOutput):
    voice_style: str


def extract_json(text: str) -> Any:
    """从模型回执里取出 JSON 对象，容忍 ```json 围栏与前后说明文字。"""
    text = (text or "").strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        start = text.find("{")
        end = text.rfind("}")
        if start != -1 and end != -1 and end > start:
            return json.loads(text[start : end + 1])
        raise


def _reference_names(values: Any) -> set[str]:
    """引用数组里的名字集合；``本体/衍生`` 同时算作本体被提到。"""
    names: set[str] = set()
    for value in values or []:
        if not isinstance(value, str):
            continue
        names.add(value.strip())
        owner = split_derivative_reference(value.strip())[0].strip()
        if owner:
            names.add(owner)
    return names


def scene_mentions(scene: dict[str, Any], asset_type: str, name: str) -> bool:
    """判断某场景是否引用了该资产（用于截取补全上下文）。

    口径与 :func:`server.routers.episode_assets.script_asset_names` 一致：各骨架的引用数组
    写法不同（``props`` / ``props_in_scene``、``dialogue`` / ``utterances`` 等），都要认。
    """
    if asset_type == "character":
        in_cast = name in _reference_names(scene.get("characters_in_scene"))
        speakers = _reference_names(
            line.get("speaker") for line in (scene.get("dialogue") or scene.get("utterances") or [])
        )
        return in_cast or name in speakers
    if asset_type == "scene":
        return (
            name in (scene.get("scene") or "")
            or name in (scene.get("scene_description") or "")
            or name in _reference_names(scene.get("scenes"))
        )
    if asset_type == "prop":
        return name in _reference_names(scene.get("props_in_scene")) or name in _reference_names(scene.get("props"))
    return False


def _short_drama_sources(project_dir: Path, episode: int | str | None = None) -> list[Path]:
    """只读取工厂集正文，当前集优先；报告与系列设定不混入正文依据。"""
    root = project_dir / "source" / "short_drama"
    paths = sorted((root / "episodes").glob("episode_*.md"))
    if not paths:
        paths = sorted(root.glob("episode_*.md"))
    if episode is not None:
        wanted = project_dir / short_drama_source_relative_path(int(episode))
        paths.sort(key=lambda path: (path != wanted, path.name))
    return paths


def _read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except OSError:
        return ""


def _marker_lines(sources: list[Path], marker: str, name: str, limit: int = 8) -> list[str]:
    """各集 ``[marker]`` 行里出现该资产名的原文行，带文件名便于模型定位。"""
    hits: list[str] = []
    pattern = re.compile(rf"^\[{marker}\][：:]\s*(.+)$")
    for path in sources:
        for line in _read_text(path).splitlines():
            match = pattern.match(line.strip())
            if match and name in match.group(1):
                hits.append(f"{path.name}｜{line.strip()}")
                break
        if len(hits) >= limit:
            break
    return hits


def collect_script_source(
    project_dir: Path, asset_type: str, name: str, *, episode: int | str | None = None
) -> list[str]:
    """剧本（工厂源稿）里对该资产的记载：各集 ``[人物]/[场景]/[道具]`` 标记行原文。

    标记行形如 ``名称｜外观描述``——名字后面跟的就是外观，是生成描述的主素材：AI 据此**强化 /
    规范**，而不是凭空编外观。人物圣经、全剧大纲这类规划文档不算剧本，归
    :func:`server.services.story_plan_docs.collect_story_plan` 作第二优先级来源。
    """
    sources = _short_drama_sources(project_dir, episode)
    marker = {"character": "人物", "scene": "场景", "prop": "道具"}.get(asset_type)
    if marker is None:
        return []
    return _marker_lines(sources, marker, name)


def _append_excerpts(
    project_dir: Path,
    episode_entry: Mapping[str, Any],
    asset_type: str,
    name: str,
    sink: list[dict[str, Any]],
    limit: int,
    max_chars: int,
) -> None:
    """工厂集从原稿提取动作和台词；其他集读取既有脚本，均受预算限制。"""
    number = episode_entry.get("episode")
    source_path = project_dir / short_drama_source_relative_path(number) if type(number) is int and number > 0 else None
    if source_path is not None and source_path.is_file():
        parsed = parse_short_drama_episode(_read_text(source_path))
        for block in parsed.blocks:
            names = (
                block.characters
                if asset_type == "character"
                else block.props
                if asset_type == "prop"
                else [block.location]
            )
            if name not in names:
                continue
            excerpt = {
                "scene": block.location,
                "scene_description": block.scene_appearance,
                "dialogue": [beat.raw for beat in block.beats if beat.kind == "dialogue"],
                "source_text": "\n".join(beat.raw for beat in block.beats),
            }
            if len(sink) >= limit or sum(len(str(item)) for item in sink) + len(str(excerpt)) > max_chars:
                return
            sink.append(excerpt)
        return
    script_file = episode_entry.get("script_file")
    if not isinstance(script_file, str) or not script_file:
        return
    # 集元数据的 script_file 有的带 scripts/ 前缀、有的只有文件名，两种都按项目目录解析。
    relative = script_file if script_file.startswith("scripts/") else f"scripts/{script_file}"
    try:
        script = json.loads((project_dir / relative).read_text(encoding="utf-8"))
    except Exception:
        return
    total = sum(len(str(item)) for item in sink)
    for scene in script.get("scenes") or []:
        if len(sink) >= limit or total > max_chars:
            return
        if not isinstance(scene, dict) or not scene_mentions(scene, asset_type, name):
            continue
        excerpt = {
            "scene": scene.get("scene", ""),
            "scene_description": scene.get("scene_description", ""),
            "dialogue": [
                f"{line.get('speaker', '')}: {line.get('line') or line.get('text') or ''}"
                for line in (scene.get("dialogue") or scene.get("utterances") or [])
                if isinstance(line, dict) and (line.get("line") or line.get("text"))
            ],
        }
        sink.append(excerpt)
        total += len(str(excerpt))


def collect_asset_context(
    project_dir: Path,
    project: Mapping[str, Any],
    asset_type: str,
    name: str,
    entry: Mapping[str, Any],
    *,
    episode: int | str | None = None,
) -> dict[str, Any]:
    """按「剧本（工厂源稿）> 故事规划 > 题材补全」三级搜集资产生成描述的上下文。

    分组与 :func:`build_ai_fill_prompt` 的块序一一对应：``script_source``（工厂源稿标记行）、
    ``episode_excerpts``（本集剧本的场景与台词）、``story_plan``（故事规划四类文档）。
    ``episode`` 只把剧本摘录聚焦到本集，**不再翻转优先级**（D-35）。
    """
    episode_key = None if episode is None else str(episode)
    episodes = [item for item in (project.get("episodes") or []) if isinstance(item, dict)]
    episode_excerpts: list[dict[str, Any]] = []
    other_excerpts: list[dict[str, Any]] = []
    if episode_key is None:
        for item in episodes:
            _append_excerpts(
                project_dir, item, asset_type, name, episode_excerpts, EPISODE_EXCERPT_LIMIT, EPISODE_EXCERPT_CHARS
            )
    else:
        focused = [item for item in episodes if str(item.get("episode")) == episode_key]
        for item in focused:
            _append_excerpts(
                project_dir, item, asset_type, name, episode_excerpts, EPISODE_EXCERPT_LIMIT, EPISODE_EXCERPT_CHARS
            )
        for item in episodes:
            if str(item.get("episode")) == episode_key:
                continue
            _append_excerpts(
                project_dir, item, asset_type, name, other_excerpts, OTHER_EXCERPT_LIMIT, OTHER_EXCERPT_CHARS
            )
    return {
        "title": project.get("title") or "",
        "premise": project.get("premise") or project.get("logline") or "",
        "existing": {k: entry.get(k) for k in ("description", "voice_style", ALIASES_FIELD, DERIVATIVES_FIELD)},
        "episode_excerpts": episode_excerpts,
        "other_excerpts": other_excerpts,
        "script_source": collect_script_source(project_dir, asset_type, name, episode=episode),
        "story_plan": collect_story_plan(project_dir, asset_type, name, episode=episode),
        "focus_episode": episode_key,
        "style": project.get("style") or "",
        "style_description": project.get("style_description") or "",
        "project_setting": [
            f"【{path.relative_to(project_dir).as_posix()}】\n{body}"
            for kind in ("character_bible", "series_outline")
            for path, body in story_plan_sections(project_dir, kind)
        ],
    }


def _excerpt_block(excerpts: Sequence[Mapping[str, Any]]) -> str:
    return "\n\n".join(
        f"【场景】{ex.get('scene', '')}\n场景描写：{ex.get('scene_description', '')}\n"
        + (f"原稿动作与台词：\n{ex['source_text']}\n" if ex.get("source_text") else "")
        + "\n".join(ex.get("dialogue") or [])
        for ex in excerpts
    )


def build_ai_fill_prompt(asset_type: str, name: str, context: Mapping[str, Any]) -> str:
    """构造资产描述补全/优化提示词，给出剧本上下文与期望的 JSON 结构。"""
    type_label = {"character": "角色", "scene": "场景", "prop": "道具", "product": "商品"}.get(asset_type, asset_type)
    existing = context.get("existing") or {}
    existing_parts: list[str] = []
    if existing.get("description"):
        existing_parts.append(
            f"- description（历史输入；不自动视为已确认事实，仅在明确授权范围内修改）：{existing['description']}"
        )
    if asset_type == "character" and existing.get("voice_style"):
        existing_parts.append(f"- voice_style（已有，勿改）：{existing['voice_style']}")
    if existing.get(ALIASES_FIELD):
        existing_parts.append(f"- aliases（已有，勿改）：{', '.join(existing[ALIASES_FIELD])}")
    if existing.get(DERIVATIVES_FIELD):
        derivs = ", ".join(f"{k}（{v.get('description', '')}）" for k, v in existing[DERIVATIVES_FIELD].items())
        existing_parts.append(f"- derivatives（已有，勿改）：{derivs}")
    existing_block = "\n".join(existing_parts) if existing_parts else "（无已有内容）"

    script_source = context.get("script_source") or []
    script_source_block = "\n".join(str(item) for item in script_source)
    story_plan = context.get("story_plan") or []
    story_plan_block = "\n\n".join(str(item) for item in story_plan)

    from lib.prompts.prompt_templates.builtin import builtin_templates

    description_rule = builtin_templates.read_partial("shared/asset_description_rule").source
    scope = (
        f"1) description：必须严格遵守以下资产描述规范，不得补充规范未支持的事实：\n{description_rule}\n"
        "2) aliases：剧本中对该资产的其他称呼（别称、外号、代称）；不要把资产名本身算作别名。\n"
    )
    if asset_type == "character":
        scope += (
            "3) voice_style：该角色的 TTS 音色描述，用一句自然中文写，必须明确性别与年龄段"
            "（如「少年男性」「青年女性」），并覆盖音高、语速、音色质感、情绪与性格；"
            "不要写台词内容。示例：「少年男性，音色清亮偏冷，语速偏快，情绪克制，性格内敛」。\n"
        )
    else:
        scope += "非角色资产不输出 voice_style 字段。\n"

    episode_excerpts = context.get("episode_excerpts") or []
    other_excerpts = context.get("other_excerpts") or []
    episode_key = context.get("focus_episode")

    # 上下文按来源分块；优先级由共享规范定义，不由块序推断。
    episode_label = f"｜第 {episode_key} 集" if episode_key else ""
    episode_block = _excerpt_block(episode_excerpts) or "（本集剧本中未检索到该资产的直接引用）"
    other_block = _excerpt_block(other_excerpts)
    script_block = (
        f"工厂源稿标记行（名称｜外观描述，是生成描述的主素材，据此强化而非重写）：\n{script_source_block}\n"
        if script_source_block
        else "（工厂源稿里没有该资产的标记行）\n"
    )
    evidence = (
        f"【剧本（工厂源稿）{episode_label}｜本集事实依据】\n"
        f"（该资产出场的场景与台词；冲突按共享资产描述规范处理）\n{episode_block}\n\n"
        f"{script_block}\n"
        + (f"其他集剧本摘录（同属剧本，补充参考）：\n{other_block}\n\n" if other_block else "")
        + f"【故事规划与正式设定】\n"
        f"（来源：人物圣经 / 全剧大纲 / 连续性台账 / 分集规划；优先级遵循共享规范）\n"
        f"{story_plan_block or '（无故事规划记载，按剧本与题材补全）'}\n\n"
        f"【题材补全｜兜底】\n"
        f"（项目标题与前提仅帮助表达；缺少关键事实时报告缺口，不凭题材补造）\n"
        f"项目标题：{context.get('title') or '（未知）'}｜项目前提：{context.get('premise') or '（未知）'}\n\n"
    )
    priority = "来源优先级严格遵循共享资产描述规范；题材只帮助表达，不补造事实。"
    project_setting = "\n\n".join(str(item) for item in (context.get("project_setting") or []))
    setting_block = (
        "【全剧时代与美术依据｜生成前共同上下文】\n"
        f"项目画风：{context.get('style') or '（未指定）'}\n"
        f"风格说明：{context.get('style_description') or '（未指定）'}\n"
        f"{project_setting or '（未提供人物圣经或全剧大纲）'}\n"
        "这些工件用于理解同一世界的年代、职业环境与人物外观，不扩大本集资产清单。"
        "先依据明确设定理解共同年代，再写当前资产；摄影媒介或真人画风不等于故事年代。"
        "同一年代可以有传统工装与现代服饰，保留有据的职业差异；"
        "不得仅凭重生、世家、小姐、账房、织坊等称谓补出古装、束发或长衫，"
        "也不得仅凭一件旧物将其他角色改成同一历史年代。"
        "逐项保留来源或用户明确选定的发型、服装版型、主色、层次及鞋履，不以更美观为由替换。"
        "仅见于历史描述的补充不自动视为原文或已确认设定；与本次问题相关的无依据造型应指出缺口，"
        "不能仅因旧描述曾写入就再次传播，也不能在无授权时改写已有字段。"
        "工件没有明确年代或存在时代冲突时保留明确事实，指出缺口，"
        "不擅自选朝代、不将不同来源各自扩写成互斥年代。\n\n"
    )

    return (
        "你是短视频创作平台的资产描述补全与优化助手。下面给出一个项目资产的信息与剧本上下文，"
        "只补全空白字段，已有字段保持原样。\n\n"
        f"资产类型：{type_label}\n资产名：{name}\n"
        f"项目标题：{context.get('title') or '（未知）'}\n"
        f"项目前提：{context.get('premise') or '（未知）'}\n\n"
        f"{setting_block}"
        f"{evidence}"
        f"已有字段（description 可在本次资产准备授权范围内优化；其他已有字段保留，不要重复）：\n{existing_block}\n\n"
        f"优先级：{priority}请补全或优化 description；其他字段只补空白字段，不覆盖已有内容：\n"
        f"{scope}\n"
        "description 只写资产固定、可复现且有依据的视觉设定；保留主体轮廓、材质、颜色与辨识细节，不编造未知事实，不把持握、露出一角、开合等临时动作状态写成固定外观。\n"
        "缺失事实和来源冲突只放入 missing_information 数组，不写进 description 或 voice_style；缺口不构成补造事实的授权。共享规范中要求报告缺口的内容通过此字段报告。\n"
        "每个字段只包含该字段的最终内容，不包含推理、自我纠错、格式说明、占位符或其他字段的 JSON 片段。角色 voice_style 只写一句可直接使用的声音设定；aliases 只列来源中明确的别称。无别称或缺口时返回空数组。\n"
        "只输出一个 JSON 对象，结构如下（不输出任何解释文字）：\n"
        + (
            '{"description": "", "voice_style": "", "aliases": [], "missing_information": []}'
            if asset_type == "character"
            else '{"description": "", "aliases": [], "missing_information": []}'
        )
    )


async def generate_asset_fill(
    project_name: str, asset_type: str, name: str, context: Mapping[str, Any]
) -> AssetFillResponse:
    """调文本模型补全或优化资产描述；只回执结果，不写盘（写回交给调用方批量做）。"""
    prompt = build_ai_fill_prompt(asset_type, name, context)
    generator = await TextGenerator.create(
        TextTaskType.SCRIPT, project_name=project_name, purpose=CallPurpose.SCRIPT_GENERATION
    )
    schema = _CharacterAssetOutput if asset_type == "character" else _VisualAssetOutput
    raw = await generator.generate(
        BackendTextGenerationRequest(prompt=prompt, response_schema=schema),
        project_name=project_name,
        input_manifest={
            "operation": "asset_description",
            "asset_type": asset_type,
            "asset_name": name,
            "episode": context.get("focus_episode"),
        },
    )
    parsed = schema.model_validate(extract_json(raw.text))
    return AssetFillResponse.model_validate(parsed.model_dump())


def apply_asset_fill(entry: dict[str, Any], asset_type: str, name: str, fill: AssetFillResponse) -> list[str]:
    """只填空 description 和其他空字段，不覆盖已有项目描述。"""
    filled: list[str] = []
    if not str(entry.get("description") or "").strip() and fill.description.strip():
        entry["description"] = fill.description.strip()
        filled.append("description")
    if asset_type == "character" and not entry.get("voice_style") and fill.voice_style:
        entry["voice_style"] = fill.voice_style
        filled.append("voice_style")
    if not (entry.get(ALIASES_FIELD) or []) and fill.aliases:
        entry[ALIASES_FIELD] = []
        record_asset_aliases(entry, list(fill.aliases), asset_name=name)
        filled.append(ALIASES_FIELD)
    return filled


def assets_without_description(
    project: Mapping[str, Any], names_by_type: Mapping[str, Sequence[str]]
) -> list[tuple[str, str]]:
    """本集引用到、描述为空的资产；已有描述不参与自动改写。"""
    targets: list[tuple[str, str]] = []
    for asset_type, names in names_by_type.items():
        spec = ASSET_SPECS.get(asset_type)
        if spec is None:
            continue
        bucket = project.get(spec.bucket_key) or {}
        for name in names:
            key = resolve_asset_key(bucket, name)
            if key is None:
                continue
            entry = bucket.get(key)
            if isinstance(entry, dict) and not str(entry.get("description") or "").strip():
                targets.append((asset_type, key))
    return targets


async def fill_assets(
    project: Mapping[str, Any],
    project_dir: Path,
    targets: Sequence[tuple[str, str]],
    project_name: str,
    *,
    episode: int | str | None = None,
) -> tuple[dict[tuple[str, str], AssetFillResponse], list[dict[str, str]]]:
    """并发补全/优化一批空或短描述的资产，返回 ``(成功回执, 失败名单)``。

    只调模型、不写盘：写回由调用方在一次项目锁里批量完成，避免 N 次落盘与互相覆盖。
    """
    if not targets:
        return {}, []
    semaphore = asyncio.Semaphore(FILL_CONCURRENCY)
    stages: dict[tuple[str, str], str] = {}
    completed = 0

    async def _one(asset_type: str, name: str) -> tuple[tuple[str, str], AssetFillResponse]:
        nonlocal completed
        async with trace_call(
            "tool",
            f"prepare_asset_description/{asset_type}/{name}",
            {"asset_type": asset_type, "name": name},
            interface="Asset preparation",
            total=len(targets),
            completed=completed,
            concurrency=FILL_CONCURRENCY,
        ) as span:
            try:
                result = await _prepare(asset_type, name)
                span["output"] = {
                    "description_ready": bool(result[1].description.strip()),
                    "missing_information": result[1].missing_information,
                }
                if not result[1].description.strip():
                    span["status"] = "failed"
                    span["error"] = "empty_description"
                return result
            finally:
                completed += 1
                span["completed"] = completed
                span["stage"] = stages.get((asset_type, name), "context")

    async def _prepare(asset_type: str, name: str) -> tuple[tuple[str, str], AssetFillResponse]:
        stages[asset_type, name] = "context"
        spec = ASSET_SPECS[asset_type]
        bucket = (project.get(spec.bucket_key) or {}).get(name) or {}
        context = await asyncio.to_thread(
            collect_asset_context, project_dir, project, asset_type, name, bucket, episode=episode
        )
        async with semaphore:
            stages[asset_type, name] = "description_generation"
            fill = await generate_asset_fill(project_name, asset_type, name, context)
        return (asset_type, name), fill

    results = await asyncio.gather(*(_one(asset_type, name) for asset_type, name in targets), return_exceptions=True)
    filled: dict[tuple[str, str], AssetFillResponse] = {}
    failed: list[dict[str, str]] = []
    for target, result in zip(targets, results, strict=True):
        if isinstance(result, BaseException):
            if isinstance(result, asyncio.CancelledError):
                raise result
            reason = "truncated" if isinstance(result, TextOutputTruncatedError) else "generation_failed"
            stage = "prompt_assembly" if isinstance(result, TemplateError) else stages.get(target, "context")
            logger.warning(
                "Asset fill failed: project=%s %s/%s stage=%s reason=%s error_type=%s",
                project_name,
                target[0],
                target[1],
                stage,
                reason,
                type(result).__name__,
                exc_info=(type(result), result, result.__traceback__),
            )
            failed.append(
                {
                    "asset_type": target[0],
                    "name": target[1],
                    "reason": reason,
                    "stage": stage,
                    "error_type": type(result).__name__,
                }
            )
            continue
        if not result[1].description.strip():
            failed.append({"asset_type": target[0], "name": target[1], "reason": "empty_description"})
            continue
        filled[result[0]] = result[1]
    return filled, failed


__all__ = [
    "FILL_CONCURRENCY",
    "AssetFillResponse",
    "apply_asset_fill",
    "assets_without_description",
    "build_ai_fill_prompt",
    "collect_asset_context",
    "collect_script_source",
    "collect_story_plan",
    "extract_json",
    "fill_assets",
    "generate_asset_fill",
    "scene_mentions",
]
