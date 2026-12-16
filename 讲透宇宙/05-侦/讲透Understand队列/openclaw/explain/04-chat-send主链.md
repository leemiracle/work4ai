# 04 chat.send 主链：从请求到 detached dispatch 的七段编排

## 角色定位

`chat.send` 是 openclaw 网关最核心的 RPC 方法——所有对话回合的入口。整条主链横跨 20+ 个 `chat-send-*.ts` 文件，但责任声明只有一行，写在 handler 头注释："chat.send owns admission, ACK timing, and detached dispatch handoff"（src/gateway/server-methods/chat-send-handler.ts:1）。三个关键词就是三段结构：**准入**（谁有资格开回合）、**ACK 时机**（何时给客户端回执）、**detached 派发**（回执后回合脱离请求生命周期自己跑完）。分派表注册在 `"chat.send": handleDirectExternalChatSend`（src/gateway/server-methods/chat.ts:113）。

## 内部结构

**入口分流**（chat-send-external-entry.ts，40 行）：`handleDirectExternalChatSend`（:35-40）是 `handleChatSend` 的薄包装，注入 `externalAuthorityAdmission`（:11-32）——把 cron 创建者权威裁决（`resolveGatewayChatCronCreatorAuthorityAdmission`，:13）传进主链。头注释划界："Authenticated external chat entry; internal re-entry must call handleChatSend directly"（:34）。handler 另有三个内部变体：`handleChatSendWithRuntimeTools`（工具边界内委派，chat-send-handler.ts:323-328）、`handleChatSendWithSkillWorkshopProposalRevision`（:331-339）、`handleTrustedInternalChatSend`（网关系统输入，:342-349）——四入口共用 `handleChatSendWithOptions`（:35）。

**准备与准入**（chat-send-setup.ts）：`prepareAndAdmitChatSend`（:9，注释 "Normalize, prepare, and exclusively admit one new chat.send request"）严格四步：① `normalizeChatSendRequest`（:19，实现在 chat-send-request.ts:84，AJV `validateChatSendParams` + 文本清洗）；② `prepareChatSendSession`（:36，chat-send-session.ts:108，注释 "Load and validate the session/model facts shared by later admission and dispatch phases"，产出 `PreparedChatSendSession` :203-206）；③ `runChatSendPreAdmission`（:51，chat-send-pre-admission.ts:48，注释 "Settle stop/retry/dedupe cases before reserving lifecycle admission"——先消化 stop/重试/去重这些不占生命周期的情况）；④ `admitChatSend`（:61，chat-send-admission.ts:49，注释 "Reserve the session lifecycle and register the abortable run before attachment work"——pending 去重条目 :84-104 带过期时间（注释 :82-83 过期预订必须拒绝而非复活）、`beginSessionWorkAdmission` :326 占会话工作准入、`claimAgentRunContext` :542 登记可中止 run）。

**ACK 前的最后关卡**（chat-send-handler.ts）：附件准备可挂起，ACK 前要**复查**——abort 复查（:93-96）、路由热重载复查（:97-102，注释 "Attachment preparation can suspend. Recheck immediately before the synchronous ACK path"）。附件产的 inbound media 在用户回合持久化前没有转录引用，pre-ACK 弃单出口统一走 `setDiscardAbandonedPreparedMedia` 武装丢弃（:82-92）。restart-safe 路径更严：先持久化用户回合（:149），注释 "A matching idempotency row and lifecycle claim commit atomically, so retries adopt the durable turn without submitting it twice"（:150-151）；失败直接 throw "chat turn was not durably admitted"（:157）。

## 外部连接

- **上游**：ws-connection 认证分发 → `handleGatewayRequest`（server-methods.ts:581）→ chat.ts 分派表 :113。
- **下游**：`startChatDispatch`（chat-send-agent-dispatch.ts:85）内调 `dispatchInboundMessageWithProjectedDispatcher`（:244）进入 agent 执行——即第 05 篇的 agent-turn 内核。
- **横向**：abort 体系（chat-abort-*）、会话工具（session-utils）、诊断时间线（mark "gateway.chat_send.ack_ready"，chat-send-handler.ts:257-269）。
- **渠道回环**：渠道 ingress drain 的 dispatch（第 03 篇）也汇到这条链——ingress 生命周期经 replyOptions 的 `turnAdoptionLifecycle` 挂钩。

