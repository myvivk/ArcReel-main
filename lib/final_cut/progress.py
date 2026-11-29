"""Execution facts reported by the renderer; percentages only describe measurable work."""

from collections.abc import Awaitable, Callable
from dataclasses import asdict, dataclass
from typing import Literal

RenderStage = Literal[
    "prepare",
    "seams",
    "analyze",
    "edit",
    "prepare_render",
    "inspect",
    "compose",
    "video",
    "audio",
    "mux",
    "verify",
    "publish",
]


@dataclass(frozen=True, slots=True)
class RenderProgress:
    stage: RenderStage
    workflow: str = "render"
    completed: int | None = None
    total: int | None = None
    unit_id: str | None = None
    active_units: tuple[str, ...] = ()
    segment: int | None = None
    segments: int | None = None
    processed_seconds: float | None = None
    duration_seconds: float | None = None

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


type RenderProgressReporter = Callable[[RenderProgress], Awaitable[None]]


async def report_progress(reporter: RenderProgressReporter | None, progress: RenderProgress) -> None:
    if reporter is not None:
        await reporter(progress)
