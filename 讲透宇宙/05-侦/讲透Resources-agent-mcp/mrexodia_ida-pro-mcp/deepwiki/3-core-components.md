<!-- source: DeepWiki mcp.deepwiki.com · repo mrexodia/ida-pro-mcp · page 3 Core Components · fetched 2026-11-16 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ida_pro_mcp/ida_mcp/__init__.py](src/ida_pro_mcp/ida_mcp/__init__.py)
- [src/ida_pro_mcp/idalib_server.py](src/ida_pro_mcp/idalib_server.py)
- [src/ida_pro_mcp/server.py](src/ida_pro_mcp/server.py)

</details>



The ida-pro-mcp system consists of four major components that work together to bridge MCP clients with IDA Pro's reverse engineering capabilities. This page documents the purpose, structure, and interaction patterns of these components.

For detailed API reference of exposed functions, see [API Reference](#4). For architectural patterns and communication protocols, see [System Architecture](#2).

## Component Overview

| Component | File(s) | Primary Role |
|-----------|---------|--------------|
| **MCP Proxy Server** | `src/ida_pro_mcp/server.py` | Routes MCP requests between clients and IDA Pro plugin; manages installation and configuration [src/ida_pro_mcp/server.py:62-63] |
| **IDA Pro Plugin** | `src/ida_pro_mcp/ida_mcp.py`, `src/ida_pro_mcp/ida_mcp/` | Exposes IDA SDK functionality via HTTP/SSE server; implements RPC registry and API modules [src/ida_pro_mcp/ida_mcp/__init__.py:1-12] |
| **Headless Server** | `src/ida_pro_mcp/idalib_server.py`, `src/ida_pro_mcp/idalib_supervisor.py`, `src/ida_pro_mcp/idalib_session_manager.py` | Runs IDA Pro without GUI using `idapro` (idalib) for automated analysis workflows and multi-session management [src/ida_pro_mcp/idalib_server.py:9-12] |
| **RPC Infrastructure** | `src/ida_pro_mcp/ida_mcp/rpc.py`, `src/ida_pro_mcp/ida_mcp/sync.py` | Provides decorator-based API registration and thread-safe execution layer [src/ida_pro_mcp/ida_mcp/__init__.py:7-9] |

**Component Architecture**
```mermaid
graph TB
    subgraph Clients["MCP Clients"]
        [ClaudeDesktop]
        [VSCodeCline]
        [CursorIDE]
    end
    
    subgraph ProxyLayer["Proxy Layer (server.py)"]
        [ProxyServer]-- "dispatch_proxy()" -->[McpServerInstance]
        [InstallManager]-- "run_install_command()" -->[ConfigGen]
    end
    
    subgraph IDAEnvironment["IDA Pro Environment"]
        [PluginLoader]-- "class MCP(idaapi.plugin_t)" -->[RunMethod]
        
        subgraph PluginPackage["ida_mcp/ Package"]
            [HTTPServer]-- "IdaMcpHttpRequestHandler" -->[Port13337]
            [RPCRegistry]-- "MCP_SERVER" -->[ToolResourceDecorators]
            [SyncLayer]-- "@idasync" -->[SyncWrapper]
            [APIModules]-- "api_core.py, etc." -->[FunctionRegistry]
        end
        
        [IDACore]-- "Main Thread" -->[ExecuteSync]
    end
    
    subgraph HeadlessMode["Headless Mode (idalib_server.py)"]
        [HeadlessServer]-- "idapro.open_database()" -->[IdalibServe]
        [SessionMgr]-- "get_session_manager()" -->[IDASessionManager]
    end
    
    [ClaudeDesktop] --> [ProxyServer]
    [VSCodeCline] --> [ProxyServer]
    [CursorIDE] --> [ProxyServer]
    
    [ProxyServer] -->|"HTTP POST _proxy_to_ida()"| [HTTPServer]
    
    [InstallManager] -.->|"Deploys"| [PluginLoader]
    [InstallManager] -.->|"Configures"| [Clients]
    
    [PluginLoader] -->|"MCP_SERVER.serve()"| [HTTPServer]
    [HTTPServer] --> [RPCRegistry]
    [RPCRegistry] --> [APIModules]
    [APIModules] --> [SyncLayer]
    [SyncLayer] -->|"idaapi.execute_sync()"| [IDACore]
    
    [HeadlessServer] --> [SessionMgr]
    [HeadlessServer] --> [RPCRegistry]
```

Sources: [src/ida_pro_mcp/server.py:62-63](), [src/ida_pro_mcp/server.py:127-167](), [src/ida_pro_mcp/idalib_server.py:9-12](), [src/ida_pro_mcp/ida_mcp/__init__.py:1-12]()

## Request Flow

A typical MCP tool invocation follows this execution path through the system components:

**Request Execution Flow**
```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Proxy as "server.py dispatch_proxy()"
    participant HTTP as "ida_mcp/http.py IdaMcpHttpRequestHandler"
    participant Registry as "rpc.py MCP_SERVER.registry"
    participant Sync as "sync.py sync_wrapper()"
    participant IDA as "IDA Pro Main Thread"
    
    Client->>Proxy: "MCP request (stdio/HTTP)"
    
    alt Request is tool/resource call
        Proxy->>HTTP: "POST localhost:13337/mcp"
        HTTP->>Registry: "Dispatch to @tool function"
        Registry->>Sync: "Call sync_wrapper(func, args)"
        IDA->>IDA: "Execute IDA SDK calls"
        Sync-->>Registry: "Return result"
        Registry-->>HTTP: "JSON-RPC response"
        HTTP-->>Proxy: "HTTP response"
        Proxy-->>Client: "MCP result"
    end
```

Sources: [src/ida_pro_mcp/server.py:90-113](), [src/ida_pro_mcp/server.py:127-140](), [src/ida_pro_mcp/idalib_server.py:103-131]()

## MCP Proxy Server
The Proxy Server (`server.py`) is the primary entry point for MCP clients using stdio or transport wrappers. It manages the lifecycle of connections and routes JSON-RPC requests to the appropriate IDA instance via `dispatch_proxy` [src/ida_pro_mcp/server.py:127-167](). It handles automatic plugin installation, client configuration generation [src/ida_pro_mcp/server.py:31-44](), output file proxying [src/ida_pro_mcp/server.py:116-125](), and instance auto-discovery [src/ida_pro_mcp/server.py:46-55]().

For details, see [MCP Proxy Server](#3.1).

Sources: [src/ida_pro_mcp/server.py:31-63](), [src/ida_pro_mcp/server.py:116-167]()

## IDA Pro Plugin
The IDA Pro Plugin (`ida_mcp.py`) runs inside the IDA GUI process. It hosts the `zeromcp` server over HTTP/SSE via `IdaMcpHttpRequestHandler` [src/ida_pro_mcp/ida_mcp/__init__.py:8-45](), manages netnode-backed persistence for configuration, handles hot-reloads of the package, and provisions the configuration UI dialog inside IDA.

For details, see [IDA Pro Plugin](#3.2).

Sources: [src/ida_pro_mcp/ida_mcp/__init__.py:1-45]()

## Headless Server (idalib)
The Headless Server subsystem provides background workers (`idalib_server.py`), supervisor automation (`idalib_supervisor.py`), and session isolation (`idalib_session_manager.py`) built directly on `idalib`. It enables running full MCP tool suites against binary targets without requiring the IDA Pro GUI window, handling idle TTL timeouts and main-thread pumping.

For details, see [Headless Server (idalib)](#3.3), including [Supervisor and Worker Lifecycle](#3.3.1) and [Database Session Management](#3.3.2).

Sources: [src/ida_pro_mcp/idalib_server.py:1-353](), [src/ida_pro_mcp/idalib_server.py:103-164]()

## RPC and Decorator System
The RPC infrastructure handles tool, resource, and unsafe function declarations via decorators (`@tool`, `@resource`, `@unsafe`), maps parameters and validation metadata, dispatches calls via `rpc.py`, and wraps execution with synchronization primitives like `@idasync`.

For details, see [RPC and Decorator System](#3.4).

Sources: [src/ida_pro_mcp/ida_mcp/__init__.py:22-44]()

## Tracing and Diagnostics
The diagnostic layer (`trace.py`) records every tool call into IDB netnodes for auditing and replay, provides the `trace_dump` CLI utility, and exposes health check capabilities.

For details, see [Tracing and Diagnostics](#3.5).

Sources: [src/ida_pro_mcp/ida_mcp/__init__.py:39-49]()

---

