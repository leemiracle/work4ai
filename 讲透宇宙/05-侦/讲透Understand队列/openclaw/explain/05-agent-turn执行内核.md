# 05 agent-turn 执行内核：六阶段管线与准入裁决

## 角色定位

`src/gateway/agent-turn/`（23 个文件）是 agent 回合的执行内核——第 04 篇的 chat.send detached dispatch 最终落到这里。总装函数 `createAgentTurnService`（src/gateway/agent-turn/agent-turn-service.ts:95，712 行单文件）把一条 agent 请求编排成阶段管线，每阶段抽成独立文件（preflight 310 / routing 316 / content 262 / session-persist 554 / delivery 242 / run-admission 568 / run-execution 503 行），服务本体只做装配与清理。返回三接口 `{ startTurn, waitForTurn, abortTurn }`（:711）。

按代码实际顺序，管线是：**preflight → routing → content → 会话准备+persist → delivery → admission（dispatch 准备）→ execution**。每阶段失败即 return（响应已在阶段内发出），成功把产物传给下一阶段。

## 内部结构

**去重复放**（:48-93）：`replayAgentTurnIfCached` 先查 dedupe——命中已接受载荷直接回放 `in_flight` 帧（:75-88，`{cached: true}` meta）不重复执行；注释强调回放发生在观察新生命周期世代之前（:132-133），与抽取前的幂等路径语义一致。

**阶段流水**（startTurn :99 起）：

1. **preflight**（agent-request-preflight.ts:60）：解析 sessionKey/agentId、swarm collector 会话发现、输入来源（inputProvenance）归一——产出 20+ 字段的事实包（:109-131 解构可见 runId/expectedSession/providerOverride/isRawModelRun/agentDedupeKeys 等）。
2. **routing**（:157 → agent-request-routing.ts:46）：解析路由、附件归一、已知 agent、预接受保留键。
3. **content**（:198 → agent-content-phase.ts）：消息文本、图像、媒体、收件人解析；产出 `offloadedRefs`（:220）与 effectiveTranscriptInputText。:223-226 注释是授权设计说明："Participation is authorized below against the canonical session the run actually targets ... authorizing only an explicit key here would let a non-member drive a restricted default session"——参与授权必须对着实际命中的 canonical 会话做，只在显式 key 上授权会让非成员驱动受限默认会话。
4. **会话准备与持久化**：admissionController 先建（:258-284）；reset 阶段（:285）消化 /reset 类命令；`prepareAgentSession`（:315）加载 canonical 会话；`acquireGatewayWorkAdmission`（:417）占工作准入；`persistAgentSessionPhase`（:429）持久化并回填十余状态字段（:475-489）。
5. **delivery**（:492 → agent-delivery-phase.ts:39）：解析出站目标、渠道选择、deliver 标志（`AgentDeliveryPhaseResult` :21-35）；best-effort 降级引入 `shouldDowngradeDeliveryToSessionOnly`（agent-delivery-phase.ts:9）——目标缺失但允许尽力而为时不失败，转成仅会话内交付（错误消息前缀 "agent delivery target missing (bestEffortDeliver)"，:190-191）。
6. **admission/dispatch 准备**（:518 → agent-run-admission-phase.ts `prepareAgentRunDispatch`）：568 行的关卡文件——校验准入、标记 dedupe 接受（`markAgentRunAccepted` :567）、把 media 所有权转交（:573-575 注释 "The prepared dispatch now owns either transcript-persisted media or its closed unpersisted ref set; admission must not retain a second owner"，随后 `preparedOffloadedRefs = []` :575、`gatewayAdmissionTransferred = true` :576）。
7. **execution**（:579 `startAgentRunExecution`）：注释 "This captures ambient root admission synchronously, then settles the final frame on the existing detached chain after the router returns its acceptance"（:577-578）——同步捕获环境根准入，最终帧在 detached 链上结算。

**finally 清理**（:624-646）：未转移所有权时四层嵌套释放（main-session recovery owner → gateway admission → cron continuation claim → 排度恢复目标），最后丢弃未持久化 media、清未接受 dedupe——任何早退路径不留悬挂资源。

**waitForTurn**（:648-706）：`waitForAgentJob` 等运行完成，队列先行检查（:664-667）、超时相位区分 gateway_draining vs queue（:685-691）。

## 外部连接

