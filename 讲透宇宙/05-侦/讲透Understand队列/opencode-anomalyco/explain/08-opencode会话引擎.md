# 08 · opencode 会话引擎：processor、doom-loop 防线与虚拟域桥

> 本篇讲 `packages/opencode` 的会话执行面：`session/` 的流式处理器与门面、schema 包的 session-event 事件族、`project/instance-store` 的实例生命周期，以及 `effect/run-service` + `http://opencode.internal` 虚拟域桥。03 篇已讲 schema 事件内核的协议层设计，这里补"谁在驱动它们"。

## 一、角色定位

会话引擎分四层：

- **`src/session/processor.ts`**（718 行）：LLM 流事件的状态机——把 `LLMEvent` 逐个落到消息部件上，并在工具调用处设卡（doom-loop 检测）；
- **`src/session/session.ts`**（1018 行）：会话门面——CRUD、消息分页、部件增删，全部经 drizzle 落 SQLite；
- **`packages/schema/src/session-event.ts`**（521 行）：会话级事件类型字典（V2 事件源的一部分，03 篇的消费者视角）；
- **实例与运行时**：`project/instance-store.ts`（213 行）管"一个目录一个实例"的缓存与销毁；`effect/run-service.ts`（47 行）把任意 Effect 挂到 ManagedRuntime 上跑，并自动携带实例/工作区引用。

与上游（@031f82a）对照：fork 的 `session/` **删掉了** `projectors.ts`、`projectors-next.ts`、`session.sql.ts`（SQL 表搬到 core，见 session.ts:29-30 从 `@opencode-ai/core/session/sql` 导入 SessionTable/PartTable）与 `prompt/reference.ts`，**新增** `prompt/meta.txt`——投影逻辑向 core 收拢是 fork 的明确方向。V2 的真正驱动轮在 `packages/core/src/session/runner/llm.ts`（432 行），其头部路线图注释（llm.ts:62-91）用复选框自陈完成度："Persist assistant text and usage events incrementally"已勾、"Continue for compaction"未勾——V2 是进行时。

## 二、内部结构

### 2.1 processor：一个 Threshold 卡死循环

`DOOM_LOOP_THRESHOLD = 3`（processor.ts:29）。`process(streamInput)` 把 LLM 流交给 `handleEvent`（processor.ts:278 起），`Stream.tap` 逐事件处理、`Stream.takeUntil(() => ctx.needsCompaction)` 提前截断（processor.ts:643-645），返回三态 `Result = "compact" | "stop" | "continue"`（processor.ts:30）。

事件分派覆盖完整生命周期：`reasoning-start/delta/end`（processor.ts:280-314）、`tool-input-start/delta/end`（315-330）、`tool-call`（331）、`tool-result`（383）、`tool-error`（416）、`step-start/finish`（424/435）、`text-*`（486-533）、`finish`（534）。doom-loop 检测藏在 `tool-call` 分支：取最近 3 个部件，若**全部**是同一工具名、状态非 pending、且 `JSON.stringify(input)` 完全相等（processor.ts:356-366），就发起 `permission.ask({ permission: "doom_loop", always: [工具名] })`（processor.ts:372-379）——不是硬熔断，而是借权限系统询问用户；用户可选"always"永久放行该工具。

### 2.2 session.ts：门面与分页

消息读取是游标分页的 `while(true)` 循环，每页 50 条，倒序取再 reverse（session.ts:840-853）；`findMessage` 用同样的 newest-first 扫描找首个满足谓词的消息（session.ts:890-906）。`cancelBackgroundJobs` 会按 `job.id === sessionID || metadata.sessionId || metadata.parentSessionId` 三级匹配级联取消后台作业（session.ts:944-951）。Service.of 一次吐出 20+ 方法（list/create/fork/setTitle/setArchived/setAgentModel/setPermission/removeMessage/updatePartDelta 等，session.ts:908-936）。

### 2.3 session-event：事件字典

`schemas` 包里的 `session-event.ts` 用 `Event.define` 工厂铺开：AgentSwitched（L54）、ModelSwitched（L65）、Moved（L76）、Prompted（L87）、PromptAdmitted（L94）、ContextUpdated（L101）、Synthetic（L112，合成消息标记）；嵌套子命名空间 Session.Started/Ended 成对出现（L124/L162），Ended 带 cost 与 tokens 结构（L169-172）。Source 结构体带 text 字段（L18-21）用于溯源。这批类型是 V2 事件桥（event-v2-bridge）的词汇表——processor/session 发的 V1 事件在此对齐成 V2 形状。

### 2.4 instance-store 与 run-service

`InstanceStore.Interface` 六方法：load/reload/dispose/disposeDirectory/disposeAll/provide（instance-store.ts:20-27）。核心是 `Deferred` 缓存：同目录并发 load 共享一次 boot（instance-store.ts:33-43、72-77 失败即摘除缓存项）；boot 里 `project.fromDirectory` 解析 project+worktree 后 `bootstrap.run` 注入 InstanceRef（instance-store.ts:45-63）。销毁走双重校验（cache.get(directory) !== entry 则放弃，instance-store.ts:100-106），先跑 instance-registry 的 disposers 再发 `server.instance.disposed` 全局事件（instance-store.ts:79-98）。

