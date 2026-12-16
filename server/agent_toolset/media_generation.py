"""媒体生成工具的声明。

生成类工具是长任务：ArcReel Agent 等到批次终态，拿到 ``generation_result`` 与 ``batch_id``；外部 Agent
立即拿到 ``generation_batch`` 句柄并轮询。两种值由同一组结果钩子投影，终态的 ``generation_result`` 与
批次终态查询附带的生成结果同形。
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any, overload

from pydantic import BaseModel

from server.agent_toolset.declaration import (
    BLOCKED,
    READ_CHECK,
    TEXT_OUTPUT_TRUNCATED_NOTE,
    ScopedHandler,
    ToolDeclaration,
)
from server.media_tools.assets import (
    GenerateAssetsRequest,
    ListPendingAssetsRequest,
    PrepareEpisodeAssetsRequest,
    generate_assets,
    list_pending_assets,
    prepare_episode_assets,
)
from server.media_tools.context import (
    GenerationToolValue,
    generation_is_error,
    generation_structured,
    generation_summary,
)
from server.media_tools.image_edits import EditImagesRequest, edit_images
from server.media_tools.narration_audio import GenerateNarrationAudioRequest, generate_narration_audio
from server.media_tools.shot_grids import (
    AuthorShotGridPromptRequest,
    ConfigureShotGridRequest,
    GenerateShotGridsRequest,
    UnconfirmShotGridRequest,
    author_shot_grid_prompt,
    configure_shot_grid,
    generate_shot_grids,
    unconfirm_shot_grid,
)
from server.media_tools.storyboards import GenerateStoryboardsRequest, generate_storyboards
from server.media_tools.videos import GenerateVideosRequest, generate_videos


@overload
def generation_tool[RequestT: BaseModel](
    *,
    name: str,
    description: str,
    request_model: type[RequestT],
    handler: ScopedHandler[RequestT, GenerationToolValue],
) -> ToolDeclaration[RequestT, GenerationToolValue]: ...


@overload
def generation_tool[RequestT: BaseModel, ResultT](
    *,
    name: str,
    description: str,
    request_model: type[RequestT],
    handler: ScopedHandler[RequestT, ResultT],
    summary: Callable[[ResultT], str | None],
    projection: Callable[[ResultT], dict[str, Any]],
    is_error: Callable[[ResultT], bool],
) -> ToolDeclaration[RequestT, ResultT]: ...


def generation_tool(
    *,
    name: str,
    description: str,
    request_model: type[BaseModel],
    handler: ScopedHandler[Any, Any],
    summary: Callable[[Any], str | None] = generation_summary,
    projection: Callable[[Any], dict[str, Any]] = generation_structured,
    is_error: Callable[[Any], bool] = generation_is_error,
) -> ToolDeclaration[Any, Any]:
    """生成类长任务的声明：入口阻断迁移失败的项目，结果缺省按生成结果钩子投影。

    成功值在生成结果之外还有别的形态（如宫格的规划预览）时，传入覆盖这一形态的三个钩子。
    """
    return ToolDeclaration(
        name=name,
        description=description,
        request_model=request_model,
        migration=BLOCKED,
        domain_key="generation_result",
        handler=handler,
        long_task=True,
        summary=summary,
        projection=projection,
        is_error=is_error,
    )


PREPARE_EPISODE_ASSETS = ToolDeclaration(
    name="prepare_episode_assets",
    description="服务端顺序完成本集身份登记与空描述准备，返回 ready、缺口和 pending_ids；不生图、不改源稿、不新增变体。ready 为真后确认图片批次。失败停止，不自行 patch_project 或重试。",
    request_model=PrepareEpisodeAssetsRequest,
    migration=BLOCKED,
    domain_key="asset_preparation",
    handler=prepare_episode_assets,
    long_task=True,
)

LIST_PENDING_ASSETS = ToolDeclaration(
    name="list_pending_assets",
    description=(
        "列出工厂项目中尚无资产图的角色、场景与道具（名称与描述摘要）；type 省略则汇总全部类型。按 episode_id 查询还返回本集完整已关联清单（含已有图）与显式清单未关联名称；缺图为空不代表关联完整。只读，无副作用。"
        "项目数据升级失败时返回 project_migration_failed problem；按其明细修复后调用 retry_project_migration。"
    ),
    request_model=ListPendingAssetsRequest,
    migration=READ_CHECK,
    domain_key="list_pending_assets",
    handler=list_pending_assets,
)

GENERATE_ASSETS = generation_tool(
    name="generate_assets",
    description=(
        "批量生成角色 / 场景 / 道具的资产图（付费生成，图片写入项目）。"
        "本集资产先调用 prepare_episode_assets。本工具只消费已登记描述生成图片，不登记、不补描述、不审图、不自动返修。"
        "多个类型的资产纳入同一批次；只补缺图时，已失效但可用的旧图会被复用，不会自动重生。"
        "缺少 description 的资产逐个记为 blocked。"
        "终态结果的 generation_result 按 requested / succeeded / failed / blocked 逐 ID 给出结局，"
        "ID 形如 character/张三，每个失败项带稳定 code 与下一步动作。"
    ),
    request_model=GenerateAssetsRequest,
    handler=generate_assets,
)

GENERATE_STORYBOARDS = generation_tool(
    name="generate_storyboards",
    description=(
        "为来源一致的工厂 AI 分镜生成独立视觉图（付费生成，图片写入项目 storyboards/）；只作人工审阅，不参与视频请求。"
        "只补缺图时，已失效但可用的旧图不会被自动重生。"
        "引用了未登记名称或所引用主体尚无资产图的分镜、缺少 image_prompt 的分镜逐个记为 blocked；"
        "生成失败的分镜另记录到 storyboards/generation_failures.json。"
        "终态结果的 generation_result 按 requested / succeeded / failed / blocked 逐 ID 给出结局，"
        "每个失败项带稳定 code 与下一步动作。"
    ),
    request_model=GenerateStoryboardsRequest,
    handler=generate_storyboards,
)

EDIT_IMAGES = generation_tool(
    name="edit_images",
    description=(
        "对已生成的资产图 / 分镜图做指令式局部编辑：保持原图大体不变，仅按指令修改不满意的部分"
        "（如换发色、去掉背景杂物、调整光线氛围），支持同类型批量下发（付费生成，编辑结果写入项目）。"
        "与「重新生成」的区别：编辑 = 保底图微调、不改变原 image_prompt，之后重新生成会按原 prompt 重画、"
        "作废本次编辑效果；重新生成 = 按原 prompt 整图重画，会推翻已满意的部分。"
        "用户只想改局部时用编辑；用户想推翻构图 / 内容重来、或原 image_prompt 本身要改时用重新生成。"
        "编辑必然走图生图（i2i）；当前项目图片供应商不支持 i2i 时每个 ID "
        "记为 blocked（image_capability_missing_i2i），不创建任何生成任务。"
        "编辑始终是显式选择（每条编辑自带指令），终态结果的 generation_result 按 "
        "requested / succeeded / failed / blocked 逐 ID 给出结局。"
    ),
    request_model=EditImagesRequest,
    handler=edit_images,
)

GENERATE_NARRATION_AUDIO = generation_tool(
    name="generate_narration_audio",
    description=(
        "为工厂分镜中由 narrator 拥有发声内容的单元显式生成旁白配音（TTS；付费生成，音频写入项目 audio/）。"
        "只补缺配音时，已失效但可用的旧配音不会被自动重生。"
        "显式点名的单元若发声不属于叙述旁白、未通过发声准入或没有可合成的旁白文本，逐个记为 blocked。"
        "终态结果的 generation_result 按 requested / succeeded / failed / blocked 逐 ID 给出结局，"
        "每个失败项带稳定 code 与下一步动作。"
        "合成文本在 worker 开始时从最新剧本的规范 narrator utterances 读取，不依赖分镜图或视频。"
    ),
    request_model=GenerateNarrationAudioRequest,
    handler=generate_narration_audio,
)

AUTHOR_SHOT_GRID_PROMPT = ToolDeclaration(
    name="author_shot_grid_prompt",
    description=(
        "为单个分镜写参考素材的逐格镜头文本，不落盘、不入队（调用文本模型一次）。"
        "输入取自分镜的 image_prompt.scene、该分镜登记资产与项目画风；输出按「第N格（景别）：画面描述」"
        "逐行给出。"
        "该文本是 legacy 留证：参考素材出图只读 image_prompt.scene，不读逐格文本；"
        "要改画面请先改 image_prompt.scene，再出图。"
        "文本只在本次回执里：没有调用 configure_shot_grid 就不会改变任何记录，用户取消也不会留下半截状态。"
        + TEXT_OUTPUT_TRUNCATED_NOTE
    ),
    request_model=AuthorShotGridPromptRequest,
    migration=BLOCKED,
    domain_key="shot_grid_prompt",
    handler=author_shot_grid_prompt,
)

CONFIGURE_SHOT_GRID = ToolDeclaration(
    name="configure_shot_grid",
    description=(
        "配置单个分镜的参考素材宫格规格（2×2 / 2×3 / 3×3）与 legacy 逐格留证文本，不付费、不入队。"
        "只写配置记录，出图另调 generate_shot_grids；出图只读 image_prompt.scene，不读 prompt 字段。"
        "prompt 每格一行「第1格（景别）：画面描述」，格数必须等于 rows×cols；留空表示不写留证。"
        "要改画面内容，先改 image_prompt.scene（generate_episode_script / patch_episode_script），再出图。"
        "已确认的宫格锁定规格（换规格须先在分镜详情取消确认），生成中的宫格拒绝改写。"
        "配置写在当前这一镜的 ShotGrid 记录上，用户在分镜详情的「配置参考素材」弹窗里能看到同一份内容。"
    ),
    request_model=ConfigureShotGridRequest,
    migration=BLOCKED,
    domain_key="shot_grid",
    handler=configure_shot_grid,
)

UNCONFIRM_SHOT_GRID = ToolDeclaration(
    name="unconfirm_shot_grid",
    description=(
        "解除一个分镜参考素材（K 帧宫格）的确认与分镜绑定，不付费、不入队。"
        "已确认的宫格锁住规格、也挡住 generate_shot_grids 的重做入口；要按改动后的 "
        "image_prompt.scene 重新出图，必须先过这一步。"
        "解除后图片保留，可再次确认或重做；分镜上的 shot_grid 绑定会被摘掉，"
        "Video 侧因此不再认为这批素材可用，重新出图并确认之后才恢复。"
        "与用户在分镜详情点「取消确认」是同一个操作；替用户执行前先说明会让他们已确认的 K 帧失效。"
    ),
    request_model=UnconfirmShotGridRequest,
    migration=BLOCKED,
    domain_key="shot_grid",
    handler=unconfirm_shot_grid,
)

GENERATE_SHOT_GRIDS = generation_tool(
    name="generate_shot_grids",
    description=(
        "为工厂分镜生成参考素材 K 帧宫格（付费生成，宫格图写入项目 shot_grids/），不代替用户确认。"
        "按 ShotGrid 里已配置的单镜规格出图；画面来源是当前 image_prompt.scene，"
        "逐格 legacy 文本不参与出图；没有配置的分镜统一 2×2。"
        "只补缺：省略 shot_ids 时只选还没有可用参考素材的分镜。"
        "已确认参考素材的分镜不能在这里重做，须先在分镜详情取消确认。"
        "引用了未登记名称、所引用主体还没有资产图、或没有可用逐格文本的分镜逐个记为 blocked。"
        "生成完成后可在分镜详情逐镜确认 K 帧；已确认 K 帧随视频请求下发并优先占用参考图名额，"
        "视频准入要求 K 帧已确认且完整。"
        "终态结果的 generation_result 按 requested / succeeded / failed / blocked 逐 ID 给出结局，"
        "每个失败项带稳定 code 与下一步动作。"
    ),
    request_model=GenerateShotGridsRequest,
    handler=generate_shot_grids,
)

GENERATE_VIDEOS = generation_tool(
    name="generate_videos",
    description=(
        "为分镜图生视频或参考生视频项目生成视频片段（付费生成，视频写入项目）。"
        "已有可用成片（Manifest 认定 current / stale，或被选中的手动上传版本）默认复用。"
        "申请档位取剧本编排时长，与项目的旁白交付方式无关。"
        "整批准入：任一目标未通过准入（缺提示词、发声冲突、提示词待补、产物状态不可读等），"
        "或有目标需要用户确认跨档时长费用时，本次零任务入队、不产生批次，"
        "结果带 batch_admission 逐单元明细与 request_projections 请求投影；"
        "用户确认档位后把原目标集合一次性重发，不要按档位拆成多次调用。"
        "preview=true 只预检：走同一份准入但不入队、不产生批次，返回 video_quote 报价单"
        "（逐 unit 的 outcome 为 generate / reuse / blocked，附编排时长、申请档位、tier_changed、"
        "estimated_cost 与 problems，另有 estimated_total 与 confirmed_request_durations），"
        "报价与正式提交一致；需要用户先确认费用时先预检。"
        "视频固定走参考图生视频：下发角色、场景、道具资产图与本镜已确认 K 帧，不发首尾帧；"
        "K 帧优先占用模型参考图上限，资产图只用剩余名额并返回告警；K 帧缺失或未确认时拒绝。"
        "剧情由唯一动态分镜提示词驱动。"
        "用户确认后正式提交时原样带上报价单的 confirmed_request_durations，"
        "就不会再返回档位确认；两次调用之间档位变了，仍会要求重新确认。"
        "终态结果的 generation_result 按 requested / succeeded / failed / blocked 逐 ID 给出结局，"
        "每个失败项带稳定 code 与下一步动作。"
    ),
    request_model=GenerateVideosRequest,
    handler=generate_videos,
)

MEDIA_GENERATION_TOOLS = (
    PREPARE_EPISODE_ASSETS,
    LIST_PENDING_ASSETS,
    GENERATE_ASSETS,
    GENERATE_STORYBOARDS,
    AUTHOR_SHOT_GRID_PROMPT,
    CONFIGURE_SHOT_GRID,
    UNCONFIRM_SHOT_GRID,
    GENERATE_SHOT_GRIDS,
    EDIT_IMAGES,
    GENERATE_NARRATION_AUDIO,
    GENERATE_VIDEOS,
)

__all__ = ["MEDIA_GENERATION_TOOLS", "generation_tool"]
