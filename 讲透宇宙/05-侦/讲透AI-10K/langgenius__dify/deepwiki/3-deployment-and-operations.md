<!-- source: DeepWiki mcp.deepwiki.com · repo langgenius/dify · page 3 Deployment and Operations · fetched 2026-11-19 -->

# Deployment and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [api/Dockerfile](api/Dockerfile)
- [api/providers/vdb/README.md](api/providers/vdb/README.md)
- [dify-agent-runtime/Makefile](dify-agent-runtime/Makefile)
- [dify-agent-runtime/README.md](dify-agent-runtime/README.md)
- [dify-agent-runtime/benchmarks/e2e_test.go](dify-agent-runtime/benchmarks/e2e_test.go)
- [dify-agent-runtime/cmd/runner-exit/main.go](dify-agent-runtime/cmd/runner-exit/main.go)
- [dify-agent-runtime/cmd/runner/main.go](dify-agent-runtime/cmd/runner/main.go)
- [dify-agent-runtime/cmd/sanitize-pty/main.go](dify-agent-runtime/cmd/sanitize-pty/main.go)
- [dify-agent-runtime/docker/Dockerfile](dify-agent-runtime/docker/Dockerfile)
- [dify-agent-runtime/docker/sync-e2b-template.sh](dify-agent-runtime/docker/sync-e2b-template.sh)
- [dify-agent-runtime/go.mod](dify-agent-runtime/go.mod)
- [dify-agent-runtime/go.sum](dify-agent-runtime/go.sum)
- [dify-agent-runtime/internal/agentcli/env.go](dify-agent-runtime/internal/agentcli/env.go)
- [dify-agent-runtime/internal/cmdutil/cmdutil.go](dify-agent-runtime/internal/cmdutil/cmdutil.go)
- [dify-agent-runtime/internal/envvar/envvar.go](dify-agent-runtime/internal/envvar/envvar.go)
- [dify-agent-runtime/internal/jobmode/mode.go](dify-agent-runtime/internal/jobmode/mode.go)
- [dify-agent-runtime/internal/jobmode/mode_test.go](dify-agent-runtime/internal/jobmode/mode_test.go)
- [dify-agent-runtime/internal/landlock/config.go](dify-agent-runtime/internal/landlock/config.go)
- [dify-agent-runtime/internal/landlock/landlock_linux.go](dify-agent-runtime/internal/landlock/landlock_linux.go)
- [dify-agent-runtime/internal/server/config.go](dify-agent-runtime/internal/server/config.go)
- [dify-agent-runtime/internal/server/db.go](dify-agent-runtime/internal/server/db.go)
- [dify-agent-runtime/internal/server/db_test.go](dify-agent-runtime/internal/server/db_test.go)
- [dify-agent-runtime/internal/server/service.go](dify-agent-runtime/internal/server/service.go)
- [dify-agent-runtime/tests/acceptance_test.go](dify-agent-runtime/tests/acceptance_test.go)
- [dify-agent/Dockerfile](dify-agent/Dockerfile)
- [dify-agent/docs/dify-agent/guide/openshell.md](dify-agent/docs/dify-agent/guide/openshell.md)
- [dify-agent/src/dify_agent/runtime_backend/openshell.py](dify-agent/src/dify_agent/runtime_backend/openshell.py)
- [docker/envs/core-services/dify-agent.defaults](docker/envs/core-services/dify-agent.defaults)

</details>



This document provides an overview of deployment strategies and operational considerations for the Dify platform. It covers the service architecture, deployment methods, configuration management, runtime modes, and volume management necessary to deploy and operate Dify in production environments.

