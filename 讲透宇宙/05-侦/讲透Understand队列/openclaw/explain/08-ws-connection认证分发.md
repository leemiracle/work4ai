# 08 ws-connection：认证分发与三层限流防线

## 角色定位

`src/gateway/server/ws-connection.ts` 是 WS 层门卫：头注释自述"owns pre-auth limits, handshake auth, presence, and message-handler attachment"（:1）。回答：**一条裸 WS 连接如何被预算、被认证、被限流，最终获得调用网关方法的资格**。防御纵深三环：认证前每 IP 预算、握手期认证与日志甄别、认证后单连接洪水守卫。认证后请求帧交给 authenticated-request-dispatch 派发——它到 server-methods 的加载边界是 2 行循环依赖垫片。

## 内部结构

**连接主循环 ws-connection.ts（738 行）**：`attachGatewayWsConnectionHandler`（:172）在 `wss.on("connection")`（:204）建闭包状态：`connId`（randomUUID，:208）、只前进的握手阶段追踪（:266-270）、closeCause 首因记录（:272-279）。关键机制：

- **握手超时**：定时器（:301-321）超时未完成认证即 close，worker 类用 1008 "invalid-handshake"。
- **挑战帧**：gateway 类连接一开就发 `connect.challenge` 事件（nonce + ts，:378-385）。
- **慢消费者熔断**：`send` 检查 `socket.bufferedAmount > MAX_BUFFERED_BYTES` 即 close 1008 "slow consumer"（:346-363）。
- **按需挂载消息处理器**：`attachGatewayWsMessageHandlerOnDemand`（:120-170）先排队帧（上限 16，:73、:125-130 溢出即 1008），再动态 import message-handler.js 回放队列；加载失败若命中陈旧安装（in-place 更新换了 chunk）以 1011 关闭并给重启命令（:149-160）。
- **心跳**：`setClient` 后起 25s ping（:634-652），一次 missed pong 即 `terminate()`——:635-637 注释明言半开 TCP 可永远 OPEN。
- **setClient 单一所有权**：:612-613 注释"Concurrent connect frames can finish authentication out of order. Keep one socket owner"；worker 新凭证顶掉旧连接（terminate，:617-629）。
- **node 断连排水**：先 `retainClientUntilNodeDrain` 保持可撤销（:535-537），等生命周期排空再注销（:524-571）。

**认证链**（connect-auth.ts 516 行 + message-handler.ts 492 行）：首帧必须是 `{type:"req", method:"connect"}`，否则 "invalid handshake: first request must be connect"（ws-connection/message-handler.ts:265-277）。认证失败 `markHandshakeFailure("unauthorized")`（ws-connection/connect-auth.ts:180-194）后做**日志甄别**（:201-222）：`shouldLimitMissingCredentialAuthLog` 命中才进 `unauthorizedHandshakeLogLimiter.register`，否则逐条记录。

**日志限流器 handshake-auth-log-limiter.ts（79 行）**：`HandshakeAuthLogLimiter`（:17）按 key 30s 窗口限流（:23），map 上限 256（:24），下次放行回报 `suppressedSinceLastLog`（:44-47）；key 是 reason/addr/client/mode/authProvided 五元组（:52-66）。甄别函数注释是本篇最重要的语义钉版（:73-74）："**Only no-credential retries are startup/config churn. Credential mismatches and auth rate limits are security audit events and must log per attempt**"——仅 `authProvided === "none"` 且 reason 为 `token_missing`/`password_missing` 才限流（:75-78）。

**洪水守卫 unauthorized-flood-guard.ts（77 行）**：认证后仍可能反复发越权调用。超过 10 次关连接（:21），每 100 次补一条日志（:22），判定只认 `INVALID_REQUEST` 且 message 以 "unauthorized role:" 开头（:68-77）。

**派发器 authenticated-request-dispatch.ts（260 行）**：`createGatewayAuthenticatedRequestDispatcher`（:35）六件事——帧校验（:69-80）；设备凭据变更 barrier 等待（:83-92，配合 :28-33 四个 invalidate 方法）；共享 auth 代际校验，generation 落后即 close 4001 "gateway auth changed"（:96-109）；`respond` 包装器把 unauthorized 错误喂洪水守卫，超阈值 1008 "repeated unauthorized calls"（:126-149）；agent runtime 权限双检（:166-178 与 :179-194）；经 `handleGatewayRequest` 执行（:210-220），node 角色走 `nodeLifecycleDispatch.dispatch` 串行化（:244-247），上游 traceparent 接续为子诊断上下文（:236-243）。

