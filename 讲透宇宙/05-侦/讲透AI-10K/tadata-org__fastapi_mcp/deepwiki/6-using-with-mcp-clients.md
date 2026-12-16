<!-- source: DeepWiki mcp.deepwiki.com · repo tadata-org/fastapi_mcp · page 6 Using with MCP Clients · fetched 2026-11-19 -->

# Usage with MCP Clients

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [fastapi_mcp/types.py](fastapi_mcp/types.py)
- [tests/test_http_real_transport.py](tests/test_http_real_transport.py)
- [tests/test_mcp_complex_app.py](tests/test_mcp_complex_app.py)
- [tests/test_mcp_simple_app.py](tests/test_mcp_simple_app.py)
- [tests/test_types_validation.py](tests/test_types_validation.py)

</details>



This document explains how to connect various Model Context Protocol (MCP) clients to your FastAPI application that has been integrated with FastAPI-MCP. After you've set up your FastAPI application with FastAPI-MCP as described in [Core Architecture](#2) and [Deployment Options](#4), you'll need to connect MCP clients to use the exposed tools.

## Transport Layer Overview

FastAPI-MCP supports two transport mechanisms for MCP client communication:

- **HTTP Transport** - JSON-RPC over HTTP POST requests with session management
- **SSE Transport** - Server-Sent Events for real-time streaming communication

Both transports implement the standard MCP protocol and can be mounted simultaneously on your FastAPI application.

### HTTP Transport Communication Flow

```mermaid
sequenceDiagram
    participant client as "MCP Client"
    participant session as "FastApiHttpSessionManager"
    participant server as "mcp.server.lowlevel.Server"
    participant mcp as "FastApiMCP"
    participant fastapi as "FastAPI App"

    client->>session: "POST /mcp (initialize)"
    session->>server: "handle(JSONRPCMessage)"
    server->>client: "mcp-session-id header"
    
    client->>session: "POST /mcp (notifications/initialized)"
    session->>server: "handle_notification()"
    server->>client: "202 Accepted"
    
    client->>session: "POST /mcp (tools/list)"
    session->>server: "handle_request()"
    server->>mcp: "handle_list_tools()"
    mcp->>server: "ListToolsResult"
    server->>client: "JSON-RPC response"
    
    client->>session: "POST /mcp (tools/call)"
    session->>server: "handle_request()"
    server->>mcp: "handle_call_tool(name, arguments)"
    mcp->>mcp: "_execute_api_tool()"
    mcp->>fastapi: "_request() via httpx.AsyncClient"
    fastapi->>mcp: "Response object"
    mcp->>server: "CallToolResult with TextContent"
    server->>client: "JSON-RPC response"
```

Sources: [tests/test_http_real_transport.py:140-309](), [fastapi_mcp/transport/http.py]()

### SSE Transport Communication Flow

```mermaid
sequenceDiagram
    participant client as "MCP Client"
    participant sseclient as "sse_client()"
    participant streams as "ReadStream/WriteStream"
    participant session as "ClientSession"
    participant server as "mcp.server.lowlevel.Server"
    participant mcp as "FastApiMCP"
    participant fastapi as "FastAPI App"

    client->>sseclient: "Connect to /sse endpoint"
    sseclient->>streams: "create_connected_server_and_client_session()"
    streams->>session: "Initialize ClientSession"
    
    client->>session: "initialize()"
    session->>server: "Initialize request"
    server->>mcp: "handle_initialize()"
    mcp->>session: "InitializeResult"
    session->>client: "Connection established"
    
    client->>session: "list_tools()"
    session->>server: "Request tools/list"
    server->>mcp: "handle_list_tools()"
    mcp->>session: "ListToolsResult"
    session->>client: "Available tools"
    
    client->>session: "call_tool(name, arguments)"
    session->>server: "Request tools/call"
    server->>mcp: "handle_call_tool(name, arguments)"
    mcp->>mcp: "_execute_api_tool()"
    mcp->>fastapi: "_request() via httpx.AsyncClient"
    fastapi->>mcp: "Response object"
    mcp->>session: "CallToolResult with TextContent"
    session->>client: "Tool execution result"
```

