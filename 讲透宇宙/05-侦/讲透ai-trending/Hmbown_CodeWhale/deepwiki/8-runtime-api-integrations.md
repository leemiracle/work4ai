<!-- source: DeepWiki mcp.deepwiki.com · repo Hmbown/CodeWhale · page 8 Runtime API & Integrations · fetched 2026-11-19 -->

# Runtime API & Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui/src/runtime_api.rs](crates/tui/src/runtime_api.rs)
- [crates/tui/src/runtime_api/tests.rs](crates/tui/src/runtime_api/tests.rs)

</details>



CodeWhale provides a robust suite of external-facing interfaces designed for local automation, editor integration, and remote messaging. These interfaces allow the core engine to be controlled by supervisors other than the primary Terminal User Interface (TUI).

### High-Level Architecture

The following diagram illustrates how external supervisors and bridges interact with the CodeWhale engine via the runtime server.

**Diagram: Runtime API Connectivity**
```mermaid
graph TD
    subgraph "External_Supervisors"
        ["Zed_Editor"] -- "JSON-RPC (stdio)" --> ["codewhale_serve_--acp"]
        ["VS_Code_Extension"] -- "HTTP/SSE" --> ["codewhale_serve_--http"]
        ["Messaging_Bridges"] -- "HTTP/SSE" --> ["bridge-core"]
    end

    subgraph "CodeWhale_Runtime"
        ["codewhale_serve_--acp"] --> ["Runtime"]
        ["codewhale_serve_--http"] --> ["RuntimeApiState"]
        ["bridge-core"] --> ["codewhale_serve_--http"]
    end

    subgraph "Data_Persistence"
        ["RuntimeApiState"] --> ["SharedRuntimeThreadManager"]
        ["RuntimeApiState"] --> ["SharedTaskManager"]
        ["RuntimeApiState"] --> ["SkillStateStore"]
    end
```
Sources: [crates/tui/src/runtime_api.rs:89-115](), [crates/tui/src/runtime_api.rs:118-143]()

---

### HTTP/SSE Runtime API & ACP Server
The `codewhale serve --http` command activates a local Axum-based web server that exposes the full capability of the engine. It manages `ThreadRecord` [crates/tui/src/runtime_api.rs:52](), `TaskRecord` [crates/tui/src/runtime_api.rs:62](), and `AutomationRecord` [crates/tui/src/runtime_api.rs:38]() entities through a RESTful interface, while providing real-time updates via Server-Sent Events (SSE). 

The `RuntimeApiState` struct encapsulates the shared managers for tasks, threads, automations, and skills [crates/tui/src/runtime_api.rs:89-115](). It also includes support for a mobile control page [crates/tui/src/runtime_api.rs:135-138](). The API implements a security model via `require_runtime_token` and `resolve_runtime_auth` [crates/tui/src/runtime_api.rs:77]().

The `codewhale serve --acp` command provides a JSON-RPC 2.0 over stdio interface for editor clients like Zed, implementing the Agent Client Protocol (ACP) for session management and prompting.

For details, see [HTTP/SSE Runtime API & ACP Server](#8.1).

Sources: [crates/tui/src/runtime_api.rs:89-115](), [crates/tui/src/runtime_api.rs:38-67](), [crates/tui/src/runtime_api.rs:77-77]()

---

### Messaging Bridges (Feishu, Telegram, Weixin & WeCom)
CodeWhale includes Node.js-based integrations that bridge the local HTTP runtime to enterprise and consumer messaging platforms. These bridges allow users to interact with their local agent from a mobile device or chat client.

These bridges implement a security model using allowlists and the `CODEWHALE_RUNTIME_TOKEN`. They connect to the runtime via the `RuntimeApiOptions` configuration [crates/tui/src/runtime_api.rs:118-143](). Supported commands include `/status`, `/threads`, `/new`, and `/resume`. Deployment on platforms like Tencent Lighthouse with systemd is supported for persistent remote access.

For details, see [Messaging Bridges (Feishu, Telegram, Weixin & WeCom)](#8.2).

Sources: [crates/tui/src/runtime_api.rs:118-143]()

---

### Hooks System
The `codewhale-hooks` crate provides a lifecycle event system, allowing external systems to react to events within the CodeWhale runtime. It supports events such as `tool_call_before` and `tool_call_after`.

Hooks can be configured in `config.toml` to trigger on specific conditions. Supported hook types include:
*   **Stdout**: Prints events as JSON lines to stdout.
*   **Jsonl**: Appends events to a persistent `.jsonl` file.
*   **Webhook**: POSTs events to a remote HTTP endpoint using `reqwest`.

For details, see [Hooks System](#8.3).

---

### Community Web Site
The project's public presence at `codewhale.net` is a Next.js 15 application deployed on Cloudflare Workers. It serves as the documentation hub and community feed.

The site features a Cloudflare Cron Trigger that calls `deepseek-v4-flash` to curate "Today's Dispatch" from GitHub, storing data in Workers KV. The design adheres to the "Yamen" tech aesthetic.

For details, see [Community Web Site](#8.4).

---

### VS Code Extension
The official CodeWhale VS Code extension (`extensions/vscode`) integrates CodeWhale directly into the development environment. It connects to a local `codewhale serve --http` runtime.

The extension provides an "Agent View" webview for displaying thread summaries and restore points, status bar integration, and various commands like `startRuntime` and `refreshAgentView`. Configuration settings such as `runtimeHost`, `runtimePort`, and `runtimeToken` allow the extension to securely communicate with the background process.

For details, see [VS Code Extension](#8.5).

---

### Integration Protocols & State Parity
CodeWhale ensures consistency across its different integration points by sharing core protocol definitions. The `RuntimeThreadManager` provides persistence for threads, turns, and items [crates/tui/src/runtime_api.rs:49-54]().

**Diagram: Entity Relationship to Code Symbols**
```mermaid
classDiagram
    class ThreadRecord {
        +String id
        +DateTime created_at
        +PathBuf workspace
        +String mode
    }
    class TaskRecord {
        +String id
        +TaskStatus status
    }
    class RuntimeApiState {
        +SharedTaskManager task_manager
        +SharedRuntimeThreadManager runtime_threads
        +SharedSubAgentManager sub_agent_manager
    }
    class RuntimeEventEnvelope {
        +u32 schema_version
        +Value payload
    }
    ThreadRecord "1" -- "*" TaskRecord : can_be_associated
    RuntimeApiState ..> ThreadRecord : manages
    RuntimeApiState ..> RuntimeEventEnvelope : streams
```
Sources: [crates/tui/src/runtime_api.rs:49-67](), [crates/tui/src/runtime_api.rs:89-115](), [crates/tui/src/runtime_api.rs:23-26]()

| Entity | Code Symbol | Purpose |
| :--- | :--- | :--- |
| **Thread** | `ThreadRecord` | Persistence of conversation context and status [crates/tui/src/runtime_api.rs:52](). |
| **Task** | `TaskRecord` | Tracking background task execution [crates/tui/src/runtime_api.rs:62](). |
| **API State** | `RuntimeApiState` | In-memory server state for Axum routes [crates/tui/src/runtime_api.rs:89](). |
| **Event Envelope** | `RuntimeEventEnvelope` | Standardized wrapper for SSE/Socket events [crates/tui/src/runtime_api.rs:25](). |
| **MCP Pool** | `McpPool` | Connection pooling for Model Context Protocol servers [crates/tui/src/runtime_api.rs:46](). |

Sources: [crates/tui/src/runtime_api.rs:23-67](), [crates/tui/src/runtime_api.rs:89-115]()

---

