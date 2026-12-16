<!-- source: DeepWiki mcp.deepwiki.com · repo modelcontextprotocol/python-sdk · page 3 Client Framework · fetched 2026-11-13 -->

# Client Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/v2-feedback.yaml](.github/ISSUE_TEMPLATE/v2-feedback.yaml)
- [README.md](README.md)
- [docs/index.md](docs/index.md)
- [docs_src/whats_new/__init__.py](docs_src/whats_new/__init__.py)
- [docs_src/whats_new/tutorial001.py](docs_src/whats_new/tutorial001.py)
- [src/mcp/client/client.py](src/mcp/client/client.py)
- [src/mcp/client/session.py](src/mcp/client/session.py)
- [tests/client/test_session.py](tests/client/test_session.py)
- [tests/docs_src/test_whats_new.py](tests/docs_src/test_whats_new.py)
- [tests/test_examples.py](tests/test_examples.py)

</details>



The Client Framework provides the core API for building MCP clients that connect to and interact with MCP servers. It handles protocol initialization, request/response correlation, callback routing, and transport abstraction through the high-level `Client` class and the underlying `ClientSession`.

For information about making specific requests (tools, resources, prompts), see [Making Requests](#3.2). For authentication flows, see [Authentication & Authorization](#3.4). For managing multiple concurrent connections, see [ClientSessionGroup](#3.5).

## High-Level Client API

The `Client` class is a high-level wrapper that manages both the transport lifecycle and the protocol session. It provides a simplified interface for common operations like calling tools or reading resources. In v2, it supports multiple connection modes, including a "modern" mode that uses a direct dispatcher for in-process communication.

```python
from mcp import Client
from server import mcp # An MCPServer instance

async def main():
    # Client manages transport and session initialization
    async with Client(mcp) as client:
        result = await client.call_tool("add", {"a": 1, "b": 2})
        print(result.structured_content) # {'result': 3}

import asyncio
asyncio.run(main())
```

**Sources:** [src/mcp/client/client.py:91-120](), [README.md:91-106]()

### Unified Transport Management
The `Client` class automatically selects the appropriate transport or dispatcher based on the input provided to its constructor:
- **`Server` or `MCPServer` instance**: Uses `_connect_inproc`. In `mode="legacy"`, it uses `InMemoryTransport`. In other modes, it uses a `DirectDispatcher` peer pair for zero-overhead, JSON-less communication.
- **URL string (`http://` or `https://`)**: Uses `streamable_http_client`.
- **`Transport` instance**: Uses `_connect_transport` to wrap the stream-backed path.

**Sources:** [src/mcp/client/client.py:92-120](), [src/mcp/client/client.py:76-79]()

## ClientSession Architecture

The `ClientSession` class is the central component for protocol-level interaction. It handles the state of the connection, including protocol version negotiation and capability exchange.

### Class Structure

```mermaid
graph TB
    subgraph "ClientSession Core"
        CS["ClientSession"]
        TC["TransportContext"]
        
        CS --> TC
    end
    
    subgraph "Configuration & Callbacks"
        CLIENTINFO["client_info<br/>Implementation"]
        SAMPLING["sampling_callback<br/>SamplingFnT"]
        ELICIT["elicitation_callback<br/>ElicitationFnT"]
        LISTROOTS["list_roots_callback<br/>ListRootsFnT"]
        LOGGING["logging_callback<br/>LoggingFnT"]
        MSGHANDLER["message_handler<br/>MessageHandlerFnT"]
    end
    
    subgraph "State Management"
        INITRES["_initialize_result<br/>InitializeResult"]
        SUBCACHE["_subscription_cache<br/>dict[str, MemoryObjectSendStream]"]
    end
    
    subgraph "Message Dispatching"
        DISP["Dispatcher"]
        JSONDISP["JSONRPCDispatcher"]
        DIRDISP["DirectDispatcher"]
    end
    
    CS --> CLIENTINFO
    CS --> SAMPLING
    CS --> ELICIT
    CS --> LISTROOTS
    CS --> LOGGING
    CS --> MSGHANDLER
    CS --> INITRES
    CS --> SUBCACHE
    CS --> DISP
    DISP -.-> JSONDISP
    DISP -.-> DIRDISP
```

**Sources:** [src/mcp/client/session.py:140-250](), [src/mcp/client/client.py:102-120]()

### Client Callbacks

The `ClientSession` constructor accepts optional callbacks that define how the client responds to server-initiated requests. In v2, these are passed through `ClientRequestContext`.

| Callback | Type | Purpose |
|----------|------|---------|
| `sampling_callback` | `SamplingFnT` | Handles server requests for LLM sampling (e.g. `CreateMessageRequest`) |
| `elicitation_callback` | `ElicitationFnT` | Handles server requests for user input (`ElicitRequest`) |
| `list_roots_callback` | `ListRootsFnT` | Handles server requests for filesystem roots |
| `logging_callback` | `LoggingFnT` | Receives log messages from server |
| `message_handler` | `MessageHandlerFnT` | Receives all incoming messages (requests, notifications, or exceptions) |

**Sources:** [src/mcp/client/session.py:149-180](), [src/mcp/client/session.py:207-220]()

## Initialization and Negotiation

The client supports two primary eras of the MCP protocol: the legacy handshake (2025-11-25) and the modern discover probe (2026-07-28). The `Client` class can automatically negotiate the best version using `mode="auto"`.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Client as "Client"
    participant Probe as "negotiate_auto"
    participant Server as "Server"
    
    App->>Client: async with Client(...)
    Client->>Probe: Start negotiation
    
    rect loop
        Probe->>Server: server/discover (Modern Probe)
        alt Success
            Server-->>Probe: DiscoverResult
        else MethodNotFound / Timeout
            Probe->>Server: initialize (Legacy Handshake)
            Server-->>Probe: InitializeResult
        end
    end
    
    Probe-->>Client: Resolved Version & Session
    Client-->>App: Ready
```

**Sources:** [src/mcp/client/client.py:76-80](), [src/mcp/client/_probe.py:1-50](), [src/mcp/client/session.py:29-34]()

### Capability Exchange
During initialization, the client and server exchange capabilities. The client's capabilities are automatically derived from the presence of callback functions. For example, if a `sampling_callback` is provided, the client advertises `sampling` support in the `InitializeRequest` or `server/discover` metadata.

**Sources:** [src/mcp/client/session.py:140-162](), [src/mcp/client/session.py:103-134]()

## Request and Notification Routing

The `ClientSession` routes incoming messages from the server via its `_run` loop. Server-initiated requests are wrapped in a `RequestResponder` and passed to the `message_handler` or specific functional callbacks.

| Incoming Message | Code Entity | Action |
|------------------|-------------|--------|
| `CreateMessageRequest` | `SamplingFnT` | Calls `sampling_callback` |
| `ElicitRequest` | `ElicitationFnT` | Calls `elicitation_callback` |
| `LoggingMessageNotification` | `LoggingFnT` | Calls `logging_callback` |
| `NotificationsCancelled` | `JSONRPCDispatcher` | Aborts pending request task |

**Sources:** [src/mcp/client/session.py:414-458](), [src/mcp/shared/jsonrpc_dispatcher.py:54-55]()

## Tool Output Schema Validation

A key feature of the v2 Client is the automatic validation of tool results. If a server provides an `output_schema` for a tool, the client will validate the `structured_content` of the `CallToolResult` against that schema.

```mermaid
graph LR
    subgraph "ClientSession.call_tool"
        CT["call_tool()"]
        VAL["_validate_tool_result()"]
    end
    
    subgraph "Validation"
        SCHEMA["_tool_output_schemas"]
        JS["jsonschema.validate"]
    end
    
    CT --> VAL
    VAL -->|lookup| SCHEMA
    VAL --> JS
    JS -->|Invalid| ERR["raise MCPError(INTERNAL_ERROR)"]
    JS -->|Valid| CT
```

**Sources:** [src/mcp/client/session.py:298-347](), [src/mcp/client/session.py:688-720]()

## Caching and Subscriptions

The Client Framework in v2 introduces client-side caching and a formal subscription mechanism for real-time updates.

- **Caching**: The `Client` can be configured with a `ClientResponseCache` to store `CacheableResult` objects (like tool calls or resource reads) based on `ttlMs` hints from the server.
- **Subscriptions**: The `listen()` API allows clients to subscribe to server events (like `tools/list_changed`) and receive updates via an `anyio` stream.

**Sources:** [src/mcp/client/client.py:49-50](), [src/mcp/client/subscriptions.py:40-62](), [src/mcp/client/session.py:67-72]()

For details on specific interaction patterns, see:
- [Making Requests](#3.2) for tool invocation and resource reading.
- [Handling Server Notifications & Subscriptions](#3.3) for the `listen()` API and event streams.
- [Authentication & Authorization](#3.4) for OAuth 2.1 and Identity Assertion.
- [ClientSessionGroup](#3.5) for managing multiple concurrent server connections.

---

