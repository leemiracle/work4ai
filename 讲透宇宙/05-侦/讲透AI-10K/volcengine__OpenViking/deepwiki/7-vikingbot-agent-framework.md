<!-- source: DeepWiki mcp.deepwiki.com · repo volcengine/OpenViking · page 7 VikingBot Agent Framework · fetched 2026-11-19 -->

# VikingBot Agent Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bot/README.md](bot/README.md)
- [bot/README_CN.md](bot/README_CN.md)
- [bot/tests/test_feishu_outbound_images.py](bot/tests/test_feishu_outbound_images.py)
- [bot/tests/test_openviking_api_key_type.py](bot/tests/test_openviking_api_key_type.py)
- [bot/vikingbot/agent/context.py](bot/vikingbot/agent/context.py)
- [bot/vikingbot/agent/loop.py](bot/vikingbot/agent/loop.py)
- [bot/vikingbot/agent/memory.py](bot/vikingbot/agent/memory.py)
- [bot/vikingbot/agent/tools/ov_file.py](bot/vikingbot/agent/tools/ov_file.py)
- [bot/vikingbot/channels/feishu.py](bot/vikingbot/channels/feishu.py)
- [bot/vikingbot/channels/manager.py](bot/vikingbot/channels/manager.py)
- [bot/vikingbot/channels/single_turn.py](bot/vikingbot/channels/single_turn.py)
- [bot/vikingbot/cli/commands.py](bot/vikingbot/cli/commands.py)
- [bot/vikingbot/config/loader.py](bot/vikingbot/config/loader.py)
- [bot/vikingbot/config/schema.py](bot/vikingbot/config/schema.py)
- [bot/vikingbot/hooks/builtins/openviking_hooks.py](bot/vikingbot/hooks/builtins/openviking_hooks.py)
- [bot/vikingbot/openviking_mount/ov_server.py](bot/vikingbot/openviking_mount/ov_server.py)

</details>



VikingBot is an integrated AI agent framework built on top of OpenViking, designed to provide a personal AI assistant with persistent memory, extensible tool capabilities, and multi-channel interaction support. It connects the agent’s reasoning and planning capabilities with the rich context database and long-term memory stored in OpenViking [bot/README.md:3-13]().

VikingBot enables managing resources, performing semantic searches, recalling user and peer memories, and committing session transcripts automatically. It supports running either standalone, connected locally to an OpenViking Server, or as a distributed Gateway serving multiple chat channels concurrently [bot/README.md:47-152]().

---

## High-Level Architecture Overview

At its core, VikingBot consists of several major components interacting in an event-driven flow centered on message handling:

```mermaid
graph TD
    subgraph "Natural Language Space (User Interaction)"
        UserMsg["User Message (Text/Image)"]
        AgentResp["Agent Response"]
    end

    subgraph "Code Entity Space (VikingBot Core Components)"
        Channel["BaseChannel (e.g., FeishuChannel)"]
        Bus["MessageBus"]
        Loop["AgentLoop"]
        Ctx["ContextBuilder"]
        Tools["ToolRegistry"]
        Memory["MemoryStore"]
        VClient["VikingClient"]
    end

    UserMsg --> Channel
    Channel -- "InboundMessage" --> Bus
    Bus -- "Events & Subscriptions" --> Loop
    Loop --> Ctx
    Ctx --> Memory
    Memory --> VClient
    Loop -- "Invoke LLM & Tools" --> Tools
    Tools --> VClient
    Loop -- "OutboundMessage" --> Bus
    Bus --> Channel
    Channel --> AgentResp
```

- **Channels:** Implement various chat platform adapters (Feishu, Telegram, Slack, etc.) to capture inbound messages and send responses.
- **MessageBus:** Event routing and pub-sub for inter-component communication.
- **AgentLoop:** Central async processing engine managing message lifecycles, invoking LLM reasoning and tools.
- **ContextBuilder:** Constructs prompt context by assembling system bootstrap, skills, sandbox info, and memory.
- **MemoryStore:** Interface to agent memory, backed by OpenViking resource and session retrieval.
- **VikingClient:** API client to OpenViking server managing resource access and session commits.
- **ToolRegistry:** Catalog of agent tools for filesystem, shell, web, image generation, etc.

