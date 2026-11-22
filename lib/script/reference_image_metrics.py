"""参考素材图片的确定性指标：尺寸、清晰度、曝光、感知哈希与颜色分布。

只用 Pillow + numpy，不下载模型权重。它回答“图能不能用、相邻格是不是同一画面、
接缝有没有明显断裂”；身份、服装、背景语义与提示词一致性仍需视觉模型或 Agent 检查。
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps, UnidentifiedImageError

_HASH_SIDE = 8
_HIST_BINS = 16
_MAX_ANALYSIS_SIDE = 256


@dataclass(frozen=True, slots=True)
class ImageMetrics:
    """一张参考图的确定性指标。``blur`` 是 Laplacian 方差，越高越清晰。"""

    width: int
    height: int
    aspect: float
    blur: float
    brightness: float
    contrast: float
    dhash: int
    histogram: tuple[float, ...]


def analyze_image(path: Path) -> ImageMetrics | None:
    """读取并计算指标；无法解码或尺寸非法时返回 ``None``。"""

    try:
        with Image.open(path) as source:
            image = ImageOps.exif_transpose(source).convert("RGB")
    except (OSError, UnidentifiedImageError, ValueError):
        return None
    width, height = image.size
    if width <= 0 or height <= 0:
        return None

    gray = image.convert("L")
    analysis = gray.copy()
    analysis.thumbnail((_MAX_ANALYSIS_SIDE, _MAX_ANALYSIS_SIDE))
    array = np.asarray(analysis, dtype=np.float32)
    if array.size == 0:
        return None
    laplacian = (
        -4 * array
        + np.roll(array, 1, axis=0)
        + np.roll(array, -1, axis=0)
        + np.roll(array, 1, axis=1)
        + np.roll(array, -1, axis=1)
    )
    blur = float(np.var(laplacian))
    brightness = float(np.mean(array))
    contrast = float(np.std(array))

    hash_image = gray.resize((_HASH_SIDE + 1, _HASH_SIDE), Image.Resampling.LANCZOS)
    hash_array = np.asarray(hash_image, dtype=np.int16)
    bits = (hash_array[:, 1:] > hash_array[:, :-1]).flatten()
    dhash = 0
    for bit in bits:
        dhash = (dhash << 1) | int(bit)

    color_sample = image.resize((64, 64), Image.Resampling.BILINEAR)
    color_array = np.asarray(color_sample, dtype=np.float32)
    histogram: list[float] = []
    for channel in range(3):
        counts, _ = np.histogram(color_array[:, :, channel], bins=_HIST_BINS, range=(0, 256))
        total = float(counts.sum())
        histogram.extend((counts / total).tolist() if total else [0.0] * _HIST_BINS)
    return ImageMetrics(
        width=width,
        height=height,
        aspect=width / height,
        blur=blur,
        brightness=brightness,
        contrast=contrast,
        dhash=dhash,
        histogram=tuple(histogram),
    )


def hamming_distance(left: ImageMetrics, right: ImageMetrics) -> int:
    return (left.dhash ^ right.dhash).bit_count()


def histogram_intersection(left: ImageMetrics, right: ImageMetrics) -> float:
    """三通道直方图交集，0–1；越高颜色分布越接近。"""

    return float(sum(min(a, b) for a, b in zip(left.histogram, right.histogram, strict=True)) / 3)


def visual_similarity(left: ImageMetrics, right: ImageMetrics) -> float:
    """感知哈希与颜色分布的加权相似度，0–1；1 表示几乎同一画面。"""

    hash_similarity = 1.0 - hamming_distance(left, right) / 64.0
    color_similarity = histogram_intersection(left, right)
    return 0.55 * hash_similarity + 0.45 * color_similarity
