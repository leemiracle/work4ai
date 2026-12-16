<!-- source: DeepWiki mcp.deepwiki.com · repo RightNow-AI/openfang · page 6 User Interfaces · fetched 2026-11-16 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openfang-api/static/index_body.html](crates/openfang-api/static/index_body.html)
- [crates/openfang-api/static/js/pages/agents.js](crates/openfang-api/static/js/pages/agents.js)
- [crates/openfang-cli/src/main.rs](crates/openfang-cli/src/main.rs)

</details>



OpenFang provides five primary interaction methods for managing agents and the kernel: a **Command-Line Interface (CLI)**, a **Web Dashboard**, a **Desktop Application**, an **OpenAI-compatible API**, and **SDKs** for programmatic integration. All interfaces converge on the underlying `OpenFangKernel` via the API server or direct library linkage, ensuring consistent behavior across modalities.

For detailed information on each interface:
- CLI commands and TUI modes: see [Command-Line Interface](#6.1)
- Web dashboard features and pages: see [Web Dashboard](#6.2)
- OpenAI SDK integration: see [OpenAI-Compatible API](#6.3)
- Desktop app architecture: see [Desktop Application](#6.4)
- JavaScript and Python SDKs: see [JavaScript and Python SDKs](#6.5)

---

## Interface Architecture Overview

All user-facing interfaces converge on the kernel through a unified request pipeline. The CLI can operate in two modes: **daemon mode** (communicating with a running API server via HTTP) or **in-process mode** (booting an ephemeral kernel for single-shot commands) [[crates/openfang-cli/src/main.rs:1-4]](). The web dashboard and OpenAI-compatible API always require a running daemon. The desktop application embeds the server directly [[crates/openfang-desktop/src/server.rs:61-66]]().

**Diagram: Interface Convergence Architecture**

```mermaid
graph TB
    subgraph "User_Interfaces"
        [CLI] --> ["openfang-cli"]
        [Browser] --> ["Alpine.js_SPA"]
        [IDE] --> ["OpenAI_SDK"]
        [Desktop] --> ["openfang-desktop"]
        [PythonSDK] --> ["@openfang/sdk"]
    end
    
    subgraph "API_Server_openfang-api"
        [HTTP] --> ["/api/*_routes"]
        [WS] --> ["/ws_WebSocket"]
        [SSE] --> ["/events_SSE"]
        [OpenAI] --> ["/v1/chat/completions"]
    end
    
    subgraph "Middleware_Pipeline"
        [CORS] --> ["CorsLayer"]
        [Auth] --> ["AuthMiddleware"]
        [RateLimit] --> ["RateLimitLayer"]
        [Logging] --> ["RequestLogger"]
        [Security] --> ["SecurityHeaders"]
    end
    
    subgraph "Kernel_Layer"
        [KernelHandle] --> ["Arc<OpenFangKernel>"]
        [Registry] --> ["AgentRegistry"]
        [Memory] --> ["MemorySubstrate"]
        [EventBus] --> ["EventBus"]
    end
    
    [CLI] -->|"HTTP"| [HTTP]
    [CLI] -.->|"In-Process"| [KernelHandle]
    [Browser] --> [HTTP]
    [Browser] --> [WS]
    [Browser] --> [SSE]
    [IDE] --> [OpenAI]
    [Desktop] --> [HTTP]
    [PythonSDK] --> [HTTP]
    
    [HTTP] --> [CORS]
    [WS] --> [CORS]
    [SSE] --> [CORS]
    [OpenAI] --> [CORS]
    
    [CORS] --> [Auth]
    [Auth] --> [RateLimit]
    [RateLimit] --> [Logging]
    [Logging] --> [Security]
    
    [Security] --> [KernelHandle]
    
    [KernelHandle] --> [Registry]
    [KernelHandle] --> [Memory]
    [KernelHandle] --> [EventBus]
```

**Sources:**
- [crates/openfang-cli/src/main.rs:1-100]()
- [crates/openfang-api/static/index_body.html:1-50]()
- [crates/openfang-desktop/src/server.rs:6-12]()

---

## Command-Line Interface

The CLI is implemented in `openfang-cli` and provides 50+ commands organized into categories [[crates/openfang-cli/src/main.rs:108-210]](). It supports a "Quick Start" flow involving `init`, `start`, and `chat` [[crates/openfang-cli/src/main.rs:78-81]](). It includes specialized handlers for interrupts to ensure clean process exits [[crates/openfang-cli/src/main.rs:33-60]]().

### Command Structure

**Diagram: CLI Command Hierarchy**

```mermaid
graph TB
    [Root] --> ["openfang"]
    
    [Root] --> [Init] --> ["init"]
    [Root] --> [Start] --> ["start"]
    [Root] --> [Stop] --> ["stop"]
    [Root] --> [Chat] --> ["chat"]
    [Root] --> [Tui] --> ["tui"]
    [Root] --> [Status] --> ["status"]
    [Root] --> [Doctor] --> ["doctor"]
    
    [Root] --> [Agent] --> ["AgentCommands"]
    [Agent] --> [AgentNew] --> ["new"]
    [Agent] --> [AgentSpawn] --> ["spawn"]
    [Agent] --> [AgentList] --> ["list"]
    [Agent] --> [AgentChat] --> ["chat"]
    [Agent] --> [AgentKill] --> ["kill"]
    
    [Root] --> [Models] --> ["ModelsCommands"]
    [Models] --> [ModelsList] --> ["list"]
    [Models] --> [ModelsProviders] --> ["providers"]
    
    [Root] --> [Config] --> ["ConfigCommands"]
    [Config] --> [ConfigShow] --> ["show"]
    [Config] --> [ConfigEdit] --> ["edit"]
    
    [Root] --> [Skill] --> ["SkillCommands"]
    [Root] --> [Channel] --> ["ChannelCommands"]
    [Root] --> [Hand] --> ["HandCommands"]
    [Root] --> [Workflow] --> ["WorkflowCommands"]
    [Root] --> [Trigger] --> ["TriggerCommands"]
    [Root] --> [Vault] --> ["VaultCommands"]
```

**Sources:**
- [crates/openfang-cli/src/main.rs:88-210]()

---

## Web Dashboard

The web dashboard is a single-page application (SPA) built with Alpine.js and served by the API server [[crates/openfang-api/static/index_body.html:1-2]](). It includes a multi-step **Agent Spawn Wizard** in `agentsPage()` that handles personality presets and tool profile selection [[crates/openfang-api/static/js/pages/agents.js:19-63]]().

### Authentication and Monitoring

The dashboard supports `session` (username/password) and `apikey` authentication modes [[crates/openfang-api/static/index_body.html:7-25]](). It tracks connection state via a `status-dot` and displays real-time agent counts through the `connected` and `agentCount` state variables [[crates/openfang-api/static/index_body.html:49-56]]().

**Key Dashboard Components:**
- **Sidebar:** Navigation between Chat, Sessions, Approvals, and Comms [[crates/openfang-api/static/index_body.html:58-86]]().
- **Agent Wizard:** Step-by-step configuration using `spawnForm` for LLM providers, system prompts, and `ToolProfile` capabilities [[crates/openfang-api/static/js/pages/agents.js:33-40]]().
- **Personality Presets:** Pre-configured "souls" (Professional, Friendly, Technical) to quickly define agent behavior [[crates/openfang-api/static/js/pages/agents.js:60-72]]().

**Sources:**
- [crates/openfang-api/static/index_body.html:1-100]()
- [crates/openfang-api/static/js/pages/agents.js:19-130]()

---

## Desktop Application

The `openfang-desktop` crate provides a native application using Tauri 2.0. It manages an **embedded server** lifecycle, allowing it to run without a separate daemon process [[crates/openfang-desktop/src/server.rs:61-66]]().

### Embedded Server Lifecycle

When the desktop app starts, the `start_server` function:
1. Loads environment variables from `~/.openfang/.env` and `secrets.env` [[crates/openfang-desktop/src/server.rs:156-170]]().
2. Boots a local `OpenFangKernel` [[crates/openfang-desktop/src/server.rs:73]]().
3. Binds an `axum` server to a random available port on `127.0.0.1` [[crates/openfang-desktop/src/server.rs:77-80]]().
4. Spawns background agents and handles graceful shutdown via a `ServerHandle` [[crates/openfang-desktop/src/server.rs:15-45]]().

**Sources:**
- [crates/openfang-desktop/src/server.rs:15-111]()

---

## OpenAI-Compatible API & SDKs

OpenFang exposes an OpenAI-compatible interface at `/v1/chat/completions`. This allows developers to use standard OpenAI SDKs (Python, JS) to interact with OpenFang agents.

### Interaction Comparison

| Interface | Primary Use Case | Technology |
|-----------|------------------|------------|
| **CLI** | Server management, dev workflows | Rust (`clap`, `ratatui`) [[crates/openfang-cli/src/main.rs:16-105]]() |
| **Web Dashboard** | Human-agent interaction, monitoring | Alpine.js, Tailwind [[crates/openfang-api/static/index_body.html:1-2]]() |
| **Desktop App** | Local-first agent workstation | Tauri, Rust, WebView [[crates/openfang-desktop/src/server.rs:1-12]]() |
| **OpenAI API** | Third-party tool integration | REST, SSE |
| **SDKs** | Programmatic agent orchestration | JS/TS, Python |

**Sources:**
- [crates/openfang-cli/src/main.rs:1-100]()
- [crates/openfang-desktop/src/server.rs:1-15]()
- [crates/openfang-api/static/index_body.html:1-100]()

---

