<!-- source: DeepWiki mcp.deepwiki.com · repo dstackai/dstack · page 2 Server · fetched 2026-11-16 -->

# Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mkdocs/docs/concepts/gateways.md](mkdocs/docs/concepts/gateways.md)
- [mkdocs/docs/concepts/metrics.md](mkdocs/docs/concepts/metrics.md)
- [mkdocs/docs/guides/server-deployment.md](mkdocs/docs/guides/server-deployment.md)
- [mkdocs/docs/reference/env.md](mkdocs/docs/reference/env.md)
- [src/dstack/_internal/cli/utils/gateway.py](src/dstack/_internal/cli/utils/gateway.py)
- [src/dstack/_internal/core/models/gateways.py](src/dstack/_internal/core/models/gateways.py)
- [src/dstack/_internal/server/app.py](src/dstack/_internal/server/app.py)
- [src/dstack/_internal/server/compatibility/gateways.py](src/dstack/_internal/server/compatibility/gateways.py)
- [src/dstack/_internal/server/identity.py](src/dstack/_internal/server/identity.py)
- [src/dstack/_internal/server/models.py](src/dstack/_internal/server/models.py)
- [src/dstack/_internal/server/services/gateways/__init__.py](src/dstack/_internal/server/services/gateways/__init__.py)
- [src/dstack/_internal/server/services/jobs/__init__.py](src/dstack/_internal/server/services/jobs/__init__.py)
- [src/dstack/_internal/server/services/prometheus/__init__.py](src/dstack/_internal/server/services/prometheus/__init__.py)
- [src/dstack/_internal/server/services/prometheus/client_metrics.py](src/dstack/_internal/server/services/prometheus/client_metrics.py)
- [src/dstack/_internal/server/settings.py](src/dstack/_internal/server/settings.py)
- [src/dstack/_internal/server/testing/common.py](src/dstack/_internal/server/testing/common.py)
- [src/dstack/_internal/server/utils/otel/utils.py](src/dstack/_internal/server/utils/otel/utils.py)
- [src/dstack/api/server/__init__.py](src/dstack/api/server/__init__.py)
- [src/tests/_internal/server/compatibility/test_gateways.py](src/tests/_internal/server/compatibility/test_gateways.py)
- [src/tests/_internal/server/routers/test_gateways.py](src/tests/_internal/server/routers/test_gateways.py)
- [src/tests/_internal/server/utils/test_tracing.py](src/tests/_internal/server/utils/test_tracing.py)

</details>



The `dstack` server is the central orchestration component of the platform, responsible for managing workloads across different cloud providers and on-premises infrastructure. It handles API requests from clients, provisions compute resources through various backends, manages runs and jobs, and monitors the health of instances.

## Architecture Overview

The server is built using **FastAPI** and utilizes **SQLAlchemy** for database interactions. It follows a service-oriented architecture where routers handle HTTP logic and delegate business logic to a dedicated services layer.

```mermaid
graph TB
    subgraph "Server Components [src/dstack/_internal/server]"
        app["FastAPI Application\n(app.py)"]
        routers["Routers\n(routers/)"]
        services["Services Layer\n(services/)"]
        models["SQLAlchemy Models\n(models.py)"]
        bg["Background Tasks\n(background/)"]
    end

    subgraph "Storage & Config"
        db[("Database\n(SQLite/Postgres)")]
        conf["config.yml\n(ServerConfigManager)"]
    end

    subgraph "External"
        client["dstack CLI/SDK\n(APIClient)"]
        backends["Cloud Backends\n(AWS, GCP, etc.)"]
        runners["Runner/Shim\n(on Instances)"]
    end

    client -->|"HTTP API"| routers
    routers --> services
    services --> models
    models --> db
    services -->|"Provision"| backends
    bg -->|"Orchestrate"| services
    runners <-->|"Heartbeats/Logs"| services
    app -->|"Load"| conf
```

**Sources:**
- [src/dstack/_internal/server/app.py:88-103]() (FastAPI app creation)
- [src/dstack/_internal/server/models.py:200-203]() (SQLAlchemy Base)
- [src/dstack/_internal/server/services/config.py:53-54]() (`ServerConfigManager` definition)

## Server Lifecycle

