<!-- source: DeepWiki mcp.deepwiki.com · repo skypilot-org/skypilot · page 6 API Server · fetched 2026-11-19 -->

# API Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sky/jobs/server/server.py](sky/jobs/server/server.py)
- [sky/serve/server/server.py](sky/serve/server/server.py)
- [sky/server/requests/executor.py](sky/server/requests/executor.py)
- [sky/server/requests/preconditions.py](sky/server/requests/preconditions.py)
- [sky/server/requests/queues/base.py](sky/server/requests/queues/base.py)
- [sky/server/requests/requests.py](sky/server/requests/requests.py)
- [sky/server/server.py](sky/server/server.py)
- [sky/server/stream_utils.py](sky/server/stream_utils.py)
- [sky/utils/context.py](sky/utils/context.py)
- [sky/utils/context_utils.py](sky/utils/context_utils.py)
- [tests/common_test_fixtures.py](tests/common_test_fixtures.py)
- [tests/test_api.py](tests/test_api.py)
- [tests/unit_tests/test_sky/server/requests/test_executor.py](tests/unit_tests/test_sky/server/requests/test_executor.py)
- [tests/unit_tests/test_sky/server/requests/test_requests.py](tests/unit_tests/test_sky/server/requests/test_requests.py)
- [tests/unit_tests/test_sky/server/test_server.py](tests/unit_tests/test_sky/server/test_server.py)
- [tests/unit_tests/test_sky/test_sky_logging.py](tests/unit_tests/test_sky/test_sky_logging.py)

</details>



## Purpose and Scope

This document covers the SkyPilot API Server, which provides a RESTful HTTP interface for executing SkyPilot operations. The API server enables remote execution of SkyPilot commands, multi-user support, authentication, and request queueing. 

