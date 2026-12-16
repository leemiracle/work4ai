# 02 · lib/codex.mjs：turn 完成推断——全仓最精巧的状态机

## 角色定位

`lib/codex.mjs`（1219 行）管理"与 Codex 的一轮对话"：向 app-server 发 turn/start，捕获事件流，产出最终答案/评审文本/文件变更/命令执行记录。它是插件与 Codex 语义距离最近的一层，核心难点不在发送而在**何时断定这轮真的完了**——Codex 的完成信号是多路异步的， naïve 监听单一事件必然出错。

## 内部结构

状态集中在 `TurnCaptureState`（L15-35 的 JSDoc 定义完整列出字段表）：`pendingCollaborations`/`activeSubagentTurns` 两个 Set（L325-326 初始化）跟踪未结清的协作与子代理线程；`finalAnswerSeen`、`completionTimer`、`bufferedNotifications`、`lastAgentMessage`、`reviewText`、`fileChanges`、`commandExecutions` 各司其职。

唯一出口是 `completeTurn(state, turn, options)`（L346）：normal 路径带真实 turn 对象，inferred 路径（L366-367）构造 `id: state.turnId ?? "inferred-turn"` 并 emitProgress 一条 "Turn completion inferred after the main thread finished and subagent work drained."（finalizing 相位）。

完成推断主体是 `scheduleInferredCompletion`（L373-391）：四重前置门——已 completed/已有 finalTurn/未见 finalAnswer 直接返回（L374-376），pendingCollaborations 或 activeSubagentTurns 非空也返回（L378-380）；随后挂 250ms 定时器（L382-390），**回调内再次全量复查四个条件**（L384-388，防窗口期状态漂移）才 `completeTurn(state, null, { inferred: true })`（L388），且 `unref()`（L390）保证定时器不阻进程退出。计时器由 `clearCompletionTimer`（L340-342）在每次 completeTurn 前清理。inferred 路径的 finalTurn 是手工构造的 `{id: turnId ?? "inferred-turn", status: "completed"}`（L359-364）。

## 外部连接

上游：codex-companion 的 executeReviewRun/任务执行器调它跑一轮。下游：直接消费 `lib/app-server.mjs` 客户端的通知流。事件契约：`item/agentMessage` 生命周期 completed 且相位 final_answer 时触发 finalizing 转换（L430、L440）；subagent turn start/end 增删 activeSubagentTurns（L509 add、L543 delete）；显式 `turn/completed` 通知直达 completeTurn（L552）；request 响应里的 turn 对象同样（L603）。

## 数据流

turn/start 发出 → 事件流灌入状态机：agentMessage delta 累积 lastAgentMessage、reasoning 摘要入数组、fileChanges/commandExecutions 收集 ThreadItem、`item/review` 到达时 `state.reviewText = item.review`（L450，review/start 流式方法的产物落点）→ 协作项 begin/end 维护 pendingCollaborations（L410 add、L412 delete）→ 终态三选一：显式 turn/completed / 主线程 finish 且子工作 drain / 250ms 推断兜底 → completeTurn 一次性交出 TurnCaptureState → 上游渲染（review 文本经 render.mjs 校验）。

## 设计决策

**250ms 兜底而非无限等**：显式完成信号可能永远不来（老版本 CLI/网络断），宁可推断完成也不挂死用户命令——低风险因为答案文本已在手。**老版本兼容静默降级**：thread/name/set 等调用遇 unknown variant 错误不抛出，吞掉继续——协议演化期的健壮性优先于严格性。**inferred 完成透明化**：emitProgress 明说"推断完成"，不伪装成显式信号，调试诚实。

## 新人提示

改完成逻辑先读 L15-35 的字段表 JSDoc，那是状态机的权威定义。测试 fake-codex-fixture 的行为模式（review-ok 等）就是为喂这状态机设计的；新增事件类型时同步查 app-server.mjs 的 optOutNotificationMethods（L36-41）——别让你的新通知被默认降噪关掉。与 job-control.mjs 的 inferLegacyJobPhase 存在 verifying 相位的重复启发（job-control.mjs L139-145），改一处记得评估另一处。
