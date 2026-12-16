<!-- source: DeepWiki mcp.deepwiki.com · repo tadata-org/fastapi_mcp · page 4 Deployment Patterns · fetched 2026-11-19 -->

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

