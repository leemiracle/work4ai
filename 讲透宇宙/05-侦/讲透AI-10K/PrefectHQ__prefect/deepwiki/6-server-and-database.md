<!-- source: DeepWiki mcp.deepwiki.com · repo PrefectHQ/prefect · page 6 Server and Database · fetched 2026-11-19 -->

# Server and Database

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [client/pyproject.toml](client/pyproject.toml)
- [pyproject.toml](pyproject.toml)
- [src/prefect/bundles/_file_collector.py](src/prefect/bundles/_file_collector.py)
- [src/prefect/server/api/_ui_static.py](src/prefect/server/api/_ui_static.py)
- [src/prefect/server/api/deployments.py](src/prefect/server/api/deployments.py)
- [src/prefect/server/api/flow_runs.py](src/prefect/server/api/flow_runs.py)
- [src/prefect/server/api/flows.py](src/prefect/server/api/flows.py)
- [src/prefect/server/api/saved_searches.py](src/prefect/server/api/saved_searches.py)
- [src/prefect/server/api/server.py](src/prefect/server/api/server.py)
- [src/prefect/server/api/task_runs.py](src/prefect/server/api/task_runs.py)
- [src/prefect/server/models/deployments.py](src/prefect/server/models/deployments.py)
- [src/prefect/server/orchestration/core_policy.py](src/prefect/server/orchestration/core_policy.py)
- [src/prefect/server/schemas/states.py](src/prefect/server/schemas/states.py)
- [src/prefect/utilities/filesystem/__init__.py](src/prefect/utilities/filesystem/__init__.py)
- [tests/server/api/test_server.py](tests/server/api/test_server.py)
- [tests/server/models/test_deployments.py](tests/server/models/test_deployments.py)
- [tests/server/orchestration/api/test_deployments.py](tests/server/orchestration/api/test_deployments.py)
- [tests/server/orchestration/api/test_flow_runs.py](tests/server/orchestration/api/test_flow_runs.py)
- [tests/server/orchestration/api/test_flows.py](tests/server/orchestration/api/test_flows.py)
- [tests/server/orchestration/api/test_task_runs.py](tests/server/orchestration/api/test_task_runs.py)
- [tests/server/orchestration/test_core_policy.py](tests/server/orchestration/test_core_policy.py)
- [tests/typesafety/test_automations.yml](tests/typesafety/test_automations.yml)
- [tests/typesafety/test_flows.yml](tests/typesafety/test_flows.yml)
- [tests/typesafety/test_tasks.yml](tests/typesafety/test_tasks.yml)
- [uv.lock](uv.lock)

</details>





## Purpose and Scope

This page provides an overview of Prefect's server-side infrastructure, which consists of three primary components:

1.  **FastAPI Server**: A REST API server that handles client requests, serves the UI, and manages workflow state.
2.  **Database Layer**: PostgreSQL or SQLite persistence managed through SQLAlchemy ORM with Alembic migrations.
3.  **Orchestration Engine**: A policy-based system that enforces business rules for state transitions (e.g., retries, caching, and concurrency).