Sources: [tests/test_sse_real_transport.py:175-203](), [fastapi_mcp/transport/sse.py]()

## Connection Methods

FastAPI-MCP supports multiple connection patterns depending on your client capabilities:

| Connection Type | Endpoint | Mount Method | Protocol | Client Examples |
|----------------|----------|--------------|----------|-----------------|
| HTTP Transport | `/mcp` | `mount_http()` | JSON-RPC 2.0 over HTTP POST | MCP Inspector, HTTP clients, Claude Desktop via mcp-proxy |
| SSE Transport | `/sse` | `mount_sse()` | JSON-RPC 2.0 over Server-Sent Events | Cursor IDE, SSE-capable clients |
| Direct Memory | N/A | `create_connected_server_and_client_session()` | In-process MCP protocol | Testing, embedded usage |

Sources: [tests/test_http_real_transport.py:23-77](), [tests/test_sse_real_transport.py:27-81](), [tests/test_mcp_simple_app.py:42-54]()

### FastAPI-MCP Server Architecture

```mermaid
flowchart TD
    subgraph clients["MCP Clients"]
        inspector["MCP Inspector<br/>HTTP client"]
        cursor["Cursor IDE<br/>SSE client"]
        claude["Claude Desktop<br/>stdio via mcp-proxy"]
    end

    subgraph transport["Transport Layer"]
        http_mount["POST /mcp<br/>FastApiHttpSessionManager"]
        sse_mount["GET /sse<br/>FastApiSseTransport"]
        proxy["mcp-proxy<br/>stdio to HTTP"]
    end

    subgraph core["FastAPI-MCP Core"]
        lowlevel["mcp.server.lowlevel.Server"]
        mcp_instance["FastApiMCP instance"]
        handlers["handle_list_tools()<br/>handle_call_tool()"]
        executor["_execute_api_tool()"]
        http_client["httpx.AsyncClient<br/>with ASGITransport"]
    end

    subgraph app["FastAPI Application"]
        openapi["OpenAPI Schema<br/>operation_map"]
        endpoints["API Endpoints<br/>/items/{item_id}"]
    end

    inspector --> http_mount
    cursor --> sse_mount
    claude --> proxy
    proxy --> http_mount
    
    http_mount --> lowlevel
    sse_mount --> lowlevel
    lowlevel --> handlers
    handlers --> executor
    executor --> http_client
    http_client --> endpoints
    mcp_instance --> openapi
    openapi --> executor
```

Sources: [tests/test_http_real_transport.py:58-77](), [tests/test_mcp_simple_app.py:14-40](), [fastapi_mcp/server.py]()

## Using MCP Inspector

The MCP Inspector is a web-based tool for testing and debugging MCP servers. It provides a user interface for connecting to your FastAPI-MCP server and executing tools.

### Setup and Connection

1. **Start your FastAPI application** with FastAPI-MCP mounted:
   ```python
   from fastapi import FastAPI
   from fastapi_mcp import FastApiMCP
   
   app = FastAPI()
   mcp = FastApiMCP(app)
   mcp.mount_http()  # Mounts at /mcp
   ```

2. **Launch MCP Inspector**:
   ```bash
   npx @modelcontextprotocol/inspector
   ```

3. **Connect to your server** using the HTTP transport URL:
   ```
   http://127.0.0.1:8000/mcp
   ```

4. **Test your tools**:
   - The inspector sends an `initialize` request to establish a session
   - Click `List Tools` to send a `tools/list` request and see all available endpoints
   - Select a tool and fill in parameters
   - Click `Run Tool` to send a `tools/call` request with your parameters

### MCP Inspector Protocol Flow

