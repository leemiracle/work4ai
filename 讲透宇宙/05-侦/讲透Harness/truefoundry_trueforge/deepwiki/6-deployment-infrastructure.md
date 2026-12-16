<!-- source: DeepWiki mcp.deepwiki.com · repo truefoundry/trueforge · page 6 Deployment & Infrastructure · fetched 2026-11-13 -->

# Deployment & Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.railway/README.md](.railway/README.md)
- [.railway/railway.ts](.railway/railway.ts)
- [Dockerfile](Dockerfile)
- [Dockerfile.dev](Dockerfile.dev)
- [charts/trueforge/Chart.yaml](charts/trueforge/Chart.yaml)
- [charts/trueforge/README.md](charts/trueforge/README.md)
- [charts/trueforge/templates/NOTES.txt](charts/trueforge/templates/NOTES.txt)
- [charts/trueforge/templates/_helpers.tpl](charts/trueforge/templates/_helpers.tpl)
- [charts/trueforge/templates/controller-deployment.yaml](charts/trueforge/templates/controller-deployment.yaml)
- [charts/trueforge/templates/custom-ca-configmap.yaml](charts/trueforge/templates/custom-ca-configmap.yaml)
- [charts/trueforge/templates/deployment.yaml](charts/trueforge/templates/deployment.yaml)
- [charts/trueforge/templates/hpa.yaml](charts/trueforge/templates/hpa.yaml)
- [charts/trueforge/templates/pdb.yaml](charts/trueforge/templates/pdb.yaml)
- [charts/trueforge/templates/service.yaml](charts/trueforge/templates/service.yaml)
- [charts/trueforge/templates/serviceaccount.yaml](charts/trueforge/templates/serviceaccount.yaml)
- [charts/trueforge/values.yaml](charts/trueforge/values.yaml)

</details>



TrueForge is designed to scale from a single-process local development tool to a multi-replica, production-grade agent harness. The deployment strategy is governed by the `STANDALONE` environment variable, which selects between two primary runtime topologies: **Local Mode** (SQLite) and **Hosted Mode** (Postgres + Redis) [packages/trueforge/src/config.ts:9-13]().

## Deployment Topologies

The system architecture supports different infrastructure requirements based on the intended use case.

| Mode | Best For | Storage | Peering | How to Run |
| :--- | :--- | :--- | :--- | :--- |
| **Local** | Personal use, local dev | SQLite | Disabled | `npx @truefoundry/trueforge` |
| **Hosted** | Teams, Production | Postgres | Redis | Docker Compose / Helm / Railway |