The server follows a managed lifecycle using FastAPI's lifespan mechanism, ensuring database migrations and background processors are initialized before accepting traffic.

```mermaid
sequenceDiagram
    participant OS as Operating System
    participant App as FastAPI App
    participant DB as Database (Alembic)
    participant CM as ServerConfigManager
    participant BG as Background Tasks

    OS->>App: Start (dstack server)
    App->>DB: migrate()
    App->>CM: load_config()
    App->>CM: apply_encryption()
    App->>CM: apply_config()
    App->>BG: start_scheduled_tasks()
    App->>BG: start_pipeline_tasks()
    Note over App: Listening on DSTACK_SERVER_PORT
    App->>OS: Ready
```

**Sources:**
- [src/dstack/_internal/server/app.py:107-175]() (Lifespan implementation)
- [src/dstack/_internal/server/app.py:121-121]() (Database migration call)
- [src/dstack/_internal/server/app.py:131-157]() (Config application)

## Core Components

The following sections provide a high-level overview of the server's subsystems. For technical details, follow the links to the respective child pages.

### Server Configuration
The server is configured via `config.yml` (located in `DSTACK_SERVER_DIR`) and environment variables. It supports multi-replica deployments when using PostgreSQL and handles sensitive data through an internal encryption layer.
*For details, see [Server Configuration](#2.1).*

### FastAPI Application
The API layer defines the interface for the CLI and Web UI. It includes routers for projects, runs, backends, gateways, and more. It also manages authentication via `Bearer` tokens and ensures client-server version compatibility.
*For details, see [FastAPI Application](#2.2).*

### Run and Job Orchestration
This is the "brain" of the server. It translates high-level `RunSpec` (from `dstack.yml`) into executable `JobSpec` objects. It manages the planning phase, where the server determines the best instance offers across configured backends.
*For details, see [Run and Job Orchestration](#2.3).*

### Job Processing Pipeline
The server uses a background pipeline to transition jobs through states (e.g., `SUBMITTED` -> `PROVISIONING` -> `RUNNING`). This system handles the coordination between the server and the `runner` executing on the instance.
*For details, see [Job Processing Pipeline](#2.4).*

### Instance Lifecycle Management
The server manages the full lifecycle of cloud VMs and on-premise servers. This includes provisioning via backend-specific APIs, health checks, and automatic termination based on idle policies.
*For details, see [Instance Lifecycle Management](#2.5).*

### Background Tasks System
Beyond the job pipeline, the server runs several background tasks for system maintenance, such as event TTL cleanup, instance health probing, and gateway connection pooling.
*For details, see [Background Tasks System](#2.6).*

### Services Layer
The services layer ([src/dstack/_internal/server/services/]()) encapsulates the business logic for every resource type. It abstracts database operations and provides a consistent internal API for routers and background tasks.
*For details, see [Services Layer](#2.7).*

## Data Persistence

The server supports two database dialects: **SQLite** (default for local use) and **PostgreSQL** (recommended for production).

| Entity | Code Model | Table Name |
| :--- | :--- | :--- |
| **Run** | `RunModel` | `runs` |
| **Job** | `JobModel` | `jobs` |
| **Instance** | `InstanceModel` | `instances` |
| **Gateway** | `GatewayModel` | `gateways` |
| **Project** | `ProjectModel` | `projects` |
| **User** | `UserModel` | `users` |

**Sources:**
- [src/dstack/_internal/server/models.py:200-210]() (Base models)
- [src/dstack/_internal/server/settings.py:24-26]() (Database URL configuration)

## Observability

The server includes built-in support for:
- **OpenTelemetry**: Tracing, metrics, and logs export.
- **Sentry**: Error tracking and performance monitoring.
- **Prometheus**: A `/metrics` endpoint for scraping server and workload metrics.

**Sources:**
- [src/dstack/_internal/server/app.py:98-102]() (OTel configuration)
- [src/dstack/_internal/server/app.py:109-118]() (Sentry initialization)
- [src/dstack/_internal/server/services/prometheus/client_metrics.py:1-10]() (Prometheus metrics)

**Sources:**
- [src/dstack/_internal/server/app.py:1-200]()
- [src/dstack/_internal/server/settings.py:1-150]()
- [src/dstack/_internal/server/models.py:1-250]()

---

