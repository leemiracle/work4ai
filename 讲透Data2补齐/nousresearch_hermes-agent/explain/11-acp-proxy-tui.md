# 11 · 三件外围：ACP 适配器 + OpenAI 兼容代理 + tui_gateway

## 角色定位

这一篇覆盖 Hermes 的三个"协议转换器"，各自把同一个 agent 内核对准一种外部生态：

- **acp_adapter**：把 Hermes 包装成标准 ACP（Agent Client Protocol，pip 包 `agent-client-protocol==0.9.0`，pyproject.toml:183 可选依赖）agent——任何 ACP 客户端（Zed 等编辑器）都能把 Hermes 当后端助理用。
- **hermes_cli/proxy**：一个极简 OpenAI 兼容 HTTP 代理，把本地 `/v1/*` 请求转发到 Nous Portal 或 xAI 上游，沿途替换凭证——让任何讲 OpenAI 协议的工具"免费"用上 Hermes 管理的 OAuth 凭证池。
- **tui_gateway**：TUI/桌面共用的 JSON-RPC 网关进程，9405 行 server.py 里 78 个方法处理器组成 agent 内核之上的会话/渲染/斜杠命令编排层。

图谱第 11 层"命令行 CLI 与 ACP 适配"收录前两者，tui_gateway 横跨第 11/12 层（它同时是 TUI 的服务端）。三者共享同一事实：**Hermes 的价值在 agent 内核，外围全部是薄转换层**。

## 内部结构

### acp_adapter/（11 文件，约 5123 行）

核心是 `server.py`（2042 行）的 `HermesACPAgent(acp.Agent)`（server.py:446 起，1597 行类体，46 个方法）。方法分五组：生命周期（`on_connect`/`initialize`/`authenticate`/`new_session`/`load_session`/`resume_session`/`cancel`/`fork_session`/`list_sessions`）、消息主循环（`prompt` 及一众 `_history_*` 回放辅助——把 Hermes 内部会话历史翻译成 ACP 的 message/thought/toolcall 事件序列）、斜杠命令（`_handle_slash_command` 分发 `_cmd_help`/`_cmd_model`/`_cmd_tools`/`_cmd_context`/`_cmd_reset`/`_cmd_compact`/`_cmd_steer`/`_cmd_queue`/`_cmd_version` 九个内置命令）、模型/模式切换（`set_session_model`/`set_session_mode`/`set_config_option`）、用量与溯源（`_build_usage_update`/`_send_usage_update`/`_provenance_meta`/`_schedule_session_mcp_servers`）。卫星模块各管一段：`session.py`（623 行）会话状态映射、`tools.py`（1291 行）Hermes 工具到 ACP 工具的形状转换、`events.py`（279 行）事件桥、`edit_approval.py`（286 行）文件编辑审批策略（`_edit_approval_policy_for_state`）、`permissions.py`（168 行）权限映射、`provenance.py`（127 行）来源标记、`auth.py`（79 行）、`entry.py`（266 行，注册为控制台脚本 `hermes-acp`，pyproject.toml:275）。

### hermes_cli/proxy/（5 文件，610 行）

`server.py`（296 行）开篇 docstring 定性："intentionally minimal: it does NOT mediate, log, transform, or rewrite... It's a credential-attaching forwarder"——监听 `http://127.0.0.1:8645/v1/<path>`（DEFAULT_PORT，server.py:51），剥 hop-by-hop 头（`_HOP_BY_HOP_HEADERS` 集合连 `authorization` 一起剥掉再注入新 bearer，server.py:41），SSE 流式原样回传。适配器接口在 `adapters/base.py`（108 行，`UpstreamAdapter`/`UpstreamCredential`）：

- **NousPortalAdapter**（nous_portal.py:44）：上游 `inference-api.nousresearch.com`，路径白名单 4 条——`/chat/completions`、`/completions`、`/embeddings`、`/models`（nous_portal.py:34-40），注释明说"其余 404，防止野客户端向上游漏怪请求"；凭证状态机要 `agent_key` 或 `refresh_token + access_token` 二者其一（nous_portal.py:70 附近），跨进程令牌刷新由 `resolve_nous_runtime_credentials` 统一管。
- **XAIGrokAdapter**（xai.py:31）：白名单 5 条——多出 `/responses`，注释点破原因"Hermes 原生 xAI runtime 用 codex_responses 模式"（xai.py:20-28）；凭证走 `CredentialPool` OAuth 池（pool.select() 选择、耗尽时报 `hermes auth add xai-oauth`）。

两个适配器的**白名单差异就是它们全部的语义差异**——其余行为（锁、流式、错误 JSON 形状 `_json_error` 的 OpenAI 风格 error 包装）共享自基类与 server。

### tui_gateway/（7 文件，10560 行）

`server.py` 9405 行是巨物，但组织方式聪明：`def method(name)` 装饰器（server.py:798）是个三行闭包，把 handler 塞进模块级 `_methods` 字典就完事——78 个 `@method("session.create")` 风格的**匿名注册表**（首个 server.py:3358），没有 handler 类、没有路由表、没有 if-else 长链。`handle_request`（server.py:823）做 JSON-RPC 规范化（`_normalize_request` 校验 id/method/params 三件套）后查表分发。

