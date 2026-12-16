# 06 · 传输与 ACP：transports 自注册环与 acp_adapter

> 定位：两层"协议翻译官"。`agent/transports/`（六文件 1352 行）把四家 provider 协议的**响应**归一化为统一形状——注册表是懒加载的自注册环；`acp_adapter/`（八文件 ~5000 行）反方向服务：把 hermes 包装成 ACP（Agent Client Protocol）agent，供 Zed 等编辑器当本地 agent 用。注意同名兄弟：`agent/anthropic_adapter.py`（2275 行）管原生 Anthropic **客户端**构建，与 transports/anthropic.py 的响应归一化是两回事。

## 一、角色定位

hermes 的调用面对四种 wire 协议说话：OpenAI Chat Completions（默认）、Anthropic Messages、AWS Bedrock Converse、Codex Responses。每家的响应结构、finish reason、工具调用 id、缓存统计都不同——conversation_loop（本组第 1 篇）不想关心这些。`agent/transports/` 的解法是 `ProviderTransport` 抽象 + 每协议一个实现文件，归一化到 `NormalizedResponse`。

`acp_adapter` 是"被集成"面：ACP 是编辑器侧 agent 协议（JSON-RPC over stdio），`hermes acp` 一条命令就把 hermes 变成 Zed 里可选的 coding agent——不必自己做 IDE 插件。

## 二、内部结构

### transports：自注册环

`agent/transports/__init__.py`（68 行）是环的枢纽：`_REGISTRY: dict`（17）+ `_discovered` 标志（18）+ `register_transport(api_mode, transport_cls)`（21-23）+ `get_transport(api_mode)`（26-46）+ `_discover_transports()`（49-68）。
环的闭合方式：`_discover_transports` 依次 `import agent.transports.anthropic / codex / chat_completions / bedrock`（54-67，各裹 try/except——bedrock 依赖 boto3，缺了静默跳过）；而每个 transport 文件**尾部**都有回导注册两行，如 `agent/transports/anthropic.py:187-189`：

```python
from agent.transports import register_transport  # noqa: E402
register_transport("anthropic_messages", AnthropicTransport)
```

chat_completions.py:648-650、bedrock.py:152-154、codex.py:357-359 同款。四协议对四文件：anthropic_messages（189 行）/chat_completions（650 行）/bedrock_converse（154 行）/codex_responses（359 行）。

**导入即注册、枢纽懒导入**——双向延迟，所以叫自注册环。`get_transport` 的防御细节（34-43 注释）：注册表可能被**部分填充**（测试直接 import 了 chat_completions 而没 import codex），miss 时会再 discover 一次而不是只看 `_discovered` 标志。

### types.py：最小共享面

`agent/transports/types.py`（162 行）的设计格言在 docstring（3-8）："共享面刻意最小——只有所有下游消费者都读的字段才是顶层；协议特定状态放 `provider_data` 字典"。四个 dataclass：`ToolCall`（19 起；`id` 是协议规范 id，缺失时 agent 用 `_deterministic_call_id()` 补；`provider_data` 带 Codex 的 `call_id`/`response_item_id` 等协议元数据）、`Usage`、`NormalizedResponse`，加 `build_tool_call`/`map_finish_reason`。

`AnthropicTransport`（`agent/transports/anthropic.py:13`）的 `_STOP_REASON_MAP` 六键映射：end_turn→stop、tool_use→tool_calls、max_tokens→length、stop_sequence→stop、refusal→content_filter、model_context_window_exceeded→length——归一化的典型粒度。`ChatCompletionsTransport`（`chat_completions.py:102`）文件头是 Gemini 思考配置特化（22-100，处理 Google OpenAI-compat 端点的 reasoning 参数双格式）。

### 消费侧

`agent_init.py:330` 在 agent 构造时 `agent._get_transport()` 缓存实例；`agent/chat_completion_helpers.py` 是重消费者（558/582/595/650/1368 五处取 transport）。渐进迁移语义保留在 `get_transport` 的 None 返回：调用点可回落旧代码路径（docstring 26-32）。

### acp_adapter：把 hermes 变成协议服务端

