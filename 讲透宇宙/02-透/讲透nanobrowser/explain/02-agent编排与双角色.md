# 02 · agent 编排与双角色

`agent/executor.ts`（435 行）+ `agents/` 四件套构成本仓的"大脑"：Executor 是编排中枢，planner 与 navigator 是仅有的两个真角色，errors.ts 是错误分类学。README 宣传的 "multi-agent system" 落到源码就是**双 agent + 逐 step 主循环**。本篇讲透装配链、主循环、LLM 兼容层，并甄别 Validator/Synthesizer 两处幽灵。

## 一、角色定位

`executor.ts:38` `class Executor` 是唯一对外编排器：持有双 agent、AgentContext、消息与事件管理器（`executor.ts:39-45`）。`base.ts:35` `BaseAgent<T extends z.ZodType>` 抽象基类管 LLM 调用与输出解析（抽象方法 `execute()`，`base.ts:203`）；`planner.ts:48` PlannerAgent 与 `navigator.ts:75` NavigatorAgent 分别实现。errors.ts（314 行）7 错误类 + 6 判定函数，把各家 LLM SDK 异构报错归一。

## 二、内部结构

**装配链**（`executor.ts:46-90`）：MessageManager → EventManager → AgentContext（`:58`）→ prompt → ActionBuilder → `NavigatorActionRegistry`（`navigator.ts:41`）→ 双 agent，末了 `initTaskMessages`（`:89`）；plannerLLM 缺省回落 navigatorLLM（`:55-56`）。

**主循环**（`executor.ts:128-230`）：每轮先 `shouldStop()`（`:152`，pause 态 200ms 自旋）；planner 触发条件 `nSteps % planningInterval === 0 || navigatorDone`（`:157`，默认 3，`types.ts:33`）；随后 `navigate()`（`:168`）。终态四分支：TASK_OK（`:179-185`）/ 步数耗尽 FAIL（`:186-193`）/ CANCEL（`:194-198`）/ PAUSE（`:200`）；finally 按开关持久化历史（`:222-225`）。**runPlanner**（`:235-272`）：非首轮先注入 state 消息（`:241`），plan 插到 state 之前（`:250`）；六类致命错误上抛（`:255-263`），其余进失败计数（`:265`）。**navigate**（`:274-314`）前后各查 paused/stopped，成功清零计数（`:291`）。

**BaseAgent 兼容层**：`setWithStructuredOutput`（`base.ts:107-119`）对 deepseek-reasoner/r1（`:108`）与 Llama API（`:113-115`，注释明言走 manual JSON extraction）返回 false；`invoke`（`base.ts:121-200`）在 structured output 报 "is not valid JSON" 时手动抢救（`:162-171`），关闭时 `removeThinkTags`+手动抽取（`:217-226`）。

**双 agent 差异**：Planner zod schema 七字段（`planner.ts:22-44`），`done`/`web_task` 双态容错（`:25-32`）；不带 vision 时剥掉末条 state 消息的图像（`:62-78`）；文本字段过 `filterExternalContent` 清洗（`:86-90`）。Navigator 覆写 `invoke`（`navigator.ts:93`）——zod 太复杂，先 `convertZodToJsonSchema`（`:90`，注释 `:89`）再喂 structured output；空 content 带 tool_calls 取首个兜底（`:142-150`）。`fixActions`（`:335`）三级：数组滤 null→字符串解析→jsonrepair→包数组。

## 三、外部连接

`AgentContext`（`types.ts:36`）是共享总线：AbortController（`:60`）、options、消息/事件/历史/actionResults 全挂上面。事件按 `Actors` 枚举发往 side panel（`executor.ts:136`）；动作下沉 actions 与 BrowserContext；每步 push `AgentStepRecord`（`navigator.ts:264-265`）；analytics 埋点四类（`executor.ts:139/185/193/198`）。

## 四、数据流

一轮 step：`addStateMessageToMemory`（`navigator.ts:173`，实现 `:275-313`，`:303` 注释对比 python 版全清 vs TS 版只清已入记忆项）→ `invoke` 拿动作 → 删 state 消息 + 写模型输出（`:200-201`，即用即弃防膨胀）→ `doMultiAction`（`:366-459`）。多动作前算页面 path hash（`:373`），后续带索引动作遇页面冒新元素（子集检查失败 `:392-407`）即中断——**多动作原子性靠 DOM 指纹守护**；动作间睡 1 秒（`:431`）；单步错误超 3 整步报废（`:446-448`）。done 闭环：navigator 报 done → 下次 planner 验证（`executor.ts:112-121`）→ TASK_OK。重放线：`replayHistory`（`executor.ts:370-433`）→ `executeHistoryStep`（`navigator.ts:551`）→ `updateActionIndices`（`:630-677`）重映射旧索引。

## 五、设计决策

**幽灵甄别**：AGENTS.md:85-87 的 Validator 无源码（Actors 枚举 `event/types.ts:1-6` 仅四值）；Synthesizer 全仓 grep 零命中、executor.ts 亦无提及——真实遗迹是 `executor.ts:170-172` 注释，Navigator 完成信号由下次 planner 验证，验收职责并入 planner re-plan 循环。

**致命/可容忍错误分流**：Auth/BadRequest/Forbidden/URLNotAllowed/RequestCancelled/ExtensionConflict 六类上抛终止（`executor.ts:255-263` 与 `navigator.ts:226-238` 两处同构清单）；其余 LLM 抖动进计数给自愈机会。判定靠文本启发式（`errors.ts:98-125` 查 ' 401'/'api key'，`:144-174` 连 response_format+json_schema 组合都查——为不支持 json_schema 的模型准备的降级信号）。

**LLM 三级降级**：原生 structured output → tool_calls 兜底 → 手动 JSON 抽取；接新模型可能要改 `base.ts:107-119` 黑名单。**stop 优雅窗**：`AgentContext.stop()` 延迟 300ms 才 abort（`types.ts:96-98`），给 in-flight 请求留落地时间。

## 六、新人提示

调步频看 `types.ts:23-34`（maxActionsPerStep=10/planningInterval=3/useVision=false），background 会用 generalSettings 覆盖。加新 action 动三处：ActionBuilder、schema（`navigator.ts:62-68`）、执行体。errors.ts 判定函数与 instanceof 链是两份手写清单，改一处易漂移。state 消息即用即弃，模型输出与 plan 永久累积。`follow_up_task` 后历史仍用 `this.tasks[0]`（`executor.ts:225`）作会话标题。