第二根支柱是 `_SlashWorker`（server.py:228）：**持久化的 HermesCLI 子进程**专跑斜杠命令。构造即 `subprocess.Popen([sys.executable, "-m", "tui_gateway.slash_worker", "--session-key", key, "--model", model])`（server.py:243-252），两个 daemon 线程分别泵 stdout（按行 `json.loads` 进 `stdout_queue`，流结束放 `None` 哨兵）与 stderr（环形缓冲只留尾部 80 行 `stderr_tail`）；`run()` 以自增 `_seq` 做请求 id，进程死掉时 `poll()` 守卫抛 "slash worker exited"。会话销毁路径对 `_SlashWorker.close()` 的调用是幂等的（poll()-guarded，server.py:426 注释）。`entry.py`（298 行）装配、`transport.py`（219 行）定义 `StdioTransport`/`bind_transport`/`current_transport` 传输抽象（stdio 与 WS 可换）、`ws.py`（326 行）WebSocket 侧、`event_publisher.py`（126 行）+ `render.py`（49 行）事件出口，`slash_worker.py`（137 行）是子进程端 main。

文件顶部还有一段 **panic hook**（server.py:52 `_CRASH_LOG = ~/.hermes/logs/tui_gateway_crash.log`）：网关在 TUI 会话里崩溃不留遗骸（stdout 是 JSON-RPC 管道、stderr 泵不到根 logger、子进程退出前来不及 flush），所以装 `sys.excepthook` 把未捕获异常全量追加进崩溃日志并向 stderr 重发一行摘要——注释点名这是 voice-mode 语音合成中途退出网关那次事故的直接产物。

## 外部连接

- **acp_adapter → ACP 生态**：经 `agent-client-protocol` SDK 对外，import `acp.schema` 的 20 余个类型（AgentCapabilities/ImageContentBlock/ForkSessionResponse…）；对内直连 Hermes agent 与会话存储。
- **proxy → 上游 API**：Nous Portal inference API 与 xAI 公共 API；凭证依赖 `hermes_cli` 的 auth 体系（`resolve_nous_runtime_credentials`、CredentialPool、quarantine 隔离态）。本地消费方是任何 OpenAI SDK 指向 `localhost:8645` 的程序。
- **tui_gateway → 双前端**：TUI（ui-tui/src/gatewayClient.ts）与桌面（HermesGateway）都讲它的 JSON-RPC 协议；transport 层让 stdio（TUI 子进程内嵌）与 WS（桌面/远程）共用同一 handler 集。
- **tui_gateway → agent**：`_SlashWorker` 以子进程形态调用 HermesCLI；server.py 主体直接驱动 agent 内核跑对话轮次。

## 数据流

ACP 一轮对话：ACP 客户端 `session/prompt` → HermesACPAgent.prompt → 内部 agent 执行 → events.py 把 Hermes 事件流映射为 ACP 的 `AgentMessageChunk`/`AgentThoughtChunk`/工具更新 → 用量更新（`_schedule_usage_update` 节流上报）→ 会话结束 `_send_session_info_update`。代理一轮：客户端 POST `localhost:8645/v1/chat/completions` → 白名单校验（4 或 5 条）→ 适配器取凭证（锁内刷新/池选）→ 头过滤+换 bearer → aiohttp 转发 → SSE 逐块回传。TUI 一条斜杠命令：用户键入 `/model` → gateway 的 `session.*` 方法 → `_SlashWorker.run("model")` → 子进程 stdout 出 JSON 行 → 泵线程入队 → server 拿结果回 TUI；整个网关崩溃则 panic hook 先落盘再让进程死，TUI 侧从 Activity 面板看到 stderr 摘要。

## 设计决策

1. **ACP 用 SDK 基类继承**（`acp.Agent`）：协议版本 0.9.0 钉死（pyproject.toml:183），方法覆盖面交给 SDK 演进——HermesACPAgent 46 方法里近半是 `_history_*` 翻译层，说明协议映射才是工作量大头。
2. **proxy 刻意不做事**：docstring 的"四个 NOT"是设计宣言——转换层每加一条逻辑就多一类 bug、多一分上游耦合；白名单是唯一防线，且两个适配器差异显式收在各自的 `_ALLOWED_PATHS` 常量里，一眼可比。
3. **匿名注册表而非 handler 类**：tui_gateway 的 78 个 `@method` 让 server.py 巨而不乱——新增方法十行内闭环（装饰器+函数），删除方法 grep 一个装饰器名。代价是文件不可通读，必须按方法名检索。
4. **斜杠命令外置子进程**：斜杠命令本质是 CLI 逻辑（配置、模型切换、技能管理），放网关进程会引入 CLI 依赖污染；持久子进程（而非每次 spawn）摊平启动成本，环形 stderr 缓冲给足排障信息又不吃内存。
5. **panic hook 亡羊补牢**：生产事故（voice-mode 崩溃）直接催生 forensics 机制——TUI 网关的 stdout 被协议管道独占这一架构事实，决定了常规日志手段全部失效，excepthook 是唯一残留出口。
6. **传输抽象（transport.py）最小化**：只有 bind/current/reset 三个操作加 `Transport` 协议，不给未来预留多余接口——stdio/WS 两种现实需求刚好撑起抽象，不多不少。

## 新人提示

- 读 tui_gateway/server.py 永远从 `grep '@method'` 开始，按方法名跳读；通读 9405 行会迷失。
- `_SlashWorker` 的 stderr 只保留尾 80 行（server.py:265），复现问题要趁早看 `stderr_tail`，子进程重启即丢。
- proxy 排查 404 先对照两个适配器的 `_ALLOWED_PATHS`——最常见事故是新端点忘了进白名单（nous 与 xai 列表不同步）。
- ACP 调试入口是 `hermes-acp` 命令（acp_adapter/entry.py），本地起一个标准 ACP 客户端（如支持的编辑器扩展）比手写 JSON-RPC 快。
- tui_gateway 崩了先看 `~/.hermes/logs/tui_gateway_crash.log`——panic hook 的存在意味着"没有日志"不再成立。
- 三个组件都不该加业务逻辑：ACP 加逻辑去 agent 内核、proxy 加逻辑违背设计宣言、gateway 加非会话逻辑去 hermes_cli——这层的价值恰恰是薄。
