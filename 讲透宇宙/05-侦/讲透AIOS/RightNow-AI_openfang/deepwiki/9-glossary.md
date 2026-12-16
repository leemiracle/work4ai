<!-- source: DeepWiki mcp.deepwiki.com · repo RightNow-AI/openfang · page 9 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openfang-api/src/channel_bridge.rs](crates/openfang-api/src/channel_bridge.rs)
- [crates/openfang-channels/src/bridge.rs](crates/openfang-channels/src/bridge.rs)
- [crates/openfang-channels/src/discord.rs](crates/openfang-channels/src/discord.rs)
- [crates/openfang-channels/src/feishu.rs](crates/openfang-channels/src/feishu.rs)
- [crates/openfang-channels/src/revolt.rs](crates/openfang-channels/src/revolt.rs)
- [crates/openfang-channels/src/telegram.rs](crates/openfang-channels/src/telegram.rs)
- [crates/openfang-cli/src/tui/screens/hands.rs](crates/openfang-cli/src/tui/screens/hands.rs)
- [crates/openfang-hands/bundled/infisical-sync/HAND.toml](crates/openfang-hands/bundled/infisical-sync/HAND.toml)
- [crates/openfang-hands/bundled/infisical-sync/SKILL.md](crates/openfang-hands/bundled/infisical-sync/SKILL.md)
- [crates/openfang-hands/src/bundled.rs](crates/openfang-hands/src/bundled.rs)
- [crates/openfang-hands/src/registry.rs](crates/openfang-hands/src/registry.rs)
- [crates/openfang-kernel/src/kernel.rs](crates/openfang-kernel/src/kernel.rs)
- [crates/openfang-kernel/src/metering.rs](crates/openfang-kernel/src/metering.rs)
- [crates/openfang-runtime/src/agent_loop.rs](crates/openfang-runtime/src/agent_loop.rs)
- [crates/openfang-runtime/src/drivers/gemini.rs](crates/openfang-runtime/src/drivers/gemini.rs)
- [crates/openfang-runtime/src/mcp.rs](crates/openfang-runtime/src/mcp.rs)
- [crates/openfang-runtime/src/model_catalog.rs](crates/openfang-runtime/src/model_catalog.rs)
- [crates/openfang-runtime/src/session_repair.rs](crates/openfang-runtime/src/session_repair.rs)
- [crates/openfang-runtime/src/tool_runner.rs](crates/openfang-runtime/src/tool_runner.rs)
- [crates/openfang-runtime/src/web_search.rs](crates/openfang-runtime/src/web_search.rs)
- [crates/openfang-skills/bundled/searxng/SKILL.md](crates/openfang-skills/bundled/searxng/SKILL.md)
- [crates/openfang-skills/src/bundled.rs](crates/openfang-skills/src/bundled.rs)
- [crates/openfang-skills/src/lib.rs](crates/openfang-skills/src/lib.rs)
- [crates/openfang-skills/src/loader.rs](crates/openfang-skills/src/loader.rs)
- [crates/openfang-skills/src/openclaw_compat.rs](crates/openfang-skills/src/openclaw_compat.rs)
- [crates/openfang-skills/src/registry.rs](crates/openfang-skills/src/registry.rs)
- [crates/openfang-types/src/config.rs](crates/openfang-types/src/config.rs)

</details>



This page defines codebase-specific terms, jargon, and domain concepts used throughout OpenFang. It serves as a technical reference for onboarding engineers to understand the implementation and data flow of core systems.

## Core System Entities

### OpenFangKernel
The central orchestrator and "brain" of the system. It assembles all subsystems (Registry, Memory, Event Bus, etc.) and provides the primary API for agent management and message routing.
*   **Implementation**: `OpenFangKernel` struct in [crates/openfang-kernel/src/kernel.rs:60-151]().
*   **Key Role**: Manages the lifecycle of agents, coordinates LLM drivers, and handles the `EventBus` for system-wide notifications. It also holds references to specialized engines like the `MeteringEngine` [crates/openfang-kernel/src/kernel.rs:84](), `HandRegistry` [crates/openfang-kernel/src/kernel.rs:128](), and `CredentialResolver` [crates/openfang-kernel/src/kernel.rs:130]().

