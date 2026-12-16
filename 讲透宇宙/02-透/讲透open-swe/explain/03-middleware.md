# middleware/ 四件套 — 包夹模型调用的规则层：队列、空轮拦截、PR 兜底与错误驯化

## 角色定位

`agent/middleware/` 四个文件各卡在 agent 循环的一个切点上，合起来是 agent 的"非功能需求层"：业务逻辑在工具里，**横切规则**——排队消息怎么进对话、模型空转怎么办、忘开 PR 怎么兜底、工具炸了怎么不崩——收拢在这里。注册处在 server.py 组装 agent 的四行（`agent/server.py:440`）：`ToolErrorMiddleware()`、`check_message_queue_before_model`、`ensure_no_empty_msg`、`open_pr_if_needed`，经 `__init__.py` 统一导出（`agent/middleware/__init__.py:1`）。

四个切点沿生命周期分布：工具调用被包裹（wrap）、模型调用前查队列（before_model）、模型调用后拦空轮（after_model）、agent 结束后兜底开 PR（after_agent）。全是 langchain AgentMiddleware 框架的标准插槽，Open SWE 只是把每类风险放到离它最近的位置处理。

## 内部结构

**check_message_queue.py**：`@before_model` 装饰的 `check_message_queue_before_model`（`agent/middleware/check_message_queue.py:48`）。每次模型调用前，在 store 的 `("queue", thread_id)` 命名空间读 `pending_messages`（:79）——与 webapp 生产端的 key 完全对称。读到后**先删队列再处理**（:94），组装成一条 `role: "user"` 的新消息（:124）合入 state；带图片载荷经 `_build_blocks_from_payload`（:29）转多模态块。

**ensure_no_empty_msg.py**：`@after_model` 的 `ensure_no_empty_msg`（`agent/middleware/ensure_no_empty_msg.py:51`）盯最后一条模型消息，四个判定函数撑起两级分支：完全空（无文本无工具调用）→ 伪造 `no_op` 调用（:67）；只有文本没工具调用 → 伪造 `confirming_completion`（:91）。豁免：已调 `commit_and_open_pr`（:19）、已发过消息（:26）或已确认完成（:37）。

**open_pr.py**：`@after_agent` 的 `open_pr_if_needed`（`agent/middleware/open_pr.py:68`）。倒序翻消息找 `commit_and_open_pr` 的工具结果（:48）：payload 含 `success` 说明工具已成功，跳过（:89）；否则查沙箱未提交/未推送变更（:120），有则 checkout→add→commit→push（:153）→ `create_github_pr`（:168）。分支名优先用 metadata，否则 `open-swe/{thread_id}`（:140）。

**tool_error_handler.py**：`ToolErrorMiddleware` 继承 AgentMiddleware（`agent/middleware/tool_error_handler.py:64`），同步 `wrap_tool_call`（:74）与异步 `awrap_tool_call`（:90）双实现：异常经 `_to_error_payload`（:46）转 JSON，包成 `status="error"` 的 ToolMessage（:84）。

## 外部连接

- **LangGraph store**：队列持久层，生产端在 webapp（跨进程），消费端在这里（进程内）。
- **langchain.agents.middleware 框架**：装饰器、AgentMiddleware 基类、ToolCallRequest 类型。
- **utils/github 与 sandbox_state**：open_pr 的 git 操作经同步函数 + `asyncio.to_thread` 执行，沙箱句柄由 `get_sandbox_backend` 取。
- **utils/authorship**：PR 正文加协作说明、commit 加 co-author（:100）。
- **tools 体系**：三个"通知工具"名与 prompt.py 清单一字不差——prompt/工具注册/中间件判定三处共享同一命名契约。

## 数据流

排队消息的一生：用户在 agent 忙时评论 → webapp 判活后 `store.put_item` 写队列 → 本轮工具调用结束 → 下次模型调用前中间件 `aget` 取出、`adelete` 清空 → 拼成 content blocks → 以 user 消息 append 进 messages → 模型连同队列内容一起看到。错误路径短得多：工具抛异常 → wrap 层截获 → error ToolMessage 回到对话 → 模型读到原因自行调整。空轮路径：模型输出裸文本 → after_model 判定无豁免 → 注入 confirming_completion 的 tool_call+ToolMessage 对 → 循环延续。

## 设计决策

1. **排队消费者放在 before_model 而非散在业务里，是"消息只能在唯一合法位置进入对话"的体现。** agent 的 state 在模型调用间隙才稳定，运行中从外部往 messages 塞消息不安全也无必要——before_model 是框架保证的、模型看到世界前的最后 hook。生产者（webapp）不必知道 agent 内部结构，消费者不必知道消息来自哪个平台，store 队列是两者唯一的契约面。
2. **"先删后处理"（:94）防重复消费**：中间件可能在一次 run 内多次触发，先清队列保证每条消息只注入一次——在"webhook 至少投递一次"的现实里是轻量幂等闸门；配合生产端列表追加（FIFO），顺序有保证。
3. **`no_op`/`confirming_completion` 是两个不存在的工具**——tools 目录里没有实现，是中间件伪造的幻影调用。作用有二：给最后一条模型消息补上 tool_calls，维持"每条 assistant 工具调用必有 ToolMessage 回应"的消息图不变量；借 ToolMessage 提示文案把"我想结束了"翻译成"请确认真的完成了"。两级设计：完全空转是失能（no_op 拉回任务），有文本没动作是疑似提前收工（confirming_completion 质询）。
4. **open_pr_if_needed 是纵深防御的最后一层，且三重幂等**：prompt 层已用"必须调 commit_and_open_pr"施压（`agent/prompt.py:59`），中间件只兜漏网之鱼；payload 含 success 即跳过、无变更即跳过（不空开 PR）、分支已存在则 plain checkout 不 reset（:142，不覆盖他人工作）。失败只 log 不抛（:180）——兜底层自己崩掉会陪葬整个 run。
5. **错误驯化是长时程运行的前提。** recursion_limit=1000 意味着一次 run 可能有几百次工具调用，任何一次未捕获异常都让全部工作白费。异常转成模型可读的 error payload，把"崩溃"降级成"一次失败的工具结果"，模型有机会自纠。

## 新人提示

- 排队不生效先查两端 key 对称：生产端 `("queue", thread_id)` + `pending_messages`（webapp :434），消费端同名（:79）；再看 thread 是否真 busy——闲线程的消息直接进 run，不经过队列。
- `wrap_tool_call` 是同步方法，别在里面用 asyncio 原语；异步逻辑走 `awrap_tool_call`。
- 改豁免名单要同步改 prompt.py 工具说明，否则模型会困惑"为什么有时不被拦截"。
- open_pr 兜底走 GitHub App installation token（:103），与 agent 工具的用户 token 是两条通道，权限分开排查。
- 中间件无显式优先级，生效顺序即 server.py:440 列表顺序，加新件想清楚插在哪。
