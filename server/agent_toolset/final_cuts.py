"""成片工具的声明：把剪辑时间线渲染成成片。"""

from __future__ import annotations

from server.agent_toolset.declaration import BLOCKED, ToolDeclaration
from server.media_tools.auto_edit import (
    AutoEditEpisodeRequest,
    auto_edit_episode,
    auto_edit_projection,
    auto_edit_summary,
)
from server.media_tools.final_cuts import (
    RenderFinalCutRequest,
    final_cut_projection,
    final_cut_summary,
    render_final_cut,
)

RENDER_FINAL_CUT = ToolDeclaration(
    name="render_final_cut",
    description=(
        "把一条剪辑时间线渲染成成片：在本机用随包 ffmpeg 渲染，不付费，登记为产物并给出下载链接。"
        "创作者要求出片、自动剪辑交付或一键成片时可调用。旁白版本（narration）与是否烧入字幕（burn_subtitles）决定成片的版本，"
        "各版本并存；带旁白版本把旁白配音混进整集音频，旁白越界照实渲染：重叠处同时响起，超出末尾的部分随成片截止。"
        "BGM 轨按片段混进整集音频，音量是上传时统一的响度乘以片段 volume，带淡入淡出。"
        "提交前按所选修订与版本检查，下列情况直接拒绝、不入队：有适用于该版本的 blocking 级 issue（如 video_missing，"
        "带旁白版本还有 narration_missing）返回 final_cut_blocked，params.issues 列出这些 issue；"
        "非 TTS 配音项目请求 with_narration 返回 "
        "final_cut_narration_unavailable；随包 ffmpeg 不可用返回 final_cut_ffmpeg_unavailable。"
        "省略 revision 时渲染提交时的最新修订：渲染期间剪辑时间线又被改动，或显式渲染旧修订，成片一出来就是 stale，"
        "仍可下载。每条剪辑时间线的每个版本只保留最新一份成片，再次渲染会覆盖它并把 version 加一。"
        "终态结果的 final_cut 带 revision、narration、subtitles、version、artifact_path、acceptance（expected_duration 为剪辑时间线时长，"
        "video_duration、audio_duration 为实测音视频流时长，单位秒）与 warnings（warning 级 issues），"
        "download_url 是下载链接。"
    ),
    request_model=RenderFinalCutRequest,
    migration=BLOCKED,
    domain_key="final_cut",
    handler=render_final_cut,
    long_task=True,
    summary=final_cut_summary,
    projection=final_cut_projection,
)

AUTO_EDIT_EPISODE = ToolDeclaration(
    name="auto_edit_episode",
    description=(
        "自动剪辑并交付一集成片。用户说自动剪一版、一键成片或提供分镜后要完整成片时调用。"
        "先读取脚本和源时间线，用 inspect_timeline_seams 分页查看全部接缝，提交绑定修订和视频版本的 seam_plan。"
        "复制源时间线后批量执行逐接缝切点、声音桥接与转场决定，保护原版；随后保守分析无声黑色首尾，保留对白、原顺序和已有截取，"
        "按需铺设所选现有配乐，随后直接渲染并提供下载。全过程一个后台任务，分析、剪辑和渲染进度实时展示。"
        "不生成新视频或配音，不修改脚本，不做独立质量评分或审查循环。"
        "seam_plan.decisions 按顺序覆盖所有相邻片段；keep 记录保留理由，不要求画面相似或默认叠化。"
        "近似构图下的位置跳变仍需单独判断，不能仅凭对白接得上就保留并宣称自然。"
        "可用 left_reframe/right_reframe 在实际镜头区间重新取景形成有依据的景别变化，保持全部原声和时长；不默认放大。"
        "含对白裁切须保留原声或有实际精确声音时序；图片和静音阈值不能证明没有对白。"
        "保守边缘处理阶段对含口播、旁白或已有截取的素材保留计划执行后的区间，不以静音阈值裁掉潜在轻声对白。不自动消除中段黑场、静态表演或人物状态差异；素材分析失败保留该段并在 auto_edit.notes 报告。"
        "内嵌调用等到成片，外部调用返回批次句柄；auto_edit 报告清理区间和缓存复用数量。"
    ),
    request_model=AutoEditEpisodeRequest,
    migration=BLOCKED,
    domain_key="final_cut",
    handler=auto_edit_episode,
    long_task=True,
    summary=auto_edit_summary,
    projection=auto_edit_projection,
)

FINAL_CUT_TOOLS = (RENDER_FINAL_CUT, AUTO_EDIT_EPISODE)

__all__ = ["FINAL_CUT_TOOLS", "RENDER_FINAL_CUT"]