```mermaid
flowchart LR
    subgraph ui["MCP Inspector UI"]
        connect_btn["Connect Button"]
        list_tools_btn["List Tools"]
        run_tool_btn["Run Tool"]
    end

    subgraph requests["JSON-RPC 2.0 Requests"]
        init_req["POST /mcp<br/>method: initialize<br/>id: 1"]
        list_req["POST /mcp<br/>method: tools/list<br/>id: 2"]
        call_req["POST /mcp<br/>method: tools/call<br/>id: 3<br/>params: {name, arguments}"]
    end

    subgraph transport["FastAPI-MCP Transport"]
        http_handler["POST /mcp endpoint"]
        session_mgr["FastApiHttpSessionManager"]
        lowlevel["mcp.server.lowlevel.Server"]
    end

    subgraph handlers["Request Handlers"]
        handle_init["handle_initialize()"]
        handle_list["handle_list_tools()"]
        handle_call["handle_call_tool()"]
    end

    connect_btn --> init_req
    list_tools_btn --> list_req
    run_tool_btn --> call_req
    
    init_req --> http_handler
    list_req --> http_handler
    call_req --> http_handler
    
    http_handler --> session_mgr
    session_mgr --> lowlevel
    
    lowlevel --> handle_init
    lowlevel --> handle_list
    lowlevel --> handle_call
```

Sources: [tests/test_http_real_transport.py:140-170](), [tests/test_http_real_transport.py:172-237]()

## Connecting SSE Clients

Clients that support Server-Sent Events can connect directly to the `/sse` endpoint for streaming communication. The SSE transport uses the `mcp.client.sse` module from the MCP SDK.

### SSE Connection URL

When you call `mcp.mount_sse()`, it creates an SSE endpoint at `/sse`. The connection URL is:

```
http://<your-host>:<port>/sse
```

For example, if your FastAPI app is running on `localhost:8000`, the SSE endpoint will be at `http://localhost:8000/sse`.

### SSE Client Implementation

The following example demonstrates connecting to a FastAPI-MCP server using the official MCP client library:

```python
from mcp.client.session import ClientSession
from mcp.client.sse import sse_client
import mcp.types as types

async def connect_to_fastapi_mcp():
    async with sse_client("http://localhost:8000/sse") as streams:
        async with ClientSession(*streams) as session:
            # Initialize connection - required before any other operations
            init_result = await session.initialize()
            print(f"Connected to: {init_result.serverInfo.name}")
            
            # List available tools converted from FastAPI endpoints
            tools_result = await session.list_tools()
            print(f"Available tools: {[t.name for t in tools_result.tools]}")
            
            # Call a tool by operation_id with arguments
            call_result = await session.call_tool(
                "get_item", 
                {"item_id": 1}
            )
            
            # Process the result - will be TextContent with JSON
            if not call_result.isError:
                for content in call_result.content:
                    if isinstance(content, types.TextContent):
                        print(f"Result: {content.text}")
```

### Compatible SSE Clients

| Client Name | Configuration | Connection URL | Notes |
|-------------|---------------|----------------|-------|
| Cursor IDE | Settings → MCP → SSE | `http://localhost:8000/sse` | Built-in SSE support |
| Custom Python | `mcp.client.sse.sse_client` | `http://localhost:8000/sse` | Official MCP SDK |
| mcp-remote | `npx mcp-remote` | `http://localhost:8000/sse` | CLI tool for testing |

Sources: [tests/test_sse_real_transport.py:175-203](), [tests/test_mcp_simple_app.py:42-72]()

## Connecting stdio Clients via Proxy

Some MCP clients (like Claude Desktop) communicate via stdio rather than HTTP/SSE. Use mcp-proxy to bridge these connections.

### Setting Up MCP-Proxy

1. **Install mcp-proxy**:
   ```bash
   uv tool install mcp-proxy
   # or
   pip install mcp-proxy
   ```

2. **Configure your stdio client** to use mcp-proxy pointing to your FastAPI-MCP server

### Claude Desktop Configuration

Create or edit your Claude Desktop MCP configuration file:

**Configuration file locations:**
- **macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`
- **Windows**: `%APPDATA%\Claude\claude_desktop_config.json`

**Example configuration:**
```json
{
  "mcpServers": {
    "my-fastapi-server": {
      "command": "mcp-proxy",
      "args": ["http://127.0.0.1:8000/mcp"]
    }
  }
}
```

### Proxy Architecture

```mermaid
flowchart LR
    subgraph "stdio Client"
        claude["Claude Desktop"]
        stdin_stdout["stdin/stdout"]
    end

    subgraph "mcp-proxy"
        proxy_process["mcp-proxy process"]
        http_client["HTTP client"]
    end

    subgraph "FastAPI-MCP Server"
        http_endpoint["/mcp endpoint"]
        session_mgr["HttpSessionManager"]
    end

    claude --> stdin_stdout
    stdin_stdout --> proxy_process
    proxy_process --> http_client
    http_client --> http_endpoint
    http_endpoint --> session_mgr
```

**Note**: On macOS, you may need to provide the full path to the mcp-proxy executable in the configuration.

Sources: [docs/getting-started/FAQ.mdx:28-45]()

## Protocol Implementation Details

FastAPI-MCP implements the standard MCP protocol with JSON-RPC 2.0 message format. Both HTTP and SSE transports follow the same protocol flow.

### HTTP Protocol Flow

```mermaid
sequenceDiagram
    participant "HTTP Client" as client
    participant "/mcp endpoint" as endpoint
    participant "HttpSessionManager" as session
    participant "handle_call_tool" as handler
    
    client->>endpoint: "POST initialize request"
    endpoint->>session: "Create session"
    session->>client: "mcp-session-id header"
    
    client->>endpoint: "POST notifications/initialized"
    endpoint->>session: "Session ready"
    session->>client: "202 Accepted"
    
    client->>endpoint: "POST tools/list with session-id"
    endpoint->>session: "Route to handler"
    session->>handler: "handle_list_tools()"
    handler->>session: "Available tools"
    session->>client: "JSON-RPC response"
    
    client->>endpoint: "POST tools/call with session-id"
    endpoint->>session: "Route to handler"
    session->>handler: "handle_call_tool(name, args)"
    handler->>session: "Tool result content"
    session->>client: "JSON-RPC response"
```

### Key Implementation Components

The following components implement the MCP protocol for client connections:

| Component | Location | Responsibility | Key Methods |
|-----------|----------|----------------|-------------|
| `FastApiHttpSessionManager` | [fastapi_mcp/transport/http.py]() | HTTP session lifecycle and JSON-RPC routing | `__call__()`, session management |
| `FastApiSseTransport` | [fastapi_mcp/transport/sse.py]() | SSE connection streams and lifecycle | `__call__()`, stream management |
| `mcp.server.lowlevel.Server` | External (mcp library) | Core MCP protocol implementation | `handle()`, request routing |
| `FastApiMCP.handle_list_tools` | [fastapi_mcp/server.py]() | Convert OpenAPI operations to MCP tools | Returns `ListToolsResult` |
| `FastApiMCP.handle_call_tool` | [fastapi_mcp/server.py]() | Execute tool calls against FastAPI endpoints | Returns `CallToolResult` |
| `FastApiMCP._execute_api_tool` | [fastapi_mcp/server.py]() | Internal tool execution via ASGI | Uses `httpx.AsyncClient` with `ASGITransport` |

Sources: [tests/test_http_real_transport.py:140-309](), [tests/test_mcp_simple_app.py:42-54](), [fastapi_mcp/server.py]()

## Tool Execution Flow

When an MCP client calls a tool, FastAPI-MCP translates the request into an HTTP call to the corresponding FastAPI endpoint.

### Tool Execution Architecture

```mermaid
flowchart TD
    subgraph "MCP Client Request"
        client_call["call_tool('get_item', {'item_id': 1})"]
    end

    subgraph "FastApiMCP Processing"
        handle_call["handle_call_tool()"]
        execute_tool["_execute_api_tool()"]
        http_request["_request() via httpx"]
        format_response["Format as MCP TextContent"]
    end

    subgraph "FastAPI Application"
        openapi_schema["OpenAPI Schema<br/>operation_id mapping"]
        api_endpoint["GET /items/{item_id}<br/>operation_id='get_item'"]
        response_data["JSON Response"]
    end

    client_call --> handle_call
    handle_call --> execute_tool
    execute_tool --> openapi_schema
    openapi_schema --> http_request
    http_request --> api_endpoint
    api_endpoint --> response_data
    response_data --> format_response
    format_response --> client_call
