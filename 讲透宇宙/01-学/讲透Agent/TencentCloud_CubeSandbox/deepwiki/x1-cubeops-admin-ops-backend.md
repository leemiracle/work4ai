<!-- source: DeepWiki mcp.deepwiki.com · repo TencentCloud/CubeSandbox · extra page CubeOps — Admin & Ops Backend · fetched 2026-11-13 -->

# 2.2.2 CubeOps — Admin & Ops Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CubeMaster/docker/Dockerfile.cubemastercli](CubeMaster/docker/Dockerfile.cubemastercli)
- [CubeOps/Dockerfile](CubeOps/Dockerfile)
- [CubeOps/Dockerfile.dockerignore](CubeOps/Dockerfile.dockerignore)
- [CubeOps/Makefile](CubeOps/Makefile)
- [CubeOps/README.md](CubeOps/README.md)
- [CubeOps/cmd/cubeops/main.go](CubeOps/cmd/cubeops/main.go)
- [CubeOps/cmd/cubeopscli/app/app_test.go](CubeOps/cmd/cubeopscli/app/app_test.go)
- [CubeOps/cmd/cubeopscli/app/main.go](CubeOps/cmd/cubeopscli/app/main.go)
- [CubeOps/cmd/cubeopscli/commands/version/version.go](CubeOps/cmd/cubeopscli/commands/version/version.go)
- [CubeOps/cmd/cubeopscli/commands/version/version_test.go](CubeOps/cmd/cubeopscli/commands/version/version_test.go)
- [CubeOps/config.example.yaml](CubeOps/config.example.yaml)
- [CubeOps/go.mod](CubeOps/go.mod)
- [CubeOps/go.sum](CubeOps/go.sum)
- [CubeOps/internal/config/config.go](CubeOps/internal/config/config.go)
- [CubeOps/internal/config/config_test.go](CubeOps/internal/config/config_test.go)
- [CubeOps/internal/handler/config.go](CubeOps/internal/handler/config.go)
- [CubeOps/internal/handler/store.go](CubeOps/internal/handler/store.go)
- [CubeOps/internal/handler/store_ratelimit.go](CubeOps/internal/handler/store_ratelimit.go)
- [CubeOps/internal/handler/store_test.go](CubeOps/internal/handler/store_test.go)
- [CubeOps/internal/logging/logging.go](CubeOps/internal/logging/logging.go)
- [CubeOps/internal/nodemanagement/nodemetric/redis_metric.go](CubeOps/internal/nodemanagement/nodemetric/redis_metric.go)
- [CubeOps/internal/nodemanagement/nodemetric/redis_metric_test.go](CubeOps/internal/nodemanagement/nodemetric/redis_metric_test.go)
- [CubeOps/internal/server/server.go](CubeOps/internal/server/server.go)
- [CubeOps/internal/version/version.go](CubeOps/internal/version/version.go)
- [docs/guide/cli-tools.md](docs/guide/cli-tools.md)
- [docs/zh/guide/cli-tools.md](docs/zh/guide/cli-tools.md)
- [web/src/locales/en/network.json](web/src/locales/en/network.json)
- [web/src/locales/en/observability.json](web/src/locales/en/observability.json)
- [web/src/locales/en/settings.json](web/src/locales/en/settings.json)
- [web/src/locales/zh/network.json](web/src/locales/zh/network.json)
- [web/src/locales/zh/observability.json](web/src/locales/zh/observability.json)
- [web/src/locales/zh/settings.json](web/src/locales/zh/settings.json)
- [web/src/pages/Network.tsx](web/src/pages/Network.tsx)
- [web/src/pages/Observability.tsx](web/src/pages/Observability.tsx)
- [web/src/pages/Settings.tsx](web/src/pages/Settings.tsx)

</details>



## Purpose and Scope

CubeOps is the stateful administrative and operational backend service for the CubeSandbox platform, implemented in Go. It manages node metadata, node metrics, authentication, the warehouse and store components, and configuration. CubeOps orchestrates admin API operations, powers the Web Dashboard UI, and handles node registration and heartbeat operations. It acts as a proxy to CubeMaster for sandbox, template, and snapshot lifecycle operations via the SDK API, presenting a unified admin surface to operators.

