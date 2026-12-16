<!-- source: DeepWiki mcp.deepwiki.com · repo mrexodia/ida-pro-mcp · page 2 System Architecture · fetched 2026-11-16 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/ida_pro_mcp/server.py](src/ida_pro_mcp/server.py)

</details>



## Purpose and Scope

This document provides a high-level overview of the `ida-pro-mcp` system architecture, explaining how the proxy/plugin dual-process model, headless supervisor/worker topology, MCP protocol integration, thread synchronization, and security layers fit together to enable LLM-assisted reverse engineering in IDA Pro.

For detailed technical explanations, see the child pages:
- **Dual-Process Model** ([Dual-Process Model](#2.1)) — Details the proxy server and IDA plugin architecture, why it exists, and HTTP JSON-RPC communication.
- **MCP Protocol Integration** ([MCP Protocol Integration](#2.2)) — Covers transport modes (stdio, streamable-http, SSE), the `zeromcp` library, and schema generation.
- **Thread Synchronization** ([Thread Synchronization](#2.3)) — Explains `@idasync`, `@tool_timeout`, main-thread pumping, and timeout/cancellation handling.
- **Request Flow** ([Request Flow](#2.4)) — Traces a request from an MCP client through proxy/supervisor to the plugin or worker and back.
- **Instance Discovery and Security** ([Instance Discovery and Security](#2.5)) — Covers host-local discovery registry, instance adoption, CORS, and DNS-rebinding guards.

**Sources:** [src/ida_pro_mcp/server.py:1-114](), [README.md:1-55]()

## Architectural Overview

The system separates MCP protocol management from IDA Pro's single-threaded runtime environment using a dual-process model or a headless supervisor/worker topology. This isolates external client connections from internal SDK calls.

### Proxy and IDA Plugin Dual-Process Architecture

```mermaid
graph TB
    subgraph NaturalLanguageSpace["MCP Client Space"]
        Client[""Claude / Cursor (stdio)""]
    end

    subgraph CodeEntitySpace["Proxy and IDA Plugin Processes"]
        ProxyEntry[""server.py: main()""]
        DispatchProxy[""server.py: dispatch_proxy()""]
        ProxyToIda[""server.py: _proxy_to_ida()""]
        
        PluginLoader[""ida_mcp.py: PLUGIN_ENTRY""]
        HttpHandler[""http.py: IdaMcpHttpRequestHandler""]
        RpcRegistry[""rpc.py: MCP_SERVER""]
        SyncLayer[""sync.py: idasync()""]
        
        Client -->|"stdio JSON-RPC"| DispatchProxy
        DispatchProxy -->|"HTTP POST /mcp"| ProxyToIda
        ProxyToIda -->|"HTTP"| HttpHandler
        HttpHandler --> RpcRegistry
        RpcRegistry --> SyncLayer
        SyncLayer -->|"execute_sync()"| IDACore[""IDA Pro Main Thread""]
    end
```

**Sources:** [src/ida_pro_mcp/server.py:1-167](), [src/ida_pro_mcp/ida_mcp/sync.py:185-212](), [src/ida_pro_mcp/ida_mcp/http.py:96-144]()

### Headless Supervisor and Worker Topology

```mermaid
graph TB
    subgraph ClientSpace["MCP Client"]
        MCPClient[""MCP Client (stdio / SSE)""]
    end

    subgraph SupervisorSpace["Headless Supervisor & Workers"]
        Supervisor[""idalib_supervisor.py: Supervisor""]
        WorkerSession[""idalib_supervisor.py: WorkerSession""]
        SessionMgr[""idalib_session_manager.py: idb_open()""]
        Worker[""idalib_server.py: Worker Process""]
        
        MCPClient -->|"Request"| Supervisor
        Supervisor -->|"Route"| WorkerSession
        WorkerSession -->|"Manage"| SessionMgr
        SessionMgr -->|"Spawn"| Worker
    end
```

**Sources:** [README.md:46-55]()

## Sub-Topic Summary

### Dual-Process Model
The architecture isolates the MCP protocol client handler (running in a standard Python process via `server.py`) from the graphical IDA Pro instance running the `ida_mcp.py` plugin [src/ida_pro_mcp/server.py:1-167](). Communication between them occurs over local HTTP JSON-RPC. For details, see [Dual-Process Model](#2.1).

**Sources:** [src/ida_pro_mcp/server.py:1-167]()

### MCP Protocol Integration
MCP support is implemented using a vendored lightweight library (`zeromcp`) handling transport layers like `stdio`, streamable HTTP, and SSE [src/ida_pro_mcp/ida_mcp/zeromcp/](). It handles JSON-RPC method dispatch and tool registration schemas. For details, see [MCP Protocol Integration](#2.2).

**Sources:** [src/ida_pro_mcp/server.py:127-167]()

### Thread Synchronization
Because IDA Pro's API is strictly single-threaded, all tool executions must be safely bounced onto the main thread. This is managed via the `@idasync` and `@tool_timeout` decorators in `sync.py` [src/ida_pro_mcp/ida_mcp/sync.py:185-212](). For details, see [Thread Synchronization](#2.3).

**Sources:** [src/ida_pro_mcp/ida_mcp/sync.py:185-212]()

### Request Flow
Requests flow from external LLM clients through stdio into `server.py`'s `dispatch_proxy()` [src/ida_pro_mcp/server.py:127-167](), across HTTP to the IDA plugin's `IdaMcpHttpRequestHandler` [src/ida_pro_mcp/ida_mcp/http.py:96-144](), through `rpc.py` dispatch, synchronized via `sync.py`, and executed by API modules. For details, see [Request Flow](#2.4).

**Sources:** [src/ida_pro_mcp/server.py:127-167](), [src/ida_pro_mcp/ida_mcp/http.py:96-144](), [src/ida_pro_mcp/ida_mcp/sync.py:185-212]()

### Instance Discovery and Security
Local instances are tracked using discovery registries (`discovery.py`), protecting endpoints with CORS policies, DNS-rebinding guards (`_host_header_allowed_for_bind`), and unsafe tool gating [src/ida_pro_mcp/ida_mcp/discovery.py](). For details, see [Instance Discovery and Security](#2.5).

**Sources:** [src/ida_pro_mcp/server.py:47-55]()

---