`run-service.ts` 是两件小事：`attach/attachWith` 从当前 fiber 上下文捞出 InstanceRef/WorkspaceRef 重新 provide（run-service.ts:14-31），保证"在任何入口跑的 Effect 都带着实例身份"；`makeRuntime` 惰性建 ManagedRuntime——`rt ??= ManagedRuntime.make(Layer.provideMerge(layer, Observability.layer), { memoMap })`（run-service.ts:33-35），memoMap 正是 07 篇那 3 行全局共享缓存，效果是**多个 makeRuntime 的同名 Layer 只构建一次**。

### 2.5 虚拟域桥：http://opencode.internal

`opencode run` 非交互模式的 SDK 客户端不监听端口：自定义 `fetch` 直接 `import("@/server/server")` 拿 `Server.Default().app.fetch(request)`，baseUrl 填一个永远不出网的 `http://opencode.internal`（run.ts:943-956）。注释自陈动机："Local in-process mode... no external HTTP server is needed"（runtime.ts:733-734，`runInteractiveLocalMode` L735-740 同构）。TUI 侧二选一：显式 `--port/--hostname/mdns` 才走真实 URL+认证头，否则虚拟域 + `createWorkerFetch(client)`（tui.ts:234-249）。防卡死收益是双向的：管道/CI 场景没有"等端口就绪"的竞态，也不会残留监听进程。

## 三、外部连接

- processor 上游吃 `@opencode-ai/llm` 的流（processor.ts:27 `Usage, LLMEvent`），下游写 MessageV2 部件并调 permission（09 篇）；`permission: "doom_loop"` 与 agent 默认规则里的 `doom_loop: "ask"` 呼应（agent.ts:121）。
- session.ts 依赖 core 的 SQL 表（session.ts:29-30）与 Database 服务（session.ts:833），07 篇的迁移树就是这些表的家谱。
- instance-store 的 dispose 事件被 ACP/server 层消费；`InstanceRef/WorkspaceRef` 是 run-service 与整个 v2 层的"请求身份"载体。
- `--attach` 模式则真的连远端 server（run.ts:938-941 attachSDK），与虚拟域形成 local/remote 两极。

## 四、数据流（一轮工具循环）

用户 prompt → session 入库 → LLM 流开始 → processor 收 `text-delta` 增量更新 PartDelta 事件（session.ts:879-887 转发）→ `tool-call` 到达：先落库为 pending，执行前过 doom-loop 卡（最近 3 部件同工具同输入？）→ 过权限 ask → 工具执行（09 篇）→ `tool-result` 回填状态 → step-finish 累计 usage → finish 决定 Result：continue 则由上层（V1 循环或 V2 runner）再发下一轮 provider turn；compact 则触发压缩。V2 runner 的续轮控制用 TurnTransition 错误类型表达：ContinueAfterCompaction / ContinueAfterOverflowCompaction（runner/llm.ts:152-166），overflow 后只许重建一次（llm.ts:361 die 防循环恢复）。

## 五、设计决策与批判

1. **doom-loop 用权限系统而非硬限制**：阈值 3 极小（三次相同调用即触发），但处置是"问用户"而非"杀循环"（processor.ts:372-379）。好处是误判可放行且 always 可持久化；坏处是非交互模式只能靠规则预设——所以 run.ts:430-448 直接 deny question/plan_enter/plan_exit（见 09 篇），两种模式两套答案。
2. **虚拟域是"进程内优先"的极致**：连 fetch 都不落网络栈，代价是 server 代码必须无副作用可重入；`opencode.internal` 这个域名刻意不可解析，误用真发请求会立刻 DNS 失败暴露。
3. **双代并存的真实分工**：V1（processor/session.ts）是当下产品路径，V2（core runner）按路线图逐片替换（llm.ts:62-91 复选框）。fork 删 projectors 而保 processor，说明"投影进库"先行迁移，"执行循环"后迁——读代码时先确认自己在哪一代。
4. **run-service 的 memoMap 共享**是隐性全局状态：跨实例的 Layer 若被 memo 命中，实例隔离会被悄悄打破——InstanceRef 的 provide 顺序因此必须晚于 Layer 构建（attach 在 run 时而非 build 时，run-service.ts:38-45）。

## 六、新人提示

- 调 doom-loop：连续 3 次**输入完全一致**才触发，参数差一个空格都算新调用（processor.ts:360-366 的 JSON.stringify 比较）。
- 读会话历史别全量 load，走 `messages({limit})` 或 findMessage 的分页路径（session.ts:830-853）；大 session 全量读会拖垮 DB。
- `server.instance.disposed` 是清理钩子的唯一信号（instance-store.ts:81-92），插件想做实例级清理应订阅它而非自己 hook 进程退出。
- 排查"run 命令为何没有端口"：这是特性不是 bug——查 runtime.ts:733 的注释与 tui.ts:234 的 external 判定。
