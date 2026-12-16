# 07 · 消息平台适配层：gateway/platforms 与 plugins/platforms

## 角色定位

这是 Hermes "个人助理活在聊天软件里" 战略的落地面。Hermes 的核心循环（agent、模型、工具）与"用户从哪个 IM 发来消息"完全解耦——`gateway/platforms/` 就是这层解耦的接缝：把 18 个核心平台 + 10 个插件平台的异构消息协议（长轮询、WebSocket、Webhook 回调、Matrix 加密流、电子邮件、乃至腾讯元宝的私有 protobuf）统一折叠成一个内部 `MessageEvent`，再由网关调度交给 agent；反向则把 agent 的回复按各平台的发送语义（打字指示、媒体上传、话题回复、24 小时客服窗口）分发出去。

图谱第 8 层"消息网关与平台适配"收录了这片区域，因体量过大（仅 platforms 目录就有 54897 行）分两波批次（15+10）完成分析。它是全仓平台密度最高的目录：Telegram（6096 行）、Feishu（5213 行）、Yuanbao（5057 行）三个巨物任何一个都超过很多中型项目全仓。

## 内部结构

### 基类 BasePlatformAdapter（base.py，4828 行）

`base.py:1785` 的 `BasePlatformAdapter(ABC)` 是一切的平台契约。它不是薄接口——4828 行里绝大部分是可复用的通用实现：媒体缓存（`CachedMedia`，base.py:1301）、消息类型与处理结果枚举（`MessageType` base.py:1390 / `ProcessingOutcome` base.py:1403）、入站消息的规范表示（`MessageEvent`，base.py:1412）、文本防抖（`TextDebounceState`，base.py:1498）、发送结果与瞬时回复标记（`SendResult` base.py:1541 / `EphemeralReply` base.py:1557——一个 `str` 子类，打上它即表示该回复不该进会话历史）。子类继承的是"带默认实现的骨架"，只覆写自己平台确实不同的部分。

### 核心 18 适配器（gateway/platforms/）

按接入形态分四类：

- **拉模式长轮询/轮询**：`TelegramAdapter`（telegram.py:336，6096 行全仓最大）；`EmailAdapter`（email.py:245）扫收件箱；`BlueBubblesAdapter`（bluebubbles.py:112）桥 iMessage。
- **推模式 Webhook**：`WebhookAdapter`（webhook.py:100）通用兜底；`DingTalkAdapter`（dingtalk.py:146）与 `MSGraphWebhookAdapter`（msgraph_webhook.py:45）。
- **持久连接**：`MatrixAdapter`（matrix.py:420，2985 行，自带 `_CryptoStateStore` matrix.py:393 端到端加密状态存储）；`SignalAdapter`（signal.py:174，配 signal_rate_limit.py 369 行限速器）；`SlackAdapter`（slack.py:303，3621 行）。
- **微信系三件套**（中文互联网特化，是这份代码库出身可见的部分）：`WeixinAdapter`（weixin.py:1138，个人微信，带 `ContextTokenStore` weixin.py:268 与 `TypingTicketCache` weixin.py:318 两个私有协议缓存）；企业微信**双模式**——`wecom.py:142` 的 `WeComAdapter` 走 **WebSocket 长连接**（`wss://openws.work.weixin.qq.com`，wecom.py:20，AI Bot 专用指令 `aibot_msg_callback` wecom.py:77），`wecom_callback.py:65` 的 `WecomCallbackAdapter` 走 **HTTP 加密回调**，加解密在 `wecom_crypto.py`（BizMsgCrypt 兼容的 AES-CBC + SHA1 签名，wecom_crypto.py:61）。同一平台两种接入姿势并存，因为企微 AI Bot（WebSocket）与自建应用（回调）是两套互不兼容的通道。QQ 官方机器人独立成包：`qqbot/adapter.py:154` 的 `QQAdapter`（3196 行），配 `chunked_upload.py`（602 行，富媒体分片上传）、`keyboards.py`（473 行，按钮消息）、`onboard.py`。

**FeishuAdapter 是全仓最大单体类**：`feishu.py:1409` 起 3471 行的类体（到 QR 扫码入站 section 前），前有 `FeishuAdapterSettings`（feishu.py:364）数据类。文件还带三个卫星模块——`feishu_comment.py`（1382 行，评论事件）、`feishu_comment_rules.py`（429 行，评论规则引擎）、`feishu_meeting_invite.py`（212 行，日历邀请）。