This page describes CubeOps implementation, core data flows, key components, and its interaction with other CubeSandbox subsystems. It also covers the cubeopscli admin CLI, and explains how CubeOps supports Web Dashboard functionality such as cluster monitoring and node management.

---

## 1. Architecture Overview

CubeOps complements CubeAPI by focusing on cluster and node-level management:

- **CubeAPI (Rust/Axum)**: Exposes a stateless, public-facing, E2B-compatible SDK API lacking direct DB integration.
- **CubeOps (Go)**: Provides a stateful admin/ops API, persistent in MySQL and Redis, with authentication and authorization, plus a proxy SDK API forwarding sandbox-related calls to CubeMaster.

CubeOps listens by default on TCP port `3010`. For All-in-One deployments (one host hosting all components), it binds on `0.0.0.0:3010` to allow the WebUI nginx container to reach it via `host.docker.internal`.

### API Groups

CubeOps exposes three API groups on HTTP REST:

| API Group       | Path Prefix                    | Caller                         | Description                                                       |
|-----------------|--------------------------------|--------------------------------|-------------------------------------------------------------------|
| Admin/Ops API   | `/api/v1/auth/`, `/api/v1/cluster/`, `/api/v1/store/`, `/api/v1/config/`, `/api/v1/warehouse/`, `/api/v1/agenthub/` | Web Dashboard                    | Node management, cluster monitoring, credentials, store metadata, warehouse operations (import/export), AgentHub lifecycle management.   |
| SDK API         | `/api/v1/sdk/*`                | Web Dashboard via SDK            | Proxy to CubeMaster REST API for sandbox/template/snapshot CRUD operations, removing the old CubeAPI reverse proxy.  |
| Node Warehouse API | `/internal/warehouse/*`       | Compute nodes (Cubelet)          | Internal, unauthenticated endpoints for nodes to download pinned component versions; isolated similarly to CubeMaster internal meta API. |

### Persistence and Scalability

CubeOps node state and metrics are stored in a shared MySQL and Redis backend. This design allows horizontal scaling beyond a single replica for availability and load balancing.

The shared database schema is managed by the `CubeDB` Go module, which supports content fingerprint tamper detection and cluster-wide locking for safe migrations.

---

## 2. Configuration

CubeOps configuration is hierarchical with precedence as:

1. Environment variables prefixed with `CUBE_OPS_*` plus `DATABASE_URL`, `JWT_SECRET`, etc.
2. A YAML file (`/etc/cube/ops.yaml` by default, customizable via `CUBE_OPS_CONFIG`).
3. Built-in defaults.

The YAML configuration groups related settings by component section, e.g., `s3:`, `warehouse:`, supporting the same keys available via environment variables.

**Important config highlights:**

| Config Key / Env Var       | Default                  | Description                                                |
|----------------------------|--------------------------|------------------------------------------------------------|
| `bind` / `CUBE_OPS_BIND`   | `127.0.0.1:3010`          | HTTP listen address. For All-in-One set to `0.0.0.0:3010`. |
| `log_level`                | `info`                   | Logging verbosity level (debug/info/warn/error).            |
| `jwt_secret`               | Auto-generated if empty  | JWT token signing secret.                                   |
| `database_url`             | (Built from individual MySQL fields or legacy env vars) | MySQL connection string.                                     |
| `cubemaster_addr`          | `http://127.0.0.1:8089` | CubeMaster base URL used by CubeOps proxy and node checks. |
| `sandbox_domain`           | `cube.app`               | Used for SDK handler to construct sandbox URLs.            |
| `s3.endpoint`              | empty                    | If empty, disables warehouse-related routes (returns 501). |
| `warehouse.work_dir`       | `/var/tmp/cubeops-warehouse` | Local scratch space for component warehouse unpacking.    |
| `warehouse.upload_timeout` | `30m`                    | HTTP write timeout for uploads and related S3 put abort.   |
| `warehouse.fetch_timeout`  | `30m`                    | Download timeout for one-click imports from GitHub/CNB.    |

