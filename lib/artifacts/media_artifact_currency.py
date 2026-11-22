"""Configuration-free current bases for selected typed media artifacts.

The selected version freezes execution-only dependency shape (duration tiers,
reference clamping, and voice-style speakers).  Current currency reprojects only
durable project/script inputs through that frozen shape; it never consults
whichever provider configuration happens to be active later.  From schema 16 the
project's TTS snapshot is such a durable input; earlier schemas have no snapshot
and reproject narration audio through the version's execution-frozen settings.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any

from lib.artifacts.artifact_manifest import (
    ArtifactBasis,
    ArtifactBasisDescriptor,
    ArtifactKey,
    ArtifactManifestEntry,
    ProjectArtifactManifestAdapter,
    compose_video_artifact_basis,
)
from lib.artifacts.artifact_version_provenance import parse_typed_audio_settings, parse_typed_media_version_target
from lib.artifacts.version_manager import VersionManager
from lib.artifacts.video_artifact_facts import VideoArtifactCurrencyFacts
from lib.artifacts.video_visual_provenance import resolve_video_aspect_ratio
from lib.artifacts.visual_artifact_provenance import (
    build_reference_video_artifact_visual_basis,
    build_storyboard_video_artifact_visual_basis,
    project_basis_style_description,
)
from lib.generation.duration_slots import resolve_duration_slot
from lib.project.asset_types import asset_name_comparison_key
from lib.project.legacy_reference_assets import (
    FilesystemReferenceAssets,
    clamp_reference_assets,
    hydrate_reference_assets,
    resolve_reference_assets,
    unit_reference_declarations,
)
from lib.project.project_manager import ProjectManager, resolve_episode_script_binding
from lib.project.project_schema import parse_project_schema_version, resolve_creation_mode
from lib.project.resource_paths import resource_relative_path
from lib.prompts.prompt_utils import build_custom_video_action
from lib.prompts.storyboard_video_projection import project_storyboard_prompt
from lib.script.script_editor import resolve_items
from lib.script.storyboard_sequence import (
    apply_storyboard_frame_mode,
    resolve_confirmed_storyboard_reference_slots,
    resolve_storyboard_video_asset_images,
    resolve_storyboard_video_inputs,
    resolve_storyboard_video_slots,
    split_storyboard_video_asset_images,
    storyboard_motion_prompt,
    uses_confirmed_storyboard_grid,
)
from lib.script.storyboard_video_request import (
    storyboard_asset_image_evidence,
    storyboard_asset_links,
    storyboard_frame_evidence,
)
from lib.speech.character_voice import character_voice_binding
from lib.speech.narration_config import PROJECT_TTS_SNAPSHOT_SCHEMA_VERSION, project_tts_settings
from lib.speech.narration_delivery import build_narration_audio_basis
from lib.speech.reference_audio import resolve_reference_audio_paths
from lib.speech.speech_artifact_provenance import (
    build_video_duration_basis,
    build_video_speech_basis,
    project_character_voice_evidence,
    speech_basis_carries_narration,
)
from lib.speech.speech_composition import admit_script_unit, speech_policy_for_project


def build_current_audio_artifact_basis(
    *,
    project: Mapping[str, Any],
    item: Mapping[str, Any],
    skeleton_kind: str,
    version_record: Mapping[str, Any],
) -> ArtifactBasisDescriptor | None:
    """Reproject current narration text through the project's current TTS settings.

    A current-schema project without a complete TTS snapshot has no current basis.
    """

    try:
        target = parse_typed_media_version_target("audio", version_record)
        if parse_project_schema_version(project) >= PROJECT_TTS_SNAPSHOT_SCHEMA_VERSION:
            settings = project_tts_settings(project)
            if settings is None:
                return None
        else:
            settings = parse_typed_audio_settings(version_record)
        admission = admit_script_unit(skeleton_kind, item)
        current = ArtifactBasisDescriptor.from_basis(build_narration_audio_basis(admission.preparation, settings))
    except (TypeError, ValueError):
        return None
    if target.basis.kind != current.kind:
        return None
    return current


@dataclass(frozen=True, slots=True)
class VideoExecutionShape:
    """The execution-frozen dependency shape a video's current basis is reprojected through."""

    voice_style_speakers: tuple[str, ...]
    reference_audio_speakers: tuple[str, ...]
    reference_image_limit: int | None
    duration_tiers: tuple[int, ...]
    storyboard_input_version: int = 1
    #: 这次付费请求是否把旁白一起交给了视频模型。取自执行时冻结的声音依据本身（旁白条目
    #: ``speaker`` 为 null 的 v2 依据），不另存一位，两者不会漂移。
    carries_narration: bool = False
    #: 执行时冻结的 visual_prompt 是否是目标模型的投影对象（H3 等非 generic 方言）。
    #: 时效复算必须用同一种形状，否则新视频会永远被判成「不当前」而只进历史版本。
    projected_prompt: bool = False

    @classmethod
    def from_version_record(
        cls,
        artifact_currency: VideoArtifactCurrencyFacts,
        version_metadata: Mapping[str, Any],
    ) -> VideoExecutionShape:
        audio_speakers = _execution_reference_audio_speakers(version_metadata.get("execution_provider_media"))
        if audio_speakers is None:
            raise ValueError("version record does not list its provider media")
        visual_inputs = artifact_currency.visual_basis.to_evidence_dict().get("inputs")
        frozen_prompt = visual_inputs.get("visual_prompt") if isinstance(visual_inputs, Mapping) else None
        return cls(
            reference_audio_speakers=audio_speakers,
            voice_style_speakers=artifact_currency.voice_style_speakers,
            reference_image_limit=artifact_currency.reference_image_limit,
            duration_tiers=artifact_currency.duration_tiers,
            storyboard_input_version=artifact_currency.visual_basis.kind_version,
            carries_narration=speech_basis_carries_narration(artifact_currency.speech_basis),
            projected_prompt=isinstance(frozen_prompt, Mapping),
        )