**2 行垫片 authenticated-request-dispatch.server-methods.runtime.ts**：全部内容是一行注释加 `export { handleGatewayRequest } from "../../server-methods.js"`（:1-2）。图谱 languageNotes 钉版："为打破 ws-connection 对 server-methods 的加载期循环依赖而存在的 re-export 边界"。派发器经 `createLazyPromise(() => import(...))`（authenticated-request-dispatch.ts:24-26）引用它——把循环从加载期推迟到运行期。

**预算器 preauth-connection-budget.ts（68 行）**：认证前按 IP 限连接，默认 32/IP（:7），env `OPENCLAW_MAX_PREAUTH_CONNECTIONS_PER_IP` 可调（:9-22）；无法解析 IP 的 trusted-proxy 升级归共享 fallback 桶而非放行（:31-35 注释 "instead of failing open"）。

## 外部连接

- **上游**：upgrade 时先扣预算，键挂 socket 的 `GATEWAY_WS_PREAUTH_BUDGET_PROPERTY`（ws-connection.ts:213-226 读取）；ingress attribution 缺失直接 1008（:681-687）。
- **认证配置是活的**：`getResolvedAuth` 是 getter 非快照——:83-88 注释"Auth is read per connection, not per process: a reload can rotate it while this handler stays attached"。
- **下游**：派发器 → 垫片 → server-methods.ts（方法注册表 + extraHandlers，:217）；worker 类连接走 `attachWorkerWsMessageHandler`（:656-679），不进本链。
- **presence/健康**：pong 顺带 touchPresence（:409-414）；断连广播 presence 快照（:577-582）。
- **噪音降级**：SwiftPM 测试助手（:416-418）、启动期本地 app 重试（:420-427）、startup-pending 重连（:457-463）三类关停日志降为 debug。

## 数据流

**握手主链**：upgrade（预算已扣）→ 发 `connect.challenge`（:380-384）→ 回 connect 帧 → 首帧校验 → 鉴权 → `setClient`（释放预算 :631、起 ping）→ 消息处理器接管 → 派发器循环处理 req。

**认证失败路径**：`markHandshakeFailure` → 日志甄别 → `sendHandshakeErrorResponse` 带 retryable/retryAfterMs 与 `recommendedNextStep`（ws-connection/connect-auth.ts:229-244）→ close 1008（:245）。

**未授权洪水路径**：方法返回 "unauthorized role:" → respond 登记（dispatch:129）→ 10 次内静默 → 第 11 次 shouldClose → 1008 关闭，closeCause "repeated-unauthorized-requests"（:139-145）。

## 设计决策

1. **噪音 vs 审计二分法**是本层灵魂：no-credential 重试是启动抖动（限流），凭据不匹配与限流拒绝是安全事件（逐条）。两个限流器实例分别服务 connect 前（ws-connection.ts:74）与 connect 中（ws-connection/connect-auth.ts:47）。
2. **垫片打破循环依赖**：server-methods 是巨型聚合模块，直接 import 加载期成环；2 行 re-export + lazy promise 把代价推迟到首请求。
3. **auth 快照禁令**（:83-88）：热重载可轮换凭据，判断走 getter；配合 generation 校验（dispatch:96-109）实现"换密钥即断旧连接"。
4. **每 IP 预算 fail-closed**：未知 IP 归桶而非豁免（budget:31-35）。
5. **设备凭据变更 barricade**：四个 invalidate 方法执行期间新请求自旋等待（dispatch:83-92），完成后清空（:248-255），避免 revoke 竞态。
6. **close 语义分层**：1008 策略拒绝 / 1011 服务端错误（含陈旧安装）/ 4001 凭据失效三类。

## 新人提示

- 调"连不上"先看 closeCause 而非 code：`setCloseCause` 首因胜出（ws-connection.ts:272-279），日志 `cause=` 是最准诊断入口。
- 日志里 `suppressed=N` 不是丢日志，是限流器在下次放行时补报计数（limiter:44-47）。
- 垫片只转发 `handleGatewayRequest` 一个符号；新增方法面入口要同步改 2 行文件，否则运行期才炸。
- `MAX_QUEUED_MESSAGE_HANDLER_FRAMES=16`：处理器加载期间狂发帧会撞 1008，是有意保护。
- 测试 WS 行为注意 `isVitestRuntimeEnv` 分支（budget:11-12 专用测试 env），生产行为可能不同。