CubeOps supports configuring Redis either through a complete `REDIS_URL` or via Sentinel or split host/port/DB configs.

---

## 3. Core Components and Data Flow

### 3.1 Server Initialization (`CubeOps/internal/server/server.go`)

The main `Server` struct initializes:

- Config (`config.Config`)
- Persistent storage layer (`store.Store`) backed by MySQL
- JWT authentication manager (`auth.JWTManager`)
- CubeMaster client (`cubemaster.Client`), to forward SDK CRUD operations
- Warehouse importer and blob store for component management
- Node management service (`nodemanagement.Service`), which tracks nodes and their sandbox inventories.

The HTTP router is built with the Gin framework:

- Middlewares:
  - `requestLogger` for structured request logging with request IDs.
  - `cubeopsRecovery` for panic recovery with graceful error responses.
- Routes are grouped into:
  - Public routes (e.g., login, no auth).
  - Authenticated routes with JWT middleware.
  - Internal routes with no authentication but restricted by network/security.

### 3.2 Node Management and Metrics

CubeOps implements a **node management service** that exposes node metadata and health data, including:

- Registration and heartbeat APIs for nodes (via `/internal/v1/node-agent`).
- Node isolation/unisolation support for maintenance workflows.
- Node deletion with sandbox inventory verification to prevent unsafe removals.
- Node metrics ingestion and redistribution (via Redis-backed nodemetric).

This enables the Web Dashboard to display live cluster status and resource quotas per node.

### 3.3 Authentication

CubeOps provides JWT-based authentication:

- Manages login, session, logout, and password change endpoints.
- Signs access and refresh tokens with configurable TTLs.
- Supports auto-generation or explicit setting of the JWT secret.
- Integrates authentication middleware on all relevant API endpoints.

### 3.4 Warehouse and Store

CubeOps hosts a **component warehouse** where operator-imported components and third-party GitHub and CNB imports are stored:

- It provides HTTP APIs to upload, download, and fetch component metadata.
- Blob storage is abstracted, typically backed by S3-compatible object storage (MinIO, Tencent Cloud COS, etc.).
- Implements presigned URLs for secure downloads to compute nodes.
- Batch background imports are handled asynchronously by the warehouse importer.
- Warehouse APIs `/api/v1/warehouse/` and `/internal/warehouse/` serve warehouse clients including nodes (Cubelet) for preinstall claims and inventory reports.
- The store handler exposes APIs for component image metadata caching and refreshing, using container registry clients for validation.

### 3.5 SDK API Proxy

In the past, CubeAPI acted as a reverse proxy for sandbox SDK operations. CubeOps now includes an SDK API group (`/api/v1/sdk/*`) that forwards sandbox, template, and snapshot CRUD calls directly to CubeMaster. This centralizes admin and sandbox lifecycle actions behind a single authenticated backend.

---

## 4. cubeopscli — Node & Cluster Admin CLI

`cubeopscli` is the command-line interface tool designed for node and cluster operators to manage nodes and administrative aspects directly against CubeOps.

### Usage Examples

```bash
# List all nodes:
cubeopscli --address <cubeops-host> --port 3010 node list

# Isolate or unisolate a node for maintenance:
cubeopscli --address <cubeops-host> --port 3010 node isolate <node-id>
cubeopscli --address <cubeops-host> --port 3010 node unisolate <node-id>

# Delete an isolated node that has no running sandboxes:
cubeopscli --address <cubeops-host> --port 3010 node delete <node-id>

# Version info:
cubeopscli version
```

Deleting nodes requires them to be first isolated and free of sandboxes to prevent accidental data loss.

The CLI bypasses the user-facing CubeAPI experience and is intended for trusted operators managing cluster health and capacity.

---

## 5. Interactions with the Web Dashboard

CubeOps exposes all admin APIs consumed by the Web Dashboard UI at `/api/v1` authenticated endpoints:

