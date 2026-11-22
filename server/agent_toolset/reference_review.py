"""参考素材视觉评测工具的声明。"""

from __future__ import annotations

from server.agent_toolset.declaration import BLOCKED, ToolDeclaration
from server.media_tools.reference_review import (
    InspectReferenceMaterialsRequest,
    inspect_reference_materials,
    inspect_reference_materials_images,
    inspect_reference_materials_projection,
    inspect_reference_materials_summary,
)

INSPECT_REFERENCE_MATERIALS = ToolDeclaration(
    name="inspect_reference_materials",
    description=(
        "看一个分镜的参考素材（K 帧/宫格）：返回确定性评测（布局、技术质量、帧链、资产、接缝）"
        "与逐格图片，图片作为图片内容块附在结果后面。只读，不写项目、不入队、不产生生成费用。"
        "用来判断 K0→Kn 的身份、服装、道具、背景、光线、构图是否连续，每格是否单一瞬间，"
        "K0 是否接住上一镜末格，以及画面是否与对应时间段提示词一致。"
        "semantic 维度为未测项，需要你对照图片给出结论；不要把它当成已通过。"
        "没有宫格或图片无法解码时返回 reference_missing / 空图片列表。"
    ),
    request_model=InspectReferenceMaterialsRequest,
    migration=BLOCKED,
    domain_key="inspect_reference_materials",
    handler=inspect_reference_materials,
    summary=inspect_reference_materials_summary,
    projection=inspect_reference_materials_projection,
    images=inspect_reference_materials_images,
)

REFERENCE_REVIEW_TOOLS = (INSPECT_REFERENCE_MATERIALS,)

__all__ = ["INSPECT_REFERENCE_MATERIALS", "REFERENCE_REVIEW_TOOLS"]