As a parent page, this section maintains a high-level overview. For detailed technical specifications, refer to the child pages:
- [Docker Build Process and Multi-Stage Images](#3.1) — Multi-stage Dockerfile architecture, build optimization, and image creation for API and Web services.
- [Environment Configuration and Runtime Modes](#3.2) — Container entrypoint logic, `MODE` environment variable, and different runtime configurations (`api`, `worker`, `beat`, `job`) [api/docker/entrypoint.sh:21-106]().
- [Storage Backends and Vector Database Configuration](#3.3) — OpenDAL storage abstraction, S3/OSS/Azure configuration, and vector database options (23+ implementations) [api/providers/vdb/README.md]().
- [Background Task Processing with Celery](#3.4) — Celery worker configuration, queue topology, task scheduling with Beat, and async processing patterns [api/docker/entrypoint.sh:38-42]().
- [Cross-Environment Migration and Import/Export Tooling](#3.5) — How app/workflow DSL export/import works across environments, including migration wizards and dependency packaging for tools/plugins.
- [Data Retention, Cleanup and Log Archival](#3.6) — Retention services for conversations and workflow runs, free-plan expired log cleanup, message cleaning, and archival/restore paths.

For development environment setup, see [Development Environment Setup](#11.1). For system architecture details, see [System Architecture Overview](#2).

---

## Deployment Architecture

The Dify platform consists of multiple containerized services orchestrated via Docker Compose or Kubernetes. The architecture separates concerns into distinct service layers: presentation (`web`), application (`api`), background processing (`worker`/`beat`), execution isolation (`dify-agent-runtime`), and data persistence (`db_postgres`, `redis`).

### Service Topology

```mermaid
graph TB
    subgraph "Entry Layer"
        Nginx["nginx<br/>(Reverse Proxy)<br/>Port 80/443"]
    end
    
    subgraph "Application Layer"
        API["api<br/>dify-api<br/>api/Dockerfile<br/>MODE=api<br/>Port 5001"]
        Web["web<br/>dify-web<br/>Port 3000"]
    end
    
    subgraph "Processing Layer"
        Worker["worker<br/>dify-api<br/>api/docker/entrypoint.sh<br/>MODE=worker<br/>Celery Workers"]
        WorkerBeat["worker_beat<br/>dify-api<br/>api/docker/entrypoint.sh<br/>MODE=beat"]
    end
    
    subgraph "Execution Layer"
        DifyAgentRuntime["dify-agent-runtime<br/>shellctl server<br/>dify-agent-runtime/docker/Dockerfile<br/>Port 5004"]
        DifyAgentBackend["dify-agent-backend<br/>FastAPI server<br/>dify-agent/Dockerfile<br/>Port 5050"]
        PluginDaemon["plugin_daemon<br/>langgenius/dify-plugin-daemon<br/>Port 5002"]
    end
    
    subgraph "Data Layer"
        DBPostgres["db_postgres<br/>postgres:15-alpine<br/>Port 5432<br/>PGDATA"]
        DBMySQL["db_mysql<br/>mysql:8.0<br/>(Optional)"]
        Redis["redis<br/>redis:6-alpine<br/>Port 6379<br/>REDIS_PASSWORD"]
    end
    
    subgraph "Network Isolation"
        SSRFProxy["ssrf_proxy<br/>squid<br/>Port 3128"]
    end
    
    Nginx --> Web
    Nginx --> API
    
    API --> DBPostgres
    API --> DBMySQL
    API --> Redis
    API --> DifyAgentBackend
    API --> PluginDaemon
    
    DifyAgentBackend --> DifyAgentRuntime
    DifyAgentRuntime --> SSRFProxy
    
    Worker --> DBPostgres
    Worker --> DBMySQL
    Worker --> Redis
    
    WorkerBeat --> Redis
    
    API --> SSRFProxy
    
    Web -.CONSOLE_API_URL.-> API
```

Sources: [api/Dockerfile:1-132](), [dify-agent/Dockerfile:1-68](), [dify-agent-runtime/docker/Dockerfile:1-85]()

**Service Dependencies and Startup Order**

```mermaid
graph TB
    InitPermissions["init_permissions<br/>busybox:latest<br/>chown -R 1001:1001"]
    
    DBPostgres["db_postgres<br/>healthcheck: pg_isready"]
    DBMySQL["db_mysql<br/>healthcheck: SELECT 1"]
    Redis["redis<br/>healthcheck: redis-cli ping"]
    
    DifyAgentRuntime["dify-agent-runtime"]
    DifyAgentBackend["dify-agent-backend<br/>dify-agent/Dockerfile<br/>depends_on: DifyAgentRuntime"]
    
    API["api<br/>api/Dockerfile<br/>depends_on: db_postgres, redis, DifyAgentBackend"]
    Worker["worker<br/>api/docker/entrypoint.sh<br/>MODE=worker<br/>depends_on: db_postgres, redis"]
    WorkerBeat["worker_beat<br/>api/docker/entrypoint.sh<br/>MODE=beat<br/>depends_on: db_postgres, redis"]
    
    InitPermissions -->|service_completed_successfully| API
    InitPermissions -->|service_completed_successfully| Worker
    InitPermissions -->|service_completed_successfully| WorkerBeat
    
    DBPostgres -->|service_healthy| API
    DBPostgres -->|service_healthy| Worker
    DBPostgres -->|service_healthy| WorkerBeat
    
    DBMySQL -->|service_healthy| API
    DBMySQL -->|service_healthy| Worker
    DBMySQL -->|service_healthy| WorkerBeat
    
    Redis -->|service_started| API
    Redis -->|service_started| Worker
    Redis -->|service_started| WorkerBeat

    DifyAgentRuntime -->|service_healthy| DifyAgentBackend
    DifyAgentBackend -->|service_healthy| API
```

Sources: [api/Dockerfile:1-132](), [dify-agent/Dockerfile:1-68](), [dify-agent-runtime/docker/Dockerfile:1-85]()

---

## Deployment Methods

### Docker Compose Deployment

Docker Compose is the recommended method for development, testing, and small-scale production deployments. Pre-configured compose files orchestrate all necessary services including API, Web, worker, databases, Redis, sandbox, and plugin daemon. For details on multi-stage Docker builds, see [Docker Build Process and Multi-Stage Images](#3.1).

**Key Files**:
- `docker/docker-compose.yaml` — main compose file
- `docker/docker-compose.middleware.yaml` — focused middleware and core services stack
- Environment files (`api/.env`, `web/.env.local`, `docker/middleware.env`) for environment variable customization [api/README.md:9-15]()

**Deployment Steps**:
1. **Configure Environment**: Run `./dev/setup` to copy and initialize configuration templates [api/README.md:9-13]().
2. **Launch Middleware**: Start databases and Redis containers [api/README.md:17-21]().
3. **Start Application Services**: Run API, worker, and web services using development scripts or container profiles [api/README.md:23-43]().

Sources: [api/README.md:1-53](), [dev/start-worker:1-43]()

---

## Service Components

### API Service (`api`)

The API service is the main application server, serving both console and runtime APIs.
- **Image**: Built from `api/Dockerfile` using a Python 3.13 slim bookworm base with `uv` package management [api/Dockerfile:5-33]().
- **Entrypoint Script**: Custom `api/docker/entrypoint.sh` handles database migrations via `flask upgrade-db` and dispatches execution based on the `MODE` environment variable [api/docker/entrypoint.sh:11-19]().
- **Runtime Mode**: `MODE=api` executes Gunicorn with `geventwebsocket.gunicorn.workers.GeventWebSocketWorker` to support long-running streaming responses and WebSockets [api/docker/entrypoint.sh:160-168]().
- **Port**: 5001 by default [api/Dockerfile:45]().

**Startup Logic Diagram** (from `api/docker/entrypoint.sh`):

```mermaid
graph LR
    Start["/entrypoint.sh"] --> CheckMigration{"MIGRATION_ENABLED == true?"}
    CheckMigration -->|Yes| RunMigration["flask upgrade-db"]
    RunMigration --> CheckMode{"MODE value?"}
    CheckMigration -->|No| CheckMode
    CheckMode -->|api| StartGunicorn["Start Gunicorn Server"]
    CheckMode -->|worker| StartWorker["Start Celery Worker"]
    CheckMode -->|beat| StartBeat["Start Celery Beat"]
    CheckMode -->|job| RunJob["Run Flask CLI Job"]
    
    StartGunicorn --> Ready["API Ready on Port 5001"]
```

Sources: [api/Dockerfile:1-132](), [api/docker/entrypoint.sh:1-168]()

### Worker Service (`worker`)

The Worker service runs asynchronous background tasks using Celery. For comprehensive details on background queue topologies and scheduling, see [Background Task Processing with Celery](#3.4).
- **Image**: Shares the `api` image [api/Dockerfile:1-132]().
- **Runtime Mode**: `MODE=worker` runs `celery worker` [api/docker/entrypoint.sh:21]().
- **Queue Configuration**: Processes dedicated task queues such as `dataset`, `pipeline`, `workflow`, `mail`, `ops_trace`, `plugin`, and `retention` [api/docker/entrypoint.sh:38-42](), [dev/start-worker:22-43]().

**Queue Communication Diagram**:

```mermaid
graph LR
    Redis["Redis<br/>CELERY_BROKER_URL<br/>Port 6379"] --> DatasetQueue["dataset queue<br/>(Document Indexing)"]
    Redis --> GenQueue["pipeline queue<br/>(LLM Processing)"]
    Redis --> MailQueue["mail queue<br/>(Email Delivery)"]
    Redis --> OpsTraceQueue["ops_trace queue<br/>(Tracing Data)"]
    Redis --> SummaryQueue["dataset_summary queue<br/>(Summary Generation)"]
    
    DatasetQueue --> Worker["Celery Worker<br/>api/docker/entrypoint.sh"]
    GenQueue --> Worker
    MailQueue --> Worker
    OpsTraceQueue --> Worker
    SummaryQueue --> Worker
```

Sources: [api/docker/entrypoint.sh:20-104](), [dev/start-worker:1-43]()

### Worker Beat Service (`worker_beat`)
- **Runtime Mode**: `MODE=beat` executes `celery beat` for time-based recurring task scheduling [api/docker/entrypoint.sh:105-106]().

Sources: [api/docker/entrypoint.sh:105-106]()

### Web Service (`web`)
- **Image**: Built from `web/Dockerfile` using Next.js [web/Dockerfile:38-47]().
- **Port**: 3000 [web/Dockerfile:58]().

Sources: [web/Dockerfile:38-58]()

### Dify Agent Runtime (`dify-agent-runtime`)

The `dify-agent-runtime` is a Go-based `shellctl` server (`dify-agent-runtime/cmd/shellctl`) providing a sandboxed execution environment for agent-managed jobs.
- **Image**: Built from `dify-agent-runtime/docker/Dockerfile` using a multi-stage build process, compiling Go binaries (`shellctl`, `sanitize-pty`, `runner-exit`, `runner`) and setting up Python, Node.js, pnpm, and uv [dify-agent-runtime/docker/Dockerfile:1-85]().
- **Execution Modes**: Supports `pty` for interactive jobs and `stdio` for bounded, machine-readable control commands [dify-agent-runtime/README.md:39-48]().
- **Path Isolation**: Employs Landlock sandbox on Linux (kernel ≥ 5.13) via `internal/landlock` to restrict filesystem access for agent jobs, with configurable read-write, read-only+exec, and denied paths [dify-agent-runtime/README.md:101-122](), [dify-agent-runtime/cmd/runner/main.go:106](). This can be disabled via `SHELLCTL_ENABLE_PATH_ISOLATION=false` [dify-agent-runtime/README.md:122]().
- **Home Snapshot**: Provides API routes (`/v1/snapshot/save`, `/v1/snapshot/restore`) managed by `internal/server` for saving and restoring the agent's `$HOME` directory as a tar+zstd stream [dify-agent-runtime/README.md:128-158](), [dify-agent-runtime/internal/server/service.go:1-36]().
- **Configuration**: Configured via environment variables like `SHELLCTL_AUTH_TOKEN` and `SHELLCTL_SNAPSHOT_TIMEOUT` [dify-agent-runtime/internal/server/config.go:31-34]().
- **Port**: 5004 by default [dify-agent-runtime/docker/Dockerfile:82]().

**Agent Runtime Execution Flow**:

```mermaid
graph TD
    Tmux["tmux"] --> RunnerParent["shellctl-runner (Parent Mode)<br/>cmd/runner/main.go:parentMode"]
    RunnerParent --> LoadEnv["Load Environment Variables<br/>(from .job-env.json)"]
    LoadEnv --> ForkChild["Fork shellctl-runner --exec"]
    ForkChild --> RunnerChild["shellctl-runner (Child Mode)<br/>cmd/runner/main.go:childMode"]
    RunnerChild --> ApplyLandlock["Apply Landlock Restrictions<br/>internal/landlock"]
    ApplyLandlock --> ExecScript["Exec User Script"]
    ExecScript -- "Exit Code" --> RunnerParent
    RunnerParent --> RecordExit["Record Exit Artifacts<br/>runner-exit-code, runner-ended-at<br/>cmd/runner/main.go:runCommandAndRecordExit"]
```

Sources: [dify-agent-runtime/cmd/runner/main.go:1-48](), [dify-agent-runtime/README.md:101-122](), [dify-agent-runtime/internal/server/service.go:1-36]()

### Dify Agent Backend (`dify-agent-backend`)

This is a dedicated Python FastAPI server for the standalone Dify Agent backend.
- **Image**: Built from `dify-agent/Dockerfile`, installing the `[server]` extra for `dify-agent` to include FastAPI, Uvicorn, etc. [dify-agent/Dockerfile:1-34]().
- **Port**: 5050 by default [dify-agent/Dockerfile:66]().
- **Dependencies**: Relies on the `dify-agent-runtime` for sandboxed execution.

Sources: [dify-agent/Dockerfile:1-68]()

---

## Configuration Management and Runtimes

Configuration values are injected via environment files and validated using Pydantic settings models. Depending on the `MODE` variable passed to `api/docker/entrypoint.sh`, the container acts as an API server (`api`), a task consumer (`worker`), a scheduler (`beat`), or a one-off operations runner (`job`) [api/docker/entrypoint.sh:21-153]().

For detailed configuration parameters, storage drivers, and vector database backends, see [Storage Backends and Vector Database Configuration](#3.3) and [Environment Configuration and Runtime Modes](#3.2).

Sources: [api/docker/entrypoint.sh:1-168](), [api/Dockerfile:1-132]()

---

