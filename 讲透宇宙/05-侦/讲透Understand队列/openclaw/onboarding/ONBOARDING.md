# openclaw 新人入门（ONBOARDING）

> 图谱基线：commit `f6126752`（2026-08-20），knowledge-graph.json 4646 节点 / 8293 边 / 16 层 / 15 步 tour，分析 967 个源文件（meta.json）。行号锚均已在源码核实。

## 1. 一页总览

openclaw 自我定位 "Multi-channel AI gateway with extensible messaging integrations"（package.json:4，版本 2026.8.1 见 package.json:3）。一句话：**把 agent 执行能力架在消息基础设施上**——各聊天渠道的入站消息经准入裁决与持久化队列进入网关，网关以 RPC 方法面驱动 agent 回合，回复以草稿流投递回渠道。

代码库双主线：

- **Gateway 主线**（`src/gateway/`）：WebSocket 网关，能力全部以 JSON-RPC 风格方法暴露，统一入口 `handleGatewayRequest`（src/gateway/server-methods.ts:581）；agent 回合执行内核在 `createAgentTurnService`（src/gateway/agent-turn/agent-turn-service.ts:95）。
- **Channels 主线**（`src/channels/`）：入站走"信封分类→五类门控准入→持久 ingress 队列"（src/channels/message-access/decision.ts:283、src/channels/message/ingress-queue.ts:545）；出站走 turn 投递与草稿流（src/channels/streaming.ts:472）。

两线在 `chat.send` 汇合。模型后端插件化（`extensions/anthropic/` 是 Claude CLI 提供方样本）；`packages/` 下 26 个 workspace 包独立演进协议与 SDK。规模感：src 下 .ts 约 1.46 万（含测试），图谱分析其中 967 个核心文件，测试占比极高（220 个节点路径含 test）。

## 2. 架构分层（16 层的层序逻辑）

16 层是从外到内、从消息到执行的纵贯线：

- **L1 入口与全局基础**（18 文件）：`src/entry.ts:1` 起，编译缓存与 respawn 引导（`enableOpenClawCompileCache` src/entry.compile-cache.ts:202；Node 版本区间检查 openclaw.mjs:15）；`--version` 快速路径（src/entry.version-fast-path.ts:5）。
- **L2 Anthropic 提供方扩展**（44 文件）：独立插件包，见第 5 节。
- **L3-L6 渠道四层**：L3 公共契约（注册门面 src/channels/registry.ts:10-14、ChatType 归一）；L4 账户与线程绑定（快照脱敏 src/channels/account-snapshot-fields.ts、DM 守卫）；L5 消息准入与流转（88 文件，最厚一层：信封、门控、ingress 队列、草稿流）；L6 渠道插件体系（134 文件：类型契约、configured-binding 编译、setup 向导）。
- **L7-L11 方法面五层**（`src/gateway/server-methods/`）：按 RPC 方法族分簇——chat 簇（chat.send/history/abort）、sessions 簇（创建/恢复/压缩 checkpoint，最大族）、agent 回合与审批（agent.run/approval/talk 语音）、模型目录与节点编排（models.\*、nodes.invoke）、系统运维长尾（config/skills/devices/cron 等约 74 文件）。
- **L12 服务器生命周期**（120 文件）：`startGatewayCoreRuntime`（src/gateway/server-core-runtime.ts:76）装配方法注册表、审批运行时、渠道插件、健康状态；含热重载体系。
- **L13 WS 接入与认证分发**（52 文件）：握手认证 `authenticateGatewayConnect`（src/gateway/server/ws-connection/connect-auth.ts:49）、设备配对证明、洪泛防护。
- **L14 agent-turn 回合管线**（23 文件）：执行内核，见第 3 节。
- **L15 终端桌面与健康观测**（39 文件）：PTY 会话 `TerminalSessionManager`（src/gateway/terminal/session-manager.ts:57）、桌面 RFB 流代理、健康快照 `buildGatewaySnapshot`（src/gateway/server/health-state.ts:50）。
- **L16 工作节点环境**（131 文件）：放置调度、隧道、工作区双向同步，见第 4 节。

内在逻辑：**L1 地基；L2/L6 两个插件生态（提供方与渠道）；L3-L5 消息入站生命周期；L7-L11 网关方法面；L12-L13 服务器骨架与安全边界；L14 执行内核；L15-L16 运维与多节点延伸**。

## 3. 核心链路：chat.send 主链

