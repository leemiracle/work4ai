# openclaw 能力提炼卡（CAPABILITY.md）

> 处理仓库的目的=提升自己的能力（用户令 2026-11-19）。五类萃取：a)工程模式 b)领域心智模型 c)工具配方 d)方法论 e)反模式坑。
> 每条=模式名+一句话本质+本仓 file:line 行号锚证+可迁移场景+建议去向（skill 候选/武器库/纯认知）。
> 素材源：knowledge-graph.json（**4646n/8293e/16 层/15 步 tour@f6126752**）+ README 11 勘误 + ONBOARDING 102 锚 + explain 12 篇 807 锚。
> 新锚（explain 未覆盖者）已于 2026-11-20 逐条回源码重核：public-worker-ingress-context.ts:9/:12/:19、terminal/session-manager.ts:74/:78/:104/:117/:134-135、server-restart-sentinel-agent-delivery.ts:94/:133/:176、server-methods/send.ts:865-867/:1115-1126/:1355-1358、agent-turn/agent-job.ts:1-2、server-methods/inflight.ts:25/:42-45、channels/plugins/module-loader.ts:18-19/:79-94。
> 终版 **25 条**（a9/b6/c2/d4/e4）。

## a) 工程模式

### a1. 表驱动方法目录+懒加载分派面（策略与实现分离）
- **本质**：RPC 方法策略（scope/since/policy）集中一张追加式表，handler 由 90 个 family 懒加载器组装；注册表重名即 throw、有 handler 无表行启动即 throw——"忘写表"从运行时漏洞变成启动错误，启动只加载表不加载 handler。
- **锚证**：`src/gateway/methods/core-descriptors.ts:1`（头注释"keep handler names, auth scopes, startup availability, and write policy in one table"）、:29-35（五元组行）、:560/:577（两处 append 注释"appends for stable indices"）、:758-760（missing descriptor throw）；`src/gateway/methods/registry.ts:67-69`（重名 throw）；`src/gateway/server-methods.ts:67` 起（90 family `() => import(...)` 懒加载器）。
- **可迁移**：任何 RPC/命令面系统（CLI 命令目录、HTTP 路由表、MCP 工具面）——权限与实现分离+目录追加原则+启动期对账三合一；配"巨型 handlers 分派表一个工厂装一个子系统"（server-chat 1809 行等）是本仓的完整形态。
- **去向**：**武器库**。

### a2. 闭集词表运行时注册禁用+读权限编译期穷尽
- **本质**：跨传输消息动作词表核心独占闭集（实测 56 动作），新增动作走 core PR、运行时注册被有意不支持——任何传输都能渲染任何动作；每动作的读权限声明 `satisfies Record` 强制穷尽，漏声明编译失败。
- **锚证**：`src/channels/plugins/message-action-names.ts:1-4`（头注释"Plugins add names through a core PR; runtime registration is intentionally unsupported"）、:5-62（词表）；`src/channels/message-action-dispatch.ts:54-56`（"Exhaustive by design: every new core action must declare its read authority before the dispatcher will compile"）、:113（satisfies Record）。
- **可迁移**：插件生态的核心词表治理（MCP 工具名/事件名/权限名）——"开放注册换生态扩张 vs 闭集换全网一致渲染"是显式取舍，闭集的代价（PR 门槛）换来的是零版本协商。
- **去向**：**skill 候选**。

### a3. 循环依赖 2 行垫片（.runtime.ts 后缀惯例）
- **本质**：巨型聚合模块造成的加载期环，用 2 行 re-export 垫片（`.runtime.ts` 后缀命名惯例）+ lazy promise 把循环从加载期推迟到运行期首请求。
- **锚证**：`src/gateway/server/ws-connection/authenticated-request-dispatch.server-methods.runtime.ts:1-2`（全文件两行，注释自称"Lazy runtime boundary"）；消费侧 `src/gateway/server/ws-connection/authenticated-request-dispatch.ts:24-26`（createLazyPromise import）；同族垫片见 ONBOARDING #3（`src/gateway/agent-turn/internal-facade.runtime.ts:1` 等）。
- **可迁移**：TS monorepo 大模块图解环标准姿势——环不可消除时把代价推迟到首请求，代价是新增导出必须同步改垫片（运行期才炸）。
- **去向**：**武器库**。