## 数据流

七段流水（含两个恢复检查点）：

1. **request**：AJV 校验+清洗（chat-send-request.ts:84）。
2. **session**：加载会话条目、校验 agent、解析模型与超时（chat-send-session.ts:108-201）；restartSafe 资格极保守——仅浏览器 operator UI、main 回合、零附件、无覆盖参数（:151-166）。
3. **pre-admission**：stop/retry/dedupe 先消化（chat-send-pre-admission.ts:48）。
4. **admission**：pending 去重+生命周期声明+abort 注册（chat-send-admission.ts:84-104、:326、:542）。
5. **ACK**：`context.addChatRun`（:245-250）登记运行 → ackPayload `{runId, status: "started"}`（:251-256）→ **先解除 media 丢弃武装**（:273，注释 :270-272 "After the ACK, dispatch owns the turn"）→ `respond(true, ackPayload, ...)`（:274）。
6. **detached dispatch**：`startChatDispatch`（:276）同步签名内部异步点火——组装三个生命周期对象：replyDispatch（转录投递，agent-dispatch.ts:151-157）、queuedFollowup（turn 收养，:158-171）、dispatchErrorLifecycle（错误处置，:172-180）；replyOptions 携带 expectedExistingSessionId/pin、abortSignal、turnAdoptionLifecycle（:246-296）。
7. **finalization**：post_dispatch 阶段（:399-490）——错误兜底持久化（:414-425）、非 agent 回合补转录再广播 vs agent 回合只广播（:426-449，注释 "Agent runs persist model-visible turns through SessionManager; this dispatcher owns live delivery"）、写终态去重条目（:451-479）、排队回合广播 final（:483-489）；catch 走 `dispatchErrorLifecycle.handleError`（:491），finally 里 finalize+被阻塞回合的 media 丢弃（:492-504）；会话标题任务并发调度（:506-512）。

## 设计决策

1. **ACK 是所有权交接线**：ACK 前 handler 拥有回合（丢弃武装在），ACK 后 dispatch 拥有（持久化保证在）——:270-273 解除武装的顺序防 post-ACK 清理与持久化竞态。
2. **四入口一核**：外部/工具边界/提案修订/可信内部四变体共用 `handleChatSendWithOptions`，差异全参数注入——公共契约不被内部需求撑大。
3. **复查而非信任**：可挂起步骤（附件准备）后必须复查 abort 与路由（:93-102）——热重载和中止不允许跨过同步 ACK 路径。
4. **restart-safe 幂等收养**：幂等行+生命周期声明原子提交（:150-151），重试方拿到已持久回合；世代号变化（:159）触发 restart 中止而非硬写。
5. **非 agent 与 agent 分路 finalization**：agent 回合转录由 SessionManager 持久化，dispatcher 只管活投递；非 agent 回合自己补一条再广播（:426-438）——避免重复镜像 assistant turn。
6. **标题生成并发化**：`scheduleChatDashboardSessionTitle` 与 run 并发（:506-507 注释列两个失败模式：冷工具运行时饿死回合、等完成让中断首回合永远无标题）。

## 新人提示

- 读这条链别按文件名字母序：正确顺序是 chat.ts:113 → external-entry → setup 四步 → handler（ACK 前后）→ agent-dispatch 三生命周期。
- 排查"消息发出没反应"先看 ackPayload 是否发出（handler :274），再查 dispatchErrorLifecycle；排查"重复执行"查去重键 `chat:${clientRunId}`（agent-dispatch.ts:455）。
- restartSafeRequest 资格清单很长（chat-send-session.ts:151-166）——任何覆盖参数都会失格，加字段记得同步否定清单。
- media 生命周期跟着"是否有转录引用"走：pre-ACK 弃单丢弃、blocked turn 丢弃（:496-501）、正常路径持久化后引用——改动须三处同步。
- serverTiming 只对声明能力的客户端附带（:230）——调试拿不到先查客户端 caps。
- handler 从不 await dispatch（`startChatDispatch` 返回 void，:85）——调用栈断点看不到回合完成，去 agent-turn 事件流侧跟。
