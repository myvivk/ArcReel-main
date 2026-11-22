"""Per-shot multi-frame grid planning records."""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import UTC, datetime

#: 宫格默认规格（ADR 0098 D-D / 0099 D-1）：旧记录缺省按 2×2 读，新建记录同样默认 2×2。
DEFAULT_ROWS = 2
DEFAULT_COLS = 2


@dataclass
class ShotGridCell:
    index: int
    prompt: str = ""
    time_ratio: float = 0.0
    continuity_notes: str = ""
    image_path: str | None = None
    confirmed: bool = False

    def to_dict(self) -> dict:
        return {
            "index": self.index,
            "prompt": self.prompt,
            "time_ratio": self.time_ratio,
            "continuity_notes": self.continuity_notes,
            "image_path": self.image_path,
            "confirmed": self.confirmed,
        }

    @classmethod
    def from_dict(cls, data: dict) -> ShotGridCell:
        return cls(
            index=int(data["index"]),
            prompt=str(data.get("prompt", "")),
            time_ratio=float(data.get("time_ratio", 0.0)),
            continuity_notes=str(data.get("continuity_notes", "")),
            image_path=data.get("image_path"),
            confirmed=bool(data.get("confirmed", False)),
        )


@dataclass
class ShotGrid:
    """一个分镜的参考素材宫格记录。

    画面来源是当前分镜提示词；prompt 保留历史兼容，生成不读取它。
    scene_revision 是生成时分镜提示词的指纹，用于检查后续变更。
    """

    id: str
    episode: int
    script_file: str
    shot_id: str
    rows: int
    cols: int
    cells: list[ShotGridCell] = field(default_factory=list)
    prompt: str = ""
    scene_revision: str | None = None
    composite_path: str | None = None
    status: str = "draft"
    created_at: str = field(default_factory=lambda: datetime.now(UTC).isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now(UTC).isoformat())
    error_message: str | None = None
    task_id: str | None = None
    image_basis: dict[str, object] | None = None
    #: 生图时冻结的项目画布比例（16:9 或 9:16），供确认切分按该比例 center-crop 对齐单格。
    video_aspect_ratio: str | None = None
    #: 出图时解析出的目标视频模型 ``provider/model``；参考图名额与帧语义随它变化，
    #: 切换模型后据此判断这份 K 帧是否仍按当前模型生成。
    video_backend: str | None = None
    #: 出图时实际使用的参考素材写作 skill 相对路径；切换模型后据此判断规则是否已变。
    reference_skill: str | None = None
    confirmed_at: str | None = None

    @property
    def cell_paths(self) -> tuple[str, ...]:
        """确认后按阅读顺序派生路径，避免与 cells 维护两份列表。"""
        return tuple(cell.image_path for cell in self.cells if cell.image_path)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "episode": self.episode,
            "script_file": self.script_file,
            "shot_id": self.shot_id,
            "rows": self.rows,
            "cols": self.cols,
            "cells": [cell.to_dict() for cell in self.cells],
            "cell_paths": list(self.cell_paths),
            "prompt": self.prompt,
            "scene_revision": self.scene_revision,
            "composite_path": self.composite_path,
            "status": self.status,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "error_message": self.error_message,
            "task_id": self.task_id,
            "image_basis": self.image_basis,
            "video_aspect_ratio": self.video_aspect_ratio,
            "video_backend": self.video_backend,
            "reference_skill": self.reference_skill,
            "confirmed_at": self.confirmed_at,
        }

    @classmethod
    def from_dict(cls, data: dict) -> ShotGrid:
        return cls(
            id=str(data["id"]),
            episode=int(data["episode"]),
            script_file=str(data["script_file"]),
            shot_id=str(data["shot_id"]),
            rows=int(data.get("rows", DEFAULT_ROWS)),
            cols=int(data.get("cols", DEFAULT_COLS)),
            cells=[ShotGridCell.from_dict(cell) for cell in data.get("cells", [])],
            prompt=str(data.get("prompt", "")),
            scene_revision=data.get("scene_revision"),
            composite_path=data.get("composite_path"),
            status=str(data.get("status", "draft")),
            created_at=str(data.get("created_at", datetime.now(UTC).isoformat())),
            updated_at=str(data.get("updated_at", datetime.now(UTC).isoformat())),
            error_message=data.get("error_message"),
            task_id=data.get("task_id"),
            image_basis=data.get("image_basis"),
            video_aspect_ratio=data.get("video_aspect_ratio"),
            video_backend=data.get("video_backend"),
            reference_skill=data.get("reference_skill"),
            confirmed_at=data.get("confirmed_at"),
        )

    @classmethod
    def create(
        cls,
        *,
        episode: int,
        script_file: str,
        shot_id: str,
        rows: int = DEFAULT_ROWS,
        cols: int = DEFAULT_COLS,
    ) -> ShotGrid:
        now = datetime.now(UTC).isoformat()
        return cls(
            id=f"shot_grid_{uuid.uuid4().hex[:12]}",
            episode=episode,
            script_file=script_file,
            shot_id=shot_id,
            rows=rows,
            cols=cols,
            cells=[ShotGridCell(index=index) for index in range(rows * cols)],
            created_at=now,
            updated_at=now,
        )