### a4. Generation 代际热重载（排辈代锁）
- **本质**：并发 reload 不互斥而是排辈——模块级单调递增 generation 号，handlers 建立即领号，旧代际延迟回调自弃（`generation <= abortGeneration` 即弃），渠道驱逐只抬 abortGeneration 水位不做异步通知。
- **锚证**：`src/gateway/server-reload-contracts.ts:20`（currentReloadGeneration）、:23-25（nextGatewayReloadGeneration）、:27-29（isCurrent）、:31-33（isGatewayReloadGenerationAborted）；`src/gateway/server-reload-hot.ts:54`（建 handlers 领号）。配套 5 个语义化错误类（contracts:100-133）让取消语义按类型分流不靠字符串匹配。
- **可迁移**：长驻服务热重载/缓存失效/请求代际（SWR）——一切"旧回调不得污染新世界"的场景，代际号代替锁，无死锁面。
- **去向**：**武器库**。

### a5. 密钥 revision 快照 IfCurrent 双门（防 ABA）
- **本质**：配置激活与回滚都收口在"IfCurrent"命名函数里——预备时拍快照+expectedRevision，提交点双检 revision 仍匹配才动，延迟期间 revision 变了抛 StaleSecretsError，永不部分应用。
- **锚证**：`src/gateway/server-reload-managed-secrets.ts:46`（判定 `=== preparation.expectedRevision`）、:49（activateSecretsRuntimeSnapshotIfCurrent）、:73（restore...IfCurrent）、:211/:355（两处提交点双检）、:599-601（"Finalize only while this transaction's generation is still current"）。
- **可迁移**：一切"快照+提交点"两阶段配置应用（feature flag/凭据轮换/DB 迁移切换）——ABA 是这类系统的默认死法，IfCurrent 双门是标准解。
- **去向**：**武器库**。

### a6. WeakMap 一次性上下文跨边界
- **本质**：HTTP 路由层认证事实（clientIp/限流器）经模块级 `WeakMap<WebSocket>` 携带进共享 WS connection owner——mark 后 take 消费即删，一次性、不阻止 GC、跨 upgrade→connection 边界零 API 侵入。
- **锚证**：`src/gateway/server/public-worker-ingress-context.ts:9`（WeakMap 声明）、:12（markPublicWorkerIngress）、:19（takePublicWorkerIngress）；同族用法：`src/gateway/server-model-catalog-auth.ts`（WeakMap 把 prepared 授权藏在 Gateway 拥有的 loader 后，私有能力不泄漏到公共 GatewayRequestContext）、`src/gateway/server-methods/inflight.ts:11`（inflight map 按请求上下文 WeakMap 隔离）。
- **可迁移**：跨层/跨回调边界的请求级事实传递（HTTP→WS、路由→handler、setup→run）——替代"给公共类型加可选字段"，副作用最小且自动随宿主回收。
- **去向**：**武器库**。

### a7. fd3 凭据传输+HMAC 指纹+零填充销毁
- **本质**：密钥装进 `secretInput: {fd: 3}`，env 只放文件描述符编号字符串；模块级 `randomBytes(32)` 对密钥做 HMAC 指纹防串换；createData 惰性取数且 destroyed 后拒绝复用；cleanup 里 `source.fill(0)` 销毁缓冲——明文不进 env、不进 argv、不进命令行。
- **锚证**：`extensions/anthropic/cli-backend.ts:43-73`（createClaudeCliAuthInput）、:54（`CLAUDE_CODE_OAUTH_TOKEN_FILE_DESCRIPTOR: "3"`）、:58-60（HMAC 指纹）、:41（randomBytes(32)）、:61-66（惰性+destroyed 拒绝）、:68-71（fill(0)）。
- **可迁移**：一切子进程凭据注入（CLI 包装器/CI runner/沙箱 exec/agent 工具起子进程）——env 是全进程可读的公告板，fd 传递是私聊。
- **去向**：**skill 候选**。

