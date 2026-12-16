# 09 · qqbot 与 yuanbao 深读：两个重型平台适配器的内功

## 一、角色定位

`gateway/platforms/` 里多数适配器是几百行的薄层，qqbot 与 yuanbao 是两个例外：**qqbot 包 8 模块共 4762 行**（adapter.py 3186 + chunked_upload 602 + keyboards 473 + onboard 220 + 其余四件 281），**yuanbao 一族 6728 行**（yuanbao.py 4874 + yuanbao_proto.py 1209 + yuanbao_media.py 645）。前者是"全功能官方 API 客户端"——WebSocket 网关、五类消息、语音 STT 转码、按钮键盘、审批交互一样不缺；后者是"洋葱管线架构样板"——18 个中间件的 inbound pipeline 加 5 个策略模式 media handler。本篇带出 feishu_comment 的"评论子系统分离"形态作对照。三者代表大适配器演化的三条路线：**横向铺方法、纵向切管线、旁路拆子系统**。

## 二、内部结构

### 2.1 QQAdapter：85 个方法的巨类

`gateway/platforms/qqbot/adapter.py:155` 的 `class QQAdapter(BasePlatformAdapter)` 是全仓最大平台类（现场口径：4 空格缩进 def 共 86 个，其中 1 个属于 L78 `QQCloseError.__init__`，本体 85 方法）。核心是 WebSocket 协议状态机：`connect`（L277）拿 gateway URL（`_get_gateway_url` L418）→ `_open_ws`（L444）→ `_listen_loop`（L475）读帧 → `_dispatch_payload`（L797）按 op 码分发。

op 码语义（L797-880）：**op 10 Hello** 按 80% 间隔发心跳（L811-812），随后有 session 就 `_send_resume`（L751）、没有就 `_send_identify`（L714）；**op 0 Dispatch** 路由五种消息事件（C2C/GROUP_AT/DIRECT/GUILD/GUILD_AT_MESSAGE_CREATE，L833-839）加 INTERACTION_CREATE（L840）与 READY/RESUMED；**op 7** 服务器要求重连——主动关 WS 让外层带 Resume 重连（L852-860）；**op 9** Invalid Session 按 `d` 真假区分可否恢复（L863-877）。

消息处理四分发：`_handle_c2c_message`（L1195）/`_handle_group_message`（L1290）/`_handle_guild_message`（L1355）/`_handle_dm_message`（L1430），共享 `_process_quoted_context`（L1504）与 `_process_attachments`（L1631）。语音链是最深纵切面：`_stt_voice_attachment`（L1822）→ `_looks_like_silk`（L2017，QQ 私有 SILK 编码探测）→ `_convert_silk_to_wav`/`_convert_raw_to_wav`/`_convert_ffmpeg_to_wav` 三路转码（L2021/L2075/L2094）→ `_call_stt`（L2195）。发送侧 `send`（L2420）统一入口，`_send_chunk`（L2453）分片，媒体走 `_send_media`（L2830）+ `_upload_local_file`（L2956），另有审批/键盘交互线（`send_with_keyboard` L2565、`send_approval_request` L2614、`_on_interaction` L958）配套 keyboards.py 的 473 行按钮构造器。

### 2.2 yuanbao：18 环洋葱管线

`gateway/platforms/yuanbao.py:971` 起把 inbound 处理拆成三层。**引擎层** `InboundPipeline`（L971）是洋葱模型——docstring 自认移植自 OpenClaw 的 MessagePipeline（`extensions/yuanbao/src/business/pipeline/engine.ts`，L973-974）：`execute`（L1044）用闭包 `next_fn` 串起 `(name, handler, when_fn)` 三元组（L984），支持 `use/use_before/use_after/remove` 动态组装（L998-1033）与 `when` 条件守卫（L1051-1053）。**中间件层** 18 个类全部继承 `InboundMiddleware` ABC（L944），装配在 `InboundPipelineBuilder._DEFAULT_MIDDLEWARES`（L2708-2727）：

Decode（L1065，protobuf 解包）→ ExtractFields（L1225）→ RecallGuard（L1254）→ Dedup（L1242）→ SkipSelf（L1463，防自环）→ ChatRouting（L1482）→ AccessGuard（L1544）→ AutoSetHome（L1569）→ ExtractContent（L1614）→ PlaceholderFilter（L1861）→ OwnerCommand（L1886）→ BuildSource（L1983）→ GroupAtGuard（L2001）→ GroupAttribution（L2117）→ ClassifyMessageType（L2148）→ QuoteContext（L2175）→ MediaResolve（L2228）→ Dispatch（L2501，构造 MessageEvent 交 AI handler）。

可变上下文是 `InboundContext`（L887）。连接层 `ConnectionManager`（L2729）管 WS 生命周期、AUTH_BIND 握手、心跳、指数退避重连，以及**分段消息聚合缓冲**（`_inbound_buffer` L2749-2750，同一 key 多帧攒齐再进管线）。媒体入站核心在 MediaResolveMiddleware 的 `_fetch_resource_url`（L2240）：把 `resourceId` 换成可下载 URL，调 `/api/resource/v1/download` 带 `X-ID`/`X-Token`/`X-Source` 三头（L2251-2255），401 时经 `SignManager.force_refresh` 换 token 重试一次（L2265-2276）。占位符协议 `[image|ybres:abc123]` 由 L145-147 正则还原。

