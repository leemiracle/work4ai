<!-- source: DeepWiki mcp.deepwiki.com · repo tadata-org/fastapi_mcp · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [fastapi_mcp/__init__.py](fastapi_mcp/__init__.py)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

**fastapi-mcp** is a library that automatically converts FastAPI applications into Model Context Protocol (MCP) servers, enabling Large Language Models (LLMs) and MCP-compatible clients to interact with existing FastAPI endpoints as tools. The library introspects a FastAPI application's OpenAPI schema and generates corresponding MCP tool definitions, preserving authentication, validation, and documentation from the original FastAPI endpoints.

This page provides a high-level architectural overview of the fastapi-mcp system. For detailed information on specific components, see:
- Installation and basic usage: [Installation and Quick Start](#1.1)
- Detailed component documentation: [Core Architecture](#2)
- Configuration options: [Configuration](#3)
- Deployment strategies: [Deployment Patterns](#4)

**Sources**: [README.md:1-118](), [pyproject.toml:6-8]()

---

## System Architecture

The fastapi-mcp library acts as a bridge between existing FastAPI applications and the Model Context Protocol ecosystem. It does not replace or wrap FastAPI; instead, it generates an MCP server layer that delegates tool execution back to the original FastAPI endpoints.

```mermaid
graph TB
    subgraph "External Clients"
        LLM["LLM Clients<br/>(Claude, GPT, etc.)"]
        MCPClient["MCP Desktop Apps<br/>CLI Tools"]
    end
    
    subgraph "fastapi-mcp System"
        FastApiMCP["FastApiMCP<br/>(fastapi_mcp/server.py)"]
        Converter["convert_openapi_to_mcp_tools()<br/>(fastapi_mcp/openapi/convert.py)"]
        HTTPTransport["FastApiHttpSessionManager<br/>(fastapi_mcp/transport/http.py)"]
        SSETransport["FastApiSseTransport<br/>(fastapi_mcp/transport/sse.py)"]
        MCPServer["mcp.server.lowlevel.Server<br/>(Protocol Handler)"]
    end
    
    subgraph "User's FastAPI Application"
        FastAPIApp["FastAPI()<br/>User's Routes & Endpoints"]
        OpenAPISchema["openapi.json<br/>Generated Schema"]
        Dependencies["FastAPI Dependencies<br/>Auth, Validation"]
    end
    
    LLM -->|"HTTP POST /mcp"| HTTPTransport
    MCPClient -->|"GET/POST /sse"| SSETransport
    
    HTTPTransport --> MCPServer
    SSETransport --> MCPServer
    
    FastAPIApp -->|"generates"| OpenAPISchema
    OpenAPISchema -->|"input"| Converter
    Converter -->|"produces MCP tools"| MCPServer
    
    FastApiMCP -->|"orchestrates"| Converter
    FastApiMCP -->|"manages"| MCPServer
    FastApiMCP -->|"mounts"| HTTPTransport
    FastApiMCP -->|"mounts"| SSETransport
    
    MCPServer -->|"tool execution via ASGI"| FastAPIApp
    Dependencies -.->|"enforced on"| FastAPIApp
```

**Key Architectural Characteristics**:

| Characteristic | Description |
|----------------|-------------|
| **Zero-Copy Architecture** | Uses ASGI transport to communicate directly with FastAPI without HTTP overhead |
| **Native Integration** | Leverages existing FastAPI dependencies, validators, and middleware |
| **Schema Preservation** | Converts OpenAPI schemas to MCP tool schemas without information loss |
| **Dual Transport** | Supports both modern HTTP (streamable) and legacy SSE transports |
| **Stateful Sessions** | Maintains client sessions for multi-turn interactions |

**Sources**: [README.md:30-98](), [Diagram 1 from high-level architecture]()

---

## Core Components

The fastapi-mcp library is organized into distinct layers, each responsible for specific functionality. The following diagram shows the main components and their dependencies:

```mermaid
graph TB
    subgraph "Public API Layer"
        Init["fastapi_mcp/__init__.py<br/>Exports: FastApiMCP, AuthConfig, OAuthMetadata"]
    end
    
    subgraph "Server Layer"
        Server["fastapi_mcp/server.py<br/>FastApiMCP class"]
        Types["fastapi_mcp/types.py<br/>HTTPRequestInfo, AuthConfig, OAuthMetadata"]
    end
    
    subgraph "OpenAPI Conversion Layer"
        Convert["fastapi_mcp/openapi/convert.py<br/>convert_openapi_to_mcp_tools()"]
        Utils["fastapi_mcp/openapi/utils.py<br/>Schema utilities"]
    end
    
    subgraph "Transport Layer"
        HTTPTransportModule["fastapi_mcp/transport/http.py<br/>FastApiHttpSessionManager"]
        SSETransportModule["fastapi_mcp/transport/sse.py<br/>FastApiSseTransport"]
    end
    
    subgraph "Execution Layer"
        Execute["fastapi_mcp/execute.py<br/>Tool execution logic"]
    end
    
    Init -->|"exports"| Server
    Init -->|"exports"| Types
    
    Server -->|"uses"| Types
    Server -->|"uses"| Convert
    Server -->|"uses"| HTTPTransportModule
    Server -->|"uses"| SSETransportModule
    Server -->|"uses"| Execute
    
    Convert -->|"uses"| Utils
    
    HTTPTransportModule -->|"wraps"| MCPLib["mcp library"]
    SSETransportModule -->|"extends"| MCPLib
```

### Component Descriptions

| Component | Location | Responsibility |
|-----------|----------|----------------|
| `FastApiMCP` | [fastapi_mcp/server.py]() | Main class that orchestrates the entire system; manages MCP server lifecycle and transport mounting |
| `convert_openapi_to_mcp_tools()` | [fastapi_mcp/openapi/convert.py]() | Introspects FastAPI OpenAPI schema and generates MCP tool definitions |
| `FastApiHttpSessionManager` | [fastapi_mcp/transport/http.py]() | Manages stateful HTTP sessions for modern MCP clients |
| `FastApiSseTransport` | [fastapi_mcp/transport/sse.py]() | Handles Server-Sent Events for legacy MCP client compatibility |
| `HTTPRequestInfo` | [fastapi_mcp/types.py]() | Encapsulates request context (headers, cookies) for authentication forwarding |
| `AuthConfig` | [fastapi_mcp/types.py]() | Configuration for OAuth 2.1, JWT, and custom authentication |
| Tool Execution | [fastapi_mcp/execute.py]() | Translates MCP tool calls back to FastAPI endpoint invocations via ASGI |

**Sources**: [fastapi_mcp/__init__.py:1-24](), [Diagram 2 from high-level architecture](), [pyproject.toml:63-64]()

---

## Key Concepts

### Model Context Protocol (MCP)

MCP is a protocol that allows LLMs to interact with external systems through a standardized interface. In MCP, external capabilities are exposed as "tools" with defined input schemas. fastapi-mcp bridges FastAPI's REST API model to MCP's tool-based model.

```mermaid
graph LR
    subgraph "FastAPI Model"
        Endpoint["HTTP Endpoint<br/>GET /users/:id"]
        PathParams["Path Parameters"]
        QueryParams["Query Parameters"]
        RequestBody["Request Body"]
    end
    
    subgraph "Conversion Process"
        ConversionFunc["convert_openapi_to_mcp_tools()"]
    end
    
    subgraph "MCP Model"
        Tool["MCP Tool<br/>get_users_by_id"]
        ToolSchema["JSON Schema<br/>Combined Params"]
        ToolDesc["Description<br/>from docstring"]
    end
    
    Endpoint -->|"OpenAPI spec"| ConversionFunc
    PathParams --> ConversionFunc
    QueryParams --> ConversionFunc
    RequestBody --> ConversionFunc
    
    ConversionFunc -->|"generates"| Tool
    ConversionFunc -->|"generates"| ToolSchema
    ConversionFunc -->|"generates"| ToolDesc
```

**Sources**: [README.md:15-44](), [Diagram 3 from high-level architecture]()

### ASGI Transport

Unlike traditional API-to-MCP bridges that make HTTP requests, fastapi-mcp uses FastAPI's ASGI (Asynchronous Server Gateway Interface) directly. This means:

- No network overhead for internal tool execution
- Native access to FastAPI's request handling
- Preservation of all FastAPI features (dependencies, middleware, exception handlers)

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Transport as "HTTP/SSE Transport"
    participant MCPServer as "mcp.server.lowlevel.Server"
    participant Executor as "Tool Executor<br/>(execute.py)"
    participant ASGI as "httpx.AsyncClient<br/>(ASGITransport)"
    participant FastAPI as "FastAPI App<br/>(User's Routes)"
    
    Client->>Transport: "call_tool request"
    Transport->>MCPServer: "JSON-RPC message"
    MCPServer->>Executor: "Execute tool"
    Executor->>ASGI: "Construct ASGI request"
    ASGI->>FastAPI: "Direct ASGI call"
    FastAPI-->>ASGI: "Response"
    ASGI-->>Executor: "HTTP response"
    Executor-->>MCPServer: "Tool result"
    MCPServer-->>Transport: "JSON-RPC result"
    Transport-->>Client: "Tool output"
```

**Sources**: [README.md:87-97](), [Diagram 3 and 4 from high-level architecture]()

### Operation Map

When converting OpenAPI to MCP tools, fastapi-mcp builds an "operation map" that links MCP tool names to FastAPI endpoint metadata:

| Tool Name | HTTP Method | Path | Parameters |
|-----------|-------------|------|------------|
| `get_users` | GET | `/users` | `{limit, offset}` |
| `create_user` | POST | `/users` | `{body: UserCreate}` |
| `get_user_by_id` | GET | `/users/{id}` | `{id}` |

This mapping allows the execution layer to reconstruct the correct HTTP request when a tool is invoked.

**Sources**: [Diagram 1 from high-level architecture]()

---

## Request Flow

The following diagram illustrates how a complete request flows through the system, from MCP client tool invocation to FastAPI endpoint execution:

```mermaid
flowchart TD
    Start["MCP Client invokes tool<br/>'get_user_by_id'"]
    
    ListTools["Client first calls<br/>list_tools"]
    ToolsResponse["Returns available tools<br/>from OpenAPI conversion"]
    
    CallTool["Client calls<br/>call_tool(name='get_user_by_id', args={id: 123})"]
    
    LookupOp["Executor looks up operation<br/>from operation_map"]
    OpDetails["Found: GET /users/{id}"]
    
    BuildRequest["Construct ASGI request:<br/>method='GET'<br/>path='/users/123'<br/>headers from HTTPRequestInfo"]
    
    ASGICall["httpx.AsyncClient.request()<br/>with ASGITransport"]
    
    FastAPIExec["FastAPI processes request:<br/>1. Run dependencies (auth)<br/>2. Validate path params<br/>3. Execute route handler"]
    
    Response["FastAPI returns<br/>{'id': 123, 'name': 'Alice'}"]
    
    Format["Format as MCP TextContent"]
    
    Return["Return to client"]
    
    Start --> ListTools
    ListTools --> ToolsResponse
    ToolsResponse --> CallTool
    CallTool --> LookupOp
    LookupOp --> OpDetails
    OpDetails --> BuildRequest
    BuildRequest --> ASGICall
    ASGICall --> FastAPIExec
    FastAPIExec --> Response
    Response --> Format
    Format --> Return
```

**Detailed Flow Phases**:

1. **Discovery Phase**: Client calls `list_tools` to discover available tools; `convert_openapi_to_mcp_tools()` generates tool definitions from OpenAPI schema
2. **Invocation Phase**: Client calls `call_tool` with tool name and arguments
3. **Lookup Phase**: Executor uses operation map to find corresponding FastAPI endpoint metadata
4. **Request Construction**: Builds ASGI-compatible request with path, method, headers, and body
5. **Execution Phase**: Sends request through `httpx.AsyncClient` with `ASGITransport` to FastAPI
6. **Processing Phase**: FastAPI runs dependencies (authentication, validation) and route handler
7. **Response Phase**: FastAPI response is formatted as MCP `TextContent` and returned to client

**Sources**: [Diagram 3 from high-level architecture](), [README.md:66-79]()

---

## Integration Patterns

fastapi-mcp supports multiple deployment patterns to fit different architectural needs:

### Same-App Deployment (Recommended)

The MCP server is mounted directly on the same FastAPI instance:

```mermaid
graph TB
    Client["MCP Client"]
    
    subgraph "Single FastAPI Instance"
        App["app = FastAPI()"]
        UserRoutes["@app.get('/users')<br/>@app.post('/users')"]
        MCPMount["app.mount('/mcp', ...)<br/>app.mount('/sse', ...)"]
    end
    
    Client -->|"POST /mcp"| MCPMount
    Client -->|"GET /users"| UserRoutes
    MCPMount -.->|"internal ASGI"| UserRoutes
```

This pattern provides:
- Single process deployment
- No network latency for tool execution
- Shared authentication and middleware
- Unified logging and monitoring

**Sources**: [README.md:66-79]()

### Separate-App Deployment

The MCP server runs as a separate FastAPI instance from the original API:

```mermaid
graph TB
    Client["MCP Client"]
    APIClient["API Clients"]
    
    subgraph "MCP Server Process"
        MCPApp["mcp_app = FastAPI()"]
        MCPRoutes["mcp.mount(mcp_app)"]
    end
    
    subgraph "Original API Process"
        OriginalApp["api_app = FastAPI()"]
        APIRoutes["@api_app.get('/users')<br/>@api_app.post('/users')"]
    end
    
    Client -->|"POST /mcp"| MCPRoutes
    APIClient -->|"GET /users"| APIRoutes
    MCPRoutes -->|"HTTP requests"| APIRoutes
```

This pattern enables:
- Independent scaling of MCP and API layers
- Separation of concerns
- Different deployment environments

For details on deployment patterns, see [Deployment Patterns](#4).

**Sources**: [README.md:66-97]()

---

## Dependencies and Requirements

The library requires the following core dependencies:

| Dependency | Version | Purpose |
|------------|---------|---------|
| `fastapi` | ≥0.100.0 | Core FastAPI framework |
| `mcp` | ≥1.12.0 | MCP protocol implementation |
| `pydantic` | ≥2.0.0 | Data validation and settings |
| `httpx` | ≥0.24.0 | HTTP client with ASGI support |
| `uvicorn` | ≥0.20.0 | ASGI server |

**Python Version**: 3.10+ (3.12+ recommended)

**Sources**: [pyproject.toml:28-39](), [README.md:110-113]()

---

## Summary

fastapi-mcp is a FastAPI-native library that transforms existing FastAPI applications into MCP servers without requiring code changes to the original API. The system consists of:

- **`FastApiMCP`** class: Main orchestrator ([fastapi_mcp/server.py]())
- **OpenAPI converter**: Generates MCP tools from FastAPI schema ([fastapi_mcp/openapi/convert.py]())
- **Dual transports**: HTTP and SSE support ([fastapi_mcp/transport/]())
- **ASGI-based execution**: Direct communication with FastAPI ([fastapi_mcp/execute.py]())

The library preserves all FastAPI features including authentication, validation, and documentation, making it ideal for exposing existing APIs to LLMs and MCP clients with minimal effort.

For next steps:
- [Installation and Quick Start](#1.1) - Get started in minutes
- [Core Architecture](#2) - Deep dive into components
- [Configuration](#3) - Customize behavior
- [Examples](#7) - See practical implementations

**Sources**: [README.md:1-118](), [fastapi_mcp/__init__.py:1-24](), [pyproject.toml:1-74]()

---