@dataclass(frozen=True, slots=True)
class VideoBasisComponents:
    visual: ArtifactBasis
    speech: ArtifactBasis
    duration: ArtifactBasis

    def compose(self) -> ArtifactBasis:
        return compose_video_artifact_basis(visual=self.visual, speech=self.speech, duration=self.duration)


def _current_storyboard_visual_prompt(
    project: Mapping[str, Any],
    item: Mapping[str, Any],
    *,
    projected: bool,
) -> object:
    """按执行期同一种形状复算视频提示词。

    执行期对非 generic 的目标模型方言存的是 ``project_storyboard_prompt`` 投影对象，
    自定义创作存的是 ``build_custom_video_action`` 投影对象；generic / 无模型时才是原始
    字符串。时效复算如果一律拿原始字符串，会把所有非 generic 成片都判成不当前。
    """

    raw = storyboard_motion_prompt(item)
    if resolve_creation_mode(project) == "custom":
        style = project.get("style") if isinstance(project.get("style"), str) else None
        return build_custom_video_action(raw, style=style)
    if projected:
        return project_storyboard_prompt(item, duration_seconds=item.get("duration_seconds"))
    return raw


def project_video_basis_components(
    *,
    project_path: Path,
    project: dict[str, Any],
    item: dict[str, Any],
    skeleton_kind: str,
    resource_type: str,
    resource_id: str,
    shape: VideoExecutionShape,
    storyboard_items: Sequence[Any] | None = None,
    id_field: str | None = None,
    frame_mode: str = "first_last",
) -> VideoBasisComponents:
    """Project the current script item through ``shape`` into the three video basis components.

    The registration path (backfill) and the comparison path (currency) both
    build their basis here, so the two can never disagree on what a video
    depends on. Raises ``ValueError`` naming what could not be projected.
    """

    admission = admit_script_unit(skeleton_kind, item, policy=speech_policy_for_project(project))
    if not admission.allowed:
        raise ValueError("script unit is not admitted for speech composition")

    # 角色声音绑定方式属于交付内容（ADR 0062 的分界线：这一位改变用户拿到的成品）：项目切回提示词
    # 软约束后，已挂过参考音频的成片不再对得上当前设置，投影里因此不再重放那批音频，条目随之判
    # stale。反向切换不触发——那批成片本就没挂过音频，参考音频档下渲染出的画面与声明与它们一致。
    replay_audio = character_voice_binding(project) == "reference_audio"
    available_audio = resolve_reference_audio_paths(project, project_path) if replay_audio else {}
    selected_audio = {
        speaker: available_audio[speaker] for speaker in shape.reference_audio_speakers if speaker in available_audio
    }
    speech = build_video_speech_basis(
        admission.preparation,
        voices=project_character_voice_evidence(
            admission.preparation,
            characters=project.get("characters"),
            voice_style_speakers=shape.voice_style_speakers,
            reference_audio_paths=selected_audio,
        ),
        include_narration=shape.carries_narration,
    )

    if resource_type == "videos":
        prompt = _current_storyboard_visual_prompt(
            project,
            item,
            projected=shape.projected_prompt,
        )
        frame_evidence = None
        asset_only = shape.storyboard_input_version in {4, 5}
        try:
            if shape.storyboard_input_version >= 5:
                # v5：视频发资产图 + 本镜已确认 K 帧；K 帧优先占用参考图名额，并参与时效。
                slots = resolve_confirmed_storyboard_reference_slots(
                    project_path=project_path,
                    resource_id=resource_id,
                    item=item,
                )
                available_assets = resolve_storyboard_video_asset_images(
                    project_path=project_path,
                    project=project,
                    item=item,
                )
                selected_assets, _dropped_assets = split_storyboard_video_asset_images(
                    available_assets,
                    max_reference_images=shape.reference_image_limit,
                    frame_count=len(slots.frames),
                )
                storyboard = None
                end_frame = None
                frame_evidence = [
                    *storyboard_asset_image_evidence(selected_assets),
                    *storyboard_frame_evidence(
                        slots,
                        project_path=project_path,
                        items=storyboard_items if storyboard_items is not None else [item],
                        id_field=id_field
                        or ("shot_id" if "shot_id" in item else "segment_id" if "segment_id" in item else "scene_id"),
                    ),
                ]
            elif asset_only:
                # v4：视频只发资产图 + 提示词；K 帧/分镜图不进请求，也不参与时效。
                available_assets = resolve_storyboard_video_asset_images(
                    project_path=project_path,
                    project=project,
                    item=item,
                )
                selected_assets, _dropped_assets = split_storyboard_video_asset_images(
                    available_assets,
                    max_reference_images=shape.reference_image_limit,
                    frame_count=0,
                )
                storyboard = None
                end_frame = None
                frame_evidence = storyboard_asset_image_evidence(selected_assets)
            elif shape.storyboard_input_version >= 2:
                use_grid = uses_confirmed_storyboard_grid(item)
                slots = resolve_storyboard_video_slots(
                    project_path=project_path,
                    items=storyboard_items if storyboard_items is not None else [item],
                    id_field=id_field
                    or ("shot_id" if "shot_id" in item else "segment_id" if "segment_id" in item else "scene_id"),
                    resource_id=resource_id,
                    use_previous=use_grid,
                    use_grid=use_grid,
                )
                slots = apply_storyboard_frame_mode(slots, frame_mode)
                if slots.reference_only:
                    frames = [frame for _, frame in slots.frames]
                    storyboard = frames[0].path if frames else slots.start.path
                    end_frame = None
                else:
                    storyboard = slots.start.path
                    end_frame = slots.end.path if slots.end is not None else None
                frame_evidence = storyboard_frame_evidence(
                    slots,
                    project_path=project_path,
                    items=storyboard_items if storyboard_items is not None else [item],
                    id_field=id_field
                    or ("shot_id" if "shot_id" in item else "segment_id" if "segment_id" in item else "scene_id"),
                )
                if shape.storyboard_input_version >= 3:
                    available_assets = resolve_storyboard_video_asset_images(
                        project_path=project_path,
                        project=project,
                        item=item,
                    )
                    selected_assets, _dropped_assets = split_storyboard_video_asset_images(
                        available_assets,
                        max_reference_images=shape.reference_image_limit,
                        frame_count=len(slots.frames),
                    )
                    frame_evidence = [*storyboard_asset_image_evidence(selected_assets), *frame_evidence]
            else:
                storyboard, end_frame = resolve_storyboard_video_inputs(
                    project_path=project_path,
                    resource_id=resource_id,
                    item=item,
                )
        except (OSError, TypeError, ValueError) as exc:
            raise ValueError(f"storyboard inputs are unavailable: {exc}") from exc
        visual = build_storyboard_video_artifact_visual_basis(
            resource_id=resource_id,
            visual_prompt=prompt,
            storyboard_image=storyboard,
            end_frame_image=end_frame,
            aspect_ratio=resolve_video_aspect_ratio(project),
            frame_evidence=frame_evidence,
            asset_links=storyboard_asset_links(project, item, project_path.name)
            if shape.storyboard_input_version >= 2
            else "",
            include_reference_assets=shape.storyboard_input_version >= 3,
            asset_only=asset_only,
            reference_keyframes=shape.storyboard_input_version >= 5,
        )
    elif resource_type == "reference_videos":
        declared = unit_reference_declarations(project, item)
        resolved = resolve_reference_assets(project, project_path, item)
        hydration = hydrate_reference_assets(declared, resolved, FilesystemReferenceAssets(project_path))
        if hydration.missing:
            raise ValueError("declared reference assets are missing")
        visual = build_reference_video_artifact_visual_basis(
            unit=item,
            request_assets=clamp_reference_assets(hydration.available, shape.reference_image_limit),
            style=project.get("style") if isinstance(project.get("style"), str) else None,
            style_description=project_basis_style_description(project),
            aspect_ratio=resolve_video_aspect_ratio(project),
        )
    else:
        raise ValueError(f"resource type does not carry video artifact metadata: {resource_type}")

    duration = _current_duration_tier_basis(project=project, item=item, duration_tiers=shape.duration_tiers)
    if duration is None:
        raise ValueError("planned duration cannot be placed on the paid duration tiers")
    return VideoBasisComponents(visual=visual, speech=speech, duration=duration)


