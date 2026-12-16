<!-- source: DeepWiki mcp.deepwiki.com · repo BerriAI/litellm · extra page Componentized Deployment: Gateway vs Backend vs UI · fetched 2026-11-19 -->

# Componentized Deployment: Gateway vs Backend vs UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [litellm/integrations/custom_guardrail.py](litellm/integrations/custom_guardrail.py)
- [litellm/proxy/_lazy_features.py](litellm/proxy/_lazy_features.py)
- [litellm/proxy/_lazy_openapi_snapshot.json](litellm/proxy/_lazy_openapi_snapshot.json)
- [litellm/proxy/_lazy_openapi_snapshot.py](litellm/proxy/_lazy_openapi_snapshot.py)
- [litellm/proxy/common_utils/callback_utils.py](litellm/proxy/common_utils/callback_utils.py)
- [litellm/proxy/guardrails/guardrail_endpoints.py](litellm/proxy/guardrails/guardrail_endpoints.py)
- [litellm/proxy/guardrails/guardrail_helpers.py](litellm/proxy/guardrails/guardrail_helpers.py)
- [litellm/proxy/guardrails/guardrail_hooks/bedrock_guardrails.py](litellm/proxy/guardrails/guardrail_hooks/bedrock_guardrails.py)
- [litellm/proxy/guardrails/guardrail_hooks/presidio.py](litellm/proxy/guardrails/guardrail_hooks/presidio.py)
- [litellm/proxy/guardrails/guardrail_initializers.py](litellm/proxy/guardrails/guardrail_initializers.py)
- [litellm/proxy/guardrails/guardrail_registry.py](litellm/proxy/guardrails/guardrail_registry.py)
- [litellm/proxy/guardrails/init_guardrails.py](litellm/proxy/guardrails/init_guardrails.py)
- [litellm/repositories/table_repositories.py](litellm/repositories/table_repositories.py)
- [litellm/types/guardrails.py](litellm/types/guardrails.py)
- [tests/integration/configuration/test_lazy_routes_flag.py](tests/integration/configuration/test_lazy_routes_flag.py)
- [tests/unit/enterprise/proxy/management_endpoints/test_project_endpoints_prisma.py](tests/unit/enterprise/proxy/management_endpoints/test_project_endpoints_prisma.py)
- [tests/unit/proxy/auth/test_route_checks.py](tests/unit/proxy/auth/test_route_checks.py)
- [tests/unit/proxy/guardrails/test_guardrail_endpoints.py](tests/unit/proxy/guardrails/test_guardrail_endpoints.py)
- [tests/unit/proxy/guardrails/test_guardrail_helpers.py](tests/unit/proxy/guardrails/test_guardrail_helpers.py)
- [tests/unit/proxy/test__lazy_features.py](tests/unit/proxy/test__lazy_features.py)

</details>



This page documents the rationale, architecture, and implementation details of splitting the LiteLLM Proxy deployment into three specialized components: the **Gateway** (data-plane), the **Backend** (management-plane), and the static **UI** container. It covers route allowlisting, port configurations, ingress routing, and scaling considerations for production deployments.

---

## Overview and Rationale

In high-throughput production settings, the LiteLLM Proxy must simultaneously handle:

- **High-volume LLM inference requests** with low latency (e.g., `/v1/chat/completions`, `/v1/embeddings`).
- **Management and administrative operations** that mutate state, perform database writes, or run background maintenance tasks (e.g., API key lifecycle, team management, audit logging).

Running all functionality as a monolithic FastAPI application couples these concerns, leading to resource contention. LiteLLM splits the proxy into three deployed components:

1. **Gateway (Data-Plane):**  
   - Handles LLM inference and streaming API calls.  
   - Uses a streamlined FastAPI app tailored for low-latency routing, caching authentication results (`UserApiKeyCache`), and provider request forwarding.  
   - Runs on port `4000` by default.

2. **Backend (Management-Plane):**  
   - Handles administrative and management operations including API key management, teams, organizations, budgets, model/routing configurations, and audit logging.  
   - Executes database transactions and complex business logic asynchronously.  
   - Runs on port `4001` by default.

