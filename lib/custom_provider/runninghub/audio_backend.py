"""RunningHub workflow 的语音合成（TTS）通道。

TTS workflow 与视频 / 图像 workflow 共用同一套提交与取件运输层（``/task/openapi/create`` →
``/task/openapi/outputs``），差别只在语义：一次合成把 ``text`` 写进绑定节点、把音色描述写进
音色输入、把语种写进语种输入，然后从 ``SaveAudio`` 一类产物节点取回音频文件。

音色在 ArcReel 里是一个目录 id；这条 workflow 收的是自然语言音色描述，故 backend 内置一组
预设把 id 映射成描述。项目里保存的是预设 id，换模型不会把整段中文描述写进配音设置。
"""

from __future__ import annotations

import asyncio
import logging
import os
from collections.abc import Mapping
from copy import deepcopy
from pathlib import Path
from typing import Any

from arcreel_market_core.comfyui.bindings import targets_of
from lib.backends.artifact_download_guard import artifact_http_client
from lib.backends.audio_backends.base import (
    AudioCapability,
    AudioSynthesisRequest,
    AudioSynthesisResult,
    VoiceMode,
    VoiceOption,
)
from lib.backends.container_sniff import CONTAINER_HEAD_BYTES, sniff_container
from lib.custom_provider.comfyui.comfyui_execution import HTTP_TIMEOUT_SECONDS
from lib.custom_provider.comfyui.request_builder import BuiltWorkflow, workflow_sha256
from lib.infra.ffmpeg import FfmpegUnavailableError, ffmpeg_executable, local_file_input
from lib.infra.subprocess_deadline import SubprocessDeadlineExceeded, run_with_deadline

from .client import RunningHubClient
from .execution import RunningHubExecution
from .failures import TASK_FAILED, WORKFLOW_NOT_FOUND, RunningHubError
from .node_info import build_node_info_list

logger = logging.getLogger(__name__)

MEDIA_TYPE_AUDIO = "audio"

#: 一次语音合成的轮询上限；TTS 通常比视频短得多，但要给排队留余量。
AUDIO_POLL_TIMEOUT_SECONDS = 600

#: 预设音色 id → 写进 workflow 的音色描述。label 是 lib/i18n 的翻译 key，由路由层按请求语言渲染。
#:
#: 描述按 Qwen3-TTS VoiceDesign 官方示例的十二个维度组织：性别、音高、语速、音量、年龄、清晰度、
#: 流畅度、口音、质感、情绪、语调、性格。维度写全出片更稳定，缺项会让模型自行猜性别或音色。
_VOICE_INSTRUCTS: Mapping[str, str] = {
    "male-deep": (
        "男性，中年，音高低沉，语速偏慢，音量适中，吐字清晰，表达流畅，口音标准普通话，"
        "音色沙哑浑厚，情绪沉稳，语调平稳，性格内敛。"
    ),
    "female-soft": (
        "女性，青年，音高柔和，语速适中，音量适中，吐字清晰，表达流畅，口音标准普通话，"
        "音色温柔通透，情绪温柔，语调平稳，性格温和。"
    ),
    "male-bright": (
        "男性，青年，音高明亮，语速适中，音量适中，吐字清晰，表达流畅，口音标准普通话，"
        "音色清亮干净，情绪自然，语调平稳，性格外向。"
    ),
    "narrator": (
        "中性，中年，音高中等，语速适中，音量适中，吐字清晰，表达流畅，口音标准普通话，"
        "音色沉稳干净，情绪克制，语调平稳，性格冷静。"
    ),
}

VOICE_OPTIONS: tuple[VoiceOption, ...] = (
    VoiceOption(id="male-deep", label="voice_label_runninghub_male_deep"),
    VoiceOption(id="female-soft", label="voice_label_runninghub_female_soft"),
    VoiceOption(id="male-bright", label="voice_label_runninghub_male_bright"),
    VoiceOption(id="narrator", label="voice_label_runninghub_narrator"),
)

_DEFAULT_INSTRUCT = _VOICE_INSTRUCTS["narrator"]
_DEFAULT_LANGUAGE = "Chinese"

#: 转码为 WAV 的期限；一段几十秒的语音远用不到这么久。
_AUDIO_CONVERT_DEADLINE_SECONDS = 60.0


def _read_head(path: Path) -> bytes:
    with path.open("rb") as handle:
        return handle.read(CONTAINER_HEAD_BYTES)


async def _ensure_wav(output_path: Path) -> None:
    """把下载到的音频统一转成 WAV。

    ArcReel 的音频资源路径固定为 ``.wav``，配音链路随后按扩展名核对容器（``probe_audio_duration_seconds``）。
    工作流可能保存 FLAC / MP3（这条 Qwen3 TTS 工作流保存 FLAC），原样写进 ``.wav`` 路径会让
    「容器格式与扩展名不符」，试听样本、旁白与参考音频全部报解析失败。转换走随包 ffmpeg，
    先写同目录临时文件再原子替换，失败不留下半截产物。
    """
    head = await asyncio.to_thread(_read_head, output_path)
    if sniff_container(head) == "audio/wav":
        return
    converted = output_path.with_name(f"{output_path.name}.converting")
    try:
        result = await run_with_deadline(
            [
                ffmpeg_executable(),
                "-hide_banner",
                "-nostdin",
                "-nostats",
                "-y",
                *local_file_input(output_path),
                "-vn",
                "-acodec",
                "pcm_s16le",
                "-f",
                "wav",
                str(converted),
            ],
            deadline_seconds=_AUDIO_CONVERT_DEADLINE_SECONDS,
            capture_stderr=True,
            cleanup_paths=(converted,),
        )
    except SubprocessDeadlineExceeded:
        raise RunningHubError(TASK_FAILED, detail="audio conversion timed out") from None
    except (FfmpegUnavailableError, OSError) as exc:
        await asyncio.to_thread(converted.unlink, True)
        raise RunningHubError(TASK_FAILED, detail=f"audio conversion unavailable: {exc}") from exc
    if result.returncode != 0:
        await asyncio.to_thread(converted.unlink, True)
        raise RunningHubError(TASK_FAILED, detail="audio conversion failed")
    await asyncio.to_thread(os.replace, converted, output_path)