### 2.3 yuanbao 出站：5 个策略 handler

出站媒体不走 if-else 而走注册表：`MediaSendHandler` ABC（L3395）+ 五个实现——ImageUrlHandler（L3524）/ImageFileHandler（L3551）/FileUrlHandler（L3577）/DocumentHandler（L3603）/StickerHandler（L3626）。`_media_handlers` 字典装配（L4004-4010），`register_handler`（L4014）允许运行时替换。报文构造下沉到 `gateway/platforms/yuanbao_media.py:255`：`build_image_msg_body`（L555）/`build_file_msg_body`（L603）+ `_cos_sign`（L255，腾讯 COS 签名）+ `parse_image_size`（L121，PNG/JPEG/GIF/WebP 四格式字节级解析）。

### 2.4 feishu_comment：评论子系统分离形态

`gateway/platforms/feishu_comment.py:103`（1382 行）的 docstring（L1-24）写明拆分动机："Kept in a separate module so that the main feishu.py adapter does not grow further"。处理流七步：parse_drive_comment_event（L103）→ 加 OK reaction → 文档元数据与评论详情**并行拉取** → 按 `is_whole` 分支选时间线（`_select_local_timeline` L802 / `_select_whole_timeline` L833）→ 组 prompt（L884/L929）→ 建 AIAgent 挂 feishu_doc+feishu_drive 工具生成回复（`_run_comment_agent` L1047）→ 路由回帖，local 失败码 1069302 时回退 whole。配套 `feishu_comment_rules.py`（429 行）是独立三级权限解析器：exact doc > 通配 `*` > 顶层 > 代码默认，三字段各自独立回退（docstring L3-4）；mtime 缓存热重载（`_MtimeCache` L72），policy 仅 allowlist/pairing 两值（L39），配对存储独立文件（`PAIRING_FILE` L33）。主适配器仅一处委托（`gateway/platforms/feishu.py:2458`）。

## 三、外部连接

qqbot 依赖 `BasePlatformAdapter`（`gateway/platforms/base.py`）的平台契约；keyboards/onboard 子模块被 adapter 按需 import。yuanbao 的 DispatchMiddleware 终点是把 MessageEvent 交回 gateway 的 AI 处理链；yuanbao_proto.py 提供 WS 帧编解码；SignManager（L641）同时服务入站 resource 下载与出站 COS 上传。feishu_comment 消费 tools/feishu_doc_tool.py 与 tools/feishu_drive_tool.py，产出走 Feishu Drive v2 评论 API。

## 四、数据流

qqbot 一条群消息：WS 帧 → `_dispatch_payload` op 0 → `_on_message`（L914）→ `_handle_group_message` → 引用合并 → 语音转码（SILK→WAV→STT 文本）→ MessageEvent → AI 回合 → `send` 分片回发。yuanbao 一条消息：ConnectionManager 聚合多帧 → Pipeline 穿透 18 环（每环 `await next_fn()` 后可做后处理——洋葱"出栈"半程）→ Dispatch 产 MessageEvent → AI 回复 → 出站查 `_media_handlers` 表 → 构造 proto 报文 → COS 上传+WS 发送。feishu_comment 一条评论：webhook 事件 → 解析 → 并行拉详情 → 分支时间线 → 子 AIAgent → 回帖。

## 五、设计决策

1. **巨类 vs 管线的取舍**：QQAdapter 85 方法一类集中，review 面大；yuanbao 18 环管线把同等复杂度切成可单测的独立类（`middleware_names` 属性 L1037-1039 专为测试暴露顺序）。分野本质是**协议形状**：QQ 官方 API 事件正交，yuanbao 私有协议步骤多且需按需插拔。
2. **Resume 优先的连接策略**：Hello 后优先 Resume 保会话连续（L816-821），配合 `_is_duplicate`（L3176）双保险防重放。
3. **策略注册表优于条件分支**：yuanbao 出站 5 handler 与第 07 篇 provider registry 同构，新增媒体类型不动调度代码。
4. **分离即演进空间**：feishu_comment 连权限规则都拆成独立模块，429 行规则件可独立测试热载。

## 六、新人提示

- 读 qqbot 先看 `_dispatch_payload`（L797）的 op 码注释建立全景，再深入四分发或语音链。
- yuanbao 排查消息丢失先定位环：RecallGuard/Dedup 是最常见静默拦截点，Pipeline error 日志带中间件名（L1059）。
- 新增 yuanbao 中间件插进 `_DEFAULT_MIDDLEWARES`（L2708），顺序即语义——ExtractContent 之前拿到的是原始 proto 字段。
- feishu_comment 改权限只动 rules 模块，配置改完即热生效，无需重启 gateway。
- SILK 是 QQ 语音私有格式，`_looks_like_silk`（L2017）魔数判断失败会走 raw/ffmpeg 兜底，别删那两个分支。
