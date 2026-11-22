"""导入原文的服务端链路：校验 → 组装上下文 → 改写 + 返修 → 结构/机检 → 原子落盘。

确定性链路：每次请求自己完成一次服务端改写（``TextGenerator`` SCRIPT 档），不依赖 Agent 会话；
结构校验阻塞落盘，机检 FAIL 只返修一次、仍失败则落盘并在响应里回带告警（方案 R-2）。
生成在锁外进行；源稿、原文、meta 与账本登记在 ``locked_source_registration`` 的同一把项目锁内提交。
"""

from __future__ import annotations

import asyncio
import hashlib
import json
import logging
import math
import time
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any

import httpx
from openai import APITimeoutError

from lib.backends.openai_shared import DEFAULT_OPENAI_TIMEOUT
from lib.backends.providers import CallPurpose
from lib.backends.text_backends.base import (
    TextGenerationRequest,
    TextOutputTruncatedError,
    TextTaskType,
)
from lib.backends.text_generator import TextGenerator
from lib.episode.episode_paths import episode_source_relpath
from lib.episode.episode_target_duration import EPISODE_TARGET_DURATION_FIELD
from lib.episode.episode_total import TOTAL_EPISODES_FIELD
from lib.infra.api_errors import (
    BadGatewayError,
    ConflictError,
    NotFoundError,
    UnprocessableError,
)
from lib.infra.async_thread import run_sync_transaction
from lib.infra.text_utils import strip_json_code_fences
from lib.project.asset_types import asset_name_comparison_key
from lib.project.project_change_hints import emit_project_change_hint
from lib.project.project_manager import ProjectManager
from lib.project.project_schema import resolve_creation_mode
from lib.prompts.script_rewrite_skill import ScriptRewriteSkillError, read_script_rewrite_skill
from lib.prompts.source_import_prompts import (
    SourceImportPromptContext,
    build_source_import_prompt,
    build_source_readiness_prompt,
)
from lib.script.short_drama_import import assets_missing_description
from lib.script.short_drama_source import ShortDramaSourceConflict
from lib.script.source_import import (
    DeclaredAsset,
    OriginalMeta,
    PreviousEpisodeContext,
    SourceImportTier,
    collect_previous_episode_context,
    derive_tier,
    original_meta_relative_path,
    original_text_relative_path,
    read_original,
    read_original_at,
    read_short_drama_source_revision,
    source_path,
    source_revision,
    validate_source_text,
    validate_structure,
    write_original_meta,
    write_original_text,
    write_short_drama_source_locked,
)
from lib.short_drama_ingest import register_factory_episode_sources_locked
from lib.short_drama_quality import QualityIssue, check_episode
from lib.speech.speech_rate import SPEECH_RATE_FIELD
from server.services.short_drama_workflow import script_has_media_artifacts

logger = logging.getLogger(__name__)

#: 连续性上下文注入提示词的条数预算（已登记资产与每类前序集声明各一批）。
_MAX_REGISTERED_LINES = 20
_MAX_PREVIOUS_LINES = 20


@dataclass(frozen=True, slots=True)
class SourceImportIssue:
    code: str
    problem: str
    suggestion: str

    def as_dict(self) -> dict[str, str]:
        return {"code": self.code, "problem": self.problem, "suggestion": self.suggestion}


@dataclass(frozen=True, slots=True)
class SourceCapacity:
    """原文在不拆句、不重复反应的前提下能支撑的画面容量。"""

    supported_beats: int
    supported_seconds: int
    target_seconds: int
    required_beats: int
    gap_beats: int
    gap_seconds: int
    level: str
    reason: str

    def as_dict(self) -> dict[str, object]:
        return {
            "supported_beats": self.supported_beats,
            "supported_seconds": self.supported_seconds,
            "target_seconds": self.target_seconds,
            "required_beats": self.required_beats,
            "gap_beats": self.gap_beats,
            "gap_seconds": self.gap_seconds,
            "level": self.level,
            "reason": self.reason,
        }