This architecture enables modular extension at multiple layers, allowing new channels, skills, and tools to be integrated seamlessly [bot/vikingbot/agent/loop.py:25-26](), [bot/vikingbot/openviking_mount/ov_server.py:41-90](), [bot/vikingbot/agent/context.py:23-34]().

Sources: [bot/README.md:3-13](), [bot/vikingbot/agent/loop.py:25-26](), [bot/vikingbot/agent/context.py:23-34](), [bot/vikingbot/openviking_mount/ov_server.py:41-90]()

---

## Core Components and Their Roles

### Agent Loop and Context Management

The `AgentLoop` is the heart of VikingBot, orchestrating the entire message processing lifecycle. It subscribes to inbound messages published on `MessageBus`, builds the prompt context using `ContextBuilder`, interacts with the LLM provider for reasoning, executes tools, manages subagents, and finally publishes outbound responses back to the bus and channels.

`ContextBuilder` compiles a rich system prompt by combining:

- Agent identity and personality files (e.g., `IDENTITY.md`, `SOUL.md`)
- Sandbox environment details for safe execution
- Loaded skills summaries and active skill content
- Memories and experiences retrieved from OpenViking sessions and peer memories

This layering ensures the agent is context-aware and capable of adaptive, informed conversations and actions [bot/vikingbot/agent/loop.py:1-183](), [bot/vikingbot/agent/context.py:24-159]().

### Memory and OpenViking Integration

Memory in VikingBot is implemented via the `MemoryStore` abstraction, which leverages the `VikingClient` to communicate with OpenViking’s underlying context store.

Key memory features include:

- Persistent long-term knowledge stored as OpenViking resources and session logs
- Specialized memory types like events, entities, preferences, experiences, and trajectories
- Multi-tenant awareness to retrieve peer and user profile memories
- Deduplication, scoring, and contextual filtering for relevant recall

The agent typically fetches memory metadata and summaries from OpenViking to integrate into prompts, enabling long-term experience accumulation and personalized interactions [bot/vikingbot/agent/memory.py:48-230](), [bot/vikingbot/agent/context.py:184-198](), [bot/vikingbot/openviking_mount/ov_server.py:64-112]().

The memory system also intelligently scopes resource URIs depending on the caller’s identity and session context, using Viking URI conventions like `viking://~/memories/` to address the current user’s space [bot/vikingbot/agent/tools/ov_file.py:25-180]().

---

## Channels and Providers

VikingBot supports a variety of communication channels for multi-platform interaction:

- **Feishu/Lark** (via WebSocket long connection) [bot/vikingbot/channels/feishu.py:79-197]()
- **Telegram, Slack, DingTalk, Discord, WhatsApp, MoChat, Email, QQ, OpenAPI, Bot API**, and others encapsulated in respective channel configurations [bot/vikingbot/config/schema.py:14-154]()

Channels integrate tightly with the `MessageBus` to forward inbound messages as `InboundMessage` events processed by the `AgentLoop`. Outbound agent responses are serialized and sent back via channel-specific APIs.

On the backend, LLM providers (Volcengine, OpenAI-compatible, etc.) are registered and selected via the VLM configuration system, allowing flexible switching and failover among AI models [bot/vikingbot/agent/loop.py:150-170](), [bot/vikingbot/config/loader.py:148-178]().