**入站信封与准入**。渠道活动先分类：`classifyChannelInboundEvent`（src/channels/inbound-event/classification.ts:26）判 actionable `user_request` 还是被动 `room_event`（原生命令/提及/中止即使未被提及也算显式意图，classification.ts:36-40）。随后 `resolveChannelMessageIngress`（src/channels/message-access/runtime.ts:553）合并路由/发送者/命令/访问组/配对事实，在 :643 调 `decideChannelIngress`（src/channels/message-access/decision.ts:283）。裁决是**门控图**：路由门先行（routeGates decision.ts:36，匹配的 route 可在发送者策略前 block-dispatch），依次发送者门（direct/group 两形态，decision.ts:319-321）、命令门、事件门、激活门，产出单一 admission：`drop`/`pairing-required`/`observe`/`dispatch`（decision.ts:351-357）。

**持久 ingress 队列**。`createChannelIngressQueue`（src/channels/message/ingress-queue.ts:545，1465 行单文件）提供入队/claim/完成/失败/墓碑化：claim 三列一次 UPDATE，完成/释放按 claim_token 匹配（ingress-queue.ts:332-334）；损坏载荷墓碑化而非静默丢弃（ingress-queue.ts:423）。排空侧 `createChannelIngressDrain`（src/channels/message/ingress-drain.ts:109）：claim 循环+lane 序列化+重试/死信+停滞看门狗。崩溃重启后消息不丢——"消息基础设施"的核心承诺。

**chat.send 三段编排**。`chat.send` 分派到 `handleDirectExternalChatSend`（src/gateway/server-methods/chat.ts:113 → chat-send-external-entry.ts:38-40）。文件头注释即架构声明："chat.send owns admission, ACK timing, and detached dispatch handoff"（src/gateway/server-methods/chat-send-handler.ts:1）。① 准备与准入：请求规范化（AJV+文本清洗，chat-send-request.ts）、会话准备产出 `PreparedChatSendSession`（chat-send-session.ts）、准入（chat-send-admission.ts，574 行）；② ACK：`respond(true, ackPayload, ...)`（chat-send-handler.ts:274），注释明言 ACK 后 dispatch 拥有 turn（chat-send-handler.ts:270-272）；③ detached 派发：`startChatDispatch`（chat-send-handler.ts:276 → src/gateway/server-methods/chat-send-agent-dispatch.ts:85）脱离请求生命周期。

**agent-turn 六阶段管线**。`createAgentTurnService`（src/gateway/agent-turn/agent-turn-service.ts:95，712 行）：先查去重缓存，命中直接回放接受帧（`replayAgentTurnIfCached` agent-turn-service.ts:48-105，幂等重试不重复执行）；未命中则 preflight → routing（:157 `prepareAgentRequestRouting`）→ content（:198）→ persist（:429）→ delivery（:492 `resolveAgentDeliveryPhase`，出站目标/尽力而为降级）→ `startAgentRunExecution`（:579）。

**回复出站**。reply 管线（src/channels/message/reply-pipeline.ts:32 createTypingCallbacks）+ 进度草稿：`formatChannelProgressDraftLine`（src/channels/streaming.ts:472）把工具/推理事件流压成草稿行，配 typing 状态让渠道端看见生成过程。

## 4. 关键子系统

**server-methods 方法面**。方法描述符注册：`createGatewayMethodRegistry`（src/gateway/methods/registry.ts:58）强制方法名唯一（重名 throw，registry.ts:67-68——否则鉴权与分发对 owner/scope 分歧）、合并核心与插件方法；插件方法名过命名空间 scope 归一，防插件用宽松 scope 削弱"长得像核心方法"的保护（registry.ts:32-38）。分发：`handleGatewayRequest`（src/gateway/server-methods.ts:581）先 `authorizeGatewayRequestPreDispatch`（server-methods.ts:604）鉴权；优先用调用方附着的注册表快照、回落进程根注册表，保证新注册的插件方法可达（server-methods.ts:586-590，注释引 #94127）。

**worker-environments 多节点编排**（131 文件）。放置链：`resolveWorkerPlacementDestination`（src/gateway/worker-environments/placement-destination.ts:20）解析目的地 → `createWorkerPlacementDispatchService`（placement-dispatch.ts:162）派发 → `createWorkerEnvironmentService`（service.ts:114）组装凭据 broker/推理运行时/隧道。存储核心 store.ts（1327 行 SQLite 编解码）。工作区双向同步走 rsync 双通道（src/gateway/worker-environments/workspace-sync.ts:287-293 git-pack、:335-345 workspace-root）+ manifest 对账（workspace-manifest.ts）。域模型基础件 `placement-record.ts`（fanIn=36/fanOut=39 全域最高：回合声明、owner 派生、世代/游标推进）。