```

### Request Transformation Process

The transformation from MCP tool call to FastAPI endpoint invocation follows these steps:

1. **Tool Name Resolution**: The `operation_id` from the MCP tool name is looked up in `self.operation_map` to find the FastAPI route details
2. **Parameter Mapping**: MCP `arguments` dict is mapped to the endpoint's expected parameters (path, query, body) based on the OpenAPI schema
3. **HTTP Request Construction**: `_request()` method builds an HTTP request with the correct method, path, headers, query params, and body
4. **ASGI Transport**: The request is sent via `httpx.AsyncClient` with `ASGITransport` for direct in-process communication
5. **Response Processing**: The FastAPI response is converted to MCP `TextContent` format with the JSON-serialized response body

### Example Tool Call

The following shows a complete request-response cycle for calling a tool:

```json
// MCP Client Request (JSON-RPC 2.0)
{
  "jsonrpc": "2.0",
  "method": "tools/call",
  "id": 3,
  "params": {
    "name": "get_item",
    "arguments": {"item_id": 1}
  }
}

// Internal: Lookup in operation_map
{
  "get_item": {
    "method": "GET",
    "path": "/items/{item_id}",
    "parameters": {...}
  }
}

// Internal: HTTP Request via ASGITransport
GET /items/1
Host: localhost:8000

// FastAPI Response
HTTP/1.1 200 OK
Content-Type: application/json

{
  "id": 1,
  "name": "Item 1",
  "price": 10.0,
  "tags": ["tag1", "tag2"]
}

// MCP Response (JSON-RPC 2.0)
{
  "jsonrpc": "2.0",
  "id": 3,
  "result": {
    "isError": false,
    "content": [
      {
        "type": "text",
        "text": "{\"id\": 1, \"name\": \"Item 1\", \"price\": 10.0, \"tags\": [\"tag1\", \"tag2\"]}"
      }
    ]
  }
}
```

Sources: [tests/test_http_real_transport.py:240-309](), [tests/test_mcp_simple_app.py:57-72](), [fastapi_mcp/execute.py]()

## Troubleshooting Client Connections

### Common Issues

1. **Connection Refused**
   - Ensure your FastAPI app is running
   - Verify the host and port in the connection URL
   - Check if the MCP endpoint is correctly mounted

2. **Tools Not Appearing**
   - Check your filtering configuration (include/exclude operations or tags)
   - Ensure tools are properly defined in your FastAPI app
   - Verify your OpenAPI schema is correctly generated

3. **Invalid Base URL**
   - If tools are discovered but fail to execute, your `base_url` may be incorrect
   - Explicitly set the `base_url` parameter when creating the FastApiMCP instance

### Debugging Tips

- Enable debug logging in your FastAPI application
- Check the FastAPI-MCP server logs for connection and execution errors
- Use a tool like curl to test your SSE endpoint manually:
  ```
  curl -N http://localhost:8000/mcp
  ```

## Conclusion

FastAPI-MCP provides a standardized way for MCP clients to discover and use your FastAPI endpoints as tools. By leveraging the Model Context Protocol and Server-Sent Events, it enables a wide range of AI assistants and other MCP-compatible clients to interact with your API.

For more information on configuring the FastAPI-MCP server itself, see [Core Architecture](#2) and [Configuration](#3).

Sources: [README.md:224-266](), [fastapi_mcp/server.py:172-187]()

---

