<!-- source: DeepWiki mcp.deepwiki.com · repo open-webui/mcpo · page 2 Architecture · fetched 2026-11-16 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mcpo/main.py](src/mcpo/main.py)
- [src/mcpo/utils/main.py](src/mcpo/utils/main.py)

</details>



This document provides a technical overview of MCPO's internal architecture, focusing on how the system transforms MCP (Model Context Protocol) servers into OpenAPI-compatible HTTP endpoints. It covers the core FastAPI application structure, dynamic endpoint generation pipeline, multi-server mounting capabilities, and communication protocol abstractions.

For details on the high-level component interaction, see [System Overview](#2.1).

## System Overview

MCPO operates as a translation proxy between MCP servers and HTTP clients. The architecture centers around a main FastAPI application that dynamically discovers MCP tools and generates corresponding HTTP endpoints, Pydantic models, and OpenAPI documentation at runtime.

### High-Level Architecture

```mermaid
graph TB
    subgraph "HTTP Clients"
        OpenAPIClients["OpenAPI Clients"]
        WebUI["Browser/Swagger UI"]
    end
    
    subgraph "MCPO Proxy Layer"
        MainApp["FastAPI Main App<br/>main.py:run()"]
        SubApps["Sub-Applications<br/>create_sub_app()"]
        DynamicEndpoints["Dynamic Endpoints<br/>create_dynamic_endpoints()"]
        AuthMiddleware["APIKeyMiddleware<br/>auth.py"]
    end
    
    subgraph "MCP Protocol Layer"
        StdioClient["stdio_client<br/>mcp.client.stdio"]
        SSEClient["sse_client<br/>mcp.client.sse"]
        StreamableClient["streamablehttp_client<br/>mcp.client.streamable_http"]
    end
    
    subgraph "MCP Servers"
        StdioServers["stdio MCP Servers"]
        SSEServers["SSE MCP Servers"]
        StreamableServers["HTTP MCP Servers"]
    end
    
    OpenAPIClients --> AuthMiddleware
    WebUI --> AuthMiddleware
    AuthMiddleware --> MainApp
    MainApp --> SubApps
    SubApps --> DynamicEndpoints
    
    DynamicEndpoints --> StdioClient
    DynamicEndpoints --> SSEClient
    DynamicEndpoints --> StreamableClient
    
    StdioClient --> StdioServers
    SSEClient --> SSEServers
    StreamableClient --> StreamableServers
```

Sources: [src/mcpo/main.py:1-188](), [src/mcpo/utils/main.py:1-42]()

## Core Application Lifecycle

The application lifecycle is managed through FastAPI's lifespan context manager, which handles both single-server and multi-server configurations. The `MCPConnectionManager` class handles the persistent state and reconnection logic for MCP sessions.

### Application Startup Flow

```mermaid
sequenceDiagram
    participant CLI as "CLI Entry"
    participant MainApp as "main_app<br/>FastAPI()"
    participant ConnMan as "MCPConnectionManager"
    participant MCPClient as "ClientSession"
    participant MCPServer as "MCP Server"
    
    CLI->>MainApp: "run() with config"
    MainApp->>MainApp: "lifespan() context"
    
    MainApp->>ConnMan: "get_session()"
    ConnMan->>MCPClient: "stdio_client() / sse_client() / streamablehttp_client()"
    ConnMan->>MCPClient: "ensure_initialized()"
    MCPClient->>MCPServer: "initialize()"
    MCPServer-->>MCPClient: "serverInfo, instructions"
    MCPClient->>MCPServer: "list_tools()"
    MCPServer-->>MCPClient: "tools[]"
    MainApp->>MainApp: "create_dynamic_endpoints()"
    
    MainApp-->>CLI: "Server ready"
```

Sources: [src/mcpo/main.py:56-123](), [src/mcpo/main.py:165-186]()

For a detailed explanation of MCPO's startup sequence and sub-application pattern, see [Server Lifecycle & Startup](#2.2).

## Dynamic Endpoint Generation

MCPO's core capability is automatically transforming MCP tool schemas into FastAPI endpoints. This process occurs during the lifespan startup phase.

### Schema to Endpoint Pipeline

```mermaid
flowchart TD
    SessionInit["session.initialize()"]
    ListTools["session.list_tools()"]
    ProcessTool["For each tool"]
    ExtractSchema["Extract inputSchema"]
    GenerateModels["get_model_fields()<br/>utils/main.py"]
    CreateHandler["get_tool_handler()<br/>utils/main.py"]
    RegisterEndpoint["app.post(/{tool_name})<br/>with handler"]
    
    SessionInit --> ListTools
    ListTools --> ProcessTool
    ProcessTool --> ExtractSchema
    ExtractSchema --> GenerateModels
    GenerateModels --> CreateHandler
    CreateHandler --> RegisterEndpoint
    
    subgraph "Model Generation"
        FormModel["create_model()<br/>Pydantic dynamic model"]
        SchemaProp["_process_schema_property()<br/>Recursive parsing"]
        ModelCache["_model_cache<br/>Prevents duplicates"]
    end
    
    GenerateModels --> FormModel
    GenerateModels --> SchemaProp
    SchemaProp --> ModelCache
```

Sources: [src/mcpo/utils/main.py:91-168](), [src/mcpo/utils/main.py:228-278]()

For more details on how MCPO automatically generates FastAPI endpoints from MCP tool schemas, see [Dynamic Endpoint Generation](#2.3).

## MCP Server Types & Transports

MCPO abstracts three different MCP communication protocols through a unified interface via the `MCPConnectionManager`.

### Protocol Client Architecture

```mermaid
graph TB
    subgraph "Protocol Abstraction Layer"
        ConnMan["MCPConnectionManager<br/>main.py"]
        ServerType["normalize_server_type()<br/>utils/main.py"]
    end
    
    subgraph "MCP Client Implementations"
        StdioContext["stdio_client<br/>(mcp.client.stdio)"]
        SSEContext["sse_client<br/>(mcp.client.sse)"]
        StreamableContext["streamablehttp_client<br/>(mcp.client.streamable_http)"]
    end
    
    subgraph "Connection Context"
        ClientSession["ClientSession<br/>(mcp.ClientSession)"]
        InitResult["initialize_result<br/>(mcp.types.InitializeResult)"]
    end
    
    ConnMan --> ServerType
    ServerType --> StdioContext
    ServerType --> SSEContext
    ServerType --> StreamableContext
    
    StdioContext --> ClientSession
    SSEContext --> ClientSession
    StreamableContext --> ClientSession
    
    ClientSession --> InitResult
```

Sources: [src/mcpo/main.py:165-186](), [src/mcpo/utils/main.py:37-41]()

For an explanation of stdio, SSE, and streamable-http server types and how MCPO communicates with each, see [MCP Server Types & Transports](#2.4).

## Authentication and Security Architecture

MCPO provides layered security through middleware and dependency injection, supporting API keys and OAuth 2.0.

- **API Key Authentication**: Implemented via `APIKeyMiddleware` and `get_verify_api_key`.
- **OAuth 2.0**: Specifically for `streamable-http` servers using `create_oauth_provider`.
- **Error Mapping**: MCP errors are mapped to standard HTTP status codes using `MCP_ERROR_TO_HTTP_STATUS`.

Sources: [src/mcpo/utils/auth.py:1-22](), [src/mcpo/utils/main.py:26-32](), [src/mcpo/utils/oauth.py:30-30]()

---