### a8. 远程引导协议族（语义化退出码+marker 双通道+字节伸缩超时）
- **本质**：远端引导失败用语义化退出码（42 node 缺失/43 npm 缺失/44 锁超时/45 版本不支持）+stderr marker 双通道（退出码供编排层分支、marker 供人读与解析兜底）；stdout 输出协议标记化（V1 前缀切 JSON 回执）；传输超时按字节伸缩（`tarballBytes / 125_000 B/s`），floor 10 分钟/cap 60 分钟夹紧。
- **锚证**：`src/gateway/worker-environments/bootstrap.ts:39-42`（退出码四值）、:44-46（stderr marker）、:47（BOOTSTRAP_OUTPUT_TAG V1 前缀）、:33/:35（floor/cap）、:55-67（伸缩公式，:55-56 注释钉版"~243 MB at <4 Mbps exceeds 10 minutes"）。同族：`workspace-mutation-lock-remote-script.ts:16-27`（锁身份五元组位置数组，段数≠5 即 null——**定长数组字段序即协议版本，新增字段=新段数=旧读者自动拒绝**，无需版本号协商）。
- **可迁移**：SSH/无 agent 远端编排（bootstrap、批量运维、IoT 置备）——慢链路超时必须按传输量伸缩，静态超时不是误杀就是无限等。
- **去向**：**武器库**。

### a9. 双计数器防并发超帽（预约槽位与物理 spawn 分离）
- **本质**：opening（预约槽位，判 `sessions.size + opening >= maxSessions`）与 spawning（物理 spawn，判 `spawning >= maxSessions * 2`）两个独立计数器——并发 open 全部过关也超不了物理帽，取消只能释放逻辑槽位、物理 spawn 由 spawning 上限兜底。
- **锚证**：`src/gateway/terminal/session-manager.ts:74`（opening）、:78（spawning）、:117（逻辑帽判定）、:104（物理帽=maxSessions×2）、:134-135（open 时双递增）、:142/:177/:187（两路各自递减）；配套 `session-limits.ts`（并发 24/分离 8/300s 宽限常量）。
- **可迁移**：一切"限额+异步资源创建"的资源池（连接池/容器启动/工作进程 fork）——单计数器在并发 open 窗口会被集体绕过，双计数器把预约与到货分开记账。
- **去向**：**武器库**。

## b) 领域心智模型

### b1. 消息基础设施化三层（Channels→Gateway→agent-turn，模型后端在外）
- **本质**：openclaw 把 agent 能力架在消息基础设施上：Channels 管契约+准入+持久队列，Gateway 以 RPC 方法面驱动，agent-turn 是执行内核；模型后端不在内核里、全部插件化接入（extensions/anthropic 是双 provider 样本）。
- **锚证**：`src/gateway/server-methods.ts:581`（handleGatewayRequest 统一入口）、`src/channels/message/ingress-queue.ts:545`（持久 ingress 队列）、`src/gateway/agent-turn/agent-turn-service.ts:95`（回合内核）、`extensions/anthropic/register.runtime.ts:1201`（插件注册中枢）；ONBOARDING §2（16 层纵贯线：L1 地基/L2+L6 插件生态/L3-L5 入站生命周期/L7-L11 方法面/L12-L13 骨架安全/L14 内核/L15-L16 运维延伸）。
- **可迁移**：读任何"多渠道接入 agent 网关"的通用框架（消息进来→裁决→排队→执行→投递回），也是设计同类系统的分层模板。
- **去向**：**纯认知**。

### b2. agent-turn 阶段管线：服务即编排、阶段即文件
- **本质**：712 行服务本体只做装配/清理/状态持有，每阶段抽成可独立测试的函数文件（preflight 310/routing 316/content 262/session-persist 554/delivery 242/run-admission 568/run-execution 503 行），阶段失败即 return（响应已在阶段内发出）；四层 finally 释放序=依赖逆序。
- **锚证**：`src/gateway/agent-turn/agent-turn-service.ts:99`（startTurn 骨架）、:157/:198/:429/:492/:518/:579（七阶段调用点）、:624-646（finally 四层释放）。
- **可迁移**：长流程编排（multi-phase pipeline）结构模板——巨型工厂不拆（本仓惯例）但阶段边界清晰、服务是唯一状态持有者、阶段是无状态函数。
- **去向**：**纯认知**。

### b3. chat.send 三段责任+ACK 是所有权交接线
- **本质**：chat.send 只 owns 三件事——admission、ACK timing、detached dispatch handoff；ACK 前 handler 拥有回合（media 丢弃武装在），ACK 后 dispatch 拥有（持久化保证在），解除武装的顺序防竞态。
- **锚证**：`src/gateway/server-methods/chat-send-handler.ts:1`（头注释责任声明）、:270-274（先解除丢弃武装再 respond 的顺序，注释"After the ACK, dispatch owns the turn"）、:276（startChatDispatch 同步签名内部异步点火）。
- **可迁移**：一切"回执后异步执行"的 API 设计（webhook 受理/任务提交/MQ producer）——回执不是结束而是所有权交接线，两侧的清理责任与保证语义完全不同。
- **去向**：**纯认知**（与 d2 互引）。