- **上游**：chat.send dispatch（第 04 篇）经 auto-reply dispatch 汇入；`agent.run` 等方法族直接调本服务。
- **准入裁决器**：`createAgentAdmissionController`（agent-admission-controller.ts:29，287 行）被服务在 :258 创建，`assertAllowed`/`respondToOutcome`/`release` 三面（:262-265 暴露）供 persist 与 dispatch 两阶段复用。
- **横向**：dedupe 生命周期（agent-dedupe-lifecycle.ts，服务 :142-153 创建）、cron 续跑控制器（:191-196）、main-session recovery owner 租约（import :4-8）。
- **下游**：`startAgentRunExecution` 进入 agent 运行时（第 06 篇方法面的 agent 簇是其 RPC 侧）。

## 数据流

**裁决流（decision 裁决核心）**：`assertAllowed`（agent-admission-controller.ts:72）是每次阶段推进前的复核——按序检查四类事实：① 预注册中止条目（:79-91 命中即记 postAdmissionAbort）；② 已保留但最新条目缺失/非接受/reservationId 不一致/已过期（:92-133 分别记 timeout/abort/superseded，超时还写中止 dedupe 条目）；③ 生命周期世代旋转（:135，对比服务 :134 捕获的 `getAgentEventLifecycleGeneration` 值）；④ 会话条目存在性与 expected 约束（`assertExpectedExistingSession` :158、"was deleted while starting work" :164）。`respondToOutcome`（:227-256）把记下的裁决转成对客户端的最终响应——中止回放原条目、超时/被取代回放 in_flight 帧（均 `cached: true`）、旋转则静默释放。`acquire` 用 `beginSessionWorkAdmission`（:218）拿租约并以 `assertAllowed(false)` 探测（:221）。

**状态回填流**：persist 阶段的 `updateAdmissionState`/`getAdmittedSessionId` 回调（:459-465）让阶段文件能改写服务本体的局部状态（resolvedSessionId/admittedSessionId 等）——服务是唯一状态持有者，阶段是无状态函数。

**所有权转移流**：media 引用从 content（产出）→ 服务（preparedOffloadedRefs 暂存）→ dispatch 准备（接收后 :575 清空）→ finally 兜底丢弃（:643-644）——单一线索贯穿，注释明言不允许双持有者。

## 设计决策

1. **服务即编排、阶段即文件**：712 行服务只做装配/清理/状态持有，各阶段抽成可独立测试的函数文件——巨型工厂不拆（本仓惯例），但阶段边界清晰。
2. **裁决与响应分离**：`assertAllowed(commitOutcome)` 用布尔控制"只查不记"还是"记下结果"（:72、:221-222 acquire 时用 `assertAllowed(false)`）——同一套检查逻辑复用于探测与提交。
3. **回放优先于执行**：dedupe 命中直接回放（:48）+ 各裁决出口也走 `cached: true` 回放（:230-252）——幂等重试的客户端永远拿到一致帧。
4. **canonical 会话授权**：content 阶段的注释（:223-226）揭示了攻击面考量——keyless 请求解析默认会话后才授权，防非成员驱动受限会话。
5. **best-effort 降级显式化**：delivery 目标解析失败时，bestEffortDeliver 标志决定"报错"还是"降级为仅会话交付"（agent-delivery-phase.ts:151/:175/:190-191）——尽力而为不是静默吞错，是有独立错误文案的路径。
6. **四层 finally 释放序**：恢复 owner → 准入租约 → cron 声明 → 排度恢复（:624-640），嵌套 try/finally 保证部分失败也逐层清——资源清理顺序即依赖逆序。

## 新人提示

- 读内核先读 agent-turn-service.ts 的 startTurn 骨架（:99-200），阶段细节按需下钻；全部阶段签名在 import 区（:23-34）。
- 排查"agent.run 重试重复执行"先看 :48 回放与 dedupeLifecycle.reserve；排查"回合卡住不响应"看 `respondToOutcome` 哪类裁决被记下。
- `assertAllowed` 的检查顺序有意为之（先 dedupe 后世代后会话）——改顺序可能让中止条目被会话异常掩盖。
- media 泄漏排查点在 :575（所有权转交清空）与 :643-644（finally 兜底）——两处之间出走的引用即泄漏。
- waitForTurn 的 timeoutPhase（:685-691）：gateway_draining=网关排空中，queue=队列未见——两者处置不同。
- 本目录 `.runtime.ts` 后缀（internal-facade.runtime.ts）是循环依赖垫片，见第 01 篇惯例。