### 中间件管线：yuanbao 的 19 层洋葱

`yuanbao.py`（腾讯元宝，5057 行）展示了本目录最讲究的入站架构：`InboundMiddleware` 抽象基类（yuanbao.py:964）之下排布 19 个中间件，按序构成处理管线——`DecodeMiddleware`（yuanbao.py:1085，protobuf 解码）→ `ExtractFieldsMiddleware`（1245）→ `DedupMiddleware`（1262）→ `RecallGuardMiddleware`（1274，撤回检测）→ `SkipSelfMiddleware`（1483，防自回环）→ `ChatRoutingMiddleware`（1502）→ `AccessGuardMiddleware`（1564）→ `AutoSetHomeMiddleware`（1589）→ `ExtractContentMiddleware`（1634）→ `PlaceholderFilterMiddleware`（1881）→ `OwnerCommandMiddleware`（1906）→ `BuildSourceMiddleware`（2003）→ `GroupAtGuardMiddleware`（2021）→ `GroupAttributionMiddleware`（2137）→ `ClassifyMessageTypeMiddleware`（2168）→ `QuoteContextMiddleware`（2195）→ `MediaResolveMiddleware`（2269）→ `PatchAnchorsMiddleware`（2725）→ `DispatchMiddleware`（2773，终点分发）。基类同时接受 OOP 实例与裸 `(name, handler)` 元组（yuanbao.py:999-1011 的归一化逻辑）。`YuanbaoAdapter` 本体在 yuanbao.py:4680，另有 `yuanbao_proto.py`（1209 行私有协议）、`yuanbao_media.py`（645 行）、`yuanbao_sticker.py`（558 行表情包）。

### 插件 10 平台（plugins/platforms/）

`ADDING_A_PLATFORM.md`（374 行）明示双轨制：社区/第三方平台**不改核心代码**，放进 `~/.hermes/plugins/` 或内置的 `plugins/platforms/`，用 `plugin.yaml` + `adapter.py` 注册。内置插件平台 10 个：`DiscordAdapter`（discord/adapter.py:560）、`TeamsAdapter`（teams/adapter.py:622）、`LineAdapter`（line/adapter.py:638）、`GoogleChatAdapter`（google_chat/adapter.py:429）、`MattermostAdapter`（mattermost/adapter.py:71）、`IRCAdapter`（irc/adapter.py:95）、`SimplexAdapter`（simplex/adapter.py:137）、`NtfyAdapter`（ntfy/adapter.py:152）、`HomeAssistantAdapter`（homeassistant/adapter.py:51）、`PhotonAdapter`（photon/adapter.py:158）。插件钩子覆盖了边缘需求：`env_enablement_fn`/`apply_yaml_config_fn` 让平台自带 YAML schema 而不膨胀核心 `gateway/config.py`；`cron_deliver_env_var` + `standalone_sender_fn` 解决 cron 任务在网关进程外投递时 "No live adapter" 的死路。

### 横向支撑件

`api_server.py`（4316 行）的 `APIServerAdapter`（api_server.py:728）把"平台"概念泛化到 HTTP API——外部程序也能当消息源，配 `ResponseStore`（api_server.py:365，异步响应仓库）与 `_IdempotencyCache`（api_server.py:619）。`helpers.py` 的三件套是全目录共享的去重/聚合/话题追踪：`MessageDeduplicator`（helpers.py:27）、`TextBatchAggregator`（helpers.py:81）、`ThreadParticipationTracker`（helpers.py:201）。`telegram_network.py:52` 的 `TelegramFallbackTransport(httpx.AsyncBaseTransport)` 是罕见的传输层定制——TG 在部分地区需要代理降级链。`_http_client_limits.py`（84 行）集中管各平台的 HTTP 客户端超时/连接上限。

## 外部连接

