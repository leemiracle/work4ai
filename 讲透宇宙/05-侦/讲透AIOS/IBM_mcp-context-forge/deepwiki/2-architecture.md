<!-- source: DeepWiki mcp.deepwiki.com · repo IBM/mcp-context-forge · page 2 Architecture · fetched 2026-11-16 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mcpgateway/main.py](mcpgateway/main.py)
- [mcpgateway/schemas.py](mcpgateway/schemas.py)
- [tests/unit/mcpgateway/test_main.py](tests/unit/mcpgateway/test_main.py)
- [tests/unit/mcpgateway/test_main_extended.py](tests/unit/mcpgateway/test_main_extended.py)

</details>



## Purpose and Scope

This page provides a high-level architectural overview of ContextForge, detailing internal system organization, design patterns, and how major subsystems interact across the request lifecycle. It serves as a parent overview, linking to specialized child pages for each major subsystem.

For specific implementation details, see the child pages:
- Core application initialization and middleware: [Core Application & Gateway System](#2.1)
- Business logic and entity services: [Service Layer](#2.2)
- Transport mechanisms and protocol wrappers: [Transport Layer & Protocol Translation](#2.3)
- Admin UI architecture and templates: [Admin Interface](#2.4)
- Database schema, models, and caching: [Data Layer & Caching](#2.5)
- Authentication and dual-layer authorization: [Authentication & Authorization](#2.6)
- Team isolation and visibility scoping: [Multi-Tenancy & Team Management](#2.7)
- Session state and event persistence: [Session Management & Event Service](#2.8)
- Plugin framework and built-in hooks: [Plugin System](#2.9)
- LLM provider gateway and chat service: [LLM Integration & Chat Service](#2.10)
- gRPC tool integration and REST passthrough: [gRPC & REST Passthrough Integration](#2.11)
- Data plane publisher and control plane: [Data Plane Publisher & Control Plane](#2.12)
- Input validation, policy, and guardrails: [Validation, Policy & Guardrails](#2.13)

Sources: [`mcpgateway/main.py:7-26`](), [`mcpgateway/schemas.py:1-19`]().

---

## System Overview & Layered Architecture

ContextForge implements a robust, multi-tier asynchronous architecture built on Python FastAPI and SQLAlchemy 2.0, providing unified management and proxying for Model Context Protocol (MCP) servers, A2A agents, gRPC services, and REST endpoints.

### System Architecture Diagram (Natural Language to Code Entity Space)

```mermaid
graph TB
    subgraph "Client Layer"
        MCPClient["MCP Client<br/>(Client / ClientSession)"]
        Browser["Admin UI<br/>(admin.js / Alpine.js)"]
        RESTClient["REST Client<br/>(/v1/chat/completions)"]
    end

    subgraph "Ingress & Routing Layer"
        FastAPIApp["FastAPI Application<br/>(mcpgateway/main.py)"]
        AdminRouter["Admin Router<br/>(mcpgateway/routers/admin.py)"]
        OpenApiRouter["OpenAPI Router<br/>(mcpgateway/routers/openapi_schema_router.py)"]
    end

    subgraph "Middleware & Auth Pipeline"
        ProxyHeaders["ProxyHeadersMiddleware<br/>(uvicorn/proxy_headers.py)"]
        HttpAuth["HttpAuthMiddleware<br/>(mcpgateway/middleware/http_auth_middleware.py)"]
        TokenScoping["token_scoping_middleware<br/>(mcpgateway/middleware/token_scoping.py)"]
        RBAC["PermissionChecker<br/>(mcpgateway/middleware/rbac.py)"]
    end

    subgraph "Service Layer"
        GatewaySvc["GatewayService<br/>(services/gateway_service.py)"]
        ToolSvc["ToolService<br/>(services/tool_service.py)"]
        ResourceSvc["ResourceService<br/>(services/resource_service.py)"]
        PromptSvc["PromptService<br/>(services/prompt_service.py)"]
    end

    subgraph "Data & Caching Layer"
        SessionMaker["SessionLocal<br/>(mcpgateway/db.py)"]
        SessionReg["SessionRegistry<br/>(mcpgateway/cache/session_registry.py)"]
        SQLAlchemyModels["SQLAlchemy Models<br/>(DbTool, DbGateway, DbServer)"]
        PostgresDB[("PostgreSQL / SQLite Database")]
    end

    MCPClient --> FastAPIApp
    Browser --> AdminRouter
    RESTClient --> FastAPIApp

    FastAPIApp --> AdminRouter
    FastAPIApp --> OpenApiRouter

    FastAPIApp --> ProxyHeaders
    ProxyHeaders --> HttpAuth
    HttpAuth --> TokenScoping
    TokenScoping --> RBAC

    AdminRouter --> ToolSvc
    AdminRouter --> GatewaySvc

    GatewaySvc --> SessionMaker
    ToolSvc --> SessionReg
    SessionMaker --> SQLAlchemyModels
    SQLAlchemyModels --> PostgresDB
```

Sources: [`mcpgateway/main.py:70-135`](), [`mcpgateway/db.py:34-102`]().

---

## Architectural Subsystems

### 2.1 Core Application & Gateway System
The FastAPI application entry point (`mcpgateway/main.py`) orchestrates service lifecycles, global exception handling, middleware registration, and protocol routing. It handles core MCP operations (`initialize`, `ping`, `tools/list`, `tools/call`) alongside admin routes and health checks.
For details, see [Core Application & Gateway System](#2.1).

Sources: [`mcpgateway/main.py:7-26`](), [`tests/unit/mcpgateway/test_main.py:1-45`]().

### 2.2 Service Layer
Business logic is encapsulated into dedicated service classes: `GatewayService`, `ToolService`, `ResourceService`, `PromptService`, and `ServerService`. These services coordinate upstream MCP server communication, JSON schema validation, input transformation, and registry synchronization.
For details, see [Service Layer](#2.2).

Sources: [`mcpgateway/schemas.py:1-19`](), [`tests/unit/mcpgateway/test_main_extended.py:115-121`]().

### 2.3 Transport Layer & Protocol Translation
ContextForge supports multiple transport protocols including Streamable HTTP, Server-Sent Events (SSE), WebSockets, and STDIO via the `mcpgateway.wrapper` bridge. Protocol translation bridges desktop clients and web UIs to uniform JSON-RPC backends.
For details, see [Transport Layer & Protocol Translation](#2.3).

Sources: [`mcpgateway/main.py:90-115`](), [`tests/unit/mcpgateway/test_main_extended.py:99-110`]().

### 2.4 Admin Interface
The administration UI is powered by backend HTMX routes combined with frontend Alpine.js components and modular JavaScript assets. It provides real-time entity management, log inspection, and configuration dashboards without heavy single-page application bundling.
For details, see [Admin Interface](#2.4).

Sources: [`mcpgateway/main.py:16`](), [`tests/unit/mcpgateway/test_main.py:200-208`]().

### 2.5 Data Layer & Caching
Persistence is managed via SQLAlchemy 2.0 with support for PostgreSQL and SQLite. Caching is handled through pluggable backends (Redis or in-memory) via `SessionRegistry` and `ResourceCache` to accelerate state retrieval and session resumption.
For details, see [Data Layer & Caching](#2.5).

Sources: [`mcpgateway/main.py:91`](), [`mcpgateway/db.py:34-105`]().

### 2.6 Authentication & Authorization
Security is enforced through a multi-mechanism authentication pipeline supporting JWT, API tokens, OAuth 2.0, and proxy headers. Authorization utilizes a dual-layer model combining token scoping with Role-Based Access Control (RBAC).
For details, see [Authentication & Authorization](#2.6).

Sources: [`mcpgateway/main.py:75-119`](), [`mcpgateway/auth.py:1-25`]().

### 2.7 Multi-Tenancy & Team Management
ContextForge provides team-based isolation with visibility scoping (`public`, `team`, `private`). Membership management handles personal teams, invitations, and role assignments across organizational boundaries.
For details, see [Multi-Tenancy & Team Management](#2.7).

Sources: [`mcpgateway/common/query_params.py:1-25`](), [`mcpgateway/schemas.py:120-125`]().

### 2.8 Session Management & Event Service
Session state across streaming transports is coordinated by `SessionRegistry` and backed by Redis, database storage, or in-memory stores. An event store maintains stream resumption state for reliable long-running operations.
For details, see [Session Management & Event Service](#2.8).

Sources: [`mcpgateway/main.py:91`](), [`mcpgateway/cache/session_registry.py:1-20`]().

### 2.9 Plugin System
The CPEX plugin framework enables intercepting pre- and post-invocation hook points across tools, prompts, and resources. It supports both high-performance Python native plugins and remote external MCP plugin servers.
For details, see [Plugin System](#2.9).

Sources: [`mcpgateway/main.py:50`](), [`mcpgateway/main.py:121-130`]().

### 2.10 LLM Integration & Chat Service
The LLM integration unifies multi-provider AI access behind an OpenAI-compatible proxy (`/v1/chat/completions`) and chat routers capable of calling MCP tools dynamically.
For details, see [LLM Integration & Chat Service](#2.10).

Sources: [`mcpgateway/main.py:7-26`](), [`mcpgateway/schemas.py:1-19`]().

### 2.11 gRPC & REST Passthrough Integration
gRPC support allows wrapping external gRPC microservices as virtual MCP tools through automated service reflection and protocol translation (`translate_grpc`, `grpc_service`), alongside REST passthrough with URL templating.
For details, see [gRPC & REST Passthrough Integration](#2.11).

Sources: [`mcpgateway/schemas.py:120-155`]().

### 2.12 Data Plane Publisher & Control Plane
The `dataplane_publisher` subsystem (`db_loader`, `redis_store`, `schema/models`) publishes gateway catalog state directly to the data plane, supporting decoupled scalable deployments.
For details, see [Data Plane Publisher & Control Plane](#2.12).

Sources: [`mcpgateway/main.py:7-26`]().

### 2.13 Validation, Policy & Guardrails
Input validation, tool validation policies using CEL expressions (`cel_runner`, `tool_validation_policy`), jq guards (`jq_guard`), rate limiting, and compression middleware enforce security and structural integrity across requests.
For details, see [Validation, Policy & Guardrails](#2.13).

Sources: [`mcpgateway/schemas.py:67-71`](), [`mcpgateway/common/validators.py:1-30`]().

---

### Request Lifecycle Flow Diagram (Code Space)

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant FastAPI as "FastAPIApp (main.py)"
    participant Auth as "HttpAuthMiddleware"
    participant Scoping as "token_scoping_middleware"
    participant Service as "ToolService / GatewayService"
    participant DB as "SQLAlchemy (db.py)"

    Client->>FastAPI: "HTTP Request / JSON-RPC"
    FastAPI->>Auth: "Verify JWT / API Key"
    Auth->>Scoping: "Extract User & Team Context"
    Scoping->>Service: "Invoke Tool / Fetch Resource"
    Service->>DB: "Query DbTool / DbServer"
    DB-->>Service: "SQLAlchemy Model Instance"
    Service-->>FastAPI: "Serialized JSON Response"
    FastAPI-->>Client: "MCP Protocol Response"
```

Sources: [`mcpgateway/main.py:100-120`](), [`mcpgateway/db.py:34-102`]().

---

