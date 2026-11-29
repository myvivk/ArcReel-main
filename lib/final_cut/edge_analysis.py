"""Cached local boundary measurements; only silent black edges are trim candidates."""

from __future__ import annotations

import asyncio
import math
import re
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

from lib.infra.async_thread import run_sync_transaction
from lib.infra.ffmpeg import ffmpeg_executable, local_file_input
from lib.infra.json_io import atomic_write_json, load_json_or_none
from lib.infra.media_probe import probe_media
from lib.infra.subprocess_deadline import run_with_deadline

SCHEMA = 2
AUDIO_GUARD_SECONDS = 0.12
_BLACK = re.compile(r"black_start:([\d.]+)\s+black_end:([\d.]+)")
_SILENCE = re.compile(r"silence_(start|end):\s*(-?[\d.]+)")


class Span(BaseModel):
    model_config = ConfigDict(frozen=True)
    start: float = Field(ge=0, allow_inf_nan=False)
    end: float = Field(ge=0, allow_inf_nan=False)

    @model_validator(mode="after")
    def ordered(self) -> Span:
        if self.end < self.start:
            raise ValueError("Boundary interval ends before it starts")
        return self


class EdgeAnalysis(BaseModel):
    model_config = ConfigDict(frozen=True)
    duration: float = Field(gt=0, allow_inf_nan=False)
    has_audio: bool
    black: tuple[Span, ...] = ()
    silence: tuple[Span, ...] = ()

    def safe_range(self) -> tuple[float, float]:
        """Keep an audio guard and snap inwards to the 30 fps output grid."""
        start, end = 0.0, self.duration
        for span in self.black:
            if span.start <= 0.001:
                start = max(start, span.end)
            if span.end >= self.duration - 0.04:
                end = min(end, span.start)
        start = math.ceil(start * 30) / 30
        end = min(self.duration, math.floor(end * 30) / 30) if end < self.duration else self.duration
        if self.has_audio:
            leading = next((span.end for span in self.silence if span.start <= 0.001), 0.0)
            trailing = next(
                (span.start for span in reversed(self.silence) if span.end >= self.duration - 0.04), self.duration
            )
            if start > max(0.0, leading - AUDIO_GUARD_SECONDS):
                start = 0.0
            if end < min(self.duration, trailing + AUDIO_GUARD_SECONDS):
                end = self.duration
        if end - start < 0.5:
            return 0.0, self.duration
        return round(start, 3), round(end, 3)


def _read_cache(path: Path, fingerprint: list[int], require_edges: bool) -> EdgeAnalysis | None:
    data = load_json_or_none(path)
    if not isinstance(data, dict) or data.get("schema") != SCHEMA or data.get("fingerprint") != fingerprint:
        return None
    if require_edges and data.get("edges_measured") is not True:
        return None
    try:
        return EdgeAnalysis.model_validate(data.get("analysis"))
    except ValidationError:
        return None


def _save_cache(path: Path, data: dict[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    atomic_write_json(path, data)


async def analyze_edges(video: Path, cache_file: Path, *, detect_edges: bool = True) -> tuple[EdgeAnalysis, bool]:
    stat = await asyncio.to_thread(video.stat)
    fingerprint = [stat.st_size, stat.st_mtime_ns]
    cached = await asyncio.to_thread(_read_cache, cache_file, fingerprint, detect_edges)
    if cached is not None:
        return cached, True
    probe = await probe_media(video)
    stream = probe.first_stream("video")
    if stream is None or not stream.duration_seconds:
        raise ValueError("Video has no measurable picture stream")
    duration = stream.duration_seconds
    has_audio = probe.first_stream("audio") is not None
    if not detect_edges:
        analysis = EdgeAnalysis(duration=duration, has_audio=has_audio)
        await run_sync_transaction(
            _save_cache,
            cache_file,
            {
                "schema": SCHEMA,
                "fingerprint": fingerprint,
                "edges_measured": False,
                "analysis": analysis.model_dump(mode="json"),
            },
        )
        return analysis, False
    args = [
        ffmpeg_executable(),
        "-hide_banner",
        "-nostdin",
        "-nostats",
        "-threads",
        "2",
        *local_file_input(video),
        "-map",
        "0:v:0",
        "-vf",
        "blackdetect=d=0.08:pix_th=0.04:pic_th=0.995",
    ]
    if has_audio:
        args += ["-map", "0:a:0", "-af", "silencedetect=noise=-50dB:d=0.08"]
    else:
        args += ["-an"]
    args += ["-f", "null", "-"]
    result = await run_with_deadline(args, deadline_seconds=max(60.0, duration * 8), capture_stderr=True)
    if result.returncode:
        raise ValueError("Boundary measurement could not decode the video")
    log = result.stderr.decode("utf-8", errors="replace")
    black = tuple(Span(start=max(0.0, float(a)), end=min(duration, float(b))) for a, b in _BLACK.findall(log))
    silence: list[Span] = []
    opened: float | None = None
    for kind, value in _SILENCE.findall(log):
        time = max(0.0, min(duration, float(value)))
        if kind == "start":
            opened = time
        elif opened is not None:
            silence.append(Span(start=opened, end=time))
            opened = None
    if opened is not None:
        silence.append(Span(start=opened, end=duration))
    analysis = EdgeAnalysis(duration=duration, has_audio=has_audio, black=black, silence=tuple(silence))
    await run_sync_transaction(
        _save_cache,
        cache_file,
        {
            "schema": SCHEMA,
            "edges_measured": True,
            "fingerprint": fingerprint,
            "analysis": analysis.model_dump(mode="json"),
        },
    )
    return analysis, False