def build_current_video_artifact_basis(
    *,
    project_path: Path,
    project: dict[str, Any],
    script: dict[str, Any],
    resource_type: str,
    resource_id: str,
    version_metadata: Mapping[str, Any],
    legacy_audio_entries: Mapping[ArtifactKey, ArtifactManifestEntry] | None = None,
) -> ArtifactBasisDescriptor | None:
    """Rebuild current video inputs using only frozen execution dependency shape."""

    try:
        artifact_currency = VideoArtifactCurrencyFacts.from_dict(version_metadata.get("artifact_video_currency"))
    except (TypeError, ValueError):
        return None
    episode = artifact_currency.episode
    script_file = version_metadata.get("execution_script_file")
    if not isinstance(script_file, str) or not script_file:
        return None
    try:
        current_episode = ProjectManager.resolve_episode_from_script(script, script_file)
    except ValueError:
        return None
    if current_episode != episode:
        return None
    if resolve_episode_script_binding(project, episode, script_file) is None:
        return None

    items, id_field, kind = resolve_items(script)
    item = next(
        (
            candidate
            for candidate in items
            if isinstance(candidate, dict) and str(candidate.get(id_field)) == resource_id
        ),
        None,
    )
    if item is None:
        return None
    raw_media = version_metadata.get("execution_provider_media")
    media_roles = (
        [entry.get("role") for entry in raw_media if isinstance(entry, dict)] if isinstance(raw_media, list) else []
    )
    frame_mode = "reference" if "start_image" not in media_roles and "reference_image" in media_roles else "first_last"
    try:
        shape = VideoExecutionShape.from_version_record(artifact_currency, version_metadata)
        components = project_video_basis_components(
            project_path=project_path,
            project=project,
            item=item,
            skeleton_kind=kind,
            resource_type=resource_type,
            resource_id=resource_id,
            shape=shape,
            storyboard_items=items,
            frame_mode=frame_mode,
            id_field=id_field,
        )
        if parse_project_schema_version(project) < 16:
            legacy_duration = _legacy_narrated_duration(
                project_path=project_path,
                project=project,
                item=item,
                skeleton_kind=kind,
                resource_id=resource_id,
                episode=episode,
                record=version_metadata,
                tiers=shape.duration_tiers,
                audio_entries=legacy_audio_entries,
            )
            if legacy_duration is not None:
                components = replace(components, duration=legacy_duration)
    except (KeyError, OSError, TypeError, ValueError):
        return None
    return ArtifactBasisDescriptor.from_basis(components.compose())


