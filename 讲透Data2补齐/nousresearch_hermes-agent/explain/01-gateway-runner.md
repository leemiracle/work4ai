# 01 · gateway/run.py —— GatewayRunner：多平台消息网关的总控大脑

## 一、角色定位

`gateway/run.py` 是 hermes-agent "常驻服务形态"的中枢：15948 行、单个 `GatewayRunner` 类横跨 L1895-15279（图谱口径 172 方法）。如果说 `run_agent.py`（见第 2 篇）是 agent 的一次性"大脑"，那 GatewayRunner 就是把大脑接入 Telegram/Discord/WhatsApp 等聊天平台的"脊椎+神经节"——它管理所有平台适配器的生命周期、会话租约、流式消费、排队与中断，把异构平台的原始事件统一翻译成对 `AIAgent.run_conversation` 的调用。

它与 CLI 是同一 agent 的两种宿主形态：CLI（第 3 篇）是人在终端的交互壳，GatewayRunner 是 7×24 后台守护，`hermes gateway` / systemd 服务由它启动（模块尾部 `main()` L15915）。

## 二、内部结构

**继承三分身**：`class GatewayRunner(GatewayAuthorizationMixin, GatewayKanbanWatchersMixin, GatewaySlashCommandsMixin)`（run.py:1895）——授权、看板监听、斜杠命令各自拆成 mixin 文件（gateway/authz_mixin.py、kanban_watchers.py、slash_commands.py），主文件只保留消息管线本体。类头还挂了一组类级默认值（run.py:1903-1918），注释明言是为了"测试里部分构造不炸属性访问"——15948 行 god-file 对可测性的妥协。

**构造（__init__，run.py:1920）**装配五类状态：
- 适配器表 `self.adapters: Dict[Platform, BasePlatformAdapter]`；
- 会话存储 `SessionStore`，并把 `tools.process_registry` 的活动进程探测注入（run.py:1946 附近），实现"有后台进程在跑的会话禁止 reset"的保护；
- 投递路由 `DeliveryRouter`；
- 短暂配置（prefill 消息、ephemeral system prompt、reasoning/service_tier/busy 模式/restart drain 超时/兜底模型）——注释强调"仅注入 API 调用、从不持久化"；
- 模块级弱引用 `_gateway_runner_ref`，供适配器回查运行器。

**文件骨架**：类定义前是约 1750 行模块级辅助函数（如瞬态网络错误判定 `_is_transient_network_error` L143、事件循环异常处理器 `_gateway_loop_exception_handler` L187、密钥脱敏 `_redact_gateway_user_facing_secrets` L222、历史重建 `_build_gateway_agent_history` L578、运行时 kwargs 解析 `_resolve_runtime_agent_kwargs` L1227、兜底 provider 探测 `_try_resolve_fallback_provider` L1297）；类结束后还有计划停止观察器 `_run_planned_stop_watcher`（L15282）、cron 心跳 `_start_cron_ticker`（L15371）和 `main()`（L15915）。

**关键方法群**：启动 `start()` L4462 / 停止 `stop()` L5602；适配器工厂 `_create_adapter()` L5965；消息主管线 `_handle_message()` L6203；带 agent 会话执行 `_handle_message_with_agent()` L7683；后台任务 `_run_background_task()` L9752、进程观察 `_run_process_watcher()` L11681；代理模式 `_run_agent_via_proxy()` L12472 与本体 `_run_agent()` L12758。

## 三、外部连接

- **下游大脑**：`_run_agent` 在 L12789 `from run_agent import AIAgent` 延迟导入并在线程池里跑（run.py:12758 docstring："This is run in a thread pool to not block the event loop"）——网关事件循环与阻塞的 agent 循环靠线程池解耦。
- **平台插件注册表**：`_create_adapter` 先查 `gateway.platform_registry`（插件平台），失败才落到内置 if/elif 链（run.py:5987-5998）；注册失败时明确拒绝静默降级到内置（因为插件平台根本没有内置实现，run.py:6003 注释）。
- **配置层**：`gateway/config.py` 的 `GatewayConfig`（L495-749）聚合 `PlatformConfig`/`HomeChannel`/`SessionResetPolicy`/`StreamingConfig` 一族 dataclass。
- **插件钩子**：`_handle_message` 在鉴权**之前**触发 `pre_gateway_dispatch` 钩子（run.py:6233 附近），插件可返回 skip/rewrite/allow 三态——注释明说这是为了让"客服接管"类插件能处理未授权发送者而不触发配对流程。
- **CLI/服务面**：`hermes_cli/gateway.py` 负责 PID 扫描、systemd 单元与重启编排，最终拉起本文件。