@dataclass(frozen=True, slots=True)
class SourceImportValidation:
    """模型评估的原文准入结果；``as_dict`` 即 HTTP 响应体。"""

    ok: bool
    summary: str
    issues: tuple[SourceImportIssue, ...]
    evidence: tuple[str, ...]
    warnings: tuple[str, ...] = ()
    capacity: SourceCapacity | None = None

    def as_dict(self) -> dict[str, object]:
        payload: dict[str, object] = {
            "ok": self.ok,
            "summary": self.summary,
            "issues": [issue.as_dict() for issue in self.issues],
            "evidence": list(self.evidence),
        }
        if self.warnings:
            payload["warnings"] = list(self.warnings)
        if self.capacity is not None:
            payload["capacity"] = self.capacity.as_dict()
        return payload


@dataclass(frozen=True, slots=True)
class ImportedEpisode:
    """一次导入成功的结果；``as_dict`` 即 HTTP 响应体。"""

    episode: int
    path: str
    revision: str
    markdown: str
    quality_warnings: tuple[dict[str, object], ...]
    model: dict[str, str]
    warnings: tuple[str, ...]

    def as_dict(self) -> dict[str, object]:
        payload: dict[str, object] = {
            "episode": self.episode,
            "path": self.path,
            "revision": self.revision,
            "markdown": self.markdown,
            "quality_warnings": list(self.quality_warnings),
            "model": self.model,
        }
        if self.warnings:
            payload["warnings"] = list(self.warnings)
        return payload


@dataclass(frozen=True, slots=True)
class OriginalView:
    """GET 原文的响应体。"""

    text: str
    revision: str
    generated_from_revision: str | None
    stale: bool

    def as_dict(self) -> dict[str, object]:
        return {
            "text": self.text,
            "revision": self.revision,
            "generated_from_revision": self.generated_from_revision,
            "stale": self.stale,
            "exists": True,
        }


@dataclass(frozen=True, slots=True)
class OriginalSaved:
    """PUT 原文的响应体。"""

    revision: str
    stale: bool

    def as_dict(self) -> dict[str, object]:
        return {"revision": self.revision, "stale": self.stale}


def _episode_entries(project: Mapping[str, Any]) -> list[Mapping[str, Any]]:
    raw = project.get("episodes")
    return [entry for entry in raw if isinstance(entry, Mapping)] if isinstance(raw, list) else []


def _episode_entry(project: Mapping[str, Any], episode: int) -> Mapping[str, Any]:
    entry = next((item for item in _episode_entries(project) if item.get("episode") == episode), None)
    if entry is None:
        raise NotFoundError("episode_not_found", episode=episode)
    return entry


def _require_source_import(project: Mapping[str, Any]) -> None:
    """导入链路只服务 source_import + drama + storyboard；其余项目一律 422。"""

    if (
        resolve_creation_mode(project) != "source_import"
        or project.get("content_mode") != "drama"
        or project.get("generation_mode") != "storyboard"
    ):
        raise UnprocessableError("source_import_mode_required")


def _load_project(projects: ProjectManager, project_name: str) -> dict[str, Any]:
    try:
        return projects.load_project(project_name)
    except FileNotFoundError as exc:
        raise NotFoundError("project_not_found", name=project_name) from exc


def _validate_text(text: str) -> None:
    try:
        validate_source_text(text)
    except ValueError as exc:
        code = str(exc)
        if code in {"source_import_text_required", "source_import_text_too_long"}:
            raise UnprocessableError(code) from exc
        raise


def _require_source_density(text: str, tier: SourceImportTier) -> None:
    """原文撑不满本档口播下限时先给明确出路，不让模型靠编对白凑字数。"""

    source_chars = len(text.strip())
    if source_chars >= tier.min_spoken_chars:
        return
    raise UnprocessableError(
        "source_import_source_too_thin",
        reason=(
            f"原文约 {source_chars} 字，本档 {tier.target_seconds} 秒至少需要约 "
            f"{tier.min_spoken_chars} 字口播（内部默认体量策略，且不低于本档按 4 字/秒的预算）；"
            "请补充原文，或把项目单集目标时长调整到与原文体量匹配的档位后再导入"
        ),
    ).with_diagnostic(
        {
            "source_chars": source_chars,
            "min_spoken_chars": tier.min_spoken_chars,
            "target_seconds": tier.target_seconds,
        }
    )


