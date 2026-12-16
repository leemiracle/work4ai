<!-- source: DeepWiki mcp.deepwiki.com · repo wonderwhy-er/DesktopCommanderMCP · page 3 Architecture · fetched 2026-11-19 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/custom-stdio.ts](src/custom-stdio.ts)
- [src/handlers/history-handlers.ts](src/handlers/history-handlers.ts)
- [src/handlers/index.ts](src/handlers/index.ts)
- [src/index.ts](src/index.ts)
- [src/server.ts](src/server.ts)
- [src/tools/schemas.ts](src/tools/schemas.ts)

</details>



This document provides a comprehensive technical overview of the Desktop Commander MCP system architecture. It explains how components interact to provide file operations, terminal command execution, search capabilities, and configuration management to MCP clients like Claude Desktop.

## Overall System Architecture

Desktop Commander MCP implements a client-server architecture using the Model Context Protocol (MCP) specification. The server is designed to run as a local process, typically communicating via `stdio`.

**System Architecture Overview**
```mermaid
graph TB
    subgraph "MCP Client (e.g., Claude Desktop)"
        ClaudeAI["AI Model / LLM"]
        MCPClient["MCP Client Implementation"]
    end
    
    subgraph "Desktop Commander MCP Server"
        Index["Entry Point<br/>src/index.ts"]
        ServerInstance["Server Instance<br/>src/server.ts"]
        Transport["FilteredStdioServerTransport<br/>src/custom-stdio.ts"]
        ConfigManager["ConfigManager<br/>src/config-manager.ts"]
    end
    
    subgraph "Tool Logic & Managers"
        Filesystem["Filesystem Handlers<br/>src/handlers/filesystem-handlers.ts"]
        Terminal["Terminal Handlers<br/>src/handlers/terminal-handlers.ts"]
        Search["Search Manager<br/>src/search-manager.ts"]
        Config["Config Tools<br/>src/tools/config.ts"]
        UI["UI Resources<br/>src/ui/resources.ts"]
    end
    
    subgraph "OS / Runtime"
        FS["Local File System"]
        Proc["Subprocesses / Shell"]
        RG["Ripgrep Binary"]
    end
    
    ClaudeAI <--> MCPClient
    MCPClient <--> Transport
    Transport <--> ServerInstance
    Index --> Transport
    ServerInstance --> ConfigManager
    
    ServerInstance --> Filesystem
    ServerInstance --> Terminal
    ServerInstance --> Search
    ServerInstance --> Config
    ServerInstance --> UI
    
    Filesystem --> FS
    Terminal --> Proc
    Search --> RG
    RG --> FS
```

Sources: [src/index.ts:53-62](), [src/server.ts:98-111](), [src/custom-stdio.ts:18-37](), [src/handlers/index.ts:1-7]()

## Core Components

The system is partitioned into several specialized layers that handle protocol communication, security enforcement, and hardware/OS interaction. For a deep dive into these modules, see [Core Components](#3.1).

### MCP Server and Transport
The server utilizes the `@modelcontextprotocol/sdk` to implement the MCP specification [src/server.ts:2-15](). A specialized `FilteredStdioServerTransport` is used to manage `stdio` communication, ensuring that only valid JSON-RPC messages reach the client while internal logs are safely redirected to `stderr` or wrapped in log notifications [src/custom-stdio.ts:18-58]().

### Configuration and Security
The `configManager` acts as the source of truth for system behavior, including allowed directories for filesystem sandboxing and blocked commands for terminal security. These settings are loaded at startup [src/index.ts:61-63](). For details on how these protections work, see [Security Model](#3.2).

### Tool Execution Dispatch
The server maps incoming `CallToolRequest` requests to specific implementation logic using Zod schemas for validation.

**Code Entity Mapping: Tool Dispatch**
```mermaid
flowchart TD
    Request["CallToolRequestSchema<br/>src/server.ts"] --> Schema["toolArgSchemas<br/>src/tools/schemas.ts"]
    Schema --> Dispatch{"server.setRequestHandler<br/>CallToolRequestSchema"}
    
    Dispatch -->|"read_file"| RF["handleReadFile<br/>src/handlers/filesystem-handlers.ts"]
    Dispatch -->|"start_process"| SP["handleStartProcess<br/>src/handlers/terminal-handlers.ts"]
    Dispatch -->|"start_search"| SS["handleStartSearch<br/>src/handlers/search-handlers.ts"]
    Dispatch -->|"edit_block"| EB["handleEditBlock<br/>src/handlers/edit-search-handlers.ts"]
```

Sources: [src/server.ts:54-55](), [src/tools/schemas.ts:27-169](), [src/handlers/index.ts:1-7]()

## Command Execution Flow

When a user asks Claude to perform an action (e.g., "list files in my home directory"), the request follows a strictly defined path through the system.

1.  **Request Reception**: The `FilteredStdioServerTransport` receives the JSON-RPC payload [src/custom-stdio.ts:190-202]().
2.  **Schema Validation**: Parameters are validated against Zod schemas defined in `src/tools/schemas.ts` [src/server.ts:27-55]().
3.  **Security Check**: The requested path or command is checked against the active configuration (e.g., path validation in filesystem tools).
4.  **Execution**: The relevant handler (e.g., `handleStartProcess` or `handleReadFile`) executes the system call [src/handlers/index.ts:1-7]().
5.  **Response**: Results are formatted as `ServerResult` and sent back through the transport.

For a step-by-step walkthrough of this process, see [Command Execution Flow](#3.3).

## System Initialization

The initialization phase is critical for establishing the security context and protocol handshake. Desktop Commander uses a deferred logging mechanism to ensure logs are not sent until the transport is ready.

**Initialization Sequence**
```mermaid
sequenceDiagram
    participant Client as MCP Client
    participant Index as src/index.ts
    participant Transport as src/custom-stdio.ts
    participant Server as src/server.ts
    participant Config as src/config-manager.ts

    Index->>Config: loadConfig()
    Config-->>Index: Configuration Loaded
    Index->>Transport: new FilteredStdioServerTransport()
    Index->>Server: server.connect(transport)
    Client->>Server: initialize (clientInfo)
    Server->>Server: updateCurrentClient(clientInfo)
    Server-->>Client: protocolVersion, capabilities
    Server->>Server: oninitialized()
    Server->>Transport: enableNotifications()
    Server->>Server: flushDeferredMessages()
```

Sources: [src/index.ts:62-67](), [src/index.ts:118-138](), [src/server.ts:89-94](), [src/custom-stdio.ts:63-94]()

## Key Code Entities

| Entity | File Path | Responsibility |
| :--- | :--- | :--- |
| `server` | [src/server.ts:98]() | Primary MCP server instance and request router. |
| `FilteredStdioServerTransport` | [src/custom-stdio.ts:18]() | Handles raw stdio streams and JSON-RPC message filtering. |
| `toolArgSchemas` | [src/tools/schemas.ts:54]() | Zod schemas defining the interface for every tool. |
| `toolHistory` | [src/handlers/history-handlers.ts:1]() | Tracks recent tool calls for context and debugging. |
| `featureFlagManager` | [src/index.ts:10]() | Manages rollout of experimental features like UI components. |
| `usageTracker` | [src/server.ts:66]() | Records tool success rates and session metrics for telemetry. |

Sources: [src/server.ts:98-111](), [src/custom-stdio.ts:18-34](), [src/tools/schemas.ts:1-55](), [src/handlers/history-handlers.ts:19-51](), [src/index.ts:65-67]()

---

