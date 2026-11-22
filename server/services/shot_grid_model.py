"""参考素材宫格的目标视频模型事实：模型选择、参考图预算与出图提示词块。

参考素材按目标视频模型的参考图口径出图：K 帧与资产图共享每请求的参考图名额，K 帧
是否被当作首帧/尾帧也由模型能力决定。这里把这两件事从视频请求事实里取出来，供弹窗
展示预算、入队前校验与宫格 prompt 注入同一个口径。
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from lib.generation.video_request_facts import VideoRequestFacts, VideoRequestFactsFailure
from lib.prompts.model_specs import parse_backend_ref, resolve_video_prompt_spec
from lib.script.storyboard_sequence import resolve_storyboard_video_asset_images
from server.services.tasks.video_caps import storyboard_request_facts


@dataclass(frozen=True, slots=True)
class ShotGridVideoModel:
    """一次参考素材生成对应的目标视频模型与参考图预算。"""

    provider_id: str
    model_id: str
    label: str
    max_reference_images: int | None
    first_frame: bool
    asset_count: int

    @property
    def backend(self) -> str:
        return f"{self.provider_id}/{self.model_id}"

    @property
    def max_cells(self) -> int | None:
        """K 帧优先使用参考图名额；资产图仅占剩余，未限制数量时返回 ``None``。"""

        if not self.max_reference_images:
            return None
        return self.max_reference_images

    def facts_text(self, cell_count: int) -> str:
        """注入宫格 prompt 的模型事实：只写该模型下参考素材怎么取景，不写写作规则。"""

        lines = [
            f"本次参考素材用于 {self.label}（{self.backend}），按该模型的参考图口径取景。",
            f"本镜资产图 {self.asset_count} 张，K 帧 {cell_count} 张；K 帧优先，资产图使用剩余名额。",
        ]
        if self.max_reference_images:
            selected_assets = min(self.asset_count, max(0, self.max_reference_images - cell_count))
            lines.append(
                f"该模型每请求最多 {self.max_reference_images} 张参考图；"
                f"视频请求保留 {cell_count} 张 K 帧，补充 {selected_assets} 张资产图，"
                f"其余 {self.asset_count - selected_assets} 张资产图不随视频请求下发。"
            )
        if not self.first_frame:
            lines.append("该模型把 K 帧当参考图，不当首帧或尾帧；逐格不要画成时间轴上的开始帧/结束帧。")
        return "\n".join(f"- {line}" for line in lines)


@dataclass(frozen=True, slots=True)
class ShotGridModelBudget:
    """预算解析结果：可用模型，或解析失败的问题码。"""

    model: ShotGridVideoModel | None = None
    problem: VideoRequestFactsFailure | None = None


def project_video_backend(project: dict[str, Any]) -> tuple[str, str]:
    """项目当前视频模型 ``(provider_id, model_id)``；与提示词编写、视频生成同一读取顺序。

    能力解析失败时仍要靠它选参考素材写作 skill，因此不依赖 ``VideoRequestFacts``。
    """

    for key in ("video_provider_r2v", "video_provider_i2v", "video_backend"):
        provider, model = parse_backend_ref(project.get(key))
        if provider and model:
            return provider, model
    return "", ""


def _model_label(provider_id: str, model_id: str) -> str:
    spec = resolve_video_prompt_spec(provider_id, model_id)
    label = str(getattr(spec, "label", "") or "")
    if not label or getattr(spec, "key", "") == "generic":
        return model_id
    return label


def _budget_from_facts(
    facts: VideoRequestFacts,
    *,
    project_path: Path,
    project: dict[str, Any],
    item: dict[str, Any],
) -> ShotGridVideoModel:
    assets = resolve_storyboard_video_asset_images(project_path=project_path, project=project, item=item)
    return ShotGridVideoModel(
        provider_id=facts.provider_id,
        model_id=facts.model_id,
        label=_model_label(facts.provider_id, facts.model_id),
        max_reference_images=facts.max_reference_images,
        first_frame=facts.first_frame,
        asset_count=len(assets),
    )


async def resolve_shot_grid_model_budget(
    *,
    project: dict[str, Any],
    project_path: Path,
    item: dict[str, Any],
) -> ShotGridModelBudget:
    """按项目当前视频模型解析参考图预算；模型不可用时返回问题码，不阻断通用出图。"""

    facts = await storyboard_request_facts(project)
    if isinstance(facts, VideoRequestFactsFailure):
        return ShotGridModelBudget(problem=facts)
    return ShotGridModelBudget(model=_budget_from_facts(facts, project_path=project_path, project=project, item=item))


def reference_budget_problem(model: ShotGridVideoModel, cell_count: int) -> str | None:
    """仅在 K 帧自身超过上限时阻断；资产图服从视频执行层的剩余名额裁剪。"""

    if not model.max_reference_images:
        return None
    if cell_count <= model.max_reference_images:
        return None
    return f"K 帧 {cell_count} 张，超过 {model.label} 的参考图上限 {model.max_reference_images} 张"


__all__ = [
    "ShotGridModelBudget",
    "ShotGridVideoModel",
    "project_video_backend",
    "reference_budget_problem",
    "resolve_shot_grid_model_budget",
]