3. **UI (Static Container):**  
   - Serves prebuilt static Next.js LiteLLM admin dashboard assets.  
   - Requires no Python runtime workers; uses a static web server.

Sources: [gateway/Dockerfile:1-128](), [backend/Dockerfile:1-110](), [Dockerfile:33-45](), [litellm/proxy/hooks/key_management_event_hooks.py:31-90]()

---

## Component Architecture

The following diagram maps client interactions through ingress routing to the componentized stack, linking system components to code entities.

```mermaid
graph TD
    subgraph "Client_Tier"
        Client["ClientApplication"]
        Admin["AdminUserBrowser"]
    end

    subgraph "Ingress_Layer"
        Ingress["ApiGatewayLoadBalancer"]
    end

    subgraph "Proxy_Deployment"
        Gateway["GatewayDataPlane<br/>gateway.launch"]
        Backend["BackendManagementPlane<br/>backend.main"]
        UI["StaticUIContainer<br/>ui/litellm-dashboard"]
    end

    subgraph "Persistence_Layer"
        Redis[("RedisCache<br/>UserApiKeyCache")]
        DB[("PostgreSQLDB<br/>PrismaORM")]
    end

    Client -->|"/v1/*"| Ingress
    Admin -->|"/key/*, /team/*"| Ingress
    Admin -->|"/ui/*"| Ingress

    Ingress -->|"/v1/*"| Gateway
    Ingress -->|"/key/*, /team/*"| Backend
    Ingress -->|"/ui/*"| UI

    Gateway -->|CacheLookup| Redis
    Gateway -->|SpendWrites| DB
    Backend -->|ManagementWrites| DB
    Backend -->|AuditLogs| DB
```
Sources: [gateway/Dockerfile:123-128](), [backend/Dockerfile:109-110](), [Dockerfile:33-45]()

---

## Implementation Mechanics

### Gateway (Data-Plane)

- **Purpose:** Handle streaming and latency-sensitive LLM requests efficiently.
- **Key Features:**  
  - Exposes API paths for inference: chat, embeddings, audio, rerank, realtime websockets, and provider passthroughs.  
  - Maintains an internal in-memory or Redis-backed `UserApiKeyCache` to authenticate API keys quickly.  
  - Uses the core `Router` class for model selection, failover, load balancing, and policy enforcement.  
- **Route Allowlisting:** Enforces strict API path allowlisting limited to data-plane inference and passthrough endpoints via `gateway/routes/allowlist.py`. Management routes are excluded.
- **Port:** Listens on port `4000`.
- **Entrypoint:** Python module entrypoint `gateway.launch`.

Sources: [gateway/routes/allowlist.py:1-127](), [gateway/Dockerfile:123-128]()

---

### Backend (Management-Plane)

- **Purpose:** Expose multi-tenant management APIs, user/team/org configuration, budgets, audit logs, and model registry.
- **Key Features:**  
  - REST APIs for API key lifecycle, team membership, billing budgets, model and router configs, SCIM, and SSO.  
  - Authoritative updates to state in the Prisma-backed PostgreSQL database.  
  - Runs background maintenance jobs and database migration tasks.  
  - Integrates audit hooks (`KeyManagementEventHooks`) for async event processing.  
- **Route Allowlisting:** Only allows control-plane management paths via `backend/routes/allowlist.py`, dropping LLM inference data-plane routes.
- **Port:** Listens on port `4001`.
- **Entrypoint:** `uvicorn backend.main:app`.

Sources: [backend/routes/allowlist.py:1-168](), [backend/Dockerfile:109-110](), [litellm/proxy/hooks/key_management_event_hooks.py:31-90]()

---

### UI Container (Static Assets)

- **Purpose:** Serve the LiteLLM admin dashboard as a fully static export.
- **Build Process:**  
  - Uses a multi-stage Docker build with a Node.js stage (`ui-builder`) to build the Next.js project in `ui/litellm-dashboard`.  
  - Optimized static assets are emitted and copied into the final container image.  
- **Serving:** A lightweight static HTTP server (e.g., `nginx`) serves dashboard assets without Python or FastAPI dependencies.

Sources: [Dockerfile:33-45]()