## 四、数据流

一条 Telegram 消息的完整旅程：

1. 适配器自行轮询平台（`start()` 只做装配：对每个启用平台 `_create_adapter` → 注入 `set_message_handler(self._handle_message)`/`set_fatal_error_handler`/`set_session_store`（run.py:4763-4770 附近）→ `_connect_adapter_with_timeout` 连接）；
2. 消息回调进入 `_handle_message`（L6203），按 docstring 的七步管线走：鉴权 → 斜杠命令 → 运行中 agent 的中断判定 → 会话获取/创建 → 上下文构建 → agent 对话 → 返回响应；内部事件（后台进程完成通知等）跳过鉴权（L6216）；
3. `_run_agent`（L12758）若配置了代理 URL 则整体转交 `_run_agent_via_proxy`（L12472）；否则按平台解析启用工具集（`hermes_cli.tools_config._get_platform_tools`，L12800 附近）后线程池执行 agent；
4. 流式输出经 `stream_consumer` 任务转接——`_start_stream_consumer`（L14439）轮询等待 consumer 在线程池里被创建（最多 10s、每 0.05s 一查），再消费增量；
5. 回合结束后自动生成会话标题：`maybe_auto_title` 携带 suppression 回调（网关模式下标题失败只记 debug 不上屏，注释引用 issue #23246，run.py:14370 附近）；首轮回复后组装含 `final_response/messages/api_calls/tokens/session_id` 的结果字典返回适配器投递。

排队与排水：忙碌会话的新消息按 `_enqueue_fifo`（L2934）/`_promote_queued_event`（L2950）入队；重启排空窗口内 `_queue_during_drain_enabled`（L2917）决定是否继续接单。Telegram topic 生态有一整套绑定恢复逻辑（`_recover_telegram_topic_thread_id` L2602、lane 判定 L2498）。

## 五、设计决策

1. **推送而非中心轮询**：适配器各自持有 aiohttp 会话/轮询任务，网关只注册回调——`start()` 里失败连接的防御性清理注释（run.py:4771 附近）透露了代价：半初始化的适配器可能已开了 ClientSession，`_safe_adapter_disconnect`（L2360）要求所有 disconnect 幂等。
2. **插件优先的适配器解析 + 拒绝静默兜底**：插件创建失败直接返回 None 而不是落到内置链——防止"看起来能跑其实是错的实现"。
3. **运维告警前置**：`start()` 开头做 systemd TimeoutStopSec 与排水窗对齐检查（L4478 附近）、打印生效的 max_iterations、redaction 关闭时大声警告（#17691）——把"配置漂移几周才发现"变成启动即见。
4. **卡死会话自动悬置**（#7536）：跨 3 次重启仍活跃的会话判为死循环，启动时自动挂起。
5. **god-file 的 mixin 化生存**：不拆主类（测试与弱引用依赖单点），但把三个正交关切抽 mixin——与第 2、3 篇的"整函数搬迁"式分解是同一战役的两种手法。

## 六、新人提示

- 改消息处理逻辑先读 `_handle_message` docstring 的七步清单（L6203-6213），任何新步骤（钩子、限流）都应说明插在哪一步之前/之后；鉴权前后的区别尤其重要。
- 代理模式（`_run_agent_via_proxy` L12472）意味着你在本文件里看到的 agent 调用路径可能根本没在本机执行——排查前先确认 `_get_proxy_url()`。
- 行号锚注意：本文件改动极频繁，锚点以 L1895（类）、L4462（start）、L6203（_handle_message）、L12758（_run_agent）、L15915（main）这五个里程碑最稳。
- 相关阅读顺序：本篇 → 第 2 篇（AIAgent）→ 第 5 篇（工具注册表，理解平台级工具集如何裁剪）。
