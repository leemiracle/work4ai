<!-- source: DeepWiki mcp.deepwiki.com · repo tadata-org/fastapi_mcp · page 5 Transport Details · fetched 2026-11-19 -->

# Transport Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [fastapi_mcp/server.py](fastapi_mcp/server.py)
- [fastapi_mcp/transport/http.py](fastapi_mcp/transport/http.py)

</details>



This document provides in-depth technical documentation of the transport layer implementations in fastapi-mcp. The transport layer is responsible for establishing communication channels between MCP clients and the MCP server, handling HTTP protocol details, and managing stateful sessions.

This page covers the overall transport architecture and common patterns. For specific transport implementations, see:
- [HTTP Transport (Recommended)](#5.1) - Modern streamable HTTP transport details
- [SSE Transport (Legacy)](#5.2) - Server-Sent Events transport for backward compatibility

For information on mounting transports to your FastAPI application, see [Deployment Patterns](#4).

## Transport Layer Purpose

The transport layer serves as the bridge between external MCP clients (LLMs, desktop applications, CLI tools) and the internal MCP protocol handler. It provides:

1. **Protocol Translation**: Converts HTTP/SSE requests into MCP protocol messages
2. **Session Management**: Maintains stateful connections for multi-turn interactions
3. **FastAPI Integration**: Mounts as standard FastAPI endpoints
4. **Request Context Forwarding**: Preserves authentication headers and request metadata

The transport layer operates independently of the tool execution logic, allowing the same MCP server instance to be exposed via multiple transport mechanisms simultaneously.

**Sources:** [fastapi_mcp/server.py:1-657](), [README.md:30-46]()

## Transport Architecture Overview

The transport layer consists of two main implementations that share a common integration pattern with the MCP server:

```mermaid
graph TB
    subgraph "External Clients"
        HTTP_Client["HTTP Client<br/>(Modern LLMs)"]
        SSE_Client["SSE Client<br/>(Legacy Tools)"]
    end
    
    subgraph "FastAPI Application Layer"
        FastAPI_App["FastAPI Instance"]
        HTTP_Route["POST/GET/DELETE /mcp"]
        SSE_Route["GET /sse<br/>POST /sse/messages"]
    end
    
    subgraph "Transport Implementations"
        HTTP_Manager["FastApiHttpSessionManager"]
        SSE_Transport["FastApiSseTransport"]
        
        HTTP_Session["StreamableHTTPSessionManager"]
        SSE_Session["MemoryObjectSendStream"]
    end
    
    subgraph "MCP Protocol Layer"
        MCP_Server["mcp.server.lowlevel.Server"]
        Init_Handler["initialize()"]
        Tools_Handler["list_tools()"]
        Call_Handler["call_tool()"]
    end
    
    HTTP_Client -->|"HTTP/1.1 or HTTP/2"| HTTP_Route
    SSE_Client -->|"Server-Sent Events"| SSE_Route
    
    HTTP_Route --> HTTP_Manager
    SSE_Route --> SSE_Transport
    
    HTTP_Manager -->|"wraps"| HTTP_Session
    SSE_Transport -->|"uses"| SSE_Session
    
    HTTP_Session -->|"delegates to"| MCP_Server
    SSE_Session -->|"delegates to"| MCP_Server
    
    MCP_Server --> Init_Handler
    MCP_Server --> Tools_Handler
    MCP_Server --> Call_Handler
    
    FastAPI_App -.->|"mounts"| HTTP_Route
    FastAPI_App -.->|"mounts"| SSE_Route
```

**Sources:** [fastapi_mcp/server.py:312-425](), [fastapi_mcp/transport/http.py:1-137]()

## Transport Comparison

The following table summarizes the key differences between the two transport implementations:

| Feature | HTTP Transport | SSE Transport |
|---------|---------------|---------------|
| **Status** | Recommended (as of v0.4.0) | Legacy/Backward compatibility |
| **Protocol** | Streamable HTTP (HTTP/1.1 or HTTP/2) | Server-Sent Events (HTTP/1.1) |
| **Implementation Class** | `FastApiHttpSessionManager` | `FastApiSseTransport` |
| **Upstream Dependency** | `mcp.server.streamable_http_manager.StreamableHTTPSessionManager` | `mcp.server.sse.SseServerTransport` |
| **Endpoints Required** | Single endpoint (GET/POST/DELETE) | Two endpoints (GET for stream, POST for messages) |
| **Default Mount Path** | `/mcp` | `/sse` |
| **Session Management** | Stateful (sessions optional per spec) | Stateful |
| **Response Format** | JSON (configurable) | Server-Sent Events stream |
| **MCP Spec Compliance** | Current specification | Legacy specification |

**Sources:** [CHANGELOG.md:8-20](), [fastapi_mcp/server.py:312-425]()

## Transport Lifecycle

Both transports follow a similar lifecycle pattern when mounted to a FastAPI application:

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant FastApiMCP as "FastApiMCP Instance"
    participant Transport as "Transport Manager"
    participant FastAPI as "FastAPI App"
    participant BG as "Background Task"
    
    Dev->>FastApiMCP: "mount_http() or mount_sse()"
    FastApiMCP->>Transport: "Create transport instance"
    
    alt HTTP Transport
        FastApiMCP->>Transport: "FastApiHttpSessionManager(mcp_server)"
    else SSE Transport
        FastApiMCP->>Transport: "FastApiSseTransport(messages_path)"
    end
    
    FastApiMCP->>FastAPI: "Register endpoint(s)"
    FastApiMCP->>FastAPI: "Setup auth handlers"
    
    Note over Transport,BG: First Request Arrives
    
    Transport->>Transport: "_ensure_session_manager_started()"
    Transport->>BG: "Start StreamableHTTPSessionManager"
    BG-->>Transport: "Manager running"
    
    Transport->>FastAPI: "Ready to handle requests"
```

**Sources:** [fastapi_mcp/transport/http.py:33-78](), [fastapi_mcp/server.py:312-425]()

## Session Management

Both transports support stateful sessions, which are essential for multi-turn conversations and maintaining context between tool calls:

### Session Characteristics

1. **Session Creation**: Sessions are created lazily on first request
2. **Session Storage**: HTTP transport uses `StreamableHTTPSessionManager`'s internal session store; SSE transport uses `MemoryObjectSendStream`
3. **Session Lifecycle**: Sessions persist across multiple requests until explicitly terminated
4. **Session Isolation**: Each session maintains its own context and state

### HTTP Session Management

The HTTP transport uses a lazy initialization pattern for the session manager:

```mermaid
stateDiagram-v2
    [*] --> Uninitialized
    Uninitialized --> StartupLock: "First request arrives"
    StartupLock --> CreatingManager: "Acquire lock"
    CreatingManager --> StartingTask: "Create StreamableHTTPSessionManager"
    StartingTask --> Running: "Launch background task"
    Running --> HandleRequests: "Session manager ready"
    HandleRequests --> HandleRequests: "Handle subsequent requests"
    HandleRequests --> ShuttingDown: "shutdown() called"
    ShuttingDown --> [*]: "Cleanup complete"
```

The session manager initialization occurs in [fastapi_mcp/transport/http.py:33-78](). Key aspects:

- **Lazy Initialization**: The `_ensure_session_manager_started()` method is called on the first request
- **Thread-Safe Startup**: Uses `asyncio.Lock` to prevent race conditions
- **Background Task**: The session manager runs in a dedicated `asyncio.Task`
- **Stateful Mode**: Always created with `stateless=False` to support sessions

**Sources:** [fastapi_mcp/transport/http.py:17-78]()

## Request Flow

### HTTP Transport Request Flow

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant FastAPI as "FastAPI Endpoint"
    participant Manager as "FastApiHttpSessionManager"
    participant Session as "StreamableHTTPSessionManager"
    participant MCP as "MCP Server"
    
    Client->>FastAPI: "POST /mcp (JSON-RPC)"
    FastAPI->>Manager: "handle_fastapi_request(request)"
    
    Manager->>Manager: "_ensure_session_manager_started()"
    Note over Manager: "Lazy initialization on first request"
    
    Manager->>Session: "handle_request(scope, receive, send)"
    Note over Session: "Parse JSON-RPC message"
    
    Session->>MCP: "Process MCP protocol message"
    
    alt list_tools Request
        MCP->>MCP: "Execute list_tools handler"
        MCP-->>Session: "Return tool list"
    else call_tool Request
        MCP->>MCP: "Execute call_tool handler"
        Note over MCP: "Extract HTTPRequestInfo"
        MCP->>MCP: "Execute tool via ASGI"
        MCP-->>Session: "Return tool result"
    else initialize Request
        MCP->>MCP: "Initialize session"
        MCP-->>Session: "Return capabilities"
    end
    
    Session-->>Manager: "ASGI response (status, headers, body)"
    Manager->>Manager: "Capture response via send_callback"
    Manager-->>FastAPI: "Response(content, status_code, headers)"
    FastAPI-->>Client: "HTTP Response (JSON)"
```

**Sources:** [fastapi_mcp/transport/http.py:80-127](), [fastapi_mcp/server.py:150-184]()

### SSE Transport Request Flow

The SSE transport uses a different pattern with separate endpoints for establishing the event stream and posting messages:

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant SSE_EP as "GET /sse Endpoint"
    participant POST_EP as "POST /sse/messages Endpoint"
    participant Transport as "FastApiSseTransport"
    participant MCP as "MCP Server"
    
    Note over Client,MCP: "Connection Phase"
    Client->>SSE_EP: "GET /sse (establish SSE stream)"
    SSE_EP->>Transport: "connect_sse(scope, receive, send)"
    Transport->>Transport: "Create reader/writer streams"
    Transport->>MCP: "server.run(reader, writer, ...)"
    Note over MCP: "Server enters message loop"
    SSE_EP-->>Client: "SSE stream established"
    
    Note over Client,MCP: "Communication Phase"
    Client->>POST_EP: "POST /sse/messages (JSON-RPC message)"
    POST_EP->>Transport: "handle_fastapi_post_message(request)"
    Transport->>Transport: "Write to MemoryObjectSendStream"
    Transport-->>POST_EP: "202 Accepted"
    POST_EP-->>Client: "Message queued"
    
    Note over MCP: "MCP server processes message from stream"
    MCP->>MCP: "Execute handler (list_tools, call_tool, etc.)"
    MCP->>Transport: "Write response to writer stream"
    Transport-->>Client: "SSE event with response"
```

**Sources:** [fastapi_mcp/server.py:188-229]()

## Integration with MCP Protocol

Both transports ultimately delegate to the same `mcp.server.lowlevel.Server` instance, ensuring protocol consistency:

### Common Protocol Operations

1. **initialize**: Establishes connection, exchanges capabilities
2. **list_tools**: Returns available tools (converted from FastAPI endpoints)
3. **call_tool**: Executes a specific tool with arguments
4. **ping**: Health check operation

The transport layer's responsibility ends at the protocol boundary. Once a message reaches the MCP server, the execution flow is identical regardless of transport:

```mermaid
graph LR
    subgraph "Transport Layer"
        HTTP["HTTP Transport"]
        SSE["SSE Transport"]
    end
    
    subgraph "Protocol Layer"
        MCP["mcp.server.lowlevel.Server"]
        
        subgraph "Registered Handlers"
            List["list_tools()"]
            Call["call_tool()"]
        end
    end
    
    subgraph "Execution Layer"
        Extract["Extract HTTPRequestInfo"]
        Execute["_execute_api_tool()"]
        ASGI["httpx.AsyncClient with ASGITransport"]
    end
    
    HTTP -->|"JSON-RPC"| MCP
    SSE -->|"JSON-RPC"| MCP
    
    MCP --> List
    MCP --> Call
    
    Call --> Extract
    Extract --> Execute
    Execute --> ASGI
```

**Sources:** [fastapi_mcp/server.py:144-186]()

## HTTPRequestInfo Context Forwarding

A critical feature of the transport layer is preserving request context from the original MCP client request through to the FastAPI endpoint invocation. This enables authentication and authorization to work seamlessly.

The context forwarding mechanism:

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Transport as "Transport Layer"
    participant MCP as "MCP Server"
    participant Handler as "call_tool Handler"
    participant Execute as "_execute_api_tool()"
    participant ASGI as "httpx AsyncClient"
    
    Client->>Transport: "Request with Auth headers"
    Transport->>MCP: "Forward via protocol"
    MCP->>Handler: "call_tool(name, arguments)"
    
    Handler->>Handler: "Access server.request_context"
    Note over Handler: "Extract HTTPRequestInfo from context"
    
    Handler->>Handler: "Create HTTPRequestInfo object"
    Note over Handler: "Includes: method, path, headers,<br/>cookies, query_params"
    
    Handler->>Execute: "_execute_api_tool(..., http_request_info)"
    
    Execute->>Execute: "Filter headers via _forward_headers"
    Note over Execute: "Default: ['authorization']"
    
    Execute->>ASGI: "Request with forwarded headers"
    Note over ASGI: "Auth headers now included in<br/>internal API call"
```

The `HTTPRequestInfo` extraction occurs in [fastapi_mcp/server.py:154-176](). The forwarded headers are filtered based on the `headers` parameter passed to `FastApiMCP.__init__()` (default is `["authorization"]`).

**Sources:** [fastapi_mcp/server.py:154-184](), [fastapi_mcp/server.py:534-538](), [fastapi_mcp/types.py:1-50]()

## ASGI Integration

Both transports integrate seamlessly with FastAPI's ASGI interface:

### HTTP Transport ASGI Integration

The HTTP transport converts FastAPI's Request/Response objects to ASGI primitives:

```mermaid
graph TB
    subgraph "FastAPI Layer"
        Request["FastAPI Request"]
        Response["FastAPI Response"]
    end
    
    subgraph "Conversion Layer"
        Scope["request.scope<br/>(ASGI scope dict)"]
        Receive["request.receive<br/>(ASGI receive callable)"]
        Send["send_callback<br/>(ASGI send callable)"]
    end
    
    subgraph "Session Manager"
        SM["StreamableHTTPSessionManager"]
        HR["handle_request(scope, receive, send)"]
    end
    
    subgraph "Capture Layer"
        Status["response_status"]
        Headers["response_headers"]
        Body["response_body"]
    end
    
    Request --> Scope
    Request --> Receive
    Request --> Send
    
    Scope --> HR
    Receive --> HR
    Send --> HR
    
    HR --> Send
    Send --> Status
    Send --> Headers
    Send --> Body
    
    Status --> Response
    Headers --> Response
    Body --> Response
```

The conversion logic is implemented in [fastapi_mcp/transport/http.py:80-127]():

1. Extract ASGI primitives from FastAPI `Request`: `scope`, `receive`
2. Create a `send_callback` that captures response data
3. Call `session_manager.handle_request()` with ASGI interface
4. Reconstruct FastAPI `Response` from captured data

**Sources:** [fastapi_mcp/transport/http.py:80-127]()

## Endpoint Registration

The transport mounting process registers FastAPI endpoints dynamically:

### HTTP Endpoint Registration

```python
# Simplified view of endpoint registration from server.py:238-246

@router.api_route(
    mount_path,  # e.g., "/mcp"
    methods=["GET", "POST", "DELETE"],
    include_in_schema=False,
    operation_id="mcp_http",
    dependencies=dependencies  # Optional auth dependencies
)
async def handle_mcp_streamable_http(request: Request):
    return await transport.handle_fastapi_request(request)
```

### SSE Endpoint Registration

SSE requires two endpoints:

```python
# Connection endpoint (server.py:195-203)
@router.get(
    mount_path,  # e.g., "/sse"
    include_in_schema=False,
    operation_id="mcp_connection",
    dependencies=dependencies
)
async def handle_mcp_connection(request: Request):
    async with transport.connect_sse(...) as (reader, writer):
        await server.run(reader, writer, ...)

# Messages endpoint (server.py:212-219)
@router.post(
    f"{mount_path}/messages/",  # e.g., "/sse/messages/"
    include_in_schema=False,
    operation_id="mcp_messages",
    dependencies=dependencies
)
async def handle_post_message(request: Request):
    return await transport.handle_fastapi_post_message(request)
```

**Sources:** [fastapi_mcp/server.py:231-255](), [fastapi_mcp/server.py:188-229]()

## Error Handling

The transport layer implements consistent error handling patterns:

### HTTP Transport Error Handling

Errors are caught and converted to HTTP exceptions:

```python
# From http.py:124-126
except Exception:
    logger.exception("Error in StreamableHTTPSessionManager")
    raise HTTPException(status_code=500, detail="Internal server error")
```

### Transport Layer Error Boundaries

```mermaid
graph TD
    Request["Incoming Request"]
    Transport["Transport Layer"]
    SessionMgr["Session Manager"]
    MCPServer["MCP Server"]
    Error["Error Occurs"]
    
    Request --> Transport
    Transport --> SessionMgr
    SessionMgr --> MCPServer
    MCPServer --> Error
    
    Error -->|"Exception"| SessionMgr
    SessionMgr -->|"Log & Convert"| Transport
    Transport -->|"HTTPException(500)"| Client["Client receives error"]
    
    Error -.->|"Tool Execution Error"| ToolError["Returned as TextContent"]
    ToolError -.->|"Not an HTTP error"| Client
```

Tool execution errors (4xx/5xx from FastAPI endpoints) are handled differently - they are returned as regular MCP responses with error details in the text content, not as HTTP transport errors. This distinction is made in [fastapi_mcp/server.py:558-561]().

**Sources:** [fastapi_mcp/transport/http.py:124-126](), [fastapi_mcp/server.py:558-570]()

## Cleanup and Shutdown

### HTTP Transport Cleanup

The HTTP transport provides a `shutdown()` method for proper cleanup:

```python
# From http.py:128-136
async def shutdown(self) -> None:
    """Clean up the session manager and background task."""
    if self._manager_task and not self._manager_task.done():
        self._manager_task.cancel()
        try:
            await self._manager_task
        except asyncio.CancelledError:
            pass
    self._manager_started = False
```

The session manager reference is stored in `FastApiMCP._http_transport` [fastapi_mcp/server.py:122]() to allow cleanup during application shutdown.

**Sources:** [fastapi_mcp/transport/http.py:128-137](), [fastapi_mcp/server.py:122](), [fastapi_mcp/server.py:356]()

---

