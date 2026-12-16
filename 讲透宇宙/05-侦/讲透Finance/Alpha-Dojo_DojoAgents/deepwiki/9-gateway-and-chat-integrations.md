<!-- source: DeepWiki mcp.deepwiki.com · repo Alpha-Dojo/DojoAgents · page 9 Gateway and Chat Integrations · fetched 2026-11-12 -->

# Gateway and Chat Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dojoagents/agent/providers.py](dojoagents/agent/providers.py)
- [dojoagents/agent/runtime.py](dojoagents/agent/runtime.py)
- [dojoagents/config/loader.py](dojoagents/config/loader.py)
- [dojoagents/config/models.py](dojoagents/config/models.py)
- [dojoagents/dashboard/server.py](dojoagents/dashboard/server.py)
- [dojoagents/gateway/adapters/wechat.py](dojoagents/gateway/adapters/wechat.py)
- [dojoagents/gateway/pairing.py](dojoagents/gateway/pairing.py)
- [dojoagents/gateway/runner.py](dojoagents/gateway/runner.py)
- [dojoagents/gateway/state.py](dojoagents/gateway/state.py)
- [dojoagents/gateway/stream_consumer.py](dojoagents/gateway/stream_consumer.py)
- [dojoagents/logging.py](dojoagents/logging.py)
- [tests/test_cli_gateway_setup.py](tests/test_cli_gateway_setup.py)
- [tests/test_gateway_adapters.py](tests/test_gateway_adapters.py)
- [tests/test_runtime_multi_agent_plan.py](tests/test_runtime_multi_agent_plan.py)
- [tests/test_service_contracts.py](tests/test_service_contracts.py)

</details>



The Gateway system provides the infrastructure for connecting DojoAgents to external messaging platforms. Managed by the `GatewayRunner`, this layer handles platform-specific message normalization, session routing, security through pairing codes, and asynchronous response delivery.

## GatewayRunner Architecture

The `GatewayRunner` is the central orchestrator for chat integrations. It manages the lifecycle of various platform adapters, maintains session state in a persistent store, and routes inbound events to the agent `Runtime`.

### Core Components
*   **GatewayRunner**: The main runtime class that owns platform lifecycles and session routing [dojoagents/gateway/runner.py:35-42]().
*   **GatewayRegistry**: A registry that holds `PlatformEntry` definitions for available adapters like WeChat, Slack, and Telegram [dojoagents/gateway/runner.py:19-19]().
*   **GatewaySessionStore**: A SQLite-backed store for persisting gateway-specific session metadata [dojoagents/gateway/runner.py:56-58]().
*   **PairingStore**: Manages temporary pairing codes used to authorize new users on private messaging channels [dojoagents/gateway/runner.py:59-61]().

### Gateway System Entity Map
This diagram shows the relationship between the Gateway runtime and the core Agent entities.

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User (WeChat/Telegram)"]
        Msg["Message Text / Commands"]
    end

    subgraph "Code Entity Space"
        GR["GatewayRunner (runner.py)"]
        GA["GatewayAdapter (base.py)"]
        GSS["GatewaySessionStore (state.py)"]
        PS["PairingStore (pairing.py)"]
        RT["Runtime (runtime.py)"]
        AL["AgentLoop (loop.py)"]
        
        GR -->|loads| GA
        GR -->|manages| GSS
        GR -->|verifies| PS
        GR -->|invokes| RT
        RT -->|drives| AL
    end

    User -->|Webhook/Poll| GA
    Msg -->|normalize_message| GA
    GA -->|GatewayEvent| GR
