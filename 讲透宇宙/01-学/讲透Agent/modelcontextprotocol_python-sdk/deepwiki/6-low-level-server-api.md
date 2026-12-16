<!-- source: DeepWiki mcp.deepwiki.com · repo modelcontextprotocol/python-sdk · page 6 Low-Level Server API · fetched 2026-11-13 -->

# Low-Level Server API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/migration.md](docs/migration.md)
- [docs_src/caching/__init__.py](docs_src/caching/__init__.py)
- [docs_src/caching/tutorial001.py](docs_src/caching/tutorial001.py)
- [docs_src/caching/tutorial002.py](docs_src/caching/tutorial002.py)
- [src/mcp/server/__init__.py](src/mcp/server/__init__.py)
- [src/mcp/server/connection.py](src/mcp/server/connection.py)
- [src/mcp/server/lowlevel/server.py](src/mcp/server/lowlevel/server.py)
- [src/mcp/server/runner.py](src/mcp/server/runner.py)
- [tests/client/test_client.py](tests/client/test_client.py)
- [tests/server/test_runner.py](tests/server/test_runner.py)
- [tests/server/test_stdio.py](tests/server/test_stdio.py)

</details>



This page provides an overview of the low-level server API (`mcp.server.lowlevel.Server`, `mcp.server.runner.ServerRunner`, and `mcp.server.session.ServerSession`) for building custom MCP servers with direct protocol control. These classes form the foundation of the MCP server implementation and are wrapped by `MCPServer` (formerly `FastMCP`) for convenience.

**When to use the low-level API:**
- Custom request/response processing logic.
- Integration with existing frameworks.
- Protocol-level debugging and testing.
- Implementing non-standard server behaviors or manual result construction.

