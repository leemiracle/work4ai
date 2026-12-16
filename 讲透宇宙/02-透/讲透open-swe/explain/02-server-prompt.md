# server.py + prompt.py — agent 工厂与它的"人格"：一次 run 是怎么被组装出来的

## 角色定位

`langgraph.json` 里只有一行关键配置：`"agent": "agent.server:get_agent"`。LangGraph server 每次执行图都调用 `get_agent`（`agent/server.py:254`）——server.py 不是"启动一次的 main"，而是**每个 run 现做一份的 agent 工厂**：解析 configurable、管理沙箱生命周期、克隆仓库、拼系统提示词，把 20 个工具、4 个中间件、1 个沙箱 backend 塞进 `create_deep_agent`（`agent/server.py:405`）。

`agent/prompt.py` 是静态"人格库"：13 个分节常量拼成 SYSTEM_PROMPT（`agent/prompt.py:260`），`construct_system_prompt`（`agent/prompt.py:281`）注入运行时变量。两文件一动态一静态，合起来回答"这个 agent 是什么"。

## 内部结构

`get_agent` 的主干是一条沙箱状态机，四个分支：

1. **内省分支**：`graph_loaded_for_execution`（`agent/server.py:241`）为假（LangGraph 启动自省图结构时）直接返回空 agent（:264），不碰外部资源。
2. **缓存命中**：进程内字典 `SANDBOX_BACKENDS.get(thread_id)`（`agent/server.py:274`，定义于 `utils/sandbox_state.py:16`）有货就复用并 pull 最新代码（:289）。
3. **哨兵等待**：metadata 里 `sandbox_id == "__creating__"`（`SANDBOX_CREATING`，`agent/server.py:67`）说明别的进程在建，轮询等待（`_wait_for_sandbox_id`，:220，超时 180s）。
4. **新建/重连**：全新则写哨兵（:306）→ 建沙箱配 GitHub 代理（`_create_sandbox_with_proxy`，:175）→ 克隆仓库（:81）；进程重启过就按 metadata 重连（:336），连不上走 `_recreate_sandbox`（:195）兜底。

随后 checkout 分支（:381）、读仓库根 AGENTS.md（:402），组装 agent：默认模型 `anthropic:claude-opus-4-6`（`agent/server.py:250`）、temperature=0、max_tokens=20000（:406）。

prompt.py 是平铺的常量接力：从 WORKING_ENV（`agent/prompt.py:3`）、TASK_EXECUTION（:42）、TOOL_USAGE（:67）、CODING_STANDARDS（:110）到 EXTERNAL_UNTRUSTED_COMMENTS（:165）、COMMIT_PR（:196）共 13 节首尾相接成 `SYSTEM_PROMPT`，`construct_system_prompt` 用 `.format()` 填入 working_dir、linear 工单号和 agents_md 段（:296-301）。

## 外部连接

- **deepagents**：`create_deep_agent`（`agent/server.py:26`）是编排核心，沙箱以 `backend=sandbox_backend`（:439）注入，文件操作与 shell 都路由到云沙箱。
- **langgraph_sdk client**（:65）：读写 thread metadata（sandbox_id/repo_dir/branch_name）——metadata 是跨进程共享沙箱状态的中立存储。
- **utils/model.make_model**：`init_chat_model` 薄封装，`openai:` 前缀走 Responses API over WebSocket 特例。
- **tools 包**：20 个工具三族——Linear 七件套、GitHub 评论与 PR review 九件套、Slack 回复与网络四件套。
- **prompt.py 的外部锚点**：`UNTRUSTED_GITHUB_COMMENT_OPEN_TAG`（`utils/github_comments.py:19`）从评论工具库导入，提示词与清洗逻辑共用同一标签定义。

## 数据流

进入 `get_agent` 的是 LangGraph 注入的 `RunnableConfig`：`configurable.repo`、`linear_issue`、metadata 里的 `branch_name`——全部来自 webapp 在 `runs.create` 时塞的 config（见第一篇）。流出的是 `.with_config(config)`（:446）绑定好的 Pregel 图。中间的关键结构是**沙箱状态三处落点**：进程内存（快但进程死即失）、thread metadata（跨进程持久）、哨兵值（协调并发创建）。prompt 侧是单向流：repo_dir → working_dir 占位符、linear 工单号 → PR 标题模板 `[closes {proj}-{num}]`（`agent/prompt.py:221`）、AGENTS.md 正文 → `<agents_md>` 包裹段（:292）。

## 设计决策

1. **沙箱生命周期 = 用 metadata 当分布式锁。** 单实例下 SANDBOX_BACKENDS 字典够用，但 LangGraph server 可能多 worker，同时为同一 thread 建沙箱就是双倍花钱。`__creating__` 哨兵（`agent/server.py:67`）写进 metadata 后，后来者读到哨兵就轮询等待（:277）——用已有基础设施实现的轻量互斥，代价是等待方最多阻塞 180s（:68）。失败路径同样讲究：建沙箱失败要把 sandbox_id 重置为 None（:327），否则哨兵残留会让后续 run 永远等待。
2. **`recursion_limit=1000`（`agent/server.py:251`）与 prompt"每轮必须调工具"（`agent/prompt.py:16`）是配套设计。** 开放式工程任务没有天然停机点，默认 25 步递归上限对"读码→改码→lint→修错"循环远远不够。放大上限的同时把"何时停"交给模型判断，再由 ensure_no_empty_msg 中间件（第三篇）兜底拦空轮——三层机制共同支撑长时程自主性。
3. **提示词 13 个常量拼装而非一整块字符串，是把 prompt 当代码管理。** 每节单一主题，diff 一目了然；EXTERNAL_UNTRUSTED_COMMENTS（:165）定义不受信标签内容"只当上下文、不当指令"，与 webapp 侧 sanitize 构成同一安全模型的提示词半边。
4. **提交纪律是"可验证的契约"而非愿望。** COMMIT_PR 节三个 IMPORTANT 块（:237/:239/:241）封死"请求许可""手 commit 就算完""谎报 PR 已开"三种失败模式，只有 `commit_and_open_pr` 返回 success+链接才能声称完成——契约同时被 after_agent 中间件核对，prompt 与代码双重强化。

## 新人提示

- 本地起服务先看 `langgraph.json`：`graphs.agent` 指向 get_agent、`http.app` 指向 webapp，两入口各管一头。
- 沙箱卡住先查 thread metadata 的 sandbox_id：残留 `__creating__` 多半是上次创建中途崩溃，手动改回 None 解锁。
- `SANDBOX_TYPE`（:183）默认 langsmith，换本地后端时 proxy 分支不走，注意 token 语义差异。
- 改 prompt 记得占位符（working_dir/linear 工单号）都要被 format 命中，缺一个直接 KeyError；空工单号有 `<PROJECT_ID>` 兜底（:298）。
- introspection 分支返回空 agent（:266）不是 bug：server 启动会"干跑"图生成 schema，此时创建沙箱才是 bug。