八文件分工：`entry.py`（266 行）是 `python -m acp_adapter.entry` / `hermes acp` 入口——hermes_bootstrap 首 import、日志写 stderr（stdout 留给 JSON-RPC 管道）；`server.py`（1952 行）是主体，`HermesACPAgent(acp.Agent)`（445）实现 ACP agent 接口——`_SLASH_COMMANDS`（447-457）暴露九个斜杠命令（help/model/tools/context/reset/compact/steer/queue/version），`_ADVERTISED_COMMANDS`（459+）是给编辑器 UI 的元数据形态；`session.py`（628 行）会话生命周期（含 `_win_path_to_wsl` 29 的 WS 路径翻译——Windows 编辑器连 WSL hermes）；`tools.py`（1357）工具桥接；`events.py`（279）事件流；`edit_approval.py`（286）+`permissions.py`（168）审批与权限；`auth.py`（79）认证。

ACP schema 的 import 面（`server.py:16-45`）展示协议全貌：Initialize/NewSession/Fork/Load/Resume 五类会话响应、Message/ThoughtChunk 流、McpServerStdio/Sse/Http（客户端可下发 MCP 配置给 agent）、Image/AudioContentBlock 等——hermes 把这些翻译成 run_agent 的输入输出。

## 三、外部连接

- **上游**：transports 被 `agent_init`/`chat_completion_helpers` 消费；acp_adapter 被 `hermes acp` 命令与 `acp_registry/agent.json` 引用。
- **下游**：transports 读四种协议的 SDK 响应对象；acp_adapter 依赖 `acp` 包（schema 在 server.py:15 import）、包装 `run_agent.AIAgent`（本组第 1 篇）、复用 `tools/` 全部工具与本组第 3 篇的 MCP 发现（`asyncio.to_thread` 路径）。
- **兄弟模块**：`agent/anthropic_adapter.py`（2275 行）构建原生 Anthropic/Bedrock 客户端——头部同样有"SDK ~220ms 懒导入"注释（26-28），与 run_agent 的 OpenAI 懒代理同一纪律。

## 四、数据流

```
provider 响应 → chat_completion_helpers → agent._get_transport() [agent_init.py:330]
  → get_transport(api_mode) [transports/__init__.py:26]
      ├─ 首次：_discover_transports [49] import 四模块
      │         └─ 各文件尾 register_transport [anthropic.py:189 等]
      └─ normalize_response(raw) → NormalizedResponse/ToolCall/Usage [types.py]

编辑器（Zed 等）→ stdio JSON-RPC → acp_adapter/entry.py → HermesACPAgent [server.py:445]
      ├─ initialize/newSession/fork/load/Resume [schema 16-45]
      ├─ prompt → 内部 AIAgent.run_conversation → Chunk 流回 [events.py]
      └─ 工具桥接 [tools.py] + 审批 [edit_approval/permissions] + 斜杠命令 [447]
```

## 五、设计决策

1. **自注册环而非中心清单**：新增协议=新文件+尾部两行，枢纽零改动；try/except 天然表达可选依赖（bedrock 缺 boto3 不炸）。
2. **miss 再发现**：`get_transport` 承认部分填充是真实场景，二次 discover 比断言完备务实。
3. **最小共享面 + provider_data 逃生舱**：归一化类型只放全消费字段，协议细节进字典——避免四协议并集撑爆 dataclass。
4. **ACP 复用而非另起炉灶**：工具/技能/网关全部免费进编辑器，代价只是一个翻译层。
5. **stdout 是协议管道**：ACP/TUI 两处都把日志赶去 stderr，panic logger 兜底（本组第 4 篇同款）。

## 六、新人提示

- **加新协议**：抄 anthropic.py 的骨架（类+尾部两行注册），types.py 只有真的全消费字段才加顶层。
- **别在 transports 里做客户端构建**：那是 anthropic_adapter.py 的职责；transports 只管响应方向。
- **ACP 调试**：stdout 被协议占用，日志在 stderr；`session.py` 的 WS 路径翻译（29）在 Windows+WSL 下是常见坑。
- **改 finish reason 映射**：先查下游谁读哪个枚举值，`_STOP_REASON_MAP` 的 value 是 OpenAI 语义。
- **测试 patch 顺序敏感**：直接 import 单 transport 会留下部分注册表，新测试要么显式 `_discover_transports` 要么容忍 miss-再发现。

## 锚点清单

transports/__init__.py:17/21/26/49；anthropic.py:13/187/189；chat_completions.py:22/102/650；bedrock.py:154；codex.py:359；types.py:3/19；agent_init.py:330；anthropic_adapter.py:26；server.py:15/445/447；session.py:29