**When to use MCPServer instead:** Most use cases are better served by [FastMCP / MCPServer Framework](#2), which provides automatic schema generation, decorator-based APIs, and built-in validation. Only use the low-level API when you need direct protocol access.

**Related sections:**
- For detailed architecture, see [Server Architecture & Handler Registration](#6.1)
- For session lifecycle management, see [ServerSession Management](#6.2)
- For handler implementation, see [Implementing Request Handlers](#6.3)
- For stream and message routing details, see [Session & Stream Management](#6.4)

## Architecture Overview

The low-level server API consists of three primary layers that work together to bridge raw transport streams to typed Python handlers.

**Two-Layer Server Architecture**

```mermaid
graph TB
    subgraph "Application Layer"
        Handlers["Request Handlers<br/>(ctx, params)"]
    end
    
    subgraph "Registry Layer (mcp.server.lowlevel.server.Server)"
        Server["Server Class"]
        OnListTools["on_list_tools"]
        OnCallTool["on_call_tool"]
    end
    
    subgraph "Execution Layer (mcp.server.runner.ServerRunner)"
        Runner["ServerRunner"]
        Conn["Connection State"]
        DualEra["serve_dual_era_loop"]
    end
    
    subgraph "Session Layer (mcp.server.session.ServerSession)"
        Session["ServerSession"]
        SendMethods["send_log_message()<br/>create_message()"]
    end
    
    subgraph "Transport Layer"
        ReadStream["ReadStream"]
        WriteStream["WriteStream"]
    end
    
    Handlers --> Server
    Server --> Runner
    Runner --> DualEra
    DualEra --> Session
    Session --> ReadStream
    Session --> WriteStream
```

Sources: [src/mcp/server/lowlevel/server.py:128-187](), [src/mcp/server/runner.py:157-165](), [src/mcp/server/session.py:62-105]()

**Component Responsibilities**

| Component | Purpose | Details |
|-----------|---------|---------|
| `Server` | Registry for request handlers and server metadata. | See [Server Architecture & Handler Registration](#6.1) |
| `ServerRunner` | The per-connection kernel that bridges dispatching to typed handlers. | See [ServerSession Management](#6.2) |
| `Connection` | Holds per-client state, protocol version, and capabilities. | See [Session & Stream Management](#6.4) |
| `ServerRequestContext` | Context object passed to handlers for progress, logging, and elicitation. | See [Implementing Request Handlers](#6.3) |

Sources: [src/mcp/server/lowlevel/server.py:128-200](), [src/mcp/server/runner.py:1-12](), [src/mcp/server/connection.py:136-175]()

## The Server Class

The `Server` class is the central registry for request handlers. Unlike the high-level `MCPServer`, the low-level `Server` registers handlers via its constructor keyword arguments.

**Core Responsibilities:**
1. **Handler Registration**: Constructor arguments like `on_list_tools`, `on_call_tool`, and `on_read_resource` [src/mcp/server/lowlevel/server.py:145-175]().
2. **Capability Derivation**: Automatically generates `ServerCapabilities` based on provided handlers [src/mcp/server/lowlevel/server.py:206-237]().
3. **Lifespan Management**: Provides a `lifespan` hook for resource initialization/cleanup (e.g., database connections) [src/mcp/server/lowlevel/server.py:114-121]().
4. **Middleware Chain**: Supports `ServerMiddleware` for observing or rewriting requests [src/mcp/server/lowlevel/server.py:64-64]().

**Basic Initialization**

```python
from mcp.server.lowlevel import Server
import mcp_types as types

async def my_list_tools(ctx, params):
    return types.ListToolsResult(tools=[...])

server = Server(
    "my_server_name",
    version="1.0.0",
    on_list_tools=my_list_tools
)
```

Sources: [src/mcp/server/lowlevel/server.py:8-20]()

For detailed architecture including handler signatures and return type requirements, see [Server Architecture & Handler Registration](#6.1).

## The ServerRunner and Connection

In v2, `ServerRunner` acts as the execution kernel for a single client connection. It bridges the untyped `JSONRPCDispatcher` to the typed user handlers.

**Core Responsibilities:**
1. **Protocol Negotiation**: Manages the initialization handshake and commits the `protocol_version` [src/mcp/server/runner.py:182-186]().
2. **Context Injection**: Builds `ServerRequestContext` for every request, including OpenTelemetry metadata [src/mcp/server/runner.py:181-183]().
3. **Dual-Era Support**: Drives the `serve_dual_era_loop` to support both legacy (2025-11-25) and modern (2026-07-28) protocol versions [src/mcp/server/runner.py:66-66]().
4. **State Persistence**: The `Connection` object provides a `state` dictionary that persists across all requests from a specific client [src/mcp/server/connection.py:168-169]().

**Key Lifecycle States**

| State | Entity | Description |
|----------|---------|---------|
| `initialized` | `anyio.Event` | Set when `notifications/initialized` arrives from client [src/mcp/server/connection.py:163-166](). |
| `exit_stack` | `AsyncExitStack` | Per-connection teardown, unwound when the connection closes [src/mcp/server/connection.py:171-174](). |

Sources: [src/mcp/server/runner.py:1-12](), [src/mcp/server/connection.py:136-175]()

For detailed session lifecycle and cancellation support, see [ServerSession Management](#6.2).

## Request Handler Pattern

In the low-level API, handlers receive a `ServerRequestContext` and a parameters object (e.g., `CallToolRequestParams`). They must return specific MCP result types or a dictionary.

**Handler Registration and Dispatch**

```mermaid
graph TB
    HandlerFunc["async def my_handler(ctx, params)"]
    
    ServerInit["Server(on_method=my_handler)"]
    
    Runner["ServerRunner(server, connection)"]
    
    IncomingReq["JSON-RPC Request"]
    
    Dispatch["ServerRunner._on_request()"]
    
    Middleware["Middleware Chain"]
    
    Execute["Execute handler callable"]
    
    HandlerFunc --> ServerInit
    ServerInit --> Runner
    IncomingReq --> Dispatch
    Dispatch --> Middleware
    Middleware --> Execute
```

Sources: [src/mcp/server/lowlevel/server.py:128-187](), [src/mcp/server/runner.py:175-200]()

For detailed implementation guidance including `ServerRequestContext` usage and notification sending, see [Implementing Request Handlers](#6.3).

## Running the Server

The `server.run()` method ties the `Server` instance to a transport, creating the necessary session and runner to process messages.

**Example with stdio Transport**

```python
async def main():
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            server.create_initialization_options(),
        )
```

Sources: [src/mcp/server/lowlevel/server.py:23-31](), [src/mcp/server/lowlevel/server.py:251-290]()

**run() Method Parameters**

| Parameter | Type | Description |
|-----------|------|-------------|
| `read_stream` | `ReadStream` | Stream for receiving messages from transport [src/mcp/server/lowlevel/server.py:252-252](). |
| `write_stream` | `WriteStream` | Stream for sending messages to transport [src/mcp/server/lowlevel/server.py:253-253](). |
| `initialization_options` | `InitializationOptions` | Server identity and capability configuration [src/mcp/server/lowlevel/server.py:254-254](). |

Sources: [src/mcp/server/lowlevel/server.py:251-255]()

For details on how sessions interact with read/write streams and message routing, see [Session & Stream Management](#6.4).

---