### Local Mode (Standalone)
In local mode, TrueForge runs as a single process. It uses **SQLite** for all persistence (sessions, agents, turns) and disables the Redis peering layer [packages/trueforge/src/config.ts:9-13](). This mode is intended for localhost use only and does not include authentication by default.
- For details, see [Environment Configuration Reference](#6.3).

### Hosted Mode (Distributed)
Hosted mode is required for multi-replica deployments. It replaces SQLite with **Postgres** and uses **Redis** to peer replicas. Peering allows features like turn cancellation and SSE stream handoff to work correctly even if the request lands on a different replica than the one executing the agent loop. In this mode, `STANDALONE` is set to `false` [Dockerfile:16]().
- For details, see [Kubernetes Helm Chart](#6.2).

### Infrastructure Component Mapping

The following diagram bridges the high-level infrastructure components to the specific code entities responsible for their management.

**Infrastructure to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Local Mode"]
        B["Hosted Mode"]
        C["Peering Layer"]
    end

    subgraph "Code Entity Space"
        A --> D["STANDALONE=true"]
        B --> E["STANDALONE=false"]
        
        D --> F["SqliteSessionStore"]
        E --> G["PostgresSessionStore"]
        
        E --> H["RequestReplyExecutor"]
        H --> I["ActiveTurnRegistry"]
        I --> J["RedisClientType"]
    end

    classDef code font-family:monospace;
    class D,E,F,G,H,I,J code;
```
**Sources:**
- `STANDALONE` logic: [packages/trueforge/src/config.ts:9-13]()
- Docker production defaults: [Dockerfile:15-17]()
- Helm distributed mode: [charts/trueforge/README.md:9-10]()

---

## Deployment Targets

### Docker & Container Images
TrueForge provides a production-ready `Dockerfile` that installs the harness directly from npm using the `APP_VERSION` build argument [Dockerfile:7-23](). For development and source builds, `Dockerfile.dev` provides a multi-stage build that compiles from the local pnpm workspace source [Dockerfile.dev:3-7]().
- For details, see [Docker & Container Images](#6.1).

**Sources:**
- Production Dockerfile: [Dockerfile:1-33]()
- Development Dockerfile: [Dockerfile.dev:1-114]()

### Kubernetes & Helm
The official TrueForge Helm chart facilitates deployment into Kubernetes clusters. It supports both bundled infrastructure (using Bitnami subcharts for Postgres and Redis) and external infrastructure providers [charts/trueforge/README.md:36-40](). The chart deploys a separate controller Deployment for periodic control loops such as schedule dispatches [charts/trueforge/values.yaml:74-78]() and handles OIDC authentication configurations, and manages probes and termination grace periods [charts/trueforge/templates/deployment.yaml:43-73]().
- For details, see [Kubernetes Helm Chart](#6.2).

**Sources:**
- Helm chart values: [charts/trueforge/values.yaml:1-172]()
- Deployment template: [charts/trueforge/templates/deployment.yaml:1-125]()
- Controller deployment: [charts/trueforge/templates/controller-deployment.yaml:1-107]()

### Railway Infrastructure as Code
TrueForge includes a Railway infrastructure definition (`.railway/railway.ts`) that provisions an all-in-one project consisting of the TrueForge server service, a dedicated controller service (`dist/controller-main.js`), Postgres, and Redis [.railway/railway.ts:20-91](). It configures environment variables, private networking bindings, and health checks [.railway/railway.ts:32-84]().

**Sources:**
- Railway IaC definition: [.railway/railway.ts:1-98]()

### Local Development Workflow
Developers can run TrueForge from source using `pnpm`. The repository supports a standalone mode for zero-infra SQLite development and a distributed setup backed by local Postgres and Redis containers [packages/trueforge/src/config.ts:9-13]().
- For details, see [Environment Configuration Reference](#6.3).

**Sources:**
- Configuration setup: [packages/trueforge/src/config.ts:1-200]()
- Example environment: [packages/trueforge/.env.example:1-132]()

---

## Configuration Management

The server validates its entire configuration at boot time. If any required environment variables are missing or malformed (such as an invalid `PORT` or a broken `REDIS_URL`), the process fails fast [packages/trueforge/src/config.ts:4-7]().

**Configuration Validation & Persistence Mapping**
```mermaid
graph LR
    subgraph "Environment Sources"
        ENV[".env / Shell / Helm Env"]
    end

    subgraph "Validation Logic (config.ts)"
        V["parseBoolean"]
        P["parsePort"]
        O["parseOidcScopes"]
    end

    subgraph "Storage Providers"
        PG["Postgres (externalPostgres)"]
        RD["Redis (externalRedis)"]
        SL["SQLite (SQLITE_PATH)"]
    end

    ENV --> V & P & O
    V --> SL
    P --> PG
    O --> RD
```
**Sources:**
- Configuration validation: [packages/trueforge/src/config.ts:78-127]()
- Helm environment wiring: [charts/trueforge/templates/deployment.yaml:70-71]()
- External infrastructure values: [charts/trueforge/values.yaml:169-180]()

### Key Environment Variables
A subset of critical variables controls the harness behavior:
- `PORT`: The HTTP port, default `8790` [packages/trueforge/src/config.ts:21]().
- `PUBLIC_BASE_URL`: The public origin, required for OIDC and MCP OAuth callbacks [charts/trueforge/values.yaml:61-63]().
- `GRACEFUL_TIMEOUT_SECONDS`: Time allowed to drain active turns on `SIGTERM`, typically `30`s [charts/trueforge/values.yaml:64-65]().
- `STANDALONE`: Toggles between single-process SQLite and multi-replica Postgres/Redis modes [packages/trueforge/src/config.ts:9-13]().

For a complete list of variables and their validation rules, see [Environment Configuration Reference](#6.3).

**Sources:**
- Configuration loader: [packages/trueforge/src/config.ts:1-200]()
- Environment example: [packages/trueforge/.env.example:1-132]()

---

