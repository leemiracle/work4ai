# Page: Overview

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

# Page: Installation and Quick Start

# Installation and Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/shared/apps/items.py](examples/shared/apps/items.py)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This page provides step-by-step instructions for installing `fastapi-mcp` and creating your first Model Context Protocol (MCP) server from a FastAPI application. By the end of this guide, you will have a working MCP server that exposes your FastAPI endpoints as LLM-compatible tools.

For detailed information on configuration options, see [Configuration](#3). For advanced deployment patterns, see [Deployment Patterns](#4). For comprehensive examples, see [Examples](#7).

---

## Prerequisites

Before installing `fastapi-mcp`, ensure your environment meets the following requirements:

| Requirement | Minimum Version | Recommended Version | Notes |
|-------------|----------------|---------------------|-------|
| Python | 3.10 | 3.12 | FastAPI and MCP protocol support |
| Package Manager | `pip` 20.0+ | `uv` latest | `uv` is significantly faster |

**Sources:** [pyproject.toml:10](), [README.md:110-113]()

---

## Installation

### Using uv (Recommended)

The `uv` package manager provides the fastest installation experience. If you don't have `uv` installed, refer to the [official uv documentation](https://docs.astral.sh/uv/).

```bash
uv add fastapi-mcp
```

This command installs `fastapi-mcp` and all its dependencies into your project's virtual environment.

**Sources:** [README.md:53-57]()

### Using pip

Alternatively, you can install using the traditional `pip` package manager:

```bash
pip install fastapi-mcp
```

This installs the package from PyPI with all required dependencies:
- `fastapi>=0.100.0`
- `mcp>=1.12.0`
- `pydantic>=2.0.0`
- `httpx>=0.24.0`
- `uvicorn>=0.20.0`

Plus several other core dependencies for transport, authentication, and schema handling.

**Sources:** [README.md:59-63](), [pyproject.toml:28-39]()

---

## Basic Usage

### Minimal Integration

The simplest way to add MCP capabilities to your FastAPI application requires only three lines of code:

```python
from fastapi import FastAPI
from fastapi_mcp import FastApiMCP

app = FastAPI()

# Your existing FastAPI routes here
@app.get("/items/")
async def list_items():
    return [{"id": 1, "name": "Item 1"}]

# Add MCP server
mcp = FastApiMCP(app)
mcp.mount()
```

**Sources:** [README.md:69-79]()

### Quick Start Architecture

The following diagram illustrates how `FastApiMCP` integrates with your existing FastAPI application:

```mermaid
graph TB
    subgraph "Your Application"
        FastAPIApp["FastAPI()<br/>Your existing app"]
        Routes["@app.get/post/put/delete<br/>Your API endpoints"]
    end
    
    subgraph "FastAPI-MCP Integration"
        MCPInstance["FastApiMCP(app)<br/>Instance creation"]
        Mount["mcp.mount()<br/>Mounts at /mcp"]
    end
    
    subgraph "Runtime"
        OpenAPISchema["OpenAPI Schema<br/>Auto-generated by FastAPI"]
        MCPTools["MCP Tools<br/>Converted from endpoints"]
        MCPServer["MCP Server<br/>Listening at /mcp"]
    end
    
    subgraph "External Clients"
        LLM["Large Language Models<br/>Claude, GPT, etc."]
        MCPClient["MCP Clients<br/>Desktop apps, CLI"]
    end
    
    FastAPIApp -->|"has"| Routes
    Routes -->|"generates"| OpenAPISchema
    
    FastAPIApp -->|"passed to"| MCPInstance
    OpenAPISchema -->|"read by"| MCPInstance
    
    MCPInstance -->|"creates"| MCPTools
    MCPInstance -->|"initializes"| MCPServer
    
    Mount -->|"registers at /mcp"| FastAPIApp
    
    MCPServer -->|"serves"| MCPTools
    
    LLM -->|"HTTP POST"| MCPServer
    MCPClient -->|"HTTP or SSE"| MCPServer
    
    MCPServer -->|"executes via ASGI"| Routes
```

**What happens at each step:**

1. **`FastApiMCP(app)`** - The `FastApiMCP` class introspects your FastAPI application's routes via its OpenAPI schema
2. **Conversion** - Each endpoint is converted to an MCP tool with its parameters, request body schema, and documentation preserved
3. **`mcp.mount()`** - The MCP server is mounted at `/mcp` (default) on your FastAPI app using HTTP transport
4. **Runtime** - MCP clients can now call your FastAPI endpoints as tools through the MCP protocol
5. **Execution** - Tool calls are translated back to FastAPI endpoint invocations using ASGI transport (no HTTP overhead)

**Sources:** [README.md:65-82](), [fastapi_mcp/server.py]()

---

## Accessing Your MCP Server

After running `mcp.mount()`, your MCP server becomes immediately available at the following endpoint:

| Protocol | Endpoint | Use Case |
|----------|----------|----------|
| HTTP (Streamable) | `http://your-server:port/mcp` | Modern MCP clients, LLMs (recommended) |
| SSE (Legacy) | `http://your-server:port/sse` | Backward compatibility |

By default, the HTTP transport is used, which provides:
- Stateful session management
- Efficient streaming capabilities
- Modern MCP protocol compliance

**Sources:** [README.md:81]()

---

## Verification

To verify your installation and basic setup:

### 1. Create a test file

Create a file named `test_mcp.py`:

```python
from fastapi import FastAPI
from fastapi_mcp import FastApiMCP

app = FastAPI()

@app.get("/hello")
async def hello():
    """Say hello"""
    return {"message": "Hello from MCP!"}

mcp = FastApiMCP(app)
mcp.mount()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

### 2. Run the server

```bash
python test_mcp.py
```

Or with `uvicorn` directly:

```bash
uvicorn test_mcp:app --reload
```

### 3. Test the MCP endpoint

The MCP server exposes several protocol operations. You can verify it's working by sending an initialization request:

```bash
curl -X POST http://localhost:8000/mcp \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "id": 1,
    "method": "initialize",
    "params": {
      "protocolVersion": "2024-11-05",
      "capabilities": {},
      "clientInfo": {"name": "test", "version": "1.0.0"}
    }
  }'
```

A successful response confirms that:
- `FastApiMCP` successfully initialized
- Your FastAPI routes were converted to MCP tools
- The MCP server is listening and responding to protocol messages

**Sources:** [README.md:65-82](), [examples/shared/apps/items.py:1-26]()

---

## Complete Example Flow

Here's a diagram showing the complete flow from installation to making your first tool call:

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Env as Python Environment
    participant App as FastAPI App
    participant MCP as FastApiMCP
    participant Client as MCP Client

    Dev->>Env: uv add fastapi-mcp
    Env-->>Dev: Package installed
    
    Dev->>App: Create FastAPI app<br/>with routes
    App-->>Dev: app = FastAPI()
    
    Dev->>MCP: mcp = FastApiMCP(app)
    MCP->>App: Read OpenAPI schema
    App-->>MCP: Schema with endpoints
    MCP->>MCP: Convert endpoints to MCP tools
    
    Dev->>MCP: mcp.mount()
    MCP->>App: Register /mcp endpoint
    App-->>MCP: Mounted successfully
    
    Dev->>App: uvicorn.run(app)
    App-->>Dev: Server running on port 8000
    
    Client->>MCP: POST /mcp<br/>{"method": "list_tools"}
    MCP-->>Client: Available tools list
    
    Client->>MCP: POST /mcp<br/>{"method": "call_tool", "params": {...}}
    MCP->>App: Execute FastAPI endpoint<br/>via ASGI
    App-->>MCP: Endpoint response
    MCP-->>Client: Tool execution result
```

**Sources:** [README.md:51-82]()

---

## What Gets Created

When you instantiate `FastApiMCP` and call `mount()`, the following components are created:

### Core Objects

```mermaid
graph LR
    FastAPIApp["FastAPI instance<br/>Your app"]
    
    FastApiMCPInstance["FastApiMCP instance<br/>Main integration class"]
    
    ToolsList["List[Tool]<br/>MCP tool definitions"]
    
    OperationMap["Operation Map<br/>operation_id → endpoint"]
    
    MCPServerInstance["mcp.server.lowlevel.Server<br/>Protocol handler"]
    
    SessionManager["FastApiHttpSessionManager<br/>HTTP transport"]
    
    FastAPIApp -->|"passed to"| FastApiMCPInstance
    
    FastApiMCPInstance -->|"creates"| ToolsList
    FastApiMCPInstance -->|"builds"| OperationMap
    FastApiMCPInstance -->|"initializes"| MCPServerInstance
    FastApiMCPInstance -->|"configures"| SessionManager
    
    SessionManager -->|"mounts on"| FastAPIApp
```

Each FastAPI endpoint becomes an MCP tool with:
- **Name**: Derived from `operation_id` (e.g., `list_items`, `create_item`)
- **Description**: Taken from the endpoint's docstring
- **Input Schema**: Generated from path parameters, query parameters, and request body model
- **Response Schema**: Optionally included for documentation

**Sources:** [fastapi_mcp/server.py](), [fastapi_mcp/openapi/convert.py]()

---

## Next Steps

Now that you have a basic MCP server running, explore these topics:

| Topic | Page | Description |
|-------|------|-------------|
| Architecture | [Core Architecture](#2) | Understand how FastAPI-MCP works internally |
| Configuration | [Configuration](#3) | Filter endpoints, configure auth, customize responses |
| Authentication | [Authentication Configuration](#3.3) | Secure your MCP endpoints with OAuth, JWT, or custom auth |
| Deployment | [Deployment Patterns](#4) | Production deployment strategies |
| Advanced Examples | [Examples](#7) | Real-world usage patterns and code samples |

**Sources:** [README.md:83-98]()

---

## Troubleshooting Common Issues

### Import Error

If you see `ModuleNotFoundError: No module named 'fastapi_mcp'`:
- Ensure the package is installed: `uv add fastapi-mcp` or `pip install fastapi-mcp`
- Verify you're in the correct virtual environment
- Check Python version: `python --version` (must be ≥3.10)

### No Tools Generated

If your MCP server initializes but `list_tools` returns an empty array:
- Verify your FastAPI endpoints have `operation_id` set (e.g., `operation_id="list_items"`)
- Check that your endpoints are registered before calling `FastApiMCP(app)`
- For dynamic route registration, see [Dynamic Route Registration](#4.3)

### Port Already in Use

If you see `OSError: [Errno 48] Address already in use`:
- Another process is using port 8000
- Either stop the other process or use a different port: `uvicorn app:app --port 8001`

**Sources:** [README.md:100-118]()

---

# Page: Core Architecture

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

# Page: FastApiMCP Class

# FastApiMCP Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastapi_mcp/__init__.py](fastapi_mcp/__init__.py)
- [fastapi_mcp/server.py](fastapi_mcp/server.py)
- [fastapi_mcp/transport/http.py](fastapi_mcp/transport/http.py)
- [tests/test_basic_functionality.py](tests/test_basic_functionality.py)
- [tests/test_configuration.py](tests/test_configuration.py)

</details>



The `FastApiMCP` class (defined in [fastapi_mcp/server.py:22]()) is the primary interface for converting FastAPI applications into Model Context Protocol (MCP) servers. This class handles initialization, configuration, transport mounting, and tool execution.

Related documentation:
- For transport layer details: see page 2.3
- For OpenAPI-to-MCP conversion: see page 2.2  
- For configuration options: see page 3
- For authentication setup: see page 3.3

## Overview

The `FastApiMCP` class orchestrates the transformation of a FastAPI application into an MCP server by:
1. Extracting the OpenAPI schema from FastAPI routes via `get_openapi()`
2. Converting OpenAPI operations to MCP tools via `convert_openapi_to_mcp_tools()`
3. Creating an `mcp.server.lowlevel.server.Server` instance with tool handlers
4. Providing `mount_http()` and `mount_sse()` methods to expose MCP endpoints
5. Executing tool calls by making HTTP requests to FastAPI endpoints via `httpx.AsyncClient` with `ASGITransport`

**FastApiMCP Class Structure and Key Components**

```mermaid
graph TB
    FastApiMCP["FastApiMCP<br/>(server.py:22)"]
    
    subgraph "Core Methods"
        init["__init__()<br/>(lines 27-124)"]
        setup["setup_server()<br/>(lines 126-186)"]
        mount_http["mount_http()<br/>(lines 312-366)"]
        mount_sse["mount_sse()<br/>(lines 368-424)"]
        execute["_execute_api_tool()<br/>(lines 484-570)"]
        filter["_filter_tools()<br/>(lines 594-656)"]
        request_method["_request()<br/>(lines 572-592)"]
    end
    
    subgraph "Instance Variables"
        fastapi_attr["self.fastapi: FastAPI"]
        server_attr["self.server: Server"]
        tools_attr["self.tools: List[types.Tool]"]
        operation_map["self.operation_map:<br/>Dict[str, Dict[str, Any]]"]
        http_client["self._http_client:<br/>httpx.AsyncClient"]
    end
    
    subgraph "External Dependencies"
        FastAPI_class["fastapi.FastAPI"]
        Server_class["mcp.server.lowlevel.server.Server"]
        convert_func["convert_openapi_to_mcp_tools<br/>(openapi/convert.py)"]
        HTTPSessionMgr["FastApiHttpSessionManager<br/>(transport/http.py)"]
        SSETransport["FastApiSseTransport<br/>(transport/sse.py)"]
        ASGITransport["httpx.ASGITransport"]
    end
    
    FastAPI_class --> init
    init --> setup
    init --> http_client
    setup --> convert_func
    setup --> Server_class
    setup --> server_attr
    setup --> tools_attr
    setup --> operation_map
    mount_http --> HTTPSessionMgr
    mount_sse --> SSETransport
    execute --> http_client
    execute --> operation_map
    execute --> request_method
    filter --> tools_attr
    http_client --> ASGITransport
```

Sources: [fastapi_mcp/server.py:22-656]()
</thinking>

## Instance Variables

The `FastApiMCP` class maintains several key instance variables:

| Variable | Type | Description |
|----------|------|-------------|
| `self.fastapi` | `FastAPI` | Reference to the original FastAPI application |
| `self.server` | `Server` | The MCP server instance from `mcp.server.lowlevel` |
| `self.tools` | `List[types.Tool]` | List of MCP tools generated from FastAPI endpoints |
| `self.operation_map` | `Dict[str, Dict[str, Any]]` | Mapping from operation IDs to HTTP method/path/parameters |
| `self._http_client` | `httpx.AsyncClient` | HTTP client with `ASGITransport` for internal API calls |
| `self._base_url` | `str` | Base URL for HTTP client (default: `"http://apiserver"`) |
| `self._forward_headers` | `Set[str]` | Lowercase set of header names to forward from MCP requests |
| `self._http_transport` | `FastApiHttpSessionManager \| None` | Reference to HTTP transport for cleanup |

Sources: [fastapi_mcp/server.py:95-122]()

## Initialization and Configuration

The `FastApiMCP.__init__()` method ([lines 27-124]()) accepts configuration parameters for customizing server behavior, endpoint filtering, response schemas, and authentication.

### Constructor Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `fastapi` | `FastAPI` | Required | The FastAPI application to convert |
| `name` | `Optional[str]` | `app.title` or `"FastAPI MCP"` | MCP server name (stored in `self.name`) |
| `description` | `Optional[str]` | `app.description` | MCP server description |
| `describe_all_responses` | `bool` | `False` | Include all response schemas (2xx, 4xx, 5xx) in tool descriptions |
| `describe_full_response_schema` | `bool` | `False` | Include full JSON schema for responses in tool descriptions |
| `http_client` | `Optional[httpx.AsyncClient]` | Auto-created with `ASGITransport` | Custom HTTP client for internal FastAPI calls |
| `include_operations` | `Optional[List[str]]` | `None` | Whitelist of operation IDs to expose (mutually exclusive with `exclude_operations`) |
| `exclude_operations` | `Optional[List[str]]` | `None` | Blacklist of operation IDs to exclude |
| `include_tags` | `Optional[List[str]]` | `None` | Whitelist of OpenAPI tags to include (mutually exclusive with `exclude_tags`) |
| `exclude_tags` | `Optional[List[str]]` | `None` | Blacklist of OpenAPI tags to exclude |
| `auth_config` | `Optional[AuthConfig]` | `None` | Authentication configuration (see `types.py:172-367`) |
| `headers` | `List[str]` | `["authorization"]` | HTTP header names to forward from MCP requests to FastAPI endpoints |

### Initialization Flow

```mermaid
flowchart TD
    START["__init__()<br/>(server.py:27)"] --> VALIDATE_OPS{"Validate:<br/>include_operations and<br/>exclude_operations?"}
    VALIDATE_OPS -->|"Both set"| ERROR1["Raise ValueError"]
    VALIDATE_OPS -->|"OK"| VALIDATE_TAGS{"Validate:<br/>include_tags and<br/>exclude_tags?"}
    VALIDATE_TAGS -->|"Both set"| ERROR2["Raise ValueError"]
    VALIDATE_TAGS -->|"OK"| STORE["Store config in instance variables:<br/>self._describe_all_responses<br/>self._include_operations, etc."]
    
    STORE --> AUTH_VALIDATE{"auth_config<br/>provided?"}
    AUTH_VALIDATE -->|"Yes"| AUTH_MODEL["Validate with<br/>AuthConfig.model_validate()"]
    AUTH_VALIDATE -->|"No"| HTTP_CLIENT_CHECK
    AUTH_MODEL --> HTTP_CLIENT_CHECK{"http_client<br/>provided?"}
    
    HTTP_CLIENT_CHECK -->|"No"| CREATE_CLIENT["Create httpx.AsyncClient:<br/>- transport=ASGITransport(app=fastapi)<br/>- base_url='http://apiserver'<br/>- timeout=10.0"]
    HTTP_CLIENT_CHECK -->|"Yes"| STORE_CLIENT["Store provided client"]
    CREATE_CLIENT --> STORE_CLIENT
    
    STORE_CLIENT --> HEADERS["Convert headers list to<br/>lowercase set:<br/>self._forward_headers"]
    HEADERS --> SETUP["Call self.setup_server()"]
    SETUP --> DONE["Initialization complete"]
```

**Key Implementation Details:**

- **ASGI Transport**: When no custom `http_client` is provided, the constructor creates an `httpx.AsyncClient` with `httpx.ASGITransport(app=self.fastapi, raise_app_exceptions=False)`. This allows internal HTTP requests to be made directly to the FastAPI app without network overhead.

- **Header Forwarding**: The `headers` parameter is converted to lowercase and stored in `self._forward_headers` for case-insensitive matching during tool execution.

- **Validation**: The constructor enforces mutual exclusivity between `include_operations`/`exclude_operations` and `include_tags`/`exclude_tags` at lines 89-93.

Sources: [fastapi_mcp/server.py:27-124]()

## Server Setup and Tool Generation

The `setup_server()` method ([lines 126-186]()) orchestrates the conversion from FastAPI routes to MCP tools and registers handlers with the MCP server.

### Setup Process

```mermaid
sequenceDiagram
    participant caller as "Caller<br/>(typically __init__)"
    participant setup_server as "setup_server()<br/>(server.py:126)"
    participant get_openapi as "get_openapi()<br/>(fastapi.openapi.utils)"
    participant convert as "convert_openapi_to_mcp_tools<br/>(openapi/convert.py)"
    participant filter_tools as "_filter_tools()<br/>(server.py:594)"
    participant Server as "Server<br/>(mcp.server.lowlevel)"
    
    caller->>setup_server: Call setup_server()
    setup_server->>get_openapi: Extract OpenAPI schema<br/>from self.fastapi.routes
    get_openapi-->>setup_server: openapi_schema: Dict[str, Any]
    
    setup_server->>convert: convert_openapi_to_mcp_tools(<br/>openapi_schema,<br/>describe_all_responses,<br/>describe_full_response_schema)
    convert-->>setup_server: (all_tools: List[types.Tool],<br/>operation_map: Dict[str, Dict])
    
    Note over setup_server: Store operation_map<br/>in self.operation_map
    
    setup_server->>filter_tools: _filter_tools(all_tools, openapi_schema)
    filter_tools-->>setup_server: filtered_tools: List[types.Tool]
    
    Note over setup_server: Store filtered_tools<br/>in self.tools
    
    setup_server->>Server: Create Server(self.name, self.description)
    Server-->>setup_server: mcp_server instance
    
    setup_server->>Server: Register @mcp_server.list_tools() handler<br/>returns self.tools
    setup_server->>Server: Register @mcp_server.call_tool() handler<br/>calls self._execute_api_tool()
    
    Note over setup_server: Store mcp_server<br/>in self.server
    
    setup_server-->>caller: Setup complete
```

### Operation Map Structure

The `self.operation_map` dictionary maps operation IDs (tool names) to their HTTP request metadata:

```python
{
    "get_item": {
        "path": "/items/{item_id}",
        "method": "get",
        "parameters": [
            {"name": "item_id", "in": "path", ...},
            {"name": "limit", "in": "query", ...},
            ...
        ]
    },
    ...
}
```

This mapping is used by `_execute_api_tool()` to construct HTTP requests during tool execution.

### MCP Server Handlers

Two handlers are registered with the MCP server:

1. **`handle_list_tools()`** (lines 146-148): Returns `self.tools` when MCP clients request available tools
2. **`handle_call_tool()`** (lines 150-184): Extracts `HTTPRequestInfo` from the MCP request context and calls `self._execute_api_tool()`

Sources: [fastapi_mcp/server.py:126-186]()

## Transport Mounting

The `FastApiMCP` class provides three methods for mounting MCP endpoints onto FastAPI applications or routers. All mounting methods support authentication dependencies when `auth_config` is provided.

### Mounting Methods Overview

| Method | Transport | Endpoints Created | Status |
|--------|-----------|-------------------|--------|
| `mount_http()` | HTTP (streamable) | Single endpoint at `mount_path` | Recommended |
| `mount_sse()` | Server-Sent Events | Two endpoints: `mount_path` and `mount_path/messages/` | Legacy support |
| `mount()` | SSE (hardcoded) | Delegates to `mount_sse()` | Deprecated |

### mount_http() - HTTP Transport

**Method Signature**: `mount_http(router: Optional[FastAPI \| APIRouter] = None, mount_path: str = "/mcp")`

**Implementation** ([lines 312-366]()):

```mermaid
flowchart TD
    START["mount_http(router, mount_path)"] --> NORMALIZE["Normalize mount_path:<br/>- Add leading '/'<br/>- Remove trailing '/'"]
    NORMALIZE --> ROUTER_CHECK{"router<br/>provided?"}
    ROUTER_CHECK -->|"No"| DEFAULT_ROUTER["router = self.fastapi"]
    ROUTER_CHECK -->|"Yes"| VALIDATE
    DEFAULT_ROUTER --> VALIDATE["Assert router is<br/>FastAPI or APIRouter"]
    
    VALIDATE --> CREATE_TRANSPORT["Create FastApiHttpSessionManager:<br/>http_transport = FastApiHttpSessionManager(<br/>  mcp_server=self.server)"]
    CREATE_TRANSPORT --> GET_DEPS{"self._auth_config<br/>exists?"}
    GET_DEPS -->|"Yes"| EXTRACT_DEPS["dependencies = <br/>self._auth_config.dependencies"]
    GET_DEPS -->|"No"| NO_DEPS["dependencies = None"]
    EXTRACT_DEPS --> REGISTER
    NO_DEPS --> REGISTER["_register_mcp_endpoints_http(<br/>  router, http_transport,<br/>  mount_path, dependencies)"]
    
    REGISTER --> SETUP_AUTH["self._setup_auth()"]
    SETUP_AUTH --> STORE_REF["self._http_transport = http_transport"]
    STORE_REF --> API_ROUTER_HACK{"router is<br/>APIRouter?"}
    API_ROUTER_HACK -->|"Yes"| REINCLUDE["self.fastapi.include_router(router)<br/>[HACK to refresh routes]"]
    API_ROUTER_HACK -->|"No"| LOG
    REINCLUDE --> LOG["Log: 'MCP HTTP server listening at {mount_path}'"]
    LOG --> DONE["Mount complete"]
```

The HTTP transport creates a single endpoint at `mount_path` that handles:
- **GET**: Initialize new session or get session info
- **POST**: Send messages within a session
- **DELETE**: Close a session

**Endpoint Registration** (via `_register_mcp_http_endpoint` at lines 231-246):
```python
@router.api_route(
    mount_path,
    methods=["GET", "POST", "DELETE"],
    include_in_schema=False,
    operation_id="mcp_http",
    dependencies=dependencies,  # From auth_config
)
async def handle_mcp_streamable_http(request: Request):
    return await transport.handle_fastapi_request(request)
```

### mount_sse() - SSE Transport

**Method Signature**: `mount_sse(router: Optional[FastAPI \| APIRouter] = None, mount_path: str = "/sse")`

**Implementation** ([lines 368-424]()):

```mermaid
flowchart TD
    START["mount_sse(router, mount_path)"] --> NORMALIZE["Normalize mount_path:<br/>- Add leading '/'<br/>- Remove trailing '/'"]
    NORMALIZE --> ROUTER_CHECK{"router<br/>provided?"}
    ROUTER_CHECK -->|"No"| DEFAULT_ROUTER["router = self.fastapi"]
    ROUTER_CHECK -->|"Yes"| VALIDATE
    DEFAULT_ROUTER --> VALIDATE["Assert router is<br/>FastAPI or APIRouter"]
    
    VALIDATE --> BUILD_PATHS{"router is<br/>FastAPI?"}
    BUILD_PATHS -->|"Yes"| BASE_PATH_FASTAPI["base_path = mount_path"]
    BUILD_PATHS -->|"No (APIRouter)"| BASE_PATH_ROUTER["base_path = router.prefix + mount_path"]
    BASE_PATH_FASTAPI --> MESSAGES_PATH
    BASE_PATH_ROUTER --> MESSAGES_PATH["messages_path = base_path + '/messages/'"]
    
    MESSAGES_PATH --> CREATE_TRANSPORT["Create FastApiSseTransport:<br/>sse_transport = FastApiSseTransport(<br/>  messages_path)"]
    CREATE_TRANSPORT --> GET_DEPS{"self._auth_config<br/>exists?"}
    GET_DEPS -->|"Yes"| EXTRACT_DEPS["dependencies = <br/>self._auth_config.dependencies"]
    GET_DEPS -->|"No"| NO_DEPS["dependencies = None"]
    
    EXTRACT_DEPS --> REGISTER
    NO_DEPS --> REGISTER["_register_mcp_endpoints_sse(<br/>  router, sse_transport,<br/>  mount_path, dependencies)"]
    
    REGISTER --> SETUP_AUTH["self._setup_auth()"]
    SETUP_AUTH --> API_ROUTER_HACK{"router is<br/>APIRouter?"}
    API_ROUTER_HACK -->|"Yes"| REINCLUDE["self.fastapi.include_router(router)"]
    API_ROUTER_HACK -->|"No"| LOG
    REINCLUDE --> LOG["Log: 'MCP SSE server listening at {mount_path}'"]
    LOG --> DONE["Mount complete"]
```

The SSE transport creates two endpoints:

1. **Connection endpoint** at `mount_path` (via `_register_mcp_connection_endpoint_sse` at lines 188-203):
   ```python
   @router.get(mount_path, include_in_schema=False, operation_id="mcp_connection", dependencies=dependencies)
   async def handle_mcp_connection(request: Request):
       async with transport.connect_sse(request.scope, request.receive, request._send) as (reader, writer):
           await self.server.run(reader, writer, ...)
   ```

2. **Messages endpoint** at `mount_path/messages/` (via `_register_mcp_messages_endpoint_sse` at lines 205-219):
   ```python
   @router.post(f"{mount_path}/messages/", include_in_schema=False, operation_id="mcp_messages", dependencies=dependencies)
   async def handle_post_message(request: Request):
       return await transport.handle_fastapi_post_message(request)
   ```

### mount() - Deprecated Method

**Method Signature**: `mount(router: Optional[FastAPI \| APIRouter] = None, mount_path: str = "/mcp", transport: Literal["sse"] = "sse")`

**Implementation** ([lines 426-482]()): Issues a `DeprecationWarning` and delegates to `mount_sse()`. This method will be removed in a future version.

### Authentication Integration

When `self._auth_config` is provided, all mounted endpoints automatically receive authentication dependencies via the `dependencies` parameter. The `_setup_auth()` method ([lines 301-310]()) configures OAuth proxies and metadata endpoints based on the MCP specification version.

Sources: [fastapi_mcp/server.py:188-482]()

## Tool Execution Pipeline

The `_execute_api_tool()` method ([lines 484-570]()) converts MCP tool calls into HTTP requests to the original FastAPI application and returns the results as MCP content.

### Execution Flow

```mermaid
flowchart TD
    START["handle_call_tool()<br/>(server.py:150)"] --> EXTRACT_CONTEXT["Extract HTTPRequestInfo<br/>from mcp_server.request_context"]
    EXTRACT_CONTEXT --> CALL_EXECUTE["Call _execute_api_tool(<br/>  client=self._http_client,<br/>  tool_name=name,<br/>  arguments=arguments,<br/>  operation_map=self.operation_map,<br/>  http_request_info=http_request_info)"]
    
    CALL_EXECUTE --> LOOKUP{"tool_name in<br/>operation_map?"}
    LOOKUP -->|"No"| ERROR_UNKNOWN["Raise Exception:<br/>'Unknown tool: {tool_name}'"]
    LOOKUP -->|"Yes"| GET_OP["operation = operation_map[tool_name]<br/>Extract: path, method, parameters"]
    
    GET_OP --> COPY_ARGS["arguments = arguments.copy()"]
    COPY_ARGS --> PROCESS_PATH["Process path parameters:<br/>For each param with in='path':<br/>  Replace {param_name} in path<br/>  Remove from arguments"]
    
    PROCESS_PATH --> PROCESS_QUERY["Process query parameters:<br/>For each param with in='query':<br/>  Add to query dict<br/>  Remove from arguments"]
    
    PROCESS_QUERY --> PROCESS_HEADERS["Process header parameters:<br/>For each param with in='header':<br/>  Add to headers dict<br/>  Remove from arguments"]
    
    PROCESS_HEADERS --> FORWARD_HEADERS{"http_request_info<br/>provided?"}
    FORWARD_HEADERS -->|"Yes"| CHECK_ALLOWED["For each header in http_request_info:<br/>If header.lower() in self._forward_headers:<br/>  Add to headers dict"]
    FORWARD_HEADERS -->|"No"| SET_BODY
    CHECK_ALLOWED --> SET_BODY["body = arguments (remaining args)"]
    
    SET_BODY --> LOG["Log debug: 'Making {method} request to {path}'"]
    LOG --> CALL_REQUEST["Call self._request(<br/>  client, method, path,<br/>  query, headers, body)"]
    
    CALL_REQUEST --> PROCESS_RESPONSE["Try response.json()"]
    PROCESS_RESPONSE -->|"Success"| FORMAT_JSON["result_text = json.dumps(result,<br/>  indent=2, ensure_ascii=False)"]
    PROCESS_RESPONSE -->|"JSONDecodeError"| FORMAT_TEXT["result_text = response.text<br/>or response.content"]
    
    FORMAT_JSON --> CHECK_STATUS{"response.status_code<br/>>= 400?"}
    FORMAT_TEXT --> CHECK_STATUS
    CHECK_STATUS -->|"Yes"| ERROR_HTTP["Raise Exception with<br/>status code and response.text"]
    CHECK_STATUS -->|"No"| RETURN_SUCCESS["Return [types.TextContent(<br/>  type='text', text=result_text)]"]
    
    ERROR_HTTP --> CATCH["Catch exception in handle_call_tool"]
    ERROR_UNKNOWN --> CATCH
    CATCH --> LOG_ERROR["Log exception"]
    LOG_ERROR --> RERAISE["Re-raise exception"]
```

### Parameter Processing

The method processes parameters in this order:

1. **Path parameters** (lines 510-515):
   ```python
   for param in parameters:
       if param.get("in") == "path" and param.get("name") in arguments:
           param_name = param.get("name")
           path = path.replace(f"{{{param_name}}}", str(arguments.pop(param_name)))
   ```

2. **Query parameters** (lines 517-523):
   ```python
   query = {}
   for param in parameters:
       if param.get("in") == "query" and param.get("name") in arguments:
           param_name = param.get("name")
           query[param_name] = arguments.pop(param_name)
   ```

3. **Header parameters** (lines 525-531):
   ```python
   headers = {}
   for param in parameters:
       if param.get("in") == "header" and param.get("name") in arguments:
           param_name = param.get("name")
           headers[param_name] = arguments.pop(param_name)
   ```

4. **Header forwarding** (lines 533-538):
   ```python
   if http_request_info and http_request_info.headers:
       for name, value in http_request_info.headers.items():
           if name.lower() in self._forward_headers:  # Case-insensitive check
               headers[name] = value
   ```

5. **Body** (line 540): Remaining arguments become the request body

### HTTP Request Execution

The `_request()` method ([lines 572-592]()) dispatches to the appropriate HTTP method:

```python
if method.lower() == "get":
    return await client.get(path, params=query, headers=headers)
elif method.lower() == "post":
    return await client.post(path, params=query, headers=headers, json=body)
# ... similar for put, delete, patch
```

Since `self._http_client` uses `httpx.ASGITransport`, these requests are made directly to the FastAPI application without network overhead.

### Response Handling

The method attempts to parse responses as JSON (lines 547-554), falling back to text/bytes if parsing fails. Status codes >= 400 raise an exception (lines 558-560), which is caught and re-raised by the `handle_call_tool()` handler.

Sources: [fastapi_mcp/server.py:150-184](), [fastapi_mcp/server.py:484-592]()

## Tool Filtering

The `_filter_tools()` method ([lines 594-656]()) applies include/exclude filters based on operation IDs and OpenAPI tags, allowing selective exposure of FastAPI endpoints as MCP tools.

### Filtering Logic

```mermaid
flowchart TD
    START["_filter_tools(tools, openapi_schema)"] --> CHECK_FILTERS{"Any filters configured?<br/>(include_operations, exclude_operations,<br/>include_tags, exclude_tags)"}
    CHECK_FILTERS -->|"No filters"| RETURN_ALL["Return tools unchanged"]
    CHECK_FILTERS -->|"Has filters"| BUILD_TAG_MAP["Build operations_by_tag:<br/>Dict[str, List[str]]<br/>from openapi_schema['paths']"]
    
    BUILD_TAG_MAP --> INIT_SET["operations_to_include = set()"]
    INIT_SET --> INCLUDE_OPS_CHECK{"self._include_operations<br/>is not None?"}
    
    INCLUDE_OPS_CHECK -->|"Yes"| ADD_INCLUDE_OPS["operations_to_include.update(<br/>  self._include_operations)"]
    INCLUDE_OPS_CHECK -->|"No"| EXCLUDE_OPS_CHECK{"self._exclude_operations<br/>is not None?"}
    
    EXCLUDE_OPS_CHECK -->|"Yes"| CALC_EXCLUDE_OPS["all_operations = {tool.name for tool in tools}<br/>operations_to_include.update(<br/>  all_operations - set(self._exclude_operations))"]
    EXCLUDE_OPS_CHECK -->|"No"| INCLUDE_TAGS_CHECK
    
    ADD_INCLUDE_OPS --> INCLUDE_TAGS_CHECK{"self._include_tags<br/>is not None?"}
    CALC_EXCLUDE_OPS --> INCLUDE_TAGS_CHECK
    
    INCLUDE_TAGS_CHECK -->|"Yes"| ADD_TAG_OPS["For each tag in self._include_tags:<br/>  operations_to_include.update(<br/>    operations_by_tag.get(tag, []))"]
    INCLUDE_TAGS_CHECK -->|"No"| EXCLUDE_TAGS_CHECK{"self._exclude_tags<br/>is not None?"}
    
    ADD_TAG_OPS --> FILTER_TOOLS
    EXCLUDE_TAGS_CHECK -->|"Yes"| CALC_EXCLUDE_TAGS["excluded_operations = set()<br/>For each tag in self._exclude_tags:<br/>  excluded_operations.update(<br/>    operations_by_tag.get(tag, []))<br/><br/>all_operations = {tool.name for tool in tools}<br/>operations_to_include.update(<br/>  all_operations - excluded_operations)"]
    EXCLUDE_TAGS_CHECK -->|"No"| FILTER_TOOLS
    
    CALC_EXCLUDE_TAGS --> FILTER_TOOLS["filtered_tools = [tool for tool in tools<br/>  if tool.name in operations_to_include]"]
    
    FILTER_TOOLS --> UPDATE_MAP{"filtered_tools<br/>not empty?"}
    UPDATE_MAP -->|"Yes"| SYNC_MAP["filtered_operation_ids = {tool.name for tool in filtered_tools}<br/>self.operation_map = {<br/>  op_id: details<br/>  for op_id, details in self.operation_map.items()<br/>  if op_id in filtered_operation_ids<br/>}"]
    UPDATE_MAP -->|"No"| RETURN_FILTERED
    SYNC_MAP --> RETURN_FILTERED["Return filtered_tools"]
```

### Filtering Combinations

The filtering system supports flexible combinations:

| Configuration | Behavior |
|--------------|----------|
| `include_operations` only | Only listed operation IDs are included |
| `exclude_operations` only | All operations except listed ones are included |
| `include_tags` only | Only operations with listed tags are included |
| `exclude_tags` only | All operations except those with listed tags are included |
| `include_operations` + `include_tags` | Union of both sets (OR logic) |
| `exclude_operations` + `exclude_tags` | Intersection of exclusions (AND logic) |

### Tag-to-Operation Mapping

The method builds an `operations_by_tag` dictionary by iterating through `openapi_schema["paths"]` (lines 614-627):

```python
for path, path_item in openapi_schema.get("paths", {}).items():
    for method, operation in path_item.items():
        if method not in ["get", "post", "put", "delete", "patch"]:
            continue
        operation_id = operation.get("operationId")
        if not operation_id:
            continue
        tags = operation.get("tags", [])
        for tag in tags:
            if tag not in operations_by_tag:
                operations_by_tag[tag] = []
            operations_by_tag[tag].append(operation_id)
```

### Operation Map Synchronization

When filtering results in a non-empty tool list, the method updates `self.operation_map` to remove entries for filtered-out operations (lines 650-654). This ensures consistency between `self.tools` and `self.operation_map`.

Sources: [fastapi_mcp/server.py:594-656]()

## Authentication Integration

Authentication setup is handled through the `AuthConfig` type and integrated during transport mounting. The `_setup_auth()` method configures OAuth proxies and metadata endpoints based on the specified MCP version.

**Authentication Setup Flow**

```mermaid
graph TB
    AUTH_CONFIG["AuthConfig provided"] --> VERSION_CHECK{"version == '2025-03-26'?"}
    VERSION_CHECK -->|No| ERROR["Raise ValueError"]
    VERSION_CHECK -->|Yes| CUSTOM_META{"custom_oauth_metadata?"}
    
    CUSTOM_META -->|Yes| SETUP_CUSTOM["setup_oauth_custom_metadata()"]
    CUSTOM_META -->|No| PROXIES{"setup_proxies?"}
    
    PROXIES -->|Yes| METADATA_PROXY["setup_oauth_metadata_proxy()"]
    METADATA_PROXY --> AUTH_PROXY["setup_oauth_authorize_proxy()"]
    AUTH_PROXY --> FAKE_REG{"setup_fake_dynamic_registration?"}
    FAKE_REG -->|Yes| SETUP_FAKE["setup_oauth_fake_dynamic_register_endpoint()"]
    
    PROXIES -->|No| SKIP["Skip proxy setup"]
    FAKE_REG -->|No| COMPLETE["Authentication setup complete"]
    SETUP_FAKE --> COMPLETE
    SETUP_CUSTOM --> COMPLETE
    SKIP --> COMPLETE
```

The authentication dependencies from `AuthConfig.dependencies` are automatically applied to the mounted MCP endpoints, ensuring that authentication is required for MCP client access.

Sources: [fastapi_mcp/server.py:257-310](), [fastapi_mcp/types.py:172-367]()

---

# Page: OpenAPI to MCP Conversion

# OpenAPI to MCP Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coveragerc](.coveragerc)
- [examples/shared/__init__.py](examples/shared/__init__.py)
- [fastapi_mcp/openapi/convert.py](fastapi_mcp/openapi/convert.py)
- [fastapi_mcp/openapi/utils.py](fastapi_mcp/openapi/utils.py)
- [fastapi_mcp/server.py](fastapi_mcp/server.py)
- [fastapi_mcp/transport/http.py](fastapi_mcp/transport/http.py)
- [pytest.ini](pytest.ini)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_openapi_conversion.py](tests/test_openapi_conversion.py)

</details>



This document explains how FastAPI-MCP converts OpenAPI schemas to Model Context Protocol (MCP) tools. The conversion process is a key component that enables FastAPI endpoints to be exposed as tools to MCP clients like Large Language Models (LLMs) without requiring any modifications to the original API code.

For information about the central FastApiMCP class that manages this conversion process, see [FastApiMCP Class](#2.1). For details about filtering which endpoints are converted to tools, see [Endpoint Filtering](#3.1).

## Conversion Process Overview

The OpenAPI to MCP conversion is the bridge that transforms standard FastAPI endpoint definitions into tools that can be understood and utilized by MCP clients.

```mermaid
flowchart TD
    A["FastAPI App"] --> B["OpenAPI Schema"]
    B --> C["convert_openapi_to_mcp_tools()"]
    
    subgraph "Schema Resolution"
        D["Resolve $refs"]
        E["Clean schemas"]
        F["Process parameters"]
        G["Generate examples"]
    end
    
    C --> D
    D --> E
    E --> F
    F --> G
    
    G --> H["MCP Tools"]
    G --> I["Operation Map"]
    
    H --> J["Tool Filtering"]
    I --> K["API Execution"]
```

Sources: [fastapi_mcp/server.py:81-96](), [fastapi_mcp/openapi/utils.py:19-101]()

The conversion process starts when the `FastApiMCP` class extracts the OpenAPI schema from a FastAPI application and passes it to the `convert_openapi_to_mcp_tools` function. This function processes the schema, resolving references, cleaning up the schema for display, processing parameters, and generating examples to create a list of MCP tools and an operation map that maps tool names to their API details.

## Schema Structure Mapping

The conversion maps OpenAPI components to MCP tool properties:

```mermaid
classDiagram
    class "OpenAPI Operation" {
        +operationId: string
        +description: string
        +parameters: array
        +requestBody: object
        +responses: object
        +tags: array
    }
    
    class "MCP Tool" {
        +name: string
        +description: string
        +inputSchema: object
        +returns: string
    }
    
    class "Operation Map Entry" {
        +path: string
        +method: string
        +parameters: array
    }
    
    "OpenAPI Operation" --> "MCP Tool" : converted to
    "OpenAPI Operation" --> "Operation Map Entry" : mapped to
    
    note for "MCP Tool" "inputSchema combines\nparameters and requestBody"
    note for "Operation Map Entry" "Used for API execution\nwhen tool is called"
```

Sources: [fastapi_mcp/server.py:92-96](), [tests/test_openapi_conversion.py:13-61]()

## Schema Resolution

When processing OpenAPI schemas, FastAPI-MCP needs to resolve references and clean up schemas to make them usable for MCP tools.

### Reference Resolution

The `resolve_schema_references` function recursively resolves `$ref` pointers in OpenAPI schemas:

```mermaid
flowchart TD
    A["Schema with $refs"] --> B["resolve_schema_references()"]
    B --> C{"Contains $ref?"}
    C -->|Yes| D["Extract reference path"]
    D --> E["Look up in reference schema"]
    E --> F["Replace with resolved schema"]
    F --> G["Process nested properties"]
    C -->|No| G
    G --> H["Process arrays and objects"]
    H --> I["Fully Resolved Schema"]
```

Sources: [fastapi_mcp/openapi/utils.py:19-58]()

The function handles references in the standard OpenAPI format (`#/components/schemas/ModelName`), replacing them with the actual schema definitions.

### Schema Cleaning

For better readability in tool descriptions, the `clean_schema_for_display` function removes internal fields that are not helpful for LLMs:

```mermaid
flowchart TD
    A["Raw Schema"] --> B["clean_schema_for_display()"]
    B --> C["Remove internal fields"]
    C --> D["Process nested properties"]
    D --> E["Process array items"]
    E --> F["Cleaned Schema"]
    
    subgraph "Fields Removed"
        R1["allOf, anyOf, oneOf"]
        R2["nullable, discriminator"]
        R3["readOnly, writeOnly"]
        R4["xml, externalDocs"]
    end
```

Sources: [fastapi_mcp/openapi/utils.py:60-101]()

## Parameter Handling

FastAPI-MCP needs to process different types of parameters from OpenAPI schemas and convert them to the correct format for MCP tool input schemas.

```mermaid
flowchart TD
    A["OpenAPI Parameters"] --> B{"Parameter Type"}
    
    B -->|"Path"| C["Add to URL Template"]
    B -->|"Query"| D["Add to Query Parameters"]
    B -->|"Header"| E["Add to Headers"]
    
    F["RequestBody"] --> G["Extract JSON Schema"]
    
    C --> H["MCP Tool inputSchema"]
    D --> H
    E --> H
    G --> H
```

Sources: [fastapi_mcp/server.py:199-254](), [tests/test_openapi_conversion.py:161-232]()

During tool execution, the `_execute_api_tool` method applies these parameters appropriately:
- Path parameters are substituted directly into the URL
- Query parameters are added as URL parameters
- Header parameters are added to the request headers
- Body parameters become the request body

## Example Generation

To help LLMs understand API responses, FastAPI-MCP can generate example responses from JSON schemas:

```mermaid
flowchart TD
    A["JSON Schema"] --> B["generate_example_from_schema()"]
    
    B --> C{"Schema Type"}
    
    C -->|"object"| D["Create Empty Object"]
    D --> E["Process Each Property"]
    E --> F["Recursively Generate Examples"]
    
    C -->|"array"| G["Create Empty Array"]
    G --> H["Generate Example Item"]
    H --> I["Add to Array"]
    
    C -->|"string"| J["Check Format"]
    J -->|"date-time"| K["2023-01-01T00:00:00Z"]
    J -->|"email"| L["user@example.com"]
    J -->|"uri"| M["https://example.com"]
    J -->|"other"| N["Use title or 'string'"]
    
    C -->|"number"| O["1.0"]
    C -->|"integer"| P["1"]
    C -->|"boolean"| Q["true"]
    C -->|"null"| R["null"]
```

Sources: [fastapi_mcp/openapi/utils.py:103-164](), [tests/test_openapi_conversion.py:123-159]()

The example generator handles different schema types, creating appropriate example values based on the schema definition.

## Response Schema Configuration

FastAPI-MCP provides two configuration options for controlling how response schemas are described in tool descriptions:

1. **`describe_all_responses`**: When set to `True`, descriptions include schemas for all possible response status codes (200, 400, 404, etc.). When `False`, only the successful (200) response schema is described.

2. **`describe_full_response_schema`**: When set to `True`, the full JSON schema for responses is included in the tool description. When `False`, a simplified description is provided.

```mermaid
flowchart TD
    A["convert_openapi_to_mcp_tools()"] --> B{"describe_all_responses?"}
    
    B -->|"True"| C["Include All Status Codes"]
    B -->|"False"| D["Include Only 200 Response"]
    
    C --> E{"describe_full_response_schema?"}
    D --> E
    
    E -->|"True"| F["Include Full JSON Schema"]
    E -->|"False"| G["Include Simplified Schema"]
    
    F --> H["Complete Tool Description"]
    G --> H
```

Sources: [fastapi_mcp/server.py:92-96](), [tests/test_openapi_conversion.py:63-121]()

These options allow you to control the verbosity of tool descriptions, trading off between completeness and conciseness.

## Tool Filtering Process

After conversion, tools can be filtered based on operation IDs and tags to control which FastAPI endpoints are exposed as MCP tools:

```mermaid
flowchart TD
    A["All MCP Tools"] --> B["_filter_tools()"]
    
    B --> C{"Any Filtering Options?"}
    C -->|"No"| D["Return All Tools"]
    
    C -->|"Yes"| E{"Filtering Type"}
    
    E -->|"include_operations"| F["Include Only Listed Operations"]
    E -->|"exclude_operations"| G["Exclude Listed Operations"]
    E -->|"include_tags"| H["Include Operations with Listed Tags"]
    E -->|"exclude_tags"| I["Exclude Operations with Listed Tags"]
    
    F --> J["Filtered Tools List"]
    G --> J
    H --> J
    I --> J
    
    J --> K["Update Operation Map"]
```

Sources: [fastapi_mcp/server.py:308-370](), [tests/test_openapi_conversion.py:13-61]()

For more details on filtering options, see [Endpoint Filtering](#3.1).

## Key Data Structures

### Operation Map

The operation map is a critical data structure that links MCP tool names to the details needed to execute API calls:

| Field | Type | Description |
|-------|------|-------------|
| `path` | string | The endpoint path with parameter placeholders |
| `method` | string | HTTP method (get, post, put, delete, patch) |
| `parameters` | array | List of parameter definitions from OpenAPI |

The operation map is used by the `_execute_api_tool` method to construct and execute HTTP requests when a tool is called.

Sources: [fastapi_mcp/server.py:199-254]()

### MCP Tool Structure

The MCP tools generated by the conversion process follow the Model Context Protocol specification:

| Field | Type | Description |
|-------|------|-------------|
| `name` | string | The operation ID from OpenAPI |
| `description` | string | Combined endpoint description and schema details |
| `inputSchema` | object | JSON Schema for the tool's input parameters |
| `returns` | string | Description of the return value |

Sources: [tests/test_openapi_conversion.py:31-36](), [tests/test_openapi_conversion.py:56-60]()

## Example Conversion

Here's an example of how a FastAPI endpoint is converted to an MCP tool:

```mermaid
flowchart TB
    subgraph "FastAPI Endpoint"
        FA["@app.get('/items/{item_id}', 
                   operation_id='get_item',
                   tags=['items'])"]
        FP["def get_item(item_id: int, 
                       q: Optional[str] = None):
                return {'item_id': item_id, 
                        'q': q}"]
    end
    
    subgraph "OpenAPI Operation"
        OO["operationId: 'get_item'
            tags: ['items']
            parameters:
              - name: 'item_id'
                in: 'path'
                required: true
                schema: {type: 'integer'}
              - name: 'q'
                in: 'query'
                required: false
                schema: {type: 'string'}
            responses:
              200:
                content:
                  application/json:
                    schema: {properties: {...}}"]
    end
    
    subgraph "MCP Tool"
        MT["name: 'get_item'
            description: 'Get an item by ID...'
            inputSchema:
              type: 'object'
              properties:
                item_id: {type: 'integer'...}
                q: {type: 'string'...}
              required: ['item_id']"]
    end
    
    subgraph "Operation Map Entry"
        OM["'get_item': {
              path: '/items/{item_id}',
              method: 'get',
              parameters: [...]
            }"]
    end
    
    FA --> OO
    FP --> OO
    OO --> MT
    OO --> OM
```

Sources: [tests/test_openapi_conversion.py:13-36]()

This example shows how the FastAPI endpoint definition is transformed into an OpenAPI operation, which is then converted to an MCP tool and an operation map entry.

---

# Page: Transport Layer Architecture

# Transport Layer Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [fastapi_mcp/server.py](fastapi_mcp/server.py)
- [fastapi_mcp/transport/http.py](fastapi_mcp/transport/http.py)
- [fastapi_mcp/transport/sse.py](fastapi_mcp/transport/sse.py)

</details>



## Purpose and Scope

This document describes the transport layer architecture of fastapi-mcp, which provides the communication bridge between MCP clients (LLMs, desktop applications) and the underlying MCP protocol implementation. The transport layer is responsible for:

- Handling incoming HTTP/SSE requests from MCP clients
- Managing stateful sessions between clients and the MCP server
- Converting between FastAPI's request/response model and MCP's message-based protocol
- Delegating protocol-level operations to the `mcp.server.lowlevel.Server`

This document focuses on the **architectural design** and **implementation details** of the transport layer components. For information about:
- How to configure and mount transports in your application, see [HTTP Transport](#5.1) and [SSE Transport](#5.2)
- How MCP protocol messages are executed as tool calls, see [Tool Execution Flow](#2.4)
- How clients interact with the transport layer, see [Client Protocol Details](#6.1)

---

## Transport Layer Overview

The fastapi-mcp transport layer implements two communication protocols specified by the Model Context Protocol (MCP):

1. **HTTP Transport (Recommended)** - Modern streamable HTTP with stateful session management
2. **SSE Transport (Legacy)** - Server-Sent Events with separate POST endpoint for client messages

Both transports share the same underlying architecture: they act as adapters that convert between FastAPI's ASGI interface and the MCP protocol's message-based interface. The key difference lies in how they handle bidirectional communication and session state.

```mermaid
graph TB
    subgraph "External Clients"
        HTTPClient["HTTP Client<br/>(Modern/Recommended)"]
        SSEClient["SSE Client<br/>(Legacy Support)"]
    end
    
    subgraph "fastapi_mcp.transport"
        HTTPTransport["FastApiHttpSessionManager<br/>fastapi_mcp/transport/http.py"]
        SSETransport["FastApiSseTransport<br/>fastapi_mcp/transport/sse.py"]
        
        subgraph "Session Management"
            HTTPSession["StreamableHTTPSessionManager<br/>(from mcp.server)"]
            SSESession["MemoryObjectSendStream<br/>(from anyio)"]
        end
    end
    
    subgraph "MCP Protocol Layer"
        MCPServer["mcp.server.lowlevel.Server"]
    end
    
    subgraph "FastAPI Application"
        Router["FastAPI/APIRouter"]
    end
    
    HTTPClient -->|"GET/POST/DELETE /mcp"| HTTPTransport
    SSEClient -->|"GET /sse"| SSETransport
    SSEClient -->|"POST /sse/messages"| SSETransport
    
    HTTPTransport -->|"manages"| HTTPSession
    SSETransport -->|"manages"| SSESession
    
    HTTPSession -->|"delegates protocol"| MCPServer
    SSESession -->|"delegates protocol"| MCPServer
    
    HTTPTransport -->|"mounted via mount_http()"| Router
    SSETransport -->|"mounted via mount_sse()"| Router
```

**Sources:** [fastapi_mcp/transport/http.py:1-137](), [fastapi_mcp/transport/sse.py:1-113](), [fastapi_mcp/server.py:312-424]()

---

## HTTP Transport Architecture

### Core Components

The HTTP transport is implemented by the `FastApiHttpSessionManager` class, which wraps the MCP SDK's `StreamableHTTPSessionManager`. This design provides a FastAPI-native interface while leveraging the battle-tested session management from the official MCP implementation.

```mermaid
graph TB
    Request["FastAPI Request"]
    
    subgraph "FastApiHttpSessionManager"
        HandleRequest["handle_fastapi_request()"]
        EnsureStarted["_ensure_session_manager_started()"]
        StartupLock["_startup_lock<br/>(asyncio.Lock)"]
        
        subgraph "State Management"
            ManagerStarted["_manager_started<br/>(bool)"]
            ManagerTask["_manager_task<br/>(asyncio.Task)"]
            SessionManager["_session_manager<br/>(StreamableHTTPSessionManager)"]
        end
    end
    
    subgraph "MCP SDK Components"
        StreamableManager["StreamableHTTPSessionManager"]
        EventStore["EventStore<br/>(optional)"]
        MCPServer["mcp.server.lowlevel.Server"]
    end
    
    Response["FastAPI Response"]
    
    Request -->|"incoming request"| HandleRequest
    HandleRequest -->|"ensure initialized"| EnsureStarted
    EnsureStarted -->|"acquire"| StartupLock
    EnsureStarted -->|"check"| ManagerStarted
    EnsureStarted -->|"create"| SessionManager
    EnsureStarted -->|"spawn"| ManagerTask
    SessionManager -.->|"wraps"| StreamableManager
    StreamableManager -->|"uses"| EventStore
    StreamableManager -->|"delegates to"| MCPServer
    HandleRequest -->|"delegate to"| SessionManager
    HandleRequest -->|"convert ASGI response"| Response
```

**Sources:** [fastapi_mcp/transport/http.py:12-137]()

### Lazy Initialization Pattern

The HTTP transport uses lazy initialization to defer starting the session manager until the first request arrives. This is implemented through the `_ensure_session_manager_started()` method with double-checked locking:

| Component | Type | Purpose |
|-----------|------|---------|
| `_manager_started` | `bool` | Flag indicating if session manager is running |
| `_startup_lock` | `asyncio.Lock` | Prevents race conditions during initialization |
| `_session_manager` | `StreamableHTTPSessionManager` | The actual MCP session manager instance |
| `_manager_task` | `asyncio.Task` | Background task keeping session manager alive |

The initialization flow [fastapi_mcp/transport/http.py:33-78]():

1. Check `_manager_started` flag (fast path, no lock)
2. Acquire `_startup_lock` for exclusive initialization
3. Double-check `_manager_started` after acquiring lock
4. Create `StreamableHTTPSessionManager` instance
5. Spawn background task to run the session manager
6. Set `_manager_started = True`
7. Brief sleep to allow initialization to complete

**Sources:** [fastapi_mcp/transport/http.py:33-78]()

### Request Handling Flow

The HTTP transport handles three HTTP methods (GET, POST, DELETE) at a single endpoint, typically `/mcp`. The request processing involves converting between FastAPI's ASGI interface and the MCP protocol:

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Endpoint as "/mcp endpoint"
    participant Manager as "FastApiHttpSessionManager"
    participant Session as "StreamableHTTPSessionManager"
    participant MCP as "mcp.server.lowlevel.Server"
    
    Client->>Endpoint: "GET/POST/DELETE /mcp"
    Endpoint->>Manager: "handle_fastapi_request(request)"
    Manager->>Manager: "_ensure_session_manager_started()"
    
    Note over Manager: "Lazy init if needed"
    
    Manager->>Manager: "Prepare send_callback<br/>to capture response"
    Manager->>Session: "handle_request(scope, receive, send_callback)"
    Session->>MCP: "Process MCP protocol messages"
    MCP-->>Session: "MCP response"
    Session->>Manager: "send_callback(http.response.start)"
    Session->>Manager: "send_callback(http.response.body)"
    Manager->>Manager: "Accumulate response data"
    Manager->>Endpoint: "Return FastAPI Response"
    Endpoint->>Client: "HTTP Response"
```

**Sources:** [fastapi_mcp/transport/http.py:80-126]()

### ASGI Response Conversion

A critical aspect of the HTTP transport is converting between ASGI's event-based response model and FastAPI's single-response model. This is handled by the `send_callback` closure in `handle_fastapi_request()`:

The callback [fastapi_mcp/transport/http.py:101-109]() captures:
- `http.response.start` event → extracts status code and headers
- `http.response.body` event → accumulates response body bytes

These are then converted into a FastAPI `Response` object [fastapi_mcp/transport/http.py:116-122]() with proper status code, headers, and body.

**Sources:** [fastapi_mcp/transport/http.py:80-126]()

---

## SSE Transport Architecture

### Core Components

The SSE transport extends the MCP SDK's `SseServerTransport` class and provides a FastAPI-native implementation that avoids the issues of mounting nested ASGI applications.

```mermaid
graph TB
    subgraph "Client Communication"
        GetSSE["GET /sse<br/>(establish connection)"]
        PostMsg["POST /sse/messages/<br/>(send messages)"]
    end
    
    subgraph "FastApiSseTransport"
        ConnectSSE["connect_sse()<br/>(inherited)"]
        HandlePost["handle_fastapi_post_message()"]
        SendSafely["_send_message_safely()"]
        
        subgraph "Session Storage"
            ReadStreamWriters["_read_stream_writers<br/>Dict[UUID, MemoryObjectSendStream]"]
        end
    end
    
    subgraph "Message Processing"
        BackgroundTasks["BackgroundTasks<br/>(FastAPI)"]
        SessionMessage["SessionMessage<br/>(with request context)"]
    end
    
    subgraph "MCP Protocol"
        MCPServer["mcp.server.lowlevel.Server"]
    end
    
    GetSSE -->|"async with"| ConnectSSE
    ConnectSSE -->|"creates stream"| ReadStreamWriters
    ConnectSSE -->|"run protocol"| MCPServer
    
    PostMsg -->|"process"| HandlePost
    HandlePost -->|"lookup session"| ReadStreamWriters
    HandlePost -->|"parse JSONRPCMessage"| SessionMessage
    HandlePost -->|"schedule"| BackgroundTasks
    BackgroundTasks -->|"execute"| SendSafely
    SendSafely -->|"write to stream"| ReadStreamWriters
```

**Sources:** [fastapi_mcp/transport/sse.py:1-113]()

### Session Management

Unlike HTTP transport's managed sessions, SSE transport uses a simpler UUID-based session lookup mechanism:

| Component | Type | Purpose |
|-----------|------|---------|
| `_read_stream_writers` | `Dict[UUID, MemoryObjectSendStream]` | Maps session IDs to message streams |
| Session ID | `UUID` | Unique identifier passed as query parameter |
| `MemoryObjectSendStream` | anyio stream | Bidirectional message channel |

The SSE connection flow [fastapi_mcp/transport/sse.py:17-113]():

1. Client initiates GET `/sse` with optional `session_id` query parameter
2. `connect_sse()` creates or retrieves a `MemoryObjectSendStream`
3. Session ID is stored in `_read_stream_writers` dictionary
4. MCP server runs with the reader/writer pair
5. Client sends messages via POST `/sse/messages/?session_id=<uuid>`
6. Messages are validated and sent to the appropriate stream

**Sources:** [fastapi_mcp/transport/sse.py:17-113](), [fastapi_mcp/server.py:188-229]()

### FastAPI-Native POST Handling

The SSE transport reimplements the MCP SDK's POST message handling to be more FastAPI-native. This avoids issues with nested ASGI applications and framework-specific request handling:

```mermaid
sequenceDiagram
    participant Client as "SSE Client"
    participant POST as "POST /sse/messages/"
    participant Transport as "FastApiSseTransport"
    participant Tasks as "BackgroundTasks"
    participant Stream as "MemoryObjectSendStream"
    participant MCP as "MCP Server"
    
    Client->>POST: "POST with session_id<br/>+ JSONRPCMessage body"
    POST->>Transport: "handle_fastapi_post_message(request)"
    Transport->>Transport: "Extract session_id<br/>from query params"
    Transport->>Transport: "Parse UUID"
    Transport->>Transport: "Lookup session in<br/>_read_stream_writers"
    
    alt "Session Found"
        Transport->>Transport: "Parse JSONRPCMessage<br/>from request body"
        Transport->>Transport: "Create SessionMessage<br/>with request context"
        Transport->>Tasks: "Schedule _send_message_safely"
        Transport->>POST: "Return 202 Accepted"
        POST->>Client: "HTTP 202"
        
        Note over Tasks: "Background execution"
        Tasks->>Stream: "send(SessionMessage)"
        Stream->>MCP: "Process message"
    else "Validation Error"
        Transport->>Tasks: "Schedule error message"
        Transport->>POST: "Return 400 Bad Request"
    else "Session Not Found"
        Transport->>POST: "Raise HTTPException 404"
    end
```

**Sources:** [fastapi_mcp/transport/sse.py:18-85]()

### Request Context Preservation

A key feature of the SSE transport's FastAPI-native implementation is proper request context preservation. When processing POST messages, the transport creates a `SessionMessage` with `ServerMessageMetadata` that includes the original FastAPI `Request` object [fastapi_mcp/transport/sse.py:77-78]():

```python
metadata = ServerMessageMetadata(request_context=request)
session_message = SessionMessage(message, metadata=metadata)
```

This allows the MCP server to extract HTTP request information (headers, cookies, etc.) for authentication and request forwarding, as used in the tool execution flow [fastapi_mcp/server.py:154-176]().

**Sources:** [fastapi_mcp/transport/sse.py:76-85](), [fastapi_mcp/server.py:154-176]()

---

## Transport Mounting in FastApiMCP

### Mounting Methods

The `FastApiMCP` class provides two public methods for mounting transports:

| Method | Endpoint Pattern | Transport Type | Default Path |
|--------|-----------------|----------------|--------------|
| `mount_http()` | Single endpoint (GET/POST/DELETE) | HTTP Streamable | `/mcp` |
| `mount_sse()` | Two endpoints (GET + POST) | Server-Sent Events | `/sse` |

Both methods support mounting to:
- The main `FastAPI` application instance
- Any `APIRouter` (with special handling for route registration)

**Sources:** [fastapi_mcp/server.py:312-424]()

### HTTP Transport Mounting

The `mount_http()` method [fastapi_mcp/server.py:312-366]() performs the following steps:

```mermaid
graph TD
    Start["mount_http(router, mount_path)"]
    Normalize["Normalize mount_path<br/>(add leading /, remove trailing /)"]
    Router["Resolve router<br/>(default to self.fastapi)"]
    Create["Create FastApiHttpSessionManager<br/>with self.server"]
    Extract["Extract dependencies<br/>from self._auth_config"]
    Register["Register /mcp endpoint<br/>(GET, POST, DELETE methods)"]
    Auth["Setup auth<br/>(_setup_auth())"]
    Store["Store transport reference<br/>in self._http_transport"]
    Reinclude{"Is router<br/>an APIRouter?"}
    Include["Re-include router<br/>in self.fastapi"]
    Log["Log mount path"]
    
    Start --> Normalize
    Normalize --> Router
    Router --> Create
    Create --> Extract
    Extract --> Register
    Register --> Auth
    Auth --> Store
    Store --> Reinclude
    Reinclude -->|"Yes"| Include
    Reinclude -->|"No"| Log
    Include --> Log
```

The actual endpoint registration [fastapi_mcp/server.py:231-255]() creates a route handler that delegates to `FastApiHttpSessionManager.handle_fastapi_request()`.

**Sources:** [fastapi_mcp/server.py:231-255](), [fastapi_mcp/server.py:312-366]()

### SSE Transport Mounting

The `mount_sse()` method [fastapi_mcp/server.py:368-424]() follows a similar pattern but registers two endpoints:

1. **Connection Endpoint** (`GET /sse`) [fastapi_mcp/server.py:188-203]()
   - Handles SSE connection establishment
   - Creates async context with `transport.connect_sse()`
   - Runs MCP server with reader/writer pair

2. **Messages Endpoint** (`POST /sse/messages/`) [fastapi_mcp/server.py:205-219]()
   - Accepts client messages with `session_id` query parameter
   - Delegates to `transport.handle_fastapi_post_message()`

A critical detail is path construction for the messages endpoint [fastapi_mcp/server.py:407-408]():
```python
base_path = mount_path if isinstance(router, FastAPI) else router.prefix + mount_path
messages_path = f"{base_path}/messages/"
```

This ensures the SSE transport receives the correct full path for message validation.

**Sources:** [fastapi_mcp/server.py:188-229](), [fastapi_mcp/server.py:368-424]()

### APIRouter Re-inclusion Hack

Both mounting methods include a workaround for FastAPI's route discovery mechanism [fastapi_mcp/server.py:358-364]() and [fastapi_mcp/server.py:416-422]():

```python
if isinstance(router, APIRouter):
    self.fastapi.include_router(router)
```

This is necessary because FastAPI only discovers routes when an APIRouter is included. Since the mounting methods dynamically add routes to an existing router, they must re-include it to trigger route discovery. This assumes the router is a sub-router of `self.fastapi`, which may not always hold true (see TODO comments in code).

**Sources:** [fastapi_mcp/server.py:358-364](), [fastapi_mcp/server.py:416-422]()

---

## Authentication Integration

### Transport-Level Dependencies

Both transport mounting methods support FastAPI dependencies for authentication through the `AuthConfig` object [fastapi_mcp/server.py:352-353](), [fastapi_mcp/server.py:411-412]():

```python
dependencies = self._auth_config.dependencies if self._auth_config else None
```

These dependencies are passed to the route registration methods and attached to each endpoint using FastAPI's standard `dependencies` parameter [fastapi_mcp/server.py:238-243]():

```python
@router.api_route(
    mount_path,
    methods=["GET", "POST", "DELETE"],
    include_in_schema=False,
    operation_id="mcp_http",
    dependencies=dependencies,  # FastAPI will execute these before handler
)
```

This ensures authentication occurs before any transport-level processing, allowing unauthorized requests to be rejected early.

**Sources:** [fastapi_mcp/server.py:231-255](), [fastapi_mcp/server.py:312-366]()

### Auth Setup Process

After mounting endpoints, both methods call `_setup_auth()` [fastapi_mcp/server.py:301-310]() which:
1. Checks the MCP spec version from `AuthConfig`
2. Delegates to version-specific setup (currently only `2025-03-26` supported)
3. Sets up OAuth proxy endpoints if configured

The auth setup is separate from transport mounting to allow for flexible authentication schemes that may need to register additional routes.

**Sources:** [fastapi_mcp/server.py:257-310](), [fastapi_mcp/server.py:355-356](), [fastapi_mcp/server.py:414]()

---

## Comparison: HTTP vs SSE Transport

### Architectural Differences

| Aspect | HTTP Transport | SSE Transport |
|--------|---------------|---------------|
| **Base Class** | Custom wrapper around `StreamableHTTPSessionManager` | Extends `SseServerTransport` |
| **Endpoints** | Single endpoint for all operations | Two endpoints (connection + messages) |
| **HTTP Methods** | GET, POST, DELETE on `/mcp` | GET on `/sse`, POST on `/sse/messages/` |
| **Session Management** | Managed by `StreamableHTTPSessionManager` | Manual UUID-based lookup |
| **Bidirectional Communication** | Built into HTTP protocol | GET for server→client, POST for client→server |
| **Background Tasks** | Single background task for session manager | Per-message background tasks |
| **Initialization** | Lazy with double-checked locking | Immediate on connection |
| **State Cleanup** | Requires explicit `shutdown()` call | Automatic on connection close |

**Sources:** [fastapi_mcp/transport/http.py:12-137](), [fastapi_mcp/transport/sse.py:17-113]()

### Performance Characteristics

**HTTP Transport:**
- Single TCP connection for bidirectional communication
- Efficient for high-frequency message exchange
- Lower overhead per message
- Supports connection pooling
- Session state managed in memory with optional `EventStore`

**SSE Transport:**
- Persistent connection for server→client (GET)
- Separate HTTP requests for client→server (POST)
- Higher latency for request-response patterns
- Background task overhead for each POST
- Session state in Python dictionaries

**Sources:** [fastapi_mcp/transport/http.py:1-137](), [fastapi_mcp/transport/sse.py:1-113](), [CHANGELOG.md:8-20]()

### When to Use Each

| Use Case | Recommended Transport | Reason |
|----------|----------------------|---------|
| New deployments | HTTP | Modern standard, better performance |
| LLM integrations (Claude, GPT) | HTTP | Recommended by MCP specification |
| Legacy MCP clients | SSE | Backward compatibility |
| High message throughput | HTTP | Lower per-message overhead |
| Simple polling patterns | SSE | Simpler client implementation |
| Production deployments | HTTP | Official MCP recommendation |

**Sources:** [CHANGELOG.md:8-20]()

---

## Transport Lifecycle Management

### Startup Sequence

```mermaid
sequenceDiagram
    participant Init as "FastApiMCP.__init__"
    participant Setup as "setup_server()"
    participant Mount as "mount_http() / mount_sse()"
    participant Transport as "Transport Instance"
    participant Manager as "Session Manager"
    
    Init->>Setup: "Create MCP server<br/>and operation map"
    Setup->>Init: "self.server created"
    
    Note over Init,Mount: "Application startup"
    
    Init->>Mount: "User calls mount method"
    Mount->>Transport: "Create transport instance"
    Transport->>Mount: "Transport created (inactive)"
    Mount->>Mount: "Register endpoints<br/>on router"
    Mount->>Mount: "Setup auth endpoints"
    
    Note over Mount,Manager: "First request arrives"
    
    Mount->>Transport: "Request triggers handler"
    Transport->>Manager: "Lazy init session manager"
    Manager->>Transport: "Manager running"
    Transport->>Transport: "Process request"
```

**Sources:** [fastapi_mcp/server.py:27-124](), [fastapi_mcp/server.py:312-424]()

### Shutdown Sequence

The HTTP transport provides an explicit `shutdown()` method [fastapi_mcp/transport/http.py:128-136]() to clean up resources:

1. Cancel the background session manager task
2. Wait for task cancellation to complete
3. Reset `_manager_started` flag

This should be called during application shutdown to ensure graceful cleanup. The SSE transport relies on context manager cleanup and doesn't require explicit shutdown.

**Sources:** [fastapi_mcp/transport/http.py:128-136]()

### State Management

**HTTP Transport State:**
- `_manager_started`: Boolean flag for initialization
- `_startup_lock`: Async lock for thread-safe initialization
- `_session_manager`: Reference to `StreamableHTTPSessionManager`
- `_manager_task`: Background task keeping session manager alive

**SSE Transport State:**
- `_read_stream_writers`: Dictionary mapping session UUIDs to streams
- Inherits state from `SseServerTransport` base class

Both transports maintain references in the `FastApiMCP` instance:
- `self._http_transport`: Stored for potential cleanup [fastapi_mcp/server.py:356]()
- SSE transport has no stored reference (not needed for cleanup)

**Sources:** [fastapi_mcp/transport/http.py:17-31](), [fastapi_mcp/transport/sse.py:1-17](), [fastapi_mcp/server.py:122](), [fastapi_mcp/server.py:356]()

---

# Page: Tool Execution Flow

# Tool Execution Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [fastapi_mcp/server.py](fastapi_mcp/server.py)
- [fastapi_mcp/transport/http.py](fastapi_mcp/transport/http.py)
- [fastapi_mcp/types.py](fastapi_mcp/types.py)
- [tests/test_mcp_complex_app.py](tests/test_mcp_complex_app.py)
- [tests/test_mcp_simple_app.py](tests/test_mcp_simple_app.py)
- [tests/test_types_validation.py](tests/test_types_validation.py)

</details>



## Purpose and Scope

This document describes the complete execution flow that occurs when an MCP client invokes a tool, from initial request reception through FastAPI endpoint execution and response formatting. This covers the internal mechanics of how tool calls are translated into FastAPI endpoint invocations via ASGI transport.

For information about how FastAPI endpoints are converted into MCP tools, see [OpenAPI to MCP Conversion](#2.2). For details about the transport layer that receives tool calls, see [Transport Layer Architecture](#2.3).

## Overview

When an MCP client invokes a tool, the request flows through several distinct phases before reaching the underlying FastAPI endpoint. The key insight of fastapi-mcp's design is that it uses `httpx.AsyncClient` with `ASGITransport` to make internal requests directly to the FastAPI application, preserving all FastAPI features (validation, dependencies, middleware) without requiring HTTP network calls.

The execution flow involves these components:
- **Transport Layer**: Receives and forwards MCP protocol messages
- **MCP Server**: Routes `call_tool` requests to the appropriate handler
- **Tool Handler**: Extracts context and prepares the API call
- **HTTP Client**: Executes the request via ASGI
- **FastAPI Application**: Processes the request using native FastAPI logic
- **Response Formatter**: Converts FastAPI responses to MCP content types

Sources: [fastapi_mcp/server.py:1-657](), [README.md:30-98]()

## High-Level Execution Flow

```mermaid
sequenceDiagram
    participant Client as "MCP Client/LLM"
    participant Transport as "Transport Layer<br/>(HTTP/SSE)"
    participant MCPServer as "mcp.server.lowlevel.Server"
    participant Handler as "handle_call_tool<br/>(FastApiMCP.server)"
    participant Execute as "_execute_api_tool<br/>(FastApiMCP)"
    participant HTTPClient as "httpx.AsyncClient<br/>(ASGITransport)"
    participant FastAPI as "FastAPI App<br/>(Endpoint Handler)"

    Client->>Transport: "call_tool request<br/>(name, arguments)"
    Transport->>MCPServer: "Forward MCP message<br/>with HTTP context"
    MCPServer->>Handler: "Invoke tool handler<br/>(name, arguments)"
    
    Note over Handler: "Extract HTTPRequestInfo<br/>from request_context"
    
    Handler->>Execute: "_execute_api_tool()<br/>(tool_name, arguments, http_request_info)"
    
    Note over Execute: "Lookup operation in<br/>operation_map"
    Note over Execute: "Build path, query,<br/>headers, body"
    
    Execute->>HTTPClient: "HTTP request<br/>(method, path, params)"
    HTTPClient->>FastAPI: "ASGI call<br/>(scope, receive, send)"
    
    Note over FastAPI: "Execute endpoint logic<br/>(validation, dependencies, handler)"
    
    FastAPI-->>HTTPClient: "ASGI response<br/>(status, headers, body)"
    HTTPClient-->>Execute: "httpx.Response"
    
    Note over Execute: "Format response as<br/>TextContent"
    
    Execute-->>Handler: "List[TextContent]"
    Handler-->>MCPServer: "Tool result"
    MCPServer-->>Transport: "MCP response"
    Transport-->>Client: "Tool execution result"
```

**Diagram: Complete Tool Execution Sequence**

This diagram shows the full request-response cycle from an MCP client calling a tool through to receiving the formatted result. Notice how `httpx.AsyncClient` uses `ASGITransport` to call the FastAPI app directly without HTTP network overhead.

Sources: [fastapi_mcp/server.py:150-184](), [fastapi_mcp/server.py:484-593]()

## Core Components and Their Roles

| Component | Class/Function | Primary Responsibility |
|-----------|---------------|------------------------|
| **Tool Handler** | `handle_call_tool` | Receives tool invocation from MCP server, extracts HTTP context |
| **Execution Engine** | `_execute_api_tool()` | Orchestrates the tool-to-endpoint translation and execution |
| **Operation Map** | `self.operation_map` | Maps tool names to endpoint metadata (path, method, parameters) |
| **HTTP Client** | `httpx.AsyncClient` | Executes internal requests via `ASGITransport` |
| **ASGI Transport** | `httpx.ASGITransport` | Provides direct communication with FastAPI app |
| **Request Builder** | `_request()` | Constructs and dispatches HTTP requests by method type |

Sources: [fastapi_mcp/server.py:95-124](), [fastapi_mcp/server.py:150-184](), [fastapi_mcp/server.py:484-593]()

## Phase 1: Request Reception and Context Extraction

When a tool call arrives at the MCP server, the `handle_call_tool` function is invoked. This handler is registered during server setup in `setup_server()` and is automatically called by the MCP protocol layer.

### Context Extraction

The handler extracts `HTTPRequestInfo` from the MCP server's request context. This context contains the original HTTP request that initiated the tool call, including headers, cookies, and query parameters that need to be forwarded to the FastAPI endpoint.

```mermaid
graph TB
    MCPRequest["MCP Request<br/>(name, arguments)"]
    Handler["handle_call_tool<br/>[server.py:150-184]"]
    Context["mcp_server.request_context"]
    HTTPInfo["HTTPRequestInfo<br/>(method, path, headers, cookies)"]
    Execute["_execute_api_tool<br/>[server.py:484-593]"]
    
    MCPRequest -->|"Received by"| Handler
    Handler -->|"Accesses"| Context
    Context -->|"Extracts"| HTTPInfo
    Handler -->|"Calls with"| Execute
    HTTPInfo -->|"Passed as parameter"| Execute
```

**Diagram: Context Extraction Process**

The extraction happens at [fastapi_mcp/server.py:155-176]() where the handler attempts to access `mcp_server.request_context` and extract the original HTTP request object. If the context is unavailable, `http_request_info` will be `None`, and only the tool arguments will be forwarded.

Sources: [fastapi_mcp/server.py:150-184](), [fastapi_mcp/types.py:22-28]()

## Phase 2: Operation Lookup and Request Preparation

The `_execute_api_tool()` method receives the tool name, arguments, and optional HTTP request info. It uses the `operation_map` to find the corresponding FastAPI endpoint.

### Operation Map Structure

The `operation_map` is a dictionary created during OpenAPI-to-MCP conversion. Each entry contains:

```python
{
    "tool_name": {
        "path": "/items/{item_id}",
        "method": "get",
        "parameters": [
            {"in": "path", "name": "item_id", "schema": {...}},
            {"in": "query", "name": "include_details", "schema": {...}}
        ]
    }
}
```

### Request Construction

The method processes the operation metadata to construct the HTTP request:

1. **Path Parameters**: Replace placeholders in the path template ([server.py:510-515]())
2. **Query Parameters**: Extract query arguments ([server.py:517-523]())
3. **Header Parameters**: Extract header arguments ([server.py:525-531]())
4. **Header Forwarding**: Add allowed headers from `http_request_info` ([server.py:533-538]())
5. **Request Body**: Remaining arguments become the JSON body ([server.py:540]())

```mermaid
graph LR
    Arguments["Tool Arguments<br/>{item_id: 1, include_details: true}"]
    OpMap["operation_map<br/>[get_item]"]
    PathParams["Path Parameters<br/>{item_id: 1}"]
    QueryParams["Query Parameters<br/>{include_details: true}"]
    Headers["Headers<br/>{Authorization: Bearer...}"]
    Body["Request Body<br/>(JSON)"]
    
    Arguments -->|"Split by 'in' field"| PathParams
    Arguments -->|"Split by 'in' field"| QueryParams
    OpMap -->|"Provides parameter<br/>definitions"| PathParams
    OpMap -->|"Provides parameter<br/>definitions"| QueryParams
    
    subgraph "HTTP Request Components"
        PathParams
        QueryParams
        Headers
        Body
    end
```

**Diagram: Request Parameter Extraction and Classification**

Sources: [fastapi_mcp/server.py:510-540]()

## Phase 3: ASGI-Based Execution

The constructed request is executed using `httpx.AsyncClient` with `ASGITransport`. This is the key architectural decision that enables efficient, in-process communication with the FastAPI application.

### HTTP Client Configuration

The HTTP client is configured during `FastApiMCP.__init__()`:

```python
self._http_client = http_client or httpx.AsyncClient(
    transport=httpx.ASGITransport(app=self.fastapi, raise_app_exceptions=False),
    base_url=self._base_url,
    timeout=10.0,
)
```

**Location**: [fastapi_mcp/server.py:115-119]()

### Method Dispatch

The `_request()` method dispatches to the appropriate HTTP method handler:

| HTTP Method | httpx Method | Body Support |
|-------------|--------------|--------------|
| GET | `client.get()` | No |
| POST | `client.post()` | Yes (JSON) |
| PUT | `client.put()` | Yes (JSON) |
| DELETE | `client.delete()` | No |
| PATCH | `client.patch()` | Yes (JSON) |

**Location**: [fastapi_mcp/server.py:572-592]()

```mermaid
graph TB
    Execute["_execute_api_tool"]
    Request["_request(client, method, path, query, headers, body)"]
    GetHandler["client.get(path, params, headers)"]
    PostHandler["client.post(path, params, headers, json)"]
    OtherHandlers["client.put() / delete() / patch()"]
    ASGITransport["ASGITransport<br/>(app=self.fastapi)"]
    FastAPIApp["FastAPI Application<br/>(Endpoint Handler)"]
    
    Execute -->|"Calls"| Request
    Request -->|"method == 'get'"| GetHandler
    Request -->|"method == 'post'"| PostHandler
    Request -->|"method in [put, delete, patch]"| OtherHandlers
    
    GetHandler -->|"Uses"| ASGITransport
    PostHandler -->|"Uses"| ASGITransport
    OtherHandlers -->|"Uses"| ASGITransport
    
    ASGITransport -->|"ASGI protocol<br/>(scope, receive, send)"| FastAPIApp
```

**Diagram: HTTP Method Dispatch and ASGI Communication**

Sources: [fastapi_mcp/server.py:572-592](), [fastapi_mcp/server.py:115-119]()

## Phase 4: FastAPI Endpoint Execution

When the ASGI transport calls the FastAPI application, the request flows through FastAPI's normal execution pipeline:

1. **Route Matching**: FastAPI matches the path to the registered endpoint
2. **Dependency Injection**: Dependencies (including authentication) are executed
3. **Request Validation**: Pydantic validates the request parameters and body
4. **Handler Execution**: The endpoint handler function runs
5. **Response Validation**: Pydantic validates the response model
6. **Response Serialization**: The response is serialized to JSON

This means that all FastAPI features work exactly as they would with a normal HTTP request, including:
- Authentication via `Depends()`
- Request validation and type conversion
- Response models and serialization
- Exception handlers and middleware
- OpenAPI documentation generation

Sources: [README.md:89-97](), [fastapi_mcp/server.py:115-119]()

## Phase 5: Response Formatting

After receiving the response from `httpx.AsyncClient`, the `_execute_api_tool()` method formats it as MCP content.

### Response Processing

```mermaid
graph TB
    Response["httpx.Response<br/>(status_code, text, json)"]
    CheckStatus{"status_code<br/>400-599?"}
    FormatJSON["Format as JSON<br/>(json.dumps with indent)"]
    FormatText["Use response.text"]
    CheckError{"Raise exception?"}
    TextContent["types.TextContent<br/>(type='text', text=...)"]
    Return["Return List[TextContent]"]
    
    Response --> CheckStatus
    CheckStatus -->|"Yes"| CheckError
    CheckStatus -->|"No"| FormatJSON
    FormatJSON --> TextContent
    FormatText --> TextContent
    CheckError -->|"Yes"| Exception["Raise Exception<br/>(Error calling tool)"]
    TextContent --> Return
```

**Diagram: Response Formatting Logic**

The response formatting occurs at [fastapi_mcp/server.py:546-566]():

1. **JSON Parsing**: Attempt to parse response as JSON
2. **Pretty Formatting**: Format JSON with indentation for readability
3. **Fallback**: If JSON parsing fails, use raw text
4. **Error Handling**: Raise exception for 4xx/5xx status codes
5. **Content Creation**: Wrap in `types.TextContent`

Sources: [fastapi_mcp/server.py:546-566]()

## Header Forwarding Mechanism

The header forwarding system allows authentication and other context to flow from the original MCP request through to the FastAPI endpoint.

### Configuration

The `headers` parameter in `FastApiMCP.__init__()` specifies which headers to forward:

```python
FastApiMCP(
    app,
    headers=["authorization"]  # Default
)
```

**Location**: [fastapi_mcp/server.py:78-86]()

### Forwarding Logic

Headers are forwarded with case-insensitive matching:

```python
# Forward headers that are in the allowlist
if http_request_info and http_request_info.headers:
    for name, value in http_request_info.headers.items():
        # case-insensitive check for allowed headers
        if name.lower() in self._forward_headers:
            headers[name] = value
```

**Location**: [fastapi_mcp/server.py:534-538]()

This ensures that authentication tokens and other sensitive headers are only forwarded when explicitly allowed, providing security by default.

Sources: [fastapi_mcp/server.py:78-86](), [fastapi_mcp/server.py:534-538](), [tests/test_mcp_simple_app.py:252-328]()

## Error Handling

The execution flow includes several error handling mechanisms:

### Input Validation Errors

If the tool arguments don't match the expected schema, FastAPI's validation raises a `422 Unprocessable Entity` error. This is caught and formatted as an MCP error response.

**Test Example**: [tests/test_mcp_simple_app.py:106-116]()

### Endpoint Errors

If the FastAPI endpoint raises an exception or returns a 4xx/5xx status code, the error is propagated as an MCP tool error.

**Test Example**: [tests/test_mcp_simple_app.py:93-102]()

### Unknown Tool Errors

If the tool name is not found in the operation map, an exception is raised immediately:

```python
if tool_name not in operation_map:
    raise Exception(f"Unknown tool: {tool_name}")
```

**Location**: [fastapi_mcp/server.py:501-502]()

Sources: [fastapi_mcp/server.py:501-502](), [fastapi_mcp/server.py:558-561](), [tests/test_mcp_simple_app.py:93-116]()

## Complete Code Entity Map

```mermaid
graph TB
    subgraph "FastAPI MCP Server [server.py]"
        FastApiMCP["FastApiMCP<br/>(main class)"]
        SetupServer["setup_server()<br/>[126-186]"]
        HandleCallTool["handle_call_tool<br/>[150-184]"]
        ExecuteTool["_execute_api_tool()<br/>[484-593]"]
        Request["_request()<br/>[572-592]"]
        OpMap["operation_map<br/>(Dict[str, Dict])"]
    end
    
    subgraph "MCP Protocol Layer [mcp.server.lowlevel]"
        MCPServer["Server"]
        RequestCtx["request_context"]
    end
    
    subgraph "HTTP Client [httpx]"
        AsyncClient["AsyncClient"]
        ASGITransport["ASGITransport"]
    end
    
    subgraph "FastAPI Application"
        FastAPIApp["FastAPI()"]
        Endpoint["Endpoint Handler"]
        Dependencies["Depends() / Middleware"]
    end
    
    subgraph "Types [types.py]"
        HTTPRequestInfo["HTTPRequestInfo<br/>[22-28]"]
        AuthConfig["AuthConfig"]
    end
    
    FastApiMCP -->|"Creates"| MCPServer
    FastApiMCP -->|"Initializes"| AsyncClient
    AsyncClient -->|"Uses"| ASGITransport
    ASGITransport -->|"Wraps"| FastAPIApp
    
    SetupServer -->|"Registers"| HandleCallTool
    HandleCallTool -->|"Accesses"| RequestCtx
    HandleCallTool -->|"Creates"| HTTPRequestInfo
    HandleCallTool -->|"Calls"| ExecuteTool
    ExecuteTool -->|"Looks up"| OpMap
    ExecuteTool -->|"Calls"| Request
    Request -->|"Uses"| AsyncClient
    
    FastAPIApp -->|"Executes"| Endpoint
    FastAPIApp -->|"Runs"| Dependencies
```

**Diagram: Complete Code Entity Relationships**

This diagram maps the execution flow to specific code entities, showing how they interact during tool execution.

Sources: [fastapi_mcp/server.py:1-657](), [fastapi_mcp/types.py:22-28]()

## Key Design Decisions

| Decision | Rationale | Benefits |
|----------|-----------|----------|
| **ASGI Transport** | Avoid HTTP network overhead | Faster execution, shared memory, native FastAPI features |
| **Operation Map** | Pre-computed endpoint metadata | Fast lookup, no runtime introspection |
| **Header Allowlist** | Security by default | Prevent accidental credential leakage |
| **httpx.AsyncClient** | Standardized HTTP client | Testing support, flexible configuration |
| **Context Extraction** | Preserve request context | Enable authentication, session management |

The ASGI transport decision is particularly important as it allows fastapi-mcp to treat the FastAPI application as a library rather than a separate service, enabling same-process deployment while maintaining the ability to deploy separately if needed.

Sources: [README.md:89-97](), [fastapi_mcp/server.py:115-119]()

## Testing the Execution Flow

The execution flow can be tested at multiple levels:

### Unit Testing

Test the `_execute_api_tool()` method directly by mocking the HTTP client:

**Example**: [tests/test_mcp_simple_app.py:252-293]()

### Integration Testing

Test the complete flow using `create_connected_server_and_client_session`:

**Example**: [tests/test_mcp_simple_app.py:57-72]()

### Context Testing

Test that HTTP context is properly extracted and forwarded:

**Example**: [tests/test_mcp_simple_app.py:374-423]()

Sources: [tests/test_mcp_simple_app.py:1-444]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/shared/__init__.py](examples/shared/__init__.py)
- [fastapi_mcp/openapi/convert.py](fastapi_mcp/openapi/convert.py)
- [fastapi_mcp/openapi/utils.py](fastapi_mcp/openapi/utils.py)
- [fastapi_mcp/server.py](fastapi_mcp/server.py)
- [fastapi_mcp/transport/http.py](fastapi_mcp/transport/http.py)
- [tests/test_basic_functionality.py](tests/test_basic_functionality.py)
- [tests/test_configuration.py](tests/test_configuration.py)

</details>



This document covers all configuration options available in `FastApiMCP` for controlling server behavior, endpoint filtering, response schemas, authentication, and HTTP client settings. Configuration is specified through constructor parameters when instantiating the `FastApiMCP` class.

For detailed authentication configuration, see [Authentication Configuration](#3.3). For HTTP client customization, see [HTTP Client Configuration](#3.4). For deployment-related configuration, see [Deployment Patterns](#4).

## Configuration Architecture

The `FastApiMCP` class constructor accepts configuration parameters that control tool generation, server behavior, and runtime execution. Configuration parameters are processed during initialization in the `__init__` method.

**FastApiMCP Constructor Configuration**

```mermaid
graph TD
    subgraph "FastApiMCP.__init__ Parameters"
        PARAM_FASTAPI["fastapi: FastAPI"]
        PARAM_NAME["name: Optional[str]"]
        PARAM_DESC["description: Optional[str]"]
        PARAM_RESPONSES["describe_all_responses: bool"]
        PARAM_SCHEMA["describe_full_response_schema: bool"]
        PARAM_HTTP["http_client: Optional[httpx.AsyncClient]"]
        PARAM_INC_OPS["include_operations: Optional[List[str]]"]
        PARAM_EXC_OPS["exclude_operations: Optional[List[str]]"]
        PARAM_INC_TAGS["include_tags: Optional[List[str]]"]
        PARAM_EXC_TAGS["exclude_tags: Optional[List[str]]"]
        PARAM_AUTH["auth_config: Optional[AuthConfig]"]
        PARAM_HEADERS["headers: List[str]"]
    end
    
    subgraph "Internal State (fastapi_mcp/server.py)"
        STATE_OPERATION_MAP["self.operation_map: Dict"]
        STATE_TOOLS["self.tools: List[types.Tool]"]
        STATE_SERVER["self.server: Server"]
        STATE_HTTP_CLIENT["self._http_client: httpx.AsyncClient"]
        STATE_FORWARD_HEADERS["self._forward_headers: Set[str]"]
    end
    
    subgraph "Processing Functions"
        FUNC_SETUP["self.setup_server()"]
        FUNC_CONVERT["convert_openapi_to_mcp_tools()"]
        FUNC_FILTER["self._filter_tools()"]
    end
    
    PARAM_FASTAPI --> FUNC_SETUP
    PARAM_NAME --> STATE_SERVER
    PARAM_DESC --> STATE_SERVER
    PARAM_RESPONSES --> FUNC_CONVERT
    PARAM_SCHEMA --> FUNC_CONVERT
    PARAM_HTTP --> STATE_HTTP_CLIENT
    PARAM_INC_OPS --> FUNC_FILTER
    PARAM_EXC_OPS --> FUNC_FILTER
    PARAM_INC_TAGS --> FUNC_FILTER
    PARAM_EXC_TAGS --> FUNC_FILTER
    PARAM_AUTH --> STATE_SERVER
    PARAM_HEADERS --> STATE_FORWARD_HEADERS
    
    FUNC_SETUP --> FUNC_CONVERT
    FUNC_CONVERT --> STATE_OPERATION_MAP
    FUNC_CONVERT --> FUNC_FILTER
    FUNC_FILTER --> STATE_TOOLS
```

Sources: [fastapi_mcp/server.py:27-124]()

## Basic Configuration Parameters

The `FastApiMCP` constructor accepts fundamental configuration parameters that control server identity and basic behavior.

### Server Identity Configuration

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `fastapi` | `FastAPI` | Required | The FastAPI application instance to create MCP server from |
| `name` | `Optional[str]` | `app.title` | Name for the MCP server (defaults to FastAPI app title) |
| `description` | `Optional[str]` | `app.description` | Description for the MCP server (defaults to FastAPI app description) |

**Configuration Processing:**

When `name` or `description` are not provided, the values are pulled from the FastAPI application instance:

```python
self.name = name or self.fastapi.title or "FastAPI MCP"
self.description = description or self.fastapi.description
```

**Example Usage:**

```python
# Default configuration uses FastAPI app metadata
mcp_server = FastApiMCP(app)
assert mcp_server.name == app.title
assert mcp_server.description == app.description

# Custom configuration overrides defaults
mcp_server = FastApiMCP(
    app,
    name="Custom MCP Server",
    description="A custom MCP server for testing"
)
```

Sources: [fastapi_mcp/server.py:99-101](), [tests/test_configuration.py:7-20](), [tests/test_configuration.py:21-42]()

## Response Schema Configuration

Response schema configuration controls how detailed response information is included in MCP tool descriptions.

### Schema Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `describe_all_responses` | `bool` | `False` | Include all HTTP response codes (including errors) |
| `describe_full_response_schema` | `bool` | `False` | Include full JSON schema for response bodies |

```mermaid
graph LR
    subgraph "Response Configuration Impact"
        DEFAULT["Default Behavior<br/>describe_all_responses=False<br/>describe_full_response_schema=False"]
        ALL_RESPONSES["All Responses<br/>describe_all_responses=True<br/>describe_full_response_schema=False"]
        FULL_SCHEMA["Full Schema<br/>describe_all_responses=False<br/>describe_full_response_schema=True"]
        BOTH["Complete Documentation<br/>describe_all_responses=True<br/>describe_full_response_schema=True"]
    end
    
    subgraph "Tool Description Content"
        SUCCESS_ONLY["Success responses only<br/>**200** status codes<br/>Example responses"]
        ALL_STATUS["All status codes<br/>**200**, **422**, **404**, etc.<br/>Multiple example responses"]
        SCHEMA_DOCS["Response schemas<br/>**Output Schema:** sections<br/>JSON schema documentation"]
        COMPLETE_DOCS["Complete documentation<br/>All status codes + schemas<br/>Full response details"]
    end
    
    DEFAULT --> SUCCESS_ONLY
    ALL_RESPONSES --> ALL_STATUS
    FULL_SCHEMA --> SCHEMA_DOCS
    BOTH --> COMPLETE_DOCS
```

Sources: [tests/test_configuration.py:44-175]()

### Response Configuration Examples

The configuration affects tool descriptions generated by `convert_openapi_to_mcp_tools()` in `fastapi_mcp/openapi/convert.py` as follows:

- **Default**: Only successful responses (200, 201, etc.) with example responses
- **`describe_all_responses=True`**: Includes error responses (422, 404, etc.) with examples
- **`describe_full_response_schema=True`**: Adds JSON schema documentation for responses  
- **Both enabled**: Complete documentation with all responses and full schemas

The response information is appended to the tool description at lines [fastapi_mcp/openapi/convert.py:72-155](), using schema utilities from `fastapi_mcp/openapi/utils.py` to clean and generate examples.

Sources: [tests/test_configuration.py:177-344](), [fastapi_mcp/openapi/convert.py:17-34]()

## Endpoint Filtering Configuration

Filtering configuration controls which FastAPI endpoints are exposed as MCP tools using operation IDs and tags.

### Filtering Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `include_operations` | `List[str]` | Include only endpoints with these operation IDs |
| `exclude_operations` | `List[str]` | Exclude endpoints with these operation IDs |
| `include_tags` | `List[str]` | Include only endpoints with these tags |
| `exclude_tags` | `List[str]` | Exclude endpoints with these tags |

### Filtering Logic

```mermaid
flowchart TD
    START["FastAPI Routes"] --> CHECK_OPERATIONS{"Include/Exclude Operations"}
    CHECK_OPERATIONS -->|include_operations provided| INCLUDE_OPS["Filter to included operations"]
    CHECK_OPERATIONS -->|exclude_operations provided| EXCLUDE_OPS["Remove excluded operations"]
    CHECK_OPERATIONS -->|no operation filtering| CHECK_TAGS{"Include/Exclude Tags"}
    
    INCLUDE_OPS --> CHECK_TAGS
    EXCLUDE_OPS --> CHECK_TAGS
    
    CHECK_TAGS -->|include_tags provided| INCLUDE_TAGS["Filter to included tags"]
    CHECK_TAGS -->|exclude_tags provided| EXCLUDE_TAGS["Remove excluded tags"]
    CHECK_TAGS -->|no tag filtering| RESULT["Final Tool Set"]
    
    INCLUDE_TAGS --> RESULT
    EXCLUDE_TAGS --> RESULT
    
    RESULT --> TOOLS["FastApiMCP.tools"]
```

Sources: [tests/test_configuration.py:346-406]()

### Filtering Validation Rules

The configuration validates filtering parameters to prevent conflicting specifications:

- Cannot specify both `include_operations` and `exclude_operations`
- Cannot specify both `include_tags` and `exclude_tags`  
- Can combine operation filtering with tag filtering (e.g., `include_operations` + `include_tags`)

```python
# Valid combinations
FastApiMCP(app, include_operations=["get_item"], include_tags=["read"])
FastApiMCP(app, exclude_operations=["delete_item"], exclude_tags=["admin"])

# Invalid combinations - raise ValueError
FastApiMCP(app, include_operations=["get_item"], exclude_operations=["delete_item"])
FastApiMCP(app, include_tags=["read"], exclude_tags=["write"])
```

Sources: [tests/test_configuration.py:400-406]()

## HTTP Client Configuration

The `http_client` parameter allows customization of the HTTP client used for internal communication between the MCP server and FastAPI endpoints.

### HTTP Client Parameter

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `http_client` | `Optional[httpx.AsyncClient]` | `None` | Custom HTTP client for API calls. Must be an `httpx.AsyncClient` instance. |

**Default HTTP Client:**

If no custom client is provided, `FastApiMCP` creates a default `httpx.AsyncClient` with `ASGITransport` for efficient in-process communication:

```python
self._http_client = http_client or httpx.AsyncClient(
    transport=httpx.ASGITransport(app=self.fastapi, raise_app_exceptions=False),
    base_url=self._base_url,
    timeout=10.0,
)
```

The default client uses `ASGITransport` to make direct ASGI calls to the FastAPI app without network overhead. The `base_url` is set to `"http://apiserver"` and the default timeout is `10.0` seconds.

**Custom HTTP Client Usage:**

You can provide a custom `httpx.AsyncClient` to:
- Customize timeouts
- Add retry logic
- Use different transport mechanisms
- Modify request/response behavior

```python
import httpx
from fastapi_mcp import FastApiMCP

# Custom client with longer timeout
custom_client = httpx.AsyncClient(
    timeout=30.0,
    limits=httpx.Limits(max_connections=100)
)

mcp = FastApiMCP(app, http_client=custom_client)
```

The custom HTTP client is used in `_execute_api_tool()` method at [fastapi_mcp/server.py:484-592]() to make requests to FastAPI endpoints.

Sources: [fastapi_mcp/server.py:49-57](), [fastapi_mcp/server.py:115-119](), [fastapi_mcp/server.py:484-592]()

## Headers Configuration

The `headers` parameter controls which HTTP headers are forwarded from incoming MCP requests to FastAPI endpoint invocations.

### Headers Parameter

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `headers` | `List[str]` | `["authorization"]` | List of HTTP header names to forward from MCP requests to tool invocations. Only headers in this allowlist are forwarded. |

**Header Forwarding Process:**

Header names are normalized to lowercase and stored in `self._forward_headers`:

```python
self._forward_headers = {h.lower() for h in headers}
```

During tool execution in `_execute_api_tool()`, headers from the incoming MCP request are checked against this allowlist:

```python
if http_request_info and http_request_info.headers:
    for name, value in http_request_info.headers.items():
        # case-insensitive check for allowed headers
        if name.lower() in self._forward_headers:
            headers[name] = value
```

**Example Usage:**

```python
# Forward authorization and custom headers
mcp = FastApiMCP(
    app,
    headers=["authorization", "x-api-key", "x-request-id"]
)
```

This enables FastAPI's authentication dependencies and middleware to receive the necessary headers from MCP clients.

Sources: [fastapi_mcp/server.py:78-86](), [fastapi_mcp/server.py:121](), [fastapi_mcp/server.py:533-538]()

## Configuration Edge Cases

The filtering system handles various edge cases robustly:

### Empty Configuration Handling

| Configuration | Behavior |
|---------------|----------|
| `include_operations=[]` | No tools generated (empty set) |
| `exclude_operations=[]` | All operations included |
| `include_tags=[]` | No tools generated (empty set) |
| `exclude_tags=[]` | All operations included |

### Missing Operation IDs

FastAPI automatically generates operation IDs for endpoints without explicit `operation_id` parameters. These auto-generated IDs (typically in format `{function_name}_{path}_{method}`) are visible in the OpenAPI schema and can be used in filtering configuration.

```python
# Endpoint without operation_id
@app.get("/no-op-id/")
async def no_op_id():
    return {"result": "success"}

# Auto-generated operation ID will be discoverable
mcp = FastApiMCP(app)
# Check mcp.tools to find the auto-generated operation ID
for tool in mcp.tools:
    print(tool.name)  # Will include the auto-generated ID
```

### Endpoints with No Tags

Endpoints without tags are handled correctly:
- `include_tags` will not include them (since they have no matching tags)
- `exclude_tags` will not exclude them (since they have no tags to match)

Sources: [tests/test_configuration.py:482-527](), [tests/test_configuration.py:408-481](), [tests/test_configuration.py:556-584]()

## Configuration Examples

### Minimal Configuration
```python
# Zero configuration - uses FastAPI app defaults
mcp = FastApiMCP(app)
```

### Complete Response Documentation
```python
# Full documentation with all responses and schemas
mcp = FastApiMCP(
    app,
    name="Comprehensive API Server",
    describe_all_responses=True,
    describe_full_response_schema=True
)
```

### Selective Endpoint Exposure
```python
# Only expose read operations with specific tags
mcp = FastApiMCP(
    app,
    include_operations=["get_item", "list_items"],
    include_tags=["public", "read-only"]
)
```

### Filtered Operations
```python
# Exclude admin and dangerous operations
mcp = FastApiMCP(
    app,
    exclude_operations=["delete_user", "reset_database"],
    exclude_tags=["admin", "dangerous"]
)
```

Sources: [tests/test_configuration.py:346-554]()

---

# Page: Endpoint Filtering

# Endpoint Filtering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/03_custom_exposed_endpoints_example.py](examples/03_custom_exposed_endpoints_example.py)
- [examples/04_separate_server_example.py](examples/04_separate_server_example.py)
- [fastapi_mcp/server.py](fastapi_mcp/server.py)
- [fastapi_mcp/transport/http.py](fastapi_mcp/transport/http.py)
- [tests/test_basic_functionality.py](tests/test_basic_functionality.py)
- [tests/test_configuration.py](tests/test_configuration.py)

</details>



This document describes how to control which FastAPI endpoints are exposed as MCP tools through the FastAPI-MCP library's filtering mechanisms. The filtering system allows you to selectively include or exclude specific endpoints based on their operation IDs or tags. 

For information about configuring response schemas in tool descriptions, see [Response Schema Configuration](#3.2). For broader authentication and access control, see [Authentication Configuration](#3.3).

## Overview

The FastAPI-MCP library provides four main filtering parameters in the `FastApiMCP` class constructor that control which endpoints become available as MCP tools:

- `include_operations`: Whitelist specific operation IDs
- `exclude_operations`: Blacklist specific operation IDs  
- `include_tags`: Whitelist endpoints with specific tags
- `exclude_tags`: Blacklist endpoints with specific tags

These parameters work independently or in combination to provide precise control over tool exposure.

```mermaid
graph TB
    subgraph "FastAPI Application"
        EP1["@app.get('/items/', operation_id='list_items', tags=['items'])"]
        EP2["@app.get('/items/{id}', operation_id='get_item', tags=['items', 'read'])"]
        EP3["@app.post('/items/', operation_id='create_item', tags=['items', 'write'])"]
        EP4["@app.delete('/items/{id}', operation_id='delete_item', tags=['items', 'delete'])"]
    end
    
    subgraph "FastApiMCP Constructor"
        FILTER["FastApiMCP(app, include_operations=['list_items', 'get_item'])"]
    end
    
    subgraph "Generated MCP Tools"
        TOOL1["list_items tool"]
        TOOL2["get_item tool"]
    end
    
    EP1 --> FILTER
    EP2 --> FILTER
    EP3 --> FILTER
    EP4 --> FILTER
    
    FILTER --> TOOL1
    FILTER --> TOOL2
    
    EP3 -.->|"filtered out"| FILTER
    EP4 -.->|"filtered out"| FILTER
```

**FastAPI Endpoint to MCP Tool Filtering Process**

Sources: [tests/test_configuration.py:346-407](), [examples/03_custom_exposed_endpoints_example.py:1-71]()

## Operation ID Filtering

Operation ID filtering controls tool exposure based on the `operation_id` parameter specified in FastAPI route decorators. FastAPI automatically generates operation IDs for endpoints that don't explicitly define them.

### Include Operations

The `include_operations` parameter creates a whitelist of specific operation IDs to expose as MCP tools:

```python
mcp_server = FastApiMCP(
    app,
    include_operations=["get_item", "list_items"]
)
```

When `include_operations` is specified, only endpoints with matching operation IDs will be converted to MCP tools. All other endpoints are filtered out.

### Exclude Operations  

The `exclude_operations` parameter creates a blacklist of operation IDs to hide from MCP tool exposure:

```python
mcp_server = FastApiMCP(
    app, 
    exclude_operations=["delete_item", "create_item"]
)
```

When `exclude_operations` is specified, all endpoints except those with matching operation IDs will be converted to MCP tools.

### Operation ID Constraints

The system enforces mutual exclusivity between include and exclude operation filtering:

- Cannot specify both `include_operations` and `exclude_operations` simultaneously
- Attempting to do so raises a `ValueError`
- Empty lists have specific behaviors: empty `include_operations` results in no tools, empty `exclude_operations` includes all tools

Sources: [tests/test_configuration.py:376-383](), [tests/test_configuration.py:401-402](), [tests/test_configuration.py:426-434]()

## Tag-Based Filtering

Tag-based filtering operates on the `tags` parameter in FastAPI route decorators, allowing filtering based on endpoint categorization rather than specific operation IDs.

### Include Tags

The `include_tags` parameter exposes only endpoints that have at least one matching tag:

```python  
mcp_server = FastApiMCP(
    app,
    include_tags=["read", "public"]
)
```

An endpoint is included if any of its tags match any tag in the `include_tags` list.

### Exclude Tags

The `exclude_tags` parameter hides endpoints that have any matching tags:

```python
mcp_server = FastApiMCP(
    app,
    exclude_tags=["admin", "internal"] 
)
```

An endpoint is excluded if any of its tags match any tag in the `exclude_tags` list.

### Tag Filtering Behavior

```mermaid
graph LR
    subgraph "Endpoint Tags"
        E1["endpoint: tags=['items', 'read']"]
        E2["endpoint: tags=['items', 'write']"] 
        E3["endpoint: tags=['search']"]
        E4["endpoint: tags=[]"]
    end
    
    subgraph "Filter Configuration"
        INCL["include_tags=['read']"]
        EXCL["exclude_tags=['write']"]
    end
    
    subgraph "Results"
        R1["✓ included (has 'read' tag)"]
        R2["✗ excluded (has 'write' tag)"]
        R3["✓ included (no excluded tags)"]
        R4["✓ included (no tags to exclude)"]
    end
    
    E1 --> R1
    E2 --> R2  
    E3 --> R3
    E4 --> R4
    
    INCL -.-> R1
    EXCL -.-> R2
    EXCL -.-> R3
    EXCL -.-> R4
```

**Tag-Based Filtering Logic**

Sources: [tests/test_configuration.py:385-393](), [tests/test_configuration.py:575-583]()

## Combining Filters

The filtering system supports combining operation ID filters with tag filters to create more sophisticated tool selection criteria.

### Allowed Combinations

Valid filter combinations follow these rules:

| Operation Filter | Tag Filter | Result |
|-----------------|------------|---------|
| `include_operations` | `include_tags` | Union: endpoints matching either criteria |
| `include_operations` | `exclude_tags` | Include operations, then exclude by tags |
| `exclude_operations` | `include_tags` | Include by tags, then exclude operations |
| `exclude_operations` | `exclude_tags` | Exclude endpoints matching either criteria |

### Greedy Union Behavior

When combining include filters, the system uses a greedy approach where endpoints matching *either* criteria are included:

```python
mcp_server = FastApiMCP(
    app,
    include_operations=["delete_item"],
    include_tags=["search"]
)
# Results in tools for: delete_item operation AND any endpoints with 'search' tag
```

### Prohibited Combinations

The system prevents conflicting filter combinations:

- `include_operations` + `exclude_operations`: Raises `ValueError`
- `include_tags` + `exclude_tags`: Raises `ValueError`

Sources: [tests/test_configuration.py:395-406](), [examples/03_custom_exposed_endpoints_example.py:47-53]()

## Edge Cases and Behavior

### Auto-Generated Operation IDs

FastAPI automatically generates operation IDs for endpoints without explicit `operation_id` parameters. The FastAPI-MCP system works with these auto-generated IDs:

```python
@app.get("/no-op-id/")  # No operation_id specified
async def no_op_id():
    return {"result": "auto-generated ID"}

# FastAPI-MCP will generate an operation ID like 'no_op_id_no_op_id__get'
```

The auto-generated operation IDs can be used in filtering operations, though they may be less predictable than explicitly defined ones.

### Empty Filter Lists

Empty filter lists have well-defined behaviors:

| Filter Parameter | Empty List Behavior |
|-----------------|-------------------|
| `include_operations=[]` | No tools generated |
| `exclude_operations=[]` | All endpoints included |  
| `include_tags=[]` | No tools generated |
| `exclude_tags=[]` | All endpoints included |

### Non-Existent Identifiers

The system gracefully handles references to non-existent operation IDs or tags:

- Including non-existent operation IDs or tags results in no matching tools
- Excluding non-existent operation IDs or tags has no effect on tool generation
- No errors are raised for non-existent identifiers

### Endpoints Without Tags

Endpoints with empty or missing `tags` arrays have specific filtering behavior:

- `include_tags`: Endpoints without tags are never included
- `exclude_tags`: Endpoints without tags are never excluded (always included unless filtered by other criteria)

Sources: [tests/test_configuration.py:482-527](), [tests/test_configuration.py:426-464](), [tests/test_configuration.py:556-583]()

## Practical Examples

### Selective API Exposure

Expose only read operations from a CRUD API:

```python
from fastapi_mcp import FastApiMCP

# Only expose GET operations
read_only_mcp = FastApiMCP(
    app,
    include_operations=["list_items", "get_item"]
)
```

### Tag-Based Feature Control

Expose endpoints by feature category:

```python
# Only expose search and public endpoints  
public_mcp = FastApiMCP(
    app,
    include_tags=["search", "public"]
)

# Exclude admin and internal endpoints
external_mcp = FastApiMCP(
    app, 
    exclude_tags=["admin", "internal"]
)
```

### Combined Filtering Strategy

Create specialized tool sets using combined filters:

```python
# Include specific critical operations plus all search functionality
specialized_mcp = FastApiMCP(
    app,
    include_operations=["emergency_shutdown"],
    include_tags=["search", "monitoring"]
)
```

Sources: [examples/03_custom_exposed_endpoints_example.py:19-53]()

---

# Page: Response Schema Configuration

# Response Schema Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coveragerc](.coveragerc)
- [examples/shared/__init__.py](examples/shared/__init__.py)
- [fastapi_mcp/openapi/convert.py](fastapi_mcp/openapi/convert.py)
- [fastapi_mcp/openapi/utils.py](fastapi_mcp/openapi/utils.py)
- [pytest.ini](pytest.ini)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_basic_functionality.py](tests/test_basic_functionality.py)
- [tests/test_configuration.py](tests/test_configuration.py)
- [tests/test_openapi_conversion.py](tests/test_openapi_conversion.py)

</details>



This page documents how to configure response schema descriptions in FastAPI-MCP. Response schema configuration controls how MCP tools describe the responses of FastAPI endpoints, including which response status codes are included and the level of detail provided in the schema descriptions. For information about endpoint filtering options, see [Endpoint Filtering](#3.1).

## Overview

FastAPI-MCP converts your FastAPI endpoint responses into MCP tool descriptions. By default, it only includes successful (2XX) responses with simple example responses. However, you can configure it to:

1. Include all possible response status codes (success and error responses)
2. Include the full JSON schema for responses (not just examples)

These configuration options help LLM clients better understand your API's response structure and possible error conditions.

```mermaid
flowchart TD
    subgraph "Response Schema Configuration"
        direction TB
        A["FastAPI Endpoint"] --> B["OpenAPI Schema"]
        B --> C{"Configuration Options"}
        C -->|"describe_all_responses=False\ndescribe_full_response_schema=False"| D["Default: Success responses with examples only"]
        C -->|"describe_all_responses=True\ndescribe_full_response_schema=False"| E["All responses with examples only"]
        C -->|"describe_all_responses=False\ndescribe_full_response_schema=True"| F["Success responses with full schema"]
        C -->|"describe_all_responses=True\ndescribe_full_response_schema=True"| G["All responses with full schema"]
        D --> H["MCP Tool Description"]
        E --> H
        F --> H
        G --> H
    end
```

Sources: [tests/test_configuration.py:7-50](). [examples/full_schema_description_example.py:9-19]()

## Configuration Parameters

FastAPI-MCP provides two configuration parameters for controlling response schema descriptions:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `describe_all_responses` | boolean | `False` | When `True`, includes all response status codes (200, 201, 400, 404, etc.) in the tool description |
| `describe_full_response_schema` | boolean | `False` | When `True`, includes the full JSON schema for responses, not just example responses |

These parameters can be passed to the `FastApiMCP` constructor when instantiating your MCP server.

Sources: [tests/test_configuration.py:21-50]()

## Usage Example

Here's how to set up FastAPI-MCP with both response schema configuration options enabled:

```python
from fastapi import FastAPI
from fastapi_mcp import FastApiMCP

app = FastAPI()

# Add MCP server with full response schema configuration
mcp = FastApiMCP(
    app,
    name="API MCP",
    description="MCP server for the API",
    base_url="http://localhost:8000",
    describe_full_response_schema=True,  # Include full JSON schema
    describe_all_responses=True,         # Include all response types
)

mcp.mount()
```

Sources: [examples/full_schema_description_example.py:9-19]()

## Configuration Effects on Tool Descriptions

The configuration options affect how tool descriptions are generated. Here's a visual representation of the resulting tool descriptions under different configurations:

```mermaid
classDiagram
    class "Tool Description" {
        name
        description
        input_schema
        authentication
    }

    class "Default Configuration" {
        describe_all_responses = False
        describe_full_response_schema = False
        +Success responses only (2XX)
        +Example responses only
    }

    class "All Responses" {
        describe_all_responses = True
        describe_full_response_schema = False
        +All status codes (2XX, 4XX, 5XX)
        +Example responses only
    }

    class "Full Schema" {
        describe_all_responses = False
        describe_full_response_schema = True
        +Success responses only (2XX)
        +Full JSON schema
    }

    class "All Responses + Full Schema" {
        describe_all_responses = True
        describe_full_response_schema = True
        +All status codes (2XX, 4XX, 5XX)
        +Full JSON schema
    }

    "Tool Description" <-- "Default Configuration"
    "Tool Description" <-- "All Responses"
    "Tool Description" <-- "Full Schema"
    "Tool Description" <-- "All Responses + Full Schema"
```

Sources: [tests/test_configuration.py:70-204]()

## Response Description Format

When both configuration options are enabled, the tool description will include:

- Status code sections for all response types (e.g., **200**, **404**, **422**)
- Example responses for each status code
- Full JSON schema for each response type

Here's how the response sections appear in the tool description:

```
**200**
Output Schema:
{
  "type": "object",
  "properties": {
    "id": {"type": "integer"},
    "name": {"type": "string"},
    "description": {"type": "string"}
  },
  "required": ["id", "name"]
}

Example Response:
{
  "id": 1,
  "name": "Item 1",
  "description": "This is item 1"
}

**404**
Output Schema:
{
  "type": "object",
  "properties": {
    "detail": {"type": "string"}
  }
}

Example Response:
{
  "detail": "Item not found"
}
```

Sources: [tests/test_configuration.py:168-204](), [tests/test_configuration.py:325-377]()

## Use Cases

### When to Use `describe_all_responses`

Enable this option when:

- Your API has important error responses that clients should be aware of
- You want LLMs to understand and handle error conditions properly
- Your API uses different status codes to indicate different outcomes

When enabled, this will include descriptions and examples for status codes like 400, 404, 422, etc., in addition to success responses.

Sources: [tests/test_configuration.py:207-277]()

### When to Use `describe_full_response_schema`

Enable this option when:

- Your API responses have complex structures that aren't fully captured by examples
- You want LLMs to have complete information about response properties and their types
- Your clients need to validate responses against a schema

When enabled, this will include the full JSON schema for each response type, showing all properties, their types, and required fields.

Sources: [tests/test_configuration.py:280-322]()

## Behavior with Different Response Types

FastAPI-MCP handles different response types as follows:

| Response Type | Default | With `describe_all_responses` | With `describe_full_response_schema` | With Both |
|---------------|---------|------------------------------|-------------------------------------|-----------|
| Success (2XX) with response body | Example response | Example response | Example + full schema | Example + full schema |
| Success (2XX) with no body (204) | Status code only | Status code only | Status code only | Status code only |
| Error (4XX, 5XX) | Not included | Example response | Not included | Example + full schema |
| Validation error (422) | Not included | Example response | Not included | Example + full schema |

Sources: [tests/test_configuration.py:70-132](), [tests/test_configuration.py:207-377]()

## Response Schema Generation Process

The process of generating response schema descriptions follows this sequence:

```mermaid
sequenceDiagram
    participant FA as "FastAPI App"
    participant OA as "OpenAPI Schema"
    participant FMCP as "FastApiMCP"
    participant TS as "Tool Schema Generator"
    participant MC as "MCP Client"
    
    FA->>OA: Generate OpenAPI Schema
    FMCP->>OA: Extract response schemas
    FMCP->>TS: Pass configuration options
    
    alt describe_all_responses=True
        TS->>TS: Include all status codes
    else
        TS->>TS: Include only 2XX status codes
    end
    
    alt describe_full_response_schema=True
        TS->>TS: Include full JSON schema
    else
        TS->>TS: Include only example responses
    end
    
    TS->>FMCP: Return formatted tool descriptions
    FMCP->>MC: Expose tools via MCP
```

Sources: [tests/test_configuration.py:70-132](), [tests/test_configuration.py:207-377]()

## Technical Details

FastAPI-MCP analyzes the OpenAPI schema to determine the response types for each endpoint. The detailed steps are:

1. Extract response schemas from the OpenAPI specification for each endpoint
2. Filter responses based on the `describe_all_responses` setting
3. Generate examples from the schema where possible
4. Include full schemas if `describe_full_response_schema` is enabled
5. Format the response information into the tool description

The configuration parameters affect the tools at instantiation time, so changing the configuration requires creating a new FastApiMCP instance.

Sources: [tests/test_configuration.py:7-50](), [tests/test_configuration.py:134-167]()

## Conclusion

Response schema configuration in FastAPI-MCP provides flexible control over how endpoint responses are described in MCP tools. By configuring these options appropriately, you can ensure that LLM clients have the information they need to correctly understand and interact with your API.

For information about other configuration options such as endpoint filtering, see [Endpoint Filtering](#3.1).

---

# Page: Authentication Configuration

# Authentication Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/09_auth_example_auth0.py](examples/09_auth_example_auth0.py)
- [fastapi_mcp/server.py](fastapi_mcp/server.py)
- [fastapi_mcp/transport/http.py](fastapi_mcp/transport/http.py)
- [fastapi_mcp/types.py](fastapi_mcp/types.py)
- [tests/test_mcp_complex_app.py](tests/test_mcp_complex_app.py)
- [tests/test_mcp_simple_app.py](tests/test_mcp_simple_app.py)
- [tests/test_types_validation.py](tests/test_types_validation.py)

</details>



This page covers how to configure authentication and authorization for MCP tools exposed by fastapi-mcp. This includes OAuth 2.1 setup, header forwarding, and integration with FastAPI's native authentication mechanisms.

For information about mounting the MCP server with different transports, see [Transport Layer Architecture](#2.3). For deployment patterns, see [Deployment Patterns](#4).

---

## Overview

The fastapi-mcp library provides authentication configuration through the `AuthConfig` class, which enables:

1. **Automatic header forwarding** from MCP clients to FastAPI endpoints
2. **OAuth 2.1 authentication** with MCP-compliant proxies
3. **Integration with FastAPI dependencies** for authentication/authorization
4. **Dynamic client registration** support (RFC 7591)

Authentication in fastapi-mcp preserves FastAPI's native authentication patterns. The library forwards authentication credentials from MCP clients to your FastAPI endpoints, where your existing `Depends()` middleware validates them. This means no duplicate authentication logic is required.

**Sources:** [fastapi_mcp/server.py:74-86](), [fastapi_mcp/types.py:172-367]()

---

## Authentication Flow

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Transport as "FastAPI Transport<br/>(HTTP/SSE)"
    participant MCPServer as "FastApiMCP Server"
    participant AuthDep as "FastAPI<br/>Dependencies"
    participant Endpoint as "FastAPI<br/>Endpoint"
    
    Client->>Transport: "Request with headers<br/>(Authorization, etc.)"
    Transport->>MCPServer: "Extract HTTPRequestInfo<br/>from request context"
    Note over MCPServer: "Capture headers,<br/>cookies, query params"
    MCPServer->>MCPServer: "Filter headers based<br/>on allowlist"
    MCPServer->>AuthDep: "Forward allowlisted<br/>headers"
    
    alt Authentication Required
        AuthDep->>AuthDep: "Verify credentials<br/>(OAuth, JWT, API Key)"
        alt Valid Credentials
            AuthDep->>Endpoint: "Pass through"
            Endpoint-->>MCPServer: "Return result"
        else Invalid Credentials
            AuthDep-->>MCPServer: "401 Unauthorized"
        end
    end
    
    MCPServer-->>Transport: "Format MCP response"
    Transport-->>Client: "Return to client"
```

The authentication flow operates as follows:

1. **Request Context Capture**: When a tool is invoked, the MCP server extracts the original HTTP request from the request context at [fastapi_mcp/server.py:156-176]()
2. **Header Filtering**: Headers are filtered based on the configured allowlist at [fastapi_mcp/server.py:534-538]()
3. **FastAPI Delegation**: The filtered headers are forwarded to the FastAPI endpoint via the ASGI transport
4. **Native Authentication**: FastAPI's `Depends()` middleware validates credentials using your existing authentication logic
5. **Error Propagation**: Authentication failures (401/403) are propagated back to the MCP client

**Sources:** [fastapi_mcp/server.py:150-184](), [fastapi_mcp/server.py:484-570]()

---

## AuthConfig Class

The `AuthConfig` class is defined at [fastapi_mcp/types.py:172-367]() and provides comprehensive configuration for MCP authentication.

### Basic Fields

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `version` | `Literal["2025-03-26"]` | `"2025-03-26"` | MCP spec version for authorization |
| `dependencies` | `Optional[Sequence[params.Depends]]` | `None` | FastAPI dependencies for auth checking |
| `issuer` | `Optional[str]` | `None` | OAuth 2.0 server issuer identifier |
| `metadata_path` | `str` | `"/.well-known/oauth-authorization-server"` | Path for OAuth metadata endpoint |

### OAuth Configuration Fields

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `oauth_metadata_url` | `Optional[StrHttpUrl]` | `None` | Full URL of OAuth provider's metadata endpoint |
| `authorize_url` | `Optional[StrHttpUrl]` | `None` | URL of OAuth provider's authorization endpoint |
| `audience` | `Optional[str]` | `None` | Default audience for OAuth requests |
| `default_scope` | `str` | `"openid profile email"` | Default scope when client doesn't specify |
| `client_id` | `Optional[str]` | `None` | OAuth client ID (required if `setup_proxies=True`) |
| `client_secret` | `Optional[str]` | `None` | OAuth client secret (required if `setup_fake_dynamic_registration=True`) |

### Proxy Setup Fields

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `custom_oauth_metadata` | `Optional[OAuthMetadataDict]` | `None` | Custom OAuth metadata to register directly |
| `setup_proxies` | `bool` | `False` | Auto-setup MCP-compliant proxies around OAuth endpoints |
| `setup_fake_dynamic_registration` | `bool` | `True` | Setup fake dynamic client registration endpoint (RFC 7591) |

**Sources:** [fastapi_mcp/types.py:172-367]()

---

## Header Forwarding Configuration

The `headers` parameter in `FastApiMCP.__init__()` controls which HTTP headers are forwarded from MCP requests to FastAPI endpoints.

```mermaid
graph LR
    subgraph "MCP Client Request"
        Headers["HTTP Headers<br/>Authorization<br/>X-Custom-Header<br/>Cookie<br/>etc."]
    end
    
    subgraph "FastApiMCP"
        Allowlist["Header Allowlist<br/>_forward_headers set<br/>(lowercase normalized)"]
        Filter["Header Filter<br/>_execute_api_tool()"]
    end
    
    subgraph "FastAPI Endpoint"
        Dependency["Depends()<br/>Middleware"]
        Handler["Route Handler"]
    end
    
    Headers-->Allowlist
    Allowlist-->Filter
    Filter-->|"Filtered Headers"|Dependency
    Dependency-->Handler
```

### Configuration

The `headers` parameter accepts a list of header names to forward:

```python
# Default: only forward Authorization header
FastApiMCP(app, headers=["authorization"])

# Forward multiple headers (case-insensitive)
FastApiMCP(app, headers=["authorization", "X-Custom-Header", "X-API-Key"])
```

### Implementation Details

1. **Normalization**: Header names are normalized to lowercase at [fastapi_mcp/server.py:121]()
2. **Extraction**: HTTP request info is extracted from MCP context at [fastapi_mcp/server.py:154-176]()
3. **Filtering**: Only allowlisted headers are forwarded at [fastapi_mcp/server.py:534-538]()
4. **Case-Insensitive Matching**: Header comparison is case-insensitive

### Default Behavior

By default, only the `authorization` header is forwarded. This is specified at [fastapi_mcp/server.py:86]() as:

```python
headers: List[str] = ["authorization"]
```

**Sources:** [fastapi_mcp/server.py:78-86](), [fastapi_mcp/server.py:121](), [fastapi_mcp/server.py:534-538](), [tests/test_mcp_simple_app.py:252-371]()

---

## FastAPI Dependencies Integration

The `dependencies` field in `AuthConfig` integrates directly with FastAPI's `Depends()` mechanism, allowing you to reuse existing authentication middleware.

```mermaid
graph TB
    subgraph "FastAPI Application"
        AuthFunc["async def verify_auth()<br/>Validates JWT/OAuth token"]
        UserFunc["async def get_current_user()<br/>Extracts user from token"]
        Endpoint["@app.get('/protected')<br/>Depends(get_current_user)"]
    end
    
    subgraph "FastApiMCP Configuration"
        AuthConfig["AuthConfig<br/>dependencies=[Depends(verify_auth)]"]
        MCPEndpoints["MCP HTTP/SSE Endpoints<br/>dependencies=auth_config.dependencies"]
    end
    
    subgraph "Tool Execution"
        ToolCall["call_tool request"]
        Execute["_execute_api_tool()"]
        HTTPClient["httpx.AsyncClient<br/>with forwarded headers"]
    end
    
    AuthFunc-->UserFunc
    UserFunc-->Endpoint
    AuthFunc-.->|"Reused"|AuthConfig
    AuthConfig-->MCPEndpoints
    
    ToolCall-->Execute
    Execute-->HTTPClient
    HTTPClient-->|"Internal ASGI call"|MCPEndpoints
    MCPEndpoints-->|"Auth validated"|Endpoint
```

### How It Works

1. **Dependency Configuration**: Pass FastAPI dependencies to `AuthConfig` at initialization
2. **Endpoint Registration**: Dependencies are attached to MCP endpoints at mount time ([fastapi_mcp/server.py:352](), [fastapi_mcp/server.py:411]())
3. **Request Flow**: When a tool is called, the request passes through the dependency chain before reaching your endpoint
4. **Error Handling**: Authentication failures raise `HTTPException` with 401/403 status codes

### Example Pattern

```python
from fastapi import FastAPI, Depends, HTTPException, status, Request

async def verify_auth(request: Request) -> dict:
    """Validates JWT token and returns claims"""
    auth_header = request.headers.get("authorization", "")
    if not auth_header.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authorization header"
        )
    
    token = auth_header.split(" ")[1]
    claims = validate_jwt_token(token)  # Your validation logic
    
    if not claims:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token"
        )
    
    return claims

app = FastAPI()

@app.get("/protected")
async def protected_endpoint(claims: dict = Depends(verify_auth)):
    return {"user_id": claims["sub"]}

# Configure FastApiMCP to use the same authentication
mcp = FastApiMCP(
    app,
    auth_config=AuthConfig(
        dependencies=[Depends(verify_auth)],
        issuer="https://your-auth-server.com",
    )
)
```

**Sources:** [fastapi_mcp/types.py:183-209](), [fastapi_mcp/server.py:352](), [fastapi_mcp/server.py:411](), [examples/09_auth_example_auth0.py:53-98]()

---

## OAuthMetadata Class

The `OAuthMetadata` class at [fastapi_mcp/types.py:31-167]() represents OAuth 2.0 Server Metadata according to RFC 8414.

### Required Fields

| Field | Type | Description |
|-------|------|-------------|
| `issuer` | `StrHttpUrl` | Authorization server's issuer identifier (HTTPS URL) |
| `token_endpoint` | `StrHttpUrl` | URL of token endpoint |

### Optional Fields

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `authorization_endpoint` | `Optional[StrHttpUrl]` | `None` | URL of authorization endpoint (required for `authorization_code` grant) |
| `registration_endpoint` | `Optional[StrHttpUrl]` | `None` | URL of client registration endpoint |
| `scopes_supported` | `List[str]` | `["openid", "profile", "email"]` | Supported OAuth 2.0 scopes |
| `response_types_supported` | `List[str]` | `["code"]` | Supported response types |
| `grant_types_supported` | `List[str]` | `["authorization_code", "client_credentials"]` | Supported grant types |
| `token_endpoint_auth_methods_supported` | `List[str]` | `["none"]` | Supported token endpoint auth methods |
| `code_challenge_methods_supported` | `List[str]` | `["S256"]` | Supported PKCE challenge methods |

### Validation Rules

The `OAuthMetadata` class enforces several validation rules at [fastapi_mcp/types.py:115-133]():

1. **Non-empty lists**: All list fields must contain at least one element
2. **Authorization endpoint requirement**: If `authorization_code` is in `grant_types_supported`, `authorization_endpoint` must be provided
3. **HTTPS URLs**: `issuer`, `token_endpoint`, and other endpoints must use HTTPS

### Serialization Behavior

The `model_dump()` method at [fastapi_mcp/types.py:135-166]() automatically excludes `None` and unset fields to ensure MCP client compatibility.

**Sources:** [fastapi_mcp/types.py:31-167](), [tests/test_types_validation.py:11-56]()

---

## Authentication Modes

The fastapi-mcp library supports two primary authentication modes: Custom OAuth Metadata and Setup Proxies Mode.

```mermaid
graph TB
    subgraph "Mode Selection"
        AuthConfig["AuthConfig"]
        CustomCheck{{"custom_oauth_metadata<br/>provided?"}}
        ProxiesCheck{{"setup_proxies<br/>= True?"}}
    end
    
    subgraph "Custom OAuth Metadata Mode"
        CustomMetadata["Directly register<br/>OAuth metadata"]
        CustomEndpoint["/.well-known/oauth-authorization-server<br/>returns custom metadata"]
    end
    
    subgraph "Setup Proxies Mode"
        ProxyMetadata["Proxy OAuth provider's<br/>metadata endpoint"]
        ProxyAuth["Proxy authorize endpoint<br/>with default params"]
        FakeReg["Optional: Fake dynamic<br/>registration endpoint"]
    end
    
    subgraph "No Auth Mode"
        NoAuth["Skip OAuth setup<br/>Use dependencies only"]
    end
    
    AuthConfig-->CustomCheck
    CustomCheck-->|"Yes"|CustomMetadata
    CustomCheck-->|"No"|ProxiesCheck
    ProxiesCheck-->|"Yes"|ProxyMetadata
    ProxiesCheck-->|"No"|NoAuth
    
    CustomMetadata-->CustomEndpoint
    ProxyMetadata-->ProxyAuth
    ProxyAuth-->FakeReg
```

**Sources:** [fastapi_mcp/server.py:301-310](), [fastapi_mcp/types.py:302-365]()

---

### Custom OAuth Metadata Mode

Use this mode when your OAuth provider is already MCP-compliant or when you want full control over the metadata.

#### Configuration

```python
from fastapi_mcp import FastApiMCP, AuthConfig, OAuthMetadata

mcp = FastApiMCP(
    app,
    auth_config=AuthConfig(
        custom_oauth_metadata=OAuthMetadata(
            issuer="https://your-auth-server.com",
            authorization_endpoint="https://your-auth-server.com/oauth/authorize",
            token_endpoint="https://your-auth-server.com/oauth/token",
            scopes_supported=["openid", "profile", "email"],
            response_types_supported=["code"],
            grant_types_supported=["authorization_code"],
            token_endpoint_auth_methods_supported=["none"],
            code_challenge_methods_supported=["S256"],
        ),
        dependencies=[Depends(verify_auth)],
    )
)
```

#### When to Use

- Your OAuth provider already supports MCP authentication requirements
- You need fine-grained control over OAuth metadata
- You want to avoid automatic proxy setup

#### Implementation

When `custom_oauth_metadata` is provided, the setup occurs at [fastapi_mcp/server.py:266-271]() via the `setup_oauth_custom_metadata()` function.

**Sources:** [fastapi_mcp/types.py:302-316](), [fastapi_mcp/server.py:266-271]()

---

### Setup Proxies Mode

Use this mode to automatically create MCP-compliant proxies around your existing OAuth provider's endpoints.

#### Configuration

```python
from fastapi_mcp import FastApiMCP, AuthConfig

mcp = FastApiMCP(
    app,
    auth_config=AuthConfig(
        issuer="https://your-tenant.auth0.com/",
        authorize_url="https://your-tenant.auth0.com/authorize",
        oauth_metadata_url="https://your-tenant.auth0.com/.well-known/openid-configuration",
        audience="https://your-tenant.auth0.com/api/v2/",
        client_id="your-client-id",
        client_secret="your-client-secret",
        dependencies=[Depends(verify_auth)],
        setup_proxies=True,
        setup_fake_dynamic_registration=True,
    )
)
```

#### Proxy Components

The setup creates three proxy endpoints:

1. **Metadata Proxy** at [fastapi_mcp/server.py:280-285]()
   - Fetches metadata from `oauth_metadata_url`
   - Modifies it to include fake registration endpoint if needed
   - Serves at `metadata_path` (default: `/.well-known/oauth-authorization-server`)

2. **Authorize Proxy** at [fastapi_mcp/server.py:286-292]()
   - Proxies authorization requests to `authorize_url`
   - Injects default `audience` and `default_scope` if client doesn't provide them
   - Ensures MCP clients can authenticate properly

3. **Dynamic Registration Endpoint** (optional) at [fastapi_mcp/server.py:293-299]()
   - Implements fake OAuth Dynamic Client Registration (RFC 7591)
   - Returns pre-configured `client_id` and `client_secret`
   - Required by some MCP clients like `npx mcp-remote`

#### Required Fields

When `setup_proxies=True`:
- `client_id` is required ([fastapi_mcp/types.py:360-361]())
- `client_secret` is required if `setup_fake_dynamic_registration=True` ([fastapi_mcp/types.py:363-364]())

#### When to Use

- Your OAuth provider doesn't fully support MCP authentication requirements
- You need to inject default `audience` or `scope` parameters
- You're using MCP clients that require dynamic client registration
- You want fastapi-mcp to handle OAuth compatibility automatically

**Sources:** [fastapi_mcp/server.py:257-300](), [fastapi_mcp/types.py:317-365]()

---

## Validation and Error Handling

The `AuthConfig` class includes comprehensive validation at [fastapi_mcp/types.py:354-366]().

### Validation Rules

```mermaid
graph TD
    AuthConfig["AuthConfig Validation"]
    
    Rule1{{"At least one of:<br/>issuer, custom_oauth_metadata,<br/>or dependencies?"}}
    Rule2{{"setup_proxies = True?"}}
    Rule3{{"client_id provided?"}}
    Rule4{{"setup_fake_dynamic_registration<br/>= True?"}}
    Rule5{{"client_secret provided?"}}
    
    AuthConfig-->Rule1
    Rule1-->|"No"|Error1["ValidationError:<br/>At least one required"]
    Rule1-->|"Yes"|Rule2
    
    Rule2-->|"Yes"|Rule3
    Rule2-->|"No"|Valid["Valid Configuration"]
    
    Rule3-->|"No"|Error2["ValidationError:<br/>client_id required"]
    Rule3-->|"Yes"|Rule4
    
    Rule4-->|"Yes"|Rule5
    Rule4-->|"No"|Valid
    
    Rule5-->|"No"|Error3["ValidationError:<br/>client_secret required"]
    Rule5-->|"Yes"|Valid
```

### Common Validation Errors

| Error | Cause | Solution |
|-------|-------|----------|
| "at least one of 'issuer', 'custom_oauth_metadata' or 'dependencies' is required" | None of the core auth fields provided | Provide at least one authentication configuration |
| "'client_id' is required when 'setup_proxies' is True" | Proxies enabled but no client_id | Add `client_id` to configuration |
| "'client_secret' is required when 'setup_fake_dynamic_registration' is True" | Fake registration enabled but no client_secret | Add `client_secret` to configuration |

**Sources:** [fastapi_mcp/types.py:354-366](), [tests/test_types_validation.py:58-112]()

---

## Complete Example: Auth0 Authentication

This example demonstrates a complete Auth0 integration using Setup Proxies Mode.

```python
from fastapi import FastAPI, Depends, HTTPException, status, Request
from fastapi_mcp import FastApiMCP, AuthConfig
import jwt

# Settings (load from environment variables)
AUTH0_DOMAIN = "your-tenant.auth0.com"
AUTH0_AUDIENCE = "https://your-tenant.auth0.com/api/v2/"
AUTH0_CLIENT_ID = "your-client-id"
AUTH0_CLIENT_SECRET = "your-client-secret"

app = FastAPI()

# Authentication dependency
async def verify_auth(request: Request) -> dict:
    auth_header = request.headers.get("authorization", "")
    if not auth_header.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authorization header"
        )
    
    token = auth_header.split(" ")[1]
    
    # Validate JWT token
    claims = jwt.decode(
        token,
        public_key,  # Your JWKS public key
        algorithms=["RS256"],
        audience=AUTH0_AUDIENCE,
        issuer=f"https://{AUTH0_DOMAIN}/",
    )
    
    return claims

# Protected endpoint
@app.get("/api/protected")
async def protected(claims: dict = Depends(verify_auth)):
    return {
        "message": f"Hello, {claims['sub']}!",
        "user_id": claims["sub"]
    }

# Configure MCP with Auth0
mcp = FastApiMCP(
    app,
    name="MCP With Auth0",
    auth_config=AuthConfig(
        issuer=f"https://{AUTH0_DOMAIN}/",
        authorize_url=f"https://{AUTH0_DOMAIN}/authorize",
        oauth_metadata_url=f"https://{AUTH0_DOMAIN}/.well-known/openid-configuration",
        audience=AUTH0_AUDIENCE,
        client_id=AUTH0_CLIENT_ID,
        client_secret=AUTH0_CLIENT_SECRET,
        dependencies=[Depends(verify_auth)],
        setup_proxies=True,
        setup_fake_dynamic_registration=True,
    ),
)

mcp.mount_http()
```

This configuration:
1. Proxies Auth0's metadata endpoint to make it MCP-compliant
2. Injects default `audience` parameter for clients that don't provide it
3. Sets up fake dynamic registration for MCP clients that require it
4. Reuses the existing `verify_auth` dependency for authentication
5. Forwards the `authorization` header from MCP clients to FastAPI endpoints

**Sources:** [examples/09_auth_example_auth0.py:1-138]()

---

## Testing Authentication

The test suite demonstrates authentication header forwarding at [tests/test_mcp_simple_app.py:252-443]().

### Key Test Scenarios

1. **Authorization Header Passthrough**: Tests that uppercase and lowercase `Authorization` headers are forwarded correctly
2. **Custom Header Passthrough**: Tests that custom headers specified in the allowlist are forwarded
3. **Context Extraction**: Tests that `HTTPRequestInfo` is properly extracted from the MCP request context
4. **Missing Context Handling**: Tests that the system handles missing request context gracefully

### Example Test Pattern

```python
from unittest.mock import patch, MagicMock
from fastapi_mcp.types import HTTPRequestInfo

# Test header forwarding
with patch.object(fastapi_mcp, "_request") as mock_request:
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {"result": "success"}
    mock_request.return_value = mock_response
    
    http_request_info = HTTPRequestInfo(
        method="POST",
        path="/test",
        headers={"Authorization": "Bearer token123"},
        cookies={},
        query_params={},
        body=None,
    )
    
    await fastapi_mcp._execute_api_tool(
        client=fastapi_mcp._http_client,
        tool_name="get_item",
        arguments={"item_id": 1},
        operation_map=fastapi_mcp.operation_map,
        http_request_info=http_request_info,
    )
    
    # Verify headers were forwarded
    headers_arg = mock_request.call_args[0][4]
    assert "Authorization" in headers_arg
    assert headers_arg["Authorization"] == "Bearer token123"
```

**Sources:** [tests/test_mcp_simple_app.py:252-443]()

---

# Page: HTTP Client Configuration

# HTTP Client Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [examples/README.md](examples/README.md)
- [fastapi_mcp/server.py](fastapi_mcp/server.py)
- [fastapi_mcp/transport/http.py](fastapi_mcp/transport/http.py)

</details>



## Purpose and Scope

This document covers the HTTP client used by fastapi-mcp for internal communication between the MCP server and FastAPI endpoints. It explains the default client configuration, customization options, and common use cases for custom clients.

For information about configuring authentication headers forwarded through the HTTP client, see [Authentication Configuration](#3.3). For details about different deployment patterns that affect HTTP client configuration, see [Deployment Patterns](#4).

**Sources:** [README.md:1-118](), [fastapi_mcp/server.py:49-119]()

## Overview

The HTTP client is used internally by the MCP server to execute tool calls by making requests to the corresponding FastAPI endpoints. The client is instantiated during `FastApiMCP` initialization and stored as `_http_client`.

```mermaid
graph LR
    MCPClient["MCP Client/LLM"] -->|"call_tool request"| MCPServer["FastApiMCP.server<br/>(mcp.server.lowlevel.Server)"]
    MCPServer -->|"lookup in operation_map"| Execute["_execute_api_tool()"]
    Execute -->|"HTTP request via"| HTTPClient["_http_client<br/>(httpx.AsyncClient)"]
    HTTPClient -->|"ASGI transport"| FastAPIApp["FastAPI application"]
    FastAPIApp -->|"response"| HTTPClient
    HTTPClient -->|"formatted result"| MCPServer
    MCPServer -->|"TextContent"| MCPClient
```

**Diagram: Internal Request Flow Using HTTP Client**

**Sources:** [fastapi_mcp/server.py:150-186](), [fastapi_mcp/server.py:484-593]()

## Default HTTP Client Configuration

The default HTTP client is created in the `FastApiMCP.__init__` method if no custom client is provided:

| Configuration | Default Value | Purpose |
|---------------|---------------|---------|
| **Client Type** | `httpx.AsyncClient` | Asynchronous HTTP client |
| **Transport** | `httpx.ASGITransport(app=self.fastapi)` | Direct ASGI communication with FastAPI app |
| **Base URL** | `"http://apiserver"` | Virtual base URL for requests |
| **Timeout** | `10.0` seconds | Request timeout |
| **raise_app_exceptions** | `False` | Return error responses instead of raising |

The default configuration is defined at [fastapi_mcp/server.py:115-119]():

```python
self._http_client = http_client or httpx.AsyncClient(
    transport=httpx.ASGITransport(app=self.fastapi, raise_app_exceptions=False),
    base_url=self._base_url,
    timeout=10.0,
)
```

```mermaid
graph TB
    subgraph "Default httpx.AsyncClient Configuration"
        Client["httpx.AsyncClient"]
        Transport["ASGITransport"]
        FastAPIApp["FastAPI application"]
        
        Client -->|"uses"| Transport
        Transport -->|"communicates with"| FastAPIApp
        
        Config1["base_url: 'http://apiserver'"]
        Config2["timeout: 10.0"]
        Config3["raise_app_exceptions: False"]
        
        Client -.->|"configured with"| Config1
        Client -.->|"configured with"| Config2
        Transport -.->|"configured with"| Config3
    end
```

**Diagram: Default HTTP Client Configuration**

**Sources:** [fastapi_mcp/server.py:103-119]()

## ASGITransport: Efficient Internal Communication

The `httpx.ASGITransport` is a key feature that allows the HTTP client to communicate directly with the FastAPI application through its ASGI interface, without requiring actual HTTP network calls.

**Benefits:**
- **No network overhead**: Requests are handled in-process
- **Preserves context**: FastAPI dependencies and middleware work normally
- **Efficient**: No serialization/deserialization of HTTP over the network
- **Unified deployment**: MCP server and FastAPI app run in the same process

The transport parameter is set in [fastapi_mcp/server.py:116]():

```python
transport=httpx.ASGITransport(app=self.fastapi, raise_app_exceptions=False)
```

**Sources:** [fastapi_mcp/server.py:115-119](), [README.md:87-97]()

## Custom HTTP Client Configuration

### Providing a Custom Client

To use a custom HTTP client, pass an `httpx.AsyncClient` instance to the `http_client` parameter during `FastApiMCP` initialization:

```python
import httpx
from fastapi_mcp import FastApiMCP

custom_client = httpx.AsyncClient(
    transport=httpx.ASGITransport(app=app),
    timeout=httpx.Timeout(30.0, connect=5.0),
)

mcp = FastApiMCP(app, http_client=custom_client)
```

The `http_client` parameter is defined at [fastapi_mcp/server.py:49-57]():

```python
http_client: Annotated[
    Optional[httpx.AsyncClient],
    Doc(
        """
        Optional custom HTTP client to use for API calls to the FastAPI app.
        Has to be an instance of `httpx.AsyncClient`.
        """
    ),
] = None,
```

**Sources:** [fastapi_mcp/server.py:49-57](), [fastapi_mcp/server.py:115-119]()

### Requirements for Custom Clients

Custom HTTP clients **must**:
1. Be an instance of `httpx.AsyncClient`
2. Support async/await operations
3. Implement standard HTTP methods (GET, POST, PUT, DELETE, PATCH)

Custom clients **should**:
- Use `httpx.ASGITransport` for same-app deployment (recommended)
- Configure appropriate timeouts for your use case
- Set `raise_app_exceptions=False` on the transport to return error responses

**Sources:** [fastapi_mcp/server.py:49-57](), [fastapi_mcp/server.py:572-593]()

## Configuration Scenarios

### Timeout Configuration

```mermaid
graph TD
    subgraph "Timeout Configuration Options"
        DefaultTimeout["Default: 10.0 seconds<br/>(single value)"]
        CustomTimeout["Custom: httpx.Timeout<br/>(granular control)"]
        
        CustomTimeout -->|"connect"| ConnectTimeout["connect: 5.0<br/>Time to establish connection"]
        CustomTimeout -->|"read"| ReadTimeout["read: 30.0<br/>Time to read response"]
        CustomTimeout -->|"write"| WriteTimeout["write: 10.0<br/>Time to write request"]
        CustomTimeout -->|"pool"| PoolTimeout["pool: 5.0<br/>Time to acquire connection"]
    end
```

**Diagram: Timeout Configuration Options**

**Example: Custom Timeout**

```python
import httpx
from fastapi_mcp import FastApiMCP

# Granular timeout control
timeout_config = httpx.Timeout(
    timeout=30.0,      # Total timeout
    connect=5.0,       # Connection timeout
    read=25.0,         # Read timeout
    write=10.0,        # Write timeout
)

client = httpx.AsyncClient(
    transport=httpx.ASGITransport(app=app),
    timeout=timeout_config,
)

mcp = FastApiMCP(app, http_client=client)
```

**Sources:** [examples/README.md:11]()

### Separate-App Deployment

For separate-app deployment (see [Separate-App Deployment](#4.2)), configure the HTTP client to make actual HTTP requests:

```python
import httpx
from fastapi_mcp import FastApiMCP

# HTTP client for separate server
client = httpx.AsyncClient(
    base_url="https://api.example.com",
    timeout=30.0,
    headers={"X-API-Key": "secret"},  # If needed
)

mcp = FastApiMCP(app, http_client=client)
```

**Note:** When using a custom HTTP client without ASGITransport, the MCP server must make actual network requests to the FastAPI application.

**Sources:** [README.md:95]()

### Custom Transport for Testing

For testing scenarios, you can use a custom transport that mocks responses:

```python
import httpx
from fastapi_mcp import FastApiMCP

# Mock transport for testing
class MockTransport(httpx.AsyncBaseTransport):
    async def handle_async_request(self, request):
        # Return mock responses
        return httpx.Response(200, json={"status": "ok"})

client = httpx.AsyncClient(transport=MockTransport())
mcp = FastApiMCP(app, http_client=client)
```

**Sources:** [fastapi_mcp/server.py:49-57]()

## Request Execution Flow

```mermaid
sequenceDiagram
    participant Tool as "handle_call_tool()"
    participant Execute as "_execute_api_tool()"
    participant Request as "_request()"
    participant Client as "_http_client<br/>(httpx.AsyncClient)"
    participant App as "FastAPI app"
    
    Tool->>Execute: "tool_name, arguments"
    Execute->>Execute: "lookup in operation_map"
    Execute->>Execute: "extract path, method, params"
    Execute->>Execute: "forward allowed headers"
    Execute->>Request: "method, path, query, headers, body"
    
    alt GET request
        Request->>Client: "client.get(path, params, headers)"
    else POST request
        Request->>Client: "client.post(path, params, headers, json)"
    else PUT/DELETE/PATCH
        Request->>Client: "client.{method}(...)"
    end
    
    Client->>App: "ASGI request (if using ASGITransport)"
    App->>Client: "response"
    Client->>Request: "httpx.Response"
    Request->>Execute: "response"
    
    alt Success (2xx-3xx)
        Execute->>Execute: "parse JSON or text"
        Execute->>Tool: "TextContent with result"
    else Error (4xx-5xx)
        Execute->>Execute: "raise Exception"
        Execute->>Tool: "Exception with status code"
    end
```

**Diagram: HTTP Client Request Execution Flow**

**Sources:** [fastapi_mcp/server.py:484-593](), [fastapi_mcp/server.py:572-593]()

## HTTP Methods Supported

The HTTP client supports all standard HTTP methods through the `_request` method at [fastapi_mcp/server.py:572-593]():

| Method | Client Call | Body Support |
|--------|-------------|--------------|
| **GET** | `client.get(path, params, headers)` | No |
| **POST** | `client.post(path, params, headers, json)` | Yes |
| **PUT** | `client.put(path, params, headers, json)` | Yes |
| **DELETE** | `client.delete(path, params, headers)` | No |
| **PATCH** | `client.patch(path, params, headers, json)` | Yes |

All methods support:
- Path parameters (substituted into URL)
- Query parameters (via `params`)
- Headers (via `headers`)
- Request body (for POST/PUT/PATCH via `json`)

**Sources:** [fastapi_mcp/server.py:572-593]()

## Header Forwarding

Headers from the incoming MCP request are forwarded to the FastAPI app through the HTTP client. The `headers` parameter controls which headers are forwarded:

```python
mcp = FastApiMCP(
    app,
    headers=["authorization", "x-api-key", "x-tenant-id"]
)
```

Header forwarding is implemented in [fastapi_mcp/server.py:533-538]():

```python
# Forward headers that are in the allowlist
if http_request_info and http_request_info.headers:
    for name, value in http_request_info.headers.items():
        # case-insensitive check for allowed headers
        if name.lower() in self._forward_headers:
            headers[name] = value
```

The allowlist is stored in `_forward_headers` at [fastapi_mcp/server.py:121]():

```python
self._forward_headers = {h.lower() for h in headers}
```

**Sources:** [fastapi_mcp/server.py:78-86](), [fastapi_mcp/server.py:121](), [fastapi_mcp/server.py:533-538]()

## Error Handling

The HTTP client's error handling is configured via the `raise_app_exceptions` parameter on `ASGITransport`:

```python
httpx.ASGITransport(app=self.fastapi, raise_app_exceptions=False)
```

When `raise_app_exceptions=False`, exceptions in the FastAPI app are returned as HTTP error responses rather than raised as Python exceptions. The MCP server then checks the status code and raises an exception if it's in the 4xx-5xx range:

[fastapi_mcp/server.py:558-561]():

```python
if 400 <= response.status_code < 600:
    raise Exception(
        f"Error calling {tool_name}. Status code: {response.status_code}. Response: {response.text}"
    )
```

**Sources:** [fastapi_mcp/server.py:116](), [fastapi_mcp/server.py:558-561]()

## Code Entity Reference

```mermaid
graph TB
    subgraph "FastApiMCP Class (fastapi_mcp/server.py)"
        Init["__init__()"]
        HTTPClient["_http_client: httpx.AsyncClient"]
        ExecuteAPI["_execute_api_tool()"]
        Request["_request()"]
        ForwardHeaders["_forward_headers: Set[str]"]
        BaseURL["_base_url: str = 'http://apiserver'"]
        
        Init -->|"creates/assigns"| HTTPClient
        Init -->|"initializes"| ForwardHeaders
        Init -->|"sets"| BaseURL
        ExecuteAPI -->|"uses"| HTTPClient
        ExecuteAPI -->|"calls"| Request
        Request -->|"delegates to"| HTTPClient
    end
    
    subgraph "httpx Library"
        AsyncClient["httpx.AsyncClient"]
        ASGITransport["httpx.ASGITransport"]
        Timeout["httpx.Timeout"]
        
        AsyncClient -->|"uses"| ASGITransport
        AsyncClient -->|"configured with"| Timeout
    end
    
    HTTPClient -.->|"is instance of"| AsyncClient
```

**Diagram: HTTP Client Code Entities**

**Sources:** [fastapi_mcp/server.py:49-119](), [fastapi_mcp/server.py:484-593]()

## Related Examples

The repository includes example 7 which demonstrates HTTP timeout configuration:

- **Example 7:** [Configure HTTP Timeout](examples/07_configure_http_timeout_example.py) - Shows how to customize timeout settings

**Sources:** [examples/README.md:1-12]()

---

# Page: Deployment Patterns

# Deployment Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [examples/03_custom_exposed_endpoints_example.py](examples/03_custom_exposed_endpoints_example.py)
- [examples/04_separate_server_example.py](examples/04_separate_server_example.py)

</details>



This document provides an overview of the different architectural patterns available for deploying fastapi-mcp in production environments. It covers the core deployment strategies, transport mounting methods, and lifecycle considerations that apply across all deployment patterns.

For detailed implementation guides for specific patterns, see:
- Same-app deployment: [4.1](#4.1)
- Separate-app deployment: [4.2](#4.2)
- Dynamic route registration: [4.3](#4.3)

For configuration of individual transport protocols, see [Transport Details](#5).

---

## Overview of Deployment Options

The `FastApiMCP` class supports three primary deployment architectures:

| Pattern | Description | Primary Use Case |
|---------|-------------|------------------|
| **Same-App Deployment** | MCP server mounted on the same FastAPI application that contains the API endpoints | Simplest deployment, recommended for most cases |
| **Separate-App Deployment** | MCP server mounted on a different FastAPI application instance, separate from the original API | When API and MCP server need independent scaling, security boundaries, or lifecycle management |
| **Multi-Server Deployment** | Multiple MCP servers (with different configurations) mounted on the same or different applications | Exposing different subsets of endpoints to different clients |

All patterns use the same `FastApiMCP` initialization but differ in how the MCP server is mounted to a FastAPI application.

Sources: [README.md:42-96](), [examples/04_separate_server_example.py:1-35](), [examples/03_custom_exposed_endpoints_example.py:1-72]()

---

## Deployment Architecture Comparison

The following diagram illustrates the architectural differences between same-app and separate-app deployment patterns:

```mermaid
graph TB
    subgraph "Same-App Deployment"
        subgraph "Single Process"
            FastAPIApp1["FastAPI Application<br/>(app)"]
            APIRoutes1["API Routes<br/>/items, /users, etc."]
            MCPEndpoint1["MCP Endpoint<br/>/mcp"]
            
            FastApiMCP1["FastApiMCP Instance"]
            MCPServer1["mcp.server.lowlevel.Server"]
            ASGITransport1["httpx.ASGITransport"]
            
            FastAPIApp1 --> APIRoutes1
            FastAPIApp1 --> MCPEndpoint1
            MCPEndpoint1 --> FastApiMCP1
            FastApiMCP1 --> MCPServer1
            MCPServer1 --> ASGITransport1
            ASGITransport1 -.->|"Internal ASGI calls"| APIRoutes1
        end
        
        Client1["MCP Client/LLM"] --> MCPEndpoint1
        DirectClient1["API Client"] --> APIRoutes1
    end
    
    subgraph "Separate-App Deployment"
        subgraph "Process 1: MCP Server"
            MCPApp["FastAPI Application<br/>(mcp_app)"]
            MCPEndpoint2["MCP Endpoint<br/>/mcp"]
            FastApiMCP2["FastApiMCP Instance"]
            MCPServer2["mcp.server.lowlevel.Server"]
        end
        
        subgraph "Process 2: Original API"
            FastAPIApp2["FastAPI Application<br/>(app)"]
            APIRoutes2["API Routes<br/>/items, /users, etc."]
        end
        
        HTTPClient2["httpx.AsyncClient"]
        
        MCPApp --> MCPEndpoint2
        MCPEndpoint2 --> FastApiMCP2
        FastApiMCP2 --> MCPServer2
        MCPServer2 --> HTTPClient2
        HTTPClient2 -.->|"HTTP calls"| APIRoutes2
        
        Client2["MCP Client/LLM"] --> MCPEndpoint2
        DirectClient2["API Client"] --> APIRoutes2
    end
```

**Key Architectural Differences:**

| Aspect | Same-App | Separate-App |
|--------|----------|--------------|
| **Communication** | ASGI transport (in-process) | HTTP client (network) |
| **Process Isolation** | Single process | Multiple processes |
| **API Exposure** | Both API and MCP exposed | Only MCP exposed (API remains private) |
| **Performance** | Lower latency (no network overhead) | Higher latency (network calls) |
| **Deployment Complexity** | Simpler (single service) | More complex (multiple services) |

Sources: [README.md:42-96](), [examples/04_separate_server_example.py:1-35]()

---

## Transport Mounting Methods

After creating a `FastApiMCP` instance, the MCP server must be mounted to a FastAPI application using one of the transport mounting methods. As of version 0.4.0, there are three mounting methods available:

### mount_http() - Recommended

The `mount_http()` method implements the MCP Streamable HTTP specification and is the recommended approach for production deployments.

```python
mcp = FastApiMCP(app)
mcp.mount_http(
    target_app=None,      # FastAPI app to mount on (defaults to source app)
    mount_path="/mcp"     # Path where MCP endpoint is accessible
)
```

This method provides:
- Stateful HTTP session management via `FastApiHttpSessionManager`
- Compliance with the MCP Streamable HTTP specification
- Modern, standards-based transport

Sources: [README.md:69-82](), [CHANGELOG.md:8-19]()

### mount_sse() - Legacy Support

The `mount_sse()` method implements Server-Sent Events transport for backward compatibility with older MCP clients.

```python
mcp = FastApiMCP(app)
mcp.mount_sse(
    target_app=None,      # FastAPI app to mount on (defaults to source app)
    mount_path="/sse"     # Path where SSE endpoint is accessible
)
```

This method provides:
- SSE-based communication for legacy clients
- Session management via `MemoryObjectSendStream`
- Backward compatibility

Sources: [CHANGELOG.md:8-19]()

### mount() - Deprecated

The `mount()` method is deprecated as of version 0.4.0 and will be removed in a future version. It currently defaults to `mount_http()` behavior.

```python
# Deprecated - use mount_http() or mount_sse() instead
mcp = FastApiMCP(app)
mcp.mount()  # Equivalent to mount_http()
```

Sources: [CHANGELOG.md:14-15]()

### Transport Method Comparison

```mermaid
graph LR
    FastApiMCP["FastApiMCP Instance"]
    
    subgraph "Transport Options"
        HTTP["mount_http()<br/>Streamable HTTP<br/>(Recommended)"]
        SSE["mount_sse()<br/>Server-Sent Events<br/>(Legacy)"]
        Deprecated["mount()<br/>Deprecated<br/>(→ mount_http)"]
    end
    
    subgraph "Session Management"
        HTTPSession["FastApiHttpSessionManager<br/>StreamableHTTPSessionManager"]
        SSESession["FastApiSseTransport<br/>MemoryObjectSendStream"]
    end
    
    subgraph "Protocol Layer"
        MCPServer["mcp.server.lowlevel.Server"]
    end
    
    FastApiMCP -->|"call"| HTTP
    FastApiMCP -->|"call"| SSE
    FastApiMCP -->|"call"| Deprecated
    
    Deprecated -.->|"internally uses"| HTTP
    
    HTTP --> HTTPSession
    SSE --> SSESession
    
    HTTPSession --> MCPServer
    SSESession --> MCPServer
```

Sources: [CHANGELOG.md:8-19]()

---

## Internal Communication via ASGI

A key feature of fastapi-mcp is its use of ASGI transport for internal communication between the MCP server and FastAPI endpoints. This design eliminates network overhead when the MCP server and API are deployed in the same process.

### ASGI Transport Architecture

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Endpoint as "MCP Endpoint<br/>/mcp"
    participant MCPServer as "mcp.server.lowlevel.Server"
    participant Executor as "Tool Executor<br/>fastapi_mcp/execute.py"
    participant ASGITransport as "httpx.ASGITransport"
    participant FastAPI as "FastAPI Route Handler"
    
    Client->>Endpoint: "POST /mcp (call_tool)"
    Endpoint->>MCPServer: "Forward request"
    MCPServer->>Executor: "Execute tool"
    Executor->>ASGITransport: "httpx.AsyncClient request"
    
    Note over ASGITransport,FastAPI: No network I/O -<br/>direct ASGI interface call
    
    ASGITransport->>FastAPI: "ASGI call"
    FastAPI->>ASGITransport: "ASGI response"
    ASGITransport->>Executor: "httpx.Response"
    Executor->>MCPServer: "Tool result"
    MCPServer->>Endpoint: "MCP response"
    Endpoint->>Client: "200 OK"
```

The ASGI transport is configured automatically in same-app deployments by the `FastApiMCP` class. The internal `httpx.AsyncClient` uses `httpx.ASGITransport(app=app)` to communicate directly with the FastAPI application's ASGI interface, bypassing the network stack entirely.

**Benefits:**
- Zero network latency for tool execution
- No need to configure base URLs or ports
- Automatic preservation of ASGI context (request state, dependencies)
- Simplified authentication (headers and context preserved)

Sources: [README.md:88-97]()

---

## Multiple MCP Servers on One Application

It is possible to mount multiple `FastApiMCP` instances on the same FastAPI application, each exposing different subsets of endpoints or using different configurations. This is useful for:

- Exposing different endpoint sets to different clients
- Providing multiple authentication schemes
- Versioning MCP tool APIs

### Multiple Server Architecture

```mermaid
graph TB
    subgraph "FastAPI Application"
        App["FastAPI Instance<br/>(app)"]
        APIRoutes["API Routes"]
    end
    
    subgraph "MCP Server 1"
        MCP1["FastApiMCP<br/>(include_tags=['items'])"]
        Endpoint1["/include-operations-mcp"]
    end
    
    subgraph "MCP Server 2"
        MCP2["FastApiMCP<br/>(exclude_tags=['search'])"]
        Endpoint2["/exclude-operations-mcp"]
    end
    
    subgraph "MCP Server 3"
        MCP3["FastApiMCP<br/>(include_operations=['get_item'])"]
        Endpoint3["/combined-include-mcp"]
    end
    
    APIRoutes -.->|"introspects"| MCP1
    APIRoutes -.->|"introspects"| MCP2
    APIRoutes -.->|"introspects"| MCP3
    
    MCP1 -->|"mount_http(mount_path=...)"| Endpoint1
    MCP2 -->|"mount_http(mount_path=...)"| Endpoint2
    MCP3 -->|"mount_http(mount_path=...)"| Endpoint3
    
    Endpoint1 --> App
    Endpoint2 --> App
    Endpoint3 --> App
    
    Client1["Client A"] --> Endpoint1
    Client2["Client B"] --> Endpoint2
    Client3["Client C"] --> Endpoint3
```

Each `FastApiMCP` instance maintains its own:
- Operation map (filtered endpoints)
- MCP server instance
- Session management
- Configuration (auth, response schemas, etc.)

All instances share the same underlying FastAPI application and can use ASGI transport for internal communication.

Sources: [examples/03_custom_exposed_endpoints_example.py:1-72]()

---

## Lifecycle and Timing Considerations

Understanding the `FastApiMCP` lifecycle is crucial for correct deployment:

### Initialization and Mounting Flow

```mermaid
flowchart TD
    Start["Create FastAPI app<br/>(app = FastAPI())"]
    DefineRoutes["Define API routes<br/>(@app.get, @app.post, etc.)"]
    CreateMCP["Initialize FastApiMCP<br/>(mcp = FastApiMCP(app))"]
    IntrospectOpenAPI["Introspect OpenAPI schema<br/>(convert_openapi_to_mcp_tools)"]
    CreateServer["Create mcp.server.lowlevel.Server<br/>(register tool handlers)"]
    MountTransport["Mount transport<br/>(mount_http or mount_sse)"]
    StartApp["Start FastAPI app<br/>(uvicorn.run)"]
    
    Start --> DefineRoutes
    DefineRoutes --> CreateMCP
    CreateMCP --> IntrospectOpenAPI
    IntrospectOpenAPI --> CreateServer
    CreateServer --> MountTransport
    MountTransport --> StartApp
    
    style CreateMCP fill:#e1f5ff
    style IntrospectOpenAPI fill:#fff4e1
    style MountTransport fill:#ffe1e1
```

**Key Timing Rules:**

| Stage | Timing | Reason |
|-------|--------|--------|
| Route Definition | Before `FastApiMCP()` initialization | OpenAPI schema must be complete for introspection |
| `FastApiMCP()` Initialization | After all routes defined | Converts existing routes to MCP tools |
| `mount_http()` / `mount_sse()` | After initialization, before starting server | Registers transport endpoints on FastAPI app |
| Starting FastAPI | After mounting | Ensures all endpoints (API + MCP) are registered |

### Dynamic Route Registration

If routes are added to the FastAPI application **after** `FastApiMCP` initialization, the `setup_server()` method must be called to refresh the MCP server:

```python
app = FastAPI()

# Initial routes
@app.get("/items")
async def get_items():
    return []

# Initialize MCP
mcp = FastApiMCP(app)
mcp.mount_http()

# Add more routes dynamically
@app.get("/users")
async def get_users():
    return []

# Refresh MCP server to include new routes
mcp.setup_server()
```

The `setup_server()` method:
1. Re-introspects the FastAPI app's OpenAPI schema
2. Regenerates the operation map
3. Re-registers all MCP tool handlers
4. Preserves existing transport mounts

For detailed information on this pattern, see [Dynamic Route Registration](#4.3).

Sources: [CHANGELOG.md:90-92]()

---

## Deployment Pattern Selection Guide

Use this guide to select the appropriate deployment pattern:

```mermaid
flowchart TD
    Start["Need to deploy<br/>fastapi-mcp"]
    
    SameProcess{"API and MCP<br/>in same process?"}
    
    DynamicRoutes{"Routes added<br/>after init?"}
    
    MultipleConfigs{"Multiple MCP<br/>configurations?"}
    
    SameAppSimple["Pattern: Same-App<br/>Simple Deployment<br/>(See 4.1)"]
    
    SameAppDynamic["Pattern: Same-App<br/>with Dynamic Routes<br/>(See 4.3)"]
    
    SameAppMulti["Pattern: Same-App<br/>Multiple MCP Servers<br/>(See 4.1)"]
    
    SeparateApp["Pattern: Separate-App<br/>Deployment<br/>(See 4.2)"]
    
    Start --> SameProcess
    
    SameProcess -->|"Yes"| DynamicRoutes
    SameProcess -->|"No"| SeparateApp
    
    DynamicRoutes -->|"Yes"| SameAppDynamic
    DynamicRoutes -->|"No"| MultipleConfigs
    
    MultipleConfigs -->|"Yes"| SameAppMulti
    MultipleConfigs -->|"No"| SameAppSimple
```

**Pattern Selection Criteria:**

| Choose... | When... | Benefits | Trade-offs |
|-----------|---------|----------|------------|
| **Same-App Simple** | Standard deployment, all routes known at init | Simplest, lowest latency | API and MCP share process resources |
| **Same-App Dynamic** | Routes registered dynamically at runtime | Flexible route registration | Must call `setup_server()` after changes |
| **Same-App Multi** | Different clients need different endpoint subsets | Flexible access control | Multiple MCP server instances in memory |
| **Separate-App** | Independent scaling, security boundaries, or API should not be directly exposed | Process isolation, independent deployment | Network overhead, more complex configuration |

Sources: [README.md:42-96](), [examples/04_separate_server_example.py:1-35](), [examples/03_custom_exposed_endpoints_example.py:1-72]()

---

# Page: Same-App Deployment

# Same-App Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/shared/apps/items.py](examples/shared/apps/items.py)
- [fastapi_mcp/server.py](fastapi_mcp/server.py)
- [fastapi_mcp/transport/http.py](fastapi_mcp/transport/http.py)

</details>



## Purpose and Scope

This page documents the **same-app deployment pattern** for fastapi-mcp, where the MCP server is mounted directly onto the same FastAPI application instance that contains the business logic endpoints. This is the recommended deployment approach for most use cases.

For deploying the MCP server as a separate service, see [Separate-App Deployment](#4.2). For dynamically adding routes after initialization, see [Dynamic Route Registration](#4.3).

**Sources:** [README.md:65-79](), [fastapi_mcp/server.py:22-124]()

---

## Overview

Same-app deployment involves creating a `FastApiMCP` instance with your existing FastAPI application and mounting it directly to that same application. This pattern provides several advantages:

- **Unified Process**: Both the MCP server and FastAPI endpoints run in the same process
- **ASGI Transport**: MCP tool calls communicate with FastAPI endpoints via ASGI, eliminating HTTP overhead
- **Shared Dependencies**: Authentication, middleware, and other FastAPI dependencies work seamlessly
- **Simple Deployment**: No need to manage multiple services or coordinate deployments

**Sources:** [README.md:88-97](), [fastapi_mcp/server.py:312-366]()

---

## Basic Usage

The simplest same-app deployment requires only three lines of code:

```python
from fastapi import FastAPI
from fastapi_mcp import FastApiMCP

app = FastAPI()

# Your existing endpoints
@app.get("/items/")
async def list_items():
    return [{"id": 1, "name": "Item 1"}]

# Create and mount MCP server
mcp = FastApiMCP(app)
mcp.mount_http()  # Mounts at /mcp by default
```

After mounting, the MCP server is accessible at `http://your-domain.com/mcp` and can invoke all FastAPI endpoints as MCP tools.

**Sources:** [README.md:65-82](), [fastapi_mcp/server.py:312-356]()

---

## Architecture Overview

The following diagram illustrates how same-app deployment integrates the MCP server with your FastAPI application:

```mermaid
graph TB
    subgraph "Single FastAPI Process"
        subgraph "FastAPI App Instance"
            AppEndpoints["Business Endpoints<br/>/items/, /users/, etc."]
            AppMiddleware["FastAPI Middleware<br/>Auth, CORS, etc."]
        end
        
        subgraph "FastApiMCP Components"
            MCPInstance["FastApiMCP Instance<br/>Created with app reference"]
            MCPEndpoints["MCP Endpoints<br/>/mcp (HTTP) or /sse (SSE)"]
            MCPServer["mcp.server.lowlevel.Server<br/>Protocol handler"]
            OpMap["Operation Map<br/>tool_name → endpoint mapping"]
        end
        
        subgraph "Internal Communication"
            ASGITransport["httpx.ASGITransport<br/>In-process communication"]
        end
    end
    
    Client["MCP Client<br/>LLM, Desktop App"]
    
    Client -->|"POST /mcp"| MCPEndpoints
    MCPEndpoints --> MCPServer
    MCPServer -->|"call_tool"| OpMap
    OpMap -->|"ASGI call"| ASGITransport
    ASGITransport -->|"invokes"| AppEndpoints
    AppEndpoints -->|"goes through"| AppMiddleware
    AppMiddleware -->|"response"| ASGITransport
    ASGITransport -->|"response"| MCPServer
    MCPServer -->|"MCP result"| Client
    
    MCPInstance -.->|"creates"| MCPServer
    MCPInstance -.->|"builds"| OpMap
    MCPInstance -.->|"mounts"| MCPEndpoints
    MCPInstance -.->|"uses"| ASGITransport
```

**Key Components:**
- **FastAPI App Instance**: The single FastAPI application containing both business endpoints and MCP endpoints
- **FastApiMCP Instance**: Created with `FastApiMCP(app)` and holds references to the MCP server
- **ASGI Transport**: Enables in-process communication without HTTP network calls
- **Operation Map**: Maps MCP tool names to FastAPI operation IDs and endpoint details

**Sources:** [fastapi_mcp/server.py:95-124](), [fastapi_mcp/server.py:484-593]()

---

## Transport Options

FastAPI-MCP supports two transport protocols for same-app deployment. Both mount endpoints on the same FastAPI instance but use different communication patterns.

### HTTP Transport (Recommended)

HTTP transport uses modern streamable HTTP for MCP communication. This is the recommended approach for new deployments.

```python
from fastapi import FastAPI
from fastapi_mcp import FastApiMCP

app = FastAPI()
mcp = FastApiMCP(app)

# Mount HTTP transport at /mcp
mcp.mount_http(mount_path="/mcp")
```

The HTTP transport:
- Creates a single endpoint that handles GET, POST, and DELETE methods
- Supports stateful sessions (optional)
- Uses `StreamableHTTPSessionManager` internally
- Provides better performance for modern clients

**Endpoint Created:**
| Method | Path | Purpose |
|--------|------|---------|
| GET/POST/DELETE | `/mcp` | Handles all MCP protocol messages with session support |

**Sources:** [fastapi_mcp/server.py:312-366](), [fastapi_mcp/transport/http.py:12-137]()

### SSE Transport (Legacy)

SSE (Server-Sent Events) transport is maintained for backward compatibility with older MCP clients.

```python
from fastapi import FastAPI
from fastapi_mcp import FastApiMCP

app = FastAPI()
mcp = FastApiMCP(app)

# Mount SSE transport at /sse
mcp.mount_sse(mount_path="/sse")
```

The SSE transport:
- Creates two endpoints for bidirectional communication
- Uses Server-Sent Events for server-to-client messages
- Uses POST for client-to-server messages
- Implemented via `FastApiSseTransport`

**Endpoints Created:**
| Method | Path | Purpose |
|--------|------|---------|
| GET | `/sse` | SSE connection for server-to-client messages |
| POST | `/sse/messages/` | Client-to-server message endpoint |

**Sources:** [fastapi_mcp/server.py:368-424](), [fastapi_mcp/transport/sse.py:1-220]()

---

## Request Flow with ASGI Transport

The following sequence diagram shows how a tool call flows through the same-app deployment:

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant MCPEndpoint as "MCP Endpoint<br/>/mcp"
    participant SessionMgr as "FastApiHttpSessionManager"
    participant MCPServer as "mcp.server.lowlevel.Server"
    participant ExecuteTool as "_execute_api_tool"
    participant ASGITransport as "httpx.ASGITransport"
    participant FastAPIRoute as "FastAPI Route Handler"
    
    Client->>MCPEndpoint: POST /mcp<br/>call_tool request
    MCPEndpoint->>SessionMgr: handle_fastapi_request()
    SessionMgr->>MCPServer: run() protocol handler
    MCPServer->>ExecuteTool: handle_call_tool(name, args)
    
    Note over ExecuteTool: Lookup operation in<br/>operation_map
    
    ExecuteTool->>ASGITransport: httpx.AsyncClient.request()
    Note over ASGITransport: In-process ASGI call<br/>No network I/O
    ASGITransport->>FastAPIRoute: Invoke endpoint via ASGI
    
    FastAPIRoute->>FastAPIRoute: Execute business logic<br/>Run dependencies (auth, etc.)
    FastAPIRoute-->>ASGITransport: Response data
    ASGITransport-->>ExecuteTool: httpx.Response
    ExecuteTool-->>MCPServer: List[TextContent]
    MCPServer-->>SessionMgr: MCP protocol response
    SessionMgr-->>MCPEndpoint: FastAPI Response
    MCPEndpoint-->>Client: JSON response
```

**Key Points:**
1. MCP endpoints are mounted on the same FastAPI instance via `mount_http()` or `mount_sse()`
2. `httpx.AsyncClient` with `ASGITransport` enables in-process communication
3. No HTTP network calls occur between MCP server and FastAPI endpoints
4. FastAPI dependencies (authentication, validation) execute normally

**Sources:** [fastapi_mcp/server.py:484-570](), [fastapi_mcp/server.py:115-119](), [fastapi_mcp/transport/http.py:80-126]()

---

## Mounting Process Details

The mounting process registers MCP endpoints on your FastAPI application. Here's how it works at the code level:

### HTTP Mounting

```mermaid
graph LR
    subgraph "mount_http() Method"
        A["FastApiMCP.mount_http()"] --> B["Create FastApiHttpSessionManager"]
        B --> C["Register /mcp endpoint<br/>via @router.api_route"]
        C --> D["Setup auth if configured<br/>_setup_auth()"]
        D --> E["Store transport reference<br/>_http_transport"]
    end
    
    subgraph "Endpoint Registration"
        C --> F["handle_mcp_streamable_http()<br/>async function"]
        F --> G["Delegates to<br/>transport.handle_fastapi_request()"]
    end
```

The `mount_http()` method [fastapi_mcp/server.py:312-366]():
1. Normalizes the mount path (ensures leading `/`, removes trailing `/`)
2. Creates a `FastApiHttpSessionManager` wrapping the MCP server
3. Registers an endpoint via `@router.api_route()` decorator
4. Configures authentication dependencies if `auth_config` was provided
5. Stores a reference to the transport for cleanup

**Sources:** [fastapi_mcp/server.py:312-366](), [fastapi_mcp/server.py:231-256]()

### SSE Mounting

```mermaid
graph LR
    subgraph "mount_sse() Method"
        A["FastApiMCP.mount_sse()"] --> B["Create FastApiSseTransport<br/>with messages_path"]
        B --> C["Register GET /sse endpoint<br/>handle_mcp_connection"]
        C --> D["Register POST /sse/messages/<br/>handle_post_message"]
        D --> E["Setup auth if configured<br/>_setup_auth()"]
    end
```

The `mount_sse()` method [fastapi_mcp/server.py:368-424]():
1. Normalizes the mount path
2. Calculates the base path and messages path
3. Creates a `FastApiSseTransport` instance
4. Registers two endpoints (GET for SSE connection, POST for messages)
5. Configures authentication dependencies

**Sources:** [fastapi_mcp/server.py:368-424](), [fastapi_mcp/server.py:188-229]()

---

## Router Flexibility

Both `mount_http()` and `mount_sse()` accept an optional `router` parameter, allowing you to mount the MCP server on:

1. **The same FastAPI instance** (default):
   ```python
   mcp = FastApiMCP(app)
   mcp.mount_http()  # Mounts on app
   ```

2. **A FastAPI APIRouter**:
   ```python
   from fastapi import APIRouter
   
   api_router = APIRouter(prefix="/api/v1")
   mcp = FastApiMCP(app)
   mcp.mount_http(router=api_router)  # Mounts at /api/v1/mcp
   ```

3. **A different FastAPI instance** (hybrid deployment):
   ```python
   api_app = FastAPI()
   mcp_app = FastAPI()
   
   mcp = FastApiMCP(api_app)
   mcp.mount_http(router=mcp_app)  # MCP server on mcp_app, calls api_app
   ```

When mounting to an `APIRouter`, the code automatically re-includes the router in the FastAPI app [fastapi_mcp/server.py:363-364]() to ensure routes are registered.

**Sources:** [fastapi_mcp/server.py:312-366](), [fastapi_mcp/server.py:368-424](), [fastapi_mcp/server.py:346-364]()

---

## Configuration Options

### Mount Path Customization

Both transport methods accept a `mount_path` parameter:

```python
# HTTP transport at custom path
mcp.mount_http(mount_path="/api/mcp")

# SSE transport at custom path
mcp.mount_sse(mount_path="/api/sse")
```

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `router` | `FastAPI \| APIRouter \| None` | `None` | Target router (defaults to the FastAPI instance) |
| `mount_path` | `str` | `"/mcp"` (HTTP) or `"/sse"` (SSE) | Path where MCP endpoints are mounted |

**Sources:** [fastapi_mcp/server.py:312-332](), [fastapi_mcp/server.py:368-388]()

### Authentication Integration

Authentication is configured at the `FastApiMCP` constructor level and automatically applies to mounted endpoints:

```python
from fastapi_mcp import FastApiMCP, AuthConfig

auth_config = AuthConfig(
    version="2025-03-26",
    issuer="https://auth.example.com",
    client_id="your-client-id",
    # ... other auth settings
)

mcp = FastApiMCP(app, auth_config=auth_config)
mcp.mount_http()  # Authentication automatically configured
```

The `_setup_auth()` method [fastapi_mcp/server.py:301-311]() is called during mounting to:
- Set up OAuth proxy endpoints if configured
- Register authentication dependencies
- Configure metadata endpoints

For details on authentication configuration, see [Authentication Configuration](#3.3).

**Sources:** [fastapi_mcp/server.py:74-77](), [fastapi_mcp/server.py:301-311](), [fastapi_mcp/server.py:352-355]()

---

## Benefits of Same-App Deployment

### ASGI Transport Efficiency

The key architectural advantage is the use of `httpx.ASGITransport` [fastapi_mcp/server.py:115-119]():

```python
self._http_client = http_client or httpx.AsyncClient(
    transport=httpx.ASGITransport(app=self.fastapi, raise_app_exceptions=False),
    base_url=self._base_url,
    timeout=10.0,
)
```

This transport:
- Invokes FastAPI endpoints via ASGI protocol directly in-process
- Eliminates HTTP network overhead (no TCP, no serialization over the network)
- Maintains full context including authentication, middleware, and dependencies
- Provides faster execution compared to separate-service deployment

### Unified Dependency Management

FastAPI dependencies work seamlessly because the MCP server and FastAPI endpoints share the same application instance:

```python
from fastapi import Depends, HTTPException

def get_current_user(token: str = Header(...)):
    # Your auth logic
    return user

@app.get("/protected-endpoint")
async def protected_route(user = Depends(get_current_user)):
    # This dependency runs normally when called via MCP tools
    return {"user": user.name}
```

The dependency injection system executes identically whether the endpoint is called:
- Directly via HTTP
- Via an MCP tool call through the same-app deployment

**Sources:** [fastapi_mcp/server.py:533-538](), [README.md:88-97]()

### Simplified Infrastructure

Same-app deployment requires only:
- Single process to manage
- One service to deploy and scale
- Unified logging and monitoring
- Single authentication configuration
- No service discovery or inter-service communication

**Sources:** [README.md:42](), [README.md:88-97]()

---

## Practical Example

Here's a complete example demonstrating same-app deployment with both transports:

```python
from fastapi import FastAPI, HTTPException, Depends
from fastapi_mcp import FastApiMCP
from pydantic import BaseModel

# Create FastAPI app with business logic
app = FastAPI(title="Items API", version="1.0.0")

class Item(BaseModel):
    id: int
    name: str
    price: float

items_db = {}

@app.get("/items/{item_id}")
async def get_item(item_id: int):
    if item_id not in items_db:
        raise HTTPException(status_code=404, detail="Item not found")
    return items_db[item_id]

@app.post("/items/")
async def create_item(item: Item):
    items_db[item.id] = item
    return item

# Add MCP server to the same app
mcp = FastApiMCP(app)

# Mount HTTP transport (recommended)
mcp.mount_http(mount_path="/mcp")

# Optionally also mount SSE transport for legacy clients
mcp.mount_sse(mount_path="/sse")

# The app now has:
# - Business endpoints: /items/{item_id}, /items/
# - MCP HTTP endpoint: /mcp
# - MCP SSE endpoints: /sse, /sse/messages/
```

Run with:
```bash
uvicorn main:app --host 0.0.0.0 --port 8000
```

The MCP server is now accessible at:
- HTTP transport: `http://localhost:8000/mcp`
- SSE transport: `http://localhost:8000/sse`

**Sources:** [examples/shared/apps/items.py:1-126](), [README.md:65-82]()

---

## Summary

Same-app deployment is the recommended pattern for integrating fastapi-mcp into your FastAPI applications because it:

1. **Minimizes Complexity**: Single service to deploy and manage
2. **Maximizes Performance**: ASGI transport eliminates network overhead
3. **Preserves FastAPI Features**: Dependencies, middleware, and auth work unchanged
4. **Simplifies Development**: No need to coordinate multiple services

The pattern is implemented through:
- `FastApiMCP(app)` - Create MCP server from FastAPI instance
- `mcp.mount_http()` - Mount modern HTTP transport (recommended)
- `mcp.mount_sse()` - Mount legacy SSE transport (optional)

For scenarios requiring physical service separation, see [Separate-App Deployment](#4.2).

**Sources:** [fastapi_mcp/server.py:22-124](), [fastapi_mcp/server.py:312-482](), [README.md:65-97]()

---

# Page: Separate-App Deployment

# Separate-App Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/03_custom_exposed_endpoints_example.py](examples/03_custom_exposed_endpoints_example.py)
- [examples/04_separate_server_example.py](examples/04_separate_server_example.py)
- [fastapi_mcp/server.py](fastapi_mcp/server.py)
- [fastapi_mcp/transport/http.py](fastapi_mcp/transport/http.py)

</details>



This document explains how to deploy FastAPI-MCP in a separate FastAPI application from your main API. This deployment architecture creates a clear separation between your API service and the MCP (Model Context Protocol) service that exposes your API endpoints as MCP tools. For information about deploying MCP within the same application, see [Same-App Deployment](#4.1).

## Architecture Overview

In separate-app deployment, we create two distinct FastAPI applications:
1. The **API application** - contains your actual API endpoints
2. The **MCP application** - hosts the MCP server that exposes your API endpoints as MCP tools

The MCP application communicates with the API application via HTTP requests, using the `base_url` parameter to specify where the API is hosted.

```mermaid
flowchart LR
    subgraph "API App"
        FastAPIApp["FastAPI API App"]
        Endpoints["API Endpoints"]
        FastAPIApp --> Endpoints
    end

    subgraph "MCP App"
        MCPApp["FastAPI MCP App"] 
        FastApiMCP["FastApiMCP Instance"]
        MCPServer["MCP Server"]
        MCPApp --> FastApiMCP
        FastApiMCP --> MCPServer
    end

    Client[/"MCP Client (LLM)"/]
    
    FastApiMCP -.->|"HTTP requests to base_url"| Endpoints
    Client <-->|"SSE Connection"| MCPServer
```

Sources: [examples/separate_server_example.py:18-27]()

## Implementation Steps

### 1. Create Your API Application

This is your regular FastAPI application with all your API endpoints defined:

```python
# API app with endpoints
api_app = FastAPI()

@api_app.get("/items/", operation_id="list_items")
def list_items():
    return {"items": ["item1", "item2"]}

# ... more endpoints
```

### 2. Create a Separate MCP Application

Create a new FastAPI application that will host the MCP server:

```python
# A separate app for the MCP server
mcp_app = FastAPI()
```

Sources: [examples/separate_server_example.py:26]()

### 3. Create and Configure FastApiMCP

Create a FastApiMCP instance that references your API application, with the crucial `base_url` parameter that tells the MCP server where to find your API:

```mermaid
sequenceDiagram
    participant MCPClient as "MCP Client (LLM)"
    participant MCPServer as "MCP Server"
    participant APIApp as "API Application"
    
    MCPClient->>MCPServer: Request to execute API tool
    MCPServer->>APIApp: HTTP request to base_url
    APIApp-->>MCPServer: HTTP response
    MCPServer-->>MCPClient: Tool result
```

```python
# Create FastApiMCP instance that references the API app
mcp = FastApiMCP(
    api_app,
    base_url="http://api-host:8001",  # URL where the API app is running
)
```

The `base_url` parameter is critical as it tells the MCP server where to send API requests when tools are called by MCP clients. Without the correct `base_url`, the MCP server wouldn't know how to reach your API endpoints.

Sources: [examples/separate_server_example.py:19-23](), [README.md:163-192]()

### 4. Mount the MCP Server

Mount the MCP server to your separate MCP application:

```python
# Mount the MCP server to the separate app
mcp.mount(mcp_app)
```

By default, this mounts the MCP server at the `/mcp` path on your MCP application. You can customize this by providing a different `mount_path`:

```python
# Mount with custom path
mcp.mount(mcp_app, mount_path="/my-mcp")
```

Sources: [examples/separate_server_example.py:27]()

## Running the Separate Applications

You need to run both applications separately:

```python
# Run the API app
uvicorn main:api_app --host api-host --port 8001

# Run the MCP app
uvicorn main:mcp_app --host mcp-host --port 8000
```

In a production environment, these could be deployed as two separate services, potentially on different servers or containers.

You can also run both applications in the same script using `asyncio` as shown in the example:

```mermaid
flowchart TD
    Start["Start Application"] --> Async["asyncio.gather()"]
    Async --> API["Run API App<br>(uvicorn.run(api_app))"]
    Async --> MCP["Run MCP App<br>(uvicorn.run(mcp_app))"]
    API --> End["Both services running<br>simultaneously"]
    MCP --> End
```

Sources: [examples/separate_server_example.py:30-44]()

## Benefits and Considerations

### Benefits of Separate-App Deployment

1. **Isolation**: Clear separation of concerns between your API and MCP services
2. **Independent scaling**: Scale each application according to its specific load requirements
3. **Security**: Add additional security layers between the MCP interface and your core API
4. **Deployment flexibility**: Deploy the MCP server in a different environment than your API

### Important Considerations

1. **Network latency**: Additional network hops between the MCP server and API can introduce latency
2. **Configuration complexity**: Need to manage two separate applications and ensure proper communication
3. **Base URL configuration**: Must correctly configure the `base_url` to ensure the MCP server can reach the API
4. **Authentication**: Consider how the MCP server will authenticate with the API if required

## Complete Example

Here's a walkthrough of the complete separate-app deployment example:

1. Define your API application (this is assumed to be already created)
2. Create an MCP application
3. Configure FastApiMCP to use the API application
4. Run both applications

```python
from fastapi import FastAPI
import asyncio
import uvicorn

# Import your existing API app
from examples.shared.apps import items

# Create FastApiMCP instance
mcp = FastApiMCP(
    items.app,
    base_url=f"http://localhost:8001",  # API app URL
)

# Create and configure separate MCP app
mcp_app = FastAPI()
mcp.mount(mcp_app)

# Run functions for each app
def run_items_app():
    uvicorn.run(items.app, port=8001)

def run_mcp_app():
    uvicorn.run(mcp_app, port=8000)

# Run both apps concurrently
async def main():
    await asyncio.gather(
        asyncio.to_thread(run_items_app), 
        asyncio.to_thread(run_mcp_app)
    )

if __name__ == "__main__":
    asyncio.run(main())
```

Sources: [examples/separate_server_example.py:1-44]()

## Common Issues and Troubleshooting

1. **MCP server can't reach API endpoints**: Ensure that the `base_url` is correctly set and accessible from the MCP server
2. **Tool execution errors**: Verify that both applications are running and can communicate with each other
3. **Missing tools**: If you add new endpoints to the API app after creating the MCP server, you'll need to call `mcp.setup_server()` to refresh the available tools

Sources: [examples/reregister_tools_example.py:21-29](), [README.md:194-216]()

---

# Page: Dynamic Route Registration

# Dynamic Route Registration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [examples/shared/apps/items.py](examples/shared/apps/items.py)
- [fastapi_mcp/server.py](fastapi_mcp/server.py)
- [fastapi_mcp/transport/http.py](fastapi_mcp/transport/http.py)

</details>



This page describes how to add FastAPI routes after the MCP server has been initialized, and how to refresh the MCP server to expose those new routes as tools. For information about different deployment architectures, see [Deployment Patterns](#4). For basic setup where routes are defined before MCP initialization, see [Same-App Deployment](#4.1).

## Purpose and Scope

The `setup_server()` method allows the MCP server to be refreshed after new routes have been added to the FastAPI application. This is particularly useful when:

- Routes are registered dynamically at runtime
- You need to hot-reload route definitions without restarting the server
- Routes are conditionally added based on configuration or external factors
- You're using plugins or extensions that register routes after application startup

**Sources:** [fastapi_mcp/server.py:126-186](), [CHANGELOG.md:91]()

## The Problem

By default, `FastApiMCP` inspects the FastAPI application's routes during initialization (`__init__`) and converts them to MCP tools. If routes are added to the FastAPI app after the `FastApiMCP` instance is created, those new routes will not be available as MCP tools.

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant FastAPI as "FastAPI App"
    participant MCP as "FastApiMCP"
    participant Tools as "MCP Tools"

    Dev->>FastAPI: "Create app = FastAPI()"
    Dev->>FastAPI: "Define initial routes"
    Dev->>MCP: "mcp = FastApiMCP(app)"
    MCP->>FastAPI: "Introspect routes"
    FastAPI-->>MCP: "Route definitions"
    MCP->>Tools: "Convert to MCP tools"
    Note over Tools: "Only initial routes<br/>are available"
    
    Dev->>FastAPI: "Add new route dynamically"
    Note over MCP,Tools: "New route NOT available<br/>as MCP tool yet"
```

**Sources:** [fastapi_mcp/server.py:27-124]()

## The Solution: `setup_server()`

The `setup_server()` method re-introspects the FastAPI application and regenerates all MCP tools. This method is automatically called once during initialization, but can be manually invoked whenever routes are added.

### Technical Flow

```mermaid
flowchart TD
    A["setup_server() called"] --> B["get_openapi() from FastAPI"]
    B --> C["convert_openapi_to_mcp_tools()"]
    C --> D["Filter tools based on config"]
    D --> E["Create new Server instance"]
    E --> F["Register list_tools handler"]
    E --> G["Register call_tool handler"]
    F --> H["Update self.server"]
    G --> H
    H --> I["MCP tools refreshed"]
    
    B --> |"routes parameter"| J["self.fastapi.routes"]
    C --> |"generates"| K["self.tools, self.operation_map"]
    D --> |"applies"| L["include/exclude filters"]
```

**Sources:** [fastapi_mcp/server.py:126-186]()

## Core Components

### Method Signature

The `setup_server()` method takes no parameters and returns `None`. It operates on the instance's configuration set during `__init__`.

[fastapi_mcp/server.py:126]()

### What Gets Updated

| Component | Type | Description |
|-----------|------|-------------|
| `self.tools` | `List[types.Tool]` | List of MCP tools generated from FastAPI routes |
| `self.operation_map` | `Dict[str, Dict[str, Any]]` | Maps operation IDs to HTTP details (method, path, parameters) |
| `self.server` | `Server` | New MCP server instance with updated handlers |

**Sources:** [fastapi_mcp/server.py:95-97](), [fastapi_mcp/server.py:135-186]()

### Operations Performed

```mermaid
graph TB
    subgraph "OpenAPI Introspection"
        A["fastapi.routes"] --> B["get_openapi()"]
        B --> C["openapi_schema"]
    end
    
    subgraph "Tool Conversion"
        C --> D["convert_openapi_to_mcp_tools()"]
        D --> E["all_tools"]
        D --> F["operation_map"]
    end
    
    subgraph "Filtering"
        E --> G["_filter_tools()"]
        G --> |"applies"| H["include_operations"]
        G --> |"applies"| I["exclude_operations"]
        G --> |"applies"| J["include_tags"]
        G --> |"applies"| K["exclude_tags"]
        G --> L["filtered tools"]
    end
    
    subgraph "Server Registration"
        L --> M["Create Server(name, description)"]
        M --> N["Register @list_tools handler"]
        M --> O["Register @call_tool handler"]
        N --> P["self.server"]
        O --> P
    end
```

**Sources:** [fastapi_mcp/server.py:127-186](), [fastapi_mcp/server.py:594-656]()

## Usage Pattern

### Basic Example

```python
from fastapi import FastAPI
from fastapi_mcp import FastApiMCP

# Create FastAPI app with initial routes
app = FastAPI()

@app.get("/initial")
async def initial_route():
    return {"message": "Initial route"}

# Create MCP server (calls setup_server internally)
mcp = FastApiMCP(app)
mcp.mount_http()

# Add new routes dynamically
@app.post("/dynamic")
async def dynamic_route(data: dict):
    return {"received": data}

# Refresh MCP server to include new routes
mcp.setup_server()
```

After calling `setup_server()`, the new `/dynamic` route will be available as an MCP tool.

**Sources:** [fastapi_mcp/server.py:124](), [fastapi_mcp/server.py:126-186]()

### With APIRouter

```python
from fastapi import FastAPI, APIRouter
from fastapi_mcp import FastApiMCP

app = FastAPI()
mcp = FastApiMCP(app)

# Add router dynamically
dynamic_router = APIRouter(prefix="/api")

@dynamic_router.get("/items")
async def get_items():
    return []

app.include_router(dynamic_router)

# Refresh to expose new routes
mcp.setup_server()
mcp.mount_http()
```

**Sources:** [fastapi_mcp/server.py:126-186](), [examples/shared/apps/items.py:1-126]()

## Integration with Mount Methods

The `setup_server()` method must be called **before** mounting the transport endpoints. However, if you've already mounted, the existing transport will continue using the old server instance until you re-mount.

```mermaid
sequenceDiagram
    participant App as "FastAPI App"
    participant MCP as "FastApiMCP"
    participant Transport as "Transport Layer"
    participant Server as "MCP Server Instance"

    Note over App,Server: "Initial Setup"
    App->>MCP: "FastApiMCP(app)"
    MCP->>MCP: "setup_server() (automatic)"
    MCP->>Server: "Create server with routes"
    MCP->>Transport: "mount_http()"
    Transport->>Server: "Reference to server"
    
    Note over App,Server: "Dynamic Route Addition"
    App->>App: "Add new routes"
    App->>MCP: "setup_server()"
    MCP->>Server: "Create NEW server"
    Note over Transport: "Still references OLD server"
    
    Note over App,Server: "Option 1: No re-mount"
    Note over Transport,Server: "Stale server continues serving"
    
    Note over App,Server: "Option 2: Re-mount (not recommended)"
    MCP->>Transport: "mount_http() again"
    Note over Transport: "Duplicate endpoints created"
```

**Sources:** [fastapi_mcp/server.py:312-366](), [fastapi_mcp/server.py:368-424]()

## Important Considerations

### Server Instance Replacement

Each call to `setup_server()` creates a **new** `mcp.server.lowlevel.Server` instance. The old server instance is replaced, but existing transport handlers still reference the old instance.

[fastapi_mcp/server.py:144](), [fastapi_mcp/server.py:186]()

### Transport Handlers

If you've already called `mount_http()` or `mount_sse()`, the mounted endpoints will continue using the **old** server instance. To use the refreshed server:

1. **Option 1 (Recommended):** Call `setup_server()` before any mounting
2. **Option 2 (Not recommended):** Re-mount after refresh (this creates duplicate endpoints)
3. **Option 3:** Restart the application

**Sources:** [fastapi_mcp/server.py:312-366](), [fastapi_mcp/server.py:368-424]()

### Filtering Configuration Preserved

The filtering configuration set during initialization (`include_operations`, `exclude_operations`, `include_tags`, `exclude_tags`) is preserved across `setup_server()` calls.

```mermaid
graph LR
    A["__init__ sets:<br/>_include_operations<br/>_exclude_operations<br/>_include_tags<br/>_exclude_tags"] --> B["setup_server()"]
    B --> C["Reads filters from<br/>instance variables"]
    C --> D["Applies same filters<br/>to new tools"]
```

**Sources:** [fastapi_mcp/server.py:106-109](), [fastapi_mcp/server.py:141-142](), [fastapi_mcp/server.py:594-656]()

### HTTP Client Instance

The `self._http_client` instance used for executing tools via ASGI transport is **not** recreated. The same HTTP client is reused across `setup_server()` calls.

**Sources:** [fastapi_mcp/server.py:115-119](), [fastapi_mcp/server.py:179]()

## Recommended Pattern

For applications that need dynamic route registration:

1. Create the `FastApiMCP` instance early in application lifecycle
2. Register all dynamic routes
3. Call `setup_server()` after routes are added
4. Mount the transport endpoints once
5. Start the server

```python
from fastapi import FastAPI
from fastapi_mcp import FastApiMCP

app = FastAPI()

# Create MCP instance (automatic setup_server call)
mcp = FastApiMCP(app)

# Register initial routes
@app.get("/static")
async def static_route():
    return {"type": "static"}

# Add dynamic routes based on config
if config.enable_feature_x:
    @app.get("/feature-x")
    async def feature_x():
        return {"feature": "x"}

# Refresh to include all routes
mcp.setup_server()

# Mount once after all routes are ready
mcp.mount_http()
```

**Sources:** [fastapi_mcp/server.py:126-186](), [fastapi_mcp/server.py:312-366]()

## Limitations

### Cannot Update After Mount

Once transport handlers are registered via `mount_http()` or `mount_sse()`, calling `setup_server()` will not update the already-mounted endpoints. They continue referencing the old server instance.

### No Partial Refresh

`setup_server()` performs a complete refresh of all tools. It's not possible to add or remove individual tools without regenerating the entire tool set.

### Operation Map Synchronization

The `operation_map` dictionary must stay synchronized with the `tools` list. Filtering operations update both structures together to maintain consistency.

**Sources:** [fastapi_mcp/server.py:648-655]()

## Example: Plugin System

A practical use case is a plugin system where routes are loaded dynamically:

```python
from fastapi import FastAPI, APIRouter
from fastapi_mcp import FastApiMCP
import importlib

app = FastAPI()
mcp = FastApiMCP(app)

# Load plugins dynamically
plugins = ["plugin_a", "plugin_b", "plugin_c"]
for plugin_name in plugins:
    plugin = importlib.import_module(f"plugins.{plugin_name}")
    router = plugin.create_router()
    app.include_router(router, prefix=f"/{plugin_name}")

# Refresh MCP to include all plugin routes
mcp.setup_server()

# Mount transport
mcp.mount_http()
```

This pattern ensures all dynamically loaded routes are exposed as MCP tools.

**Sources:** [fastapi_mcp/server.py:126-186]()

## Internal Implementation Details

### OpenAPI Schema Generation

The method uses FastAPI's `get_openapi()` utility to introspect routes:

```python
openapi_schema = get_openapi(
    title=self.fastapi.title,
    version=self.fastapi.version,
    openapi_version=self.fastapi.openapi_version,
    description=self.fastapi.description,
    routes=self.fastapi.routes,
)
```

This captures all currently registered routes in `self.fastapi.routes`.

**Sources:** [fastapi_mcp/server.py:127-133]()

### Tool Conversion

The OpenAPI schema is converted to MCP tools using `convert_openapi_to_mcp_tools()`:

```python
all_tools, self.operation_map = convert_openapi_to_mcp_tools(
    openapi_schema,
    describe_all_responses=self._describe_all_responses,
    describe_full_response_schema=self._describe_full_response_schema,
)
```

This generates both the tools list and the operation map used for execution.

**Sources:** [fastapi_mcp/server.py:135-139]()

### Handler Registration

New handlers are registered on the fresh server instance:

```python
@mcp_server.list_tools()
async def handle_list_tools() -> List[types.Tool]:
    return self.tools

@mcp_server.call_tool()
async def handle_call_tool(name: str, arguments: Dict[str, Any]) -> ...:
    # Tool execution logic
    ...
```

These closures capture the new `self.tools` and `self.operation_map`.

**Sources:** [fastapi_mcp/server.py:146-184]()

---

# Page: Transport Details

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

# Page: HTTP Transport (Recommended)

# HTTP Transport (Recommended)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [fastapi_mcp/server.py](fastapi_mcp/server.py)
- [fastapi_mcp/transport/http.py](fastapi_mcp/transport/http.py)
- [tests/test_http_real_transport.py](tests/test_http_real_transport.py)

</details>



This page documents the HTTP transport implementation for fastapi-mcp, which is the recommended transport mechanism for MCP communication. HTTP transport provides a modern, streamable approach to MCP protocol communication with stateful session management.

For information about the legacy SSE transport, see [SSE Transport (Legacy)](#5.2). For general transport architecture concepts, see [Transport Layer Architecture](#2.3).

---

## Overview

The HTTP transport is implemented via the `FastApiHttpSessionManager` class, which provides a FastAPI-native wrapper around the MCP SDK's `StreamableHTTPSessionManager`. This transport was introduced in version 0.4.0 and is now the recommended approach for MCP communication, following the MCP specification that positions HTTP as the standard protocol.

**Key characteristics:**
- Single endpoint handling all MCP operations (default: `/mcp`)
- Stateful session management with optional sessions
- JSON response format by default
- Supports GET, POST, and DELETE HTTP methods
- Lazy initialization of the underlying session manager

Sources: [CHANGELOG.md:8-19](), [fastapi_mcp/transport/http.py:1-137]()

---

## Architecture

### Component Structure

```mermaid
graph TB
    subgraph "FastAPI Layer"
        Request["FastAPI Request<br/>(HTTP request)"]
        Response["FastAPI Response<br/>(HTTP response)"]
    end
    
    subgraph "FastApiHttpSessionManager"
        Manager["FastApiHttpSessionManager"]
        StartupLock["_startup_lock<br/>(asyncio.Lock)"]
        ManagerTask["_manager_task<br/>(Background asyncio.Task)"]
    end
    
    subgraph "MCP SDK Layer"
        SessionManager["StreamableHTTPSessionManager<br/>(from mcp.server)"]
        EventStore["EventStore<br/>(Optional)"]
    end
    
    subgraph "Protocol Layer"
        MCPServer["mcp.server.lowlevel.Server<br/>(MCP Protocol Handler)"]
    end
    
    Request -->|"handle_fastapi_request()"| Manager
    Manager -->|"lazy init via"| StartupLock
    Manager -->|"delegates to"| SessionManager
    Manager -->|"manages"| ManagerTask
    Manager -->|"converts ASGI"| Response
    
    SessionManager -->|"uses"| EventStore
    SessionManager -->|"wraps"| MCPServer
    ManagerTask -->|"runs"| SessionManager
    
    Response -->|"returns to client"| Request
```

**FastApiHttpSessionManager** (`fastapi_mcp/transport/http.py`)
- Wraps `StreamableHTTPSessionManager` from the MCP SDK
- Provides lazy initialization to start session manager on first request
- Converts between FastAPI Request/Response and ASGI scope/receive/send
- Manages background task for session manager lifecycle

Sources: [fastapi_mcp/transport/http.py:12-137]()

### Lazy Initialization Pattern

The HTTP transport uses lazy initialization to start the session manager only when the first request arrives:

```mermaid
sequenceDiagram
    participant Client
    participant Handler as "handle_fastapi_request()"
    participant Ensure as "_ensure_session_manager_started()"
    participant Lock as "_startup_lock"
    participant Manager as "StreamableHTTPSessionManager"
    participant Task as "Background Task"
    
    Client->>Handler: First Request
    Handler->>Ensure: Check if started
    Ensure->>Lock: Acquire lock
    Lock->>Ensure: Lock acquired
    Ensure->>Manager: Create StreamableHTTPSessionManager
    Ensure->>Task: Start run_session_manager() task
    Task->>Manager: Run manager.run()
    Manager-->>Task: Manager running
    Ensure->>Lock: Release lock
    Ensure-->>Handler: Manager ready
    Handler->>Manager: Delegate request
    Manager-->>Handler: Response
    Handler-->>Client: Return response
    
    Note over Client,Task: Subsequent requests skip initialization
    Client->>Handler: Second Request
    Handler->>Ensure: Check if started (already true)
    Ensure-->>Handler: Already started
    Handler->>Manager: Delegate request
    Manager-->>Handler: Response
    Handler-->>Client: Return response
```

The initialization process:
1. First request triggers `_ensure_session_manager_started()`
2. Acquires `_startup_lock` to prevent concurrent initialization
3. Creates `StreamableHTTPSessionManager` with configuration
4. Starts background task running the session manager
5. Sets `_manager_started` flag to true
6. Subsequent requests bypass initialization

Sources: [fastapi_mcp/transport/http.py:33-79]()

---

## Endpoint Registration

### Mount Point Configuration

The HTTP transport is mounted via the `mount_http()` method in the `FastApiMCP` class:

```mermaid
graph LR
    FastApiMCP["FastApiMCP"]
    Router["FastAPI or APIRouter"]
    HTTPTransport["FastApiHttpSessionManager"]
    Endpoint["POST/GET/DELETE /mcp"]
    
    FastApiMCP -->|"mount_http(router, mount_path)"| Router
    FastApiMCP -->|"creates"| HTTPTransport
    FastApiMCP -->|"registers"| Endpoint
    
    Router -->|"hosts"| Endpoint
    Endpoint -->|"delegates to"| HTTPTransport
```

**Registration Flow:**
1. Call `mcp.mount_http(router=None, mount_path="/mcp")`
2. Method normalizes mount path (adds leading `/`, removes trailing `/`)
3. Creates `FastApiHttpSessionManager` instance
4. Registers single endpoint using `@router.api_route()`
5. Endpoint accepts GET, POST, DELETE methods
6. Endpoint set to `include_in_schema=False` (not shown in OpenAPI docs)

Sources: [fastapi_mcp/server.py:312-366]()

### Endpoint Handler

The registered endpoint handler:

| Aspect | Value |
|--------|-------|
| **Path** | Configurable via `mount_path` (default: `/mcp`) |
| **Methods** | GET, POST, DELETE |
| **Operation ID** | `mcp_http` |
| **Schema Inclusion** | Excluded (`include_in_schema=False`) |
| **Dependencies** | Optional auth dependencies from `AuthConfig` |
| **Handler Function** | `handle_mcp_streamable_http()` |

The handler function delegates to `transport.handle_fastapi_request()`:

```python
@router.api_route(
    mount_path,
    methods=["GET", "POST", "DELETE"],
    include_in_schema=False,
    operation_id="mcp_http",
    dependencies=dependencies,
)
async def handle_mcp_streamable_http(request: Request):
    return await transport.handle_fastapi_request(request)
```

Sources: [fastapi_mcp/server.py:231-256]()

---

## Protocol Flow

### Session Lifecycle

HTTP transport supports stateful sessions. The MCP session ID is managed via the `mcp-session-id` header:

```mermaid
sequenceDiagram
    participant Client
    participant Endpoint as "/mcp Endpoint"
    participant SessionMgr as "StreamableHTTPSessionManager"
    participant Server as "MCP Server"
    
    Note over Client,Server: Initialize Session
    Client->>Endpoint: POST /mcp<br/>initialize request<br/>(no session ID)
    Endpoint->>SessionMgr: handle_request()
    SessionMgr->>Server: Process initialize
    Server-->>SessionMgr: Initialize result
    SessionMgr-->>Endpoint: Response with mcp-session-id header
    Endpoint-->>Client: 200 OK + session ID
    
    Note over Client,Server: Send Notification
    Client->>Endpoint: POST /mcp<br/>notifications/initialized<br/>(with session ID header)
    Endpoint->>SessionMgr: handle_request()
    SessionMgr->>Server: Process notification
    Server-->>SessionMgr: Notification processed
    SessionMgr-->>Endpoint: 202 Accepted (empty body)
    Endpoint-->>Client: 202 Accepted
    
    Note over Client,Server: List Tools
    Client->>Endpoint: POST /mcp<br/>tools/list<br/>(with session ID header)
    Endpoint->>SessionMgr: handle_request()
    SessionMgr->>Server: Process tools/list
    Server-->>SessionMgr: List of tools
    SessionMgr-->>Endpoint: JSON response
    Endpoint-->>Client: 200 OK + tools list
    
    Note over Client,Server: Call Tool
    Client->>Endpoint: POST /mcp<br/>tools/call<br/>(with session ID header)
    Endpoint->>SessionMgr: handle_request()
    SessionMgr->>Server: Process tools/call
    Server-->>SessionMgr: Tool result
    SessionMgr-->>Endpoint: JSON response
    Endpoint-->>Client: 200 OK + tool result
```

**Session ID Behavior:**
- Server generates session ID on first `initialize` request
- Returned in `mcp-session-id` response header
- Client includes in subsequent requests via `mcp-session-id` request header
- Sessions are stateful but optional per MCP spec

Sources: [tests/test_http_real_transport.py:140-308]()

### Request Processing

The `handle_fastapi_request()` method converts between FastAPI and ASGI:

```mermaid
flowchart TD
    Start["FastAPI Request arrives"]
    EnsureStarted["_ensure_session_manager_started()"]
    CreateVars["Initialize response variables:<br/>status=200, headers=[], body=b''"]
    DefineCallback["Define send_callback()<br/>to capture ASGI response"]
    Delegate["session_manager.handle_request(<br/>scope, receive, send_callback)"]
    CaptureStart["send_callback captures<br/>http.response.start"]
    CaptureBody["send_callback captures<br/>http.response.body"]
    Convert["Convert ASGI to FastAPI Response"]
    Return["Return FastAPI Response"]
    Error["HTTPException(500)"]
    
    Start --> EnsureStarted
    EnsureStarted --> CreateVars
    CreateVars --> DefineCallback
    DefineCallback --> Delegate
    Delegate -->|"Success"| CaptureStart
    Delegate -->|"Exception"| Error
    CaptureStart --> CaptureBody
    CaptureBody --> Convert
    Convert --> Return
```

**Response Capture Mechanism:**

The handler uses a callback function to capture the ASGI response:

| ASGI Message Type | Action |
|-------------------|--------|
| `http.response.start` | Extract status code and headers |
| `http.response.body` | Accumulate response body bytes |

The captured data is then converted to a FastAPI `Response` object with:
- Status code from `message["status"]`
- Headers converted from bytes to string dict
- Body as accumulated bytes

Sources: [fastapi_mcp/transport/http.py:80-127]()

---

## Request/Response Formats

### JSON-RPC Message Structure

All MCP requests and responses follow JSON-RPC 2.0 format:

**Request Format:**
```json
{
  "jsonrpc": "2.0",
  "method": "tools/call",
  "id": 123,
  "params": {
    "name": "get_item",
    "arguments": {"item_id": 1}
  }
}
```

**Success Response:**
```json
{
  "jsonrpc": "2.0",
  "id": 123,
  "result": {
    "content": [
      {
        "type": "text",
        "text": "{\"id\": 1, \"name\": \"Item 1\"}"
      }
    ],
    "isError": false
  }
}
```

**Error Response:**
```json
{
  "jsonrpc": "2.0",
  "id": 123,
  "error": {
    "code": -32700,
    "message": "Parse error"
  }
}
```

Sources: [tests/test_http_real_transport.py:140-434]()

### HTTP Status Codes

| Status Code | Meaning | When Used |
|-------------|---------|-----------|
| **200 OK** | Success | Normal request/response cycle completed |
| **202 Accepted** | Notification received | Notification messages (no response body) |
| **400 Bad Request** | Parse error | Invalid JSON in request body |
| **500 Internal Server Error** | Server error | Exception during request processing |

Sources: [tests/test_http_real_transport.py:372-386]()

---

## Configuration Options

### Constructor Parameters

The `FastApiHttpSessionManager` constructor accepts:

```python
def __init__(
    self,
    mcp_server: Server,
    event_store: EventStore | None = None,
    json_response: bool = True,
    security_settings: TransportSecuritySettings | None = None,
)
```

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `mcp_server` | `Server` | Required | MCP protocol handler instance |
| `event_store` | `EventStore \| None` | `None` | Optional event storage for session replay |
| `json_response` | `bool` | `True` | Return JSON responses (vs SSE format) |
| `security_settings` | `TransportSecuritySettings \| None` | `None` | Transport-level security configuration |

Sources: [fastapi_mcp/transport/http.py:17-27]()

### Mount Configuration

When mounting via `mount_http()`:

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `router` | `FastAPI \| APIRouter \| None` | `None` | Target router (defaults to main FastAPI app) |
| `mount_path` | `str` | `"/mcp"` | URL path for MCP endpoint |

**Path Normalization:**
- Adds leading `/` if missing
- Removes trailing `/` if present
- Example: `"mcp"` → `"/mcp"`, `"/mcp/"` → `"/mcp"`

Sources: [fastapi_mcp/server.py:312-357]()

---

## Session Manager Lifecycle

### Background Task Management

The session manager runs in a background asyncio task:

```mermaid
stateDiagram-v2
    [*] --> NotStarted: Initial state
    NotStarted --> Starting: First request arrives
    Starting --> Running: Task created and started
    Running --> Running: Handle requests
    Running --> ShuttingDown: shutdown() called
    ShuttingDown --> Cancelled: Task cancelled
    Cancelled --> [*]: Cleanup complete
    
    note right of Running
        Background task runs:
        async with session_manager.run():
            await asyncio.Event().wait()
    end note
```

**Lifecycle Methods:**

1. **Startup** (`_ensure_session_manager_started()`):
   - Creates `StreamableHTTPSessionManager` instance
   - Starts background task with `run_session_manager()` coroutine
   - Task runs `session_manager.run()` in async context manager
   - Waits indefinitely on `asyncio.Event()` to keep manager alive

2. **Shutdown** (`shutdown()`):
   - Cancels the background task
   - Waits for task completion with `await`
   - Catches and suppresses `asyncio.CancelledError`
   - Resets `_manager_started` flag

Sources: [fastapi_mcp/transport/http.py:61-136]()

### Error Handling

The background task handles errors:

| Error Type | Behavior |
|------------|----------|
| `asyncio.CancelledError` | Expected during shutdown, re-raised after logging |
| `Exception` | Logged with full traceback, then re-raised |
| Normal completion | Not expected (task runs indefinitely) |

The `handle_fastapi_request()` method handles errors:

| Error Type | Response |
|------------|----------|
| `Exception` during request processing | `HTTPException(500, "Internal server error")` |
| Session manager not initialized | `HTTPException(500, "Session manager not initialized")` |

Sources: [fastapi_mcp/transport/http.py:61-126]()

---

## Integration with FastAPI

### ASGI Conversion

The HTTP transport bridges FastAPI's Request/Response model with ASGI:

```mermaid
graph TB
    subgraph "FastAPI Domain"
        FRequest["FastAPI Request<br/>{method, url, headers, body}"]
        FResponse["FastAPI Response<br/>{status_code, headers, content}"]
    end
    
    subgraph "ASGI Domain"
        Scope["ASGI Scope<br/>{type='http', method, path, ...}"]
        Receive["ASGI receive callable<br/>Returns message dicts"]
        Send["ASGI send callable<br/>Receives message dicts"]
    end
    
    subgraph "Conversion Logic"
        Extract["request.scope,<br/>request.receive"]
        Callback["send_callback()<br/>captures messages"]
        Build["Build Response from<br/>captured messages"]
    end
    
    FRequest -->|"Extract"| Extract
    Extract --> Scope
    Extract --> Receive
    FRequest --> Callback
    
    Scope -->|"delegate"| SessionMgr["session_manager.handle_request()"]
    Receive -->|"delegate"| SessionMgr
    Callback -->|"delegate"| SessionMgr
    
    SessionMgr -->|"calls"| Send
    Send --> Callback
    Callback -->|"accumulate"| Build
    Build --> FResponse
```

**Conversion Details:**

1. **Request → ASGI:**
   - `request.scope` provides ASGI scope dict
   - `request.receive` provides ASGI receive callable
   - No conversion needed (FastAPI already provides ASGI interface)

2. **ASGI → Response:**
   - Custom `send_callback()` captures ASGI messages
   - `http.response.start` → extract status and headers
   - `http.response.body` → accumulate body bytes
   - Headers decoded from bytes to strings
   - Final `Response` object constructed with captured data

Sources: [fastapi_mcp/transport/http.py:80-127]()

### Authentication Integration

The HTTP endpoint respects FastAPI dependencies for authentication:

```python
@router.api_route(
    mount_path,
    methods=["GET", "POST", "DELETE"],
    include_in_schema=False,
    operation_id="mcp_http",
    dependencies=dependencies,  # From AuthConfig
)
async def handle_mcp_streamable_http(request: Request):
    return await transport.handle_fastapi_request(request)
```

Dependencies are extracted from `AuthConfig.dependencies` when mounting. This allows standard FastAPI authentication patterns to work seamlessly with MCP transport.

For detailed authentication configuration, see [Authentication Configuration](#3.3).

Sources: [fastapi_mcp/server.py:231-256](), [fastapi_mcp/server.py:352-356]()

---

## Testing and Verification

### Test Coverage

The HTTP transport is tested via real integration tests in `tests/test_http_real_transport.py`:

| Test | Purpose |
|------|---------|
| `test_http_initialize_request` | Verify initialize handshake works |
| `test_http_list_tools` | Verify tools/list returns available tools |
| `test_http_call_tool` | Verify tools/call executes and returns result |
| `test_http_ping` | Verify ping request works |
| `test_http_error_handling` | Verify parse errors return 400 |
| `test_http_invalid_method` | Verify unknown methods return error response |
| `test_http_notification_handling` | Verify notifications return 202 Accepted |

**Test Infrastructure:**
- Real FastAPI app running in subprocess with uvicorn
- Real HTTP client making actual requests
- Tests verify protocol compliance with MCP spec
- Coverage tracking via `coverage.py`

Sources: [tests/test_http_real_transport.py:1-479]()

### Example Usage

Basic HTTP transport setup:

```python
from fastapi import FastAPI
from fastapi_mcp import FastApiMCP

app = FastAPI()

# Define your API endpoints
@app.get("/items/{item_id}")
def get_item(item_id: int):
    return {"id": item_id, "name": f"Item {item_id}"}

# Create and mount MCP with HTTP transport
mcp = FastApiMCP(app, name="My API")
mcp.mount_http()  # Mounts at /mcp by default

# Run with: uvicorn main:app
```

This creates an HTTP MCP endpoint at `/mcp` that exposes `get_item` as an MCP tool.

Sources: [tests/test_http_real_transport.py:58-67]()

---

## Comparison with SSE Transport

| Aspect | HTTP Transport | SSE Transport |
|--------|---------------|---------------|
| **Status** | Recommended, modern | Legacy, maintained for compatibility |
| **Endpoint Count** | 1 endpoint (`/mcp`) | 2 endpoints (`/sse`, `/sse/messages/`) |
| **Methods** | GET, POST, DELETE | GET (SSE), POST (messages) |
| **Response Format** | JSON by default | Server-Sent Events stream |
| **Session Management** | Via `mcp-session-id` header | Via in-memory streams |
| **Implementation** | `FastApiHttpSessionManager` | `FastApiSseTransport` |
| **Specification** | MCP Streamable HTTP standard | SSE fallback mechanism |

HTTP transport is recommended for new integrations. SSE transport remains available for clients that don't support streamable HTTP.

For SSE transport details, see [SSE Transport (Legacy)](#5.2).

Sources: [CHANGELOG.md:8-19](), [fastapi_mcp/server.py:312-424]()

---

# Page: SSE Transport (Legacy)

# SSE Transport (Legacy)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [fastapi_mcp/transport/sse.py](fastapi_mcp/transport/sse.py)
- [tests/fixtures/complex_app.py](tests/fixtures/complex_app.py)
- [tests/fixtures/conftest.py](tests/fixtures/conftest.py)
- [tests/fixtures/simple_app.py](tests/fixtures/simple_app.py)
- [tests/test_sse_real_transport.py](tests/test_sse_real_transport.py)

</details>



## Purpose and Scope

This document describes the Server-Sent Events (SSE) transport implementation in fastapi-mcp, which provides backward compatibility with older MCP clients. As of version 0.4.0, **HTTP transport is the recommended approach** for new integrations. For information about the modern HTTP transport, see [HTTP Transport (Recommended)](#5.1). For general transport architecture concepts, see [Transport Layer Architecture](#2.3).

The SSE transport uses a dual-endpoint pattern: a streaming GET endpoint for server-to-client messages and a POST endpoint for client-to-server messages. This implementation has been redesigned to integrate natively with FastAPI rather than mounting a separate Starlette application.

**Sources**: [CHANGELOG.md:1-20](), [fastapi_mcp/transport/sse.py:1-113]()

## Architecture Overview

The SSE transport is implemented through the `FastApiSseTransport` class, which extends the MCP SDK's `SseServerTransport` and provides FastAPI-native integration.

```mermaid
graph TB
    subgraph "Client Side"
        Client["MCP Client"]
        GET["GET /sse<br/>SSE Stream"]
        POST["POST /sse/messages/<br/>?session_id=UUID"]
    end
    
    subgraph "FastAPI Application"
        App["FastAPI App"]
    end
    
    subgraph "FastApiSseTransport"
        Transport["FastApiSseTransport<br/>extends SseServerTransport"]
        Handler["handle_fastapi_post_message"]
        Writers["_read_stream_writers<br/>Dict[UUID, MemoryObjectSendStream]"]
    end
    
    subgraph "MCP Protocol Layer"
        Server["mcp.server.lowlevel.Server"]
    end
    
    Client -->|"1. Connect"| GET
    GET -->|"Session ID"| Client
    Client -->|"2. Send JSONRPCMessage"| POST
    
    POST -->|"Request"| Handler
    Handler -->|"Lookup session"| Writers
    Writers -->|"Send SessionMessage"| Server
    
    Transport -->|"Mounts on"| App
    Transport -->|"Delegates to"| Server
    
    Server -.->|"Tool execution"| App
```

**Key components:**

| Component | Type | Purpose |
|-----------|------|---------|
| `FastApiSseTransport` | Class | Extends `mcp.server.sse.SseServerTransport` with FastAPI-native implementation |
| `_read_stream_writers` | `Dict[UUID, MemoryObjectSendStream]` | Maps session IDs to their respective message streams |
| `handle_fastapi_post_message` | Method | Processes incoming client messages via POST endpoint |
| `_send_message_safely` | Method | Background task for sending messages to avoid ASGI race conditions |

**Sources**: [fastapi_mcp/transport/sse.py:1-113](), [CHANGELOG.md:10-20]()

## Session Management

SSE sessions are stateful and identified by UUIDs. Each session maintains a dedicated `MemoryObjectSendStream` for bidirectional message passing.

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant SSE as "GET /sse"
    participant Writers as "_read_stream_writers"
    participant POST as "POST /sse/messages/"
    participant Server as "mcp.server.lowlevel"
    
    Client->>SSE: Connect (GET)
    SSE->>Writers: Create new session UUID
    Writers-->>Writers: Store MemoryObjectSendStream
    SSE-->>Client: event: endpoint<br/>data: /sse/messages/?session_id=UUID
    
    loop Client Messages
        Client->>POST: JSONRPCMessage<br/>?session_id=UUID
        POST->>Writers: Lookup session
        Writers-->>POST: MemoryObjectSendStream
        POST->>Server: Send SessionMessage (background)
        POST-->>Client: 202 Accepted
    end
    
    Note over Client,Server: Session persists until disconnect
```

### Session Lifecycle

1. **Establishment**: Client connects via `GET /sse`, receives unique session ID
2. **Active**: Client sends messages via `POST /sse/messages/?session_id=<UUID>`
3. **Lookup**: Each POST request validates and retrieves the session from `_read_stream_writers`
4. **Termination**: Session removed when client disconnects from SSE stream

**Sources**: [fastapi_mcp/transport/sse.py:39-54](), [tests/test_sse_real_transport.py:144-171]()

## Message Handling Flow

The `handle_fastapi_post_message` method is a FastAPI-native reimplementation of the MCP SDK's message handler, designed to avoid issues with scope reconstruction and mounting separate applications.

### Implementation Details

```mermaid
flowchart TD
    Start["POST /sse/messages/<br/>?session_id=UUID"] --> ValidateSession["Validate session_id parameter"]
    
    ValidateSession -->|Invalid/Missing| Return400["HTTPException 400<br/>'session_id is required'"]
    ValidateSession -->|Valid| ParseUUID["Parse UUID from string"]
    
    ParseUUID -->|ValueError| Return400UUID["HTTPException 400<br/>'Invalid session ID'"]
    ParseUUID -->|Success| LookupWriter["Lookup in _read_stream_writers"]
    
    LookupWriter -->|Not Found| Return404["HTTPException 404<br/>'Could not find session'"]
    LookupWriter -->|Found| ParseBody["Parse request body as JSONRPCMessage"]
    
    ParseBody -->|ValidationError| CreateError["Create background task<br/>Send parse error via writer"]
    ParseBody -->|Success| CreateTask["Create background task<br/>Send SessionMessage with metadata"]
    
    CreateError --> Return400JSON["JSONResponse 400<br/>'Could not parse message'"]
    CreateTask --> Return202["JSONResponse 202<br/>'Accepted'"]
```

| Step | Code Location | Purpose |
|------|---------------|---------|
| Session validation | [fastapi_mcp/transport/sse.py:39-49]() | Ensures valid UUID format and session exists |
| Body parsing | [fastapi_mcp/transport/sse.py:56-73]() | Validates JSON-RPC message structure |
| Background task creation | [fastapi_mcp/transport/sse.py:75-85]() | Queues message for async processing |
| Request context preservation | [fastapi_mcp/transport/sse.py:77-78]() | Wraps message with `ServerMessageMetadata` containing FastAPI request |

**Sources**: [fastapi_mcp/transport/sse.py:18-85]()

## Error Handling

The SSE transport implements comprehensive error handling with proper JSON-RPC error formatting.

### ValidationError Conversion

When a `ValidationError` occurs during message parsing, it is converted to a JSON-RPC parse error:

```mermaid
graph LR
    ValidationError["ValidationError<br/>from Pydantic"] --> Convert["_send_message_safely"]
    
    Convert --> ErrorData["ErrorData<br/>code: -32700<br/>message: 'Parse error'"]
    
    ErrorData --> JSONRPCError["JSONRPCError<br/>jsonrpc: '2.0'<br/>id: 'unknown'"]
    
    JSONRPCError --> SessionMessage["SessionMessage<br/>sent to writer"]
```

**Error codes and handling:**

| Error Type | HTTP Status | JSON-RPC Code | Location |
|------------|-------------|---------------|----------|
| Missing session_id | 400 | N/A | [fastapi_mcp/transport/sse.py:40-42]() |
| Invalid UUID format | 400 | N/A | [fastapi_mcp/transport/sse.py:47-49]() |
| Session not found | 404 | N/A | [fastapi_mcp/transport/sse.py:52-54]() |
| Parse error | 400 + background | -32700 | [fastapi_mcp/transport/sse.py:63-70]() |
| Invalid request body | 400 | N/A | [fastapi_mcp/transport/sse.py:71-73]() |

**Sources**: [fastapi_mcp/transport/sse.py:87-113]()

## Background Task Pattern

The SSE transport uses FastAPI's `BackgroundTasks` to avoid ASGI race conditions when sending messages to the stream writer.

```mermaid
sequenceDiagram
    participant Request as "POST Request Handler"
    participant BG as "BackgroundTasks"
    participant Response as "JSONResponse"
    participant Writer as "MemoryObjectSendStream"
    
    Request->>Request: Parse and validate message
    Request->>BG: add_task(_send_message_safely, writer, message)
    Request->>Response: Create JSONResponse 202
    Response->>BG: Attach background tasks
    Request-->>Request: Return response immediately
    
    Note over Request,Writer: Response sent to client
    
    BG->>Writer: await writer.send(message)
    
    Note over BG,Writer: Executed after response sent
```

This pattern ensures:
- Immediate 202 Accepted response to clients
- Message processing after response transmission
- Proper ASGI lifecycle management
- Prevention of scope-related errors with tracing tools (e.g., Sentry)

**Sources**: [fastapi_mcp/transport/sse.py:75-85](), [fastapi_mcp/transport/sse.py:22-34]()

## Mounting SSE Transport

The SSE transport is mounted using the `mount_sse()` method of the `FastApiMCP` class:

```python
from fastapi import FastAPI
from fastapi_mcp import FastApiMCP

app = FastAPI()

# Configure your FastAPI routes...

mcp = FastApiMCP(app, name="My Server")
mcp.mount_sse()  # Mounts at /sse by default
```

### Endpoints Created

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/sse` | GET | Establish SSE connection, receive session ID |
| `/sse/messages/` | POST | Send JSON-RPC messages to server |

**Sources**: [tests/test_sse_real_transport.py:62-67](), [tests/test_sse_real_transport.py:144-171]()

## Design Rationale

The `FastApiSseTransport` class reimplements the MCP SDK's `handle_post_message` method for several important reasons documented in the code:

1. **Avoid mounting a whole Starlette app**: The original implementation mounted a separate Starlette application, which has known issues and limitations with FastAPI
2. **Avoid scope reconstruction**: The original approach reconstructed ASGI scope, receive, and send from the request, which proved error-prone
3. **FastAPI-native patterns**: Uses FastAPI's native response handling and exception patterns to avoid unexpected issues
4. **Tracing tool compatibility**: The combination of mounting and scope reconstruction caused destructive effects with tracing tools like Sentry

**Sources**: [fastapi_mcp/transport/sse.py:22-34]()

## Testing SSE Transport

The test suite validates SSE transport functionality through both low-level HTTP connections and high-level MCP client sessions:

```mermaid
graph TB
    subgraph "Test Infrastructure"
        Subprocess["Subprocess<br/>run_server()"]
        Coverage["Coverage tracking<br/>with cleanup"]
        Fixtures["Fixtures:<br/>simple_fastapi_app<br/>simple_fastapi_app_with_root_path"]
    end
    
    subgraph "Test Cases"
        RawSSE["test_raw_sse_connection<br/>Validates SSE stream format"]
        BasicConn["test_sse_basic_connection<br/>Tests initialize + ping"]
        ToolCall["test_sse_tool_call<br/>Tests list_tools + call_tool"]
    end
    
    subgraph "MCP Client Integration"
        SSEClient["mcp.client.sse.sse_client"]
        ClientSession["mcp.client.session.ClientSession"]
    end
    
    Fixtures --> Subprocess
    Coverage --> Subprocess
    Subprocess --> RawSSE
    Subprocess --> BasicConn
    Subprocess --> ToolCall
    
    BasicConn --> SSEClient
    ToolCall --> SSEClient
    SSEClient --> ClientSession
```

### Key Test Validations

| Test | Validation | Location |
|------|------------|----------|
| `test_raw_sse_connection` | SSE stream headers, endpoint format | [tests/test_sse_real_transport.py:144-171]() |
| `test_sse_basic_connection` | Initialize + ping protocol | [tests/test_sse_real_transport.py:175-186]() |
| `test_sse_tool_call` | List tools + call tool operations | [tests/test_sse_real_transport.py:189-203]() |

**Sources**: [tests/test_sse_real_transport.py:1-203]()

## Comparison with HTTP Transport

| Feature | SSE Transport (Legacy) | HTTP Transport (Recommended) |
|---------|------------------------|------------------------------|
| MCP Spec Status | Backward compatibility | Current standard |
| Endpoint Pattern | GET + POST (dual endpoint) | POST `/mcp` (single endpoint) |
| Session Management | UUID-based with `MemoryObjectSendStream` | `StreamableHTTPSessionManager` |
| Mounting Method | `mount_sse()` | `mount_http()` |
| Use Case | Legacy client support | Modern MCP clients and LLMs |
| Implementation Base | `mcp.server.sse.SseServerTransport` | `mcp.server.streamable_http.StreamableHTTPSessionManager` |

**Sources**: [CHANGELOG.md:10-20]()

## Migration Considerations

### From mount() to mount_sse()

As of version 0.4.0, the generic `mount()` method is deprecated:

**Before (deprecated):**
```python
mcp = FastApiMCP(app)
mcp.mount()  # This will be removed in a future version
```

**After (recommended HTTP):**
```python
mcp = FastApiMCP(app)
mcp.mount_http()  # Modern standard
```

**After (legacy SSE):**
```python
mcp = FastApiMCP(app)
mcp.mount_sse()  # For backward compatibility
```

### When to Use SSE Transport

Continue using SSE transport when:
- Supporting legacy MCP clients that only implement SSE
- Maintaining backward compatibility with existing integrations
- Specific client requirements mandate SSE protocol

Consider migrating to HTTP transport when:
- Starting new integrations
- Client supports modern MCP specification
- Need improved performance and simpler endpoint management

**Sources**: [CHANGELOG.md:10-20]()

---

# Page: Using with MCP Clients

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

# Page: Client Protocol Details

# Client Protocol Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastapi_mcp/types.py](fastapi_mcp/types.py)
- [tests/fixtures/complex_app.py](tests/fixtures/complex_app.py)
- [tests/fixtures/conftest.py](tests/fixtures/conftest.py)
- [tests/fixtures/simple_app.py](tests/fixtures/simple_app.py)
- [tests/test_http_real_transport.py](tests/test_http_real_transport.py)
- [tests/test_mcp_complex_app.py](tests/test_mcp_complex_app.py)
- [tests/test_mcp_simple_app.py](tests/test_mcp_simple_app.py)
- [tests/test_sse_real_transport.py](tests/test_sse_real_transport.py)
- [tests/test_types_validation.py](tests/test_types_validation.py)

</details>



## Purpose and Scope

This document explains the Model Context Protocol (MCP) operations from a client perspective when connecting to a fastapi-mcp server. It covers the JSON-RPC 2.0 message formats, protocol operations (initialize, list_tools, call_tool, ping), and session management.

For information about the transport layer implementations (HTTP and SSE), see [Transport Details](#5). For error handling and status codes, see [Error Handling](#6.2).

## MCP Protocol Overview

The Model Context Protocol uses JSON-RPC 2.0 as its message format. All client-server communication follows this structure:

| Component | Description |
|-----------|-------------|
| **Protocol** | JSON-RPC 2.0 |
| **Message Format** | JSON objects with `jsonrpc`, `method`, `id`, and `params` fields |
| **Transport** | HTTP POST (recommended) or SSE (legacy) |
| **Session Management** | Stateful sessions identified by `mcp-session-id` header |
| **Content Type** | `application/json` |

fastapi-mcp implements the MCP server protocol through the `mcp.server.lowlevel.Server` class, which handles all protocol-level message parsing and routing.

**Sources:** [tests/test_http_real_transport.py:139-479](), [tests/test_sse_real_transport.py:143-203]()

## JSON-RPC 2.0 Message Format

All MCP messages follow the JSON-RPC 2.0 specification:

### Request Format

```json
{
  "jsonrpc": "2.0",
  "method": "method_name",
  "id": 1,
  "params": { }
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `jsonrpc` | string | Yes | Must be `"2.0"` |
| `method` | string | Yes | The MCP method to invoke |
| `id` | number/string | Optional | Request identifier. Omit for notifications |
| `params` | object | Optional | Method parameters |

### Response Format

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": { }
}
```

| Field | Type | Description |
|-------|------|-------------|
| `jsonrpc` | string | Always `"2.0"` |
| `id` | number/string | Matches the request `id` |
| `result` | object | Response data (present on success) |
| `error` | object | Error details (present on failure) |

**Sources:** [tests/test_http_real_transport.py:143-170](), [tests/test_http_real_transport.py:210-232]()

## Session Management

fastapi-mcp uses stateful sessions to track client state across multiple requests:

```mermaid
sequenceDiagram
    participant Client
    participant Transport["HTTP Transport<br/>(FastApiHttpSessionManager)"]
    participant Session["StreamableHTTPSessionManager"]
    participant MCP["mcp.server.lowlevel.Server"]

    Client->>Transport: "POST /mcp (initialize request)"
    Transport->>Session: "Create new session"
    Session->>MCP: "Handle initialize"
    MCP-->>Session: "InitializeResult"
    Session-->>Transport: "Response + session ID"
    Transport-->>Client: "Response (mcp-session-id header)"

    Note over Client,Transport: "Session established"

    Client->>Transport: "POST /mcp (with mcp-session-id)"
    Transport->>Session: "Lookup existing session"
    Session->>MCP: "Handle request"
    MCP-->>Session: "Result"
    Session-->>Transport: "Response"
    Transport-->>Client: "Response"
```

| Header | Direction | Description |
|--------|-----------|-------------|
| `mcp-session-id` | Client → Server | Session identifier returned from initialize |
| `mcp-session-id` | Server → Client | Generated session ID in initialize response |

The session ID must be included in all requests after the initial `initialize` call.

**Sources:** [tests/test_http_real_transport.py:192-196](), [tests/test_http_real_transport.py:204-222](), [fastapi_mcp/transport/http.py]()

## Protocol Operations

### Initialize

The `initialize` operation is the first message a client must send. It establishes a session and negotiates protocol capabilities.

#### Request

```json
{
  "jsonrpc": "2.0",
  "method": "initialize",
  "id": 1,
  "params": {
    "protocolVersion": "2024-11-05",
    "capabilities": {
      "sampling": null,
      "elicitation": null,
      "experimental": null,
      "roots": null
    },
    "clientInfo": {
      "name": "test-client",
      "version": "1.0.0"
    }
  }
}
```

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `protocolVersion` | string | Yes | MCP protocol version (e.g., `"2024-11-05"`) |
| `capabilities` | object | Yes | Client capabilities |
| `clientInfo` | object | Yes | Client name and version |

#### Response

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "protocolVersion": "2024-11-05",
    "serverInfo": {
      "name": "Test MCP Server",
      "version": "1.0.0"
    },
    "capabilities": {
      "tools": {}
    }
  }
}
```

The response includes:
- `serverInfo.name`: The name configured in `FastApiMCP` constructor
- `serverInfo.version`: Server version
- `capabilities.tools`: Indicates the server supports tool calling

The server returns an `mcp-session-id` header that must be used in all subsequent requests.

**Sources:** [tests/test_http_real_transport.py:140-170](), [tests/test_sse_real_transport.py:175-186](), [tests/test_mcp_simple_app.py:15-22]()

### Initialized Notification

After receiving the initialize response, clients should send an `initialized` notification to confirm they are ready. This is a notification (no `id` field), so the server responds with HTTP 202 Accepted without a response body.

#### Request

```json
{
  "jsonrpc": "2.0",
  "method": "notifications/initialized"
}
```

#### Response

- HTTP Status: `202 Accepted`
- Body: Empty or `null`

**Sources:** [tests/test_http_real_transport.py:197-209](), [tests/test_http_real_transport.py:437-479]()

### List Tools

The `tools/list` operation retrieves all available MCP tools. Each tool corresponds to a FastAPI endpoint that was converted during server initialization.

#### Request

```json
{
  "jsonrpc": "2.0",
  "method": "tools/list",
  "id": 2
}
```

No parameters are required.

#### Response

```json
{
  "jsonrpc": "2.0",
  "id": 2,
  "result": {
    "tools": [
      {
        "name": "get_item",
        "description": "Get a specific item by its ID with optional details.",
        "inputSchema": {
          "type": "object",
          "properties": {
            "item_id": {
              "type": "integer",
              "description": "The ID of the item to retrieve"
            },
            "include_details": {
              "type": "boolean",
              "description": "Include additional details",
              "default": false
            }
          },
          "required": ["item_id"]
        }
      }
    ]
  }
}
```

Each tool in the response contains:

| Field | Type | Description |
|-------|------|-------------|
| `name` | string | Tool name (derived from FastAPI `operation_id`) |
| `description` | string | Tool description (from FastAPI endpoint docstring) |
| `inputSchema` | object | JSON Schema describing tool parameters |

The `inputSchema` is generated from the FastAPI endpoint's parameter definitions, including path parameters, query parameters, and request body schemas.

**Sources:** [tests/test_http_real_transport.py:173-237](), [tests/test_mcp_simple_app.py:43-53](), [fastapi_mcp/openapi/convert.py]()

### Call Tool

The `tools/call` operation invokes a specific tool (FastAPI endpoint) with provided arguments.

#### Request

```json
{
  "jsonrpc": "2.0",
  "method": "tools/call",
  "id": 3,
  "params": {
    "name": "get_item",
    "arguments": {
      "item_id": 1
    }
  }
}
```

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `name` | string | Yes | Tool name to invoke |
| `arguments` | object | Yes | Tool parameters (must match `inputSchema`) |

#### Response (Success)

```json
{
  "jsonrpc": "2.0",
  "id": 3,
  "result": {
    "isError": false,
    "content": [
      {
        "type": "text",
        "text": "{\"id\":1,\"name\":\"Item 1\",\"price\":10.0,\"tags\":[\"tag1\",\"tag2\"]}"
      }
    ]
  }
}
```

#### Response (Error)

```json
{
  "jsonrpc": "2.0",
  "id": 3,
  "result": {
    "isError": true,
    "content": [
      {
        "type": "text",
        "text": "Error 404: Item not found"
      }
    ]
  }
}
```

| Field | Type | Description |
|-------|------|-------------|
| `isError` | boolean | `true` if the tool execution failed |
| `content` | array | Array of content objects (usually one `TextContent`) |

The `content[0].text` field contains:
- **On success**: JSON-serialized response from the FastAPI endpoint
- **On error**: Error message including status code and details

**Sources:** [tests/test_http_real_transport.py:240-309](), [tests/test_mcp_simple_app.py:57-103](), [tests/test_mcp_complex_app.py:44-58]()

### Ping

The `ping` operation is a health check that verifies the server is responsive.

#### Request

```json
{
  "jsonrpc": "2.0",
  "method": "ping",
  "id": 4
}
```

#### Response

```json
{
  "jsonrpc": "2.0",
  "id": 4,
  "result": {}
}
```

The server responds with an empty result object to confirm it is alive.

**Sources:** [tests/test_http_real_transport.py:312-369](), [tests/test_sse_real_transport.py:183-186]()

## Protocol Flow Diagram

```mermaid
sequenceDiagram
    participant Client["MCP Client"]
    participant Transport["Transport Layer<br/>/mcp or /sse"]
    participant MCPServer["mcp.server.lowlevel.Server"]
    participant FastApiMCP["FastApiMCP"]
    participant FastAPI["FastAPI App"]

    Note over Client,FastAPI: "Session Establishment"
    
    Client->>Transport: "1. POST initialize"
    Transport->>MCPServer: "initialize"
    MCPServer-->>Transport: "InitializeResult"
    Transport-->>Client: "Response + mcp-session-id"
    
    Client->>Transport: "2. POST notifications/initialized"
    Transport->>MCPServer: "initialized"
    MCPServer-->>Transport: "EmptyResult"
    Transport-->>Client: "202 Accepted"
    
    Note over Client,FastAPI: "Tool Discovery"
    
    Client->>Transport: "3. POST tools/list (with session ID)"
    Transport->>MCPServer: "list_tools"
    MCPServer->>FastApiMCP: "Get tools from operation_map"
    FastApiMCP-->>MCPServer: "List of MCP tools"
    MCPServer-->>Transport: "ListToolsResult"
    Transport-->>Client: "Tools array"
    
    Note over Client,FastAPI: "Tool Execution"
    
    Client->>Transport: "4. POST tools/call (with session ID)"
    Transport->>MCPServer: "call_tool(name, arguments)"
    MCPServer->>FastApiMCP: "_execute_api_tool"
    FastApiMCP->>FastAPI: "HTTP request via ASGITransport"
    FastAPI-->>FastApiMCP: "HTTP response"
    FastApiMCP-->>MCPServer: "CallToolResult"
    MCPServer-->>Transport: "CallToolResult"
    Transport-->>Client: "Tool result (JSON)"
    
    Note over Client,FastAPI: "Health Check"
    
    Client->>Transport: "5. POST ping (with session ID)"
    Transport->>MCPServer: "ping"
    MCPServer-->>Transport: "EmptyResult"
    Transport-->>Client: "Response"
```

**Sources:** [tests/test_http_real_transport.py:140-479](), [tests/test_mcp_simple_app.py:42-103](), [fastapi_mcp/server.py]()

## Tool Invocation Flow

```mermaid
flowchart TD
    Client["Client sends call_tool"]
    Validate["MCPServer validates<br/>tool name exists"]
    Extract["FastApiMCP extracts<br/>from operation_map"]
    OpMap["operation_map[tool_name]<br/>→ method, path, schema"]
    BuildReq["Build HTTP request<br/>from arguments"]
    ASGI["httpx.AsyncClient<br/>with ASGITransport"]
    FastAPI["FastAPI route handler<br/>executes endpoint"]
    Response["Serialize response<br/>as TextContent"]
    Error["Format error<br/>with status code"]
    Return["Return CallToolResult"]
    
    Client --> Validate
    Validate -->|"found"| Extract
    Validate -->|"not found"| Error
    Extract --> OpMap
    OpMap --> BuildReq
    BuildReq --> ASGI
    ASGI --> FastAPI
    FastAPI -->|"success"| Response
    FastAPI -->|"error"| Error
    Response --> Return
    Error --> Return
    Return --> Client
    
    style OpMap fill:#f9f9f9
    style ASGI fill:#f9f9f9
    style FastAPI fill:#f9f9f9
```

**Sources:** [fastapi_mcp/server.py](), [fastapi_mcp/execute.py](), [tests/test_mcp_simple_app.py:57-103]()

## Header Forwarding

When clients make tool calls, certain HTTP headers from the MCP request are forwarded to the underlying FastAPI endpoint. This enables authentication and authorization to work transparently.

```mermaid
flowchart LR
    Client["MCP Client<br/>Authorization: Bearer token"]
    Transport["Transport Layer"]
    Context["HTTPRequestInfo<br/>extracted from request"]
    Execute["_execute_api_tool"]
    Request["HTTP request to<br/>FastAPI endpoint"]
    Auth["FastAPI dependencies<br/>check Authorization"]
    
    Client -->|"POST /mcp"| Transport
    Transport --> Context
    Context -->|"headers, cookies,<br/>query_params"| Execute
    Execute --> Request
    Request -->|"Authorization: Bearer token"| Auth
    
    style Context fill:#f9f9f9
    style Auth fill:#f9f9f9
```

By default, only the `Authorization` header is forwarded. Additional headers can be configured using the `headers` parameter in `FastApiMCP.__init__()`.

The headers are extracted from the transport request context and passed through the `http_request_info` parameter to the tool execution handler.

**Sources:** [tests/test_mcp_simple_app.py:252-328](), [tests/test_mcp_simple_app.py:374-443](), [fastapi_mcp/types.py:22-29]()

## Using the MCP Client Libraries

While this document focuses on the protocol format, clients typically use MCP client libraries rather than constructing JSON-RPC messages manually.

### Python Client Example

```python
from mcp.client.session import ClientSession
from mcp.client.sse import sse_client

async with sse_client("http://localhost:8000/sse") as streams:
    async with ClientSession(*streams) as session:
        # Initialize
        result = await session.initialize()
        
        # List tools
        tools = await session.list_tools()
        
        # Call a tool
        response = await session.call_tool("get_item", {"item_id": 1})
        
        # Ping
        await session.send_ping()
```

The client library handles:
- JSON-RPC message formatting
- Session management
- Request/response serialization
- Protocol version negotiation

**Sources:** [tests/test_sse_real_transport.py:175-202](), [tests/test_mcp_simple_app.py:42-103]()

## Error Conditions

The MCP protocol uses JSON-RPC 2.0 error codes for protocol-level errors:

| Error Code | Name | Description |
|------------|------|-------------|
| `-32700` | Parse error | Invalid JSON was received |
| `-32602` | Invalid params | Invalid method parameters |
| `-32601` | Method not found | Method does not exist |

For tool execution errors (e.g., validation failures, 404s), the response uses `isError: true` in the `CallToolResult` rather than a JSON-RPC error response.

**Sources:** [tests/test_http_real_transport.py:372-434](), [tests/test_mcp_simple_app.py:93-103]()

---

# Page: Error Handling

# Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastapi_mcp/server.py](fastapi_mcp/server.py)
- [fastapi_mcp/transport/http.py](fastapi_mcp/transport/http.py)
- [fastapi_mcp/types.py](fastapi_mcp/types.py)
- [tests/test_http_real_transport.py](tests/test_http_real_transport.py)
- [tests/test_mcp_complex_app.py](tests/test_mcp_complex_app.py)
- [tests/test_mcp_simple_app.py](tests/test_mcp_simple_app.py)
- [tests/test_types_validation.py](tests/test_types_validation.py)

</details>



This page documents how errors are detected, propagated, and communicated to clients in the fastapi-mcp system. It covers error handling at multiple layers: FastAPI endpoint validation and business logic errors, MCP protocol errors, transport layer failures, and tool execution errors. 

For information about authentication-specific errors (401/403 responses), see [Authentication Configuration](#3.3). For client protocol operations (initialize, list_tools, call_tool), see [Client Protocol Details](#6.1).

---

## Error Categories

The fastapi-mcp system handles errors from four distinct layers, each with different propagation mechanisms and client-facing formats.

### FastAPI Endpoint Errors

These are errors that originate from the underlying FastAPI application being exposed as MCP tools. They include:

| Error Type | HTTP Status | Typical Cause | Example |
|------------|-------------|---------------|---------|
| Validation Error | 422 | Pydantic validation failure, missing required fields | Missing `item_id` parameter in request |
| Not Found | 404 | Resource doesn't exist | Requesting item with ID that doesn't exist |
| Business Logic Error | 400-499 | Application-specific validation | Insufficient inventory for order |
| Server Error | 500-599 | Unhandled exceptions in endpoint handlers | Database connection failure |

**Sources:** [fastapi_mcp/server.py:542-570](), [tests/test_mcp_simple_app.py:106-116](), [tests/test_mcp_simple_app.py:180-190]()

### MCP Protocol Errors

These errors occur when the MCP protocol itself is violated or when invalid JSON-RPC messages are received:

| Error Code | Error Type | Description |
|------------|-----------|-------------|
| -32700 | Parse Error | Invalid JSON received by server |
| -32602 | Invalid Params | Invalid method parameters |
| -32601 | Method Not Found | Unknown MCP method invoked |
| -32600 | Invalid Request | Malformed JSON-RPC request structure |

**Sources:** [tests/test_http_real_transport.py:372-386](), [tests/test_http_real_transport.py:389-434]()

### Transport Layer Errors

Transport-specific failures that prevent MCP communication:

- **Session initialization failures** - Server unable to create or find session
- **Connection errors** - Network-level failures during HTTP/SSE communication
- **Timeout errors** - Requests exceeding configured timeout limits

**Sources:** [fastapi_mcp/transport/http.py:80-127](), [fastapi_mcp/server.py:115-119]()

### Tool Execution Errors

Errors that occur during the translation and execution of MCP tool calls to FastAPI endpoints:

- **Unknown tool** - Tool name not in operation map
- **Parameter mapping errors** - Unable to map MCP arguments to endpoint parameters
- **HTTP client errors** - Failures making internal ASGI requests

**Sources:** [fastapi_mcp/server.py:484-570]()

---

## Error Flow Through the System

The following diagram shows how errors propagate through the different layers of fastapi-mcp, from the originating layer to the client response.

```mermaid
flowchart TB
    subgraph "Error Sources"
        E1["FastAPI Endpoint<br/>(validation, 404, 500)"]
        E2["MCP Protocol<br/>(parse, invalid method)"]
        E3["Transport Layer<br/>(session, connection)"]
        E4["Tool Execution<br/>(unknown tool, mapping)"]
    end
    
    subgraph "Error Detection & Capture"
        D1["_execute_api_tool<br/>[server.py:484-570]"]
        D2["handle_fastapi_request<br/>[http.py:80-127]"]
        D3["StreamableHTTPSessionManager<br/>(from mcp library)"]
    end
    
    subgraph "Error Transformation"
        T1["Check status_code<br/>[server.py:558-561]<br/>400-599 → Exception"]
        T2["JSON-RPC Error<br/>Response Builder"]
        T3["HTTPException<br/>status_code + detail"]
    end
    
    subgraph "Client Response"
        R1["CallToolResult<br/>isError=true<br/>TextContent"]
        R2["JSON-RPC Error<br/>error.code + message"]
        R3["HTTP Error<br/>status_code + body"]
    end
    
    E1 --> D1
    E4 --> D1
    D1 --> T1
    T1 --> R1
    
    E2 --> D3
    D3 --> T2
    T2 --> R2
    
    E3 --> D2
    D2 --> T3
    T3 --> R3
    
    R1 -.-> Client["MCP Client"]
    R2 -.-> Client
    R3 -.-> Client
    
    style E1 fill:#ffebee
    style E2 fill:#ffebee
    style E3 fill:#ffebee
    style E4 fill:#ffebee
```

**Diagram: Error Propagation Layers in fastapi-mcp**

**Sources:** [fastapi_mcp/server.py:484-570](), [fastapi_mcp/transport/http.py:80-127]()

---

## Error Detection and Response Format

### Tool Execution Errors

When an MCP tool call fails, the error is captured in the `_execute_api_tool` method and returned as a `CallToolResult` with `isError=true`:

```mermaid
sequenceDiagram
    participant Client as MCP Client
    participant Handler as handle_call_tool
    participant Execute as _execute_api_tool
    participant HTTPClient as httpx.AsyncClient
    participant FastAPI as FastAPI Endpoint
    
    Client->>Handler: call_tool(name, arguments)
    Handler->>Execute: _execute_api_tool(...)
    Execute->>HTTPClient: request(method, path, ...)
    HTTPClient->>FastAPI: ASGI transport
    
    alt Validation Error (422)
        FastAPI-->>HTTPClient: status_code=422<br/>ValidationError details
        HTTPClient-->>Execute: response.status_code=422
        Note over Execute: Check: 400 <= 422 < 600<br/>[server.py:558]
        Execute->>Execute: raise Exception(...)
        Execute-->>Handler: Exception raised
        Handler-->>Client: CallToolResult<br/>isError=true
    end
    
    alt Not Found (404)
        FastAPI-->>HTTPClient: status_code=404<br/>"Item not found"
        HTTPClient-->>Execute: response.status_code=404
        Note over Execute: Check: 400 <= 404 < 600<br/>[server.py:558]
        Execute->>Execute: raise Exception(...)
        Execute-->>Handler: Exception raised
        Handler-->>Client: CallToolResult<br/>isError=true
    end
    
    alt Server Error (500)
        FastAPI-->>HTTPClient: status_code=500<br/>Internal error
        HTTPClient-->>Execute: response.status_code=500
        Note over Execute: Check: 400 <= 500 < 600<br/>[server.py:558]
        Execute->>Execute: raise Exception(...)
        Execute-->>Handler: Exception raised
        Handler-->>Client: CallToolResult<br/>isError=true
    end
    
    alt Success (200-299)
        FastAPI-->>HTTPClient: status_code=200<br/>JSON response
        HTTPClient-->>Execute: response.json()
        Execute->>Execute: Format as TextContent<br/>[server.py:564]
        Execute-->>Handler: List[TextContent]
        Handler-->>Client: CallToolResult<br/>isError=false
    end
```

**Diagram: Error Detection in Tool Execution Flow**

The key error detection logic is at [fastapi_mcp/server.py:558-561]():

```python
if 400 <= response.status_code < 600:
    raise Exception(
        f"Error calling {tool_name}. Status code: {response.status_code}. Response: {response.text}"
    )
```

**Sources:** [fastapi_mcp/server.py:542-570](), [tests/test_mcp_simple_app.py:93-103]()

### MCP Protocol Errors

Protocol-level errors are handled by the `mcp` library's `StreamableHTTPSessionManager`. These errors result in standard JSON-RPC error responses:

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "error": {
    "code": -32700,
    "message": "Parse error"
  }
}
```

Common error codes:
- **-32700**: Parse error (invalid JSON)
- **-32602**: Invalid params (malformed request parameters)
- **-32601**: Method not found (unknown MCP method)

**Sources:** [tests/test_http_real_transport.py:372-386]()

### Transport Layer Errors

Transport errors raise `HTTPException` instances that FastAPI converts to standard HTTP error responses:

```python
# From fastapi_mcp/transport/http.py:91
if not self._session_manager:
    raise HTTPException(status_code=500, detail="Session manager not initialized")

# From fastapi_mcp/transport/http.py:124-126
except Exception:
    logger.exception("Error in StreamableHTTPSessionManager")
    raise HTTPException(status_code=500, detail="Internal server error")
```

**Sources:** [fastapi_mcp/transport/http.py:80-127]()

---

## Response Formats by Error Type

### Successful Tool Call Response

```json
{
  "jsonrpc": "2.0",
  "id": 3,
  "result": {
    "isError": false,
    "content": [
      {
        "type": "text",
        "text": "{\n  \"id\": 1,\n  \"name\": \"Item 1\",\n  \"price\": 10.0\n}"
      }
    ]
  }
}
```

**Sources:** [tests/test_http_real_transport.py:296-308]()

### Failed Tool Call Response (FastAPI Error)

When a FastAPI endpoint returns 4xx/5xx, the error is captured and returned as an error result:

```json
{
  "jsonrpc": "2.0",
  "id": 3,
  "result": {
    "isError": true,
    "content": [
      {
        "type": "text",
        "text": "Error calling get_item. Status code: 404. Response: {\"detail\":\"Item not found\"}"
      }
    ]
  }
}
```

**Sources:** [tests/test_mcp_simple_app.py:180-190](), [fastapi_mcp/server.py:559-561]()

### Validation Error Response

FastAPI validation errors (422 Unprocessable Entity) are captured with full validation details:

```json
{
  "jsonrpc": "2.0",
  "id": 3,
  "result": {
    "isError": true,
    "content": [
      {
        "type": "text",
        "text": "Error calling get_item. Status code: 422. Response: {\"detail\":[{\"loc\":[\"query\",\"item_id\"],\"msg\":\"field required\",\"type\":\"value_error.missing\"}]}"
      }
    ]
  }
}
```

**Sources:** [tests/test_mcp_simple_app.py:106-116](), [tests/test_mcp_complex_app.py:146-163]()

### Protocol Error Response

JSON-RPC protocol violations return standard error responses:

```json
{
  "jsonrpc": "2.0",
  "id": null,
  "error": {
    "code": -32700,
    "message": "Parse error"
  }
}
```

**Sources:** [tests/test_http_real_transport.py:372-386]()

---

## Error Handling Implementation Details

### Exception Handling in _execute_api_tool

The primary error handling logic for tool execution is in the `_execute_api_tool` method:

```mermaid
flowchart TD
    Start["_execute_api_tool called<br/>[server.py:484]"]
    
    CheckTool{"Tool name in<br/>operation_map?<br/>[server.py:501]"}
    
    MapParams["Map parameters<br/>path, query, header, body<br/>[server.py:510-540]"]
    
    MakeRequest["Make HTTP request<br/>via _request method<br/>[server.py:544]"]
    
    CheckStatus{"Status code<br/>400-599?<br/>[server.py:558]"}
    
    ParseJSON["Parse JSON response<br/>[server.py:547-554]"]
    
    ReturnSuccess["Return TextContent<br/>[server.py:564]"]
    
    RaiseError["Raise Exception<br/>with status + response<br/>[server.py:559]"]
    
    CatchException["Catch all exceptions<br/>[server.py:568]"]
    
    ReraisException["Log and re-raise<br/>[server.py:569-570]"]
    
    Start --> CheckTool
    CheckTool -->|No| RaiseError
    CheckTool -->|Yes| MapParams
    MapParams --> MakeRequest
    MakeRequest --> CheckStatus
    CheckStatus -->|Yes| RaiseError
    CheckStatus -->|No| ParseJSON
    ParseJSON --> ReturnSuccess
    
    RaiseError --> CatchException
    MakeRequest -->|Exception| CatchException
    ParseJSON -->|Exception| CatchException
    CatchException --> ReraisException
```

**Diagram: Error Handling Logic in _execute_api_tool**

Key implementation points:

1. **Unknown tool check** [server.py:501-502](): Validates tool name exists before attempting execution
2. **Parameter mapping** [server.py:510-540](): Catches ValueError if parameter names are None
3. **HTTP status check** [server.py:558-561](): Any 4xx or 5xx response becomes an exception
4. **Global exception handler** [server.py:568-570](): Logs all exceptions and re-raises them

**Sources:** [fastapi_mcp/server.py:484-570]()

### HTTP Transport Error Handling

The HTTP transport layer has its own error handling in the `handle_fastapi_request` method:

```python
# Check session manager initialization [http.py:90-91]
if not self._session_manager:
    raise HTTPException(status_code=500, detail="Session manager not initialized")

# Catch all exceptions during request handling [http.py:124-126]
except Exception:
    logger.exception("Error in StreamableHTTPSessionManager")
    raise HTTPException(status_code=500, detail="Internal server error")
```

These HTTP exceptions are converted by FastAPI into standard HTTP error responses with appropriate status codes.

**Sources:** [fastapi_mcp/transport/http.py:80-127]()

---

## Client Error Handling Guidelines

### Detecting Errors in Tool Calls

MCP clients should check the `isError` field in `CallToolResult`:

```python
# Python client example
result = await client_session.call_tool("get_item", {"item_id": 999})

if result.isError:
    # Extract error message from content
    error_text = result.content[0].text
    print(f"Tool call failed: {error_text}")
    
    # Parse status code from error text if needed
    if "404" in error_text:
        print("Item not found")
    elif "422" in error_text:
        print("Validation error")
```

**Sources:** [tests/test_mcp_simple_app.py:93-103](), [tests/test_mcp_simple_app.py:180-190]()

### Handling Protocol Errors

Protocol errors appear as JSON-RPC error responses:

```python
# Check for protocol errors in HTTP responses
response = await http_client.post("/mcp", json={...})
result = response.json()

if "error" in result:
    error_code = result["error"]["code"]
    error_message = result["error"]["message"]
    
    if error_code == -32700:
        # Parse error - invalid JSON
        print("Request contained invalid JSON")
    elif error_code == -32602:
        # Invalid params
        print(f"Invalid parameters: {error_message}")
```

**Sources:** [tests/test_http_real_transport.py:382-385]()

### Retry Strategies

Different error types warrant different retry strategies:

| Error Type | Retry? | Strategy |
|------------|--------|----------|
| 404 Not Found | No | Resource doesn't exist, retrying won't help |
| 422 Validation | No | Fix input parameters before retrying |
| 500 Server Error | Yes | Transient error, exponential backoff recommended |
| Connection Error | Yes | Network issue, retry with backoff |
| Parse Error (-32700) | No | Invalid request format, fix before retrying |

---

## Common Error Scenarios

### Missing Required Parameters

**Scenario:** Client calls tool without required parameters

**Error Response:**
```json
{
  "result": {
    "isError": true,
    "content": [{
      "type": "text",
      "text": "Error calling get_item. Status code: 422. Response: {\"detail\": [{\"loc\": [\"query\", \"item_id\"], \"msg\": \"field required\"}]}"
    }]
  }
}
```

**Source Code:** [tests/test_mcp_simple_app.py:106-116]()

### Resource Not Found

**Scenario:** Client requests item that doesn't exist

**Error Response:**
```json
{
  "result": {
    "isError": true,
    "content": [{
      "type": "text",
      "text": "Error calling get_item. Status code: 404. Response: {\"detail\": \"Item not found\"}"
    }]
  }
}
```

**Source Code:** [tests/test_mcp_simple_app.py:180-190]()

### Invalid JSON in Request

**Scenario:** Malformed JSON sent to MCP endpoint

**Error Response:**
```json
{
  "jsonrpc": "2.0",
  "id": null,
  "error": {
    "code": -32700,
    "message": "Parse error"
  }
}
```

**HTTP Status:** 400 Bad Request

**Source Code:** [tests/test_http_real_transport.py:372-386]()

### Unknown Tool Name

**Scenario:** Client calls tool that doesn't exist in operation map

**Implementation:** [fastapi_mcp/server.py:501-502]()

```python
if tool_name not in operation_map:
    raise Exception(f"Unknown tool: {tool_name}")
```

This raises an exception that propagates as an error result to the client.

### Internal Server Error

**Scenario:** Unhandled exception in FastAPI endpoint

**Error Response:**
```json
{
  "result": {
    "isError": true,
    "content": [{
      "type": "text",
      "text": "Error calling raise_error. Status code: 500. Response: {\"detail\": \"Internal server error\"}"
    }]
  }
}
```

**Source Code:** [tests/test_mcp_simple_app.py:93-103]()

---

## Error Logging

All errors are logged using Python's `logging` module:

- **Tool execution errors:** Logged at exception level with full traceback [server.py:569]()
- **Transport errors:** Logged at exception level [http.py:125]()
- **Context extraction errors:** Logged at error level [server.py:176]()

Configure logging to capture these errors:

```python
import logging

# Enable debug logging for fastapi_mcp
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger("fastapi_mcp")
```

**Sources:** [fastapi_mcp/server.py:16-19](), [fastapi_mcp/transport/http.py:9]()

---

# Page: Examples

# Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [MANIFEST.in](MANIFEST.in)
- [examples/03_custom_exposed_endpoints_example.py](examples/03_custom_exposed_endpoints_example.py)
- [examples/04_separate_server_example.py](examples/04_separate_server_example.py)
- [examples/README.md](examples/README.md)
- [examples/shared/apps/items.py](examples/shared/apps/items.py)

</details>



This page provides an overview of the practical code examples included with fastapi-mcp. These examples demonstrate common integration patterns, deployment strategies, and configuration options. Each example is a working Python script that can be executed directly to see fastapi-mcp in action.

For detailed code walkthroughs of specific categories:
- Basic integration patterns: see [Basic Usage Examples](#7.1)
- Authentication and authorization patterns: see [Authentication Examples](#7.2)
- Endpoint filtering and customization: see [Filtering and Customization Examples](#7.3)

For architectural patterns and deployment strategies, see [Deployment Patterns](#4).

---

## Example Repository Structure

All examples are located in the `examples/` directory and share common components to minimize duplication. The structure separates reusable FastAPI applications from the example scripts themselves.

**File Structure Diagram**

```mermaid
graph TB
    subgraph "examples/"
        README["README.md<br/>(Example index)"]
        
        subgraph "Example Scripts"
            EX01["01_basic_usage_example.py"]
            EX02["02_full_schema_description_example.py"]
            EX03["03_custom_exposed_endpoints_example.py"]
            EX04["04_separate_server_example.py"]
            EX05["05_reregister_tools_example.py"]
            EX06["06_custom_mcp_router_example.py"]
            EX07["07_configure_http_timeout_example.py"]
        end
        
        subgraph "shared/"
            subgraph "shared/apps/"
                ItemsApp["items.py<br/>(Sample FastAPI app)"]
            end
            Setup["setup.py<br/>(Logging utilities)"]
        end
    end
    
    EX01 --> ItemsApp
    EX01 --> Setup
    EX02 --> ItemsApp
    EX02 --> Setup
    EX03 --> ItemsApp
    EX03 --> Setup
    EX04 --> ItemsApp
    EX04 --> Setup
    EX05 --> ItemsApp
    EX05 --> Setup
    EX06 --> ItemsApp
    EX06 --> Setup
    EX07 --> ItemsApp
    EX07 --> Setup
    
    style ItemsApp fill:#e1f5ff
    style Setup fill:#fff4e1
```

Sources: [examples/README.md:1-12](), [examples/04_separate_server_example.py:1-35](), [examples/03_custom_exposed_endpoints_example.py:1-72](), [examples/shared/apps/items.py:1-126]()

---

## Shared Components

All examples utilize common components to ensure consistency and demonstrate realistic FastAPI applications.

### Items API Application

The shared Items API (`examples/shared/apps/items.py`) provides a complete CRUD API for managing items. This FastAPI application includes:

| Endpoint | Method | Operation ID | Tags | Purpose |
|----------|--------|--------------|------|---------|
| `/items/` | GET | `list_items` | `items` | List all items with pagination |
| `/items/{item_id}` | GET | `get_item` | `items` | Retrieve a specific item |
| `/items/` | POST | `create_item` | `items` | Create a new item |
| `/items/{item_id}` | PUT | `update_item` | `items` | Update an existing item |
| `/items/{item_id}` | DELETE | `delete_item` | `items` | Delete an item |
| `/items/search/` | GET | `search_items` | `search` | Search items with filters |

The API includes pre-populated sample data with 5 items (hammer, screwdriver, wrench, saw, drill) to enable immediate testing.

**Data Model**

The `Item` model defined in [examples/shared/apps/items.py:13-18]() includes:
- `id`: integer identifier
- `name`: item name (string)
- `description`: optional description
- `price`: floating-point price
- `tags`: list of string tags

Sources: [examples/shared/apps/items.py:10-126]()

---

## Example Categories and Progression

The examples are numbered to suggest a learning progression from basic to advanced usage patterns.

**Example Progression Flow**

```mermaid
graph LR
    subgraph "Basic Concepts"
        E01["01_basic_usage_example.py<br/>Same-app deployment"]
        E02["02_full_schema_description_example.py<br/>Response schema config"]
    end
    
    subgraph "Filtering & Selection"
        E03["03_custom_exposed_endpoints_example.py<br/>Operation and tag filtering"]
    end
    
    subgraph "Deployment Patterns"
        E04["04_separate_server_example.py<br/>Separate-app deployment"]
        E05["05_reregister_tools_example.py<br/>Dynamic route registration"]
    end
    
    subgraph "Advanced Configuration"
        E06["06_custom_mcp_router_example.py<br/>Custom routing config"]
        E07["07_configure_http_timeout_example.py<br/>HTTP client customization"]
    end
    
    E01 --> E02
    E02 --> E03
    E03 --> E04
    E04 --> E05
    E05 --> E06
    E06 --> E07
    
    E01 -.->|"Core concept"| E04
    E02 -.->|"Config pattern"| E07
    E03 -.->|"Filtering logic"| E05
```

Sources: [examples/README.md:1-12]()

### Basic Usage (Examples 01-02)

These examples demonstrate fundamental integration patterns:

- **Example 01**: Minimal integration using `FastApiMCP` class with same-app deployment via `mount_http()`
- **Example 02**: Customizing response schemas with `include_response_schemas` and `include_response_schema_description` parameters

See [Basic Usage Examples](#7.1) for detailed walkthroughs.

### Endpoint Filtering (Example 03)

Example 03 demonstrates all filtering mechanisms available in `FastApiMCP`:

| Filter Type | Parameter | Example Usage |
|-------------|-----------|---------------|
| Include operations | `include_operations` | `["get_item", "list_items"]` |
| Exclude operations | `exclude_operations` | `["create_item", "update_item", "delete_item"]` |
| Include tags | `include_tags` | `["items"]` |
| Exclude tags | `exclude_tags` | `["search"]` |
| Combined filters | Multiple parameters | Operations OR tags (greedy matching) |

The example creates five separate `FastApiMCP` instances with different filter configurations mounted at different paths: `/include-operations-mcp`, `/exclude-operations-mcp`, `/include-tags-mcp`, `/exclude-tags-mcp`, and `/combined-include-mcp`.

**Filtering Rules** (from [examples/03_custom_exposed_endpoints_example.py:3-8]()):
- Cannot combine `include_operations` with `exclude_operations`
- Cannot combine `include_tags` with `exclude_tags`
- Can combine operation filtering with tag filtering
- When combining filters, uses greedy matching (endpoints matching either criteria are included)

See [Filtering and Customization Examples](#7.3) for more details.

Sources: [examples/03_custom_exposed_endpoints_example.py:1-72]()

### Deployment Patterns (Examples 04-05)

These examples showcase different architectural approaches:

**Example 04: Separate Server Deployment**

Demonstrates creating an MCP server from one FastAPI app and mounting it to a different app. This pattern is useful when:
- The MCP server needs different operational characteristics (scaling, monitoring)
- The original API should remain unexposed to MCP clients
- Separate security boundaries are required

**Deployment Architecture**

```mermaid
graph LR
    subgraph "Original API"
        ItemsApp["items.py<br/>FastAPI(app)<br/>Port 8001"]
    end
    
    subgraph "MCP Server Process"
        MCPApp["FastAPI(mcp_app)<br/>Port 8000"]
        MCP["FastApiMCP(app)"]
    end
    
    subgraph "Clients"
        LLM["LLM/MCP Client"]
    end
    
    ItemsApp -.->|"Source only<br/>(not running)"| MCP
    MCP -->|"mount_http()"| MCPApp
    LLM -->|"HTTP requests"| MCPApp
    MCPApp -->|"Internal ASGI calls"| ItemsApp
    
    style MCPApp fill:#e1f5ff
    style ItemsApp fill:#fff4e1
```

The key pattern shown in [examples/04_separate_server_example.py:21-26]() is:
1. Create `FastApiMCP` instance from the original app
2. Create a separate `FastAPI()` instance for the MCP server
3. Mount MCP to the separate app using `mount_http(mcp_app)`
4. Run only the MCP app, leaving the original API unexposed

**Example 05: Dynamic Route Registration**

Demonstrates using `setup_server()` to register routes added after `FastApiMCP` initialization. This pattern supports:
- Late-binding route registration
- Dynamic API composition
- Plugin architectures

See [Dynamic Route Registration](#4.3) for the complete pattern.

Sources: [examples/04_separate_server_example.py:1-35](), [examples/README.md:8-9]()

### Advanced Configuration (Examples 06-07)

**Example 06: Custom MCP Router**

Demonstrates advanced routing configuration for the MCP endpoints, including custom path prefixes and route parameters.

**Example 07: HTTP Timeout Configuration**

Shows how to customize the HTTP client used for internal FastAPI communication. This is important when:
- Endpoints have long processing times
- Custom transport behavior is needed
- Specific timeout policies are required

See [HTTP Client Configuration](#3.4) for configuration details.

Sources: [examples/README.md:10-11]()

---

## Common Patterns in Examples

Several patterns appear consistently across examples:

### Initialization Pattern

```python
from fastapi_mcp import FastApiMCP
from examples.shared.apps.items import app

mcp = FastApiMCP(app, name="Custom Name")
```

All examples import the shared `app` from `examples.shared.apps.items` and create a `FastApiMCP` instance.

### Mounting Pattern

Examples demonstrate two mounting approaches:

**Same-App Mounting** (Examples 01-03, 05-07):
```python
mcp.mount_http()  # Mounts to the same app used for initialization
```

**Separate-App Mounting** (Example 04):
```python
mcp_app = FastAPI()
mcp.mount_http(mcp_app)  # Mounts to a different app
```

### Logging Setup

All examples call `setup_logging()` from [examples/shared/setup.py]() to configure consistent logging output for demonstration purposes.

Sources: [examples/04_separate_server_example.py:8-26](), [examples/03_custom_exposed_endpoints_example.py:10-60]()

---

## Running the Examples

Each example can be executed directly as a standalone script:

```bash
# Navigate to the repository root
cd fastapi_mcp

# Run any example
python -m examples.01_basic_usage_example

# Or with uvicorn explicitly
uvicorn examples.01_basic_usage_example:app --reload
```

The examples include conditional execution blocks using `if __name__ == "__main__"` that automatically start uvicorn when run directly. Default configuration:
- Host: `0.0.0.0` (all interfaces)
- Port: `8000`

After starting an example, the MCP server is available at:
- HTTP transport: `http://localhost:8000/mcp` (default)
- SSE transport: `http://localhost:8000/sse` (if mounted)

Testing examples with an MCP client is covered in [Using with MCP Clients](#6).

Sources: [examples/04_separate_server_example.py:31-34](), [examples/03_custom_exposed_endpoints_example.py:62-71](), [CONTRIBUTING.md:41-57]()

---

# Page: Basic Usage Examples

# Basic Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [examples/README.md](examples/README.md)
- [examples/shared/apps/items.py](examples/shared/apps/items.py)

</details>



## Purpose and Scope

This page provides simple, practical examples for integrating fastapi-mcp into your FastAPI application. These examples demonstrate the minimal configuration needed to expose your FastAPI endpoints as MCP tools and verify the integration works correctly.

For installation instructions, see [Installation and Quick Start](#1.1). For authentication patterns, see [Authentication Examples](#7.2). For advanced filtering and customization, see [Filtering and Customization Examples](#7.3).

---

## Minimal Integration

The simplest way to add MCP capabilities to a FastAPI application requires only three lines of code, as shown in [README.md:69-79]():

```python
from fastapi import FastAPI
from fastapi_mcp import FastApiMCP

app = FastAPI()

mcp = FastApiMCP(app)
mcp.mount()
```

This pattern:
1. Creates a `FastApiMCP` instance by passing your `FastAPI` app
2. Calls `mount()` to attach the MCP server to your application
3. Automatically exposes all FastAPI endpoints as MCP tools at `/mcp`

### What Happens Behind the Scenes

```mermaid
graph TB
    App["FastAPI app instance"]
    MCP["FastApiMCP(app)"]
    Mount["mcp.mount()"]
    
    OpenAPI["OpenAPI Schema<br/>from app.openapi()"]
    Tools["MCP Tools<br/>(converted from endpoints)"]
    Server["mcp.server.lowlevel.Server"]
    HTTPTransport["FastApiHttpSessionManager"]
    Route["/mcp endpoint<br/>mounted on app"]
    
    App -->|"passed to"| MCP
    MCP -->|"calls"| Mount
    Mount -->|"extracts"| OpenAPI
    OpenAPI -->|"convert_openapi_to_mcp_tools()"| Tools
    Tools -->|"registered with"| Server
    Server -->|"wrapped by"| HTTPTransport
    HTTPTransport -->|"mounted as"| Route
    Route -->|"attached to"| App
```

**Diagram: Initialization Flow from FastAPI App to MCP Endpoint**

Sources: [README.md:69-79](), [fastapi_mcp/server.py]()

---

## Example Application Structure

The repository includes a sample items application in [examples/shared/apps/items.py:1-126]() that demonstrates a typical FastAPI app with CRUD operations:

| Endpoint | Method | Operation ID | Purpose |
|----------|--------|--------------|---------|
| `/items/` | GET | `list_items` | List items with pagination |
| `/items/{item_id}` | GET | `get_item` | Retrieve specific item |
| `/items/` | POST | `create_item` | Create new item |
| `/items/{item_id}` | PUT | `update_item` | Update existing item |
| `/items/{item_id}` | DELETE | `delete_item` | Delete item |
| `/items/search/` | GET | `search_items` | Search with filters |

Each endpoint is annotated with:
- `tags` for grouping (e.g., `["items"]`, `["search"]`)
- `operation_id` for unique identification
- `response_model` for schema validation
- Docstrings for tool descriptions

Sources: [examples/shared/apps/items.py:24-114]()

---

## Basic Integration Pattern

```mermaid
flowchart LR
    subgraph "Before Integration"
        FA["FastAPI App<br/>with endpoints"]
        Swagger["Swagger UI<br/>/docs"]
    end
    
    subgraph "After Integration"
        FA2["Same FastAPI App"]
        Swagger2["Swagger UI<br/>(unchanged)"]
        MCPEndpoint["/mcp<br/>MCP endpoint"]
        Tools["MCP Tools<br/>(auto-generated)"]
    end
    
    FA --> FA2
    Swagger --> Swagger2
    FA2 --> Swagger2
    FA2 --> MCPEndpoint
    MCPEndpoint --> Tools
```

**Diagram: Non-Invasive Integration - Existing Functionality Preserved**

The integration is non-invasive:
- Existing endpoints continue to work unchanged
- Swagger/OpenAPI documentation remains available at `/docs`
- No modifications to existing route handlers required
- Original FastAPI dependencies and middleware are preserved

Sources: [README.md:88-97]()

---

## Verifying the Integration

### Checking Available Tools

After mounting the MCP server, tools are accessible via the MCP protocol. Each FastAPI endpoint becomes an MCP tool with:

| FastAPI Element | Maps To MCP Tool |
|-----------------|------------------|
| Operation ID | Tool name (e.g., `list_items`) |
| Endpoint docstring | Tool description |
| Path parameters | Required tool arguments |
| Query parameters | Optional tool arguments |
| Request body schema | Nested tool arguments |
| Response schema | Tool response format |

```mermaid
graph LR
    subgraph "FastAPI Endpoint"
        Path["/items/{item_id}"]
        OpID["operation_id='get_item'"]
        PathParam["item_id: int"]
        Docstring["Get a specific item..."]
        Response["response_model=Item"]
    end
    
    subgraph "MCP Tool"
        ToolName["name: 'get_item'"]
        ToolDesc["description: 'Get a specific...'"]
        ToolArgs["arguments.item_id<br/>(integer, required)"]
        ToolSchema["inputSchema<br/>(JSON Schema)"]
    end
    
    OpID -->|"becomes"| ToolName
    Docstring -->|"becomes"| ToolDesc
    PathParam -->|"becomes"| ToolArgs
    Path & PathParam & Response -->|"converted to"| ToolSchema
```

**Diagram: FastAPI Endpoint to MCP Tool Mapping**

Sources: [fastapi_mcp/openapi/convert.py](), [examples/shared/apps/items.py:34-43]()

---

## Running the Server

Once integrated, the FastAPI application can be run normally:

```bash
uvicorn app:app --reload
```

The application will serve:
- Original FastAPI endpoints at their defined paths
- MCP server at `/mcp` (by default)
- SSE transport at `/sse` (if enabled via `mount_sse()`)

### Default Mount Points

| Method | Default Path | Transport Type | Status |
|--------|-------------|----------------|---------|
| `mount()` | `/mcp` | HTTP (Streamable) | Recommended |
| `mount_http()` | `/mcp` | HTTP (Streamable) | Same as `mount()` |
| `mount_sse()` | `/sse` | Server-Sent Events | Legacy support |

For transport details, see [HTTP Transport](#5.1) and [SSE Transport](#5.2).

Sources: [fastapi_mcp/server.py](), [README.md:69-81]()

---

## Code Entity Reference

### Key Classes and Methods

```mermaid
classDiagram
    class FastAPI {
        +routes
        +openapi()
    }
    
    class FastApiMCP {
        -app: FastAPI
        -mcp_server: Server
        -operation_map: dict
        +__init__(app, ...)
        +mount(path="/mcp")
        +mount_http(path="/mcp")
        +mount_sse(path="/sse")
        +setup_server()
    }
    
    class Server {
        +list_tools()
        +call_tool()
    }
    
    FastAPI --o FastApiMCP : passed to
    FastApiMCP --> Server : creates
```

**Diagram: Core Class Relationships**

### Initialization Parameters

The `FastApiMCP` constructor accepts the following key parameters (with defaults shown in [fastapi_mcp/server.py]()):

- `app: FastAPI` - The FastAPI application instance (required)
- `allowed_operation_ids: list[str] | None` - Whitelist of operations to expose
- `allowed_tags: list[str] | None` - Whitelist of tags to expose
- `auth_config: AuthConfig | None` - Authentication configuration
- `include_response_schemas: bool` - Include response schemas in tool descriptions

Sources: [fastapi_mcp/server.py](), [fastapi_mcp/__init__.py]()

---

## Common Patterns

### Pattern 1: Mount on Custom Path

```python
mcp = FastApiMCP(app)
mcp.mount(path="/api/mcp")  # Available at /api/mcp instead of /mcp
```

### Pattern 2: Multiple Transport Types

```python
mcp = FastApiMCP(app)
mcp.mount_http(path="/mcp")      # Modern HTTP transport
mcp.mount_sse(path="/sse")       # Legacy SSE transport
```

### Pattern 3: Delayed Mounting

```python
mcp = FastApiMCP(app)
# ... configure more options ...
mcp.mount()  # Mount after configuration
```

These patterns allow flexibility in how the MCP server is exposed while maintaining the same underlying functionality.

Sources: [examples/README.md:1-12]()

---

## Next Steps

After completing basic integration:

1. **Add Authentication**: See [Authentication Examples](#7.2) for OAuth, JWT, and custom auth patterns
2. **Filter Endpoints**: See [Filtering and Customization Examples](#7.3) to control which endpoints are exposed
3. **Separate Deployment**: See [Separate-App Deployment](#4.2) for running MCP server independently
4. **Connect Clients**: See [Using with MCP Clients](#6) for connecting LLMs and other MCP clients

Sources: [examples/README.md:1-12](), [README.md:83-85]()

---

# Page: Authentication Examples

# Authentication Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/03_custom_exposed_endpoints_example.py](examples/03_custom_exposed_endpoints_example.py)
- [examples/04_separate_server_example.py](examples/04_separate_server_example.py)
- [examples/09_auth_example_auth0.py](examples/09_auth_example_auth0.py)
- [fastapi_mcp/types.py](fastapi_mcp/types.py)
- [tests/test_mcp_complex_app.py](tests/test_mcp_complex_app.py)
- [tests/test_mcp_simple_app.py](tests/test_mcp_simple_app.py)
- [tests/test_types_validation.py](tests/test_types_validation.py)

</details>



This page provides practical examples demonstrating authentication patterns with fastapi-mcp. These examples show how to integrate OAuth 2.1, JWT tokens, and custom authentication mechanisms while preserving FastAPI's native authentication and authorization patterns.

For detailed configuration options and reference documentation, see [Authentication Configuration](#3.3). For information about how authentication is configured in `AuthConfig`, see [Configuration Types Reference](#9.2).

---

## How Authentication Works in fastapi-mcp

fastapi-mcp preserves FastAPI's native authentication by forwarding HTTP headers, cookies, and query parameters from MCP clients through to your FastAPI endpoints. This allows your existing `Depends()` dependencies to function exactly as they would for regular HTTP requests.

**Key Mechanism: HTTPRequestInfo**

The `HTTPRequestInfo` object [fastapi_mcp/types.py:22-29]() captures the original request context and forwards it during tool execution:

```python
class HTTPRequestInfo(BaseType):
    method: str
    path: str
    headers: Dict[str, str]
    cookies: Dict[str, str]
    query_params: Dict[str, str]
    body: Any
```

When a tool is executed, headers like `Authorization` are extracted and passed to the internal ASGI request, allowing your FastAPI dependencies to validate credentials as usual.

**Sources:** [fastapi_mcp/types.py:22-29](), [tests/test_mcp_simple_app.py:252-328]()

---

## Authentication Flow Architecture

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Transport as "Transport Layer"
    participant MCP as "FastApiMCP Server"
    participant Extract as "HTTPRequestInfo Extraction"
    participant Deps as "FastAPI Dependencies"
    participant Endpoint as "FastAPI Endpoint"
    
    Client->>Transport: "Request with Authorization header"
    Transport->>MCP: "Forward to handle_call_tool"
    MCP->>Extract: "Extract from request_ctx"
    Extract->>MCP: "HTTPRequestInfo with headers"
    MCP->>Deps: "Internal ASGI request with headers"
    Deps->>Deps: "validate_token(Authorization)"
    
    alt "Authentication Successful"
        Deps->>Endpoint: "Authenticated request"
        Endpoint->>MCP: "Response data"
        MCP->>Client: "Tool result"
    else "Authentication Failed"
        Deps->>MCP: "HTTPException(401)"
        MCP->>Client: "Error: Unauthorized"
    end
```

This diagram shows how authentication credentials flow from MCP clients through to FastAPI dependencies without modification.

**Sources:** [tests/test_mcp_simple_app.py:373-424](), [examples/09_auth_example_auth0.py:53-88]()

---

## Example 1: Basic Bearer Token Authentication

This example shows a simple JWT Bearer token authentication pattern using FastAPI dependencies.

### Implementation

```python
from fastapi import FastAPI, Depends, HTTPException, Request, status
from fastapi_mcp import FastApiMCP, AuthConfig
import jwt

app = FastAPI()

async def verify_bearer_token(request: Request) -> dict:
    """Dependency that validates Bearer tokens"""
    auth_header = request.headers.get("authorization", "")
    
    if not auth_header.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authorization header"
        )
    
    token = auth_header.split(" ")[1]
    
    try:
        # Validate the token (pseudo-code)
        payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        return payload
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token"
        )

@app.get("/api/protected", operation_id="protected_endpoint")
async def protected_endpoint(payload: dict = Depends(verify_bearer_token)):
    """This endpoint requires authentication"""
    user_id = payload.get("sub")
    return {"message": f"Hello, {user_id}!", "data": payload}

# Configure MCP with authentication
mcp = FastApiMCP(
    app,
    name="Bearer Token Example",
    auth_config=AuthConfig(
        dependencies=[Depends(verify_bearer_token)],
        issuer="https://your-auth-server.com"
    )
)
mcp.mount_http()
```

### How It Works

1. **Request arrives** with `Authorization: Bearer <token>` header
2. **HTTPRequestInfo captures** the header [tests/test_mcp_simple_app.py:266-272]()
3. **Header is forwarded** to the internal ASGI request [tests/test_mcp_simple_app.py:287-292]()
4. **FastAPI dependency runs** `verify_bearer_token()` which extracts and validates the token
5. **On success**, the endpoint executes with the validated payload
6. **On failure**, a 401 error is returned to the MCP client

**Sources:** [examples/09_auth_example_auth0.py:53-88](), [tests/test_mcp_simple_app.py:252-293]()

---

## Example 2: Auth0 OAuth Integration

This is a complete example showing Auth0 integration with OAuth 2.1 and automatic proxy setup.

### Configuration

```python
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    auth0_domain: str              # e.g., "your-tenant.auth0.com"
    auth0_audience: str            # e.g., "https://your-tenant.auth0.com/api/v2/"
    auth0_client_id: str
    auth0_client_secret: str
    
    @property
    def auth0_jwks_url(self):
        return f"https://{self.auth0_domain}/.well-known/jwks.json"
    
    @property
    def auth0_oauth_metadata_url(self):
        return f"https://{self.auth0_domain}/.well-known/openid-configuration"

settings = Settings()  # Loads from .env file
```

### Token Verification

The verification function uses JWT validation with JWKS public keys [examples/09_auth_example_auth0.py:53-88]():

```python
async def verify_auth(request: Request) -> dict[str, Any]:
    import jwt
    
    auth_header = request.headers.get("authorization", "")
    if not auth_header.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authorization header"
        )
    
    token = auth_header.split(" ")[1]
    header = jwt.get_unverified_header(token)
    
    # Handle encrypted tokens (JWE)
    if header.get("alg") == "dir" and header.get("enc") == "A256GCM":
        raise ValueError(
            "Token is encrypted, offline validation not possible. "
            "Specify audience when requesting token."
        )
    
    # Validate JWT
    if header.get("alg") in ["RS256", "HS256"]:
        claims = jwt.decode(
            token,
            app.state.jwks_public_key,  # Loaded at startup
            algorithms=["RS256", "HS256"],
            audience=settings.auth0_audience,
            issuer=f"https://{settings.auth0_domain}/",
            options={"verify_signature": True}
        )
        return claims
    
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Unauthorized"
    )

async def get_current_user_id(claims: dict = Depends(verify_auth)) -> str:
    user_id = claims.get("sub")
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Unauthorized"
        )
    return user_id
```

### Protected Endpoints

```python
@app.get("/api/public", operation_id="public")
async def public():
    """No authentication required"""
    return {"message": "This is a public route"}

@app.get("/api/protected", operation_id="protected")
async def protected(user_id: str = Depends(get_current_user_id)):
    """Requires valid Auth0 token"""
    return {"message": f"Hello, {user_id}!", "user_id": user_id}
```

### MCP Configuration with Auth0

```python
mcp = FastApiMCP(
    app,
    name="MCP With Auth0",
    description="Example of FastAPI-MCP with Auth0 authentication",
    auth_config=AuthConfig(
        issuer=f"https://{settings.auth0_domain}/",
        authorize_url=f"https://{settings.auth0_domain}/authorize",
        oauth_metadata_url=settings.auth0_oauth_metadata_url,
        audience=settings.auth0_audience,
        client_id=settings.auth0_client_id,
        client_secret=settings.auth0_client_secret,
        dependencies=[Depends(verify_auth)],
        setup_proxies=True  # Auto-setup MCP-compliant OAuth proxies
    )
)
mcp.mount_http()
```

### Auth0 OAuth Architecture

```mermaid
graph TB
    subgraph "MCP Client"
        Client["MCP Client<br/>(npx mcp-remote)"]
    end
    
    subgraph "FastAPI-MCP Server"
        MCPTransport["HTTP Transport"]
        MCPServer["FastApiMCP Server"]
        OAuthProxy["OAuth Proxy Endpoints<br/>(setup_proxies=True)"]
        Metadata["/.well-known/oauth-authorization-server"]
        Registration["/register<br/>(fake dynamic registration)"]
    end
    
    subgraph "Auth0"
        Auth0Metadata["/.well-known/openid-configuration"]
        Auth0Authorize["/authorize"]
        Auth0Token["/oauth/token"]
        Auth0JWKS["/.well-known/jwks.json"]
    end
    
    subgraph "FastAPI Application"
        VerifyAuth["verify_auth Dependency"]
        PublicEndpoint["/api/public"]
        ProtectedEndpoint["/api/protected"]
    end
    
    Client-->|"1. Discover metadata"|Metadata
    Metadata-->|"Proxies"|Auth0Metadata
    Client-->|"2. Register client"|Registration
    Client-->|"3. Start OAuth flow"|OAuthProxy
    OAuthProxy-->|"Proxies"|Auth0Authorize
    Client-->|"4. Exchange code"|OAuthProxy
    OAuthProxy-->|"Proxies"|Auth0Token
    Client-->|"5. Call tool with token"|MCPTransport
    MCPTransport-->MCPServer
    MCPServer-->VerifyAuth
    VerifyAuth-->|"Validate with"|Auth0JWKS
    VerifyAuth-->PublicEndpoint
    VerifyAuth-->ProtectedEndpoint
```

**Key Features:**

| Feature | Configuration | Purpose |
|---------|--------------|---------|
| `setup_proxies=True` | [examples/09_auth_example_auth0.py:126]() | Automatically creates MCP-compliant OAuth proxy endpoints |
| `setup_fake_dynamic_registration=True` | Default | Creates `/register` endpoint for dynamic client registration (RFC 7591) |
| `dependencies=[Depends(verify_auth)]` | [examples/09_auth_example_auth0.py:125]() | Enforces authentication on all MCP tool calls |
| `audience` | [examples/09_auth_example_auth0.py:122]() | Default audience when client doesn't specify one |

**Sources:** [examples/09_auth_example_auth0.py:1-138](), [fastapi_mcp/types.py:172-366]()

---

## Example 3: Custom Authentication Dependencies

You can use any FastAPI dependency for authentication, including multiple dependencies for authorization layers.

### Multi-Level Authorization

```python
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi_mcp import FastApiMCP, AuthConfig

app = FastAPI()

# Level 1: Verify the token is valid
async def verify_token(request: Request) -> dict:
    # Extract and validate token
    token = extract_token(request)
    payload = validate_token(token)
    return payload

# Level 2: Verify user has required role
async def require_admin(payload: dict = Depends(verify_token)) -> dict:
    if payload.get("role") != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    return payload

# Level 3: Verify user has specific permission
def require_permission(permission: str):
    async def permission_checker(
        payload: dict = Depends(require_admin)
    ) -> dict:
        if permission not in payload.get("permissions", []):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Permission '{permission}' required"
            )
        return payload
    return permission_checker

@app.delete("/api/users/{user_id}", operation_id="delete_user")
async def delete_user(
    user_id: str,
    payload: dict = Depends(require_permission("users:delete"))
):
    """Only admin users with users:delete permission can call this"""
    return {"message": f"User {user_id} deleted"}

# MCP configuration enforces base authentication
mcp = FastApiMCP(
    app,
    auth_config=AuthConfig(
        dependencies=[Depends(verify_token)],
        issuer="https://your-auth-server.com"
    )
)
```

### Custom Header Authentication

You can configure additional custom headers to be forwarded [tests/test_mcp_simple_app.py:26-34]():

```python
mcp = FastApiMCP(
    app,
    name="Custom Header Example",
    headers=["X-API-Key", "X-Custom-Auth"],
    auth_config=AuthConfig(
        dependencies=[Depends(verify_api_key)]
    )
)
```

**Sources:** [examples/09_auth_example_auth0.py:90-111](), [tests/test_mcp_simple_app.py:26-34](), [tests/test_mcp_simple_app.py:330-371]()

---

## Example 4: Testing Authentication with Header Passthrough

The test suite demonstrates how headers are properly forwarded during tool execution.

### Header Passthrough Test Pattern

```mermaid
graph LR
    subgraph "Test Setup"
        MockRequest["HTTPRequestInfo<br/>with headers"]
    end
    
    subgraph "FastApiMCP Execution"
        ExecuteTool["_execute_api_tool()"]
        Request["_request()"]
    end
    
    subgraph "Verification"
        AssertHeaders["Assert headers present<br/>in _request() call"]
    end
    
    MockRequest-->|"Pass to"|ExecuteTool
    ExecuteTool-->|"Calls"|Request
    Request-->|"Check args"|AssertHeaders
```

### Test Implementation

The test verifies that `Authorization` headers are correctly passed through [tests/test_mcp_simple_app.py:252-328]():

```python
@pytest.mark.asyncio
async def test_headers_passthrough_to_tool_handler(fastapi_mcp: FastApiMCP):
    from unittest.mock import patch, MagicMock
    from fastapi_mcp.types import HTTPRequestInfo
    
    # Mock the internal _request method
    with patch.object(fastapi_mcp, "_request") as mock_request:
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.text = '{"result": "success"}'
        mock_response.json.return_value = {"result": "success"}
        mock_request.return_value = mock_response
        
        # Create request with Authorization header
        http_request_info = HTTPRequestInfo(
            method="POST",
            path="/test",
            headers={"Authorization": "Bearer token123"},
            cookies={},
            query_params={},
            body=None
        )
        
        # Execute tool
        await fastapi_mcp._execute_api_tool(
            client=fastapi_mcp._http_client,
            tool_name="get_item",
            arguments={"item_id": 1},
            operation_map=fastapi_mcp.operation_map,
            http_request_info=http_request_info
        )
        
        # Verify headers were passed through
        assert mock_request.called
        headers_arg = mock_request.call_args[0][4]  # 5th argument
        assert "Authorization" in headers_arg
        assert headers_arg["Authorization"] == "Bearer token123"
```

### Context Extraction Test

Tests also verify that `HTTPRequestInfo` is properly extracted from the MCP request context [tests/test_mcp_simple_app.py:373-424]():

```python
@pytest.mark.asyncio
async def test_context_extraction_in_tool_handler(fastapi_mcp: FastApiMCP):
    from unittest.mock import patch, MagicMock
    from mcp.server.lowlevel.server import request_ctx
    
    # Create fake HTTP request with headers
    fake_http_request = MagicMock()
    fake_http_request.method = "POST"
    fake_http_request.url.path = "/test"
    fake_http_request.headers = {
        "Authorization": "Bearer token-123",
        "X-Custom": "custom-value-123"
    }
    
    # Create request context
    fake_request_context = MagicMock()
    fake_request_context.request = fake_http_request
    
    # Set context
    token = request_ctx.set(fake_request_context)
    try:
        with patch.object(fastapi_mcp, "_execute_api_tool") as mock_execute:
            mock_execute.return_value = [types.TextContent(type="text", text="success")]
            
            # Call tool handler
            call_request = types.CallToolRequest(
                method="tools/call",
                params=types.CallToolRequestParams(
                    name="get_item",
                    arguments={"item_id": 1}
                )
            )
            await fastapi_mcp.server.request_handlers[types.CallToolRequest](call_request)
            
            # Verify HTTPRequestInfo was extracted
            http_request_info = mock_execute.call_args.kwargs["http_request_info"]
            assert http_request_info.method == "POST"
            assert http_request_info.headers["Authorization"] == "Bearer token-123"
            assert http_request_info.headers["X-Custom"] == "custom-value-123"
    finally:
        request_ctx.reset(token)
```

**Sources:** [tests/test_mcp_simple_app.py:252-444]()

---

## Header Configuration Reference

### Default Headers

By default, fastapi-mcp forwards these standard headers:

| Header | Purpose |
|--------|---------|
| `Authorization` | Bearer tokens, Basic auth, etc. |
| `Cookie` | Session cookies |
| `Content-Type` | Request content type |

### Custom Headers

Additional headers can be forwarded by specifying them in the `headers` parameter [tests/test_mcp_simple_app.py:31]():

```python
mcp = FastApiMCP(
    app,
    headers=["X-API-Key", "X-Tenant-ID", "X-Request-ID"]
)
```

Both uppercase and lowercase header names are supported [tests/test_mcp_simple_app.py:294-327]().

**Sources:** [tests/test_mcp_simple_app.py:26-34](), [tests/test_mcp_simple_app.py:330-371]()

---

## AuthConfig Validation

The `AuthConfig` model [fastapi_mcp/types.py:172-366]() enforces several validation rules:

### Required Fields Validation

```python
# At least one of these must be provided:
# - issuer
# - custom_oauth_metadata
# - dependencies

# Valid configurations:
AuthConfig(issuer="https://example.com")
AuthConfig(custom_oauth_metadata={...})
AuthConfig(dependencies=[Depends(verify_auth)])
```

### Proxy Setup Requirements

```python
# When setup_proxies=True:
# - client_id is required
# - client_secret is required if setup_fake_dynamic_registration=True

AuthConfig(
    issuer="https://example.com",
    setup_proxies=True,
    client_id="required-client-id",
    client_secret="required-if-using-registration"
)
```

**Sources:** [fastapi_mcp/types.py:354-366](), [tests/test_types_validation.py:58-112]()

---

## Complete Example Matrix

| Pattern | Use Case | Dependencies | Setup Proxies |
|---------|----------|--------------|---------------|
| Bearer Token | Simple JWT auth | `[Depends(verify_token)]` | No |
| Auth0 OAuth | Full OAuth 2.1 flow | `[Depends(verify_auth)]` | Yes |
| Custom Headers | API key auth | `[Depends(verify_api_key)]` | No |
| Multi-Level | Role + permission checks | `[Depends(require_role)]` | No |
| Public + Protected | Mixed auth requirements | Per-endpoint dependencies | Optional |

All patterns leverage FastAPI's native `Depends()` mechanism, ensuring your existing authentication logic works without modification.

**Sources:** [examples/09_auth_example_auth0.py:1-138](), [tests/test_mcp_simple_app.py:252-444]()

---

# Page: Filtering and Customization Examples

# Filtering and Customization Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [MANIFEST.in](MANIFEST.in)
- [examples/03_custom_exposed_endpoints_example.py](examples/03_custom_exposed_endpoints_example.py)
- [examples/04_separate_server_example.py](examples/04_separate_server_example.py)
- [examples/README.md](examples/README.md)
- [tests/test_basic_functionality.py](tests/test_basic_functionality.py)
- [tests/test_configuration.py](tests/test_configuration.py)

</details>



This page demonstrates practical examples of filtering FastAPI endpoints and customizing MCP tool descriptions. It shows how to control which endpoints are exposed as MCP tools and how to configure the detail level of tool descriptions.

For conceptual information about filtering options, see [Endpoint Filtering](#3.1). For detailed configuration reference, see [Response Schema Configuration](#3.2). For authentication-related customization, see [Authentication Examples](#7.2).

## Overview of Customization Options

The `FastApiMCP` class provides several parameters for filtering and customization:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `include_operations` | `list[str]` | Whitelist specific operation IDs to expose |
| `exclude_operations` | `list[str]` | Blacklist specific operation IDs from exposure |
| `include_tags` | `list[str]` | Whitelist endpoints with specific tags |
| `exclude_tags` | `list[str]` | Blacklist endpoints with specific tags |
| `describe_all_responses` | `bool` | Include all response status codes in descriptions |
| `describe_full_response_schema` | `bool` | Include full JSON schemas in descriptions |

Sources: [fastapi_mcp/server.py:1-100]()

## Endpoint Filtering by Operation ID

### Including Specific Operations

This example shows how to expose only a subset of endpoints by specifying their operation IDs:

```python
from fastapi import FastAPI
from fastapi_mcp import FastApiMCP

app = FastAPI()

@app.get("/items/", operation_id="list_items")
async def list_items():
    return [{"id": 1, "name": "Item 1"}]

@app.get("/items/{item_id}", operation_id="get_item")
async def get_item(item_id: int):
    return {"id": item_id, "name": f"Item {item_id}"}

@app.post("/items/", operation_id="create_item")
async def create_item(name: str):
    return {"id": 2, "name": name}

# Only expose read operations
mcp = FastApiMCP(
    app,
    include_operations=["list_items", "get_item"]
)
```

**Result**: Only `list_items` and `get_item` tools are available to MCP clients. The `create_item` endpoint remains accessible via FastAPI but not via MCP.

Sources: [examples/03_custom_exposed_endpoints_example.py:19-24](), [tests/test_configuration.py:376-378]()

### Excluding Specific Operations

This example shows how to hide specific endpoints while exposing all others:

```python
# Expose all operations except delete
mcp = FastApiMCP(
    app,
    exclude_operations=["delete_item", "create_item"]
)
```

**Result**: All endpoints are exposed as MCP tools except `delete_item` and `create_item`.

Sources: [examples/03_custom_exposed_endpoints_example.py:26-31](), [tests/test_configuration.py:381-383]()

### Operation Filtering Diagram

```mermaid
flowchart LR
    subgraph "FastAPI App"
        E1["list_items"]
        E2["get_item"]
        E3["create_item"]
        E4["update_item"]
        E5["delete_item"]
    end
    
    subgraph "Filtering Logic"
        F1["include_operations<br/>['list_items', 'get_item']"]
        F2["exclude_operations<br/>['delete_item']"]
    end
    
    subgraph "MCP Tools"
        T1["list_items tool"]
        T2["get_item tool"]
        T3["create_item tool"]
        T4["update_item tool"]
    end
    
    E1 -->|"included"| F1
    E2 -->|"included"| F1
    E3 -.->|"filtered out"| F1
    E4 -.->|"filtered out"| F1
    E5 -.->|"filtered out"| F1
    
    F1 --> T1
    F1 --> T2
    
    E1 --> F2
    E2 --> F2
    E3 --> F2
    E4 --> F2
    E5 -.->|"excluded"| F2
    
    F2 --> T1
    F2 --> T2
    F2 --> T3
    F2 --> T4
```

Sources: [tests/test_configuration.py:346-406]()

## Endpoint Filtering by Tags

### Including Specific Tags

FastAPI endpoints can have multiple tags. This example filters by tags:

```python
app = FastAPI()

@app.get("/items/", operation_id="list_items", tags=["items", "read"])
async def list_items():
    return [{"id": 1}]

@app.get("/items/{item_id}", operation_id="get_item", tags=["items", "read"])
async def get_item(item_id: int):
    return {"id": item_id}

@app.post("/items/", operation_id="create_item", tags=["items", "write"])
async def create_item(name: str):
    return {"id": 2, "name": name}

@app.delete("/items/{item_id}", operation_id="delete_item", tags=["items", "delete"])
async def delete_item(item_id: int):
    return {"deleted": item_id}

# Only expose read operations
mcp = FastApiMCP(
    app,
    include_tags=["read"]
)
```

**Result**: Only endpoints tagged with `"read"` are exposed. Since `list_items` and `get_item` both have the `"read"` tag, both become MCP tools.

Sources: [examples/03_custom_exposed_endpoints_example.py:33-38](), [tests/test_configuration.py:386-388]()

### Excluding Specific Tags

```python
# Expose all operations except write and delete
mcp = FastApiMCP(
    app,
    exclude_tags=["write", "delete"]
)
```

**Result**: Endpoints with `"write"` or `"delete"` tags are filtered out. Only read operations are exposed.

Sources: [examples/03_custom_exposed_endpoints_example.py:40-45](), [tests/test_configuration.py:391-393]()

### Tag Filtering Behavior

```mermaid
graph TB
    subgraph "Endpoint Definitions"
        E1["list_items<br/>tags: ['items', 'read']"]
        E2["get_item<br/>tags: ['items', 'read']"]
        E3["create_item<br/>tags: ['items', 'write']"]
        E4["delete_item<br/>tags: ['items', 'delete']"]
    end
    
    subgraph "include_tags=['read']"
        I1["Tag Match Check"]
        I2["list_items: ✓"]
        I3["get_item: ✓"]
        I4["create_item: ✗"]
        I5["delete_item: ✗"]
    end
    
    subgraph "exclude_tags=['write', 'delete']"
        X1["Tag Exclusion Check"]
        X2["list_items: ✓"]
        X3["get_item: ✓"]
        X4["create_item: ✗"]
        X5["delete_item: ✗"]
    end
    
    E1 --> I1
    E2 --> I1
    E3 --> I1
    E4 --> I1
    
    I1 --> I2
    I1 --> I3
    I1 --> I4
    I1 --> I5
    
    E1 --> X1
    E2 --> X1
    E3 --> X1
    E4 --> X1
    
    X1 --> X2
    X1 --> X3
    X1 --> X4
    X1 --> X5
```

Sources: [tests/test_configuration.py:386-393]()

## Combined Filtering

### Operations and Tags Together

When combining filters, a greedy (OR) approach is used. Endpoints matching either criteria are included:

```python
# Include delete_item by operation ID OR anything with search tag
mcp = FastApiMCP(
    app,
    include_operations=["delete_item"],
    include_tags=["search"]
)
```

If your app has:
- `delete_item` with tags `["items", "delete"]`
- `search_items` with tags `["search"]`
- `list_items` with tags `["items"]`

**Result**: Both `delete_item` (matched by operation) and `search_items` (matched by tag) are included, but `list_items` is excluded.

Sources: [examples/03_custom_exposed_endpoints_example.py:47-53](), [tests/test_configuration.py:395-398]()

### Invalid Filter Combinations

These combinations raise `ValueError`:

```python
# ERROR: Cannot use both include and exclude for operations
FastApiMCP(app, include_operations=["op1"], exclude_operations=["op2"])

# ERROR: Cannot use both include and exclude for tags
FastApiMCP(app, include_tags=["tag1"], exclude_tags=["tag2"])
```

Sources: [tests/test_configuration.py:400-405]()

### Combined Filtering Logic

```mermaid
flowchart TD
    Start["FastAPI Endpoints"]
    
    ValidateFilters{"Validate Filter<br/>Combinations"}
    InvalidCombination["Raise ValueError"]
    
    HasIncludeOps{"include_operations<br/>provided?"}
    HasIncludeTags{"include_tags<br/>provided?"}
    HasExcludeOps{"exclude_operations<br/>provided?"}
    HasExcludeTags{"exclude_tags<br/>provided?"}
    
    ApplyIncludeOps["Filter: operation_id<br/>IN include_operations"]
    ApplyIncludeTags["Filter: any tag<br/>IN include_tags"]
    ApplyExcludeOps["Filter: operation_id<br/>NOT IN exclude_operations"]
    ApplyExcludeTags["Filter: no tags<br/>IN exclude_tags"]
    
    UnionResults["Union all<br/>matching endpoints"]
    IntersectResults["Keep endpoints<br/>passing all filters"]
    
    MCPTools["Generate MCP Tools"]
    
    Start --> ValidateFilters
    ValidateFilters -->|"valid"| HasIncludeOps
    ValidateFilters -->|"invalid"| InvalidCombination
    
    HasIncludeOps -->|"yes"| ApplyIncludeOps
    HasIncludeOps -->|"no"| HasIncludeTags
    
    HasIncludeTags -->|"yes"| ApplyIncludeTags
    HasIncludeTags -->|"no"| HasExcludeOps
    
    ApplyIncludeOps --> UnionResults
    ApplyIncludeTags --> UnionResults
    
    UnionResults --> MCPTools
    
    HasExcludeOps -->|"yes"| ApplyExcludeOps
    HasExcludeOps -->|"no"| HasExcludeTags
    
    HasExcludeTags -->|"yes"| ApplyExcludeTags
    HasExcludeTags -->|"no"| MCPTools
    
    ApplyExcludeOps --> IntersectResults
    ApplyExcludeTags --> IntersectResults
    IntersectResults --> MCPTools
```

Sources: [tests/test_configuration.py:346-406]()

## Response Schema Customization

### Default Behavior

By default, only successful response codes (2xx) are included in tool descriptions, with example responses but not full schemas:

```python
mcp = FastApiMCP(app)
# Tool descriptions include:
# - 200 status code with example response
# - No error responses (422, 404, etc.)
# - No full JSON schemas
```

Sources: [tests/test_configuration.py:44-78]()

### Including All Response Codes

To include error responses in tool descriptions:

```python
mcp = FastApiMCP(
    app,
    describe_all_responses=True
)
# Tool descriptions now include:
# - 200 status code with example
# - 422 validation error with example
# - Other defined error responses (404, 403, etc.)
```

For an endpoint with both success and error responses defined, the tool description will contain multiple `**Example Response:**` sections.

Sources: [tests/test_configuration.py:44-104](), [examples/02_full_schema_description_example.py]()

### Including Full Response Schemas

To include complete JSON schemas in tool descriptions:

```python
mcp = FastApiMCP(
    app,
    describe_full_response_schema=True
)
# Tool descriptions now include:
# - 200 status code with example response
# - **Output Schema:** section with full JSON schema
```

Sources: [tests/test_configuration.py:106-137]()

### Combined Response Configuration

For maximum detail in tool descriptions:

```python
mcp = FastApiMCP(
    app,
    describe_all_responses=True,
    describe_full_response_schema=True
)
# Tool descriptions now include:
# - All response status codes (2xx, 4xx, 5xx)
# - Example responses for each status code
# - Full JSON schemas for each response type
```

Sources: [tests/test_configuration.py:139-175]()

### Response Configuration Impact

| Configuration | 200 Response | 422 Response | Output Schema |
|--------------|--------------|--------------|---------------|
| Default | Example only | Not included | Not included |
| `describe_all_responses=True` | Example only | Example included | Not included |
| `describe_full_response_schema=True` | Example + Schema | Not included | Included |
| Both options | Example + Schema | Example + Schema | Included for all |

Sources: [tests/test_configuration.py:44-175]()

## Edge Cases and Special Scenarios

### Endpoints Without Operation IDs

FastAPI automatically generates operation IDs for endpoints that don't specify one:

```python
app = FastAPI()

# No operation_id specified
@app.get("/no-op-id/")
async def no_op_id():
    return {"result": "data"}

mcp = FastApiMCP(app)
# Auto-generated operation ID will be like: "no_op_id_no_op_id__get"
```

You can still filter these endpoints using the auto-generated operation ID.

Sources: [tests/test_configuration.py:482-527]()

### Endpoints Without Tags

Endpoints without tags can still be filtered:

```python
@app.get("/no-tags", operation_id="no_tags")
async def no_tags():
    return {"result": "no tags"}

# include_tags won't match this endpoint
mcp = FastApiMCP(app, include_tags=["items"])
# Result: no_tags is NOT included

# exclude_tags will keep this endpoint
mcp = FastApiMCP(app, exclude_tags=["items"])
# Result: no_tags IS included
```

Endpoints with no tags are treated as having an empty tag set.

Sources: [tests/test_configuration.py:466-480](), [tests/test_configuration.py:556-584]()

### Empty Filter Lists

```python
# Empty include list = include nothing
FastApiMCP(app, include_operations=[])  # 0 tools

# Empty exclude list = exclude nothing (include all)
FastApiMCP(app, exclude_operations=[])  # All tools
```

Sources: [tests/test_configuration.py:426-444]()

### Non-Existent Filters

Specifying non-existent operation IDs or tags is safe but has no effect:

```python
# No error, but no matches
FastApiMCP(app, include_operations=["non_existent"])  # 0 tools

# No effect on other endpoints
FastApiMCP(app, exclude_operations=["non_existent"])  # All tools
```

Sources: [tests/test_configuration.py:446-464]()

## Multiple MCP Servers with Different Configurations

You can create multiple MCP servers from the same FastAPI app with different filtering:

```python
from fastapi import FastAPI
from fastapi_mcp import FastApiMCP

app = FastAPI()

# ... define endpoints ...

# Public API - only read operations
public_mcp = FastApiMCP(
    app,
    name="Public API",
    include_tags=["read"]
)

# Admin API - all operations
admin_mcp = FastApiMCP(
    app,
    name="Admin API"
)

# Monitoring API - only status endpoints
monitoring_mcp = FastApiMCP(
    app,
    name="Monitoring API",
    include_operations=["health_check", "metrics"]
)

# Mount each with different paths
public_mcp.mount_http(mount_path="/public-mcp")
admin_mcp.mount_http(mount_path="/admin-mcp")
monitoring_mcp.mount_http(mount_path="/monitoring-mcp")
```

Each MCP endpoint exposes a different subset of tools, allowing for role-based access or different use cases.

Sources: [examples/03_custom_exposed_endpoints_example.py:55-71]()

### Multiple Server Architecture

```mermaid
graph TB
    subgraph "FastAPI Application"
        App["FastAPI App"]
        E1["GET /items/"]
        E2["GET /items/{id}"]
        E3["POST /items/"]
        E4["PUT /items/{id}"]
        E5["DELETE /items/{id}"]
        E6["GET /health"]
        
        App --> E1
        App --> E2
        App --> E3
        App --> E4
        App --> E5
        App --> E6
    end
    
    subgraph "Public MCP Server"
        PubMCP["FastApiMCP<br/>include_tags=['read']"]
        PubTools["Tools:<br/>list_items, get_item"]
        PubEndpoint["/public-mcp"]
    end
    
    subgraph "Admin MCP Server"
        AdminMCP["FastApiMCP<br/>no filters"]
        AdminTools["Tools:<br/>all endpoints"]
        AdminEndpoint["/admin-mcp"]
    end
    
    subgraph "Monitoring MCP Server"
        MonMCP["FastApiMCP<br/>include_operations=['health_check']"]
        MonTools["Tools:<br/>health_check"]
        MonEndpoint["/monitoring-mcp"]
    end
    
    App -.->|"filtered"| PubMCP
    App -.->|"all"| AdminMCP
    App -.->|"filtered"| MonMCP
    
    PubMCP --> PubTools
    PubTools --> PubEndpoint
    
    AdminMCP --> AdminTools
    AdminTools --> AdminEndpoint
    
    MonMCP --> MonTools
    MonTools --> MonEndpoint
```

Sources: [examples/03_custom_exposed_endpoints_example.py:17-71]()

## Complex Filtering Example

Here's a comprehensive example demonstrating various filtering patterns:

```python
from fastapi import FastAPI
from fastapi_mcp import FastApiMCP

app = FastAPI()

@app.get("/items/", operation_id="list_items", tags=["items", "read"])
async def list_items():
    return [{"id": 1}]

@app.get("/items/{item_id}", operation_id="get_item", tags=["items", "read"])
async def get_item(item_id: int):
    return {"id": item_id}

@app.post("/items/", operation_id="create_item", tags=["items", "write"])
async def create_item(name: str):
    return {"id": 2, "name": name}

@app.put("/items/{item_id}", operation_id="update_item", tags=["items", "write"])
async def update_item(item_id: int, name: str):
    return {"id": item_id, "name": name}

@app.delete("/items/{item_id}", operation_id="delete_item", tags=["items", "delete"])
async def delete_item(item_id: int):
    return {"deleted": item_id}

@app.get("/search/", operation_id="search_items", tags=["search"])
async def search_items(q: str):
    return [{"id": 1, "name": q}]

# Scenario 1: Read-only API
read_only = FastApiMCP(
    app,
    name="Read-Only API",
    include_tags=["read"],
    describe_all_responses=True
)

# Scenario 2: Write operations only
write_only = FastApiMCP(
    app,
    name="Write-Only API",
    include_tags=["write"],
    describe_full_response_schema=True
)

# Scenario 3: Everything except delete
no_delete = FastApiMCP(
    app,
    name="No Delete API",
    exclude_tags=["delete"],
    describe_all_responses=True,
    describe_full_response_schema=True
)

# Scenario 4: Specific operations with full detail
specific = FastApiMCP(
    app,
    name="Specific Operations",
    include_operations=["get_item", "search_items"],
    describe_all_responses=True,
    describe_full_response_schema=True
)
```

**Results Summary**:

| MCP Server | Exposed Tools | Response Detail |
|------------|--------------|-----------------|
| `read_only` | `list_items`, `get_item` | All status codes with examples |
| `write_only` | `create_item`, `update_item` | Success responses with full schemas |
| `no_delete` | All except `delete_item` | All status codes with full schemas |
| `specific` | `get_item`, `search_items` | All status codes with full schemas |

Sources: [tests/test_configuration.py:346-406](), [examples/03_custom_exposed_endpoints_example.py:17-71]()

## Best Practices

### 1. Always Use Operation IDs

Explicitly define operation IDs for clarity:

```python
# Good
@app.get("/items/", operation_id="list_items")
async def list_items():
    pass

# Works but auto-generated ID is less predictable
@app.get("/items/")
async def list_items():
    pass
```

### 2. Use Tags for Logical Grouping

Organize endpoints with meaningful tags:

```python
@app.get("/users/", tags=["users", "read", "public"])
@app.post("/users/", tags=["users", "write", "admin"])
@app.get("/health", tags=["monitoring"])
```

### 3. Choose Appropriate Response Detail

Consider the audience when configuring response descriptions:

- **Development/Testing**: Use `describe_all_responses=True` and `describe_full_response_schema=True` for complete information
- **Production/LLM**: Use defaults for cleaner, more focused tool descriptions
- **Documentation**: Use `describe_full_response_schema=True` for schema details

### 4. Document Filtering Rationale

When using filtering in production, document why certain endpoints are included or excluded:

```python
# Expose only read operations for public LLM access
# Write operations require authentication handled separately
public_mcp = FastApiMCP(
    app,
    name="Public API",
    include_tags=["read"],
    description="Read-only access to public data"
)
```

Sources: [examples/03_custom_exposed_endpoints_example.py:1-8](), [tests/test_configuration.py:346-584]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coveragerc](.coveragerc)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [MANIFEST.in](MANIFEST.in)
- [examples/README.md](examples/README.md)
- [pyproject.toml](pyproject.toml)
- [pytest.ini](pytest.ini)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_openapi_conversion.py](tests/test_openapi_conversion.py)
- [uv.lock](uv.lock)

</details>



This guide is for developers who want to contribute to the fastapi-mcp project itself. It covers the development environment setup, code organization, quality standards, and contribution workflow. For information about using fastapi-mcp in your own projects, see [Overview](#1). For deployment patterns, see [Deployment Patterns](#4).

## Purpose and Scope

This page provides an overview of the development practices and infrastructure for the fastapi-mcp project. Detailed instructions for specific tasks are covered in:

- [Setting Up Development Environment](#8.1) - Installing dependencies and development tools
- [Testing](#8.2) - Running and writing tests
- [Contributing](#8.3) - Submitting pull requests and code review process

---

## Development Workflow Overview

The fastapi-mcp project follows a standard GitHub-based development workflow with modern Python tooling:

```mermaid
graph TB
    Fork["Fork Repository<br/>github.com/tadata-org/fastapi_mcp"]
    Clone["Clone Fork<br/>git clone"]
    Setup["Setup Environment<br/>uv sync"]
    PreCommit["Install Pre-commit Hooks<br/>uv run pre-commit install"]
    
    Branch["Create Feature Branch<br/>git checkout -b feature/name"]
    Code["Write Code"]
    Test["Run Tests<br/>pytest"]
    Type["Type Check<br/>mypy"]
    Lint["Lint & Format<br/>ruff check/format"]
    
    Commit["Commit Changes<br/>git commit"]
    Push["Push to Fork<br/>git push origin"]
    PR["Open Pull Request<br/>to upstream main"]
    Review["Code Review"]
    Merge["Merge to Main"]
    
    Fork --> Clone
    Clone --> Setup
    Setup --> PreCommit
    PreCommit --> Branch
    
    Branch --> Code
    Code --> Test
    Test --> Type
    Type --> Lint
    Lint --> Commit
    
    Commit --> Push
    Push --> PR
    PR --> Review
    Review -->|Changes Requested| Code
    Review -->|Approved| Merge

    style Setup fill:#f9f9f9
    style Test fill:#f9f9f9
    style Type fill:#f9f9f9
    style Lint fill:#f9f9f9
```

**Sources:** [CONTRIBUTING.md:1-143](), [pyproject.toml:1-74]()

---

## Package Management with uv

The project uses `uv` as its package manager and build tool, which provides fast dependency resolution and virtual environment management:

```mermaid
graph LR
    subgraph "Project Files"
        PyProject["pyproject.toml<br/>dependencies<br/>dev dependencies<br/>build config"]
        UvLock["uv.lock<br/>locked versions<br/>hashes"]
    end
    
    subgraph "uv Commands"
        UvSync["uv sync<br/>install deps"]
        UvAdd["uv add<br/>add runtime dep"]
        UvAddDev["uv add --group dev<br/>add dev dep"]
        UvRun["uv run<br/>run command"]
    end
    
    subgraph "Virtual Environment"
        VEnv[".venv/<br/>isolated packages"]
    end
    
    PyProject --> UvSync
    UvLock --> UvSync
    UvSync --> VEnv
    
    UvAdd --> PyProject
    UvAdd --> UvLock
    UvAddDev --> PyProject
    UvAddDev --> UvLock
    
    VEnv --> UvRun
```

**Key commands:**

| Command | Purpose |
|---------|---------|
| `uv sync` | Install/update dependencies from `pyproject.toml` and `uv.lock` |
| `uv add <package>` | Add runtime dependency |
| `uv add --group dev <package>` | Add development dependency |
| `uv run <command>` | Run command in virtual environment |

**Sources:** [CONTRIBUTING.md:6-83](), [pyproject.toml:41-53](), [uv.lock:1-3]()

---

## Code Organization

The codebase is organized into distinct modules with clear responsibilities:

```mermaid
graph TB
    subgraph "Public API"
        Init["fastapi_mcp/__init__.py<br/>FastApiMCP<br/>AuthConfig<br/>OAuthMetadata"]
    end
    
    subgraph "Core Server"
        Server["fastapi_mcp/server.py<br/>FastApiMCP class<br/>mount_http()<br/>mount_sse()<br/>setup_server()"]
        Types["fastapi_mcp/types.py<br/>HTTPRequestInfo<br/>AuthConfig<br/>OAuthMetadata"]
    end
    
    subgraph "OpenAPI Conversion"
        Convert["fastapi_mcp/openapi/convert.py<br/>convert_openapi_to_mcp_tools()<br/>_merge_params()"]
        Utils["fastapi_mcp/openapi/utils.py<br/>clean_schema_for_display()<br/>generate_example_from_schema()"]
    end
    
    subgraph "Transport Layer"
        HTTP["fastapi_mcp/transport/http.py<br/>FastApiHttpSessionManager"]
        SSE["fastapi_mcp/transport/sse.py<br/>FastApiSseTransport"]
    end
    
    subgraph "Execution"
        Execute["fastapi_mcp/execute.py<br/>call_tool()<br/>_execute_tool()"]
    end
    
    subgraph "Tests & Fixtures"
        TestConf["tests/conftest.py<br/>pytest configuration"]
        SimpleApp["tests/fixtures/simple_app.py<br/>simple_fastapi_app fixture"]
        ComplexApp["tests/fixtures/complex_app.py<br/>complex_fastapi_app fixture"]
        TestConversion["tests/test_openapi_conversion.py"]
        TestOther["tests/test_*.py<br/>other test modules"]
    end
    
    subgraph "Examples"
        ExamplesDir["examples/<br/>01_basic_usage_example.py<br/>02_full_schema_description_example.py<br/>..."]
    end
    
    Init --> Server
    Init --> Types
    
    Server --> Convert
    Server --> HTTP
    Server --> SSE
    Server --> Execute
    Server --> Types
    
    Convert --> Utils
    
    TestConf --> SimpleApp
    TestConf --> ComplexApp
    TestConversion --> SimpleApp
    TestConversion --> ComplexApp
    TestOther --> SimpleApp
    TestOther --> ComplexApp
```

**Sources:** [pyproject.toml:63-64](), [tests/conftest.py:1-40](), [examples/README.md:1-12]()

---

## Quality Toolchain

The project uses several tools to maintain code quality, all configured through `pyproject.toml`:

```mermaid
graph TB
    subgraph "Developer Actions"
        WriteCode["Write Code"]
        Commit["Git Commit"]
    end
    
    subgraph "Pre-commit Hooks"
        PreCommitHook["pre-commit<br/>automatic on commit"]
    end
    
    subgraph "Linting & Formatting"
        Ruff["ruff<br/>linter & formatter"]
        RuffCheck["ruff check .<br/>find issues"]
        RuffFormat["ruff format .<br/>auto-format"]
    end
    
    subgraph "Type Checking"
        MyPy["mypy .<br/>static type checking"]
    end
    
    subgraph "Testing"
        Pytest["pytest<br/>test runner"]
        PytestCov["pytest-cov<br/>coverage measurement"]
        AsyncIO["pytest-asyncio<br/>async test support"]
    end
    
    subgraph "Configuration Files"
        PyProjectToml["pyproject.toml<br/>[tool.ruff]<br/>[tool.pytest.ini_options]"]
        PytestIni["pytest.ini<br/>test configuration"]
        CoverageRc[".coveragerc<br/>coverage settings"]
    end
    
    WriteCode --> Commit
    Commit --> PreCommitHook
    
    PreCommitHook --> Ruff
    PreCommitHook --> MyPy
    
    Ruff --> RuffCheck
    Ruff --> RuffFormat
    
    PyProjectToml --> Ruff
    PyProjectToml --> MyPy
    PyProjectToml --> Pytest
    
    PytestIni --> Pytest
    CoverageRc --> PytestCov
    
    Pytest --> PytestCov
    Pytest --> AsyncIO
```

**Tool Configuration:**

| Tool | Configuration | Purpose |
|------|---------------|---------|
| `ruff` | [pyproject.toml:66-68]() | Line length: 120, Target: Python 3.12+ |
| `mypy` | [pyproject.toml:43]() | Static type checking |
| `pytest` | [pyproject.toml:70-73](), [pytest.ini:1-7]() | Asyncio mode: auto, coverage: 80%+ |
| `coverage` | [.coveragerc:1-15]() | Exclude examples/ and tests/, source: fastapi_mcp |
| `pre-commit` | [CONTRIBUTING.md:28-35]() | Automatic quality checks |

**Sources:** [pyproject.toml:41-53,66-73](), [pytest.ini:1-7](), [.coveragerc:1-15](), [CONTRIBUTING.md:86-113]()

---

## Testing Infrastructure

The test suite is organized with fixtures for reusable test applications:

```mermaid
graph TB
    subgraph "Test Entry Point"
        Conftest["tests/conftest.py<br/>pytest configuration<br/>fixture imports"]
    end
    
    subgraph "Fixtures"
        Types["tests/fixtures/types.py<br/>type definitions"]
        ExampleData["tests/fixtures/example_data.py<br/>test data"]
        SimpleApp["tests/fixtures/simple_app.py<br/>simple_fastapi_app()<br/>6 endpoints"]
        ComplexApp["tests/fixtures/complex_app.py<br/>complex_fastapi_app()<br/>4 endpoints with params"]
    end
    
    subgraph "Test Modules"
        TestConversion["tests/test_openapi_conversion.py<br/>test_simple_app_conversion()<br/>test_complex_app_conversion()<br/>test_parameter_handling()"]
        TestOther["tests/test_*.py<br/>other test files"]
    end
    
    subgraph "Coverage"
        CoverageData[".coverage<br/>coverage data"]
        CoverageReport["XML & Terminal Reports<br/>80% minimum"]
    end
    
    Conftest --> Types
    Conftest --> ExampleData
    Conftest --> SimpleApp
    Conftest --> ComplexApp
    
    SimpleApp --> TestConversion
    ComplexApp --> TestConversion
    
    SimpleApp --> TestOther
    ComplexApp --> TestOther
    
    TestConversion --> CoverageData
    TestOther --> CoverageData
    CoverageData --> CoverageReport
```

**Test Fixtures:**

| Fixture | Endpoints | Purpose |
|---------|-----------|---------|
| `simple_fastapi_app` | 6 | Basic CRUD operations: list_items, get_item, create_item, update_item, delete_item, raise_error |
| `complex_fastapi_app` | 4 | Complex parameters: list_products (query params), get_product (path params), create_order (request body), get_customer (array params) |

**Coverage Configuration:**

- Minimum coverage: 80% ([pytest.ini:2]())
- Excluded: examples/, tests/ ([.coveragerc:2-4]())
- Source: fastapi_mcp ([.coveragerc:9]())
- Parallel execution supported ([.coveragerc:5-7]())

**Sources:** [tests/conftest.py:1-40](), [tests/test_openapi_conversion.py:1-425](), [pytest.ini:1-7](), [.coveragerc:1-15]()

---

## Development Dependencies

The project separates runtime and development dependencies:

```mermaid
graph LR
    subgraph "Runtime Dependencies"
        FastAPI["fastapi>=0.100.0<br/>web framework"]
        MCP["mcp>=1.12.0<br/>MCP protocol"]
        Pydantic["pydantic>=2.0.0<br/>data validation"]
        HTTPX["httpx>=0.24.0<br/>HTTP client"]
        Uvicorn["uvicorn>=0.20.0<br/>ASGI server"]
        Typer["typer>=0.9.0<br/>CLI support"]
        Rich["rich>=13.0.0<br/>terminal formatting"]
    end
    
    subgraph "Development Dependencies"
        MyPyDev["mypy>=1.15.0<br/>type checking"]
        RuffDev["ruff>=0.9.10<br/>linting/formatting"]
        PytestDev["pytest>=8.3.5<br/>testing framework"]
        PytestAsync["pytest-asyncio>=0.26.0<br/>async tests"]
        PytestCovDev["pytest-cov>=6.1.1<br/>coverage"]
        PreCommitDev["pre-commit>=4.2.0<br/>git hooks"]
        JWT["pyjwt>=2.10.1<br/>JWT testing"]
        Crypto["cryptography>=44.0.2<br/>crypto testing"]
    end
    
    subgraph "Type Stubs"
        TypesSetuptools["types-setuptools"]
        TypesJSON["types-jsonschema"]
    end
    
    FastAPI -.->|depends on| Pydantic
    MCP -.->|uses| HTTPX
    
    MyPyDev -.->|checks| FastAPI
    PytestDev -.->|needs| PytestAsync
    PytestDev -.->|needs| PytestCovDev
```

**Runtime Dependencies** ([pyproject.toml:28-39]()):
- Core: `fastapi`, `mcp`, `pydantic`, `httpx`
- Server: `uvicorn`
- CLI: `typer`, `rich`
- Utilities: `requests`, `tomli`, `pydantic-settings`

**Development Dependencies** ([pyproject.toml:42-53]()):
- Quality: `mypy`, `ruff`, `pre-commit`
- Testing: `pytest`, `pytest-asyncio`, `pytest-cov`
- Test utilities: `pyjwt`, `cryptography`
- Type stubs: `types-setuptools`, `types-jsonschema`

**Sources:** [pyproject.toml:28-53]()

---

## Build Configuration

The project uses `hatchling` as the build backend with PEP 517 compliance:

**Build System Configuration** ([pyproject.toml:1-3]()):
```
requires = ["hatchling", "tomli"]
build-backend = "hatchling.build"
```

**Package Metadata:**

| Field | Value |
|-------|-------|
| Name | `fastapi-mcp` |
| Version | `0.4.0` |
| Python | `>=3.10` |
| License | MIT ([LICENSE:1-22]()) |
| Build Target | [pyproject.toml:63-64]() - packages = ["fastapi_mcp"] |

**Classifiers** ([pyproject.toml:15-26]()):
- Development Status: Alpha
- Intended Audience: Developers
- License: MIT
- Python: 3.10, 3.11, 3.12
- Framework: FastAPI
- Keywords: fastapi, openapi, mcp, llm, claude, ai

**Sources:** [pyproject.toml:1-74](), [LICENSE:1-22]()

---

## Examples Directory

The examples directory provides reference implementations for common use cases:

**Examples Overview** ([examples/README.md:1-12]()):

| Example | File | Purpose |
|---------|------|---------|
| 01 | `01_basic_usage_example.py` | Basic FastAPI-MCP integration |
| 02 | `02_full_schema_description_example.py` | Customizing schema descriptions |
| 03 | `03_custom_exposed_endpoints_example.py` | Controlling exposed endpoints |
| 04 | `04_separate_server_example.py` | Separate MCP server deployment |
| 05 | `05_reregister_tools_example.py` | Dynamic endpoint registration |
| 06 | `06_custom_mcp_router_example.py` | Advanced routing configuration |
| 07 | `07_configure_http_timeout_example.py` | Customizing timeout settings |

These examples serve as both documentation and integration tests for the library.

**Sources:** [examples/README.md:1-12](), [MANIFEST.in:7]()

---

## Code Quality Standards

All code must meet these standards before merging:

**Type Safety:**
- All public APIs must have type annotations
- `mypy .` must pass with no errors
- Use `from __future__ import annotations` for forward references

**Code Style:**
- Line length: 120 characters ([pyproject.toml:67]())
- Format with `ruff format .`
- Lint with `ruff check .` - all issues must be resolved

**Testing:**
- Minimum 80% code coverage ([pytest.ini:2]())
- All tests must pass: `pytest`
- Async tests supported via `pytest-asyncio` ([pyproject.toml:47]())

**Documentation:**
- Public classes and functions must have docstrings
- Examples in `examples/` directory must be functional
- README.md must be updated for new features

**Sources:** [CONTRIBUTING.md:98-113](), [pyproject.toml:66-73](), [pytest.ini:1-7]()

---

## Commit and PR Guidelines

**Commit Messages:**
- Use descriptive commit messages
- Reference issue numbers when applicable
- Format: `Add feature X` or `Fix issue #123`

**Pre-commit Hooks** ([CONTRIBUTING.md:28-35]()):
```bash
uv run pre-commit install  # One-time setup
```

Pre-commit automatically runs:
- `ruff check` - linting
- `ruff format` - formatting
- `mypy` - type checking

**Pull Request Process:**
1. Fork the repository
2. Create a feature branch: `git checkout -b feature/name`
3. Make changes and ensure all quality checks pass
4. Commit changes: `git commit -m "Description"`
5. Push to fork: `git push origin feature/name`
6. Open PR against `tadata-org/fastapi_mcp:main`
7. Address review feedback
8. Merge after approval

**Sources:** [CONTRIBUTING.md:86-131]()

---

## Continuous Integration

The project uses GitHub Actions for CI/CD (configuration not shown in provided files, but standard workflow includes):

**Expected CI Checks:**
- Linting with `ruff`
- Type checking with `mypy`
- Test suite with `pytest`
- Coverage reporting
- Build validation with `hatchling`

**Sources:** [pyproject.toml:1-74](), [CONTRIBUTING.md:1-143]()

---

## Release Process

**Versioning:**
- Follows [SemVer](http://semver.org/) ([CONTRIBUTING.md:128]())
- Version defined in [pyproject.toml:7]()
- Current version: `0.4.0`

**Distribution:**
- Built with `hatchling` ([pyproject.toml:1-3]())
- Published to PyPI: https://pypi.org/project/fastapi-mcp/ ([pyproject.toml:59]())
- Changelog maintained: https://github.com/tadata-org/fastapi_mcp/blob/main/CHANGELOG.md ([pyproject.toml:61]())

**Sources:** [pyproject.toml:1-74](), [CONTRIBUTING.md:128]()

---

For detailed instructions on specific development tasks:
- **Setting up your environment:** See [Setting Up Development Environment](#8.1)
- **Running and writing tests:** See [Testing](#8.2)
- **Submitting contributions:** See [Contributing](#8.3)

---

# Page: Setting Up Development Environment

# Setting Up Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [MANIFEST.in](MANIFEST.in)
- [examples/README.md](examples/README.md)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This document describes how to set up a local development environment for contributing to fastapi-mcp. It covers prerequisites, repository setup, dependency management, quality tools, and common development workflows.

For information about running tests specifically, see [Testing](#8.2). For guidelines on contributing code and submitting pull requests, see [Contributing](#8.3).

---

## Prerequisites

Before setting up the development environment, ensure you have the required software installed:

| Requirement | Version | Purpose |
|-------------|---------|---------|
| Python | 3.10 or higher | Runtime environment |
| uv | Latest stable | Package and project manager |
| Git | Any recent version | Version control |

**Python Version Support**: The project officially supports Python 3.10, 3.11, and 3.12 as specified in [pyproject.toml:19-22]().

**Why uv?**: The project uses [uv](https://docs.astral.sh/uv/) as the package manager for its speed and reliability. Unlike traditional tools like pip and virtualenv, uv handles both dependency resolution and virtual environment management in a single tool.

Sources: [CONTRIBUTING.md:7-8](), [pyproject.toml:10]()

---

## Repository Setup

### Fork and Clone

The development workflow begins with forking the repository and setting up the remote references:

```bash
# Fork the repository on GitHub first, then clone your fork
git clone https://github.com/YOUR-USERNAME/fastapi_mcp.git
cd fastapi-mcp

# Add the upstream remote to track the original repository
git remote add upstream https://github.com/tadata-org/fastapi_mcp.git
```

This two-remote setup allows you to:
- Push changes to your fork (`origin`)
- Pull updates from the main repository (`upstream`)

Sources: [CONTRIBUTING.md:9-18]()

---

## Environment Initialization

### Installing Dependencies

The entire development environment is set up with a single command:

```bash
uv sync
```

This command performs the following operations:
1. Creates a virtual environment at `.venv/` (if it doesn't exist)
2. Installs all runtime dependencies from [pyproject.toml:28-39]()
3. Installs all development dependencies from [pyproject.toml:42-53]()
4. Generates/updates `uv.lock` with pinned dependency versions

**What Gets Installed**:

| Dependency Category | Key Packages | Purpose |
|---------------------|--------------|---------|
| Runtime | `fastapi`, `mcp`, `httpx`, `pydantic`, `uvicorn` | Core functionality |
| Development | `pytest`, `pytest-asyncio`, `pytest-cov` | Testing framework |
| Code Quality | `mypy`, `ruff`, `pre-commit` | Type checking, linting, formatting |
| Testing Utilities | `pyjwt`, `cryptography` | Authentication testing |

Sources: [CONTRIBUTING.md:20-26](), [pyproject.toml:28-53]()

### Development Environment Structure

```mermaid
graph TB
    subgraph "Repository Root"
        PyProject["pyproject.toml<br/>Project Configuration"]
        UVLock["uv.lock<br/>Locked Dependencies"]
        VEnv[".venv/<br/>Virtual Environment"]
    end
    
    subgraph "Source Code"
        FastapiMCP["fastapi_mcp/<br/>Main Package"]
        Tests["tests/<br/>Test Suite"]
        Examples["examples/<br/>Example Code"]
    end
    
    subgraph "Development Tools"
        PreCommit[".pre-commit-config.yaml<br/>Git Hook Configuration"]
        GitIgnore[".gitignore<br/>Excluded Files"]
        Contributing["CONTRIBUTING.md<br/>Contributor Guide"]
    end
    
    PyProject -->|defines| UVLock
    PyProject -->|configures| VEnv
    VEnv -->|contains| DevTools["pytest, mypy, ruff, pre-commit"]
    
    FastapiMCP -.->|tested by| Tests
    Examples -.->|demonstrates| FastapiMCP
    
    PreCommit -->|runs on commit| DevTools
```

**Directory Structure After Setup**:

```
fastapi_mcp/
├── .venv/                    # Virtual environment (auto-created)
├── fastapi_mcp/              # Main package source code
├── tests/                    # Test suite
├── examples/                 # Usage examples
├── pyproject.toml            # Project configuration
├── uv.lock                   # Locked dependencies
├── CONTRIBUTING.md           # Development guide
└── .gitignore                # Git exclusions
```

Sources: [CONTRIBUTING.md:20-26](), [pyproject.toml:1-74](), [.gitignore:1-155]()

---

## Pre-commit Hooks

Pre-commit hooks automatically enforce code quality standards before each commit. They catch issues early in the development cycle.

### Installation

```bash
uv run pre-commit install
```

This installs Git hooks that run automatically on `git commit`. To run checks manually without committing:

```bash
uv run pre-commit run
```

To run checks on all files (not just staged changes):

```bash
uv run pre-commit run --all-files
```

### What Pre-commit Checks

The hooks run the following tools (specific versions and configuration depend on `.pre-commit-config.yaml` which is not shown in the provided files, but typical checks include):
- **ruff**: Linting and formatting
- **mypy**: Type checking
- **trailing whitespace removal**: File cleanup
- **YAML/JSON validation**: Configuration file correctness

If any check fails, the commit is blocked until issues are resolved.

Sources: [CONTRIBUTING.md:28-35]()

---

## Running Commands

There are two ways to execute development commands in the fastapi-mcp environment:

### Option 1: Activate Virtual Environment

```bash
# Unix/macOS
source .venv/bin/activate

# Windows
.venv\Scripts\activate

# Then run commands directly
pytest
mypy .
ruff check .
```

### Option 2: Use uv run Prefix

```bash
# Run commands without activation
uv run pytest
uv run mypy .
uv run ruff check .
```

Both approaches are equivalent. The `uv run` prefix ensures commands execute in the project's virtual environment without manual activation.

**Note**: Throughout documentation, commands may be shown without the `uv run` prefix for brevity. Add the prefix if you haven't activated the virtual environment.

Sources: [CONTRIBUTING.md:37-61]()

---

## Development Toolchain

### Development Workflow Diagram

```mermaid
flowchart LR
    subgraph "Code Changes"
        Edit["Edit Source Code<br/>fastapi_mcp/*.py"]
        Stage["git add"]
    end
    
    subgraph "Pre-commit Phase"
        PreCommitHook["pre-commit hooks"]
        Ruff["ruff check + format"]
        MyPy["mypy type check"]
    end
    
    subgraph "Testing Phase"
        Pytest["pytest<br/>Run Tests"]
        Coverage["coverage.py<br/>Track Coverage"]
    end
    
    subgraph "Commit Phase"
        Commit["git commit"]
        Push["git push origin"]
    end
    
    Edit --> Stage
    Stage --> PreCommitHook
    PreCommitHook --> Ruff
    PreCommitHook --> MyPy
    
    Ruff -->|pass| Commit
    MyPy -->|pass| Commit
    Ruff -->|fail| Edit
    MyPy -->|fail| Edit
    
    Pytest -.->|run manually| Edit
    Coverage -.->|track| Pytest
    
    Commit --> Push
```

Sources: [CONTRIBUTING.md:85-95](), [CONTRIBUTING.md:99-113]()

### Code Quality Tools

#### Ruff: Linting and Formatting

Ruff is an extremely fast Python linter and formatter that replaces multiple tools (flake8, isort, black, etc.).

**Configuration**: [pyproject.toml:66-68]()
- Line length: 120 characters
- Target version: Python 3.12

**Commands**:
```bash
# Check for linting issues
ruff check .

# Automatically fix issues
ruff check . --fix

# Format code
ruff format .
```

**Common Issues Caught**:
- Unused imports
- Undefined names
- Code style violations
- Import ordering

#### MyPy: Type Checking

MyPy performs static type analysis to catch type-related errors before runtime.

**Command**:
```bash
mypy .
```

**What It Checks**:
- Type annotations consistency
- Function signature correctness
- Return type mismatches
- Optional/None handling

The project has strict type checking enabled, requiring type hints throughout the codebase.

#### Pytest: Testing

Pytest is the testing framework with async support via pytest-asyncio.

**Configuration**: [pyproject.toml:70-73]()
- Async mode: auto
- Test paths: `tests/`
- Test file pattern: `test_*.py`

**Commands**:
```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=fastapi_mcp

# Run specific test file
pytest tests/test_server.py

# Run with verbose output
pytest -v
```

For detailed testing documentation, see [Testing](#8.2).

Sources: [CONTRIBUTING.md:99-122](), [pyproject.toml:66-73]()

---

## Dependency Management

### Adding Runtime Dependencies

Runtime dependencies are packages required for the library to function:

```bash
uv add package-name
```

This command:
1. Adds `package-name` to `dependencies` in [pyproject.toml:28-39]()
2. Updates `uv.lock` with the resolved version
3. Installs the package in the virtual environment

**Example**:
```bash
uv add httpx>=0.25.0
```

### Adding Development Dependencies

Development dependencies are packages needed only for testing, linting, or development:

```bash
uv add --group dev package-name
```

This command:
1. Adds `package-name` to `[dependency-groups] dev` in [pyproject.toml:42-53]()
2. Updates `uv.lock` with the resolved version
3. Installs the package in the virtual environment

**Example**:
```bash
uv add --group dev pytest-mock
```

### Dependency Categories in pyproject.toml

```mermaid
graph TD
    subgraph "pyproject.toml"
        RuntimeDeps["dependencies<br/>lines 28-39"]
        DevDeps["dependency-groups dev<br/>lines 42-53"]
    end
    
    subgraph "Runtime Packages"
        FastAPI["fastapi>=0.100.0"]
        MCP["mcp>=1.12.0"]
        Pydantic["pydantic>=2.0.0"]
        HTTPX["httpx>=0.24.0"]
        Uvicorn["uvicorn>=0.20.0"]
    end
    
    subgraph "Development Packages"
        MyPyPkg["mypy>=1.15.0"]
        RuffPkg["ruff>=0.9.10"]
        PytestPkg["pytest>=8.3.5"]
        PytestAsync["pytest-asyncio>=0.26.0"]
        PytestCov["pytest-cov>=6.1.1"]
        PreCommitPkg["pre-commit>=4.2.0"]
    end
    
    RuntimeDeps --> FastAPI
    RuntimeDeps --> MCP
    RuntimeDeps --> Pydantic
    RuntimeDeps --> HTTPX
    RuntimeDeps --> Uvicorn
    
    DevDeps --> MyPyPkg
    DevDeps --> RuffPkg
    DevDeps --> PytestPkg
    DevDeps --> PytestAsync
    DevDeps --> PytestCov
    DevDeps --> PreCommitPkg
```

### Committing Dependency Changes

After adding dependencies, commit both configuration and lock files:

```bash
git add pyproject.toml uv.lock
git commit -m "Add new-package dependency"
```

This ensures reproducible builds for all contributors.

Sources: [CONTRIBUTING.md:63-83](), [pyproject.toml:28-53]()

---

## Build System

The project uses **hatchling** as the PEP 517-compliant build backend, configured in [pyproject.toml:1-3]().

### Build Configuration

```mermaid
graph LR
    subgraph "Build System"
        BuildBackend["hatchling<br/>PEP 517 Backend"]
        Tomli["tomli<br/>TOML Parser"]
    end
    
    subgraph "Source"
        PyProjectTOML["pyproject.toml"]
        SourceCode["fastapi_mcp/"]
    end
    
    subgraph "Output"
        Wheel["Wheel Distribution<br/>fastapi-mcp-X.Y.Z-py3-none-any.whl"]
        SDist["Source Distribution<br/>fastapi-mcp-X.Y.Z.tar.gz"]
    end
    
    PyProjectTOML -->|configures| BuildBackend
    SourceCode -->|input| BuildBackend
    BuildBackend -->|requires| Tomli
    BuildBackend -->|produces| Wheel
    BuildBackend -->|produces| SDist
```

**Package Configuration**: [pyproject.toml:63-64]()
- Package name: `fastapi-mcp`
- Packages included: `["fastapi_mcp"]`
- Build targets: Wheel distribution

### Building the Package

```bash
# Build wheel and source distribution
uv build

# Output appears in dist/
ls dist/
# fastapi-mcp-0.4.0-py3-none-any.whl
# fastapi-mcp-0.4.0.tar.gz
```

Sources: [pyproject.toml:1-4](), [pyproject.toml:63-64]()

---

## Tool Configuration Reference

### Ruff Configuration

Located in [pyproject.toml:66-68]():

```toml
[tool.ruff]
line-length = 120
target-version = "py312"
```

This configures:
- Maximum line length: 120 characters (wider than the standard 88 to accommodate longer FastAPI routes)
- Target Python version: 3.12 (newest supported version for optimization rules)

### Pytest Configuration

Located in [pyproject.toml:70-73]():

```toml
[tool.pytest.ini_options]
asyncio_mode = "auto"
testpaths = ["tests"]
python_files = "test_*.py"
```

This configures:
- **asyncio_mode = "auto"**: Automatically handles async tests without explicit decorators
- **testpaths**: Only search for tests in the `tests/` directory
- **python_files**: Recognize files starting with `test_` as test modules

Sources: [pyproject.toml:66-73]()

---

## Development Workflow Summary

The complete development workflow integrates all tools described above:

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Git as Git
    participant PreCommit as Pre-commit Hooks
    participant Ruff as Ruff Linter
    participant MyPy as MyPy Type Checker
    participant Pytest as Pytest
    
    Dev->>Dev: Edit source code
    Dev->>Git: git add files
    Dev->>Git: git commit
    
    Git->>PreCommit: Trigger hooks
    
    PreCommit->>Ruff: Run linting/formatting
    Ruff-->>PreCommit: Pass/Fail
    
    PreCommit->>MyPy: Run type checking
    MyPy-->>PreCommit: Pass/Fail
    
    alt Checks Pass
        PreCommit-->>Git: Allow commit
        Git-->>Dev: Commit successful
    else Checks Fail
        PreCommit-->>Git: Block commit
        Git-->>Dev: Fix issues and retry
    end
    
    Dev->>Pytest: Run tests manually
    Pytest-->>Dev: Test results + coverage
```

**Standard Development Commands**:

```bash
# 1. Make changes
vim fastapi_mcp/server.py

# 2. Run type checker
mypy .

# 3. Run tests
pytest

# 4. Format and lint (done automatically by pre-commit)
ruff check .
ruff format .

# 5. Stage and commit (pre-commit runs automatically)
git add .
git commit -m "Add feature X"

# 6. Push to your fork
git push origin feature/branch-name
```

Sources: [CONTRIBUTING.md:85-95]()

---

## Common Setup Issues

### Virtual Environment Not Activated

**Symptom**: Commands fail with "command not found" or wrong Python version

**Solution**: Either activate the environment or use `uv run`:
```bash
# Activate
source .venv/bin/activate

# Or use uv run
uv run python --version
```

### Pre-commit Hooks Not Running

**Symptom**: Commits succeed without running linting checks

**Solution**: Reinstall pre-commit hooks:
```bash
uv run pre-commit install
uv run pre-commit run --all-files
```

### Dependency Conflicts

**Symptom**: `uv sync` fails with version conflicts

**Solution**: Remove lock file and re-sync:
```bash
rm uv.lock
uv sync
```

### Wrong Python Version

**Symptom**: Package installation fails due to Python version

**Solution**: Check Python version and upgrade if needed:
```bash
python --version  # Should be 3.10 or higher
```

Sources: [CONTRIBUTING.md:37-61]()

---

## Next Steps

After setting up your development environment:

1. **Explore the codebase**: Review the main package structure in `fastapi_mcp/`
2. **Run existing tests**: Execute `pytest` to ensure everything works
3. **Review examples**: Check `examples/` for usage patterns
4. **Read testing guide**: See [Testing](#8.2) for detailed test documentation
5. **Review contribution guidelines**: See [Contributing](#8.3) before submitting code

Sources: [CONTRIBUTING.md:1-143](), [examples/README.md:1-12]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coveragerc](.coveragerc)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [MANIFEST.in](MANIFEST.in)
- [examples/README.md](examples/README.md)
- [pytest.ini](pytest.ini)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_basic_functionality.py](tests/test_basic_functionality.py)
- [tests/test_configuration.py](tests/test_configuration.py)
- [tests/test_openapi_conversion.py](tests/test_openapi_conversion.py)

</details>



This document explains how to run the fastapi-mcp test suite, understand its structure, use test fixtures, and write new tests. For information about setting up your development environment, see [Setting Up Development Environment](#8.1). For broader contribution guidelines, see [Contributing](#8.3).

## Purpose and Scope

The fastapi-mcp project uses `pytest` as its testing framework with comprehensive test coverage requirements. This page covers:

- Running tests locally and in CI
- Understanding the test suite organization
- Using built-in test fixtures
- Meeting code coverage requirements
- Writing new tests that follow project conventions

Sources: [CONTRIBUTING.md:115-122](), [pytest.ini:1-7]()

## Running Tests

### Basic Test Execution

Tests are executed using `pytest`. You can run tests in two ways:

**With activated virtual environment:**
```bash
pytest
```

**Without activating the virtual environment:**
```bash
uv run pytest
```

The default configuration in [pytest.ini:1-7]() includes several automatic options:
- Verbose output (`-vvv`)
- Code coverage measurement
- Coverage reports in XML and terminal formats
- Minimum coverage threshold of 80%
- Asynchronous test support (`asyncio_mode = auto`)
- Debug logging enabled

Sources: [CONTRIBUTING.md:115-122](), [pytest.ini:1-7]()

### Running Specific Tests

Execute specific test files or functions:

```bash
# Run a specific test file
pytest tests/test_configuration.py

# Run a specific test function
pytest tests/test_configuration.py::test_default_configuration

# Run tests matching a pattern
pytest -k "test_filtering"
```

Sources: [pytest.ini:1-7]()

## Test Suite Structure

The test suite is organized into focused test modules that cover different aspects of the system.

### Test Module Organization

```mermaid
graph TB
    subgraph "Test Modules"
        BasicTests["test_basic_functionality.py<br/>FastApiMCP initialization<br/>mount operations"]
        ConfigTests["test_configuration.py<br/>Configuration options<br/>endpoint filtering"]
        ConversionTests["test_openapi_conversion.py<br/>OpenAPI to MCP conversion<br/>schema handling"]
    end
    
    subgraph "Test Fixtures"
        Conftest["conftest.py<br/>Fixture imports<br/>coverage config"]
        SimpleApp["fixtures/simple_app.py<br/>simple_fastapi_app fixture"]
        ComplexApp["fixtures/complex_app.py<br/>complex_fastapi_app fixture"]
        Types["fixtures/types.py<br/>Type definitions"]
        ExampleData["fixtures/example_data.py<br/>Test data"]
    end
    
    subgraph "Code Under Test"
        FastApiMCP["fastapi_mcp/server.py<br/>FastApiMCP class"]
        Convert["fastapi_mcp/openapi/convert.py<br/>convert_openapi_to_mcp_tools"]
        Utils["fastapi_mcp/openapi/utils.py<br/>Schema utilities"]
    end
    
    BasicTests -->|uses| SimpleApp
    BasicTests -->|tests| FastApiMCP
    
    ConfigTests -->|uses| SimpleApp
    ConfigTests -->|uses| ComplexApp
    ConfigTests -->|tests| FastApiMCP
    
    ConversionTests -->|uses| SimpleApp
    ConversionTests -->|uses| ComplexApp
    ConversionTests -->|tests| Convert
    ConversionTests -->|tests| Utils
    
    Conftest -->|imports| SimpleApp
    Conftest -->|imports| ComplexApp
    Conftest -->|imports| Types
    Conftest -->|imports| ExampleData
```

Sources: [tests/conftest.py:9-12](), [tests/test_basic_functionality.py:1-67](), [tests/test_configuration.py:1-584](), [tests/test_openapi_conversion.py:1-425]()

### Test Coverage by Module

| Test Module | Primary Focus | Key Test Functions | Lines of Code |
|------------|---------------|-------------------|---------------|
| `test_basic_functionality.py` | Core MCP server creation and mounting | `test_create_mcp_server`, `test_default_values`, `test_normalize_paths` | 67 |
| `test_configuration.py` | Configuration options and filtering | `test_default_configuration`, `test_filtering_functionality`, `test_describe_all_responses_config_*` | 584 |
| `test_openapi_conversion.py` | OpenAPI-to-MCP conversion logic | `test_simple_app_conversion`, `test_parameter_handling`, `test_request_body_handling` | 425 |

Sources: [tests/test_basic_functionality.py:1-67](), [tests/test_configuration.py:1-584](), [tests/test_openapi_conversion.py:1-425]()

## Test Fixtures and Utilities

### Fixture Architecture

The test suite provides reusable FastAPI application fixtures that simulate different complexity levels.

```mermaid
graph LR
    subgraph "Fixture Modules"
        Conftest["conftest.py"]
        SimpleFixture["fixtures/simple_app.py"]
        ComplexFixture["fixtures/complex_app.py"]
        TypesFixture["fixtures/types.py"]
        DataFixture["fixtures/example_data.py"]
    end
    
    subgraph "Available Fixtures"
        Simple["simple_fastapi_app<br/>Basic CRUD operations<br/>6 endpoints"]
        Complex["complex_fastapi_app<br/>E-commerce scenario<br/>Multiple response codes"]
    end
    
    Conftest -->|"imports *"| SimpleFixture
    Conftest -->|"imports *"| ComplexFixture
    Conftest -->|"imports *"| TypesFixture
    Conftest -->|"imports *"| DataFixture
    
    SimpleFixture -->|provides| Simple
    ComplexFixture -->|provides| Complex
```

Sources: [tests/conftest.py:9-12]()

### Using Test Fixtures

Test functions can request fixtures as parameters:

**Example from `test_basic_functionality.py`:**
```python
def test_create_mcp_server(simple_fastapi_app: FastAPI):
    """Test creating an MCP server without mounting it."""
    mcp = FastApiMCP(
        simple_fastapi_app,
        name="Test MCP Server",
        description="Test description",
    )
    # ... assertions
```

**Example from `test_configuration.py`:**
```python
def test_default_configuration(simple_fastapi_app: FastAPI):
    """Test the default configuration of FastApiMCP."""
    mcp_server = FastApiMCP(simple_fastapi_app)
    # ... assertions
```

Sources: [tests/test_basic_functionality.py:7-26](), [tests/test_configuration.py:7-19]()

### Available Fixtures

| Fixture Name | Purpose | Endpoints | Usage |
|-------------|---------|-----------|-------|
| `simple_fastapi_app` | Basic CRUD operations on items | `list_items`, `get_item`, `create_item`, `update_item`, `delete_item`, `raise_error` | General testing, configuration validation |
| `complex_fastapi_app` | E-commerce scenario with complex schemas | `list_products`, `get_product`, `create_order`, `get_customer` | Parameter handling, response schema testing |

Sources: [tests/test_basic_functionality.py:7-26](), [tests/test_configuration.py:7-584](), [tests/test_openapi_conversion.py:13-61]()

## Code Coverage

### Coverage Configuration

Code coverage is configured via [.coveragerc:1-16]() with the following settings:

**Source Paths:**
- `source = fastapi_mcp` - only measure coverage for the main package

**Omitted Paths:**
- `examples/*` - example code excluded
- `tests/*` - test code excluded

**Coverage Features:**
- Multiprocessing support enabled (`concurrency = multiprocessing`)
- Parallel execution support (`parallel = true`)
- Missing line reports enabled (`show_missing = true`)

Sources: [.coveragerc:1-16]()

### Coverage Requirements

The minimum coverage threshold is **80%** as specified in [pytest.ini:2]():

```ini
addopts = ... --cov-fail-under=80 ...
```

This means the test suite will fail if overall code coverage drops below 80%.

Sources: [pytest.ini:2]()

### Coverage Workflow

```mermaid
flowchart TD
    Start["pytest execution"]
    Start --> Measure["Coverage measurement starts<br/>--cov=. --cov-report xml"]
    
    Measure --> RunTests["Execute all test modules<br/>asyncio_mode=auto"]
    
    RunTests --> Subprocess["Handle subprocess coverage<br/>pytest_configure hook"]
    
    Subprocess --> Combine["Combine coverage data<br/>pytest_sessionfinish hook"]
    
    Combine --> Reports["Generate reports<br/>XML + terminal"]
    
    Reports --> Check{"Coverage >= 80%?"}
    
    Check -->|Yes| Success["Tests pass"]
    Check -->|No| Fail["Tests fail<br/>--cov-fail-under=80"]
    
    Reports --> ShowMissing["Display missing lines<br/>show_missing=true"]
```

Sources: [pytest.ini:1-7](), [.coveragerc:1-16](), [tests/conftest.py:15-39]()

### Viewing Coverage Reports

After running tests, coverage reports are available in multiple formats:

**Terminal output:**
```
----------- coverage: platform linux, python 3.10.x -----------
Name                              Stmts   Miss  Cover   Missing
---------------------------------------------------------------
fastapi_mcp/__init__.py              10      0   100%
fastapi_mcp/server.py               150     15    90%   45-50, 78-82
...
---------------------------------------------------------------
TOTAL                               850     68    92%
```

**XML report:** Generated at `coverage.xml` for CI integration

Sources: [pytest.ini:2](), [.coveragerc:12-13]()

## Writing New Tests

### Test Structure Guidelines

Follow these patterns when writing new tests for fastapi-mcp:

**1. Use Descriptive Function Names:**
```python
def test_filtering_with_missing_operation_ids():
    """Test filtering behavior with endpoints that don't have operation IDs."""
    # Test implementation
```

**2. Use Fixtures for FastAPI Apps:**
```python
def test_custom_feature(simple_fastapi_app: FastAPI):
    """Test description."""
    mcp = FastApiMCP(simple_fastapi_app, custom_option=True)
    # Assertions
```

**3. Test Edge Cases:**
```python
def test_filtering_edge_cases():
    """Test edge cases for the filtering functionality."""
    app = FastAPI()
    # ... define endpoints
    
    # Test empty include_operations
    empty_include_ops_mcp = FastApiMCP(app, include_operations=[])
    assert len(empty_include_ops_mcp.tools) == 0
```

Sources: [tests/test_configuration.py:346-406](), [tests/test_configuration.py:408-480](), [tests/test_configuration.py:482-527]()

### Test Organization by Feature

**Configuration Tests:**
```python
def test_default_configuration(simple_fastapi_app: FastAPI):
    """Test the default configuration of FastApiMCP."""
    mcp_server = FastApiMCP(simple_fastapi_app)
    
    # Check default name and description
    assert mcp_server.name == simple_fastapi_app.title
    assert mcp_server.description == simple_fastapi_app.description
    
    # Check default options
    assert mcp_server._describe_all_responses is False
    assert mcp_server._describe_full_response_schema is False
```

**Conversion Tests:**
```python
def test_simple_app_conversion(simple_fastapi_app: FastAPI):
    openapi_schema = get_openapi(
        title=simple_fastapi_app.title,
        version=simple_fastapi_app.version,
        openapi_version=simple_fastapi_app.openapi_version,
        description=simple_fastapi_app.description,
        routes=simple_fastapi_app.routes,
    )
    
    tools, operation_map = convert_openapi_to_mcp_tools(openapi_schema)
    
    assert len(tools) == 6
    assert len(operation_map) == 6
```

Sources: [tests/test_configuration.py:7-19](), [tests/test_openapi_conversion.py:13-36]()

### Testing Async Operations

All async tests are automatically handled by pytest with the `asyncio_mode = auto` setting in [pytest.ini:3](). No special decorators are needed:

```python
async def test_async_endpoint(simple_fastapi_app: FastAPI):
    """Test async endpoint behavior."""
    mcp = FastApiMCP(simple_fastapi_app)
    # Test implementation
```

Sources: [pytest.ini:3]()

### Assertion Patterns

**Testing Tool Generation:**
```python
# Check tool count and names
assert len(tools) == expected_count
assert {tool.name for tool in tools} == {"tool1", "tool2"}

# Check tool structure
for tool in tools:
    assert isinstance(tool, types.Tool)
    assert tool.name in expected_operations
    assert tool.description is not None
    assert tool.inputSchema is not None
```

**Testing Configuration Options:**
```python
# Check configuration flags
assert mcp_server._describe_all_responses is True
assert mcp_server._describe_full_response_schema is True

# Check tool descriptions contain expected content
assert tool.description.count("**200**") == 1
assert "**Example Response:**" in tool.description
```

**Testing Filtering:**
```python
# Test include operations
include_ops_mcp = FastApiMCP(app, include_operations=["get_item", "list_items"])
assert len(include_ops_mcp.tools) == 2
assert {tool.name for tool in include_ops_mcp.tools} == {"get_item", "list_items"}

# Test invalid combinations raise errors
with pytest.raises(ValueError):
    FastApiMCP(app, include_operations=["get_item"], exclude_operations=["delete_item"])
```

Sources: [tests/test_openapi_conversion.py:22-36](), [tests/test_configuration.py:39-41](), [tests/test_configuration.py:376-405]()

### Test Data Validation Pattern

When testing schema conversions, validate that:

1. **Properties are transferred correctly:**
```python
properties = create_order_tool.inputSchema["properties"]
assert "customer_id" in properties
assert "items" in properties
```

2. **Descriptions and defaults are preserved:**
```python
if "description" in original_properties.get(param_name, {}):
    assert "description" in properties[param_name]
    assert properties[param_name]["description"] == original_properties[param_name]["description"]
```

3. **Required fields are marked correctly:**
```python
required = create_order_tool.inputSchema.get("required", [])
assert "customer_id" in required
assert "notes" not in required  # Optional field
```

Sources: [tests/test_openapi_conversion.py:246-277](), [tests/test_openapi_conversion.py:330-378]()

## Test Execution Flow

```mermaid
flowchart TD
    Start["pytest command"]
    
    Start --> LoadConfig["Load pytest.ini configuration<br/>--cov, --cov-fail-under=80"]
    
    LoadConfig --> ConfigHook["pytest_configure hook<br/>Set COVERAGE_PROCESS_START<br/>Set PYTHONPATH"]
    
    ConfigHook --> Discovery["Test discovery<br/>Collect test_*.py files"]
    
    Discovery --> LoadFixtures["Load fixtures from conftest.py<br/>simple_fastapi_app<br/>complex_fastapi_app"]
    
    LoadFixtures --> ExecuteTests["Execute test functions<br/>Inject fixtures as parameters"]
    
    ExecuteTests --> MeasureCoverage["Measure code coverage<br/>source=fastapi_mcp<br/>omit=examples/*,tests/*"]
    
    MeasureCoverage --> SessionFinish["pytest_sessionfinish hook<br/>Combine subprocess coverage"]
    
    SessionFinish --> GenerateReports["Generate coverage reports<br/>XML + terminal + missing lines"]
    
    GenerateReports --> CheckThreshold{"Coverage >= 80%?"}
    
    CheckThreshold -->|Yes| Exit0["Exit code 0<br/>All tests passed"]
    CheckThreshold -->|No| Exit1["Exit code 1<br/>Coverage below threshold"]
```

Sources: [pytest.ini:1-7](), [tests/conftest.py:15-39](), [.coveragerc:1-16]()

## Common Testing Scenarios

### Testing Endpoint Filtering

The [tests/test_configuration.py:346-584]() module provides comprehensive examples of testing filtering functionality:

- **Include/exclude operations by ID**
- **Include/exclude operations by tags**
- **Combined filtering strategies**
- **Edge cases with empty filters**
- **Non-existent operation IDs and tags**

### Testing Response Schema Options

Examples in [tests/test_configuration.py:44-344]():

- **`describe_all_responses=False` (default)**: Only success responses in descriptions
- **`describe_all_responses=True`**: All responses including error codes
- **`describe_full_response_schema=True`**: Full output schema in descriptions
- **Combined options**: Both flags enabled simultaneously

### Testing OpenAPI Conversion

Examples in [tests/test_openapi_conversion.py:1-425]():

- **Path parameters**: UUID, integer, string types
- **Query parameters**: Optional, defaults, validation constraints
- **Request bodies**: Nested objects, arrays, required fields
- **Response schemas**: Success and error responses
- **Edge cases**: Missing types, empty properties

Sources: [tests/test_configuration.py:1-584](), [tests/test_openapi_conversion.py:1-425]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [MANIFEST.in](MANIFEST.in)
- [examples/README.md](examples/README.md)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This page provides guidelines for contributing to the fastapi-mcp project. It covers setting up your development environment, making changes, ensuring code quality, and submitting contributions. The project uses modern Python tooling including `uv` for dependency management, `ruff` for linting/formatting, and `mypy` for type checking.

## Prerequisites

Before contributing to fastapi-mcp, ensure you have:

- **Python 3.10 or higher** - The minimum supported Python version
- **Git** - For version control
- **uv package manager** - Modern Python package manager (see [installation guide](https://docs.astral.sh/uv/getting-started/installation/))

Sources: [CONTRIBUTING.md:7-8](), [pyproject.toml:10]()

## Development Environment Setup

### Initial Setup

Follow these steps to set up your development environment:

```mermaid
flowchart LR
    Fork["Fork Repository\non GitHub"] --> 
    Clone["Clone Your Fork\ngit clone"] -->
    Upstream["Add Upstream Remote\ngit remote add upstream"] -->
    Sync["Install Dependencies\nuv sync"] -->
    PreCommit["Install Pre-commit\nuv run pre-commit install"]
```

**Detailed Steps:**

1. **Fork the repository** on GitHub to create your own copy
2. **Clone your fork** locally:
   ```bash
   git clone https://github.com/YOUR-USERNAME/fastapi_mcp.git
   cd fastapi-mcp
   ```
3. **Add the upstream remote** to track the original repository:
   ```bash
   git remote add upstream https://github.com/tadata-org/fastapi_mcp.git
   ```
4. **Install dependencies** using `uv sync`:
   ```bash
   uv sync
   ```
   This command automatically creates a virtual environment in `.venv/` and installs all dependencies including development tools.

5. **Install pre-commit hooks** to automatically run quality checks:
   ```bash
   uv run pre-commit install
   uv run pre-commit run  # Initial test run
   ```

Sources: [CONTRIBUTING.md:9-33]()

### Dependency Management

The project uses `uv` for dependency management with separate groups for runtime and development dependencies.

**Adding Runtime Dependencies** (required for the library to function):
```bash
uv add new-package
```

**Adding Development Dependencies** (required for testing, linting, type checking):
```bash
uv add --group dev new-package
```

After adding dependencies, commit both `pyproject.toml` and `uv.lock`:
```bash
git add pyproject.toml uv.lock
git commit -m "Add new-package dependency"
```

| Dependency Type | Location in pyproject.toml | Example |
|----------------|---------------------------|---------|
| Runtime | `[project.dependencies]` | `fastapi`, `mcp`, `httpx` |
| Development | `[dependency-groups.dev]` | `pytest`, `mypy`, `ruff` |

Sources: [CONTRIBUTING.md:63-83](), [pyproject.toml:28-53]()

### Running Commands

You can run commands either with the virtual environment activated or using the `uv run` prefix:

**Option 1: Activate Virtual Environment**
```bash
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pytest
mypy .
ruff check .
```

**Option 2: Use uv run Prefix**
```bash
uv run pytest
uv run mypy .
uv run ruff check .
```

Sources: [CONTRIBUTING.md:37-61]()

## Development Workflow

### Making Changes

Follow this workflow when contributing code:

```mermaid
flowchart TD
    CreateBranch["Create Feature Branch\ngit checkout -b feature/name"] -->
    MakeChanges["Make Code Changes"] -->
    RunChecks["Run Quality Checks\nruff, mypy, pytest"] -->
    Commit["Commit Changes\ngit commit"] -->
    Push["Push to Fork\ngit push origin feature/name"] -->
    OpenPR["Open Pull Request\nto upstream main"]
```

**Step-by-Step Process:**

1. **Create a feature branch** from `main`:
   ```bash
   git checkout -b feature/amazing-feature
   ```

2. **Make your changes** to the codebase

3. **Run quality checks locally** (see next section for details)

4. **Commit your changes** with a descriptive message:
   ```bash
   git commit -m 'Add some amazing feature'
   ```

5. **Push to your fork**:
   ```bash
   git push origin feature/amazing-feature
   ```

6. **Open a Pull Request** on GitHub targeting the `main` branch of `tadata-org/fastapi_mcp`

Sources: [CONTRIBUTING.md:85-95]()

## Code Quality Requirements

All contributions must meet the project's code quality standards, which are enforced through automated tools and CI checks.

### Quality Tools Overview

```mermaid
flowchart TB
    subgraph "Code Quality Tools"
        Ruff["ruff\nLinting & Formatting"]
        MyPy["mypy\nType Checking"]
        Pytest["pytest\nTesting & Coverage"]
        PreCommit["pre-commit\nAutomated Checks"]
    end
    
    Developer["Developer Code"] --> PreCommit
    PreCommit --> Ruff
    PreCommit --> MyPy
    
    Developer --> |"Manual Run"| Pytest
    Developer --> |"Manual Run"| Ruff
    Developer --> |"Manual Run"| MyPy
```

Sources: [CONTRIBUTING.md:97-113](), [pyproject.toml:42-52]()

### Linting and Formatting with Ruff

`ruff` is used for both linting (detecting issues) and formatting (consistent style). The configuration is defined in `pyproject.toml`.

**Configuration:**
- Line length: 120 characters
- Target Python version: 3.12

**Running Ruff:**

```bash
# Check for linting issues
uv run ruff check .

# Auto-format code
uv run ruff format .
```

Sources: [CONTRIBUTING.md:99-113](), [pyproject.toml:66-68]()

### Type Checking with MyPy

`mypy` verifies type annotations to catch type-related errors before runtime.

**Running MyPy:**

```bash
uv run mypy .
```

All public APIs should have proper type annotations. The project requires passing `mypy` checks with no errors.

Sources: [CONTRIBUTING.md:99-113](), [pyproject.toml:43]()

### Pre-commit Hooks

Pre-commit hooks automatically run quality checks before each commit, preventing issues from being committed in the first place.

**What Pre-commit Checks:**
- Code formatting with `ruff`
- Linting with `ruff`
- Type checking with `mypy`

When you attempt to commit, pre-commit will:
1. Run all configured checks
2. Automatically fix issues where possible (e.g., formatting)
3. Prevent the commit if unfixable issues are found
4. Allow the commit if all checks pass

Sources: [CONTRIBUTING.md:28-35]()

### Testing Requirements

All new features and bug fixes should include tests. The project uses `pytest` for testing with coverage tracking.

**Running Tests:**

```bash
# Run all tests
uv run pytest

# Run with coverage report
uv run pytest --cov=fastapi_mcp --cov-report=term

# Run specific test file
uv run pytest tests/test_specific_file.py
```

**Testing Standards:**
- Write tests for new features
- Ensure existing tests pass
- Maintain high code coverage
- Use fixtures from `tests/conftest.py` for FastAPI app setup

Sources: [CONTRIBUTING.md:115-122](), [pyproject.toml:70-73]()

## Pull Request Process

When you submit a pull request, it goes through an automated review process and human review.

### Automated Checks

```mermaid
flowchart TD
    subgraph "Pull Request Opened"
        PR["PR Submitted\nto main branch"]
    end
    
    subgraph "CI Pipeline (GitHub Actions)"
        Ruff["Ruff Check\nLinting & Formatting"]
        MyPy["MyPy Check\nType Checking"]
        Tests["Pytest Suite\nPython 3.10, 3.11, 3.12"]
    end
    
    subgraph "Results"
        Pass["All Checks Pass\nReady for Review"]
        Fail["Checks Failed\nFix Required"]
    end
    
    PR --> Ruff
    PR --> MyPy
    PR --> Tests
    
    Ruff --> Pass
    MyPy --> Pass
    Tests --> Pass
    
    Ruff --> Fail
    MyPy --> Fail
    Tests --> Fail
    
    Fail --> |"Push Fixes"| PR
```

The CI pipeline automatically runs on every pull request:
- **Ruff**: Checks code formatting and linting
- **MyPy**: Verifies type annotations
- **Pytest**: Runs test suite across Python 3.10, 3.11, and 3.12

Sources: [.github/workflows/ci.yml:1-87](), [CONTRIBUTING.md:124-130]()

### Testing Matrix

Your changes are tested against multiple Python versions to ensure compatibility:

| Python Version | Status | Description |
|----------------|--------|-------------|
| 3.10 | Required | Minimum supported version |
| 3.11 | Required | Previous stable version |
| 3.12 | Required | Latest stable version |

Sources: [.github/workflows/ci.yml:63-64](), [pyproject.toml:20-22]()

### Review and Merge Process

1. **Submit PR** with descriptive title and description
2. **Wait for CI** to complete automated checks
3. **Address feedback** from reviewers
4. **Fix any CI failures** by pushing additional commits
5. **Merge** once approved and CI passes

**PR Requirements:**
- All CI checks must pass
- Code must be reviewed and approved by maintainers
- Commit messages should be descriptive
- Update documentation if applicable

Sources: [CONTRIBUTING.md:124-130]()

## Release Process

Understanding the release process helps contributors know how their changes reach users.

### Version Control

The project follows [Semantic Versioning (SemVer)](http://semver.org/):

```mermaid
flowchart LR
    Major["MAJOR version\nIncompatible API changes"] 
    Minor["MINOR version\nBackward-compatible features"]
    Patch["PATCH version\nBackward-compatible bug fixes"]
    
    Change["Code Change"] --> Decision{Type of Change?}
    Decision --> |"Breaking Change"| Major
    Decision --> |"New Feature"| Minor
    Decision --> |"Bug Fix"| Patch
```

**Current Version:** Defined in `pyproject.toml` under `[project]` section.

Sources: [CONTRIBUTING.md:128](), [pyproject.toml:7]()

### Automated Release Workflow

When maintainers create a GitHub release, an automated workflow publishes the package to PyPI:

```mermaid
flowchart TD
    Maintainer["Maintainer Creates\nGitHub Release"] -->
    Trigger["Release Workflow Triggered"] -->
    Build["Build Package\nhatchling build backend"] -->
    Validate["Validate Package\ntwine check"] -->
    Publish["Publish to PyPI\npypi.org/project/fastapi-mcp"]
```

**Release Steps (for maintainers):**
1. Update version in `pyproject.toml`
2. Update `CHANGELOG.md` with release notes
3. Create GitHub release with version tag
4. Automated workflow builds and publishes to PyPI

Sources: [.github/workflows/release.yml:1-38](), [pyproject.toml:1-4]()

### Build System

The project uses modern Python packaging tools:

- **Build backend**: `hatchling` (PEP 517 compliant)
- **Build tool**: `build` module
- **Upload tool**: `twine`
- **Distribution**: Wheel format to PyPI

Sources: [pyproject.toml:1-4](), [pyproject.toml:63-64]()

## Dependency Management

FastAPI-MCP uses [uv](https://docs.astral.sh/uv/getting-started/installation/) for dependency management in both CI environments and local development.

Key dependency management features:
- Lock file (`uv.lock`) ensures reproducible builds
- Caching in CI to speed up workflows
- Separate groups for development dependencies

Sources: [.github/workflows/ci.yml:16-21](), [.github/workflows/release.yml:15-19]()

## Local Development and CI Integration

Developers can run the same checks locally as those performed in CI to catch issues before pushing code.

### Running CI Checks Locally

```mermaid
flowchart TD
    subgraph "Local CI Checks"
        Linting["Ruff Checks\nruff check ."]
        Formatting["Ruff Formatting\nruff format ."]
        TypeCheck["Type Checking\nmypy ."]
        TestRun["Run Tests\npytest"]
    end

    subgraph "Pre-commit Hooks"
        PreCommit["pre-commit\nAutomates checks\nbefore commits"]
    end

    PreCommit --> Linting
    PreCommit --> Formatting
    
    Developer["Developer\nMakes Changes"] --> |"Manual Run"| Linting
    Developer --> |"Manual Run"| Formatting
    Developer --> |"Manual Run"| TypeCheck
    Developer --> |"Manual Run"| TestRun
    Developer --> |"Commit"| PreCommit
```

Sources: [CONTRIBUTING.md:28-35](), [CONTRIBUTING.md:86-122]()

### CI-Equivalent Commands

The following commands can be run locally to simulate the CI checks:

| CI Job | Local Command |
|--------|---------------|
| Ruff | `uv run ruff check .` |
| Formatting | `uv run ruff format .` |
| Type checking | `uv run mypy .` |
| Testing | `uv run pytest` or `uv run pytest --cov=fastapi_mcp` |

Sources: [CONTRIBUTING.md:38-57](), [CONTRIBUTING.md:106-121]()

## Pull Request Process and CI Integration

When submitting a pull request, the CI pipeline provides automated feedback before code can be merged:

1. Developer creates a feature branch and makes changes
2. Developer pushes the branch and opens a pull request
3. CI automatically runs all checks
4. Reviewers and developer address any CI failures
5. Once CI passes and review is approved, the PR can be merged

Sources: [CONTRIBUTING.md:85-130]()

## Coverage Reporting

Test coverage is tracked using Codecov, which provides insights into which parts of the codebase are covered by tests. The coverage report is automatically uploaded to Codecov after the test job completes in CI.

This helps maintain high test coverage and identify areas of the codebase that may need additional testing.

Sources: [.github/workflows/ci.yml:80-87]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastapi_mcp/__init__.py](fastapi_mcp/__init__.py)
- [fastapi_mcp/server.py](fastapi_mcp/server.py)
- [fastapi_mcp/transport/http.py](fastapi_mcp/transport/http.py)
- [fastapi_mcp/types.py](fastapi_mcp/types.py)
- [tests/test_mcp_complex_app.py](tests/test_mcp_complex_app.py)
- [tests/test_mcp_simple_app.py](tests/test_mcp_simple_app.py)
- [tests/test_types_validation.py](tests/test_types_validation.py)

</details>



This page provides a comprehensive reference for all public classes, methods, and types in the `fastapi-mcp` library. For detailed documentation on specific components, see:

- [FastApiMCP Class Reference](#9.1) - Complete documentation for the main `FastApiMCP` class
- [Configuration Types Reference](#9.2) - Documentation for `AuthConfig`, `OAuthMetadata`, and other configuration types
- [Utilities Reference](#9.3) - Documentation for utility functions and helper classes

## Public API Overview

The `fastapi-mcp` package exposes three primary public classes through its top-level module:

| Export | Type | Purpose |
|--------|------|---------|
| `FastApiMCP` | Class | Main integration class that creates an MCP server from a FastAPI application |
| `AuthConfig` | Pydantic Model | Configuration for OAuth 2.1 authentication in MCP connections |
| `OAuthMetadata` | Pydantic Model | OAuth 2.0 server metadata structure (RFC 8414) |

Sources: [fastapi_mcp/__init__.py:15-22]()

## API Architecture Diagram

```mermaid
graph TB
    subgraph "Public API (fastapi_mcp.__init__)"
        FastApiMCP["FastApiMCP<br/>Main Class"]
        AuthConfig["AuthConfig<br/>Pydantic Model"]
        OAuthMetadata["OAuthMetadata<br/>Pydantic Model"]
    end
    
    subgraph "Internal Types (fastapi_mcp.types)"
        HTTPRequestInfo["HTTPRequestInfo<br/>Request Context"]
        ClientRegistrationRequest["ClientRegistrationRequest"]
        ClientRegistrationResponse["ClientRegistrationResponse"]
    end
    
    subgraph "Transport Layer"
        FastApiHttpSessionManager["FastApiHttpSessionManager<br/>HTTP Transport"]
        FastApiSseTransport["FastApiSseTransport<br/>SSE Transport"]
    end
    
    subgraph "Core Methods"
        __init__["__init__()<br/>Initialize MCP server"]
        setup_server["setup_server()<br/>Convert OpenAPI to MCP"]
        mount_http["mount_http()<br/>Mount HTTP transport"]
        mount_sse["mount_sse()<br/>Mount SSE transport"]
        _execute_api_tool["_execute_api_tool()<br/>Execute tool calls"]
    end
    
    FastApiMCP --> __init__
    FastApiMCP --> setup_server
    FastApiMCP --> mount_http
    FastApiMCP --> mount_sse
    FastApiMCP --> _execute_api_tool
    
    __init__ -.uses.-> AuthConfig
    mount_http -.creates.-> FastApiHttpSessionManager
    mount_sse -.creates.-> FastApiSseTransport
    _execute_api_tool -.uses.-> HTTPRequestInfo
    
    AuthConfig --> OAuthMetadata
```

Sources: [fastapi_mcp/__init__.py:1-24](), [fastapi_mcp/server.py:22-125]()

## Core Classes

### FastApiMCP

The `FastApiMCP` class is the main entry point for creating an MCP server from a FastAPI application.

**Location**: [fastapi_mcp/server.py:22-657]()

**Key Attributes**:

| Attribute | Type | Description |
|-----------|------|-------------|
| `fastapi` | `FastAPI` | The FastAPI application instance |
| `server` | `mcp.server.lowlevel.Server` | The underlying MCP protocol server |
| `tools` | `List[types.Tool]` | List of MCP tools generated from FastAPI endpoints |
| `operation_map` | `Dict[str, Dict[str, Any]]` | Mapping from tool names to OpenAPI operation details |

**Key Methods**:

| Method | Purpose | Line Reference |
|--------|---------|----------------|
| `__init__()` | Initialize MCP server with configuration options | [fastapi_mcp/server.py:27-124]() |
| `setup_server()` | Convert OpenAPI schema to MCP tools and register handlers | [fastapi_mcp/server.py:126-186]() |
| `mount_http()` | Mount MCP server with HTTP transport | [fastapi_mcp/server.py:312-367]() |
| `mount_sse()` | Mount MCP server with SSE transport | [fastapi_mcp/server.py:368-424]() |
| `mount()` | (Deprecated) Legacy mount method | [fastapi_mcp/server.py:426-482]() |

Sources: [fastapi_mcp/server.py:22-657]()

### Configuration Types

#### AuthConfig

Pydantic model for configuring OAuth 2.1 authentication.

**Location**: [fastapi_mcp/types.py:172-367]()

**Key Fields**:

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `version` | `Literal["2025-03-26"]` | `"2025-03-26"` | MCP spec version |
| `dependencies` | `Optional[Sequence[params.Depends]]` | `None` | FastAPI authentication dependencies |
| `issuer` | `Optional[str]` | `None` | OAuth issuer URL |
| `client_id` | `Optional[str]` | `None` | OAuth client ID |
| `client_secret` | `Optional[str]` | `None` | OAuth client secret |
| `setup_proxies` | `bool` | `False` | Auto-setup MCP-compliant OAuth proxies |
| `custom_oauth_metadata` | `Optional[OAuthMetadata]` | `None` | Custom OAuth metadata |

Sources: [fastapi_mcp/types.py:172-367]()

#### OAuthMetadata

RFC 8414-compliant OAuth 2.0 server metadata structure.

**Location**: [fastapi_mcp/types.py:31-167]()

**Key Fields**:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `issuer` | `StrHttpUrl` | Yes | Authorization server issuer identifier |
| `authorization_endpoint` | `Optional[StrHttpUrl]` | No | Authorization endpoint URL |
| `token_endpoint` | `StrHttpUrl` | Yes | Token endpoint URL |
| `scopes_supported` | `List[str]` | No | Supported OAuth scopes |
| `grant_types_supported` | `List[str]` | No | Supported grant types |
| `code_challenge_methods_supported` | `List[str]` | No | Supported PKCE methods |

Sources: [fastapi_mcp/types.py:31-167]()

#### HTTPRequestInfo

Internal type for capturing HTTP request context during MCP tool execution.

**Location**: [fastapi_mcp/types.py:22-28]()

**Fields**:

| Field | Type | Description |
|-------|------|-------------|
| `method` | `str` | HTTP method (GET, POST, etc.) |
| `path` | `str` | Request path |
| `headers` | `Dict[str, str]` | Request headers |
| `cookies` | `Dict[str, str]` | Request cookies |
| `query_params` | `Dict[str, str]` | Query parameters |
| `body` | `Any` | Request body |

Sources: [fastapi_mcp/types.py:22-28]()

## Method Signatures

### FastApiMCP.__init__()

```mermaid
graph LR
    subgraph "Constructor Parameters"
        fastapi["fastapi: FastAPI<br/>(required)"]
        name["name: Optional[str]<br/>default: app.title"]
        description["description: Optional[str]<br/>default: app.description"]
        describe_all_responses["describe_all_responses: bool<br/>default: False"]
        describe_full_response_schema["describe_full_response_schema: bool<br/>default: False"]
        http_client["http_client: Optional[httpx.AsyncClient]<br/>default: None"]
        include_operations["include_operations: Optional[List[str]]<br/>default: None"]
        exclude_operations["exclude_operations: Optional[List[str]]<br/>default: None"]
        include_tags["include_tags: Optional[List[str]]<br/>default: None"]
        exclude_tags["exclude_tags: Optional[List[str]]<br/>default: None"]
        auth_config["auth_config: Optional[AuthConfig]<br/>default: None"]
        headers["headers: List[str]<br/>default: ['authorization']"]
    end
    
    subgraph "Initialization Process"
        validate["Validate parameters<br/>lines 88-93"]
        setup["Call setup_server()<br/>line 124"]
        create_http_client["Create httpx.AsyncClient<br/>with ASGITransport<br/>lines 115-119"]
    end
    
    fastapi --> validate
    include_operations --> validate
    exclude_operations --> validate
    include_tags --> validate
    exclude_tags --> validate
    
    validate --> create_http_client
    create_http_client --> setup
```

**Parameter Details**:

- **Filtering**: Only one of `include_operations`/`exclude_operations` can be specified, and only one of `include_tags`/`exclude_tags`
- **HTTP Client**: If not provided, creates an `httpx.AsyncClient` with `ASGITransport` pointing to the FastAPI app
- **Headers**: List of header names to forward from MCP requests to FastAPI endpoints (case-insensitive matching)

Sources: [fastapi_mcp/server.py:27-124]()

### FastApiMCP.setup_server()

Converts the FastAPI application's OpenAPI schema into MCP tools and registers protocol handlers.

**Flow**:

```mermaid
sequenceDiagram
    participant setup_server
    participant get_openapi
    participant convert_openapi_to_mcp_tools
    participant _filter_tools
    participant Server
    
    setup_server->>get_openapi: Extract OpenAPI schema<br/>from FastAPI routes
    get_openapi-->>setup_server: openapi_schema
    
    setup_server->>convert_openapi_to_mcp_tools: Convert to MCP tools
    convert_openapi_to_mcp_tools-->>setup_server: (tools, operation_map)
    
    setup_server->>_filter_tools: Apply include/exclude filters
    _filter_tools-->>setup_server: filtered_tools
    
    setup_server->>Server: Create mcp.server.lowlevel.Server
    setup_server->>Server: Register list_tools handler
    setup_server->>Server: Register call_tool handler
```

**Key Operations**:
1. Calls `get_openapi()` from FastAPI to extract the OpenAPI schema ([fastapi_mcp/server.py:127-133]())
2. Calls `convert_openapi_to_mcp_tools()` to generate MCP tools ([fastapi_mcp/server.py:135-139]())
3. Applies filtering based on operation IDs and tags ([fastapi_mcp/server.py:142]())
4. Creates and configures the `mcp.server.lowlevel.Server` ([fastapi_mcp/server.py:144-186]())

Sources: [fastapi_mcp/server.py:126-186]()

### FastApiMCP.mount_http()

Mounts the MCP server using HTTP transport (recommended).

**Parameters**:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `router` | `Optional[FastAPI \| APIRouter]` | `None` | Router to mount on (defaults to `self.fastapi`) |
| `mount_path` | `str` | `"/mcp"` | Path to mount the MCP endpoint |

**Implementation Details**:
- Creates a `FastApiHttpSessionManager` instance ([fastapi_mcp/server.py:351]())
- Registers a FastAPI route handling `GET`, `POST`, and `DELETE` methods ([fastapi_mcp/server.py:238-246]())
- Applies authentication dependencies if configured ([fastapi_mcp/server.py:352]())
- Calls `_setup_auth()` to configure OAuth proxies if needed ([fastapi_mcp/server.py:355]())

Sources: [fastapi_mcp/server.py:312-367]()

### FastApiMCP.mount_sse()

Mounts the MCP server using SSE transport (legacy).

**Parameters**:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `router` | `Optional[FastAPI \| APIRouter]` | `None` | Router to mount on (defaults to `self.fastapi`) |
| `mount_path` | `str` | `"/sse"` | Path to mount the SSE endpoints |

**Implementation Details**:
- Creates a `FastApiSseTransport` instance ([fastapi_mcp/server.py:410]())
- Registers two endpoints: `GET {mount_path}` for SSE connections and `POST {mount_path}/messages/` for posting messages ([fastapi_mcp/server.py:228-229]())
- Applies authentication dependencies if configured ([fastapi_mcp/server.py:411]())

Sources: [fastapi_mcp/server.py:368-424]()

## Tool Execution Flow

```mermaid
graph TB
    subgraph "MCP Client Request"
        client["Client calls tool"]
        call_tool_request["CallToolRequest<br/>name + arguments"]
    end
    
    subgraph "FastApiMCP.server handlers"
        handle_call_tool["handle_call_tool()<br/>lines 150-184"]
        extract_context["Extract HTTPRequestInfo<br/>from request_context<br/>lines 155-176"]
    end
    
    subgraph "_execute_api_tool()"
        lookup["Lookup operation<br/>in operation_map<br/>lines 501-504"]
        build_request["Build HTTP request<br/>path, query, headers, body<br/>lines 505-540"]
        forward_headers["Forward allowed headers<br/>from HTTPRequestInfo<br/>lines 534-538"]
        make_request["Call _request()<br/>with httpx.AsyncClient<br/>line 544"]
        format_response["Format as MCP TextContent<br/>lines 548-566"]
    end
    
    subgraph "_request()"
        http_method["Route by HTTP method<br/>lines 581-592"]
        asgi_transport["httpx with ASGITransport<br/>calls FastAPI directly"]
    end
    
    client --> call_tool_request
    call_tool_request --> handle_call_tool
    handle_call_tool --> extract_context
    extract_context --> lookup
    lookup --> build_request
    build_request --> forward_headers
    forward_headers --> make_request
    make_request --> http_method
    http_method --> asgi_transport
    asgi_transport --> format_response
    format_response --> client
```

**Key Implementation Details**:

1. **Context Extraction**: Headers and cookies from the original MCP request are extracted via `request_context` ([fastapi_mcp/server.py:155-176]())
2. **Operation Mapping**: Tool name is looked up in `operation_map` to get HTTP method, path, and parameters ([fastapi_mcp/server.py:501-507]())
3. **Parameter Processing**: Path, query, and header parameters are extracted from arguments ([fastapi_mcp/server.py:510-531]())
4. **Header Forwarding**: Only headers in the allowlist are forwarded ([fastapi_mcp/server.py:534-538]())
5. **ASGI Transport**: Uses `httpx.ASGITransport` to call FastAPI internally without network overhead ([fastapi_mcp/server.py:115-119]())

Sources: [fastapi_mcp/server.py:150-184](), [fastapi_mcp/server.py:484-593]()

## Transport Layer Classes

### FastApiHttpSessionManager

Wrapper around MCP's `StreamableHTTPSessionManager` for HTTP transport.

**Location**: [fastapi_mcp/transport/http.py:12-137]()

**Key Methods**:

| Method | Purpose | Line Reference |
|--------|---------|----------------|
| `__init__()` | Initialize with MCP server and optional event store | [fastapi_mcp/transport/http.py:17-31]() |
| `_ensure_session_manager_started()` | Lazy initialization of session manager | [fastapi_mcp/transport/http.py:33-78]() |
| `handle_fastapi_request()` | Convert FastAPI Request to ASGI and handle via session manager | [fastapi_mcp/transport/http.py:80-126]() |
| `shutdown()` | Clean up session manager background task | [fastapi_mcp/transport/http.py:128-136]() |

**Architecture**:

```mermaid
graph LR
    subgraph "FastAPI Layer"
        request["FastAPI Request"]
        response["FastAPI Response"]
    end
    
    subgraph "FastApiHttpSessionManager"
        handle_request["handle_fastapi_request()<br/>line 80"]
        convert_request["Convert to ASGI<br/>scope/receive/send"]
        capture_response["Capture ASGI response<br/>via send_callback<br/>lines 101-109"]
    end
    
    subgraph "MCP SDK"
        session_manager["StreamableHTTPSessionManager<br/>line 52"]
        handle_mcp["handle_request()<br/>Process MCP protocol"]
    end
    
    request --> handle_request
    handle_request --> convert_request
    convert_request --> session_manager
    session_manager --> handle_mcp
    handle_mcp --> capture_response
    capture_response --> response
```

Sources: [fastapi_mcp/transport/http.py:12-137]()

## Type Validation and Models

All configuration types use Pydantic for validation:

```mermaid
graph TB
    subgraph "Base Type"
        BaseType["BaseType<br/>BaseModel with<br/>extra='ignore'<br/>lines 18-19"]
    end
    
    subgraph "Configuration Types"
        HTTPRequestInfo_node["HTTPRequestInfo<br/>Request context<br/>lines 22-28"]
        OAuthMetadata_node["OAuthMetadata<br/>RFC 8414 metadata<br/>lines 31-167"]
        AuthConfig_node["AuthConfig<br/>Auth configuration<br/>lines 172-367"]
        ClientRegistrationRequest_node["ClientRegistrationRequest<br/>RFC 7591 request<br/>lines 369-373"]
        ClientRegistrationResponse_node["ClientRegistrationResponse<br/>RFC 7591 response<br/>lines 376-385"]
    end
    
    BaseType --> HTTPRequestInfo_node
    BaseType --> OAuthMetadata_node
    BaseType --> AuthConfig_node
    BaseType --> ClientRegistrationRequest_node
    BaseType --> ClientRegistrationResponse_node
    
    AuthConfig_node -.references.-> OAuthMetadata_node
```

**Validation Features**:

- **AuthConfig**: Validates mutually exclusive options and required field combinations ([fastapi_mcp/types.py:354-366]())
- **OAuthMetadata**: Validates non-empty lists and required endpoints for grant types ([fastapi_mcp/types.py:115-133]())
- **Model Dump**: OAuthMetadata excludes unset and None fields by default ([fastapi_mcp/types.py:135-166]())

Sources: [fastapi_mcp/types.py:1-385]()

## Common Usage Patterns

### Basic Initialization

```python
from fastapi import FastAPI
from fastapi_mcp import FastApiMCP

app = FastAPI()
mcp = FastApiMCP(app)
mcp.mount_http()  # Mounts at /mcp
```

Sources: [fastapi_mcp/server.py:27-87](), [fastapi_mcp/server.py:312-367]()

### With Authentication

```python
from fastapi import FastAPI, Depends, HTTPException
from fastapi_mcp import FastApiMCP, AuthConfig

async def verify_token(token: str = Depends(oauth2_scheme)):
    if not valid_token(token):
        raise HTTPException(status_code=401)
    return token

app = FastAPI()
mcp = FastApiMCP(
    app,
    auth_config=AuthConfig(
        issuer="https://auth.example.com",
        dependencies=[Depends(verify_token)]
    )
)
mcp.mount_http()
```

Sources: [fastapi_mcp/types.py:172-210]()

### With Endpoint Filtering

```python
mcp = FastApiMCP(
    app,
    include_operations=["get_user", "list_users"],  # Only these operations
    # OR
    exclude_tags=["internal", "admin"]  # Exclude these tags
)
```

Sources: [fastapi_mcp/server.py:58-73](), [fastapi_mcp/server.py:594-656]()

### Custom HTTP Client

```python
import httpx

# Custom client with increased timeout
custom_client = httpx.AsyncClient(
    transport=httpx.ASGITransport(app=app),
    timeout=30.0
)

mcp = FastApiMCP(app, http_client=custom_client)
```

Sources: [fastapi_mcp/server.py:49-57](), [fastapi_mcp/server.py:115-119]()

---

# Page: FastApiMCP Class Reference

# FastApiMCP Class Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastapi_mcp/__init__.py](fastapi_mcp/__init__.py)
- [fastapi_mcp/server.py](fastapi_mcp/server.py)
- [fastapi_mcp/transport/http.py](fastapi_mcp/transport/http.py)
- [tests/test_basic_functionality.py](tests/test_basic_functionality.py)
- [tests/test_configuration.py](tests/test_configuration.py)

</details>



This page provides complete API documentation for the `FastApiMCP` class, the primary interface for creating MCP servers from FastAPI applications. This reference covers the constructor parameters, public methods, attributes, and internal lifecycle.

For high-level usage patterns and deployment strategies, see [Deployment Patterns](#4). For configuration details about authentication and filtering, see [Configuration](#3). For transport-specific details, see [Transport Details](#5).

---

## Class Overview

The `FastApiMCP` class is the main integration point between a FastAPI application and the Model Context Protocol. It introspects a FastAPI application's OpenAPI schema, converts endpoints to MCP tools, and manages tool execution via internal ASGI transport.

```mermaid
graph TB
    subgraph "FastApiMCP Class Structure"
        Constructor["FastApiMCP.__init__()<br/>fastapi_mcp/server.py:27-124"]
        SetupServer["setup_server()<br/>fastapi_mcp/server.py:126-186"]
        MountHTTP["mount_http()<br/>fastapi_mcp/server.py:312-366"]
        MountSSE["mount_sse()<br/>fastapi_mcp/server.py:368-424"]
        ExecuteTool["_execute_api_tool()<br/>fastapi_mcp/server.py:484-570"]
        FilterTools["_filter_tools()<br/>fastapi_mcp/server.py:594-656"]
    end
    
    subgraph "Core Attributes"
        ServerAttr["self.server<br/>mcp.server.lowlevel.Server"]
        ToolsAttr["self.tools<br/>List[types.Tool]"]
        OpMapAttr["self.operation_map<br/>Dict[str, Dict]"]
        ClientAttr["self._http_client<br/>httpx.AsyncClient"]
    end
    
    Constructor --> SetupServer
    SetupServer --> ServerAttr
    SetupServer --> ToolsAttr
    SetupServer --> OpMapAttr
    Constructor --> ClientAttr
    MountHTTP --> ServerAttr
    MountSSE --> ServerAttr
    ExecuteTool --> OpMapAttr
    ExecuteTool --> ClientAttr
    SetupServer --> FilterTools
    FilterTools --> ToolsAttr
    
    style Constructor fill:#e1f5ff
    style SetupServer fill:#fff4e1
```

**Sources:** [fastapi_mcp/server.py:22-657]()

---

## Constructor

### Signature

```python
FastApiMCP(
    fastapi: FastAPI,
    name: Optional[str] = None,
    description: Optional[str] = None,
    describe_all_responses: bool = False,
    describe_full_response_schema: bool = False,
    http_client: Optional[httpx.AsyncClient] = None,
    include_operations: Optional[List[str]] = None,
    exclude_operations: Optional[List[str]] = None,
    include_tags: Optional[List[str]] = None,
    exclude_tags: Optional[List[str]] = None,
    auth_config: Optional[AuthConfig] = None,
    headers: List[str] = ["authorization"]
)
```

**Sources:** [fastapi_mcp/server.py:27-87]()

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `fastapi` | `FastAPI` | Required | The FastAPI application to create an MCP server from. This app's endpoints will be converted to MCP tools. |
| `name` | `Optional[str]` | `None` | Name for the MCP server. Defaults to `app.title` from the FastAPI application. |
| `description` | `Optional[str]` | `None` | Description for the MCP server. Defaults to `app.description` from the FastAPI application. |
| `describe_all_responses` | `bool` | `False` | Whether to include all possible response schemas (including error responses like 422, 404) in tool descriptions. When `False`, only success responses are documented. |
| `describe_full_response_schema` | `bool` | `False` | Whether to include full JSON schema for responses in tool descriptions. When `False`, only example responses are shown. |
| `http_client` | `Optional[httpx.AsyncClient]` | `None` | Custom HTTP client for internal API calls. If not provided, a default client with `httpx.ASGITransport` is created. |
| `include_operations` | `Optional[List[str]]` | `None` | List of operation IDs to include as MCP tools. Cannot be used with `exclude_operations`. |
| `exclude_operations` | `Optional[List[str]]` | `None` | List of operation IDs to exclude from MCP tools. Cannot be used with `include_operations`. |
| `include_tags` | `Optional[List[str]]` | `None` | List of OpenAPI tags to include as MCP tools. Cannot be used with `exclude_tags`. |
| `exclude_tags` | `Optional[List[str]]` | `None` | List of OpenAPI tags to exclude from MCP tools. Cannot be used with `include_tags`. |
| `auth_config` | `Optional[AuthConfig]` | `None` | Configuration for MCP authentication. See [AuthConfig reference](#9.2) for details. |
| `headers` | `List[str]` | `["authorization"]` | List of HTTP header names to forward from incoming MCP requests to tool invocations. Only headers in this allowlist are forwarded. Header names are case-insensitive. |

**Sources:** [fastapi_mcp/server.py:27-87]()

### Validation Rules

The constructor validates parameter combinations:

```mermaid
graph LR
    IncludeOps["include_operations<br/>specified?"]
    ExcludeOps["exclude_operations<br/>specified?"]
    IncludeTags["include_tags<br/>specified?"]
    ExcludeTags["exclude_tags<br/>specified?"]
    Error1["ValueError:<br/>Cannot specify both"]
    Error2["ValueError:<br/>Cannot specify both"]
    Valid["Valid Configuration"]
    
    IncludeOps -->|Yes| ExcludeOps
    ExcludeOps -->|Yes| Error1
    ExcludeOps -->|No| IncludeTags
    IncludeOps -->|No| IncludeTags
    
    IncludeTags -->|Yes| ExcludeTags
    ExcludeTags -->|Yes| Error2
    ExcludeTags -->|No| Valid
    IncludeTags -->|No| Valid
```

**Sources:** [fastapi_mcp/server.py:88-93]()

### Initialization Behavior

The constructor performs the following initialization steps:

```mermaid
sequenceDiagram
    participant Client as "User Code"
    participant Init as "__init__"
    participant Setup as "setup_server()"
    participant Convert as "convert_openapi_to_mcp_tools"
    participant Filter as "_filter_tools()"
    participant MCP as "mcp.server.lowlevel.Server"
    
    Client->>Init: FastApiMCP(fastapi, ...)
    Init->>Init: Validate parameters
    Init->>Init: Set defaults (name, description)
    Init->>Init: Create httpx.AsyncClient<br/>with ASGITransport
    Init->>Setup: setup_server()
    Setup->>Setup: Extract OpenAPI schema
    Setup->>Convert: convert_openapi_to_mcp_tools()
    Convert-->>Setup: tools, operation_map
    Setup->>Filter: _filter_tools()
    Filter-->>Setup: filtered_tools
    Setup->>MCP: Server(name, description)
    Setup->>MCP: Register list_tools handler
    Setup->>MCP: Register call_tool handler
    Setup-->>Init: self.server, self.tools, self.operation_map
    Init-->>Client: FastApiMCP instance
```

**Sources:** [fastapi_mcp/server.py:27-124](), [fastapi_mcp/server.py:126-186]()

---

## Public Methods

### setup_server()

Initializes or re-initializes the MCP server by introspecting the FastAPI application's routes and creating MCP tools.

```python
def setup_server(self) -> None
```

**Purpose:** This method is called automatically during initialization but can be called again after dynamically adding routes to the FastAPI application. See [Dynamic Route Registration](#4.3) for usage patterns.

**Behavior:**
1. Extracts OpenAPI schema from FastAPI routes using `get_openapi()`
2. Converts OpenAPI operations to MCP tools via `convert_openapi_to_mcp_tools()`
3. Filters tools based on `include_operations`, `exclude_operations`, `include_tags`, `exclude_tags`
4. Creates a new `mcp.server.lowlevel.Server` instance
5. Registers `list_tools` and `call_tool` handlers

**Sources:** [fastapi_mcp/server.py:126-186]()

---

### mount_http()

Mounts the MCP server with HTTP transport to a FastAPI application or APIRouter.

```python
def mount_http(
    self,
    router: Optional[FastAPI | APIRouter] = None,
    mount_path: str = "/mcp"
) -> None
```

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `router` | `Optional[FastAPI \| APIRouter]` | `None` | The FastAPI app or APIRouter to mount to. If `None`, mounts to `self.fastapi`. |
| `mount_path` | `str` | `"/mcp"` | Path where the MCP server will be mounted. Path is normalized to start with `/` and not end with `/`. |

**Behavior:**
1. Normalizes the mount path
2. Creates a `FastApiHttpSessionManager` instance
3. Registers a route handling `GET`, `POST`, and `DELETE` requests at `mount_path`
4. Sets up authentication proxies if `auth_config` is provided
5. Stores reference to transport for cleanup

**HTTP Endpoint:** The mounted endpoint responds to:
- `GET {mount_path}` - Create new session
- `POST {mount_path}` - Send message or create session
- `DELETE {mount_path}` - Close session

**Sources:** [fastapi_mcp/server.py:312-366](), [fastapi_mcp/server.py:231-255]()

---

### mount_sse()

Mounts the MCP server with SSE (Server-Sent Events) transport to a FastAPI application or APIRouter.

```python
def mount_sse(
    self,
    router: Optional[FastAPI | APIRouter] = None,
    mount_path: str = "/sse"
) -> None
```

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `router` | `Optional[FastAPI \| APIRouter]` | `None` | The FastAPI app or APIRouter to mount to. If `None`, mounts to `self.fastapi`. |
| `mount_path` | `str` | `"/sse"` | Path where the MCP server will be mounted. Path is normalized to start with `/` and not end with `/`. |

**Behavior:**
1. Normalizes the mount path
2. Creates a `FastApiSseTransport` instance
3. Registers two routes:
   - `GET {mount_path}` - SSE connection endpoint
   - `POST {mount_path}/messages/` - Message posting endpoint
4. Sets up authentication proxies if `auth_config` is provided

**SSE Endpoints:** The mounted endpoints are:
- `GET {mount_path}` - Establish SSE connection (operation_id: `mcp_connection`)
- `POST {mount_path}/messages/` - Post messages to SSE stream (operation_id: `mcp_messages`)

**Sources:** [fastapi_mcp/server.py:368-424](), [fastapi_mcp/server.py:221-229]()

---

### mount() [DEPRECATED]

```python
def mount(
    self,
    router: Optional[FastAPI | APIRouter] = None,
    mount_path: str = "/mcp",
    transport: Literal["sse"] = "sse"
) -> None
```

**Deprecation Notice:** This method is deprecated and will be removed in a future version. Use `mount_http()` for HTTP transport (recommended) or `mount_sse()` for SSE transport instead.

**Sources:** [fastapi_mcp/server.py:426-482]()

---

## Public Attributes

### Core Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `fastapi` | `FastAPI` | The FastAPI application instance that was provided to the constructor. |
| `name` | `str` | The name of the MCP server, displayed to clients. |
| `description` | `Optional[str]` | The description of the MCP server, displayed to clients. |
| `server` | `mcp.server.lowlevel.Server` | The underlying MCP protocol server instance. |
| `tools` | `List[types.Tool]` | List of MCP tools generated from FastAPI endpoints. Each tool represents one operation. |
| `operation_map` | `Dict[str, Dict[str, Any]]` | Mapping from operation IDs to operation details (path, method, parameters). |

**Sources:** [fastapi_mcp/server.py:95-124]()

### operation_map Structure

The `operation_map` dictionary maps operation IDs (tool names) to operation details:

```python
{
    "get_item": {
        "path": "/items/{item_id}",
        "method": "get",
        "parameters": [
            {
                "name": "item_id",
                "in": "path",
                "required": True,
                "schema": {"type": "integer"}
            }
        ]
    }
}
```

**Sources:** [fastapi_mcp/server.py:135-139](), [fastapi_mcp/server.py:504-515]()

---

## Internal Lifecycle

### Tool Execution Flow

When an MCP client invokes a tool, the following execution flow occurs:

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Handler as "call_tool handler<br/>server.py:150-184"
    participant Execute as "_execute_api_tool()<br/>server.py:484-570"
    participant Request as "_request()<br/>server.py:572-592"
    participant HTTP as "httpx.AsyncClient"
    participant ASGI as "ASGITransport"
    participant FastAPI as "FastAPI Endpoint"
    
    Client->>Handler: call_tool(name, arguments)
    Handler->>Handler: Extract HTTPRequestInfo<br/>from request context
    Handler->>Execute: _execute_api_tool()
    Execute->>Execute: Lookup operation_id<br/>in operation_map
    Execute->>Execute: Extract path parameters<br/>from arguments
    Execute->>Execute: Extract query parameters<br/>from arguments
    Execute->>Execute: Extract header parameters<br/>from arguments
    Execute->>Execute: Forward allowed headers<br/>from HTTPRequestInfo
    Execute->>Request: _request(method, path, ...)
    Request->>HTTP: client.get/post/put/delete/patch()
    HTTP->>ASGI: Internal ASGI call
    ASGI->>FastAPI: Execute endpoint handler
    FastAPI-->>ASGI: Response
    ASGI-->>HTTP: httpx.Response
    HTTP-->>Request: Response
    Request-->>Execute: Response
    Execute->>Execute: Format as JSON or text
    Execute->>Execute: Check status code
    Execute-->>Handler: List[TextContent]
    Handler-->>Client: Tool result
```

**Sources:** [fastapi_mcp/server.py:150-184](), [fastapi_mcp/server.py:484-592]()

### Parameter Extraction Process

The `_execute_api_tool()` method extracts parameters from tool arguments and maps them to HTTP request components:

```mermaid
graph TB
    Arguments["Tool Arguments<br/>Dict[str, Any]"]
    OpMap["operation_map[tool_name]"]
    Parameters["operation['parameters']"]
    
    PathParams["Path Parameters<br/>Replace in path template"]
    QueryParams["Query Parameters<br/>Add to query dict"]
    HeaderParams["Header Parameters<br/>Add to headers dict"]
    BodyParams["Body Parameters<br/>Remaining arguments"]
    ForwardHeaders["Forwarded Headers<br/>From HTTPRequestInfo"]
    
    HTTPRequest["httpx Request<br/>method, path, params,<br/>headers, json"]
    
    Arguments --> PathParams
    Arguments --> QueryParams
    Arguments --> HeaderParams
    Arguments --> BodyParams
    
    OpMap --> Parameters
    Parameters --> PathParams
    Parameters --> QueryParams
    Parameters --> HeaderParams
    
    ForwardHeaders --> HTTPRequest
    PathParams --> HTTPRequest
    QueryParams --> HTTPRequest
    HeaderParams --> HTTPRequest
    BodyParams --> HTTPRequest
```

**Sources:** [fastapi_mcp/server.py:504-540]()

---

## Filtering Mechanism

### Filter Application Logic

The `_filter_tools()` method applies filtering based on operation IDs and tags:

```mermaid
graph TB
    AllTools["All Extracted Tools"]
    
    HasIncludeOps{"include_operations<br/>specified?"}
    HasExcludeOps{"exclude_operations<br/>specified?"}
    HasIncludeTags{"include_tags<br/>specified?"}
    HasExcludeTags{"exclude_tags<br/>specified?"}
    
    IncludeOpsSet["operations_to_include =<br/>include_operations"]
    ExcludeOpsSet["operations_to_include =<br/>all_operations - exclude_operations"]
    IncludeTagsSet["operations_to_include.update(<br/>operations from include_tags)"]
    ExcludeTagsSet["operations_to_include.update(<br/>all_operations - operations from exclude_tags)"]
    
    FilteredTools["Filtered Tools<br/>tool.name in operations_to_include"]
    UpdateOpMap["Update operation_map<br/>to match filtered tools"]
    
    AllTools --> HasIncludeOps
    HasIncludeOps -->|Yes| IncludeOpsSet
    HasIncludeOps -->|No| HasExcludeOps
    HasExcludeOps -->|Yes| ExcludeOpsSet
    HasExcludeOps -->|No| HasIncludeTags
    IncludeOpsSet --> HasIncludeTags
    ExcludeOpsSet --> HasIncludeTags
    
    HasIncludeTags -->|Yes| IncludeTagsSet
    HasIncludeTags -->|No| HasExcludeTags
    HasExcludeTags -->|Yes| ExcludeTagsSet
    HasExcludeTags -->|No| FilteredTools
    IncludeTagsSet --> FilteredTools
    ExcludeTagsSet --> FilteredTools
    
    FilteredTools --> UpdateOpMap
```

**Sources:** [fastapi_mcp/server.py:594-656]()

### Tag-to-Operation Mapping

The filtering system builds a mapping from tags to operation IDs:

```python
# From OpenAPI schema paths
operations_by_tag = {
    "items": ["list_items", "get_item", "create_item"],
    "read": ["get_item"],
    "write": ["create_item", "update_item"]
}
```

**Sources:** [fastapi_mcp/server.py:613-627]()

---

## HTTP Client Configuration

### Default Client Setup

If no `http_client` is provided, a default client is created with ASGI transport:

```python
httpx.AsyncClient(
    transport=httpx.ASGITransport(
        app=self.fastapi,
        raise_app_exceptions=False
    ),
    base_url="http://apiserver",
    timeout=10.0
)
```

This configuration enables efficient internal communication without network overhead.

**Sources:** [fastapi_mcp/server.py:115-119]()

### Custom Client Usage

Users can provide a custom `http_client` for advanced scenarios:

- Different timeout configurations
- Custom transport implementations
- Additional middleware or event hooks
- Network-based communication (separate deployment)

**Sources:** [fastapi_mcp/server.py:49-57]()

---

## Header Forwarding

### Mechanism

The `headers` parameter controls which HTTP headers from incoming MCP requests are forwarded to FastAPI endpoints:

```mermaid
graph LR
    MCPRequest["MCP Request<br/>with headers"]
    Context["request_context<br/>HTTPRequestInfo"]
    Allowlist["headers parameter<br/>case-insensitive set"]
    Filter["Filter headers"]
    ToolCall["Tool Execution<br/>httpx request"]
    Endpoint["FastAPI Endpoint"]
    
    MCPRequest --> Context
    Context --> Filter
    Allowlist --> Filter
    Filter --> ToolCall
    ToolCall --> Endpoint
```

**Default:** Only the `authorization` header is forwarded by default.

**Custom Configuration:**
```python
FastApiMCP(
    app,
    headers=["authorization", "x-api-key", "x-request-id"]
)
```

**Sources:** [fastapi_mcp/server.py:78-86](), [fastapi_mcp/server.py:121](), [fastapi_mcp/server.py:533-538]()

---

## Authentication Setup

When `auth_config` is provided, the `_setup_auth()` method configures authentication proxies:

```mermaid
graph TB
    AuthConfig["auth_config provided?"]
    Version["auth_config.version"]
    Setup2025["_setup_auth_2025_03_26()"]
    
    CustomMeta["custom_oauth_metadata<br/>specified?"]
    Proxies["setup_proxies = True?"]
    
    CustomEndpoint["setup_oauth_custom_metadata()"]
    MetadataProxy["setup_oauth_metadata_proxy()"]
    AuthorizeProxy["setup_oauth_authorize_proxy()"]
    FakeDynReg["setup_fake_dynamic_registration?"]
    DynRegEndpoint["setup_oauth_fake_dynamic_register_endpoint()"]
    
    AuthConfig -->|Yes| Version
    Version -->|2025-03-26| Setup2025
    Setup2025 --> CustomMeta
    CustomMeta -->|Yes| CustomEndpoint
    CustomMeta -->|No| Proxies
    Proxies -->|Yes| MetadataProxy
    MetadataProxy --> AuthorizeProxy
    AuthorizeProxy --> FakeDynReg
    FakeDynReg -->|Yes| DynRegEndpoint
```

**Sources:** [fastapi_mcp/server.py:257-310](), [fastapi_mcp/server.py:301-310]()

---

## Usage Examples

### Basic Initialization

```python
from fastapi import FastAPI
from fastapi_mcp import FastApiMCP

app = FastAPI(title="My API")

@app.get("/items/{item_id}")
async def get_item(item_id: int):
    return {"id": item_id}

# Create MCP server with defaults
mcp = FastApiMCP(app)
mcp.mount_http()
```

**Sources:** [tests/test_basic_functionality.py:7-20]()

### Custom Configuration

```python
mcp = FastApiMCP(
    app,
    name="Custom MCP Server",
    description="A custom description",
    describe_all_responses=True,
    describe_full_response_schema=True,
    include_operations=["get_item", "list_items"]
)
```

**Sources:** [tests/test_configuration.py:21-41]()

### Operation Filtering

```python
# Include specific operations
mcp = FastApiMCP(app, include_operations=["get_item", "list_items"])

# Exclude specific operations
mcp = FastApiMCP(app, exclude_operations=["delete_item"])

# Include by tag
mcp = FastApiMCP(app, include_tags=["read"])

# Exclude by tag
mcp = FastApiMCP(app, exclude_tags=["write", "delete"])
```

**Sources:** [tests/test_configuration.py:346-405]()

### Dynamic Route Registration

```python
# Create MCP server
mcp = FastApiMCP(app)

# Add new routes to the FastAPI app
@app.get("/new-endpoint")
async def new_endpoint():
    return {"new": True}

# Re-initialize to pick up new routes
mcp.setup_server()
mcp.mount_http()
```

**Sources:** [fastapi_mcp/server.py:126]()

---

## Error Handling

The `_execute_api_tool()` method handles errors and status codes:

| Condition | Behavior |
|-----------|----------|
| Status 200-399 | Return response as `TextContent` |
| Status 400-599 | Raise `Exception` with status code and response text |
| JSON decode error | Return response as plain text |
| Tool not found | Raise `Exception("Unknown tool: {name}")` |
| Network/ASGI error | Propagate exception to MCP client |

**Sources:** [fastapi_mcp/server.py:542-570]()

---

# Page: Configuration Types Reference

# Configuration Types Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/09_auth_example_auth0.py](examples/09_auth_example_auth0.py)
- [fastapi_mcp/server.py](fastapi_mcp/server.py)
- [fastapi_mcp/transport/http.py](fastapi_mcp/transport/http.py)
- [fastapi_mcp/types.py](fastapi_mcp/types.py)
- [tests/test_mcp_complex_app.py](tests/test_mcp_complex_app.py)
- [tests/test_mcp_simple_app.py](tests/test_mcp_simple_app.py)
- [tests/test_types_validation.py](tests/test_types_validation.py)

</details>



This page documents the configuration types and data structures used in fastapi-mcp. These types are primarily defined in [fastapi_mcp/types.py]() and control authentication, request context handling, and OAuth metadata.

For the main FastApiMCP class documentation, see [FastApiMCP Class Reference](#9.1). For utility functions, see [Utilities Reference](#9.3).

**Sources:** [fastapi_mcp/types.py:1-385]()

---

## Overview

The fastapi-mcp library defines several Pydantic-based configuration types that control various aspects of the MCP server behavior:

| Type | Purpose | Primary Use Case |
|------|---------|------------------|
| `HTTPRequestInfo` | Captures HTTP request details | Forwarding authentication headers from MCP requests to FastAPI endpoints |
| `AuthConfig` | Configures authentication | Setting up OAuth 2.1, proxies, and FastAPI dependencies for auth |
| `OAuthMetadata` | OAuth 2.0 server metadata | Defining OAuth provider metadata per RFC 8414 |
| `ClientRegistrationRequest` | OAuth client registration request | Dynamic client registration (RFC 7591) |
| `ClientRegistrationResponse` | OAuth client registration response | Response from dynamic client registration |

All configuration types inherit from `BaseType`, which is a Pydantic `BaseModel` with extra fields ignored and arbitrary types allowed [fastapi_mcp/types.py:18-19]().

**Sources:** [fastapi_mcp/types.py:1-385]()

---

## Type Hierarchy

```mermaid
graph TB
    BaseModel["pydantic.BaseModel"]
    BaseType["BaseType<br/>(extra='ignore', arbitrary_types_allowed=True)"]
    HTTPRequestInfo["HTTPRequestInfo"]
    OAuthMetadata["OAuthMetadata"]
    AuthConfig["AuthConfig"]
    ClientRegistrationRequest["ClientRegistrationRequest"]
    ClientRegistrationResponse["ClientRegistrationResponse"]
    
    BaseModel --> BaseType
    BaseType --> HTTPRequestInfo
    BaseType --> OAuthMetadata
    BaseType --> AuthConfig
    BaseType --> ClientRegistrationRequest
    BaseType --> ClientRegistrationResponse
    
    AuthConfig -.->|"contains (optional)"| OAuthMetadata
```

**Sources:** [fastapi_mcp/types.py:18-385]()

---

## HTTPRequestInfo

`HTTPRequestInfo` captures details about the incoming HTTP request from an MCP client. This information is extracted from the MCP server's request context and forwarded to FastAPI endpoints during tool execution.

### Fields

| Field | Type | Description |
|-------|------|-------------|
| `method` | `str` | HTTP method (GET, POST, etc.) |
| `path` | `str` | Request path |
| `headers` | `Dict[str, str]` | HTTP headers from the request |
| `cookies` | `Dict[str, str]` | Cookies from the request |
| `query_params` | `Dict[str, str]` | Query parameters |
| `body` | `Any` | Request body |

**Definition:** [fastapi_mcp/types.py:22-28]()

### Usage in Tool Execution

The `HTTPRequestInfo` type is central to forwarding authentication information from MCP clients to FastAPI endpoints:

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Transport as "Transport Layer"
    participant Server as "FastApiMCP.server"
    participant Execute as "_execute_api_tool"
    participant FastAPI as "FastAPI Endpoint"
    
    Client->>Transport: "Request with Authorization header"
    Transport->>Server: "Set request_context"
    Server->>Server: "Extract HTTPRequestInfo<br/>from request_context"
    Note over Server: "HTTPRequestInfo created<br/>with headers, cookies, etc"
    Server->>Execute: "call _execute_api_tool()<br/>with http_request_info"
    Execute->>Execute: "Filter headers by<br/>_forward_headers allowlist"
    Execute->>FastAPI: "Internal HTTP call<br/>with forwarded headers"
```

**Sources:** [fastapi_mcp/server.py:154-177](), [fastapi_mcp/server.py:533-538]()

### Context Extraction Example

The MCP server extracts `HTTPRequestInfo` from the request context during tool execution:

```python
# From fastapi_mcp/server.py:154-177
http_request_info = None
try:
    request_context = mcp_server.request_context
    
    if request_context and hasattr(request_context, "request"):
        http_request = request_context.request
        
        if http_request and hasattr(http_request, "method"):
            http_request_info = HTTPRequestInfo(
                method=http_request.method,
                path=http_request.url.path,
                headers=dict(http_request.headers),
                cookies=http_request.cookies,
                query_params=dict(http_request.query_params),
                body=None,
            )
except (LookupError, AttributeError) as e:
    logger.error(f"Could not extract HTTP request info from context: {e}")
```

**Sources:** [fastapi_mcp/server.py:154-177](), [tests/test_mcp_simple_app.py:252-328]()

### Header Forwarding

Only headers specified in the `headers` parameter of `FastApiMCP.__init__()` are forwarded (defaults to `["authorization"]`). The header matching is case-insensitive [fastapi_mcp/server.py:533-538]().

**Sources:** [fastapi_mcp/server.py:78-86](), [fastapi_mcp/server.py:533-538](), [tests/test_mcp_simple_app.py:330-371]()

---

## OAuthMetadata

`OAuthMetadata` defines OAuth 2.0 Authorization Server Metadata according to RFC 8414. This type is used when providing custom OAuth metadata or when setting up authentication proxies.

### Fields

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `issuer` | `str \| HttpUrl` | Yes | - | Authorization server's issuer identifier (HTTPS URL) |
| `authorization_endpoint` | `str \| HttpUrl` | Conditional | None | URL of authorization endpoint (required for `authorization_code` grant) |
| `token_endpoint` | `str \| HttpUrl` | Yes | - | URL of token endpoint |
| `scopes_supported` | `List[str]` | No | `["openid", "profile", "email"]` | Supported OAuth 2.0 scopes |
| `response_types_supported` | `List[str]` | No | `["code"]` | Supported response_type values |
| `grant_types_supported` | `List[str]` | No | `["authorization_code", "client_credentials"]` | Supported grant types |
| `token_endpoint_auth_methods_supported` | `List[str]` | No | `["none"]` | Client auth methods for token endpoint |
| `code_challenge_methods_supported` | `List[str]` | No | `["S256"]` | Supported PKCE code challenge methods |
| `registration_endpoint` | `str \| HttpUrl` | No | None | URL of client registration endpoint |

**Definition:** [fastapi_mcp/types.py:31-134]()

### Validation Rules

The `OAuthMetadata` type enforces several validation rules:

1. **Non-empty lists**: All list fields cannot be empty [fastapi_mcp/types.py:115-127]()
2. **Conditional fields**: `authorization_endpoint` is required when `grant_types_supported` includes `"authorization_code"` [fastapi_mcp/types.py:129-133]()
3. **HTTPS URLs**: `issuer`, endpoints must use HTTPS scheme [fastapi_mcp/types.py:34-42]()

```python
# Example from tests/test_types_validation.py:28-37
# This will raise ValidationError
OAuthMetadata(
    issuer="https://example.com",
    token_endpoint="https://example.com/token",
    grant_types_supported=["authorization_code"],  # Missing authorization_endpoint!
)
```

**Sources:** [fastapi_mcp/types.py:115-133](), [tests/test_types_validation.py:11-45]()

### Model Serialization

`OAuthMetadata.model_dump()` always excludes unset and None fields, as OAuth clients don't handle empty metadata fields well:

```python
# From fastapi_mcp/types.py:135-166
def model_dump(self, ...) -> dict[str, Any]:
    # Always exclude unset and None fields
    exclude_unset = True
    exclude_none = True
    return super().model_dump(...)
```

**Sources:** [fastapi_mcp/types.py:135-166](), [tests/test_types_validation.py:46-55]()

---

## AuthConfig

`AuthConfig` is the primary configuration type for setting up authentication in fastapi-mcp. It supports OAuth 2.1, FastAPI dependencies, and various proxy configurations.

### Core Fields

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `version` | `Literal["2025-03-26"]` | `"2025-03-26"` | MCP spec version for authorization |
| `dependencies` | `Optional[Sequence[params.Depends]]` | None | FastAPI dependencies for auth/authz checks |
| `issuer` | `Optional[str]` | None | OAuth 2.0 issuer URL |
| `custom_oauth_metadata` | `Optional[OAuthMetadata \| Dict]` | None | Custom OAuth metadata to register |

**Definition:** [fastapi_mcp/types.py:172-315]()

### OAuth Provider Configuration

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `oauth_metadata_url` | `Optional[str \| HttpUrl]` | None | Full URL of OAuth provider's metadata endpoint |
| `authorize_url` | `Optional[str \| HttpUrl]` | None | OAuth provider's authorization endpoint |
| `audience` | `Optional[str]` | None | Default audience for OAuth requests |
| `default_scope` | `str` | `"openid profile email"` | Default scope when client doesn't specify |
| `client_id` | `Optional[str]` | None | OAuth client ID (required if `setup_proxies=True`) |
| `client_secret` | `Optional[str]` | None | OAuth client secret (required if `setup_fake_dynamic_registration=True`) |

**Definition:** [fastapi_mcp/types.py:222-300]()

### Proxy Configuration

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `setup_proxies` | `bool` | `False` | Setup MCP-compliant proxies around OAuth endpoints |
| `setup_fake_dynamic_registration` | `bool` | `True` | Setup fake dynamic client registration endpoint (RFC 7591) |
| `metadata_path` | `str` | `"/.well-known/oauth-authorization-server"` | Path for OAuth metadata endpoint |

**Definition:** [fastapi_mcp/types.py:317-352]()

### Validation Rules

```mermaid
graph TD
    Start["AuthConfig validation"]
    
    CheckRequired["Check: issuer OR<br/>custom_oauth_metadata OR<br/>dependencies provided?"]
    CheckProxies["Check: setup_proxies=True?"]
    CheckClientId["Check: client_id provided?"]
    CheckFakeReg["Check: setup_fake_dynamic_registration=True?"]
    CheckClientSecret["Check: client_secret provided?"]
    
    ErrorRequired["❌ ValidationError:<br/>at least one required"]
    ErrorClientId["❌ ValidationError:<br/>client_id required"]
    ErrorClientSecret["❌ ValidationError:<br/>client_secret required"]
    Success["✓ Valid AuthConfig"]
    
    Start --> CheckRequired
    CheckRequired -->|"No"| ErrorRequired
    CheckRequired -->|"Yes"| CheckProxies
    CheckProxies -->|"No"| Success
    CheckProxies -->|"Yes"| CheckClientId
    CheckClientId -->|"No"| ErrorClientId
    CheckClientId -->|"Yes"| CheckFakeReg
    CheckFakeReg -->|"No"| Success
    CheckFakeReg -->|"Yes"| CheckClientSecret
    CheckClientSecret -->|"No"| ErrorClientSecret
    CheckClientSecret -->|"Yes"| Success
```

**Sources:** [fastapi_mcp/types.py:354-366](), [tests/test_types_validation.py:58-111]()

### Usage Patterns

#### Pattern 1: Custom OAuth Metadata (No Proxies)

When your OAuth provider is fully MCP-compliant, provide custom metadata directly:

```python
# Your OAuth provider works with MCP out-of-the-box
mcp = FastApiMCP(
    app,
    auth_config=AuthConfig(
        custom_oauth_metadata=OAuthMetadata(
            issuer="https://provider.example.com",
            authorization_endpoint="https://provider.example.com/oauth/authorize",
            token_endpoint="https://provider.example.com/oauth/token",
            # ... other metadata fields
        ),
        dependencies=[Depends(verify_auth)],  # Your auth dependency
    ),
)
```

**Sources:** [fastapi_mcp/types.py:302-315]()

#### Pattern 2: Auth0 with Proxies

When using a provider like Auth0 that requires MCP-compliant proxies:

```python
# From examples/09_auth_example_auth0.py:114-128
mcp = FastApiMCP(
    app,
    auth_config=AuthConfig(
        issuer=f"https://{auth0_domain}/",
        authorize_url=f"https://{auth0_domain}/authorize",
        oauth_metadata_url=f"https://{auth0_domain}/.well-known/openid-configuration",
        audience=auth0_audience,
        client_id=auth0_client_id,
        client_secret=auth0_client_secret,
        dependencies=[Depends(verify_auth)],
        setup_proxies=True,  # Enable proxy endpoints
    ),
)
```

**Sources:** [examples/09_auth_example_auth0.py:114-128]()

#### Pattern 3: Dependencies Only (No OAuth)

For simple token-based auth without OAuth flows:

```python
# Just use FastAPI dependencies for auth
async def check_api_key(api_key: str = Header(...)):
    if not is_valid_api_key(api_key):
        raise HTTPException(status_code=401)
    return api_key

mcp = FastApiMCP(
    app,
    auth_config=AuthConfig(
        dependencies=[Depends(check_api_key)],
    ),
)
```

**Sources:** [fastapi_mcp/types.py:183-209]()

### Auth Setup Flow

```mermaid
graph LR
    Init["FastApiMCP.__init__()"]
    Validate["Validate AuthConfig"]
    Store["Store in self._auth_config"]
    Mount["mount_http() or mount_sse()"]
    Setup["_setup_auth()"]
    CheckVersion["Check version field"]
    Setup2025["_setup_auth_2025_03_26()"]
    
    subgraph "Proxy Setup (if setup_proxies=True)"
        Metadata["setup_oauth_metadata_proxy()"]
        Authorize["setup_oauth_authorize_proxy()"]
        Register["setup_oauth_fake_dynamic_register_endpoint()"]
    end
    
    subgraph "Custom Metadata (if custom_oauth_metadata)"
        Custom["setup_oauth_custom_metadata()"]
    end
    
    Init --> Validate
    Validate --> Store
    Store --> Mount
    Mount --> Setup
    Setup --> CheckVersion
    CheckVersion --> Setup2025
    Setup2025 --> Metadata
    Setup2025 --> Authorize
    Setup2025 --> Register
    Setup2025 --> Custom
```

**Sources:** [fastapi_mcp/server.py:112-114](), [fastapi_mcp/server.py:301-310](), [fastapi_mcp/server.py:257-299]()

---

## Client Registration Types

These types support OAuth 2.0 Dynamic Client Registration (RFC 7591), which is recommended by the MCP 2025-03-26 specification and required by some MCP clients like `npx mcp-remote`.

### ClientRegistrationRequest

Represents a request to register a new OAuth client:

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `redirect_uris` | `List[str]` | Required | List of redirect URIs |
| `client_name` | `Optional[str]` | None | Human-readable client name |
| `grant_types` | `Optional[List[str]]` | `["authorization_code"]` | Requested grant types |
| `token_endpoint_auth_method` | `Optional[str]` | `"none"` | Token endpoint auth method |

**Definition:** [fastapi_mcp/types.py:369-373]()

### ClientRegistrationResponse

Response from a client registration request:

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `client_id` | `str` | Required | Assigned client identifier |
| `client_id_issued_at` | `int` | `int(time.time())` | Time client ID was issued (Unix timestamp) |
| `client_secret` | `Optional[str]` | None | Client secret (if applicable) |
| `client_secret_expires_at` | `int` | `0` | Expiration time (0 = never expires) |
| `redirect_uris` | `List[str]` | Required | Registered redirect URIs |
| `grant_types` | `List[str]` | Required | Granted grant types |
| `token_endpoint_auth_method` | `str` | Required | Token endpoint auth method |
| `client_name` | `str` | Required | Client name |

**Definition:** [fastapi_mcp/types.py:376-384]()

### Fake Registration Endpoint

When `setup_fake_dynamic_registration=True`, fastapi-mcp sets up a fake registration endpoint that returns the pre-configured client credentials. This satisfies MCP clients that require dynamic registration without actually implementing full dynamic registration:

```python
# The fake endpoint simply returns the configured client_id and client_secret
# See fastapi_mcp.auth.proxy.setup_oauth_fake_dynamic_register_endpoint()
response = ClientRegistrationResponse(
    client_id=auth_config.client_id,
    client_secret=auth_config.client_secret,
    redirect_uris=request.redirect_uris,
    grant_types=request.grant_types or ["authorization_code"],
    token_endpoint_auth_method=request.token_endpoint_auth_method or "none",
    client_name=request.client_name or "MCP Client",
)
```

**Sources:** [fastapi_mcp/types.py:326-341](), [fastapi_mcp/server.py:293-299]()

---

## Type Relationships and Usage

```mermaid
graph TB
    User["Developer"]
    FastApiMCP["FastApiMCP class"]
    AuthConfig["AuthConfig instance"]
    OAuthMetadata["OAuthMetadata instance"]
    HTTPRequestInfo["HTTPRequestInfo instance"]
    
    ProxySetup["Auth proxy setup functions"]
    ToolExecution["_execute_api_tool()"]
    HeaderForwarding["Header forwarding logic"]
    
    User -->|"creates and passes"| AuthConfig
    User -->|"optionally creates"| OAuthMetadata
    AuthConfig -->|"contains (optional)"| OAuthMetadata
    AuthConfig -->|"passed to __init__()"| FastApiMCP
    
    FastApiMCP -->|"validates and stores"| AuthConfig
    FastApiMCP -->|"uses in mount_http/sse()"| ProxySetup
    
    FastApiMCP -->|"creates during tool call"| HTTPRequestInfo
    HTTPRequestInfo -->|"passed to"| ToolExecution
    ToolExecution -->|"extracts headers for"| HeaderForwarding
    
    ProxySetup -.->|"uses metadata from"| AuthConfig
    ProxySetup -.->|"uses metadata from"| OAuthMetadata
```

**Sources:** [fastapi_mcp/server.py:27-87](), [fastapi_mcp/server.py:154-184](), [fastapi_mcp/server.py:301-310]()

---

## Configuration Examples Matrix

| Scenario | `issuer` | `custom_oauth_metadata` | `dependencies` | `setup_proxies` | Notes |
|----------|----------|------------------------|----------------|----------------|-------|
| Auth0 | ✓ | ✗ | ✓ | ✓ | Most common pattern |
| Custom OAuth (MCP-compliant) | ✗ | ✓ | ✓ | ✗ | OAuth works out-of-box |
| API Key auth | ✗ | ✗ | ✓ | ✗ | No OAuth, just dependencies |
| JWT without OAuth | ✗ | ✗ | ✓ | ✗ | Verify JWT in dependency |
| Public (no auth) | ✗ | ✗ | ✗ | ✗ | No AuthConfig needed |

**Sources:** [examples/09_auth_example_auth0.py:114-128](), [tests/test_types_validation.py:58-111]()

---

## Common Validation Errors

### Error: "at least one of 'issuer', 'custom_oauth_metadata' or 'dependencies' is required"

**Cause:** `AuthConfig` created without any of the three required alternatives.

**Solution:** Provide at least one:
- `issuer` for OAuth with proxies
- `custom_oauth_metadata` for custom OAuth
- `dependencies` for any auth mechanism

**Sources:** [fastapi_mcp/types.py:354-357](), [tests/test_types_validation.py:59-78]()

### Error: "'client_id' is required when 'setup_proxies' is True"

**Cause:** Enabled proxy setup without providing client ID.

**Solution:** Add `client_id` to `AuthConfig`:
```python
AuthConfig(
    issuer="https://example.com",
    setup_proxies=True,
    client_id="your-client-id",  # Required!
    client_secret="your-client-secret",
)
```

**Sources:** [fastapi_mcp/types.py:359-361](), [tests/test_types_validation.py:80-92]()

### Error: "'client_secret' is required when 'setup_fake_dynamic_registration' is True"

**Cause:** Enabled fake registration without providing client secret.

**Solution:** Add `client_secret` to `AuthConfig`:
```python
AuthConfig(
    issuer="https://example.com",
    setup_proxies=True,
    client_id="your-client-id",
    client_secret="your-secret",  # Required for fake registration!
    setup_fake_dynamic_registration=True,
)
```

**Sources:** [fastapi_mcp/types.py:363-365](), [tests/test_types_validation.py:94-111]()

---

## Summary

The configuration types in fastapi-mcp provide a flexible, validated approach to configuring authentication and request handling:

- **HTTPRequestInfo**: Captures and forwards request context to tools
- **OAuthMetadata**: Defines OAuth 2.0 server metadata per RFC 8414
- **AuthConfig**: Main configuration type with extensive validation
- **Client Registration Types**: Support OAuth dynamic registration

All types use Pydantic validation to ensure correctness at configuration time, and the extensive test suite ensures compatibility with various authentication patterns.

**Sources:** [fastapi_mcp/types.py:1-385](), [tests/test_types_validation.py:1-111](), [examples/09_auth_example_auth0.py:1-138]()

---

# Page: Utilities Reference

# Utilities Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coveragerc](.coveragerc)
- [examples/shared/__init__.py](examples/shared/__init__.py)
- [fastapi_mcp/openapi/convert.py](fastapi_mcp/openapi/convert.py)
- [fastapi_mcp/openapi/utils.py](fastapi_mcp/openapi/utils.py)
- [fastapi_mcp/server.py](fastapi_mcp/server.py)
- [fastapi_mcp/transport/http.py](fastapi_mcp/transport/http.py)
- [pytest.ini](pytest.ini)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_openapi_conversion.py](tests/test_openapi_conversion.py)

</details>



This page documents the utility functions provided by fastapi-mcp for OpenAPI schema processing and MCP tool conversion. These functions are primarily used internally by the [`FastApiMCP`](#9.1) class but can also be used directly for custom integrations or testing purposes.

For information about the main `FastApiMCP` class API, see [FastApiMCP Class Reference](#9.1). For configuration data structures, see [Configuration Types Reference](#9.2).

## Scope

The utilities covered in this reference fall into three categories:

1. **OpenAPI to MCP Conversion**: Primary conversion logic that transforms OpenAPI specifications into MCP tool definitions
2. **Schema Processing**: Functions that resolve references, clean schemas, and extract type information
3. **Example Generation**: Utilities that create example data from JSON schemas

All utilities are located in the `fastapi_mcp/openapi/` module.

---

## OpenAPI to MCP Conversion

### `convert_openapi_to_mcp_tools`

The primary conversion function that transforms an entire OpenAPI schema into MCP tools.

```python
def convert_openapi_to_mcp_tools(
    openapi_schema: Dict[str, Any],
    describe_all_responses: bool = False,
    describe_full_response_schema: bool = False,
) -> Tuple[List[types.Tool], Dict[str, Dict[str, Any]]]
```

**Location**: [fastapi_mcp/openapi/convert.py:17-267]()

**Parameters**:
- `openapi_schema`: Complete OpenAPI schema dictionary
- `describe_all_responses`: When `True`, includes all HTTP response codes in tool descriptions; when `False`, only includes success responses (2xx codes)
- `describe_full_response_schema`: When `True`, includes full JSON schema for responses in tool descriptions; when `False`, only includes examples

**Returns**: A tuple containing:
1. List of `mcp.types.Tool` objects representing MCP tools
2. Operation map: dictionary mapping operation IDs to execution details (path, method, parameters, request body)

**Processing Flow**:

```mermaid
graph TB
    Input["OpenAPI Schema<br/>(dict)"]
    Resolve["resolve_schema_references()<br/>Resolve all $ref pointers"]
    Extract["Extract paths and operations"]
    
    subgraph "Per Operation"
        OpID["Extract operation_id,<br/>summary, description"]
        Params["Process parameters:<br/>path, query, header"]
        Body["Process request body<br/>properties"]
        Response["Process responses<br/>with examples"]
        Schema["Build MCP inputSchema<br/>with properties and required"]
        Tool["Create mcp.types.Tool"]
    end
    
    OpMap["Build operation_map<br/>for execution"]
    Output["Return (tools, operation_map)"]
    
    Input --> Resolve
    Resolve --> Extract
    Extract --> OpID
    OpID --> Params
    Params --> Body
    Body --> Response
    Response --> Schema
    Schema --> Tool
    Tool --> OpMap
    OpMap --> Output
```

**Sources**: [fastapi_mcp/openapi/convert.py:17-267](), [tests/test_openapi_conversion.py:13-61]()

---

### Conversion Details

The conversion process handles multiple aspects of OpenAPI operations:

#### Parameter Handling

Parameters are organized by location and merged into a single `inputSchema`:

| Parameter Location | OpenAPI Field | MCP Schema Field | Notes |
|-------------------|---------------|------------------|-------|
| Path | `parameters[].in == "path"` | `properties[name]` | Always required |
| Query | `parameters[].in == "query"` | `properties[name]` | Optional unless marked required |
| Header | `parameters[].in == "header"` | `properties[name]` | Typically optional |
| Body | `requestBody.content[].schema.properties` | `properties[name]` | Required based on schema |

**Sources**: [fastapi_mcp/openapi/convert.py:157-254]()

#### Request Body Processing

For operations with request bodies:

```mermaid
graph LR
    RB["requestBody.content"]
    CT["Select content type<br/>(first available)"]
    Schema["Extract schema"]
    Props["Extract properties"]
    Req["Extract required fields"]
    Merge["Merge into inputSchema"]
    
    RB --> CT
    CT --> Schema
    Schema --> Props
    Schema --> Req
    Props --> Merge
    Req --> Merge
```

For nested objects (like arrays of objects), the full structure is preserved in the MCP tool schema.

**Sources**: [fastapi_mcp/openapi/convert.py:176-193](), [tests/test_openapi_conversion.py:233-303]()

#### Response Documentation

Response documentation is added to the tool's `description` field:

```mermaid
graph TB
    Resp["responses object"]
    Success["Find success response<br/>(200-299)"]
    
    subgraph "When describe_all_responses = False"
        OnlySuccess["Include only<br/>success response"]
    end
    
    subgraph "When describe_all_responses = True"
        AllResp["Include all<br/>response codes"]
    end
    
    Resp --> Success
    Success --> OnlySuccess
    Success --> AllResp
    
    OnlySuccess --> Format
    AllResp --> Format
    
    Format["Format response info:<br/>- Status code<br/>- Description<br/>- Content-Type<br/>- Example/Generated"]
    
    subgraph "When describe_full_response_schema = True"
        FullSchema["Add complete<br/>JSON schema"]
    end
    
    Format --> FullSchema
    Format --> Append
    FullSchema --> Append
    
    Append["Append to<br/>tool.description"]
```

**Sources**: [fastapi_mcp/openapi/convert.py:72-155](), [tests/test_openapi_conversion.py:94-121]()

---

## Schema Processing Utilities

### `resolve_schema_references`

Recursively resolves `$ref` pointers in OpenAPI schemas.

```python
def resolve_schema_references(
    schema_part: Dict[str, Any],
    reference_schema: Dict[str, Any]
) -> Dict[str, Any]
```

**Location**: [fastapi_mcp/openapi/utils.py:19-57]()

**Parameters**:
- `schema_part`: Schema fragment being processed (may contain `$ref`)
- `reference_schema`: Complete OpenAPI schema used to resolve references

**Returns**: Schema with all `$ref` pointers replaced by their definitions

**Behavior**:

```mermaid
graph TB
    Input["Schema part<br/>(may contain $ref)"]
    Check{"Contains<br/>$ref?"}
    Parse["Parse reference path<br/>#/components/schemas/Name"]
    Lookup["Lookup in<br/>reference_schema"]
    Replace["Replace $ref with<br/>resolved definition"]
    Recurse["Recursively process<br/>nested dictionaries<br/>and lists"]
    Output["Fully resolved schema"]
    
    Input --> Check
    Check -->|Yes| Parse
    Check -->|No| Recurse
    Parse --> Lookup
    Lookup --> Replace
    Replace --> Recurse
    Recurse --> Output
```

**Example**:

```json
// Before resolution
{
  "$ref": "#/components/schemas/OrderItem"
}

// After resolution (assuming OrderItem is defined in components)
{
  "type": "object",
  "properties": {
    "product_id": {"type": "string"},
    "quantity": {"type": "integer"}
  }
}
```

**Sources**: [fastapi_mcp/openapi/utils.py:19-57]()

---

### `clean_schema_for_display`

Removes internal OpenAPI fields that are not useful for LLM consumption.

```python
def clean_schema_for_display(schema: Dict[str, Any]) -> Dict[str, Any]
```

**Location**: [fastapi_mcp/openapi/utils.py:60-100]()

**Parameters**:
- `schema`: JSON schema to clean

**Returns**: Schema with internal fields removed

**Removed Fields**:
- `allOf`, `anyOf`, `oneOf` (type composition keywords)
- `nullable` (handled differently in JSON Schema vs OpenAPI)
- `discriminator` (polymorphism metadata)
- `readOnly`, `writeOnly` (access restrictions)
- `xml`, `externalDocs` (format-specific metadata)

The function recursively processes nested `properties` and array `items` to clean the entire schema tree.

**Sources**: [fastapi_mcp/openapi/utils.py:60-100](), [tests/test_openapi_conversion.py:123-148]()

---

### `get_single_param_type_from_schema`

Extracts a single type from parameter schemas that may use union types (`anyOf`).

```python
def get_single_param_type_from_schema(param_schema: Dict[str, Any]) -> str
```

**Location**: [fastapi_mcp/openapi/utils.py:4-16]()

**Parameters**:
- `param_schema`: Parameter schema that may contain `anyOf` for union types

**Returns**: Single type string (defaults to `"string"` if no type found)

**Behavior**:

| Schema Structure | Returned Type | Notes |
|-----------------|---------------|-------|
| `{"type": "string"}` | `"string"` | Direct type |
| `{"anyOf": [{"type": "string"}, {"type": "null"}]}` | `"string"` | First non-null type |
| `{"anyOf": [{"type": "integer"}, {"type": "number"}]}` | `"integer"` | First available type |
| `{}` | `"string"` | Default fallback |

This utility is particularly useful for handling FastAPI's `Optional[Type]` parameters, which generate `anyOf` schemas with nullable unions.

**Sources**: [fastapi_mcp/openapi/utils.py:4-16](), [tests/test_openapi_conversion.py:150-151]()

---

## Example Generation Utilities

### `generate_example_from_schema`

Generates synthetic example data from JSON schemas.

```python
def generate_example_from_schema(schema: Dict[str, Any]) -> Any
```

**Location**: [fastapi_mcp/openapi/utils.py:103-164]()

**Parameters**:
- `schema`: JSON schema to generate example from

**Returns**: Example value matching the schema (or `None` if generation fails)

**Generation Rules**:

```mermaid
graph TB
    Schema["JSON Schema"]
    Type{"schema.type"}
    
    Type -->|"object"| Object["Generate object:<br/>process each property<br/>recursively"]
    Type -->|"array"| Array["Generate array:<br/>[generate_example(items)]"]
    Type -->|"string"| String["Generate string:<br/>based on format"]
    Type -->|"integer"| Integer["Return 1"]
    Type -->|"number"| Number["Return 1.0"]
    Type -->|"boolean"| Boolean["Return True"]
    Type -->|"null"| Null["Return None"]
    
    String --> Format{"format field"}
    Format -->|"date-time"| DT["2023-01-01T00:00:00Z"]
    Format -->|"date"| D["2023-01-01"]
    Format -->|"email"| E["user@example.com"]
    Format -->|"uri"| U["https://example.com"]
    Format -->|none| Default["schema.title or 'string'"]
```

**Example Usage**:

```python
schema = {
    "type": "object",
    "properties": {
        "id": {"type": "integer"},
        "name": {"type": "string"},
        "created_at": {"type": "string", "format": "date-time"},
        "tags": {"type": "array", "items": {"type": "string"}}
    }
}

example = generate_example_from_schema(schema)
# Returns:
# {
#     "id": 1,
#     "name": "string",
#     "created_at": "2023-01-01T00:00:00Z",
#     "tags": ["string"]
# }
```

**Sources**: [fastapi_mcp/openapi/utils.py:103-164](), [tests/test_openapi_conversion.py:142-158]()

---

## Integration with FastApiMCP

These utilities are called by the [`FastApiMCP`](#9.1) class during initialization:

```mermaid
graph TB
    Init["FastApiMCP.__init__()"]
    Setup["setup_server()"]
    GetSchema["get_openapi()<br/>from FastAPI"]
    Convert["convert_openapi_to_mcp_tools()"]
    Filter["_filter_tools()"]
    Register["Register with<br/>mcp.server.lowlevel.Server"]
    
    Init --> Setup
    Setup --> GetSchema
    GetSchema --> Convert
    
    subgraph "convert_openapi_to_mcp_tools()"
        Resolve["resolve_schema_references()"]
        ProcessOps["Process operations"]
        Clean["clean_schema_for_display()"]
        GenEx["generate_example_from_schema()"]
        GetType["get_single_param_type_from_schema()"]
    end
    
    Convert --> Resolve
    Resolve --> ProcessOps
    ProcessOps --> Clean
    ProcessOps --> GenEx
    ProcessOps --> GetType
    
    Convert --> Filter
    Filter --> Register
```

**Sources**: [fastapi_mcp/server.py:126-142](), [fastapi_mcp/openapi/convert.py:17-267]()

---

## Testing Utilities

The test suite demonstrates how to use these utilities directly:

```python
from fastapi_mcp.openapi.convert import convert_openapi_to_mcp_tools
from fastapi_mcp.openapi.utils import (
    clean_schema_for_display,
    generate_example_from_schema,
    get_single_param_type_from_schema,
)

# Convert an entire FastAPI app
tools, operation_map = convert_openapi_to_mcp_tools(openapi_schema)

# Clean a schema for display
cleaned = clean_schema_for_display(raw_schema)

# Generate example data
example = generate_example_from_schema(schema)

# Extract type from parameter
param_type = get_single_param_type_from_schema(param_schema)
```

**Sources**: [tests/test_openapi_conversion.py:1-425]()

---

## Error Handling

The utilities handle various edge cases:

| Scenario | Behavior |
|----------|----------|
| Missing `operationId` | Operation skipped with warning log |
| Invalid `$ref` path | Reference kept as-is (not resolved) |
| Missing type information | Defaults to `"string"` |
| Empty schema | Returns `None` for examples, empty dict for cleaning |
| Nested references | Recursively resolved until fully dereferenced |

**Sources**: [fastapi_mcp/openapi/convert.py:46-53](), [fastapi_mcp/openapi/utils.py:34-45]()

---

## Performance Considerations

- **Schema Resolution**: `resolve_schema_references()` is called once at the start of conversion to resolve all references in the entire schema. This is more efficient than resolving references on-demand.
- **Copying**: All utilities create copies of input data to avoid mutating the original schemas.
- **Recursion**: Functions use recursion for nested structures but are safe for typical API schemas (depth < 20 levels).

**Sources**: [fastapi_mcp/openapi/convert.py:35-36](), [fastapi_mcp/openapi/utils.py:31-56]()

---

# Page: Migration and Upgrade Guide

# Migration and Upgrade Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This document guides users through breaking changes and migration paths between different versions of fastapi-mcp. It covers major API changes, deprecated features, and the recommended upgrade process.

For information about current configuration options, see [Configuration](#3). For deployment patterns using the latest API, see [Deployment Patterns](#4).

---

## Version History Overview

The fastapi-mcp library has undergone significant architectural evolution to provide a more FastAPI-native, efficient, and flexible integration with the Model Context Protocol. The following timeline shows the major versions and their key characteristics:

```mermaid
timeline
    title fastapi-mcp Version Evolution
    section 0.1.x
        Code Generation Era : CLI-based tool generation : Separate generated code
    section 0.2.0
        Class-Based API : FastApiMCP class introduced : Runtime integration : Endpoint filtering added
    section 0.3.0
        ASGI Transport : Direct ASGI communication : base_url removed : OAuth support added
    section 0.4.0
        HTTP Transport : Streamable HTTP (recommended) : mount() deprecated : Stateful sessions
```

**Sources:** [CHANGELOG.md:1-174](), [pyproject.toml:7]()

---

## Breaking Changes Summary

The following table summarizes all breaking changes across versions:

| Version | Breaking Change | Impact | Migration Effort |
|---------|----------------|--------|------------------|
| 0.4.0 | `mount()` deprecated, use `mount_http()` or `mount_sse()` | High - affects all deployments | Low - simple method rename |
| 0.3.0 | `base_url` parameter removed | Medium - affects explicit URL configs | Low - remove parameter |
| 0.2.0 | Function-based API removed (`add_mcp_server`, etc.) | High - complete API change | High - full code rewrite |
| 0.2.0 | Custom tools via `@mcp.tool()` removed | Medium - affects custom tool users | Medium - alternative approaches |
| 0.1.2 | CLI code generation removed | High - complete paradigm shift | High - migration to runtime integration |

**Sources:** [CHANGELOG.md:8-103]()

---

## Migration from 0.1.x to 0.2.0

Version 0.2.0 represented a fundamental shift from a code generation tool to a runtime integration library. This was the most significant breaking change in the project's history.

### Architectural Change

```mermaid
graph LR
    subgraph "0.1.x Architecture"
        CLI["CLI Tool<br/>fastapi-mcp generate"]
        Generated["Generated MCP Server Code"]
        Deploy["Separate Deployment"]
        CLI --> Generated
        Generated --> Deploy
    end
    
    subgraph "0.2.0+ Architecture"
        FastAPIApp["FastAPI Application"]
        FastApiMCPClass["FastApiMCP Class"]
        MountMethod["mount() Method"]
        Runtime["Runtime Integration"]
        FastAPIApp --> FastApiMCPClass
        FastApiMCPClass --> MountMethod
        MountMethod --> Runtime
    end
    
    style FastApiMCPClass fill:#e1f5ff,stroke:#333,stroke-width:2px
```

**Sources:** [CHANGELOG.md:81-105](), [CHANGELOG.md:137-153]()

### Code Migration Example

**Before (0.1.x):**
```bash
# Generate MCP server code
fastapi-mcp generate app:app --output mcp_server.py

# Run generated server separately
fastapi-mcp run mcp_server.py
```

**After (0.2.0+):**
```python
from fastapi import FastAPI
from fastapi_mcp import FastApiMCP

app = FastAPI()

# Create MCP instance
mcp = FastApiMCP(app)

# Mount to app
mcp.mount()
```

### Removed Features

The following features were removed in 0.2.0:

| Removed Feature | 0.1.x Usage | 0.2.0+ Alternative |
|-----------------|-------------|-------------------|
| CLI commands | `fastapi-mcp generate/run/install` | Use `FastApiMCP` class directly |
| Code generation | Generated separate files | Runtime integration |
| `add_mcp_server()` | Function-based API | `FastApiMCP(app)` class instantiation |
| `create_mcp_server()` | Function-based API | `FastApiMCP(app)` class instantiation |
| `@mcp.tool()` decorator | Custom tool registration | Use FastAPI endpoints exclusively |

**Sources:** [CHANGELOG.md:102-105](), [CHANGELOG.md:151-153]()

### Migration Steps

1. **Remove CLI dependencies**: Uninstall any CLI-based workflows
2. **Update imports**: Change to `from fastapi_mcp import FastApiMCP`
3. **Refactor initialization**: Replace function calls with class instantiation
4. **Convert custom tools**: Move custom tool logic to FastAPI endpoints
5. **Update deployment**: Deploy as single application instead of separate services

**Sources:** [CHANGELOG.md:81-105]()

---

## Migration from 0.2.x to 0.3.0

Version 0.3.0 introduced ASGI transport by default, eliminating the need for explicit `base_url` configuration and improving performance through direct ASGI communication.

### Transport Layer Evolution

```mermaid
graph TB
    subgraph "0.2.x Transport"
        BaseURL["base_url parameter<br/>required"]
        HTTPClient["HTTP Client<br/>External requests"]
        FastAPI_Old["FastAPI App"]
        BaseURL --> HTTPClient
        HTTPClient -->|"HTTP calls"| FastAPI_Old
    end
    
    subgraph "0.3.0+ Transport"
        NoBaseURL["No base_url needed"]
        ASGITransport["ASGITransport<br/>httpx.AsyncClient"]
        FastAPI_New["FastAPI App"]
        NoBaseURL --> ASGITransport
        ASGITransport -->|"Direct ASGI calls"| FastAPI_New
    end
```

**Sources:** [CHANGELOG.md:66-79](), [README.md:44](), [README.md:93]()

### Code Migration Example

**Before (0.2.x):**
```python
from fastapi import FastAPI
from fastapi_mcp import FastApiMCP

app = FastAPI()

# base_url was required
mcp = FastApiMCP(app, base_url="http://localhost:8000")
mcp.mount()
```

**After (0.3.0+):**
```python
from fastapi import FastAPI
from fastapi_mcp import FastApiMCP

app = FastAPI()

# base_url removed - uses ASGI transport by default
mcp = FastApiMCP(app)
mcp.mount()
```

### Custom HTTP Client Configuration

If you need custom HTTP client configuration (e.g., custom base URL for separate deployment), use the `http_client` parameter:

**After (0.3.0+) with custom client:**
```python
import httpx
from fastapi import FastAPI
from fastapi_mcp import FastApiMCP

app = FastAPI()

# Custom HTTP client for separate deployment
custom_client = httpx.AsyncClient(
    base_url="https://api.example.com",
    timeout=30.0
)

mcp = FastApiMCP(app, http_client=custom_client)
mcp.mount()
```

For more details, see [HTTP Client Configuration](#3.4) and [Separate-App Deployment](#4.2).

### New Features in 0.3.0+

- **OAuth 2.1 Support**: Added `AuthConfig` and `OAuthMetadata` for MCP-compliant authentication
- **HTTP Header Forwarding**: Pass authentication headers from MCP clients to FastAPI endpoints
- **Improved Timeout Handling**: Default timeout increased from 5 to 10 seconds

**Sources:** [CHANGELOG.md:66-79](), [CHANGELOG.md:56-65]()

### Migration Checklist

- [ ] Remove `base_url` parameter from `FastApiMCP` initialization
- [ ] If using separate deployment, configure `http_client` with custom `AsyncClient`
- [ ] Test that ASGI transport works with your FastAPI dependencies
- [ ] Consider adding OAuth configuration if using authentication (see [Authentication Configuration](#3.3))

**Sources:** [CHANGELOG.md:74-75]()

---

## Migration from 0.3.x to 0.4.0

Version 0.4.0 introduced HTTP transport as the recommended approach, following the MCP specification that positions HTTP as the standard transport protocol. The `mount()` method is deprecated in favor of explicit transport methods.

### Transport Method Deprecation

```mermaid
graph TD
    subgraph "0.3.x API"
        Mount_Old["mount()<br/>(SSE transport)"]
        SSE_Old["SSE Endpoint<br/>/sse"]
        Mount_Old --> SSE_Old
    end
    
    subgraph "0.4.0+ API"
        Mount_HTTP["mount_http()<br/>(Recommended)"]
        Mount_SSE["mount_sse()<br/>(Legacy)"]
        Mount_Deprecated["mount()<br/>(⚠️ Deprecated)"]
        
        HTTP_Endpoint["HTTP Endpoint<br/>/mcp"]
        SSE_Endpoint["SSE Endpoint<br/>/sse"]
        
        Mount_HTTP --> HTTP_Endpoint
        Mount_SSE --> SSE_Endpoint
        Mount_Deprecated -.->|"Still works"| SSE_Endpoint
    end
    
    style Mount_Deprecated fill:#ffcccc,stroke:#ff0000,stroke-width:2px
    style Mount_HTTP fill:#ccffcc,stroke:#00aa00,stroke-width:2px
```

**Sources:** [CHANGELOG.md:8-20](), [README.md:78]()

### Code Migration Example

**Before (0.3.x):**
```python
from fastapi import FastAPI
from fastapi_mcp import FastApiMCP

app = FastAPI()
mcp = FastApiMCP(app)

# Old way - SSE transport
mcp.mount()
```

**After (0.4.0+) - Recommended:**
```python
from fastapi import FastAPI
from fastapi_mcp import FastApiMCP

app = FastAPI()
mcp = FastApiMCP(app)

# New way - HTTP transport (recommended)
mcp.mount_http()
```

**After (0.4.0+) - Legacy SSE:**
```python
from fastapi import FastAPI
from fastapi_mcp import FastApiMCP

app = FastAPI()
mcp = FastApiMCP(app)

# Explicit SSE transport for backward compatibility
mcp.mount_sse()
```

### Transport Comparison

| Feature | HTTP (`mount_http()`) | SSE (`mount_sse()`) |
|---------|----------------------|---------------------|
| **Status** | ✅ Recommended | 🔄 Legacy/Compatibility |
| **Protocol** | Streamable HTTP | Server-Sent Events |
| **Endpoint** | `/mcp` | `/sse` |
| **Session Management** | `StreamableHTTPSessionManager` | `MemoryObjectSendStream` |
| **MCP Spec Alignment** | Standard | Backward compatible |
| **Client Support** | Modern MCP clients, LLMs | Older MCP clients |
| **Statefulness** | ✅ Stateful sessions | ✅ Stateful sessions |

**Sources:** [CHANGELOG.md:8-20](), [README.md:81]()

### New Features in 0.4.0

Both transport methods now support **stateful session management**, allowing for:
- Persistent session state across tool calls
- Better resource management
- Session-specific context

For detailed transport information, see [HTTP Transport (Recommended)](#5.1) and [SSE Transport (Legacy)](#5.2).

### Migration Checklist

- [ ] Replace `mcp.mount()` with `mcp.mount_http()` (recommended) or `mcp.mount_sse()` (legacy)
- [ ] Update client configurations to use `/mcp` endpoint for HTTP transport
- [ ] If using SSE transport explicitly, verify `/sse` endpoint still works
- [ ] Test stateful session behavior with your application
- [ ] Plan for eventual removal of `mount()` method in future versions

**Sources:** [CHANGELOG.md:14-15]()

---

## Deprecation Timeline

```mermaid
gantt
    title Deprecation and Removal Schedule
    dateFormat YYYY-MM
    axisFormat %Y-%m
    
    section mount()
    Introduced & Working :2024-03, 2024-11
    Deprecated :milestone, 2024-11, 0d
    Still Functional :2024-11, 2025-06
    Planned Removal :milestone, 2025-06, 0d
    
    section base_url
    Introduced & Working :2024-03, 2024-09
    Removed :crit, milestone, 2024-09, 0d
    
    section Function API
    Introduced & Working :2024-03, 2024-07
    Removed :crit, milestone, 2024-07, 0d
    
    section CLI Tools
    Introduced & Working :2024-03, 2024-06
    Removed :crit, milestone, 2024-06, 0d
```

**Sources:** [CHANGELOG.md:1-174]()

### Currently Deprecated

| Feature | Deprecated In | Removal Timeline | Alternative |
|---------|--------------|------------------|-------------|
| `mount()` | 0.4.0 | Future version (TBD) | `mount_http()` or `mount_sse()` |

### Previously Removed

| Feature | Removed In | Reason |
|---------|-----------|--------|
| `base_url` parameter | 0.3.0 | ASGI transport eliminates need |
| Function-based API | 0.2.0 | Class-based API more flexible |
| CLI tools | 0.1.2 | Runtime integration replaces code generation |
| Custom `@mcp.tool()` decorator | 0.2.0 | Use FastAPI endpoints instead |

**Sources:** [CHANGELOG.md:74-75](), [CHANGELOG.md:102-105]()

---

## Forward Compatibility Guidelines

To minimize migration effort in future upgrades, follow these best practices:

### Use Explicit Transport Methods

```python
# ✅ Good - explicit and future-proof
mcp.mount_http()

# ⚠️ Avoid - deprecated
mcp.mount()
```

### Pin Dependency Versions

In `pyproject.toml` or `requirements.txt`:

```toml
# Pin to minor version for stability
dependencies = [
    "fastapi-mcp>=0.4.0,<0.5.0"
]
```

### Monitor Changelog

Check the [CHANGELOG.md]() file regularly for:
- New deprecation notices
- Breaking changes in upcoming versions
- New features and migration paths

**Sources:** [CHANGELOG.md:1-174](), [pyproject.toml:28-39]()

### Test with Upcoming Versions

Use dependency ranges to test pre-release versions:

```bash
# Install latest version including pre-releases
uv add fastapi-mcp --prerelease=allow
```

### Use Type Hints

The library provides complete type hints. Enable type checking to catch API changes early:

```bash
mypy your_code.py
```

**Sources:** [pyproject.toml:43]()

---

## Version-Specific Configuration Changes

### Authentication Configuration Evolution

```mermaid
graph LR
    subgraph "0.1.x - 0.2.x"
        NoAuth["No built-in auth"]
    end
    
    subgraph "0.3.0+"
        AuthConfig["AuthConfig class"]
        OAuth["OAuthMetadata"]
        HTTPRequestInfo["HTTPRequestInfo"]
        
        AuthConfig --> OAuth
        AuthConfig --> HTTPRequestInfo
    end
    
    subgraph "0.3.1+"
        HeaderForward["Configurable header forwarding"]
        AuthConfig --> HeaderForward
    end
```

**Version 0.3.0** introduced:
- `AuthConfig` class for OAuth 2.1 configuration
- `OAuthMetadata` for client registration
- `HTTPRequestInfo` for passing request context

**Version 0.3.1** added:
- Configurable HTTP header forwarding

**Version 0.3.6** improved:
- Configurable HTTP header forwarding with more options

For current authentication setup, see [Authentication Configuration](#3.3).

**Sources:** [CHANGELOG.md:56-65](), [CHANGELOG.md:29-35]()

### Endpoint Filtering Evolution

```mermaid
graph TB
    subgraph "0.1.x"
        NoFilter["No filtering<br/>All endpoints exposed"]
    end
    
    subgraph "0.2.0+"
        Include["include_operations<br/>include_tags"]
        Exclude["exclude_operations<br/>exclude_tags"]
    end
```

**Version 0.2.0** introduced endpoint filtering:
- `include_operations`: Whitelist by operation ID
- `exclude_operations`: Blacklist by operation ID
- `include_tags`: Whitelist by FastAPI tags
- `exclude_tags`: Blacklist by FastAPI tags

For current filtering options, see [Endpoint Filtering](#3.1).

**Sources:** [CHANGELOG.md:92-97]()

---

## Upgrade Process Recommendation

Follow this systematic approach when upgrading:

### 1. Review Changes
```bash
# Check changelog for your version range
git log v0.3.0..v0.4.0 CHANGELOG.md
```

### 2. Update Dependencies
```bash
# Using uv (recommended)
uv add fastapi-mcp@0.4.0

# Using pip
pip install --upgrade fastapi-mcp==0.4.0
```

### 3. Run Tests
```bash
# Run your test suite
pytest tests/

# Check for deprecation warnings
pytest tests/ -W default
```

### 4. Update Code
Apply changes based on version-specific migration sections above.

### 5. Verify Deployment
Test in staging environment before production deployment.

**Sources:** [README.md:53-63](), [pyproject.toml:70-73]()

---

## Getting Help

If you encounter issues during migration:

1. **Check the Changelog**: [CHANGELOG.md]() documents all changes
2. **Review Examples**: The [examples directory](https://github.com/tadata-org/fastapi_mcp/tree/main/examples) shows current patterns
3. **Join the Community**: [MCParty Slack](https://join.slack.com/t/themcparty/shared_invite/zt-30yxr1zdi-2FG~XjBA0xIgYSYuKe7~Xg)
4. **Open an Issue**: [GitHub Issues](https://github.com/tadata-org/fastapi_mcp/issues)

**Sources:** [README.md:106-108](), [pyproject.toml:58]()

---

## Summary

The fastapi-mcp library has evolved significantly:

- **0.1.x → 0.2.0**: Paradigm shift from code generation to runtime integration
- **0.2.x → 0.3.0**: Performance improvement with ASGI transport
- **0.3.x → 0.4.0**: Alignment with MCP specification via HTTP transport

Current best practices:
- Use `FastApiMCP` class-based API
- Use `mount_http()` for new deployments
- Use `mount_sse()` only for legacy client compatibility
- Leverage ASGI transport for performance
- Configure authentication via `AuthConfig`

**Sources:** [CHANGELOG.md:1-174](), [README.md:66-98]()