```
**Sources:** [dojoagents/gateway/runner.py:35-61](), [dojoagents/gateway/adapters/base.py:85-95]()

## Platform Adapters

Adapters normalize platform-specific payloads (e.g., WeChat XML or Telegram JSON) into a standard `GatewayEvent`. The system supports both webhook-based and polling-based integrations.

| Adapter | Class | Key Implementation Details |
| :--- | :--- | :--- |
| **WeChat** | `WeChatAdapter` | Supports iLink QR login, message polling, and context token management [dojoagents/gateway/adapters/wechat.py:85-135](). |
| **Telegram** | `TelegramAdapter` | Uses standard Bot API for sending and receiving messages [dojoagents/gateway/adapters/telegram.py](). |
| **Slack** | `SlackAdapter` | Implements Slack Web API for chat.postMessage [dojoagents/gateway/adapters/slack.py](). |
| **Discord** | `DiscordAdapter` | Integrates with Discord REST API for channel messaging [dojoagents/gateway/adapters/discord.py](). |
| **Feishu** | `FeishuAdapter` | Normalizes Feishu's complex event structure and handles receive_id_type [dojoagents/gateway/adapters/feishu.py](). |

For details on specific adapter implementations and the pairing flow, see [Gateway Adapters](#9.1).

**Sources:** [dojoagents/gateway/adapters/wechat.py:85-135](), [dojoagents/gateway/runner.py:54-54](), [tests/test_gateway_adapters.py:59-104]()

## Security and Command Routing

The gateway includes a built-in command router and security layer to protect the agent from unauthorized access.

### Pairing Code Security
When a new user contacts the agent on a platform like WeChat, the `GatewayRunner` generates a pairing code via the `PairingStore` [dojoagents/gateway/runner.py:175-180](). The user must enter this code in the Dashboard UI to link their platform ID to their DojoAgents account.

### Command Router
The `GatewayRunner` intercepts messages starting with `/` to perform administrative tasks without invoking the LLM:
*   `/reset`: Clears the current session state.
*   `/model`: Switches the active LLM for the session.
*   `/plugins`: Lists or manages active plugins.

**Sources:** [dojoagents/gateway/runner.py:171-180](), [dojoagents/gateway/pairing.py]()

## Completion Queue and Background Processing

To handle the latency of LLM generation and platform rate limits, the `GatewayRunner` utilizes a background completion queue.

### Request Flow
1.  **Inbound**: `handle_webhook` receives a payload and normalizes it to a `GatewayEvent` [dojoagents/gateway/runner.py:158-171]().
2.  **Processing**: The runner creates a `ChatRequest` and calls `self.runtime.agent.run()` [dojoagents/gateway/runner.py:13-15]().
3.  **Queueing**: If the response takes time, it is processed asynchronously. The `_watch_completion_queue` task monitors for finished agent runs [dojoagents/gateway/runner.py:101-101]().
4.  **Delivery**: Once the `AgentResponse` is ready, the runner uses the corresponding adapter's `send()` method to deliver the message back to the user [dojoagents/gateway/adapters/base.py:18-18]().

### Gateway Event Normalization
```mermaid
sequenceDiagram
    participant P as Platform (WeChat/Slack)
    participant A as GatewayAdapter
    participant R as GatewayRunner
    participant RT as Runtime
    
    P->>A: Raw Payload (JSON/XML)
    A->>A: normalize_message()
    A->>R: GatewayEvent
    R->>R: _authorized() check
    R->>RT: ChatRequest
    RT-->>R: AgentResponse
    R->>A: send(target, text)
    A->>P: Platform API Call
```
**Sources:** [dojoagents/gateway/runner.py:158-180](), [dojoagents/gateway/adapters/base.py:85-118]()

## Multi-Agent Orchestration

The Gateway supports complex workflows through the `multi_agent` module. This allows the gateway to delegate tasks to specialized sub-agents (e.g., "analyst", "implementer") within a single chat session.

*   **Orchestrator**: Manages delegation via the `delegate_task` tool [tests/test_runtime_multi_agent_plan.py:51-56]().
*   **AgentPool**: A collection of available specialist agents.
*   **MultiAgentTriggerHook**: Intercepts the agent loop to determine if a task should be broken down into sub-tasks.

For details on how the system coordinates multiple agents, see [Multi-Agent Orchestration](#9.2).

**Sources:** [dojoagents/config/models.py:159-169](), [tests/test_runtime_multi_agent_plan.py:76-85]()

## Configuration

Gateway settings are defined in `agents.yaml` under the `gateway` key [dojoagents/config/models.py:97-100]().

```yaml
gateway:
  enabled: true
  session_store: "~/.dojo/gateway/state.db"
  hooks:
    wechat:
      enabled: true
      account_id: "my-bot"
      home_channel: "user-123"
    telegram:
      enabled: true
      bot_token: "${TELEGRAM_TOKEN}"
```

**Sources:** [dojoagents/config/models.py:97-100](), [dojoagents/config/loader.py:187-187]()

---

