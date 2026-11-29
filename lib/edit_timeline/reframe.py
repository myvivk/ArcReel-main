"""Shared non-destructive reframing geometry and source interval intersection."""

from dataclasses import dataclass
from itertools import pairwise

from lib.edit_timeline.model import ClipReframe, EditClip


def effective_reframe(clip: EditClip, version: int | None) -> ClipReframe | None:
    return clip.reframe if clip.reframe is not None and clip.reframe.basis_version == version else None


@dataclass(frozen=True, slots=True)
class PicturePart:
    source_in_us: int
    duration_us: int
    reframe: ClipReframe | None


def picture_parts(source_in_us: int, duration_us: int, reframe: ClipReframe | None) -> tuple[PicturePart, ...]:
    end = source_in_us + duration_us
    cuts = (
        sorted({source_in_us, end, *(min(end, max(source_in_us, t)) for t in (reframe.in_us, reframe.out_us))})
        if reframe
        else [source_in_us, end]
    )
    return tuple(
        PicturePart(start, stop - start, reframe if reframe and reframe.in_us <= start < reframe.out_us else None)
        for start, stop in pairwise(cuts)
        if stop > start
    )


def crop_geometry(reframe: ClipReframe, width: int, height: int) -> tuple[int, int, int, int]:
    crop_width = max(2, int(width / reframe.zoom / 2) * 2)
    crop_height = max(2, int(height / reframe.zoom / 2) * 2)
    x = round((width - crop_width) * reframe.x / 2) * 2
    y = round((height - crop_height) * reframe.y / 2) * 2
    return crop_width, crop_height, x, y
