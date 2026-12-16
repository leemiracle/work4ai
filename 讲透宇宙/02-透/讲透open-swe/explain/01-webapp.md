# webapp.py — 三平台 webhook 中枢：把 Linear/Slack/GitHub 翻译成一次 agent 运行

## 角色定位

`agent/webapp.py` 是 Open SWE 的"前门"。整个系统只有一个大脑（LangGraph server 里跑的 deepagents），但触发它的入口有三个聊天平台：Linear 工单、Slack 线程、GitHub issue/PR。webapp.py 的职责就是把这些形态各异的事件统一翻译成同一种东西——一次带 prompt 的 LangGraph run，或者一条排队消息。

挂载方式：`langgraph.json` 里 `http.app: "agent.webapp:app"` 把 FastAPI 实例（`agent/webapp.py:57`）直接挂进 LangGraph server 进程——它不是独立服务，而是与 agent 图同进程的"侧车路由层"，webhook 进来即可经 SDK（`LANGGRAPH_URL`，`agent/webapp.py:69`）派发 run。

## 内部结构

文件 1528 行，可以切成四块：

1. **三个 webhook 端点 + 健康检查**：`linear_webhook`（`agent/webapp.py:858`）、`slack_webhook`（`agent/webapp.py:991`）、`github_webhook`（`agent/webapp.py:1450`）、`/health`（`agent/webapp.py:1092`）。每个端点的骨架完全一致：验签 → 解析 → 过滤 → 放行后台任务。
2. **确定性 thread_id 生成器**：`generate_thread_id_from_issue`（`agent/webapp.py:234`，sha256）、`generate_thread_id_from_github_issue`（`agent/webapp.py:250`）、`generate_thread_id_from_slack_thread`（`agent/webapp.py:259`，md5 of `channel:ts` 再转 UUID）。
3. **忙线检测与排队**：`is_thread_active`（`agent/webapp.py:372`）读 thread 的 `status == "busy"`；`queue_message_for_thread`（`agent/webapp.py:416`）把消息写进 store 的 `("queue", thread_id)` 命名空间、key 为 `pending_messages`（`agent/webapp.py:434-435`），以列表追加保持 FIFO。
4. **四个 per-channel 处理器与 prompt 组装**：`process_linear_issue`（`agent/webapp.py:463`）、`process_slack_mention`（`agent/webapp.py:685`）、`process_github_issue`（`agent/webapp.py:1331`）、`process_github_pr_comment`（`agent/webapp.py:1236`），以及 `build_github_issue_prompt`（`agent/webapp.py:1119`）等纯文本组装函数。

## 外部连接

- **LangGraph SDK**（`get_client`）：threads.get/update、runs.create、store.get_item/put_item——排队、判活、派活全靠它。
- **Linear GraphQL API**：`fetch_linear_issue_details`（`agent/webapp.py:166`）回查工单全文，`react_to_linear_comment`（`agent/webapp.py:123`）打 👀 表情。
- **Slack Web API**（经 `utils/slack`）：验签、拉线程历史、回复。
- **GitHub REST API**（经 `utils/github_comments` 等库模块）：验签、评论、PR 上下文提取。
- **httpx**：抓 issue 描述里的图片 URL 转多模态 content block（`agent/webapp.py:618`）。

## 数据流

以 Linear 为例：webhook POST 到 `/webhooks/linear` → HMAC 验签失败即 401（`agent/webapp.py:870`）→ 过滤漏斗：非 Comment 事件丢（:880）、非 create 动作丢（:885）、botActor 丢（:894）、不带 `@openswe` 丢（:912）、org 不在 `ALLOWED_GITHUB_ORGS` 白名单丢（:956）→ 通过后 `background_tasks.add_task(process_linear_issue, ...)`（`agent/webapp.py:977`）立即返回 accepted。

后台任务里：回查工单全文 → 组 prompt（标题+描述+评论+触发人，`agent/webapp.py:602-611`）→ 算 thread_id → 判活。忙则入队（:658），闲则 `runs.create`（`agent/webapp.py:674`）并带 `configurable`（repo、linear_issue、user_email、source，:632-645）。GitHub 侧 PR 评论还有第五条路径：从分支名里用正则抽 UUID 恢复 thread_id（`agent/webapp.py:1265`），抽不到就用 `uuid.uuid5` 按 `owner/name/pr/N` 生成（:1276）。

## 设计决策

1. **确定性 thread_id 是整套幂等机制的基石。** 三个生成器全部是纯哈希函数——同一个 Linear issue 无论 webhook 重发多少次、谁评论、隔多久再来，都映射到同一个 thread_id。这意味着 LangGraph 侧的会话状态天然按"外部对象"聚合：续聊不用查映射表，恢复现场不需要额外存储。GitHub PR 分支名里嵌 UUID（`get_thread_id_from_branch`，`utils/github_comments.py:51`）更妙——分支名本身成了会话 ID 的持久化载体，人类在 PR 页面看到分支就能反查会话。
2. **排队机制防的是"双 agent 竞态"。** 用户在 agent 干活时连发两条评论，若直接 `runs.create` 会产生两个并发 run 读写同一份 thread 状态，或者被 multitask 策略打断当前工作。这里的解法是判活 + 入队：消息写进 store，由 agent 进程内的 `check_message_queue_before_model` 中间件（见本系列第三篇）在下一次模型调用前取走注入。生产者在 webapp、消费者在 agent 内部，跨进程解耦靠的就是 store 这个中立地带。
3. **过滤器链 + 快速返回是 webhook 的生存法则。** Linear/Slack 对 webhook 响应有秒级超时，重试还会造成重复投递。所以端点只做廉价的同步判断，重活全部甩给 BackgroundTasks；同时用 bot 前缀表（`agent/webapp.py:87-95`）挡掉自己发的消息，防止 agent 评论触发 agent 的自激发环。

## 新人提示

- 调试先看日志：每个分支都有 `logger.info/debug`（如 :647-649 的判活日志），串起完整决策链。
- 返回值里 `"ignored"` 带 reason、`"accepted"` 才进后台——排查"为什么没触发"先看响应体而不是 agent 日志。
- 触发词集合是 `OPEN_SWE_TAGS = ("@openswe", "@open-swe", "@openswe-dev")`（`utils/github_comments.py:18`），本地测试 @ 一个就行。
- `GITHUB_USER_EMAIL_MAP`（`agent/webapp.py:1291`）是硬编码映射：GitHub 登录名不在表里的用户会被直接跳过，贡献者接入前要先加映射。
- Slack 有个 `url_verification` 握手（`agent/webapp.py:1013-1015`），配置 Event API 时必须能过这一步。