### b4. admission 门控图+证据总线（单图单裁决+收据自报缺口）
- **本质**：五门（路由/激活/发送者/命令/事件）不是五次 if 而是各产出带 reasonCode 的 gate 进图，单一 admission 四值（drop/pairing-required/observe/dispatch）；DecisionReceiptV1 收据落盘且自报缺口（coverageState 非 enforced 附 missingEvidence+remediation）。
- **锚证**：`src/channels/message-access/decision.ts:283-358`（decideChannelIngress）、:351-357（四值终态）；`src/channels/message-access/admission-evidence.ts:679`（recordChannelAdmissionDecision）、:690-697（missingEvidence 填报）、:739-744（remediation"Treat this receipt as diagnostic provenance"）；schema 侧 `packages/gateway-protocol/src/schema/audit-run.ts:165-203`（schemaVersion Literal(1)+全 token 化引用）。
- **可迁移**：任何准入/风控/审批链的可审计裁决设计——裁决可回放（哪个门拒的）+收据诚实声明效力边界（不是 enforced 就说自己不是）。
- **去向**：**纯认知**。

### b5. dedupe 所有权语义两条钉版（+inflight 合并顺序）
- **本质**：头注释一句话钉死缓存边界："Agent job tracking owns terminal run state；Gateway dedupe retains response payloads only for idempotent RPC replay"——dedupe 缓存不是通用状态存储，只为幂等回放保留响应载荷；进程内 inflight 合并顺序=持久 dedupe 先于进程内 join。
- **锚证**：`src/gateway/agent-turn/agent-job.ts:1-2`（头注释原文）；`src/gateway/server-methods/inflight.ts:25`（"Joins concurrent idempotent requests and replays completed Gateway dedupe entries"）、:42-45（"Persistent dedupe wins before process-local in-flight joins"，命中即 `cached: true` 回放）。
- **可迁移**：幂等 API 的缓存边界划分——"谁是 canonical 真相源、缓存只服务什么"必须一句话写进头注释；同请求并发到达时 join 而非重复执行。
- **去向**：**武器库**。

### b6. 订阅计费双路径心智（同凭据两条计费线）
- **本质**：同一订阅 OAuth，直连 anthropic-messages 端点会被 Anthropic 路由到 metered extra-usage 计费，嵌入式运行必须走 CLI 后端按 plan 限额（subscriptionAuthDispatch 切面显式选路）；用量快照按 provider 键控，native OAuth 与 Claude Code 账号共存时归因错配是已知债（#102807 注释钉版）。
- **锚证**：`extensions/anthropic/cli-backend.ts:190-194`（subscriptionAuthDispatch: true+注释钉版路由语义）；`extensions/anthropic/usage.ts:255-272`（OAuth→claude-cli 档案回退→admin key→API key 五级链）、:259-266（归因错配与 #102807）。
- **可迁移**：接任何订阅制模型 API（Claude Max/ChatGPT Plus 同构）时的计费路由理解——"能调通"与"按预期计费"是两件事，切面要显式。
- **去向**：**纯认知**。

## c) 工具配方

### c1. TS Compiler API AST 级 import 重扫（scanner 全空的决定性替代）
- **本质**：TS monorepo 的 scanner importMap 不可信（本仓 967 文件仅 1 边实证），决定性替代=用 TypeScript Compiler API 解析 AST 提取 import——正则与浅层 scanner 在 TS 面前都会系统性漏。
- **锚证**：README 勘误 #7（"scanner batchImportData 本仓全空（967 文件 1 边）——TS monorepo import 提取不可依赖 scanner；TS Compiler API AST 解析……是决定性方法"）；图谱 meta.json（967 文件基线）。
- **可迁移**：understand 流水线 TS 仓派发模板必备条款（与 C/C++ tree-sitter 盲区清单同位的 TS 特例）；任何 TS 代码库的依赖分析/迁移审计。
- **去向**：**skill 候选**（并入 DISPATCH-TEMPLATE TS 特例）。