def _legacy_narrated_duration(
    *,
    project_path: Path,
    project: Mapping[str, Any],
    item: Mapping[str, Any],
    skeleton_kind: str,
    resource_id: str,
    episode: int,
    record: Mapping[str, Any],
    tiers: tuple[int, ...],
    audio_entries: Mapping[ArtifactKey, ArtifactManifestEntry] | None,
) -> ArtifactBasis | None:
    """schema < 16 的迁移读法：只有已登记且时新的选中配音会抬升旧视频基准。"""

    narration = record.get("execution_narration")
    if not isinstance(narration, Mapping) or narration.get("delivery") != "use_tts":
        return None
    history = VersionManager(project_path).get_versions("audio", resource_id)
    selected = next((entry for entry in history["versions"] if entry.get("is_current")), None)
    if not isinstance(selected, Mapping):
        return None
    try:
        target = parse_typed_media_version_target("audio", selected)
        current = build_current_audio_artifact_basis(
            project=project, item=item, skeleton_kind=skeleton_kind, version_record=selected
        )
    except (TypeError, ValueError):
        return None
    actual = selected.get("tts_actual_duration_seconds")
    planned = item.get("duration_seconds")
    if type(planned) is not int or planned <= 0:
        planned = project.get("default_duration")
    path = resource_relative_path("audio", resource_id)
    key = ArtifactKey.episode_audio(episode, resource_id)
    entry = (
        audio_entries.get(key)
        if audio_entries is not None
        else ProjectArtifactManifestAdapter(project_path).get_entry(key)
    )
    if (
        target.episode != episode
        or resolve_episode_script_binding(project, episode, target.script_file) is None
        or current != target.basis
        or entry != ArtifactManifestEntry(path, target.basis.digest)
        or not (project_path / path).is_file()
        or isinstance(actual, bool)
        or not isinstance(actual, int | float)
        or actual <= 0
        or type(planned) is not int
        or planned <= 0
    ):
        return None
    slot = resolve_duration_slot(max(planned, actual), tiers)
    if max(planned, actual) > slot.seconds:
        raise ValueError("legacy narration duration exceeds the paid tiers")
    return build_video_duration_basis(slot.seconds)