**server-reload-\* 热重载**。契约层定义重载代际 `nextGatewayReloadGeneration`（src/gateway/server-reload-contracts.ts:23）与五个语义化错误类（取消/需恢复/无恢复 owner/过期密钥/被取代，server-reload-contracts.ts:100-121）；`createGatewayActiveWorkTracker`（src/gateway/server-reload-active-work.ts:18）排空活跃工作后应用新配置；配套共享认证代际（server-shared-auth-generation.ts）在配置写入时断开陈旧客户端。

**ws-connection 认证分发**。`authenticateGatewayConnect`（src/gateway/server/ws-connection/connect-auth.ts:49）：有凭据回退路径时串行化并过限流器（connect-auth.ts:50-64）；反复未授权错误由洪泛防护压制（src/gateway/server/ws-connection/unauthorized-flood-guard.ts:1-8）；认证后 `attachGatewayWsMessageHandler`（message-handler.ts:71）分发到方法面——经两行垫片懒加载 `handleGatewayRequest`（src/gateway/server/ws-connection/authenticated-request-dispatch.server-methods.runtime.ts:1-2，见第 8 节）。

## 5. 扩展生态：extensions/anthropic 样本

`extensions/anthropic/`（44 文件）是提供方插件完整范本：

- **清单**：openclaw.plugin.json 声明 id `anthropic`、`activation.onStartup`、`enabledByDefault`（extensions/anthropic/openclaw.plugin.json:1-19），带 modelCatalog（claude-opus-5 等，contextWindow 1000000）与双 provider 路由（anthropic/claude-cli）。
- **注册**：`registerAnthropicPlugin`（extensions/anthropic/register.runtime.ts:1201）在 :1218-1226 依次 registerCliBackend / registerProvider（`buildAnthropicProvider` register.runtime.ts:1038）/ 媒体理解 / 会话目录发现 / 节点策略。
- **barrel**：extensions/anthropic/api.ts:1-4 暴露 provider 构造、CLI 常量、流包装器。
- **CLI 后端**：`buildAnthropicCliBackend`（extensions/anthropic/cli-backend.ts:118）配置 Claude Code 进程参数、MCP 打包、会话、凭据传输与看门狗；环境剥离与权限参数规范化在 cli-shared.ts。
- **live-model-contract-gate（fail-closed）**：live 发现、清单未发布的模型须经 `acceptsAnthropicLiveModelContract`（extensions/anthropic/live-model-contract-gate.ts:51）——把 `/v1/models` 能力树三轴（adaptive thinking/xhigh/max，live-model-contract-gate.ts:37-44）与本仓契约谓词对照，**任一不一致即隐藏**；能力树不可读直接拒绝（live-model-contract-gate.ts:46-49）。动机：未识别模型按 pre-4.6 塑形，每个请求都 400（live-model-contract-gate.ts:2-7）。
- **会话目录**：session-catalog-\* 十余文件实现 Claude 会话发现/转录解析/收养键派生（本地 host 只哈希 threadId 保持键稳定，session-catalog-adoption.ts）。

## 6. 数据与契约

**渠道消息契约**：适配器能力用"声明+证明回调"表达——四类能力（durable final delivery / live-preview / live-message / receive ack）各配 proof callback（src/channels/message/contracts.ts:1-4），能力常量注册表在 types.ts。账户侧有状态安全投影与脱敏边界（src/channels/account-snapshot-fields.ts）。

**数组编码即协议**：① ingress 队列名是 JSON 元组：`queueNameForParts` 返回 `JSON.stringify([channelId, accountId])`，注释明言元组编码保证含分隔符的 id 也不歧义（src/channels/message/ingress-queue.ts:538-541）；② plugin-load 探测行 `[plugin-load-profile] phase=… plugin=… elapsedMs=… [extras] source=…` 的**字段顺序是下游解析器依赖的稳定契约**（src/plugins/plugin-load-profile.ts:13-21），extras 用有序元组数组而非对象，保证确定性字段序（plugin-load-profile.ts:31-36）。