### c2. NodeNext .js→.ts 后缀映射（重扫的配对收尾步）
- **本质**：TS NodeNext 模式下 import 语句写 `.js` 后缀但目标文件是 `.ts`——重扫后不做后缀映射则 238 条全假 unresolved；仓内运行时自己也要做同型探测（源码模块按 .ts/.tsx/.mts/.cts 候选 existsSync）。
- **锚证**：README 勘误 #7（"不映射则 238 条全假 unresolved"）；仓内侧 `src/channels/plugins/module-loader.ts:18-19`（SOURCE_MODULE_RESOLUTION_EXTENSIONS 四后缀）、:79-94（resolveExistingPluginModulePath 候选探测）。
- **可迁移**：与 c1 成对——TS 依赖分析的最后一步永远是后缀空间对齐；也解释了为什么 TS 仓的"import 路径是否真存在"不能 grep 了事。
- **去向**：**武器库**（c1 的配对条款）。

## d) 方法论

### d1. fail-closed 能力树合同闸（对账代替 allowlist）
- **本质**：不维护会腐烂的模型家族 allowlist，而是拿上游 `/v1/models` 能力树三轴（adaptive thinking/xhigh/max）与本地合同谓词逐轴对账，任一不一致或能力树不可读即隐藏模型——不认识的模型绝不给用户一个"每个请求都 400"的选项。
- **锚证**：`extensions/anthropic/live-model-contract-gate.ts:2-7`（动机：未识别模型按 pre-4.6 塑形每个请求 400）、:9（拒绝 allowlist 路线）、:37-44（三轴检查表）、:51-64（acceptsAnthropicLiveModelContract，:56-58 能力树不可读直接 false）、挂载点 `register.runtime.ts:1135`。
- **可迁移**：一切"上游目录 vs 本地合同"的前向兼容（新模型上线/新插件能力/API 特性探测）——上游变了我不用改代码，对不上就自动隐身，fail-closed 而非 fail-open。
- **去向**：**skill 候选**。

### d2. 终末收据失败保留前置意图防重试副作用
- **本质**：发送后收据对账（reconcile）失败时不回滚不向模型报错——前置意图保持 durable、照常返回 provider 结果，注释钉版"the model does not retry an external effect with an unknown outcome"；持久路由提交只在平台证据后发生且 once-only。
- **锚证**：`src/gateway/server-methods/send.ts:1115-1126`（reconcileTerminalSourceReplyDelivery 失败 catch，:1121-1122 注释原文）、:1355-1358（"Durable route/session persistence commits only after platform evidence: a failed send must not rebind..."）、:1376-1377（"The durable provider handoff is the final authority commit point"）、:865-867（终末镜像失败告警"restart recovery is fail-closed"）。
- **可迁移**：一切"外部副作用+重试"的 API 设计（支付/发消息/写远端）——副作用已发生后，向调用方报错的语义必须反转：报错会诱发重试=二次副作用；正确做法是承认结果已发生。
- **去向**：**武器库**。

### d3. 投递前可见发送证据（崩溃恢复的补投判定）
- **本质**：重启后补投排队回合前先做安全评估：hasAutomaticVisibleSendEvidence（是否已有自动可见发送证据）+hasUnexpectedRecoverySideEffects（恢复投递是否会造成重复可见发送），证据不足不走投递而死信兜底。
- **锚证**：`src/gateway/server-restart-sentinel-agent-delivery.ts:133`（hasAutomaticVisibleSendEvidence）、:94（hasUnexpectedRecoverySideEffects）、:169-176（evaluateQueuedGeneratedMediaAgentResult 入口判定）、:58（deadLetterSessionDelivery 死信兜底）。
- **可迁移**：一切 at-least-once 系统的崩溃恢复补投（消息平台/任务队列/通知系统）——"补投"默认是重复副作用，须先找"已可见"的证据再动。
- **去向**：**武器库**。

### d4. 噪音 vs 审计二分法（日志甄别先于限流策略）
- **本质**：认证失败日志先甄别性质再决定策略——仅无凭据重试属启动/配置抖动（限流合并），凭据不匹配与限流拒绝属安全审计事件（逐条必记）；注释把这条语义钉成原则原文。
- **锚证**：`src/gateway/server/ws-connection/connect-auth.ts:201-222`（shouldLimitMissingCredentialAuthLog 甄别）；`src/gateway/server/ws-connection/handshake-auth-log-limiter.ts:73-74`（"Only no-credential retries are startup/config churn. Credential mismatches and auth rate limits are security audit events and must log per attempt"）、:75-78（仅 authProvided==="none" 且 token/password_missing 才限流）。
- **可迁移**：一切日志治理——先分类"这是噪音还是审计"再动手限流；无差别限流会把攻击痕迹和启动抖动一起吞掉。
- **去向**：**武器库**。