def _check_expected_revision(
    expected_revision: str | None,
    original_revision: str | None,
    script_revision: str | None,
) -> None:
    """客户端持有的 revision 必须是原文或源稿之一；首次导入必须两者都不存在。

    UI 的重新导入传的是「已保存原文」的 revision，方案 §7.1 传的是「源稿」revision——
    两者都接受，真正的防丢更新由提交时对两个 revision 的基线比对完成。
    """

    if expected_revision is None:
        if original_revision is not None or script_revision is not None:
            raise ConflictError("source_import_conflict")
        return
    if expected_revision not in (original_revision, script_revision):
        raise ConflictError("source_import_conflict")


def _registered_lines(project: Mapping[str, Any], bucket_name: str) -> tuple[str, ...]:
    bucket = project.get(bucket_name)
    if not isinstance(bucket, Mapping):
        return ()
    lines: list[str] = []
    for name, value in bucket.items():
        if len(lines) >= _MAX_REGISTERED_LINES:
            break
        if not isinstance(name, str) or not name:
            continue
        description = str(value.get("description") or "").strip() if isinstance(value, Mapping) else ""
        if not description:
            # 没写描述的已登记资产交给前序集声明补外观，避免把占位文案当成设定喂给模型。
            continue
        lines.append(f"{name}｜{description}")
    return tuple(lines)


def _registered_keys(project: Mapping[str, Any], bucket_name: str) -> set[str]:
    """已登记且有描述的资产名比较键；它们优先于前序集声明，同名声明不再重复注入。"""

    bucket = project.get(bucket_name)
    if not isinstance(bucket, Mapping):
        return set()
    return {
        asset_name_comparison_key(str(name))
        for name, value in bucket.items()
        if isinstance(value, Mapping) and str(value.get("description") or "").strip()
    }


def _previous_lines(
    declared: tuple[DeclaredAsset, ...],
    registered: set[str],
) -> tuple[str, ...]:
    """前序集声明行；已登记资产优先，同名声明不再重复注入。"""

    lines: list[str] = []
    for asset in declared:
        if len(lines) >= _MAX_PREVIOUS_LINES:
            break
        if asset_name_comparison_key(asset.name) in registered:
            continue
        lines.append(f"{asset.name}｜{asset.appearance}" if asset.appearance else asset.name)
    return tuple(lines)


def _prompt_context(
    project: Mapping[str, Any],
    entry: Mapping[str, Any],
    episode: int,
    tier: SourceImportTier,
    previous: PreviousEpisodeContext,
    text: str,
) -> SourceImportPromptContext:
    style = str(project.get("style") or "").strip() or str(project.get("style_description") or "").strip()
    total_episodes = project.get(TOTAL_EPISODES_FIELD)
    speech_rate = project.get(SPEECH_RATE_FIELD)
    return SourceImportPromptContext(
        tier=tier,
        project_title=str(project.get("title") or "").strip(),
        style=style,
        aspect_ratio=str(project.get("aspect_ratio") or "9:16"),
        episode=episode,
        episode_title=str(entry.get("title") or "").strip(),
        total_episodes=total_episodes if type(total_episodes) is int else None,
        speech_rate=(
            float(speech_rate) if isinstance(speech_rate, (int, float)) and not isinstance(speech_rate, bool) else None
        ),
        source_text=text.strip(),
        registered_characters=_registered_lines(project, "characters"),
        registered_scenes=_registered_lines(project, "scenes"),
        registered_props=_registered_lines(project, "props"),
        previous_characters=_previous_lines(previous.characters, _registered_keys(project, "characters")),
        previous_scenes=_previous_lines(previous.scenes, _registered_keys(project, "scenes")),
        previous_props=_previous_lines(previous.props, _registered_keys(project, "props")),
    )


async def _create_generator(project_name: str, user_id: str) -> TextGenerator:
    try:
        return await TextGenerator.create(
            TextTaskType.SCRIPT,
            project_name,
            purpose=CallPurpose.SCRIPT_GENERATION,
            user_id=user_id,
        )
    except ValueError as exc:
        # 解析不到可用文本 backend：结构化错误码给「去设置配置文本模型」的出路。
        logger.warning("source import has no text backend for %s: %s", project_name, exc)
        raise ConflictError("text_backend_missing") from exc