For information about managed jobs and SkyServe systems that run on top of the API server, see [Managed Jobs and Services](#5). For details about the web dashboard that provides a UI for the API server, see [Web Dashboard](#7).

## Overview

The API server is a FastAPI-based application that accepts HTTP requests and executes SkyPilot operations asynchronously. It serves as the backend for:

- **Remote API clients**: SDK and CLI users connecting from external machines via the `sky.client.sdk` module [sky/server/server.py:1-2]() (implied by file purpose).
- **Web dashboard**: Browser-based UI for monitoring and management, typically routed under `/dashboard/` [sky/server/server.py:201]().
- **Managed jobs controller**: Job orchestration system, which can run in "consolidation mode" on the server [sky/jobs/server/server.py:45-47]().
- **SkyServe controller**: Service deployment system [sky/server/server.py:63]().

The server can run in two modes:
- **Local mode**: Single-process server for development, typically started via `uvicorn.run` without extra workers [tests/unit_tests/test_sky/server/test_server.py:75-110]().
- **Remote/deployed mode**: Multi-process server with worker pools for production, where the number of workers can be set to the CPU count using the `--deploy` flag [tests/unit_tests/test_sky/server/test_server.py:29-68]().

**Sources:** [sky/server/server.py:1-127](), [sky/jobs/server/server.py:33-56](), [tests/unit_tests/test_sky/server/test_server.py:29-110]()

## Core Components

### FastAPI Application

The API server is built on FastAPI with `uvicorn` as the ASGI server. The main application instance is defined in `sky/server/server.py` and includes routers for different subsystems:

- `/jobs` - Managed jobs operations via `jobs_rest.router` [sky/server/server.py:56]().
- `/serve` - SkyServe service operations via `serve_rest.router` [sky/server/server.py:63]().
- `/users` - User management via `users_rest.router` [sky/server/server.py:93]().
- `/workspaces` - Workspace operations via `workspaces_rest.router` [sky/server/server.py:112]().
- `/volumes` - Volume management via `volumes_rest.router` [sky/server/server.py:111]().
- `/ssh_node_pools` - SSH node pool management via `ssh_node_pools_rest.router` [sky/server/server.py:90]().

### Middleware Stack

The server uses a layered middleware architecture for cross-cutting concerns. Key middlewares include:

| Middleware | Purpose | Location |
|------------|---------|----------|
| `RBACMiddleware` | Handles Role-Based Access Control via `permission_service` [sky/server/server.py:195-211]() | [sky/server/server.py:195-211]() |
| `CORSMiddleware` | Standard FastAPI middleware for Cross-Origin Resource Sharing | [sky/server/server.py:36]() |

**Sources:** [sky/server/server.py:35-113](), [sky/server/server.py:195-211]()

## Request Execution Model

The API server uses an asynchronous request execution model with worker pools to handle both short and long-running operations efficiently.

### Request Types

Requests are classified by execution time in `ScheduleType` [sky/server/requests/requests.py:167-172]():

- **LONG**: Requests that can take a long time (e.g., cluster launching, job submission) [sky/server/requests/executor.py:7-9]().
- **SHORT**: Requests that should be executed quickly for a quick response (e.g., status checks) [sky/server/requests/requests.py:171-172]().

The schedule type is specified when creating a request via the `schedule_type` parameter in the `Request` dataclass [sky/server/requests/requests.py:189]().

### Request Database

All requests are stored in a SQLite database for tracking and recovery. The schema is defined by `REQUEST_COLUMNS` [sky/server/requests/requests.py:147-164]():

| Column | Description |
|--------|-------------|
| `request_id` | Unique UUID for the request |
| `status` | Current state: `PENDING`, `WAITING`, `RUNNING`, `SUCCEEDED`, `FAILED`, `CANCELLED` [sky/server/requests/requests.py:82-90]() |
| `entrypoint` | The function to be executed [sky/server/requests/requests.py:180]() |
| `request_body` | Serialized `RequestBody` containing parameters [sky/server/requests/requests.py:181]() |
| `cluster_name` | The target cluster for the operation [sky/server/requests/requests.py:191]() |
| `user_id` | Identifies the user who initiated the request [sky/server/requests/requests.py:184]() |

**Sources:** [sky/server/requests/requests.py:82-200](), [sky/server/requests/executor.py:1-20]()

### Request Lifecycle Diagram

```mermaid
sequenceDiagram
    participant Client as "Client (SDK/CLI)"
    participant FastAPI as "FastAPI App (server.py)"
    participant Executor as "executor.py"
    participant Queue as "RequestQueue (LONG/SHORT)"
    participant Worker as "RequestWorker Process"
    participant DB as "requests.db (SQLite)"
    
    Client->>FastAPI: POST /jobs/launch
    FastAPI->>Executor: schedule_request_async()
    Executor->>DB: create_if_not_exists_async (status=PENDING)
    Executor->>Queue: put(request_id)
    FastAPI-->>Client: Return request_id
    
    Queue->>Worker: get() request_id
    Worker->>DB: Update status=RUNNING
    Worker->>Worker: _request_execution_wrapper()
    
    alt Success
        Worker->>DB: set_request_succeeded()
    else Failure
        Worker->>DB: set_request_failed()
    end
    
    Client->>FastAPI: GET /api/request/{id}
    FastAPI->>DB: get_request_async(id)
    DB-->>FastAPI: Request Object
    FastAPI-->>Client: Return Status/Result
```

**Sources:** [sky/server/requests/executor.py:120-158](), [sky/server/requests/requests.py:82-121](), [tests/common_test_fixtures.py:69-85]()

### Worker Pools

The execution system uses a dedicated thread pool for synchronous requests to avoid blocking the event loop [sky/server/requests/executor.py:99-117]():
- `_REQUEST_THREAD_EXECUTOR`: An `OnDemandThreadExecutor` with a limit of `_REQUEST_THREADS_LIMIT` (128) [sky/server/requests/executor.py:93-117]().
- Long-running requests are typically handled by separate worker processes initialized via `executor_initializer` [sky/server/requests/executor.py:165-185]().

**Sources:** [sky/server/requests/executor.py:90-185]()

## API Server Architecture Diagram

```mermaid
graph TB
    subgraph "Client Layer"
        CLI["sky CLI"]
        SDK["Python SDK"]
    end
    
    subgraph "FastAPI Application (server.py)"
        App["FastAPI app"]
        RBAC["RBACMiddleware"]
        
        subgraph "Routers"
            Jobs["/jobs (jobs/server/server.py)"]
            Serve["/serve (serve/server/server.py)"]
            Users["/users (users/server/server.py)"]
        end
    end
    
    subgraph "Execution Engine (executor.py)"
        Ex["Executor Module"]
        RQ["RequestQueue"]
        
        subgraph "Workers"
            TE["OnDemandThreadExecutor"]
            WP["Worker Processes"]
        end
    end
    
    subgraph "Storage"
        RDB["requests.db (SQLite)"]
        GUS["global_user_state.db"]
        Logs["request_logs (.log files)"]
    end
    
    CLI --> App
    SDK --> App
    App --> RBAC
    RBAC --> Jobs
    RBAC --> Serve
    
    Jobs --> Ex
    Ex --> RQ
    
    RQ --> TE
    RQ --> WP
    
    TE --> RDB
    WP --> RDB
    WP --> Logs
    WP --> GUS
```

**Sources:** [sky/server/server.py:35-113](), [sky/server/requests/executor.py:107-158](), [sky/server/requests/requests.py:202-207]()

## Log Streaming

The server provides real-time log streaming for requests via the `log_streamer` utility [sky/server/stream_utils.py:148-170]().

**Key Features:**
- **Status Updates**: Yields status messages (using `EncodedStatusMessage`) while waiting for a request to reach `RUNNING` status [sky/server/stream_utils.py:81-145]().
- **Tail and Follow**: Supports tailing existing logs and following new output via `aiofiles` [sky/server/stream_utils.py:152-153]().
- **Buffer Management**: Uses `_BUFFER_SIZE` (8KB) and `_BUFFER_TIMEOUT` (20ms) to chunk logs for efficient transport [sky/server/stream_utils.py:25-26]().

**Sources:** [sky/server/stream_utils.py:21-170]()

## Database and State Management

### Request Database
The request database tracks the lifecycle of all API calls.
- Stores metadata for every API call in the `requests` table [sky/server/requests/requests.py:63]().
- Implements retention policies to clean old finished requests via `clean_finished_requests_with_retention` [sky/server/requests/requests.py:133-179]().
- Log files for requests are stored with a `.log` suffix using the `request_id` [sky/server/requests/requests.py:206-207]().

### Global User State
- Stores cluster handles, cloud credentials, and user information [sky/server/server.py:49]().
- Verified users are cached in the request state via `_try_set_basic_auth_user` [sky/server/server.py:166-192]().

**Sources:** [sky/server/requests/requests.py:44-207](), [sky/server/server.py:166-192]()

## Deployment and Configuration

The API server can be configured for production or local use.

- **Authentication**: Supports Basic Auth (checking `global_user_state`), OAuth2 Proxy, and Bearer Tokens [sky/server/server.py:139-163]().
- **Consolidation Mode**: In consolidation mode, managed job launches are routed through the `SHORT` executor to avoid blocking regular launches [sky/jobs/server/server.py:45-47]().
- **Preconditions**: Requests can wait for preconditions (e.g., cluster start completion) before execution [sky/server/requests/preconditions.py:35-50]().

**Sources:** [sky/server/server.py:139-192](), [sky/jobs/server/server.py:33-56](), [sky/server/requests/preconditions.py:1-138]()

## Related Subsystems

For more detailed information on specific aspects of the API server:

- **[API Server Architecture](#6.1)** — FastAPI structure, middleware stack, and REST endpoints.
- **[Request Execution Framework](#6.2)** — Request queue system, worker pools, and lifecycle tracking.
- **[Authentication and Authorization](#6.3)** — RBAC, OAuth2, and multi-user support details.
- **[Database and State Management](#6.4)** — Schema details, SQLite/PostgreSQL support, and concurrency.

---

