"""The source handles consumed by a J-cut or L-cut, independent of the picture window."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class SourceAudioWindow:
    start_us: int
    source_in_us: int
    duration_us: int
    fade_in_us: int
    fade_out_us: int

    @property
    def end_us(self) -> int:
        return self.start_us + self.duration_us


def source_audio_window(
    *,
    picture_start_us: int,
    source_in_us: int,
    source_duration_us: int,
    media_duration_us: int,
    lead_us: int,
    tail_us: int,
    fade_in_us: int,
    fade_out_us: int,
) -> SourceAudioWindow:
    lead = min(lead_us, source_in_us, picture_start_us)
    source_end = min(media_duration_us, source_in_us + source_duration_us + tail_us)
    audio_in = source_in_us - lead
    duration = max(0, source_end - audio_in)
    fade_total = fade_in_us + fade_out_us
    if fade_total > duration:
        fade_in_us = duration * fade_in_us // fade_total
        fade_out_us = duration - fade_in_us
    return SourceAudioWindow(picture_start_us - lead, audio_in, duration, fade_in_us, fade_out_us)
