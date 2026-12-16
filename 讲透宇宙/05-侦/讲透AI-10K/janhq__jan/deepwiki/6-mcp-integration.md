<!-- source: DeepWiki mcp.deepwiki.com · repo janhq/jan · page 6 MCP Integration · fetched 2026-11-19 -->

# MCP Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/core/mcp/commands.rs](src-tauri/src/core/mcp/commands.rs)
- [src-tauri/src/core/mcp/constants.rs](src-tauri/src/core/mcp/constants.rs)
- [src-tauri/src/core/mcp/helpers.rs](src-tauri/src/core/mcp/helpers.rs)
- [src-tauri/src/core/mcp/lockfile.rs](src-tauri/src/core/mcp/lockfile.rs)
- [src-tauri/src/core/mcp/mod.rs](src-tauri/src/core/mcp/mod.rs)
- [src-tauri/src/core/mcp/models.rs](src-tauri/src/core/mcp/models.rs)
- [src-tauri/src/core/mcp/tests.rs](src-tauri/src/core/mcp/tests.rs)
- [src-tauri/utils/src/network.rs](src-tauri/utils/src/network.rs)
- [web-app/src/hooks/useMCPServers.ts](web-app/src/hooks/useMCPServers.ts)
- [web-app/src/routes/settings/mcp-servers.tsx](web-app/src/routes/settings/mcp-servers.tsx)

</details>



## Purpose and Scope

This document provides a high-level overview of Jan's Model Context Protocol (MCP) integration, enabling external tools and capabilities to be added to AI assistants. The MCP system allows Jan to connect to external and internal MCP servers via multiple transport types (`stdio`, `HTTP`, and `SSE`), discover available tool schemas, and execute tools during AI inference with robust timeout, caching, and approval workflows.

