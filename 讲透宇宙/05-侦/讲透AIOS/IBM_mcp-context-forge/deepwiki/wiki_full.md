# Page: Overview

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

# Page: Quick Start

# Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Makefile](Makefile)
- [charts/mcp-stack/values.yaml](charts/mcp-stack/values.yaml)
- [docs/docs/development/developer-onboarding.md](docs/docs/development/developer-onboarding.md)
- [docs/docs/manage/configuration.md](docs/docs/manage/configuration.md)
- [docs/docs/manage/oauth-resource-configuration.md](docs/docs/manage/oauth-resource-configuration.md)
- [mcpgateway/config.py](mcpgateway/config.py)

</details>



## Purpose and Scope

This page guides users through initial setup, installation, and running ContextForge for the first time with basic configuration. It details environment bootstrapping, Pydantic-based configuration validation (`mcpgateway/config.py`), secret initialization, deployment modes, and health verification using FastAPI endpoints defined in `mcpgateway/main.py`.

Sources: [docs/docs/overview/quick_start.md:7-11](), [mcpgateway/config.py:1-47](), [mcpgateway/main.py:1-40]()

---

## Prerequisites & Installation Methods

ContextForge supports multiple deployment and execution targets ranging from local Python environments via `uv` or `pip` to containerized Docker Compose stacks and Kubernetes Helm deployments.

| Deployment Target | Minimum Requirements | Key File / Configuration | Primary Use Case |
|-------------------|----------------------|--------------------------|------------------|
| **Local Python (uv/pip)** | Python ≥3.11, `uv` / `pip` | `pyproject.toml:64-127]()` | Developer setup & debugging |
| **Docker Container** | Docker 20.10+ / Podman 4.0+ | `Containerfile:24-64]()` | Standalone containerized runtime |
| **Docker Compose** | Docker Compose v2+ | `docker-compose.yml:1-160]()` | Local multi-service testing (PostgreSQL, Redis) |
| **Kubernetes (Helm)** | Kubernetes 1.25+, Helm 3+ | `charts/mcp-stack/values.yaml:1-180]()` | Production-ready cluster deployment |

Sources: [pyproject.toml:64-127](), [Containerfile:24-64](), [docker-compose.yml:1-160](), [charts/mcp-stack/values.yaml:1-180]()

---

## Installation and Bootstrapping Data Flow

The following diagram bridges natural language deployment choices to the underlying Python modules, entrypoints, and configuration management classes within the codebase.

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace ["User Deployment Options"]
        A["Local Python Environment"] --> B["Docker Container Runtime"]
        B --> C["Docker Compose Multi-Service Stack"]
        C --> D["Kubernetes Helm Deployment"]
    end

    subgraph CodeEntitySpace ["ContextForge Code Entity Space"]
        E["mcpgateway/main.py"]
        F["mcpgateway/config.py:Settings"]
        G[".env.example / .env"]
        H["mcpgateway/scripts/init_secrets.py"]
        I["FastAPI Application Factory"]
    end

    NaturalLanguageSpace --> G
    G --> H
    H --> F
    F --> E
    E --> I

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#bbf,stroke:#333,stroke-width:2px
    style F fill:#bbf,stroke:#333,stroke-width:2px
```
*Figure 1: Mapping deployment options to configuration and entrypoint code entities.*

Sources: [mcpgateway/main.py:1-50](), [mcpgateway/config.py:178-210](), [.env.example:1-45]()

---

## Configuration & Environment Bootstrapping

ContextForge relies on a robust validation layer implemented via Pydantic `Settings` in `mcpgateway/config.py`. All required secrets (`JWT_SECRET_KEY`, `AUTH_ENCRYPTION_SECRET`) must be explicitly configured and pass entropy and length checks, or the gateway will fail fast at startup [docs/docs/manage/configuration.md:7-24](), [mcpgateway/config.py:68-71]().

### Step 1: Initialize Environment and Secrets

Copy `.env.example` to `.env` and generate strong cryptographic secrets using the built-in secret management script or `make` targets:

```bash
# Copy example configuration template
cp .env.example .env

# Generate secure secrets and patch directly into .env
make init-secrets-patch-env
```

Alternatively, invoke the python initialization script directly:

```bash
python3 -m mcpgateway.scripts.init_secrets --patch-env .env
```

Sources: [.env.example:21-44](), [Makefile:1-30]()

### Step 2: Validate Configuration Variables

The `Settings` class (`mcpgateway/config.py`) parses environment variables and enforces secure defaults. Key environment variables include:

| Variable Name | Description | Default Value | Code Definition Reference |
|---------------|-------------|---------------|---------------------------|
| `JWT_SECRET_KEY` | HMAC/JWT signing key (minimum 32 chars) | `__REPLACE_ME__...` | [mcpgateway/config.py:47-50]() |
| `AUTH_ENCRYPTION_SECRET` | Credential encryption passphrase | `__REPLACE_ME__...` | [mcpgateway/config.py:51-54]() |
| `HOST` | Bind address for the Uvicorn server | `127.0.0.1` | [mcpgateway/config.py:107-107]() |
| `PORT` | Listening port for the application | `4444` | [mcpgateway/config.py:108-108]() |
| `DATABASE_URL` | SQLAlchemy database connection string | `sqlite:///./mcp.db` | [mcpgateway/config.py:110-110]() |

Sources: [mcpgateway/config.py:104-115](), [docs/docs/manage/configuration.md:11-20]()

---

## Running ContextForge

### Local Development Mode

To run ContextForge locally with hot-reloading using Uvicorn:

```bash
# Create virtual environment and install dependencies
make venv
make install-dev

# Start the development server
make dev
```

Under the hood, `make dev` invokes Uvicorn pointing to the FastAPI app instance in `mcpgateway/main.py`.

Sources: [Makefile:100-125](), [docs/docs/development/developer-onboarding.md:34-40]()

### Production-Like Execution

To run with Gunicorn and multiple worker processes:

```bash
make serve
```

Sources: [Makefile:100-125](), [mcpgateway/main.py:1-30]()

### Containerized Execution (Docker)

Run a single container instance with SQLite storage:

```bash
docker run -d --name contextforge \
  -p 4444:4444 \
  -e JWT_SECRET_KEY=$(openssl rand -hex 32) \
  -e AUTH_ENCRYPTION_SECRET=$(openssl rand -hex 32) \
  ghcr.io/ibm/mcp-context-forge:latest
```

Sources: [docs/docs/overview/quick_start.md:118-126](), [Containerfile:24-64]()

---

## Verification & Health Check Flow

The following sequence diagram bridges natural language verification requests to the FastAPI routing layer defined in `mcpgateway/main.py`.

```mermaid
sequenceDiagram
    participant Client as "API Client / Curl"
    participant Gateway as "FastAPI App<br/>mcpgateway/main.py"
    participant Router as "Health Router<br/>mcpgateway/routers/health.py"

    Client->>Gateway: GET /health
    Gateway->>Router: Route dispatch /health
    Router-->>Gateway: 200 OK {"status": "healthy"}
    Gateway-->>Client: HTTP JSON Response
```
*Figure 2: Health check request routing through `mcpgateway/main.py` and routers.*

Sources: [mcpgateway/main.py:135-145](), [docs/docs/development/developer-onboarding.md:215-224]()

### Verification Commands

Verify the running gateway instance using `curl`:

```bash
# Check health status
curl -s http://localhost:4444/health | jq

# Check version information
curl -s http://localhost:4444/version | jq
```

Sources: [docs/docs/overview/quick_start.md:103-106](), [docs/docs/development/developer-onboarding.md:215-224]()

---

## Troubleshooting Common Issues

| Symptom | Probable Cause | Corrective Action & Code Reference |
|---------|----------------|------------------------------------|
| Gateway fails to start immediately | Missing or weak `JWT_SECRET_KEY` / `AUTH_ENCRYPTION_SECRET` | Run `make init-secrets-patch-env` to populate valid secrets [docs/docs/manage/configuration.md:7-24](). |
| `Database connection failed` | SQLite file permission or PostgreSQL unreachable | Verify `DATABASE_URL` setting in `.env` and ensure database service is running [docs/docs/manage/configuration.md:62-72](). |
| Port 4444 already in use | Another process is listening on port 4444 | Change `PORT` in `.env` or terminate conflicting process [mcpgateway/config.py:108-108](). |

Sources: [docs/docs/manage/configuration.md:7-36](), [mcpgateway/config.py:68-115]()

---

# Page: Key Concepts

# Key Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mcpgateway/common/models.py](mcpgateway/common/models.py)
- [mcpgateway/services/gateway_service.py](mcpgateway/services/gateway_service.py)
- [mcpgateway/utils/sandbox_pool.py](mcpgateway/utils/sandbox_pool.py)
- [tests/unit/mcpgateway/services/test_gateway_service.py](tests/unit/mcpgateway/services/test_gateway_service.py)
- [tests/unit/mcpgateway/services/test_gateway_service_helpers.py](tests/unit/mcpgateway/services/test_gateway_service_helpers.py)
- [tests/unit/mcpgateway/test_models.py](tests/unit/mcpgateway/test_models.py)
- [tests/unit/mcpgateway/test_schemas.py](tests/unit/mcpgateway/test_schemas.py)
- [tests/unit/mcpgateway/utils/test_verify_credentials_uuid.py](tests/unit/mcpgateway/utils/test_verify_credentials_uuid.py)

</details>



This page explains the fundamental concepts and terminology used throughout ContextForge. Understanding these concepts is essential for working with the system effectively, whether you're deploying it, developing against its API, or integrating clients.

For hands-on deployment instructions, see [Quick Start](#1.1). For detailed architectural patterns and component interactions, see [System Architecture](#1.3). For a comprehensive feature list, see [Features & Capabilities](#1.4).

---

## Purpose and Scope

ContextForge functions as an enterprise-grade MCP (Model Context Protocol), A2A (Agent-to-Agent), and REST/gRPC API gateway and registry. This document establishes the technical taxonomy of the platform, detailing the underlying SQLAlchemy ORM models, FastAPI service layers, routing mechanisms, and access control subsystems that implement these abstractions.

Sources: [AGENTS.md:14-17](), [mcpgateway/services/resource_service.py:6-20]()

---

## Core Entities and Their Relationships

ContextForge organizes capabilities into primary entity types that work together to provide a unified MCP API surface for AI clients. Each entity type is represented by a SQLAlchemy model in `mcpgateway/db.py`.

### Entity Relationship Model with Code Entities

```mermaid
graph TB
    subgraph "Database Models (mcpgateway/db.py)"
        DbGateway["DbGateway<br/>table: gateways<br/>url: str"]
        DbServer["DbServer<br/>table: servers<br/>catalog_grouping"]
        DbTool["DbTool<br/>table: tools<br/>integration_type: MCP|REST|gRPC|A2A"]
        DbResource["DbResource<br/>table: resources<br/>uri: str (unique)"]
        DbPrompt["DbPrompt<br/>table: prompts<br/>template: str"]
        DbA2AAgent["DbA2AAgent<br/>table: a2a_agents"]
    end
    
    subgraph "Association Tables (Many-to-Many)"
        ServerToolAssoc["server_tool_association<br/>ForeignKey: server_id, tool_id"]
        ServerResourceAssoc["server_resource_association<br/>ForeignKey: server_id, resource_id"]
        ServerPromptAssoc["server_prompt_association<br/>ForeignKey: server_id, prompt_id"]
    end
    
    subgraph "Multi-Tenancy Fields"
        VisibilityFields["team_id: Optional[str]<br/>owner_email: str<br/>visibility: Literal['public','team','private']"]
    end
    
    DbGateway -->|"Column: gateway_id<br/>1:N"| DbTool
    DbGateway -->|"Column: gateway_id<br/>1:N"| DbResource
    DbGateway -->|"Column: gateway_id<br/>1:N"| DbPrompt
    
    DbTool -->|"relationship()<br/>M:N"| ServerToolAssoc
    ServerToolAssoc -->|"back_populates"| DbServer
    
    DbResource -->|"relationship()<br/>M:N"| ServerResourceAssoc
    ServerResourceAssoc -->|"back_populates"| DbServer
    
    DbPrompt -->|"relationship()<br/>M:N"| ServerPromptAssoc
    ServerPromptAssoc -->|"back_populates"| DbServer
    
    DbTool -.->|"Column"| VisibilityFields
    DbResource -.->|"Column"| VisibilityFields
    DbPrompt -.->|"Column"| VisibilityFields
    DbServer -.->|"Column"| VisibilityFields
    DbGateway -.->|"Column"| VisibilityFields
    DbA2AAgent -.->|"Column"| VisibilityFields
```

Sources: [mcpgateway/db.py:1-50](), [mcpgateway/services/server_service.py:60-98]()

### Tools

**Tools** are executable functions exposed through the MCP protocol. The `DbTool` class stores tool metadata, and `ToolService` handles invocation, schema validation, and dispatching across multiple integration backends (`MCP`, `REST`, `gRPC`, `A2A`). Tool names are subject to collision checks based on visibility and team context [mcpgateway/services/gateway_service.py:10319](), [tests/unit/mcpgateway/services/test_gateway_service.py:103-176]().

**Core Tool Attributes and Validation:**

| Field | Type | Purpose | Code Reference |
|-------|------|---------|----------------|
| `name` | `String(255)` | Unique tool identifier | [tests/unit/mcpgateway/services/test_server_service.py:44-46]() |
| `integration_type` | `String(50)` | `MCP`, `REST`, `gRPC`, or `A2A` | [mcpgateway/services/server_service.py:65-65]() |
| `input_schema` | `JSON` | JSON Schema for execution parameters | [tests/unit/mcpgateway/services/test_prompt_service.py:112-112]() |
| `gateway_id` | `String(255)` | Foreign key reference to Gateway | [mcpgateway/services/resource_service.py:91-92]() |

Sources: [mcpgateway/services/server_service.py:60-98](), [tests/unit/mcpgateway/services/test_server_service.py:43-51](), [mcpgateway/services/gateway_service.py:10319](), [tests/unit/mcpgateway/services/test_gateway_service.py:103-176]()

### Resources

**Resources** are data sources or content providers accessible via URIs. The `DbResource` class in `mcpgateway/db.py` stores resource metadata, while `ResourceService` (`mcpgateway/services/resource_service.py`) handles URI template matching, subscriptions, and content retrieval.

**Core Resource Attributes:**
- `uri`: Unique resource identifier (`String(2048)`) [tests/unit/mcpgateway/services/test_resource_service.py:91-91]()
- `mime_type`: Content type descriptor (`String(128)`) [tests/unit/mcpgateway/services/test_resource_service.py:95-95]()
- `uri_template`: Pattern matching string for dynamic URI resolution [tests/unit/mcpgateway/services/test_resource_service.py:136-136]()

Sources: [mcpgateway/services/resource_service.py:6-20](), [tests/unit/mcpgateway/services/test_resource_service.py:90-137]()

### Prompts

**Prompts** are template systems that render structured messages for LLM consumption. Managed by `PromptService` (`mcpgateway/services/prompt_service.py`), they provide:
- **Jinja2 Sandboxing**: Uses `SandboxedEnvironment` to prevent Server-Side Template Injection (SSTI) and restrict access to Python internals (`__class__`, `__mro__`, etc.) [mcpgateway/services/prompt_service.py:85-107]().
- **Argument Validation**: Schema-driven validation of template arguments [tests/unit/mcpgateway/services/test_prompt_service.py:112-112]().

Sources: [mcpgateway/services/prompt_service.py:6-14](), [mcpgateway/services/prompt_service.py:85-121]()

### Virtual Servers and Gateways

**Virtual Servers** (`DbServer`) are logical groupings in the catalog that bind tools, resources, and prompts via many-to-many association tables (`server_tool_association`, `server_resource_association`, `server_prompt_association`) [mcpgateway/services/server_service.py:60-98](). **Gateways** (`DbGateway`) represent external or downstream federation endpoints that aggregate multiple tools and resources under a unified namespace. The `GatewayService` (`mcpgateway/services/gateway_service.py`) manages gateway discovery, registration, capability aggregation, and health monitoring [mcpgateway/services/gateway_service.py:7-13]().

Sources: [mcpgateway/services/server_service.py:60-98](), [tests/unit/mcpgateway/services/test_server_service.py:76-118](), [mcpgateway/services/gateway_service.py:7-13]()

---

## MCP Protocol Fundamentals & Transport Layer

The **Model Context Protocol (MCP)** is a JSON-RPC 2.0 based protocol for AI-model context exchange. ContextForge implements the complete MCP specification across multiple transport bindings. Core MCP types are defined in `mcpgateway/common/models.py`, including `Role`, `LogLevel`, `TextContent`, `ImageContent`, and `Tool` definitions [mcpgateway/common/models.py:6-16]().

### Transport Protocol Implementations

```mermaid
graph TB
    subgraph "Client Types"
        WebClient["WebBrowserClient"]
        DesktopClient["ClaudeDesktopClient"]
    end
    
    subgraph "Transport Implementations"
        SSE["SSEEndpoint<br/>(mcpgateway/transports/)"]
        StreamableHTTP["StreamableHTTPEndpoint<br/>(mcpgateway/transports/)"]
        StdIO["StdioWrapper<br/>(mcpgateway.wrapper)"]
        WS["WebSocketEndpoint<br/>(Optional)"]
    end
    
    WebClient --> SSE
    DesktopClient --> StdIO
    
    SSE -->|"Upstream Proxy"| Backend["Upstream MCP Servers / REST APIs"]
    StdIO -->|"Upstream Proxy"| Backend
```

Sources: [AGENTS.md:28-29](), [mcpgateway/services/resource_service.py:79-80](), [mcpgateway/common/models.py:6-16]()

---

## Federation and Multi-Tenancy Security Model

ContextForge implements a **two-layer security model** combining token-based data scoping with Role-Based Access Control (RBAC). User identity can be resolved via email or UUID, with specific handling for UUID-based subjects in API tokens [tests/unit/mcpgateway/utils/test_verify_credentials_uuid.py:23-145]().

### Security Architecture and Identity Flow

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserReq["UserRequest"]
        TokenScope["TokenScopingLayer1"]
        RBACCheck["RBACLayer2"]
        Execution["ExecuteOperation"]
    end

    subgraph "Code Entity Space"
        DecodeAuth["decode_auth()<br/>mcpgateway/utils/services_auth.py"]
        NormalizeTeams["normalize_token_teams()<br/>mcpgateway/utils/subject_token.py"]
        ResolveTeams["resolve_session_teams()<br/>mcpgateway/services/upstream_session_registry.py"]
        VerifyCredentials["verify_credentials()<br/>mcpgateway/utils/verify_credentials.py"]
        ValidateTeam["_validate_server_team_assignment()<br/>mcpgateway/services/server_service.py"]
        DbQuery["db.query(DbServer)<br/>mcpgateway/db.py"]
    end

    UserReq --> DecodeAuth
    DecodeAuth --> VerifyCredentials
    VerifyCredentials --> NormalizeTeams
    NormalizeTeams --> TokenScope
    ResolveTeams --> TokenScope
    TokenScope --> ValidateTeam
    ValidateTeam --> RBACCheck
    RBACCheck --> DbQuery
    DbQuery --> Execution
```

Sources: [AGENTS.md:116-140](), [mcpgateway/services/server_service.py:136-169](), [mcpgateway/utils/services_auth.py:88-88](), [tests/unit/mcpgateway/utils/test_verify_credentials_uuid.py:23-145]()

### Visibility Tiers

All entities support three visibility scopes:
1. **Public** (`public`): Globally accessible across platform tenants [tests/unit/mcpgateway/services/test_server_service.py:93-93]().
2. **Team** (`team`): Restricted to members of a specific `team_id` [tests/unit/mcpgateway/services/test_server_service.py:91-92]().
3. **Private** (`private`): Restricted exclusively to the `owner_email` and system administrators [tests/unit/mcpgateway/services/test_server_service.py:90-90]().

Sources: [docs/docs/manage/rbac.md:11-14](), [tests/unit/mcpgateway/services/test_server_service.py:90-93]()

---

## Plugin System (CPEX) and A2A Integration

ContextForge integrates with the external **CPEX** plugin framework to intercept execution requests at defined hook points [mcpgateway/services/resource_service.py:101-105](). Untrusted computations, such as those performed by plugins or policy engines, are executed within a `SandboxPool` to prevent freezing the gateway worker and to enforce wall-clock limits [mcpgateway/utils/sandbox_pool.py:6-16]().

### Hook Points
- `ToolPreInvokePayload` / `ToolPostInvokePayload` [mcpgateway/services/resource_service.py:101-105]()
- `ResourcePreFetchPayload` / `ResourcePostFetchPayload` [mcpgateway/services/resource_service.py:101-105]()
- `PromptPrehookPayload` / `PromptPosthookPayload` [mcpgateway/services/prompt_service.py:26-26]()

### A2A (Agent-to-Agent) Integration
External AI agents are managed via `A2AAgentService` (`mcpgateway/services/a2a_service.py`), supporting UAID endpoint domain validation (`UAID_ALLOWED_DOMAINS`), secure HTTP pinning, and protocol translation into MCP-compatible execution flows [mcpgateway/services/a2a_service.py:97-128]().

Sources: [mcpgateway/services/resource_service.py:98-106](), [mcpgateway/services/a2a_service.py:97-128](), [mcpgateway/utils/sandbox_pool.py:6-16]()

---

# Page: System Architecture

# System Architecture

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
- [tests/unit/mcpgateway/test_main.py](tests/unit/mcpgateway/test_main.py)
- [tests/unit/mcpgateway/test_main_extended.py](tests/unit/mcpgateway/test_main_extended.py)

</details>



## Purpose and Scope

This document provides a comprehensive architectural overview of ContextForge, describing its layered design, core components, and how they interact to implement Model Context Protocol (MCP) handling, API gateway functionality, data persistence, and administrative capabilities. This page focuses on the high-level structure, subsystem organization, and request lifecycles.

For detailed implementation of specific subsystems, refer to:
- Core application structure and middleware: `[mcpgateway/main.py:8-27]()`
- Transport protocols and session management: `[mcpgateway/transports/streamablehttp_transport.py:6-30]()`
- Authentication and authorization details: `[mcpgateway/auth.py:1-75]()`
- Database schema and persistence models: `[mcpgateway/db.py:65-110]()`

Sources: `[mcpgateway/main.py:8-27]()`, `[mcpgateway/transports/streamablehttp_transport.py:6-30]()`, `[mcpgateway/db.py:65-110]()`

---

## Architectural Overview

ContextForge follows a **layered architecture** pattern with strict separation of concerns. The system is organized into four primary processing tiers that route incoming requests from external clients through protocol translation, security validation, business logic services, and persistence backends.

Title: "ContextForge System Layer Architecture"
```mermaid
graph TB
    subgraph "External_Clients"
        MCPClients["MCPClients<br/>(Claude Desktop, Continue, mcp-cli)"]
        WebBrowsers["WebBrowsers<br/>(Admin UI HTMX/Alpine)"]
        RestClients["RestClients<br/>(REST/gRPC Clients)"]
    end
    
    subgraph "Ingress_Reverse_Proxy"
        NginxProxy["Nginx<br/>(Port 8080/8443)"]
    end
    
    subgraph "Application_Layer"
        FastAPIApp["mcpgateway.main.app<br/>FastAPI() instance"]
        
        subgraph "Transport_Layer"
            StreamableHTTPTransport["mcpgateway.transports.streamablehttp_transport<br/>SessionManagerWrapper"]
            SSETransportModule["mcpgateway.transports.sse_transport<br/>SSETransport"]
            WrapperBridge["mcpgateway.main.MCPRuntimeHeaderTransportWrapper<br/>STDIO Bridge"]
        end
        
        subgraph "Middleware_Stack"
            CorrelationIDMiddleware["mcpgateway.middleware.correlation_id<br/>CorrelationIDMiddleware"]
            HttpAuthMiddleware["mcpgateway.middleware.http_auth_middleware<br/>HttpAuthMiddleware"]
            TokenScopingMiddleware["mcpgateway.middleware.token_scoping<br/>token_scoping_middleware"]
            RBACMiddleware["mcpgateway.middleware.rbac<br/>require_permission"]
            ValidationMiddleware["mcpgateway.middleware.validation_middleware<br/>ValidationMiddleware"]
        end
        
        subgraph "Router_Layer"
            AdminRouter["mcpgateway.routers.admin<br/>admin_router"]
            WellKnownRouter["mcpgateway.routers.well_known<br/>router"]
        end
    end
    
    subgraph "Service_Layer"
        GatewayService["mcpgateway.services.gateway_service<br/>GatewayService"]
        ToolService["mcpgateway.services.tool_service<br/>ToolService"]
        ResourceService["mcpgateway.services.resource_service<br/>ResourceService"]
        PromptService["mcpgateway.services.prompt_service<br/>PromptService"]
        ServerService["mcpgateway.services.server_service<br/>ServerService"]
    end
    
    subgraph "Data_Layer"
        DbModels["mcpgateway.db<br/>DbGateway, DbTool, DbResource, DbPrompt"]
        SessionLocal["mcpgateway.db<br/>SessionLocal"]
        CacheLayer["mcpgateway.cache<br/>ResourceCache, SessionRegistry"]
    end
    
    subgraph "Persistence"
        PostgreSQLBackend["PostgreSQL / SQLite<br/>DATABASE_URL"]
        RedisBackend["Redis Cluster<br/>REDIS_URL"]
    end
    
    MCPClients --> NginxProxy
    WebBrowsers --> NginxProxy
    
    NginxProxy --> FastAPIApp
    
    FastAPIApp --> StreamableHTTPTransport
    FastAPIApp --> SSETransportModule
    
    FastAPIApp --> CorrelationIDMiddleware
    CorrelationIDMiddleware --> HttpAuthMiddleware
    HttpAuthMiddleware --> TokenScopingMiddleware
    TokenScopingMiddleware --> RBACMiddleware
    RBACMiddleware --> ValidationMiddleware
    
    FastAPIApp --> AdminRouter
    FastAPIApp --> WellKnownRouter
    
    AdminRouter --> GatewayService
    AdminRouter --> ToolService
    
    ToolService --> DbModels
    GatewayService --> DbModels
    
    DbModels --> SessionLocal
    SessionLocal --> PostgreSQLBackend
    CacheLayer --> RedisBackend
```

Sources: `[mcpgateway/main.py:8-27]()`, `[mcpgateway/transports/streamablehttp_transport.py:6-30]()`, `[mcpgateway/db.py:65-110]()`

---

## Core Layers and Code Entity Mapping

### Transport Layer

The transport layer manages protocol translation, session lifecycles, and connections for standard Model Context Protocol transports (Streamable HTTP, Server-Sent Events, and WebSockets).

Title: "Transport and Session Architecture Map"
```mermaid
graph TB
    subgraph "Transport_Bridge_Space"
        StreamableHTTPTransportCode["mcpgateway.transports.streamablehttp_transport<br/>StreamableHTTPTransport"]
        SessionManagerWrapperCode["mcpgateway.transports.streamablehttp_transport<br/>SessionManagerWrapper"]
        StreamableAuthCode["mcpgateway.transports.streamablehttp_transport<br/>streamable_http_auth"]
    end
    
    subgraph "State_Management_Space"
        SessionRegistryCode["mcpgateway.cache<br/>SessionRegistry"]
        ResourceCacheCode["mcpgateway.cache<br/>ResourceCache"]
        InMemoryEventStoreCode["mcpgateway.transports.streamablehttp_transport<br/>InMemoryEventStore"]
    end
    
    StreamableHTTPTransportCode --> SessionManagerWrapperCode
    StreamableHTTPTransportCode --> StreamableAuthCode
    
    SessionManagerWrapperCode --> SessionRegistryCode
    SessionRegistryCode --> ResourceCacheCode
    SessionManagerWrapperCode --> InMemoryEventStoreCode
```

**Key Transport Components:**

| Component | File / Symbol | Purpose |
|-----------|---------------|---------|
| `SessionManagerWrapper` | `[mcpgateway/transports/streamablehttp_transport.py:10-30]()` | Manages stateful/stateless execution loops for Streamable HTTP sessions |
| `SessionRegistry` | `[mcpgateway/cache/__init__.py:87-87]()` | Pluggable backend for session persistence across Redis, database, or memory |
| `ResourceCache` | `[mcpgateway/cache/__init__.py:87-87]()` | Caches resource content to optimize tool execution and payload throughput |
| `InMemoryEventStore` | `[mcpgateway/transports/streamablehttp_transport.py:14-28]()` | Maintains event streams and replay history for active sessions |

Sources: `[mcpgateway/main.py:71-112]()`, `[mcpgateway/transports/streamablehttp_transport.py:6-30]()`

---

### Service Layer

The service layer implements domain business logic for federating servers, registering tools, managing prompts, and orchestrating upstream calls.

Title: "Service Layer Component Mapping"
```mermaid
graph LR
    subgraph "Service_Space"
        GatewayServiceSymbol["mcpgateway.services.gateway_service<br/>GatewayService"]
        ToolServiceSymbol["mcpgateway.services.tool_service<br/>ToolService"]
        ResourceServiceSymbol["mcpgateway.services.resource_service<br/>ResourceService"]
        PromptServiceSymbol["mcpgateway.services.prompt_service<br/>PromptService"]
        ServerServiceSymbol["mcpgateway.services.server_service<br/>ServerService"]
    end
    
    subgraph "Data_Models"
        DbGatewayModel["mcpgateway.db<br/>Gateway"]
        DbToolModel["mcpgateway.db<br/>Tool"]
        DbResourceModel["mcpgateway.db<br/>Resource"]
        DbPromptModel["mcpgateway.db<br/>Prompt"]
    end
    
    GatewayServiceSymbol --> DbGatewayModel
    ToolServiceSymbol --> DbToolModel
    ResourceServiceSymbol --> DbResourceModel
    PromptServiceSymbol --> DbPromptModel
```

**Key Service Classes:**

| Service Class | File Path | Purpose |
|---------------|-----------|---------|
| `GatewayService` | `[mcpgateway/services/gateway_service.py:8-15]()` | Handles federation of external MCP endpoints and health monitoring |
| `ToolService` | `[mcpgateway/services/tool_service.py:7-15]()` | Manages tool registration, input schema validation, and execution dispatch |
| `ResourceService` | `[mcpgateway/services/resource_service.py:10-20]()` | Manages URI-based resources, content transformations, and subscriptions |
| `PromptService` | `[mcpgateway/services/prompt_service.py:10-20]()` | Handles Jinja2 template rendering, argument validation, and prompt versioning |
| `A2AAgentService` | `[mcpgateway/services/a2a_service.py:151-151]()` | Manages Agent-to-Agent protocol communication and discovery |

Sources: `[mcpgateway/main.py:162-171]()`, `[mcpgateway/services/gateway_service.py:8-15]()`, `[mcpgateway/services/tool_service.py:7-15]()`

---

### Data Layer

The data layer utilizes SQLAlchemy ORM with support for asynchronous execution, connection pooling, and multi-backend persistence (SQLite and PostgreSQL).

Title: "Entity Persistence Relationship Map"
```mermaid
graph LR
    DbTool["mcpgateway.db.Tool"] -- "belongs to" --> DbGateway["mcpgateway.db.Gateway"]
    DbResource["mcpgateway.db.Resource"] -- "belongs to" --> DbGateway
    DbPrompt["mcpgateway.db.Prompt"] -- "belongs to" --> DbGateway
    DbServer["mcpgateway.db.Server"] -- "virtualizes" --> DbTool
```

**Key Data Layer Symbols:**
- `SessionLocal`: SQLAlchemy session factory defined in `[mcpgateway/db.py:41-41]()`.
- `refresh_slugs_on_startup`: Schema maintenance utility in `[mcpgateway/db.py:49-49]()`.
- `DbGateway`, `DbTool`, `DbResource`, `DbPrompt`: Core SQLAlchemy models representing federated MCP entities `[mcpgateway/db.py:65-110]()`.

Sources: `[mcpgateway/db.py:7-14]()`, `[mcpgateway/db.py:65-104]()`, `[mcpgateway/config.py:15-15]()`

---

## Request Flow

ContextForge processes incoming API and protocol requests through a sequential middleware pipeline before execution by protocol routers or service handlers.

Title: "Middleware Pipeline Sequence"
```mermaid
sequenceDiagram
    participant Client as "ExternalClient"
    participant FastAPI as "FastAPIApp"
    participant CorrID as "CorrelationIDMiddleware"
    participant Auth as "HttpAuthMiddleware"
    participant Scope as "TokenScopingMiddleware"
    participant RBAC as "RBACMiddleware"
    participant Handler as "RouteHandler"

    Client->>FastAPI: HTTP Request / JSON-RPC
    FastAPI->>CorrID: Generate X-Correlation-ID
    CorrID->>Auth: Validate JWT / API Token
    Auth->>Scope: Enforce Token Scopes & Ownership
    Scope->>RBAC: Evaluate Role Permissions
    RBAC->>Handler: Dispatch to Service / Endpoint
    Handler-->>Client: Return Response / SSE Stream
```

**Key Middleware Components:**
- `CorrelationIDMiddleware`: Injects correlation IDs for distributed tracing `[mcpgateway/middleware/correlation_id.py:102-102]()`.
- `HttpAuthMiddleware`: Handles authentication headers and pre-request hooks `[mcpgateway/middleware/http_auth_middleware.py:104-104]()`.
- `token_scoping_middleware`: Restricts access based on token claims `[mcpgateway/middleware/token_scoping.py:110-110]()`.
- `require_permission`: Enforces role-based access control at the route level `[mcpgateway/middleware/rbac.py:107-107]()`.

Sources: `[mcpgateway/main.py:102-111]()`, `[mcpgateway/middleware/http_auth_middleware.py]()`, `[mcpgateway/middleware/token_scoping.py]()`

---

## Infrastructure and Deployment

ContextForge is designed for containerized cloud-native deployments, supporting sidecar topologies and multi-worker execution.

**Infrastructure Components:**
- **Nginx Reverse Proxy**: Handles SSL termination, load balancing, and request header management.
- **FastAPI Core Application**: Runs via Uvicorn with proxy headers enabled `[mcpgateway/main.py:70-70]()`.
- **PostgreSQL / SQLite**: Persistent database storage accessed via SQLAlchemy `[mcpgateway/db.py:123-138]()`.
- **Redis Cluster**: Distributed caching backend and event store for horizontal scalability `[mcpgateway/transports/redis_event_store.py]()`.

Sources: `[mcpgateway/config.py:185-210]()`, `[mcpgateway/db.py:142-162]()`, `[mcpgateway/services/gateway_service.py:72-78]()`

---

# Page: Features & Capabilities

# Features & Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.secrets.baseline](.secrets.baseline)
- [CHANGELOG.md](CHANGELOG.md)
- [charts/mcp-stack/README.md](charts/mcp-stack/README.md)
- [charts/mcp-stack/values.schema.json](charts/mcp-stack/values.schema.json)
- [docs/docs/best-practices/input-validation.md](docs/docs/best-practices/input-validation.md)
- [docs/docs/manage/rbac.md](docs/docs/manage/rbac.md)

</details>



This page catalogs the major features and capabilities of ContextForge, detailing their implementation, internal data flows, key classes, and operational characteristics. It serves as a comprehensive reference for architects and engineers integrating or extending the gateway.

For high-level architectural summaries, see [System Architecture](index.md); for deployment configurations, see [Configuration Management](../manage/configuration.md).

---

## 1. Dynamic Client Registration & OAuth Flows

ContextForge implements an enterprise-grade OAuth 2.0 framework supporting Dynamic Client Registration (DCR) per [RFC 7591](https://www.rfc-editor.org/rfc/rfc7591) and metadata discovery per [RFC 8414](https://www.rfc-editor.org/rfc/rfc8414).

### OAuth & DCR Architecture

- **OAuth Manager**: Handled by `OAuthManager` [docs/docs/architecture/security-features.md:18-18](), managing token lifecycles, scopes, and exchanges.
- **Dynamic Client Registration**: Clients can programmatically register themselves via the DCR endpoint, receiving client credentials used for subsequent token exchanges.
- **Per-Server OAuth Enforcement**: Virtual servers configured with `oauth_enabled=True` enforce authentication even when global permissive modes are active [docs/docs/architecture/security-features.md:18-18](). Unauthenticated requests receive an HTTP 401 with an RFC 9728 `WWW-Authenticate` challenge header [docs/docs/architecture/security-features.md:18-18]().
- **Token Exchange Delegation**: A `token-exchange` gateway can send an RFC 8693 `actor_token` with each exchange, configurable via `oauth_config.actor_token_source` and `oauth_config.actor` [CHANGELOG.md:12-14](). This enables delegation instead of impersonation.

```mermaid
sequenceDiagram
    participant Client as "OAuth Client"
    participant DCR as "DcrService / Register Endpoint"
    participant DB as "Database (OAuthToken / Client)"
    participant Mgr as "OAuthManager"

    Client->>DCR: "POST /oauth/register (Metadata)"
    DCR->>DB: "Store Client Credentials & Metadata"
    DB-->>DCR: "Client ID & Secret Issued"
    DCR-->>Client: "201 Created (Client Credentials)"

    Client->>Mgr: "POST /oauth/token (Authorization Code / PKCE)"
    Mgr->>DB: "Validate Grant & Scope"
    DB-->>Mgr: "Grant Valid"
    Mgr-->>Client: "Issue JWT Access & Refresh Tokens"
```
Sources: `docs/docs/architecture/security-features.md:18-18`, `docs/docs/overview/index.md:88-88`, `CHANGELOG.md:12-14`

---

## 2. Role-Based Access Control (RBAC) & Authentication

ContextForge combines multi-layer authentication with fine-grained access control, supporting JWT bearer tokens, email/password identities, and per-token revocation.

### Authentication Mechanics
- **JWT Tokens with JTI Claims**: Every issued token contains a unique `jti` claim [docs/docs/architecture/security-features.md:27-29]() used for individual token revocation via the `TokenRevocation` table [docs/docs/architecture/security-features.md:25-31]().
- **Authentication Caching**: Auth context is cached using `{email}:{jti}` keys [docs/docs/architecture/security-features.md:32-33]() to optimize validation performance.
- **Argon2id Hashing**: Local user accounts are secured using Argon2id with configurable time, memory, and parallelism cost parameters [docs/docs/architecture/security-features.md:80-80]().
- **Authentication Methods**: Supports JWT Token (primary), Plugin Auth (highest priority via `HTTP_AUTH_RESOLVE_USER` hook), API Token (fallback), Proxy Header, and Anonymous access (development only) [docs/docs/manage/rbac.md:35-42]().

### Dual-Layer Authorization
Authorization is enforced across two distinct boundaries:
1. **Token Scoping**: Restricts API tokens to specific servers, permission lists, IP CIDRs, or usage quotas via `TokenScope` [docs/docs/architecture/security-features.md:88-88]().
2. **RBAC Middleware**: Intercepts requests to enforce role assignments across global, team, and personal scopes [docs/docs/overview/index.md:29]().
- **Built-in Roles**: Includes `platform_admin`, `team_admin`, `developer`, `viewer`, and `platform_viewer` with defined permissions and scopes [docs/docs/manage/rbac.md:63-69]().
- **Default Role Assignment**: New users automatically receive `platform_admin` (global) and `team_admin` (personal team) if admin, or `platform_viewer` (global) and `team_admin` (personal team) if non-admin [docs/docs/manage/rbac.md:84-100]().

```mermaid
graph TD
    subgraph "Incoming Request"
        Req["HTTP Request with Bearer Token"]
    end

    subgraph "Auth & Token Layer"
        Verify["Verify JWT Signature & Expiry"]
        JTI["Check JTI against TokenRevocation Table"]
        Cache["Lookup Auth Cache ({email}:{jti})"]
    end

    subgraph "Authorization Layer"
        Scope["Evaluate TokenScope Constraints"]
        RBAC["Enforce RBAC Permissions"]
    end

    subgraph "Target Handler"
        Handler["Route to Service / Endpoint"]
    end

    Req --> Verify
    Verify --> JTI
    JTI --> Cache
    Cache --> Scope
    Scope --> RBAC
    RBAC --> Handler
```
Sources: `docs/docs/architecture/security-features.md:21-89`, `docs/docs/overview/index.md:83-89`, `docs/docs/manage/rbac.md:35-100`

---

## 3. Gateway Federation & Discovery

ContextForge acts as both an independent MCP proxy and a centralized registry that federates multiple upstream MCP servers, A2A agents, and REST/gRPC endpoints.

### Federation and Health Checking
- **Gateway Service**: Upstream peer gateways and servers are managed via `GatewayService` [docs/docs/architecture/index.md:71-74]() which registers capabilities, tools, resources, and prompts.
- **Auto-Discovery**: Supports mDNS/Zeroconf and manual registration configurations [docs/docs/architecture/index.md:72-73]().
- **Health Monitoring**: Periodic background health checks evaluate node connectivity, automatically isolating unreachable gateways [docs/docs/architecture/index.md:74-75]().
- **SSRF Protection**: Strict Server-Side Request Forgery (SSRF) settings are enabled by default in production deployments, blocking access to localhost and private networks. Configuration options like `SSRF_ALLOW_LOCALHOST`, `SSRF_ALLOW_PRIVATE_NETWORKS`, and `SSRF_ALLOWED_NETWORKS` allow fine-grained control [charts/mcp-stack/README.md:30-65]().

```mermaid
flowchart LR
    subgraph "ContextForge Registry Core"
        GWService["GatewayService"]
        Registry["Tool / Resource / Prompt Registry"]
        SSRFGuard["SSRF Protection (SSRF_ALLOWED_NETWORKS)"]
    end

    subgraph "Federated Backends"
        Upstream1["Upstream MCP Server A"]
        Upstream2["Upstream MCP Server B"]
        A2AAgent["A2A Agent Runtime"]
        RestAPI["Wrapped REST/gRPC Service"]
    end

    GWService -->|"Periodic Health Check"| Upstream1
    GWService -->|"Periodic Health Check"| Upstream2
    Upstream1 -->|"Sync Capabilities"| Registry
    Upstream2 -->|"Sync Capabilities"| Registry
    A2AAgent -->|"Auto-Tool Registration"| Registry
    RestAPI -->|"JSON Schema Adaptation"| Registry
    GWService -- "Validates Target URL" --> SSRFGuard
    SSRFGuard -- "Allows/Blocks" --> Upstream1
```
Sources: `docs/docs/architecture/index.md:71-82`, `docs/docs/overview/index.md:13-20`, `charts/mcp-stack/README.md:30-65`

---

## 4. Tool Operations & Adaptations (ToolOps)

The tool operations subsystem transforms diverse remote interfaces into standardized, executable Model Context Protocol tools with strict validation and cost monitoring.

### Tool Types & Adaptation
- **Native MCP**: Direct proxying to federated MCP servers [docs/docs/overview/features.md:63-63]().
- **REST-to-MCP Adapter**: Wraps arbitrary HTTP REST services by performing automatic JSON Schema extraction, URL template substitution, and header merging [docs/docs/overview/index.md:29](). REST tool URL template values are now percent-encoded by default, which is a breaking change for tools relying on raw values [CHANGELOG.md:36-41]().
- **gRPC Integration**: Exposes gRPC microservices via service reflection and protocol translation [docs/docs/overview/index.md:29]().
- **Cost Control**: Tracks token usage, model-specific pricing, and execution latency to enforce cost thresholds and per-tool rate limits [docs/docs/overview/features.md:154-162]().
- **Tool Validation Policy**: Tools are checked against a CEL expression (`tool_validation_policy`) at the tool, gateway, or global level (`TOOL_DESCRIPTION_FORBIDDEN_PATTERNS`) to determine if they are stored as enabled. This requires the `validation_policy.manage` permission [CHANGELOG.md:15-16](). Variables `description` and `tool_name` are available for CEL expressions [docs/docs/best-practices/input-validation.md:183-188]().
- **Input Validation & Output Sanitization**: Comprehensive protection against Path Traversal, Command Injection, SQL Injection, XSS, and Control Character Injection. Configurable via environment variables like `EXPERIMENTAL_VALIDATE_IO`, `VALIDATION_STRICT`, `SANITIZE_OUTPUT`, `ALLOWED_ROOTS`, `MAX_PATH_DEPTH`, `MAX_PARAM_LENGTH`, and `DANGEROUS_PATTERNS` [docs/docs/best-practices/input-validation.md:1-41]().

```mermaid
sequenceDiagram
    participant LLM as "LLM / Client"
    participant ToolSvc as "ToolService"
    participant PolicyEngine as "CEL Policy Engine"
    participant Adapter as "REST / gRPC Adapter"
    participant Backend as "Upstream REST/gRPC Service"
    participant Validator as "Input/Output Validator"

    LLM->>ToolSvc: "tools/call (Tool Name & Arguments)"
    ToolSvc->>Validator: "Validate Input (Path, Command, SQL Injection)"
    Validator-->>ToolSvc: "Validation Result"
    ToolSvc->>PolicyEngine: "Check Tool Validation Policy"
    PolicyEngine-->>ToolSvc: "Policy Decision (Enabled/Disabled)"
    ToolSvc->>ToolSvc: "Validate JSON Schema & Rate Limits"
    ToolSvc->>Adapter: "Translate MCP Request to Target Protocol"
    Adapter->>Backend: "Execute HTTP POST / gRPC Call (Percent-encoded URLs)"
    Backend-->>Adapter: "Raw Response Payload"
    Adapter-->>ToolSvc: "Structured Output"
    ToolSvc->>Validator: "Sanitize Output"
    Validator-->>ToolSvc: "Sanitized Output"
    ToolSvc->>ToolSvc: "Record Cost, Latency & Metrics"
    ToolSvc-->>LLM: "MCP Tool Execution Result"
```
Sources: `docs/docs/overview/features.md:57-82, 154-162`, `docs/docs/overview/index.md:78-81`, `CHANGELOG.md:15-16, 36-41`, `docs/docs/best-practices/input-validation.md:1-210`

---

## 5. Observability & Monitoring

ContextForge incorporates deep telemetry instrumentation to provide end-to-end visibility into gateway operations, plugin executions, and request lifecycles.

### Capabilities
- **OpenTelemetry Tracing**: Automatically instruments incoming requests, tool invocations, and service calls, exporting traces to OTLP-compatible backends (Jaeger, Zipkin, Phoenix) [docs/docs/overview/index.md:17-17]().
- **Prometheus Metrics**: Exposes operational counters and histograms tracking request rates, error codes, and latencies [docs/docs/overview/index.md:29](). Metrics are enabled by default and exposed on port `8000` [charts/mcp-stack/README.md:165-166]().
- **Structured Logging & Diagnostics**: Sanitized support bundle generation and health/ready endpoints (`/health`, `/version`) for operational verification [docs/docs/overview/index.md:29]().
- **Health Probes**: Kubernetes readiness probes are configured to check the `/ready` endpoint on port `4444` [charts/mcp-stack/README.md:176-178]().

```mermaid
graph TB
    subgraph "Gateway Engine"
        Request["Incoming Request / Tool Call"]
        SpanCreator["OpenTelemetry Tracer"]
        MetricsCollector["Prometheus Registry"]
        HealthEndpoint["/health, /ready, /version"]
    end

    subgraph "Export Destinations"
        OTLP["OTLP Backend<br/>(Jaeger / Phoenix / Zipkin)"]
        Prom["Prometheus Scraper<br/>(/metrics endpoint)"]
        Logs["Structured Log Buffer / SIEM"]
        K8s["Kubernetes Probes"]
    end

    Request --> SpanCreator
    Request --> MetricsCollector
    SpanCreator --> OTLP
    MetricsCollector --> Prom
    Request --> Logs
    HealthEndpoint --> K8s
```
Sources: `docs/docs/overview/index.md:17-19, 100-109`, `charts/mcp-stack/README.md:165-166, 176-178`

---

## 6. Plugin System (CPEX)

The plugin framework provides middleware extension points across HTTP requests and MCP lifecycle hooks using the `cpex` package namespace [docs/docs/using/plugins/index.md:3-4]().

### Plugin Types & Execution Modes
- **Native Plugins**: In-process Python classes extending `Plugin` [docs/docs/using/plugins/index.md:54-58]() offering sub-millisecond execution times (`PIIFilterPlugin`, `SearchReplacePlugin`) [plugins/README.md:27-32]().
- **External Plugins**: Standalone remote MCP servers communicating over Streamable HTTP, STDIO, or high-performance gRPC [docs/docs/using/plugins/index.md:60-66]().
- **Hook Lifecycle**: Intercepts hooks such as `prompt_pre_fetch`, `tool_pre_invoke`, `tool_post_invoke`, and HTTP authentication layers [plugins/README.md:43-65]().
- **Execution Modes**: Configurable via `plugins/config.yaml` with modes including `sequential`, `transform`, and `disabled` [plugins/README.md:77-109]().
- **Plugin Configuration**: The Helm chart allows enabling and configuring plugins via `mcpContextForge.pluginConfig.enabled` and `mcpContextForge.pluginConfig.plugins` [charts/mcp-stack/README.md:154-155]().

```mermaid
flowchart TB
    subgraph "Gateway Request Pipeline"
        In["Incoming MCP / HTTP Request"]
        PM["Plugin Manager"]
    end

    subgraph "Plugin Execution Layers"
        Native["Native Plugins<br/>(In-Process Python)"]
        External["External Plugins<br/>(HTTP / gRPC MCP Servers)"]
    end

    subgraph "Hook Interceptions"
        Pre["Pre-Invoke Hooks<br/>(tool_pre_invoke / prompt_pre_fetch)"]
        Post["Post-Invoke Hooks<br/>(tool_post_invoke / resource_post_fetch)"]
    end

    In --> PM
    PM --> Pre
    Pre --> Native
    Pre --> External
    Native --> Post
    External --> Post
    Post --> Out["Proceed to Gateway Core"]
```
Sources: `docs/docs/using/plugins/index.md:3-94`, `plugins/README.md:23-116`, `charts/mcp-stack/README.md:154-155`

---

# Page: Roadmap & Future Development

# Roadmap & Future Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.secrets.baseline](.secrets.baseline)
- [CHANGELOG.md](CHANGELOG.md)
- [docs/docs/architecture/.pages](docs/docs/architecture/.pages)
- [docs/docs/architecture/adr/.pages](docs/docs/architecture/adr/.pages)
- [docs/docs/architecture/adr/041-top-level-rust-workspace.md](docs/docs/architecture/adr/041-top-level-rust-workspace.md)
- [docs/docs/architecture/adr/042-enforce-rust-in-build-process.md](docs/docs/architecture/adr/042-enforce-rust-in-build-process.md)
- [docs/docs/architecture/adr/043-rust-mcp-runtime-sidecar-mode-model.md](docs/docs/architecture/adr/043-rust-mcp-runtime-sidecar-mode-model.md)

</details>



This document outlines the planned development trajectory for ContextForge, including architectural evolution, feature priorities, recent deprecations (such as the removal of the Rust runtime per ADR-058), and known system limitations. It maps high-level feature requests and changelog entries to underlying code components and services, providing a technical implementation overview [CHANGELOG.md:1-29](), [docs/docs/architecture/adr/041-top-level-rust-workspace.md:1-10]().

---

## Purpose and Scope

The roadmap coordinates the project's ongoing architectural updates and feature rollouts:
- **Contributors**: Track high-priority engineering tasks, core service modifications in `mcpgateway/services/gateway_service.py`, and protocol transport layers [CHANGELOG.md:1-29]().
- **Adopters**: Evaluate system requirements, security posture updates, and deprecation schedules (e.g., migration to Python-native runtimes) [CHANGELOG.md:5-9]().
- **Integrators**: Plan for API updates, breaking protocol changes, and permission requirements across admin and gateway endpoints [CHANGELOG.md:34-47]().

**Sources**: [CHANGELOG.md:1-29](), [docs/docs/architecture/adr/041-top-level-rust-workspace.md:1-10]()

---

## Deprecations & Architectural Shifts

Recent architecture decision records and changelog entries document a definitive shift toward a unified, Python-native core runtime, dropping auxiliary sidecar architectures [CHANGELOG.md:5-9](), [docs/docs/architecture/adr/041-top-level-rust-workspace.md:1-10]().

### Rust Runtime and Workspace Removal (ADR-058)
Per EPIC `#5817` and ADR-058, the repository-owned Rust runtime (`crates/mcp_runtime`), root Cargo workspace, and associated build infrastructure have been entirely removed [CHANGELOG.md:22-25](). 
- **Impact**: All MCP transport and A2A invocation pathways now execute natively within the Python runtime environment [CHANGELOG.md:5-7]().
- **External Components**: The separate external Rust dataplane remains outside this repository scope, but internal gateway dispatch relies solely on Python service handlers [CHANGELOG.md:22-25]().

### Middleware & Protocol Deprecations
- **ValidationMiddleware**: Deprecated since 2026-06-11, past its sunset date [CHANGELOG.md:8()]. Use endpoint-level Pydantic models or protocol-specific validation instead [CHANGELOG.md:8()].
- **Upstream Authorization Guard**: `X-Upstream-Authorization` headers are dropped with a warning for gateways utilizing `oauth`, `bearer`, `basic`, or `authheaders` authentication types, preventing unverified caller credential overwrites [CHANGELOG.md:32-33]().

**Sources**: [CHANGELOG.md:5-33](), [docs/docs/architecture/adr/041-top-level-rust-workspace.md:1-10]()

---

## Upcoming & Recent Features

Development priorities emphasize robust token exchange delegation, fine-grained tool validation policies, and strict access controls [CHANGELOG.md:12-16]().

### Token Exchange Delegation (`#7238`)
A `token-exchange` gateway can now transmit an RFC 8693 `actor_token` during exchanges [CHANGELOG.md:14-14](). Configuring `oauth_config.actor_token_source` to `client_credentials` or `client_assertion` enables delegation, failing closed if the actor token is unavailable [CHANGELOG.md:14-14](). Each audit event captures specific `purpose` (`invocation` or `discovery`) and `mode` (`impersonation` or `delegation`) parameters [CHANGELOG.md:20-20]().

### Tool Validation Policy (`#5046`)
CEL expressions configured via `tool_validation_policy` on gateways or tools enforce description constraints [CHANGELOG.md:15-16](). Expressions run inside a sandboxed runner (`CEL_EXECUTION`, `CEL_TIMEOUT_SECONDS`, `CEL_WORKERS`) [CHANGELOG.md:15-16](). Discovered tools violating policy criteria are saved in a disabled state with a `validation_refusal` reason rather than being dropped entirely [CHANGELOG.md:16-16]().

**Sources**: [CHANGELOG.md:12-20]()

---

## Feature Mapping: Runtime & Protocol Architecture

The following diagram maps high-level runtime goals to concrete Python service and transport modules.

```mermaid
graph TD
    subgraph "Natural Language Space (Runtime Evolution)"
        E1["Python-Native Transport Migration #5817"]
        E2["Token Exchange Delegation #7238"]
        E3["Tool Validation Policy #5046"]
    end

    subgraph "Code Entity Space (Core Services)"
        S1["mcpgateway/services/gateway_service.py"]
        S2["mcpgateway/services/tool_service.py"]
        S3["mcpgateway/services/a2a_server_service.py"]
    end

    E1 -->|"Managed by Python handlers"| S1
    E2 -->|"Actor token injection"| S1
    E3 -->|"CEL validation runner"| S2
    E1 -->|"A2A invocation path"| S3

    style E1 stroke-dasharray: 5 5
    style E3 stroke-dasharray: 5 5
```
**Sources**: [CHANGELOG.md:5-16](), [CHANGELOG.md:22-25]()

---

## Feature Mapping: Security & Governance

This diagram links security enforcement upgrades to underlying route handlers and RBAC permission checks.

```mermaid
graph LR
    subgraph "Natural Language Space (Security Priorities)"
        P1["LLM Gateway Authorization #7388"]
        P2["Credential Update Strictness #6704"]
        P3["Gateway Test Permission Gates"]
    end

    subgraph "Code Entity Space (Routers & Admin)"
        R1["mcpgateway/routers/llmchat.py"]
        R2["mcpgateway/admin/admin.py"]
        R3["mcpgateway/routers/v1.py"]
    end

    P1 -->|"Enforces llm.read permission"| R1
    P2 -->|"Validates auth_type parameters"| R2
    P3 -->|"Requires gateways.update scope"| R3
```
**Sources**: [CHANGELOG.md:32-45]()

---

## Technical Debt & Development Priorities

1. **Python-Native Architecture Consolidations**: Complete removal references to sidecar runtimes and verify asynchronous connection performance [CHANGELOG.md:22-29]().
2. **CEL Sandbox Optimization**: Refine process isolation and worker pooling for `tool_validation_policy` expression execution [CHANGELOG.md:15-16]().
3. **RBAC and Permission Enforcement**: Standardize granular access controls across all `/v1/` and `/admin/` routing tables [CHANGELOG.md:42-45]().

**Sources**: [CHANGELOG.md:15-45](), [CHANGELOG.md:22-29]()

---

# Page: Architecture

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

# Page: Core Application & Gateway System

# Core Application & Gateway System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mcpgateway/main.py](mcpgateway/main.py)
- [mcpgateway/schemas.py](mcpgateway/schemas.py)
- [mcpgateway/services/gateway_service.py](mcpgateway/services/gateway_service.py)
- [mcpgateway/utils/sandbox_pool.py](mcpgateway/utils/sandbox_pool.py)
- [tests/unit/mcpgateway/services/test_gateway_service.py](tests/unit/mcpgateway/services/test_gateway_service.py)
- [tests/unit/mcpgateway/services/test_gateway_service_helpers.py](tests/unit/mcpgateway/services/test_gateway_service_helpers.py)
- [tests/unit/mcpgateway/test_main.py](tests/unit/mcpgateway/test_main.py)
- [tests/unit/mcpgateway/test_main_client_disconnect.py](tests/unit/mcpgateway/test_main_client_disconnect.py)
- [tests/unit/mcpgateway/test_main_extended.py](tests/unit/mcpgateway/test_main_extended.py)
- [tests/unit/mcpgateway/test_main_rate_limit.py](tests/unit/mcpgateway/test_main_rate_limit.py)
- [tests/unit/mcpgateway/utils/test_verify_credentials_uuid.py](tests/unit/mcpgateway/utils/test_verify_credentials_uuid.py)

</details>



## Purpose and Scope

This document details the core FastAPI application structure, entrypoint implementation in `mcpgateway/main.py`, middleware processing pipeline, and gateway federation logic implemented in `mcpgateway/services/gateway_service.py`. It covers:
- The application lifespan initialization sequence, database connection setup, and background service orchestration.
- The middleware stack order, security controls, and token scoping enforcement.
- Router organization across core endpoints, admin routes, and well-known handlers.
- Gateway registration, capability aggregation, and tool name conflict resolution [mcpgateway/services/gateway_service.py:100-140]().

Sources: [mcpgateway/main.py:3-26](), [mcpgateway/services/gateway_service.py:7-14]()

---

## FastAPI Application Architecture & Entrypoint (`main.py`)

### Application Initialization and Lifespan

The application bootstrap sequence is managed via an asynchronous context manager (`lifespan`) defined in `mcpgateway/main.py` [mcpgateway/main.py:31-32](). It handles logging setup, database readiness validation via `wait_for_db_ready()` [mcpgateway/db.py:51](), cache/session registry wiring, and plugin manager initialization [mcpgateway/main.py:115-129]().

```mermaid
flowchart TD
    Start["Application Startup: lifespan() [main.py:31]"] --> InitLogging["LoggingService initialization [main.py:120]"]
    InitLogging --> DbWait["wait_for_db_ready() [db.py:51]"]
    DbWait --> Bootstrap["refresh_slugs_on_startup() [db.py:102]"]
    Bootstrap --> PluginMgr["enable_plugins() / get_plugin_manager() [main.py:121-125]"]
    PluginMgr --> ServiceInit["Service singletons allocation [main.py:162-170]"]
    ServiceInit --> SessionReg["SessionRegistry & cache setup [main.py:91]"]
    SessionReg --> AppCreate["FastAPI() instance created [main.py:49]"]
    AppCreate --> Middleware["_register_middleware() [main.py:106-119]"]
    Middleware --> Routers["Router registration [main.py:131-133]"]
    Routers --> Ready["Application Ready"]
    
    Ready --> Shutdown["Application Shutdown"]
    Shutdown --> StopPlugins["stop_plugin_invalidation_listener() [main.py:128]"]
    StopPlugins --> End["Shutdown Complete"]
```
Sources: [mcpgateway/main.py:31-133](), [mcpgateway/db.py:51-52]()

### Core Components and Singletons

The application exposes module-level singletons and dependency injection factories that wire up state across the system:

| Component Name | Code Symbol / Reference | Role / Responsibility |
|----------------|-------------------------|------------------------|
| FastAPI Instance | `app = FastAPI(...)` [mcpgateway/main.py:49]() | Primary ASGI application container |
| Lifespan Context | `lifespan(app)` [mcpgateway/main.py:31]() | Manages app startup and shutdown hooks |
| Session Registry | `SessionRegistry` [mcpgateway/main.py:91]() | Manages stateful streams and session binding |
| Gateway Service | `GatewayService` [mcpgateway/services/gateway_service.py:56]() | Federation logic and upstream server synchronization |
| Tool Service | `ToolService` [mcpgateway/services/tool_service.py:62]() | Tool execution, schema validation, and hooks |

Sources: [mcpgateway/main.py:49-91](), [mcpgateway/services/gateway_service.py:56-60]()

---

## Middleware Stack Architecture

### Middleware Registration Order

ContextForge applies custom and third-party ASGI/HTTP middleware in a precise onion-shell order via `_register_middleware` [mcpgateway/main.py:106-119](). Incoming requests traverse header sanitization, security checks, rate limiting, and scoping before reaching route handlers.

```mermaid
flowchart TB
    Request["Incoming HTTP Request"] --> ProxyHeaders["ProxyHeadersMiddleware [main.py:70]"]
    ProxyHeaders --> SecurityHeaders["SecurityHeadersMiddleware [main.py:117]"]
    SecurityHeaders --> Validation["ValidationMiddleware [main.py:119]"]
    Validation --> SSECompression["SSEAwareCompressMiddleware [main.py:108]"]
    SSECompression --> CORS["CORSMiddleware [main.py:54]"]
    CORS --> CorrelationID["CorrelationIDMiddleware [main.py:109]"]
    CorrelationID --> RequestLogging["RequestLoggingMiddleware [main.py:116]"]
    RequestLogging --> HttpAuth["HttpAuthMiddleware [main.py:112]"]
    HttpAuth --> ProtocolVersion["MCPProtocolVersionMiddleware [main.py:113]"]
    ProtocolVersion --> RateLimit["RateLimitMiddleware [main.py:114]"]
    RateLimit --> TokenScoping["token_scoping_middleware [main.py:118]"]
    TokenScoping --> RouteHandler["FastAPI Route Handler"]
    
    RouteHandler --> Response["HTTP Response"]
```
Sources: [mcpgateway/main.py:54-119]()

### Token Scoping and RBAC Enforcement

The authorization architecture uses a dual-layer strategy combining JWT claims validation with inline permission checks (`PermissionChecker` and `require_permission`) [mcpgateway/main.py:115](). The `token_scoping_middleware` inspects inbound requests for `scoped_server_id` and team identifiers to restrict operations against isolated resources [mcpgateway/main.py:118]().

Sources: [mcpgateway/main.py:115-118](), [mcpgateway/middleware/token_scoping.py:1-40]()

---

## Router Organization & Endpoint Integration

### Router Registration Structure

Endpoints are modularized into separate APIRouters imported and mounted into the main FastAPI application (`app`) [mcpgateway/main.py:131-133]().

```mermaid
graph TB
    subgraph "Core Application [main.py]"
        App["FastAPI app"]
    end
    
    subgraph "Admin Module [admin.py]"
        AdminRouter["admin_router /admin [mcpgateway/admin.py:48]"]
        AdminUI["admin_ui() [mcpgateway/admin.py:184]"]
    end
    
    subgraph "Well-Known Routers"
        WellKnown["well_known_router /.well-known [mcpgateway/routers/well_known.py:1]"]
        ServerWellKnown["server_well_known_router /servers/{id}/.well-known [mcpgateway/routers/server_well_known.py:1]"]
        OpenApiSchema["openapi_schema_router [mcpgateway/routers/openapi_schema_router.py:1]"]
    end
    
    App --> AdminRouter
    App --> WellKnown
    App --> ServerWellKnown
    App --> OpenApiSchema
```
Sources: [mcpgateway/main.py:131-133](), [mcpgateway/admin.py:48-184]()

---

## Gateway Federation Logic & `GatewayService`

### Federation Architecture and Capabilities

The `GatewayService` class [mcpgateway/services/gateway_service.py:56]() manages federation across upstream Model Context Protocol (MCP) servers and secondary gateways. It handles capability discovery, handshake protocols, health monitoring, and tool catalog synchronization.

```mermaid
sequenceDiagram
    participant Admin as admin_add_gateway() [mcpgateway/admin.py:66]
    participant GS as GatewayService.register_gateway() [mcpgateway/services/gateway_service.py:56]
    participant Client as mcp_proxy_client [mcpgateway/services/gateway_service.py:141]
    participant Upstream as Upstream MCP Server
    participant DB as Database [mcpgateway/db.py:1]
    
    Admin->>GS: register_gateway(db, data)
    GS->>Client: Initialize handshake & session
    Client->>Upstream: POST /initialize
    Upstream-->>Client: InitializeResult (capabilities)
    Client-->>GS: Capabilities payload
    GS->>Upstream: tools/list, resources/list, prompts/list
    Upstream-->>GS: Catalog items (tools, resources, prompts)
    GS->>DB: persist DbGateway and associated DbTool [mcpgateway/db.py:94]
    DB-->>GS: Commit success
    GS-->>Admin: GatewayRead response schema
```
Sources: [mcpgateway/admin.py:66](), [mcpgateway/services/gateway_service.py:56-141](), [mcpgateway/db.py:94-114]()

### Tool Name Collision Prevention

When syncing tools from federated gateways, `GatewayService._validate_tool_name_collisions` ensures that slugified invocation names do not collide within public or team-scoped namespaces [mcpgateway/services/gateway_service.py:124-138](). If a conflict is detected, a `GatewayToolNameConflictError` is raised [mcpgateway/services/gateway_service.py:58]().

Sources: [mcpgateway/services/gateway_service.py:56-138]()

---

## Database Engine and Connection Bootstrap (`db.py`)

### Database Configuration & Connection Pool

The persistence layer relies on SQLAlchemy and supports both PostgreSQL (via `psycopg3`) and SQLite. The engine builder function configures dialect-specific connection arguments, pool sizes, and prep statements [mcpgateway/db.py:67-150]().

| Backend | Driver / Dialect | Key Connection Arguments (`connect_args`) | Code Reference |
|---------|-----------------|-------------------------------------------|----------------|
| PostgreSQL | `postgresql+psycopg` | `keepalives=1`, `keepalives_idle=30`, `prepare_threshold` | [mcpgateway/db.py:86-96]() |
| SQLite | `sqlite` | `check_same_thread=False` | [mcpgateway/db.py:110-112]() |

Sources: [mcpgateway/db.py:67-150]()

---

# Page: Service Layer

# Service Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mcpgateway/services/dataplane_publisher/dataplane_publisher.py](mcpgateway/services/dataplane_publisher/dataplane_publisher.py)
- [mcpgateway/services/dataplane_publisher/db_loader.py](mcpgateway/services/dataplane_publisher/db_loader.py)
- [mcpgateway/services/email_auth_service.py](mcpgateway/services/email_auth_service.py)
- [mcpgateway/services/prompt_service.py](mcpgateway/services/prompt_service.py)
- [mcpgateway/services/resource_service.py](mcpgateway/services/resource_service.py)
- [mcpgateway/services/server_service.py](mcpgateway/services/server_service.py)
- [mcpgateway/services/team_management_service.py](mcpgateway/services/team_management_service.py)
- [mcpgateway/services/tool_service.py](mcpgateway/services/tool_service.py)
- [tests/conformance/baselines/2026-07-28/modern/built-in-data-plane.yml](tests/conformance/baselines/2026-07-28/modern/built-in-data-plane.yml)
- [tests/live_gateway/e2e/test_e2e.py](tests/live_gateway/e2e/test_e2e.py)
- [tests/unit/mcpgateway/services/test_completion_service.py](tests/unit/mcpgateway/services/test_completion_service.py)
- [tests/unit/mcpgateway/services/test_dataplane_publisher.py](tests/unit/mcpgateway/services/test_dataplane_publisher.py)
- [tests/unit/mcpgateway/services/test_prompt_service.py](tests/unit/mcpgateway/services/test_prompt_service.py)
- [tests/unit/mcpgateway/services/test_resource_service.py](tests/unit/mcpgateway/services/test_resource_service.py)
- [tests/unit/mcpgateway/services/test_tool_service.py](tests/unit/mcpgateway/services/test_tool_service.py)

</details>



This page documents the service layer of the ContextForge AI Gateway — the set of Python classes responsible for all business logic, entity lifecycle management, and capability federation. These services sit between the HTTP routing layer (`mcpgateway/main.py`, `mcpgateway/admin.py`), transport handlers, and the database/cache layer (`mcpgateway/db.py`).

For details on the HTTP routes that call these services, see [Core Application & Gateway System](#2.1). For the database models the services operate on, see [Data Layer & Caching](#2.5). For the team and RBAC logic used within service operations, see [Multi-Tenancy & Team Management](#2.7).

Sources: [mcpgateway/services/tool_service.py:6-14](), [mcpgateway/services/resource_service.py:6-20](), [mcpgateway/services/prompt_service.py:6-14]()

---

## Service Inventory

Each primary entity and protocol subsystem has a dedicated service class. Most service modules export module-level singleton instances or initialization hooks imported by application entrypoints at startup.

| Service Class | File | Module Singleton | Primary Responsibility |
|---|---|---|---|
| `GatewayService` | `mcpgateway/services/gateway_service.py` | `gateway_service` | MCP server federation, discovery, health checks |
| `ToolService` | `mcpgateway/services/tool_service.py` | `tool_service` | Tool invocation, schema validation, plugin hooks |
| `ServerService` | `mcpgateway/services/server_service.py` | `server_service` | Virtual server management, bundling |
| `ResourceService` | `mcpgateway/services/resource_service.py` | `resource_service` | Resource retrieval, template rendering, subscriptions |
| `PromptService` | `mcpgateway/services/prompt_service.py` | `prompt_service` | Prompt template execution, argument validation |
| `CompletionService` | `mcpgateway/services/completion_service.py` | `CompletionService` | Prompt argument and resource URI auto-completions |
| `DataplanePublisherService` | `mcpgateway/services/dataplane_publisher/dataplane_publisher.py` | `DataplanePublisherService` | Background publisher syncing catalog state to Redis |
| `A2AAgentService` | `mcpgateway/services/a2a_service.py` | — | Agent-to-agent protocol management |
| `CatalogService` | `mcpgateway/services/catalog_service.py` | `catalog_service` | MCP server registry catalog operations |

**Supporting Services** (used by entity services):

| Service Class | File | Primary Responsibility |
|---|---|---|
| `EventService` | `mcpgateway/services/event_service.py` | Redis pub/sub for cache invalidation events |
| `OAuthManager` | `mcpgateway/services/oauth_manager.py` | OAuth 2.0 flows, token refresh, DCR |
| `AuditTrailService` | `mcpgateway/services/audit_trail_service.py` | Audit log persistence |
| `StructuredLogger` | `mcpgateway/services/structured_logger.py` | Structured JSON logging for observability |
| `ObservabilityService` | `mcpgateway/services/observability_service.py` | OpenTelemetry span creation |
| `EncryptionService` | `mcpgateway/services/encryption_service.py` | Credential encryption/decryption |
| `MetricsBufferService` | `mcpgateway/services/metrics_buffer_service.py` | Buffered metrics writes |

Sources: [mcpgateway/services/tool_service.py:6-128](), [mcpgateway/services/resource_service.py:6-138](), [mcpgateway/services/prompt_service.py:6-110](), [mcpgateway/services/dataplane_publisher/dataplane_publisher.py:53-64]()

---

## Architectural Position & Code Mapping

The service layer bridges the HTTP routing and transport boundaries (`mcpgateway/admin.py`, transport layer) with the persistence layer (`mcpgateway/db.py`). The following architecture diagram maps natural language domain concepts to exact code entities in the codebase.

Title: "Service Layer Architecture and Code Entity Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        AdminUI["Admin UI & REST Routers"]
        GatewayFederation["Gateway Federation"]
        ToolExecution["Tool Invocation & Validation"]
        VirtualServers["Virtual Server Bundles"]
        ResourceManagement["Resource Retrieval & Templates"]
        PromptRendering["Prompt Jinja2 Sandboxed Rendering"]
        CompletionHandling["Argument & URI Completion"]
        DataPlaneSync["Dataplane Publisher Sync"]
    end

    subgraph "CodeEntitySpace"
        adminPy["mcpgateway/admin.py"]
        GatewaySvc["GatewayService\n(mcpgateway/services/gateway_service.py)"]
        ToolSvc["ToolService\n(mcpgateway/services/tool_service.py)"]
        ServerSvc["ServerService\n(mcpgateway/services/server_service.py)"]
        ResourceSvc["ResourceService\n(mcpgateway/services/resource_service.py)"]
        PromptSvc["PromptService\n(mcpgateway/services/prompt_service.py)"]
        CompletionSvc["CompletionService\n(mcpgateway/services/completion_service.py)"]
        PublisherSvc["DataplanePublisherService\n(mcpgateway/services/dataplane_publisher/dataplane_publisher.py)"]
        DbMod["SQLAlchemy Models\n(mcpgateway/db.py)"]
    end

    AdminUI --> adminPy
    GatewayFederation --> GatewaySvc
    ToolExecution --> ToolSvc
    VirtualServers --> ServerSvc
    ResourceManagement --> ResourceSvc
    PromptRendering --> PromptSvc
    CompletionHandling --> CompletionSvc
    DataPlaneSync --> PublisherSvc

    adminPy --> GatewaySvc
    adminPy --> ToolSvc
    adminPy --> ServerSvc
    adminPy --> ResourceSvc
    adminPy --> PromptSvc
    adminPy --> CompletionSvc

    GatewaySvc --> DbMod
    ToolSvc --> DbMod
    ServerSvc --> DbMod
    ResourceSvc --> DbMod
    PromptSvc --> DbMod
    CompletionSvc --> DbMod
    PublisherSvc --> DbMod
```
Sources: [mcpgateway/admin.py:1-16](), [mcpgateway/services/gateway_service.py:7-14](), [mcpgateway/services/tool_service.py:6-14](), [mcpgateway/services/server_service.py:6-11](), [mcpgateway/services/resource_service.py:6-14](), [mcpgateway/services/prompt_service.py:6-14](), [mcpgateway/services/completion_service.py:1-30](), [mcpgateway/services/dataplane_publisher/dataplane_publisher.py:53-64]()

---

## Instantiation and Lazy Loading Pattern

Services are initialized as singletons or within router dependencies. Heavy caches (`registry_cache`, `tool_lookup_cache`, Jinja module environments) are loaded lazily to avoid circular dependencies during Python module imports.

```python
# mcpgateway/services/tool_service.py — lazy cache loaders
def _get_registry_cache():
    global _REGISTRY_CACHE
    if _REGISTRY_CACHE is None:
        from mcpgateway.cache.registry_cache import registry_cache
        _REGISTRY_CACHE = registry_cache
    return _REGISTRY_CACHE
```
Sources: [mcpgateway/services/gateway_service.py:127-155](), [mcpgateway/services/tool_service.py:112-124](), [mcpgateway/services/prompt_service.py:88-110]()

---

## Error Hierarchy

Every service defines a dedicated hierarchy of custom exceptions. HTTP status codes and JSON-RPC error codes are mapped at the routing layer (`mcpgateway/admin.py`, completion handlers) when catching these service-level exceptions.

Title: "Service Layer Exception Class Hierarchy"
```mermaid
classDiagram
    direction TB
    class GatewayError["GatewayError\n(gateway_service.py)"]
    class GatewayNotFoundError
    class GatewayNameConflictError
    class GatewayConnectionError
    GatewayError <|-- GatewayNotFoundError
    GatewayError <|-- GatewayNameConflictError
    GatewayError <|-- GatewayConnectionError

    class ToolError["ToolError\n(tool_service.py)"]
    class ToolNotFoundError
    class ToolNameConflictError
    class ToolInvocationError
    class ToolValidationError
    ToolError <|-- ToolNotFoundError
    ToolError <|-- ToolNameConflictError
    ToolError <|-- ToolInvocationError
    ToolError <|-- ToolValidationError

    class ResourceError["ResourceError\n(resource_service.py)"]
    class ResourceNotFoundError
    class ResourceURIConflictError
    ResourceError <|-- ResourceNotFoundError
    ResourceError <|-- ResourceURIConflictError

    class PromptError["PromptError\n(prompt_service.py)"]
    class PromptNotFoundError
    class PromptNameConflictError
    PromptError <|-- PromptNotFoundError
    PromptError <|-- PromptNameConflictError

    class CompletionError["CompletionError\n(completion_service.py)"]
    class CompletionNotSupportedError
    class CompletionInvalidParamsError
    class CompletionInternalError
    CompletionError <|-- CompletionNotSupportedError
    CompletionError <|-- CompletionInvalidParamsError
    CompletionError <|-- CompletionInternalError
```
Sources: [mcpgateway/services/gateway_service.py:170-205](), [mcpgateway/services/tool_service.py:57-64](), [mcpgateway/services/resource_service.py:122-164](), [mcpgateway/services/prompt_service.py:131-180](), [mcpgateway/services/completion_service.py:22-29]()

The exception classes carry rich payload state (`name`, `enabled`, `id`, `visibility`) to provide detailed diagnostic feedback.
Sources: [mcpgateway/services/gateway_service.py:175-205](), [mcpgateway/services/tool_service.py:57-64]()

---

## Standard CRUD Operations

Each entity service exposes an asynchronous method set following uniform naming conventions:

| Operation | Typical Method Names | Implementation Notes |
|---|---|---|
| Paginated List | `list_tools`, `list_gateways`, `list_prompts` | Integrates with `unified_paginate` for the Admin UI |
| Entity Retrieval | `get_tool`, `get_gateway`, `get_prompt` | Raises `*NotFoundError` when missing |
| Registration / Create | `register_tool`, `register_gateway`, `register_prompt` | Validates schemas and checks for `*NameConflictError` |
| Update | `update_tool`, `update_gateway`, `update_prompt` | Uses `get_for_update` for pessimistic row locking |
| Deletion | `delete_tool`, `delete_gateway`, `delete_prompt` | Cleans up associated metrics and table relations |
| State Toggling | `toggle_tool`, `toggle_gateway` | Flips the boolean `enabled` flag |

Sources: [mcpgateway/services/tool_service.py:428-1136](), [mcpgateway/services/gateway_service.py:346-489](), [mcpgateway/services/server_service.py:228-532]()

---

## Invocation, Rendering and Completion Flows

### Tool Invocation Flow (`ToolService.invoke_tool`)

The tool invocation sequence connects incoming MCP protocol requests to downstream execution engines, executing plugin hooks (`Pre`/`Post`), managing OAuth tokens, validating schema rules, and buffering performance metrics.

Title: "ToolService invoke_tool Execution Sequence"
```mermaid
sequenceDiagram
    participant H as "Router / Handler\n(mcpgateway/admin.py)"
    participant TS as "ToolService\n(mcpgateway/services/tool_service.py)"
    participant PM as "PluginManager\n(cpex.framework)"
    participant OM as "OAuthManager\n(mcpgateway/services/oauth_manager.py)"
    participant GS as "GatewayService\n(mcpgateway/services/gateway_service.py)"
    participant UP as "Upstream MCP Server"
    participant MB as "MetricsBufferService\n(mcpgateway/services/metrics_buffer_service.py)"

    H->>TS: "invoke_tool(db, tool_name, arguments, user_email)"
    TS->>TS: "_resolve_tool_for_invoke(db, tool_name)"
    TS->>PM: "execute_hooks(ToolHookType.PRE_INVOKE, payload)"
    
    alt "tool has oauth_config"
        TS->>OM: "get_valid_token(oauth_config)"
        OM-->>TS: "access_token"
    end
    
    alt "integration_type == 'MCP'"
        TS->>GS: "_invoke_mcp_tool(tool_db, arguments, headers)"
        GS->>UP: "ClientSession.call_tool(tool_name, arguments)"
        UP-->>GS: "ToolResult"
    end
    
    TS->>PM: "execute_hooks(ToolHookType.POST_INVOKE, payload)"
    TS->>MB: "buffer_tool_metric(tool_id, duration, success, error)"
    TS-->>H: "ToolResult"
```
Sources: [mcpgateway/services/tool_service.py:76-88](), [mcpgateway/services/tool_service.py:1136-1469]()

### Prompt Rendering & Sandboxed Jinja2 Evaluation

`PromptService` uses a module-level `SandboxedEnvironment` (`_get_jinja_env()`) with autoescaping and block controls enabled [mcpgateway/services/prompt_service.py:85-110](). This ensures rendered templates cannot reach Python internals via `__class__`, `__mro__`, or attribute chains. Compiled templates are cached via `_compile_jinja_template` with an LRU cache [mcpgateway/services/prompt_service.py:113-124]().

### Completion Service (`CompletionService`)

`CompletionService` handles MCP completion requests (`completion/complete`) for prompt arguments and resource URIs [mcpgateway/services/completion_service.py:22-29](). It inspects argument JSON schemas (such as `enum` definitions) or registered completion callbacks to return suggestion values, mapping unhandled exceptions to JSON-RPC error codes `-32601`, `-32602`, and `-32603` [mcpgateway/services/completion_service.py:32-52]().

### Dataplane Publisher Service (`DataplanePublisherService`)

`DataplanePublisherService` runs a background asyncio task that periodically or upon event notification (`notify_dataplane`) bulk-loads active users, virtual servers, gateways, tools, prompts, and resources from the database via `load_db_data()` and publishes encrypted routing configurations (`UserConfig`) to Redis [mcpgateway/services/dataplane_publisher/dataplane_publisher.py:53-120](), [mcpgateway/services/dataplane_publisher/db_loader.py:48-98]().

---

## Metrics Tracking and Buffering

Entity services record execution metrics asynchronously via `MetricsBufferService` to avoid blocking synchronous request paths.

| Entity | Metric Model | Hourly Rollup Model |
|---|---|---|
| Tool | `ToolMetric` | `ToolMetricsHourly` |
| Resource | `ResourceMetric` | `ResourceMetricsHourly` |
| Prompt | `PromptMetric` | `PromptMetricsHourly` |
| Server | `ServerMetric` | `ServerMetricsHourly` |

Sources: [mcpgateway/db.py:90-95](), [mcpgateway/services/tool_service.py:78](), [mcpgateway/services/resource_service.py:62](), [mcpgateway/services/prompt_service.py:51]()

---

## Credential Encryption and Security

Authentication parameters, API keys, and sensitive headers (e.g., `Authorization`, `X-API-Key`) are protected at rest. `ToolService` and `GatewayService` utilize `_protect_tool_headers_for_storage()` and `EncryptionService` to encrypt sensitive fields securely.
Sources: [mcpgateway/services/tool_service.py:50-52](), [mcpgateway/services/encryption_service.py:1-40]()

---

## Plugin System Integration

`ToolService`, `ResourceService`, and `PromptService` integrate with the plugin architecture (`cpex.framework`). Lifecycle hooks execute prior to and immediately following entity execution.

| Service | Pre-Hook Type | Post-Hook Type |
|---|---|---|
| `ToolService` | `ToolHookType.PRE_INVOKE` | `ToolHookType.POST_INVOKE` |
| `ResourceService` | `ResourceHookType.PRE_FETCH` | `ResourceHookType.POST_FETCH` |
| `PromptService` | `PromptHookType.PRE_EXECUTE` | `PromptHookType.POST_EXECUTE` |

Sources: [mcpgateway/services/tool_service.py:45-48](), [mcpgateway/services/resource_service.py:101-104](), [mcpgateway/services/prompt_service.py:26]()

---

# Page: Transport Layer & Protocol Translation

# Transport Layer & Protocol Translation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/requirements.txt](docs/requirements.txt)
- [mcpgateway/transports/streamablehttp_transport.py](mcpgateway/transports/streamablehttp_transport.py)
- [mcpgateway/utils/mcp_proxy_client.py](mcpgateway/utils/mcp_proxy_client.py)
- [mcpgateway/utils/streamable_http_compat.py](mcpgateway/utils/streamable_http_compat.py)
- [tests/live_gateway/mcp/test_upstream_redirect_live.py](tests/live_gateway/mcp/test_upstream_redirect_live.py)
- [tests/load/requirements.txt](tests/load/requirements.txt)
- [tests/populate/requirements.txt](tests/populate/requirements.txt)
- [tests/unit/mcpgateway/services/test_gateway_validation_redirects.py](tests/unit/mcpgateway/services/test_gateway_validation_redirects.py)
- [tests/unit/mcpgateway/transports/test_sse_transport.py](tests/unit/mcpgateway/transports/test_sse_transport.py)
- [tests/unit/mcpgateway/transports/test_streamablehttp_transport.py](tests/unit/mcpgateway/transports/test_streamablehttp_transport.py)
- [tests/unit/mcpgateway/utils/test_mcp_proxy_client.py](tests/unit/mcpgateway/utils/test_mcp_proxy_client.py)

</details>



**Purpose:** This document describes the transport layer implementations and protocol translation mechanisms in the MCP Gateway. It covers the four primary transport types (stdio, SSE, WebSocket, Streamable HTTP), the protocol bridging system that enables interoperability, the MCP v2 proxy client, and compatibility and error-translation helpers.

**Scope:** This page focuses on transport implementations, protocol conversion, event stores, and proxy client abstractions. For client-side transport configuration, see [Client Setup & Wrapper](). For authentication at the transport level, see [Authentication & Authorization]().

---

## Overview

The MCP Gateway supports multiple transport protocols to enable diverse client integrations. Each transport protocol has distinct characteristics suited to different deployment scenarios:

| Transport | Direction | Primary Class/Module | State Management |
|-----------|-----------|---------------------|------------------|
| **stdio** | Bidirectional | `StdIOEndpoint` in `mcpgateway/translate.py` [mcpgateway/translate.py:188-200]() | Stateless |
| **SSE** | Server → Client | `SSETransport` in `mcpgateway/transports/sse_transport.py` [mcpgateway/transports/sse_transport.py:86-90]() | Stateful (`SessionRegistry`) |
| **WebSocket** | Bidirectional | `WebSocketTransport` in `mcpgateway/transports/websocket_transport.py` | Stateful (connections) |
| **Streamable HTTP** | Client → Server | `SessionManagerWrapper` in `mcpgateway/transports/streamablehttp_transport.py` [mcpgateway/transports/streamablehttp_transport.py:10-32]() | Configurable (`use_stateful_sessions`) |

The protocol translation and proxy layer (`mcpgateway/utils/mcp_proxy_client.py`, `mcpgateway/utils/streamable_http_compat.py`, and `mcpgateway/translate.py`) provides robust upstream communication, version-compatible HTTP client wrapping, and upstream error translation.

Sources: [mcpgateway/transports/streamablehttp_transport.py:1-32](), [mcpgateway/translate.py:7-17](), [mcpgateway/utils/mcp_proxy_client.py:1-40](), [mcpgateway/utils/streamable_http_compat.py:1-25]()

---

## Transport Architecture & Code Entities

The diagram below bridges natural language transport concepts to exact code entities, classes, and file paths within the codebase.

Title: Transport Component Mapping to Code Entities
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        StdioBridge["Client Stdio Bridge"]
        SSEStream["SSE Streaming Transport"]
        WSConn["WebSocket Transport"]
        HttpStream["Streamable HTTP Manager"]
        ProxyClient["MCP v2 Proxy Client"]
        CompatShim["Streamable HTTP Compat Shim"]
    end

    subgraph "CodeEntitySpace"
        WrapperPy["mcpgateway/wrapper.py<br/>stdin_reader()"]
        SSETransPy["mcpgateway/transports/sse_transport.py<br/>SSETransport / _build_sse_frame()"]
        WSTransPy["mcpgateway/transports/websocket_transport.py<br/>WebSocketTransport"]
        StreamHttpPy["mcpgateway/transports/streamablehttp_transport.py<br/>SessionManagerWrapper / InMemoryEventStore"]
        ProxyClientPy["mcpgateway/utils/mcp_proxy_client.py<br/>mcp_proxy_client()"]
        CompatPy["mcpgateway/utils/streamable_http_compat.py<br/>ErrorResponseHook / streamable_http_client"]
    end

    StdioBridge --> WrapperPy
    SSEStream --> SSETransPy
    WSConn --> WSTransPy
    HttpStream --> StreamHttpPy
    ProxyClient --> ProxyClientPy
    CompatShim --> CompatPy
    ProxyClientPy --> CompatPy
```

Sources: [mcpgateway/wrapper.py:1-40](), [mcpgateway/translate.py:135-188](), [mcpgateway/transports/sse_transport.py:35-90](), [mcpgateway/transports/websocket_transport.py:19-38](), [mcpgateway/transports/streamablehttp_transport.py:10-32](), [mcpgateway/utils/mcp_proxy_client.py:1-50](), [mcpgateway/utils/streamable_http_compat.py:1-40]()

---

## Streamable HTTP Transport & Event Stores

The Streamable HTTP transport implements the MCP protocol's HTTP specification via `SessionManagerWrapper` [mcpgateway/transports/streamablehttp_transport.py:10-32](). It supports stateful and stateless operations, JSON response modes, or Server-Sent Event (SSE) streams.

### Event Storage (`InMemoryEventStore` and `RedisEventStore`)
To ensure reliable message delivery and session resumption across HTTP stream reconnects, event stores maintain a rolling history of emitted messages:
- **`InMemoryEventStore`**: Stores event payloads in a per-stream bounded buffer, evicting oldest entries when capacity limits are reached [mcpgateway/transports/streamablehttp_transport.py:14-15]().
- **`RedisEventStore`**: Provides distributed persistence for stream events across multi-worker gateway deployments [mcpgateway/transports/redis_event_store.py:1-30]() (referenced via [mcpgateway/transports/streamablehttp_transport.py:106-106]()).

Sources: [mcpgateway/transports/streamablehttp_transport.py:1-35](), [mcpgateway/transports/redis_event_store.py:1-30]()

---

## Server-Sent Events (SSE) & WebSocket Transports

### SSE Transport
Implemented via `SSETransport` in `mcpgateway/transports/sse_transport.py` [mcpgateway/transports/sse_transport.py:86-90]() and `EventSourceResponse` [mcpgateway/transports/sse_transport.py:25-35](). Frames are formatted efficiently using pre-computed components (`_build_sse_frame`) [mcpgateway/transports/sse_transport.py:31-33](). Connection keepalive is maintained at intervals defined by gateway settings [tests/unit/mcpgateway/transports/test_sse_transport.py:161-189]().

### WebSocket Transport
Managed through `WebSocketTransport` in `mcpgateway/transports/websocket_transport.py`. It handles full-duplex communication over FastAPI `WebSocket` connections, featuring background ping/pong loops to detect broken connections and clean up resources.

Sources: [mcpgateway/transports/sse_transport.py:1-90](), [tests/unit/mcpgateway/transports/test_sse_transport.py:1-198]()

---

## MCP Proxy Client & Compatibility Helpers

When the gateway acts as a client connecting to upstream MCP servers, it uses the MCP v2 `Client` combined with the proxy client utility (`mcp_proxy_client`) and compatibility shims [mcpgateway/utils/mcp_proxy_client.py:1-50]().

### `mcp_proxy_client`
Defined in `mcpgateway/utils/mcp_proxy_client.py`, `mcp_proxy_client` yields an initialized MCP v2 `Client` connected via Streamable HTTP or legacy SSE transport [mcpgateway/utils/mcp_proxy_client.py:51-96](). It configures robust `httpx2.AsyncClient` timeouts, separating fast connection timeouts (`min(timeout, 10.0)`) from generous read timeouts (`max(timeout, 30.0)`) [mcpgateway/utils/mcp_proxy_client.py:104-116]().

### `ErrorResponseHook` and Streamable HTTP Compatibility
Because MCP 2.x transport layers can obscure raw wire responses when raising errors, `ErrorResponseHook` in `mcpgateway/utils/streamable_http_compat.py` intercepts `httpx2` responses on POST requests [mcpgateway/utils/streamable_http_compat.py:44-63](). It detects non-2xx status codes, unreadable bodies, or redirect codes (`301`, `302`, `303`, `307`, `308`) before translation [mcpgateway/utils/streamable_http_compat.py:41-93]().

Title: MCP Proxy Client and Error Response Hook Flow
```mermaid
sequenceDiagram
    participant Gateway as "GatewayProxyService"
    participant ProxyClient as "mcp_proxy_client()"
    participant Hook as "ErrorResponseHook"
    participant Upstream as "UpstreamMCPServer"

    Gateway->>ProxyClient: "async with mcp_proxy_client(url, headers) as client"
    ProxyClient->>Hook: "install(http_client)"
    ProxyClient->>Upstream: "POST /mcp (JSON-RPC request)"
    Upstream-->>Hook: "HTTP 307 Temporary Redirect (Location: ...)"
    Hook->>Hook: "_get_error() records response status & headers"
    Upstream-->>ProxyClient: "Raise SDK transport error"
    ProxyClient->>Hook: "to_transport_error(exc)"
    Hook-->>ProxyClient: "Return httpx2.HTTPStatusError"
    ProxyClient-->>Gateway: "Raise actionable transport error"
```

Sources: [mcpgateway/utils/mcp_proxy_client.py:1-131](), [mcpgateway/utils/streamable_http_compat.py:1-124]()

---

## Upstream Redirect Handling & Actionable Errors

In accordance with strict SSRF and credential isolation policies, upstream HTTP redirects (3xx status codes) are never followed automatically by the gateway's HTTP clients [tests/live_gateway/mcp/test_upstream_redirect_live.py:6-10](). 

When an upstream server returns a redirect, `ErrorResponseHook` and gateway handshake validation (`_safe_connection_error_text`) capture the `Location` header and generate actionable error messages instructing operators to update the gateway URL to the redirect target [tests/unit/mcpgateway/services/test_gateway_validation_redirects.py:61-89]().

Sources: [tests/live_gateway/mcp/test_upstream_redirect_live.py:1-177](), [tests/unit/mcpgateway/services/test_gateway_validation_redirects.py:1-160]()

---

# Page: Admin Interface

# Admin Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/manage/identity-propagation.md](docs/docs/manage/identity-propagation.md)
- [mcpgateway/admin.py](mcpgateway/admin.py)
- [mcpgateway/admin_ui/auth.js](mcpgateway/admin_ui/auth.js)
- [mcpgateway/admin_ui/gateways.js](mcpgateway/admin_ui/gateways.js)
- [mcpgateway/admin_ui/initialization.js](mcpgateway/admin_ui/initialization.js)
- [mcpgateway/admin_ui/tools.js](mcpgateway/admin_ui/tools.js)
- [mcpgateway/services/gateway_service_token_cache.py](mcpgateway/services/gateway_service_token_cache.py)
- [mcpgateway/templates/admin.html](mcpgateway/templates/admin.html)
- [tests/e2e/test_admin_apis.py](tests/e2e/test_admin_apis.py)
- [tests/unit/js/gateway.test.js](tests/unit/js/gateway.test.js)
- [tests/unit/mcpgateway/test_admin.py](tests/unit/mcpgateway/test_admin.py)

</details>



The Admin Interface provides a web-based administration dashboard for ContextForge, enabling secure management of servers, tools, resources, prompts, gateways, teams, and users [mcpgateway/admin.py:6-12, tests/unit/mcpgateway/test_admin.py:6-10](). It implements a server-rendered progressive enhancement architecture using HTMX for partial DOM updates and Alpine.js for client-side reactivity, communicating with FastAPI backend routes in `mcpgateway/admin.py` [mcpgateway/admin.py:6-17]().

---

## Architecture Overview & Code Mapping

The admin interface bridges browser-side JavaScript modules and Jinja2 templates with FastAPI route handlers and domain services. The following diagram maps user-facing features and UI script modules (`mcpgateway/admin_ui/`) to their corresponding backend route definitions (`mcpgateway/admin.py`) and service classes.

Title: "Admin Interface Component to Code Entity Mapping"
```mermaid
graph TB
    subgraph "Browser Client Space (mcpgateway/admin_ui/)"
        GatewaysJS["gateways.js<br/>viewGateway(), editGateway()"]
        ToolsJS["tools.js<br/>viewTool(), parseObjectFieldValue()"]
        AuthJS["auth.js<br/>toggleInputMask(), addAuthHeader()"]
        InitJS["initialization.js<br/>initializeCodeMirrorEditors()"]
    end

    subgraph "FastAPI Route Space (mcpgateway/admin.py)"
        AdminUIRoute["admin_ui()<br/>GET /admin"]
        GatewayRouter["admin_get_gateway()<br/>admin_add_gateway()<br/>admin_edit_gateway()"]
        ToolRouter["admin_list_tools()<br/>admin_add_tool()<br/>admin_set_tool_state()"]
        PartialRouter["admin_tools_partial_html()<br/>admin_gateways_partial_html()"]
    end

    subgraph "Service Layer Space (mcpgateway/services/)"
        GatewaySvc["GatewayService<br/>list_gateways(), test_gateway()"]
        ToolSvc["ToolService<br/>list_tools(), create_tool()"]
    end

    GatewaysJS -->|"fetchWithTimeout()"| GatewayRouter
    ToolsJS -->|"fetchWithTimeout()"| ToolRouter
    AdminUIRoute -->|"Renders"| JinjaTemplate["admin.html"]
    
    GatewayRouter --> GatewaySvc
    ToolRouter --> ToolSvc
    PartialRouter --> ToolSvc
```
Sources: [mcpgateway/admin.py:6-17](), [mcpgateway/admin_ui/gateways.js:43-55](), [mcpgateway/admin_ui/tools.js:143-155](), [mcpgateway/admin_ui/auth.js:21-69](), [mcpgateway/admin_ui/initialization.js:79-168]()

---

## Request-Response Data Flow

When an administrator interacts with the dashboard, asynchronous actions use `fetchWithTimeout` or HTMX attributes (`hx-get`, `hx-post`) to invoke endpoints defined in `mcpgateway/admin.py` [mcpgateway/admin.py:48-62](). The sequence below illustrates the end-to-end data flow when viewing a specific gateway via `viewGateway()` [mcpgateway/admin_ui/gateways.js:43-55]().

Title: "Gateway View Request-Response Sequence Flow"
```mermaid
sequenceDiagram
    participant Browser as gateways.js<br/>viewGateway()
    participant Router as mcpgateway/admin.py<br/>admin_get_gateway()
    participant Auth as mcpgateway/auth.py<br/>get_current_user()
    participant Service as GatewayService<br/>get_gateway()
    participant DB as mcpgateway/db.py<br/>SessionLocal

    Browser->>Router: GET /admin/gateways/{gatewayId}
    Router->>Auth: Depends(get_current_user)
    Auth->>DB: Query user & verify permissions
    DB-->>Auth: UserContext object
    Auth-->>Router: Authenticated User
    
    Router->>Service: GatewayService.get_gateway(gatewayId, db)
    Service->>DB: SELECT * FROM gateways WHERE id = ?
    DB-->>Service: Gateway record
    Service-->>Router: GatewayRead schema object
    
    Router-->>Browser: JSONResponse(gateway.dict())
    Note over Browser: DOM element #gateway-details populated
```
Sources: [mcpgateway/admin.py:48-62](), [mcpgateway/admin_ui/gateways.js:43-55]()

---

## Backend Router Structure (`admin.py`)

The `mcpgateway/admin.py` module houses administrative endpoints protected by RBAC dependencies and authentication middleware [mcpgateway/admin.py:6-17, 116-116]().

### Key Admin Endpoints

| Route Path | Handler Function | HTTP Method | Service Dependency | RBAC Permission |
|------------|------------------|-------------|--------------------|-----------------|
| `/admin` | `admin_ui` | GET | `SessionLocal` | Authentication required [mcpgateway/admin.py:13-16]() |
| `/admin/tools/partial` | `admin_tools_partial_html` | GET | `ToolService` | `tools:read` [mcpgateway/admin.py:116-116]() |
| `/admin/tools` | `admin_add_tool` | POST | `ToolService` | `tools:create` [mcpgateway/admin.py:116-116]() |
| `/admin/gateways/{id}` | `admin_get_gateway` | GET | `GatewayService` | `gateways:read` [mcpgateway/admin.py:116-116]() |
| `/admin/gateways` | `admin_add_gateway` | POST | `GatewayService` | `gateways:create` [mcpgateway/admin.py:116-116]() |
| `/admin/teams/partial` | `admin_teams_partial_html` | GET | `TeamManagementService` | `teams:read` [mcpgateway/admin.py:116-116]() |

Sources: [mcpgateway/admin.py:6-17, 116-116]()

---

## Client-Side JavaScript Architecture (`admin_ui/`)

The client-side scripts under `mcpgateway/admin_ui/` are organized into specialized domain modules:
- **`gateways.js`**: Manages gateway CRUD operations, detail modals, reachability checking, and tool associations [mcpgateway/admin_ui/gateways.js:43-55]().
- **`tools.js`**: Handles tool schema parsing (`parseObjectFieldValue`), schema validation, and secure tool rendering [mcpgateway/admin_ui/tools.js:100-155]().
- **`auth.js`**: Implements credential masking toggles (`toggleInputMask`) and multi-header authentication configuration (`addAuthHeader`) [mcpgateway/admin_ui/auth.js:21-75]().
- **`initialization.js`**: Initializes CodeMirror editors for JSON/text fields, tool selects, and event listener bindings [mcpgateway/admin_ui/initialization.js:79-168]().

Sources: [mcpgateway/admin_ui/gateways.js:43-55](), [mcpgateway/admin_ui/tools.js:100-134](), [mcpgateway/admin_ui/auth.js:21-75](), [mcpgateway/admin_ui/initialization.js:79-168]()

---

## CSRF Handling & Security Patterns

To protect administrative state-changing operations against Cross-Site Request Forgery, `mcpgateway/templates/admin.html` injects specialized security interceptors [mcpgateway/templates/admin.html:25-144]().

- **Fetch Wrapper**: `wrapFetchWithCsrf()` intercepts all global `window.fetch` calls, automatically evaluating if the request uses an unsafe HTTP method (POST, PUT, DELETE, PATCH) on a same-origin route, and attaches the `X-CSRF-Token` header retrieved from cookies [mcpgateway/templates/admin.html:89-116]().
- **HTMX Configuration**: HTMX is configured via `htmx:configRequest` event listeners to inject JWT authorization headers and `X-CSRF-Token` headers into every outgoing request [mcpgateway/templates/admin.html:47-62]().
- **Form Submission Interceptor**: A global `submit` event listener automatically injects a hidden `csrf_token` input field into any non-GET form submission targeting the same origin [mcpgateway/templates/admin.html:119-144]().

Sources: [mcpgateway/templates/admin.html:25-144]()

---

## Templates & Pagination System

The dashboard layout is defined in `mcpgateway/templates/admin.html` and utilizes modular partial templates for individual entities. Pagination across all data grids is powered by `pagination_controls.html` [mcpgateway/templates/pagination_controls.html:1-29](). The pagination component manages reactive state for page navigation, page size alterations (ranging from 10 to 500 items), and entity namespace scoping.

Sources: [mcpgateway/templates/admin.html:1-6](), [mcpgateway/templates/pagination_controls.html:1-46]()

---

# Page: Data Layer & Caching

# Data Layer & Caching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/manage/tuning.md](docs/docs/manage/tuning.md)
- [mcpgateway/bootstrap_db.py](mcpgateway/bootstrap_db.py)
- [mcpgateway/common/validators.py](mcpgateway/common/validators.py)
- [mcpgateway/db.py](mcpgateway/db.py)
- [mcpgateway/middleware/compression.py](mcpgateway/middleware/compression.py)
- [mcpgateway/services/completion_service.py](mcpgateway/services/completion_service.py)
- [mcpgateway/services/export_service.py](mcpgateway/services/export_service.py)
- [mcpgateway/services/import_service.py](mcpgateway/services/import_service.py)
- [tests/unit/mcpgateway/services/test_import_service.py](tests/unit/mcpgateway/services/test_import_service.py)

</details>



## Purpose and Scope

This document details the Data Layer architecture of ContextForge, covering the database schema, SQLAlchemy models, dialect adaptation, connection pooling strategies, and the multi-level caching architecture (in-memory and Redis). The data layer provides robust persistence for all MCP entities (gateways, servers, tools, resources, prompts) and supports multitenancy through team-based isolation, visibility scoping, and encrypted credential storage.

For details on service layer interactions with these data structures, see [2.2. Service Layer](). For authentication and security aspects of data access, see [2.6. Authentication & Authorization]().

Sources: [mcpgateway/db.py:1-55](), [mcpgateway/bootstrap_db.py:1-128]()

---

## Database Architecture Overview

ContextForge uses SQLAlchemy as its ORM layer, supporting **PostgreSQL** for production and **SQLite** for development and testing. Redis provides distributed caching and session state management. The engine is dynamically built via `build_engine()` in `mcpgateway/db.py`.

**Database Architecture with Code Entity Mapping**

```mermaid
graph TB
    subgraph "Application Layer"
        ToolService["ToolService<br/>mcpgateway/services/tool_service.py"]
        ServerService["ServerService<br/>mcpgateway/services/server_service.py"]
        ResourceService["ResourceService<br/>mcpgateway/services/resource_service.py"]
        GatewayService["GatewayService<br/>mcpgateway/services/gateway_service.py"]
    end
    
    subgraph "ORM Layer - mcpgateway/db.py"
        SessionLocal["SessionLocal<br/>sessionmaker factory"]
        fresh_db_session["fresh_db_session<br/>context manager"]
        Engine["build_engine<br/>from settings.database_url"]
    end
    
    subgraph "Model Layer - mcpgateway/db.py"
        Tool["ToolDbModel<br/>DbTool"]
        Server["ServerDbModel<br/>DbServer"]
        Resource["ResourceDbModel<br/>DbResource"]
        Gateway["GatewayDbModel<br/>DbGateway"]
        EmailTeam["EmailTeamDbModel<br/>EmailTeam"]
    end
    
    subgraph "Database Backends"
        PostgreSQL["PostgresEngine<br/>psycopg3"]
        SQLite["SqliteEngine<br/>check_same_thread=False"]
    end
    
    ToolService --> fresh_db_session
    ServerService --> fresh_db_session
    GatewayService --> fresh_db_session
    ResourceService --> fresh_db_session
    
    fresh_db_session --> SessionLocal
    SessionLocal --> Engine
    
    Engine --> Tool
    Engine --> Server
    Engine --> Gateway
    Engine --> EmailTeam
    
    Engine --> PostgreSQL
    Engine --> SQLite
```
Sources: [mcpgateway/db.py:67-140]()

---

## Core Database Models & Dialect Adaptation

The schema centers around primary entity types with multitenancy support through `team_id`, `owner_email`, and `visibility` fields. Relationships are managed through association tables defined within `mcpgateway/db.py`.

### Primary Entity Models

**Database Schema with Association Tables**

```mermaid
erDiagram
    Gateway ||--o{ Tool : "federates"
    Gateway ||--o{ Resource : "federates"
    Gateway ||--o{ Prompt : "federates"
    
    Server }|--|{ Tool : "server_tool_association"
    Server }|--|{ Resource : "server_resource_association"
    Server }|--|{ Prompt : "server_prompt_association"
    
    EmailTeam ||--o{ Tool : "team_id"
    EmailTeam ||--o{ Server : "team_id"
    EmailTeam ||--o{ Gateway : "team_id"
    
    Gateway {
        string id PK "UUID"
        string name "Unique name"
        string url "Endpoint"
        string transport "sse/streamable_http"
        json capabilities "MCP features"
        boolean enabled "User toggle"
    }
    
    Tool {
        string id PK "UUID"
        string name "Unique slug"
        json input_schema "JSONSchema"
        string gateway_id FK "Gateway.id"
        string team_id FK "EmailTeam.id"
        string visibility "private/team/public"
    }
    
    Resource {
        string id PK "UUID"
        string uri "Unique URI"
        string mime_type "Content type"
        string text_content "Stored content"
        string team_id FK "EmailTeam.id"
        string visibility "private/team/public"
    }
    
    EmailTeam {
        string id PK "UUID"
        string name "Team name"
        string visibility "private/public"
    }
```
Sources: [mcpgateway/db.py:30-46]()

### Dialect-Specific Adaptation
Because ContextForge supports both SQLite and PostgreSQL, connection parameters and JSON serialization features are dynamically adjusted based on the detected backend:
- **PostgreSQL**: Configures `connect_args` with TCP keep-alive settings (`keepalives=1`, `keepalives_idle=30`, `keepalives_interval=5`, `keepalives_count=5`) and `prepare_threshold` for server-side prepared statements [mcpgateway/db.py:86-96]().
- **SQLite**: Sets `check_same_thread=False` to allow pooled multi-threaded access [mcpgateway/db.py:110-112]().

Sources: [mcpgateway/db.py:67-113]()

---

## Connection Management & Pooling

ContextForge manages connection lifecycles via SQLAlchemy engines configured with connection pool attributes.

### PostgreSQL Strategy
For production PostgreSQL setups using `psycopg3`, keep-alives protect long-lived connections from being dropped by idle network firewalls, and `prepare_threshold` optimizes frequently executed queries.

### SQLite Strategy
For development and test environments, SQLite utilizes connection pooling managed by session factories (`SessionLocal`), capping `pool_size` and `max_overflow` to safe thresholds [mcpgateway/db.py:144-154]().

Sources: [mcpgateway/db.py:86-113](), [docs/docs/manage/tuning.md:20-44]()

---

## Caching Architecture: Multi-Tier Design

ContextForge implements a multi-level caching architecture to minimize database query overhead and reduce latency for high-frequency operations.

### Cache Subsystems

| Cache Component | Implementation Module | Purpose | TTL & Strategy |
|-----------------|----------------------|---------|----------------|
| `RegistryCache` | `mcpgateway/cache/registry_cache.py` | Caches tool, prompt, resource, and gateway list endpoints | Redis primary with in-memory fallback; configurable TTLs (15-300s) |
| `AuthCache` | `mcpgateway/cache/auth_cache.py` | Caches user context, memberships, and token revocation status | Thread-safe two-tier (L1 memory + L2 Redis); write-through caching |
| `ResourceCache` | `mcpgateway/cache/resource_cache.py` | Caches binary/text resource content | In-memory with TTL expiration, max size limit, and LRU eviction |
| `ToolLookupCache` | `mcpgateway/cache/tool_lookup_cache.py` | Fast name-to-ID resolution for tool invocation paths | In-memory with negative caching variants |

### Cache Invalidation & Synchronization
- **Cross-Worker Invalidation**: Cache invalidation subscribers listen to Redis pub/sub channels to purge local in-memory caches across distributed application workers when data is modified.
- **Background Expiration**: The resource cache utilizes a background asyncio cleanup task backed by a min-heap expiry queue (`_expiry_heap`) for deterministic memory bounding and cleanup [mcpgateway/cache/resource_cache.py:131-150]().

Sources: [mcpgateway/cache/resource_cache.py:118-151]()

---

## Metrics, Logging & Aggregation

The data layer integrates with observation loops to record performance metrics without blocking primary request lifecycles.

### Advisory Locks & Maintenance
In PostgreSQL environments, background maintenance and log aggregation tasks utilize non-blocking advisory locks (`pg_try_advisory_lock`) to coordinate background aggregation tasks safely across clustered instances without table contention [mcpgateway/bootstrap_db.py:131-164]().

Sources: [mcpgateway/bootstrap_db.py:131-164]()

---

## Data Flow: Entity Retrieval & Caching

This sequence diagram illustrates the resolution path from a user service call through the caching tiers to the underlying database persistence layer, mapping operations to specific code symbols.

```mermaid
sequenceDiagram
    participant User as UserOrAdminUI
    participant Service as ToolService<br/>mcpgateway/services/tool_service.py
    participant Cache as ToolLookupCache<br/>mcpgateway/cache/tool_lookup_cache.py
    participant DB as SessionLocal<br/>mcpgateway/db.py
    
    User->>Service: invoke_tool(tool_id, arguments)
    Service->>Cache: _get_tool_lookup_cache().get(tool_id)
    
    alt Cache Hit
        Cache-->>Service: CachedToolObject
    else Cache Miss
        Service->>DB: execute(select(DbTool).where(id == tool_id))
        DB-->>Service: DbToolInstance
        Service->>Cache: _get_tool_lookup_cache().set(tool_id, DbTool)
    end
    
    Service-->>User: ToolResult
```
Sources: [mcpgateway/db.py:30-55]()

---

# Page: Authentication & Authorization

# Authentication & Authorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [charts/mcp-stack/README.md](charts/mcp-stack/README.md)
- [charts/mcp-stack/values.schema.json](charts/mcp-stack/values.schema.json)
- [docs/docs/best-practices/input-validation.md](docs/docs/best-practices/input-validation.md)
- [docs/docs/manage/rbac.md](docs/docs/manage/rbac.md)
- [docs/docs/manage/sso-generic-oidc-tutorial.md](docs/docs/manage/sso-generic-oidc-tutorial.md)
- [docs/docs/manage/sso-keycloak-tutorial.md](docs/docs/manage/sso-keycloak-tutorial.md)
- [mcpgateway/middleware/auth_middleware.py](mcpgateway/middleware/auth_middleware.py)
- [mcpgateway/middleware/token_scoping.py](mcpgateway/middleware/token_scoping.py)
- [mcpgateway/routers/llmchat_router.py](mcpgateway/routers/llmchat_router.py)
- [mcpgateway/services/sso_service.py](mcpgateway/services/sso_service.py)
- [mcpgateway/utils/verify_credentials.py](mcpgateway/utils/verify_credentials.py)
- [tests/live_gateway/e2e/test_import_cross_tenant_ownership.py](tests/live_gateway/e2e/test_import_cross_tenant_ownership.py)
- [tests/live_gateway/e2e/test_token_scope_credential_precedence.py](tests/live_gateway/e2e/test_token_scope_credential_precedence.py)
- [tests/unit/mcpgateway/db/test_resource_namespacing.py](tests/unit/mcpgateway/db/test_resource_namespacing.py)
- [tests/unit/mcpgateway/middleware/test_auth_middleware.py](tests/unit/mcpgateway/middleware/test_auth_middleware.py)
- [tests/unit/mcpgateway/middleware/test_rbac.py](tests/unit/mcpgateway/middleware/test_rbac.py)
- [tests/unit/mcpgateway/middleware/test_token_scoping_credential_precedence.py](tests/unit/mcpgateway/middleware/test_token_scoping_credential_precedence.py)
- [tests/unit/mcpgateway/routers/test_llmchat_router.py](tests/unit/mcpgateway/routers/test_llmchat_router.py)
- [tests/unit/mcpgateway/services/test_sso_service.py](tests/unit/mcpgateway/services/test_sso_service.py)
- [tests/unit/mcpgateway/utils/test_external_idp_auth.py](tests/unit/mcpgateway/utils/test_external_idp_auth.py)

</details>



This page documents the authentication and authorization architecture in ContextForge, covering authentication methods, JWT verification, API token management, token scoping, RBAC enforcement, multi-tenancy isolation, and security hardening. For OAuth 2.0 flows and SSO integration, see [SSO & OAuth](#3.4). For database schema details, see [Data Layer & Caching](#2.5).

Sources: `mcpgateway/auth.py:1-62](), `mcpgateway/middleware/token_scoping.py:1-12]()

---

## Authentication Methods

ContextForge supports six authentication mechanisms, each designed for specific client types and security requirements:

| Method | Use Case | Token Type | Expiration | Revocable |
|--------|----------|------------|------------|-----------|
| **JWT Bearer** | Primary web/API auth | Session JWT | Configurable (default 60min) | Yes (via `jti`) |
| **API Tokens** | Programmatic access | Long-lived JWT | Optional | Yes |
| **Email/Password** | User registration/login | N/A (issues JWT) | N/A | N/A |
| **OAuth 2.0/OIDC** | SSO integration | OAuth access token | Per provider | Per provider |
| **Proxy Auth Headers** | Reverse proxy delegation | N/A | N/A | No |
| **HTTP Basic Auth** | Development only | N/A | N/A | No |

### Authentication Flow

The `get_current_user` dependency in `mcpgateway/auth.py` serves as the primary entry point for resolving identity from headers, cookies, and proxy trust.

Title: Authentication Resolution Flow (Code Entity Space)
```mermaid
graph TB
    subgraph "Client Request"
        Client["Client<br/>(Browser/API/MCP)"]
    end
    
    subgraph "Authentication Layer"
        AuthMiddleware["AuthContextMiddleware<br/>mcpgateway/middleware/auth_middleware.py"]
        GetCurrentUser["get_current_user()<br/>mcpgateway/auth.py"]
        VerifyCredentials["verify_credentials()<br/>mcpgateway/utils/verify_credentials.py"]
        JWTVerify["verify_jwt_token_cached()<br/>mcpgateway/utils/verify_credentials.py"]
        APILookup["_lookup_api_token_sync()<br/>mcpgateway/auth.py"]
        TokenRevoke["_check_token_revoked_sync()<br/>mcpgateway/auth.py"]
        NormalizeTeams["normalize_token_teams()<br/>mcpgateway/auth.py"]
    end
    
    subgraph "Token Sources"
        AuthHeader["Authorization: Bearer"]
        Cookie["jwt_token / access_token cookie"]
        ProxyHeader["X-Authenticated-User header"]
    end
    
    subgraph "Validation Steps"
        SignatureCheck["Signature Verification"]
        ClaimsCheck["Claims Validation<br/>(iss, aud, exp, jti)"]
        RevocationCheck["Revocation Check<br/>TokenRevocation table"]
        UserActiveCheck["User Active Status"]
        TeamResolution["Team Membership Resolution"]
    end
    
    subgraph "Output"
        UserContext["User Context<br/>UserContext / EmailUser"]
    end
    
    Client --> AuthHeader
    Client --> Cookie
    Client --> ProxyHeader

    Client --> AuthMiddleware
    AuthMiddleware --> GetCurrentUser
    
    AuthHeader --> VerifyCredentials
    Cookie --> VerifyCredentials
    ProxyHeader --> VerifyCredentials
    
    VerifyCredentials --> JWTVerify
    JWTVerify --> SignatureCheck
    SignatureCheck --> ClaimsCheck
    ClaimsCheck --> APILookup
    
    JWTVerify --> RevocationCheck
    RevocationCheck --> TokenRevoke
    
    APILookup --> UserActiveCheck
    UserActiveCheck --> NormalizeTeams
    NormalizeTeams --> TeamResolution
    TeamResolution --> UserContext
```

The `AuthContextMiddleware` runs early in the request lifecycle to extract user information from JWT tokens (cookies or Authorization headers) and stores it in `request.state.user`. This allows other middleware and route handlers to access user context. Authentication failures in this middleware are generally silent, allowing requests to proceed as unauthenticated unless a hard deny condition (e.g., revoked token) is met for API requests. Browser requests with hard deny conditions are allowed to continue to prevent breaking the browser flow.

Sources: `mcpgateway/auth.py:114-121](), `mcpgateway/utils/verify_credentials.py:105-180](), `mcpgateway/middleware/auth_middleware.py:117-162](), `tests/unit/mcpgateway/middleware/test_auth_middleware.py:50-76](), `tests/unit/mcpgateway/middleware/test_auth_middleware.py:78-101]()

---

## JWT Authentication

JWT tokens are the primary authentication mechanism. The system uses RS256 or HS256 signing, enforces strict claim validation, and implements request-level caching.

### JWT Payload Structure

The `_create_jwt_token` function in `mcpgateway/utils/create_jwt_token.py` generates tokens with standard and custom claims:

```json
{
  "sub": "user@example.com",
  "iss": "mcpgateway",
  "aud": "mcpgateway-api",
  "iat": 1609459200,
  "exp": 1609462800,
  "jti": "550e8400-e29b-41d4-a716-446655440000",
  "user": {
    "email": "user@example.com",
    "full_name": "Alice Developer",
    "is_admin": false,
    "auth_provider": "local"
  },
  "token_use": "session",
  "teams": ["team-abc", "team-xyz"],
  "scopes": {
    "server_id": "server-123",
    "permissions": ["tools.read", "tools.execute"],
    "ip_restrictions": ["10.0.0.0/8"],
    "time_restrictions": {}
  }
}
```

Sources: `mcpgateway/utils/create_jwt_token.py:82-159]()

### JWT Verification Flow

The `verify_jwt_token_cached` function implements request-level caching to avoid redundant signature verification.

Title: JWT Verification and Caching (Code Entity Space)
```mermaid
graph LR
    Request["FastAPI Request"]
    CacheCheck{"request.state<br/>._jwt_verified_payload?"}
    VerifyJWT["verify_jwt_token()<br/>mcpgateway/utils/verify_credentials.py"]
    CacheWrite["Store in request.state"]
    Return["Return Payload"]
    
    Request --> CacheCheck
    CacheCheck -->|"Cache Hit"| Return
    CacheCheck -->|"Cache Miss"| VerifyJWT
    VerifyJWT --> CacheWrite
    CacheWrite --> Return
```

Sources: `mcpgateway/utils/verify_credentials.py:166-239]()

### Token Validation Rules

JWT verification enforces policies defined in configuration:

| Setting | Environment Variable | Default | Impact |
|---------|---------------------|---------|--------|
| `require_token_expiration` | `REQUIRE_TOKEN_EXPIRATION` | `false` | Reject tokens without `exp` claim |
| `require_jti` | `REQUIRE_JTI` | `false` | Require `jti` for revocation support |
| `jwt_audience_verification` | `JWT_AUDIENCE_VERIFICATION` | `true` | Verify `aud` claim matches config |
| `jwt_issuer_verification` | `JWT_ISSUER_VERIFICATION` | `true` | Verify `iss` claim matches config |
| `validate_token_environment` | `VALIDATE_TOKEN_ENVIRONMENT` | `false` | Reject cross-environment tokens |

Sources: `mcpgateway/utils/verify_credentials.py:54-150]()

---

## API Token Authentication

API tokens are long-lived JWT tokens managed by the `TokenCatalogService`. They are stored as SHA256 hashes in the `EmailApiToken` database table.

### API Token Creation Flow

Title: API Token Lifecycle
```mermaid
sequenceDiagram
    participant Client
    participant TokenRouter as "API Router<br/>mcpgateway/routers/tokens.py"
    participant TokenCatalog as "TokenCatalogService<br/>mcpgateway/services/token_catalog_service.py"
    participant CreateJWT as "_create_jwt_token()<br/>mcpgateway/utils/create_jwt_token.py"
    participant Database as "EmailApiToken table"
    
    Client->>TokenRouter: POST /tokens<br/>{name, scope, expires_at}
    TokenRouter->>TokenCatalog: create_token(user_email, name, scope)
    TokenCatalog->>CreateJWT: _create_jwt_token(data, scopes)
    CreateJWT-->>TokenCatalog: Signed JWT
    TokenCatalog->>TokenCatalog: SHA256 hash of JWT
    TokenCatalog->>Database: INSERT EmailApiToken<br/>(token_hash, jti, scope, user_email)
    Database-->>TokenCatalog: Token record created
    TokenCatalog-->>TokenRouter: {token, metadata}
    TokenRouter-->>Client: {access_token, token_id}
```

Sources: `mcpgateway/services/token_catalog_service.py:187-356](), `mcpgateway/utils/create_jwt_token.py:82-175]()

### Token Scoping

The `TokenScope` class encapsulates fine-grained access control:

| Scope Field | Type | Purpose |
|------------|------|---------|
| `server_id` | `Optional[str]` | Restrict token to specific virtual server |
| `permissions` | `List[str]` | Explicit permission grants |
| `ip_restrictions` | `List[str]` | IP/CIDR allowlist |
| `time_restrictions` | `dict` | Time-based access windows |

Sources: `mcpgateway/services/token_catalog_service.py:43-186]()

---

## Token Scoping Middleware

The `TokenScopingMiddleware` enforces token-level access restrictions before requests reach route handlers. It uses compiled regex patterns (`_PERMISSION_PATTERNS`) to map routes to required permissions.

### Token Scoping Architecture

Title: Middleware Authorization Checks
```mermaid
graph TB
    subgraph "Middleware Chain"
        Request["Incoming Request"]
        TokenMiddleware["TokenScopingMiddleware<br/>mcpgateway/middleware/token_scoping.py"]
        RBACMiddleware["RBAC Middleware"]
        Handler["Route Handler"]
    end
    
    subgraph "Scope Checks"
        ExtractScopes["_extract_token_scopes()<br/>Parse JWT payload"]
        ServerScope["_check_server_restriction()<br/>Validate server_id claim"]
        PermScope["_check_permission_restrictions()<br/>Match route to permission"]
        IPScope["_check_ip_restrictions()<br/>Validate client IP"]
    end
    
    subgraph "Permission Map"
        PatternMatch["_PERMISSION_PATTERNS<br/>mcpgateway/middleware/token_scoping.py"]
    end
    
    Request --> TokenMiddleware
    TokenMiddleware --> ExtractScopes
    ExtractScopes --> ServerScope
    ServerScope --> PermScope
    PermScope --> PatternMatch
    
    PermScope -->|"Pass"| RBACMiddleware
    PermScope -->|"Deny"| Response403["403 Forbidden"]
    RBACMiddleware --> Handler
```

Sources: `mcpgateway/middleware/token_scoping.py:52-130](), `mcpgateway/middleware/token_scoping.py:324-450]()

---

## Authorization & RBAC

ContextForge implements a dual-layer authorization system where Layer 1 validates token scoping and Layer 2 (`RBACMiddleware` / `@require_permission`) performs fine-grained method-level permission checks.

### RBAC Architecture

Title: Dual-Layer Authorization (Token + RBAC)
```mermaid
graph TB
    subgraph "RBAC Layer"
        Handler["Route Handler<br/>@require_permission()"]
        PermChecker["PermissionChecker<br/>mcpgateway/middleware/rbac.py"]
        PermService["PermissionService"]
    end
    
    subgraph "Permission Resolution"
        CheckAdmin["check_permission()"]
        AdminBypass{"is_admin=true?"}
        QueryRoles["Query UserRole table"]
        ScopeMatch["token_scope_grants()<br/>mcpgateway/middleware/rbac.py"]
    end
    
    Handler --> PermChecker
    PermChecker --> PermService
    PermService --> CheckAdmin
    CheckAdmin --> AdminBypass
    AdminBypass -->|"Yes"| AllowAccess["Allow"]
    AdminBypass -->|"No"| QueryRoles
    
    QueryRoles --> ScopeMatch
    ScopeMatch -->|"Match"| AllowAccess
    ScopeMatch -->|"No Match"| DenyAccess["403 Forbidden"]
```

The `docs/docs/manage/rbac.md` documentation outlines the built-in RBAC roles and their permissions. For example, `platform_admin` has global access (`["*"]`), while `team_admin` has extensive permissions within a team scope. New users are automatically assigned roles like `platform_viewer` (global read-only) and `team_admin` (for their personal team).

Sources: `mcpgateway/middleware/rbac.py:55-135](), `mcpgateway/services/permission_service.py:100-200](), `docs/docs/manage/rbac.md:61-101]()

### RPC Method Permissions

The `_ensure_rpc_permission` logic maps MCP protocol methods to required permissions. For example, the `/rpc` endpoint, which multiplexes various operations, is gated by `Permissions.SERVERS_USE` at the transport level, with fine-grained RBAC enforced downstream. Similarly, `/protocol/completion/complete` requires `Permissions.TOOLS_READ`.

| Method | Required Permission |
|--------|---------------------|
| `tools/list` | `tools.read` |
| `tools/call` | `tools.execute` |
| `resources/list` | `resources.read` |
| `prompts/get` | `prompts.read` |
| `protocol/completion/complete` | `tools.read` |
| `rpc` | `servers.use` |
| `sse` | `servers.use` |
| `mcp` | `servers.use` |

Sources: `mcpgateway/middleware/token_scoping.py:97-118]()

---

## Multi-Tenancy & Team Isolation

Multi-tenancy is enforced via team-based isolation. The `resolve_session_teams` and `normalize_token_teams` functions resolve user team memberships and scopes.

### Team Membership Resolution

Title: Team Scoping and Multi-Tenancy
```mermaid
sequenceDiagram
    participant Auth as "get_current_user()"
    participant ResolveTeams as "resolve_session_teams()<br/>mcpgateway/auth.py"
    participant DB as "EmailTeamMember table"
    
    Auth->>ResolveTeams: Resolve teams for user
    ResolveTeams->>DB: SELECT team_id WHERE user_email=...
    DB-->>ResolveTeams: Team membership rows
    ResolveTeams-->>Auth: list[str] team IDs
```

Sources: `mcpgateway/auth.py:40-44](), `mcpgateway/auth.py:304-354]()

---

## Token Revocation

Revocation is managed via the `TokenRevocation` database table. When a token is revoked, its unique identifier (`jti`) is added to the blacklist table.

### Revocation Check

The `_check_token_revoked_sync` function queries the database to verify if a token's JWT ID has been invalidated.

```python
def _check_token_revoked_sync(jti: str) -> bool:
    with fresh_db_session() as db:
        from mcpgateway.db import TokenRevocation
        result = db.execute(select(TokenRevocation).where(TokenRevocation.jti == jti))
        return result.scalar_one_or_none() is not None
```

Sources: `mcpgateway/auth.py:56-58](), `mcpgateway/services/token_catalog_service.py:478-534]()

---

## SSO and External IDP Authentication

ContextForge supports Single Sign-On (SSO) via OAuth 2.0 and OpenID Connect (OIDC) providers. This allows integration with identity providers like Keycloak, Auth0, and others.

### External Bearer Token Authentication

When `SSO_API_TOKEN_AUTH_ENABLED` is `true`, ContextForge can accept bearer tokens issued by trusted SSO providers. The `SSOProvider` database table includes `trusted_for_api_auth` and `api_audience` fields to configure which external tokens are accepted. The `resolve_trusted_provider_by_issuer` function in `mcpgateway/services/sso_service.py` is responsible for looking up trusted providers based on the token's issuer claim. This lookup is cached to prevent repeated database scans.

Title: External IDP Bearer Token Flow
```mermaid
sequenceDiagram
    participant Client
    participant Gateway as "ContextForge Gateway"
    participant SSOService as "SSOService<br/>mcpgateway/services/sso_service.py"
    participant DB as "SSOProvider table"
    
    Client->>Gateway: API Request with Bearer Token (from external IDP)
    Gateway->>SSOService: verify_jwt_token_cached(token)
    SSOService->>SSOService: Extract 'iss' claim from token
    SSOService->>SSOService: resolve_trusted_provider_by_issuer(iss)
    SSOService->>DB: Query SSOProvider for trusted issuer (cached)
    DB-->>SSOService: Trusted SSOProvider config (if found)
    SSOService->>SSOService: Validate token signature using JWKS from provider
    SSOService->>SSOService: Validate 'aud' claim against api_audience
    SSOService-->>Gateway: Verified JWT payload
    Gateway->>Gateway: Continue with authorization (token scoping, RBAC)
```

The `_NoRedirectPyJWKClient` class in `mcpgateway/services/sso_service.py` is a custom `PyJWKClient` that fetches JWKS data using `httpx` with `follow_redirects=False`. This prevents SSRF redirect bypasses that could occur with `urllib.request.urlopen`.

Sources: `mcpgateway/services/sso_service.py:51-75](), `mcpgateway/services/sso_service.py:2720](), `tests/unit/mcpgateway/utils/test_external_idp_auth.py:22-25](), `tests/unit/mcpgateway/utils/test_external_idp_auth.py:36-44](), `tests/unit/mcpgateway/utils/test_external_idp_auth.py:127-138](), `tests/unit/mcpgateway/utils/test_external_idp_auth.py:162-181]()

---

## Internal MCP Transport Authentication

ContextForge uses a trusted internal transport bridge for Python ↔ Rust sidecar communication.

### Trust Header Derivation

Internal requests are secured using an HMAC-SHA256 signature combining a shared encryption secret and a known context string.

```python
_INTERNAL_MCP_PATH_PREFIX = "/_internal/mcp"
_INTERNAL_MCP_RUNTIME_HEADER = "x-contextforge-mcp-runtime"
_INTERNAL_MCP_RUNTIME_AUTH_HEADER = "x-contextforge-mcp-runtime-auth"
_INTERNAL_MCP_RUNTIME_AUTH_CONTEXT = "contextforge-internal-mcp-runtime-v1"
```

Sources: `mcpgateway/middleware/token_scoping.py:30-40](), `tests/unit/mcpgateway/middleware/test_token_scoping.py:30-38]()

---

# Page: Multi-Tenancy & Team Management

# Multi-Tenancy & Team Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/architecture/multitenancy.md](docs/docs/architecture/multitenancy.md)
- [docs/docs/howto/rbac-tool-authorization.md](docs/docs/howto/rbac-tool-authorization.md)
- [docs/docs/manage/sso-entra-role-mapping.md](docs/docs/manage/sso-entra-role-mapping.md)
- [docs/docs/manage/sso-microsoft-entra-id-tutorial.md](docs/docs/manage/sso-microsoft-entra-id-tutorial.md)
- [mcpgateway/services/dataplane_publisher/dataplane_publisher.py](mcpgateway/services/dataplane_publisher/dataplane_publisher.py)
- [mcpgateway/services/dataplane_publisher/db_loader.py](mcpgateway/services/dataplane_publisher/db_loader.py)
- [mcpgateway/services/email_auth_service.py](mcpgateway/services/email_auth_service.py)
- [mcpgateway/services/server_service.py](mcpgateway/services/server_service.py)
- [mcpgateway/services/team_management_service.py](mcpgateway/services/team_management_service.py)
- [tests/unit/mcpgateway/services/test_dataplane_publisher.py](tests/unit/mcpgateway/services/test_dataplane_publisher.py)

</details>



## Purpose & Scope

This page documents ContextForge's multi-tenancy system, which provides team-based isolation and access control for all entities in the platform. The system enables organizations to securely share a single ContextForge instance while maintaining strict data boundaries between teams. Every user, gateway, tool, resource, prompt, server, and agent can be scoped to a specific team or made available across teams through visibility controls [docs/docs/architecture/multitenancy.md:1-18]().

For authentication mechanisms, see [Authentication & Authorization](./2.6). For role-based permission enforcement, see the RBAC sections in [Authentication & Authorization](./2.6) [docs/docs/manage/rbac.md:1-15]().

Sources: [docs/docs/architecture/multitenancy.md:1-18](), [docs/docs/manage/rbac.md:1-15](), [mcpgateway/services/team_management_service.py:1-20]()

---

## Core Team Architecture

### Team Data Model

The multi-tenancy system is built on primary database models defined in `mcpgateway/db.py`.

**EmailTeam Table** [mcpgateway/db.py:1880-1959]():
```python
class EmailTeam(Base):
    __tablename__ = "email_teams"
    
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: uuid.uuid4().hex)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    slug: Mapped[str] = mapped_column(String(255), nullable=False, unique=True, index=True)
    description: Mapped[Optional[str]] = mapped_column(Text)
    visibility: Mapped[str] = mapped_column(String(50), default="private", nullable=False)
    is_personal: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    max_members: Mapped[Optional[int]] = mapped_column(Integer)
    created_by: Mapped[str] = mapped_column(String(255), ForeignKey("email_users.email"), nullable=False)
```

**EmailTeamMember Table** [mcpgateway/db.py:1962-2013]():
```python
class EmailTeamMember(Base):
    __tablename__ = "email_team_members"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    team_id: Mapped[str] = mapped_column(String(64), ForeignKey("email_teams.id", ondelete="CASCADE"))
    user_email: Mapped[str] = mapped_column(String(255), ForeignKey("email_users.email", ondelete="CASCADE"))
    role: Mapped[str] = mapped_column(String(50), default="member", nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
```

### Team Type Classification & Code Entity Mapping

```mermaid
graph TB
    EmailTeam["EmailTeam (mcpgateway/db.py)"]
    
    subgraph "Personal Teams"
        PersonalTeam["Personal Team<br/>is_personal=True<br/>slug='personal-{email_prefix}'"]
        PersonalOwner["Single Owner<br/>Automatic Creation<br/>Private Workspace"]
    end
    
    subgraph "Organizational Teams"
        OrgTeam["Organizational Team<br/>is_personal=False<br/>Custom slug"]
        MultiMember["Multiple Members<br/>Role Hierarchy<br/>Shared Resources"]
    end
    
    EmailTeam --> PersonalTeam
    EmailTeam --> OrgTeam
    
    PersonalTeam --> PersonalOwner
    OrgTeam --> MultiMember
    
    PersonalOwner -.->|"1:1 relationship"| EmailUser["EmailUser (mcpgateway/db.py)"]
    MultiMember -.->|"N:M relationship"| TeamMembers["EmailTeamMember (mcpgateway/db.py)"]
```
Sources: [mcpgateway/db.py:1880-2013](), [mcpgateway/services/team_management_service.py:1-90](), [docs/docs/architecture/multitenancy.md:52-92]()

---

## Team Membership & Roles

### Membership Model & Code Entity Bridge

Team membership is managed through the `EmailTeamMember` join table and the `TeamManagementService` class.

```mermaid
graph LR
    subgraph "Code Entities and Services"
        Service["TeamManagementService (mcpgateway/services/team_management_service.py)"]
        Router["teams_router (mcpgateway/routers/teams.py)"]
        InvitationSvc["TeamInvitationService (mcpgateway/services/team_invitation_service.py)"]
    end
    
    subgraph "Database Tables"
        User["EmailUser (mcpgateway/db.py)"]
        Member["EmailTeamMember (mcpgateway/db.py)"]
        Team["EmailTeam (mcpgateway/db.py)"]
        Invite["EmailTeamInvitation (mcpgateway/db.py)"]
    end

    Router -->|Calls methods| Service
    Router -->|Handles invites| InvitationSvc
    Service -->|Queries/Updates| Member
    Service -->|Queries/Updates| Team
    InvitationSvc -->|Creates/Verifies| Invite
    User -->|Has memberships| Member
    Team -->|Contains members| Member
```
Sources: [mcpgateway/services/team_management_service.py:1-200](), [mcpgateway/routers/teams.py:80-140](), [mcpgateway/services/team_invitation_service.py:81-125]()

### Role Permission Matrix

The system distinguishes between **Team Membership Levels** (owner, admin, member) and **RBAC Roles** (`platform_admin`, `team_admin`, `developer`, `viewer`) [docs/docs/architecture/multitenancy.md:214-229]().

| Operation | Team Owner | Team Admin | Team Member | Platform Admin (RBAC) |
|-----------|------------|------------|-------------|-----------------------|
| View team resources | ✓ | ✓ | ✓ | ✓ |
| Create resources in team | ✓ | ✓ | ✓ | ✓ |
| Manage team settings | ✓ | ✓ | ✗ | ✓ |
| Manage membership | ✓ | ✓ | ✗ | ✓ |
| Delete team | ✓ | ✗ | ✗ | ✓ |

The permission subsystem handles the mapping of RBAC roles to specific permissions. For example, `team_admin` has permissions like `teams.manage_members` and `tools.create` within their team scope [tests/unit/mcpgateway/services/test_rbac_permission_matrix.py:40-83]().

Sources: [docs/docs/architecture/multitenancy.md:214-229](), [mcpgateway/routers/teams.py:77-140](), [tests/unit/mcpgateway/services/test_rbac_permission_matrix.py:38-168]()

### Join Request Workflow

Users can request to join public teams via `EmailTeamJoinRequest` [mcpgateway/db.py:2016-2046]().

```mermaid
stateDiagram-v2
    [*] --> Pending: "User submits join request via teams_router"
    Pending --> Approved: "Owner/Admin approves in TeamManagementService"
    Pending --> Rejected: "Owner/Admin rejects"
    
    Approved --> ActiveMember: "Add EmailTeamMember record"
    Rejected --> [*]
    
    ActiveMember --> Deactivated: "Owner/Admin removes member"
```
Sources: [mcpgateway/services/team_management_service.py:640-827](), [mcpgateway/routers/teams.py:445-630]()

---

## Visibility Scoping & Dataplane Projection

### Three-Level Visibility Model

Entities implement visibility levels to control access [docs/docs/manage/rbac.md:140-160]():

1. **`public`**: Accessible to all authenticated users.
2. **`team`**: Accessible only to members of the associated `team_id`.
3. **`private`**: Accessible only to the `owner_email`.

### Dataplane Loader & Visibility Projection

In the dataplane publisher subsystem, `load_db_data()` and `load_users()` query database tables to project user routing scopes and visibility indexes [mcpgateway/services/dataplane_publisher/db_loader.py:48-111]().

```mermaid
graph TB
    subgraph "Database Tables"
        DbUser["EmailUser"]
        DbTeamMember["EmailTeamMember"]
        DbServer["Server"]
        DbGateway["Gateway"]
    end
    
    subgraph "Dataplane Modules"
        Loader["load_db_data() (mcpgateway/services/dataplane_publisher/db_loader.py)"]
        LoadUsers["load_users() (mcpgateway/services/dataplane_publisher/db_loader.py)"]
        VisIndex["VisibilityIndex.build() (mcpgateway/services/dataplane_publisher/models.py)"]
    end

    DbUser --> LoadUsers
    DbTeamMember --> LoadUsers
    LoadUsers --> Loader
    DbServer --> VisIndex
    DbGateway --> VisIndex
    VisIndex --> Loader
```
Sources: [mcpgateway/services/dataplane_publisher/db_loader.py:48-111](), [mcpgateway/services/dataplane_publisher/models.py:1-60]()

---

## Personal Teams

Every user receives a personal team upon registration (if `PERSONAL_TEAM_AUTO_CREATE=true`) [docs/docs/architecture/multitenancy.md:52-92]().

**Personal Team Properties**:
- **Slug**: `personal-{email_prefix}` [mcpgateway/services/team_management_service.py:352-485]().
- **Flag**: `is_personal=True` [mcpgateway/db.py:1915]().
- **Ownership**: User is set as the initial `owner` [docs/docs/architecture/multitenancy.md:69]().

Sources: [mcpgateway/services/team_management_service.py:352-485](), [mcpgateway/db.py:1880-1959](), [docs/docs/architecture/multitenancy.md:52-92]()

---

## Team Management Service & Validation

The `TeamManagementService` provides business logic for team operations, while utility functions like `_validate_server_team_assignment()` enforce team assignment rules during server updates [mcpgateway/services/team_management_service.py:207-223](), [mcpgateway/services/server_service.py:141-167]().

### Key Methods & Validators

- **`create_team()` / `create_team_with_members()`**: Handles slugification and initial membership seeding [mcpgateway/services/team_management_service.py:227-350]().
- **`add_member_to_team()`**: Validates capacity via `check_team_member_capacity()` [mcpgateway/services/team_management_service.py:486-510]().
- **`_validate_server_team_assignment()`**: Validates that target teams exist and caller holds appropriate team ownership when updating server visibility [mcpgateway/services/server_service.py:141-167]().
- **`get_user_team_count()`**: Counts active team memberships for a given user email [mcpgateway/services/team_management_service.py:82-92]().

Sources: [mcpgateway/services/team_management_service.py:82-223](), [mcpgateway/services/server_service.py:141-167]()

---

## API Integration

### Team Router Endpoints

FastAPI routes are defined in `mcpgateway/routers/teams.py` [mcpgateway/routers/teams.py:69-71]().

| Endpoint | Method | Permission | Description |
|----------|--------|------------|-------------|
| `/teams/` | POST | `teams.create` | Create a new team [mcpgateway/routers/teams.py:77-78]() |
| `/teams/` | GET | `teams.read` | List visible teams [mcpgateway/routers/teams.py:142-143]() |
| `/teams/{id}` | GET | `teams.read` | Get team details [mcpgateway/routers/teams.py:230-231]() |
| `/teams/{id}/members` | POST | `teams.manage_members` | Add a member [mcpgateway/routers/teams.py:330-331]() |
| `/teams/{id}/join-requests` | POST | `teams.join` | Request to join [mcpgateway/routers/teams.py:445-446]() |

Sources: [mcpgateway/routers/teams.py:1-600]()

---

## Security Invariants

1. **Default Deny**: Public-only tokens (`token_teams=[]`) suppress admin bypass and restrict access to public resources only [mcpgateway/services/permission_service.py:126-129]().
2. **Layer 2 Isolation**: Permission checks are scoped by team context. Even if a user is an admin, a token restricted to `team-A` cannot perform `admin.*` actions on the platform unless explicitly permitted [mcpgateway/services/permission_service.py:123-133]().
3. **Capacity Limits**: `check_team_member_capacity` prevents exceeding member limits [mcpgateway/services/team_management_service.py:188-205]().
4. **Admin Bypass**: Global platform admins (`is_admin: true`) can bypass standard permission checks unless a restricted token scope is present [mcpgateway/services/permission_service.py:131-133]().

Sources: [mcpgateway/services/permission_service.py:123-166](), [mcpgateway/services/team_management_service.py:188-205]()

---

# Page: Session Management & Event Service

# Session Management & Event Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mcpgateway/transports/streamablehttp_transport.py](mcpgateway/transports/streamablehttp_transport.py)
- [tests/live_gateway/mcp/test_server_info_stamp.py](tests/live_gateway/mcp/test_server_info_stamp.py)
- [tests/unit/mcpgateway/transports/test_streamablehttp_transport.py](tests/unit/mcpgateway/transports/test_streamablehttp_transport.py)

</details>



This page documents the components responsible for managing client sessions, pooling upstream MCP connections, storing events for resumability, and delivering debounced MCP protocol notifications within the gateway.

**Scope:** `mcpgateway/cache/session_registry.py`, `mcpgateway/services/session_affinity.py`, `mcpgateway/transports/streamablehttp_transport.py`, `mcpgateway/transports/redis_event_store.py`, `mcpgateway/translate.py`, and related transport components.

---

## Component Map

**Session & Event Component Architecture (Code Entity Space)**

```mermaid
graph TD
    SSERoute["\"SSE Route (/sse, /rpc)\""] --> SessionRegistry["\"SessionRegistry (mcpgateway/cache/session_registry.py)\""]
    StreamableRoute["\"Streamable HTTP Route (/mcp)\""] --> SessionManager["\"SessionManagerWrapper (mcpgateway/transports/streamablehttp_transport.py)\""]
    AffinityService["\"SessionAffinity (mcpgateway/services/session_affinity.py)\""] --> RedisClient["\"Redis Client / pubsub\""]

    SessionRegistry -->|"memory"| MemBackend["\"dict._sessions (in-process)\""]
    SessionRegistry -->|"redis"| RedisBackend["\"Redis SETEX/PUBLISH/SUBSCRIBE\""]
    SessionRegistry -->|"database"| DBBackend["\"SessionRecord (SQLAlchemy)\""]

    StreamManager --> EventStore["\"InMemoryEventStore / RedisEventStore\""]
    StdIOEndpoint["\"StdIOEndpoint (mcpgateway/translate.py)\""] --> PubSub["\"_PubSub (mcpgateway/translate.py)\""]
```

Sources: [mcpgateway/cache/session_registry.py:1-48](), [mcpgateway/services/session_affinity.py:1-21](), [mcpgateway/transports/streamablehttp_transport.py:10-31](), [mcpgateway/translate.py:186-188]()

---

## SessionRegistry & Multi-Backend Session Storage

`SessionRegistry` in [mcpgateway/cache/session_registry.py]() manages the lifecycle of SSE and streamable client sessions. It is the authoritative registry for tracking live sessions, associated transport objects, and distributed worker state.

### Inheritance and Backends

`SessionRegistry` extends `SessionBackend` [mcpgateway/cache/session_registry.py:106-133](). `SessionBackend.__init__` configures the backend type at instantiation [mcpgateway/cache/session_registry.py:135-180]().

| Backend | Storage | Use Case |
|---|---|---|
| `memory` | `dict._sessions` in-process | Single-worker / development [mcpgateway/cache/session_registry.py:14-14]() |
| `redis` | `SETEX` / `EXISTS` / `DELETE` + pub/sub | Multi-worker horizontal scaling [mcpgateway/cache/session_registry.py:15-15]() |
| `database` | `SessionRecord` via SQLAlchemy | Multi-worker without Redis [mcpgateway/cache/session_registry.py:16-16]() |
| `none` | No-op | Testing, disabled tracking [mcpgateway/cache/session_registry.py:150-150]() |

**SessionRegistry Backend Flow**

```mermaid
flowchart LR
    init["\"SessionBackend.__init__()\""] --> choice{"\"backend type\""}
    choice -->|"memory"| mem["\"dict._sessions storage\""]
    choice -->|"redis"| redis["\"Redis SETEX + PubSub\""]
    choice -->|"database"| db["\"SessionRecord SQLAlchemy\""]
    choice -->|"none"| none["\"No-op disabled tracking\""]
```

Sources: [mcpgateway/cache/session_registry.py:106-180]()

---

## Session Affinity & Multi-Worker Routing

`SessionAffinity` in [mcpgateway/services/session_affinity.py]() implements multi-worker session affinity for downstream MCP sessions (`Mcp-Session-Id`), keeping each session pinned to a specific gateway worker across horizontal-scale deployments [mcpgateway/services/session_affinity.py:6-12]().

**Worker Affinity & Routing Architecture (Code Entity Space)**

```mermaid
graph TD
    Client["\"Client Request\""] --> GunicornWorker["\"Gunicorn Worker Process (get_worker_id)\""]
    GunicornWorker --> Affinity["\"SessionAffinity (services/session_affinity.py)\""]
    Affinity --> RedisMap["\"Redis Session-Owner Map\""]
    Affinity --> Forwarder["\"forward_to_owner() / forward_request_to_owner()\""]
    Forwarder --> Loopback["\"post_rpc_in_process()\""]
```

Sources: [mcpgateway/services/session_affinity.py:65-76](), [mcpgateway/services/session_affinity.py:51-53]()

---

## Event Stores & Stream Resumption

Streamable HTTP and SSE transports leverage event store implementations to buffer events, allowing clients to resume streams via stream identifiers or `Last-Event-ID` headers [mcpgateway/transports/streamablehttp_transport.py:10-15]().

### InMemoryEventStore and RedisEventStore

- `InMemoryEventStore`: Maintains an in-memory ring buffer or dictionary of events per stream, handling eviction when per-stream maximum sizes are reached [tests/unit/mcpgateway/transports/test_streamablehttp_transport.py:11-14]().
- `RedisEventStore`: Provides persistent, distributed event storage backed by Redis streams or keys for multi-node deployments [mcpgateway/transports/redis_event_store.py:1-30]().

**Event Store Resumption Flow**

```mermaid
sequenceDiagram
    participant Client as "\"MCP Client\""
    participant Transport as "\"StreamableHTTPTransport\""
    participant Store as "\"EventStore (InMemory/Redis)\""
    
    Client->>Transport: "Request with Last-Event-ID"
    Transport->>Store: "replay_events(stream_id, last_event_id)"
    Store-->>Transport: "Buffered Event Entries"
    Transport-->>Client: "Stream Resumed / Replayed Events"
```

Sources: [mcpgateway/transports/streamablehttp_transport.py:10-15](), [tests/unit/mcpgateway/transports/test_streamablehttp_transport.py:11-14](), [mcpgateway/transports/redis_event_store.py:1-30]()

---

## Event Stores & Transport Translation

The translation module `mcpgateway/translate.py` provides bidirectional bridging between different MCP transport protocols (stdio, SSE, and streamable HTTP) [mcpgateway/translate.py:7-18]().

### StdIOEndpoint and PubSub

- `_PubSub`: Implements a lightweight in-process fan-out mechanism with one `asyncio.Queue` per subscriber [mcpgateway/translate.py:186-188]().
- `StdIOEndpoint`: Manages subprocess execution for stdio MCP servers, pumping stdout and writing to stdin with support for dynamic environment variables [tests/unit/mcpgateway/test_translate_stdio_endpoint.py:6-8]().

Sources: [mcpgateway/translate.py:186-188](), [tests/unit/mcpgateway/test_translate_stdio_endpoint.py:6-8]()

---

## Configuration Reference

The following settings govern session management and event services:

| Setting | Default | Effect |
|---|---|---|
| `sse_keepalive_interval` | `30` | SSE keepalive frame interval in seconds [mcpgateway/translate.py:166-170]() |
| `sse_keepalive_enabled` | `True` | Whether to send SSE keepalive frames [mcpgateway/translate.py:167-171]() |

Sources: [mcpgateway/translate.py:163-176]()

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/plugin-integration-required.yml](.github/workflows/plugin-integration-required.yml)
- [docs/docs/api/plugin-bindings-api.md](docs/docs/api/plugin-bindings-api.md)
- [docs/docs/architecture/plugins.md](docs/docs/architecture/plugins.md)
- [mcpgateway/plugins/__init__.py](mcpgateway/plugins/__init__.py)
- [mcpgateway/plugins/gateway_plugin_manager.py](mcpgateway/plugins/gateway_plugin_manager.py)
- [plugins/config.yaml](plugins/config.yaml)
- [tests/integration/test_plugin_runtime_redis.py](tests/integration/test_plugin_runtime_redis.py)
- [tests/integration/test_rate_limiter_per_server.py](tests/integration/test_rate_limiter_per_server.py)
- [tests/unit/mcpgateway/plugins/test_gateway_plugin_manager.py](tests/unit/mcpgateway/plugins/test_gateway_plugin_manager.py)
- [tests/unit/mcpgateway/plugins/test_plugin_runtime_management.py](tests/unit/mcpgateway/plugins/test_plugin_runtime_management.py)

</details>



## Purpose & Scope
This page documents the plugin architecture within ContextForge [docs/docs/architecture/plugins.md:1-10](). The plugin system provides pluggable middleware processing for MCP operations (tool invocation, prompt retrieval, and resource access) [docs/docs/architecture/plugins.md:7-47](). It details hook points, the `GatewayTenantPluginManagerFactory` [mcpgateway/plugins/gateway_plugin_manager.py:68-102](), the CPEX external plugin framework, runtime state management via Redis pub/sub [mcpgateway/plugins/__init__.py:40-100](), and the Tool Plugin Bindings API [docs/docs/api/plugin-bindings-api.md:1-10]().

Sources: [docs/docs/architecture/plugins.md:1-47](), [mcpgateway/plugins/gateway_plugin_manager.py:68-102](), [mcpgateway/plugins/__init__.py:40-100]()

---

## Plugin Architecture & Hook Points

The plugin system implements a hook-based middleware pipeline where plugins intercept request and response payloads across different lifecycle stages [docs/docs/architecture/plugins.md:41-47]().

### Lifecycle Hook Points

| Category | Hook Name | Timing | Purpose |
|----------|-----------|--------|---------|
| **Tools** | `tool_pre_invoke` | Before execution | Input validation, PII masking, Rate limiting [docs/docs/using/plugins/plugins.md:18-47]() |
| | `tool_post_invoke` | After execution | Output sanitization, Telemetry, Caching [docs/docs/using/plugins/plugins.md:18-47]() |
| **Prompts** | `prompt_pre_fetch` | Before retrieval | Argument normalization, Deny-list filtering [plugins/config.yaml:48-58]() |
| | `prompt_post_fetch` | After retrieval | Content moderation, Template injection [plugins/config.yaml:89-97]() |
| **Resources** | `resource_pre_fetch` | Before access | URL reputation check, Protocol validation [plugins/config.yaml:140-150]() |
| | `resource_post_fetch` | After access | HTML-to-Markdown conversion, XSS sanitization [plugins/config.yaml:175-181]() |

### Natural Language Space to Code Entity Space: Hook Execution Flow

```mermaid
flowchart TB
    subgraph "Natural Language Space"
        ClientReq["Incoming MCP Tool Request"]
        ToolExecution["Upstream Tool Execution"]
        ClientRes["Outgoing MCP Response"]
    end

    subgraph "Code Entity Space"
        Router["mcpgateway.routers"]
        Service["ToolPluginBindingService.upsert_bindings"]
        PM["GatewayTenantPluginManagerFactory"]
        Executor["PluginExecutor"]
        Plugin["PIIFilterPlugin / RateLimiterPlugin"]
    end

    ClientReq --> Router
    Router --> Service
    Service --> PM
    PM -- "resolves context" --> Executor
    Executor -- "tool_pre_invoke" --> Plugin
    Plugin --> ToolExecution
    ToolExecution --> Executor
    Executor -- "tool_post_invoke" --> Plugin
    Plugin --> ClientRes

    style Router fill:none,stroke-width:2px
    style Service fill:none,stroke-width:2px
    style PM fill:none,stroke-width:2px
    style Executor fill:none,stroke-width:2px
    style Plugin fill:none,stroke-dasharray: 5 5
```

Sources: [docs/docs/architecture/plugins.md:88-123](), [mcpgateway/routers/tool_plugin_bindings.py:85-139](), [mcpgateway/services/tool_plugin_binding_service.py:75-150]()

---

## Gateway Plugin Manager & Resolution

The plugin manager resolves tenant-specific and tool-specific overrides using `GatewayTenantPluginManagerFactory` [mcpgateway/plugins/gateway_plugin_manager.py:68-102]() and `ToolPluginBindingService` [mcpgateway/services/tool_plugin_binding_service.py:33-73](). Bindings are stored per team and per tool, utilizing specificity-wins semantics where exact tool matches take precedence over wildcard `*` bindings [mcpgateway/services/tool_plugin_binding_service.py:33-73]().

### Natural Language Space to Code Entity Space: Resolution Architecture

```mermaid
flowchart TB
    subgraph "Natural Language Space"
        TeamPolicy["Team & Tool Plugin Policy"]
        CacheInvalidation["Cache Eviction & PubSub"]
    end

    subgraph "Code Entity Space"
        BindingService["ToolPluginBindingService"]
        ORM["ToolPluginBinding (SQLAlchemy Model)"]
        Factory["GatewayTenantPluginManagerFactory"]
        ReloadCtx["reload_plugin_context"]
    end

    TeamPolicy --> BindingService
    BindingService -- "upsert_bindings()" --> ORM
    ORM --> Factory
    Factory -- "get_config_from_db()" --> ReloadCtx
    ReloadCtx --> CacheInvalidation

    style BindingService fill:none,stroke-width:2px
    style ORM fill:none,stroke-width:2px
    style Factory fill:none,stroke-width:2px
    style ReloadCtx fill:none,stroke-width:2px
```

Sources: [mcpgateway/routers/tool_plugin_bindings.py:56-78](), [mcpgateway/services/tool_plugin_binding_service.py:33-73](), [tests/unit/mcpgateway/plugins/test_gateway_plugin_manager.py:32-38](), [mcpgateway/plugins/gateway_plugin_manager.py:68-102]()

---

## CPEX External Plugin Framework & Hybrid Execution

ContextForge supports a hybrid execution model combining native Python plugins (`plugins/native/`) with high-throughput Rust-backed extensions (`cpex_pii_filter`, `cpex_secrets_detection`) [.github/workflows/plugin-integration.yml:85-117](). External plugins communicate via standardized MCP protocols over Streamable HTTP, STDIO, or SSE [docs/docs/architecture/plugins.md:31-43]().

Sources: [plugins/config.yaml:4-5](), [.github/workflows/plugin-integration.yml:85-117](), [tests/unit/mcpgateway/plugins/plugins/pii_filter/test_pii_filter.py:21-22]()

---

## Plugin Bindings API & Extensibility

The Tool Plugin Bindings API exposes endpoints under `/v1/tools/plugin_bindings` to manage policies dynamically [mcpgateway/routers/tool_plugin_bindings.py:37]() and support stale tool pruning via `binding_reference_id` [docs/docs/api/plugin-bindings-api.md:53-61]().

### API Endpoints

- `POST /v1/tools/plugin_bindings`: Upserts bindings with complete configuration payloads [docs/docs/api/plugin-bindings-api.md:53-61]().
- `GET /v1/tools/plugin_bindings`: Lists bindings across teams [docs/docs/api/plugin-bindings-api.md:108-110]().
- `GET /v1/tools/plugin_bindings/{team_id}`: Lists bindings scoped to a specific team [docs/docs/api/plugin-bindings-api.md:128-130]().

### Enforcement Modes

Each binding operates under a defined enforcement mode [docs/docs/api/plugin-bindings-api.md:96-102]():
- `enforce`: Plugin executes; violations raise errors and block operations [docs/docs/api/plugin-bindings-api.md:100]().
- `permissive`: Plugin executes; violations are logged while execution proceeds [docs/docs/api/plugin-bindings-api.md:101]().
- `disabled`: Plugin is bypassed entirely [docs/docs/api/plugin-bindings-api.md:102]().

Sources: [docs/docs/api/plugin-bindings-api.md:1-138](), [mcpgateway/routers/tool_plugin_bindings.py:37](), [mcpgateway/services/tool_plugin_binding_service.py:75-150]()

---

## Built-in Plugins Catalog

ContextForge includes production-ready built-in plugins configured via `plugins/config.yaml` [plugins/config.yaml:1-193]() and verified via continuous integration suites [.github/workflows/plugin-integration.yml:1-140]().

| Plugin Name | Kind / Module | Hook Phase | Description |
|-------------|---------------|------------|-------------|
| `SpanAttributeCustomizer` | `plugins.span_attribute_customizer...` | `tool_pre_invoke`, `resource_pre/post_fetch` | Customizes OpenTelemetry span attributes and baggage mappings [plugins/config.yaml:20-25]() |
| `ArgumentNormalizer` | `plugins.argument_normalizer...` | `prompt_pre_fetch`, `tool_pre_invoke` | Normalizes Unicode, whitespace, casing, dates, and numbers [plugins/config.yaml:49-54]() |
| `PIIFilterPlugin` | `cpex_pii_filter.PIIFilterPlugin` | Pre/Post prompt & tool hooks | Detects and masks PII (SSN, credit cards, emails) [plugins/config.yaml:89-97]() |
| `ReplaceBadWordsPlugin` | `plugins.regex_filter.search_replace...` | Pre/Post prompt & tool hooks | Regex-based search and replace filtering [plugins/config.yaml:125-136]() |
| `DenyListPlugin` | `plugins.deny_filter.deny.DenyListPlugin` | `prompt_pre_fetch` | Deny-list filter for prompt keywords [plugins/config.yaml:153-158]() |
| `ResourceFilterPlugin` | `plugins.resource_filter.resource_filter...` | `resource_pre/post_fetch`, prompt/tool post hooks | Validates protocols, content sizes, and domain reputation [plugins/config.yaml:174-185]() |
| `SecretsDetection` | `cpex_secrets_detection.SecretsDetectionPlugin` | `prompt_pre_fetch`, tool/resource post hooks | Detects credentials, API keys, JWTs, and private keys [.github/workflows/plugin-integration.yml:85-92]() |
| `EncodedExfilDetector` | `cpex_encoded_exfil_detection.EncodedExfilDetectorPlugin` | `prompt_pre_fetch`, `tool_post_invoke` | Detects encoded data exfiltration (base64, hex, entropy checks) [.github/workflows/plugin-integration.yml:93-100]() |
| `URLReputationPlugin` | `cpex_url_reputation.URLReputationPlugin` | `resource_pre_fetch` | Static URL and domain reputation checking [.github/workflows/plugin-integration.yml:101-104]() |
| `RateLimiterPlugin` | `cpex_rate_limiter.RateLimiterPlugin` | `prompt_pre_fetch`, `tool_pre_invoke` | Throttles calls by user, tenant, or tool using memory or Redis backends [.github/workflows/plugin-integration.yml:105-117]() |
| `RetryWithBackoffPlugin` | `cpex_retry_with_backoff.RetryWithBackoffPlugin` | `tool_post_invoke` | Annotates and applies exponential backoff on HTTP error statuses [.github/workflows/plugin-integration.yml:118-125]() |
| `OutputLengthGuardPlugin` | `cpex_output_length_guard...` | `tool_post_invoke` | Guards tool outputs by enforcing min/max character limits [charts/mcp-stack/profiles/ocp/values-pgo.yaml:128-133]() |

Sources: [plugins/config.yaml:1-193](), [docs/docs/using/plugins/plugins.md:1-77](), [.github/workflows/plugin-integration.yml:1-140](), [charts/mcp-stack/profiles/ocp/values-pgo.yaml:60-182]()

---

# Page: LLM Integration & Chat Service

# LLM Integration & Chat Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pytest.yml](.github/workflows/pytest.yml)
- [docs/docs/api/llm-proxy.md](docs/docs/api/llm-proxy.md)
- [mcpgateway/routers/llm_config_router.py](mcpgateway/routers/llm_config_router.py)
- [mcpgateway/services/mcp_client_chat_service.py](mcpgateway/services/mcp_client_chat_service.py)
- [tests/live_gateway/e2e/test_llm_gateway_models_authz.py](tests/live_gateway/e2e/test_llm_gateway_models_authz.py)
- [tests/security/test_rbac_decorator_coverage.py](tests/security/test_rbac_decorator_coverage.py)
- [tests/unit/mcpgateway/routers/test_llm_config_router.py](tests/unit/mcpgateway/routers/test_llm_config_router.py)
- [tests/unit/mcpgateway/services/test_mcp_client_chat_service.py](tests/unit/mcpgateway/services/test_mcp_client_chat_service.py)
- [tests/unit/mcpgateway/services/test_mcp_client_chat_service_extended.py](tests/unit/mcpgateway/services/test_mcp_client_chat_service_extended.py)
- [tests/unit/mcpgateway/services/test_mcp_client_chat_service_tool_loader.py](tests/unit/mcpgateway/services/test_mcp_client_chat_service_tool_loader.py)

</details>



## Purpose and Scope

This document details the Large Language Model (LLM) integration layer and chat service within ContextForge. The subsystem enables conversational AI sessions where language models invoke tools exposed by virtual Model Context Protocol (MCP) servers using an agentic framework [docs/docs/using/clients/llm-chat.md:1-7](), as well as providing an OpenAI-compatible proxy interface (`/v1/chat/completions`) [docs/docs/api/llm-proxy.md:1-13]().

The subsystem provides:
- Multi-provider LLM abstraction supporting OpenAI, Azure OpenAI, Anthropic, AWS Bedrock, Ollama, and IBM watsonx [mcpgateway/services/mcp_client_chat_service.py:30-89]().
- Conversational agent orchestration utilizing LangGraph `create_react_agent` [mcpgateway/services/mcp_client_chat_service.py:37-56]().
- Unified chat history management with Redis or in-memory fallback [mcpgateway/services/mcp_client_chat_service.py:16-17]().
- Multi-worker session coordination and distributed locking for horizontal scaling [mcpgateway/routers/llmchat_router.py:64-94]().
- OpenAI-compatible RESTful API endpoints for streaming completion and proxy routing [docs/docs/api/llm-proxy.md:1-16]().

Sources: [mcpgateway/services/mcp_client_chat_service.py:6-18](), [mcpgateway/routers/llmchat_router.py:6-16](), [docs/docs/using/clients/llm-chat.md:1-7](), [docs/docs/api/llm-proxy.md:1-16]()

---

## System Architecture & Component Mapping

The LLM integration layer bridges natural language inputs to code execution units through the `llmchat_router.py` and `llm_proxy_router.py` FastAPI routers, backed by `MCPChatService` and `LLMProviderService`.

### Diagram: Chat Subsystem Code Entity Space Mapping
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NLUser["UserChatMessage"]
        NLAgent["ConversationalAgent"]
        NLTools["RemoteMCPTools"]
    end

    subgraph "CodeEntitySpace"
        Router["mcpgateway/routers/llmchat_router.py"]
        ProxyRouter["mcpgateway/routers/llm_proxy_router.py"]
        Service["mcpgateway/services/mcp_client_chat_service.py:MCPChatService"]
        Manager["mcpgateway/services/mcp_client_chat_service.py:ChatHistoryManager"]
        Client["mcp.client:Client"]
        Graph["langgraph.prebuilt:create_react_agent"]
    end

    NLUser --> Router
    NLUser --> ProxyRouter
    Router --> Service
    ProxyRouter --> Service
    Service --> Manager
    Service --> Client
    Service --> Graph
    Graph --> Client
```
Sources: [mcpgateway/routers/llmchat_router.py:1-60](), [mcpgateway/routers/llm_proxy_router.py:1-40](), [mcpgateway/services/mcp_client_chat_service.py:30-57]()

---

## LLM Provider Abstraction & Factory Layer

The provider abstraction layer uses Pydantic configuration models and a factory pattern (`LLMProviderFactory`) to instantiate LangChain-compatible chat models dynamically. Providers are managed through `LLMProviderService` and stored in the database [mcpgateway/routers/llm_config_router.py:1-53]().

### Diagram: Provider Factory Code Entity Hierarchy
```mermaid
graph TB
    subgraph "ConfigurationModels"
        Cfg["mcpgateway/services/mcp_client_chat_service.py:LLMConfig"]
        OpenAICfg["mcpgateway/services/mcp_client_chat_service.py:OpenAIConfig"]
        AzureCfg["mcpgateway/services/mcp_client_chat_service.py:AzureOpenAIConfig"]
        OllamaCfg["mcpgateway/services/mcp_client_chat_service.py:OllamaConfig"]
    end

    subgraph "ProviderFactory"
        Factory["mcpgateway/services/mcp_client_chat_service.py:LLMProviderFactory"]
    end

    subgraph "LangChainModels"
        LC_OpenAI["langchain_openai:ChatOpenAI"]
        LC_Azure["langchain_openai:AzureChatOpenAI"]
        LC_Ollama["langchain_ollama:ChatOllama"]
    end

    Cfg --> Factory
    OpenAICfg --> Factory
    AzureCfg --> Factory
    OllamaCfg --> Factory

    Factory --> LC_OpenAI
    Factory --> LC_Azure
    Factory --> LC_Ollama
```
Sources: [mcpgateway/services/mcp_client_chat_service.py:90-127](), [tests/unit/mcpgateway/services/test_mcp_client_chat_service.py:121-126]()

### Optional Dependency Guards

The service gracefully handles missing optional packages using module-level try-except blocks:

| Guard Variable | Package(s) | Supported Providers |
|---|---|---|
| `_LLMCHAT_AVAILABLE` | `langchain-core`, `langchain-mcp-adapters`, `langchain-openai`, `langchain-ollama`, `langgraph` | OpenAI, Ollama, Core chat [mcpgateway/services/mcp_client_chat_service.py:30-57]() |
| `_ANTHROPIC_AVAILABLE` | `langchain-anthropic` | Anthropic Claude [mcpgateway/services/mcp_client_chat_service.py:60-68]() |
| `_BEDROCK_AVAILABLE` | `langchain-aws` | AWS Bedrock [mcpgateway/services/mcp_client_chat_service.py:70-78]() |
| `_WATSONX_AVAILABLE` | `langchain-ibm` | IBM watsonx.ai [mcpgateway/services/mcp_client_chat_service.py:80-88]() |

Sources: [mcpgateway/services/mcp_client_chat_service.py:30-89]()

---

## Routers & API Endpoints

ContextForge exposes LLM capabilities across multiple specialized routers:

1. **LLM Proxy Router (`llm_proxy_router.py`)**: Exposes OpenAI-compatible endpoints under `/v1` (`POST /v1/chat/completions`, `GET /v1/models`) requiring `llm.invoke` and `llm.read` permissions [docs/docs/api/llm-proxy.md:9-13](), [tests/security/test_rbac_decorator_coverage.py:81-82]().
2. **LLM Config Router (`llm_config_router.py`)**: Provides CRUD operations for providers and models under `/llm/*`, protected by `admin.system_config` and `llm.read` [mcpgateway/routers/llm_config_router.py:60-167](), [tests/security/test_rbac_decorator_coverage.py:78-79]().
3. **LLM Admin Router (`llm_admin_router.py`)**: Backs the Admin UI UI elements and test panels [docs/docs/api/llm-proxy.md:168-180]().
4. **LLM Chat Router (`llmchat_router.py`)**: Coordinates stateful chat sessions, server connection binding, and agent execution [mcpgateway/routers/llmchat_router.py:58-846]().

Sources: [docs/docs/api/llm-proxy.md:1-180](), [mcpgateway/routers/llm_config_router.py:1-167](), [tests/security/test_rbac_decorator_coverage.py:78-82]()

---

## Chat Service Orchestration & Tool Calling

`MCPChatService` coordinates the lifecycle of an active chat session. Upon initialization, it connects to virtual MCP servers via `MultiServerMCPClient`, retrieves available tool definitions, instantiates the configured LLM provider, and builds a LangGraph ReAct agent [mcpgateway/services/mcp_client_chat_service.py:1432-1508]().

Streaming responses and tool executions are wrapped with OpenTelemetry spans and monitored for token usage via `_set_usage_attributes` [mcpgateway/services/mcp_client_chat_service.py:117-137](). Errors during tool invocation or model generation are caught and wrapped as `ChatProcessingError` [mcpgateway/services/mcp_client_chat_service.py:139-142]().

Sources: [mcpgateway/services/mcp_client_chat_service.py:117-142](), [mcpgateway/services/mcp_client_chat_service.py:1432-1508]()

---

## Chat History Management

`ChatHistoryManager` provides conversation persistence, supporting both Redis and in-memory dict storage [mcpgateway/services/mcp_client_chat_service.py:16-17]().

- **Trimming**: Conversations are automatically capped at `LLMCHAT_CHAT_HISTORY_MAX_MESSAGES` to prevent context window overflow [docs/docs/using/clients/llm-chat.md:70]().
- **TTL Expiry**: History keys expire after `LLMCHAT_CHAT_HISTORY_TTL` seconds [docs/docs/using/clients/llm-chat.md:67]().
- **Role Mapping**: Stored messages are mapped into LangGraph message types (`HumanMessage`, `AIMessage`) [tests/unit/mcpgateway/services/test_mcp_client_chat_service_extended.py:125-134]().

Sources: [mcpgateway/services/mcp_client_chat_service.py:1799-1844](), [docs/docs/using/clients/llm-chat.md:66-73]()

---

## Session Management for Multi-Worker Deployments

In multi-worker Gunicorn/Uvicorn deployments, `llmchat_router.py` coordinates state across processes using Redis [mcpgateway/routers/llmchat_router.py:64-94]().

- **Worker Identification**: `WORKER_ID` is initialized post-fork with hostname, PID, and a random suffix to ensure distributed locking safety [mcpgateway/routers/llmchat_router.py:64-83]().
- **Active Sessions & Takeover**: Active chat sessions are registered in Redis (`active_session:user_id`) with a TTL (`LLMCHAT_SESSION_TTL`) [docs/docs/using/clients/llm-chat.md:47]().
- **Distributed Locks**: Session creation and updates are protected by Redis locking keys (`session_lock:user_id`) using configurable retry attempts and wait intervals [docs/docs/using/clients/llm-chat.md:53-64]().

Sources: [mcpgateway/routers/llmchat_router.py:64-94](), [docs/docs/using/clients/llm-chat.md:39-73]()

---

## Configuration Reference

Key environment variables governing the LLM integration and chat service:

| Variable | Default Type / Value | Description |
|----------|----------------------|-------------|
| `LLMCHAT_ENABLED` | `false` | Enable or disable the LLM chat feature and router [docs/docs/using/clients/llm-chat.md:15]() |
| `LLM_API_PREFIX` | `/v1` | URL prefix for OpenAI-compatible LLM proxy endpoints [docs/docs/api/llm-proxy.md:9-13]() |
| `LLM_STREAMING_ENABLED` | `true` | Enables/disables streaming at chat completion endpoints [docs/docs/api/llm-proxy.md:135]() |
| `LLMCHAT_SESSION_TTL` | `300` | Active session ownership TTL in seconds [docs/docs/using/clients/llm-chat.md:48]() |
| `LLMCHAT_SESSION_LOCK_TTL` | `30` | Distributed lock expiry time in seconds [docs/docs/using/clients/llm-chat.md:54]() |
| `LLMCHAT_CHAT_HISTORY_TTL` | `3600` | Chat history storage TTL in seconds [docs/docs/using/clients/llm-chat.md:67]() |
| `LLMCHAT_CHAT_HISTORY_MAX_MESSAGES` | `50` | Maximum messages preserved per user history [docs/docs/using/clients/llm-chat.md:70]() |

Sources: [docs/docs/using/clients/llm-chat.md:39-73](), [docs/docs/api/llm-proxy.md:9-137]()

---

# Page: gRPC & REST Passthrough Integration

# gRPC & REST Passthrough Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/faq/index.md](docs/docs/faq/index.md)
- [docs/docs/manage/proxy.md](docs/docs/manage/proxy.md)
- [docs/docs/overview/passthrough.md](docs/docs/overview/passthrough.md)
- [docs/docs/using/rest-passthrough.md](docs/docs/using/rest-passthrough.md)
- [mcpgateway/utils/passthrough_headers.py](mcpgateway/utils/passthrough_headers.py)
- [plugins/webhook_notification/webhook_notification.py](plugins/webhook_notification/webhook_notification.py)
- [tests/live_gateway/e2e/test_rest_url_template_encoding_e2e.py](tests/live_gateway/e2e/test_rest_url_template_encoding_e2e.py)
- [tests/unit/mcpgateway/plugins/plugins/webhook_notification/test_webhook_notification.py](tests/unit/mcpgateway/plugins/plugins/webhook_notification/test_webhook_notification.py)
- [tests/unit/mcpgateway/services/test_rest_url_template_encoding.py](tests/unit/mcpgateway/services/test_rest_url_template_encoding.py)
- [tests/unit/mcpgateway/utils/test_passthrough_headers_security.py](tests/unit/mcpgateway/utils/test_passthrough_headers_security.py)

</details>



This page documents the gRPC tool support, protocol translation (`translate_grpc`, `grpc_service`), REST passthrough configuration, URL templating security, and HTTP header passthrough subsystems within the ContextForge gateway.

---

## Overview

ContextForge acts as a unified API gateway bridging gRPC microservices and REST APIs into the Model Context Protocol (MCP) tool ecosystem. The integration layer spans two major domains:
1. **gRPC Integration**: Uses server reflection (`mcpgateway/services/grpc_service.py`, `mcpgateway/translate_grpc.py`) to discover upstream services, map Protobuf types to JSON schemas, and execute unary-unary RPCs.
2. **REST Passthrough & URL Templating**: Enables direct invocation of REST tools with dynamic path templating (`docs/docs/using/rest-passthrough.md`), strict percent-encoding validation (`tests/unit/mcpgateway/services/test_rest_url_template_encoding.py`), and advanced HTTP header propagation (`mcpgateway/utils/passthrough_headers.py`).

---

## Dependency Management & Conditional Imports (gRPC)

The gRPC libraries are optional dependencies. Both modules use a conditional import pattern so that the rest of the gateway application loads correctly when the `grpc` package is absent.

```python
try:
    import grpc
    from grpc_reflection.v1alpha import reflection_pb2, reflection_pb2_grpc
    GRPC_AVAILABLE = True
except ImportError:
    GRPC_AVAILABLE = False
```

Sources: [mcpgateway/services/grpc_service.py:19-31](), [mcpgateway/translate_grpc.py:19-38]()

---

## Architecture & Protocol Translation

**Diagram: gRPC and REST Integration Entity Flow**

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace" ["User & API Layer"]
        A["AdminUserOrCLI"]
    end

    subgraph "CodeEntitySpace" ["Code Entities"]
        B["mcpgateway/services/grpc_service.py::GrpcService"]
        C["mcpgateway/translate_grpc.py::GrpcEndpoint"]
        D["mcpgateway/utils/grpc_validation.py::_validate_grpc_target"]
        E["mcpgateway/services/tool_service.py::ToolService"]
        F["mcpgateway/utils/passthrough_headers.py::get_passthrough_headers"]
    end

    subgraph "ExternalUpstream" ["Upstream System"]
        G["GrpcServerReflection"]
        H["RestUpstreamAPI"]
    end

    A -->|"register_service()"| B
    B -->|"_validate_grpc_target()"| D
    B -->|"_perform_reflection()"| C
    C -->|"_discover_services()"| G
    A -->|"invoke_tool()"| E
    E -->|"get_passthrough_headers()"| F
    E -->|"HTTP Request"| H
```

Sources: [mcpgateway/services/grpc_service.py:138-175](), [mcpgateway/translate_grpc.py:68-120](), [mcpgateway/services/tool_service.py:26-26](), [mcpgateway/utils/passthrough_headers.py:160-185]()

---

## Service Management with `GrpcService`

The `GrpcService` class located in `mcpgateway/services/grpc_service.py` manages database-backed registration, listing, updates, and activation of upstream gRPC targets.

### Key Methods

- `register_service`: Validates name uniqueness via `GrpcServiceNameConflictError`, runs target validation, and initiates reflection-based discovery [mcpgateway/services/grpc_service.py:144-175]().
- `update_service`: Modifies metadata, target addresses, or toggles reflection and TLS flags [tests/unit/mcpgateway/services/test_grpc_service_no_grpc.py:171-200]().
- `_perform_reflection`: Connects via `GrpcEndpoint` to fetch upstream descriptors and populate tools [mcpgateway/services/grpc_service.py:553-605]().

Sources: [mcpgateway/services/grpc_service.py:138-175]()

---

## Translation Bridge with `GrpcEndpoint`

The `GrpcEndpoint` class in `mcpgateway/translate_grpc.py` handles channel creation, TLS setup, server reflection parsing, and runtime invocation mapping.

### Protocol Translation Details

1. **Private Descriptor Pool**: Each endpoint initializes a dedicated `descriptor_pool.DescriptorPool()` to prevent symbol collisions or cross-request type injection from untrusted upstreams [mcpgateway/translate_grpc.py:99-103]().
2. **Type Mapping**: Protobuf scalar types are translated to JSON Schema types via `PROTO_TO_JSON_TYPE_MAP` [mcpgateway/translate_grpc.py:54-65]().
3. **Invocation**: Translates incoming JSON arguments into Protobuf messages via `json_format.ParseDict`, executes `grpc.unary_unary`, and serializes responses via `json_format.MessageToDict` [mcpgateway/translate_grpc.py:317-380]().

Sources: [mcpgateway/translate_grpc.py:68-120](), [mcpgateway/translate_grpc.py:54-65]()

---

## REST Passthrough & URL Templating

REST tools in ContextForge support flexible upstream routing via auto-extracted base URLs, path templates, query mappings, and header mappings [docs/docs/using/rest-passthrough.md:15-28]().

### URL Template Encoding & Security

When a REST tool URL contains path placeholders (e.g., `https://api.example.com/v1/users/{id}/public`), input arguments substituted into `{id}` are strictly vetted and percent-encoded via `ToolService.invoke_tool` [tests/unit/mcpgateway/services/test_rest_url_template_encoding.py:6-13]().

- **Dot-Segment Rejection**: Values containing dot segments (`.`, `..`, `../../admin/keys`) are rejected before executing outbound requests to prevent path traversal [tests/unit/mcpgateway/services/test_rest_url_template_encoding.py:134-140]().
- **Pre-encoded Sequence Rejection**: Sequences containing prior percent-encoding (e.g., `%2F`) are blocked [tests/unit/mcpgateway/services/test_rest_url_template_encoding.py:143-148]().
- **Segment Confinement**: Reserved characters like `#` or `?` are properly percent-encoded to remain inside a single path segment [tests/live_gateway/e2e/test_rest_url_template_encoding_e2e.py:14-18]().

Sources: [docs/docs/using/rest-passthrough.md:15-28](), [tests/unit/mcpgateway/services/test_rest_url_template_encoding.py:6-148](), [tests/live_gateway/e2e/test_rest_url_template_encoding_e2e.py:14-18]()

---

## HTTP Header Passthrough

The `mcpgateway/utils/passthrough_headers.py` module manages forwarding specific client headers to backing MCP servers while enforcing security safeguards [mcpgateway/utils/passthrough_headers.py:6-28]().

### Priority Hierarchy and Security Rules

1. **Configuration Priority**:
   - Gateway-specific headers (highest priority)
   - Global database configuration
   - Environment variable defaults (`DEFAULT_PASSTHROUGH_HEADERS`)
2. **Inbound Denylist**: Hop-by-hop and routing control headers (`host`, `content-length`, `transfer-encoding`, `connection`, etc.) are blocked from client passthrough [mcpgateway/utils/passthrough_headers.py:51-78]().
3. **Sanitization & Validation**: Header names are validated against `^[A-Za-z0-9\-]+$` [mcpgateway/utils/passthrough_headers.py:48-50](), and values are stripped of control characters and newlines to prevent header injection [mcpgateway/utils/passthrough_headers.py:97-133]().
4. **Special Upstream Auth**: Clients may supply `X-Upstream-Authorization` which is mapped to `Authorization` upstream when the gateway manages its own auth credentials [mcpgateway/utils/passthrough_headers.py:182-184]().

Sources: [mcpgateway/utils/passthrough_headers.py:6-184]()

---

## Security, SSRF Validation & Guardrails

- **gRPC Target SSRF Verification**: `_validate_grpc_target` inspects schemes (disallowing `unix:`, `vsock:`, etc.) and delegates host validation to `SecurityValidator._validate_ssrf` [mcpgateway/utils/grpc_validation.py:28-97]().
- **TLS Path Guardrails**: `_validate_tls_path` ensures certificate paths resolve within allowed directories (`/certs`, `/etc/ssl`, etc.) [mcpgateway/utils/grpc_validation.py:98-121]().
- **Descriptor DoS Guards**: Hardcoded limits (`_GRPC_MAX_DESCRIPTOR_COUNT`, `_GRPC_MAX_DESCRIPTOR_BYTES`) prevent memory exhaustion from malicious reflection payloads [mcpgateway/services/grpc_service.py:59-86]().

Sources: [mcpgateway/utils/grpc_validation.py:28-121](), [mcpgateway/services/grpc_service.py:59-110]()

---

## Database Schema & Persistence

gRPC services are stored in the database via the `DbGrpcService` SQLAlchemy model (`grpc_services` table), which links discovered tools via `grpc_service_id`. REST tool configurations are persisted as part of the tool registry.

**Diagram: Database & Service Class Structure**

```mermaid
classDiagram
    class DbGrpcService {
        +id: String
        +name: String
        +target: String
        +discovered_services: JSON
        +enabled: Boolean
        +tls_enabled: Boolean
    }
    class GrpcService {
        +register_service()
        +update_service()
        +list_services()
    }
    class GrpcEndpoint {
        +start()
        +_discover_services()
    }
    class ToolService {
        +invoke_tool()
    }

    GrpcService --> DbGrpcService : "Persists"
    GrpcService --> GrpcEndpoint : "Instantiates"
    ToolService --> DbGrpcService : "References"
```

Sources: [mcpgateway/db.py:534-580](), [mcpgateway/services/grpc_service.py:138-175](), [mcpgateway/translate_grpc.py:68-120](), [mcpgateway/services/tool_service.py:26-26]()

---

# Page: Data Plane Publisher & Control Plane

# Data Plane Publisher & Control Plane

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mcpgateway/services/dataplane_publisher/__init__.py](mcpgateway/services/dataplane_publisher/__init__.py)
- [mcpgateway/services/dataplane_publisher/dataplane_publisher.py](mcpgateway/services/dataplane_publisher/dataplane_publisher.py)
- [mcpgateway/services/dataplane_publisher/dataplane_schema.py](mcpgateway/services/dataplane_publisher/dataplane_schema.py)
- [mcpgateway/services/dataplane_publisher/db_loader.py](mcpgateway/services/dataplane_publisher/db_loader.py)
- [mcpgateway/services/dataplane_publisher/models.py](mcpgateway/services/dataplane_publisher/models.py)
- [mcpgateway/services/dataplane_publisher/redis_store.py](mcpgateway/services/dataplane_publisher/redis_store.py)
- [mcpgateway/services/email_auth_service.py](mcpgateway/services/email_auth_service.py)
- [mcpgateway/services/server_service.py](mcpgateway/services/server_service.py)
- [mcpgateway/services/team_management_service.py](mcpgateway/services/team_management_service.py)
- [tests/unit/mcpgateway/services/test_dataplane_publisher.py](tests/unit/mcpgateway/services/test_dataplane_publisher.py)

</details>



## Purpose and Scope

The **Data Plane Publisher & Control Plane** subsystem (`mcpgateway.services.dataplane_publisher`) manages the synchronization of gateway catalog states, virtual servers, tools, prompts, resources, and user access permissions from the primary ContextForge control plane database to distributed data plane nodes. Per architectural modernization (replacing the deprecated Rust runtime sidecar), ContextForge uses Redis as a high-performance distributed store where control plane state is projected into structured `UserConfig` payloads [mcpgateway/services/dataplane_publisher/dataplane_schema.py:50-53]() via MessagePack serialization [mcpgateway/services/dataplane_publisher/redis_store.py:76-81]().

Sources: [mcpgateway/services/dataplane_publisher/dataplane_publisher.py:1-7](), [mcpgateway/services/dataplane_publisher/dataplane_schema.py:50-53]()

---

## Subsystem Architecture & Modules

The dataplane publisher subsystem is organized into specialized modules handling database extraction, visibility partitioning, schema typing, Redis interaction, and background scheduling.

| Module | Primary Responsibility | Key Classes / Functions |
| :--- | :--- | :--- |
| `db_loader.py` | Bulk extraction of active users, servers, gateways, tools, prompts, and resources; projects visibility rules. | `load_db_data()`, `UserConfigBuilder`, `load_users()`, `load_backend_items()` |
| `models.py` | Core data models and visibility indexing structures (`VisibilityIndex`, `UserScope`, `ControlPlaneData`). | `VisibilityIndex`, `UserScope`, `ControlPlaneData` |
| `dataplane_schema.py` | Type definitions and TypedDict contracts governing control-to-data-plane payloads (`UserConfig`, `VirtualHostConfig`, `BackendConfig`). | `UserConfig`, `VirtualHostConfig`, `BackendConfig`, `ServiceRoute` |
| `redis_store.py` | Distributed Redis locking (`DATAPLANE_LOCK_KEY`) and batch MessagePack pipeline persistence. | `DataplaneRedisStore`, `try_acquire_lock()`, `write_payload()` |
| `dataplane_publisher.py` | Background asyncio task managing periodic intervals, debounced event notifications, and error backoff. | `DataplanePublisherService`, `notify_dataplane()` |

Sources: [mcpgateway/services/dataplane_publisher/db_loader.py:1-45](), [mcpgateway/services/dataplane_publisher/dataplane_publisher.py:1-64](), [mcpgateway/services/dataplane_publisher/redis_store.py:1-35]()

---

## Database Loader & Visibility Projector (`db_loader.py`)

The database loader (`mcpgateway/services/dataplane_publisher/db_loader.py`) reads active records in bulk using `fresh_db_session()` [mcpgateway/services/dataplane_publisher/db_loader.py:48-50]() and constructs an in-memory `ControlPlaneData` structure [mcpgateway/services/dataplane_publisher/db_loader.py:89-97](). 

### Visibility Indexing (`models.py`)
To prevent N+1 queries and complex runtime permission evaluations, `VisibilityIndex` categorizes items during bulk load into public IDs, team-scoped IDs, and private owner IDs [mcpgateway/services/dataplane_publisher/models.py:38-65](). When evaluating what a specific user can see, `visible_ids()` intersects the user's role (`is_admin`), active team memberships (`team_ids`), and personal email ownership without rescanning database rows [mcpgateway/services/dataplane_publisher/models.py:67-83]().

Sources: [mcpgateway/services/dataplane_publisher/db_loader.py:48-97](), [mcpgateway/services/dataplane_publisher/models.py:38-83]()

---

## Redis Storage & Distributed Locking (`redis_store.py`)

Multiple worker processes may run the control plane application. To prevent write conflicts or redundant publication storms, `DataplaneRedisStore` implements atomic distributed locking using Redis `SET` with `NX` and a time-to-live (TTL) [mcpgateway/services/dataplane_publisher/redis_store.py:41-60]().

* **Lock Acquisition**: `try_acquire_lock(lock_ttl)` attempts to set `mcpgw:dataplane_publisher:lock` to a unique `worker_id` [mcpgateway/services/dataplane_publisher/redis_store.py:41-60]().
* **Safe Release**: `release_lock(redis)` uses a Lua script (`_RELEASE_SCRIPT`) to verify ownership via token comparison before deleting the key [mcpgateway/services/dataplane_publisher/redis_store.py:25-31, 61-67]().
* **Pipeline Persistence**: `write_payload(redis, payload, ttl)` serializes all `UserConfig` items using `msgpack` and executes Redis `set` operations inside a single pipeline transaction [mcpgateway/services/dataplane_publisher/redis_store.py:68-82]().

Sources: [mcpgateway/services/dataplane_publisher/redis_store.py:22-82]()

---

## Synchronization Cycle & Data Flow

The background service `DataplanePublisherService` coordinates publication cycles driven by configured time intervals or event notifications (`notify_dataplane`) [mcpgateway/services/dataplane_publisher/dataplane_publisher.py:42-46, 120-130]().

**Diagram: Control Plane Publication Flow (Code Entity Space)**
```mermaid
sequenceDiagram
    participant S as "ServerService / EmailAuthService"
    participant P as "DataplanePublisherService"
    participant L as "load_db_data()"
    participant R as "DataplaneRedisStore"

    S->>P: "notify_dataplane()"
    Note over P: "_publish_requested.set()"
    P->>L: "fetch_payload() -> get_user_configs()"
    L->>L: "load_users() & VisibilityIndex.build()"
    L-->>P: "ControlPlaneData -> dict[str, UserConfig]"
    P->>R: "try_acquire_lock(lock_ttl)"
    R-->>P: "Redis Client, Acquired = True"
    P->>R: "write_payload(redis, payload, ttl)"
    Note over R: "Pipeline msgpack SET UserConfig"
    P->>R: "release_lock(redis)"
```
Sources: [mcpgateway/services/dataplane_publisher/dataplane_publisher.py:42-46, 82-86, 112-119, 167-179](), [mcpgateway/services/dataplane_publisher/db_loader.py:48-97](), [mcpgateway/services/dataplane_publisher/redis_store.py:41-82]()

---

## Concurrency & Debouncing

When multiple catalog entities (such as servers, tools, or team memberships) are modified in rapid succession, database triggers and service methods invoke `notify_dataplane()` [mcpgateway/services/server_service.py:47](), [mcpgateway/services/email_auth_service.py:65](), [mcpgateway/services/team_management_service.py:34](). `DataplanePublisherService` incorporates a debouncing and backoff mechanism (`PUBLISHER_DEBOUNCE_SECONDS`) to coalesce rapid notification events and prevent database resource exhaustion [mcpgateway/services/dataplane_publisher/dataplane_publisher.py:25, 146-165]().

Sources: [mcpgateway/services/dataplane_publisher/dataplane_publisher.py:25, 146-165](), [mcpgateway/services/server_service.py:47]()

---

# Page: Validation, Policy & Guardrails

# Validation, Policy & Guardrails

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/architecture/rfc-6585-compliance.md](docs/docs/architecture/rfc-6585-compliance.md)
- [docs/docs/manage/securing.md](docs/docs/manage/securing.md)
- [mcpgateway/middleware/rate_limit_middleware.py](mcpgateway/middleware/rate_limit_middleware.py)
- [mcpgateway/services/tool_validation_policy.py](mcpgateway/services/tool_validation_policy.py)
- [mcpgateway/utils/cel_runner.py](mcpgateway/utils/cel_runner.py)
- [mcpgateway/utils/jq_guard.py](mcpgateway/utils/jq_guard.py)
- [tests/live_gateway/e2e/test_rate_limit_lockout_e2e.py](tests/live_gateway/e2e/test_rate_limit_lockout_e2e.py)
- [tests/unit/mcpgateway/middleware/test_rate_limit_middleware.py](tests/unit/mcpgateway/middleware/test_rate_limit_middleware.py)
- [tests/unit/mcpgateway/utils/test_jq_guard.py](tests/unit/mcpgateway/utils/test_jq_guard.py)
- [tests/unit/mcpgateway/validation/test_validators.py](tests/unit/mcpgateway/validation/test_validators.py)

</details>



This page details the mechanisms ContextForge employs to ensure data integrity, enforce operational policies, and protect against malicious input. It covers input validators, the tool validation policy using CEL expressions, the `jq` guard for safe data transformations, and middleware for rate limiting and compression.

## Input Validators

ContextForge uses a `SecurityValidator` class to sanitize and validate various input fields across the application. These validators enforce length limits, character patterns, and check for dangerous HTML or JavaScript content to prevent common web vulnerabilities like Cross-Site Scripting (XSS).

The `SecurityValidator` class defines several static methods for different validation scenarios:
*   `sanitize_display_text()`: Checks for dangerous HTML tags and JavaScript patterns in displayable text fields.
*   `validate_name()`: Ensures a string conforms to a defined name pattern and length.
*   `validate_identifier()`: Validates identifiers against a specific pattern and length.
*   `validate_url()`: Checks URLs for allowed schemes, length, and unsafe characters.
*   `validate_json_depth()`: Prevents excessive nesting in JSON objects to mitigate denial-of-service attacks.

These validators are configured via settings defined in `mcpgateway.config.settings`, such as `validation_dangerous_html_pattern`, `validation_name_pattern`, and `validation_max_name_length`.

### Implementation Details

The `SecurityValidator` class [mcpgateway/common/validators.py:18-73]() uses regular expressions to match forbidden patterns and checks string lengths against configured maximums. For example, `validation_dangerous_html_pattern` [tests/unit/mcpgateway/validation/test_validators.py:21]() targets common HTML tags that could lead to XSS, while `validation_dangerous_js_pattern` [tests/unit/mcpgateway/validation/test_validators.py:22]() looks for JavaScript URI schemes and event handlers.

The `validate_json_depth()` method [mcpgateway/common/validators.py:240-259]() recursively traverses JSON objects to ensure their nesting level does not exceed `validation_max_json_depth`.

```python
# Example from mcpgateway/common/validators.py
class SecurityValidator:
    # ... (pattern and length definitions) ...

    @staticmethod
    def sanitize_display_text(text: str, field_name: str) -> str:
        if not isinstance(text, str):
            return text
        if re.search(SecurityValidator.DANGEROUS_HTML_PATTERN, text, re.IGNORECASE):
            raise ValueError(f"HTML special characters are not allowed in {field_name}")
        if re.search(SecurityValidator.DANGEROUS_JS_PATTERN, text, re.IGNORECASE):
            raise ValueError(f"Dangerous JavaScript patterns are not allowed in {field_name}")
        return text

    @staticmethod
    def validate_name(name: str, field_name: str) -> str:
        if not name:
            raise ValueError(f"{field_name} cannot be empty")
        if len(name) > SecurityValidator.MAX_NAME_LENGTH:
            raise ValueError(f"{field_name} exceeds maximum length of {SecurityValidator.MAX_NAME_LENGTH}")
        if not re.match(SecurityValidator.NAME_PATTERN, name):
            raise ValueError(f"{field_name} contains invalid characters")
        return SecurityValidator.sanitize_display_text(name, field_name)
```
Sources:
*   [mcpgateway/common/validators.py:18-73]()
*   [mcpgateway/common/validators.py:240-259]()
*   [tests/unit/mcpgateway/validation/test_validators.py:21]()
*   [tests/unit/mcpgateway/validation/test_validators.py:22]()

## Tool Validation Policy with CEL Expressions

ContextForge implements a robust tool validation policy using Common Expression Language (CEL) expressions. This allows for dynamic and flexible rules to determine whether a tool can be stored or used within the system. The policy can be defined at multiple levels: tool-specific, gateway-specific, and a global default.

### CEL Runner (`cel_runner`)

The `cel_runner` module [mcpgateway/utils/cel_runner.py:1-220]() provides a sandboxed environment for evaluating CEL expressions. This is crucial for security, as it prevents malicious or resource-intensive expressions from impacting the main application.

**Key Features:**
*   **Sandboxing:** When `settings.cel_execution` is set to `"subprocess"` and the platform is Linux, CEL expressions are evaluated in isolated subprocesses using a `SandboxPool` [mcpgateway/utils/cel_runner.py:89-94](). This prevents expressions from accessing the host environment or executing arbitrary code.
*   **Timeout:** Evaluations are subject to a configurable timeout (`settings.cel_timeout_seconds`) to prevent long-running or infinite loops [mcpgateway/utils/cel_runner.py:92]().
*   **Error Handling:** Distinguishes between `CelSyntaxError` (parsing issues), `CelEvaluationError` (runtime issues), `CelTimeout`, and `CelBusy` (sandbox unavailability) [mcpgateway/utils/cel_runner.py:50-69]().
*   **Expression Length Limit:** Enforces a `MAX_EXPRESSION_LENGTH` (4096 characters) to prevent overly complex or large expressions [mcpgateway/utils/cel_runner.py:43]().
*   **Caching:** Compiled CEL programs are cached using `lru_cache` to improve performance [mcpgateway/utils/cel_runner.py:119-132]().

```mermaid
graph TD
    A["User/System Request (e.g., Store Tool)"] --> B["tool_validation_policy.evaluate_tool_policy()"]
    B --> C{"Resolve Policy Expression"};
    C -- "Tool-level policy" --> D["tool_policy"];
    C -- "Gateway-level policy" --> E["gateway_policy"];
    C -- "Global forbidden patterns" --> F["global_policy_expression()"];
    F --> G["!(description.contains(...) || ...)"];
    D --> H["Effective CEL Expression"];
    E --> H;
    G --> H;
    H --> I["cel_runner.evaluate_expression(expression, variables)"];
    I --> J{"Subprocess Mode Available?"};
    J -- "Yes (Linux, subprocess)" --> K["SandboxPool.submit(_evaluate_in_worker)"];
    J -- "No (Fallback)" --> L["_evaluate_in_worker() (in-process)"];
    K --> M["Isolated Worker Process"];
    L --> N["cel.compile(expression)"];
    M --> N;
    N --> O["cel.Program.execute(cel.Context(variables))"];
    O --> P{"Result is boolean?"};
    P -- "Yes" --> Q["Return boolean result"];
    P -- "No" --> R["Raise CelEvaluationError"];
    N -- "Syntax Error" --> S["Raise CelSyntaxError"];
    K -- "Timeout" --> T["Raise CelTimeout"];
    K -- "Busy" --> U["Raise CelBusy"];
    Q --> V["PolicyDecision (allowed: true/false)"];
    R --> V;
    S --> V;
    T --> V;
    U --> V;
```
**Figure 1: CEL Expression Evaluation Flow**
Sources:
*   [mcpgateway/utils/cel_runner.py:1-220]()
*   [mcpgateway/utils/cel_runner.py:43]()
*   [mcpgateway/utils/cel_runner.py:50-69]()
*   [mcpgateway/utils/cel_runner.py:89-94]()
*   [mcpgateway/utils/cel_runner.py:92]()
*   [mcpgateway/utils/cel_runner.py:119-132]()

### Tool Validation Policy (`tool_validation_policy`)

The `tool_validation_policy` module [mcpgateway/services/tool_validation_policy.py:1-369]() orchestrates the application of CEL expressions to validate tools.

**Policy Resolution:**
The `resolve_policy()` function [mcpgateway/services/tool_validation_policy.py:138-159]() determines the effective policy for a tool based on a hierarchical order:
1.  **Tool-level policy:** If a policy is defined directly on the tool record, it takes precedence.
2.  **Gateway-level policy:** If no tool-level policy, the policy defined on the associated gateway is used.
3.  **Global policy:** If neither tool nor gateway policies are present, a global policy derived from `settings.tool_description_forbidden_patterns` is applied. This global policy is automatically converted into a CEL expression that checks if the tool's description contains any forbidden patterns [mcpgateway/services/tool_validation_policy.py:123-136]().
4.  **No policy:** If no policy is found at any level, the tool is considered allowed by default.

**Evaluation and Decision:**
The `evaluate_tool_policy()` function [mcpgateway/services/tool_validation_policy.py:183-196]() takes the tool's description and name as variables for the CEL expression. It uses `_evaluate_with_retry()` [mcpgateway/services/tool_validation_policy.py:160-181]() to evaluate the expression, retrying once if the CEL sandbox fails due to transient issues. The outcome is encapsulated in a `PolicyDecision` object [mcpgateway/services/tool_validation_policy.py:71-85](), indicating whether the tool is allowed, the source of the policy, the expression evaluated, and a reason for refusal if applicable.

If `VALIDATION_STRICT` is enabled, a denied tool will be refused. Otherwise, it will be stored with a warning. A policy that cannot be evaluated (e.g., due to syntax errors or repeated sandbox failures) is treated as a denial.

```mermaid
graph TD
    A["Tool Submission/Update"] --> B["tool_validation_policy.evaluate_tool_policy()"]
    B --> C{"Has Tool-level Policy?"};
    C -- "Yes" --> D["Use Tool Policy"];
    C -- "No" --> E{"Has Gateway-level Policy?"};
    E -- "Yes" --> F["Use Gateway Policy"];
    E -- "No" --> G["Generate Global Policy from settings.tool_description_forbidden_patterns"];
    G --> H["Use Global Policy"];
    D --> I["PolicyDecision (allowed, source, expression, reason)"];
    F --> I;
    H --> I;
    I --> J{"PolicyDecision.allowed?"};
    J -- "True" --> K["Tool Admitted"];
    J -- "False" --> L{"settings.VALIDATION_STRICT?"};
    L -- "True" --> M["Refuse Tool (Error)"];
    L -- "False" --> N["Store Tool with Warning"];
```
**Figure 2: Tool Validation Policy Flow**
Sources:
*   [mcpgateway/services/tool_validation_policy.py:1-369]()
*   [mcpgateway/services/tool_validation_policy.py:71-85]()
*   [mcpgateway/services/tool_validation_policy.py:123-136]()
*   [mcpgateway/services/tool_validation_policy.py:138-159]()
*   [mcpgateway/services/tool_validation_policy.py:160-181]()
*   [mcpgateway/services/tool_validation_policy.py:183-196]()

## JQ Guard

The `jq_guard` module [mcpgateway/utils/jq_guard.py:1-204]() provides a static safety gate for user-supplied `jq` filters. `jq` filters are used in ContextForge for `jsonpath_filter` values, which transform JSON data. Since `jq` exposes powerful built-ins that could be abused (e.g., reading environment variables, accessing the filesystem, or causing process termination), the `jq_guard` prevents the use of these dangerous functions.

**Denied `jq` Tokens:**
The `DENIED_JQ_TOKENS` frozenset [mcpgateway/utils/jq_guard.py:40-71]() lists all forbidden `jq` built-ins, including:
*   **Process environment:** `env`, `$ENV`
*   **Input-stream reads:** `input`, `inputs`
*   **Host state:** `input_filename`, `input_line_number`, `$__loc__`
*   **Writes to stderr:** `debug`, `stderr`
*   **Filesystem module loading:** `include`, `import`, `modulemeta`
*   **Process termination:** `halt`, `halt_error`
*   **Introspection:** `builtins`
*   **Unbounded iteration/loops:** `while`, `until`, `recurse`, `recurse_down`, `foreach`, `repeat`

**Scanning Mechanism:**
The `scan_jq_tokens()` function [mcpgateway/utils/jq_guard.py:75-178]() performs a lightweight scan of the `jq` filter source. It's not a full `jq` parser but intelligently skips string literals and comments, while descending into `\(` interpolation (which can contain executable code). It also correctly identifies field access (e.g., `.env`) as safe, distinguishing it from the dangerous `env` built-in.

The `assert_safe_jq_filter()` function [mcpgateway/utils/jq_guard.py:181-204]() raises a `ValueError` if any denied tokens are found in the provided `jq` filter.

```mermaid
graph TD
    A["User-supplied JQ Filter"] --> B["jq_guard.assert_safe_jq_filter()"]
    B --> C["jq_guard.scan_jq_tokens(filter_text)"]
    C --> D{"Token is in DENIED_JQ_TOKENS?"}
    D -- "Yes" --> E["Raise ValueError (e.g., 'jq filter uses a restricted built-in: $ENV')"]
    D -- "No" --> F["Filter is considered safe"]
    F --> G["Allow JQ Filter for compilation/execution"]
```
**Figure 3: JQ Guard Flow**
Sources:
*   [mcpgateway/utils/jq_guard.py:1-204]()
*   [mcpgateway/utils/jq_guard.py:40-71]()
*   [mcpgateway/utils/jq_guard.py:75-178]()
*   [mcpgateway/utils/jq_guard.py:181-204]()
*   [tests/unit/mcpgateway/utils/test_jq_guard.py:102-106]()

## Rate Limiting Middleware

ContextForge includes a `RateLimitMiddleware` [mcpgateway/middleware/rate_limit_middleware.py:73-176]() to protect its API endpoints from abuse and ensure fair resource allocation. This middleware implements a Redis-backed sliding window algorithm, with an in-memory fallback.

**Key Features:**
*   **Redis-backed:** Uses Redis sorted sets for efficient and distributed rate limiting.
*   **Endpoint Tiers:** Categorizes endpoints into `CRITICAL`, `HIGH`, `MEDIUM`, and `LOW` tiers, each with configurable limits (RPM - requests per minute) and burst allowances [mcpgateway/middleware/rate_limit_middleware.py:110-158]().
*   **Multi-dimensional Limiting:** Applies limits based on IP address, authenticated user, and team, blocking if *any* dimension exceeds its limit.
*   **Lockout Mechanism:** After a configurable number of violations (`rate_limit_lockout_threshold`), a client can be temporarily locked out from accessing a specific tier for a `rate_limit_lockout_duration_minutes` [mcpgateway/middleware/rate_limit_middleware.py:103-105]().
*   **Lockout Exemptions:** Critical paths like health checks, metrics, API docs, and static assets are exempt from lockout, ensuring system observability even under attack [mcpgateway/middleware/rate_limit_middleware.py:92-93]().
*   **RFC 6585 Compliance:** Returns `429 Too Many Requests` HTTP status code with appropriate `Retry-After`, `X-RateLimit-Limit`, `X-RateLimit-Remaining`, and `X-RateLimit-Reset` headers [docs/docs/architecture/rfc-6585-compliance.md:28-33]().
*   **Security Logging:** Integrates with `SecurityLogger` to record rate limit violations [mcpgateway/middleware/rate_limit_middleware.py:108]().

**Configuration:**
Rate limiting is enabled via `RATE_LIMITING_ENABLED` and `RATE_LIMITING_REDIS_ENABLED` environment variables. Tier limits and lockout parameters are also configurable [docs/docs/architecture/rfc-6585-compliance.md:47-61]().

```mermaid
graph TD
    A["Incoming HTTP Request"] --> B["RateLimitMiddleware.dispatch()"]
    B --> C{"Is Trusted Internal Request?"};
    C -- "Yes" --> D["Bypass Rate Limiting"];
    C -- "No" --> E["Normalize Request Path"];
    E --> F["Determine Endpoint Tier (CRITICAL, HIGH, MEDIUM, LOW)"];
    F --> G{"Is Client Locked Out for this Tier?"};
    G -- "Yes" --> H["Return 429 Too Many Requests (Lockout)"];
    G -- "No" --> I["Check Rate Limits (IP, User, Team)"];
    I --> J{"Rate Limit Exceeded?"};
    J -- "Yes" --> K["Increment Violation Count"];
    K --> L{"Violation Count >= Lockout Threshold?"};
    L -- "Yes" --> M["Apply Lockout for Tier"];
    L -- "No" --> N["Return 429 Too Many Requests"];
    J -- "No" --> O["Allow Request to Proceed"];
    D --> P["Call Next Middleware/Handler"];
    O --> P;
    H --> Q["Log Security Event"];
    N --> Q;
    M --> Q;
```
**Figure 4: Rate Limiting Middleware Flow**
Sources:
*   [docs/docs/architecture/rfc-6585-compliance.md:28-33]()
*   [docs/docs/architecture/rfc-6585-compliance.md:47-61]()
*   [mcpgateway/middleware/rate_limit_middleware.py:73-176]()
*   [mcpgateway/middleware/rate_limit_middleware.py:92-93]()
*   [mcpgateway/middleware/rate_limit_middleware.py:103-105]()
*   [mcpgateway/middleware/rate_limit_middleware.py:108]()
*   [mcpgateway/middleware/rate_limit_middleware.py:110-158]()
*   [tests/unit/mcpgateway/middleware/test_rate_limit_middleware.py:134-145]()

## Compression Middleware

ContextForge utilizes `GZipMiddleware` to compress HTTP responses, reducing bandwidth usage and improving response times for clients that support GZip decompression. This middleware is part of the standard FastAPI setup.

**Configuration:**
The compression middleware is typically enabled by default in production environments and can be configured via settings.

Sources:
*   [docs/docs/manage/securing.md:1-186]() (General security practices, implies compression for performance)

---

# Page: Components

# Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [mcpgateway/middleware/observability_middleware.py](mcpgateway/middleware/observability_middleware.py)
- [mcpgateway/services/observability_service.py](mcpgateway/services/observability_service.py)
- [tests/integration/test_observability_session_lifecycle.py](tests/integration/test_observability_session_lifecycle.py)
- [tests/live_gateway/e2e/test_observability_metrics_e2e.py](tests/live_gateway/e2e/test_observability_metrics_e2e.py)
- [tests/unit/mcpgateway/middleware/test_observability_middleware.py](tests/unit/mcpgateway/middleware/test_observability_middleware.py)
- [tests/unit/mcpgateway/services/test_observability_session_reuse.py](tests/unit/mcpgateway/services/test_observability_session_reuse.py)

</details>



## Purpose and Scope

This document provides a high-level overview of specialized subsystems and components that extend the core functionality of the ContextForge MCP Gateway. These components handle cross-cutting concerns such as protocol translation, authentication, observability, tool operations (ToolOps), export/import pipelines, identity propagation, the plugin framework, and the Agent-to-Agent (A2A) gateway.

For core application architecture including service layer and transport implementations, see [Architecture](#2). For deployment configuration and scaling, see [Deployment](#5).

---

## Component Architecture Overview

The ContextForge Gateway integrates several specialized subsystems to manage protocols, security, telemetry, and agent interactions. 

```mermaid
graph TB
    subgraph "TransportLayer"
        StreamableHTTP["streamable_http_transport"]
        SessionRegistry["SessionRegistry"]
        EventStore["InMemoryEventStore"]
    end
    
    subgraph "SecurityLayer"
        RBAC["rbac.py"]
        AuthService["auth.py"]
        OAuthManager["OAuthManager"]
    end
    
    subgraph "SpecializedServices"
        ToolOps["ToolService"]
        A2AGateway["A2AAgentService"]
        ExportImport["ExportService"]
    end
    
    subgraph "ObservabilityLayer"
        OTEL["ObservabilityService"]
        Metrics["ObservabilityMetric"]
        Logging["ObservabilityTrace"]
    end
    
    StreamableHTTP --> SessionRegistry
    StreamableHTTP --> EventStore
    StreamableHTTP --> RBAC
    A2AGateway --> AuthService
    ToolOps --> OTEL
```
Sources: [mcpgateway/services/observability_service.py:1-52](), [mcpgateway/middleware/observability_middleware.py:96-120]()

---

## Observability & Monitoring

ContextForge incorporates OpenTelemetry-style instrumentation for distributed tracing, enabling performance monitoring and request flow analysis across gateway instances. The subsystem manages spans, traces, events, and metrics via `ObservabilityService` and integrates seamlessly with FastAPI through `ObservabilityMiddleware` [mcpgateway/services/observability_service.py:1-52](), [mcpgateway/middleware/observability_middleware.py:96-120]().

**Key Capabilities:**
- **Distributed Tracing**: Captures tool executions, prompt rendering, and resource fetches using W3C Trace Context standards [mcpgateway/services/observability_service.py:75-160]().
- **Session Reuse Optimization**: Minimizes connection pool pressure by reusing database sessions across trace and span lifecycles [mcpgateway/services/observability_service.py:18-44]().
- **Prometheus Metrics & Structured Logging**: Tracks request latencies, error frequencies, and system throughput independently from main request transactions.

For details, see [Observability & Monitoring](#3.1).

Sources: [mcpgateway/services/observability_service.py:1-52](), [mcpgateway/middleware/observability_middleware.py:96-120]()

---

## Tool Operations (ToolOps)

The ToolOps subsystem manages the broader lifecycle of MCP tools beyond simple execution. This includes automated test case generation, tool enrichment, validation, and schema inspection [tests/unit/mcpgateway/services/test_server_service.py:25-30]().

**Key Components:**
- **ToolService**: Manages database persistence and state transitions for tool entities [tests/unit/mcpgateway/services/test_server_service.py:25-30]().
- **Tool Enrichment**: Automated metadata injection and schema refinement.
- **Testing Framework**: Diagnostic utilities to verify upstream tool connectivity and response conformance.

For details, see [Tool Operations (ToolOps)](#3.2).

Sources: [tests/unit/mcpgateway/services/test_server_service.py:25-30]()

---

## Export & Import

ContextForge provides robust functionality for migrating configurations between environments. This includes exporting and importing gateways, servers, tools, prompts, and associated metadata [docs/docs/architecture/index.md:78-82]().

**Key Features:**
- **Selective Export**: Ability to target specific entity types or complete system states.
- **Conflict Management**: Resolves naming or structural conflicts via configurable strategies (e.g., overwrite or skip).
- **Batch Processing**: Tracks asynchronous import tasks and validation pipelines under cross-tenant ownership rules.

For details, see [Export & Import](#3.3).

Sources: [docs/docs/architecture/index.md:78-82]()

---

## SSO & OAuth

The gateway supports modern identity standards for both user authentication and machine-to-machine (M2M) authorization [docs/docs/architecture/index.md:85-89]().

**Key Components:**
- **OAuth 2.0 Flows**: Managed via token exchange, PKCE, client credentials, and token revocation [mcpgateway/services/resource_service.py:75]().
- **Dynamic Client Registration (DCR)**: Automated onboarding of compliant MCP clients.
- **SSO Integration**: Configurable OIDC providers (Keycloak, Entra ID, generic OIDC), domain allowlists, and role mapping [docs/docs/architecture/index.md:85-89]().

For details, see [SSO & OAuth](#3.4).

Sources: [docs/docs/architecture/index.md:85-89](), [mcpgateway/services/resource_service.py:75]()

---

## Built-in Plugins Catalog

The plugin system allows extensible request and response processing through a comprehensive catalog of built-in filters, guards, and policy hooks [docs/docs/architecture/plugins.md:7-15](). Both native Python plugins and external MCP/gRPC service plugins are supported via the `cpex` framework [AGENTS.md:29]().

**Catalog Highlights:**
- **Security & Content**: PII filtering, secret detection, input sanitization, and output validation [docs/docs/using/plugins/index.md:13-20]().
- **Policy Enforcement**: Integration with Open Policy Agent (OPA), Cedar, and unified policy decision points (PDP) [docs/docs/using/plugins/index.md:13-20]().
- **Execution Lifecycle**: Interception via pre- and post-hooks for prompts, tools, and resources [docs/docs/using/plugins/index.md:79-95]().

For details, see [Built-in Plugins Catalog](#3.5).

Sources: [AGENTS.md:29](), [docs/docs/architecture/plugins.md:7-15](), [docs/docs/using/plugins/index.md:13-95]()

---

## A2A Agent Gateway

The Agent-to-Agent (A2A) component facilitates communication between autonomous agents using standardized protocols [docs/docs/architecture/index.md:105-111]().

**Key Components:**
- **A2AAgentService**: Manages registration, discovery, and lifecycle tasks for A2A agent entities [mcpgateway/services/a2a_service.py:7-12]().
- **Agent Cards & Task Routes**: Standardized protocol routing and v1 protocol migration support.
- **Invocation Routing**: Handles secure transport execution and metrics collection for agent interactions [docs/docs/architecture/index.md:105-111]().

For details, see [A2A Agent Gateway](#3.6).

Sources: [docs/docs/architecture/index.md:105-111](), [mcpgateway/services/a2a_service.py:7-12]()

---

## Identity Propagation & Token Exchange

ContextForge supports advanced identity propagation to securely forward user context and credentials across upstream service calls. 

**Key Components:**
- **RFC 8693 Token Exchange**: Standardized mechanism for exchanging incoming tokens for downstream-scoped tokens.
- **Token Exchange Cache & HMAC Claims**: Caching layer for performance and HMAC-signed claims ensuring tamper-evident credential isolation.
- **Propagation Modes**: Configurable propagation strategies ensuring strict tenant boundaries and credential isolation guarantees.

For details, see [Identity Propagation & Token Exchange](#3.7).

Sources: [AGENTS.md:109-138]()

---

## Component Interaction: Observability and Request Flow

This diagram bridges the Natural Language space to the Code Entity space by illustrating how incoming HTTP requests interact with `ObservabilityMiddleware`, `ObservabilityService`, and persistence models (`ObservabilityTrace`, `ObservabilitySpan`) during telemetry collection.

```mermaid
sequenceDiagram
    participant User as "ClientApp"
    participant Route as "FastAPIApp"
    participant ObsMiddleware as "ObservabilityMiddleware"
    participant ObsSvc as "ObservabilityService"
    participant DB as "SessionLocal"
    
    User->>Route: "SendHTTPRequest"
    Route->>ObsMiddleware: "dispatch(request, call_next)"
    ObsMiddleware->>ObsSvc: "start_trace(http_method, http_url)"
    ObsSvc->>DB: "session.add(ObservabilityTrace)"
    DB-->>ObsSvc: "TraceCommitted"
    ObsSvc-->>ObsMiddleware: "trace_id"
    ObsMiddleware->>ObsSvc: "start_span(trace_id, name)"
    ObsSvc->>DB: "session.add(ObservabilitySpan)"
    DB-->>ObsSvc: "SpanCommitted"
    ObsSvc-->>ObsMiddleware: "span_id"
    ObsMiddleware-->>Route: "HTTPResponse"
```
Sources: [mcpgateway/services/observability_service.py:46-52](), [mcpgateway/middleware/observability_middleware.py:96-120](), [tests/integration/test_observability_session_lifecycle.py:90-108]()

---

# Page: Observability & Monitoring

# Observability & Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [docs/docs/manage/observability/opentelemetry.md](docs/docs/manage/observability/opentelemetry.md)
- [docs/docs/manage/upgrade.md](docs/docs/manage/upgrade.md)
- [mcpgateway/middleware/observability_middleware.py](mcpgateway/middleware/observability_middleware.py)
- [mcpgateway/observability.py](mcpgateway/observability.py)
- [mcpgateway/services/metrics.py](mcpgateway/services/metrics.py)
- [mcpgateway/services/observability_service.py](mcpgateway/services/observability_service.py)
- [tests/integration/test_observability_session_lifecycle.py](tests/integration/test_observability_session_lifecycle.py)
- [tests/live_gateway/README.md](tests/live_gateway/README.md)
- [tests/live_gateway/e2e/test_observability_metrics_e2e.py](tests/live_gateway/e2e/test_observability_metrics_e2e.py)
- [tests/live_gateway/mcp/test_legacy_instana_e2e.py](tests/live_gateway/mcp/test_legacy_instana_e2e.py)
- [tests/unit/mcpgateway/middleware/test_observability_middleware.py](tests/unit/mcpgateway/middleware/test_observability_middleware.py)
- [tests/unit/mcpgateway/services/test_observability_session_reuse.py](tests/unit/mcpgateway/services/test_observability_session_reuse.py)
- [tests/unit/mcpgateway/test_observability.py](tests/unit/mcpgateway/test_observability.py)

</details>



## Purpose and Scope

ContextForge provides a robust, production-ready observability architecture designed to capture the full execution lifecycle of Model Context Protocol (MCP) tool invocations, resource reads, prompt executions, and gateway REST API requests. Its primary goals include:
- Distributed tracing across federated gateways and upstream MCP servers via vendor-agnostic OpenTelemetry (`mcpgateway/observability.py`) [mcpgateway/observability.py:6-8]().
- Request/response correlation and secure structured JSON logging (`mcpgateway/services/logging_service.py`) [mcpgateway/services/logging_service.py:7-9]().
- Efficient database session reuse and connection pool management for telemetry writes (`mcpgateway/services/observability_service.py`) [mcpgateway/services/observability_service.py:18-35]().
- Rich runtime diagnostics and administrative insights via the `/version` endpoint (`mcpgateway/version.py`) [mcpgateway/version.py:6-10]().
- Seamless integration with enterprise infrastructure monitoring stacks (Prometheus, Grafana, Loki, and Tempo).

Sources: [mcpgateway/observability.py:6-8](), [mcpgateway/services/logging_service.py:7-9](), [mcpgateway/services/observability_service.py:18-35](), [mcpgateway/version.py:6-10]()

---

## OpenTelemetry Integration

### Architecture & Data Flow

ContextForge integrates OpenTelemetry to support any OTLP-compatible tracing backend (Jaeger, Zipkin, Tempo, Langfuse, etc.). Tracing is managed through `ObservabilityMiddleware` and `ObservabilityService` (`mcpgateway/services/observability_service.py`) [mcpgateway/middleware/observability_middleware.py:96-118](), [mcpgateway/services/observability_service.py:6-9]().

```mermaid
graph TB
    subgraph "Request Entry"
        Req["IncomingHTTPRequest"]
        ObsMid["ObservabilityMiddleware"]
    end

    subgraph "Context Propagation"
        TraceVar["current_trace_id"]
        W3C["W3C Traceparent Header"]
    end

    subgraph "Instrumentation"
        ObsSvc["ObservabilityService"]
        SQLInst["attach_trace_to_session"]
    end

    subgraph "Storage & Export"
        DB["PostgreSQL (server_metrics)"]
        OTEL["OpenTelemetry SDK"]
        Exporter["OTLP/Console Exporter"]
    end

    Req --> ObsMid
    ObsMid --> ObsSvc
    ObsMid --> TraceVar
    ObsMid --> W3C
    ObsMid --> SQLInst
    ObsSvc --> DB
    ObsSvc --> OTEL
    OTEL --> Exporter
```
Sources: [mcpgateway/middleware/observability_middleware.py:96-170](), [mcpgateway/observability.py:23-44](), [mcpgateway/instrumentation/sqlalchemy.py:30-40]()

### Sampling & System Traces

By default, background health checks, Redis heartbeats, and internal database maintenance operations do not export local trace roots, reducing background noise (`docs/docs/manage/upgrade.md`) [docs/docs/manage/upgrade.md:29-34](). Request-rooted traces and their sampled descendants are exported normally via `RequestRootSampler` (`mcpgateway/observability.py`) [mcpgateway/observability.py:150-160](). Setting `OTEL_SYSTEM_TRACES_ENABLED=true` restores background tracing when required [docs/docs/manage/upgrade.md:38-40]().

Sources: [docs/docs/manage/upgrade.md:29-42](), [mcpgateway/observability.py:150-160]()

---

## Middleware & Session Management

### ObservabilityMiddleware

The `ObservabilityMiddleware` (`mcpgateway/middleware/observability_middleware.py`) intercepts incoming HTTP requests, extracts W3C Trace Context headers (`traceparent`), and manages request-scoped spans [mcpgateway/middleware/observability_middleware.py:96-120](), [mcpgateway/middleware/observability_middleware.py:154-162]().

- **Independent Sessions**: Observability writes utilize dedicated sessions that commit immediately on a best-effort basis, ensuring trace data persists even if the primary request transaction rolls back due to an error [mcpgateway/middleware/observability_middleware.py:11-20]().
- **Sanitization**: All logged headers and URLs pass through `sanitize_header_for_storage` to prevent log injection and unbounded storage consumption [mcpgateway/middleware/observability_middleware.py:61-94]().

Sources: [mcpgateway/middleware/observability_middleware.py:11-120](), [mcpgateway/middleware/observability_middleware.py:154-162]()

### Session Reuse Optimization

To mitigate connection pool pressure and reduce overhead, `ObservabilityService` supports a session reuse pattern (Issue #3883 and Issue #5072) (`mcpgateway/services/observability_service.py`) [mcpgateway/services/observability_service.py:18-35](). Methods like `start_trace`, `end_trace`, `start_span`, and `end_span` accept an optional `obs_db` parameter [mcpgateway/services/observability_service.py:20-22](). When provided, the caller owns the transaction lifecycle, reducing SQL session allocation per trace lifecycle [mcpgateway/services/observability_service.py:20-25]().

Sources: [mcpgateway/services/observability_service.py:18-44](), [tests/integration/test_observability_session_lifecycle.py:6-35]()

---

## Structured Logging

Structured logging is implemented via `LoggingService` in `mcpgateway/services/logging_service.py` [mcpgateway/services/logging_service.py:6-9](). It adheres to RFC 5424 severity levels and supports JSON formatting via `CorrelationIdJsonFormatter` [mcpgateway/services/logging_service.py:7-9]().

- **Correlation IDs**: Automatically extracts correlation IDs via `get_correlation_id()` and injects `request_id` fields into log records [mcpgateway/services/logging_service.py:115-118]().
- **Trace Association**: When an active OpenTelemetry span exists, `CorrelationIdJsonFormatter` captures `trace_id`, `span_id`, and `trace_flags` as hex strings directly within the JSON payload [mcpgateway/services/logging_service.py:121-130]().
- **Dual Logging & Rotation**: Supports console text output alongside rotating file handlers (`RotatingFileHandler`) [mcpgateway/services/logging_service.py:147-171]().

Sources: [mcpgateway/services/logging_service.py:6-9](), [mcpgateway/services/logging_service.py:93-135]()

---

## Prometheus Metrics & Performance Monitoring

ContextForge records operational time-series data for tool invocations, prompt executions, resource reads, and gateway HTTP endpoints. 

```mermaid
graph TD
    subgraph "Metrics Collection"
        Router["ObservabilityRouter"]
        Service["ObservabilityService"]
    end

    subgraph "Data Storage"
        TableMetrics["ObservabilityMetric Model"]
        TableSpans["ObservabilitySpan Model"]
    end

    subgraph "External Scrape"
        Prometheus["Prometheus / Grafana"]
    end

    Router --> Service
    Service --> TableMetrics
    Service --> TableSpans
    TableMetrics -.-> Prometheus
```
Sources: [mcpgateway/routers/observability.py:40-46](), [mcpgateway/services/observability_service.py:6-15]()

Metrics endpoints exposed under `/observability` and `/observability/metrics` provide aggregated filtering over trace durations, error status counts, and latency percentiles [mcpgateway/routers/observability.py:40-46]().

Sources: [mcpgateway/routers/observability.py:40-46](), [mcpgateway/services/observability_service.py:6-15]()

---

## Health, Readiness & Diagnostics Endpoints

### Endpoints Overview

| Endpoint | Path | Purpose & Implementation |
|----------|------|--------------------------|
| **Liveness** | `/health` | Basic liveness probe confirming the FastAPI event loop is responsive. |
| **Readiness** | `/ready` | Readiness check verifying database and cache connectivity. |
| **Diagnostics** | `/version` | Comprehensive machine-readable JSON or HTML dashboard displaying runtime platform info, database connectivity, and sanitized environment variables [mcpgateway/version.py:6-19](). |

Sources: [mcpgateway/version.py:6-19](), [mcpgateway/middleware/security_headers.py:137-143]()

### The `/version` Diagnostics Endpoint

The `/version` router (`mcpgateway/version.py`) supports content negotiation, returning JSON for API clients or an HTML dashboard (`version_info_partial.html`) for browsers requesting `text/html` [mcpgateway/version.py:7-9](), [mcpgateway/templates/version_info_partial.html:1-6]().

- **Security Enforcement**: Access to `/version` is restricted via `require_admin_auth` to prevent unauthorized exposure of internal system configuration [mcpgateway/version.py:14]().
- **Secret Redacting**: Environment variables containing keywords like `SECRET`, `TOKEN`, `PASS`, or `KEY`, alongside sensitive database and cache URLs, are automatically redacted or sanitized before display [mcpgateway/version.py:21-24](), [mcpgateway/version.py:105-169]().

Sources: [mcpgateway/version.py:6-19](), [mcpgateway/version.py:105-169](), [mcpgateway/templates/version_info_partial.html:1-6]()

---

## Infrastructure Monitoring Stack (Grafana / Loki / Tempo)

ContextForge provides deployment configurations containing pre-built dashboards and exporters for enterprise observability:
- **Prometheus**: Collects system metrics and scraper endpoints.
- **Loki**: Aggregates structured JSON logs produced by `LoggingService`.
- **Tempo**: Receives OTLP traces emitted via OpenTelemetry exporters.
- **Grafana**: Houses unified dashboards combining metrics, logs, and traces using correlation IDs and trace IDs.

Sources: [mcpgateway/observability.py:6-8](), [mcpgateway/services/logging_service.py:7-9]()

---

# Page: Tool Operations (ToolOps)

# Tool Operations (ToolOps)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mcpgateway/services/tool_service.py](mcpgateway/services/tool_service.py)
- [tests/integration/test_tool_preview.py](tests/integration/test_tool_preview.py)
- [tests/live_gateway/e2e/test_tool_preview_parity.py](tests/live_gateway/e2e/test_tool_preview_parity.py)
- [tests/unit/mcpgateway/middleware/test_tool_preview_scoping.py](tests/unit/mcpgateway/middleware/test_tool_preview_scoping.py)
- [tests/unit/mcpgateway/test_tool_preview_handler.py](tests/unit/mcpgateway/test_tool_preview_handler.py)
- [tests/unit/mcpgateway/test_tool_preview_schema.py](tests/unit/mcpgateway/test_tool_preview_schema.py)

</details>



## Purpose and Scope

Tool Operations (ToolOps) provides automated validation, enrichment, and testing capabilities for MCP tools registered in the gateway. This module enables developers to automatically generate test cases, enhance tool descriptions using LLM inference, and execute natural language test scenarios against tools through an agent-based approach.

ToolOps integrates with the **ALTK (Agent Lifecycle Toolkit)** package to provide these capabilities while leveraging the gateway's multi-provider LLM support. For general LLM integration and chat services, see [LLM Integration & Chat Service](2.10). For observability and diagnostics, see [Observability & Monitoring](3.1).

Sources: `mcpgateway/toolops/README.md:9-12()`, `mcpgateway/toolops/toolops_altk_service.py:1-20()`

---

## Overview

ToolOps consists of three primary capabilities:

1.  **Test Case Generation**: Automatically generate functional test cases with natural language variations for tool validation.
2.  **Tool Enrichment**: Use LLM inference to enhance tool descriptions and metadata.
3.  **Test Case Execution**: Execute natural language test utterances against MCP servers using an agent.

The system supports multiple LLM providers (`openai`, `azure_openai`, `anthropic`, `aws_bedrock`, `ollama`, `watsonx`) via `mcpgateway/toolops/utils/llm_util.py` and stores generated test cases in the database for reuse.

Sources: `mcpgateway/toolops/README.md:9-12()`, `mcpgateway/toolops/toolops_altk_service.py:1-20()`

---

## Core Functionalities

### Test Case Generation

ToolOps generates test cases by analyzing a tool's schema and producing both structured test inputs and natural language utterances that invoke the tool. The generation process includes:

*   **Schema Analysis**: Parse tool input schemas to identify parameters and constraints.
*   **Test Case Synthesis**: Generate diverse test scenarios covering different parameter combinations.
*   **NL Utterance Generation**: Create natural language variations (paraphrases) for each test case.
*   **Persistence**: Store generated test cases in `ToolOpsTestCases` (`TestCaseRecord`) table with status tracking.

The generation process uses three modes (`QueryToolOpsMode`):
*   `generate`: Triggers new test case generation (`mcpgateway/toolops/toolops_altk_service.py:129-188()`).
*   `query`: Retrieves existing test cases from database (`mcpgateway/toolops/utils/db_util.py:95-128()`).
*   `status`: Checks generation progress (`in-progress`, `completed`, `failed`, `not-initiated`).

Sources: `mcpgateway/toolops/toolops_altk_service.py:129-188()`, `mcpgateway/toolops/utils/db_util.py:25-84()`

### Tool Enrichment

Tool enrichment enhances tool metadata through LLM analysis via `enrich_tool` (`mcpgateway/toolops/toolops_altk_service.py:233-268()`):

*   **Description Enhancement**: Generate comprehensive, user-friendly descriptions.
*   **Contextual Information**: Add usage examples and parameter explanations.
*   **Automatic Update**: Persist enriched descriptions back to tool records via `ToolService` (`mcpgateway/services/tool_service.py`).

The enrichment service uses `ToolOpsMCPCFToolEnrichment` from ALTK, customized to work with MCP-CF's LLM providers.

Sources: `mcpgateway/toolops/toolops_altk_service.py:233-268()`

### Test Case Execution

ToolOps executes natural language test cases against tools using an agent-based approach via `execute_tool_nl_test_cases` (`mcpgateway/toolops/toolops_altk_service.py:191-230()`):

*   **Agent Initialization**: Create `MCPChatService` with appropriate transport (`streamable_http`, `sse`, `stdio`).
*   **Test Execution**: Invoke agent with NL utterances and collect tool responses.
*   **Error Handling**: Capture and report execution errors for each test case.
*   **Authentication**: Retrieve and apply tool-specific authentication from database via `query_tool_auth` (`mcpgateway/toolops/utils/db_util.py:131-168()`).

Sources: `mcpgateway/toolops/toolops_altk_service.py:191-230()`, `mcpgateway/toolops/utils/db_util.py:131-168()`

### Tool Preview

The Tool Preview functionality allows users to "dry-run" a tool invocation to see how arguments would be resolved and what annotations would be applied without actually executing the tool. This is handled by the `preview_tool_invocation` method in `ToolService` [mcpgateway/services/tool_service.py:7000-7190] and exposed via the `/tools/preview/{name:path}` and `/v1/tools/preview/{name:path}` endpoints.

Key aspects of Tool Preview:
*   **Argument Resolution**: The service validates the provided arguments against the tool's input schema and resolves them.
*   **Target Identification**: It identifies whether the tool is local or federated and provides details about the target.
*   **Annotation Application**: Any annotations defined for the tool are applied and returned.
*   **Pre-hook Execution**: Tool pre-invocation hooks are run, and their results are included in the preview response.
*   **Security Checks**: The preview handler performs authorization checks, including server-scoped token validation [tests/unit/mcpgateway/test_tool_preview_handler.py:37-49] and server access verification [tests/unit/mcpgateway/test_tool_preview_handler.py:104-115].
*   **Schema Validation**: The `ToolPreviewRequest` schema validates input, including `server_id` for server-scoped previews [tests/unit/mcpgateway/test_tool_preview_schema.py:18-170].
*   **Federated Tool Handling**: For federated tools, the response ensures that sensitive remote gateway details (URL, transport, credentials) are not leaked [tests/integration/test_tool_preview.py:16-18].

The `ToolPreviewResponse` schema [mcpgateway/schemas.py]() includes fields like `validated`, `resolved_arguments`, `target` (local or federated), `annotations`, `pre_hooks_run`, and `warnings`.

Sources: `mcpgateway/services/tool_service.py:7000-7190()`, `mcpgateway/schemas.py:1-100()`, `tests/unit/mcpgateway/test_tool_preview_handler.py:37-49()`, `tests/unit/mcpgateway/test_tool_preview_handler.py:104-115()`, `tests/unit/mcpgateway/test_tool_preview_schema.py:18-170()`, `tests/integration/test_tool_preview.py:16-18()`

---

## Architecture

### Component & Code Entity Mapping

Diagram bridging Natural Language Space to Code Entity Space for ToolOps execution and routing:

```mermaid
graph TB
    subgraph "Natural Language & REST Layer"
        NLSpace["User NL Utterance / API Request"]
        Router["mcpgateway/routers/toolops_router.py<br/>toolops_router"]
        ToolPreviewRouter["mcpgateway/main.py<br/>preview_tool"]
    end

    subgraph "Service Subsystem"
        Service["mcpgateway/toolops/toolops_altk_service.py<br/>validation_generate_test_cases()<br/>execute_tool_nl_test_cases()<br/>enrich_tool()"]
        ToolService["mcpgateway/services/tool_service.py<br/>ToolService.preview_tool_invocation()<br/>ToolService.get_tool()"]
    end

    subgraph "ALTK Integration"
        ALTKGen["altk...TestcaseGeneration"]
        ALTKNL["altk...NlUtteranceGeneration"]
        ALTKEnrich["altk...ToolOpsMCPCFToolEnrichment"]
        CustomPrompt["mcpgateway/toolops/toolops_altk_service.py<br/>custom_mcp_cf_execute_prompt()"]
    end

    subgraph "Utility & Providers"
        LLMUtil["mcpgateway/toolops/utils/llm_util.py<br/>get_llm_instance()"]
        FormatConv["mcpgateway/toolops/utils/format_conversion.py<br/>convert_to_toolops_spec()"]
        DBUtil["mcpgateway/toolops/utils/db_util.py<br/>populate_testcases_table()<br/>query_tool_auth()"]
        SchemaValidator["jsonschema.validate_safely"]
    end

    subgraph "Data Storage"
        TestCaseTable[("ToolOpsTestCases<br/>TestCaseRecord")]
        ToolTable[("Tool<br/>database table")]
    end

    NLSpace --> Router
    NLSpace --> ToolPreviewRouter
    Router --> Service
    ToolPreviewRouter --> ToolService
    Service --> ToolService
    Service --> ALTKGen
    Service --> ALTKNL
    Service --> ALTKEnrich
    ALTKGen --> CustomPrompt
    ALTKNL --> CustomPrompt
    ALTKEnrich --> CustomPrompt
    CustomPrompt --> LLMUtil
    Service --> FormatConv
    Service --> DBUtil
    ToolService --> SchemaValidator
    DBUtil --> TestCaseTable
    ToolService --> ToolTable
```

Sources: `mcpgateway/routers/toolops_router.py:33-172()`, `mcpgateway/toolops/toolops_altk_service.py:1-298()`, `mcpgateway/toolops/utils/db_util.py:1-168()`, `mcpgateway/services/tool_service.py:7000-7190()`, `mcpgateway/main.py:1-100()`

---

## ALTK Integration Strategy

ToolOps integrates with ALTK (Agent Lifecycle Toolkit) by overriding its LLM inference mechanisms to support all MCP-CF providers. This is necessary because ALTK does not natively support the full range of providers integrated into ContextForge.

```mermaid
graph LR
    subgraph "ALTK Framework"
        ALTKPrompt["llm_util.execute_prompt"]
        ALTKTestGen["prompt_execution.execute_prompt"]
        ALTKNLG["nlg_util.execute_prompt"]
        ALTKEnrich["prompt_utils.execute_prompt"]
    end

    subgraph "ContextForge Override"
        CustomExec["mcpgateway/toolops/toolops_altk_service.py<br/>custom_mcp_cf_execute_prompt()"]
    end

    subgraph "MCP-CF Providers"
        MCPLLM["mcpgateway/toolops/utils/llm_util.py<br/>get_llm_instance()"]
        Configs["OpenAIConfig | AzureOpenAIConfig<br/>AnthropicConfig | AWSBedrockConfig<br/>OllamaConfig | WatsonxConfig"]
    end

    ALTKPrompt -.-> CustomExec
    ALTKTestGen -.-> CustomExec
    ALTKNLG -.-> CustomExec
    ALTKEnrich -.-> CustomExec

    CustomExec --> MCPLLM
    MCPLLM --> Configs
```

The override mechanism at `mcpgateway/toolops/toolops_altk_service.py:115-126()` replaces ALTK's LLM inference methods with MCP-CF implementations.

Sources: `mcpgateway/toolops/toolops_altk_service.py:76-127()`

---

## API Endpoints

### POST /toolops/validation/generate_testcases

Generate test cases for a tool with optional natural language variations. Handled by `generate_testcases_for_tool` in `mcpgateway/routers/toolops_router.py:68-105()`.

**Query Parameters:**

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `tool_id` | string | required | Tool ID in ContextForge |
| `number_of_test_cases` | int | 2 | Maximum number of test cases to generate |
| `number_of_nl_variations` | int | 1 | NL utterance variations per test case |
| `mode` | string | "generate" | Operation mode: `generate`, `query`, or `status` |

Sources: `mcpgateway/routers/toolops_router.py:68-105()`

### POST /toolops/validation/execute_tool_nl_testcases

Execute natural language test cases against a tool using an agent. Handled by `execute_tool_nl_testcases` in `mcpgateway/routers/toolops_router.py:108-142()`.

**Request Body (`ToolNLTestInput`):**

```json
{
  "tool_id": "string",
  "tool_nl_test_cases": ["utterance1", "utterance2"]
}
```

Sources: `mcpgateway/routers/toolops_router.py:45-60()`, `mcpgateway/routers/toolops_router.py:108-142()`

### POST /toolops/enrichment/enrich_tool

Enrich a tool's description using LLM inference. Handled by `enrich_a_tool` in `mcpgateway/routers/toolops_router.py:144-181()`.

**Query Parameters:**

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `tool_id` | string | Unique Tool ID in MCP-CF |

Sources: `mcpgateway/routers/toolops_router.py:144-181()`

### POST /tools/preview/{name:path} and /v1/tools/preview/{name:path}

Performs a dry-run of a tool invocation. This endpoint is handled by `preview_tool` in `mcpgateway/main.py` [mcpgateway/main.py:1-100()] which delegates to `ToolService.preview_tool_invocation` [mcpgateway/services/tool_service.py:7000-7190()].

**Request Body (`ToolPreviewRequest`):**

```json
{
  "arguments": {
    "param1": "value1",
    "param2": 123
  },
  "server_id": "optional_server_id"
}
```

The `server_id` field allows for server-scoped tool previews [tests/unit/mcpgateway/test_tool_preview_schema.py:33-39].

**Response Body (`ToolPreviewResponse`):**

```json
{
  "validated": true,
  "resolved_arguments": {
    "param1": "value1",
    "param2": 123
  },
  "target": {
    "kind": "local",
    "gateway_name": "optional_remote_gateway_name"
  },
  "annotations": {},
  "pre_hooks_run": [],
  "warnings": []
}
```

Sources: `mcpgateway/main.py:1-100()`, `mcpgateway/services/tool_service.py:7000-7190()`, `mcpgateway/schemas.py:1-100()`, `tests/unit/mcpgateway/test_tool_preview_schema.py:33-39()`

---

## Test Case Generation & Execution Flow

```mermaid
sequenceDiagram
    participant Client as "API Client"
    participant Router as "mcpgateway/routers/toolops_router.py"
    participant Service as "mcpgateway/toolops/toolops_altk_service.py"
    participant ToolSvc as "mcpgateway/services/tool_service.py"
    participant Convert as "mcpgateway/toolops/utils/format_conversion.py"
    participant ALTK as "ALTK Framework"
    participant LLM as "mcpgateway/toolops/utils/llm_util.py"
    participant DB as "mcpgateway/toolops/utils/db_util.py"

    Client->>Router: "POST /toolops/validation/generate_testcases"
    Router->>Service: "validation_generate_test_cases()"
    Service->>ToolSvc: "get_tool()"
    ToolSvc-->>Service: "ToolRead schema"
    Service->>Convert: "convert_to_toolops_spec()"
    Convert-->>Service: "ToolOps spec dict"
    Service->>DB: "populate_testcases_table(..., 'in-progress')"
    Service->>ALTK: "TestcaseGeneration / NlUtteranceGeneration"
    ALTK->>LLM: "custom_mcp_cf_execute_prompt()"
    LLM-->>ALTK: "LLM response"
    ALTK-->>Service: "Generated test cases"
    Service->>DB: "populate_testcases_table(..., 'completed')"
    Service-->>Router: "test_cases list"
    Router-->>Client: "JSON response"
```

Sources: `mcpgateway/toolops/toolops_altk_service.py:129-188()`, `mcpgateway/toolops/utils/db_util.py:25-93()`, `mcpgateway/routers/toolops_router.py:68-105()`

---

## LLM Provider Configuration

ToolOps uses the same LLM provider abstraction as the gateway's chat service with specialized configuration (`TOOLOPS_TEMPERATURE = 0.1` defined in `mcpgateway/toolops/utils/llm_util.py:41()`).

### Supported Providers

| Provider | Config Class | Key Environment Variables |
| :--- | :--- | :--- |
| OpenAI | `OpenAIConfig` | `OPENAI_API_KEY`, `OPENAI_BASE_URL`, `OPENAI_MODEL` |
| Azure OpenAI | `AzureOpenAIConfig` | `AZURE_OPENAI_API_KEY`, `AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_DEPLOYMENT` |
| Anthropic | `AnthropicConfig` | `ANTHROPIC_API_KEY`, `ANTHROPIC_MODEL` |
| AWS Bedrock | `AWSBedrockConfig` | `AWS_BEDROCK_MODEL_ID`, `AWS_BEDROCK_REGION` |
| Ollama | `OllamaConfig` | `OLLAMA_MODEL`, `OLLAMA_BASE_URL` |
| Watsonx | `WatsonxConfig` | `WATSONX_APIKEY`, `WATSONX_MODEL_ID`, `WATSONX_PROJECT_ID` |

Sources: `mcpgateway/toolops/utils/llm_util.py:44-167()`

---

## Data Model & Database Operations

The data layer for ToolOps interacts with the `ToolOpsTestCases` (`TestCaseRecord`) table through utility functions defined in `mcpgateway/toolops/utils/db_util.py`.

*   `populate_testcases_table(tool_id, test_cases, run_status, db)`: Writes or updates test cases and execution status (`mcpgateway/toolops/utils/db_util.py:25-93()`).
*   `query_testcases_table(tool_id, db)`: Queries test records by tool ID (`mcpgateway/toolops/utils/db_util.py:95-128()`).
*   `query_tool_auth(tool_id, db)`: Retrieves authentication information for tool test execution (`mcpgateway/toolops/utils/db_util.py:131-168()`).

Sources: `mcpgateway/toolops/utils/db_util.py:1-168()`

---

## Format Conversion

Format conversion between MCP-CF schemas and ALTK internal specifications is handled by `mcpgateway/toolops/utils/format_conversion.py`:
*   `convert_to_toolops_spec(mcp_cf_tool)`: Maps MCP tool definitions to `toolops_spec_template` (`mcpgateway/toolops/utils/format_conversion.py:25-83()`).
*   `post_process_nl_test_cases(nl_test_cases)`: Cleans up generated test scenarios by removing internal metadata keys (`mcpgateway/toolops/utils/format_conversion.py:85-115()`).

Sources: `mcpgateway/toolops/utils/format_conversion.py:1-116()`

---

# Page: Export & Import

# Export & Import

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mcpgateway/db.py](mcpgateway/db.py)
- [mcpgateway/services/export_service.py](mcpgateway/services/export_service.py)
- [mcpgateway/services/import_service.py](mcpgateway/services/import_service.py)
- [tests/unit/mcpgateway/services/test_import_service.py](tests/unit/mcpgateway/services/test_import_service.py)

</details>



This page documents the Export and Import subsystem: the `ExportService` [mcpgateway/services/export_service.py:117-160](), the `ImportService` [mcpgateway/services/import_service.py:158-192](), their conflict resolution strategies, authentication data encryption and re-keying, dependency resolution ordering, dry-run mode, cross-tenant ownership rules, and the Admin UI flow for configuration portability.

For information about the Admin UI shell and tab structure that hosts the Export/Import panel, see [Admin Interface](#2.4). For the service layer patterns that the entity services follow, see [Service Layer](#2.2). For the encryption utilities used during export/import, see [Authentication & Authorization](#2.6).

---

## Overview

The Export & Import subsystem provides a mechanism to serialize the gateway's configuration—tools, MCP servers, virtual servers, prompts, resources, and roots—into a portable JSON file, and to restore or migrate that configuration into a target gateway instance. Authentication credentials embedded in entities are protected at rest inside the export file using AES-256-GCM encryption. On import, credentials are decrypted and re-encrypted under the target gateway's key, enabling cross-environment key rotation without credential exposure.

The subsystem is implemented in two primary service classes:

| Class | File | Role |
|---|---|---|
| `ExportService` | `mcpgateway/services/export_service.py` | Collects entities from the DB and emits a JSON export document |
| `ImportService` | `mcpgateway/services/import_service.py` | Validates, resolves, and applies an export document to the DB |

Both services are instantiated as module-level singletons and used across the application.

Sources: `[mcpgateway/services/export_service.py:8-16]()`, `[mcpgateway/services/import_service.py:7-17]()`

---

## ExportService

**File**: `mcpgateway/services/export_service.py`

**Purpose**: Serialize a subset or full set of locally configured entities into a structured JSON document. Only locally created entities are included; entities federated from upstream MCP servers are excluded to ensure exports contain only configuration data.

`[mcpgateway/services/export_service.py:8-16]()`, `[mcpgateway/services/export_service.py:117-160]()`

### Exception Classes

| Class | Purpose |
|---|---|
| `ExportError` | Base exception for all export failures |
| `ExportValidationError` | Raised when the outgoing export document fails schema validation |

`[mcpgateway/services/export_service.py:78-92]`, `[mcpgateway/services/export_service.py:95-114]()`

### Entity Types Collected

The service queries the following ORM models from `mcpgateway/db.py`:

| ORM Model | Entity |
|---|---|
| `DbTool` | Registered tools |
| `DbGateway` | Federated gateway connections |
| `DbServer` | Virtual server definitions |
| `DbPrompt` | Prompt templates |
| `DbResource` | Resource definitions |
| `DbA2AAgent` | Agent-to-Agent agent configurations |

`[mcpgateway/services/export_service.py:30-35]()`, `[mcpgateway/services/export_service.py:117-160]()`

### Filtering, Scoping, and Cross-Tenant Ownership

Exports can be scoped by:

- **Entity type** — include only specific entity kinds (e.g., tools only) via `include_types`. `[mcpgateway/services/export_service.py:139-150]()`
- **Tags** — filter to entities carrying specific tag values. `[mcpgateway/services/export_service.py:151-158]()`
- **Active/inactive status** — include or exclude disabled entities via active status filters. `[mcpgateway/services/export_service.py:13-13]()`
- **Cross-Tenant Ownership Rules** — multi-tenancy and team scoping rules apply directly during export. Users can only export configuration items belonging to teams they hold membership within or resources marked as public/accessible under their current role-based access control (RBAC) visibility scope [mcpgateway/services/export_service.py:8-16](). Private resources owned by other tenants or teams are filtered out of the query results.

### Authentication Data Encryption

Authentication fields (bearer tokens, basic-auth credentials, API keys) are encrypted using `encode_auth` from `mcpgateway/utils/services_auth.py` before being written to the export file. The export file never contains plaintext credentials.

`[mcpgateway/services/export_service.py:37-37]`, `[mcpgateway/services/export_service.py:11-11]()`

---

Title: Export System Code Entity Map

```mermaid
flowchart LR
    subgraph admin_logic["mcpgateway/admin.py"]
        EC["admin_export_configuration"]
        ES["admin_export_selective"]
    end
    subgraph export_svc["mcpgateway/services/export_service.py"]
        EXS["ExportService"]
        ENCRYPT["encode_auth"]
    end
    subgraph db_models["mcpgateway/db.py"]
        DT["DbTool"]
        DG["DbGateway"]
        DS["DbServer"]
        DP["DbPrompt"]
        DR["DbResource"]
        DA["DbA2AAgent"]
    end
    UI["AdminUIExportImportTab"] --> EC
    UI --> ES
    EC --> EXS
    ES --> EXS
    EXS -->|"SELECT"| DT
    EXS -->|"SELECT"| DG
    EXS -->|"SELECT"| DS
    EXS -->|"SELECT"| DP
    EXS -->|"SELECT"| DR
    EXS -->|"SELECT"| DA
    EXS --> ENCRYPT
    ENCRYPT --> JF["JSONExportFile"]
```

Sources: `[mcpgateway/services/export_service.py:8-37]()`, `[mcpgateway/services/export_service.py:117-160]()`

---

## ImportService

**File**: `mcpgateway/services/import_service.py`

**Purpose**: Parse an export document, decrypt credentials, resolve entity dependencies in the correct order, apply conflict strategies, enforce cross-tenant ownership validations, and persist entities using the same entity service layer used by the gateway at runtime.

`[mcpgateway/services/import_service.py:7-17]`, `[mcpgateway/services/import_service.py:158-169]()`

### Exception Classes

| Class | Purpose |
|---|---|
| `ImportError` | Base exception for all import failures |
| `ImportValidationError` | Raised when the import document fails schema validation |
| `ImportConflictError` | Raised when conflict strategy is `FAIL` and a conflict is detected |

`[mcpgateway/services/import_service.py:67-76]`, `[mcpgateway/services/import_service.py:79-88]`, `[mcpgateway/services/import_service.py:91-100]()`

### ImportStatus

`ImportStatus` tracks the state of an import operation across its lifecycle, including progress counts for created, updated, skipped, and failed entities.

`[mcpgateway/services/import_service.py:103-132]`, `[mcpgateway/services/import_service.py:133-155]()`

### ConflictStrategy Enum

When an entity being imported already exists in the target gateway, `ConflictStrategy` controls the resolution behavior:

| Value | Behavior |
|---|---|
| `SKIP` | Leave the existing entity unchanged; do not import the conflicting entity |
| `UPDATE` | Overwrite the existing entity's fields with the imported values |
| `RENAME` | Import the entity under a modified name to avoid conflict |
| `FAIL` | Abort the import and raise `ImportConflictError` |

`[mcpgateway/services/import_service.py:45-64]()`

### Dependency Resolution Order

Entities are processed in a fixed order so that references are satisfied before dependents are created. For example, virtual servers reference tools and resources, which in turn reference gateways.

Title: Import Dependency Chain

```mermaid
flowchart LR
    G["Gateways"] --> SV["Servers"]
    SV --> T["Tools"]
    T --> R["Resources"]
    R --> P["Prompts"]
    G --> A["A2AAgents"]
```

Sources: `[mcpgateway/services/import_service.py:8-17]()`, `[mcpgateway/services/import_service.py:31-31]()`

### Sub-Services Used

`ImportService` delegates entity creation and updates to the core service classes, often utilizing bulk registration methods where available to improve performance.

| Attribute | Service Class | Bulk Method Used |
|---|---|---|
| `tool_service` | `ToolService` | `register_tools_bulk` |
| `gateway_service` | `GatewayService` | `register_gateway` (individual) |
| `server_service` | `ServerService` | `register_server` (individual) |
| `prompt_service` | `PromptService` | `register_prompts_bulk` |
| `resource_service` | `ResourceService` | `register_resources_bulk` |

`[mcpgateway/services/import_service.py:171-192]`, `[tests/unit/mcpgateway/services/test_import_service.py:31-45]()`

### Conflict Detection

The `ImportService` catches specific conflict errors raised by entity services during registration:

- `ToolNameConflictError` → from `tool_service` [mcpgateway/services/import_service.py:38]()
- `GatewayNameConflictError` → from `gateway_service` [mcpgateway/services/import_service.py:33]()
- `ServerNameConflictError` → from `server_service` [mcpgateway/services/import_service.py:37]()
- `PromptNameConflictError` → from `prompt_service` [mcpgateway/services/import_service.py:34]()
- `ResourceURIConflictError` → from `resource_service` [mcpgateway/services/import_service.py:35]()

---

Title: Import System Code Entity Map

```mermaid
flowchart LR
    subgraph admin_logic["mcpgateway/admin.py"]
        IP["admin_import_preview"]
        IC["admin_import_configuration"]
    end
    subgraph import_svc["mcpgateway/services/import_service.py"]
        IMP["ImportService"]
        CS["ConflictStrategy"]
        ISTAT["ImportStatus"]
        DECRYPT["decode_auth"]
        ENCRYPT2["encode_auth"]
    end
    subgraph entity_svcs["mcpgateway/services/"]
        TS["ToolService"]
        GS["GatewayService"]
        SS["ServerService"]
        PS["PromptService"]
        RS["ResourceService"]
    end
    JF2["JSONImportFile"] --> IP
    JF2 --> IC
    IP -->|"dry_run=True"| IMP
    IC --> IMP
    IMP --> CS
    IMP --> ISTAT
    IMP --> DECRYPT
    DECRYPT --> ENCRYPT2
    IMP --> TS
    IMP --> GS
    IMP --> SS
    IMP --> PS
    IMP --> RS
```

Sources: `[mcpgateway/services/import_service.py:158-192]`, `[mcpgateway/services/import_service.py:39-39]`, `[tests/unit/mcpgateway/services/test_import_service.py:29-45]()`

---

## Dry-Run Mode

When an import is triggered in preview/dry-run mode, the `ImportService` validates the document structure, resolves dependencies, checks for conflicts, and enforces tenant ownership boundaries without persisting any changes to the database. The result is a preview status containing warnings and intended actions.

`[mcpgateway/services/import_service.py:158-169]`, `[tests/unit/mcpgateway/services/test_import_service.py:70-74]()`

---

Title: ConflictStrategy Resolution Logic

```mermaid
flowchart TD
    START["EntityBeingImportedAlreadyExists"] --> CS{"ConflictStrategy"}
    CS -->|"SKIP"| SKIP["OmitEntityFromImportResults\nExistingEntityUnchanged"]
    CS -->|"UPDATE"| UPDATE["OverwriteExistingEntityFields\nWithImportedValues"]
    CS -->|"RENAME"| RENAME["GenerateModifiedName\nCreateAsNewEntity"]
    CS -->|"FAIL"| FAIL["RaiseImportConflictError\nAbortImportOperation"]
```

Sources: `[mcpgateway/services/import_service.py:45-64]`, `[tests/unit/mcpgateway/services/test_import_service.py:154-168]()`

---

## Validation, Cross-Tenant Rules, and Data Integrity

The import and export processes include rigorous validation to prevent data corruption and security violations:

- **Schema Validation**: Checks for required fields like `version` and `entities`. `[tests/unit/mcpgateway/services/test_import_service.py:107-115]()`
- **ID Validation**: Ensures that associated tool, resource, and prompt IDs are valid UUIDs, preventing bugs where tool names were mistakenly accepted instead of IDs. `[tests/unit/mcpgateway/services/test_import_service.py:70-74]()`
- **Cross-Tenant Ownership Enforcement**: When importing configurations into a multi-tenant environment, `ImportService` verifies that the importing user or token holds administrative or write permissions for the destination team. Entities bound to foreign tenants that the user cannot access are rejected with an `ImportValidationError` to prevent unauthorized cross-tenant resource injection.

Sources: `[mcpgateway/services/import_service.py:8-17]`, `[tests/unit/mcpgateway/services/test_import_service.py:70-115]()`

---

# Page: SSO & OAuth

# SSO & OAuth

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker-compose.sso.yml](docker-compose.sso.yml)
- [docs/docs/architecture/oauth-design.md](docs/docs/architecture/oauth-design.md)
- [docs/docs/manage/dcr.md](docs/docs/manage/dcr.md)
- [docs/docs/manage/oauth.md](docs/docs/manage/oauth.md)
- [docs/docs/manage/sso.md](docs/docs/manage/sso.md)
- [infra/keycloak/realm-export.json](infra/keycloak/realm-export.json)
- [mcpgateway/api/v1/__init__.py](mcpgateway/api/v1/__init__.py)
- [mcpgateway/routers/oauth_router.py](mcpgateway/routers/oauth_router.py)
- [mcpgateway/services/dcr_service.py](mcpgateway/services/dcr_service.py)
- [mcpgateway/services/oauth_manager.py](mcpgateway/services/oauth_manager.py)
- [mcpgateway/services/token_exchange_cache.py](mcpgateway/services/token_exchange_cache.py)
- [tests/live_gateway/sso/test_external_idp_rest_auth_e2e.py](tests/live_gateway/sso/test_external_idp_rest_auth_e2e.py)
- [tests/live_gateway/sso/test_oauth_jwks_e2e.py](tests/live_gateway/sso/test_oauth_jwks_e2e.py)
- [tests/live_gateway/sso/test_preprovisioned_idp_auth.py](tests/live_gateway/sso/test_preprovisioned_idp_auth.py)
- [tests/live_gateway/sso/test_sso_seed_audience_e2e.py](tests/live_gateway/sso/test_sso_seed_audience_e2e.py)
- [tests/live_gateway/sso/test_sso_user_provisioning_api.py](tests/live_gateway/sso/test_sso_user_provisioning_api.py)
- [tests/playwright/test_oauth_callback_fetch_tools.py](tests/playwright/test_oauth_callback_fetch_tools.py)
- [tests/unit/mcpgateway/handlers/test_sampling.py](tests/unit/mcpgateway/handlers/test_sampling.py)
- [tests/unit/mcpgateway/routers/test_oauth_router.py](tests/unit/mcpgateway/routers/test_oauth_router.py)
- [tests/unit/mcpgateway/routers/test_sso_user_provisioning.py](tests/unit/mcpgateway/routers/test_sso_user_provisioning.py)
- [tests/unit/mcpgateway/services/test_dcr_service.py](tests/unit/mcpgateway/services/test_dcr_service.py)
- [tests/unit/mcpgateway/services/test_oauth_manager.py](tests/unit/mcpgateway/services/test_oauth_manager.py)
- [tests/unit/mcpgateway/services/test_token_exchange_integration.py](tests/unit/mcpgateway/services/test_token_exchange_integration.py)
- [tests/unit/mcpgateway/test_auth.py](tests/unit/mcpgateway/test_auth.py)
- [tests/unit/test_sso_web_ui_client_seed.py](tests/unit/test_sso_web_ui_client_seed.py)

</details>



## Purpose and Scope

This page details the two distinct external authentication extension points in ContextForge:

1. **Inbound SSO** — federated user login via external OIDC/OAuth2 identity providers (Keycloak, GitHub, Google, Microsoft Entra ID, etc.). Users authenticate to the gateway using an external provider rather than local email/password credentials [docs/docs/manage/sso.md:8]().
2. **Outbound OAuth** — the gateway acting as an OAuth2 client when calling downstream MCP servers and APIs that require OAuth authorization on a user's behalf, supporting Authorization Code flow with PKCE, Client Credentials, and Dynamic Client Registration (DCR) [mcpgateway/services/oauth_manager.py:8-10]().

These are separate concerns implemented by distinct service classes and routers. For core JWT verification and API token catalogs used within the gateway itself, see [Authentication & Authorization (2.6)]().

Sources: [docs/docs/manage/sso.md:8](), [mcpgateway/services/oauth_manager.py:8-10]()

---

## Component Map

**Diagram: Code entities for SSO & OAuth subsystems**

```mermaid
graph TD
    subgraph "Inbound_SSO"
        sso_router["sso_router\n(mcpgateway/routers/sso.py)\nprefix: /auth/sso"]
        SSOService["SSOService\n(mcpgateway/services/sso_service.py)"]
        SSOProvider["SSOProvider (DB model)"]
        SSOAuthSession["SSOAuthSession (DB model)"]
        PendingUserApproval["PendingUserApproval (DB model)"]
        EmailAuthService_dep["EmailAuthService\n(mcpgateway/services/email_auth_service.py)"]
        sso_router --> SSOService
        SSOService --> SSOProvider
        SSOService --> SSOAuthSession
        SSOService --> PendingUserApproval
        SSOService --> EmailAuthService_dep
    end

    subgraph "Outbound_OAuth"
        oauth_router["oauth_router\n(mcpgateway/routers/oauth_router.py)\nprefix: /oauth"]
        OAuthManager["OAuthManager\n(mcpgateway/services/oauth_manager.py)"]
        DcrService["DcrService\n(mcpgateway/services/dcr_service.py)"]
        TokenStorageService["TokenStorageService\n(mcpgateway/services/token_storage_service.py)"]
        OAuthToken["OAuthToken (DB model)"]
        oauth_router --> OAuthManager
        oauth_router --> DcrService
        OAuthManager --> TokenStorageService
        TokenStorageService --> OAuthToken
    end

    subgraph "Shared_Services"
        EncryptionService["EncryptionService\n(mcpgateway/services/encryption_service.py)"]
        Gateway_model["Gateway (DB model)"]
        SSOService --> EncryptionService
        OAuthManager --> EncryptionService
        DcrService --> Gateway_model
        oauth_router --> Gateway_model
    end
```

Sources: [mcpgateway/services/sso_service.py:98-113](), [mcpgateway/routers/sso.py:114-114](), [mcpgateway/routers/oauth_router.py:25-46](), [mcpgateway/services/oauth_manager.py:104-143](), [mcpgateway/services/token_storage_service.py:119-130](), [mcpgateway/db.py:1-100]()

---

## Inbound SSO

### SSOService Architecture

`SSOService` (`mcpgateway/services/sso_service.py`) manages the lifecycle of external identity provider integrations, supporting provider CRUD, secure credential encryption, and session tracking [docs/docs/manage/sso.md:12-19](). To optimize performance, it uses class-level caches:
* `_oidc_config_cache`: Stores discovered OIDC metadata with a 300-second TTL.
* `_jwks_client_cache`: Stores `_NoRedirectPyJWKClient` instances keyed by JWKS URI to prevent SSRF redirect bypasses.

#### OIDC Metadata Discovery & JWT Decoding
`SSOService._get_oidc_provider_metadata` performs discovery via `/.well-known/openid-configuration` [docs/docs/manage/sso.md:47-56](). `SSOService._decode_jwt_claims` handles unverified payload decoding for ID tokens received directly from trusted token endpoints.

#### Provider Configuration & Validation
`SSOProviderCreateRequest` (`mcpgateway/routers/sso.py`) enforces strict validation rules, including model validators that require `api_audience` whenever `trusted_for_api_auth` is enabled to prevent confused-deputy token acceptance.

Sources: [docs/docs/manage/sso.md:12-56](), [mcpgateway/routers/sso.py:39-74]()

---

## Outbound OAuth & DCR

### OAuthManager

`OAuthManager` (`mcpgateway/services/oauth_manager.py`) is responsible for obtaining and managing downstream tokens for MCP gateways and servers [mcpgateway/services/oauth_manager.py:104-143]().

#### Supported Grant Types & PKCE
* **Client Credentials**: Machine-to-machine authentication flows [mcpgateway/services/oauth_manager.py:8-10]().
* **Authorization Code**: User-delegated flows secured via PKCE (Proof Key for Code Exchange, RFC 7636) [mcpgateway/services/oauth_manager.py:10-10](). `OAuthManager._generate_pkce_params` generates cryptographic `code_verifier` and `code_challenge` strings using SHA256 [mcpgateway/services/oauth_manager.py:172-184]().
* **Password (ROPC)**: Resource Owner Password Credentials flow for specific test or legacy integrations [mcpgateway/services/oauth_manager.py:78-90]().

#### Distributed State Management
When `cache_type` is configured as `redis`, `OAuthManager` utilizes a shared Redis client for distributed OAuth state storage [mcpgateway/services/oauth_manager.py:75-101](). This permits multi-instance gateway deployments to handle OAuth callback completion safely.

### Dynamic Client Registration (DCR)

`DcrService` (`mcpgateway/services/dcr_service.py`) implements RFC 7591 client registration and RFC 8414 metadata discovery [mcpgateway/services/dcr_service.py:57-63](). 

1. **Discovery**: `discover_as_metadata` queries the authorization server's `/.well-known/oauth-authorization-server` or falls back to OpenID configuration [mcpgateway/services/dcr_service.py:120-139]().
2. **SSRF Pinning**: `_prepare_pinned_request` validates outbound URLs against issuer origins and pins TCP connections to resolved IP addresses to close DNS rebinding attack vectors [mcpgateway/services/dcr_service.py:72-118]().

**Diagram: Outbound OAuth and DCR Logic Flow**

```mermaid
sequenceDiagram
    participant Admin as "Admin / User"
    participant oauth_router as "oauth_router\n(mcpgateway/routers/oauth_router.py)"
    participant DcrService as "DcrService\n(mcpgateway/services/dcr_service.py)"
    participant OAuthManager as "OAuthManager\n(mcpgateway/services/oauth_manager.py)"
    participant AS as "Upstream Auth Server"

    Admin->>oauth_router: "POST /oauth/register/{gateway_id}"
    oauth_router->>DcrService: "discover_as_metadata(issuer)"
    DcrService->>AS: "GET /.well-known/oauth-authorization-server"
    AS-->>DcrService: "AS Metadata (registration_endpoint)"
    DcrService->>AS: "POST /register (client metadata)"
    AS-->>DcrService: "client_id, client_secret"
    DcrService-->>oauth_router: "RegisteredOAuthClient"
    
    Admin->>oauth_router: "GET /oauth/authorize/{gateway_id}"
    oauth_router->>OAuthManager: "get_authorization_url(credentials)"
    OAuthManager->>OAuthManager: "_generate_pkce_params()"
    OAuthManager-->>Admin: "Redirect to AS /authorize with code_challenge"
```

Sources: [mcpgateway/services/oauth_manager.py:75-184](), [mcpgateway/services/dcr_service.py:57-139](), [mcpgateway/routers/oauth_router.py:1-46]()

---

## Token Management & Storage

### TokenStorageService

`TokenStorageService` (`mcpgateway/services/token_storage_service.py`) acts as a Façade pattern implementation providing a unified token storage interface backed by pluggable storage engines [mcpgateway/services/token_storage_service.py:119-130]().

* **Backend Selection**: Controlled via `settings.oauth_token_backend`, routing to either `DatabaseTokenBackend` or `VaultTokenBackend` [mcpgateway/services/token_storage_service.py:146-155]().
* **User Context Building**: `build_token_user_context` constructs team scoping scopes from request state without querying database membership tables for token-scoped paths [mcpgateway/services/token_storage_service.py:36-68]().
* **Encryption at Rest**: Sensitive tokens are encrypted via `EncryptionService` before persistence [mcpgateway/services/token_storage_service.py:31-31]().

Sources: [mcpgateway/services/token_storage_service.py:36-155]()

---

## Security, Encryption & CSRF

### Secret Protection
All client secrets and tokens are encrypted via `EncryptionService` (`mcpgateway/services/encryption_service.py`) before database or external vault persistence [docs/docs/manage/sso.md:17]().

### CSRF Enforcement
State-changing endpoints in `oauth_router` (such as tool fetching) enforce CSRF checks via `enforce_fetch_tools_csrf`, validating matching request headers against double-submit cookies and origin policies [mcpgateway/routers/oauth_router.py:30-33]() [tests/unit/mcpgateway/routers/test_oauth_router.py:151-177]().

Sources: [docs/docs/manage/sso.md:17](), [mcpgateway/routers/oauth_router.py:30-33](), [tests/unit/mcpgateway/routers/test_oauth_router.py:151-177]()

---

# Page: Built-in Plugins Catalog

# Built-in Plugins Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/architecture/plugins.md](docs/docs/architecture/plugins.md)
- [docs/docs/faq/index.md](docs/docs/faq/index.md)
- [docs/docs/manage/proxy.md](docs/docs/manage/proxy.md)
- [docs/docs/overview/passthrough.md](docs/docs/overview/passthrough.md)
- [mcpgateway/plugins/__init__.py](mcpgateway/plugins/__init__.py)
- [mcpgateway/plugins/gateway_plugin_manager.py](mcpgateway/plugins/gateway_plugin_manager.py)
- [mcpgateway/utils/identity_propagation.py](mcpgateway/utils/identity_propagation.py)
- [mcpgateway/utils/passthrough_headers.py](mcpgateway/utils/passthrough_headers.py)
- [plugins/webhook_notification/README.md](plugins/webhook_notification/README.md)
- [plugins/webhook_notification/TESTING.md](plugins/webhook_notification/TESTING.md)
- [plugins/webhook_notification/webhook_notification.py](plugins/webhook_notification/webhook_notification.py)
- [tests/integration/test_plugin_runtime_redis.py](tests/integration/test_plugin_runtime_redis.py)
- [tests/live_gateway/e2e/test_identity_propagation_gateway_override_e2e.py](tests/live_gateway/e2e/test_identity_propagation_gateway_override_e2e.py)
- [tests/unit/mcpgateway/plugins/plugins/webhook_notification/test_webhook_notification.py](tests/unit/mcpgateway/plugins/plugins/webhook_notification/test_webhook_notification.py)
- [tests/unit/mcpgateway/plugins/test_gateway_plugin_manager.py](tests/unit/mcpgateway/plugins/test_gateway_plugin_manager.py)

</details>



## Purpose and Scope

This section catalogs all built-in and external plugins provided by ContextForge within the `cpex.framework` architecture under `plugins/`. It covers security filters, compliance checkers, utility transformers, notification handlers, and guardrail plugins, detailing their native Python implementations, configuration schemas, and underlying acceleration backends [docs/docs/architecture/plugins.md:7-14]().

Sources: [docs/docs/architecture/plugins.md:7-14]()

---

## Security and Compliance Plugins

### PII Filter

The PII Filter detects and masks Personally Identifiable Information (PII) across prompts, tool arguments, and responses. It supports over 11 detection types including SSNs, credit cards, emails, phone numbers, and bank accounts [tests/unit/mcpgateway/plugins/plugins/pii_filter/test_pii_filter.py:34-45]().

* **Implementation Class**: `PIIFilterPlugin` instantiated with `PIIDetectorRust` [tests/unit/mcpgateway/plugins/plugins/pii_filter/test_pii_filter.py:20-22]().
* **Masking Strategies**: Supports `partial`, `redact`, `hash`, and `tokenize` via configuration parameters [tests/unit/mcpgateway/plugins/plugins/pii_filter/test_pii_filter.py:101-106]().
* **Rust Optimization**: Core logic delegates to Rust bindings (`PIIDetectorRust.detect`, `PIIDetectorRust.mask`, and `PIIDetectorRust.process_nested`) to safely traverse and sanitize nested dictionaries [tests/unit/mcpgateway/plugins/plugins/pii_filter/test_pii_filter.py:70-80]().

Sources: [tests/unit/mcpgateway/plugins/plugins/pii_filter/test_pii_filter.py:20-107]()

### Secrets Detection

Detects credentials, API keys, and tokens (e.g., AWS Access Keys, Slack tokens, generic API key assignments) to prevent leakage to LLMs [tests/unit/plugins/test_secrets_detection.py:131-157]().

* **Implementation Class**: `SecretsDetectionPlugin` [tests/unit/plugins/test_secrets_detection.py:25-25]()
* **Hooks**: Intercepts `PROMPT_PRE_FETCH`, `TOOL_POST_INVOKE`, and `RESOURCE_POST_FETCH` [tests/unit/plugins/test_secrets_detection.py:92-96]()
* **Performance Function**: Utilizes `py_scan_container` for optimized scanning of large strings and nested data structures [tests/unit/plugins/test_secrets_detection.py:24-24](), [tests/unit/plugins/test_secrets_detection.py:147-152]()

Sources: [tests/unit/plugins/test_secrets_detection.py:20-157]()

### OPA (Open Policy Agent)

Enforces fine-grained Rego policies on MCP requests and responses by communicating with an external OPA server [plugins/external/opa/README.md:1-6]().

* **Implementation Class**: `OPAPluginFilter` [plugins/external/opa/opapluginfilter/plugin.py:88-89]()
* **Communication**: Communicates via an asynchronous `httpx.AsyncClient` with built-in retry logic implemented in `_post_with_retry` [plugins/external/opa/opapluginfilter/plugin.py:120-124](), [plugins/external/opa/opapluginfilter/plugin.py:152-171]()
* **Policy Mapping**: Uses `applied_to` rules and input mappings (`policy_input_data_map`) to transform gateway payloads into Rego-compatible inputs [plugins/external/opa/README.md:76-82]()

Sources: [plugins/external/opa/README.md:1-140](), [plugins/external/opa/opapluginfilter/plugin.py:88-171]()

---

## Data Flow: Security Filtering

The following sequence diagram illustrates how a tool invocation request travels through the `PluginManager` dispatching to the `PIIFilterPlugin` and `SecretsDetectionPlugin` before reaching the tool execution engine.

### Security Filtering Execution Flow
```mermaid
sequenceDiagram
    participant C as "Client"
    participant PM as "PluginManager"
    participant PII as "PIIFilterPlugin"
    participant SEC as "SecretsDetectionPlugin"
    participant TS as "ToolService"

    C->>PM: "invoke_tool(payload)"
    PM->>PII: "tool_pre_invoke(payload)"
    PII->>PII: "PIIDetectorRust.detect()"
    PII-->>PM: "ToolPreInvokeResult(modified_payload)"
    
    PM->>SEC: "tool_pre_invoke(modified_payload)"
    SEC->>SEC: "py_scan_container()"
    SEC-->>PM: "ToolPreInvokeResult(modified_payload)"
    
    PM->>TS: "Dispatch Final Payload"
```
Sources: [tests/unit/mcpgateway/plugins/plugins/pii_filter/test_pii_filter.py:109-119](), [tests/unit/plugins/test_secrets_detection.py:58-63]()

---

## Guardrail and Identity Plugins

### LLMGuard Plugin

Integrates the `llm_guard` library to apply prompt injection detection, toxicity scanning, and sanitization filters [plugins/external/llmguard/llmguardplugin/llmguard.py:19-23]().

* **Implementation Class**: `LLMGuardPlugin` (subclassing `LLMGuardBase`) [plugins/external/llmguard/llmguardplugin/llmguard.py:74-80](), [plugins/external/llmguard/tests/test_llmguardplugin.py:15-15]()
* **Caching Architecture**: Features an in-memory result cache with background cleanup (`_background_cache_cleanup`) and a Redis-backed caching utility (`CacheTTLDict`) for shared vault states across plugins [plugins/external/llmguard/llmguardplugin/llmguard.py:95-127](), [plugins/external/llmguard/llmguardplugin/cache.py:31-47]()
* **Prometheus Metrics**: Registers granular metrics including `llm_guard_scan_duration_seconds`, `llm_guard_levenshtein_duration_seconds`, and `llm_guard_cache_misses_total` [plugins/external/llmguard/llmguardplugin/llmguard.py:38-71]()

Sources: [plugins/external/llmguard/llmguardplugin/llmguard.py:1-178](), [plugins/external/llmguard/llmguardplugin/cache.py:1-136](), [plugins/external/llmguard/tests/test_llmguardplugin.py:1-169]()

### Webhook Notification Plugin

Sends HTTP webhook notifications on specific runtime events, policy violations, or state changes. It supports multiple endpoints, event filtering, retry logic, and advanced authentication options [plugins/webhook_notification/webhook_notification.py:6-9]().

* **Implementation Class**: `WebhookNotificationPlugin` [plugins/webhook_notification/webhook_notification.py:155-156]()
* **Configuration Schema**: Validated via `WebhookNotificationConfig` and `WebhookConfig`, supporting event filtering across `EventType` enums (e.g., `VIOLATION`, `RATE_LIMIT_EXCEEDED`, `PII_DETECTED`, `TOOL_SUCCESS`, `TOOL_ERROR`) [plugins/webhook_notification/webhook_notification.py:54-66](), [plugins/webhook_notification/webhook_notification.py:121-154]()
* **Authentication & Signing**: Supports `NONE`, `BEARER`, `API_KEY`, and `HMAC` signatures (SHA-256, SHA-384, SHA-512) with optional timestamp and delivery ID binding [plugins/webhook_notification/webhook_notification.py:68-119]()

Sources: [plugins/webhook_notification/webhook_notification.py:1-191]()

---

## Utility and Transformation Plugins

### Resource Filter Plugin

Validates resource URIs, limits content sizes, and redacts sensitive patterns from resource payloads [plugins/resource_filter/resource_filter.py:7-14]().

* **Implementation Class**: `ResourceFilterPlugin` [plugins/resource_filter/resource_filter.py:116-117]()
* **Host Canonicalization**: Normalizes URIs and blocked domains using `_canonical_host()` to catch equivalent forms (IDNA punycode, IPv6 brackets, decimal IP representations) [plugins/resource_filter/resource_filter.py:43-114]()
* **Hook Handlers**: Implements `resource_pre_fetch` and `resource_post_fetch` to enforce security limits before content retrieval [plugins/resource_filter/resource_filter.py:120-124]()

Sources: [plugins/resource_filter/resource_filter.py:1-171]()

### HTML to Markdown Plugin

Converts HTML resource contents into clean Markdown format during post-fetch operations [plugins/html_to_markdown/html_to_markdown.py:7-10]().

* **Implementation Class**: `HTMLToMarkdownPlugin` [plugins/html_to_markdown/html_to_markdown.py:104-105]()
* **Transformation Logic**: Uses precompiled regex patterns (`_SCRIPT_RE`, `_STYLE_RE`, `_PRE_CODE_RE`) in `_strip_tags()` to convert HTML blocks, tables, and code snippets [plugins/html_to_markdown/html_to_markdown.py:31-101]()
* **Hook Handler**: Overrides `resource_post_fetch` to evaluate MIME types and inject Markdown resource content [plugins/html_to_markdown/html_to_markdown.py:115-133]()

Sources: [plugins/html_to_markdown/html_to_markdown.py:1-133]()

---

## Natural Language Space to Code Entity Mapping

The following diagrams map high-level plugin concepts and security controls to their corresponding implementation classes and functions across the codebase.

### Security and Policy Capabilities to Code Entities
```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        NL_PII["PII Detection & Masking"]
        NL_SEC["Secrets & API Key Scanning"]
        NL_OPA["Rego Policy Enforcement"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        CP_PII["cpex_pii_filter.PIIDetectorRust"]
        CP_SEC["cpex_secrets_detection.py_scan_container"]
        CP_OPA["opapluginfilter.plugin.OPAPluginFilter"]
    end

    NL_PII --> CP_PII
    NL_SEC --> CP_SEC
    NL_OPA --> CP_OPA
```
Sources: [tests/unit/mcpgateway/plugins/plugins/pii_filter/test_pii_filter.py:21-22](), [tests/unit/plugins/test_secrets_detection.py:24-25](), [plugins/external/opa/opapluginfilter/plugin.py:88-89]()

### Guardrails, Notifications, and Utilities to Code Entities
```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        NL_LLM["LLMGuard Prompt Protection"]
        NL_WH["Webhook Notification Dispatch"]
        NL_RES["Resource Content Filtering"]
        NL_HTML["HTML to Markdown Conversion"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        CP_LLM["llmguardplugin.llmguard.LLMGuardPlugin"]
        CP_WH["plugins.webhook_notification.WebhookNotificationPlugin"]
        CP_RES["plugins.resource_filter.ResourceFilterPlugin"]
        CP_HTML["plugins.html_to_markdown.HTMLToMarkdownPlugin"]
    end

    NL_LLM --> CP_LLM
    NL_WH --> CP_WH
    NL_RES --> CP_RES
    NL_HTML --> CP_HTML
```
Sources: [plugins/external/llmguard/llmguardplugin/llmguard.py:74-80](), [plugins/webhook_notification/webhook_notification.py:155-156](), [plugins/resource_filter/resource_filter.py:116-117](), [plugins/html_to_markdown/html_to_markdown.py:104-105]()

---

## Configuration Reference Example

Built-in and external plugins are declared within plugin configuration files (e.g., `plugins/config.yaml`). The `priority` attribute governs the execution sequence (lower numbers execute first) [tests/unit/plugins/test_secrets_detection.py:98-100]().

```yaml
plugins:
  - name: "PIIFilterPlugin"
    kind: "cpex_pii_filter.pii_filter.PIIFilterPlugin"
    mode: "sequential"
    priority: 10
    config:
      detect_ssn: true
      detect_email: true
      block_on_detection: true
      redaction_text: "[PII_REDACTED]"
      
  - name: "WebhookNotificationPlugin"
    kind: "plugins.webhook_notification.webhook_notification.WebhookNotificationPlugin"
    mode: "permissive"
    priority: 900
    config:
      webhooks:
        - url: "https://hooks.example.com/webhook"
          events: ["violation", "tool_success"]
          authentication:
            type: "bearer"
            token: "test-token"
          retry_attempts: 3
          timeout: 10
          enabled: true
```
Sources: [tests/unit/mcpgateway/plugins/plugins/pii_filter/test_pii_filter.py:85-107](), [plugins/webhook_notification/webhook_notification.py:121-154](), [plugins/webhook_notification/TESTING.md:97-111]()

---

# Page: A2A Agent Gateway

# A2A Agent Gateway

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/architecture/adr/048-a2a-v1-protocol-migration.md](docs/docs/architecture/adr/048-a2a-v1-protocol-migration.md)
- [docs/docs/using/agents/a2a.md](docs/docs/using/agents/a2a.md)
- [mcpgateway/services/a2a_server_service.py](mcpgateway/services/a2a_server_service.py)
- [mcpgateway/services/a2a_service.py](mcpgateway/services/a2a_service.py)
- [tests/live_gateway/a2a/test_a2a_agent_card_by_id_e2e.py](tests/live_gateway/a2a/test_a2a_agent_card_by_id_e2e.py)
- [tests/live_gateway/a2a/test_a2a_agent_card_e2e.py](tests/live_gateway/a2a/test_a2a_agent_card_e2e.py)
- [tests/live_gateway/a2a/test_a2a_task_routes_e2e.py](tests/live_gateway/a2a/test_a2a_task_routes_e2e.py)
- [tests/live_gateway/a2a/test_a2a_trace_context_e2e.py](tests/live_gateway/a2a/test_a2a_trace_context_e2e.py)
- [tests/unit/mcpgateway/middleware/test_token_scoping.py](tests/unit/mcpgateway/middleware/test_token_scoping.py)
- [tests/unit/mcpgateway/services/test_a2a_server_service.py](tests/unit/mcpgateway/services/test_a2a_server_service.py)
- [tests/unit/mcpgateway/services/test_a2a_service.py](tests/unit/mcpgateway/services/test_a2a_service.py)
- [tests/unit/mcpgateway/test_a2a_task_routes.py](tests/unit/mcpgateway/test_a2a_task_routes.py)
- [tests/unit/mcpgateway/test_internal_a2a_endpoints.py](tests/unit/mcpgateway/test_internal_a2a_endpoints.py)

</details>



The Agent-to-Agent (A2A) Gateway provides a standardized protocol and registry for autonomous agents to discover, communicate, and collaborate within the ContextForge ecosystem. It extends Model Context Protocol (MCP) concepts to facilitate higher-level agentic interactions, allowing external AI agents to be registered as first-class entities and exposed as MCP tools or accessed directly via standard A2A endpoints [docs/docs/using/agents/a2a.md:1-15]().

### Purpose and Scope
The A2A Gateway manages the lifecycle of autonomous agents, including registration, state management, protocol versioning, security hardening (SSRF protection and domain allowlisting), plugin hook execution, virtual server federation, and communication routing across multiple invocation modes (envelope vs. raw JSON-RPC passthrough) [docs/docs/using/agents/a2a.md:120-186](), [mcpgateway/services/a2a_service.py:97-128](), [mcpgateway/services/a2a_server_service.py:6-12]().

Sources: [docs/docs/using/agents/a2a.md:1-15](), [docs/docs/using/agents/a2a.md:120-186](), [mcpgateway/services/a2a_service.py:97-128](), [mcpgateway/services/a2a_server_service.py:6-12]()

---

## A2A Agent Service Implementation

The core business logic for managing autonomous agents resides in `A2AAgentService`. This service handles database persistence, CRUD operations, endpoint domain validation via `_validate_uaid_endpoint_domain()`, state tracking, and dispatching invocations [mcpgateway/services/a2a_service.py:7-12](), [mcpgateway/services/a2a_service.py:97-128]().

### Key Classes and Data Structures
- **`A2AAgentService`**: The primary service class responsible for agent registration, listing, retrieval, updates, activation toggling, deletion, and dispatching invocations [mcpgateway/services/a2a_service.py:7-12]().
- **`DbA2AAgent`**: The SQLAlchemy model representing an agent in the database, tracking fields like `endpoint_url`, `agent_type`, `protocol_version`, `capabilities`, and `passthrough_headers` [mcpgateway/services/a2a_service.py:34]().
- **`_validate_uaid_endpoint_domain()`**: Enforces fail-closed domain allowlist security for UAID-enabled agents, preventing SSRF and unauthorized cross-gateway routing [mcpgateway/services/a2a_service.py:97-128]().

### Natural Language Space to Code Entity Space: Agent Registration and Invocation
The following diagram illustrates how high-level agent intents and parameters resolve into code entities during registration and invocation:

Title: "Natural Language Space to Code Entity Space: Agent Invocation Flow"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserIntent[""Register or invoke an autonomous A2A agent""]
    end

    subgraph "CodeEntitySpace"
        Service["A2AAgentService"]
        Validator["_validate_uaid_endpoint_domain"]
        Model["DbA2AAgent"]
        Protocol["prepare_a2a_invocation"]
        Resolver["resolve_a2a_headers"]
        
        UserIntent --> Service
        Service --> Validator
        Service --> Model
        Service --> Protocol
        Protocol --> Resolver
    end

    Validator -- "Domain Allowlist Check" --> Service
    Model -- "Persistence State" --> Service
    Resolver -- "Sanitized Headers" --> ExternalAgent["Remote A2A Agent Endpoint"]
```
Sources: [mcpgateway/services/a2a_service.py:7-12](), [mcpgateway/services/a2a_service.py:34](), [mcpgateway/services/a2a_service.py:97-128]()

Sources: [mcpgateway/services/a2a_service.py:7-12](), [mcpgateway/services/a2a_service.py:34](), [mcpgateway/services/a2a_service.py:97-128]()

---

## Virtual Server Federation (`A2AServerService`)

ContextForge allows virtual servers to be exposed as A2A agents through virtual server federation, implemented via `A2AServerService` [mcpgateway/services/a2a_server_service.py:6-12]().

### Key Functions and Federation Logic
- **`A2AServerService`**: Exposes virtual servers as A2A agents when an enabled `ServerInterface` contains an `a2a` protocol [mcpgateway/services/a2a_server_service.py:6-12](), [mcpgateway/services/a2a_server_service.py:107-120]().
- **`get_server_agent_card()`**: Builds an A2A v1 `AgentCard` for a virtual server by querying enabled `ServerInterface` records and aggregating capabilities, modes, and skills from associated A2A agents [mcpgateway/services/a2a_server_service.py:121-175]().
- **`_check_server_access()`**: Enforces scoped visibility rules (public, team, private) ensuring proper caller permissions and admin bypass boundaries [mcpgateway/services/a2a_server_service.py:72-104]().
- **`_derive_protocol_binding()`**: Maps stored `ServerInterface.protocol` strings (e.g., `a2a-jsonrpc` or `a2a-grpc`) to A2A `protocolBinding` tokens [mcpgateway/services/a2a_server_service.py:51-70]().

### Natural Language Space to Code Entity Space: Server Agent Card Resolution
The following diagram connects user lookup intents to virtual server service classes and protocol bindings:

Title: "Natural Language Space to Code Entity Space: Server Card Resolution"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CardIntent[""Retrieve agent card for a virtual server""]
    end

    subgraph "CodeEntitySpace"
        ServerSvc["A2AServerService"]
        ServerModel["DbServer"]
        InterfaceModel["DbServerInterface"]
        AccessCheck["_check_server_access"]
        BindingMapper["_derive_protocol_binding"]
        
        CardIntent --> ServerSvc
        ServerSvc --> ServerModel
        ServerSvc --> AccessCheck
        ServerSvc --> InterfaceModel
        InterfaceModel --> BindingMapper
    end

    AccessCheck -- "Visibility Scoping" --> ServerSvc
    BindingMapper -- "Protocol Binding Token" --> ServerSvc
```
Sources: [mcpgateway/services/a2a_server_service.py:51-175]()

Sources: [mcpgateway/services/a2a_server_service.py:6-12](), [mcpgateway/services/a2a_server_service.py:51-175]()

---

## A2A Protocol Architecture & v1 Protocol Migration (ADR-048)

ContextForge implements A2A v1.0 as the default protocol while preserving v0.3 backward compatibility through a shared protocol adapter (`mcpgateway/services/a2a_protocol.py`) [docs/docs/architecture/adr/048-a2a-v1-protocol-migration.md:21-28]().

### Architectural Migrations and Wire Format Changes
- **Part Discrimination**: Migrated from explicit `kind`/`type` fields to protobuf `oneof` field presence [docs/docs/architecture/adr/048-a2a-v1-protocol-migration.md:12-19]().
- **Case Conventions**: Standardized on uppercase enums (`ROLE_USER`, `TASK_STATE_COMPLETED`) and PascalCase method names (`SendMessage`, `GetTask`, `ListTasks`) [docs/docs/architecture/adr/048-a2a-v1-protocol-migration.md:12-19]().
- **`is_v1_a2a_protocol()`**: Dispatches agent card shapes based on the stored protocol version, falling back to legacy shapes for pre-1.0 clients or version strings [docs/docs/architecture/adr/048-a2a-v1-protocol-migration.md:43-48]().

### Invocation Endpoints
- **Envelope Format (`/a2a/{agent_name}/invoke`)**: Accepts ContextForge envelope payloads and translates them into JSON-RPC for backend agents [docs/docs/using/agents/a2a.md:124-138]().
- **JSON-RPC Passthrough (`/a2a/{agent_name}/jsonrpc`)**: Accepts raw A2A JSON-RPC requests (e.g., `SendMessage`) without envelope wrapping [docs/docs/using/agents/a2a.md:165-185]().

Sources: [docs/docs/architecture/adr/048-a2a-v1-protocol-migration.md:1-66](), [docs/docs/using/agents/a2a.md:120-185]()

---

## Task Routes & Push Notifications (`/v1/a2a/{agent_id}/tasks`)

Client-facing task routes expose task management and push notification configurations for registered A2A agents [tests/unit/mcpgateway/test_a2a_task_routes.py:6-7]().

### Key Operations and Endpoints
- **Task Listing & Pagination**: Supports cursor-based pagination via encoded page tokens (`pageToken`) implemented by `_encode_a2a_page_token()` and `_decode_a2a_page_token()`, omitting heavy payload history in list views [tests/unit/mcpgateway/test_a2a_task_routes.py:60-114](), [tests/live_gateway/a2a/test_a2a_task_routes_e2e.py:125-140]().
- **Task Retrieval & Cancellation**: Endpoints for retrieving specific task details (`GET /v1/a2a/{agent_id}/tasks/{task_id}`) and canceling active tasks (`POST /v1/a2a/{agent_id}/tasks/{task_id}/cancel`) [tests/unit/mcpgateway/test_a2a_task_routes.py:131-148]().
- **Push Notification Configs**: CRUD operations for managing webhook notification subscriptions (`/v1/a2a/{agent_id}/tasks/{task_id}/pushNotificationConfigs`) [tests/unit/mcpgateway/test_a2a_task_routes.py:155-160]().

Sources: [tests/unit/mcpgateway/test_a2a_task_routes.py:6-160](), [tests/live_gateway/a2a/test_a2a_task_routes_e2e.py:6-160]()

---

## Internal A2A Endpoints & Security Architecture

Internal gateway operations rely on protected internal endpoints under `/_internal/a2a/*` [tests/unit/mcpgateway/test_internal_a2a_endpoints.py:9-17]().

### Security Invariants
- **Untrusted-Request 403 Gate**: All `/_internal/a2a/*` routes enforce strict request validation via `_is_trusted_internal_mcp_runtime_request`, returning HTTP 403 for any untrusted callers [tests/unit/mcpgateway/test_internal_a2a_endpoints.py:11-17](), [tests/unit/mcpgateway/test_internal_a2a_endpoints.py:94-113]().
- **Service Delegation**: Trusted endpoints delegate tasks, agent resolution, and authorization checks directly to `A2AAgentService` and internal authorization handlers [tests/unit/mcpgateway/test_internal_a2a_endpoints.py:19-26](), [tests/unit/mcpgateway/test_internal_a2a_endpoints.py:120-161]().

Sources: [tests/unit/mcpgateway/test_internal_a2a_endpoints.py:9-161]()

---

# Page: Identity Propagation & Token Exchange

# Identity Propagation & Token Exchange

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/architecture/oauth-design.md](docs/docs/architecture/oauth-design.md)
- [mcpgateway/services/token_exchange_cache.py](mcpgateway/services/token_exchange_cache.py)
- [tests/e2e/test_token_exchange_e2e.py](tests/e2e/test_token_exchange_e2e.py)
- [tests/live_gateway/fixtures/token_exchange_memory.compose.yaml](tests/live_gateway/fixtures/token_exchange_memory.compose.yaml)
- [tests/unit/mcpgateway/services/test_token_exchange_cache.py](tests/unit/mcpgateway/services/test_token_exchange_cache.py)
- [tests/unit/mcpgateway/services/test_token_exchange_integration.py](tests/unit/mcpgateway/services/test_token_exchange_integration.py)
- [tests/unit/mcpgateway/test_identity_propagation.py](tests/unit/mcpgateway/test_identity_propagation.py)

</details>



This page documents the identity propagation and token exchange architecture within ContextForge. It covers RFC 8693 token exchange mechanisms, the multi-tier token exchange caching layer, identity propagation modes with HMAC-signed claims, and credential isolation guarantees across multi-tenant gateway calls.

Sources: `mcpgateway/services/token_exchange_cache.py` [mcpgateway/services/token_exchange_cache.py:1-399](), `docs/docs/architecture/oauth-design.md` [docs/docs/architecture/oauth-design.md:1-115]()

---

## 1. RFC 8693 Token Exchange Implementation

ContextForge implements RFC 8693 OAuth 2.0 Token Exchange to allow downstream MCP servers and tools to receive security tokens scoped specifically to their target audience, derived dynamically from the inbound user's JSON Web Token (JWT).

### Configuration & Validation
Token exchange is configured at the gateway level via the `grant_type: "token-exchange"` parameter. Gateway service validation enforces required fields such as `target_audience`, `token_url`, and `subject_token_source` (defaulting to `inbound_user_jwt`).

- **Validation Function**: `GatewayService._validate_token_exchange_config()` in `mcpgateway/services/gateway_service.py` [tests/unit/mcpgateway/services/test_token_exchange_integration.py:23-80]()
- **Grant Execution**: `OAuthManager.token_exchange()` dispatches HTTP POST requests to the configured token endpoint with parameters including `grant_type=urn:ietf:params:oauth:grant-type:token-exchange`, `subject_token`, `subject_token_type`, and `audience`.

```
Sources: tests/unit/mcpgateway/services/test_token_exchange_integration.py [tests/unit/mcpgateway/services/test_token_exchange_integration.py:23-144]()
```

### Diagram: Token Exchange Data Flow (Natural Language to Code Entities)

```mermaid
graph TD
    Client["MCP Client / User"] -->|Sends Bearer JWT| GatewayRouter["ToolService._resolve_token_exchange_header"]
    GatewayRouter -->|Validates Config| ValConfig["GatewayService._validate_token_exchange_config"]
    GatewayRouter -->|Checks Cache| CacheLayer["TokenExchangeCache.get"]
    CacheLayer -->|Cache Miss| OAuthExec["OAuthManager.token_exchange"]
    OAuthExec -->|HTTP POST Request| TokenEndpoint["OAuth Authorization Server"]
    TokenEndpoint -->|Returns Exchanged Token| OAuthExec
    OAuthExec -->|Caches Token| CacheLayer
    CacheLayer -->|Returns Bearer Token| GatewayRouter
    GatewayRouter -->|Injects Authorization Header| Downstream["Upstream MCP Server / Tool"]
```
*Figure 1: Token exchange runtime flow bridging external calls to internal service classes.*

```
Sources: tests/unit/mcpgateway/services/test_token_exchange_integration.py [tests/unit/mcpgateway/services/test_token_exchange_integration.py:23-144](), tests/e2e/test_token_exchange_e2e.py [tests/e2e/test_token_exchange_e2e.py:25-53]()
```

---

## 2. Token Exchange Caching Architecture

To prevent excessive token exchange round-trips against upstream authorization servers, ContextForge features a high-performance caching subsystem (`TokenExchangeCache`) built on Redis with an in-memory Least-Recently-Used (LRU) fallback (`_BearerTokenStore`).

### Implementation Details
- **Store Class**: `_BearerTokenStore` (`mcpgateway/services/token_exchange_cache.py`) [mcpgateway/services/token_exchange_cache.py:21-160]()
- **Key Derivation**: Cache keys are formed by hashing the combination of gateway ID, user principal email, target audience, and the inbound subject token string. This guarantees complete separation of cached tokens per user and per principal state.
- **Circuit Breaker**: An L5 circuit breaker monitors Redis connectivity. Consecutive errors exceeding `redis_breaker_threshold` (default: 3) open the breaker for `redis_breaker_cooldown` seconds, falling back cleanly to the in-memory LRU store without log spamming [mcpgateway/services/token_exchange_cache.py:31-100]().
- **Single-Flight Locking**: Uses per-key `asyncio.Lock` instances within a bounded lock registry to prevent thundering herds when multiple concurrent tool invocations request an exchange for the same expired or missing token [mcpgateway/services/token_exchange_cache.py:44-140]().

Sources: `mcpgateway/services/token_exchange_cache.py` [mcpgateway/services/token_exchange_cache.py:1-399](), `tests/unit/mcpgateway/services/test_token_exchange_cache.py` [tests/unit/mcpgateway/services/test_token_exchange_cache.py:44-143]()

### Diagram: Token Caching & Fallback Hierarchy

```mermaid
graph TD
    Req["ToolInvocation Request"] --> CacheCheck["TokenExchangeCache.get"]
    CacheCheck --> RedisLive{"Redis Connected & Breaker Closed?"}
    RedisLive -->|Yes| RedisCall["Redis.get (Single Round-Trip)"]
    RedisLive -->|No / Error| MemLRU["Bounded In-Memory LRU Cache"]
    RedisCall --> Hit{"Cache Hit & Valid Serve Window?"}
    MemLRU --> Hit
    Hit -->|Yes| ReturnToken["Return Cached Exchanged Token"]
    Hit -->|No| AcquireLock["TokenExchangeCache.lock (Single-Flight)"]
    AcquireLock --> ExecuteExchange["OAuthManager.token_exchange"]
    ExecuteExchange --> StoreCache["TokenExchangeCache.set"]
```
*Figure 2: Caching flow showing Redis interaction, circuit breaking, and single-flight lock coordination.*

```
Sources: mcpgateway/services/token_exchange_cache.py [mcpgateway/services/token_exchange_cache.py:21-160](), tests/unit/mcpgateway/services/test_token_exchange_cache.py [tests/unit/mcpgateway/services/test_token_exchange_cache.py:44-143]()
```

---

## 3. Identity Propagation Modes & HMAC-Signed Claims

ContextForge propagates user identity downstream to MCP servers and plugins using structured context models and customizable propagation headers.

### UserContext Model & Propagation Modes
- **Model**: `UserContext` defined in `mcpgateway/transports/context.py` captures identity attributes including `user_id`, `email`, `full_name`, `is_admin`, `groups`, `roles`, `teams`, `attributes`, `auth_method`, and `delegation_chain` [tests/unit/mcpgateway/test_identity_propagation.py:70-113]().
- **Propagation Modes**: Configured via `identity_propagation_mode` settings:
  - `headers`: Injects identity attributes via HTTP headers prefixed by `identity_propagation_headers_prefix` (e.g., `X-Forwarded-User-Id`, `X-Forwarded-User-Email`, `X-Forwarded-User-Groups`) [tests/unit/mcpgateway/test_identity_propagation.py:121-170]().
  - `meta`: Injects structured metadata maps into tool execution payloads.
  - `both`: Applies both header injection and metadata mapping.
  - `disabled`: Suppresses propagation entirely.

### HMAC-Signed Claims
When `identity_sign_claims` is enabled, propagated claims are cryptographically signed using an internal or configured JWT/HMAC secret via `_sign_claims()` in `mcpgateway/utils/identity_propagation.py`. Downstream recipients can verify integrity and prevent spoofing of forwarded headers.

Sources: `tests/unit/mcpgateway/test_identity_propagation.py` [tests/unit/mcpgateway/test_identity_propagation.py:1-2212]()

---

## 4. Credential Isolation Guarantees

ContextForge enforces strict credential isolation boundaries to prevent token leakage or cross-tenant privilege escalation:

1. **User-Scoped Storage**: OAuth tokens and exchanged tokens are segregated strictly by gateway ID and app user email (or subject token hash), preventing users from accessing tokens belonging to other principals [docs/docs/architecture/oauth-design.md:80-86](), [tests/unit/mcpgateway/services/test_token_exchange_cache.py:55-59]().
2. **Key Collision Resistance**: Cache keys use explicit hashes of multi-component tuples (`gateway_id`, `user_email`, `target_audience`, `subject_token`) rather than naive string concatenation, eliminating boundary-shift attacks where crafted target audiences might overlap cache spaces [tests/unit/mcpgateway/services/test_token_exchange_cache.py:60-84]().
3. **Audit Logging Isolation**: Structured audit logging for token exchange records principal email and target audience but explicitly redacts token material and inbound JWTs from log files and exception traces [tests/e2e/test_token_exchange_e2e.py:25-53]().

Sources: `docs/docs/architecture/oauth-design.md` [docs/docs/architecture/oauth-design.md:80-86](), `tests/e2e/test_token_exchange_e2e.py` [tests/e2e/test_token_exchange_e2e.py:25-53](), `tests/unit/mcpgateway/services/test_token_exchange_cache.py` [tests/unit/mcpgateway/services/test_token_exchange_cache.py:44-133]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/lint-web.yml](.github/workflows/lint-web.yml)
- [.github/workflows/linting-full.yml](.github/workflows/linting-full.yml)
- [MANIFEST.in](MANIFEST.in)
- [biome.json](biome.json)
- [docs/docs/development/building.md](docs/docs/development/building.md)
- [docs/docs/development/index.md](docs/docs/development/index.md)

</details>



Welcome to the Development guide for ContextForge. This page provides a high-level overview for developers contributing to the codebase. Whether you are fixing bugs, implementing new features, or extending federation and protocol support, this guide outlines the structure for local environments, build pipelines, testing frameworks, code quality checks, containerization, and CI/CD operations.

**Scope**: This page serves as a high-level parent reference for development operations. For granular, step-by-step instructions, refer to the child pages linked at the bottom of this document. For configuration options, see [Configuration Management](#5.1).

---

## Development Environment Overview

ContextForge is built using Python 3.12+ and the `uv` package manager [pyproject.toml:64](), orchestrated through a comprehensive `Makefile` [Makefile:1-20](). Development activities take place either inside a local virtual environment or via containerized environments like VS Code Dev Containers [docs/docs/development/building.md:7-15]().

### Development Stack and Build Entity Architecture

```mermaid
graph TB
    subgraph "DeveloperWorkstation"
        IDE["IDE / Editor"] --> Git["Git Repository"]
        Git --> Mk["Makefile"]
    end
    
    subgraph "BuildSystem"
        Mk --> Uv["uv package manager pyproject.toml"]
        Uv --> Venv[".venv Virtual Environment"]
    end
    
    subgraph "ServerRuntimes"
        Mk --> Uvicorn["uvicorn mcpgateway.main:app"]
        Mk --> Gunicorn["gunicorn gunicorn.config.py"]
    end
```

**Sources**: [Makefile:1-35](), [pyproject.toml:6-12](), [gunicorn.config.py:1-1]()

For detailed local setup instructions, virtual environment management, and dependency synchronization, see [Development Environment](#4.1).

---

## Build System Architecture

The build system leverages a centralized `Makefile` [Makefile:1-35]() and PEP 517 compliant metadata in `pyproject.toml` [pyproject.toml:6-8]() alongside dependency locks to guarantee deterministic builds across environments [pyproject.toml:1-60](). Optional native extensions and container assets can be toggled via build flags [Containerfile:25-28]().

For deeper information on build targets, supply-chain vetting, and container image compilation, see [Build System](#4.2).

**Sources**: [Makefile:27-30](), [pyproject.toml:6-12](), [Containerfile:25-28]()

---

## Testing and Quality Pipeline

ContextForge implements a multi-tiered testing methodology ranging from isolated unit tests to live gateway integration, UI automation, and contract validation.

### Testing and Quality Pipeline Code Entities

```mermaid
graph LR
    subgraph "TestingLayers"
        Pytest["pytest tests/unit/ tests/integration/"] --> GatewayService["GatewayService"]
        Playwright["playwright tests/playwright/"] --> AdminUI["Admin UI Templates"]
        Locust["locust tests/loadtest/locustfile.py"] --> Gateway["FastAPI Gateway"]
    end
    
    subgraph "QualityAndSecurity"
        Ruff["ruff check mcpgateway"] --> CodeQuality["Pre-commit Hooks"]
        Mypy["mypy mcpgateway"] --> CodeQuality
        Bandit["bandit mcpgateway"] --> CodeQuality
    end
```

**Sources**: [pyproject.toml:139-164](), [.github/workflows/lint-web.yml:1-50]()

For a comprehensive explanation of test runners, test categories, and compliance suites, see [Testing Strategy](#4.3).

---

## Performance and Load Testing

Performance evaluations utilize Locust scenarios stored under `tests/loadtest/` [pyproject.toml:152](). Developers can simulate concurrent MCP client operations, tool executions, and gateway request routing to measure throughput and latency under load.

For detailed Locust scenarios, performance benchmarks, and tuning recommendations, see [Performance Testing & Load Testing](#4.4).

**Sources**: [pyproject.toml:152](), [docs/docs/development/building.md:182-184]()

---

## Code Quality and Pre-commit Hooks

Code styling, type safety, and security posture are strictly enforced through `pre-commit` hooks, linters (such as `ruff` and `pylint`), and security scanners [pyproject.toml:138-164](). Automated checks prevent regressions before code is pushed or merged.

For an inventory of the linters, security analyzers, and pre-commit hook configurations, see [Code Quality & Pre-commit Hooks](#4.5).

**Sources**: [pyproject.toml:138-164](), [.github/workflows/linting-full.yml:24-33]()

---

## Containerization

Container images are compiled using a multi-stage `Containerfile` [Containerfile:4-18]() designed around Red Hat Universal Base Image (`ubi10-minimal`) [Containerfile:6-54]() to ensure production readiness, non-root execution security, and multi-architecture support [Containerfile:7]().

For detailed multi-stage breakdown, container hardening guidelines, and entrypoint workflows, see [Containerization](#4.6).

**Sources**: [Containerfile:4-54]()

---

## CI/CD Pipelines

GitHub Actions workflows automatically validate code hygiene, execute testing suites across matrix configurations, perform vulnerability scans, and manage packaging and publishing routines [.github/workflows/linting-full.yml:1-34]().

For a complete breakdown of workflow jobs, security gate triggers, and deployment automation, see [CI/CD Pipelines](#4.7).

**Sources**: [.github/workflows/linting-full.yml:1-34]()

---

## Plugin Development

Developers can extend gateway behavior by building custom plugins using project templates [pyproject.toml:143](). Plugins integrate via predefined hook interfaces [MANIFEST.in:105-110]() and can be packaged either as external microservices or native modules.

For step-by-step instructions on creating, testing, and packaging extensions, see [Plugin Development Guide](#4.8).

**Sources**: [pyproject.toml:143](), [MANIFEST.in:105-110]()

---

## Child Pages

- [Development Environment](#4.1) — Instructions for setting up local development: Python virtual environment, uv package manager, devcontainer, installing dependencies, and running dev server
- [Build System](#4.2) — Document Makefile targets, build process, dependency management with uv, optional Rust plugin builds, supply-chain vetting, and container image creation
- [Testing Strategy](#4.3) — Explain testing layers: unit tests (pytest), integration tests, E2E tests (Playwright), live gateway tests, compliance/fuzz tests, and mutation testing
- [Performance Testing & Load Testing](#4.4) — Document load testing setup, Locust scenarios, performance benchmarks, and optimization strategies
- [Code Quality & Pre-commit Hooks](#4.5) — Detail pre-commit hooks, linters, security scanners (Bandit, Semgrep), and code quality enforcement
- [Containerization](#4.6) — Explain Containerfile structure, multi-stage builds, docker-entrypoint, container hardening (non-root, read-only FS), and image optimization
- [CI/CD Pipelines](#4.7) — Document GitHub Actions workflows, security scans, automated testing, container scanning, and deployment automation
- [Plugin Development Guide](#4.8) — Guide developers through creating new plugins using templates, implementing hook interfaces, writing tests, and packaging plugins as external services or native Python modules

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/lint-web.yml](.github/workflows/lint-web.yml)
- [.github/workflows/linting-full.yml](.github/workflows/linting-full.yml)
- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [MANIFEST.in](MANIFEST.in)
- [Makefile](Makefile)
- [biome.json](biome.json)
- [docs/docs/development/building.md](docs/docs/development/building.md)
- [docs/docs/development/developer-onboarding.md](docs/docs/development/developer-onboarding.md)
- [docs/docs/development/index.md](docs/docs/development/index.md)
- [docs/docs/manage/oauth-resource-configuration.md](docs/docs/manage/oauth-resource-configuration.md)

</details>



## Purpose and Scope
This page provides comprehensive technical instructions for setting up, configuring, and running a local development environment for **ContextForge** (`mcpgateway`). It covers Python virtual environment management using the `uv` package manager, system-level dependencies, containerized workflows via DevContainers, dependency installation strategies (`pyproject.toml`), local development server execution (`mcpgateway.main:app`), frontend UI bundle compilation, and code quality enforcement pipelines.

Sources: [docs/docs/development/building.md:1-4](), [docs/docs/development/index.md:1-3]()

---

## Prerequisites & System Environment
ContextForge requires **Python 3.12+** [docs/docs/development/index.md:26]() and modern development tooling. Version constraints are strictly validated via project metadata to ensure full compatibility with `asyncio` and `fastapi` execution models.

### System-Level Dependencies
Depending on the platform and optional feature flags, system libraries may be required. The `os-deps` target in the `Makefile` automates system dependency installation [Makefile:142-146]().

| System Dependency | Purpose / Associated Code Entity | Source Citation |
| :--- | :--- | :--- |
| `Graphviz`, `Pandoc`, `SCC` | Documentation builds and project metrics generation via `os-deps` target | [Makefile:140-146]() |
| `uv` | High-performance Python package installer and lockfile manager | [docs/docs/development/developer-onboarding.md:68]() |
| `Node.js` / `npm` | Frontend asset compilation (`package.json`, Vite) for the Admin UI | [docs/docs/development/building.md:98-108]() |

Sources: [Makefile:140-146](), [docs/docs/development/developer-onboarding.md:56-68](), [docs/docs/development/building.md:98-108]()

---

## DevContainer & Developer Workstation
For rapid onboarding, ContextForge provides a fully-configured VS Code Dev Container (`.devcontainer/`) and GitHub Codespaces support [docs/docs/development/developer-onboarding.md:7-49]().

### Title: Workstation Bootstrap Flow
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Dev["DeveloperWorkstation"]
        Container["VSCodeDevContainer"]
    end

    subgraph "CodeEntitySpace"
        SetupScript["os_deps.sh"]
        MakeDev["make install-dev"]
        MakeServe["make dev"]
        AppMain["mcpgateway.main:app"]
    end

    Dev -->|"opens_repo"| Container
    Container -->|"executes"| SetupScript
    SetupScript -->|"invokes"| MakeDev
    MakeDev -->|"syncs_dependencies"| MakeServe
    MakeServe -->|"boots_server"| AppMain
```
Sources: [Makefile:142-146](), [docs/docs/development/developer-onboarding.md:7-41]()

---

## Package Manager & Virtual Environment (`uv`)
ContextForge standardizes on `uv` for high-performance dependency resolution and reproducible environment management.

### Virtual Environment Lifecycle
The virtual environment defaults to `.venv` in the repository root directory [Makefile:40]() and is managed via `uv venv` [docs/docs/development/building.md:36]().
- **Creation**: Executing `make venv` or `uv venv .venv` provisions a clean Python interpreter environment.
- **Activation**: `source .venv/bin/activate` prepares the shell session [docs/docs/development/building.md:37]().

Sources: [Makefile:40](), [docs/docs/development/building.md:31-37]()

---

## Dependency Installation
Dependencies are categorized into core runtime requirements (`[project.dependencies]`) and development dependency groups (`[dependency-groups] dev`) [docs/docs/development/building.md:31-39]().

### Title: Dependency Composition Architecture
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Core["CoreRuntimeDependencies"]
        Dev["DeveloperToolchain"]
    end

    subgraph "CodeEntitySpace"
        PyProj["pyproject.toml"]
        UvSync["uv sync / make install-dev"]
    end

    Core -->|"declared_in"| PyProj
    Dev -->|"declared_in"| PyProj
    PyProj -->|"installed_by"| UvSync
```
Sources: [docs/docs/development/building.md:31-45]()

### Installation Commands
- **`make install`**: Installs core production dependencies via `uv sync`.
- **`make install-dev`**: Installs core requirements plus the complete development group (`rstest`, `pytest`, `coverage`, `mypy`, `bandit`, plugins) [docs/docs/development/building.md:38-45]().

Sources: [docs/docs/development/building.md:31-45]()

---

## Development Server Configuration & Execution
Before running the server, copy the environment configuration template [docs/docs/development/index.md:149]() and execute the development server target [docs/docs/development/building.md:56-62]():
```bash
cp .env.example .env
make dev
```

Key environment configuration variables include `DATABASE_URL` (defaulting to SQLite for local development) [docs/docs/development/index.md:156](), `JWT_SECRET_KEY` [docs/docs/development/index.md:157](), and `DEV_MODE=true` [docs/docs/development/index.md:158]().

### Title: Local Execution and FastAPI Entrypoint
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        CLI["DeveloperCLI"]
    end

    subgraph "CodeEntitySpace"
        MakeTarget["make dev"]
        Uvicorn["uvicorn_runner"]
        FastAPIApp["mcpgateway.main:app"]
        ConfigModel["mcpgateway.config.Settings"]
    end

    CLI -->|"executes"| MakeTarget
    MakeTarget -->|"spawns"| Uvicorn
    Uvicorn -->|"loads"| FastAPIApp
    FastAPIApp -->|"instantiates"| ConfigModel
```
Sources: [docs/docs/development/building.md:56-68](), [docs/docs/development/index.md:142-160]()

---

## Frontend Tooling & Admin UI Build
The Admin UI relies on plain JavaScript bundled with Vite [docs/docs/development/building.md:98-111](). Because the bundle is not committed to version control, it must be compiled locally [docs/docs/development/building.md:104-106]().

- **Build Target**: `make build-ui` runs `npm run vite:build` to compile static assets into `mcpgateway/static/bundle-<hash>.js` [docs/docs/development/building.md:111-125]().
- **Manifest**: The FastAPI runtime reads `mcpgateway/static/.vite/manifest.json` at startup to resolve hashed asset filenames [docs/docs/development/building.md:127-128]().
- **Bypass**: For headless API deployments without the Admin UI, set `SKIP_UI_BUILD=1 make install-dev` [docs/docs/development/building.md:114-118]().

Sources: [docs/docs/development/building.md:98-128]()

---

## Code Quality and Linting Pipeline
Code quality, security analysis, and static typing are strictly enforced through automated pre-commit hooks and CI workflows (`.github/workflows/linting-full.yml`) [sources: .pre-commit-config.yaml:1-19]().

| Makefile Target / Hook | Tool Name | Scope & Purpose | Source Citation |
| :--- | :--- | :--- | :--- |
| `make ruff` | `ruff` | Fast Python linting and code formatting | [.github/workflows/linting-full.yml:24-112]() |
| `make mypy` | `mypy` | Strict static type checking across `mcpgateway` | [docs/docs/development/index.md:32]() |
| `make bandit` | `bandit` | Security vulnerability analysis for Python | [.pre-commit-config.yaml:135-141](), [docs/docs/development/index.md:33]() |
| `make lint-web` | ESLint, Biome, HTMLHint | Frontend JavaScript, CSS, and HTML template linting | [docs/docs/development/index.md:36-40](), [.github/workflows/lint-web.yml:31-90]() |

Sources: [.pre-commit-config.yaml:1-41](), [.github/workflows/linting-full.yml:24-152](), [docs/docs/development/index.md:32-48]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/using/mcpgateway-translate.md](docs/docs/using/mcpgateway-translate.md)
- [docs/docs/using/reverse-proxy.md](docs/docs/using/reverse-proxy.md)
- [infra/wheels/Containerfile](infra/wheels/Containerfile)
- [license-policy.toml](license-policy.toml)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This document specifies the build tooling, dependency management, compilation hooks, packaging pipelines, and supply-chain/license vetting policies for ContextForge.

## 1. Overview & Dependency Management

ContextForge uses PEP 517-compliant packaging anchored by `setuptools` and accelerated by the `uv` package manager (`uv >=0.6.9`) [pyproject.toml:6-18](). Reproducibility and supply-chain determinism are enforced through a locked dependency manifest (`uv.lock`) and strict package age constraints via `exclude-newer` directives [pyproject.toml:14-17](), [uv.lock:1-13]().

The build system configuration defines metadata, runtime requirements under PEP 621 [pyproject.toml:34-120](), and optional development dependency groups [pyproject.toml:125-179]().

### Dependency Management & Build Architecture

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        DependencyResolution["FastDependencyResolution"]
        EnvironmentLocking["ReproducibleLocking"]
        BuildBackend["PEP517BuildBackend"]
    end

    subgraph "CodeEntitySpace"
        PyProj["pyproject.toml"]
        UvLock["uv.lock"]
        SetuptoolsMeta["setuptools.build_meta"]
        BuildPyHook["mcpgateway.tools.builder.build_hooks.BuildPyWithUI"]
    end

    DependencyResolution --> PyProj
    EnvironmentLocking --> UvLock
    BuildBackend --> SetuptoolsMeta
    BuildBackend --> BuildPyHook
```
Sources: [pyproject.toml:6-18](), [uv.lock:1-13]()

---

## 2. Build Hooks & UI Asset Compilation

ContextForge bundles a custom setuptools command class (`BuildPyWithUI`) to compile frontend assets and UI templates during the wheel packaging process [pyproject.toml:11-13](). 

The underlying asset pipeline is orchestrated via `package.json` [package.json:1-66](), utilizing PostCSS and Tailwind CSS to compile source stylesheets into minimized production artifacts:

- **CSS Compilation**: `NODE_ENV=production postcss mcpgateway/static/css/tailwind.src.css -o mcpgateway/static/css/tailwind.min.css` [package.json:55]()
- **Watch Mode**: `postcss mcpgateway/static/css/tailwind.src.css -o mcpgateway/static/css/tailwind.min.css --watch` [package.json:56]()
- **Vite Bundling**: `vite build` [package.json:53]()

### Build Hook Data Flow

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        PackageTrigger["PackageInvocation"]
        AssetCompilation["FrontendAssetCompilation"]
        WheelAssembly["WheelAssembly"]
    end

    subgraph "CodeEntitySpace"
        CmdClass["tool.setuptools.cmdclass"]
        BuildHook["BuildPyWithUI"]
        TailwindSrc["mcpgateway/static/css/tailwind.src.css"]
        TailwindMin["mcpgateway/static/css/tailwind.min.css"]
    end

    PackageTrigger --> CmdClass
    CmdClass --> BuildHook
    BuildHook --> TailwindSrc
    TailwindSrc --> TailwindMin
    TailwindMin --> WheelAssembly
```
Sources: [pyproject.toml:11-13](), [package.json:52-56]()

---

## 3. Wheel Builds & Multiplatform Containers

For architectures lacking native precompiled wheels on PyPI (such as `s390x` and `ppc64le`), ContextForge uses a dedicated multiplatform wheel builder container (`infra/wheels/Containerfile`) [infra/wheels/Containerfile:1-18](). 

This container evaluates `uv.lock` and exports a complete pinned requirements closure (`uv export --frozen --no-emit-project --no-default-groups`) to compile all pure-Python and C-extension wheels from source [infra/wheels/Containerfile:68-75]().

### Wheel Builder Pipeline

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        LockExport["LockfileExport"]
        SourceCompilation["PipWheelCompilation"]
        ArtifactOutput["WheelDirectoryOutput"]
    end

    subgraph "CodeEntitySpace"
        WheelContainer["infra/wheels/Containerfile"]
        UvExport["uv export --frozen"]
        PipWheel["python3 -m pip wheel"]
        TargetDir["/wheels"]
    end

    LockExport --> WheelContainer
    WheelContainer --> UvExport
    UvExport --> PipWheel
    PipWheel --> TargetDir
    TargetDir --> ArtifactOutput
```
Sources: [infra/wheels/Containerfile:60-75]()

---

## 4. Supply-Chain & License Vetting

ContextForge enforces rigid supply-chain governance and compliance auditing via `license-policy.toml` [license-policy.toml:1-97](). 

The vetting engine rejects unknown or unauthorized license terms (`allow_unknown = false`) [license-policy.toml:4]() and matches package metadata against allowlisted and disallowed SPDX expression patterns [license-policy.toml:8-61]().

### License Vetting Configuration Matrix

| Policy Category | Key Configuration | Code Pointer |
| :--- | :--- | :--- |
| **Unknown Terms** | `allow_unknown = false` | [license-policy.toml:4]() |
| **Allowed Patterns** | `allowed_license_patterns` (Apache-2.0, MIT, BSD, ISC, etc.) | [license-policy.toml:8-43]() |
| **Disallowed Patterns** | `disallowed_license_patterns` (AGPL, GPL, LGPL, SSPL) | [license-policy.toml:52-61]() |
| **Dev Exceptions** | `allowlist` (pylint ecosystem, astroid, chardet) | [license-policy.toml:69-84]() |

Sources: [license-policy.toml:1-97]()

---

# Page: Testing Strategy

# Testing Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/conformance.yml](.github/workflows/conformance.yml)
- [docs/docs/testing/index.md](docs/docs/testing/index.md)
- [tests/conformance/baselines/2025-11-25/legacy/built-in-data-plane.yml](tests/conformance/baselines/2025-11-25/legacy/built-in-data-plane.yml)
- [tests/conformance/baselines/2025-11-25/modern/built-in-data-plane.yml](tests/conformance/baselines/2025-11-25/modern/built-in-data-plane.yml)
- [tests/conformance/baselines/2025-11-25/modern/fixture-direct.yml](tests/conformance/baselines/2025-11-25/modern/fixture-direct.yml)
- [tests/conformance/baselines/2026-07-28/legacy/built-in-data-plane.yml](tests/conformance/baselines/2026-07-28/legacy/built-in-data-plane.yml)
- [tests/conformance/baselines/2026-07-28/modern/fixture-direct.yml](tests/conformance/baselines/2026-07-28/modern/fixture-direct.yml)
- [tests/conftest.py](tests/conftest.py)
- [tests/live_gateway/helpers/mcp_test_helpers.py](tests/live_gateway/helpers/mcp_test_helpers.py)
- [tests/live_gateway/mcp/test_completion_federation.py](tests/live_gateway/mcp/test_completion_federation.py)
- [tests/live_gateway/mcp/test_mcp_plugin_parity.py](tests/live_gateway/mcp/test_mcp_plugin_parity.py)
- [tests/unit/test_secret_baseline_ci_decision_workflow.py](tests/unit/test_secret_baseline_ci_decision_workflow.py)

</details>



## Purpose and Scope

This page documents the layered testing strategy and infrastructure used in the ContextForge gateway and registry. It covers the structure of unit tests (`pytest`/`rstest`), hermetic test isolation fixtures (`tests/conftest.py`), in-process E2E suites (`tests/e2e/`), live infrastructure gateway tests (`tests/live_gateway/`), automated MCP conformance suites, Playwright UI automation, frontend JavaScript linting status, security validation, and CI workflows.

For load and performance testing (Locust), see [4.4](). For code quality hooks and linters, see [4.5](). For local environment setup, see [4.1]().

---

## Test Tier Overview

ContextForge implements a multi-tiered testing pyramid trading test isolation for integration realism.

**Test Tiers and Code Entity Mapping**

```mermaid
flowchart TD
    Unit["Unit Tests"] --> UnitCode["mcpgateway.api.v1.build_v1_router\ntests/unit/"]
    E2E["In-Process E2E"] --> E2ECode["tests/e2e/test_main_apis.py\nhttpx.AsyncClient + ASGITransport"]
    Live["Live Gateway Tests"] --> LiveCode["tests/live_gateway/helpers/mcp_test_helpers.py\nDocker Compose / Real HTTP"]
    Conformance["MCP Conformance"] --> ConfCode[".github/workflows/conformance.yml\ntests/conformance/baselines/"]
    Browser["UI Automation"] --> BrowserCode["tests/playwright/conftest.py\nAdminPage / ServersPage"]
```

Sources: [tests/conftest.py:29-70](), [tests/e2e/test_main_apis.py:7-30](), [tests/live_gateway/helpers/mcp_test_helpers.py:33-88](), [.github/workflows/conformance.yml:1-80]()

---

## Directory Structure

```
tests/
├── conformance/                  # MCP protocol conformance baselines and verification matrix
│   └── baselines/                # Versioned baseline expectations (legacy/modern, fixture-direct/built-in)
├── e2e/                          # In-process FastAPI tests using SQLite and ASGITransport
│   ├── test_main_apis.py         # MCP protocol, servers, tools, resources, prompts, gateways
│   └── test_admin_apis.py        # Admin UI endpoints (/admin/*)
├── fuzz/                         # Fuzz tests and compliance fuzzers
├── live_gateway/                 # Real-infrastructure tests requiring a running gateway and sidecars
│   ├── README.md                 # Live test setup and orchestration guide
│   ├── a2a/                      # Agent-to-agent gateway tests
│   ├── e2e/                      # Live multi-replica and resource template federation tests
│   ├── helpers/                  # Shared live test utilities (`mcp_test_helpers.py`)
│   ├── mcp/                      # MCP transport, SSE, completion federation, and plugin parity
│   └── sso/                      # Keycloak and Entra ID SSO provisioning tests
├── playwright/                   # Playwright UI automation and browser-based security tests
│   ├── conftest.py               # Session fixtures, auth helpers, browser context args
│   ├── pages/                    # Page Object Model classes (AdminPage, ServersPage, etc.)
│   └── ...                       # UI integration and HTMX interaction test files
├── security/
│   └── test_input_validation.py  # Comprehensive XSS, SQLi, SSTI, and Injection tests
└── unit/
    └── mcpgateway/               # Unit tests mirrored by package structure
```

Sources: [docs/docs/testing/index.md:7-19](), [tests/live_gateway/helpers/mcp_test_helpers.py:1-16]()

---

## Unit Tests and Hermetic Test Fixtures

Unit tests under `tests/unit/mcpgateway/` validate individual functions, router factories, and classes in isolation using `pytest` and `unittest.mock`. 

The test execution environment is strictly governed by `tests/conftest.py`, which enforces hermetic defaults to prevent accidental external database connections or slow optional imports during unit test discovery:

**Test Bootstrap & Hermetic Fixtures**

```mermaid
flowchart TD
    Bootstrap["pytest Execution Bootstrap"] --> Conftest["tests/conftest.py"]
    Conftest --> ForceDB["_force_safe_test_db_defaults()\ntests/conftest.py:36-70"]
    Conftest --> ForceMin["_force_minimal_main_app_features()\ntests/conftest.py:96-134"]
    Conftest --> Modify["pytest_collection_modifyitems()\ntests/conftest.py:151-159"]
    ForceDB --> SQLite["Force sqlite:///:memory:\nunless MCPGATEWAY_TEST_ALLOW_EXTERNAL_DB=1"]
    ForceMin --> SkipAdmin["Disable admin API/UI and LLM chat routers\nat import time for performance"]
```

Sources: [tests/conftest.py:29-159]()

*   **Hermetic Database Enforcement**: `_force_safe_test_db_defaults()` intercepts external database environment variables (`DB`, `DATABASE_URL`, `TEST_DATABASE_URL`) unless explicitly opted in via `MCPGATEWAY_TEST_ALLOW_EXTERNAL_DB=1` or CLI flags like `--allow-external-db`, falling back to `sqlite:///:memory:` [tests/conftest.py:29-70]().
*   **Minimal Feature Startup**: `_force_minimal_main_app_features()` disables heavy optional submodules (such as the 19k-line admin router and LangChain LLM chat modules) at import time to accelerate test collection speed [tests/conftest.py:96-134](). Specific suites opt in via dedicated fixtures.
*   **Worker Group Ordering**: `pytest_collection_modifyitems()` groups initial-state test files and sorts items to guarantee consistent parallel execution order across xdist workers [tests/conftest.py:151-159]().

Sources: [tests/conftest.py:29-159]()

---

## End-to-End Tests (SQLite In-Process)

E2E tests in `tests/e2e/` spin up the FastAPI application in-process using `httpx.AsyncClient` backed by `ASGITransport`. SQLite replaces PostgreSQL via runtime dependency injection.

### Fixture Chain

**E2E Fixture Dependency Chain**

```mermaid
flowchart TD
    TempDB["temp_db()\ntempfile.mkstemp + create_engine\nBase.metadata.create_all\nStaticPool"] --> Seed["Seed EmailUser\nis_admin=True"]
    TempDB --> Override["override_get_db()\napp.dependency_overrides[get_db]"]
    TempDB --> Auth["Auth & RBAC Patches\nget_current_user\nrequire_admin_auth"]
    TempDB --> Client["client fixture\nASGITransport(app=app)\nhttpx.AsyncClient"]
    Client --> TestClasses["Test Suites\nTestProtocolAPIs\nTestServerAPIs\nTestToolAPIs"]
```

Sources: [tests/e2e/test_main_apis.py:112-205](), [tests/e2e/test_admin_apis.py:97-210]()

*   **`test_main_apis.py`**: Validates MCP protocol operations (`initialize`, `ping`, `notifications`, `completion`, `sampling`) and entity CRUD lifecycle for servers, tools, resources, prompts, and gateways [tests/e2e/test_main_apis.py:12-19]().
*   **`test_admin_apis.py`**: Verifies endpoints supporting the Admin UI by seeding wildcard administrative permissions [tests/e2e/test_admin_apis.py:83-182]().

Sources: [tests/e2e/test_main_apis.py:112-195](), [tests/e2e/test_admin_apis.py:83-182]()

---

## Live Gateway & Infrastructure Tests

Tests under `tests/live_gateway/` require a running ContextForge gateway and external sidecars. They are excluded from standard unit runs because they open real sockets and manage real service instances [tests/live_gateway/README.md:1-20]().

**Live Gateway Helpers & Protocol Utilities**

```mermaid
flowchart TD
    LiveTest["Live Gateway Suite"] --> Helpers["tests/live_gateway/helpers/mcp_test_helpers.py"]
    Helpers --> Reachable["_gateway_reachable()\ntests/live_gateway/helpers/mcp_test_helpers.py:43-51"]
    Helpers --> Require["_live_gateway_required()\ntests/live_gateway/helpers/mcp_test_helpers.py:54-65"]
    Helpers --> Error["live_gateway_requirement_error()\ntests/live_gateway/helpers/mcp_test_helpers.py:68-85"]
    Helpers --> Skip["skip_no_gateway\ntests/live_gateway/helpers/mcp_test_helpers.py:88"]
    Helpers --> Init["build_initialize()\ntests/live_gateway/helpers/mcp_test_helpers.py:91-102"]
```

Sources: [tests/live_gateway/helpers/mcp_test_helpers.py:43-101]()

*   **`mcp_test_helpers.py`**: Provides shared configuration constants (`BASE_URL`), reachability validation (`_gateway_reachable`), enforcement hooks (`_live_gateway_required` and `live_gateway_requirement_error`), conditional skipping (`skip_no_gateway`), and JSON-RPC initialization builders (`build_initialize`) [tests/live_gateway/helpers/mcp_test_helpers.py:33-101]().
*   **Subsuites**: Includes `e2e/` (multi-replica sync), `mcp/` (such as `test_completion_federation.py` and `test_mcp_plugin_parity.py`), and `sso/` [tests/live_gateway/README.md:33-57]().

Sources: [.github/workflows/conformance.yml:1-80](), [tests/live_gateway/helpers/mcp_test_helpers.py:33-101](), [tests/live_gateway/mcp/test_completion_federation.py:1-45](), [tests/live_gateway/mcp/test_mcp_plugin_parity.py:1-42]()

---

## MCP Conformance Suite

The MCP conformance verification harness executes protocol conformance tests against ContextForge using the published `cf-integration` binary (version `0.6.1`) [docs/docs/testing/index.md:57-61]().

*   **Conformance Workflow**: Defined in `.github/workflows/conformance.yml`, the pipeline builds the control plane image (`mcpgateway/mcpgateway:conformance`), installs `cf-integration`, and runs `make conformance` [root:.github/workflows/conformance.yml:16-69]().
*   **Matrix Structure**: The conformance matrix tests multiple MCP client versions (`2025-11-25`, `2026-07-28`) against server eras (`legacy`, `modern`) across two lanes: `fixture-direct` and `builtin` (built-in dataplane) [docs/docs/testing/index.md:67-70]().
*   **Baselines**: Results are compared against versioned baseline YAML files stored under `tests/conformance/baselines/` (e.g., `tests/conformance/baselines/2025-11-25/modern/built-in-data-plane.yml`). Both unexpected findings and stale baselines cause comparison failures [docs/docs/testing/index.md:72-74]().

Sources: [.github/workflows/conformance.yml:1-80](), [docs/docs/testing/index.md:57-90](), [tests/conformance/baselines/2025-11-25/modern/built-in-data-plane.yml:1-9]()

---

## UI Automation (Playwright)

Playwright browser tests in `tests/playwright/` validate the Admin UI through headless Chromium [docs/docs/testing/index.md:93-108]().

### Authentication Flow
The test harness handles automated logins and fallback authentication cookies in `tests/playwright/conftest.py` [tests/playwright/conftest.py:132-170]().

**Playwright Login Strategy**

```mermaid
flowchart TD
    Navigate["page.goto('/admin')"] --> Check{"Login page\nredirected?"}
    Check -->|No| Authed["Already authenticated"]
    Check -->|Yes| Attempt["_attempt_admin_login_with_password()"]
    Attempt --> Success{"Login\nsucceeded?"}
    Success -->|Yes| Authed
    Success -->|No| Cookie["_set_admin_jwt_cookie()\ninject jwt_token cookie"]
    Cookie --> Authed
```

Sources: [tests/playwright/conftest.py:132-170]()

*   **Page Object Model (POM)**: Encapsulates selectors using classes such as `AdminPage`, `ServersPage`, and `ToolsPage` [docs/docs/testing/index.md:103-108]().
*   **API Integration**: `test_api_integration.py` verifies modal test tool flows and JSON input schema generation [docs/docs/testing/index.md:108]()

Sources: [docs/docs/testing/index.md:93-108](), [tests/playwright/conftest.py:132-170]()

---

## Frontend JavaScript Testing Status

Frontend JavaScript unit tests are **not yet implemented**. The codebase utilizes plain JavaScript without a dedicated test framework (such as Jest, Vitest, or Mocha) [docs/docs/testing/index.md:135-138](). 

Frontend code quality is enforced via:
*   **ESLint and Prettier**: Static linting and code formatting (`make eslint`, `make lint-web`, `make format-web`) [docs/docs/testing/index.md:135-146]().

Sources: [docs/docs/testing/index.md:135-146]()

---

## Security, Input Validation & Fuzz Testing

Input sanitization and security policies are tested extensively under `tests/security/test_input_validation.py`.

*   **Security Validator**: Tests defense-in-depth protections against XSS, Server-Side Template Injection (SSTI), path traversal, and polyglot encoding attacks [docs/docs/testing/index.md:151-160]().
*   **Fuzz Testing**: Located in `tests/fuzz/`, fuzz suites feed randomized payloads into protocol deserializers to uncover edge-case parsing exceptions and buffer anomalies. Fuzz suites are excluded from standard CI runs via `--ignore=tests/fuzz` [docs/docs/testing/index.md:196]()

Sources: [docs/docs/testing/index.md:151-196](), [tests/unit/test_secret_baseline_ci_decision_workflow.py:1-179]()

---

## CI Pipeline and Coverage Requirements

The GitHub Actions CI pipeline executes on pushes and pull requests against `main`, running static analysis, linters, unit suites, in-process E2E tests, and security scans.

### Coverage Requirements

| Target | Minimum Threshold | Enforced By |
|---|---|---|
| Full test suite (line + branch) | 95% | `--cov-fail-under=95` |
| Changed lines on pull requests | 95% | `diff-cover --fail-under=95` |
| Doctest coverage | 30% | `--cov-fail-under=30` |

Sources: [docs/docs/testing/index.md:7-19](), [tests/e2e/test_main_apis.py:18-25]()

---

# Page: Performance Testing & Load Testing

# Performance Testing & Load Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/requirements.txt](docs/requirements.txt)
- [tests/load/requirements.txt](tests/load/requirements.txt)
- [tests/loadtest/locustfile_rate_limiter_redis_capacity.py](tests/loadtest/locustfile_rate_limiter_redis_capacity.py)
- [tests/loadtest/locustfile_secret_detection.py](tests/loadtest/locustfile_secret_detection.py)
- [tests/populate/requirements.txt](tests/populate/requirements.txt)
- [tests/unit/mcpgateway/transports/test_sse_transport.py](tests/unit/mcpgateway/transports/test_sse_transport.py)

</details>



## Purpose and scope

This page documents the available ContextForge load-testing workflows, Locust scenarios, benchmark reporting, and host-level considerations. It distinguishes the broad load-test suite from MCP protocol-focused tests, secret detection benches, rate limiter Redis capacity harnesses, and summarizes the benchmark data present in the repository. The supplied materials do not establish general performance guarantees or a complete set of runtime tuning recommendations. [tests/loadtest/locustfile.py:6-31](), [tests/loadtest/locustfile_mcp_protocol.py:6-42](), [tests/performance/performance.md:1-3]()

Sources: [tests/loadtest/locustfile.py:6-31](), [tests/loadtest/locustfile_mcp_protocol.py:6-42](), [tests/performance/performance.md:1-3]()

---

## Load testing framework

ContextForge provides Locust-based load tests in `tests/loadtest/`. The general Locust file documents Web UI and headless modes, while specialized scripts like `locustfile_mcp_protocol.py`, `locustfile_secret_detection.py`, and `locustfile_rate_limiter_redis_capacity.py` isolate specific paths (MCP Streamable HTTP, secrets detection overhead, and Redis rate-limiter hot paths). [tests/loadtest/locustfile.py:6-15](), [tests/loadtest/locustfile_mcp_protocol.py:6-26](), [tests/loadtest/locustfile_secret_detection.py:6-14](), [tests/loadtest/locustfile_rate_limiter_redis_capacity.py:6-30]()

| Test entry point | Scope and documented invocation |
|---|---|
| `tests/loadtest/locustfile.py` | General Locust scenarios; supports `make load-test-ui`, `make load-test`, or direct Locust invocation. [tests/loadtest/locustfile.py:6-15]() |
| `tests/loadtest/locustfile_mcp_protocol.py` | MCP Streamable HTTP workload targeting `/servers/{server_id}/mcp`; has headless, UI, and heavy benchmark entry points. [tests/loadtest/locustfile_mcp_protocol.py:6-26]() |
| `tests/loadtest/locustfile_secret_detection.py` | Focused load test benchmarking the secrets detection plugin by mixing clean and secret-embedded prompts. [tests/loadtest/locustfile_secret_detection.py:6-14]() |
| `tests/loadtest/locustfile_rate_limiter_redis_capacity.py` | Redis rate limiter capacity test on the prompt pre-fetch path (`client -> nginx -> gateways -> auth -> prompt_pre_fetch -> Redis rate limiter`). [tests/loadtest/locustfile_rate_limiter_redis_capacity.py:6-13]() |
| `make benchmark-mcp-mixed` and `make benchmark-mcp-tools` | Benchmark wrappers documented as using the compose stack and MCP protocol Locust file. [tests/performance/performance.md:39-52]() |
| `make perf-benchmark-tools` | Fixed-tool benchmark wrapper with configurable duration and mode. [tests/performance/performance.md:54-59]() |

Sources: [tests/loadtest/locustfile.py:6-15](), [tests/loadtest/locustfile_mcp_protocol.py:6-26](), [tests/loadtest/locustfile_secret_detection.py:6-14](), [tests/loadtest/locustfile_rate_limiter_redis_capacity.py:6-30](), [tests/performance/performance.md:39-59]()

### Running the tests

The general Locust file documents `make load-test-ui` for interactive use and `make load-test` for headless runs. It also supports direct invocation from `tests/loadtest` with a target host. [tests/loadtest/locustfile.py:9-15]()

For MCP-only benchmarking, the documented wrappers include `make load-test-mcp-protocol`, `make load-test-mcp-protocol-ui`, and `make load-test-mcp-protocol-heavy`. The direct invocation example uses a gateway host, user count, spawn rate, runtime, and headless mode. [tests/loadtest/locustfile_mcp_protocol.py:17-26]()

For specialized component testing like secret detection or rate limiting, commands such as `make load-test LOADTEST_LOCUSTFILE=tests/loadtest/locustfile_secret_detection.py` or `make benchmark-rate-limiter-redis-capacity` are used. [tests/loadtest/locustfile_secret_detection.py:9-11](), [tests/loadtest/locustfile_rate_limiter_redis_capacity.py:15-16]()

For the compose-backed benchmark workflow, start the test stack with `make testing-up` and then run one of the benchmark wrappers. The guide identifies `http://localhost:8080` as the wrappers’ nginx-exposed target. [tests/performance/performance.md:39-52]()

Sources: [tests/loadtest/locustfile.py:9-15](), [tests/loadtest/locustfile_mcp_protocol.py:17-26](), [tests/loadtest/locustfile_secret_detection.py:9-11](), [tests/loadtest/locustfile_rate_limiter_redis_capacity.py:15-16](), [tests/performance/performance.md:39-52]()

### Configuration

The general load-test file reads configuration from environment variables and a discovered `.env` file. Its configuration lookup gives environment variables priority over `.env` values, then uses defaults. [tests/loadtest/locustfile.py:55-83](), [tests/loadtest/locustfile.py:109-134]()

| Variable | Purpose | Documented default |
|---|---|---|
| `LOADTEST_HOST` | Target host URL. [tests/loadtest/locustfile.py:16-20]() | `http://localhost:8080` [tests/loadtest/locustfile.py:16-20]() |
| `LOADTEST_USERS` | Concurrent user count. [tests/loadtest/locustfile.py:16-20]() | `1000` [tests/loadtest/locustfile.py:16-20]() |
| `LOADTEST_SPAWN_RATE` | Users spawned per second. [tests/loadtest/locustfile.py:16-20]() | `100` [tests/loadtest/locustfile.py:16-20]() |
| `LOADTEST_RUN_TIME` | Test duration. [tests/loadtest/locustfile.py:16-20]() | `5m` [tests/loadtest/locustfile.py:16-20]() |
| `MCPGATEWAY_BEARER_TOKEN` | Optional token for authenticated requests. [tests/loadtest/locustfile.py:21-25]() | Empty unless configured. [tests/loadtest/locustfile.py:136-145]() |
| `BASIC_AUTH_USER`, `BASIC_AUTH_PASSWORD` | Basic-auth credentials. [tests/loadtest/locustfile.py:21-25]() | `admin`, `changeme`. [tests/loadtest/locustfile.py:136-140]() |
| `LOADTEST_STRICT_VALIDATION` | Controls strict validation defaults. [tests/loadtest/locustfile.py:153-168]() | `true`. [tests/loadtest/locustfile.py:153-168]() |
| `RL_USERS`, `RL_SPAWN_RATE`, `RL_RUN_TIME` | Rate limiter benchmark user scale parameters. [tests/loadtest/locustfile_rate_limiter_redis_capacity.py:18-23]() | `100`, `10`, `120s`. [tests/loadtest/locustfile_rate_limiter_redis_capacity.py:18-23]() |

Sources: [tests/loadtest/locustfile.py:16-25](), [tests/loadtest/locustfile.py:55-83](), [tests/loadtest/locustfile.py:109-168](), [tests/loadtest/locustfile_rate_limiter_redis_capacity.py:18-30]()

---

## Load-test architecture and data flow

The MCP protocol and component tests isolate specific request flows against the gateway virtual server endpoints. The compose benchmark workflow targets the nginx-exposed stack, and its performance override file specifies resource settings for `nginx`, `gateway`, `postgres`, `pgbouncer`, `redis`, and `fast_time_server`. [tests/loadtest/locustfile_mcp_protocol.py:6-10](), [tests/loadtest/locustfile_rate_limiter_redis_capacity.py:6-10](), [docker-compose.perf.yml:13-47]()

**Diagram: MCP benchmark path from test workload to compose services**

```mermaid
flowchart LR
    Locust["FastHttpUser"]
    MCPFile["tests/loadtest/locustfile_mcp_protocol.py"]
    Endpoint["/servers/{server_id}/mcp"]
    Nginx["nginx"]
    Gateway["gateway"]
    PgBouncer["pgbouncer"]
    Postgres["postgres"]
    Redis["redis"]
    FastTime["fast_time_server"]

    MCPFile --> Locust
    Locust -->|"MCP Streamable HTTP"| Endpoint
    Endpoint --> Nginx
    Nginx --> Gateway
    Gateway --> PgBouncer
    PgBouncer --> Postgres
    Gateway --> Redis
    Gateway --> FastTime
```

The test files identify `FastHttpUser` as their Locust user base and HTTP endpoints for RPC operations. The compose resource override lists the infrastructure services shown. [tests/loadtest/locustfile_mcp_protocol.py:58-62](), [docker-compose.perf.yml:21-47]()

Sources: [tests/loadtest/locustfile_mcp_protocol.py:6-10](), [tests/loadtest/locustfile_mcp_protocol.py:58-62](), [tests/loadtest/locustfile_rate_limiter_redis_capacity.py:6-10](), [docker-compose.perf.yml:21-47]()

### Compose benchmark resources

`docker-compose.perf.yml` defines shared resource limits and reservations of four CPUs and 4 GB memory for the listed services. It configures the `gateway` service in replicated mode, with replica count controlled by `GATEWAY_REPLICAS` and a default of three. [docker-compose.perf.yml:4-10](), [docker-compose.perf.yml:13-47]()

Sources: [docker-compose.perf.yml:4-10](), [docker-compose.perf.yml:13-47]()

---

## Locust scenario details

### General load test

The supplied portion of `tests/loadtest/locustfile.py` documents the file’s purpose as a comprehensive Locust load test with multiple user types simulating different usage patterns. [tests/loadtest/locustfile.py:6-8]()

Sources: [tests/loadtest/locustfile.py:6-8]()

### MCP protocol scenarios

The MCP protocol Locust file documents five selectable user classes and their workload intent. [tests/loadtest/locustfile_mcp_protocol.py:11-16]()

| Class | Documented workload |
|---|---|
| `MCPAgentUser` | Initializes once, then calls from the discovered tool pool; intended as a realistic agent workload. [tests/loadtest/locustfile_mcp_protocol.py:11-13]() |
| `MCPToolCallerUser` | Repeated `tools/call` requests in a tight loop. [tests/loadtest/locustfile_mcp_protocol.py:12-14]() |
| `MCPDiscoveryUser` | Discovery-heavy workload using `tools/list`, `resources/list`, and `prompts/list`. [tests/loadtest/locustfile_mcp_protocol.py:13-15]() |
| `MCPSessionChurnUser` | Creates a new session per request cycle. [tests/loadtest/locustfile_mcp_protocol.py:14-16]() |
| `MCPStressUser` | Throughput-oriented workload using `constant_throughput`. [tests/loadtest/locustfile_mcp_protocol.py:15-16]() |

Sources: [tests/loadtest/locustfile_mcp_protocol.py:11-16]()

### Specialized Scenarios: Secrets Detection and Rate Limiter Capacity

- **`SecretsDetectionUser` (`tests/loadtest/locustfile_secret_detection.py`)**: Sends 70% clean prompts (`prompts/get`) and 30% prompts embedded with mock cloud keys or tokens, expecting HTTP 403 blocks when the secrets detection plugin is active. [tests/loadtest/locustfile_secret_detection.py:22-105]()
- **`RateLimiterCapacityUser` (`tests/loadtest/locustfile_rate_limiter_redis_capacity.py`)**: Exercises the prompt pre-fetch path against Redis shared-counter limits without hitting downstream tool execution, measuring async Redis hot path performance. [tests/loadtest/locustfile_rate_limiter_redis_capacity.py:6-13]()

Sources: [tests/loadtest/locustfile_secret_detection.py:22-105](), [tests/loadtest/locustfile_rate_limiter_redis_capacity.py:6-13]()

---

## Performance benchmarks and metrics

### MCP benchmark reports

The fixed-tool benchmark guide describes an HTML report containing aggregate RPS, error percentage, request and failure counts, and average, minimum, maximum, p50, p90, p95, and p99 response times. [tests/performance/performance.md:54-77]()

| Recorded run | RPS | Error rate | Requests | Failures | Average (ms) | p95 (ms) | p99 (ms) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Commit `8ec0fab67` | 330.88 | 0.00% | 3,263 | 0 | 252.21 | 720.00 | 1,100.00 |
| `e9d8e6cc0`, legacy | 322.20 | 0.01% | 96,599 | 8 | 324.98 | 1,000.00 | 1,600.00 |
| `e9d8e6cc0`, modern | 316.91 | 0.13% | 95,016 | 125 | 331.03 | 1,000.00 | 1,700.00 |

Source values are transcribed from the historical benchmark CSV. [tests/loadtest/historic_load_data.csv:1-4]()

Sources: [tests/performance/performance.md:54-79](), [tests/loadtest/historic_load_data.csv:1-4]()

---

## Tuning and optimization strategies

### Host TCP considerations

The guide warns that high-concurrency tests can encounter connection failures associated with TCP `TIME_WAIT` and ephemeral-port exhaustion. [tests/performance/performance.md:161-164]()

| Kernel setting | Recommended value in guide | Purpose stated in guide |
|---|---:|---|
| `net.core.somaxconn` | `65535` | Maximum listen queue depth. [tests/performance/performance.md:177-185]() |
| `net.ipv4.tcp_tw_reuse` | `1` | TCP `TIME_WAIT` reuse. [tests/performance/performance.md:161-185]() |
| `net.ipv4.ip_local_port_range` | `1024 65535` | Ephemeral port range. [tests/performance/performance.md:161-185]() |

Sources: [tests/performance/performance.md:161-185]()

---

## Natural-language-to-code entity mappings

### General load-test configuration and benchmark target

```mermaid
flowchart LR
    LoadSettings["LOADTEST_USERS / LOADTEST_SPAWN_RATE"]
    GeneralFile["tests/loadtest/locustfile.py"]
    MCPSettings["MCP_SERVER_ID / MCP_TOOL_NAMES"]
    MCPFile["tests/loadtest/locustfile_mcp_protocol.py"]
    User["FastHttpUser"]
    Route["/servers/{server_id}/mcp"]

    LoadSettings --> GeneralFile
    MCPSettings --> MCPFile
    GeneralFile --> User
    MCPFile --> User
    User --> Route
```

Sources: [tests/loadtest/locustfile.py:16-31](), [tests/loadtest/locustfile_mcp_protocol.py:6-42]()

### Specialized load test files mapping

```mermaid
flowchart TD
    SecFile["tests/loadtest/locustfile_secret_detection.py"]
    SecUser["SecretsDetectionUser"]
    RedisFile["tests/loadtest/locustfile_rate_limiter_redis_capacity.py"]
    RedisUser["RateLimiterCapacityUser"]
    RPCEndpoint["/rpc"]

    SecFile --> SecUser
    RedisFile --> RedisUser
    SecUser --> RPCEndpoint
    RedisUser --> RPCEndpoint
```

Sources: [tests/loadtest/locustfile_secret_detection.py:1-25](), [tests/loadtest/locustfile_rate_limiter_redis_capacity.py:1-45]()

---

## Summary

- Use `tests/loadtest/locustfile.py` for general load tests and specialized files like `locustfile_mcp_protocol.py`, `locustfile_secret_detection.py`, and `locustfile_rate_limiter_redis_capacity.py` for isolated benchmarking. [tests/loadtest/locustfile.py:6-15](), [tests/loadtest/locustfile_mcp_protocol.py:6-26](), [tests/loadtest/locustfile_secret_detection.py:6-14](), [tests/loadtest/locustfile_rate_limiter_redis_capacity.py:6-13]()
- Benchmark reports capture aggregate statistics and resource context. [tests/performance/performance.md:61-71]()
- Account for host-level TCP tuning during high-concurrency test runs. [tests/performance/performance.md:161-185]()

Sources: [tests/loadtest/locustfile.py:6-15](), [tests/loadtest/locustfile_mcp_protocol.py:6-26](), [tests/loadtest/locustfile_secret_detection.py:6-14](), [tests/loadtest/locustfile_rate_limiter_redis_capacity.py:6-13](), [tests/performance/performance.md:61-71](), [tests/performance/performance.md:161-185]()

---

# Page: Code Quality & Pre-commit Hooks

# Code Quality & Pre-commit Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.secrets.baseline](.secrets.baseline)
- [CHANGELOG.md](CHANGELOG.md)
- [Makefile](Makefile)
- [docs/docs/development/developer-onboarding.md](docs/docs/development/developer-onboarding.md)
- [docs/docs/manage/oauth-resource-configuration.md](docs/docs/manage/oauth-resource-configuration.md)
- [scripts/git/resolve-secrets-baseline-conflict.sh](scripts/git/resolve-secrets-baseline-conflict.sh)
- [tests/bash/resolve_secrets_baseline_conflict.bats](tests/bash/resolve_secrets_baseline_conflict.bats)
- [tests/conftest.py](tests/conftest.py)
- [tests/unit/test_secret_baseline_ci_decision_workflow.py](tests/unit/test_secret_baseline_ci_decision_workflow.py)

</details>



This page details the local development code-quality enforcement mechanisms—pre-commit hooks, linter configurations, secret detection baseline management, conflict resolution scripts, and security scanners—as well as the GitHub Actions workflows that execute these checks in CI. It covers hook categorization, secret baseline mechanics, git merge drivers, and quality gates.

For CI/CD pipelines running tests alongside linting, see [CI/CD Pipelines](#4.7). For local environment setup, see [Development Environment](#4.1). For build system automation, see [Build System](#4.2).

---

## Architecture Overview & Pre-Commit Configuration

The repository coordinates quality enforcement through multi-layered hooks defined in `.pre-commit-config.yaml` and `.pre-commit-lite.yaml` [.pre-commit-config.yaml:1-22](). These hooks protect against private key leaks, incorrect database migration states, and unauthorized AI artifact patterns before code enters the repository.

Title: "PreCommitExecutionAndValidationPipeline"
```mermaid
flowchart TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        A["GitCommitOrMergeEvent"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        B["PreCommitConfig[.pre-commit-config.yaml:1-22]"]
        C["DetectPrivateKeyHook[detect-private-key]"]
        D["AlembicCheckHeads[alembic-check-heads]"]
        E["ResolveSecretsConflictScript[scripts/git/resolve-secrets-baseline-conflict.sh:1-40]"]
        F["PreCommitWorkflow[.github/workflows/pre-commit.yml:1-46]"]
    end

    A --> B
    B --> C
    B --> D
    A --> E
    B --> F
```

Sources: [.pre-commit-config.yaml:1-52](), [scripts/git/resolve-secrets-baseline-conflict.sh:1-40](), [.github/workflows/pre-commit.yml:1-46]()

---

## Secret Detection Baseline & Conflict Resolution

ContextForge tracks known secret exclusions and cryptographic entropy baselines via `.secrets.baseline` [.secrets.baseline:1-10](). To prevent merge conflicts and stale state when multiple branches modify `.secrets.baseline`, the project implements a custom git merge driver and validation scripts.

### Secret Baseline Configuration
The `.secrets.baseline` file excludes package managers (`package-lock.json`, `uv.lock`, `go.sum`), SRI hashes (`mcpgateway/sri_hashes.json`), and itself from scanning [.secrets.baseline:2-5](). Detectors include `AWSKeyDetector`, `ArtifactoryDetector`, `Base64HighEntropyString`, `JwtTokenDetector`, and `PrivateKeyDetector` [.secrets.baseline:7-78]().

Sources: [.secrets.baseline:1-78]()

### Merge Conflict Resolution Script
When git encounters a conflict on `.secrets.baseline`, it invokes `scripts/git/resolve-secrets-baseline-conflict.sh` [.scripts/git/resolve-secrets-baseline-conflict.sh:1-15](). 

The script performs the following sequence:
1. Verifies that `jq` is installed in the environment [.scripts/git/resolve-secrets-baseline-conflict.sh:27-30]().
2. Detects the git rebase or merge state (`rebase-merge`, `rebase-apply`, or `MERGE_HEAD`) to establish the exact commit-to-commit changeset scope [.scripts/git/resolve-secrets-baseline-conflict.sh:52-67]().
3. Materializes any missing files from the index or pick reference to ensure newly added files in conflicting commits are fully scanned [.scripts/git/resolve-secrets-baseline-conflict.sh:128-142]().
4. Regenerates `.secrets.baseline` from the working tree and runs an exit gate to reject unaudited or live security findings [.scripts/git/resolve-secrets-baseline-conflict.sh:108-114](), [tests/bash/resolve_secrets_baseline_conflict.bats:172-180]().

Title: "SecretBaselineConflictResolutionPipeline"
```mermaid
flowchart TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        A["GitMergeConflictOnBaseline"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        B["ResolveScript[scripts/git/resolve-secrets-baseline-conflict.sh:1-35]"]
        C["StateDetector[git rev-parse --git-dir]"]
        D["MaterializeMissingFiles[git cat-file]"]
        E["RegenerateBaseline[detect-secrets-scan]"]
        F["ExitGateValidation[tests/bash/resolve_secrets_baseline_conflict.bats:172-198]"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```

Sources: [scripts/git/resolve-secrets-baseline-conflict.sh:1-142](), [tests/bash/resolve_secrets_baseline_conflict.bats:1-198]()

---

## CI Decision Workflow & Pre-Commit Integration

To optimize CI resource usage, GitHub Actions workflows use a decision script to evaluate whether a full test suite run is required or if only secret baseline validation needs execution.

### CI Decision Logic
The `.github/workflows/pre-commit.yml` pipeline triggers `secret_baseline_ci_decision.py` via `ci-decision` job [.github/workflows/pre-commit.yml:20-45](). If a commit or pull request modifies *only* `.secrets.baseline`, full CI is bypassed in favor of a fast secret validation hook [.github/workflows/pre-commit.yml:84-86](), [tests/unit/test_secret_baseline_ci_decision_workflow.py:1-20]().

Sources: [.github/workflows/pre-commit.yml:20-86](), [tests/unit/test_secret_baseline_ci_decision_workflow.py:1-20]()

---

## AI Artifact Blocking

A set of local `pygrep` hooks in `.pre-commit-config.yaml` prevents AI-generated prose, stock phrases, and malformed code blocks from entering commits across all git stages [.pre-commit-config.yaml:63-133]().

| Hook ID | Target Pattern | Blocking Action |
|---|---|---|
| `forbid-content-reference` | `:contentReference` | Blocks commit [.pre-commit-config.yaml:63-72]() |
| `forbid-oai-citations` | `[oaicite:??digits]` | Blocks commit [.pre-commit-config.yaml:73-82]() |
| `forbid-ai-stock-phrases` | Common phrases ("as an ai language model", etc.) | Blocks commit [.pre-commit-config.yaml:83-92]() |
| `forbid-placeholder-citations` | "(Author, 2023)" citation formats | Blocks commit [.pre-commit-config.yaml:93-102]() |
| `forbid-source-placeholders` | "(Source:...)" placeholders | Blocks commit [.pre-commit-config.yaml:103-112]() |
| `forbid-malformed-code-fences` | Four or more consecutive backticks | Blocks commit [.pre-commit-config.yaml:113-122]() |
| `warn-ai-transitions` | "in conclusion,", "to summarize," | Issues warning [.pre-commit-config.yaml:123-133]() |

Sources: [.pre-commit-config.yaml:63-133]()

---

## Python Linting & Database Migration Checks

ContextForge enforces Python backend standards through local checks and security linters.

### Alembic Migration Integrity Hooks
Local hooks ensure that database schema updates maintain a consistent history:
- `alembic-check-heads`: Verifies that exactly one Alembic migration head exists, preventing multiple conflicting migration chains [.pre-commit-config.yaml:43-52]().
- `alembic-check-branches`: Ensures no diverging Alembic migration branches exist [.pre-commit-config.yaml:53-62]().

### Security and Quality Linters
- **Bandit**: Scans Python source trees (`mcpgateway/` and `plugins/`) for common security issues and vulnerable function calls [.pre-commit-config.yaml:135-141]().
- **Pylint & Ruff**: Enforces style and typing constraints configured in `pyproject.toml` and `.pylintrc`.

Sources: [.pre-commit-config.yaml:43-62](), [.pre-commit-config.yaml:135-141]()

---

## Developer Usage & Hook Management

### Installation
Developers install and initialize pre-commit hooks locally using `pip` or `uv` via the repository setup guides [docs/docs/development/developer-onboarding.md:1-40]():

```bash
pip install --user --upgrade pre-commit
pre-commit install
pre-commit run --all-files
```

### Bypassing Hooks
When necessary during rapid prototyping or specialized commits, verification can be bypassed explicitly [.pre-commit-config.yaml:14-15]():

```bash
git commit -m "Your message" --no-verify
```

Sources: [.pre-commit-config.yaml:1-19](), [docs/docs/development/developer-onboarding.md:1-40]()

---

# Page: Containerization

# Containerization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Containerfile](Containerfile)
- [docker-compose.yml](docker-compose.yml)
- [docker-entrypoint.sh](docker-entrypoint.sh)
- [infra/nginx/Dockerfile](infra/nginx/Dockerfile)
- [tests/live_gateway/mcp/test_token_exchange_credential_isolation.py](tests/live_gateway/mcp/test_token_exchange_credential_isolation.py)
- [tests/unit/test_docker_entrypoint.py](tests/unit/test_docker_entrypoint.py)

</details>



## Purpose and Scope

This page documents the container build infrastructure for ContextForge, detailing the consolidated `Containerfile` structure `[Containerfile:1-18]`, multi-stage builds, the `infra/nginx/Dockerfile` caching proxy image `[infra/nginx/Dockerfile:1-45]`, the `docker-entrypoint.sh` runtime initialization script `[docker-entrypoint.sh:1-99]`, and container hardening practices for production deployments across architectures (`amd64`, `arm64`, `s390x`, and `ppc64le`) `[Containerfile:6-7]`.

Sources: [Containerfile:1-18](), [infra/nginx/Dockerfile:1-6](), [docker-entrypoint.sh:1-11]()

---

## Consolidated Containerfile Structure

ContextForge uses a single production-ready, OCI-compliant `Containerfile` located at the repository root `[Containerfile:1-18]`. It consolidates previous separate variants into a robust multi-stage build that supports Node.js frontend asset compilation `[Containerfile:67-134]`, optional profiling tools `[Containerfile:28-35]`, and cross-platform wheel resolution `[Containerfile:52-60]`.

### Build-Time Arguments

| Argument | Default | Description |
| :--- | :--- | :--- |
| `PYTHON_VERSION` | `3.12` | Python major.minor version tracking `[Containerfile:23]`. |
| `MCPGATEWAY_UI_ENABLED` | `true` | Enables HTMX Admin UI and Node.js frontend build steps `[Containerfile:27]`. |
| `ENABLE_PROFILING` | `false` | Conditionally installs diagnostic tools like `memray` and `py-spy` `[Containerfile:28-35]`. |
| `UBI_BASE` | Red Hat UBI 10 (`10.2-1793860810`) | Base image for compilation and builder stages `[Containerfile:49]`. |
| `NODEJS_IMAGE` | Red Hat UBI 10 Node.js 24 (`10.2-1794203173`) | Node.js environment for frontend and Tailwind CSS compilation `[Containerfile:50]`. |
| `UBI_MINIMAL` | Red Hat UBI 10 Minimal (`10.2-1793863917`) | Base image for the minimal production runtime stage `[Containerfile:51]`. |
| `WHEELS_REF` | `${UBI_MINIMAL}` | Wheel closure stage reference for cross-compilation on non-x86 architectures `[Containerfile:60]`. |

Sources: [Containerfile:20-62]()

---

## Multi-Stage Build Pipeline

The build process is organized into distinct builder and runtime stages to isolate build tools, compiler headers, and development dependencies from the final production image.

### Diagram: Multi-Stage Build Flow to Code Entities

```mermaid
flowchart TB
  subgraph WheelStage["Containerfile:61"]
      W1["wheels"] --> W2["Create /wheels directory"]
  end

  subgraph NodeBuilder["Containerfile:69"]
      N1["node-builder"] --> N2["npm ci"]
      N2 --> N3["npm run build:css"]
  end

  subgraph FrontendBuilder["Containerfile:99"]
      F1["frontend-builder"] --> F2["npm ci"]
      F2 --> F3["npm run vite:build"]
  end

  subgraph PythonBuilder["Containerfile:139"]
      B1["builder"] --> B2["dnf install python+devel"]
      B2 --> B3["Install pyproject.toml dependencies via uv"]
      W2 -.->|Optional Wheels| B3
  end

  subgraph RuntimeStage["Containerfile:Runtime"]
      RT1["ubi10-minimal"] --> RT2["docker-entrypoint.sh"]
      RT2 --> RT3["run-gunicorn.sh"]
  end

  WheelStage --> PythonBuilder
  NodeBuilder --> PythonBuilder
  FrontendBuilder --> PythonBuilder
  PythonBuilder --> RuntimeStage
```

Sources: [Containerfile:61-162](), [docker-entrypoint.sh:1-30]()

---

## Nginx Caching Proxy Image

ContextForge includes a high-performance Nginx caching proxy container defined in `infra/nginx/Dockerfile` `[infra/nginx/Dockerfile:1-45]`. It sits in front of the gateway to provide static asset caching, API response buffering, and reverse proxying.

- **Base Image:** Built on Red Hat UBI 10.2 Minimal for consistency with the main gateway container `[infra/nginx/Dockerfile:4-6]`.
- **Package Management:** Installs `nginx`, `curl-minimal`, and `ca-certificates` via `microdnf` `[infra/nginx/Dockerfile:9-14]`.
- **Cache Directories:** Establishes dedicated cache paths (`/var/cache/nginx/static`, `/var/cache/nginx/api`, `/var/cache/nginx/schema`) with secure ownership assigned to the `nginx` system user `[infra/nginx/Dockerfile:16-23]`.
- **Health Checks:** Uses `curl` against the local `/health` endpoint to verify proxy availability `[infra/nginx/Dockerfile:40-41]`.

Sources: [infra/nginx/Dockerfile:1-44]()

---

## Runtime Initialization and `docker-entrypoint.sh`

The container startup sequence is managed by `docker-entrypoint.sh` `[docker-entrypoint.sh:1-99]`, which configures platform-specific environment settings, validates plugin requirements, and dispatches the execution command.

### Key Entrypoint Mechanisms

- **Platform Workarounds:** On `s390x` architectures, the script forces protobuf to use the pure-Python implementation to prevent segmentation faults in OpenTelemetry protobuf bindings `[docker-entrypoint.sh:7-9]`.
- `install_plugin_requirements()`: Conditionally installs dynamic plugin dependencies when `RELOAD_PLUGIN_REQUIREMENTS_TXT=true` `[docker-entrypoint.sh:32-89]`. It validates that `PLUGIN_REQUIREMENTS_TXT_PATH` resolves strictly underneath `APP_ROOT` to prevent path traversal or injection vulnerabilities `[docker-entrypoint.sh:40-62]`, and retries failed installations up to 3 times `[docker-entrypoint.sh:72-86]`.
- `build_server_command()`: Prepares the server invocation vector through `run-gunicorn.sh` `[docker-entrypoint.sh:27-30]`.

### Diagram: Container Startup & Request Flow to Code Entities

```mermaid
flowchart LR
  Start["ContainerStart"] --> Entry["docker-entrypoint.sh"]
  Entry --> CheckArch{"uname -m == s390x"}
  CheckArch -->|Yes| SetProtobuf["Export PROTOCOL_BUFFERS_PYTHON_IMPLEMENTATION=python"]
  CheckArch -->|No| CheckPlugins{"RELOAD_PLUGIN_REQUIREMENTS_TXT == true"}
  SetProtobuf --> CheckPlugins
  CheckPlugins -->|Yes| InstallReqs["install_plugin_requirements()"]
  CheckPlugins -->|No| RunServer["build_server_command()"]
  InstallReqs --> RunServer
  RunServer --> Gunicorn["run-gunicorn.sh"]
  Gunicorn --> FastAPI["mcpgateway.main:app"]
```

Sources: [docker-entrypoint.sh:1-98](), [tests/unit/test_docker_entrypoint.py:33-51]()

---

## Container Hardening & Image Optimization

### Non-Root Execution
Runtime containers are designed to drop privileges and execute under non-privileged system users with strict UID/GID mappings, satisfying mandatory security hardening baselines for orchestrators like OpenShift.

### Filesystem Hardening
- **Read-Only Compatibility:** Application code directories and Python virtual environments are arranged to support read-only root filesystems where required by policy.
- **Writable Paths:** Runtime write operations are strictly segregated to ephemeral volumes and `/tmp` paths (such as Gunicorn worker process lock files).

### Build Context Optimization
The build context is strictly filtered using `.dockerignore` rules to exclude source control metadata, local virtual environments, database files, and test suites, minimizing upload overhead and preventing accidental credential leakage into image layers.

Sources: [Containerfile:1-18](), [infra/nginx/Dockerfile:1-44](), [docker-entrypoint.sh:1-11]()

---

# Page: CI/CD Pipelines

# CI/CD Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/workflows/docker-multiplatform.yml](.github/workflows/docker-multiplatform.yml)
- [.github/workflows/docker-scan.yml](.github/workflows/docker-scan.yml)
- [.github/workflows/plugin-integration.yml](.github/workflows/plugin-integration.yml)
- [tests/unit/mcpgateway/services/test_tool_service_coverage.py](tests/unit/mcpgateway/services/test_tool_service_coverage.py)

</details>



## Purpose and scope

This page documents the GitHub Actions automation evidenced in the project workflow files and configuration: workflow triggers and gates, static analysis, dependency and container security checks, plugin integration testing, multi-architecture image builds, and repository code ownership (`CODEOWNERS`). The CI/CD architecture separates fast pull-request feedback loops from deep compliance gating, multiplatform builds, and live end-to-end plugin verification. [.github/workflows/docker-multiplatform.yml:18-23](), [.github/workflows/docker-scan.yml:5-22](), [.github/workflows/plugin-integration.yml:1-26](), [.github/CODEOWNERS:1-8]()

Sources: [.github/workflows/docker-multiplatform.yml:18-23](), [.github/workflows/docker-scan.yml:5-22](), [.github/workflows/plugin-integration.yml:1-26](), [.github/CODEOWNERS:1-8]()

---

## Workflow overview

The workflows utilize path filters, pull-request events, merge-queue events, pushes, and manual dispatches (`workflow_dispatch`) to orchestrate execution. Concurrency groups are defined across workflows to automatically cancel outdated runs for the same ref when a new commit is pushed. [.github/workflows/docker-scan.yml:15-47](), [.github/workflows/docker-multiplatform.yml:29-60](), [.github/workflows/plugin-integration.yml:28-47]()

| Workflow | Trigger and scope | Main responsibility |
|---|---|---|
| `docker-scan.yml` | Pull requests touching `Containerfile`, `infra/nginx/**`, `mcpgateway/**`, `plugins/**`, `pyproject.toml`; merge queue; pushes to `main`; manual dispatch. [.github/workflows/docker-scan.yml:28-43]() | Hadolint linting, container smoke tests, FedRAMP FIPS compliance validation, SBOM generation, and Grype vulnerability scanning. [.github/workflows/docker-scan.yml:5-22]() |
| `docker-multiplatform.yml` | Pushes to `main` and `v*` tags, pull requests, merge queue, manual dispatch. [.github/workflows/docker-multiplatform.yml:27-57]() | Detects Docker build inputs, builds cross-architecture images (`linux/amd64`, `linux/arm64`, plus optional `linux/s390x` and `linux/ppc64le`), publishes manifests, and signs via Cosign. [.github/workflows/docker-multiplatform.yml:5-23](), [.github/workflows/docker-multiplatform.yml:69-172]() |
| `plugin-integration.yml` | Pull requests touching manifests or plugin tests, merge queue, manual dispatch. [.github/workflows/plugin-integration.yml:28-40]() | Runs end-to-end integration tests for managed CPEX plugins (`SecretsDetection`, `RateLimiterPlugin`, `PIIFilterPlugin`, etc.) inside a live ContextForge gateway across `static` and `binding` enforcement paths. [.github/workflows/plugin-integration.yml:1-26](), [.github/workflows/plugin-integration.yml:50-140]() |

Sources: [.github/workflows/docker-scan.yml:28-43](), [.github/workflows/docker-multiplatform.yml:27-60](), [.github/workflows/plugin-integration.yml:28-47]()

---

## Workflow and code-entity map

This diagram bridges natural-language CI pipeline responsibilities to concrete GitHub Actions workflow files, jobs, and test runners in the codebase.

**CI responsibilities to workflow jobs and code entities**

```mermaid
flowchart LR
    PR["Pull Request / Merge Queue"] --> DS["docker-scan.yml"]
    PR --> DM["docker-multiplatform.yml"]
    PR --> PI["plugin-integration.yml"]

    DS --> HD["hadolint"]
    DS --> FR["fedramp-compliance"]
    
    DM --> DI["docker-inputs"]
    DM --> WH["wheels"]
    
    PI --> PE["plugin-e2e"]
    PE --> RD["redis service"]
    PE --> TST["tests/live_gateway/plugins/"]
```

Sources: [.github/workflows/docker-scan.yml:55-110](), [.github/workflows/docker-multiplatform.yml:69-148](), [.github/workflows/plugin-integration.yml:50-68]()

---

## Plugin Integration E2E Pipeline

The `plugin-integration.yml` workflow executes end-to-end validation for managed CPEX plugins running inside a live ContextForge gateway instance. Each plugin is exercised across two distinct enforcement mechanisms:
1. `static`: The gateway boots with a single-plugin enforcement configuration derived dynamically from `plugins/config.yaml`. [.github/workflows/plugin-integration.yml:3-10]()
2. `binding`: The gateway boots with all plugins disabled, and the test suite instantiates a runtime tool-plugin-binding to flip the target plugin into enforcement mode for a specific team and tool. [.github/workflows/plugin-integration.yml:3-17]()

The matrix configuration iterates over plugins such as `secrets-detection`, `encoded-exfil-detection`, `url-reputation`, `rate-limiter`, `retry-with-backoff`, and `pii-filter`. The `rate-limiter` legs utilize a backing `redis:7-bookworm` service container to validate production Redis state management. [.github/workflows/plugin-integration.yml:50-140]()

**Plugin E2E Test Execution Architecture**

```mermaid
flowchart TD
    CFG["plugins/config.yaml"] --> DERIVE["Runtime Config Derivation"]
    DERIVE --> PATH{"Enforcement Path"}
    
    PATH -->|static| S_BOOT["Gateway boots with plugin enforced"]
    PATH -->|binding| B_BOOT["Gateway boots with all plugins disabled"]
    
    B_BOOT --> BIND["Runtime tool-plugin-binding created"]
    
    S_BOOT --> TEST["tests/live_gateway/plugins/"]
    BIND --> TEST
    
    TEST --> MCP["Assert MCP gateway protocol behavior"]
    TEST --> REDIS["Redis 7 backend service"]
```

Sources: [.github/workflows/plugin-integration.yml:1-140]()

---

## Docker Security, Compliance, and SBOMs

`docker-scan.yml` enforces container security through multi-stage validations:
* **Hadolint Linting**: Validates `Containerfile` and `infra/nginx/Dockerfile` against best-practice rules (`.hadolint.yaml`), failing on error-level thresholds. [.github/workflows/docker-scan.yml:5-96]()
* **FedRAMP Compliance**: Builds `Containerfile` with `ENABLE_FIPS=true` using Red Hat Universal Base Image (UBI 9), runs `scripts/fedramp-validate.sh`, generates an SPDX SBOM (`anchore/sbom-action`), and executes vulnerability scanning via Grype. [.github/workflows/docker-scan.yml:98-166]()

**Container Scan Pipeline**

```mermaid
flowchart TD
    DOCKERFILE["Containerfile & nginx Dockerfile"] --> HADOLINT["hadolint job"]
    HADOLINT --> BUILD["fedramp-compliance job (FIPS enabled)"]
    
    BUILD --> SCRIPT["scripts/fedramp-validate.sh"]
    BUILD --> SBOM["anchor/sbom-action SBOM generation"]
    
    SBOM --> GRYPE["anchore/scan-action Grype CVE scan"]
    GRYPE --> SARIF["Upload SARIF to GitHub Security"]
```

Sources: [.github/workflows/docker-scan.yml:5-166]()

---

## Multi-Platform Container Build

`docker-multiplatform.yml` builds cross-architecture container images (`linux/amd64`, `linux/arm64`, `linux/s390x`, `linux/ppc64le`). The `docker-inputs` job evaluates path changes during merge queue events to avoid unnecessary builds. Wheel closure builds for `s390x` and `ppc64le` are content-addressed using `uv.lock` hashes and run conditionally on manual dispatches or non-pull request triggers. [.github/workflows/docker-multiplatform.yml:5-182]()

| Architecture | Runner | Trigger Scoping |
|---|---|---|
| `linux/amd64` | `ubuntu-24.04` | Pull requests, merge queues, pushes. [.github/workflows/docker-multiplatform.yml:5-7]() |
| `linux/arm64` | `ubuntu-24.04-arm` | Merge queues, pushes. [.github/workflows/docker-multiplatform.yml:5-7]() |
| `linux/s390x` | `ubuntu-24.04-s390x` | `workflow_dispatch` (runner capacity constraint). [.github/workflows/docker-multiplatform.yml:8-16]() |
| `linux/ppc64le` | `ubuntu-24.04-ppc64le` | `workflow_dispatch` (runner capacity constraint). [.github/workflows/docker-multiplatform.yml:8-16]() |

Sources: [.github/workflows/docker-multiplatform.yml:5-182]()

---

## Code Ownership (`CODEOWNERS`)

Repository ownership is defined in `.github/CODEOWNERS`, delegating review responsibilities across specific subsystems:
* `/mcpgateway/admin_ui/`, `/tests/playwright/`, and `/tests/js/` are owned by `@gcgoncalves`. [.github/CODEOWNERS:2-4]()
* `/.github/workflows/` is owned by gateway maintainers `@brian-hussey`, `@Lang-Akshay`, and `@ja8zyjits`. [.github/CODEOWNERS:7]()
* Global fallback review coverage (`*`) is maintained by `@brian-hussey`, `@Lang-Akshay`, `@ja8zyjits`, and `@msureshkumar88`. [.github/CODEOWNERS:8]()

Sources: [.github/CODEOWNERS:1-8]()

---

# Page: Plugin Development Guide

# Plugin Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/plugin-integration-required.yml](.github/workflows/plugin-integration-required.yml)
- [docs/docs/api/plugin-bindings-api.md](docs/docs/api/plugin-bindings-api.md)
- [docs/docs/architecture/plugins.md](docs/docs/architecture/plugins.md)
- [mcpgateway/plugins/__init__.py](mcpgateway/plugins/__init__.py)
- [mcpgateway/plugins/gateway_plugin_manager.py](mcpgateway/plugins/gateway_plugin_manager.py)
- [mcpgateway/utils/identity_propagation.py](mcpgateway/utils/identity_propagation.py)
- [plugins/config.yaml](plugins/config.yaml)
- [plugins/webhook_notification/README.md](plugins/webhook_notification/README.md)
- [plugins/webhook_notification/TESTING.md](plugins/webhook_notification/TESTING.md)
- [tests/integration/test_plugin_runtime_redis.py](tests/integration/test_plugin_runtime_redis.py)
- [tests/integration/test_rate_limiter_per_server.py](tests/integration/test_rate_limiter_per_server.py)
- [tests/live_gateway/e2e/test_identity_propagation_gateway_override_e2e.py](tests/live_gateway/e2e/test_identity_propagation_gateway_override_e2e.py)
- [tests/unit/mcpgateway/plugins/test_gateway_plugin_manager.py](tests/unit/mcpgateway/plugins/test_gateway_plugin_manager.py)

</details>



The ContextForge Plugin Framework is a robust middleware system built to interpose MCP protocol calls between clients and servers, enabling developers to extend ContextForge with custom logic that spans security, AI safety, business rules, observability, and more. This guide covers how to develop new plugins using native Python or external service models, implement hook interfaces, write tests, and package for deployment.

## Plugin Architecture and Hook System

Plugins are components that register to specific hook points within the MCP lifecycle and can modify or block protocol messages at those points. The central orchestrator is the `TenantPluginManagerFactory` [mcpgateway/plugins/gateway_plugin_manager.py:68-80](), which loads configured plugins, enforces priority ordering, applies conditional execution, and handles lifecycle management.

### Lifecycle Data Flow

Requests traverse an execution pipeline where the gateway core calls into the `Plugin Executor`, which sequentially invokes plugin hooks for the request phase (pre-hook) and afterward invokes post-hooks once the core operation completes.

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Gateway as "Gateway Core"
    participant PM as "Plugin Manager"
    participant Executor as "Plugin Executor"
    participant Native as "Native Plugins"
    participant External as "External Plugins"

    Client->>Gateway: Send MCP Request
    Gateway->>PM: Get TenantPluginManager for context
    PM->>Executor: execute(hook=tool_pre_invoke)
    Executor->>Native: call method tool_pre_invoke(payload, context)
    Executor->>External: call MCP request for tool_pre_invoke
    Native-->>Executor: ToolPreInvokeResult (possibly modified)
    External-->>Executor: ToolPreInvokeResult
    Executor-->>PM: Aggregated result
    PM-->>Gateway: Aggregated result
    Gateway->>Gateway: Execute core logic with modified input
    Gateway->>PM: Get TenantPluginManager for context
    PM->>Executor: execute(hook=tool_post_invoke)
    Executor->>Native: call method tool_post_invoke(payload, context)
    Executor->>External: call MCP request for tool_post_invoke
    Native-->>Executor: ToolPostInvokeResult
    External-->>Executor: ToolPostInvokeResult
    Executor-->>PM: Aggregated result
    PM-->>Gateway: Aggregated result
    Gateway->>Client: Send final response
```

This architecture ensures plugins transparently integrate at multiple phases without clients or tools needing awareness, while respecting plugin priorities and modes.

Sources: [docs/docs/architecture/plugins.md:87-122](), [mcpgateway/plugins/gateway_plugin_manager.py:68-80]()

### Core Hook Interfaces

Plugins subclass the base `Plugin` class and implement the async hook methods with payload and context typed by Pydantic models. The primary hook types are summarized:

| Hook Category | Method Name | Purpose |
|---|---|---|
| Prompts | `prompt_pre_fetch` | Validate or modify prompt arguments before use |
| | `prompt_post_fetch` | Sanitize or transform resolved prompt content |
| Tools | `tool_pre_invoke` | Guard tool invocation, modify args or block call|
| | `tool_post_invoke` | Post-process tool response, redact or transform |
| Resources | `resource_pre_fetch` | Validate or filter resource fetch requests |
| | `resource_post_fetch` | Validate or redact resource results |
| HTTP Auth | `http_auth_check_permission`| Implement custom auth logic (RBAC/ABAC) |

Each hook receives a strongly typed `payload` object and a `PluginContext` for storing local state between hooks. Hooks return results that may modify or block propagation.

Sources: [plugins/webhook_notification/README.md:9-15]()

---

## Developing Native Python Plugins

Native plugins run in-process inside the gateway, offering maximum speed and direct access to internal data structures.

### Implementation Steps

1.  **Create a Plugin Class**
    Subclass `cpex.framework.Plugin` and implement hook methods for the lifecycle events your plugin is interested in.

2.  **Use Typed Payloads**
    Use Pydantic models such as `ToolPreInvokePayload` and `ToolPreInvokeResult` for easy access to arguments and results with type safety.

3.  **Utilize PluginContext**
    This context object allows persisting state between pre and post hook calls for the same request.

**Example Native Plugin Skeleton:**

```python
from cpex.framework import Plugin, PluginContext
from cpex.framework.models import ToolPreInvokePayload, ToolPreInvokeResult

class MySecurityPlugin(Plugin):
    async def tool_pre_invoke(self, payload: ToolPreInvokePayload,
                              context: PluginContext) -> ToolPreInvokeResult:
        # Example: Block calls with sensitive commands
        if "sensitive_cmd" in payload.name:
            return ToolPreInvokeResult(continue_processing=False)  # Block the call
        return ToolPreInvokeResult(modified_payload=payload)  # Allow with modifications
```

Sources: [docs/docs/architecture/plugins.md:136-140]()

### Configuration

Add your native plugin to `plugins/config.yaml` by specifying the fully-qualified Python import path in the `kind` field along with hooks and execution settings.

```yaml
plugins:
  - name: "MySecurityPlugin"
    kind: "plugins.custom.my_security.MySecurityPlugin"
    priority: 10
    mode: "enforce"
    hooks: ["tool_pre_invoke"]
```

Fields like `priority` control execution order (lower runs first), and `mode` governs enforcement behavior (`enforce` blocks on violation, `permissive` logs only, `disabled` skips).

Sources: [plugins/config.yaml:18-30](), [docs/docs/architecture/plugins.md:151-156]()

---

## Developing External Service Plugins

External plugins run as standalone MCP servers that communicate with ContextForge over MCP protocols such as STDIO, Streamable HTTP (JSON-RPC), or gRPC. This enables scaling plugins independently, supports languages beyond Python, and isolates execution.

### Transport Options

-   **STDIO**: Plugin runs as a subprocess; each gateway worker launches its own instance.
-   **Streamable HTTP (JSON-RPC)**: Connects over HTTP via Unix domain socket or TCP.
-   **gRPC**: High-performance binary protocol with significantly improved throughput (~8x faster than HTTP/JSON-RPC).

Sources: [docs/docs/architecture/plugins.md:31-32]()

### External Plugin Client Architecture

The gateway uses an `ExternalPlugin` client abstraction with transport-specific implementations underneath. Plugin configuration contains the transport settings.

```mermaid
classDiagram
    class ExternalPlugin {
        +initialize()
        +shutdown()
        -_session: ClientSession
    }

    class TransportType {
        <<enumeration>>
        STDIO
        STREAMABLEHTTP
        GRPC
    }

    class PluginConfig {
        +mcp: MCPClientConfig
        +grpc: GRPCClientConfig
    }

    ExternalPlugin --> TransportType
    ExternalPlugin --> PluginConfig
```

Sources: [docs/docs/architecture/plugins.md:141-146]()

### Example: Webhook Notification Plugin

The Webhook Notification Plugin is an example of a native plugin that sends HTTP webhook notifications on specific events, violations, or state changes [plugins/webhook_notification/README.md:1-6](). It supports multiple webhooks, event filtering, retry logic with exponential backoff, and various authentication methods [plugins/webhook_notification/README.md:6-7]().

The plugin is configured in `plugins/config.yaml` and uses `httpx.AsyncClient` to send HTTP requests.

```yaml
plugins:
  - name: "WebhookNotification"
    kind: "plugins.webhook_notification.webhook_notification.WebhookNotificationPlugin"
    hooks: ["tool_post_invoke"]
    mode: "permissive"
    priority: 900
    config:
      webhooks:
        - url: "https://test.example.com/webhook"
          events: ["tool_success"]
          authentication:
            type: "bearer"
            token: "test-token"
```
The `hooks` field specifies the lifecycle events the plugin listens to, such as `tool_post_invoke` [plugins/webhook_notification/README.md:9-15](). The `config` section defines the webhooks, including their URLs, event types, and authentication methods [plugins/webhook_notification/README.md:37-112]().

Sources: [plugins/webhook_notification/README.md:1-112](), [plugins/webhook_notification/TESTING.md:98-111]()

## High-Performance Rust Plugins

For compute-intensive tasks such as Regex scanning or PII detection, native Python plugins can integrate Rust modules via PyO3 for significant performance gains.

### Integration Pattern

A Python plugin (e.g., `EncodedExfilDetectorPlugin`) wraps Rust-based scanning functions. It attempts to load the Rust binary at runtime and falls back to a pure Python implementation if missing:

```mermaid
flowchart LR
    subgraph Python_Plugin_Space
        P[EncodedExfilDetectorPlugin] --> CheckRust[Is Rust Available?]
        CheckRust -- Yes --> RustScan[Call py_scan_container (Rust)]
        CheckRust -- No --> PyScan[Call _scan_container (Python)]
    end
    subgraph Rust_Extension_Space
        RustScan --> Lib[DetectorConfig & Regex Engine]
    end
```

This pattern maximizes performance without sacrificing portability or testing flexibility.

Sources: [tests/unit/plugins/test_encoded_exfil_detector.py:37-64](), [plugins_rust/encoded_exfil_detection/src/lib.rs:57-76]()

## Testing and Bootstrapping Plugins

### Bootstrapping with Cookiecutter

Use the CLI to generate templated plugins (native or external):

```bash
mcpplugins bootstrap
```

This scaffolds plugin projects with example hooks and configuration files, accelerating plugin development.

### Plugin Unit Testing

-   Use `pytest` with `pytest.mark.parametrize` for testing parallel Python and Rust implementations.
-   Mock request metadata via `GlobalContext`.
-   Use `PluginContext` for plugin local state during test runs.
-   The utility `_scan_container` supports test payload scanning.

Example test traits:

| Utility | Description |
|---|---|
| `GlobalContext` | Mocks request-scoped metadata |
| `PluginContext` | Mocks plugin local state |
| `_scan_container` | Internal plugin scan method for payloads |

Sources: [plugins/webhook_notification/TESTING.md:28-41]()

### Plugin Integration E2E Tests

The `.github/workflows/plugin-integration.yml` workflow defines end-to-end integration tests for managed plugins running inside a live ContextForge gateway. Each plugin is exercised in isolation through two enforcement paths:

-   **Static**: The gateway boots with a dedicated single-plugin enforce configuration derived from `plugins/config.yaml`.
-   **Binding**: The gateway boots with all plugins disabled, and the test suite creates a runtime tool-plugin-binding to enable the plugin for its team+tool.

This workflow ensures that plugins behave as expected in a live environment and that their configurations are correctly applied. The `strategy.matrix` in the workflow specifies each plugin, its name, test module, and enforcement path [.github/workflows/plugin-integration.yml:70-140]().

Sources: [.github/workflows/plugin-integration.yml:1-140]()

## Dynamic Plugin Configuration with Tool Plugin Bindings API

The Tool Plugin Bindings API allows dynamic, per-tool, per-tenant plugin policy configuration, overriding global `config.yaml` settings with team/tool-specific parameters [docs/docs/api/plugin-bindings-api.md:7-9]().

A **binding** is a `(team_id, tool_name, plugin_id)` triple with an associated `mode`, `priority`, and plugin-specific `config`. These bindings are resolved at tool-invoke time and merged on top of the global plugin configuration [docs/docs/api/plugin-bindings-api.md:9-10]().

### Endpoints

-   `POST /v1/tools/plugin_bindings`: Upserts one or more bindings. Existing bindings are updated, and new ones are inserted. It also supports stale tool pruning using `binding_reference_id` [docs/docs/api/plugin-bindings-api.md:53-62]().
-   `GET /v1/tools/plugin_bindings`: Lists all bindings across all teams (admin use) [docs/docs/api/plugin-bindings-api.md:109-110]().
-   `GET /v1/tools/plugin_bindings/{team_id}`: Lists all bindings for a specific team [docs/docs/api/plugin-bindings-api.md:128-129]().

### `mode` Semantics

The `mode` field in a binding defines the plugin's behavior [docs/docs/api/plugin-bindings-api.md:96-103]():

-   `enforce`: Plugin runs; violations raise an error / block the response.
-   `permissive`: Plugin runs; violations are logged but the response is still returned.
-   `disabled`: Plugin is skipped entirely for this binding.

A binding with `mode: "enforce"` overrides a global `mode: "disabled"` in `config.yaml`, allowing selective enablement of plugins for specific teams [docs/docs/api/plugin-bindings-api.md:104-105]().

Sources: [docs/docs/api/plugin-bindings-api.md:1-138]()

## Plugin Runtime Management

ContextForge provides mechanisms for managing plugin states at runtime, including global toggles and per-plugin mode overrides, with changes propagated across instances using Redis.

### Global Plugin Toggle

The entire plugin subsystem can be enabled or disabled globally. This state is persisted in Redis under the key `plugin:global:enabled` [mcpgateway/plugins/__init__.py:46]().

-   `enable_plugins_shared(True/False)`: Writes "true" or "false" to Redis to enable or disable plugins globally [mcpgateway/plugins/__init__.py:204-219]().
-   `are_plugins_enabled_shared()`: Reads the global state from Redis. This read is briefly cached to avoid hitting Redis on every check [mcpgateway/plugins/__init__.py:184-195](). If the Redis key is missing, it falls back to an in-memory flag [mcpgateway/plugins/__init__.py:178-181]().

Sources: [mcpgateway/plugins/__init__.py:162-195](), [tests/integration/test_plugin_runtime_redis.py:123-187]()

### Per-Plugin Mode Overrides

Individual plugins can have their `mode` (e.g., `enforce`, `permissive`, `disabled`) overridden at runtime. These overrides are also stored in Redis.

-   `set_plugin_mode_shared(plugin_id, mode)`: Sets the mode for a specific plugin in Redis. This change is published via Redis Pub/Sub to other gateway instances [mcpgateway/plugins/__init__.py:221-240]().
-   `get_plugin_mode_shared(plugin_id)`: Retrieves the overridden mode for a plugin from Redis [mcpgateway/plugins/__init__.py:242-260]().
-   `clear_plugin_mode_shared(plugin_id)`: Removes the override for a plugin [mcpgateway/plugins/__init__.py:262-276]().

These overrides have a configurable TTL (default 24 hours) [mcpgateway/plugins/__init__.py:48]().

Sources: [mcpgateway/plugins/__init__.py:221-276](), [tests/integration/test_plugin_runtime_redis.py:193-481]()

### Invalidation and Pub/Sub

Changes to global toggles or per-plugin modes are propagated across all running ContextForge instances using Redis Pub/Sub.

-   A dedicated Redis channel `plugin:invalidation` is used for publishing messages [mcpgateway/plugins/__init__.py:47]().
-   Messages are signed with HMAC using `jwt_secret_key` for security, preventing spoofing [mcpgateway/plugins/__init__.py:103-155]().
-   When a message is received, the relevant caches (e.g., shared enabled cache, plugin manager contexts) are invalidated, triggering a refresh from Redis or the database on the next access [mcpgateway/plugins/__init__.py:300-350]().

Sources: [mcpgateway/plugins/__init__.py:47-155](), [mcpgateway/plugins/__init__.py:300-350]()

# Summary Diagram: Natural Language to Code Entities

This diagram maps the key conceptual components and terms in the plugin universe to their specific code entities to aid developers in navigating the plugin ecosystem.

```mermaid
flowchart TD
    NLP_Native["Native Python Plugins"] --> Code_PluginClass["Plugin base class<br/>(cpex.framework.Plugin)"]
    NLP_External["External Service Plugins"] --> Code_ExternalClient["ExternalPlugin client<br/>(cpex.framework.external.mcp.client.py)"]
    NLP_Hooks["Plugin Hooks"] --> Code_HookMethods["Async methods like prompt_pre_fetch, tool_pre_invoke"]
    Code_PluginClass --> Code_Context["PluginContext<br/>(shared between hooks)"]
    Code_PluginClass --> Code_Configs["Registration in plugins/config.yaml"]
    Code_ExternalClient --> Code_Transport["Transport types: STDIO, STREAMABLEHTTP, GRPC"]
    NLP_Testing["Testing Plugins"] --> Code_Tests["pytest-based test modules<br/>(tests/unit/mcpgateway/plugins)"]
    NLP_DynamicConfig["Dynamic Plugin Configuration"] --> API_PluginBindings["Tool Plugin Bindings API<br/>(/v1/tools/plugin_bindings)"]
    API_PluginBindings --> Config_Override["Overrides plugins/config.yaml settings"]
    NLP_RuntimeManagement["Runtime Plugin Management"] --> Redis_GlobalToggle["Redis Key: plugin:global:enabled"]
    NLP_RuntimeManagement --> Redis_ModeOverride["Redis Key: plugin:mode:<plugin_id>"]
    NLP_RuntimeManagement --> Redis_PubSub["Redis Channel: plugin:invalidation"]
    Redis_GlobalToggle --> Func_EnableShared["enable_plugins_shared()"]
    Redis_GlobalToggle --> Func_AreEnabledShared["are_plugins_enabled_shared()"]
    Redis_ModeOverride --> Func_SetModeShared["set_plugin_mode_shared()"]
    Redis_ModeOverride --> Func_GetModeShared["get_plugin_mode_shared()"]
    Redis_PubSub --> Func_PublishInvalidation["_publish_invalidation_message()"]
    Redis_PubSub --> Func_ListenInvalidation["_listen_for_invalidation()"]

    style NLP_Native fill:#fefefe,stroke:#000,stroke-width:1px
    style NLP_External fill:#fefefe,stroke:#000,stroke-width:1px
    style NLP_Hooks fill:#fefefe,stroke:#000,stroke-width:1px
    style NLP_Testing fill:#fefefe,stroke:#000,stroke-width:1px
    style NLP_DynamicConfig fill:#fefefe,stroke:#000,stroke-width:1px
    style NLP_RuntimeManagement fill:#fefefe,stroke:#000,stroke-width:1px
```

Sources: This entire document

# Additional Notes

-   Use `plugins/config.yaml` for registering and configuring all plugins (native or external), specifying hooks and operational modes.
-   The `Tool Plugin Bindings` API (`/v1/tools/plugin_bindings`) allows dynamic per-team and per-tool plugin policy overrides.
-   Priority and mode settings control plugin execution order and enforcement semantics.
-   Timeout and resource limits are configured globally and per-plugin for safety.
-   External plugins can be implemented in any language but must comply with the MCP protocol.
-   Rust integration requires compilation and binary availability; fallback Python code ensures fail-safe operation.
-   Runtime management via Redis allows global enable/disable and per-plugin mode overrides to be propagated across all gateway instances.

Sources: [plugins/config.yaml](), [mcpgateway/routers/tool_plugin_bindings.py:1-100](), [docs/docs/architecture/plugins.md:25-150](), [mcpgateway/plugins/__init__.py:1-572]()

This guide should help developers effectively build, test, and deploy custom plugins extending ContextForge's powerful gateway capabilities with confidence.

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [charts/mcp-stack/values.yaml](charts/mcp-stack/values.yaml)
- [docs/docs/manage/configuration.md](docs/docs/manage/configuration.md)
- [mcpgateway/config.py](mcpgateway/config.py)

</details>



This page presents a comprehensive guide for deploying ContextForge across various environments, ranging from local development setups to large-scale production clusters orchestrated by Kubernetes. It outlines the supported deployment modes, architectural considerations, and configurations to apply for production readiness.

For detailed configuration instructions, environment variables, and validation, see [Configuration Management](#5.1). To learn how to run ContextForge for local setups, see [Local Development Deployment](#5.2). For multi-service Docker stacks, refer to [Docker Compose Deployment](#5.3). For production-grade Kubernetes deployments, see [Kubernetes & Helm Deployment](#5.4). Database setup and migrations are covered in [Database Bootstrap & Migrations](#5.5). For tips on optimizing performance and scaling, see [Performance Tuning & Scaling](#5.6). Finally, for security best practices and compliance, consult [Production Security Checklist](#5.7).

---

## Deployment Architecture Overview

ContextForge is designed for operational flexibility and can be deployed according to your scale, resilience, and infrastructure preferences:

| Deployment Type | Use Case | Persistence | Scalability | Complexity |
|:----------------|:---------|:------------|:------------|:-----------|
| **PyPI (pip/uv)** | Local development, testing | SQLite file (local) | Single node | Low |
| **Docker/Podman** | Single-node production, edge | Volume-mounted SQLite or PostgreSQL | Single node | Low |
| **Docker Compose** | Multi-service staging/test stack | PostgreSQL + Redis | Multi-container | Medium |
| **Kubernetes/Helm** | Production clusters, HA, scalable | External Postgres & Redis | Horizontal scaling (2-10+ pods) | High |

This tiered model allows you to start simple and scale up as needed, leveraging containerization and orchestration tools for robustness and performance.

### Deployment Topology Diagram

```mermaid
graph TB
    subgraph "Development"
        PyPI["PyPI Installation<br/>`pip install mcp-contextforge-gateway`<br/>SQLite: `mcp.db`"]
    end
    
    subgraph "Single Node Production"
        Docker["Docker/Podman Container<br/>Image: `ghcr.io/ibm/mcp-context-forge:latest`<br/>Volume-mounted SQLite/PostgreSQL"]
    end
    
    subgraph "Multi-Service Stack"
        Compose["Docker Compose Stack<br/>`docker-compose.yml`"]
        Gateway["ContextForge Gateway Service<br/>`HTTP_SERVER=gunicorn`"]
        PostgresDB["PostgreSQL Service<br/>Persistent `pgdata` volume"]
        RedisCache["Redis Service<br/>Session + Cache storage"]
        Nginx["Nginx Proxy<br/>Port 8080 Caching Layer"]
        
        Compose --> Gateway
        Compose --> PostgresDB
        Compose --> RedisCache
        Compose --> Nginx
        Nginx --> Gateway
        Gateway --> PostgresDB
        Gateway --> RedisCache
    end
    
    subgraph "Kubernetes Cluster"
        Helm["Helm Chart Deployment<br/>`charts/mcp-stack`"]
        HPA["Horizontal Pod Autoscaler<br/>CPU Target: 90%"]
        Ingress["Ingress Controller<br/>TLS termination"]
        
        Pods["Gateway Pods (2-10+)<br/>`mcpContextForge.image`"]
        ExternalDB["External PostgreSQL<br/>Managed Service"]
        ExternalRedis["External Redis<br/>Managed Service"]
        
        Helm --> HPA
        Helm --> Ingress
        Helm --> Pods
        HPA -. scales .-> Pods
        Ingress --> Pods
        Pods --> ExternalDB
        Pods --> ExternalRedis
    end
```

**Sources:** [README.md:21-30](), [charts/mcp-stack/README.md:1-11](), [docker-compose.yml:64-113](), [charts/mcp-stack/values.yaml:71-85]()

---

## PyPI Installation

The simplest way to deploy ContextForge is by installing it directly in a Python environment via PyPI, ideal for local development or proof-of-concept testing without containerization.

### Quick Start

```bash
pip install mcp-contextforge-gateway
# Optionally include PostgreSQL support
pip install mcp-contextforge-gateway[postgres]
```

**Key Configuration:**

- `DATABASE_URL`: Defaults to `sqlite:///./mcp.db` for local file-based DB storage [mcpgateway/config.py:11-31]()
- `PORT`: Defaults to `4444` [mcpgateway/config.py:11-31]()
- `HOST`: Defaults to `127.0.0.1` [mcpgateway/config.py:11-31]()

This approach uses SQLite by default, suitable for single-user or lightweight usage scenarios.

**Sources:** [README.md:38-44](), [mcpgateway/config.py:11-31]()

---

## Container-Based Deployment

ContextForge provides container images, simplifying deployments on Docker or Podman with consistent dependencies and environment configuration.

### Docker/Podman Quick Start

Run the latest official ContextForge container with environment variables set for network binding and admin account provisioning:

```bash
docker run -d --name mcpgateway \
  -p 4444:4444 \
  -e HOST=0.0.0.0 \
  -e JWT_SECRET_KEY=generate-a-secure-key-here \
  -e PLATFORM_ADMIN_EMAIL=admin@example.com \
  -e PLATFORM_ADMIN_PASSWORD=changeme \
  ghcr.io/ibm/mcp-context-forge:1.0.0-RC-2
```

### Airgapped Deployments

For restricted environments without Internet access, `Containerfile.lite` can be used to build fully self-contained images with frontend assets baked in, including Tailwind CSS and HTMX. Enable airgapped UI mode with `MCPGATEWAY_UI_AIRGAPPED=true`.

**Sources:** [docs/docs/deployment/container.md:7-26](), [Containerfile.lite:1-150]()

---

## Docker Compose Stack

For development, testing, or small-scale staging deployments, the Docker Compose stack orchestrates ContextForge alongside PostgreSQL, Redis, and Nginx.

### Service Stack Architecture

```mermaid
graph LR
    User["User/Client"] --> Nginx["Nginx (Port 8080)<br/>`mcpgateway/nginx-cache`"]
    Nginx --> Gateway["ContextForge Gateway (Port 4444)<br/>`HTTP_SERVER=gunicorn`"]
    Gateway --> DB["PostgreSQL<br/>Image: `postgres:16-alpine`"]
    Gateway --> Cache["Redis<br/>Image: `redis:7-alpine`"]
```

Key points:

- Nginx serves as a caching reverse proxy in front of the gateway.
- PostgreSQL provides persistent relational storage.
- Redis manages sessions and caching for distributed state.
- Compose utilizes health-check dependencies to ensure services come online in a proper sequence, avoiding startup race conditions.

**Sources:** [docker-compose.yml:71-113](), [docs/docs/deployment/compose.md:1-6]()

---

## Kubernetes & Helm Deployment

For production-grade environments requiring high availability, horizontal scaling, and managed infrastructure integration, ContextForge can be deployed using Helm charts.

### Helm Chart Configuration

The `charts/mcp-stack` Helm chart encapsulates the deployment of ContextForge alongside PostgreSQL, Redis, monitoring tools, and optional companion services.

| Configuration Parameter | Default / Notes |
|:------------------------|:--------------------------------------------------------------|
| `mcpContextForge.replicaCount` | 2 (minimum replicas for HA and scaling) |
| `mcpContextForge.hpa.enabled` | true (enables Horizontal Pod Autoscaler) |
| `mcpContextForge.hpa.targetCPUUtilizationPercentage` | 90% (scale out pods when CPU exceeds 90% of requested limit) |
| `mcpContextForge.containerPort` | 4444 (internal container port the gateway listens on) |
| `mcpContextForge.ingress.enabled` | true (enable ingress resource with TLS by default) |

### Health Checks & Probes

- Readiness probe targets `/ready`, ensuring pods only receive traffic once fully ready.
- Liveness probe targets `/health` to restart unhealthy pods.
- Startup probe can optionally delay initial readiness to accommodate heavy initializations like migrations.

This ensures Kubernetes traffic routing is robust and minimizes service disruption.

**Sources:** [charts/mcp-stack/values.yaml:71-145](), [charts/mcp-stack/README.md:1-11]()

---

## Configuration Management

ContextForge uses Pydantic-based settings models for its configuration, supporting environment variables, `.env` files, and built-in validation.

### Configuration Load Priority

1. Environment variables (highest priority)
2. `.env` file values
3. Default values defined in Pydantic models within `mcpgateway/config.py`

This arrangement allows secure and flexible configuration across environments and simplifies deployment scripting.

### Critical Security Settings

Before deploying to production, ensure the following secrets are set securely (do not use defaults):

| Variable | Purpose | Default (Must Change) |
|:---------|:--------------------------------------------|:------------------------------------------|
| `JWT_SECRET_KEY` | Key for signing JWT access tokens | `__REPLACE_ME__run_init-secrets_before_starting` [mcpgateway/config.py:157-204](), [.env.example:49]() |
| `AUTH_ENCRYPTION_SECRET` | Encryption for stored credentials | `__REPLACE_ME__run_init-secrets_before_starting` [mcpgateway/config.py:157-204](), [.env.example:53]() |
| `PLATFORM_ADMIN_PASSWORD` | Initial admin user's password | `__REPLACE_ME__run_init-secrets_before_starting` [mcpgateway/config.py:157-204](), [.env.example:123]() |

Failing to change these poses critical security risks.

**Sources:** [mcpgateway/config.py:157-204](), [docs/docs/manage/configuration.md:7-50](), [.env.example:12-33,49,53,123]()

---

## Database Bootstrap & Migrations

ContextForge automatically bootstraps its database schema and applies migrations at startup.

### Bootstrapping Steps

- The `bootstrap_db.py` script initializes the initial platform admin user along with the database schema.
- Alembic manages migration scripts and schema evolution over releases.
- Migrations run automatically when `DATABASE_URL` is specified, minimizing manual DB admin work.

### Advisory Locking

For deployments with multiple pods (e.g., Kubernetes), advisory locking prevents race conditions by allowing only one pod to execute migrations at a time.

This mechanism guarantees safe, consistent, and atomic schema updates across distributed deployments.

**Sources:** [docs/docs/manage/configuration.md:50-60](), [docker-compose.yml:117-151]()

---

## Performance Tuning & Scaling

To achieve production performance and scalability, several tuning options are available:

- **HTTP Server Choice:**
  - `gunicorn` (Python-based) offers low memory footprint, suitable for constrained environments.
  - `granian` (Rust-based) provides native connection backpressure, higher memory, and improved resilience under load.
- **Worker Configuration:**
  - Set `GUNICORN_WORKERS` to calibrate the number of workers per CPU core for concurrency.
- **Caching:**
  - Use Redis for session storage and completion caching in multi-pod or multi-instance deployments to share state efficiently.
- **Connection Pooling & Resource Limits:**
  - Configure PostgreSQL connection pools and Kubernetes resource requests/limits to prevent node exhaustion.

These parameters can be set via environment variables or Helm values depending on the deployment model.

**Sources:** [docker-compose.yml:138-151](), [charts/mcp-stack/values.yaml:140-145]()

---

# Bridging Natural Language Space to Code Entity Space

Below diagrams illustrate how key deployment components correspond to codebase artifacts, facilitating discoverability and troubleshooting.

### Diagram 1: Deployment Components to Code Entities

```mermaid
graph TD
    NginxProxy["Nginx Proxy (infra/nginx/Dockerfile)"]
    DockerCompose["docker-compose.yml (services: nginx, gateway, postgres, redis)"]
    KubernetesHelm["Helm chart (charts/mcp-stack)"]
    GatewayApp["ContextForge Gateway (mcpgateway/__init__.py)"]
    HTTPServer["HTTP Server (gunicorn.config.py, granian binary)"]
    ConfigModule["Config (mcpgateway/config.py)"]
    MigrationScript["DB Bootstrap & Migrations (scripts/bootstrap_db.py)"]
    AlembicMigrations["Alembic migration files (alembic/versions/*.py)"]

    DockerCompose --> NginxProxy
    DockerCompose --> GatewayApp
    DockerCompose --> PostgresDB["PostgreSQL (official image)"]
    DockerCompose --> RedisCache["Redis (official image)"]
    KubernetesHelm --> GatewayApp
    KubernetesHelm --> HTTPServer
    KubernetesHelm --> PostgresDB
    KubernetesHelm --> RedisCache
    GatewayApp --> ConfigModule
    GatewayApp --> MigrationScript
    MigrationScript --> AlembicMigrations
```
**Sources:** [docker-compose.yml:64-151](), [charts/mcp-stack/values.yaml:71-145](), [mcpgateway/config.py:11-31](), [scripts/bootstrap_db.py:1-40]()

### Diagram 2: Environment Variables and Configuration Sources

```mermaid
graph LR
    EnvVars["Environment Variables"] --> Config["Pydantic Settings Classes\n(mcpgateway/config.py)"]
    DotEnv[".env / .env.* Files"] --> Config
    Config --> Runtime["Runtime Configuration & Validation"]
    Runtime --> Gateway["ContextForge Gateway Service (mcpgateway/__init__.py)"]
```
**Sources:** [mcpgateway/config.py:11-190](), [.env.example:1-50]()

These diagrams contextualize how deployment components assemble and configure the gateway application across various operating environments.

---

For an in-depth dive on each deployment mode, configuration options, and administration best practices, please visit the respective child pages:

- [Configuration Management](#5.1)
- [Local Development Deployment](#5.2)
- [Docker Compose Deployment](#5.3)
- [Kubernetes & Helm Deployment](#5.4)
- [Database Bootstrap & Migrations](#5.5)
- [Performance Tuning & Scaling](#5.6)
- [Production Security Checklist](#5.7)

---

**Sources:**
- [README.md:21-30]()
- [charts/mcp-stack/README.md:1-11]()
- [docker-compose.yml:64-151]()
- [charts/mcp-stack/values.yaml:71-145]()
- [mcpgateway/config.py:11-31,157-204]()
- [docs/docs/manage/configuration.md:7-60]()
- [Containerfile.lite:1-150]()
- [docs/docs/deployment/container.md:7-26]()

---

# Page: Configuration Management

# Configuration Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [charts/mcp-stack/values.yaml](charts/mcp-stack/values.yaml)
- [docs/docs/manage/configuration.md](docs/docs/manage/configuration.md)
- [mcpgateway/config.py](mcpgateway/config.py)
- [tests/unit/mcpgateway/test_config.py](tests/unit/mcpgateway/test_config.py)

</details>



## Purpose and Scope

This page details the configuration management subsystem of ContextForge. It covers environment variables, `.env` file structuring, the Pydantic-based `Settings` model implemented in `mcpgateway/config.py`, normalization routines, and fail-fast startup validation mechanisms that enforce security constraints before the application accepts traffic.

Sources: [mcpgateway/config.py:6-47](), [docs/docs/manage/configuration.md:1-5]()

---

## Configuration Architecture Overview

ContextForge uses a layered configuration system built on Pydantic's `BaseSettings`. Configuration values are resolved from the environment, `.env` files, and hardcoded defaults, then normalized and validated via `@field_validator` and `@model_validator` decorators before being exposed through a cached singleton accessor (`get_settings()`).

Title: Configuration Resolution Flow and Code Entity Mapping
```mermaid
graph TB
    subgraph Natural_Language_Space["Natural Language Space"]
        EnvVar["Environment Variables"]
        DotEnv["DotEnv File (.env)"]
        Defaults["Field Defaults"]
    end

    subgraph Code_Entity_Space["Code Entity Space"]
        Normalize["_normalize_env_list_vars() <br/> mcpgateway/config.py"]
        SettingsModel["class Settings(BaseSettings) <br/> mcpgateway/config.py"]
        Validators["@field_validator & @model_validator <br/> mcpgateway/config.py"]
        Cache["@lru_cache() <br/> get_settings()"]
        App["FastAPI main.py"]
    end

    EnvVar --> SettingsModel
    DotEnv --> SettingsModel
    Defaults --> SettingsModel
    SettingsModel --> Normalize
    Normalize --> Validators
    Validators --> Cache
    Cache --> App
```

Sources: [mcpgateway/config.py:80-132](), [mcpgateway/config.py:178-190](), [tests/unit/mcpgateway/test_config.py:25-50]()

---

## Environment Variables and .env File Structure

ContextForge defines runtime parameters through environment variables that map directly to `Settings` fields. The `.env.example` file provides a baseline template for local development and container deployments.

### Required Secrets

Certain security-critical variables have no insecure defaults and will trigger fail-fast validation errors if left unset or set to known-weak placeholders (`__REPLACE_ME__`, `changeme`).

| Variable | Description | Validation Rule |
|----------|-------------|-----------------|
| `JWT_SECRET_KEY` | Secret key for signing JWT tokens | Required in all environments; minimum length and entropy checks apply. |
| `AUTH_ENCRYPTION_SECRET` | Passphrase for encrypting stored credentials | Required in all environments; minimum length and entropy checks apply. |
| `BASIC_AUTH_PASSWORD` | Password for admin UI Basic Auth | Rejected if set to default placeholder when Basic Auth is enabled. |
| `PLATFORM_ADMIN_PASSWORD` | Password for bootstrap admin user | Rejected if set to default placeholder when email auth is enabled. |

### Normalization of List Variables

Complex configuration properties that accept lists or arrays can be provided as comma-separated strings or JSON arrays. The `_normalize_env_list_vars()` function automatically parses and normalizes these variables in `os.environ` during module import.

```python
def _normalize_env_list_vars() -> None:
    # Converts CSV values to valid JSON arrays for Pydantic parsing
    ...
```

Sources: [.env.example:1-50](), [mcpgateway/config.py:91-132](), [docs/docs/manage/configuration.md:7-35]()

---

## Pydantic Settings Model (`Settings`)

The core configuration logic is encapsulated in the `Settings` class, which inherits from `pydantic_settings.BaseSettings`. It manages type casting, default fallback, and property derivation.

### Key Class Properties & Methods

- `Settings.api_key`: Dynamically constructs the Basic Auth header value combining `basic_auth_user` and `basic_auth_password`.
- `Settings.database_settings`: Formats connection arguments for SQLAlchemy engine instantiation based on `database_url`.
- `Settings.redis_settings`: Resolves connection parameters for Redis caching backends.

Title: Settings Model Validation Pipeline
```mermaid
graph LR
    subgraph Code_Entity_Space["Code Entity Space"]
        Input["Raw os.environ / .env"] --> PydanticBase["BaseSettings parsing"]
        PydanticBase --> FieldValidators["@field_validator: validate_transport()"]
        FieldValidators --> ModelValidators["@model_validator: validate_asymmetric_jwt_key_files()"]
        ModelValidators --> Instance["Instantiated Settings Object"]
    end
```

Sources: [mcpgateway/config.py:178-300](), [tests/unit/mcpgateway/test_config.py:31-100]()

---

## Fail-Fast Validation and Secure Defaults

ContextForge enforces a fail-fast startup philosophy. If an authentication mechanism or security control is enabled, the gateway evaluates the cryptographic strength of the configured secrets.

### Validation Rules and Security Checks

1. **Secret Entropy and Length**: Utilities such as `calculate_entropy()` inspect secret strings against defined thresholds (`_MIN_ENTROPY`, `_MIN_SECRET_LENGTH`) and canonical weak values (`_CANONICAL_WEAK_VALUES`).
2. **Startup Termination**: If `JWT_SECRET_KEY` or `AUTH_ENCRYPTION_SECRET` fail validation, `Settings` initialization raises a `ValidationError` or `SecurityConfigurationError`, halting application startup immediately.
3. **Secure-by-Default Flags**: Properties like `REQUIRE_JTI`, `REQUIRE_TOKEN_EXPIRATION`, and `REQUIRE_STRONG_SECRETS` default to `true` in production profiles to enforce strict token revocation and signature verification.

Sources: [mcpgateway/config.py:68-71](), [docs/docs/manage/configuration.md:7-48]()

---

## Accessing Configuration in the Application

To avoid redundant environment parsing and file reads, configuration is accessed via a cached singleton provider function, `get_settings()`, decorated with `functools.lru_cache`.

```python
from mcpgateway.config import get_settings

settings = get_settings()
print(settings.app_name)
print(settings.database_url)
```

Sources: [mcpgateway/config.py:420-440]()

---

## Integration with Deployment Systems

In containerized and Kubernetes environments, configuration values are injected via Kubernetes `ConfigMaps` and `Secrets` generated from Helm charts (`charts/mcp-stack/values.yaml`).

Title: Deployment Configuration Mapping
```mermaid
graph TB
    subgraph Natural_Language_Space["Natural Language Space"]
        HelmValues["Helm values.yaml"]
        K8sSecret["Kubernetes Secret / ConfigMap"]
    end

    subgraph Code_Entity_Space["Code Entity Space"]
        DbUrl["Settings.database_url"]
        RedisUrl["Settings.redis_url"]
        AppName["Settings.app_name"]
    end

    HelmValues --> K8sSecret
    K8sSecret --> DbUrl
    K8sSecret --> RedisUrl
    K8sSecret --> AppName
```

Sources: [charts/mcp-stack/values.yaml:1-60](), [charts/mcp-stack/values.yaml:100-180]()

---

# Page: Local Development Deployment

# Local Development Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Makefile](Makefile)
- [docs/docs/development/developer-onboarding.md](docs/docs/development/developer-onboarding.md)
- [docs/docs/manage/oauth-resource-configuration.md](docs/docs/manage/oauth-resource-configuration.md)
- [mcpgateway/middleware/request_logging_middleware.py](mcpgateway/middleware/request_logging_middleware.py)
- [mcpgateway/scripts/migrate_enc_secret.py](mcpgateway/scripts/migrate_enc_secret.py)
- [mcpgateway/translate_header_utils.py](mcpgateway/translate_header_utils.py)
- [mcpgateway/utils/url_auth.py](mcpgateway/utils/url_auth.py)
- [tests/scripts/test_init_secrets.py](tests/scripts/test_init_secrets.py)
- [tests/test_config_security.py](tests/test_config_security.py)
- [tests/unit/mcpgateway/scripts/test_migrate_enc_secret.py](tests/unit/mcpgateway/scripts/test_migrate_enc_secret.py)

</details>



This document provides a technical guide for running ContextForge locally on a development machine. This deployment profile typically uses **SQLite** for zero-external-dependency storage and **in-memory caching**, allowing for rapid iteration and testing of MCP features.

---

## Purpose & Scope

This guide covers the manual and semi-automated steps to launch ContextForge in a local environment. It details the interaction between the configuration layer, the database initialization logic, and the local server process.

**Key characteristics of local deployment:**
- **Database:** SQLite (file-based) via SQLAlchemy.
- **Caching:** Local in-memory dictionary or basic Redis (optional).
- **Server:** `uvicorn` (direct) or `gunicorn` (via shell scripts).
- **Auth:** Basic Auth for Admin UI and JWT for API.

**Sources:** [README.md:21-31](), [mcpgateway/config.py:15-17]()

---

## Prerequisites

| Requirement | Version | Purpose |
|-------------|---------|---------|
| Python      | ≥ 3.12  | Primary runtime [pyproject.toml:64]() |
| uv          | Latest  | Recommended package manager for speed [pyproject.toml:14-16]() |
| SQLite3     | Standard| Default database backend [mcpgateway/utils/db_isready.py:44]() |

**Sources:** [pyproject.toml:64](), [pyproject.toml:14-16](), [mcpgateway/utils/db_isready.py:44]()

---

## Configuration & Environment Loading

ContextForge leverages `pydantic-settings` to manage configuration. For local development, settings load in this priority:
1. Operating system environment variables.
2. `.env` file in the working directory.
3. Defaults defined in the `mcpgateway/config.py` settings class.

### Local Development Defaults

The `.env.example` file contains local development friendly overrides to enable a working setup immediately.

| Variable               | Local Default           | Code Default          |
|-----------------------|------------------------|-----------------------|
| `HOST`                | `0.0.0.0`              | `127.0.0.1`           |
| `DATABASE_URL`        | `sqlite:///./mcp.db`   | `sqlite:///./mcp.db`  |
| `MCPGATEWAY_UI_ENABLED` | `true`                | `false`               |
| `SSRF_ALLOW_LOCALHOST` | `true`                 | `false`               |

### Configuration Data Flow

The following diagram illustrates how configuration values flow from environment and files into the runtime settings object, including normalization of environment variables before application startup.

```mermaid
graph TD
    subgraph "CONFIGURATION SPACE"
        ENV[".env File"]
        SYS_ENV["System Env Vars"]
        DEFAULTS["Settings Defaults<br/>(mcpgateway/config.py)"]
    end

    subgraph "CODE ENTITY SPACE"
        SETTINGS["Settings Object<br/>(pydantic_settings.BaseSettings)"]
        NORMALIZE["_normalize_env_list_vars()<br/>(mcpgateway/config.py)"]
    end

    SYS_ENV --> SETTINGS
    ENV --> SETTINGS
    DEFAULTS --> SETTINGS
    SETTINGS --> NORMALIZE
    NORMALIZE --> APP["FastAPI App Instance<br/>(mcpgateway/main.py)"]
```

**Sources:** [mcpgateway/config.py:15-115](), [.env.example:120-133](), [docs/docs/manage/configuration.md:40-48]()

---

## Database Initialization (SQLite)

ContextForge defaults to an embedded SQLite database file `mcp.db` for local development. The database initialization and migrations use standard SQLAlchemy async engine creation combined with Alembic migration tooling, encapsulated in `bootstrap_db.py`.

### Bootstrap Sequence

1. **Engine Creation:** The async SQLAlchemy engine is created with the configured SQLite connection string.
2. **Apply Migrations:** Alembic migrations create the entire schema (30+ tables as of current version).
3. **Bootstrap Admin User:** If `PLATFORM_ADMIN_EMAIL` is configured, a platform admin user is inserted at bootstrap.

```mermaid
sequenceDiagram
    participant CLI as "mcpgateway CLI"
    participant DB as "database.py"
    participant BSTRAP as "bootstrap_db.py"
    participant SQLITE as "mcp.db File"

    CLI->>DB: "get_engine()" with SQLite URL
    DB->>SQLITE: "Create database file if missing"
    CLI->>BSTRAP: "run_migrations()"
    BSTRAP->>SQLITE: "Apply Alembic migrations"
    CLI->>BSTRAP: "bootstrap_platform_admin()"
    BSTRAP->>SQLITE: "Insert admin user entry"
```

**Sources:** [mcpgateway/config.py:15-17](), [smoketest.py:50-58]()

---

## Caching Configuration for Local Development

By default, ContextForge uses an **in-memory cache** instance for local development to avoid external dependencies:

- The cache is a simple internal dictionary cache implementation.
- No Redis server or other external cache backends are required.
- Enables fast cache invalidation and debugging without network overhead.
- Can be overridden with Redis configuration to simulate distributed caching, but Redis is optional locally.

This caching setup supports session data, completions caching, and administrative statistics caching strategies by default in local dev mode.

**Sources:** [mcpgateway/config.py:100-105]()

---

## Running the Local Server

Two common methods are used to launch the ContextForge server locally: via the CLI with direct `uvicorn` invocation, or with `gunicorn` for simulating production environment.

### 1. CLI Launch (Development Mode)

The `mcpgateway` CLI entrypoint wraps `uvicorn.run` directly.

```bash
# Basic local start:
mcpgateway --host 127.0.0.1 --port 4444

# Enable Admin UI explicitly:
MCPGATEWAY_UI_ENABLED=true mcpgateway
```

This method supports fast startup and is ideal for iterative development.

### 2. Gunicorn Launch (Production Simulation)

The `run-gunicorn.sh` shell script manages:

- Environment activation of `.venv` if it exists.
- Lock file at `/tmp/mcpgateway-gunicorn.lock` to avoid duplicate instances.
- Worker count calculation based on CPU count (`2 * CPU + 1`).
- Startup parameter passing for binding IP/port.
- Graceful retries with forced start mode via environment flag.

Key parts:

```bash
# Calculate workers from CPU cores
CPU_COUNT=$(nproc)
WORKERS=$(( CPU_COUNT * 2 + 1 ))

# Lock file check to prevent multiple instances
LOCK_FILE="/tmp/mcpgateway-gunicorn.lock"
if [ -f "$LOCK_FILE" ] && ! [ "$FORCE_START" == "true" ]; then
  echo "Already running, remove lock or set FORCE_START=true"
  exit 1
fi

# Activate virtual environment if present
if [ -f .venv/bin/activate ]; then
  source .venv/bin/activate
fi

# Run with Gunicorn and calculated workers
gunicorn -w $WORKERS -b 0.0.0.0:4444 mcpgateway.main:app
```

This script helps simulate a multi-worker production-like environment locally.

**Sources:** [mcpgateway/cli.py:45-90](), [run-gunicorn.sh:10-45](), [run-gunicorn.sh:75-150]()

---

## Verifying Local Deployment (Smoke Testing)

The repository provides `smoketest.py` as a local integration test utility. Workflow:

- Ensures required venv and dependencies.
- Starts the gateway and a local test server (time server).
- Verifies health (`/health`, `/ready` endpoints).
- Registers the local test server as a federated MCP gateway.
- Invokes tools on the federated gateway to verify path and proxying.

This script can be used to validate the end-to-end local setup.

**Sources:** [smoketest.py:1-23](), [smoketest.py:50-75]()

---

## Troubleshooting Local Development

| Issue                    | Cause                                    | Resolution                                                                        |
|--------------------------|------------------------------------------|----------------------------------------------------------------------------------|
| `Address already in use` | Another running instance                  | Kill existing process using `/tmp/mcpgateway-gunicorn.lock` or set `FORCE_START=true` |
| `ModuleNotFoundError`    | Venv is inactive or missing dependencies | Source `.venv/bin/activate` or run `make venv && make install-dev`               |
| SSRF Blocked             | SSRF config disallows localhost access   | Set `SSRF_ALLOW_LOCALHOST=true` in `.env` for local dev                          |
| `401 Unauthorized`       | Missing or expired JWT token              | Generate token with `mcpgateway.utils.create_jwt_token` utility                  |

**Sources:** [run-gunicorn.sh:75-106](), [.env.example:125-135](), [charts/mcp-stack/values.yaml:95-105]()

---

## Summary Diagram: Natural Language to Code Entities

This diagram bridges local development concepts with corresponding code files and classes, illustrating key components for local deployment setup.

```mermaid
graph TD
    NL_DB["SQLite Database (mcp.db)"]
    NL_CACHE["In-memory Caching"]
    NL_SERVER["Local Dev Server (uvicorn/gunicorn)"]
    NL_CONFIG["Configuration Loading (.env, env vars)"]

    CE_CONFIG["Settings Class (mcpgateway/config.py)"]
    CE_BOOTSTRAP["Database Bootstrap (bootstrap_db.py)"]
    CE_CLI["CLI Entry Point (mcpgateway/cli.py)"]
    CE_RUN_SCRIPT["Gunicorn Run Script (run-gunicorn.sh)"]
    CE_CACHE["InMemCache / Redis Cache (mcpgateway/cache.py)"]

    NL_DB --> CE_BOOTSTRAP
    NL_CACHE --> CE_CACHE
    NL_SERVER --> CE_CLI
    NL_SERVER --> CE_RUN_SCRIPT
    NL_CONFIG --> CE_CONFIG

    CE_CONFIG --> CE_BOOTSTRAP
    CE_CONFIG --> CE_CLI
    CE_CONFIG --> CE_CACHE
```

**Sources:** [mcpgateway/config.py](), [mcpgateway/cli.py](), [run-gunicorn.sh](), [mcpgateway/cache.py]()

---

## Detailed Diagram: Configuration to Application Runtime

This diagram illustrates the environmental configuration sources, normalization process, and the subsequent creation of the FastAPI app instance.

```mermaid
flowchart TD
    ENV_FILES[".env File"]
    OS_ENV["OS Environment Variables"]
    SRC_DEFAULTS["Default Settings in mcpgateway/config.py"]

    SETTINGS["Settings Instance<br/>pydantic_settings.BaseSettings"]
    NORMALIZE["_normalize_env_list_vars()"]
    APP["FastAPI app Instance<br/>mcpgateway/main.py:app"]

    ENV_FILES --> SETTINGS
    OS_ENV --> SETTINGS
    SRC_DEFAULTS --> SETTINGS

    SETTINGS --> NORMALIZE
    NORMALIZE --> APP
```

**Sources:** [mcpgateway/config.py](), [mcpgateway/main.py]()

---

## Additional Notes

- Local development mode is optimized for simplicity, emphasizing minimal external infrastructure.
- SQLite and in-memory caching facilitate fast iteration but are not recommended for production.
- Local dev also enables debug logging, and Admin UI by default.
- Production-like environments use PostgreSQL and Redis, covered in other deployment guides.

**Sources:** [mcpgateway/config.py:15-215](), [README.md:21-31](), [smoketest.py:50-80](), [run-gunicorn.sh:1-160]()

---

# Page: Docker Compose Deployment

# Docker Compose Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Containerfile](Containerfile)
- [docker-compose.sso.yml](docker-compose.sso.yml)
- [docker-compose.yml](docker-compose.yml)
- [docker-entrypoint.sh](docker-entrypoint.sh)
- [infra/keycloak/realm-export.json](infra/keycloak/realm-export.json)
- [infra/nginx/Dockerfile](infra/nginx/Dockerfile)
- [tests/live_gateway/mcp/test_token_exchange_credential_isolation.py](tests/live_gateway/mcp/test_token_exchange_credential_isolation.py)
- [tests/live_gateway/sso/test_sso_seed_audience_e2e.py](tests/live_gateway/sso/test_sso_seed_audience_e2e.py)
- [tests/unit/test_docker_entrypoint.py](tests/unit/test_docker_entrypoint.py)
- [tests/unit/test_sso_web_ui_client_seed.py](tests/unit/test_sso_web_ui_client_seed.py)

</details>



This page documents the Docker Compose deployment configuration for ContextForge, providing a detailed explanation of the `docker-compose.yml` structure, defining key services (`nginx`, `gateway`, `postgres`, `redis`, `pgbouncer`), container build pipelines (`Containerfile`), entrypoint execution (`docker-entrypoint.sh`), SSO overlay variants (`docker-compose.sso.yml`), networking configuration, and volume management.

---

## 1. Overview & Service Topology

The Docker Compose stack delivers a full production-capable ContextForge deployment optimized for high concurrency, caching, and secure networking. 

### Service Dependency Graph

```mermaid
graph TB
    nginx["nginx<br/>(Reverse Proxy)<br/>Port 8080/8443"]
    gateway["gateway<br/>(ContextForge)<br/>Port 4444<br/>Replicas: optional"]
    pgbouncer["pgbouncer<br/>(Connection Pooler)<br/>Port 6432"]
    postgres["postgres<br/>(PostgreSQL 16)<br/>Port 5432"]
    redis["redis<br/>(Cache)<br/>Port 6379"]
    
    nginx -->|"HTTP requests"| gateway
    gateway -->|"SQL queries"| pgbouncer
    gateway -->|"Cache operations"| redis
    pgbouncer -->|"Pooled connections"| postgres
    
    gateway -.->|"Health check dependency"| postgres
    gateway -.->|"Health check dependency"| redis
```

Sources: [docker-compose.yml:62-679](), [docker-compose.yml:81-83]()

### Network Topology

The deployment uses a single user-defined Docker bridge network named `mcpnet` [docker-compose.yml:46-48](). This isolates internal traffic and provides DNS service discovery for containers.

Sources: [docker-compose.yml:45-47](), [docker-compose.yml:131]()

---

## 2. Container Build & Initialization Architecture

The ContextForge container image is constructed using an OCI-compliant multi-stage `Containerfile` based on Red Hat Universal Base Image (UBI 10) [Containerfile:1-51]().

### Container Startup & Plugin Installation Pipeline

This diagram bridges the natural language concept of container startup to specific code entities, including `Containerfile`, `docker-entrypoint.sh`, and internal helper functions.

```mermaid
graph TB
    subgraph "Build Space"
        cf["Containerfile<br/>(ubi10-minimal)"] --> nb["node-builder<br/>(Tailwind/Vite)"]
        nb --> bld["builder stage<br/>(DNF + Python 3.12)"]
    end

    subgraph "Runtime Space"
        entry["docker-entrypoint.sh<br/>(Entrypoint Script)"] --> ipr["install_plugin_requirements()<br/>(docker-entrypoint.sh:32-89)"]
        ipr --> val["Canonical Path Check<br/>APP_ROOT validation"]
        val --> pip["pip install --no-cache-dir<br/>(.venv/bin/pip)"]
        pip --> bsc["build_server_command()<br/>(docker-entrypoint.sh:27-30)"]
        bsc --> exec["exec run-gunicorn.sh<br/>(Gunicorn + Uvicorn)"]
    end

    bld --> entry
```

The entrypoint script `docker-entrypoint.sh` executes path verification (`readlink -f`) to prevent env-controlled path injection (`PLUGIN_REQUIREMENTS_TXT_PATH`) before attempting package installations with retries [docker-entrypoint.sh:32-89]().

Sources: [Containerfile:1-163](), [docker-entrypoint.sh:1-98](), [tests/unit/test_docker_entrypoint.py:33-51]()

---

## 3. Core Services

### Gateway Service (ContextForge)
The `gateway` service runs the main FastAPI application [docker-compose.yml:122-152](). It supports multi-stage worker execution using Gunicorn and Uvicorn.
- **Base Image:** Built via `Containerfile` [docker-compose.yml:126-128]().
- **Environment Integration:** Configured via `APP_DOMAIN`, `TRANSPORT_TYPE=streamablehttp`, and connection strings [docker-compose.yml:140-146]().

### Nginx Caching Proxy
The `nginx` service [docker-compose.yml:73-118]() is built from `infra/nginx/Dockerfile` [infra/nginx/Dockerfile:1-44]() using `ubi-minimal`. It provisions cache directories (`/var/cache/nginx/static`, `/api`, `/schema`) and executes health checks against `/health` [infra/nginx/Dockerfile:17-41]().

### PostgreSQL and PgBouncer
Provides persistent storage using PostgreSQL 16 fronted by `pgbouncer` operating in transaction pooling mode to manage high concurrent gateway requests.

### Redis Cache
Acts as the central backend for auth token caching, session registry, and multi-gateway federation state [docker-compose.yml:353-387]().

Sources: [docker-compose.yml:71-387](), [infra/nginx/Dockerfile:1-44]()

---

## 4. SSO & OAuth Stack Variant (`docker-compose.sso.yml`)

When deploying with `--profile sso`, Docker Compose overlays `docker-compose.sso.yml` to spin up Keycloak alongside ContextForge [docker-compose.sso.yml:1-41]().

### SSO Identity Provider & Gateway Integration

This diagram maps the natural language SSO deployment architecture to code repositories, configuration files, and API endpoints.

```mermaid
graph TB
    subgraph "Compose Overlay Space"
        sso_compose["docker-compose.sso.yml<br/>(Profile: sso)"] --> kc["keycloak service<br/>(Service Healthy)"]
    end

    subgraph "Identity Provider Config Space"
        kc --> realm["infra/keycloak/realm-export.json<br/>(Realm: mcp-gateway)"]
        realm --> client["client: contextforge-web-ui<br/>(PKCE S256 Required)"]
        client --> mapper["oidc-audience-mapper<br/>(Audience: mcp-gateway-api)"]
    end

    subgraph "Gateway Environment Space"
        sso_compose --> envs["SSO_ENABLED=true<br/>SSO_KEYCLOAK_ENABLED=true<br/>SSO_KEYCLOAK_CLIENT_ID=mcp-gateway"]
        envs --> cb["/auth/sso/callback/keycloak<br/>(Redirect URI Binding)"]
    end
```

The Keycloak client `contextforge-web-ui` is configured with PKCE S256 enforcement, exact redirect URIs, and audience mappers validated by unit tests [tests/unit/test_sso_web_ui_client_seed.py:38-59](), `tests/live_gateway/sso/test_sso_seed_audience_e2e.py:75-92](), and realm exports [infra/keycloak/realm-export.json:46-205]().

Sources: [docker-compose.sso.yml:1-41](), [infra/keycloak/realm-export.json:1-229](), [tests/unit/test_sso_web_ui_client_seed.py:1-74](), [tests/live_gateway/sso/test_sso_seed_audience_e2e.py:1-91]()

---

## 5. Volumes and Persistence

ContextForge utilizes named Docker volumes to guarantee persistence across container lifecycles [docker-compose.yml:50-64]():

| Volume Name | Target Service | Purpose |
| :--- | :--- | :--- |
| `pgdata` | `postgres` | PostgreSQL persistent data storage [docker-compose.yml:51]() |
| `nginx_cache` | `nginx` | HTTP reverse proxy caching layers [docker-compose.yml:55]() |
| `keycloakdata` | `keycloak` | Keycloak realm state and credentials [docker-compose.yml:62]() |
| `web_ui_redis_data` | `web_ui_redis` | Session storage for web UI components [docker-compose.yml:63]() |

Sources: [docker-compose.yml:49-64]()

---

## Summary
The Docker Compose deployment configuration for ContextForge delivers a fully scalable stack incorporating reverse proxies, database connection poolers, Redis caching layers, and profile-based SSO integrations backed by robust container build pipelines and entrypoint script defenses.

Sources: [docker-compose.yml:1-679](), [Containerfile:1-163](), [docker-entrypoint.sh:1-98]()

---

# Page: Kubernetes & Helm Deployment

# Kubernetes & Helm Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [charts/mcp-stack/README.md](charts/mcp-stack/README.md)
- [charts/mcp-stack/values.schema.json](charts/mcp-stack/values.schema.json)
- [charts/mcp-stack/values.yaml](charts/mcp-stack/values.yaml)
- [docs/docs/best-practices/input-validation.md](docs/docs/best-practices/input-validation.md)
- [docs/docs/manage/configuration.md](docs/docs/manage/configuration.md)
- [docs/docs/manage/rbac.md](docs/docs/manage/rbac.md)
- [mcpgateway/config.py](mcpgateway/config.py)

</details>



This page documents the production Kubernetes deployment of ContextForge using the `mcp-stack` Helm chart. It covers chart structure, `values.yaml` and `values.schema.json` configuration, horizontal pod autoscaling (HPA), ingress setup, database migrations, network policies, and production security patterns.

---

## 1. Overview & Chart Structure

ContextForge provides a production-ready Helm chart located at `charts/mcp-stack/` [charts/README.md:1-3](). It facilitates the deployment of the gateway along with its required stateful dependencies, database migration controllers, and optional management tools:

- **ContextForge Gateway**: The main FastAPI application responsible for MCP protocol translation, tool registry management, and REST/gRPC routing [charts/mcp-stack/README.md:5-7]().
- **PostgreSQL**: Primary relational store for registries, users, teams, and configuration [charts/charts/mcp-stack/README.md:8]().
- **Redis**: High-performance cache for sessions, auth tokens, completions, and registry states [charts/mcp-stack/README.md:9]().
- **Migration Engine**: Automated database migrations via Kubernetes Jobs that execute schema evolution scripts prior to gateway startup [charts/mcp-stack/README.md:8]().
- **Optional Services**: Includes benchmark profiles, metrics service monitors, and administration interfaces (`PgAdmin`, `Redis Commander`) [charts/mcp-stack/README.md:10]().

Sources: [charts/README.md:1-12](), [charts/mcp-stack/README.md:1-11]()

---

## 2. Deployment Architecture & Code Mapping

The deployment uses a multi-tier Kubernetes architecture designed for high availability, secure data persistence, and clean separation of control and data planes.

### Diagram: Component to Code Mapping (Natural Language to Code Entity Space)

```mermaid
graph TB
    subgraph K8s_Space["Kubernetes Resource Space"]
        Ingress["Ingress (Nginx)<br/>host: gateway.local"]
        GW_Deploy["Deployment: mcpgateway<br/>replicas: 2"]
        Migrate_Job["Job: migration<br/>Alembic upgrade head"]
        PG_Deploy["Deployment: postgres"]
        Redis_Deploy["Deployment: redis"]
    end

    subgraph Code_Entity_Space["Code & Service Space"]
        FastAPI["mcpgateway.main:app<br/>FastAPI Application"]
        Settings["mcpgateway.config:Settings<br/>Pydantic Settings Model"]
        DB_Engine["mcpgateway.database:engine<br/>SQLAlchemy Engine"]
        Redis_Cache["mcpgateway.services.cache:CacheService<br/>Redis Backend"]
        Migration_Script["mcpgateway.bootstrap_db:main()<br/>Bootstrap & Migration Logic"]
    end

    Ingress -->|"HTTP/WebSocket"| GW_Deploy
    GW_Deploy --> FastAPI
    GW_Deploy --> Settings
    Migrate_Job --> Migration_Script
    FastAPI --> DB_Engine
    DB_Engine --> PG_Deploy
    FastAPI --> Redis_Cache
    Redis_Cache --> Redis_Deploy
```

Sources: [charts/mcp-stack/README.md:5-11](), [charts/mcp-stack/values.yaml:64-169]()

---

## 3. Configuration Management & values.yaml

The Helm chart exposes comprehensive configuration options in `charts/mcp-stack/values.yaml` [charts/mcp-stack/values.yaml:1-2127](), validated against `charts/mcp-stack/values.schema.json` [charts/mcp-stack/values.schema.json:1-5426]().

### Core Settings and SSRF Protection
Production deployments must enforce strict server-side request forgery (SSRF) controls to secure in-cluster tool registrations [charts/mcp-stack/README.md:28-36]():

```yaml
mcpContextForge:
  config:
    SSRF_PROTECTION_ENABLED: "true"
    SSRF_ALLOW_LOCALHOST: "false"
    SSRF_ALLOW_PRIVATE_NETWORKS: "false"
    SSRF_ALLOWED_NETWORKS: '["10.96.0.0/12"]' # Adjust for cluster Service CIDR
    SSRF_DNS_FAIL_CLOSED: "true"
```

Sources: [charts/mcp-stack/README.md:28-68](), [charts/mcp-stack/values.yaml:64-180]()

---

## 4. Horizontal Pod Autoscaler (HPA) & Scaling

The HPA (`hpa-mcpgateway.yaml`) manages dynamic scaling based on resource pressure to maintain performance during high request volumes [charts/mcp-stack/README.md:62]().

### Diagram: Autoscaling Lifecycle & Code Mapping

```mermaid
graph LR
    subgraph K8s_HPA_Space["Kubernetes HPA Controller"]
        CPU_Check["CPU > 90% Request"]
        Mem_Check["Memory > 90% Request"]
    end

    subgraph Metrics_Source["Metrics Server"]
        Pod_Metrics["mcpgateway Pod CPU/Mem Usage"]
    end

    subgraph Code_Execution_Space["Target Code Executions"]
        FastAPI_App["mcpgateway.main:app<br/>Worker Scaling"]
    end

    Pod_Metrics --> K8s_HPA_Space
    CPU_Check -->|Scale Up Replicas| FastAPI_App
    Mem_Check -->|Scale Up Replicas| FastAPI_App
```

- **Replicas**: Defaults to `replicaCount: 2` with HPA configured between `minReplicas: 2` and `maxReplicas: 10` [charts/mcp-stack/values.yaml:71-82]().
- **Thresholds**: Triggers scaling events when average CPU or memory utilization exceeds 90% of the container request value [charts/mcp-stack/values.yaml:83-84]().

Sources: [charts/mcp-stack/values.yaml:71-85](), [charts/mcp-stack/README.md:62-64]()

---

## 5. Database Migrations & Lifecycle

Schema evolution is handled through a Kubernetes `Job` executing Alembic migrations before application pods accept traffic [charts/mcp-stack/README.md:8]().

1. **Wait Condition**: Jobs utilize connectivity probes to verify PostgreSQL availability [charts/mcp-stack/README.md:8]().
2. **Migration Execution**: Runs database bootstrap routines defined in `mcpgateway.bootstrap_db` and Alembic revision histories [charts/mcp-stack/README.md:8]().
3. **Hook Ordering**: Configured as pre-install and pre-upgrade hooks to ensure schema readiness.

Sources: [charts/mcp-stack/README.md:8](), [docs/docs/manage/configuration.md:62-97]()

---

## 6. Production Security Hardening

### Infrastructure & Process Limits
Kubernetes does not provide native per-container process limits equivalent to Docker's `ulimits.nproc`. Production clusters must implement defense-in-depth using admission controllers (OPA Gatekeeper or Kyverno) or runtime security tools (Falco) [charts/mcp-stack/README.md:70-139]().

- **Non-Root Execution**: Containers run as user and group `10001` with `runAsNonRoot: true` [charts/mcp-stack/values.yaml:156-160]().
- **Filesystem Security**: Container security contexts enforce `allowPrivilegeEscalation: false`, drop all `capabilities`, and support `readOnlyRootFilesystem: true` [charts/mcp-stack/values.yaml:163-169]().

Sources: [charts/mcp-stack/README.md:70-141](), [charts/mcp-stack/values.yaml:156-169]()

---

## 7. Health & Readiness Probes

Probes manage the lifecycle and routing state of the FastAPI gateway application:

- **Startup Probe**: Tolerates long initialization sequences using command execution or sleep parameters [charts/mcp-stack/values.yaml:117-125]().
- **Readiness Probe**: Queries `/ready` to verify that database pools and cache backends are fully operational [charts/mcp-stack/values.yaml:126-135]().
- **Liveness Probe**: Polls `/health` to verify process responsiveness [charts/mcp-stack/values.yaml:136-145]().

Sources: [charts/mcp-stack/values.yaml:116-145](), [charts/README.md:132-140]()

---

# Page: Database Bootstrap & Migrations

# Database Bootstrap & Migrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mcpgateway/alembic/versions/e5c2a7b91f4d_add_tool_validation_policy.py](mcpgateway/alembic/versions/e5c2a7b91f4d_add_tool_validation_policy.py)
- [mcpgateway/bootstrap_db.py](mcpgateway/bootstrap_db.py)
- [tests/unit/mcpgateway/db/test_tool_validation_policy_migration.py](tests/unit/mcpgateway/db/test_tool_validation_policy_migration.py)

</details>



## Purpose and scope

This page describes how ContextForge prepares its database at startup, how Alembic is configured to evolve the schema, how migration coordination supports distributed deployments, and how representative migrations transform schema and data. The bootstrap entry point is `mcpgateway.bootstrap_db`; the migration environment is `mcpgateway/alembic/env.py`. [mcpgateway/bootstrap_db.py:6-16]()[mcpgateway/alembic/env.py:6-19]()

**Sources:** [mcpgateway/bootstrap_db.py:6-16](), [mcpgateway/alembic/env.py:6-19]()

---

## Bootstrap Process Overview

`python3 -m mcpgateway.bootstrap_db` and direct script execution are documented entry points. The bootstrap script creates a synchronous SQLAlchemy engine from `settings.database_url`, applies Alembic migrations to `head`, performs post-upgrade normalization and configured bootstrap tasks, and logs “Database ready” on success. [mcpgateway/bootstrap_db.py:6-16]()

The visible post-migration function, `_run_post_migration_bootstrap(conn)`, runs team-visibility normalization and documents further idempotent tasks for admin user, default roles, and orphaned-resource assignment. These tasks are intended to be safe to repeat; replicas that take the no-migration fast path still run them. [mcpgateway/bootstrap_db.py:166-179]()

### Bootstrap flow

**Diagram: Startup bootstrap from configured database to ready state**

```mermaid
flowchart TD
    Entry["python3 -m mcpgateway.bootstrap_db"] --> Settings["settings.database_url"]
    Settings --> Engine["Synchronous SQLAlchemy Engine"]
    Engine --> Migrations["Alembic upgrade head"]
    Migrations --> PostTasks["_run_post_migration_bootstrap(conn)"]
    PostTasks --> Normalize["normalize_team_visibility(conn)"]
    PostTasks --> Admin["Admin user bootstrap"]
    PostTasks --> Roles["Default roles bootstrap"]
    PostTasks --> Assignments["Orphaned-resource assignment"]
    Normalize --> Ready["Database ready"]
    Admin --> Ready
    Roles --> Ready
    Assignments --> Ready
```

**Sources:** [mcpgateway/bootstrap_db.py:6-16](), [mcpgateway/bootstrap_db.py:166-180]()

### Bootstrap and migration code map

**Diagram: Natural-language responsibilities mapped to bootstrap code entities**

```mermaid
flowchart LR
    Operator["Run database bootstrap"] --> Entrypoint["mcpgateway.bootstrap_db"]
    Entrypoint --> Config["settings.database_url"]
    Entrypoint --> AlembicConfig["make_alembic_cfg(database_url)"]
    Entrypoint --> HeadProbe["alembic_at_head(conn, cfg)"]
    Entrypoint --> PostTasks["_run_post_migration_bootstrap(conn)"]
    PostTasks --> Normalize["normalize_team_visibility(conn)"]
    PostTasks --> Admin["bootstrap_admin_user(conn)"]
    PostTasks --> Roles["bootstrap_default_roles(conn)"]
    PostTasks --> Assignments["bootstrap_resource_assignments(conn)"]
```

`make_alembic_cfg` and `alembic_at_head` are defined in the bootstrap module; `_run_post_migration_bootstrap` calls `normalize_team_visibility`. [mcpgateway/bootstrap_db.py:107-128]()[mcpgateway/bootstrap_db.py:131-164]()[mcpgateway/bootstrap_db.py:166-180]()

**Sources:** [mcpgateway/bootstrap_db.py:107-128](), [mcpgateway/bootstrap_db.py:131-164](), [mcpgateway/bootstrap_db.py:166-180]()

---

## Advisory Lock System

The bootstrap module defines a shared temporary-file lock path, `/tmp/mcpgateway_migration.lock`, and a 300-second timeout. It imports `FileLock` for locking. [mcpgateway/bootstrap_db.py:47-61]()

The module also documents why it has an Alembic-head fast path: replicas whose schema is already current can avoid a session-scoped advisory lock. This avoids unnecessary serialization and a potential hang when a transaction-pooling connection pooler, such as PgBouncer in transaction mode, changes backend connections. `alembic_at_head(conn, cfg)` compares database heads from `MigrationContext` with the script-directory heads; it returns false for an empty/mismatched state or if the probe raises an error, allowing the caller to use the locked path. [mcpgateway/bootstrap_db.py:131-164]()

**Diagram: Head probe and migration coordination**

```mermaid
flowchart TD
    Start["Bootstrap migration decision"] --> Probe["alembic_at_head(conn, cfg)"]
    Probe --> ScriptHeads["ScriptDirectory.from_config(cfg).get_heads()"]
    Probe --> DatabaseHeads["MigrationContext.configure(conn).get_current_heads()"]
    ScriptHeads --> Compare{"Nonempty heads match?"}
    DatabaseHeads --> Compare
    Compare -->|Yes| Fast["Skip advisory-lock migration path"]
    Compare -->|No| Locked["Fall through to locked migration path"]
    Compare -->|Probe error| Locked
    Locked --> LockPath["FileLock path: /tmp/mcpgateway_migration.lock"]
    LockPath --> Timeout["Lock timeout: 300 seconds"]
```

The fast path and fallback behavior are documented in `alembic_at_head`; the lock path and timeout are module constants. This diagram describes the decision and constants without prescribing the unseen lock-acquisition implementation. [mcpgateway/bootstrap_db.py:59-61]()[mcpgateway/bootstrap_db.py:131-164]()

**Sources:** [mcpgateway/bootstrap_db.py:59-61](), [mcpgateway/bootstrap_db.py:131-164]()

---

## Alembic Migration Framework

The Alembic environment locates migration scripts under the `mcpgateway` package and uses application SQLAlchemy metadata as its target metadata. It supports offline and online execution. [mcpgateway/alembic/env.py:6-19]()[mcpgateway/alembic/env.py:112-112]()

`make_alembic_cfg(database_url)` loads the packaged `alembic.ini`, optionally enables Alembic logger configuration, and sets `sqlalchemy.url`. It doubles percent signs in the URL so config-parser interpolation does not corrupt URL-encoded credentials. [mcpgateway/bootstrap_db.py:107-128]()

The migration environment defers imports of settings and database metadata until migration work is actually configured. This avoids constructing settings—and triggering its security validation—when Alembic loads the environment for operations that do not run migrations. `_get_metadata()` returns `Base.metadata`; `_configure_url()` injects the configured database URL with percent escaping. [mcpgateway/alembic/env.py:56-63]()[mcpgateway/alembic/env.py:124-150]()

### Migration environment architecture

**Diagram: Alembic environment and migration modes**

```mermaid
flowchart TD
    Alembic["Alembic command"] --> Environment["mcpgateway/alembic/env.py"]
    Environment --> Guard["_inside_alembic()"]
    Environment --> OfflineCheck{"Offline migration mode?"}
    OfflineCheck -->|Yes| Offline["run_migrations_offline()"]
    OfflineCheck -->|No| Online["run_migrations_online()"]
    Offline --> URL["_configure_url()"]
    Offline --> Metadata["_get_metadata()"]
    URL --> OfflineConfigure["context.configure(url, target_metadata, literal_binds)"]
    Metadata --> OfflineConfigure
    OfflineConfigure --> Run["context.run_migrations()"]
    Online --> DeferredURL["_configure_url()"]
    Online --> DeferredMetadata["_get_metadata()"]
    Online --> Connection["Use configured connection when present"]
```

`run_migrations_offline()` configures the Alembic context with a URL, metadata, literal binds, and named parameter style, then runs migrations inside a context transaction. The shown portion of `run_migrations_online()` establishes the URL and metadata and checks for a connection in `config.attributes`. [mcpgateway/alembic/env.py:153-177]()[mcpgateway/alembic/env.py:179-186]()

**Sources:** [mcpgateway/alembic/env.py:69-112](), [mcpgateway/alembic/env.py:124-150](), [mcpgateway/alembic/env.py:153-186]()

---

## Schema Evolution Patterns

Alembic revision files declare a `revision` and `down_revision`, with `upgrade()` applying forward changes and, where implemented, `downgrade()` reversing them. For example, revision `e5c2a7b91f4d` introduces tool validation policies and depends on revision `d3f6a9b1c5e8`. [mcpgateway/alembic/versions/e5c2a7b91f4d_add_tool_validation_policy.py:9-30]()

### Idempotent and compatibility-aware migrations

The initial revision `b77ca9d2de7e` checks whether the `gateways` table already exists and returns without creating the base tables when it does. The annotations, status, and policy migrations inspect table and column existence before applying their changes. For example, `e5c2a7b91f4d_add_tool_validation_policy.py` inspects existing tables and columns via `sa.inspect(op.get_bind())`, safely adding `tool_validation_policy` to `gateways` and `tools`, and `validation_refusal` to `tools` only if they are missing. During downgrade, it uses `op.batch_alter_table()` to drop these columns conditionally. [mcpgateway/alembic/versions/b77ca9d2de7e_uuid_pk_and_slug_refactor.py:27-38]()[mcpgateway/alembic/versions/e5c2a7b91f4d_add_tool_validation_policy.py:38-64]()

These guards accommodate databases with differing prior states and are thoroughly covered by unit test suites such as `tests/unit/mcpgateway/db/test_tool_validation_policy_migration.py`. [tests/unit/mcpgateway/db/test_tool_validation_policy_migration.py:52-102]()

**Sources:** [mcpgateway/alembic/versions/b77ca9d2de7e_uuid_pk_and_slug_refactor.py:27-38](), [mcpgateway/alembic/versions/e5c2a7b91f4d_add_tool_validation_policy.py:38-64](), [tests/unit/mcpgateway/db/test_tool_validation_policy_migration.py:52-102]()

### Representative schema changes

| Revision | Example change | Compatibility behavior |
|---|---|---|
| `b77ca9d2de7e` | Creates initial tables, including `gateways`, `servers`, `prompts`, `resources`, and `tools`. | Returns early if `gateways` already exists. [mcpgateway/alembic/versions/b77ca9d2de7e_uuid_pk_and_slug_refactor.py:27-58]() |
| `e4fc04d1a442` | Adds an `annotations` JSON column to `tools` when absent. | Skips when `gateways` is absent and checks whether the target column exists. [mcpgateway/alembic/versions/e4fc04d1a442_add_annotations_to_tables.py:27-48]() |
| `e75490e949b1` | Renames `is_active` to `enabled` and adds `reachable` on `tools` and `gateways`. | Checks for tables and columns before attempting changes. [mcpgateway/alembic/versions/e75490e949b1_add_improved_status_to_tables.py:27-67]() |
| `e5c2a7b91f4d` | Adds `tool_validation_policy` (gateways/tools) and `validation_refusal` (tools). | Inspects active tables/columns and uses batch table alterations for safe dropping on downgrade. [mcpgateway/alembic/versions/e5c2a7b91f4d_add_tool_validation_policy.py:38-64]() |

**Sources:** [mcpgateway/alembic/versions/b77ca9d2de7e_uuid_pk_and_slug_refactor.py:27-58](), [mcpgateway/alembic/versions/e4fc04d1a442_add_annotations_to_tables.py:27-48](), [mcpgateway/alembic/versions/e75490e949b1_add_improved_status_to_tables.py:27-67](), [mcpgateway/alembic/versions/e5c2a7b91f4d_add_tool_validation_policy.py:38-64]()

### Data transformation

Revision `9e028ecf59c4` upgrades stored tags from string values to dictionaries containing `id` and `label`. It processes `servers`, `tools`, `prompts`, `resources`, `a2a_agents`, `gateways`, and `grpc_services`; skips tables that are absent; parses string-encoded JSON where necessary; and leaves non-list values and already-dictionary tags unchanged. Its downgrade converts dictionaries containing `id` back to strings. [mcpgateway/alembic/versions/9e028ecf59c4_tag_records_changes_list_str_to_list_.py:28-95]()[mcpgateway/alembic/versions/9e028ecf59c4_tag_records_changes_list_str_to_list_.py:97-152]()

**Diagram: Tag data shape evolution**

```mermaid
flowchart LR
    Old["Stored tags: list of strings"] --> Upgrade["9e028ecf59c4 upgrade()"]
    Upgrade --> New["Stored tags: list of id/label dictionaries"]
    New --> Downgrade["9e028ecf59c4 downgrade()"]
    Downgrade --> Old
    Upgrade --> Tables["servers, tools, prompts, resources, a2a_agents, gateways, grpc_services"]
```

The upgrade and downgrade transform tag values across the listed tables and skip tables that do not exist in the database. [mcpgateway/alembic/versions/9e028ecf59c4_tag_records_changes_list_str_to_list_.py:28-53]()[mcpgateway/alembic/versions/9e028ecf59c4_tag_records_changes_list_str_to_list_.py:97-120]()

**Sources:** [mcpgateway/alembic/versions/9e028ecf59c4_tag_records_changes_list_str_to_list_.py:28-95](), [mcpgateway/alembic/versions/9e028ecf59c4_tag_records_changes_list_str_to_list_.py:97-152]()

---

## Bootstrap Tasks

After migration, `_run_post_migration_bootstrap(conn)` invokes `normalize_team_visibility(conn)` and documents idempotent bootstrap work for the admin user, default roles, and orphaned-resource assignment. [mcpgateway/bootstrap_db.py:166-180]()

The source lines available here establish the task names and idempotency intent, but not the internal decision logic or configuration values for each task.

### Admin user, roles, and resource assignments

The bootstrap module identifies `bootstrap_admin_user`, `bootstrap_default_roles`, and `bootstrap_resource_assignments` as bootstrap functions. `_run_post_migration_bootstrap` documents admin-user and default-role setup as post-migration tasks; the detailed implementations are outside the cited source range. [mcpgateway/bootstrap_db.py:166-179]()

**Sources:** [mcpgateway/bootstrap_db.py:166-179]()

---

## Troubleshooting

### Head probe falls back to the migration path

`alembic_at_head(conn, cfg)` returns false if script heads are missing, database heads are empty or differ, or an exception occurs while probing. On probe errors it logs a warning that it is falling back to the advisory-lock path. [mcpgateway/bootstrap_db.py:131-164]()

### Migration lock wait

The bootstrap module defines a 300-second timeout for the migration `FileLock`. For PostgreSQL, the head-probe documentation warns that session-scoped advisory locking can be problematic when used unnecessarily with a transaction-pooling connection pooler; matching Alembic heads avoids taking that path. [mcpgateway/bootstrap_db.py:59-61]()[mcpgateway/bootstrap_db.py:131-144]()

### Schema appears current but has no recorded revision

`_schema_looks_current(inspector)` is a best-effort check for an unversioned database. It looks for `tools.display_name`, `gateways.oauth_config`, `prompts.custom_name`, and `sso_providers.jwks_uri`. The available source documents the heuristic but does not establish here how `main()` applies it. [mcpgateway/bootstrap_db.py:90-105]()

**Sources:** [mcpgateway/bootstrap_db.py:59-61](), [mcpgateway/bootstrap_db.py:90-105](), [mcpgateway/bootstrap_db.py:131-164]()

---

# Page: Performance Tuning & Scaling

# Performance Tuning & Scaling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/manage/tuning.md](docs/docs/manage/tuning.md)
- [mcpgateway/common/validators.py](mcpgateway/common/validators.py)
- [mcpgateway/middleware/compression.py](mcpgateway/middleware/compression.py)
- [mcpgateway/services/completion_service.py](mcpgateway/services/completion_service.py)
- [mcpgateway/services/dataplane_publisher/__init__.py](mcpgateway/services/dataplane_publisher/__init__.py)
- [mcpgateway/services/dataplane_publisher/dataplane_schema.py](mcpgateway/services/dataplane_publisher/dataplane_schema.py)
- [mcpgateway/services/dataplane_publisher/models.py](mcpgateway/services/dataplane_publisher/models.py)
- [mcpgateway/services/dataplane_publisher/redis_store.py](mcpgateway/services/dataplane_publisher/redis_store.py)

</details>



## Purpose and scope

This page summarizes the performance and scaling controls documented in the supplied ContextForge sources: Gunicorn worker configuration, Uvicorn performance extras (`uvloop`, `httptools`), Redis connection-pool sizing, PostgreSQL and PgBouncer guidance, SSE-aware compression middleware, security/validation overhead controls, and horizontal scaling with shared state and session affinity. Treat numeric sizing guidance as a starting point and validate it against the deployment’s workload; the tuning guide recommends benchmarking before and after changes. [docs/docs/manage/tuning.md:3-10](), [mcpgateway/middleware/compression.py:20-56]()

Sources: [docs/docs/manage/tuning.md:3-10](), [mcpgateway/middleware/compression.py:20-56](), [docs/docs/manage/scale.md:1-16]()

---

## Performance Architecture Overview

ContextForge’s documented scaling approach combines multiple Gunicorn worker processes, asynchronous request handling via Uvicorn/uvloop, shared Redis or database state, database connection pooling, and payload-aware compression. The scale guide describes Gunicorn with Uvicorn workers as the worker model and notes that multi-process deployments require shared state. [docs/docs/manage/scale.md:67-88](), [docs/docs/manage/tuning.md:65-107]()

For a multi-replica deployment, Redis can provide shared cache, rate-limiting, and session-affinity state. Session affinity maps downstream MCP sessions to owning workers and supports cross-worker routing; this lets a worker-local upstream session registry continue serving requests for sessions assigned to that worker. [docs/docs/manage/scale.md:5-16](), [mcpgateway/services/session_affinity.py:6-20](), [mcpgateway/services/session_affinity.py:159-167]()

The tuning guide recommends PostgreSQL and Redis for production-oriented environments, and managed PostgreSQL with connection pooling beyond development and test workloads. [docs/docs/manage/tuning.md:5-10](), [docs/docs/manage/tuning.md:14-22]()

### Performance Architecture Diagram

This diagram connects deployment concerns to named configuration and implementation entities. [gunicorn.config.py:33-47](), [mcpgateway/services/session_affinity.py:6-20](), [docs/docs/manage/scale.md:165-186]()

```mermaid
flowchart LR
    Client["Client traffic"] --> Proxy["Deployment ingress or proxy"]
    Proxy --> Gunicorn["gunicorn.config.py"]
    Gunicorn --> Workers["Gunicorn worker processes"]
    Workers --> Uvicorn["uvicorn[standard] uvloop/httptools"]
    Workers --> Engine["mcpgateway.db.engine"]
    Workers --> RedisClient["mcpgateway.utils.redis_client"]
    Workers --> Affinity["SessionAffinity"]
    Engine --> Pool["PgBouncer transaction pooling"]
    Pool --> PostgreSQL["PostgreSQL"]
    RedisClient --> Redis["Redis shared state"]
    Affinity --> Redis
    Affinity --> Registry["UpstreamSessionRegistry"]
```

Sources: [gunicorn.config.py:33-47](), [gunicorn.config.py:141-163](), [mcpgateway/services/session_affinity.py:6-20](), [docs/docs/manage/scale.md:67-88](), [docs/docs/manage/scale.md:165-186]()

---

## HTTP Server Selection & Uvicorn Enhancements

ContextForge runs via Gunicorn managing asynchronous Uvicorn worker processes. The application leverages `uvicorn[standard]`, which automatically incorporates high-performance C extensions and alternative event loops when available on the host platform. [docs/docs/manage/tuning.md:65-75]()

### Uvicorn Performance Extras

| Package | Purpose | Platform | Performance Improvement |
|---|---|---|---|
| `uvloop` | Fast event loop (libuv-based, Cython) | Linux, macOS | 20–40% lower latency [docs/docs/manage/tuning.md:69-72]() |
| `httptools` | Fast HTTP parsing (C extension) | All platforms | 40–60% faster parsing [docs/docs/manage/tuning.md:69-73]() |
| `websockets` | Optimized WebSocket handling | All platforms | Better WebSocket performance [docs/docs/manage/tuning.md:69-74]() |
| `watchfiles` | Fast file change detection for `--reload` | All platforms | Faster dev cycle [docs/docs/manage/tuning.md:69-75]() |

When Gunicorn spawns Uvicorn workers, these components are automatically detected and activated without manual configuration overrides. On Windows, `httptools` and `websockets` provide performance enhancements, while `uvloop` gracefully falls back to standard `asyncio`. [docs/docs/manage/tuning.md:76-96]()

Sources: [docs/docs/manage/tuning.md:65-107]()

---

## Gunicorn Configuration & Worker Lifecycle

`gunicorn.config.py` binds to the configured host and set port, establishes default worker counts, timeouts, and request recycling limits. [gunicorn.config.py:33-47]()

### Worker Sizing and Gunicorn Configuration

| Setting | Documented value or guidance | Tuning consideration |
|---|---|---|
| `workers` in `gunicorn.config.py` | `2` | This file’s default is 2; assess CPU, memory, and workload before increasing it. [gunicorn.config.py:33-40]() |
| `GUNICORN_WORKERS` in `run-gunicorn.sh` | `auto` is documented as `2 × CPU + 1`, capped at 16 | The launcher documentation describes the automatic formula and cap. [run-gunicorn.sh:20-27]() |
| `timeout` | `600` seconds in `gunicorn.config.py` | The configuration comments identify long-running queries or LLM completions as a reason for a higher timeout. [gunicorn.config.py:8-14](), [gunicorn.config.py:36-40]() |
| `max_requests` | `100000` | Workers are configured to restart after this many requests to prevent memory leaks. [gunicorn.config.py:36-40]() |
| `max_requests_jitter` | `100` | Adds random jitter to worker recycling to prevent thundering herds. [gunicorn.config.py:36-40]() |
| `preload_app` | Enabled except on macOS in `gunicorn.config.py` | Preloading saves RAM; disabled on macOS because of fork-safety concerns. [gunicorn.config.py:21-25](), [gunicorn.config.py:42-45]() |
| `reuse_port` | Enabled | Sets the listening socket’s `SO_REUSEPORT` flag. [gunicorn.config.py:47]() |

`gunicorn.config.py` defines a `post_fork` hook that disposes the inherited SQLAlchemy engine pool with `close=False` and resets the Redis client so each worker establishes its own isolated client connections. [gunicorn.config.py:141-163](), [tests/unit/test_gunicorn_config.py:79-104]()

### Gunicorn Worker Lifecycle Diagram

`post_fork` is the boundary where the configuration resets fork-inherited database and Redis client state. [gunicorn.config.py:141-163](), [mcpgateway/services/session_affinity.py:65-76]()

```mermaid
sequenceDiagram
    participant Master as "Gunicorn master"
    participant Hook as "post_fork"
    participant Worker as "Gunicorn worker"
    participant Engine as "mcpgateway.db.engine"
    participant RedisClient as "mcpgateway.utils.redis_client"
    Master->>Hook: "Fork worker"
    Hook->>Engine: "dispose(close=False)"
    Hook->>RedisClient: "_reset_client()"
    Hook->>Worker: "Continue with worker-local client state"
```

Sources: [gunicorn.config.py:21-47](), [gunicorn.config.py:141-163](), [run-gunicorn.sh:20-28](), [tests/unit/test_gunicorn_config.py:79-104]()

---

## Response Compression & SSE-Aware Middleware

ContextForge utilizes `SSEAwareCompressMiddleware` (`mcpgateway/middleware/compression.py`) to manage payload compression safely alongside real-time Server-Sent Events (SSE) streaming. [mcpgateway/middleware/compression.py:20-33]()

### Compression Behavior

- **SSE Mode (`json_response_enabled=False`)**: Compression is entirely bypassed for paths matching `/mcp` or ending in `/mcp` or `/mcp/` (`_is_mcp_path`). Compressing text/event-stream buffers the transport stream and breaks real-time delivery. [mcpgateway/middleware/compression.py:24-27](), [mcpgateway/middleware/compression.py:108-143]()
- **JSON Mode (`json_response_enabled=True`)**: All responses including MCP endpoints are compressed via underlying `starlette-compress` (supporting GZip, Brotli, and Zstandard), with exception handling for requests carrying `_meta.progressToken` which require per-chunk flush. [mcpgateway/middleware/compression.py:28-32](), [mcpgateway/middleware/compression.py:145-146]()

Sources: [mcpgateway/middleware/compression.py:20-146]()

---

## Database & Connection Pooling

### PgBouncer Integration

The scale guide covers PostgreSQL connection pooling with PgBouncer and identifies transaction pooling as a deployment strategy. When using PostgreSQL, configure appropriate pool sizes (`DB_POOL_SIZE`, `DB_POOL_MAX_OVERFLOW`) to account for total workers across all container replicas. [docs/docs/manage/scale.md:9-16](), [docs/docs/manage/scale.md:20-32]()

The tuning guide recommends managed PostgreSQL with connection pooling for workloads beyond development and tests. [docs/docs/manage/tuning.md:14-22](), [docs/docs/manage/tuning.md:111-122]()

### PostgreSQL Tuning

The scale guide identifies PostgreSQL 18 as the version used by its documented default Docker Compose configuration, highlighting asynchronous I/O and connection reuse. Example settings include `max_connections=500` with PgBouncer, `max_connections=4000` without PgBouncer, and `shared_buffers=512MB` (approx. 25% of available memory). [docs/docs/manage/scale.md:163-187]()

Sources: [docs/docs/manage/scale.md:9-16](), [docs/docs/manage/scale.md:163-187](), [docs/docs/manage/tuning.md:14-22]()

---

## Redis Optimization & Connection Pooling

When `CACHE_TYPE=redis`, connection pool parameters must be tuned to handle high-concurrency read-heavy traffic safely without exhausting Redis resource limits. [docs/docs/manage/tuning.md:14-33]()

### Redis Connection Pool Parameters

| Variable | Default | Tuning Guidance |
|---|---|---|
| `REDIS_MAX_CONNECTIONS` | `50` | Pool size per worker. Formula: `(concurrent_requests / workers) × 1.5` [docs/docs/manage/tuning.md:28-30]() |
| `REDIS_SOCKET_TIMEOUT` | `2.0` | Lower to `1.0s` for high-concurrency; Redis operations typically complete in <100ms. [docs/docs/manage/tuning.md:31]() |
| `REDIS_SOCKET_CONNECT_TIMEOUT` | `2.0` | Keep low to fail fast on network degradation. [docs/docs/manage/tuning.md:32]() |
| `REDIS_HEALTH_CHECK_INTERVAL` | `30` | Lower to `15s` in production to detect stale connections faster. [docs/docs/manage/tuning.md:33]() |

Ensure aggregate connections across replicas (`replicas × workers × REDIS_MAX_CONNECTIONS`) remain well below the Redis `maxclients` limit (e.g., 15,000). [docs/docs/manage/tuning.md:38-44]()

Sources: [docs/docs/manage/tuning.md:14-44]()

---

## Validation Performance & Precompilation

To minimize CPU overhead during request validation and sanitization, ContextForge precompiles static regular expression patterns at module load time (`mcpgateway/common/validators.py`). [mcpgateway/common/validators.py:106-121]()

- **Precompiled Patterns**: Static checks such as `_HTML_SPECIAL_CHARS_RE`, `_EVENT_HANDLER_RE`, `_MIME_TYPE_RE`, and polyglot attack patterns are compiled once via `re.compile(..., re.IGNORECASE)` when the module loads, avoiding per-request compilation latency. [mcpgateway/common/validators.py:113-131]()
- **SSTI Prevention**: String-scanning for Server-Side Template Injection relies on tuple membership testing against `_SSTI_DANGEROUS_SUBSTRINGS` and `_SSTI_DANGEROUS_OPERATORS` rather than heavy regex backtracking, protecting high-throughput endpoints efficiently. [mcpgateway/common/validators.py:133-170]()

Sources: [mcpgateway/common/validators.py:106-170]()

---

## Horizontal Scaling & Session Affinity

The scale guide describes deployment growth from a single development container to distributed multi-node production requiring shared state in Redis or PostgreSQL. [docs/docs/manage/scale.md:5-16](), [docs/docs/manage/scale.md:67-88]()

### Session Affinity Across Workers

`SessionAffinity` manages the Redis-backed cross-worker routing layer for downstream MCP sessions. Responsibilities include session-to-worker mappings, worker heartbeats, atomic ownership claims, dead-worker reclaim, session-owner forwarding, and Pub/Sub listener integration. Worker-local upstream `ClientSession` state remains in `UpstreamSessionRegistry`. [mcpgateway/services/session_affinity.py:6-20](), [mcpgateway/services/session_affinity.py:159-167]()

`get_worker_id()` derives worker identity dynamically at runtime from hostname and PID, preventing stale preloaded master identifiers. [mcpgateway/services/session_affinity.py:65-76]()

### Horizontal Session-Routing Diagram

```mermaid
flowchart LR
    Request["Downstream MCP request"]
    WorkerA["Gateway worker A"]
    WorkerB["Gateway worker B"]
    AffinityA["SessionAffinity on worker A"]
    AffinityB["SessionAffinity on worker B"]
    Redis["Redis ownership mapping"]
    RegistryA["UpstreamSessionRegistry on worker A"]
    RegistryB["UpstreamSessionRegistry on worker B"]

    Request --> WorkerB
    WorkerB --> AffinityB
    AffinityB --> Redis
    Redis --> AffinityB
    AffinityB -->|"owner is worker A"| WorkerA
    WorkerA --> AffinityA
    AffinityA --> RegistryA
```

Sources: [mcpgateway/services/session_affinity.py:6-20](), [mcpgateway/services/session_affinity.py:48-52](), [mcpgateway/services/session_affinity.py:159-167]()

---

## Benchmarking & Load Testing

Benchmark configuration adjustments using tools like `hey` against representative JSON-RPC payloads and expected model latencies. [docs/docs/manage/tuning.md:5-10](), [docs/docs/manage/tuning.md:111-120]()

### Load-Test Flow Diagram

```mermaid
sequenceDiagram
    participant Tester as "Load generator hey"
    participant Gateway as "Gunicorn/Uvicorn gateway"
    participant Redis as "Redis"
    participant Pool as "PgBouncer"
    participant Database as "PostgreSQL"

    Tester->>Gateway: "Send representative request workload"
    Gateway->>Redis: "Access shared cache or rate limit state"
    Redis-->>Gateway: "Return Redis result"
    Gateway->>Pool: "Use database connection pool"
    Pool->>Database: "Forward pooled database work"
    Database-->>Pool: "Return database result"
    Pool-->>Gateway: "Return query result"
    Gateway-->>Tester: "Return response for measurement"
```

Sources: [docs/docs/manage/tuning.md:5-10](), [gunicorn.config.py:33-47](), [docs/docs/manage/scale.md:9-16]()

---

# Summary

The documented tuning controls include Gunicorn worker count, timeout and request recycling; Uvicorn performance optimizations (`uvloop`, `httptools`); SSE-aware response compression; precompiled validation patterns; Redis connection-pool limits and socket timeouts; PostgreSQL connection capacity and PgBouncer pooling; and Redis-backed session affinity for cross-worker MCP routing. [gunicorn.config.py:33-47](), [docs/docs/manage/tuning.md:24-44](), [docs/docs/manage/tuning.md:65-107](), [mcpgateway/middleware/compression.py:20-146](), [mcpgateway/common/validators.py:106-170](), [mcpgateway/services/session_affinity.py:6-20]()

Size these components together: worker and replica counts affect aggregate Redis and database connections, while horizontal session routing depends on shared Redis state. Benchmark representative traffic after changes and validate resource limits against the target infrastructure. [docs/docs/manage/tuning.md:5-10](), [docs/docs/manage/tuning.md:24-44](), [mcpgateway/services/session_affinity.py:6-20]()

Sources: [gunicorn.config.py:33-47](), [docs/docs/manage/tuning.md:5-44](), [docs/docs/manage/tuning.md:65-107](), [mcpgateway/middleware/compression.py:20-146](), [mcpgateway/common/validators.py:106-170](), [mcpgateway/services/session_affinity.py:6-20]()

---

# Page: Production Security Checklist

# Production Security Checklist

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DEVELOPING.md](DEVELOPING.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [docs/docs/architecture/explorer.html](docs/docs/architecture/explorer.html)
- [docs/docs/architecture/rust-mcp-runtime.md](docs/docs/architecture/rust-mcp-runtime.md)
- [docs/docs/development/release-management.md](docs/docs/development/release-management.md)
- [docs/docs/manage/securing.md](docs/docs/manage/securing.md)
- [mcpgateway/utils/jq_guard.py](mcpgateway/utils/jq_guard.py)
- [tests/security/test_certifi_ca_bundle.py](tests/security/test_certifi_ca_bundle.py)
- [tests/unit/mcpgateway/utils/test_jq_guard.py](tests/unit/mcpgateway/utils/test_jq_guard.py)

</details>



This page provides a comprehensive security hardening guide for deploying ContextForge in production environments. It covers pre-deployment configuration, runtime security controls, network isolation, SSRF protection, TLS/CA bundle verification, secret management, and operational best practices.

ContextForge follows a "secure by default" philosophy, but certain features—such as the Admin UI—must be explicitly disabled or hardened for production use to ensure safe operation [docs/docs/architecture/security-features.md:7-11]().

---

## Pre-Deployment Security Configuration

### Required: Change Default Secrets

Before deploying ContextForge to production, it is critical to replace default secret values. Defaults are deliberately insecure to prevent accidental exposure.

| Variable                 | Purpose                             | Generation Command                  | Relevant Code Location                     |
|--------------------------|-----------------------------------|-----------------------------------|-------------------------------------------|
| `JWT_SECRET_KEY`         | Signs JSON Web Tokens (JWT)        | `openssl rand -hex 32`             | [mcpgateway/config.py:282-300]()          |
| `AUTH_ENCRYPTION_SECRET` | Encrypts stored credentials        | `openssl rand -hex 32`             | [mcpgateway/config.py:420-440]()          |
| `BASIC_AUTH_PASSWORD`    | HTTP Basic authentication password | Use strong password generator      | [mcpgateway/config.py:282-300]()          |
| `PLATFORM_ADMIN_PASSWORD`| Admin user bootstrap password      | Use strong password generator      | [.env.example:30]()                        |

During service startup, the function `validate_security_configuration()` performs checks for weak secrets or missing authentication configuration by calling `settings.get_security_status()`. When `REQUIRE_STRONG_SECRETS=true` is set, the application will fail to start if weak secrets are detected [docs/docs/architecture/security-features.md:10-11,24-25]().

Sources:
- [docs/docs/architecture/security-features.md:7-25]()
- [mcpgateway/config.py:282-300]()
- [.env.example:30]()

---

### Disable Development Features

The Admin UI is intended strictly for local development and single-user administration. **It must be disabled in all production environments** because it lacks proper multi-user access controls and security hardening [SECURITY.md:9-21]().

#### Recommended Production Settings

```bash
MCPGATEWAY_UI_ENABLED=false
MCPGATEWAY_ADMIN_API_ENABLED=false
```

If the Admin API is enabled (not recommended), ensure that strict authentication is enforced (`AUTH_REQUIRED=true`). The `EmailAuthService` employs Argon2id for secure password hashing when using email authentication [docs/docs/architecture/security-features.md:66-67]().

#### Admin UI Security Flow

```mermaid
flowchart TB
    Client["External Client"]
    Nginx["Nginx/Reverse Proxy"]
    Gateway["ContextForge Gateway (FastAPI)"]
    
    Client -->|"GET /admin"| Nginx
    
    Nginx -->|"IP Whitelist Check"| IPCheck{{"Allowed Source?"}}
    IPCheck -->|"No"| Reject403["403 Forbidden"]
    IPCheck -->|"Yes"| AuthCheck{{"JWT/Session Check"}}
    
    AuthCheck -->|"Valid"| Gateway
    AuthCheck -->|"Invalid"| Reject401["401 Unauthorized"]
    
    Gateway -->|"Check MCPGATEWAY_UI_ENABLED"| UIEnabled{{"UI Enabled?"}}
    UIEnabled -->|"false"| Reject404["404 Not Found"]
    UIEnabled -->|"true"| AdminUI["Admin Interface (admin.py)"]
```
Sources:
- [SECURITY.md:9-21]()
- [docs/docs/architecture/security-features.md:66-67]()
- [mcpgateway/routers/admin.py:1-50]()

---

## Enable Comprehensive Authentication

ContextForge supports multiple authentication mechanisms, but **JWT tokens with JTI claims are required in production** to support revocation and auditing functions [docs/docs/architecture/security-features.md:29-33]().

```bash
AUTH_REQUIRED=true                    # Force authentication for all endpoints
MCP_CLIENT_AUTH_ENABLED=true          # Require auth on MCP transport layers
REQUIRE_JTI=true                      # Enable token revocation using JWT IDs
REQUIRE_TOKEN_EXPIRATION=true         # Reject tokens missing expiration claims

API_ALLOW_BASIC_AUTH=false            # Disable Basic auth for API endpoints
DOCS_ALLOW_BASIC_AUTH=false           # Disable Basic auth on docs UI
```

#### Authentication Data Flow with Token Revocation

```mermaid
flowchart LR
    Request["HTTP Request: Authorization: Bearer {JWT}"]
    AuthMW["mcpgateway/auth.py: get_current_user()"]
    
    Request --> AuthMW
    
    AuthMW --> VerifyJWT["verify_jwt_token_cached()<br/>utils/verify_credentials.py"]
    VerifyJWT --> CheckExp{{"REQUIRE_TOKEN_EXPIRATION?"}}
    
    CheckExp -->|"Valid"| CheckJTI{{"REQUIRE_JTI?"}}
    CheckJTI -->|"Valid"| CheckRevoked{{"TokenRevocation Table Lookup (by JTI)"}}
    
    CheckRevoked -->|"Not Revoked"| CacheKey["Auth cache key: {email}:{jti}<br/>mcpgateway/cache/auth_cache.py"]
    CacheKey --> Success["Authenticated User Context"]
    
    CheckRevoked -->|"Revoked"| Reject401["401 Unauthorized"]
```
Sources:
- [docs/docs/architecture/security-features.md:29-33]()
- [mcpgateway/auth.py:270-400]()
- [mcpgateway/cache/auth_cache.py:1-50]()

---

## SSRF Protection & JQ Guardrails

To mitigate Server-Side Request Forgery risks, ContextForge provides safeguards that restrict gateway outbound calls to internal/external networks when configuring MCP servers and tools.

### Recommended Security Settings

```bash
SSRF_PROTECTION_ENABLED=true

# Disallow localhost and private networks by default
SSRF_ALLOW_LOCALHOST=false
SSRF_ALLOW_PRIVATE_NETWORKS=false
SSRF_DNS_FAIL_CLOSED=true

# Block common cloud metadata IPs (vital for cloud environments)
SSRF_BLOCKED_NETWORKS='["169.254.169.254/32", "169.254.169.123/32"]'
```

When SSRF protection is enabled, any request attempting to resolve or contact blocked IPs or networks will be denied during server registration or tool invocation phases [mcpgateway/config.py:442-495, mcpgateway/common/validators.py:180-250]().

### Static JQ Filter Guardrails

Tool `jsonpath_filter` values are compiled and executed by the gateway. Because jq exposes built-ins that read host environment variables (`env`, `$ENV`), write to gateway stderr (`debug`, `stderr`), load files from disk (`include`, `import`), or terminate processes (`halt`), ContextForge includes a static safety gate (`mcpgateway/utils/jq_guard.py`) [mcpgateway/utils/jq_guard.py:6-27]().

Functions `assert_safe_jq_filter()` and `scan_jq_tokens()` inspect filter strings prior to compilation, rejecting restricted built-ins while allowing safe field access and string literals [mcpgateway/utils/jq_guard.py:75-204]().

Sources:
- [mcpgateway/config.py:442-495]()
- [mcpgateway/common/validators.py:180-250]()
- [mcpgateway/utils/jq_guard.py:6-204]()

---

## TLS, CA Bundles & Security Headers

### CA Bundle Validation

Outbound HTTP requests via `httpx` resolve verification through `certifi.where()` [tests/security/test_certifi_ca_bundle.py:8-9](). ContextForge enforces regression tests (`tests/security/test_certifi_ca_bundle.py`) to guarantee that removed or compromised root certificates (such as revoked emSign or eMudhra roots) are absent from the trusted CA bundle and that the `certifi` version floor is met [tests/security/test_certifi_ca_bundle.py:26-96]().

### Security Headers Middleware

ContextForge integrates `SecurityHeadersMiddleware` (`mcpgateway/middleware/security_headers.py`) that enforces multiple critical HTTP headers:

- `X-Content-Type-Options: nosniff`
- `X-Frame-Options: DENY` or `SAMEORIGIN`
- `Content-Security-Policy` with nonces
- `Strict-Transport-Security` (HSTS)
- `Cache-Control: no-store, private` on authenticated endpoints

**Production Configuration Example**:

```bash
SECURE_COOKIES=true
HSTS_ENABLED=true
HSTS_MAX_AGE=31536000
X_FRAME_OPTIONS=DENY
```

**Middleware Behavior Diagram**:

```mermaid
flowchart LR
    IncomingRequest["Incoming HTTP Request"]
    SecHeadersMW["SecurityHeadersMiddleware.dispatch()"]
    Response["HTTP Response"]
    
    IncomingRequest --> SecHeadersMW
    SecHeadersMW --> Response
    
    SecHeadersMW -- "Add X-Content-Type-Options: nosniff" --> Response
    SecHeadersMW -- "Add Strict-Transport-Security, CSP with Nonce" --> Response
    SecHeadersMW -- "Set Cache-Control for Authenticated Routes" --> Response
    SecHeadersMW -- "Remove Server & X-Powered-By" --> Response
```
Sources:
- [tests/security/test_certifi_ca_bundle.py:1-96]()
- [mcpgateway/middleware/security_headers.py:1-184]()

---

## Plugin and Tool Security

### Built-in Security Plugins

ContextForge includes security plugins designed to enforce controls on sensitive data during tool calls:
- **PII Filter Plugin**: Detects and redacts Personally Identifiable Information via Rust scanners [plugins_rust/pii_filter/Cargo.toml:1-10]().
- **Secrets Detection Plugin**: Prevents leakage of API keys or tokens in LLM prompts or responses [plugins_rust/secrets_detection/deny.toml:1-5]().

### Tool Hardening Recommendations
- Enforce container resource limits (CPU, memory) and run containers as non-root users with read-only filesystems [SECURITY.md:29-31]().

Sources:
- [plugins_rust/pii_filter/Cargo.toml:1-10]()
- [plugins_rust/secrets_detection/deny.toml:1-5]()
- [SECURITY.md:29-31]()

---

## Metrics and Maintenance Security

The `MetricsRollupService` aggregates raw metrics into hourly rollups and deletes raw metrics after a configurable retention period [mcpgateway/services/metrics_rollup_service.py:107-150]().

```bash
METRICS_ROLLUP_ENABLED=true
METRICS_DELETE_RAW_AFTER_ROLLUP=true
METRICS_DELETE_RAW_AFTER_ROLLUP_HOURS=24
```

Manual rollup triggers are restricted to users with the `platform_admin` role via secure API routes in `metrics_maintenance.py` [mcpgateway/routers/metrics_maintenance.py:1-20]().

Sources:
- [mcpgateway/services/metrics_rollup_service.py:107-150]()
- [mcpgateway/routers/metrics_maintenance.py:1-20]()

---

## Summary Checklist

| Task                          | Configuration or Action                                        | Verified in Code                 |
|-------------------------------|---------------------------------------------------------------|---------------------------------|
| Change default secrets        | Change `JWT_SECRET_KEY`, `AUTH_ENCRYPTION_SECRET`, admin passwords | [mcpgateway/config.py:282-300]()|
| Disable Admin UI              | `MCPGATEWAY_UI_ENABLED=false`, `MCPGATEWAY_ADMIN_API_ENABLED=false` | [SECURITY.md:19]()                |
| Enable authentication        | `AUTH_REQUIRED=true`, `REQUIRE_JTI=true`, JWT with JTI claims | [docs/docs/architecture/security-features.md:29-33]()           |
| Enable SSRF protection & jq guard| `SSRF_PROTECTION_ENABLED=true`, `assert_safe_jq_filter` | [mcpgateway/config.py:442-495](), [mcpgateway/utils/jq_guard.py:181-204]()|
| Configure TLS & security headers | `SECURE_COOKIES=true`, enable HSTS, CSP, X-Frame-Options      | [mcpgateway/middleware/security_headers.py:22-40]()            |
| Use non-root containers       | Docker security best practices, minimal base image             | [Containerfile.lite:6-19](), [SECURITY.md:29]()                  |
| CA Bundle Integrity           | Verify certifi bundle and version floor                       | [tests/security/test_certifi_ca_bundle.py:1-96]()              |

Sources:
- [mcpgateway/config.py:282-300]()
- [SECURITY.md:19-29]()
- [docs/docs/architecture/security-features.md:29-34]()
- [mcpgateway/middleware/security_headers.py:22-40]()
- [Containerfile.lite:6-19]()
- [tests/security/test_certifi_ca_bundle.py:1-96]()
- [mcpgateway/utils/jq_guard.py:181-204]()

---

## Cross-Referencing Natural Language to Principal Code Entities

```mermaid
flowchart TB
    subgraph NaturalLanguageSpace
        UI["Admin UI & API"]
        Auth["Authentication & Tokens"]
        SSRF["SSRF & JQ Guard Protection"]
        TLS["TLS, CA Bundle & Headers"]
        Plugins["Security Plugins"]
        Metrics["Metrics Rollup Service"]
    end

    subgraph CodeEntitySpace
        AdminPy["mcpgateway/routers/admin.py"]
        AuthPy["mcpgateway/auth.py"]
        ConfigPy["mcpgateway/config.py"]
        SSRCVal["mcpgateway/common/validators.py"]
        JqGuard["mcpgateway/utils/jq_guard.py"]
        SecHeadersMW["mcpgateway/middleware/security_headers.py"]
        CertifiTest["tests/security/test_certifi_ca_bundle.py"]
        PiiFilter["plugins_rust/pii_filter/"]
        SecDetect["plugins_rust/secrets_detection/"]
        MetricsSvc["mcpgateway/services/metrics_rollup_service.py"]
        MetricsRouter["mcpgateway/routers/metrics_maintenance.py"]
    end

    UI -->|"Admin UI Routes"| AdminPy
    Auth -->|"JWT & JTI Verification"| AuthPy
    Auth -->|"Settings & Secrets"| ConfigPy
    SSRF -->|"Network Validation"| SSRCVal
    SSRF -->|"jq Filter Validation"| JqGuard
    SSRF --> ConfigPy
    TLS --> SecHeadersMW
    TLS --> CertifiTest
    Plugins --> PiiFilter
    Plugins --> SecDetect
    Metrics --> MetricsSvc
    Metrics --> MetricsRouter
```
Sources:
- [mcpgateway/routers/admin.py:1-50]()
- [mcpgateway/auth.py:270-400]()
- [mcpgateway/config.py:282-495]()
- [mcpgateway/common/validators.py:180-250]()
- [mcpgateway/utils/jq_guard.py:1-204]()
- [mcpgateway/middleware/security_headers.py:1-184]()
- [tests/security/test_certifi_ca_bundle.py:1-96]()
- [mcpgateway/services/metrics_rollup_service.py:107-150]()
- [mcpgateway/routers/metrics_maintenance.py:1-20]()

---

```mermaid
flowchart LR
    ClientRequest["HTTP Client Request"]
    SecurityMW["SecurityHeadersMiddleware"]
    AuthMW["get_current_user()"]
    TokenCheck["Token Revocation Check"]
    AdminUI["Admin UI Dispatcher"]
    ToolExec["Tool Invoke / jq Filter"]
    PluginFilter["PII & Secrets Filter Plugins"]

    ClientRequest --> SecurityMW
    SecurityMW --> AuthMW
    AuthMW --> TokenCheck
    AuthMW -->|"Authorized"| AdminUI
    AuthMW -->|"Authorized"| ToolExec
    ToolExec --> PluginFilter

    TokenCheck -->|"Revoked"| Reject["401 Unauthorized"]
    AdminUI -->|"Disabled in Prod"| Reject404["404 Not Found"]
```
Sources:
- [mcpgateway/middleware/security_headers.py:1-184]()
- [mcpgateway/auth.py:270-400]()
- [mcpgateway/routers/admin.py:1-50]()
- [mcpgateway/utils/jq_guard.py:181-204]()

---

# Page: Client Integration

# Client Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mcpgateway/transports/streamablehttp_transport.py](mcpgateway/transports/streamablehttp_transport.py)
- [tests/unit/mcpgateway/transports/test_streamablehttp_transport.py](tests/unit/mcpgateway/transports/test_streamablehttp_transport.py)

</details>



This document provides a high-level guide for integrating AI clients and applications with the ContextForge gateway. It covers the available connection methods, authentication mechanisms, and transport protocols that enable clients to discover and invoke tools, prompts, and resources hosted by the Gateway.

For detailed information about specific clients, see [Client Examples](#6.3). For in-depth transport protocol specifications, see [Transport Protocols](#6.2). For wrapper configuration details, see [Client Setup & Wrapper](#6.1).

---

## Overview

ContextForge supports multiple client integration patterns to accommodate different deployment scenarios, from local desktop applications to remote cloud services. Clients can connect using:

- **Direct network transports**: SSE, Streamable HTTP, and WebSocket for remote or web-based clients [mcpgateway/transports/streamablehttp_transport.py:6-15]().
- **Stdio bridge**: The `mcpgateway.wrapper` module for local processes that require the standard MCP stdio protocol [mcpgateway/wrapper.py:8-14]().
- **Unified Authentication**: Support for JWT Bearer tokens, API tokens, and platform-level authentication [docs/docs/overview/quick_start.md:24-26]().

Sources: [docs/docs/index.md:5-13](), [mcpgateway/transports/streamablehttp_transport.py:6-15](), [mcpgateway/wrapper.py:2-14](), [docs/docs/overview/quick_start.md:24-26]()

---

## Client Integration Architecture

The following diagram bridges the **Natural Language Space** of client usage to the **Code Entity Space** by mapping components to their specific implementations in the codebase.

### Gateway Integration Flow
```mermaid
graph TB
    subgraph "Client Space"
        Claude["ClaudeDesktop"]
        Continue["ContinueIDE"]
        MCPCLI["mcpcli"]
        Custom["CustomApp"]
    end
    
    subgraph "Transport Layer"
        Wrapper["mcpgateway.wrapper"]
        StreamableHTTP["StreamableHTTPSessionManager"]
    end
    
    subgraph "Service Layer"
        ToolSvc["ToolService"]
        PromptSvc["PromptService"]
        ResourceSvc["ResourceService"]
    end

    subgraph "Data Layer"
        SessReg["SessionRegistry"]
    end

    Claude --> Wrapper
    Continue --> Wrapper
    MCPCLI --> Wrapper
    Custom --> StreamableHTTP
    
    Wrapper -- "HTTP/SSE" --> StreamableHTTP
    StreamableHTTP -- "JSON-RPC" --> ToolSvc
    StreamableHTTP -- "JSON-RPC" --> PromptSvc
    StreamableHTTP -- "JSON-RPC" --> ResourceSvc
    StreamableHTTP --> SessReg
    SessReg -- "State" --> ToolSvc
```
Sources: [mcpgateway/wrapper.py:10-14](), [mcpgateway/transports/streamablehttp_transport.py:10-15](), [mcpgateway/services/tool_service.py:50-60]()

**Key Integration Entities:**

| Code Entity | Purpose | File Path |
|:---|:---|:---|
| `mcpgateway.wrapper` | Bridges stdio clients to HTTP/SSE gateway endpoints. | [mcpgateway/wrapper.py:10-14]() |
| `StreamableHTTPSessionManager` | Manages sessions for streamable HTTP transport. | [mcpgateway/transports/streamablehttp_transport.py:54-55]() |
| `InMemoryEventStore` | Stores, replays, and manages stream events in memory. | [mcpgateway/transports/streamablehttp_transport.py:14-15]() |
| `RedisEventStore` | Redis-backed event store for stream resumption across workers. | [mcpgateway/transports/streamablehttp_transport.py:106-107]() |

Sources: [mcpgateway/wrapper.py:10-14](), [mcpgateway/transports/streamablehttp_transport.py:14-15](), [mcpgateway/transports/streamablehttp_transport.py:54-55](), [mcpgateway/transports/streamablehttp_transport.py:106-107]()

---

## Transport Protocols

ContextForge provides protocol flexibility, allowing users to choose the MCP protocol version and transport method. 

### Protocol Translation Mapping
This diagram shows how Streamable HTTP and associated session components handle client requests and route them through the gateway transport handlers.

```mermaid
graph LR
    subgraph "Input Protocol"
        StdioIn["StdioJSONRPC"]
        StreamableHTTPIn["StreamableHTTP"]
    end

    subgraph "Translation Core"
        SessionMgr["StreamableHTTPSessionManager"]
        EventStore["InMemoryEventStore / RedisEventStore"]
    end

    subgraph "Output Protocol"
        StdioOut["LocalStdio"]
        StreamableHTTPOut["ExposedStreamableHTTP"]
    end

    StdioIn -- "Forward" --> SessionMgr
    SessionMgr -- "Store" --> EventStore
    EventStore -- "Dispatch" --> StreamableHTTPOut
    StreamableHTTPIn -- "StatefulSession" --> SessionMgr
    SessionMgr -- "Bridge" --> StdioOut
```
Sources: [mcpgateway/transports/streamablehttp_transport.py:10-15](), [mcpgateway/transports/streamablehttp_transport.py:54-55]()

**Available Protocols:**
- **Streamable HTTP**: Supports stateful (session-managed) and stateless modes with event stores [mcpgateway/transports/streamablehttp_transport.py:6-15]().
- **Stdio**: Native local integration via `mcpgateway.wrapper` [mcpgateway/wrapper.py:8-14]().

For details, see [Transport Protocols](#6.2).

Sources: [mcpgateway/transports/streamablehttp_transport.py:6-15](), [mcpgateway/wrapper.py:8-14]()

---

## Authentication & Security

Security is enforced via token verification and middleware checks.

- **JWT and OAuth Tokens**: Primary method for API and client access, verified via `verify_oauth_access_token` and `verify_credentials_cached` [mcpgateway/transports/streamablehttp_transport.py:121-124]().
- **Session Management**: Handled by session managers, supporting TTL for sessions and messages to prevent resource leaks [mcpgateway/transports/streamablehttp_transport.py:10-15]().

For details, see [Production Security Checklist](#5.7) and [Authentication & Authorization](#2.6).

Sources: [mcpgateway/transports/streamablehttp_transport.py:10-15](), [mcpgateway/transports/streamablehttp_transport.py:121-124]()

---

## Sub-Pages

### [Client Setup & Wrapper](#6.1)
Detailed guide on using `mcpgateway.wrapper` to connect stdio-based clients like Claude Desktop or `mcp-cli` to the gateway. 

### [Transport Protocols](#6.2)
Deep dive into transport modules including Streamable HTTP and SSE keep-alives.

### [Client Examples](#6.3)
Concrete configuration snippets for Claude Desktop, Continue IDE, GitHub Copilot, and `mcp-cli`.

### [MCP Servers & Agent Runtimes](#6.4)
Reference implementations including bundled servers and prompt assets.

Sources: [mcpgateway/wrapper.py:10-14](), [mcpgateway/transports/streamablehttp_transport.py:6-15]()

---

# Page: Client Setup & Wrapper

# Client Setup & Wrapper

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/using/mcpgateway-translate.md](docs/docs/using/mcpgateway-translate.md)
- [docs/docs/using/reverse-proxy.md](docs/docs/using/reverse-proxy.md)
- [license-policy.toml](license-policy.toml)
- [mcpgateway/middleware/request_logging_middleware.py](mcpgateway/middleware/request_logging_middleware.py)
- [mcpgateway/scripts/migrate_enc_secret.py](mcpgateway/scripts/migrate_enc_secret.py)
- [mcpgateway/translate_header_utils.py](mcpgateway/translate_header_utils.py)
- [mcpgateway/utils/url_auth.py](mcpgateway/utils/url_auth.py)
- [tests/scripts/test_init_secrets.py](tests/scripts/test_init_secrets.py)
- [tests/test_config_security.py](tests/test_config_security.py)
- [tests/unit/mcpgateway/scripts/test_migrate_enc_secret.py](tests/unit/mcpgateway/scripts/test_migrate_enc_secret.py)

</details>



## Purpose & Scope

This page covers how stdio-only MCP clients (Claude Desktop, Continue, mcp-cli) are configured to reach a ContextForge gateway through the STDIO bridge. The bridge is the `mcpgateway.wrapper` module, which reads JSON-RPC from `stdin`, forwards each message as an authenticated HTTP request to the gateway's `/mcp/` endpoint, and writes responses to `stdout`. It also details `mcpgateway.translate`, a more general-purpose transport bridge. It does not cover the server-side protocol translation (`mcpgateway.translate`), which is documented in [Transport Layer & Protocol Translation (2.3)]() and [Transport Protocols (6.2)](). Concrete per-client configs are in [Client Examples (6.3)]().

Sources: [mcpgateway/translate.py:1-110](), [mcpgateway/wrapper.py:1-40]()

## Why a Wrapper Is Needed

Many desktop MCP clients speak only JSON-RPC over stdio. They cannot attach an `Authorization: Bearer` header or hold a Streamable HTTP session. The `mcpgateway.wrapper` runs as a subprocess spawned by the client and supplies:

- A single configured `MCP_SERVER_URL` normalized to the `/mcp/` path.
- A fixed `MCP_AUTH` header value attached to every outbound request.
- Stream parsing of NDJSON or SSE responses back into line-delimited JSON on `stdout`.
- Diagnostics confined to `stderr` so the JSON-RPC channel stays clean.

Sources: [mcpgateway/wrapper.py:1-40](), [mcpgateway/wrapper.py:156-183]()

## Data Flow

```mermaid
flowchart LR
    subgraph ClientProcess ["MCP client (Claude Desktop / Continue / mcp-cli)"]
        C["stdio JSON-RPC writer"]
    end
    subgraph WrapperProcess ["mcpgateway.wrapper (python -m mcpgateway.wrapper)"]
        SR["stdin_reader(queue)"]
        MQ["asyncio.Queue"]
        FO["forward_once(client, msg)"]
        NDJ["ndjson_lines(resp)"]
        SSE["sse_events(resp)"]
        SOUT["send_to_stdout(obj)"]
        ERR["stderr logger (setup_logging)"]
    end
    subgraph Gateway ["ContextForge /mcp/ endpoint"]
        EP["POST /servers/UUID/mcp/"]
    end
    C -->|"JSON-RPC line"| SR
    SR --> MQ
    MQ --> FO
    FO -->|"HTTP POST + MCP_AUTH header"| EP
    EP -->|"NDJSON or SSE stream"| FO
    FO --> NDJ
    FO --> SSE
    NDJ --> SOUT
    SSE --> SOUT
    SOUT -->|"JSON-RPC line"| C
    SR -.->|"diagnostics"| ERR
    FO -.->|"diagnostics"| ERR
```

Sources: [mcpgateway/wrapper.py:245-270](), [mcpgateway/wrapper.py:385-475](), [mcpgateway/wrapper.py:186-216]()

## Internal Component Map

```mermaid
flowchart TB
    main["main() wrapper.py:580"] --> sig["signal handlers SIGINT/SIGTERM"]
    main --> ma["main_async() wrapper.py:478"]
    ma --> sr["stdin_reader() wrapper.py:245"]
    ma --> fo["forward_once() wrapper.py:385"]
    ma --> sem["asyncio.Semaphore(CONCURRENCY) wrapper.py:66"]
    fo --> ndjson["ndjson_lines() wrapper.py:290"]
    fo --> sse["sse_events() wrapper.py:330"]
    fo --> out["send_to_stdout() wrapper.py:186"]
    fo --> err["make_error() wrapper.py:218"]
    fo --> url["convert_url() wrapper.py:156"]
    fo --> rc["ResilientHttpClient wrapper.py:61"]
    sig --> ms["_mark_shutdown() wrapper.py:86"]
    ms --> flag["_shutdown asyncio.Event wrapper.py:83"]
    ma --> sd["shutting_down() wrapper.py:104"]
    ma --> log["setup_logging() wrapper.py:123"]
```

Sources: [mcpgateway/wrapper.py:61-117](), [mcpgateway/wrapper.py:123-216](), [mcpgateway/wrapper.py:245-475](), [mcpgateway/wrapper.py:478-620]()

## Key Functions

| Function | Location | Role |
|---|---|---|
| `setup_logging(level)` | [mcpgateway/wrapper.py:123-154]() | Routes `mcpgateway.wrapper` logger to `stderr`; disabled unless level set |
| `convert_url(url)` | [mcpgateway/wrapper.py:156-183]() | Normalizes endpoint to `/mcp/` (strips trailing `/sse`) |
| `send_to_stdout(obj)` | [mcpgateway/wrapper.py:186-216]() | Serializes and writes one JSON-RPC line to `stdout.buffer` |
| `make_error(msg, code)` | [mcpgateway/wrapper.py:218-242]() | Builds a JSON-RPC error object for transport failures |
| `stdin_reader(queue)` | [mcpgateway/wrapper.py:245-270]() | Pushes parsed stdin lines onto the work queue |
| `forward_once(client, msg)` | [mcpgateway/wrapper.py:385-475]() | Sends one message, parses NDJSON/SSE response, emits output |
| `ndjson_lines(resp)` | [mcpgateway/wrapper.py:290-328]() | Yields complete newline-delimited JSON objects from chunks |
| `sse_events(resp)` | [mcpgateway/wrapper.py:330-382]() | Accumulates `data:` lines into event payloads |
| `main_async()` | [mcpgateway/wrapper.py:478-578]() | Builds HTTP client, runs reader and bounded worker tasks |
| `main()` | [mcpgateway/wrapper.py:580-620]() | CLI parsing, signal wiring, `asyncio.run` |

Sources: [mcpgateway/wrapper.py:123-620]()

### Shutdown Handling

`_mark_shutdown()` sets the module-level `_shutdown` event; `shutting_down()` reads it. Shutdown is triggered by stdin EOF, a failed `stdout` write (`OSError`, e.g. broken pipe), or `SIGINT`/`SIGTERM`.

Sources: [mcpgateway/wrapper.py:83-117](), [mcpgateway/wrapper.py:186-216]()

## Configuration

Environment variables are read at startup; CLI flags override them.

| Variable | CLI flag | Default | Meaning |
|---|---|---|---|
| `MCP_SERVER_URL` | `--url` | required | Gateway endpoint, normalized to `/mcp/` |
| `MCP_AUTH` | `--auth` | required | Full `Authorization` header value |
| `MCP_TOOL_CALL_TIMEOUT` | `--timeout` | `60` | Response read timeout (seconds) |
| `MCP_WRAPPER_LOG_LEVEL` | `--log-level` | `OFF` | `DEBUG`, `INFO`, or `OFF` |
| `FORGE_CONTENT_TYPE` | — | `application/json` | Content-Type on outbound POSTs |

Concurrency and timeouts are module constants: `DEFAULT_CONCURRENCY=10`, `DEFAULT_CONNECT_TIMEOUT=15`, `DEFAULT_RESPONSE_TIMEOUT=60`.

Sources: [mcpgateway/wrapper.py:45-68](), [mcpgateway/wrapper.py:580-620]()

### URL Normalization

| Input | Output |
|---|---|
| `http://host:4444/servers/UUID` | `http://host:4444/servers/UUID/mcp/` |
| `http://host:4444/servers/UUID/sse` | `http://host:4444/servers/UUID/mcp/` |
| `http://host:4444/servers/UUID/mcp` | `http://host:4444/servers/UUID/mcp/` |

Sources: [mcpgateway/wrapper.py:156-183]()

## Concurrency & HTTP Client

Up to `CONCURRENCY` (default 10) messages are processed concurrently via an `asyncio.Semaphore`. Each request goes through `ResilientHttpClient`, which retries transient network failures.

| Timeout | Value |
|---|---|
| Connect | 15 s |
| Read | `MCP_TOOL_CALL_TIMEOUT` (default 60 s) |
| Write | 30 s |
| Pool | 5 s |

Sources: [mcpgateway/wrapper.py:61-68](), [mcpgateway/wrapper.py:478-510]()

## Response Parsing

The gateway may answer with either format; `forward_once` dispatches on the response content type.

- **NDJSON** (`ndjson_lines`): buffers chunks, splits on newlines, yields complete JSON objects.
- **SSE** (`sse_events`): reads lines, joins `data:` fields into one event payload, ignores keep-alive comments.

Sources: [mcpgateway/wrapper.py:290-382](), [mcpgateway/wrapper.py:385-475]()

## `mcpgateway.translate` Transport Bridge

The `mcpgateway.translate` module provides a more general-purpose transport bridge for MCP servers, allowing seamless communication between STDIO, SSE, and Streamable HTTP protocols. It can expose a local STDIO server over HTTP (SSE or Streamable HTTP) or connect to a remote HTTP endpoint and bridge it to a local STDIO process.

### Transport Modes

`mcpgateway.translate` supports several bidirectional bridging modes:

1.  **STDIO → SSE**: Exposes a local STDIO-based MCP server over HTTP with Server-Sent Events. Useful for making command-line MCP servers accessible to web browsers.
    *   Endpoints: `GET /sse` (receive messages), `POST /message` (send JSON-RPC requests), `GET /healthz`.
    Sources: [docs/docs/using/mcpgateway-translate.md:14-33]()
2.  **SSE → STDIO**: Connects to a remote SSE endpoint and bridges to a local STDIO process. Useful for integrating remote MCP servers with local CLI tools.
    Sources: [docs/docs/using/mcpgateway-translate.md:35-45]()
3.  **STDIO → Streamable HTTP**: Exposes a local STDIO MCP server via the Streamable HTTP protocol. Supports both stateful (SSE streaming) and stateless (JSON responses) modes.
    *   Endpoints: `POST /mcp` (handle MCP requests), `GET /mcp` (SSE stream), `GET /healthz`.
    Sources: [docs/docs/using/mcpgateway-translate.md:47-74]()
4.  **Streamable HTTP → STDIO**: Bridges a remote Streamable HTTP endpoint to local STDIO. Useful for connecting cloud-hosted MCP servers to local development tools.
    Sources: [docs/docs/using/mcpgateway-translate.md:76-86]()
5.  **Multi-Protocol Server**: Exposes a single STDIO server via multiple protocols simultaneously (e.g., both SSE and Streamable HTTP) for maximum client compatibility.
    Sources: [docs/docs/using/mcpgateway-translate.md:88-101]()

### Features

`mcpgateway.translate` includes features such as:

*   Multi-protocol bridging and bidirectional communication.
*   Session management (for Streamable HTTP).
*   Flexible response modes (SSE streams or JSON).
*   Dynamic environment injection from HTTP headers (for single-user development, **disabled by default**).
    *   This feature uses `mcpgateway.translate_header_utils` to validate and sanitize header names and values before injecting them as environment variables.
    Sources: [docs/docs/using/mcpgateway-translate.md:104-117](), [mcpgateway/translate_header_utils.py:10-180]()
*   Keep-alive support, CORS configuration, OAuth2 Bearer token authentication, health monitoring, graceful shutdown, and retry logic.
Sources: [docs/docs/using/mcpgateway-translate.md:104-117]()

### Command-Line Reference

The tool is run via `python3 -m mcpgateway.translate [TRANSPORT] [OPTIONS]`. Key options include:

*   `--stdio <command>`: Command to start a local STDIO process.
*   `--expose-sse`: Expose via SSE.
*   `--expose-streamable-http`: Expose via Streamable HTTP.
*   `--connect-sse <url>`: Connect to a remote SSE endpoint.
*   `--connect-streamable-http <url>`: Connect to a remote Streamable HTTP endpoint.
*   `--port <number>`, `--host <address>`, `--cors <origins...>`, `--oauth2Bearer <token>`, `--logLevel <level>`.
*   `--stateless`, `--jsonResponse` (for Streamable HTTP).
*   `--ssePath`, `--messagePath`, `--keepAlive` (for SSE).
*   `--enable-dynamic-env`, `--header-to-env <HEADER=ENV_VAR>` (for dynamic environment injection).
Sources: [docs/docs/using/mcpgateway-translate.md:127-197]()

## Client Configuration Example

Claude Desktop launches the wrapper as a stdio server:

```json
{
  "mcpServers": {
    "contextforge": {
      "command": "python3",
      "args": ["-m", "mcpgateway.wrapper"],
      "env": {
        "MCP_SERVER_URL": "http://localhost:4444/servers/UUID_OF_SERVER_1",
        "MCP_AUTH": "Bearer <your-jwt-token>",
        "MCP_TOOL_CALL_TIMEOUT": "120",
        "MCP_WRAPPER_LOG_LEVEL": "INFO"
      }
    }
  }
}
```

Generate the token with `python3 -m mcpgateway.utils.create_jwt_token` as documented in the quick start. mcp-cli and Continue use the same environment contract; see [Client Examples (6.3)]() for their specific files.

Sources: [docs/docs/using/clients/mcp-cli.md:75-100](), [docs/docs/using/clients/claude-desktop.md](), [docs/docs/using/clients/continue.md](), [mcpgateway/wrapper.py:580-620]()

## Summary

- `mcpgateway.wrapper` bridges stdio JSON-RPC to the gateway's HTTP `/mcp/` endpoint.
- Auth is a single `MCP_AUTH` header; the URL is normalized by `convert_url`.
- Responses are parsed as NDJSON or SSE and re-emitted as JSON-RPC lines on `stdout`.
- Logs go to `stderr` only, keeping the protocol channel clean.
- Concurrency is bounded by a semaphore; shutdown is coordinated through a single event.
- `mcpgateway.translate` offers a more versatile transport bridge for various MCP protocol conversions, including dynamic environment injection for development.

Sources: [mcpgateway/wrapper.py:1-620](), [docs/docs/using/mcpgateway-translate.md:1-199]()

---

# Page: Transport Protocols

# Transport Protocols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mcpgateway/transports/streamablehttp_transport.py](mcpgateway/transports/streamablehttp_transport.py)
- [mcpgateway/utils/mcp_proxy_client.py](mcpgateway/utils/mcp_proxy_client.py)
- [mcpgateway/utils/streamable_http_compat.py](mcpgateway/utils/streamable_http_compat.py)
- [tests/live_gateway/mcp/test_upstream_redirect_live.py](tests/live_gateway/mcp/test_upstream_redirect_live.py)
- [tests/unit/mcpgateway/services/test_gateway_validation_redirects.py](tests/unit/mcpgateway/services/test_gateway_validation_redirects.py)
- [tests/unit/mcpgateway/transports/test_streamablehttp_transport.py](tests/unit/mcpgateway/transports/test_streamablehttp_transport.py)
- [tests/unit/mcpgateway/utils/test_mcp_proxy_client.py](tests/unit/mcpgateway/utils/test_mcp_proxy_client.py)

</details>



## Purpose and Scope

This document details the transport protocols supported by the ContextForge gateway for Model Context Protocol (MCP) clients and servers:

- **Streamable HTTP** — Modern HTTP-based MCP transport featuring session management, event replay, and backward-compatible v2 transition (`mcpgateway/transports/streamablehttp_transport.py`, `mcpgateway/utils/streamable_http_compat.py`) [mcpgateway/transports/streamablehttp_transport.py:1-16](), [mcpgateway/utils/streamable_http_compat.py:1-25]().
- **SSE (Server-Sent Events)** — Real-time server-to-client streaming transport (`mcpgateway/transports/sse_transport.py`).
- **stdio (via Wrapper / Translation Bridge)** — Process-pipe transport for command-line tools, bridged via `mcpgateway.translate` and `mcpgateway/transports/stdio_transport.py` [docs/docs/using/mcpgateway-translate.md:1-111]().
- **HTTP JSON-RPC** — Direct stateless request/response JSON-RPC endpoints governed by protocol version negotiation.
- **WebSocket** — Full-duplex persistent connection transport with background ping/pong heartbeat monitoring (`mcpgateway/transports/websocket_transport.py`).

All inbound MCP protocol requests are subject to version negotiation and header validation via `MCPProtocolVersionMiddleware` (`mcpgateway/middleware/protocol_version.py`).

Sources: `[mcpgateway/middleware/protocol_version.py:1-156]()`, `[mcpgateway/transports/streamablehttp_transport.py:1-32]`, `[mcpgateway/utils/streamable_http_compat.py:1-25]()`

---

## Protocol Version Enforcement & Architecture

Before messages reach transport handlers, inbound requests pass through `MCPProtocolVersionMiddleware` to ensure compatibility between clients and the gateway (`mcpgateway/middleware/protocol_version.py`).

Diagram Title: Protocol Version Negotiation and Middleware Data Flow
```mermaid
graph TB
    subgraph "InboundClientRequest"
        Client["ClientProtocolRequest"]
        Headers["Headers:<br/>mcp-protocol-version<br/>Authorization: Bearer token"]
    end
    
    subgraph "mcpgateway/middleware/protocol_version.py"
        Middleware["MCPProtocolVersionMiddleware<br/>dispatch()"]
        Check["_is_mcp_endpoint(path)?"]
        ModeCheck["settings.mcp_inbound_protocol_mode"]
        Validate["Protocol Version Validation<br/>(legacy vs auto)"]
    end
    
    subgraph "ExecutionPath"
        ErrResponse["ORJSONResponse (400)<br/>UNSUPPORTED_PROTOCOL_VERSION (-32022)<br/>UnsupportedProtocolVersionErrorData"]
        Next["call_next(request)<br/>request.state.mcp_protocol_version"]
    end
    
    Client --> Headers
    Headers --> Middleware
    Middleware --> Check
    Check -->|No| Next
    Check -->|Yes| ModeCheck
    ModeCheck --> Validate
    Validate -->|Invalid| ErrResponse
    Validate -->|Valid| Next
```

### Version Negotiation Eras & Rules
- **Legacy Era**: Accepts `HANDSHAKE_PROTOCOL_VERSIONS` (`2024-11-05`, `2025-03-26`, `2025-06-18`, `2025-11-25`), defaulting to `2025-11-25` if the version header is absent `[mcpgateway/middleware/protocol_version.py:125-136]()`. Preserves logging capabilities for older clients `[tests/unit/mcpgateway/transports/test_streamablehttp_transport.py:146-152]()`.
- **Modern Era (`auto` mode)**: Accepts modern protocol revisions up to `2026-07-28` (`LATEST_PROTOCOL_VERSION`) `[mcpgateway/middleware/protocol_version.py:29-30]()`. Modern capability derivation omits deprecated logging and retains extensions like MCP Apps `[tests/unit/mcpgateway/transports/test_streamablehttp_transport.py:138-167]()`.
- **Rejection Handling**: Unrecognized versions return HTTP `400` with JSON-RPC error code `-32022` (`UNSUPPORTED_PROTOCOL_VERSION`) containing the list of supported versions `[mcpgateway/middleware/protocol_version.py:137-151]()`.

Sources: `[mcpgateway/middleware/protocol_version.py:32-156]()`, `[tests/unit/mcpgateway/transports/test_streamablehttp_transport.py:124-167]()`

---

## SSE (Server-Sent Events) Transport

The `SSETransport` class implements unidirectional server-to-client event streaming combined with a companion message ingestion endpoint (`mcpgateway/transports/sse_transport.py`).

### Key Implementation Components
- **`SSETransport`**: Manages message queues (`._message_queue`), connection flags (`._client_gone`), and unique session generation with security validation (`_is_valid_session_id`).
- **`_build_sse_frame`**: Pre-computes byte-level SSE frames (`event:`, `data:`, `retry:`) to eliminate runtime encoding overhead.
- **`EventSourceResponse`**: Extends `sse_starlette.sse.EventSourceResponse` with a compression override for streaming compatibility.

Diagram Title: SSE Transport and Message Dispatcher Architecture
```mermaid
graph TB
    subgraph "WebClient"
        Client["Browser or MCP Client"]
        SSEEndpoint["GET /sse"]
        PostEndpoint["POST /message?session_id=..."]
    end
    
    subgraph "mcpgateway/transports/sse_transport.py"
        SSETrans["SSETransport<br/>._message_queue<br/>._client_gone"]
        FrameBuilder["_build_sse_frame()<br/>Pre-computed CRLF frames"]
        Registry["SessionRegistry<br/>Multi-worker backend"]
    end
    
    Client -->|Connects| SSEEndpoint
    SSEEndpoint --> SSETrans
    SSETrans --> FrameBuilder
    FrameBuilder -->|Stream text/event-stream| Client
    
    Client -->|Sends JSON-RPC| PostEndpoint
    PostEndpoint --> Registry
    Registry --> SSETrans
    SSETrans -->|Put to queue| Queue["asyncio.Queue"]
```

Sources: `[mcpgateway/transports/sse_transport.py:35-177]()`

---

## stdio Transport & Protocol Translation Bridge

For command-line subprocesses and desktop clients operating over standard input and output, ContextForge provides `StdioTransport` and the `mcpgateway.translate` bridging utility (`mcpgateway/transports/stdio_transport.py`, `docs/docs/using/mcpgateway-translate.md`).

### Translation Modes (`mcpgateway.translate`)
The translation bridge supports bidirectional protocol conversion:
1. **StdIO → SSE**: Expose local CLI MCP servers over HTTP SSE (`--expose-sse`).
2. **SSE → StdIO**: Connect remote SSE MCP servers to local stdio consumers.
3. **StdIO → Streamable HTTP**: Expose local stdio MCP servers via streamable HTTP (`--expose-streamable-http`, with optional `--stateless` or `--jsonResponse` modes).
4. **Streamable HTTP → StdIO**: Bridge remote streamable HTTP endpoints to local stdio.
5. **Multi-Protocol Server**: Simultaneous exposure via multiple protocols on a single port `[docs/docs/using/mcpgateway-translate.md:88-101]()`.

Diagram Title: Stdio Transport Bridge and Subprocess Integration
```mermaid
graph LR
    subgraph "mcpgateway/transports/stdio_transport.py"
        CLI["StdioTransport<br/>_stdin_reader / _stdout_writer"]
        Bridge["translate.py<br/>StdIOEndpoint + _PubSub"]
    end
    
    subgraph "Exposed Protocols"
        SSE["SSETransport<br/>/sse & /message"]
        HTTP["Streamable HTTP<br/>/mcp"]
    end
    
    subgraph "Subprocess Process"
        Sub["Local MCP Server<br/>(uvx mcp-server-git)"]
    end
    
    Sub -.stdin/stdout pipes.-> CLI
    CLI --> Bridge
    Bridge --> SSE
    Bridge --> HTTP
```

### StdioTransport Operations
- **`connect()`**: Attaches asynchronous read/write pipes to system stdin/stdout via `asyncio.get_running_loop()` `[tests/unit/mcpgateway/transports/test_stdio_transport.py:83-105]()`.
- **`send_message()`**: JSON-encodes payloads, appends `\n`, writes to `_stdout_writer`, and awaits drain `[tests/unit/mcpgateway/transports/test_stdio_transport.py:108-126]()`.
- **`receive_message()`**: Async generator reading line-delimited JSON-RPC messages from `_stdin_reader`.

Sources: `[docs/docs/using/mcpgateway-translate.md:1-111]()`, `[mcpgateway/transports/stdio_transport.py:30-197]()`

---

## Streamable HTTP Transport

Streamable HTTP (`mcpgateway/transports/streamablehttp_transport.py`) provides bidirectional communication over HTTP with session persistence, event stream resumption, and modern v2 client integration (`mcpgateway/utils/mcp_proxy_client.py`).

### Key Components
- **`InMemoryEventStore` / `RedisEventStore`**: Manages event ring buffers per stream (`max_events_per_stream`), providing $O(1)$ event logging and event replay for disconnected clients (`mcpgateway/transports/streamablehttp_transport.py`, `mcpgateway/transports/redis_event_store.py`) [mcpgateway/transports/streamablehttp_transport.py:10-15](), [mcpgateway/transports/streamablehttp_transport.py:106-106]().
- **`streamable_http_auth`**: ASGI middleware helper verifying Bearer credentials via `verify_credentials()` before dispatching requests to the session manager `[mcpgateway/transports/streamablehttp_transport.py:75-75]()`.
- **`streamable_http_client` (Compat & v2)**: Backwards-compatible shim (`mcpgateway/utils/streamable_http_compat.py`) mapping v1 keyword arguments (`headers`, `timeout`, `auth`, `httpx_client_factory`) onto an `httpx2.AsyncClient` while preserving error hooks (`ErrorResponseHook`) for HTTP status and decoding failures [mcpgateway/utils/streamable_http_compat.py:6-25](), [mcpgateway/utils/streamable_http_compat.py:126-147]().
- **`mcp_proxy_client`**: Direct-proxy client wrapper utilizing the MCP v2 `Client` class with automatic initialization and connection modes `[mcpgateway/utils/mcp_proxy_client.py:6-22](), [mcpgateway/utils/mcp_proxy_client.py:51-131]()`.

Diagram Title: Streamable HTTP Session and Proxy Client Architecture
```mermaid
graph TB
    subgraph "HTTP Client Request"
        Req["POST /servers/:id/mcp<br/>MCP-Session-Id & Authorization"]
    end
    
    subgraph "mcpgateway/transports/streamablehttp_transport.py"
        Auth["streamable_http_auth()<br/>verify_credentials_cached()"]
        Manager["StreamableHTTPSessionManager<br/>.handle_request()"]
        ProxyClient["mcp_proxy_client()<br/>mcp.Client + streamable_http_client()"]
    end
    
    subgraph "State & Resumability"
        Store["InMemoryEventStore / RedisEventStore<br/>Ring buffer per stream"]
        Compat["streamable_http_compat.py<br/>ErrorResponseHook & httpx2.AsyncClient"]
    end
    
    Req --> Auth
    Auth -->|Valid Token| Manager
    Manager --> Store
    ProxyClient --> Compat
```

Sources: `[mcpgateway/transports/streamablehttp_transport.py:1-120]()`, `[mcpgateway/utils/streamable_http_compat.py:1-147]()`, `[mcpgateway/utils/mcp_proxy_client.py:1-131]()`

---

## HTTP JSON-RPC & Reverse Proxy

For direct gateway integrations, ContextForge exposes stateless JSON-RPC endpoints. Additionally, the **MCP Reverse Proxy** (`mcpgateway.reverse_proxy`) allows local MCP servers behind firewalls or NATs to tunnel traffic upstream to a remote gateway over persistent WebSocket or SSE connections `[docs/docs/using/reverse-proxy.md:1-234]()`.

Diagram Title: MCP Reverse Proxy Tunnel Architecture
```mermaid
graph LR
    subgraph "Local Environment"
        LocalServer["Local MCP Server<br/>(stdio)"]
        ReverseProxy["Reverse Proxy Client<br/>reverse_proxy.py"]
    end
    
    subgraph "Remote Gateway"
        WSEndpoint["WebSocket / SSE Endpoint<br/>/reverse-proxy/ws"]
        GatewayRegistry["Session Manager & Catalog"]
    end
    
    LocalServer -.stdio.-> ReverseProxy
    ReverseProxy -.Outbound TLS Tunnel.-> WSEndpoint
    WSEndpoint --> GatewayRegistry
```

Sources: `[docs/docs/using/reverse-proxy.md:1-234]()`

---

## WebSocket Transport

The `WebSocketTransport` class (`mcpgateway/transports/websocket_transport.py`) provides full-duplex communication over persistent WebSocket connections.

### Health Monitoring (`_ping_loop`)
- A background task (`_ping_loop()`) runs while connected, periodically sending binary ping frames (`websocket.send_bytes(b"ping")`) `[tests/unit/mcpgateway/transports/test_websocket_transport.py:140-191]()`.
- Awaits pong response with timeout (`websocket.receive_bytes()`).
- Upon timeout or invalid response, logs a warning and invokes `disconnect()`.

Diagram Title: WebSocket Transport Heartbeat Architecture
```mermaid
graph TB
    subgraph "WebSocket Runtime"
        Client["MCP Client"]
        WS["WebSocketTransport<br/>connect() / disconnect()"]
    end
    
    subgraph "mcpgateway/transports/websocket_transport.py"
        PingLoop["_ping_loop()<br/>Interval: settings.websocket_ping_interval"]
        SendPing["send_bytes(b'ping')"]
        ReceivePong["receive_bytes() == b'pong'"]
    end
    
    Client <-->|Persistent WS Connection| WS
    WS --> PingLoop
    PingLoop --> SendPing
    SendPing --> ReceivePong
    ReceivePong -->|Failure/Timeout| WS
```

Sources: `[tests/unit/mcpgateway/transports/test_websocket_transport.py:42-310]()`

---

## Usage Examples

### Connecting via Streamable HTTP Client (`mcp_proxy_client`)
```python
from mcpgateway.utils.mcp_proxy_client import mcp_proxy_client

async with mcp_proxy_client(
    url="http://localhost:8000/servers/test-server/mcp",
    headers={"Authorization": "Bearer token"},
    transport="streamablehttp"
) as client:
    tools = await client.list_tools()
    result = await client.call_tool("example_tool", {"arg": "value"})
```
Sources: `[mcpgateway/utils/mcp_proxy_client.py:11-22]()`, `[tests/unit/mcpgateway/utils/test_mcp_proxy_client.py:38-58]()`

---

# Page: Client Examples

# Client Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/manage/api-usage.md](docs/docs/manage/api-usage.md)
- [docs/docs/using/mcpgateway-translate.md](docs/docs/using/mcpgateway-translate.md)
- [docs/docs/using/reverse-proxy.md](docs/docs/using/reverse-proxy.md)
- [license-policy.toml](license-policy.toml)
- [mcpgateway/common/query_params.py](mcpgateway/common/query_params.py)
- [mcpgateway/routers/search.py](mcpgateway/routers/search.py)
- [tests/live_gateway/e2e/test_product_terminology_aliases.py](tests/live_gateway/e2e/test_product_terminology_aliases.py)
- [tests/unit/mcpgateway/routers/test_search_router.py](tests/unit/mcpgateway/routers/test_search_router.py)

</details>



This leaf page provides concrete configuration examples for integrating Model Context Protocol (MCP) clients—such as Claude Desktop, Continue IDE, GitHub Copilot, and `mcp-cli`—with the ContextForge Gateway, alongside reverse proxy usage and transport bridging patterns [docs/docs/using/reverse-proxy.md:1-13](), [docs/docs/using/mcpgateway-translate.md:1-12]().

---

## Overview & Client-to-Transport Mapping

ContextForge acts as a unified proxy federating MCP, A2A, and REST/gRPC APIs [docs/docs/index.md:3-9](). Clients interact with the gateway through different transport layers, including standard input/output (STDIO) via local protocol wrappers, Server-Sent Events (SSE), and Streamable HTTP endpoints [docs/docs/using/clients/claude-desktop.md:3-6](), [docs/docs/using/mcpgateway-translate.md:1-12]().

### Natural Language to Code Entity: Client Gateway Routing
```mermaid
graph TB
    subgraph "Natural_Language_Client_Space"
        Claude["Claude_Desktop_Client<br/>claude_desktop_config.json"]
        Continue["Continue_IDE_Client<br/>config.json"]
        MCPCLI["mcp_cli_client<br/>server_config.json"]
        Copilot["GitHub_Copilot_Client<br/>.vscode/mcp.json"]
    end
    
    subgraph "Code_Entity_Space_Wrapper"
        Wrapper["mcpgateway.wrapper<br/>Python STDIO Bridge"]
        RunSSE["_run_sse_to_stdio()<br/>Protocol Translator"]
    end
    subgraph "Code_Entity_Space_Gateway"
        SSEEndpoint["/servers/{id}/sse<br/>SSE_Transport_Handler"]
        MCPEndpoint["/servers/{id}/mcp<br/>Streamable_HTTP_Handler"]
        AuthMid["Auth_Middleware<br/>JWT_Validation"]
    end
    
    Claude -->|"STDIO_JSON_RPC"| Wrapper
    Continue -->|"STDIO_JSON_RPC"| Wrapper
    MCPCLI -->|"STDIO_JSON_RPC"| Wrapper
    
    Wrapper --> RunSSE
    RunSSE -->|"HTTP_SSE_Bearer"| AuthMid
    
    Copilot -->|"Direct_SSE_Bearer"| AuthMid
    
    AuthMid --> SSEEndpoint
    AuthMid --> MCPEndpoint
```
Sources: [docs/docs/using/clients/claude-desktop.md:24-40](), [docs/docs/using/clients/copilot.md:30-46](), [docs/docs/using/clients/mcp-cli.md:77-91]()

---

## Claude Desktop & Continue IDE Configuration

Claude Desktop and Continue IDE launch local STDIO processes. The wrapper or remote transport bridge translates between STDIO JSON-RPC and ContextForge's HTTP/SSE or Streamable HTTP endpoints [docs/docs/using/clients/claude-desktop.md:3-6]().

### Configuration File Location

| OS | Path |
|----|------|
| **macOS** | `~/Library/Application Support/Claude/claude_desktop_config.json` |
| **Windows** | `%APPDATA%\Claude\claude_desktop_config.json` |
| **Linux** | `$HOME/.config/Claude/claude_desktop_config.json` |

### Configuration Example (`claude_desktop_config.json` / `.continue/config.json`)

```json
{
  "mcpServers": {
    "contextforge": {
      "command": "uvx",
      "args": [
        "fastmcp-remote",
        "http://localhost:4444/servers/UUID_OF_SERVER_1/mcp/",
        "--header",
        "Authorization: Bearer <YOUR_JWT_TOKEN>"
      ]
    }
  }
}
```
Sources: [docs/docs/using/clients/claude-desktop.md:14-40]()

---

## GitHub Copilot & MCP CLI Configurations

GitHub Copilot and `mcp-cli` support direct SSE and Streamable HTTP integrations [docs/docs/using/clients/copilot.md:12-14](), [docs/docs/using/clients/mcp-cli.md:1-12]().

### Copilot Configuration (`.vscode/mcp.json`)

```json
{
  "servers": {
    "mcp-gateway": {
      "type": "sse",
      "url": "https://mcpgateway.example.com/servers/UUID_OF_SERVER_1/sse",
      "headers": {
        "Authorization": "Bearer <YOUR_JWT_TOKEN>"
      }
    }
  }
}
```
Sources: [docs/docs/using/clients/copilot.md:32-46]()

### MCP CLI Configuration (`server_config.json`)

```json
{
  "mcpServers": {
    "contextforge": {
      "type": "http",
      "url": "http://localhost:4444/servers/UUID_OF_SERVER_1/mcp/",
      "headers": {
        "Authorization": "Bearer <YOUR_AUTH_TOKEN_HERE>"
      }
    }
  }
}
```
Sources: [docs/docs/using/clients/mcp-cli.md:77-91]()

---

## MCP Reverse Proxy Usage

The MCP Reverse Proxy module (`mcpgateway.reverse_proxy`) enables local MCP servers to be accessible through remote gateways without requiring inbound network access or public IP addresses [docs/docs/using/reverse-proxy.md:1-13]().

### Natural Language to Code Entity: Reverse Proxy Flow
```mermaid
graph TB
    subgraph "Natural_Language_User_Space"
        LocalServer["Local_MCP_Server<br/>uvx mcp-server-git"]
    end
    
    subgraph "Code_Entity_Space_Proxy"
        ProxyClient["mcpgateway.reverse_proxy<br/>WebSocket Client Loop"]
    end
    
    subgraph "Code_Entity_Space_Gateway"
        WSHandler["/reverse-proxy/ws<br/>WebSocket Endpoint"]
        VirtualServer["VirtualServer_Registry<br/>Automatic Catalog Registration"]
    end
    
    LocalServer -->|"stdio"| ProxyClient
    ProxyClient -->|"wss://gateway/reverse-proxy/ws"| WSHandler
    WSHandler --> VirtualServer
```
Sources: [docs/docs/using/reverse-proxy.md:16-26](), [docs/docs/using/reverse-proxy.md:204-211]()

### Reverse Proxy Execution Options

Run the reverse proxy via command line specifying the gateway URL, token, and local stdio command [docs/docs/using/reverse-proxy.md:41-56]():

```bash
python3 -m mcpgateway.reverse_proxy \
    --local-stdio "uvx mcp-server-fetch" \
    --gateway https://gateway.example.com \
    --token your-bearer-token \
    --keepalive 30 \
    --log-level INFO
```
Sources: [docs/docs/using/reverse-proxy.md:41-56]()

To inspect active sessions or disconnect a reverse proxy session on the gateway, query the management endpoints [docs/docs/using/reverse-proxy.md:213-225]():

```bash
curl -H "Authorization: Bearer $TOKEN" \
     https://gateway.example.com/reverse-proxy/sessions
```
Sources: [docs/docs/using/reverse-proxy.md:213-225]()

---

## Transport Bridge (`mcpgateway.translate`)

`mcpgateway.translate` is a command-line tool bridging MCP servers across stdio, SSE, and streamable HTTP protocols [docs/docs/using/mcpgateway-translate.md:1-12]().

### Example Modes

1. **StdIO to SSE**: Expose a local command-line server over HTTP with Server-Sent Events [docs/docs/using/mcpgateway-translate.md:15-26]()
   ```bash
   python3 -m mcpgateway.translate \
     --stdio "uvx mcp-server-git" \
     --expose-sse \
     --port 9000
   ```

2. **StdIO to Streamable HTTP**: Expose a local server via streamable HTTP [docs/docs/using/mcpgateway-translate.md:47-58]()
   ```bash
   python3 -m mcpgateway.translate \
     --stdio "uvx mcp-server-fetch" \
     --expose-streamable-http \
     --port 9000
   ```
Sources: [docs/docs/using/mcpgateway-translate.md:15-58]()

---

## Authentication & Troubleshooting

Clients require a valid JWT Bearer token [docs/docs/overview/quick_start.md:24-26](). Generate tokens for testing using the built-in utility [docs/docs/overview/quick_start.md:67-76]():

```bash
export TOKEN=$(python3 -m mcpgateway.utils.create_jwt_token \
  --username admin@example.com \
  --exp 10080 \
  --secret my-test-key-but-now-longer-than-32-bytes 2>/dev/null | head -1)
```
Sources: [docs/docs/overview/quick_start.md:67-76]()

### Common Failure Modes
1. **Authentication Mismatch**: Ensure `JWT_SECRET_KEY` matches between token generation and the gateway runtime configuration [docs/docs/using/clients/claude-desktop.md:57-62]().
2. **Tool Name Limits**: OpenAI-based clients limit tool names to 64 characters [docs/docs/using/clients/mcp-cli.md:185-192](); use Anthropic or Ollama if tool identifiers exceed this length.
3. **Upstream Authorization**: Pass `X-Upstream-Authorization` headers when proxying requests through ContextForge to downstream protected servers [docs/docs/faq/index.md:160-178]().
Sources: [docs/docs/using/clients/claude-desktop.md:57-62](), [docs/docs/using/clients/mcp-cli.md:185-192](), [docs/docs/faq/index.md:160-178]()

---

# Page: MCP Servers & Agent Runtimes

# MCP Servers & Agent Runtimes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/testing/acceptance.md](docs/docs/testing/acceptance.md)
- [mcpgateway/routers/mcp_servers_router.py](mcpgateway/routers/mcp_servers_router.py)
- [tests/live_gateway/e2e/test_gateway_test_stored_credential_authz.py](tests/live_gateway/e2e/test_gateway_test_stored_credential_authz.py)
- [tests/live_gateway/helpers/mcp_test_helpers.py](tests/live_gateway/helpers/mcp_test_helpers.py)
- [tests/live_gateway/mcp/test_completion_federation.py](tests/live_gateway/mcp/test_completion_federation.py)
- [tests/live_gateway/mcp/test_mcp_plugin_parity.py](tests/live_gateway/mcp/test_mcp_plugin_parity.py)
- [tests/unit/mcpgateway/routers/test_mcp_servers_router.py](tests/unit/mcpgateway/routers/test_mcp_servers_router.py)
- [tests/unit/mcpgateway/routers/test_mcp_servers_test_endpoint_authz.py](tests/unit/mcpgateway/routers/test_mcp_servers_test_endpoint_authz.py)

</details>



This page documents the reference Model Context Protocol (MCP) server implementations, agent runtimes, and evaluation tools bundled with ContextForge. These servers serve as both production-ready tools and reference implementations across different programming languages (Go, Python, Rust), demonstrating transport mechanisms including STDIO, Server-Sent Events (SSE), and HTTP JSON-RPC.

## 1. Reference MCP Server Implementations

ContextForge provides high-performance reference servers to test gateway features like protocol translation, authentication, and resource resolution.

### 1.1. Fast Time Server (Go)
The `fast-time-server` is a high-performance Go implementation designed for benchmarking and timezone-related operations. It supports "Dual Mode" transport, exposing both MCP and REST capabilities.

**Key Components:**
*   **Transport Modes:** Supports `stdio`, `sse`, `http`, `dual`, and `rest` [mcp-servers/go/fast-time-server/main.go:19-24]().
*   **Tools:** Implements `get_system_time` and `convert_time` [mcp-servers/go/fast-time-server/main.go:15-18]().
*   **Authentication:** Supports optional Bearer token authentication via `AUTH_TOKEN` [mcp-servers/go/fast-time-server/main.go:26-29]().

Title: "Fast Time Server Request Routing"
```mermaid
graph TD
    subgraph "Code Entity Space"
        Listener["net.Listen :8080"]
        Router["HTTP Router"]
        SSE["SSE Transport github.com/mark3labs/mcp-go"]
        MCP_Msg["MCP JSON-RPC Handler"]
        Tools["Time Tools get_system_time"]
        REST["REST Handlers rest_handlers.go"]
    end
    
    Client["External Client"] --> Listener
    Listener --> Router
    Router -- "GET /sse" --> SSE
    Router -- "POST /messages" --> MCP_Msg
    Router -- "GET /api/v1/*" --> REST
    SSE --> Tools
    MCP_Msg --> Tools
    REST --> Tools
```
Sources: [mcp-servers/go/fast-time-server/main.go:19-64](), [mcp-servers/go/fast-time-server/main.go:182-194]()

### 1.2. Filesystem Server (Rust)
The `filesystem-server` provides sandboxed access to the local file system using a `Sandbox` struct to guarantee path traversal restrictions.

**Key Components:**
*   **Sandbox Security:** `Sandbox::resolve_path` canonicalizes paths and validates sub-path constraints against `self.roots`.
*   **Operations:** Implements `read_file`, `write_file`, `edit_file`, and `list_directory`.

Title: "Rust Filesystem Sandbox Validation"
```mermaid
graph LR
    subgraph "Code Entity Space"
        S["Sandbox::resolve_path"]
        C["fs::canonicalize"]
        R["self.roots: Vec<PathBuf>"]
        Valid["PathBuf"]
        Err["anyhow::bail!"]
    end
    
    Input["User Path String"] --> C
    C --> S
    S -- "Check starts_with" --> R
    R -- "Success" --> Valid
    R -- "Failure" --> Err
```
Sources: [mcp-servers/python/mcp_eval_server/README.md:10-14](), [docs/docs/development/release-management.md:15-16]()

---

## 2. Python MCP Ecosystem

Python servers leverage `fastmcp` or the core `mcp` library for specialized AI evaluation and utility capabilities.

| Server Name | Primary Purpose | Key Dependencies |
| :--- | :--- | :--- |
| `mcp-eval-server` | 63 specialized evaluation tools (LLM-as-a-judge) | `openai`, `textstat`, `numpy`, `scikit-learn` [mcp-servers/python/mcp_eval_server/pyproject.toml:25-45]() |
| `python-sandbox-server` | Secure code execution | `pydantic`, `python-dotenv` [mcp-servers/python/python_sandbox_server/pyproject.toml:5-15]() |
| `url-to-markdown-server` | Web scraping & conversion | `beautifulsoup4`, `markdownify` [mcp-servers/python/url_to_markdown_server/pyproject.toml:20-30]() |
| `mcp-rss-search` | RSS feed analysis | `feedparser`, `fastmcp` [mcp-servers/python/mcp-rss-search/pyproject.toml:11-18]() |
| `completion-test-server` | Tests completion federation | `mcp`, `mcp-types` [mcp-servers/python/completion_test_server/pyproject.toml:8-9]() |

Sources: [mcp-servers/python/mcp_eval_server/pyproject.toml:25-45](), [mcp-servers/python/completion_test_server/pyproject.toml:8-9]()

### 2.1. MCP Evaluation Server
The `mcp-eval-server` features 14 categories of tools spanning RAG evaluation, bias detection, and robustness testing [mcp-servers/python/mcp_eval_server/README.md:16-32](). It supports `stdio`, FastAPI REST, and SSE HTTP bridges [mcp-servers/python/mcp_eval_server/README.md:46-88]().

Sources: [mcp-servers/python/mcp_eval_server/README.md:16-88]()

### 2.2. Completion Test Server
The `completion-test-server` validates federated prompt completion handling. It exposes a `greet` prompt whose argument schema lacks static enums, forcing ContextForge to route `completion/complete` requests upstream [mcp-servers/python/completion_test_server/server.py:6-16](). 

The `complete_greet_style` function provides options such as `formal`, `friendly`, and `playful` [mcp-servers/python/completion_test_server/server.py:68-84]().

Sources: [mcp-servers/python/completion_test_server/server.py:1-92]()

---

## 3. Agent Runtimes & A2A Gateway

ContextForge bridges standard MCP clients with Agent-to-Agent (A2A) runtimes.

### 3.1. A2A Echo Agent (Go)
The `a2a-echo-agent` is a reference implementation for the A2A protocol.

Title: "MCP to A2A Translation"
```mermaid
sequenceDiagram
    participant C as "Client"
    participant G as "ContextForge Gateway"
    participant A as "A2AAgentService"
    
    C->>G: "tools/call name=echo"
    G->>G: "Lookup A2AAgentService"
    G->>A: "POST /a2a/v1/message"
    A->>A: "main.go Process Message"
    A-->>G: "A2A Response Payload"
    G-->>C: "MCP ToolResponse"
```
Sources: [a2a-agents/go/a2a-echo-agent/Dockerfile:1-20](), [a2a-agents/go/a2a-echo-agent/go.mod:1-4]()

### 3.2. Demo A2A Agent (Python)
`scripts/demo_a2a_agent.py` provides a Python-based A2A agent containing calculator and weather tools [scripts/demo_a2a_agent.py:1-14](). Its `/run` endpoint processes JSON-RPC and A2A envelopes [scripts/demo_a2a_agent.py:130-178]().

Sources: [scripts/demo_a2a_agent.py:1-178]()

### 3.3. Demo A2A Agent with Authentication (Python)
`scripts/demo_a2a_agent_auth.py` adds support for Basic Auth, Bearer tokens, and API keys via `verify_auth` [scripts/demo_a2a_agent_auth.py:187-203]().

Sources: [scripts/demo_a2a_agent_auth.py:1-769]()

---

## 4. Testing & Benchmarking Servers

ContextForge includes specialized servers for verification and load testing:
*   **Benchmark Server (Go):** Protocol overhead measurement [mcp-servers/go/benchmark-server/go.mod:1-5]().
*   **Slow Time Server (Go):** Timeout and async execution testing [mcp-servers/go/slow-time-server/go.mod:1-5]().
*   **Output Schema Validation Server:** Tests complex `outputSchema` definitions [mcp-servers/python/output_schema_test_server/pyproject.toml:1-10]().

Sources: [mcp-servers/go/benchmark-server/go.mod:1-5](), [mcp-servers/go/slow-time-server/go.mod:1-5](), [mcp-servers/python/output_schema_test_server/pyproject.toml:1-10]()

---

# Page: Reference

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/manage/api-usage.md](docs/docs/manage/api-usage.md)
- [mcpgateway/common/query_params.py](mcpgateway/common/query_params.py)
- [mcpgateway/routers/search.py](mcpgateway/routers/search.py)
- [tests/live_gateway/e2e/test_product_terminology_aliases.py](tests/live_gateway/e2e/test_product_terminology_aliases.py)
- [tests/unit/mcpgateway/routers/test_search_router.py](tests/unit/mcpgateway/routers/test_search_router.py)

</details>



This parent reference page provides high-level architectural and API summaries for the ContextForge AI Gateway, serving as the entry point to detailed technical child documentation. It covers the REST and MCP protocol surfaces, configuration structures, core database schemas, and common troubleshooting patterns.

- For complete endpoint specifications, see [API Reference](#7.1).
- For environment variables and deployment configuration, see [Configuration Reference](#7.2).
- For complete table definitions and migration history, see [Database Schema & Migrations](#7.3).
- For diagnostic guides and error resolution, see [Troubleshooting](#7.4).

---

## 7.1. API Reference

ContextForge exposes a rich set of REST APIs, unified search capabilities, and Model Context Protocol (MCP) endpoints. Endpoints handle entity management, authentication, and protocol bridging. For example, unified cross-entity search is exposed at `GET /v1/search` without requiring the admin dashboard gate [mcpgateway/routers/search.py:6-18](). 

The API supports product-terminology aliases for backward compatibility and flexibility; for instance, requests accept both `gateway_id` and `mcp_server_id` interchangeably across list filters and payloads [docs/docs/manage/api-usage.md:30-46](), [tests/live_gateway/e2e/test_product_terminology_aliases.py:6-11]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NS_Search["Unified Search API"]
        NS_MCP["MCP Protocol Gateway"]
        NS_Admin["Admin & Management API"]
    end

    subgraph "CodeEntitySpace"
        CE_Search["mcpgateway/routers/search.py:unified_search"]
        CE_MCP["mcpgateway/main.py:SessionManagerWrapper"]
        CE_Admin["mcpgateway/admin.py:admin_router"]
    end

    NS_Search --> CE_Search
    NS_MCP --> CE_MCP
    NS_Admin --> CE_Admin
```
*Figure 7.1: Bridging Natural Language API capabilities to code entities.*

Sources: [docs/docs/manage/api-usage.md:30-46](), [mcpgateway/routers/search.py:6-18](), [tests/live_gateway/e2e/test_product_terminology_aliases.py:6-11]()

For full request/response schemas, parameter validations, pagination methods, and authentication requirements, see [API Reference](#7.1).

---

## 7.2. Configuration Reference

Configuration is managed via Pydantic `BaseSettings`, allowing parameters to be supplied via environment variables or `.env` files. The system validates inputs at startup to ensure fail-fast security and correct operational bindings. 

Categories include core server settings, security keys (`JWT_SECRET_KEY`), SSRF protection controls, pagination limits, and feature flags like metrics enablement.

For an alphabetical listing of all environment variables, their types, default values, and usage examples, see [Configuration Reference](#7.2).

Sources: [mcpgateway/common/query_params.py:20-22]()

---

## 7.3. Database Schema & Migrations

The data layer is built using SQLAlchemy ORM models mapped to relational tables. Core entities include gateways, tools, servers, resources, prompts, agents, teams, and users [docs/docs/manage/api-usage.md:34-39](). Schema evolution is managed via Alembic migrations supporting structured table creation and referential integrity.

```mermaid
erDiagram
    subgraph NaturalLanguageSpace
        NL_Server["Virtual Server Entity"]
        NL_Gateway["MCP Gateway Entity"]
        NL_Tool["Federated Tool Entity"]
    end

    subgraph CodeEntitySpace
        CE_Server["mcpgateway/db.py:DbServer"]
        CE_Gateway["mcpgateway/db.py:DbGateway"]
        CE_Tool["mcpgateway/db.py:DbTool"]
    end

    NL_Server --> CE_Server
    NL_Gateway --> CE_Gateway
    NL_Tool --> CE_Tool

    CE_Server ||--o{ CE_Tool : "associations"
    CE_Gateway ||--o{ CE_Tool : "federates"
```
*Figure 7.2: Bridging domain database concepts to SQLAlchemy ORM models.*

Sources: [docs/docs/manage/api-usage.md:34-39]()

For complete table definitions, foreign key relationships, index structures, and migration history, see [Database Schema & Migrations](#7.3).

---

## 7.4. Troubleshooting

Operational issues—such as upstream connection failures, JWT token expiration, RBAC permission denials (e.g., missing `tools.read` permissions on completion endpoints), or database migration locks—can be diagnosed using structured logging, health probes (`/health`, `/ready`), and audit metrics [docs/docs/manage/api-usage.md:5-20]().

For common failure modes, debugging techniques, performance tuning steps, and step-by-step diagnostic workflows, see [Troubleshooting](#7.4).

Sources: [docs/docs/manage/api-usage.md:5-20]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/manage/api-usage.md](docs/docs/manage/api-usage.md)
- [docs/docs/testing/acceptance.md](docs/docs/testing/acceptance.md)
- [mcpgateway/api/v1/__init__.py](mcpgateway/api/v1/__init__.py)
- [mcpgateway/common/query_params.py](mcpgateway/common/query_params.py)
- [mcpgateway/main.py](mcpgateway/main.py)
- [mcpgateway/routers/mcp_servers_router.py](mcpgateway/routers/mcp_servers_router.py)
- [mcpgateway/routers/search.py](mcpgateway/routers/search.py)
- [mcpgateway/schemas.py](mcpgateway/schemas.py)
- [tests/live_gateway/e2e/test_gateway_test_stored_credential_authz.py](tests/live_gateway/e2e/test_gateway_test_stored_credential_authz.py)
- [tests/live_gateway/e2e/test_product_terminology_aliases.py](tests/live_gateway/e2e/test_product_terminology_aliases.py)
- [tests/live_gateway/sso/test_preprovisioned_idp_auth.py](tests/live_gateway/sso/test_preprovisioned_idp_auth.py)
- [tests/live_gateway/sso/test_sso_user_provisioning_api.py](tests/live_gateway/sso/test_sso_user_provisioning_api.py)
- [tests/unit/mcpgateway/routers/test_mcp_servers_router.py](tests/unit/mcpgateway/routers/test_mcp_servers_router.py)
- [tests/unit/mcpgateway/routers/test_mcp_servers_test_endpoint_authz.py](tests/unit/mcpgateway/routers/test_mcp_servers_test_endpoint_authz.py)
- [tests/unit/mcpgateway/routers/test_search_router.py](tests/unit/mcpgateway/routers/test_search_router.py)
- [tests/unit/mcpgateway/routers/test_sso_user_provisioning.py](tests/unit/mcpgateway/routers/test_sso_user_provisioning.py)
- [tests/unit/mcpgateway/test_main.py](tests/unit/mcpgateway/test_main.py)
- [tests/unit/mcpgateway/test_main_extended.py](tests/unit/mcpgateway/test_main_extended.py)

</details>



## Purpose and scope

This page describes the ContextForge HTTP API at the level supported by the source codebase: how routers are assembled, which API families are identified, how the Streamable HTTP MCP transport is implemented, and which request/response model families are visible. It provides technical detail on admin endpoints, MCP protocol endpoints, search, OAuth/auth endpoints, the versioned `/v1` API, request/response schemas, pagination rules, terminology aliases, and error-handling behaviors.

Sources: [mcpgateway/main.py:7-25](), [mcpgateway/api/v1/__init__.py:40-78]()

---

## Route architecture

`mcpgateway.main` is the FastAPI application entry point. It declares routers for protocol and administration, registers dependencies, and applies middleware [mcpgateway/main.py:7-25](). The v1 router factory, `build_v1_router`, delegates router composition to `_assemble_routers`; the same assembly function is used by the versioned and legacy mounts [mcpgateway/api/v1/__init__.py:40-61]().

The always-mounted router groups include protocol, tools, resources, prompts, gateways, roots, servers, metrics, tags, export/import, version, search, and observability metric summaries. The v1 factory mounts these under `/v1`; the gateway router receives a `/gateways` prefix and the server router a `/servers` prefix [mcpgateway/api/v1/__init__.py:80-117](). Compatibility aliases include `/mcp-servers` for gateways and `/virtual-servers` for servers, as verified by router tests [tests/unit/mcpgateway/test_api_v1.py:137-151]().

**Router assembly: names used in the codebase**

```mermaid
flowchart LR
    FastAPIApp["FastAPI application main.py"] --> BuildV1["build_v1_router api/v1/__init__.py"]
    BuildV1 --> AssembleRouters["_assemble_routers api/v1/__init__.py"]
    AssembleRouters --> protocol_router["protocol_router"]
    AssembleRouters --> tool_router["tool_router"]
    AssembleRouters --> resource_router["resource_router"]
    AssembleRouters --> prompt_router["prompt_router"]
    AssembleRouters --> gateway_router["gateway_router"]
    AssembleRouters --> server_router["server_router"]
    AssembleRouters --> export_import_router["export_import_router"]
    AssembleRouters --> a2a_router["a2a_router"]
    gateway_router --> V1Gateways["/v1/gateways"]
    gateway_router --> V1McpServers["/v1/mcp-servers"]
    server_router --> V1Servers["/v1/servers"]
    server_router --> V1VirtualServers["/v1/virtual-servers"]
```

Sources: [mcpgateway/api/v1/__init__.py:40-55](), [mcpgateway/api/v1/__init__.py:80-99](), [tests/unit/mcpgateway/test_api_v1.py:137-151]()

### Router groups and feature flags

| Router/API group | Mount behavior shown in the source |
|---|---|
| Protocol, tools, resources, prompts, gateways, roots, servers, metrics, tags, export/import | Always included by `_assemble_routers`. [mcpgateway/api/v1/__init__.py:80-91]() |
| Version and search | Always included. [mcpgateway/api/v1/__init__.py:94-108]() |
| Observability metrics summaries | Always included; disabled observability returns empty series. [mcpgateway/api/v1/__init__.py:110-117]() |
| Tool plugin bindings | Included when importable; an `ImportError` is caught. [mcpgateway/api/v1/__init__.py:119-129]() |
| A2A | Included only when `settings.mcpgateway_a2a_enabled` is true. [mcpgateway/api/v1/__init__.py:131-138]() |
| Full observability router | Included only when `settings.observability_enabled` is true. [mcpgateway/api/v1/__init__.py:140-147]() |
| Reverse proxy | Attempted only when `settings.mcpgateway_reverse_proxy_enabled` is true. [mcpgateway/api/v1/__init__.py:149-158]() |

Sources: [mcpgateway/api/v1/__init__.py:80-158]()

---

## MCP protocol routes and connectivity endpoints

The application supports MCP operations including initialize, ping, notify, complete, and sample, and exposes JSON-RPC, SSE, WebSocket, and Streamable HTTP transports [mcpgateway/main.py:7-25](), [mcpgateway/transports/streamablehttp_transport.py:6-15]().

Additionally, specialized endpoints under `/v1/mcp-servers` handle connectivity testing and protocol handshakes [mcpgateway/routers/mcp_servers_router.py:6-11]():
- `POST /v1/mcp-servers/test`: Tests MCP server or gateway connectivity via `check_mcp_server_connectivity` [mcpgateway/routers/mcp_servers_router.py:67-74]()
- `POST /v1/mcp-servers/test-handshake`: Tests whether an upstream URL speaks MCP via `check_mcp_server_handshake` [mcpgateway/routers/mcp_servers_router.py:113-130]()

**MCP request flow: transport-to-service bridge**

```mermaid
flowchart LR
    McpClient["MCP client"] --> StreamableHttpIngress["Streamable HTTP ingress streamablehttp_transport.py"]
    StreamableHttpIngress --> SessionManagerWrapper["SessionManagerWrapper"]
    SessionManagerWrapper --> ContextForgeMCPServer["ContextForgeMCPServer"]
    ContextForgeMCPServer --> ToolService["ToolService"]
    ContextForgeMCPServer --> ResourceService["ResourceService"]
    ContextForgeMCPServer --> PromptService["PromptService"]
    ContextForgeMCPServer --> PermissionService["PermissionService"]
    ToolService --> McpResult["MCP JSON-RPC result"]
    ResourceService --> McpResult
    PromptService --> McpResult
    McpResult --> McpClient
```

Sources: [mcpgateway/main.py:7-25](), [mcpgateway/transports/streamablehttp_transport.py:6-15](), [mcpgateway/routers/mcp_servers_router.py:6-11]()

---

## REST and administration API families

The v1 router factory identifies REST API families including tools, resources, prompts, gateways, roots, servers, metrics, tags, export/import, search, and A2A agents [mcpgateway/api/v1/__init__.py:40-78]().

### Terminology aliases

ContextForge supports dual product terminology for request bodies and filters, mapping legacy terms to modern aliases without breaking clients [docs/docs/manage/api-usage.md:30-46]():
- `gateway_id` and `mcp_server_id` can be used interchangeably in tool, resource, and prompt creation/update bodies, as well as query filters on `GET /tools`, `GET /resources`, `GET /prompts`, and `GET /v1/search` [docs/docs/manage/api-usage.md:34-37]()
- `server` and `virtual_server` are accepted as top-level keys in `POST /servers` and `POST /v1/virtual-servers` request bodies [docs/docs/manage/api-usage.md:38]()

**Natural-language API families mapped to code entities**

```mermaid
flowchart LR
    ManageGateway["Manage gateway connections"] --> gateway_router["gateway_router mcpgateway/routers/"]
    ManageServers["Manage virtual servers"] --> server_router["server_router mcpgateway/routers/"]
    ManageTools["Manage callable tools"] --> tool_router["tool_router mcpgateway/routers/"]
    ManageResources["Manage readable resources"] --> resource_router["resource_router mcpgateway/routers/"]
    ManagePrompts["Manage prompts"] --> prompt_router["prompt_router mcpgateway/routers/"]
    ManageRoots["Manage roots"] --> root_router["root_router mcpgateway/routers/"]
    ExportImport["Export and import configuration"] --> export_import_router["export_import_router mcpgateway/routers/"]
    A2AApis["Use Agent-to-Agent APIs"] --> a2a_router["a2a_router mcpgateway/routers/"]
    gateway_router --> V1Gateways["/v1/gateways /v1/mcp-servers"]
    server_router --> V1Servers["/v1/servers /v1/virtual-servers"]
    tool_router --> V1Tools["/v1/tools"]
    resource_router --> V1Resources["/v1/resources"]
    prompt_router --> V1Prompts["/v1/prompts"]
```

Sources: [mcpgateway/main.py:12-25](), [mcpgateway/api/v1/__init__.py:40-78](), [docs/docs/manage/api-usage.md:30-46]()

---

## Pagination and search

### Pagination Behavior
- Main API list endpoints return plain JSON arrays by default for backward compatibility. Appending `?include_pagination=true` returns cursor-based pagination metadata (`entities`, `nextCursor`) [docs/docs/manage/api-usage.md:126-155]().
- Admin API endpoints always return page-based pagination metadata (`data`, `pagination` with `total_items`, `page`, `per_page`, `total_pages`) [docs/docs/manage/api-usage.md:126-166]().

### Search Endpoint
- Routers expose search facilities (`/v1/search`) supporting filtering by `gateway_id` or `mcp_server_id` across indexed entities [docs/docs/manage/api-usage.md:37]().

Sources: [docs/docs/manage/api-usage.md:126-166]()

---

## OAuth, SSO, and authentication endpoints

The application integrates JWT and basic authentication, OAuth flows, user/token validation, RBAC middleware (`PermissionChecker`, `require_permission`), and token scoping middleware [mcpgateway/main.py:12-118](). Public endpoints include `/health` and `/ready`, while administrative and protocol routes enforce token-based bearer authentication and scope-based authorization checks.

Sources: [mcpgateway/main.py:12-118](), [docs/docs/manage/api-usage.md:116-122]()

---

## Request and response schemas

ContextForge uses Pydantic models defined in `mcpgateway.schemas` and `mcpgateway.common.models` for validation [mcpgateway/main.py:134-142](), [mcpgateway/schemas.py:6-15]().

| API domain | Schema families | Notes |
|---|---|---|
| Gateway / MCP Server | `GatewayCreate`, `GatewayRead`, `GatewayUpdate`, `AdminGatewayCreate` [tests/unit/mcpgateway/test_schemas.py:59-83]() | Validates upstream URLs and transport configuration. |
| Tool | `ToolCreate`, `ToolRead`, `ToolUpdate`, `AdminToolCreate` [tests/unit/mcpgateway/test_schemas.py:59-83]() | Includes input schemas, headers, and tool execution annotations. |
| Server / Virtual Server | `ServerCreate`, `ServerRead`, `ServerUpdate`, `ServerCreateRequest` [tests/unit/mcpgateway/test_schemas.py:59-83]() | Associates tools, resources, and prompts with virtual servers. |
| Resource | `ResourceCreate`, `ResourceRead`, `ResourceUpdate`, `ResourceContent` [tests/unit/mcpgateway/test_schemas.py:59-83]() | Supports text and blob resource contents with MIME types. |
| Prompt | `PromptCreate`, `PromptRead`, `PromptUpdate`, `PromptArgument` [tests/unit/mcpgateway/test_schemas.py:59-83]() | Defines prompt templates and dynamic arguments. |

Sources: [mcpgateway/schemas.py:6-15](), [tests/unit/mcpgateway/test_schemas.py:22-83]()

---

## API versioning and compatibility

`build_v1_router` assembles the versioned API under the `/v1` prefix, while legacy mounts provide unversioned paths as backward-compatibility aliases [mcpgateway/api/v1/__init__.py:6-24](). Tests verify both versioned prefixes (`/v1/mcp-servers`, `/v1/virtual-servers`) and legacy equivalents [tests/unit/mcpgateway/test_api_v1.py:101-151]().

Sources: [mcpgateway/api/v1/__init__.py:6-24](), [tests/unit/mcpgateway/test_api_v1.py:101-151]()

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [charts/mcp-stack/values.yaml](charts/mcp-stack/values.yaml)
- [docs/docs/manage/configuration.md](docs/docs/manage/configuration.md)
- [mcpgateway/config.py](mcpgateway/config.py)
- [tests/unit/mcpgateway/test_config.py](tests/unit/mcpgateway/test_config.py)

</details>



This page provides a comprehensive alphabetical reference and technical specification for all configuration options, environment variables, validation rules, and schema types used by the ContextForge API gateway and registry.

For guidance on deployment workflows, see [Configuration Management](). For database initialization, see [Database Bootstrap & Migrations](). For production security hardening, see [Production Security Checklist]().

---

## Configuration System Overview

ContextForge uses Pydantic Settings (`pydantic-settings>=2.14.0`) implemented in `mcpgateway.config.Settings` to handle type-safe configuration [mcpgateway/config.py:178-180](). Configuration values are parsed, normalized, and validated on startup, causing immediate fail-fast exceptions if security-critical or type constraints are violated.

### Configuration Precedence Order
1. **Environment Variables** (OS shell or container runtime environment).
2. **`.env` File** (Loaded via `SettingsConfigDict` in `mcpgateway/config.py`) [mcpgateway/config.py:178-180]().
3. **Field Defaults** (Hardcoded values inside the `Settings` class definition).
4. **Computed Defaults** (Generated dynamically via `@model_validator` or `@field_validator`).

Sources: [mcpgateway/config.py:178-180](), [.env.example:5-10]()

---

## Configuration Architecture

The following diagram maps natural language configuration categories to their respective code entities inside `mcpgateway/config.py` and downstream runtime components.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        EnvVars["EnvironmentVariables"]
        EnvFile["DotEnvFile"]
        FieldDefaults["PydanticFieldDefaults"]
    end

    subgraph "CodeEntitySpace"
        SettingsClass["mcpgateway.config.Settings"]
        NormalizeFunc["mcpgateway.config._normalize_env_list_vars"]
        FieldValidators["mcpgateway.config.Settings.field_validator"]
        ModelValidators["mcpgateway.config.Settings.model_validator"]
        EntropyCheck["mcpgateway._security_constants.calculate_entropy"]
    end

    subgraph "RuntimeComponents"
        FastAPIApp["mcpgateway.main.app"]
        SQLAlchemyEngine["sqlalchemy.create_engine"]
        RedisPool["redis.asyncio.ConnectionPool"]
    end

    EnvVars -->|"OS read"| NormalizeFunc
    EnvFile -->|"file parse"| NormalizeFunc
    FieldDefaults --> SettingsClass
    NormalizeFunc --> SettingsClass
    SettingsClass --> FieldValidators
    FieldValidators --> ModelValidators
    ModelValidators --> EntropyCheck
    EntropyCheck --> FastAPIApp
    SettingsClass --> SQLAlchemyEngine
    SettingsClass --> RedisPool
```
**Diagram: Mapping configuration sources to `mcpgateway.config.Settings` classes and validation functions**

Sources: [mcpgateway/config.py:91-132](), [mcpgateway/config.py:178-180]()

---

## Settings Class Organization

```mermaid
graph LR
    Settings["mcpgateway.config.Settings"]
    
    Settings --> Basic["Basic Settings<br/>app_name, host, port"]
    Settings --> Database["Database Settings<br/>database_url, db_pool_size"]
    Settings --> Auth["Authentication<br/>JWT, OAuth, SSO"]
    Settings --> Cache["Caching<br/>Redis, TTLs"]
    Settings --> Transport["Transport<br/>MCP protocols"]
    Settings --> Security["Security<br/>CSRF, SSRF, entropy"]

    Basic --> host["host: str"]
    Basic --> port["port: PositiveInt"]
    Database --> db["database_url: str"]
    Auth --> jwt["jwt_secret_key: SecretStr"]
    Cache --> cache["resource_cache_size: int"]
    Transport --> trans["transport_type: str"]
    Security --> csrf["csrf_enabled: bool"]
```
**Diagram: Subsystems within `mcpgateway.config.Settings`**

Sources: [mcpgateway/config.py:178-180]()

---

## Required Configuration (Security-Critical)

ContextForge enforces strict fail-fast validation for security-critical secrets. Missing values, empty strings, placeholders (`__REPLACE_ME__`), or weak values fail startup with a Pydantic `ValidationError`.

| Variable | Type | Default | Purpose & Action Required |
| :--- | :--- | :--- | :--- |
| `JWT_SECRET_KEY` | `SecretStr` | *(None — required)* | Signs JWT tokens. Generate via `make init-secrets-patch-env` [.env.example:49]() |
| `AUTH_ENCRYPTION_SECRET` | `SecretStr` | *(None — required)* | Encrypts stored credentials. Generate via `make init-secrets-patch-env` [.env.example:53]() |
| `BASIC_AUTH_USER` | `str` | `admin` | Username for Admin UI Basic Auth [docs/docs/manage/configuration.md:15]() |
| `BASIC_AUTH_PASSWORD` | `SecretStr` | `changeme` | Password for Admin UI Basic Auth (rejected if weak) [docs/docs/manage/configuration.md:16]() |
| `PLATFORM_ADMIN_EMAIL` | `str` | `admin@example.com` | Email for bootstrap admin user [docs/docs/manage/configuration.md:17]() |
| `PLATFORM_ADMIN_PASSWORD` | `SecretStr` | `changeme` | Password for bootstrap admin user (rejected if weak) [docs/docs/manage/configuration.md:18]() |
| `DEFAULT_USER_PASSWORD` | `SecretStr` | `changeme` | Default password for new users [docs/docs/manage/configuration.md:19]() |

Sources: [docs/docs/manage/configuration.md:7-20](), [.env.example:47-54]()

---

## Alphabetical Configuration Reference

### A

#### `ALLOW_PUBLIC_VISIBILITY`
- **Type**: `bool`
- **Default**: `true`
- **Description**: When `false`, creating entities with public visibility is blocked inside team scopes.
- Sources: [mcpgateway/config.py:31]()

#### `APP_NAME`
- **Type**: `str`
- **Default**: `"ContextForge"`
- **Description**: Gateway application title used in OpenAPI docs and headers.
- Sources: [mcpgateway/config.py:11]()

#### `AUTH_ENCRYPTION_SECRET`
- **Type**: `SecretStr`
- **Default**: *(none)*
- **Description**: Passphrase for encrypting sensitive values at rest. Required in all environments.
- Sources: [.env.example:51-53]()

#### `AUTH_REQUIRED`
- **Type**: `bool`
- **Default**: `true`
- **Description**: Enforces global authentication requirements across API routes.
- Sources: [mcpgateway/config.py:19]()

---

### B

#### `BASIC_AUTH_PASSWORD`
- **Type**: `SecretStr`
- **Default**: `changeme`
- **Description**: Password for HTTP Basic Authentication on administrative routes.
- Sources: [mcpgateway/config.py:16]()

#### `BASIC_AUTH_USER`
- **Type**: `str`
- **Default**: `admin`
- **Description**: Username for HTTP Basic Authentication.
- Sources: [mcpgateway/config.py:15]()

---

### C

#### `CSRF_COOKIE_HTTPONLY`
- **Type**: `bool`
- **Default**: `false`
- **Description**: Sets the `HttpOnly` attribute on the CSRF cookie. Setting to `false` allows client-side JavaScript to read the token for fetch headers.
- Sources: [.env.example:103]()

#### `CSRF_COOKIE_NAME`
- **Type**: `str`
- **Default**: `mcpgateway_csrf_token`
- **Description**: Cookie identifier name for CSRF protection.
- Sources: [.env.example:91]()

#### `CSRF_COOKIE_SAMESITE`
- **Type**: `str`
- **Default**: `Strict`
- **Description**: SameSite cookie policy attribute (`Strict`, `Lax`, or `None`).
- Sources: [.env.example:100]()

#### `CSRF_ENABLED`
- **Type**: `bool`
- **Default**: `true`
- **Description**: Enables Cross-Site Request Forgery middleware for state-changing HTTP requests.
- Sources: [.env.example:80]()

#### `CSRF_EXEMPT_PATHS`
- **Type**: `list[str]`
- **Default**: *(Internal default list)*
- **Description**: Explicit list of URL path prefixes exempt from CSRF validation. Overrides built-in defaults if specified.
- Sources: [.env.example:114-118]()

---

### D

#### `DATABASE_URL`
- **Type**: `str`
- **Default**: `sqlite:///./mcp.db`
- **Description**: SQLAlchemy database connection URL (supports `sqlite` and `postgresql+psycopg`).
- Sources: [mcpgateway/config.py:14]()

#### `DEFAULT_USER_PASSWORD`
- **Type**: `SecretStr`
- **Default**: `changeme`
- **Description**: Initial password assigned to users provisioned via email authentication.
- Sources: [docs/docs/manage/configuration.md:19]()

#### `DOCS_ALLOW_BASIC_AUTH`
- **Type**: `bool`
- **Default**: `false`
- **Description**: Permits HTTP Basic Authentication access to Swagger/Redoc endpoints.
- Sources: [mcpgateway/config.py:21]()

---

### E

#### `ENVIRONMENT`
- **Type**: `str`
- **Default**: `development`
- **Description**: Operating mode (`development`, `staging`, `production`) affecting cookie policies, CORS, and logging constraints.
- Sources: [.env.example:64]()

---

### F

#### `FORGE_CONTENT_TYPE`
- **Type**: `str`
- **Default**: `application/json`
- **Description**: Content-Type header used for downstream requests dispatched to Forge backends.
- Sources: [mcpgateway/config.py:136]()

---

### H

#### `HEALTH_CHECK_INTERVAL`
- **Type**: `int`
- **Default**: `300`
- **Description**: Interval in seconds between background health evaluations of upstream servers.
- Sources: [mcpgateway/config.py:26]()

#### `HOST`
- **Type**: `str`
- **Default**: `127.0.0.1`
- **Description**: Bind address interface for the Uvicorn ASGI server.
- Sources: [mcpgateway/config.py:12]()

---

### J

#### `JWT_SECRET_KEY`
- **Type**: `SecretStr`
- **Default**: *(none)*
- **Description**: Cryptographic secret used to sign and verify JWT authentication tokens. Required.
- Sources: [.env.example:47-49]()

---

### L

#### `LOG_LEVEL`
- **Type**: `str`
- **Default**: `INFO`
- **Description**: Global logging threshold (`DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL`).
- Sources: [mcpgateway/config.py:17]()

---

### P

#### `PLATFORM_ADMIN_EMAIL`
- **Type**: `str`
- **Default**: `admin@example.com`
- **Description**: Email address assigned to the bootstrapped platform administrator account.
- Sources: [docs/docs/manage/configuration.md:17]()

#### `PLATFORM_ADMIN_PASSWORD`
- **Type**: `SecretStr`
- **Default**: `changeme`
- **Description**: Initial password for the platform administrator account.
- Sources: [docs/docs/manage/configuration.md:18]()

#### `PORT`
- **Type**: `int`
- **Default**: `4444`
- **Description**: TCP port the ASGI server listens on.
- Sources: [mcpgateway/config.py:13]()

#### `PROMPT_CACHE_SIZE`
- **Type**: `int`
- **Default**: `100`
- **Description**: Maximum number of compiled MCP prompt templates retained in memory cache.
- Sources: [mcpgateway/config.py:25]()

---

### R

#### `REQUIRE_JTI`
- **Type**: `bool`
- **Default**: `true`
- **Description**: Mandates a unique `jti` claim in JWT payloads to support token blacklisting and revocation checks.
- Sources: [mcpgateway/config.py:28]()

#### `REQUIRE_TOKEN_EXPIRATION`
- **Type**: `bool`
- **Default**: `true`
- **Description**: Requires all parsed JWT tokens to include an explicit `exp` expiration claim.
- Sources: [mcpgateway/config.py:27]()

#### `REQUIRE_USER_IN_DB`
- **Type**: `bool`
- **Default**: `false`
- **Description**: Forces user identity verification against the database backend on every authenticated request.
- Sources: [mcpgateway/config.py:29]()

#### `RESOURCE_CACHE_SIZE`
- **Type**: `int`
- **Default**: `1000`
- **Description**: Maximum number of items stored in the resource cache.
- Sources: [mcpgateway/config.py:22]()

#### `RESOURCE_CACHE_TTL`
- **Type**: `int`
- **Default**: `3600`
- **Description**: Time-to-live expiration in seconds for cached resources.
- Sources: [mcpgateway/config.py:23]()

---

### S

#### `SKIP_SSL_VERIFY`
- **Type**: `bool`
- **Default**: `false`
- **Description**: Disables TLS certificate verification on outgoing client requests.
- Sources: [mcpgateway/config.py:18]()

---

### T

#### `TOOL_TIMEOUT`
- **Type**: `int`
- **Default**: `60`
- **Description**: Maximum execution timeout in seconds allowed for tool invocations.
- Sources: [mcpgateway/config.py:24]()

#### `TRANSPORT_TYPE`
- **Type**: `str`
- **Default**: `all`
- **Description**: Active Model Context Protocol (MCP) transport handlers enabled on the server (`sse`, `streamablehttp`, `http`, `stdio`, or `all`).
- Sources: [mcpgateway/config.py:20]()

---

### U

#### `UI_BASE_URL`
- **Type**: `HttpUrl`
- **Default**: *(unset)*
- **Description**: Base URL origin utilized when constructing browser links in email notifications and password resets.
- Sources: [docs/docs/manage/configuration.md:112]()

---

## Configuration Validation and Normalization Workflow

The validation process utilizes helper functions in `mcpgateway.config` to normalize environment payloads and verify entropy constraints.

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        EnvRaw["os.environ"] --> NormFunc["mcpgateway.config._normalize_env_list_vars"]
        NormFunc --> SettingsInit["mcpgateway.config.Settings.__init__"]
        SettingsInit --> ValCheck["mcpgateway.config.Settings.model_validator"]
        ValCheck --> EntropyFn["mcpgateway._security_constants.calculate_entropy"]
        EntropyFn --> FinalInstance["ValidatedSettingsInstance"]
    end
```
**Diagram: Validation and normalization flow inside `mcpgateway.config`**

Sources: [mcpgateway/config.py:91-132](), [mcpgateway/config.py:68-71]()

### Key Validation Functions
- `_normalize_env_list_vars`: Scans environment variables (e.g., `SSO_TRUSTED_DOMAINS`) and converts comma-separated strings or malformed arrays into valid JSON strings before Pydantic parsing [mcpgateway/config.py:91-132]().
- `calculate_entropy`: Evaluates randomness and Shannon entropy on secrets to reject weak or default development credentials in production contexts [mcpgateway/config.py:68-71]().

Sources: [mcpgateway/config.py:91-132](), [mcpgateway/config.py:68-71]()

---

# Page: Database Schema & Migrations

# Database Schema & Migrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mcpgateway/alembic/versions/e5c2a7b91f4d_add_tool_validation_policy.py](mcpgateway/alembic/versions/e5c2a7b91f4d_add_tool_validation_policy.py)
- [mcpgateway/db.py](mcpgateway/db.py)
- [mcpgateway/services/export_service.py](mcpgateway/services/export_service.py)
- [mcpgateway/services/import_service.py](mcpgateway/services/import_service.py)
- [tests/unit/mcpgateway/services/test_import_service.py](tests/unit/mcpgateway/services/test_import_service.py)

</details>



This document describes the database schema, migration system, and bootstrap process for ContextForge. It covers all SQLAlchemy models, table relationships, Alembic migration configuration, and the database initialization workflow.

For deployment-specific database configuration and tuning, see [mcpgateway/bootstrap_db.py:1-27](). For multi-tenancy isolation mechanisms, see [mcpgateway/services/team_management_service.py:1-15]().

---

## Database Schema Overview

ContextForge uses SQLAlchemy ORM with support for PostgreSQL and SQLite backends. The schema is organized into several functional groups: core MCP entities, multi-tenancy, authentication, RBAC, metrics, and observability.

All primary keys use 32-character hexadecimal UUIDs (stored as `VARCHAR(32)`) for cross-database compatibility and distributed system friendliness. String columns use `VARCHAR` for MySQL compatibility, and JSON columns are database-agnostic via SQLAlchemy's `JSON` type [mcpgateway/db.py:30-44]().

Sources: [mcpgateway/db.py:1-52]()

---

## Core Entity Tables

The core entities represent the MCP protocol objects (Gateways, Tools, Resources, Prompts) and the virtual grouping mechanism (Servers).

### Entity Relationship Diagram

```mermaid
erDiagram
    "DbGateway" ||--o{ "DbTool" : "discovers"
    "DbGateway" ||--o{ "DbResource" : "discovers"
    "DbGateway" ||--o{ "DbPrompt" : "discovers"
    "DbGateway" }o--|| "EmailTeam" : "scoped to"
    
    "DbServer" ||--o{ "server_tool_association" : "bundles"
    "DbServer" ||--o{ "server_resource_association" : "bundles"
    "DbServer" ||--o{ "server_prompt_association" : "bundles"
    "DbServer" }o--|| "EmailTeam" : "scoped to"
    
    "server_tool_association" }o--|| "DbTool" : "includes"
    "server_resource_association" }o--|| "DbResource" : "includes"
    "server_prompt_association" }o--|| "DbPrompt" : "includes"
    
    "DbTool" }o--|| "DbGateway" : "registered from"
    "DbTool" }o--|| "EmailTeam" : "scoped to"
    
    "DbResource" }o--|| "DbGateway" : "registered from"
    "DbResource" }o--|| "EmailTeam" : "scoped to"
    
    "DbPrompt" }o--|| "DbGateway" : "registered from"
    "DbPrompt" }o--|| "EmailTeam" : "scoped to"
    
    "DbA2AAgent" }o--|| "EmailTeam" : "scoped to"
    
    "DbGateway" {
        string id PK
        string name UK
        string slug UK
        string url
        string transport
        string visibility
        boolean enabled
        boolean reachable
        json capabilities
        json oauth_config
        string team_id FK
        json tags
        string tool_validation_policy
    }
    
    "DbServer" {
        string id PK
        string name UK
        string slug UK
        string visibility
        boolean enabled
        string team_id FK
        json tags
    }
    
    "DbTool" {
        string id PK
        string name UK
        string slug UK
        json input_schema
        string visibility
        boolean enabled
        string gateway_id FK
        string team_id FK
        json annotations
        json tags
        string tool_validation_policy
        string validation_refusal
    }

    "DbResource" {
        string id PK
        string uri UK
        string name
        string visibility
        boolean enabled
        string gateway_id FK
        string team_id FK
        json tags
    }

    "DbPrompt" {
        string id PK
        string name UK
        string template
        string visibility
        boolean enabled
        string gateway_id FK
        string team_id FK
        json tags
    }
```
Sources: [mcpgateway/db.py:669-1159](), [mcpgateway/db.py:815-935](), [mcpgateway/alembic/versions/e4fc04d1a442_add_annotations_to_tables.py:28-49](), [mcpgateway/alembic/versions/e75490e949b1_add_improved_status_to_tables.py:41-67](), [mcpgateway/alembic/versions/cc7b95fec5d9_add_tags_support_to_all_entities.py:39-52](), [mcpgateway/alembic/versions/e5c2a7b91f4d_add_tool_validation_policy.py:32-35]()

### Gateway Table (`DbGateway`)

The `DbGateway` table stores federated MCP server registrations. Each gateway represents an external MCP server discovered via SSE, HTTP, or STDIO transport [mcpgateway/services/gateway_service.py:9-14]().

**Key Columns:**
- `id`: 32-char hex UUID primary key [mcpgateway/db.py:672-673]().
- `name`: Unique gateway name [mcpgateway/db.py:674-675]().
- `slug`: URL-friendly identifier derived from name [mcpgateway/db.py:676-677]().
- `url`: Base URL for the MCP server [mcpgateway/db.py:678-679]().
- `transport`: Transport type (`sse`, `http`, `streamable_http`) [mcpgateway/db.py:681-682]().
- `capabilities`: JSON object storing server capabilities [mcpgateway/db.py:689-690]().
- `oauth_config`: Encrypted OAuth configuration for authenticated access [mcpgateway/db.py:691-692]().
- `visibility`: Scoping level (`public`, `team`, `private`) [mcpgateway/db.py:706-707]().
- `enabled`: Soft-delete flag [mcpgateway/db.py:708-709](), [mcpgateway/alembic/versions/e75490e949b1_add_improved_status_to_tables.py:58-60]().
- `reachable`: Health check status [mcpgateway/db.py:710-711](), [mcpgateway/alembic/versions/e75490e949b1_add_improved_status_to_tables.py:63-65]().
- `team_id`: Foreign key to `EmailTeam` [mcpgateway/db.py:712-713]().
- `tags`: JSON array of strings for categorization and filtering [mcpgateway/alembic/versions/cc7b95fec5d9_add_tags_support_to_all_entities.py:49-52]().
- `tool_validation_policy`: CEL expression determining whether tools under this gateway may be registered [mcpgateway/alembic/versions/e5c2a7b91f4d_add_tool_validation_policy.py:32-35]().

Sources: [mcpgateway/db.py:669-813](), [mcpgateway/alembic/versions/e75490e949b1_add_improved_status_to_tables.py:58-65](), [mcpgateway/alembic/versions/cc7b95fec5d9_add_tags_support_to_all_entities.py:49-52](), [mcpgateway/alembic/versions/e5c2a7b91f4d_add_tool_validation_policy.py:32-35]()

### Server Table (`DbServer`)

The `DbServer` table implements virtual server bundles that group arbitrary tools, resources, and prompts from multiple gateways into a single logical MCP server [mcpgateway/services/server_service.py:9-12]().

**Key Columns:**
- `id`: 32-char hex UUID primary key [mcpgateway/db.py:818-819]().
- `name`: Unique server name [mcpgateway/db.py:820-821]().
- `slug`: URL-friendly identifier [mcpgateway/db.py:822-823]().
- `visibility`: Scoping level (`public`, `team`, `private`) [mcpgateway/db.py:837-838]().
- `enabled`: Soft-delete flag [mcpgateway/db.py:839-840]().
- `team_id`: Foreign key to `EmailTeam` [mcpgateway/db.py:841-842]().
- `tags`: JSON array of strings for categorization and filtering [mcpgateway/alembic/versions/cc7b95fec5d9_add_tags_support_to_all_entities.py:49-52]().

**Many-to-Many Relationships:**
- `tools`: Related through `server_tool_association` [mcpgateway/db.py:863-867]().
- `resources`: Related through `server_resource_association` [mcpgateway/db.py:873-877]().
- `prompts`: Related through `server_prompt_association` [mcpgateway/db.py:883-887]().

Sources: [mcpgateway/db.py:815-935](), [mcpgateway/services/server_service.py:58-89](), [mcpgateway/alembic/versions/cc7b95fec5d9_add_tags_support_to_all_entities.py:49-52]()

### Tool Table (`DbTool`)

The `DbTool` table stores MCP tool registrations. Tools can be discovered from gateways or manually registered as REST/gRPC/A2A integrations [mcpgateway/services/tool_service.py:8-15]().

**Key Columns:**
- `id`: 32-char hex UUID primary key [mcpgateway/db.py:940-941]().
- `name`: Unique tool name [mcpgateway/db.py:942-943]().
- `input_schema`: JSON Schema for tool arguments validation [mcpgateway/db.py:961-962]().
- `integration_type`: Type of tool (`MCP`, `REST`, `gRPC`, `A2A`) [mcpgateway/db.py:967-968]().
- `gateway_id`: Foreign key to `DbGateway` [mcpgateway/db.py:1010-1011]().
- `annotations`: JSON object for additional metadata [mcpgateway/alembic/versions/e4fc04d1a442_add_annotations_to_tables.py:45-46]().
- `enabled`: Soft-delete flag [mcpgateway/alembic/versions/e75490e949b1_add_improved_status_to_tables.py:44-46]().
- `reachable`: Health check status [mcpgateway/alembic/versions/e75490e949b1_add_improved_status_to_tables.py:49-51]().
- `tags`: JSON array of strings for categorization and filtering [mcpgateway/alembic/versions/cc7b95fec5d9_add_tags_support_to_all_entities.py:49-52]().
- `tool_validation_policy`: CEL expression overriding gateway policy for tool registration [mcpgateway/alembic/versions/e5c2a7b91f4d_add_tool_validation_policy.py:32-35]().
- `validation_refusal`: Reason why the policy refused a discovered tool, keeping it disabled while set [mcpgateway/alembic/versions/e5c2a7b91f4d_add_tool_validation_policy.py:32-35]().

Sources: [mcpgateway/db.py:937-1159](), [mcpgateway/alembic/versions/e4fc04d1a442_add_annotations_to_tables.py:45-46](), [mcpgateway/alembic/versions/e75490e949b1_add_improved_status_to_tables.py:44-51](), [mcpgateway/alembic/versions/cc7b95fec5d9_add_tags_support_to_all_entities.py:49-52](), [mcpgateway/alembic/versions/e5c2a7b91f4d_add_tool_validation_policy.py:32-35]()

### Resource Table (`DbResource`)

The `DbResource` table stores MCP resource registrations. Resources are data assets that tools can operate on.

**Key Columns:**
- `id`: Integer primary key [mcpgateway/alembic/versions/b77ca9d2de7e_uuid_pk_and_slug_refactor.py:112]().
- `uri`: Unique identifier for the resource [mcpgateway/alembic/versions/b77ca9d2de7e_uuid_pk_and_slug_refactor.py:113]().
- `name`: Display name of the resource [mcpgateway/alembic/versions/b77ca9d2de7e_uuid_pk_and_slug_refactor.py:114]().
- `gateway_id`: Foreign key to `DbGateway` [mcpgateway/alembic/versions/b77ca9d2de7e_uuid_pk_and_slug_refactor.py:124-125]().
- `tags`: JSON array of strings for categorization and filtering [mcpgateway/alembic/versions/cc7b95fec5d9_add_tags_support_to_all_entities.py:49-52]().

Sources: [mcpgateway/alembic/versions/b77ca9d2de7e_uuid_pk_and_slug_refactor.py:111-131](), [mcpgateway/alembic/versions/cc7b95fec5d9_add_tags_support_to_all_entities.py:49-52]()

### Prompt Table (`DbPrompt`)

The `DbPrompt` table stores MCP prompt registrations. Prompts are templates for generating text, often used with LLMs.

**Key Columns:**
- `id`: Integer primary key [mcpgateway/alembic/versions/b77ca9d2de7e_uuid_pk_and_slug_refactor.py:93]().
- `name`: Unique name of the prompt [mcpgateway/alembic/versions/b77ca9d2de7e_uuid_pk_and_slug_refactor.py:94]().
- `template`: The prompt template text [mcpgateway/alembic/versions/b77ca9d2de7e_uuid_pk_and_slug_refactor.py:96]().
- `argument_schema`: JSON Schema for prompt arguments [mcpgateway/alembic/versions/b77ca9d2de7e_uuid_pk_and_slug_refactor.py:98]().
- `gateway_id`: Foreign key to `DbGateway` [mcpgateway/alembic/versions/b77ca9d2de7e_uuid_pk_and_slug_refactor.py:102-103]().
- `tags`: JSON array of strings for categorization and filtering [mcpgateway/alembic/versions/cc7b95fec5d9_add_tags_support_to_all_entities.py:49-52]().

Sources: [mcpgateway/alembic/versions/b77ca9d2de7e_uuid_pk_and_slug_refactor.py:92-109](), [mcpgateway/alembic/versions/cc7b95fec5d9_add_tags_support_to_all_entities.py:49-52]()

---

## Multi-Tenancy & Authentication

ContextForge implements team-based isolation and multi-factor authentication storage.

### Team and User Diagram

```mermaid
erDiagram
    "EmailTeam" ||--o{ "EmailTeamMember" : "has members"
    "EmailUser" ||--o{ "EmailTeamMember" : "belongs to"
    "EmailUser" ||--o{ "EmailApiToken" : "owns"
    
    "EmailTeam" {
        string id PK
        string name UK
        string owner_email FK
    }
    
    "EmailTeamMember" {
        string team_id FK
        string user_email FK
        string role
    }
    
    "EmailUser" {
        string email PK
        string password_hash
        boolean is_admin
    }
    
    "EmailApiToken" {
        string id PK
        string token_hash UK
        json scopes
    }
```
Sources: [mcpgateway/db.py:2014-2211]()

### Multi-Tenancy Tables

- **`EmailTeam`**: Implements isolation boundaries. Each user has a personal team where `id == user.email` [mcpgateway/db.py:2090-2146]().
- **`EmailTeamMember`**: Maps users to teams with roles (`owner`, `admin`, `member`) [mcpgateway/db.py:2148-2211]().
- **`EmailUser`**: Stores accounts with Argon2id hashes [mcpgateway/db.py:2014-2052]().

### Authentication Tables

- **`EmailApiToken`**: Stores SHA-256 hashes of long-lived API tokens and their associated scopes [mcpgateway/db.py:2054-2088]().
- **`TokenRevocation`**: A blacklist for JWT `jti` claims to handle immediate logout and token invalidation [mcpgateway/db.py:2309-2350]().
- **`OAuthToken`**: Stores encrypted access/refresh tokens for upstream gateways [mcpgateway/db.py:2485-2529]().

---

## Metrics & Observability

ContextForge tracks performance at high resolution, utilizing hourly rollups for long-term trends.

### Metrics Flow Diagram

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        UserReq["User requests Tool Execution"]
    end

    subgraph "Code Entity Space"
        ToolSvc["ToolService.invoke_tool()"]
        MetricsBuf["MetricsBufferService.add_metric()"]
        RawDB["DbToolMetric Table"]
        RollupTask["Rollup Background Task"]
        HourlyDB["DbToolMetricsHourly Table"]
    end

    UserReq --> ToolSvc
    ToolSvc --> MetricsBuf
    MetricsBuf --> RawDB
    RawDB --> RollupTask
    RollupTask --> HourlyDB
```
Sources: [mcpgateway/services/tool_service.py:144-148](), [mcpgateway/db.py:1573-1687]()

### Metrics Tables

- **`ToolMetric` / `ResourceMetric`**: Individual execution records including `response_time_ms` and `success` status [mcpgateway/db.py:1573-1622]().
- **`ToolMetricsHourly`**: Aggregated statistics (p50, p90, p99 latencies) per hour [mcpgateway/db.py:1624-1687]().
- **`ObservabilityTrace` / `ObservabilitySpan`**: Stores OpenTelemetry-compatible trace data for deep request inspection [mcpgateway/db.py:2744-2851]().

---

## Migration System

Migrations are managed via Alembic and executed during the bootstrap phase.

### Migration Strategy Diagram

```mermaid
flowchart TD
    Start["bootstrap_db.py main()"]
    Lock["Acquire Advisory Lock"]
    CheckDB["Check alembic_version"]
    RunMig["Alembic upgrade head"]
    Seed["Seed Default Roles/Admin"]
    Release["Release Advisory Lock"]

    Start --> Lock
    Lock --> CheckDB
    CheckDB --> RunMig
    RunMig --> Seed
    Seed --> Release
```
Sources: [mcpgateway/bootstrap_db.py:1-524]()

### Alembic Configuration

The Alembic environment is configured in `mcpgateway/alembic/env.py` [mcpgateway/alembic/env.py:1-41](). It lazily imports SQLAlchemy metadata from `mcpgateway.db.Base.metadata` and the database URL from `mcpgateway.config.settings` to avoid side effects during non-migration operations [mcpgateway/alembic/env.py:56-62](), [mcpgateway/alembic/env.py:124-135](), [mcpgateway/alembic/env.py:137-150]().

Sources: [mcpgateway/alembic/env.py:1-219]()

### Migration History

The following is a chronological list of Alembic revisions:

1.  **`b77ca9d2de7e_uuid_pk_and_slug_refactor`**: Initial schema creation, establishing core tables like `gateways`, `mcp_sessions`, `servers`, `mcp_messages`, `prompts`, `resources`, `server_metrics`, and `tools`. It also sets up UUID primary keys and unique slug constraints [mcpgateway/alembic/versions/b77ca9d2de7e_uuid_pk_and_slug_refactor.py:6-37]().
2.  **`e4fc04d1a442_add_annotations_to_tables`**: Adds an `annotations` JSON column to the `tools` table [mcpgateway/alembic/versions/e4fc04d1a442_add_annotations_to_tables.py:6-49]().
3.  **`e75490e949b1_add_improved_status_to_tables`**: Renames the `is_active` column to `enabled` and adds a new `reachable` boolean column in both the `tools` and `gateways` tables [mcpgateway/alembic/versions/e75490e949b1_add_improved_status_to_tables.py:6-67]().
4.  **`cc7b95fec5d9_add_tags_support_to_all_entities`**: Introduces a `tags` JSON column to `tools`, `resources`, `prompts`, `servers`, and `gateways` tables along with indexes [mcpgateway/alembic/versions/cc7b95fec5d9_add_tags_support_to_all_entities.py:6-65]().
5.  **`9c45d2e63bc0_merge_plugin_bindings_and_token_`**: Merge revision resolving divergent migration paths [mcpgateway/alembic/versions/9c45d2e63bc0_merge_plugin_bindings_and_token_.py:6-11]().
6.  **`e5c2a7b91f4d_add_tool_validation_policy`**: Adds `tool_validation_policy` to gateways and tools, and `validation_refusal` to tools for CEL-based validation policies [mcpgateway/alembic/versions/e5c2a7b91f4d_add_tool_validation_policy.py:12-35]().

Sources:
- [mcpgateway/alembic/versions/b77ca9d2de7e_uuid_pk_and_slug_refactor.py:1-273]()
- [mcpgateway/alembic/versions/e4fc04d1a442_add_annotations_to_tables.py:1-71]()
- [mcpgateway/alembic/versions/e75490e949b1_add_improved_status_to_tables.py:1-102]()
- [mcpgateway/alembic/versions/cc7b95fec5d9_add_tags_support_to_all_entities.py:1-97]()
- [mcpgateway/alembic/versions/9c45d2e63bc0_merge_plugin_bindings_and_token_.py:1-28]()
- [mcpgateway/alembic/versions/e5c2a7b91f4d_add_tool_validation_policy.py:1-64]()

### Advisory Locking

To prevent race conditions in distributed environments (e.g., multiple Kubernetes pods starting at once), `bootstrap_db.py` uses advisory locks [mcpgateway/bootstrap_db.py:143-206]():
- **PostgreSQL**: `pg_try_advisory_lock(42424242424242)` [mcpgateway/bootstrap_db.py:164-198]().
- **SQLite**: Fallback to local `FileLock` on `mcpgateway_migration.lock` [mcpgateway/bootstrap_db.py:200-205]().

Sources: [mcpgateway/bootstrap_db.py:1-63]()

### Connection Pooling

The system optimizes database connections based on the detected backend [mcpgateway/db.py:65-115]():
- **SQLite**: Configured with `check_same_thread=False` and specific pool sizes [mcpgateway/db.py:108-110](), [mcpgateway/db.py:142-162]().
- **PostgreSQL**: Enables TCP keep-alives and `prepare_threshold` for optimized statement execution [mcpgateway/db.py:84-94]().
- **General**: Uses `QueuePool` with `pool_pre_ping=True` for liveness checks [mcpgateway/db.py:150-151]().

Sources: [mcpgateway/db.py:123-162]()

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/faq/index.md](docs/docs/faq/index.md)
- [docs/docs/manage/observability/opentelemetry.md](docs/docs/manage/observability/opentelemetry.md)
- [docs/docs/manage/proxy.md](docs/docs/manage/proxy.md)
- [docs/docs/manage/upgrade.md](docs/docs/manage/upgrade.md)
- [docs/docs/overview/passthrough.md](docs/docs/overview/passthrough.md)
- [mcpgateway/services/gateway_service.py](mcpgateway/services/gateway_service.py)
- [mcpgateway/services/metrics.py](mcpgateway/services/metrics.py)
- [mcpgateway/utils/passthrough_headers.py](mcpgateway/utils/passthrough_headers.py)
- [mcpgateway/utils/sandbox_pool.py](mcpgateway/utils/sandbox_pool.py)
- [plugins/webhook_notification/webhook_notification.py](plugins/webhook_notification/webhook_notification.py)
- [tests/unit/mcpgateway/plugins/plugins/webhook_notification/test_webhook_notification.py](tests/unit/mcpgateway/plugins/plugins/webhook_notification/test_webhook_notification.py)
- [tests/unit/mcpgateway/services/test_gateway_service.py](tests/unit/mcpgateway/services/test_gateway_service.py)
- [tests/unit/mcpgateway/services/test_gateway_service_helpers.py](tests/unit/mcpgateway/services/test_gateway_service_helpers.py)
- [tests/unit/mcpgateway/utils/test_verify_credentials_uuid.py](tests/unit/mcpgateway/utils/test_verify_credentials_uuid.py)

</details>



This page provides comprehensive technical troubleshooting, diagnostic procedures, and solutions for common issues encountered when deploying, configuring, and operating ContextForge. It covers connection failures, authentication and authorization errors, HTTP header passthrough edge cases, sandbox execution overruns, database migration problems, performance optimization, and debugging techniques across all subsystems.

Sources: `docs/docs/faq/index.md:1-400` [docs/docs/faq/index.md:1-399](), `mcpgateway/services/gateway_service.py:1-45` [mcpgateway/services/gateway_service.py:1-45]()

## Diagnostic Endpoints

ContextForge provides built-in diagnostic capabilities through the `/version`, `/health`, and `/ready` endpoints. The `/version` endpoint, managed via `mcpgateway/main.py`, provides a comprehensive snapshot of system state, environment configuration, and database connectivity.

### System Diagnostics Flow

```mermaid
graph TB
    Client[""Client Request<br/>GET /version""]
    Auth[""get_current_user()<br/>mcpgateway.auth""]
    Router[""FastAPI App<br/>mcpgateway.main""]
    
    subgraph "Data Collection"
        DBCheck[""db_isready check<br/>SQLAlchemy SELECT 1""]
        RedisCheck[""redis_isready check<br/>Redis PING""]
        SysMetrics[""get_system_stats()<br/>mcpgateway.admin""]
    end
    
    subgraph "Response Formatters"
        JSONResp[""JSONResponse<br/>mcpgateway.main""]
        HTMLResp[""admin_ui templates<br/>mcpgateway.admin""]
    end
    
    Client --> Auth
    Auth --> Router
    Router --> DBCheck
    Router --> RedisCheck
    Router --> SysMetrics
    
    DBCheck --> JSONResp
    RedisCheck --> JSONResp
    SysMetrics --> HTMLResp
    
    JSONResp --> Client
    HTMLResp --> Client
```
Sources: `mcpgateway/main.py:140-144` [mcpgateway/main.py:140-144](), `mcpgateway/admin.py:232-240` [mcpgateway/admin.py:232-240](), `smoketest.py:11-12` [smoketest.py:11-12]()

### Accessing Diagnostics

```bash
# JSON format (API clients)
curl -H "Authorization: Bearer $TOKEN" http://localhost:4444/version | jq

# Health check (unauthenticated)
curl -s http://localhost:4444/health | jq

# Readiness check (unauthenticated)
curl -s http://localhost:4444/ready | jq
```
Sources: `mcpgateway/main.py:140-141` [mcpgateway/main.py:140-141](), `smoketest.py:11-12` [smoketest.py:11-12]()

---

## Connection Issues

### Database Connection Failures

#### Symptoms
- `sqlalchemy.exc.OperationalError`: Could not connect to server or connection refused.
- `IntegrityError`: Unique constraint violations during bootstrap or import.
- `sqlite3.OperationalError`: Disk I/O error or database is locked.

#### Diagnostic and Readiness Logic
ContextForge includes a dedicated utility `mcpgateway/utils/db_isready.py` to wait for database availability during startup. It uses exponential backoff with jitter to prevent "thundering herd" issues.

```mermaid
graph TD
    Start[""Service Startup""]
    WaitDB[""db_isready.py<br/>wait_for_db_ready()""]
    Check[""SELECT 1<br/>via SQLAlchemy engine""]
    Backoff[""Exponential Backoff<br/>(2s -> 4s -> 8s -> 16s -> 30s)""]
    Jitter[""Random Jitter<br/>±25%""]
    
    Start --> WaitDB
    WaitDB --> Check
    Check -- "Failure" --> Backoff
    Backoff --> Jitter
    Jitter --> Check
    Check -- "Success" --> AppStart[""FastAPI Startup""]
```
Sources: `mcpgateway/utils/db_isready.py:8-35` [mcpgateway/utils/db_isready.py:8-35](), `mcpgateway/utils/db_isready.py:155-160` [mcpgateway/utils/db_isready.py:155-160]()

#### Solutions
1. **Wait for DB:** Use `python3 -m mcpgateway.utils.db_isready` in your entrypoint scripts to ensure the database is up before the application starts [mcpgateway/utils/db_isready.py:57-58]().
2. **Redacted Logging:** When debugging connection strings, `db_isready` automatically redacts credentials in log outputs [mcpgateway/utils/db_isready.py:33-34]().
3. **Migration Errors & Permissions:** Ensure `DATABASE_URL` is correctly configured. For SQLite deployments, verify that the runtime user has write permissions on the directory containing `mcp.db` [mcpgateway/config.py:15-16]().

Sources: `mcpgateway/utils/db_isready.py:1-60` [mcpgateway/utils/db_isready.py:1-60](), `mcpgateway/config.py:15-16` [mcpgateway/config.py:15-16]()

### Redis Connection Failures

#### Symptoms
- `redis.exceptions.ConnectionError`: Connection refused or timed out.
- Performance degradation when using Redis-backed session management, token exchange caching, or gateway federation caches.

#### Solution
Verify `REDIS_URL` configuration and execute the readiness helper script:
```bash
python3 -m mcpgateway.utils.redis_isready --redis-url "redis://localhost:6379/0"
```
Sources: `tests/unit/mcpgateway/utils/test_redis_isready.py:103-117` [tests/unit/mcpgateway/utils/test_redis_isready.py:103-117]()

---

## Authentication & Authorization Failures

### JWT, UUID Sub Resolution, and CSRF Issues

#### Symptoms
- `401 Unauthorized`: Invalid `Authorization` header, unknown user sub, or expired token.
- `403 Forbidden`: CSRF token mismatch on state-changing operations (POST/PUT/DELETE) or team role rejection.

#### Security Enforcement & CSRF Flow (Natural Language to Code Entity Space)
The system enforces CSRF protection for all non-safe HTTP methods, validating request headers and mapping UUID subject claims against `EmailUser` records via `verify_credentials` [tests/unit/mcpgateway/utils/test_verify_credentials_uuid.py:26-45]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserAction[""User clicks Delete Server or submits form""]
        AuthError[""HTTP 401/403 Invalid Credentials or CSRF Mismatch""]
    end

    subgraph "Code Entity Space"
        HTMX[""htmx:configRequest<br/>admin.html""]
        CSRF[""CSRF_TOKEN_NAME<br/>.env.example""]
        AuthCtx[""verify_credentials()<br/>mcpgateway.utils.verify_credentials""]
        UserLookup["""_get_user_by_email_sync()<br/>_get_email_by_id_sync()<br/>mcpgateway.auth""]
        Login[""admin_login_handler()<br/>mcpgateway.admin""]
    end

    UserAction --> HTMX
    HTMX -- "Adds X-CSRF-Token" --> CSRF
    CSRF --> AuthCtx
    AuthCtx -- "Resolves UUID sub" --> UserLookup
    UserLookup -- "Failure / Revoked" --> AuthError
    AuthError --> Login
```
Sources: `tests/unit/mcpgateway/utils/test_verify_credentials_uuid.py:26-45` [tests/unit/mcpgateway/utils/test_verify_credentials_uuid.py:26-45](), `mcpgateway/auth_context.py:78-83` [mcpgateway/auth_context.py:78-83]()

#### Solutions
1. **CSRF Configuration:** Ensure `CSRF_TRUSTED_ORIGINS` includes your deployment proxy domain [docs/docs/faq/index.md:63-64]().
2. **Secret Rotation:** Changing `JWT_SECRET_KEY` invalidates existing sessions. Ensure `AUTH_ENCRYPTION_SECRET` is configured consistently across all cluster replicas [docs/docs/faq/index.md:20-26]().
3. **UUID Subject Resolution:** For API tokens using UUID subject identifiers, verify that database sync functions (`_get_email_by_id_sync` / `_get_user_by_email_sync`) successfully map the identifier when `require_user_in_db=true` [tests/unit/mcpgateway/utils/test_verify_credentials_uuid.py:104-135]().

Sources: `tests/unit/mcpgateway/utils/test_verify_credentials_uuid.py:26-145` [tests/unit/mcpgateway/utils/test_verify_credentials_uuid.py:26-145]()

### OAuth Failures

#### Symptoms
- "Invalid or expired state parameter - possible replay attack"
- `400 Bad Request` during OAuth callback processing.
- Failure to fetch tools or communicate with backing gateways after OAuth completion due to invalid token grants.

#### OAuth State Management Flow
The OAuth state parameter is signed and bound to session storage via `OAuthManager` to prevent CSRF and replay attacks during PKCE code exchanges.

```mermaid
graph TD
    User[("User")]
    ContextForge[""ContextForge<br/>(oauth_router.py)""]
    OAuthProvider[""OAuth Provider""]
    StateStore[""State Store<br/>(Redis/DB/Memory)""]

    User -- "1. GET /oauth/authorize/{gateway_id}" --> ContextForge
    ContextForge -- "2. Generate PKCE & State (JSON + HMAC)<br/>Store in StateStore" --> StateStore
    ContextForge -- "3. Redirect to Provider with state + code_challenge" --> User
    User -- "4. User authenticates" --> OAuthProvider
    OAuthProvider -- "5. Redirect to /oauth/callback?code=xxx&state=xxx" --> ContextForge
    ContextForge -- "6. Validate state (signature, expiration, usage)<br/>Retrieve code_verifier" --> StateStore
    ContextForge -- "7. Exchange code + code_verifier for tokens" --> OAuthProvider
```
Sources: `docs/docs/manage/oauth-troubleshooting.md:16-53` [docs/docs/manage/oauth-troubleshooting.md:16-53](), `mcpgateway/routers/oauth_router.py:8-11` [mcpgateway/routers/oauth_router.py:8-11]()

#### Solutions
1. **Time Synchronization:** Ensure system clocks across ContextForge nodes and OAuth providers are tightly synchronized.
2. **Consistent Secrets:** Ensure `AUTH_ENCRYPTION_SECRET` is identical across clustered instances validating signed OAuth state tokens.
3. **Redis Fallback:** If Redis is down, `OAuthManager` falls back to in-memory storage, which causes state validation failures across multiple load-balanced gateway containers [mcpgateway/services/oauth_manager.py:94-96]().

Sources: `mcpgateway/services/oauth_manager.py:58-96` [mcpgateway/services/oauth_manager.py:58-96]()

---

## HTTP Header Passthrough Issues

### Symptoms
- `PassthroughHeadersError` or ignored client headers during tool invocation.
- Upstream authentication failure when gateway-managed auth conflicts with `Authorization` headers.

### Header Validation & Denylist Enforcement (Natural Language to Code Entity Space)
ContextForge enforces strict security policies on inbound header passthrough. Certain protocol-level headers are permanently blocked via `_INBOUND_PASSTHROUGH_DENYLIST`, and header names are validated against `HEADER_NAME_REGEX` [mcpgateway/utils/passthrough_headers.py:49-78]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        ClientReq[""Client Request with X-Tenant-Id & Authorization""]
        SecurityViolation[""Header Dropped or Sanitized""]
    end

    subgraph "Code Entity Space"
        GetHeaders[""get_passthrough_headers()<br/>passthrough_headers.py""]
        Denylist["""_INBOUND_PASSTHROUGH_DENYLIST<br/>(content-type, host, transfer-encoding)""]
        RegexValidate[""validate_header_name()<br/>HEADER_NAME_REGEX""]
        Sanitize[""sanitize_header_value()<br/>passthrough_headers.py""]
        Upstream[""Forward to Upstream MCP Server""]
    end

    ClientReq --> GetHeaders
    GetHeaders --> Denylist
    Denylist -- "Blocked if matched" --> SecurityViolation
    GetHeaders --> RegexValidate
    RegexValidate -- "Invalid name" --> SecurityViolation
    RegexValidate -- "Valid" --> Sanitize
    Sanitize --> Upstream
```
Sources: `mcpgateway/utils/passthrough_headers.py:49-78` [mcpgateway/utils/passthrough_headers.py:49-78](), `mcpgateway/utils/passthrough_headers.py:135-160` [mcpgateway/utils/passthrough_headers.py:135-160]()

### Solutions
1. **Enable Feature Flag:** Verify that `ENABLE_HEADER_PASSTHROUGH=true` is set; the feature is disabled by default [docs/docs/overview/passthrough.md:3-31]().
2. **Upstream Authorization:** When the gateway uses authentication, use `X-Upstream-Authorization` instead of `Authorization` so the gateway can safely forward credentials upstream without conflict [docs/docs/faq/index.md:160-172]().
3. **Header Sanitization:** Check that header names conform to `^[A-Za-z0-9-]+$` and values do not contain carriage returns or newlines [mcpgateway/utils/passthrough_headers.py:49-132]().

Sources: `mcpgateway/utils/passthrough_headers.py:49-185` [mcpgateway/utils/passthrough_headers.py:49-185](), `docs/docs/overview/passthrough.md:1-50` [docs/docs/overview/passthrough.md:1-50]()

---

## Performance, Sandbox & Scaling Issues

### Sandbox Pool Overruns
Operations involving untrusted computations or CEL validation expressions run inside `SandboxPool` to prevent CPython GIL lockups.

#### Symptoms
- `SandboxTimeout`: Submissions exceeded wall-clock limits.
- `SandboxBusy`: All worker processes are occupied.
- `BrokenProcessPool`: Worker crashed unexpectedly due to hostile input or OOM.

#### Solutions
1. **Worker Sizing & Timeouts:** Adjust pool worker count and per-call timeouts via configuration callables in `SandboxPool` [mcpgateway/utils/sandbox_pool.py:85-110]().
2. **Container Limits:** Ensure container memory limits (`CONTAINER_MEMORY`) are adequate to support process forking without triggering OOM kills on sandbox workers.

Sources: `mcpgateway/utils/sandbox_pool.py:50-165` [mcpgateway/utils/sandbox_pool.py:50-165]()

---

## Debugging Techniques

### Smoke Testing
The `smoketest.py` utility verifies full system installations by executing end-to-end checks:
1. Validating `/health`, `/ready`, and `/version` endpoints [smoketest.py:11-12]().
2. Bootstrapping a local test MCP server via `mcpgateway.translate` [smoketest.py:63-71]().
3. Registering the server as a gateway and executing tool invocations [smoketest.py:12-13]().

### Logging, Tracing, and Error Formatting
- **Log Level:** Set `LOG_LEVEL=DEBUG` in your environment configuration to inspect detailed request payloads [docs/docs/faq/index.md:81-82]().
- **Audit Trails:** Inspect the `AuditTrailService` logs for tracking administrative updates [mcpgateway/admin.py:153-154]().
- **Error Formatting:** `ErrorFormatter` sanitizes technical exceptions (Pydantic validation errors, database integrity violations) into clean client responses while logging complete stack traces server-side [mcpgateway/utils/error_formatter.py:18-22]().

### Summary of Diagnostic Utilities

| Utility | Location | Purpose |
| :--- | :--- | :--- |
| **Smoke Test** | `smoketest.py` | Full system verification and E2E gateway testing [smoketest.py:5-23]() |
| **DB Readiness** | `mcpgateway/utils/db_isready.py` | Startup synchronization for SQL engines [mcpgateway/utils/db_isready.py:8-13]() |
| **Redis Readiness** | `mcpgateway/utils/redis_isready.py` | Startup synchronization for Redis [mcpgateway/utils/redis_isready.py:8-10]() |

Sources: `smoketest.py:1-23` [smoketest.py:1-23](), `mcpgateway/utils/db_isready.py:1-35` [mcpgateway/utils/db_isready.py:1-35](), `mcpgateway/utils/redis_isready.py:1-30` [mcpgateway/utils/redis_isready.py:1-30]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.secrets.baseline](.secrets.baseline)
- [CHANGELOG.md](CHANGELOG.md)
- [docs/docs/architecture/plugins.md](docs/docs/architecture/plugins.md)
- [mcpgateway/common/models.py](mcpgateway/common/models.py)
- [mcpgateway/main.py](mcpgateway/main.py)
- [mcpgateway/plugins/__init__.py](mcpgateway/plugins/__init__.py)
- [mcpgateway/plugins/gateway_plugin_manager.py](mcpgateway/plugins/gateway_plugin_manager.py)
- [mcpgateway/schemas.py](mcpgateway/schemas.py)
- [tests/integration/test_plugin_runtime_redis.py](tests/integration/test_plugin_runtime_redis.py)
- [tests/unit/mcpgateway/plugins/test_gateway_plugin_manager.py](tests/unit/mcpgateway/plugins/test_gateway_plugin_manager.py)
- [tests/unit/mcpgateway/test_main.py](tests/unit/mcpgateway/test_main.py)
- [tests/unit/mcpgateway/test_main_extended.py](tests/unit/mcpgateway/test_main_extended.py)
- [tests/unit/mcpgateway/test_models.py](tests/unit/mcpgateway/test_models.py)
- [tests/unit/mcpgateway/test_schemas.py](tests/unit/mcpgateway/test_schemas.py)

</details>



This glossary defines codebase-specific terms, jargon, abbreviations, and architectural concepts used within ContextForge. It is intended to help onboarding engineers navigate the architectural concepts, implementation details, and service boundaries of the MCP gateway.

## Core Concepts & Protocols

### Model Context Protocol (MCP)
The primary protocol used by ContextForge to standardize how AI models interact with external tools, content, and context.
*   **Implementation**: ContextForge implements the MCP specification, supporting features like dynamic tool discovery, resources, and prompt execution [mcpgateway/common/models.py:6-14]().
*   **Protocol Version**: Configurable via protocol version headers and settings [mcpgateway/main.py:113]().

### Gateway Federation
The process of aggregating multiple upstream MCP servers, REST APIs, or gRPC services into a single, unified MCP-compliant endpoint.
*   **Code Entity**: Gateway routing and service layers manage the lifecycle, discovery, and capability aggregation of federated backends [CHANGELOG.md:14-16]().

### Virtual Server
A logical representation of a non-MCP service (like a REST or gRPC API) that ContextForge virtualizes to make it appear as a native MCP server to AI clients.
*   **Management**: Handled via server registries and configuration loaders [mcpgateway/schemas.py:8-15]().

Sources: [mcpgateway/common/models.py:6-14](), [mcpgateway/main.py:113](), [CHANGELOG.md:14-16](), [mcpgateway/schemas.py:8-15]()

---

## Transport & Connectivity

### Transports & Protocol Translation
ContextForge supports multiple transport mechanisms for MCP communication, bridging different protocols (SSE, Streamable HTTP, WebSocket, and STDIO).
*   **Implementation**: Managed via dedicated transport modules and middleware [mcpgateway/main.py:17]().

### SSE (Server-Sent Events)
The primary transport for stateful MCP sessions over HTTP, used to push JSON-RPC responses and keep-alive frames to clients.
*   **Implementation**: Handled in gateway request pipelines and streaming responses [mcpgateway/main.py:17]().

### Streamable HTTP
A transport mechanism allowing MCP communication over standard HTTP POST/GET/DELETE requests, supporting both stateful and stateless modes.
*   **Implementation**: Handled via streaming session managers and routing components [mcpgateway/main.py:14]().

### Natural Language to Code Mapping: Transport Flow
The following diagram maps high-level transport concepts to specific code entities and data flows.

**Diagram: Transport Protocol Translation Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        "A[DesktopClientClaude]"
        "B[RemoteMCPServer]"
    end

    subgraph "CodeEntitySpace"
        "C[StdIOEndpoint]"
        "D[ProtocolTranslationMiddleware]"
        "E[EventSourceResponse]"
        "F[StreamableHTTPSessionManager]"
    end

    "A" -->|"STDIO_JSON-RPC"| "C"
    "C" -->|"InternalDispatch"| "D"
    "D" -->|"SSEStream"| "E"
    "E" -->|"HTTPSSE"| "B"
    "F" -->|"Manages"| "E"
```
Sources: [mcpgateway/main.py:14-18](), [mcpgateway/schemas.py:8-15]()

---

## Infrastructure, State & Data Plane

### Data Plane
The operational runtime component responsible for evaluating runtime policies, proxying tool executions, and serving client requests. Recent architecture updates removed internal Rust sidecars in favor of unified Python-native transport and dispatch paths [CHANGELOG.md:7]().
*   **Code Pointer**: [CHANGELOG.md:7-25]()

### Session Registry
A component that tracks active sessions across transports, supporting multiple backends to allow horizontal scaling.
*   **Implementation**: Managed via session registry and pluggable cache backends [mcpgateway/main.py:91]().

Sources: [CHANGELOG.md:7-25](), [mcpgateway/main.py:91]()

---

## Authentication, Authorization & Identity

### UAID (User-Agent Identity)
A mechanism for cross-gateway authentication forwarding, allowing identity propagation across federated hops.
*   **Implementation**: Handled via auth context middleware and header propagation helpers [mcpgateway/main.py:106]().

### Token Exchange (RFC 8693)
A delegation and impersonation mechanism where a `token-exchange` gateway sends an RFC 8693 `actor_token` or user JWT during upstream calls.
*   **Implementation**: Configurable via `oauth_config.actor_token_source` with audit event logging carrying `purpose` and `mode` keys [CHANGELOG.md:14-20]().

### Visibility Scopes
Resource and tool isolation levels (`private`, `team`, `public`) controlling which principals can discover or execute specific gateway entities.
*   **Implementation**: Validated against user team memberships and role scopes [mcpgateway/schemas.py:124]().

Sources: [mcpgateway/main.py:106](), [CHANGELOG.md:14-20](), [mcpgateway/schemas.py:124]()

---

## Policy, Validation & Extensibility

### CEL Policies (Common Expression Language)
Expressions evaluated in sandboxed workers to validate tool descriptions, inputs, or security constraints (`tool_validation_policy`).
*   **Implementation**: Managed via `CelError`, `evaluate_expression`, and execution workers [mcpgateway/schemas.py:67]().

### Plugin Hooks & CPEX
The plugin architecture based on the external `cpex` package, providing pre- and post-processing hooks for tools, resources, prompts, and HTTP requests.
*   **Implementation**: `GatewayTenantPluginManagerFactory` manages tenant-scoped plugin managers, overrides, and Redis pub/sub invalidation [mcpgateway/plugins/gateway_plugin_manager.py:68-115](), [docs/docs/architecture/plugins.md:1-47]().

### System Component Architecture
This diagram bridges system-level concepts to their implementation files and classes.

**Diagram: Component to Code Entity Mapping**
```mermaid
graph LR
    subgraph "CoreGatewayLogic"
        G[GatewayTenantPluginManagerFactory] --- G_FILE[mcpgateway/plugins/gateway_plugin_manager.py]
        S[CelRunner] --- S_FILE[mcpgateway/schemas.py]
        T[PluginManager] --- T_FILE[mcpgateway/plugins/__init__.py]
    end

    subgraph "SecurityLayer"
        A[AuthContext] --- A_FILE[mcpgateway/auth_context.py]
        TS[TokenScopingMiddleware] --- TS_FILE[mcpgateway/middleware/token_scoping.py]
        RBAC[PermissionChecker] --- RBAC_FILE[mcpgateway/middleware/rbac.py]
    end

    subgraph "DataLayer"
        D[SQLAlchemyModels] --- D_FILE[mcpgateway/db.py]
        P[PydanticSchemas] --- P_FILE[mcpgateway/schemas.py]
    end

    G -.-> T
    S -.-> P
    T -.-> D
    TS -.-> RBAC
    A -.-> D
```
Sources: [mcpgateway/plugins/gateway_plugin_manager.py:68-115](), [mcpgateway/schemas.py:67](), [mcpgateway/plugins/__init__.py:1-50](), [mcpgateway/auth_context.py:1-90](), [mcpgateway/middleware/token_scoping.py:1-130](), [mcpgateway/middleware/rbac.py:1-120](), [mcpgateway/db.py:1-50]()

---

## Summary of Specialized Terms

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **A2A** | Agent-to-Agent protocol support for inter-agent communication and task routes. | [mcpgateway/main.py:98-100]() |
| **DCR** | Dynamic Client Registration for OAuth 2.0 clients and federated SSO. | [CHANGELOG.md:14]() |
| **CPEX** | ContextForge Plugin Framework external package providing middleware and hooks. | [mcpgateway/main.py:50]() |
| **UAID** | User-Agent Identity propagation across federated service hops. | [mcpgateway/main.py:76-90]() |
| **JTI** | JWT ID; a unique identifier used for token revocation and verification checks. | [mcpgateway/auth.py:38-75]() |
| **SSTI** | Server-Side Template Injection; mitigated via secure sandbox environments. | [mcpgateway/schemas.py:67]() |

Sources: [mcpgateway/main.py:98-100](), [CHANGELOG.md:14](), [mcpgateway/main.py:50](), [mcpgateway/main.py:76-90](), [mcpgateway/auth.py:38-75](), [mcpgateway/schemas.py:67]()