async def _generate_once(generator: TextGenerator, prompt: str, *, project_name: str) -> str:
    try:
        result = await generator.generate(
            TextGenerationRequest(prompt=prompt),
            project_name=project_name,
            require_complete=True,
        )
    except TextOutputTruncatedError as exc:
        logger.warning("source import output truncated for %s: %s", project_name, exc)
        raise BadGatewayError("source_import_output_truncated").with_diagnostic(
            "模型输出被截断（超过输出上限）；请缩短原文或改用输出上限更高的文本模型。"
        ) from exc
    except Exception as exc:
        logger.exception("source import generation failed for %s", project_name)
        # 超时与其它失败分开报：前者要用户换模型/查网络，后者要用户重试。
        # 只回一个 source_import_generation_failed，Agent 与用户都无从判断该做什么，
        # 只能去翻代码猜——这正是「失败两次但没人知道为什么」的由来。
        if isinstance(exc, (TimeoutError, APITimeoutError, httpx.TimeoutException)):
            raise BadGatewayError("source_import_model_timeout").with_diagnostic(
                f"文本模型在 {DEFAULT_OPENAI_TIMEOUT.read:g} 秒内没有返回；"
                f"请检查 {generator.provider_id}/{generator.model} 的连通性，或改用响应更快的模型。"
            ) from exc
        raise BadGatewayError("source_import_generation_failed").with_diagnostic(
            f"文本模型调用失败（{type(exc).__name__}）：{_short_error(exc)}"
        ) from exc
    return result.text


def _short_error(exc: BaseException, *, limit: int = 180) -> str:
    """异常的简短可读描述：给用户看，不倾倒完整堆栈。"""

    text = str(exc).replace("\r", " ").replace("\n", " ").strip()
    if not text:
        text = type(exc).__name__
    return text if len(text) <= limit else f"{text[:limit]}…"


def _machine_issues(
    markdown: str,
    tier: SourceImportTier,
    previous: PreviousEpisodeContext,
) -> list[QualityIssue]:
    """机检结果按告警返回，不阻断落盘。

    导入原文的阻塞门只有结构校验（稿子能否被机械分镜解析）。红果节奏指标
    （E1/E4/E12/E17/E18）与「原文是唯一事实来源」冲突时，以原文为准：这些指标
    只回带告警，不得靠新增冲突、台词或调序来达标。在导入阶段反复生成既慢，
    也容易把原文没有的冲突编进来；是否重写由用户决定。

    E1 的正文体量仍按单集时长推导，不沿用工厂档位的 350~500：105 秒档 ≥53 拍、
    至少 420 字口播时，旧区间必然超上限，会把合格稿误报为超长。
    """

    return check_episode(
        markdown,
        profile=tier.name,
        previous=previous.markdowns,
        net_range=tier.body_char_bounds,
    )


async def _generate_import_script(
    generator: TextGenerator,
    prompt: str,
    *,
    project_name: str,
    episode: int,
    tier: SourceImportTier,
    previous: PreviousEpisodeContext,
    source_chars: int,
) -> tuple[str, list[QualityIssue]]:
    """只生成一次：不返修、不因校验失败拒绝落盘。

    导入阶段只负责把原文转成 Markdown，速度优先。结构问题与红果节奏指标都转成
    告警随稿回带；内容改写与校验留到分镜提示词阶段（那里按分镜逐条返修）。
    结构告警意味着机械分镜可能解析失败，用户可在看到告警后选择重新导入。
    """

    markdown = await _generate_once(generator, prompt, project_name=project_name)
    issues = [
        QualityIssue(code="STRUCTURE", level="fail", message=message)
        for message in validate_structure(
            markdown,
            episode=episode,
            tier=tier,
            source_chars=source_chars,
        )
    ]
    issues.extend(_machine_issues(markdown, tier, previous))
    if issues:
        # 告警也要进日志：落盘后用户只看到「有几项没达标」，事后排查需要知道具体项。
        logger.info(
            "source import warnings for %s ep%s: %s",
            project_name,
            episode,
            "；".join(issue.render() for issue in issues),
        )
    return markdown, issues


def _warning_dict(issue: QualityIssue) -> dict[str, object]:
    warning: dict[str, object] = {"code": issue.code, "message": issue.message}
    if issue.line is not None:
        warning["line"] = issue.line
    return warning