def _current_duration_tier_basis(
    *,
    project: Mapping[str, Any],
    item: Mapping[str, Any],
    duration_tiers: tuple[int, ...],
) -> ArtifactBasis | None:
    """Place the planned duration on the execution-frozen tiers; narration never moves the tier."""

    planned = item.get("duration_seconds")
    if type(planned) is not int or planned <= 0:
        planned = project.get("default_duration")
    if type(planned) is not int or planned <= 0:
        return None
    slot = resolve_duration_slot(planned, duration_tiers)
    if slot.adjustment == "down" and planned > slot.seconds:
        return None
    return build_video_duration_basis(slot.seconds)


def _execution_reference_audio_speakers(value: object) -> tuple[str, ...] | None:
    if not isinstance(value, list):
        return None
    speakers: list[str] = []
    for raw in value:
        if not isinstance(raw, Mapping):
            return None
        if raw.get("role") != "reference_audio":
            continue
        name = raw.get("logical_name")
        if not isinstance(name, str) or not name:
            return None
        canonical = asset_name_comparison_key(name)
        if canonical not in speakers:
            speakers.append(canonical)
    return tuple(speakers)


__all__ = [
    "VideoBasisComponents",
    "VideoExecutionShape",
    "build_current_audio_artifact_basis",
    "build_current_video_artifact_basis",
    "project_video_basis_components",
]