This page introduces the architecture and relationships between these components. For detailed information about specific aspects:
- For FastAPI endpoints and request handling, see [FastAPI Server](#6.1)
- For ORM models and state transition rules, see [Database Models and Orchestration Policies](#6.2)
- For background services like the Scheduler and LateRuns, see [Background Services](#6.3)
- For local development workflows and CLI commands, see [Development Server Commands](#6.4)

---

## System Architecture

The server and database system forms the persistence and coordination layer of Prefect. All workflow state, configuration, and execution history flows through this layer.

### Overall Component Relationships

```mermaid
graph TB
    subgraph "Client Layer"
        [PrefectClient] -->|"HTTP/REST"| [FastAPI_App]
        [CLI_Commands] -->|"HTTP/REST"| [FastAPI_App]
    end
    
    subgraph "FastAPI Server Layer"
        [FastAPI_App] -- "src/prefect/server/api/server.py" --> [Routers]
        
        subgraph "API Routers"
            [Routers] --> [api.flow_runs.router]
            [Routers] --> [api.deployments.router]
            [Routers] --> [api.task_runs.router]
            [Routers] --> [api.events.router]
        end
        
        subgraph "Background Services"
            [Scheduler]
            [LateRuns]
            [Foreman]
        end
    end
    
    subgraph "Orchestration & Logic"
        [api.flow_runs.router] --> [CoreFlowPolicy]
        [api.task_runs.router] --> [CoreTaskPolicy]
        
        [CoreFlowPolicy] --> [models.flow_runs]
        [CoreTaskPolicy] --> [models.task_runs]
    end
    
    subgraph "Database Layer"
        [models.flow_runs] --> [PrefectDBInterface]
        [PrefectDBInterface] --> [orm_models]
        
        [PrefectDBInterface] -- "session_context()" --> [SQLAlchemy_AsyncSession]
    end
    
    subgraph "Storage"
        [SQLAlchemy_AsyncSession] --> [PostgreSQL]
        [SQLAlchemy_AsyncSession] --> [SQLite]
    end
```

**Sources**: [src/prefect/server/api/server.py:102-133](), [src/prefect/server/orchestration/core_policy.py:111-188](), [src/prefect/server/api/flow_runs.py:30-48]()

---

## Database Layer

The database layer provides the persistence foundation for all Prefect state and configuration. It abstracts PostgreSQL and SQLite behind a unified interface.

### Database Interface and Session Management

The `PrefectDBInterface` acts as a gateway to the database, providing access to engines, sessions, and ORM models. It is injected into API routes using FastAPI's dependency injection system via `provide_database_interface`.

```mermaid
graph LR
    subgraph "Interface Entry"
        [provide_database_interface] -- "Dependency Injection" --> [PrefectDBInterface]
    end
    
    subgraph "Session Lifecycle"
        [PrefectDBInterface] --> [session_context]
        [session_context] -- "AsyncContextManager" --> [AsyncSession]
    end
    
    subgraph "ORM Entities"
        [PrefectDBInterface] --> [orm_models.Flow]
        [PrefectDBInterface] --> [orm_models.FlowRun]
        [PrefectDBInterface] --> [orm_models.Deployment]
    end

    [AsyncSession] -- "SQL Execution" --> [Database_Backend]
```

**Key Components**:

| Component | Purpose | File Reference |
|-----------|---------|----------------|
| `PrefectDBInterface` | Interface for DB actions and dialect-specific models | [src/prefect/server/database/interface.py:55-74]() |
| `provide_database_interface` | FastAPI dependency for DB access | [src/prefect/server/api/flow_runs.py:108]() |
| `orm_models` | SQLAlchemy table definitions (e.g. `FlowRun`, `TaskRun`) | [src/prefect/server/orchestration/core_policy.py:28]() |
| `session_context` | Async context manager for transactions | [src/prefect/server/api/flow_runs.py:138]() |

**Sources**: [src/prefect/server/api/flow_runs.py:105-158](), [src/prefect/server/orchestration/core_policy.py:28-31]()

---

## FastAPI Server Layer

The FastAPI server provides the REST API interface. It is defined in `src/prefect/server/api/server.py` and includes a comprehensive set of routers for orchestration entities.

### Request Handling and Middleware

The server includes several critical middlewares and handlers to manage the API lifecycle:
*   **`CORSMiddleware`**: Manages cross-origin resource sharing for the UI [src/prefect/server/api/server.py:40]().
*   **`GZipMiddleware`**: Compresses responses to improve performance [src/prefect/server/api/server.py:41]().
*   **`EnforceMinimumAPIVersion`**: Rejects requests from clients using outdated API versions [src/prefect/server/api/server.py:94-99]().
*   **`_SQLiteLockedOperationalErrorFilter`**: Suppresses uvicorn error logs for retryable SQLite lock failures to reduce log noise [src/prefect/server/api/server.py:141-160]().

### API Router Examples

| Resource | Router Module | Description |
|----------|---------------|-------------|
| **Flow Runs** | `api.flow_runs` | CRUD for flow runs and state transitions [src/prefect/server/api/flow_runs.py:70]() |
| **Task Runs** | `api.task_runs` | CRUD for task runs and websocket subscriptions [src/prefect/server/api/task_runs.py:48]() |
| **Deployments** | `api.deployments` | Management of deployment objects and scheduling [src/prefect/server/api/server.py:108]() |
| **Events** | `api.events` | Ingest and stream events via WebSockets [src/prefect/server/api/server.py:124]() |

**Sources**: [src/prefect/server/api/server.py:102-133](), [src/prefect/server/api/flow_runs.py:104-124](), [src/prefect/server/api/task_runs.py:51-68]()

---

## Orchestration and State Transitions

Orchestration is the process of validating and executing state transitions (e.g., moving a Flow Run from `PENDING` to `RUNNING`). This logic is decoupled from the API routes into policies and rules.

1.  **Policies**: `CoreFlowPolicy` and `CoreTaskPolicy` define the sequence of rules applied during transitions [src/prefect/server/orchestration/core_policy.py:111-188]().
2.  **Rules**: Individual rules like `RetryFailedFlows`, `WaitForScheduledTime`, and `CacheRetrieval` enforce specific behaviors [src/prefect/server/orchestration/core_policy.py:133-187]().
3.  **Context**: The `OrchestrationContext` carries state between rules during a single transition attempt [src/prefect/server/orchestration/core_policy.py:49]().

For more details, see [Database Models and Orchestration Policies](#6.2).

**Sources**: [src/prefect/server/orchestration/core_policy.py:1-188](), [tests/server/orchestration/test_core_policy.py:26-54]()

---

## Background Services

The server runs several background services to maintain system health and automate orchestration tasks. These services typically follow the `Service` base class pattern.

*   **Scheduler**: Periodically creates new flow runs for deployments based on their schedules.
*   **LateRuns**: Identifies runs that have not started by their scheduled time.
*   **CancellationCleanup**: Cleans up infrastructure for flow runs that have been cancelled.
*   **Foreman**: A meta-service that coordinates the execution of other background services.

For more details, see [Background Services](#6.3).

**Sources**: [src/prefect/server/api/server.py:57-61](), [src/prefect/server/api/flow_runs.py:57-59]()

---

## Development Server Commands

Local development is supported via the `prefect dev` CLI, which manages the FastAPI server, UI builds, and database migrations.

*   **`prefect dev start`**: Launches the server with hot-reloading enabled.
*   **`prefect dev build-ui`**: Compiles the Vue or React UI assets.
*   **Database Migrations**: Managed via `prefect server database upgrade` which wraps Alembic.

For more details, see [Development Server Commands](#6.4).

**Sources**: [pyproject.toml:134](), [src/prefect/server/api/server.py:56]()

---