def _asset_warnings(project: Mapping[str, Any], markdown: str) -> tuple[str, ...]:
    missing = assets_missing_description(project, markdown)
    if not missing:
        return ()
    names = sorted({str(item.get("name") or "") for item in missing if item.get("name")})
    return (f"以下资产尚未登记或缺少描述，请先到资产页补齐：{'、'.join(names)}",)


async def _has_media_artifacts(
    projects: ProjectManager,
    project_name: str,
    entry: Mapping[str, Any],
) -> bool:
    script_file = entry.get("script_file")
    if not isinstance(script_file, str) or not script_file:
        return False
    try:
        script = await asyncio.to_thread(projects.load_script, project_name, script_file)
    except FileNotFoundError:
        return False
    except Exception:
        logger.warning("读取剧本失败，按无媒体产物处理：%s/%s", project_name, script_file, exc_info=True)
        return False
    return script_has_media_artifacts(script)


def _save_import(
    *,
    projects: ProjectManager,
    project_name: str,
    episode: int,
    markdown: str,
    text: str,
    quality_warnings: tuple[dict[str, object], ...],
    model: dict[str, str],
    expected_revision: str | None,
    baseline_original_revision: str | None,
    baseline_script_revision: str | None,
) -> ImportedEpisode:
    generated_from_revision = source_revision(text)
    generated_at = datetime.now(UTC).isoformat()
    with projects.locked_source_registration(project_name) as (source_dir, project, undo):
        # 生成期间项目模式/账本/原文/源稿都可能变化，提交前在同一把锁内复核。
        _require_source_import(project)
        _episode_entry(project, episode)
        current_original = read_original_at(source_dir, episode)
        current_original_revision = current_original.revision if current_original is not None else None
        current_script_revision = read_short_drama_source_revision(source_dir, episode)
        if (
            current_original_revision != baseline_original_revision
            or current_script_revision != baseline_script_revision
        ):
            raise ConflictError("source_import_conflict")
        _check_expected_revision(expected_revision, current_original_revision, current_script_revision)

        try:
            revision = write_short_drama_source_locked(
                source_dir,
                episode,
                markdown,
                expected_revision=current_script_revision,
                undo=undo,
            )
        except ShortDramaSourceConflict as exc:
            raise ConflictError("source_import_conflict") from exc
        register_factory_episode_sources_locked(
            source_dir.parent,
            project,
            [(f"episodes/episode_{episode:02d}.md", markdown.encode("utf-8"))],
            undo,
        )
        write_original_text(source_dir, episode, text, undo)
        write_original_meta(
            source_dir,
            episode,
            OriginalMeta(
                generated_from_revision=generated_from_revision,
                generated_at=generated_at,
                model=model["model"],
                provider=model["provider"],
            ),
            undo,
        )
        warnings = _asset_warnings(project, markdown)
    path = source_path(episode)
    emit_project_change_hint(
        project_name,
        changed_paths=[
            projects.PROJECT_FILE,
            path,
            original_text_relative_path(episode),
            original_meta_relative_path(episode),
            episode_source_relpath(episode),
        ],
    )
    return ImportedEpisode(
        episode=episode,
        path=path,
        revision=revision,
        markdown=markdown,
        quality_warnings=quality_warnings,
        model=model,
        warnings=warnings,
    )


def _positive_int(value: object) -> int | None:
    if isinstance(value, bool) or not isinstance(value, int):
        return None
    return value if value >= 0 else None


def _capacity_from_payload(payload: object, tier: SourceImportTier) -> SourceCapacity | None:
    """把模型给出的容量估计换算成本档的缺口与等级；缺字段时返回 ``None``。"""

    if not isinstance(payload, dict):
        return None
    supported_beats = _positive_int(payload.get("supported_beats"))
    supported_seconds = _positive_int(payload.get("supported_seconds"))
    if supported_beats is None or supported_seconds is None:
        return None
    required_beats = math.ceil(tier.target_seconds / 2)
    gap_beats = max(0, required_beats - supported_beats)
    gap_seconds = max(0, tier.target_seconds - supported_seconds)
    ratio = supported_seconds / tier.target_seconds if tier.target_seconds > 0 else 1.0
    level = "insufficient" if ratio < 0.6 else "thin" if ratio < 0.9 else "ok"
    reason = payload.get("reason")
    return SourceCapacity(
        supported_beats=supported_beats,
        supported_seconds=supported_seconds,
        target_seconds=tier.target_seconds,
        required_beats=required_beats,
        gap_beats=gap_beats,
        gap_seconds=gap_seconds,
        level=level,
        reason=reason.strip() if isinstance(reason, str) else "",
    )


