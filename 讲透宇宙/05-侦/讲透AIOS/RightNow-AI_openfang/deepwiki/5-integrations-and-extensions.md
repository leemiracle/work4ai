<!-- source: DeepWiki mcp.deepwiki.com · repo RightNow-AI/openfang · page 5 Integrations and Extensions · fetched 2026-11-16 -->

# Integrations and Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openfang-api/src/channel_bridge.rs](crates/openfang-api/src/channel_bridge.rs)
- [crates/openfang-channels/src/bridge.rs](crates/openfang-channels/src/bridge.rs)
- [crates/openfang-channels/src/feishu.rs](crates/openfang-channels/src/feishu.rs)
- [crates/openfang-channels/src/revolt.rs](crates/openfang-channels/src/revolt.rs)
- [crates/openfang-channels/src/telegram.rs](crates/openfang-channels/src/telegram.rs)
- [crates/openfang-skills/bundled/searxng/SKILL.md](crates/openfang-skills/bundled/searxng/SKILL.md)
- [crates/openfang-skills/src/bundled.rs](crates/openfang-skills/src/bundled.rs)
- [crates/openfang-skills/src/lib.rs](crates/openfang-skills/src/lib.rs)
- [crates/openfang-skills/src/loader.rs](crates/openfang-skills/src/loader.rs)
- [crates/openfang-skills/src/openclaw_compat.rs](crates/openfang-skills/src/openclaw_compat.rs)
- [crates/openfang-skills/src/registry.rs](crates/openfang-skills/src/registry.rs)
- [crates/openfang-types/src/config.rs](crates/openfang-types/src/config.rs)

</details>



OpenFang provides three primary extension surfaces that allow agents to interact with external systems and acquire new capabilities:

1.  **Channel Adapters** — Connect agents to messaging platforms (Telegram, Discord, Slack, WhatsApp, etc.) via the `ChannelAdapter` trait [crates/openfang-channels/src/types.rs:26-30]().
2.  **Skills and ClawHub Marketplace** — Install community-contributed tools and capabilities from clawhub.ai, supporting Python, Node.js, and WASM runtimes [crates/openfang-skills/src/lib.rs:1-8]().
3.  **MCP Servers** — Integrate Model Context Protocol servers for filesystem access, databases, and more, extending the agent's toolset dynamically [crates/openfang-runtime/src/mcp.rs:1-8]().

This page provides an overview of how these extension systems integrate with the core system. For detailed implementation guides and configuration references, see:

