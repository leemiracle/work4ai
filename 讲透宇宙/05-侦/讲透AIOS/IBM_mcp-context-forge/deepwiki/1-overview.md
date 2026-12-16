<!-- source: DeepWiki mcp.deepwiki.com · repo IBM/mcp-context-forge · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DEVELOPING.md](DEVELOPING.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [docs/docs/architecture/explorer.html](docs/docs/architecture/explorer.html)
- [docs/docs/architecture/rust-mcp-runtime.md](docs/docs/architecture/rust-mcp-runtime.md)
- [docs/docs/development/release-management.md](docs/docs/development/release-management.md)
- [mcpgateway/main.py](mcpgateway/main.py)
- [mcpgateway/schemas.py](mcpgateway/schemas.py)
- [pyproject.toml](pyproject.toml)
- [tests/unit/mcpgateway/test_main.py](tests/unit/mcpgateway/test_main.py)
- [tests/unit/mcpgateway/test_main_extended.py](tests/unit/mcpgateway/test_main_extended.py)
- [uv.lock](uv.lock)

</details>



**ContextForge** is an open-source registry and API gateway that federates Model Context Protocol (MCP) servers, Agent-to-Agent (A2A) endpoints, and REST/gRPC services into a unified, observable platform. It provides centralized governance, authentication, caching, and observability for AI tool and agent integrations.

This page provides a high-level architectural overview of the system. For detailed configuration options, see [Configuration Reference](#7.2). For deployment instructions, see [Deployment](#5). For client integration guides, see [Client Integration](#6).

**Sources:** [README.md:1-89](), [mcpgateway/main.py:8-27]()

---

## System Architecture

ContextForge is a layered FastAPI application that orchestrates multiple services to provide a unified API gateway for AI tools and agents.

### Architecture Overview

```mermaid
graph TB
    subgraph "Client_Layer"
        ["MCP_Clients<br/>(Claude Desktop, Continue)"]
        ["REST_API_Clients"]
        ["Admin_UI<br/>(Browser)"]
    end
    
    subgraph "Ingress"
        ["nginx<br/>(Port 8080/8443)"]
    end
    
    subgraph "FastAPI_Application_-_mcpgateway/main.py"
        ["app:FastAPI<br/>(Port 4444)"]
        
        subgraph "Routers"
            ["admin_router"]
            ["email_auth_router"]
            ["oauth_router"]
            ["version_router"]
            ["well_known_router"]
        end
        
        subgraph "Middleware_Stack"
            ["ProxyHeadersMiddleware"]
            ["CORSMiddleware"]
            ["SecurityHeadersMiddleware"]
            ["token_scoping_middleware"]
            ["HttpAuthMiddleware"]
            ["PermissionChecker"]
        end
        
        subgraph "Transport_Handlers"
            ["/mcp_endpoint<br/>streamable_http_auth"]
            ["/sse_endpoint<br/>sse_endpoint"]
            ["/rpc_endpoint<br/>handle_rpc"]
            ["/ws_endpoint<br/>WebSocket"]
        end
    end
    
    subgraph "Service_Layer"
        ["tool_service:ToolService"]
        ["gateway_service:GatewayService"]
        ["prompt_service:PromptService"]
        ["resource_service:ResourceService"]
        ["server_service:ServerService"]
        ["a2a_service:A2AAgentService"]
        ["OAuthManager"]
        ["completion_service:CompletionService"]
    end
    
    subgraph "Data_Layer"
        ["SessionRegistry<br/>(cache_type:redis/database/memory)"]
        ["ResourceCache"]
        
        subgraph "Database"
            ["SQLAlchemy_ORM<br/>SessionLocal"]
            ["Tables:DbTool,DbGateway,<br/>DbServer,DbPrompt,<br/>DbResource,EmailUser,<br/>EmailTeam"]
        end
        
        subgraph "Cache"
            ["Redis<br/>(redis_url)"]
        end
    end
    
    subgraph "External_Services"
        ["Upstream_MCP_Servers"]
        ["OAuth/OIDC_Providers"]
        ["LLM_Providers"]
    end
    
    ["MCP_Clients"] --> ["nginx"]
    ["REST_API_Clients"] --> ["nginx"]
    ["Admin_UI"] --> ["nginx"]
    
    ["nginx"] --> ["app:FastAPI<br/>(Port 4444)"]
    
    ["app:FastAPI<br/>(Port 4444)"] --> ["ProxyHeadersMiddleware"]
    ["ProxyHeadersMiddleware"] --> ["CORSMiddleware"]
    ["CORSMiddleware"] --> ["SecurityHeadersMiddleware"]
    ["SecurityHeadersMiddleware"] --> ["token_scoping_middleware"]
    ["token_scoping_middleware"] --> ["HttpAuthMiddleware"]
    ["HttpAuthMiddleware"] --> ["PermissionChecker"]
    
    ["PermissionChecker"] --> ["admin_router"]
    ["PermissionChecker"] --> ["email_auth_router"]
    ["PermissionChecker"] --> ["oauth_router"]
    ["PermissionChecker"] --> ["/mcp_endpoint<br/>streamable_http_auth"]
    ["PermissionChecker"] --> ["/sse_endpoint<br/>sse_endpoint"]
    ["PermissionChecker"] --> ["/rpc_endpoint<br/>handle_rpc"]
    ["PermissionChecker"] --> ["/ws_endpoint<br/>WebSocket"]
    
    ["admin_router"] --> ["tool_service:ToolService"]
    ["admin_router"] --> ["gateway_service:GatewayService"]
    ["admin_router"] --> ["server_service:ServerService"]
    
    ["/mcp_endpoint<br/>streamable_http_auth"] --> ["tool_service:ToolService"]
    ["/mcp_endpoint<br/>streamable_http_auth"] --> ["prompt_service:PromptService"]
    ["/mcp_endpoint<br/>streamable_http_auth"] --> ["resource_service:ResourceService"]
    
    ["/rpc_endpoint<br/>handle_rpc"] --> ["tool_service:ToolService"]
    ["/rpc_endpoint<br/>handle_rpc"] --> ["completion_service:CompletionService"]
    
    ["/sse_endpoint<br/>sse_endpoint"] --> ["gateway_service:GatewayService"]
    
    ["tool_service:ToolService"] --> ["SQLAlchemy_ORM<br/>SessionLocal"]
    ["gateway_service:GatewayService"] --> ["SQLAlchemy_ORM<br/>SessionLocal"]
    ["server_service:ServerService"] --> ["SQLAlchemy_ORM<br/>SessionLocal"]
    
    ["SQLAlchemy_ORM<br/>SessionLocal"] --> ["Tables:DbTool,DbGateway,<br/>DbServer,DbPrompt,<br/>DbResource,EmailUser,<br/>EmailTeam"]
    
    ["tool_service:ToolService"] --> ["SessionRegistry"]
    ["gateway_service:GatewayService"] --> ["ResourceCache"]
    
    ["SessionRegistry"] --> ["Redis<br/>(redis_url)"]
    ["ResourceCache"] --> ["Redis<br/>(redis_url)"]
    
    ["gateway_service:GatewayService"] --> ["Upstream_MCP_Servers"]
    ["OAuthManager"] --> ["OAuth/OIDC_Providers"]
    ["completion_service:CompletionService"] --> ["LLM_Providers"]
```

**Key architectural layers:**

| Layer | Purpose | Key Components |
|-------|---------|----------------|
| **Ingress** | Reverse proxy, TLS termination, caching | `nginx` service in [docker-compose.yml:71-113]() |
| **Application** | FastAPI app, routing, middleware | `app: FastAPI` in [mcpgateway/main.py:49]() |
| **Transport** | MCP protocol adapters | `streamable_http_auth`, `sse_endpoint`, `handle_rpc` |
| **Service** | Business logic, orchestration | `ToolService`, `GatewayService`, `ServerService` |
| **Data** | Persistence, caching | `SQLAlchemy`, `SessionRegistry`, `Redis` |

**Sources:** [mcpgateway/main.py:10-27](), [docs/docs/architecture/explorer.html:247-262]()

---

## Core Components

### FastAPI Application

The main application is defined in `mcpgateway/main.py` as the `app` variable. It manages the application lifecycle, including startup and graceful shutdown of all services.

| Component | Type | Purpose |
|-----------|------|---------|
| `app` | `FastAPI` | Main application instance [mcpgateway/main.py:49]() |
| `admin_router` | `APIRouter` | Admin CRUD operations [mcpgateway/main.py:135]() |
| `well_known_router` | `APIRouter` | MCP protocol discovery [mcpgateway/main.py:133]() |
| `openapi_schema_router` | `APIRouter` | OpenAPI schema routes [mcpgateway/main.py:131]() |

**Sources:** [mcpgateway/main.py:8-27](), [mcpgateway/main.py:73-135]()

### Service Singletons

ContextForge uses service singletons to encapsulate business logic. These are typically initialized and accessed via the FastAPI dependency injection system or directly within routers.

| Service | Responsibility |
|---------|----------------|
| `GatewayService` | Manages upstream MCP and REST connections [DEVELOPING.md:131]() |
| `ToolService` | Handles tool registration, discovery, and execution [DEVELOPING.md:133]() |
| `PromptService` | Manages Jinja2 prompt templates and versioning [DEVELOPING.md:132]() |
| `ResourceService` | Provides URI-based access to data resources [mcpgateway/main.py:13641]() |
| `A2AAgentService` | Orchestrates Agent-to-Agent protocol interactions [DEVELOPING.md:134]() |

**Sources:** [DEVELOPING.md:130-135]()

### Transport Layer

ContextForge supports multiple MCP transport protocols to ensure compatibility with various clients:

| Transport | Implementation | Key Characteristics |
|-----------|----------------|---------------------|
| **Streamable HTTP** | `streamable_http_auth` | Resumable sessions, event replay, stateless-friendly |
| **SSE** | `sse_endpoint` | Server-Sent Events for real-time updates |
| **JSON-RPC** | `handle_rpc` | Standard JSON-RPC 2.0 over HTTP |
| **WebSocket** | `WebSocket` handler | Bidirectional streaming (when enabled) |

**Sources:** [mcpgateway/main.py:18-19](), [mcpgateway/main.py:11-18](), [DEVELOPING.md:136-139]()

---

## Database & Data Layer

### Entity Relationship Model

The system uses SQLAlchemy for ORM, supporting SQLite and PostgreSQL backends.

```mermaid
erDiagram
    "EmailUser" ||--o{ "EmailTeamMember" : "belongs_to"
    "EmailTeam" ||--o{ "EmailTeamMember" : "has"
    "EmailTeam" ||--o{ "DbGateway" : "owns"
    "EmailTeam" ||--o{ "DbTool" : "owns"
    "EmailTeam" ||--o{ "DbServer" : "owns"
    "EmailTeam" ||--o{ "DbPrompt" : "owns"
    "EmailTeam" ||--o{ "DbResource" : "owns"
    
    "EmailUser" {
        string email PK
        string password_hash
        boolean is_admin
    }
    
    "EmailTeam" {
        string team_id PK
        string name
        string visibility
    }
    
    "DbGateway" {
        string id PK
        string name
        string url
        string transport
    }
    
    "DbTool" {
        string id PK
        string name
        string integration_type
    }
    
    "DbServer" {
        string id PK
        string name
        string description
    }
```

The database uses a multi-tenant model with `team_id` isolation. Visibility levels (`public`, `team`, `private`) control cross-team access.

**Sources:** [mcpgateway/schemas.py:124](), [mcpgateway/main.py:98-104]()

---

## Deployment Architecture

### Docker Compose Stack

The default deployment orchestrates the gateway with necessary infrastructure components.

```mermaid
graph TB
    subgraph "External"
        ["Clients<br/>(Port 8080)"]
    end
    
    subgraph "docker-compose.yml"
        ["nginx_service<br/>Port 8080:80"]
        ["gateway_service<br/>Port 4444"]
        ["postgres_service<br/>Port 5432"]
        ["redis_service<br/>Port 6379"]
    end
    
    subgraph "Volumes"
        ["pgdata"]
        ["redisinsight_data"]
    end
    
    ["Clients"] --> ["nginx_service"]
    ["nginx_service"] --> ["gateway_service"]
    ["gateway_service"] --> ["postgres_service"]
    ["gateway_service"] --> ["redis_service"]
    ["postgres_service"] --> ["pgdata"]
    ["redis_service"] --> ["redisinsight_data"]
```

**Sources:** [README.md:39]()

### Kubernetes (Helm)

For production, the `mcp-stack` Helm chart provides Horizontal Pod Autoscaling (HPA) and high availability.

- **HPA:** Scales gateway replicas (2-10) based on CPU/Memory utilization [docs/docs/development/release-management.md:56]().
- **Resource Management:** Configurable requests/limits for memory and CPU [docs/docs/development/release-management.md:57]().
- **Ingress:** Built-in support for Nginx Ingress with TLS [docs/docs/development/release-management.md:58]().

**Sources:** [docs/docs/development/release-management.md:56-58]()

---

## Key Capabilities

### Configuration & Security
- **Pydantic Settings:** Centralized configuration via environment variables [pyproject.toml:102-104]().
- **SSRF Protection:** Built-in protection against Server-Side Request Forgery [mcpgateway/schemas.py:64]().
- **Authentication:** Supports JWT, API Tokens, and Basic Auth [mcpgateway/main.py:75]().
- **RBAC:** Fine-grained Role-Based Access Control [mcpgateway/main.py:115]() via `PermissionChecker`.

**Sources:** [mcpgateway/main.py:8-27](), [pyproject.toml:102-104](), [mcpgateway/schemas.py:64](), [mcpgateway/main.py:75](), [mcpgateway/main.py:115]()

### Observability
- **OpenTelemetry:** Native OTLP support for tracing and metrics [mcpgateway/main.py:120]().
- **Prometheus:** Metrics endpoint for monitoring [pyproject.toml:99-100]().
- **Structured Logging:** Centralized logging service [mcpgateway/common/models.py:94]().

**Sources:** [mcpgateway/main.py:120](), [pyproject.toml:99-100](), [mcpgateway/common/models.py:94]()

### Extensibility
- **Plugin Framework:** Hook-based system for intercepting HTTP, Prompt, and Resource operations [mcpgateway/main.py:121-129]().
- **A2A Support:** Agent-to-Agent protocol integration [README.md:74]() via `A2AAgentService`.

**Sources:** [mcpgateway/main.py:121-129](), [README.md:74]()

---

## Next Steps

- **[Quick Start](#1.1)** — Set up ContextForge locally in 5 minutes.
- **[Key Concepts](#1.2)** — Learn about the core entities like Gateways and Virtual Servers.
- **[System Architecture](#1.3)** — Deep dive into the internal service layers.
- **[Features & Capabilities](#1.4)** — Detailed catalog of all system features.

---