For more detailed handling of multi-channel support, token-based authentication, and provider config, see [VikingBot Channels and Providers](#7.2).

---

## Sandboxing and Safe Execution

VikingBot offers multiple sandbox backends to ensure safer execution of tools and commands invoked by the agent:

- **Direct** execution with limited isolation
- **SRT (Secure Runtime Technology) sandbox**
- **OpenSandbox** leveraging containerized environments (Docker)
- **AIOSandbox** asynchronous sandboxing

Sandbox management is orchestrated by the `SandboxManager` which provides workspace isolation, path restrictions, and execution lifecycle control. This setup balances agent capability with security in multi-tenant or production deployment scenarios [bot/vikingbot/config/schema.py:29-47]().

For details on sandbox backends, subagent spawning, container tooling, and deployment assets, see [VikingBot Sandbox and Deployment](#7.3).

---

## Deployment Modes and Usage Scenarios

VikingBot can be used in several deployment and operational modes:

| Scenario                                       | Description                                                   | Startup Command                  | OpenViking Dependency                |
|-----------------------------------------------|----------------------------------------------------------------|---------------------------------|------------------------------------|
| **A. OpenViking + Bot Together**              | Complete local experience with integrated server and bot       | `openviking-server --with-bot`  | Bot uses local OpenViking Server    |
| **B. Debug Agent Locally**                     | Quick local testing or tool/skill development                   | `vikingbot chat`                | Optional; standalone or connect to server |
| **C. Gateway for Multi-channel Entry Point**  | Long-running Gateway serving multiple channels and clients      | `vikingbot gateway`             | Connects to remote or local server  |

- In combined mode (A), the bot runs within the same process as the OpenViking Server, automatically sharing context identities.
- In local debug (B), the bot runs standalone with core tools but without OpenViking memory unless explicitly connected.
- In Gateway mode (C), VikingBot runs as a unified chat entrypoint, interacting with multiple platforms and forwarding non-chat API requests to OpenViking Server transparently [bot/README.md:45-152](), [bot/vikingbot/cli/commands.py:106-140]().

---

## Configuration Overview

VikingBot’s configuration is stored primarily in `ov.conf` under the `bot` field, controlling:

| Config Section  | Purpose                          | Important Keys/Models                              |
|-----------------|---------------------------------|---------------------------------------------------|
| `bot.agents`    | Agent model and behavior         | `provider`, `model`, `credentials`, `max_tokens` [bot/vikingbot/config/loader.py:120-140]() |
| `bot.channels`  | Channel credentials and enablement | Channel-specific config classes (e.g., Feishu, Telegram) [bot/vikingbot/config/schema.py:63-173]() |
| `bot.ov_server` | OpenViking Server connection    | `server_url`, `api_key`, `api_key_type`, `account_id` [bot/vikingbot/openviking_mount/ov_server.py:50-90]() |
| `vlm`           | Global language model provider  | Shared LLM provider config                         |

Channels auto-authenticate and scope sessions based on caller identity and API keys. The bot supports `normal`, `readonly`, and `debug` modes for different operational needs [bot/vikingbot/config/schema.py:55-63]().

---

## Summary

VikingBot is a sophisticated, modular AI agent framework that seamlessly integrates OpenViking’s powerful context and memory capabilities with multi-channel conversational platforms and flexible toolkits. It supports a rich set of deployment options from local debugging to scaled Gateway deployments with sandboxed tool execution.

For full technical details on each subsystem, configuration options, channel integrations, sandbox backends, and deployment best practices, consult the linked child pages:

- [VikingBot Architecture](#7.1) — Core agent loop, context building, memory integration, tool management, hooks, session lifecycle.
- [VikingBot Channels and Providers](#7.2) — Multi-channel framework with detailed channel adapters and LLM provider registration.
- [VikingBot Sandbox and Deployment](#7.3) — Sandbox backends, subagent spawning, image tooling, demos, and deployment assets (Docker, ECS, VKE).

---

# References for this page

- [bot/README.md:1-153]()
- [bot/vikingbot/agent/loop.py:1-185]()
- [bot/vikingbot/agent/context.py:1-176]()
- [bot/vikingbot/agent/memory.py:1-196]()
- [bot/vikingbot/channels/feishu.py:1-197]()
- [bot/vikingbot/config/schema.py:1-221]()
- [bot/vikingbot/config/loader.py:1-174]()
- [bot/vikingbot/openviking_mount/ov_server.py:1-182]()
- [bot/vikingbot/agent/tools/ov_file.py:1-180]()
- [bot/vikingbot/cli/commands.py:1-176]()

---