### AgentManifest
The declarative definition of an agent, typically stored as an `agent.toml` file. It contains the agent's name, description, LLM configuration, and granted capabilities.
*   **Implementation**: `AgentManifest` struct in [crates/openfang-types/src/agent.rs:1-300]().
*   **Usage**: Used by the kernel to spawn new agent instances [crates/openfang-api/src/channel_bridge.rs:148-154]().

### AgentLoop
The core execution logic that processes a single user interaction. It follows a cycle of: Context Assembly → LLM Call → Tool Execution → Response Generation.
*   **Implementation**: `run_agent_loop` function in [crates/openfang-runtime/src/agent_loop.rs:173-200]().
*   **Data Flow**:
    1.  Load `Session` and recall `Memory`.
    2.  Check `ResourceQuota` via the `MeteringEngine`.
    3.  Call `LlmDriver` for completion via `default_driver` [crates/openfang-kernel/src/kernel.rs:86]().
    4.  Execute `ToolCall` if requested via `execute_tool` [crates/openfang-runtime/src/tool_runner.rs:109-127]().
    5.  Repeat until a final response is generated or `MAX_ITERATIONS` (50) is reached [crates/openfang-runtime/src/agent_loop.rs:35]().

**Diagram: Agent Loop Data Flow**
```mermaid
graph TD
    subgraph "AgentLoop (crates/openfang-runtime/src/agent_loop.rs)"
        A["run_agent_loop()"] --> B["Recall Memory"]
        B --> C["MeteringEngine::check_quota()"]
        C --> D["LlmDriver::complete()"]
        D --> E{ "Tool Call?" }
        E -- "Yes" --> F["tool_runner::execute_tool()"]
        F --> D
        E -- "No" --> G["Save Session & Return"]
    end
    
    F --> H["FileSystem / Shell / Web / MCP"]
    B --> I[("MemorySubstrate (SQLite)")]
    C --> J[("UsageStore")]
```
**Sources**: [crates/openfang-runtime/src/agent_loop.rs:1-200](), [crates/openfang-runtime/src/tool_runner.rs:109-127](), [crates/openfang-kernel/src/kernel.rs:60-151]()

---

## Communication & Integration

### ChannelAdapter
A trait that abstracts different messaging platforms (Telegram, Discord, Slack, etc.) into a unified interface for the kernel. OpenFang supports over 40 platforms.
*   **Implementation**: `ChannelAdapter` trait in [crates/openfang-channels/src/types.rs:20-21]().
*   **Registry**: Managed via the `BridgeManager` [crates/openfang-channels/src/bridge.rs:1-50]().

### ChannelBridge
The wiring layer that connects the `OpenFangKernel` to the `openfang-channels` crate. It implements the `ChannelBridgeHandle` trait to allow bidirectional communication.
*   **Implementation**: `KernelBridgeAdapter` in [crates/openfang-api/src/channel_bridge.rs:67-112]().
*   **Key Function**: `send_message` routes text from a chat platform into the kernel's agent loop [crates/openfang-api/src/channel_bridge.rs:74-85]().

**Diagram: Natural Language to Code Entity Mapping**
```mermaid
graph LR
    subgraph "User Interaction (Natural Language Space)"
        U["User on Telegram"] -- "Sends '/ask Jarvis ...'" --> T["Telegram Bot API"]
    end

    subgraph "Code Entity Space"
        T -- "HTTP Webhook / Long Poll" --> TA["TelegramAdapter (telegram.rs)"]
        TA -- "ChannelMessage" --> BM["BridgeManager (bridge.rs)"]
        BM -- "ChannelBridgeHandle::send_message()" --> KBA["KernelBridgeAdapter (channel_bridge.rs)"]
        KBA -- "kernel.send_message()" --> K["OpenFangKernel (kernel.rs)"]
        K -- "run_agent_loop()" --> AL["AgentLoop (agent_loop.rs)"]
    end
```
**Sources**: [crates/openfang-api/src/channel_bridge.rs:1-112](), [crates/openfang-channels/src/bridge.rs:1-130](), [crates/openfang-kernel/src/kernel.rs:60-151](), [crates/openfang-channels/src/telegram.rs:41-54]()