def _workflow_id_of(definition: Mapping[str, Any]) -> str:
    workflow_id = str(definition.get("workflow_id") or "").strip()
    if not workflow_id:
        raise RunningHubError(WORKFLOW_NOT_FOUND, detail="workflow_id missing from endpoint definition")
    return workflow_id


def _instance_type_of(definition: Mapping[str, Any]) -> str | None:
    value = str(definition.get("instance_type") or "").strip().lower()
    return value if value in {"default", "plus", "ultra"} else None


def instruct_for(voice: str) -> str:
    """把项目里的音色 id 转成 workflow 的音色描述。

    预设之外的取值按「它本身就是一段描述」处理：用户在项目设置里选了别的供应商的 voice 时，
    至少不会把音色悄悄换成默认值。
    """
    stripped = voice.strip()
    if not stripped:
        return _DEFAULT_INSTRUCT
    return _VOICE_INSTRUCTS.get(stripped, stripped)


def _write_binding(workflow: dict[str, Any], bindings: Mapping[str, Any], key: str, value: str) -> None:
    """把一个语义值写进该键的全部目标；节点或字段已不在图里时跳过。"""
    for target in targets_of(bindings.get(key)):
        node_id = str(target.get("node") or "")
        name = target.get("input")
        node = workflow.get(node_id)
        if not isinstance(node, dict) or not isinstance(name, str):
            continue
        inputs = node.get("inputs")
        if not isinstance(inputs, dict):
            inputs = {}
            node["inputs"] = inputs
        inputs[name] = value


def build_audio_workflow(
    definition: Mapping[str, Any],
    *,
    text: str,
    voice: str,
    language: str,
) -> BuiltWorkflow:
    """按音频端点定义与一次合成请求构造实发 workflow。"""
    bindings: Mapping[str, Any] = definition.get("bindings") or {}
    if not targets_of(bindings.get("text")):
        raise RunningHubError(TASK_FAILED, detail="audio endpoint has no text binding")
    workflow = deepcopy(dict(definition["workflow"]))
    _write_binding(workflow, bindings, "text", text)
    _write_binding(workflow, bindings, "voice", voice)
    _write_binding(workflow, bindings, "language", language)
    return BuiltWorkflow(workflow=workflow, workflow_sha256=workflow_sha256(workflow))


class RunningHubAudioBackend:
    """把一份 workflow 端点定义跑成一段语音。"""

    def __init__(
        self,
        *,
        provider_id: str,
        model: str,
        base_url: str,
        api_key: str,
        definition: Mapping[str, Any],
    ) -> None:
        self._provider = provider_id
        self._model = model
        self._definition = definition
        self._base_url = base_url
        self._api_key = api_key
        self._client = RunningHubClient(base_url=base_url, api_key=api_key)
        self._execution = RunningHubExecution(
            client=self._client,
            media_type=MEDIA_TYPE_AUDIO,
            definition=definition,
        )

    @property
    def name(self) -> str:
        return self._provider

    @property
    def model(self) -> str:
        return self._model

    @property
    def capabilities(self) -> set[AudioCapability]:
        return {AudioCapability.TEXT_TO_SPEECH}

    @property
    def voice_mode(self) -> VoiceMode:
        """这条 workflow 的音色输入是自然语言描述，角色声音风格可以直接当音色用。"""
        return VoiceMode.DESCRIPTION

    def list_voices(self) -> list[VoiceOption]:
        return list(VOICE_OPTIONS)

    async def synthesize(self, request: AudioSynthesisRequest) -> AudioSynthesisResult:
        built = build_audio_workflow(
            self._definition,
            text=request.text,
            voice=instruct_for(request.voice),
            language=request.language_type.strip() or _DEFAULT_LANGUAGE,
        )
        async with artifact_http_client(timeout=HTTP_TIMEOUT_SECONDS, follow_redirects=True) as http:
            task_id = await self._client.create_task(
                http,
                workflow_id=_workflow_id_of(self._definition),
                node_info_list=build_node_info_list(self._definition, built),
                workflow=built.workflow,
                instance_type=_instance_type_of(self._definition),
            )
            await self._execution.fetch_artifact(
                http,
                task_id,
                output_path=request.output_path,
                poll_timeout_seconds=AUDIO_POLL_TIMEOUT_SECONDS,
            )
        await _ensure_wav(request.output_path)
        logger.info(
            "RunningHub 语音合成完成: provider=%s model=%s task=%s chars=%d",
            self._provider,
            self._model,
            task_id,
            len(request.text),
        )
        return AudioSynthesisResult(
            provider=self._provider,
            model=self._model,
            characters=len(request.text),
            output_path=Path(request.output_path),
        )
