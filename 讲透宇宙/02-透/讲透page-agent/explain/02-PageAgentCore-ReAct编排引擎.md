# 02 PageAgentCore.ts — ReAct 编排引擎

## 一、角色定位

`packages/core/src/PageAgentCore.ts`（638 行）是 page-agent 的大脑：不依赖具体 LLM 厂商、也不依赖浏览器形态的 ReAct 循环编排器。类头注释（:34-41）把循环定义为 observe（getBrowserState）→ think（LLM 调用，含 reflection 与 action）→ act（执行工具）三拍，包在 while(true) 里直到 done 或超步数。它继承 EventTarget 只暴露四个事件，可跑纯 Node 单测（PageController 以接口注入）；浏览器扩展与 npm 包在外层包装它（消费方：packages/page-agent/src/PageAgent.ts 与 extension 的 MultiPageAgent.ts/tabTools.ts）。

## 二、内部结构

状态字段：`history`（持久事件流，:70）与私有 `#states`（单任务内 totalWaitTime/lastURL/browserState，:87-94）分离；`#observations`（:84）是暂存队列。构造器（:96-145）：maxSteps 默认 40（:99）；LLM 的 retry/error 事件桥接进 history 与 activity（:106-130，AbortError 静默 :120）；customTools 增删覆盖工具表（:132-140，传 null 即删）；不开 experimentalScriptExecutionTool 就删 execute_javascript（:142-144）。

- **execute() 主循环**（:195-348）：重置状态与 AbortController（:216-227）→ 每步 observe（:241-242），组装 [system, user] 消息（:246-249）并 `toolChoiceName: 'AgentOutput'` 强制调宏工具（:258-261）；结果拆成 reflection 与 action 压入 history（:265-289）；done 则收尾返回（:299-311）；异常记 error 事件（:312-329）；step 超 maxSteps 失败退出（:332-344）；步间 waitFor(0.4)（:346）。
- **#packMacroTool()**（:359-442）：每个工具包成 `z.object({ [toolName]: tool.inputSchema })`（:362-364）再 z.union 成 action 字段（:366-374），外加 evaluation_previous_goal/memory/next_goal 三个可选字段（上游 thinking 已注释 :369）。description 只有一句 "You MUST call this tool every step!"（:377），对抗"模型只输出文本不调工具"。execute 内先查 abort（:381）、bind(this) 把 agent 传给工具（:414）、wait 时累计等待秒数否则清零（:429-433）。
- **#handleObservations()**（:510-547）：系统观察注入——累计等待 ≥3 秒警告（:512-516）；URL 变化记导航并 waitFor(0.5)（:519-524）；剩 5/2 步两档催促（:527-536）；统一 flush 进 history（:539-546）。
- **#assembleUserPrompt()**（:549-617）：选择性历史。`<agent_state>` 放 user_request 与步数/时间（:565-573）；`<agent_history>` 逐事件拼 step_N/observation/user_takeover，唯独 error 被跳过（:595-598 注释明说"主要供面板渲染，不进 LLM 上下文，避免瞬态错误污染推理"）；`<browser_state>` 放 header/content/footer，transformPageContent 可再加工（:606-608）。`#getSystemPrompt()`（:447-459）把 system_prompt.md（`?raw` 内联 :10）的 `Default working language: **English**` 正则替换成 中文/English（:452-456）。

配套：tools/index.ts 定义 8 个内置工具，execute 的 this 即 PageAgentCore（tools/index.ts:13-18）；done 的 execute 是空壳，收尾由主循环接管（:39-43）；wait 扣掉 LLM 调用耗时（:54-58）。autoFixer.ts 的 normalizeResponse 修复六类格式病：tool_call 名不是 AgentOutput、JSON 藏在 content 带一/两层包装、只有 action 层、缺 action 兜底 wait 1 秒、参数双重字符串化、单字段工具收到原始值自动装箱（autoFixer.ts:149-157）。

## 三、外部连接

import 三方：@page-agent/llms 的 LLM/Tool/InvokeError、chalk、zod/v4；本地：system_prompt.md?raw、tools、types、utils。向下只认 `PageController` 接口（:6，type-only import），core 包因此不引 page-controller 实现。事件边：LLM 的 retry/error 向上桥接（:106-130），自身 statuschange/historychange/activity 供 UI 层（面板渲染 history、activity 做瞬态提示）。

## 四、数据流

用户说"搜索某商品并记录价格"：execute 清空 history → 第 0 步 observe 拿到 BrowserState（可交互元素文本），#handleObservations 记下初始 URL → LLM 被强制调 AgentOutput 返回 `{evaluation_previous_goal, memory, next_goal, action: {input_text: {index: 5, text: "..."}}}` → 宏工具找到 input_text 执行（内部调 pageController.inputText）→ 结果与 reflection 一起进 history → 第 1 步提示里上一步以 `<step_1>` 复现、页面新状态以 `<browser_state>` 全量替换（error 被静默跳过）……直到模型调 done，#onDone 清高亮、藏遮罩、置 completed（:619-624）。

## 五、设计决策

**宏工具打包**是本文件最核心的取舍：多工具直出时弱模型容易忘调或格式走样，收拢成单一 union schema 工具+强制 toolChoice 后结构化输出成功率显著提升，代价是 schema 变大、校验错误难读——autoFixer 的 validateAction 就为补这个洞（给可读错误而非 union 报错）。**双信息流**+error 不进上下文是上下文卫生设计：LLM 看到被净化的世界。**选择性历史**没有摘要或滑动窗口，长任务上下文线性膨胀是已知局限（maxSteps 40 兜底）；stop() 与 execute 竞态靠每任务新建 AbortController（:216-219）化解。

## 六、新人提示

先看类头注释 30-59 行的双信息流定义，再对照 system_prompt.md 的 `<output>` 节（153 行）——宏工具 schema 与 prompt 的 output 示例是同一契约的两面，改一处必须同步另一处。加新工具：在 tools/index.ts 用 tool() 注册（execute 里 this 即 agent），并在 system_prompt 规则里补用法；工具名勿与 done 冲突（主循环对 done 有特判 :299）。坑：#observations 的 flush 发生在下一步开头而非 push 时（:183 注释），测试断言时序要留意；executeJavascript 用 eval 包裹（PageController.ts:378），默认不开是有意的安全姿态；改 #packMacroTool 字段名即改输出协议。