- **上游消费**：所有中间产物汇成 `MessageEvent`（base.py:1412）交网关调度器，进而触发 agent 核心循环；回复经 `SendResult` 语义回投。
- **配置**：`gateway/config.py` 的共享键循环 + 各平台 `extra` 字典；插件用 `apply_yaml_config_fn` 自治。
- **媒体工具链**：base.py 顶部 `_AUDIO_EXTS`/`_TELEGRAM_AUDIO_ATTACHMENT_EXTS` 注释明说与 `tools/send_message_tool.py`、`cron/scheduler.py` 的 `should_send_media_as_audio()` 三方保持同步——音频格式矩阵是跨模块契约。
- **cron 通道**：`cron_deliver_env_var` 机制把定时任务投递路由到各平台 `*_HOME_CHANNEL` 环境变量。
- **CLI**：`hermes gateway status` 读取 enablement 状态展示连接面板。

## 数据流

以一条微信消息为例：WeCom WebSocket 收到 `aibot_msg_callback` 帧（wecom.py:396 路由）→ 构造 `MessageEvent`（若走回调模式则先过 wecom_crypto.py 的 AES 解密+签名校验）→ `MessageDeduplicator` 去重 → `TextDebounceState` 合并连发 → 网关 dispatch 给 agent → agent 回复 → `SendResult` 携带平台元数据（如 Telegram 话题的 `thread_id`/`direct_messages_topic_id`，base.py:65 的 `_thread_metadata_for_source` 专门处理 TG DM-topic 的回退链）→ 打字指示由 `_keep_typing` 心跳维持（平台窗口特化，如 LINE 60 秒一次性 reply token 需 mid-flight 加气泡）→ 媒体走 `CachedMedia` 缓存避免重复上传。元宝路径则多一整条 19 层中间件管线，每层可短路（如 `GroupAtGuardMiddleware` 对群聊非 @ 消息直接吞掉）。

## 设计决策

1. **带默认实现的 ABC 而非纯接口**：BasePlatformAdapter 4828 行里子类只想换一两个钩子（如 `_keep_typing`），接口最小化会让每个平台重写上千行。代价是继承树深、行为藏在基类。
2. **双轨收录（核心 vs 插件）**：微信系/QQ/元宝这些需要深度协议逆向的进核心（它们需要跟进私有协议变更），标准协议平台进插件（Discord/Teams 全走官方 API）。判断标准是"是否需要核心仓维护者持续投入"。
3. **中间件只出现在 yuanbao**：19 层管线没有推广到其他平台——因为元宝是私有 protobuf + 群聊语义最复杂（撤回/表情/富媒体/归因），其他平台用基类钩子就够。这是"复杂度跟着需求走"而非架构洁癖。
4. **企微双 Adapter 并存**而非合一：WebSocket 模式（AI Bot）与回调模式（自建应用）鉴权、加密、生命周期完全异构，强行抽象成一个类会造出开关地狱。分成 `wecom.py`/`wecom_callback.py` 各自线性可读。
5. **`EphemeralReply(str)` 类型标记**：用最小成本（字符串子类）区分"进历史的回复"与"仅闪现的提示"，避免每个平台各自维护黑名单。
6. **`ProcessingOutcome` 枚举**（base.py:1403）让处理失败成为一等公民：平台侧可明确报告"忽略/稍后重试/永久失败"，网关据此做退避而非盲目重投。

## 新人提示

- 改平台行为先读 `ADDING_A_PLATFORM.md`（374 行）——它同时是插件作者指南与核心适配器作者的规则书（如 `super()._keep_typing()` 必须调用）。
- FeishuAdapter 3471 行不要按顺序读：先看 `FeishuAdapterSettings`（feishu.py:364）了解配置面，再按事件类型（消息/评论/会议）切进对应 method 岛。
- `wecom.py` 与 `wecom_callback.py` 是两个世界：调试前先确认用户配置的是哪种模式（`websocket_url` extra 键 wecom.py:158 vs `host/port/path` wecom_callback.py:69-71）。
- 去重逻辑分散在三处（helpers.py 的 Deduplicator、各 adapter 私有 `_seen` 字典、元宝 DedupMiddleware），新平台建议直接复用 helpers 而不是第四种实现。
- 音频格式矩阵改动必须同步三处（base.py 顶部注释是合同）：平台适配器、`tools/send_message_tool.py`、`cron/scheduler.py`。
- 测试本地起一个 `WebhookAdapter`（webhook.py:100）最省事——curl 即可模拟入站，不必配真实平台凭据。