As a parent page, this document outlines the architecture, configuration models, and transport layers. For detailed mechanics, refer to the child pages:
- For server configuration UI, transport types, OAuth, health monitoring, and lock file management, see [MCP Server Lifecycle](#6.1).
- For tool discovery, caching, execution timeouts, cancellation, and approval workflows, see [Tool Execution](#6.2).
- For Jan's own built-in MCP server and the `jan mcp serve` CLI command, see [Jan as an MCP Server](#6.3).

---

## Architecture Overview

Jan's MCP subsystem coordinates frontend React settings with a robust Rust backend built on the `rmcp` crate. The system manages server states, transport connections, active processes, and tool definitions within Tauri's `AppState`.

### System Components Diagram

```mermaid
graph TB
    subgraph "Frontend Layer"
        MCPSettingsUI["MCPServersDesktop<br/>web-app/src/routes/settings/mcp-servers.tsx"]
        useMCPServers["useMCPServers Hook<br/>web-app/src/hooks/useMCPServers.ts"]
    end

    subgraph "Tauri Backend State"
        AppState["AppState<br/>src-tauri/src/core/state.rs"]
        mcp_servers["mcp_servers<br/>SharedMcpServers"]
        mcp_active_servers["mcp_active_servers<br/>HashMap<String, Value>"]
        mcp_server_pids["mcp_server_pids<br/>HashMap<String, u32>"]
        mcp_monitoring_tasks["mcp_monitoring_tasks<br/>JoinHandle tracking"]
        tool_call_cancellations["tool_call_cancellations<br/>oneshot::Sender"]
        mcp_settings["mcp_settings<br/>McpSettings"]
        mcp_reconnect_notify["mcp_reconnect_notify<br/>Arc<Notify>"]
        mcp_last_known_tools["mcp_last_known_tools<br/>HashMap<String, Vec<ToolWithServer>>"]
    end

    subgraph "MCP Commands (src-tauri/src/core/mcp/commands.rs)"
        activate_mcp_server["activate_mcp_server"]
        deactivate_mcp_server["deactivate_mcp_server"]
        collect_mcp_tools["collect_mcp_tools"]
        call_tool["call_tool"]
        cancel_tool_call["cancel_tool_call"]
        restart_mcp_servers["restart_mcp_servers"]
    end

    subgraph "Transport Layer (rmcp crate)"
        TokioChildProcess["TokioChildProcess<br/>stdio transport"]
        StreamableHttpClient["StreamableHttpClientTransport<br/>HTTP transport"]
        SseClient["SseClientTransport<br/>SSE transport"]
    end

    subgraph "Running Services (rmcp crate)"
        RunningMcpService["RunningMcpService<br/>src-tauri/src/core/state.rs"]
        rmcp_service["rmcp::RunningService<br/>list_all_tools()<br/>call_tool()"]
    end

    subgraph "Storage"
        mcp_config_json["mcp_config.json<br/>Jan Data Folder"]
        lock_files["mcp_lock_*.json<br/>Process tracking"]
    end

    MCPSettingsUI --> useMCPServers
    useMCPServers --> activate_mcp_server
    useMCPServers --> deactivate_mcp_server

    activate_mcp_server --> AppState
    deactivate_mcp_server --> AppState
    collect_mcp_tools --> mcp_servers
    call_tool --> mcp_servers

    AppState --> mcp_servers
    AppState --> mcp_active_servers
    AppState --> mcp_server_pids
    AppState --> mcp_monitoring_tasks
    AppState --> tool_call_cancellations
    AppState --> mcp_settings
    AppState --> mcp_reconnect_notify
    AppState --> mcp_last_known_tools

    activate_mcp_server --> TokioChildProcess
    activate_mcp_server --> StreamableHttpClient
    activate_mcp_server --> SseClient

    TokioChildProcess --> RunningMcpService
    StreamableHttpClient --> RunningMcpService
    SseClient --> RunningMcpService

    RunningMcpService --> rmcp_service
    mcp_servers --> rmcp_service

    TokioChildProcess --> lock_files
    mcp_config_json -.->|"load on startup"| AppState
```

**Sources:** [src-tauri/src/core/state.rs:55-89](), [src-tauri/src/core/mcp/commands.rs:39-43](), [src-tauri/src/core/mcp/helpers.rs:62-95](), [web-app/src/hooks/useMCPServers.ts:72-110](), [src-tauri/src/core/mcp/models.rs:96-102]()

---

## Configuration System

MCP configurations are stored in `mcp_config.json` inside the application data directory [src-tauri/src/core/mcp/helpers.rs:67-74](). They are managed via the Zustand `useMCPServers` hook on the frontend [web-app/src/hooks/useMCPServers.ts:56-183]() and parsed into typed structures in Rust [src-tauri/src/core/mcp/models.rs:7-56]().

### Configuration Structures

| Component / Type | Scope | Description | File Reference |
|------------------|-------|-------------|----------------|
| `MCPServerConfig` | Frontend (TypeScript) | Defines server command, arguments, environment variables, transport type, URL, and capability tags. | [web-app/src/hooks/useMCPServers.ts:5-19]() |
| `McpServerConfig` | Backend (Rust) | Parsed server config containing transport type, command, arguments, environment, and timeout durations. | [src-tauri/src/core/mcp/models.rs:7-16]() |
| `MCPSettings` | Frontend (TypeScript) | Runtime settings including tool call timeout, restart delays, and smart tool routing options. | [web-app/src/hooks/useMCPServers.ts:26-42]() |
| `McpSettings` | Backend (Rust) | Rust representation of runtime settings stored alongside server definitions. | [src-tauri/src/core/mcp/models.rs:101-123]() |

**Sources:** [src-tauri/src/core/mcp/models.rs:7-123](), [web-app/src/hooks/useMCPServers.ts:5-42]()

For configuration UI details and dialog management, see [MCP Server Lifecycle](#6.1).

---

## Transport Types

Jan communicates with MCP servers across three primary transport mechanisms.

### Stdio Transport (Child Process)

The `stdio` transport spawns local processes via `tokio::process::Command` and communicates over standard input/output [src-tauri/src/core/mcp/helpers.rs:1-18]().

```mermaid
graph TD
    A["McpServerConfig<br/>command, args, env"] --> B["Command Builder<br/>tokio::process::Command"]
    B --> C["TokioChildProcess"]
    C --> D["RunningMcpService"]
    D --> E["SharedMcpServers<br/>mcp_servers"]
    C --> F["mcp_server_pids<br/>Track process ID"]
    F --> G["Lock File System<br/>create_lock_file"]

    subgraph "Natural Language Space"
        NL_A["User defines server command"]
        NL_B["Jan launches child process"]
        NL_C["Jan tracks process ID"]
        NL_D["Jan manages lock files"]
    end

    subgraph "Code Entity Space"
        CE_A["McpServerConfig (src-tauri/src/core/mcp/models.rs)"]
        CE_B["tokio::process::Command (src-tauri/src/core/mcp/helpers.rs)"]
        CE_C["rmcp::transport::TokioChildProcess (src-tauri/src/core/mcp/helpers.rs)"]
        CE_D["RunningMcpService (src-tauri/src/core/state.rs)"]
        CE_E["AppState.mcp_servers (src-tauri/src/core/state.rs)"]
        CE_F["AppState.mcp_server_pids (src-tauri/src/core/state.rs)"]
        CE_G["mcp::lockfile (src-tauri/src/core/mcp/lockfile.rs)"]
    end

    NL_A --> CE_A
    NL_B --> CE_B
    NL_C --> CE_F
    NL_D --> CE_G

    CE_A --> CE_B
    CE_B --> CE_C
    CE_C --> CE_D
    CE_D --> CE_E
    CE_C --> CE_F
    CE_F --> CE_G
```

**Sources:** [src-tauri/src/core/mcp/helpers.rs:1-18](), [src-tauri/src/core/mcp/lockfile.rs:25-57](), [src-tauri/src/core/state.rs:55-75]()

### HTTP and SSE Transports

For remote or HTTP-based MCP servers, Jan utilizes streamable HTTP clients and Server-Sent Events (SSE) configured via `StreamableHttpClientTransport` [src-tauri/src/core/mcp/helpers.rs:3-6]().

```mermaid
graph TD
    A["McpServerConfig<br/>type: 'http' or 'sse', url, headers"] --> B["StreamableHttpClientTransport"]
    B --> C["RunningMcpService"]
    C --> D["SharedMcpServers<br/>mcp_servers"]

    subgraph "Natural Language Space"
        NL_A["User configures HTTP/SSE URL"]
        NL_B["Jan establishes streamable transport"]
        NL_C["Jan registers running service"]
    end

    subgraph "Code Entity Space"
        CE_A["McpServerConfig (src-tauri/src/core/mcp/models.rs)"]
        CE_B["StreamableHttpClientTransport (src-tauri/src/core/mcp/helpers.rs)"]
        CE_C["RunningMcpService (src-tauri/src/core/state.rs)"]
        CE_D["AppState.mcp_servers (src-tauri/src/core/state.rs)"]
    end

    NL_A --> CE_A
    NL_B --> CE_B
    NL_C --> CE_C

    CE_A --> CE_B
    CE_B --> CE_C
    CE_C --> CE_D
```

**Sources:** [src-tauri/src/core/mcp/helpers.rs:3-6](), [src-tauri/src/core/state.rs:55-60]()

---

## Server Lifecycle Management

Servers are initialized on startup via `run_mcp_commands` [src-tauri/src/core/mcp/helpers.rs:63-162]() or activated on demand via `activate_mcp_server` [src-tauri/src/core/mcp/commands.rs:164-174](). Background monitoring tasks (`monitor_mcp_server_handle`) perform periodic health checks and handle exponential backoff reconnections [src-tauri/src/core/mcp/helpers.rs:165-205]().

For complete details on server activation, deactivation, OAuth, and lock file management, see [MCP Server Lifecycle](#6.1).

---

## Tool Discovery and Execution

Tools are collected dynamically using `collect_mcp_tools`, which queries active servers while maintaining `mcp_last_known_tools` to prevent prompt schema invalidation during transient disconnects [src-tauri/src/core/mcp/commands.rs:42-142](). Tool execution supports configurable timeouts [src-tauri/src/core/mcp/commands.rs:25-27](), result truncation [src-tauri/src/core/mcp/models.rs:153-161](), and cancellation tokens [src-tauri/src/core/mcp/commands.rs:153-161]().

For detailed information on the tool execution pipeline, caching strategies, and user approval workflows, see [Tool Execution](#6.2).

---

## Jan as an MCP Server

In addition to consuming external tools, Jan implements its own MCP server (`src-tauri/src/core/mcp/server`) and exposes a `jan mcp serve` CLI command. This enables external MCP clients to invoke Jan's internal tools and capabilities.

For implementation details and CLI usage, see [Jan as an MCP Server](#6.3).

---

## Child Pages

- [MCP Server Lifecycle](#6.1) — Detailed coverage of the server configuration UI, transport initialization (`stdio`, `HTTP`, `SSE`), OAuth flows, server activation/deactivation, health monitoring, and lock file management.
- [Tool Execution](#6.2) — Comprehensive breakdown of MCP tool discovery, caching via `mcp_last_known_tools`, execution pipelines with timeouts, cancellation, and approval workflows.
- [Jan as an MCP Server](#6.3) — Documentation for Jan's internal MCP server implementation and the `jan mcp serve` CLI interface exposing capabilities to external clients.

---