def _capacity_issue(capacity: SourceCapacity) -> SourceImportIssue:
    return SourceImportIssue(
        code="CAPACITY",
        problem=(
            f"原文可拍内容约 {capacity.supported_beats} 拍 / {capacity.supported_seconds} 秒"
            f"（不拆句、不重复反应），目标 {capacity.target_seconds} 秒需 {capacity.required_beats} 拍，"
            f"缺口 {capacity.gap_beats} 拍 / {capacity.gap_seconds} 秒；按现状生成只能靠拆句或重复反应凑拍。"
        ),
        suggestion=(
            f"二选一：① 把本集目标时长降到约 {capacity.supported_seconds} 秒；"
            f"② 补充约 {capacity.gap_beats} 拍原文事件/台词。"
            "不要在生成时拆句、给同一反应换人重复或靠旁白凑拍。"
        ),
    )


def _capacity_warning(capacity: SourceCapacity) -> str:
    return (
        f"内容容量：可拍约 {capacity.supported_beats} 拍 / {capacity.supported_seconds} 秒；"
        f"目标 {capacity.target_seconds} 秒需 {capacity.required_beats} 拍；"
        f"缺口 {capacity.gap_beats} 拍 / {capacity.gap_seconds} 秒。"
    )


def _parse_readiness_result(raw: str, tier: SourceImportTier) -> SourceImportValidation:
    try:
        payload = json.loads(strip_json_code_fences(raw))
    except (json.JSONDecodeError, TypeError) as exc:
        raise BadGatewayError("source_import_validation_failed") from exc
    if not isinstance(payload, dict) or type(payload.get("ready")) is not bool:
        raise BadGatewayError("source_import_validation_failed")
    summary = payload.get("summary")
    raw_issues = payload.get("issues")
    raw_evidence = payload.get("evidence")
    raw_warnings = payload.get("warnings", [])
    if (
        not isinstance(summary, str)
        or not isinstance(raw_issues, list)
        or not isinstance(raw_evidence, list)
        or not isinstance(raw_warnings, list)
    ):
        raise BadGatewayError("source_import_validation_failed")
    issues: list[SourceImportIssue] = []
    for item in raw_issues:
        if not isinstance(item, dict) or not all(
            isinstance(item.get(key), str) for key in ("code", "problem", "suggestion")
        ):
            raise BadGatewayError("source_import_validation_failed")
        issues.append(SourceImportIssue(item["code"], item["problem"], item["suggestion"]))
    evidence = tuple(item for item in raw_evidence if isinstance(item, str))
    warnings = [item.strip() for item in raw_warnings if isinstance(item, str) and item.strip()]
    ready = payload["ready"]
    capacity = _capacity_from_payload(payload.get("capacity"), tier)
    if capacity is None:
        logger.warning("source readiness result missing capacity; pre-generation capacity gate is skipped")

    # 容量由服务端换算，避免模型自己把「不够」写成「合格」。不足时直接阻断导入，
    # 不把缺口留到生成后再用结构/节奏告警暴露。
    if capacity is not None:
        warnings = [warning for warning in warnings if not warning.startswith("内容容量：")]
        warnings.append(_capacity_warning(capacity))
        if capacity.level != "ok":
            # 偏薄与不足都在生成前拦下：先让用户选择缩短时长或补原文，不烧一轮生成。
            ready = False
            if not any(issue.code == "CAPACITY" for issue in issues):
                issues.append(_capacity_issue(capacity))
            headline = "不足以撑起本集" if capacity.level == "insufficient" else "偏薄"
            summary = (
                f"主要问题：原文内容{headline}（约 {capacity.supported_seconds} 秒 / "
                f"{capacity.supported_beats} 拍，目标 {capacity.target_seconds} 秒需 "
                f"{capacity.required_beats} 拍）。先缩短时长或补原文，再生成。"
            )

    if (ready and issues) or (not ready and not issues):
        raise BadGatewayError("source_import_validation_failed")
    return SourceImportValidation(
        ready,
        summary,
        tuple(issues),
        evidence,
        tuple(warnings),
        capacity,
    )