- **Node List and Health**: Queries node metadata and metrics to display per-node resource quotas and states.
- **Cluster Configuration**: Allows runtime cluster adjustments and displays config parameters.
- **Warehouse and Store Info**: Provides UI routes for browsing component stores and managing warehouse imports.
- **AgentHub Management**: Controls the lifecycle of digital assistant agents.

UI requests carry JWT tokens authenticated by CubeOps, and requests are logged with tracing ID to facilitate debugging.

---

## 6. Data Flow Summary

```mermaid
graph LR
  subgraph Admin_Clients
    WebDashboard["Web Dashboard (React/TypeScript)"]
    Cubeopscli["cubeopscli CLI"]
  end

  subgraph CubeOps_Service[CubeOps (Go)]
    Srv["Server (internal/server/server.go)"]
    Auth["Auth (JWT manager & middleware)"]
    NodeMan["Node Management Service"]
    CubeMClient["CubeMaster Client (Proxy)"]
    Warehouse["Warehouse Importer & BlobStore"]
    StoreAPI["Store Handler (component metadata)"]
  end
  
  subgraph Persistence["Persistence Layer"]
    MySQL["MySQL DB (shared with CubeMaster)"]
    Redis["Redis (metrics, cache)"]
    S3["S3-compatible Object Store (for warehouse)"]
  end

  subgraph CubeMaster_Service["CubeMaster (Go)"]
    SandboxAPI["Sandbox/Template/Snapshot API"]
  end

  WebDashboard --> |Authenticated REST API| Srv
  Cubeopscli --> |Node admin REST API| Srv

  Srv --> Auth
  Srv --> NodeMan
  Srv --> StoreAPI
  Srv --> Warehouse
  Srv --> CubeMClient --> SandboxAPI

  NodeMan --> MySQL
  StoreAPI --> MySQL
  Warehouse --> S3
  Warehouse --> MySQL
  Warehouse --> Redis
  NodeMan --> Redis

  CubeMaster_Service --> MySQL
  CubeMaster_Service --> Redis
```

**Explanation:**

- CubeOps listens for REST calls from the Web Dashboard and `cubeopscli`.
- All requests pass authentication/authorization logic.
- Node management updates node states and metrics persistently in MySQL and Redis.
- Warehouse manages uploads/downloads to S3 and metadata cache in MySQL/Redis.
- Sandbox lifecycle SDK API calls are proxied to CubeMaster transparently.
- The Web Dashboard uses these APIs to show cluster topology, node health, and warehouse contents.

---

## 7. Detailed Code Entities

### 7.1 Main Server (`internal/server/server.go`)

- `type Server`: Central struct holding config, DB store, JWT manager, CubeMaster client, Node service, warehouse importer, and HTTP server.
- `func New(cfg *config.Config, s *store.Store, blobs warehouse.BlobStore) *Server`: Constructs a new CubeOps server instance with all dependencies.
- `func (s *Server) Start() error`: Starts HTTP server, initializes node metrics, node management service, warehouse importer goroutine, and listens for incoming requests.
- `func (s *Server) buildRouter() *gin.Engine`: Configures Gin routes, attaches middleware, sets up API groups.
- `func (s *Server) Shutdown(ctx context.Context) error`: Gracefully shuts down HTTP server and background components.

### 7.2 Configuration (`internal/config/config.go`)

- Defines `Config` struct encompassing all runtime settings: server bind, logging, MySQL, Redis, JWT, CubeMaster address, warehouse and S3 configs, etc.
- `func Load() (*Config, error)`: Loads and merges config from YAML and environment variables, applying defaults.
- Helper methods to check S3 readiness, default boolean options, and MySQL URL building.

### 7.3 Authentication (`internal/auth`)

- JWT manager and middleware provide token issuance and authentication guards.
- Registers auth API routes:
  - `/api/v1/auth/login`
  - `/api/v1/auth/logout`
  - `/api/v1/auth/refresh`
  - `/api/v1/auth/session`
  - `/api/v1/auth/change-password`

### 7.4 Node Management (`internal/nodemanagement`)