## e) 反模式坑

### e1. test-utils 名不副实（vitest 依赖判据）
- **本质**：`*.test-utils.ts` 实为 vitest 测试套件非工具库（头注释自证"维持单一 Vitest 模块图"），`*.test-helpers.ts`/`*.test-mocks.ts` 通常才是真工具——判据=是否直接依赖 vitest（vi/expect）；统计测试只 grep `*.test.ts` 会漏掉一整片。
- **锚证**：`src/gateway/server-methods/agent.base.test-utils.ts:1`（头注释自证）；ONBOARDING #2（41/59 处 describe/it 实证）；真工具反例 `src/gateway/server/__tests__/test-utils.ts`（零 vitest 依赖）。
- **可迁移**：TS 仓测试规模统计/图谱扫描的命名甄别条款——文件名后缀的语义约定不可信，依赖关系才是判据。
- **去向**：**武器库**。

### e2. Sonnet 5 价格 Date.UTC(2026,8,1) 九月陷阱
- **本质**：促销价→标准价切换点硬编码 `Date.UTC(2026, 8, 1)`，JS 月份 0 基=九月一日不是八月——改这个常量的人最容易犯的错就是以为它是八月；定价默认值应用还有前提（provider 匹配且操作员未覆盖，"Provider catalog defaults must not replace explicit operator pricing"）。
- **锚证**：`extensions/anthropic/register.runtime.ts:108`（切换点）、:107（注释"introductory rate expires at the documented UTC month boundary"）、:109-119（双档常量）、:187-191（resolveAnthropicSonnet5Cost 按时选档）、:918-920（应用前提）。
- **可迁移**：一切 Date.UTC 硬编码时间闸+目录默认值与操作员配置的优先级设计。
- **去向**：**纯认知**。

### e3. persist 在 delivery 前的顺序反直觉
- **本质**：agent-turn 六阶段实际顺序里 persist(:429) 在 delivery(:492) 前——转录先持久化、出站目标后解析，与直觉"先解析目标再存档"相反；早期口径（618 行/顺序描述）也是错的，实测 712 行。
- **锚证**：`src/gateway/agent-turn/agent-turn-service.ts:429`（persistAgentSessionPhase）、:492（resolveAgentDeliveryPhase）；README 勘误 #1（712 行实测+顺序钉版）。
- **可迁移**：读任何 at-least-once 管线先核"持久化点在投递解析前还是后"——崩溃窗口语义完全不同；先 persist 意味着崩溃后可恢复重投，先 delivery 意味着可能丢。
- **去向**：**纯认知**。

### e4. 计数口径差一家族（文档宣称与实现差集）
- **本质**：本仓实测一族"文档/任务书口径 vs 源码清点差一"——agent-turn-service 712 非 618 行、core-descriptors 764/361 非 365、动作词表 56 非 57、GatewayRestartTransaction 18 非 17 方法、server-chat 全文件 1809 行非 1368（那是单函数体量口径）——凡引用计数先 awk/源码清点。
- **锚证**：README 勘误 #1/#2/#3/#4/#5 全家族（awk 清点为裁判）。
- **可迁移**：读高演化仓的通用纪律——数字以代码为准、注释只作考古（与 UCCL e11 注释-代码漂移家族互证：数值口径一律以常量/代码为准）。
- **去向**：**纯认知**。

## 去向汇总（终版）

| 去向 | 条目 |
|---|---|
| skill 候选 | a2（闭集词表治理）、a7（fd3 凭据传输）、c1（TS Compiler API 重扫）、d1（能力树合同闸） |
| 武器库 | a1、a3、a4、a5、a6、a8、a9、b5、c2、d2、d3、d4、e1 |
| 纯认知 | b1、b2、b3、b4、b6、e2、e3、e4 |

> 终版 **25 条**（a9/b6/c2/d4/e4）。锚抽验记录：cli-backend.ts:54（fd3 编号 env）、server-reload-contracts.ts:23-25（nextGatewayReloadGeneration）、bootstrap.ts:39-42（退出码 42-45）均 2026-11-20 回源码命中。