#: 「验证内容」与随后的导入共用一次评估：同一项目、同一原文、同一档位在短时间内复用。
_READINESS_CACHE_TTL_SECONDS = 600
_readiness_cache: dict[tuple[str, str, int], tuple[float, SourceImportValidation]] = {}


def _readiness_cache_key(project_name: str, text: str, tier: SourceImportTier) -> tuple[str, str, int]:
    return project_name, hashlib.sha256(text.encode("utf-8")).hexdigest(), tier.target_seconds


def _cached_readiness(key: tuple[str, str, int]) -> SourceImportValidation | None:
    cached = _readiness_cache.get(key)
    if cached is None:
        return None
    created_at, validation = cached
    if time.monotonic() - created_at > _READINESS_CACHE_TTL_SECONDS:
        _readiness_cache.pop(key, None)
        return None
    return validation


async def _assess_source_readiness(
    *,
    text: str,
    tier: SourceImportTier,
    generator: TextGenerator,
    project_name: str,
    use_cache: bool = True,
) -> SourceImportValidation:
    key = _readiness_cache_key(project_name, text, tier)
    if use_cache and (cached := _cached_readiness(key)) is not None:
        return cached
    prompt = build_source_readiness_prompt(text, tier)
    try:
        result = await generator.generate(
            TextGenerationRequest(prompt=prompt),
            project_name=project_name,
            require_complete=True,
        )
    except Exception as exc:
        logger.exception("source readiness assessment failed for %s", project_name)
        raise BadGatewayError("source_import_validation_failed") from exc
    validation = _parse_readiness_result(result.text, tier)
    _readiness_cache[key] = (time.monotonic(), validation)
    return validation


async def validate_source_episode(
    *,
    projects: ProjectManager,
    project_name: str,
    episode: int,
    text: str,
    user_id: str,
) -> SourceImportValidation:
    """模型评估原文是否足以改编；不写原文，也不生成剧本。"""

    project = await asyncio.to_thread(_load_project, projects, project_name)
    _require_source_import(project)
    _episode_entry(project, episode)
    _validate_text(text)
    tier = derive_tier(project.get(EPISODE_TARGET_DURATION_FIELD))
    _require_source_density(text, tier)
    generator = await _create_generator(project_name, user_id)
    return await _assess_source_readiness(text=text, tier=tier, generator=generator, project_name=project_name)