---

## Route Allowlisting and Path Trimming

To enforce separation of concerns, LiteLLM uses explicit allowlist prefix routing:

### Gateway Allowlist (`gateway/routes/allowlist.py`)
- Enumerates data-plane LLM inference and passthrough paths: `/v1/chat/`, `/v1/completions`, `/v1/embeddings`, `/v1/audio/`, `/v1/files`, `/v1/batches`, `/v1/fine-tuning/`, `/v1/responses`, `/v1/assistants`, `/v1/vector_stores`.
- Passthrough provider prefixes (`/anthropic/`, `/azure/`, `/google/`, `/bedrock/`, etc.).
- Websocket (`/v1/realtime`), health (`/health`), and metrics (`/metrics`).

### Backend Allowlist (`backend/routes/allowlist.py`)
- Enumerates control-plane routes: `/key/`, `/team/`, `/user/`, `/organization/`, `/login`, `/model/`, `/router/`, `/cache_settings`, `/budget/`, `/workflow/`, `/audit/`, `/admin/`, `/sso/`, `/enterprise/`.

Sources: [gateway/routes/allowlist.py:1-127](), [backend/routes/allowlist.py:1-168]()

---

## Ingress, Routing, and Scaling Strategies

### Ingress Rules

| URL Path Prefix | Routed To | Purpose |
|-----------------|-----------|---------|
| `/v1/chat/`, `/v1/completions/`, `/v1/embeddings/`, `/v1/responses/` | Gateway service (`4000`) | LLM data-plane inference |
| `/key/`, `/team/`, `/user/`, `/organization/`, `/model/`, `/audit/` | Backend service (`4001`) | Management and control plane APIs |
| `/ui/`, `/robots.txt`, `/favicon.ico` | UI static container / CDN | Admin dashboard UI |

Sources: [gateway/Dockerfile:125-128](), [backend/Dockerfile:107-110]()

---

## Natural Language to Code Entity Mapping

```mermaid
graph TD
    subgraph "Clients"
        C1["AppClients"]
        C2["AdminUIUsers"]
    end

    subgraph "Ingress"
        I["IngressLoadBalancer"]
    end

    subgraph "LiteLLM_Components"
        Gateway["GatewayService<br/>gateway.launch"]
        Backend["BackendService<br/>backend.main"]
        UI["StaticUI<br/>ui/litellm-dashboard"]
    end

    subgraph "Codebase_Entities"
        Cache["UserApiKeyCache<br/>litellm.proxy.auth"]
        RouterInstance["RouterClass<br/>litellm.Router"]
        PrismaDB["PrismaClient<br/>litellm.proxy.db"]
        AuditHooks["KeyManagementEventHooks<br/>litellm/proxy/hooks/key_management_event_hooks.py"]
        AllowlistGateway["GatewayAllowlist<br/>gateway.routes.allowlist"]
        AllowlistBackend["BackendAllowlist<br/>backend.routes.allowlist"]
    end

    C1 -->|"/v1/*"| I
    C2 -->|"/key/*, /team/*"| I
    C2 -->|"/ui/*"| I

    I -->|Route| Gateway
    I -->|Route| Backend
    I -->|Route| UI

    Gateway -->|CheckedVia| AllowlistGateway
    Gateway -->|CachedAuth| Cache
    Gateway -->|Dispatch| RouterInstance
    Gateway -->|SpendLogs| PrismaDB

    Backend -->|CheckedVia| AllowlistBackend
    Backend -->|ManageState| PrismaDB
    Backend -->|Events| AuditHooks
```
Sources: [gateway/routes/allowlist.py:1-127](), [backend/routes/allowlist.py:1-168](), [litellm/proxy/hooks/key_management_event_hooks.py:31-90]()

---

## Summary

The componentized deployment pattern of LiteLLM Proxy organizes the AI gateway into a data-plane Gateway (port 4000), a management-plane Backend (port 4001), and a static UI container. This architectural split improves scalability, security isolation, and startup speed for production deployments.

Sources: [gateway/Dockerfile:1-128](), [backend/Dockerfile:1-110](), [Dockerfile:33-45]()

---

