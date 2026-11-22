"""
OpenAI 共享工具模块

供 text_backends / image_backends / video_backends / providers 复用。

包含：
- OPENAI_RETRYABLE_ERRORS — 可重试错误类型
- create_openai_client — AsyncOpenAI 客户端工厂
- OPENAI_IMAGE_QUALITY_MAP — image_size 档位 → quality 映射，供 image_backends.openai 消费。
  尺寸不再用静态 (image_size, aspect_ratio) → "WxH" 表，改由 arcreel_market_core.aspect_size 按比例精确计算
  （比例优先、清晰度其次），见 docs/adr/0011。
"""

from __future__ import annotations

import logging

import httpx
from openai import AsyncOpenAI

from lib.config.url_utils import OFFICIAL_OPENAI_BASE_URL

logger = logging.getLogger(__name__)

OPENAI_RETRYABLE_ERRORS: tuple[type[Exception], ...] = ()

OPENAI_IMAGE_QUALITY_MAP: dict[str, str] = {
    "512px": "low",
    "1K": "medium",
    "2K": "high",
    "4K": "high",
}

#: 默认请求超时。SDK 的缺省值是 600 秒——一次卡住的请求会把「重试」放大成数十分钟。
#: 连接 10 秒（连不上就立刻失败）、读 300 秒、写 30 秒、取连接 10 秒。
#:
#: 读超时取 300 秒是实测值：一次真实的一集剧本生成（7981 字提示词、输出 10716 tokens）
#: 耗时约 130 秒，不同供应商约 80–120 tokens/秒。留一倍余量到 300 秒，正常生成能跑完；
#: 真卡住的请求仍在 5 分钟内失败，而不是 SDK 缺省的 10 分钟。
DEFAULT_OPENAI_TIMEOUT = httpx.Timeout(connect=10.0, read=300.0, write=30.0, pool=10.0)

#: 明确不重试的异常。``APITimeoutError`` 的消息是 ``Request timed out.``，会被
#: ``RETRYABLE_STATUS_PATTERNS`` 的 ``timed out`` 抓成瞬态错误；只把它从
#: :data:`OPENAI_RETRYABLE_ERRORS` 里拿掉不足以生效，必须在模式匹配之前短路。
OPENAI_NON_RETRYABLE_ERRORS: tuple[type[Exception], ...] = ()

try:
    from openai import (
        APIConnectionError,
        APITimeoutError,
        InternalServerError,
        RateLimitError,
    )

    OPENAI_RETRYABLE_ERRORS = (
        APIConnectionError,
        InternalServerError,
        RateLimitError,
    )
    # 超时说明对端没有响应，再等一轮也不会变好：用 429 的处理方式重试一个已经失去连接的
    # 对端，只会把用户的等待放大成数倍。它必须落在 retryable 之外，且先于文本匹配判定。
    OPENAI_NON_RETRYABLE_ERRORS = (APITimeoutError,)
except ImportError:
    pass  # openai 是必装依赖，此分支仅作防御性保护；回退到空 tuple


def create_openai_client(
    *,
    api_key: str | None = None,
    base_url: str | None = None,
    max_retries: int | None = None,
    timeout: httpx.Timeout | float | None = None,
) -> AsyncOpenAI:
    """创建 AsyncOpenAI 客户端，统一处理 api_key、base_url 与超时。

    base_url 为空（None/空白）时显式回填官方端点：AsyncOpenAI 对空 base_url
    会回落读取 OPENAI_BASE_URL 环境变量，环境残留将静默覆盖 DB 配置。base_url
    的唯一来源是 DB，此处兜死显式值断掉该回落路径。

    超时默认取 :data:`DEFAULT_OPENAI_TIMEOUT`，不再落回 SDK 的 600 秒：那个缺省值让
    一次无响应的请求要等十分钟才失败，与上层的重试叠加后会把一次点击拖成半小时以上。
    """
    kwargs: dict = {
        "base_url": (base_url or "").strip() or OFFICIAL_OPENAI_BASE_URL,
        "timeout": DEFAULT_OPENAI_TIMEOUT if timeout is None else timeout,
    }
    if api_key:
        kwargs["api_key"] = api_key
    if max_retries is not None:
        kwargs["max_retries"] = max_retries
    return AsyncOpenAI(**kwargs)