async def import_source_episode(
    *,
    projects: ProjectManager,
    project_name: str,
    episode: int,
    text: str,
    expected_revision: str | None,
    confirm_artifacts: bool,
    user_id: str,
) -> ImportedEpisode:
    """导入一段原文并生成该集工厂格式剧本。"""

    project = await asyncio.to_thread(_load_project, projects, project_name)
    _require_source_import(project)
    entry = _episode_entry(project, episode)
    _validate_text(text)

    project_dir = projects.get_project_path(project_name)
    original = await asyncio.to_thread(read_original, project_dir, episode)
    baseline_original_revision = original.revision if original is not None else None
    baseline_script_revision = await asyncio.to_thread(
        read_short_drama_source_revision,
        project_dir / "source",
        episode,
    )
    _check_expected_revision(expected_revision, baseline_original_revision, baseline_script_revision)

    tier = derive_tier(project.get(EPISODE_TARGET_DURATION_FIELD))
    _require_source_density(text, tier)
    generator = await _create_generator(project_name, user_id)
    if await _has_media_artifacts(projects, project_name, entry) and not confirm_artifacts:
        raise ConflictError("source_import_confirmation_required")

    if confirm_artifacts and not await _has_media_artifacts(projects, project_name, entry):
        raise ConflictError("source_import_conflict")

    # 生成前先评估原文容量：原文撑不起本档时直接停下并给出缺口与选项，不能先烧一轮
    # 生成再用结构/节奏告警暴露。「验证内容」刚跑过时复用同一份评估，不重复调用。
    readiness = await _assess_source_readiness(
        text=text,
        tier=tier,
        generator=generator,
        project_name=project_name,
    )
    if not readiness.ok:
        raise UnprocessableError("source_import_source_not_ready").with_diagnostic(readiness.as_dict())

    previous = await asyncio.to_thread(
        collect_previous_episode_context,
        project_dir,
        _episode_entries(project),
        episode,
    )
    # 原文改剧本只有一份 skill：项目内的 writing-rules.md。每次生成前重新读取，
    # 用户改完不需要重启或清缓存；文件缺失时由 reader 从内置 profile 播种一次。
    try:
        skill = await asyncio.to_thread(read_script_rewrite_skill, project_dir)
    except ScriptRewriteSkillError as exc:
        raise UnprocessableError("source_import_skill_unavailable").with_diagnostic(str(exc)) from exc
    prompt = build_source_import_prompt(
        _prompt_context(project, entry, episode, tier, previous, text),
        skill,
    )
    model = {"provider": generator.provider_id, "model": generator.model}
    # 只生成一次；结构与机检问题都只回带告警，不阻断导入。
    markdown, quality = await _generate_import_script(
        generator,
        prompt,
        project_name=project_name,
        episode=episode,
        tier=tier,
        previous=previous,
        source_chars=len(text.strip()),
    )
    if tier.target_seconds < 90:
        # 350 字红线把 75 秒档顶到 4.7 字/秒，画面时间被挤压；提示用户改档而不是压字数。
        quality.append(
            QualityIssue(
                code="E19",
                level="warn",
                message=(
                    f"本集目标时长 {tier.target_seconds} 秒与内部默认口播体量预算不匹配；"
                    "口播被顶到 350 字后画面时间会被挤压，建议把单集目标时长调到至少 90 秒。"
                ),
            )
        )
    return await run_sync_transaction(
        _save_import,
        projects=projects,
        project_name=project_name,
        episode=episode,
        markdown=markdown,
        text=text,
        quality_warnings=tuple(_warning_dict(issue) for issue in quality),
        model=model,
        expected_revision=expected_revision,
        baseline_original_revision=baseline_original_revision,
        baseline_script_revision=baseline_script_revision,
    )


async def load_original(
    *,
    projects: ProjectManager,
    project_name: str,
    episode: int,
) -> OriginalView:
    """读取本集已保存原文；没有原文时 404（前端按「尚无原文」处理）。"""

    project = await asyncio.to_thread(_load_project, projects, project_name)
    _require_source_import(project)
    _episode_entry(project, episode)
    original = await asyncio.to_thread(read_original, projects.get_project_path(project_name), episode)
    if original is None:
        raise NotFoundError("source_import_original_not_found")
    return OriginalView(
        text=original.text,
        revision=original.revision,
        generated_from_revision=original.generated_from_revision,
        stale=original.stale,
    )


def _save_original(
    *,
    projects: ProjectManager,
    project_name: str,
    episode: int,
    text: str,
    expected_revision: str | None,
) -> OriginalSaved:
    with projects.locked_source_registration(project_name) as (source_dir, project, undo):
        _require_source_import(project)
        _episode_entry(project, episode)
        current = read_original_at(source_dir, episode)
        if expected_revision is None:
            if current is not None:
                raise ConflictError("source_import_conflict")
        elif current is None or current.revision != expected_revision:
            raise ConflictError("source_import_conflict")
        revision = write_original_text(source_dir, episode, text, undo)
        meta = current.meta if current is not None else None
    emit_project_change_hint(project_name, changed_paths=[original_text_relative_path(episode)])
    stale = meta is not None and meta.generated_from_revision is not None and meta.generated_from_revision != revision
    return OriginalSaved(revision=revision, stale=stale)


async def save_original(
    *,
    projects: ProjectManager,
    project_name: str,
    episode: int,
    text: str,
    expected_revision: str | None,
) -> OriginalSaved:
    """只保存原文，不触发剧本重生成。"""

    project = await asyncio.to_thread(_load_project, projects, project_name)
    _require_source_import(project)
    _episode_entry(project, episode)
    _validate_text(text)
    return await run_sync_transaction(
        _save_original,
        projects=projects,
        project_name=project_name,
        episode=episode,
        text=text,
        expected_revision=expected_revision,
    )


__all__ = [
    "ImportedEpisode",
    "OriginalSaved",
    "OriginalView",
    "import_source_episode",
    "load_original",
    "save_original",
]