---

## LLM & Intelligence

### LlmDriver
A trait that provides a standard interface for interacting with different LLM providers (OpenAI, Anthropic, Groq, Ollama, etc.).
*   **Implementation**: `LlmDriver` trait in [crates/openfang-runtime/src/llm_driver.rs:11-25]().
*   **Stubbing**: A `StubDriver` is used when no providers are configured to provide user-friendly errors [crates/openfang-kernel/src/kernel.rs:46-58]().
*   **Specialized Drivers**: For example, `GeminiDriver` handles Google's unique `systemInstruction` and `thoughtSignature` logic [crates/openfang-runtime/src/drivers/gemini.rs:23-40]().

### ModelCatalog
A registry of all known LLM models (130+), their capabilities (tool use, vision), and their pricing.
*   **Implementation**: `ModelCatalog` struct in [crates/openfang-runtime/src/model_catalog.rs:20-51]().
*   **Auth Detection**: Automatically detects configured API keys via environment variables or specialized probes for CLI-based models like Claude Code [crates/openfang-runtime/src/model_catalog.rs:57-117]().

### WebToolsContext
A shared context providing web search and fetch capabilities to agents, supporting multiple providers with automatic fallback.
*   **Implementation**: `WebToolsContext` in [crates/openfang-runtime/src/web_search.rs:25-28]().
*   **Search Priority**: Tavily → Brave → Perplexity → Searxng → DuckDuckGo [crates/openfang-runtime/src/web_search.rs:72-112]().

---

## Specialized Terminology

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Hands** | Pre-configured autonomous capability packages (e.g., "Infisical Sync") that bundle definitions and dependencies. | [crates/openfang-hands/src/registry.rs:39-44]() |
| **MCP** | Model Context Protocol; allows agents to connect to external tool servers via stdio, SSE, or Streamable HTTP. | [crates/openfang-runtime/src/mcp.rs:1-10]() |
| **Taint Tracking** | Security mechanism to prevent data exfiltration (`net_fetch`) or shell injection (`shell_exec`) from untrusted LLM outputs. | [crates/openfang-runtime/src/tool_runner.rs:37-85]() |
| **Phantom Action** | A hallucination where the LLM claims to have sent/posted a message without actually calling a tool. | [crates/openfang-runtime/src/agent_loop.rs:70-87]() |
| **Silent Token** | Special tokens like `NO_REPLY` or `[silent]` that signal the agent loop to terminate without sending a message to the user. | [crates/openfang-runtime/src/agent_loop.rs:91-94]() |
| **Thought Signature** | Metadata required by Gemini 2.5+ thinking models to preserve reasoning context in conversation history. | [crates/openfang-runtime/src/drivers/gemini.rs:69-89]() |

**Diagram: Hands & Skills Registry Mapping**
```mermaid
graph TD
    subgraph "Registry Space"
        HR["HandRegistry (registry.rs)"]
        SR["SkillRegistry (registry.rs)"]
    end

    subgraph "Filesystem Space"
        HT["HAND.toml"] -- "parsed by" --> HR
        SM["SKILL.md"] -- "loaded by" --> SR
    end

    HR -- "spawns" --> A["AgentManifest (agent.rs)"]
    SR -- "provides" --> T["ToolDefinition (tool.rs)"]
```

**Sources**: [crates/openfang-kernel/src/kernel.rs:60-151](), [crates/openfang-runtime/src/tool_runner.rs:1-127](), [crates/openfang-runtime/src/agent_loop.rs:1-167](), [crates/openfang-hands/src/registry.rs:1-140](), [crates/openfang-runtime/src/mcp.rs:1-85](), [crates/openfang-runtime/src/drivers/gemini.rs:1-121]()