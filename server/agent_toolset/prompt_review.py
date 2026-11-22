"""提示词质量评测工具的声明。"""

from __future__ import annotations

from server.agent_toolset.declaration import READ_CHECK, ToolDeclaration
from server.tool_runtime import ReviewPromptRequest, review_prompt

REVIEW_PROMPT = ToolDeclaration(
    name="review_prompt",
    description=(
        "评测一条时间段式分镜提示词（image_prompt.scene）的生成质量，返回总分、八维明细、缺陷与修复方向。"
        "八维：结构、段落预算、动作密度、物理可行性、空间调度、资产绑定、首尾帧、画面可渲染性。"
        "两种输入：text 直接评测正文（必须同时给 duration_seconds）；script + item_id 从项目读取该分镜的提示词、"
        "时长、出场资产与上一条承接文本，省略的资产清单自动从项目补全。"
        "只读，不改写提示词、不写项目、不入队、不产生费用。"
        "典型用法：提示词写完后先评测；每段超过 2 个可见变化、复杂动作挤在一段、换场没写断点、"
        "末段停在行走中时，按 repair 逐条返修。FIX 改写由调用方按建议完成。"
    ),
    request_model=ReviewPromptRequest,
    migration=READ_CHECK,
    domain_key="prompt_review",
    handler=review_prompt,
)

PROMPT_REVIEW_TOOLS = (REVIEW_PROMPT,)

__all__ = ["PROMPT_REVIEW_TOOLS", "REVIEW_PROMPT"]
