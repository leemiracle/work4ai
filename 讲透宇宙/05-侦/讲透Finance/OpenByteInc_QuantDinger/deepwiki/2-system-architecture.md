<!-- source: DeepWiki mcp.deepwiki.com · repo OpenByteInc/QuantDinger · page 2 System Architecture · fetched 2026-11-12 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [README.md](README.md)
- [backend_api_python/Dockerfile](backend_api_python/Dockerfile)
- [backend_api_python/app/openapi/__init__.py](backend_api_python/app/openapi/__init__.py)
- [backend_api_python/app/routes/settings.py](backend_api_python/app/routes/settings.py)
- [backend_api_python/env.example](backend_api_python/env.example)
- [docker-compose.ghcr.yml](docker-compose.ghcr.yml)
- [docker-compose.yml](docker-compose.yml)
- [docs/README_CN.md](docs/README_CN.md)
- [docs/agent/AGENT_ENVIRONMENT_DESIGN.md](docs/agent/AGENT_ENVIRONMENT_DESIGN.md)
- [docs/deployment/CLOUD_DEPLOYMENT_CN.md](docs/deployment/CLOUD_DEPLOYMENT_CN.md)
- [docs/deployment/CLOUD_DEPLOYMENT_EN.md](docs/deployment/CLOUD_DEPLOYMENT_EN.md)

</details>



QuantDinger v5 utilizes a multi-process, containerized architecture designed for high availability and strict separation of concerns [README.md:73-89](). The system is organized into distinct functional roles, ensuring that high-frequency trading loops, heavy AI computations, and HTTP request handling do not interfere with one another.

## Multi-Process Topology

The architecture is centered around a single backend Docker image that is reused across multiple containers, each assuming a specific role defined by its entrypoint command [README.md:137-146](). This approach simplifies deployment while allowing for independent scaling and resource allocation.

### Component Interaction Diagram
The following diagram illustrates the relationship between the client layer, the core API, and the specialized worker processes.

**QuantDinger Runtime Topology**
```mermaid
flowchart TB
    subgraph Clients["Client Layer"]
        C["Web / Mobile / API / MCP"]
    end

    subgraph Frontend["Ingress"]
        FE["Nginx frontend services"]
    end

    subgraph Core["Backend Services"]
        API["Flask + Gunicorn API"]
        TW["trading-worker"]
        SW["scheduler-worker"]
        CW["celery-worker"]
        BEAT["celery-beat"]
        MIG["migration"]
    end

    subgraph Persistence["State & Messaging"]
        PG[("PostgreSQL 18")]
        CACHE[("Redis cache")]
        JOBS[("Redis jobs")]
    end

    C --> FE --> API
    API --> PG
    API --> CACHE
    API -->|"durable commands"| PG
    TW -->|"leases, orders, heartbeats"| PG
    SW -->|"schedules, heartbeats"| PG
    API -->|"finite async jobs"| JOBS
    BEAT --> JOBS --> CW
    CW --> PG
    MIG --> PG
```
Sources: [README.md:104-135](), [docker-compose.yml:160-260]()

## Process Roles and Ownership

QuantDinger enforces strict ownership rules to prevent race conditions and duplicate trade execution.

| Process Role | Primary Responsibility | Code Reference |
| :--- | :--- | :--- |
| `migration` | Idempotent schema application using `init.sql`. | [docker-compose.yml:160-166]() |
| `backend` | HTTP API, authentication, and command submission. | [docker-compose.yml:186-192]() |
| `trading-worker` | Long-lived strategy runtimes and order reconciliation. | [README.md:143-143]() |
| `scheduler-worker` | Periodic portfolio and deployment management. | [README.md:144-144]() |
| `celery-worker` | Finite AI analysis, backtests, and report generation. | [README.md:145-145]() |

For a deep dive into startup ordering and health check logic, see [Process Roles and Worker Model](#2.1).

Sources: [README.md:139-146](), [backend_api_python/env.example:64-73]()

## Concurrency and Lease Model

To coordinate multiple workers without a centralized orchestrator, QuantDinger uses a **Durable Command Pattern** and a **Lease Model** backed by PostgreSQL. 

1.  **Durable Commands**: The API writes "intents" to the database rather than calling workers directly.
2.  **Strategy Leases**: Workers must acquire a lease in the `qd_strategy_runtime_leases` table to execute a strategy [backend_api_python/env.example:71-71]().
3.  **Fencing**: Heartbeats and fencing tokens prevent "zombie" workers from executing trades after a network partition.

For details on how race conditions are prevented, see [Concurrency and Lease Model](#2.2).

Sources: [README.md:123-125](), [backend_api_python/env.example:66-71]()

## Data Persistence Strategy

The system distinguishes between **Durable State** (PostgreSQL), **Transient Cache** (Redis Cache), and **Task Messaging** (Redis Jobs).

*   **PostgreSQL**: Stores the source of truth, including strategy code, trade history, and account credentials.
*   **Redis Cache**: Used for high-frequency market data and UI state to reduce DB load [docker-compose.yml:116-136]().
*   **Redis Jobs**: A separate Redis instance with `noeviction` policies specifically for Celery task queuing [docker-compose.yml:138-158]().

For the complete schema overview and table relationships, see [Database Schema and Persistence](#2.3).

Sources: [README.md:77-81](), [docker-compose.yml:78-158]()

## System Entity Mapping
This diagram maps logical system components to their specific implementation entities in the codebase.

**Code Entity Mapping**
```mermaid
graph LR
    subgraph "Logic Space"
        API_Layer["HTTP API Surface"]
        Strategy_Exec["Strategy Execution"]
        Task_Queue["Async Task Queue"]
        DB_Schema["Schema Management"]
    end

    subgraph "Code Space"
        API_Layer --> Flask_App["run.py"]
        API_Layer --> Routes["app/routes/"]
        
        Strategy_Exec --> TW_Proc["QD_PROCESS_ROLE=trading-worker"]
        Strategy_Exec --> Lease_Table["qd_strategy_runtime_leases"]
        
        Task_Queue --> Celery_App["app/services/celery.py"]
        Task_Queue --> Redis_Jobs["redis-jobs container"]
        
        DB_Schema --> Mig_Cmd["app.commands.migrate"]
        DB_Schema --> Init_SQL["migrations/init.sql"]
    end
```
Sources: [DEVELOPMENT.md:41-55](), [docker-compose.yml:160-200](), [backend_api_python/env.example:65-71]()

---

### Child Pages
*   **[Process Roles and Worker Model](#2.1)**: Container roles, heartbeats, and the command pipeline.
*   **[Concurrency and Lease Model](#2.2)**: Fencing tokens, `SKIP LOCKED` semantics, and idempotency.
*   **[Database Schema and Persistence](#2.3)**: PostgreSQL table structures and migration logic.

---