**标记化输出协议 V1**：`DecisionReceiptV1Schema`（packages/gateway-protocol/src/schema/audit-run.ts:165-203）显式 `schemaVersion: Type.Literal(1)`；所有身份标识统一为不透明 token 引用 `ExecutionIdentityRefSchema = Type.String({ minLength: 1, maxLength: 256 })`（audit-run.ts:5）——receiptId/executionId/runId 及 decision/enforcement/source 子结构全是 ≤256 字符标记，配 maxItems 有界数组（remediation ≤8、decisions ≤100）；四值 outcome（allowed/denied/not-applicable/unknown，audit-run.ts:181-186）+ missingEvidence 自报，典型的可审计准入设计。校验器预编译于 `validateDecisionReceiptV1`（packages/gateway-protocol/src/validator-registry.ts:98）。

## 7. 新人路线（15 步 tour 三档）

**30 分钟（主骨架 4 步）**：Tour 1 进程入口（src/entry.ts:1、entry.compile-cache.ts:202）→ Tour 3 渠道契约（registry.ts:10-14）→ Tour 8 网关启动（server-core-runtime.ts:76）→ Tour 10 方法面与 chat.send（chat.ts:113 + chat-send-handler.ts:1）。

**2 小时（+4 步消息可靠性）**：Tour 4 准入裁决（decision.ts:283）→ Tour 5 持久队列（ingress-queue.ts:545）→ Tour 6 渠道插件（plugins/types.plugin.ts）→ Tour 12 agent-turn 内核（agent-turn-service.ts:95）。边读边跑 `openclaw --help` 对照。

**半天（+7 步全景观测）**：Tour 2 Anthropic 扩展（第 5 节）→ Tour 7 草稿流（streaming.ts:472）→ Tour 9 WS 认证（connect-auth.ts:49）→ Tour 11 会话管理（sessions-compaction-checkpoints.ts:53）→ Tour 13 审批语音（approval-shared.ts:92）→ Tour 14 工作节点（placement-destination.ts:20 → workspace-sync.ts:287）→ Tour 15 运维（server-reload-active-work.ts:18、terminal/session-manager.ts:57）。

## 8. 坑与勘误（图谱分析期钉版）

1. **巨型工厂函数不拆**：一个工厂装下整个子系统——`createAgentEventHandler`（src/gateway/server-chat.ts:440 起 1368 行）、`createChannelManager`（src/gateway/server-channels.ts:286，1150 行）、`buildGatewayCronService`（src/gateway/server-cron.ts:352，1129 行）、`handleNodeEvent`（src/gateway/server-node-events.ts:593，728 行 switch，:634 voice.transcript / :707 agent.request 等十余 case）。定位逻辑先 grep case 再进。
2. **`*.test-utils.ts` 名不副实**：这批文件是真测试套件，不是工具库——`agent.base.test-utils.ts:1` 头注释"Imported by agent.test.ts to keep its mocked suite in one Vitest module graph"，文件内 import describe/expect/it/vi、含 41 处 describe/it（`agent.sessions-and-models.test-utils.ts` 59 处）。统计测试只 grep `*.test.ts` 会漏。真工具库形态是 src/gateway/server/__tests__/test-utils.ts（不依赖 vitest API）。
3. **循环依赖靠垫片打破**：`.runtime.ts` 后缀的单行/两行 re-export 垫片散布各处——src/gateway/agent-turn/internal-facade.runtime.ts:1、src/gateway/server/ws-connection/authenticated-request-dispatch.server-methods.runtime.ts:1-2（自称 "Lazy runtime boundary"）；另见 src/plugins/computer-use-contract.ts:559、src/gateway/worker-environments/service-contract.ts:125 的 type-only import cycle 规避注释。见到 `.runtime.ts` 先当垫片再当实现。
4. **@deprecated 会话 API 已改 SQLite**：`loadSessionStore`/`saveSessionStore`（src/index.ts:45、:55）标记 "Use SQLite-backed session APIs. Scheduled for removal after 2026-10-12"；legacy sessions.json 兼容层在 src/library.ts:59-68；plugin-sdk 侧旧转录读取同步废弃（src/plugin-sdk/session-store-runtime.ts:252-336）。新代码一律走 SQLite 会话 API。
5. **单文件体量陷阱**：ingress-queue.ts 1465 行、worker store.ts 1327 行、agent-turn-service.ts 712 行——内部高度分层（类型→编解码→操作集），先看 export 清单再下钻。
6. **图谱口径**：4646 节点只覆盖 967 个分析文件（裁掉绝大多数测试与外围），用图谱推断文件总数会严重低估；fanIn/fanOut 是生产代码依赖视图。

---

*生成：understand 流水线 onboarding 写手，2026-11-19；行号锚基线 commit f6126752，源码逐条核实。*
