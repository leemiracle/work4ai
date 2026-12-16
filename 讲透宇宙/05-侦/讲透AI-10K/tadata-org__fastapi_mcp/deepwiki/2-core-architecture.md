<!-- source: DeepWiki mcp.deepwiki.com · repo tadata-org/fastapi_mcp · page 2 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [fastapi_mcp/server.py](fastapi_mcp/server.py)
- [fastapi_mcp/transport/http.py](fastapi_mcp/transport/http.py)

</details>



This document provides a deep dive into the internal architecture and design philosophy of fastapi-mcp. It explains the core components, their relationships, and how they work together to bridge FastAPI applications with the Model Context Protocol.

For detailed information about specific classes and methods, see the API Reference ([#9](#9)). For transport-specific implementation details, see Transport Layer Architecture ([#2.3](#2.3)). For the complete execution flow from tool call to endpoint invocation, see Tool Execution Flow ([#2.4](#2.4)).

## Design Philosophy

fastapi-mcp is designed as a **native FastAPI extension**, not a generic OpenAPI-to-MCP converter. This architectural decision drives three key design principles:

### 1. FastAPI-Native Integration

The system leverages FastAPI's ASGI interface directly through `httpx.ASGITransport`, avoiding the overhead of HTTP network calls between the MCP server and FastAPI endpoints. This is implemented in [fastapi_mcp/server.py:115-119]() where the default HTTP client uses `httpx.ASGITransport` with the FastAPI application instance.

### 2. Dependency Preservation

FastAPI's `Depends()` system for authentication, authorization, and validation is fully preserved. When MCP tools are invoked, HTTP headers and credentials are forwarded through `HTTPRequestInfo` objects [fastapi_mcp/types.py](), allowing FastAPI's dependency injection to work exactly as it does for regular HTTP requests.

### 3. Zero-Configuration by Default

The system introspects FastAPI's route definitions via the OpenAPI schema, automatically generating MCP tools without requiring manual configuration. Users can optionally filter endpoints using operation IDs or tags [fastapi_mcp/server.py:88-93]().

**Sources:** [fastapi_mcp/server.py:1-657](), [README.md:87-98]()

## Core Components

The architecture consists of four primary components that work together to provide MCP capabilities:

```mermaid
graph TB
    subgraph "Core Components"
        FastApiMCP["FastApiMCP Class<br/>(fastapi_mcp/server.py)"]
        MCPServer["mcp.server.lowlevel.Server<br/>(MCP SDK)"]
        OperationMap["Operation Map<br/>(Dict[str, Dict[str, Any]])"]
        HTTPClient["httpx.AsyncClient<br/>(with ASGITransport)"]
    end
    
    subgraph "Supporting Components"
        Converter["convert_openapi_to_mcp_tools()<br/>(fastapi_mcp/openapi/convert.py)"]
        HTTPTransport["FastApiHttpSessionManager<br/>(fastapi_mcp/transport/http.py)"]
        SSETransport["FastApiSseTransport<br/>(fastapi_mcp/transport/sse.py)"]
    end
    
    FastApiMCP -->|contains| MCPServer
    FastApiMCP -->|builds| OperationMap
    FastApiMCP -->|uses| HTTPClient
    FastApiMCP -->|calls| Converter
    
    Converter -->|produces| OperationMap
    Converter -->|produces| MCPServer
    
    FastApiMCP -->|mounts via| HTTPTransport
    FastApiMCP -->|mounts via| SSETransport
    
    HTTPTransport -->|wraps| MCPServer
    SSETransport -->|wraps| MCPServer
    
    MCPServer -.->|executes tools via| HTTPClient
```

**Sources:** [fastapi_mcp/server.py:22-186](), [fastapi_mcp/transport/http.py:12-137](), [fastapi_mcp/transport/sse.py]()

### FastApiMCP Class

The `FastApiMCP` class [fastapi_mcp/server.py:22-657]() is the main integration point. It encapsulates:

| Component | Type | Purpose |
|-----------|------|---------|
| `self.fastapi` | `FastAPI` | Reference to the FastAPI application being wrapped |
| `self.server` | `mcp.server.lowlevel.Server` | The MCP protocol server instance |
| `self.tools` | `List[types.Tool]` | Filtered list of MCP tools generated from endpoints |
| `self.operation_map` | `Dict[str, Dict[str, Any]]` | Maps tool names to endpoint metadata (path, method, parameters) |
| `self._http_client` | `httpx.AsyncClient` | HTTP client with ASGI transport for internal calls |
| `self._forward_headers` | `Set[str]` | Allowed headers to forward from MCP requests to FastAPI |

The class is initialized with a FastAPI app and optional configuration parameters [fastapi_mcp/server.py:27-87](). During initialization, it calls `setup_server()` [fastapi_mcp/server.py:124]() which performs the discovery and registration phases.

**Sources:** [fastapi_mcp/server.py:22-124]()

### MCP Server Instance

The `mcp.server.lowlevel.Server` instance [fastapi_mcp/server.py:144]() from the MCP SDK handles the protocol-level communication. Two handlers are registered:

1. **`handle_list_tools()`** [fastapi_mcp/server.py:146-148]() - Returns the filtered list of tools
2. **`handle_call_tool()`** [fastapi_mcp/server.py:150-184]() - Executes tools by extracting HTTP request context and delegating to `_execute_api_tool()`

The server instance is protocol-agnostic; it processes MCP messages regardless of whether they arrive via HTTP or SSE transport.

**Sources:** [fastapi_mcp/server.py:144-186]()

### Operation Map

The operation map [fastapi_mcp/server.py:95]() is a dictionary that maps tool names (operation IDs) to their execution metadata:

```python
{
    "operation_id": {
        "path": "/api/endpoint/{param}",
        "method": "post",
        "parameters": [
            {"in": "path", "name": "param", ...},
            {"in": "query", "name": "filter", ...},
            {"in": "header", "name": "X-Custom", ...}
        ]
    }
}
```

This map is built by `convert_openapi_to_mcp_tools()` [fastapi_mcp/openapi/convert.py]() and used by `_execute_api_tool()` [fastapi_mcp/server.py:484-593]() to reconstruct the appropriate HTTP request for each tool invocation.

**Sources:** [fastapi_mcp/server.py:95, 135-139, 501-540]()

## Layered Architecture

The system is organized into distinct layers, each with specific responsibilities:

```mermaid
graph TB
    subgraph "Layer 1: Public API"
        Init["__init__.py<br/>Exports: FastApiMCP, AuthConfig, OAuthMetadata"]
    end
    
    subgraph "Layer 2: Core Server"
        Server["server.py<br/>FastApiMCP class<br/>setup_server()<br/>mount_http()/mount_sse()"]
        Types["types.py<br/>HTTPRequestInfo<br/>AuthConfig<br/>OAuthMetadata"]
    end
    
    subgraph "Layer 3: OpenAPI Processing"
        Convert["openapi/convert.py<br/>convert_openapi_to_mcp_tools()"]
        Utils["openapi/utils.py<br/>Schema utilities"]
    end
    
    subgraph "Layer 4: Transport"
        HTTP["transport/http.py<br/>FastApiHttpSessionManager<br/>StreamableHTTPSessionManager wrapper"]
        SSE["transport/sse.py<br/>FastApiSseTransport<br/>SSE protocol implementation"]
    end
    
    subgraph "Layer 5: Execution"
        Execute["execute.py<br/>_execute_api_tool()<br/>_request()"]
    end
    
    Init -->|exports| Server
    Init -->|exports| Types
    
    Server -->|uses| Types
    Server -->|calls| Convert
    Server -->|delegates to| Execute
    Server -->|mounts| HTTP
    Server -->|mounts| SSE
    
    Convert -->|uses| Utils
    
    HTTP -->|wraps| MCPServer["mcp.server.lowlevel.Server"]
    SSE -->|wraps| MCPServer
```

### Layer 1: Public API

The `__init__.py` [fastapi_mcp/__init__.py]() module exposes only three public symbols, maintaining a clean API surface:

- `FastApiMCP` - Main class
- `AuthConfig` - Authentication configuration  
- `OAuthMetadata` - OAuth metadata configuration

**Sources:** [fastapi_mcp/__init__.py]()

### Layer 2: Core Server

The `server.py` module [fastapi_mcp/server.py]() contains the `FastApiMCP` class and orchestrates all other components. Key responsibilities:

- OpenAPI schema extraction via `get_openapi()` [fastapi_mcp/server.py:127-133]()
- Tool conversion and filtering [fastapi_mcp/server.py:135-142]()
- MCP server initialization with handlers [fastapi_mcp/server.py:144-186]()
- Transport mounting (`mount_http()`, `mount_sse()`) [fastapi_mcp/server.py:312-424]()
- Authentication setup [fastapi_mcp/server.py:257-311]()

**Sources:** [fastapi_mcp/server.py:1-657]()

### Layer 3: OpenAPI Processing

The `openapi/` package handles conversion from OpenAPI schemas to MCP tools:

- `convert.py` [fastapi_mcp/openapi/convert.py]() - Main conversion logic
- `utils.py` [fastapi_mcp/openapi/utils.py]() - Schema manipulation utilities

This layer parses OpenAPI path definitions, extracts parameters, builds JSON schemas for tool input, and generates human-readable descriptions.

**Sources:** [fastapi_mcp/openapi/convert.py](), [fastapi_mcp/openapi/utils.py]()

### Layer 4: Transport

Two transport implementations provide flexibility for different deployment scenarios:

- **HTTP Transport** [fastapi_mcp/transport/http.py]() - Modern streamable HTTP, recommended
- **SSE Transport** [fastapi_mcp/transport/sse.py]() - Server-Sent Events, legacy compatibility

Both transports register FastAPI routes [fastapi_mcp/server.py:188-255]() and delegate MCP protocol handling to the `mcp.server.lowlevel.Server` instance.

**Sources:** [fastapi_mcp/transport/http.py:1-137](), [fastapi_mcp/transport/sse.py](), [fastapi_mcp/server.py:188-255]()

### Layer 5: Execution

The `_execute_api_tool()` method [fastapi_mcp/server.py:484-593]() handles tool execution:

1. Lookup operation metadata in the operation map [fastapi_mcp/server.py:501-507]()
2. Parse and extract parameters (path, query, header) [fastapi_mcp/server.py:510-538]()
3. Forward allowed headers from `HTTPRequestInfo` [fastapi_mcp/server.py:534-538]()
4. Make internal ASGI request via `_request()` [fastapi_mcp/server.py:544]()
5. Format response as MCP content [fastapi_mcp/server.py:548-566]()

**Sources:** [fastapi_mcp/server.py:484-593]()

## Initialization and Lifecycle

The lifecycle of a `FastApiMCP` instance follows a clear initialization sequence:

```mermaid
sequenceDiagram
    participant User
    participant FastApiMCP
    participant setup_server
    participant Converter["convert_openapi_to_mcp_tools"]
    participant MCPServer["mcp.server.lowlevel.Server"]
    
    User->>FastApiMCP: "__init__(fastapi_app, config)"
    Note over FastApiMCP: Store config params<br/>Create HTTP client with ASGITransport
    FastApiMCP->>setup_server: "setup_server()"
    
    setup_server->>setup_server: "get_openapi(routes=fastapi.routes)"
    Note over setup_server: Extract OpenAPI schema<br/>from FastAPI routes
    
    setup_server->>Converter: "convert_openapi_to_mcp_tools(openapi_schema)"
    Converter-->>setup_server: "tools, operation_map"
    
    setup_server->>setup_server: "_filter_tools(tools, openapi_schema)"
    Note over setup_server: Apply include/exclude filters<br/>based on operation IDs and tags
    
    setup_server->>MCPServer: "Server(name, description)"
    
    setup_server->>MCPServer: "@server.list_tools() decorator"
    setup_server->>MCPServer: "@server.call_tool() decorator"
    
    setup_server-->>FastApiMCP: "self.server = mcp_server"
    FastApiMCP-->>User: "FastApiMCP instance"
    
    User->>FastApiMCP: "mount_http() or mount_sse()"
    Note over FastApiMCP: Register FastAPI routes<br/>Set up transport layer<br/>Configure authentication
```

### Initialization Phase

1. **Configuration Storage** [fastapi_mcp/server.py:88-121]() - The constructor validates and stores all configuration parameters
2. **HTTP Client Creation** [fastapi_mcp/server.py:115-119]() - An `httpx.AsyncClient` with ASGI transport is created for internal communication
3. **Server Setup** [fastapi_mcp/server.py:124]() - `setup_server()` is called immediately

**Sources:** [fastapi_mcp/server.py:27-124]()

### Discovery Phase

The `setup_server()` method [fastapi_mcp/server.py:126-186]() performs discovery:

1. **OpenAPI Extraction** [fastapi_mcp/server.py:127-133]() - Calls `get_openapi()` from FastAPI to generate the OpenAPI schema from registered routes
2. **Tool Conversion** [fastapi_mcp/server.py:135-139]() - Calls `convert_openapi_to_mcp_tools()` to generate MCP tools and the operation map
3. **Tool Filtering** [fastapi_mcp/server.py:142]() - Applies include/exclude filters via `_filter_tools()` [fastapi_mcp/server.py:594-656]()

**Sources:** [fastapi_mcp/server.py:126-142]()

### Registration Phase

MCP handlers are registered [fastapi_mcp/server.py:144-186]():

1. **Server Creation** [fastapi_mcp/server.py:144]() - A new `mcp.server.lowlevel.Server` instance is created
2. **Handler Registration** [fastapi_mcp/server.py:146-184]() - Decorators register `handle_list_tools()` and `handle_call_tool()` functions
3. **Context Extraction** [fastapi_mcp/server.py:156-176]() - The `call_tool` handler extracts HTTP request info from MCP context for header forwarding

**Sources:** [fastapi_mcp/server.py:144-186]()

### Mounting Phase

Transport mounting happens separately via `mount_http()` or `mount_sse()`:

1. **Path Normalization** [fastapi_mcp/server.py:341-344, 397-400]() - Mount paths are normalized (add leading slash, remove trailing slash)
2. **Transport Creation** [fastapi_mcp/server.py:351, 410]() - Transport manager is instantiated
3. **Route Registration** [fastapi_mcp/server.py:354, 413]() - FastAPI routes are added via helper methods [fastapi_mcp/server.py:231-255]()
4. **Authentication Setup** [fastapi_mcp/server.py:355, 414]() - OAuth proxies and metadata endpoints are configured if `AuthConfig` is provided [fastapi_mcp/server.py:257-311]()

**Sources:** [fastapi_mcp/server.py:312-424, 231-255, 257-311]()

## Dynamic Route Registration

The system supports adding FastAPI routes after initial MCP server creation. Users can call `setup_server()` manually [fastapi_mcp/server.py:126]() to refresh the tool list. This re-extracts the OpenAPI schema, regenerates tools, and updates the MCP server handlers.

**Use case:** Applications that register routes dynamically at runtime (e.g., plugin systems, conditional routes based on configuration).

**Sources:** [fastapi_mcp/server.py:126-186](), [CHANGELOG.md:90-91]()

## Component Communication

The following diagram illustrates how components communicate during a typical tool invocation:

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Transport as "HTTP/SSE Transport"
    participant MCPServer as "mcp.server.lowlevel.Server"
    participant Handler as "handle_call_tool()"
    participant Execute as "_execute_api_tool()"
    participant HTTPClient as "httpx.AsyncClient"
    participant ASGI as "ASGITransport"
    participant FastAPI as "FastAPI Endpoint"
    
    Client->>Transport: "POST /mcp (call_tool request)"
    Transport->>MCPServer: "process MCP protocol message"
    MCPServer->>Handler: "call registered handler(name, arguments)"
    
    Handler->>Handler: "Extract HTTPRequestInfo from context"
    Note over Handler: headers, cookies, query_params
    
    Handler->>Execute: "_execute_api_tool(name, arguments, http_request_info)"
    
    Execute->>Execute: "Lookup operation in operation_map"
    Execute->>Execute: "Build path, query, headers, body"
    Note over Execute: Replace path params<br/>Extract query params<br/>Forward allowed headers
    
    Execute->>HTTPClient: "_request(method, path, query, headers, body)"
    HTTPClient->>ASGI: "HTTP request via ASGITransport"
    Note over ASGI: No network overhead<br/>Direct ASGI interface
    
    ASGI->>FastAPI: "Invoke endpoint with dependencies"
    Note over FastAPI: Auth, validation run normally
    FastAPI-->>ASGI: "Response"
    ASGI-->>HTTPClient: "httpx.Response"
    HTTPClient-->>Execute: "response"
    
    Execute->>Execute: "Format as TextContent"
    Execute-->>Handler: "List[TextContent]"
    Handler-->>MCPServer: "tool result"
    MCPServer-->>Transport: "MCP response message"
    Transport-->>Client: "HTTP 200 with result"
```

**Key observations:**

1. **Request Context Propagation** - The `HTTPRequestInfo` object [fastapi_mcp/types.py]() flows from transport → handler → executor, carrying headers and auth credentials
2. **ASGI Efficiency** - The `ASGITransport` [fastapi_mcp/server.py:116]() bypasses network layer, making in-process function calls
3. **Dependency Execution** - FastAPI's `Depends()` decorators execute normally because the internal call includes forwarded headers

**Sources:** [fastapi_mcp/server.py:150-184, 484-593](), [fastapi_mcp/types.py]()

## Error Handling Strategy

The system employs a layered error handling approach:

| Layer | Error Type | Handling Strategy |
|-------|-----------|------------------|
| Transport | Connection errors, malformed requests | HTTP 400/500 responses [fastapi_mcp/transport/http.py:124-126]() |
| MCP Protocol | Invalid tool names, missing arguments | MCP error responses via `mcp.server.lowlevel.Server` |
| Tool Execution | Tool not found | Exception raised in `_execute_api_tool()` [fastapi_mcp/server.py:501-502]() |
| FastAPI Endpoint | Auth failures, validation errors | HTTP 4xx/5xx status codes in response [fastapi_mcp/server.py:558-561]() |

Non-2xx status codes from FastAPI endpoints are converted to exceptions [fastapi_mcp/server.py:558-561](), which the MCP server then wraps in error responses. This ensures clients receive detailed error information while maintaining protocol compliance.

**Sources:** [fastapi_mcp/server.py:501-502, 558-570](), [fastapi_mcp/transport/http.py:124-126]()

## Summary

The fastapi-mcp architecture achieves its design goals through:

- **Separation of Concerns** - Distinct layers for API, server logic, OpenAPI processing, transport, and execution
- **FastAPI Integration** - Direct ASGI communication preserves FastAPI's dependency injection and middleware
- **Protocol Abstraction** - The `mcp.server.lowlevel.Server` handles protocol details, while transports adapt to different connection types
- **Lazy Initialization** - HTTP transport sessions start on first request [fastapi_mcp/transport/http.py:33-78]()
- **Extensibility** - Users can provide custom HTTP clients, filter endpoints, and configure multiple transports

This architecture provides a robust foundation for exposing FastAPI applications via MCP while maintaining FastAPI's native capabilities and developer experience.

**Sources:** [fastapi_mcp/server.py:1-657](), [fastapi_mcp/transport/http.py:1-137](), [README.md:87-98]()

---

