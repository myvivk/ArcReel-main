"""Optional execution observation; no dependency on the Agent host or database."""

from __future__ import annotations

import asyncio
import json
import logging
import re
from collections.abc import Awaitable, Callable, Generator
from contextlib import asynccontextmanager, contextmanager
from contextvars import ContextVar
from dataclasses import dataclass, field
from datetime import UTC, datetime
from time import perf_counter
from typing import Any
from uuid import uuid4

logger = logging.getLogger(__name__)
_SECRET = re.compile(
    r"^(authorization|proxy.authorization|api[_-]?key|access[_-]?token|refresh[_-]?token|password|secret|cookie|set.cookie)$",
    re.I,
)


def safe_payload(value: Any) -> Any:
    if isinstance(value, type) and hasattr(value, "model_json_schema"):
        return safe_payload(value.model_json_schema())
    if isinstance(value, dict):
        if value.get("type") == "image" and "data" in value:
            value = {**value, "data": "[image binary omitted]"}
        return {str(k): "[redacted]" if _SECRET.match(str(k)) else safe_payload(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [safe_payload(item) for item in value]
    if isinstance(value, str):
        if value.lstrip().startswith(("{", "[")):
            try:
                return json.dumps(safe_payload(json.loads(value)), ensure_ascii=False)
            except (ValueError, RecursionError):
                pass
        return re.sub(r"(?i)Bearer\s+[A-Za-z0-9._~+/=-]+", "Bearer [redacted]", value)
    if value is None or isinstance(value, (bool, int, float)):
        return value
    return str(value)


@dataclass(frozen=True)
class RunTraceEvent:
    payload: dict[str, Any]


type TraceReporter = Callable[[RunTraceEvent], Awaitable[None]]


@dataclass
class _Observation:
    report: TraceReporter
    pending: list[dict[str, Any]] = field(default_factory=list)
    trace_id: str = field(default_factory=lambda: uuid4().hex)


_observation: ContextVar[_Observation | None] = ContextVar("run_trace_observation", default=None)
_parent: ContextVar[str | None] = ContextVar("run_trace_parent", default=None)


@contextmanager
def observe_calls(report: TraceReporter, *, trace_id: str | None = None) -> Generator[None]:
    token = _observation.set(_Observation(report, trace_id=trace_id or uuid4().hex))
    try:
        yield
    finally:
        _observation.reset(token)


async def _emit(payload: dict[str, Any]) -> None:
    observation = _observation.get()
    if observation is None:
        return
    try:
        await observation.report(RunTraceEvent(safe_payload(payload)))
    except Exception:
        logger.exception("Execution trace could not be recorded")


async def _flush() -> None:
    observation = _observation.get()
    if observation is not None:
        pending, observation.pending = observation.pending, []
        for payload in pending:
            await _emit(payload)


def record_skill_load(path: str, text: str) -> None:
    """Called only after a successful read; thread context propagates through to_thread."""
    observation = _observation.get()
    if observation is not None:
        observation.pending.append(
            {
                "id": uuid4().hex,
                "parent_id": _parent.get(),
                "kind": "skill",
                "name": path,
                "status": "completed",
                "timestamp": datetime.now(UTC).isoformat(),
                "input": {"path": path},
                "output": text,
            }
        )


@asynccontextmanager
async def trace_call(kind: str, name: str, inputs: Any, **metadata: Any):
    observation = _observation.get()
    if observation is None:
        yield {}
        return
    await _flush()
    span_id = uuid4().hex
    started = perf_counter()
    base = {
        "id": span_id,
        "span_id": span_id,
        "canonical_id": span_id,
        "trace_id": observation.trace_id,
        "parent_id": _parent.get(),
        "kind": kind,
        "name": name,
        "timestamp": datetime.now(UTC).isoformat(),
        "input": inputs,
        **metadata,
    }
    await _emit({**base, "status": "running"})
    token = _parent.set(span_id)
    result: dict[str, Any] = {"canonical_id": span_id}
    status = "completed"
    try:
        yield result
    except BaseException as exc:
        status = "cancelled" if isinstance(exc, asyncio.CancelledError) else "failed"
        result["error"] = f"{type(exc).__name__}: {exc}"
        result["error_type"] = type(exc).__name__
        result["http_status"] = getattr(exc, "status_code", None)
        causes = []
        cause: BaseException | None = exc
        while cause is not None and len(causes) < 8:
            causes.append(type(cause).__name__)
            cause = cause.__cause__ or cause.__context__
        result["error"] += " [cause_types=" + " -> ".join(causes) + "]"
        result["timed_out"] = isinstance(exc, TimeoutError) or any("timeout" in name.lower() for name in causes)
        raise
    finally:
        try:
            await _flush()
        finally:
            _parent.reset(token)
        await _emit(
            {
                **base,
                **result,
                "status": result.pop("status", status),
                "elapsed_ms": round((perf_counter() - started) * 1000),
            }
        )