- Manages node metadata persistence.
- Supports:
  - Node registration (`internal/v1/node-agent/register`)
  - Node heartbeat (`internal/v1/node-agent/heartbeat`)
  - Node isolation & unisolation
  - Node deletion (with sandbox inventory checks via CubeMaster)
- Tracks resource quotas and health for metrics reporting.

### 7.5 Warehouse and Store

- Warehouse importer background job downloads component archives from external GitHub/CNB repos and processes node upload requests.
- Warehouse APIs (admin and internal) serve blob downloads via presigned URLs.
- Store handler maintains a registry client interface to fetch container registry metadata for component images.
- Provides `/api/v1/store/meta` and `/api/v1/store/refresh` endpoints for querying and refreshing cached image metadata.

### 7.6 SDK API Proxy

- Routes `/api/v1/sdk/*` forward (proxy) calls directly to CubeMaster, allowing the WebUI to perform sandbox/template/snapshot CRUD transparently via CubeOps auth and routing layers.

---

## 8. Integrations and Related Tools in CubeSandbox

| Component           | Role & Relation to CubeOps                                          |
|---------------------|---------------------------------------------------------------------|
| CubeMaster          | Cluster scheduler and primary control plane. CubeOps proxies SDK CRUD requests to CubeMaster. Maintains node and sandbox authoritative state. |
| CubeAPI             | Public SDK API (stateless). CubeOps handles admin/auth stateful APIs and proxies SDK calls. |
| cubeopscli          | CLI client for node and cluster admin operations against CubeOps. |
| Web Dashboard       | React/TypeScript SPA consuming CubeOps APIs for cluster monitoring & node management UI. |
| Cubelet             | Node-local agent that registers with CubeOps node APIs on startup, sends heartbeats, and downloads components from CubeOps warehouse. |

---

## 9. Operational Notes

- CubeOps logs requests using a structured context-aware logger (`cubelog`), assigning `X-RequestID` when missing.
- Cross-service tracing IDs are propagated via HTTP headers (`X-RequestID`, `X-Caller`, `CalleeAction`) for observability.
- Migration fingerprint checks at startup prevent accidental DB schema drifts.
- Auto-migration can be disabled in production using `CUBE_AUTO_MIGRATION=false`.
- Runs under systemd as `cube-sandbox-cubeops.service` in one-click deployments.
- Health endpoint `/health` is unauthenticated and checks Redis connectivity.

---

## 10. Summary Diagram: CubeOps Code Entities and System Roles

```mermaid
classDiagram
    class Server {
      +Start()
      +Shutdown()
      +buildRouter()
    }
    class Auth {
      +NewJWTManager()
      +Middleware()
    }
    class NodeManagement {
      +New()
      +SetSandboxInventoryChecker()
    }
    class CubeMasterClient {
      +New()
    }
    class WarehouseImporter {
      +Run()
    }
    class StoreHandler {
      +GetStoreMeta()
      +RefreshStoreMeta()
    }

    Server --> Auth : uses JWTManager and Middleware
    Server --> NodeManagement : manages nodes
    Server --> CubeMasterClient : proxies SDK API calls
    Server --> WarehouseImporter : handles warehouse blobs
    Server --> StoreHandler : manages component metadata
```

---

## References and Source File Citations

- CubeOps README (startup, architecture, env vars): `CubeOps/README.md:1-138`()
- Server implementation and routing configuration: `CubeOps/internal/server/server.go:31-187`()
- Configuration loading and defaults: `CubeOps/internal/config/config.go:22-204`()
- Store handler tests and caching: `CubeOps/internal/handler/store_test.go:1-218`()
- CLI tools overview and `cubeopscli` usage: `docs/guide/cli-tools.md:1-217`(), `docs/zh/guide/cli-tools.md:1-217`()
- Web Dashboard usage of cluster API (node quota, network info): `web/src/pages/Network.tsx:1-186`(), `web/src/pages/Settings.tsx:1-190`(), `web/src/pages/Observability.tsx:1-187`() 

---

This document comprehensively covers the CubeOps backend's design, implementation, APIs, CLI, configuration, and how it integrates into the CubeSandbox platform to manage nodes, clusters, warehouses, and admin operations.

---