*   **Channel Adapters** ([Channel Adapters](#5.1)) — `ChannelAdapter` trait implementation, 40+ platform integrations, and hot-reload configuration.
*   **Skills and ClawHub Marketplace** ([Skills and ClawHub Marketplace](#5.2)) — Skill installation pipeline, security scanning, and OpenClaw compatibility layer.
*   **MCP Servers and A2A Protocol** ([MCP Servers and A2A Protocol](#5.3)) — MCP protocol implementation, stdio/SSE transports, and Agent-to-Agent communication.

---

## Extension Architecture Overview

All extension surfaces connect to the system through dedicated subsystems. Channel adapters integrate via the bridge layer in `openfang-channels`, skills are managed by the `openfang-skills` crate, and MCP servers register their tools into the agent's tool filtering pipeline.

**Diagram: Integration Points in Kernel and API Server**

```mermaid
graph TB
    subgraph "openfang-api / openfang-kernel"
        K["struct OpenFangKernel"]
        KBA["struct KernelBridgeAdapter"]
        MC["struct ModelCatalog"]
    end
    
    subgraph "openfang-channels"
        BM["struct BridgeManager"]
        CAT["trait ChannelAdapter"]
        TG["struct TelegramAdapter"]
        WA["struct WhatsAppAdapter"]
        MQ["struct MqttAdapter"]
    end
    
    subgraph "openfang-skills"
        SL["loader.rs: execute_skill_tool"]
        SR["struct SkillRegistry"]
        PY["Python Runtime"]
        JS["Node.js Runtime"]
    end
    
    subgraph "openfang-runtime"
        MCPC["struct McpConnection"]
        MCT["enum McpTransport"]
    end
    
    K --> KBA
    KBA --> BM
    BM --> CAT
    CAT --> TG
    CAT --> WA
    CAT --> MQ
    
    K --> SL
    SL --> PY
    SL --> JS
    K --> SR
    
    K --> MCPC
    MCPC --> MCT
```

Sources: [crates/openfang-api/src/channel_bridge.rs:66-72](), [crates/openfang-channels/src/bridge.rs:1-10](), [crates/openfang-skills/src/loader.rs:10-51](), [crates/openfang-skills/src/registry.rs:14-27](), [crates/openfang-runtime/src/mcp.rs:74-86]()

---

## Channel Adapters: Multi-Platform Agent Communication

Channel adapters enable agents to communicate through 40+ messaging platforms. Each adapter implements the `ChannelAdapter` trait, providing a uniform interface for the kernel to receive `ChannelMessage` events and send responses [crates/openfang-channels/src/types.rs:26-30]().

**Diagram: ChannelAdapter Implementation Example (Telegram)**

```mermaid
graph LR
    subgraph "openfang-channels::types"
        CA["trait ChannelAdapter"]
    end

    subgraph "openfang-channels::telegram"
        TA["struct TelegramAdapter"]
        TA_VAL["fn validate_token()"]
        TA_CMD["fn register_bot_commands()"]
        TA_SEND["fn api_send_message()"]
    end

    subgraph "Telegram Bot API"
        TAPI["api.telegram.org"]
        T_ME["/getMe"]
        T_SM["/sendMessage"]
    end

    TA -- "implements" --> CA
    TA_VAL -- "HTTPS GET" --> T_ME
    TA_SEND -- "HTTPS POST" --> T_SM
    TA_CMD -- "HTTPS POST" --> TAPI
```

Sources: [crates/openfang-channels/src/telegram.rs:41-54](), [crates/openfang-channels/src/telegram.rs:86-107](), [crates/openfang-channels/src/telegram.rs:144-181]()

### Supported Platforms

OpenFang includes 40 built-in adapters across several categories, coordinated by the `BridgeManager` [crates/openfang-channels/src/bridge.rs:4-10]().

| Category | Adapters |
| :--- | :--- |
| **Messaging** | Telegram, Discord, Slack, WhatsApp, Signal, Matrix, Email, LINE, Viber, Messenger, Threema, Keybase |
| **Social** | Reddit, Mastodon, Bluesky, LinkedIn, Nostr |
| **Enterprise** | Teams, Mattermost, Google Chat, Webex, Feishu, DingTalk, Pumble, Flock, Twist, Zulip |
| **IoT & Niche** | MQTT, Webhooks, WeCom, Gitter, Gotify, Mumble, Ntfy, Revolt, Nextcloud, Discourse |

Sources: [crates/openfang-api/src/channel_bridge.rs:7-56](), [crates/openfang-types/src/config.rs:97-126](), [crates/openfang-channels/src/feishu.rs:97-132]()

---

## Skills and ClawHub Marketplace

Skills are pluggable tool bundles that extend agent capabilities beyond the core binary. They are defined by a `SkillManifest` (parsed from `skill.toml`) and can execute code in various runtimes [crates/openfang-skills/src/lib.rs:107-132]().

### Key Components
*   **SkillRuntime**: Supports `Python`, `Node`, `Wasm`, `Shell`, and `PromptOnly` (system prompt injection) [crates/openfang-skills/src/lib.rs:52-69]().
*   **Security Isolation**: The `loader.rs` clears environment variables via `cmd.env_clear()` before spawning skill subprocesses to prevent secret leakage [crates/openfang-skills/src/loader.rs:96-103]().
*   **Bundled Skills**: OpenFang ships with 60+ embedded skills (e.g., `github`, `docker`, `web-search`) via `include_str!()` [crates/openfang-skills/src/bundled.rs:10-184]().
*   **OpenClaw Compatibility**: Supports converting legacy OpenClaw `SKILL.md` files into the OpenFang manifest format [crates/openfang-skills/src/openclaw_compat.rs:7-13]().

For details on creating your own skills or integrating with the marketplace, see [Skills and ClawHub Marketplace](#5.2).

Sources: [crates/openfang-skills/src/lib.rs:52-69](), [crates/openfang-skills/src/loader.rs:10-51](), [crates/openfang-skills/src/registry.rs:125-179]()

---

## MCP Servers and A2A Protocol

OpenFang supports the **Model Context Protocol (MCP)** via the `McpConnection` struct, allowing agents to connect to external tool providers [crates/openfang-runtime/src/mcp.rs:74-86]().

*   **Transport Support**: Supports `Stdio` (subprocess), `Sse` (deprecated HTTP+SSE), and the latest `Http` (Streamable HTTP) transports [crates/openfang-runtime/src/mcp.rs:52-67]().
*   **Dynamic Tool Discovery**: Automatically namespaces discovered tools to prevent collisions during tool registration [crates/openfang-runtime/src/mcp.rs:129-156]().
*   **Agent-to-Agent (A2A)**: Facilitates cross-instance communication, allowing one OpenFang agent to discover and call tools on another instance [crates/openfang-channels/src/bridge.rs:59-60]().

For configuration examples and transport details, see [MCP Servers and A2A Protocol](#5.3).

Sources: [crates/openfang-runtime/src/mcp.rs:1-8](), [crates/openfang-runtime/src/mcp.rs:52-67](), [crates/openfang-channels/src/bridge.rs:59-61]()

---

