<!-- source: DeepWiki mcp.deepwiki.com · repo mlflow/mlflow · page 14 Server Infrastructure · fetched 2026-11-19 -->

# Server Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dev/clint/src/clint/rules/mock_patch_dict_environ.py](dev/clint/src/clint/rules/mock_patch_dict_environ.py)
- [dev/clint/tests/rules/test_mock_patch_dict_environ.py](dev/clint/tests/rules/test_mock_patch_dict_environ.py)
- [mlflow/assistant/types.py](mlflow/assistant/types.py)
- [mlflow/entities/_job_status.py](mlflow/entities/_job_status.py)
- [mlflow/environment_variables.py](mlflow/environment_variables.py)
- [mlflow/genai/scorers/job.py](mlflow/genai/scorers/job.py)
- [mlflow/server/__init__.py](mlflow/server/__init__.py)
- [mlflow/server/asgi_utils.py](mlflow/server/asgi_utils.py)
- [mlflow/server/assistant/session.py](mlflow/server/assistant/session.py)
- [mlflow/server/fastapi_app.py](mlflow/server/fastapi_app.py)
- [mlflow/server/fastapi_security.py](mlflow/server/fastapi_security.py)
- [mlflow/server/job_api.py](mlflow/server/job_api.py)
- [mlflow/server/jobs/__init__.py](mlflow/server/jobs/__init__.py)
- [mlflow/server/jobs/_executor_runner.py](mlflow/server/jobs/_executor_runner.py)
- [mlflow/server/jobs/_job_runner.py](mlflow/server/jobs/_job_runner.py)
- [mlflow/server/jobs/executor.py](mlflow/server/jobs/executor.py)
- [mlflow/server/jobs/executor_registry.py](mlflow/server/jobs/executor_registry.py)
- [mlflow/server/jobs/local_executor.py](mlflow/server/jobs/local_executor.py)
- [mlflow/server/jobs/router.py](mlflow/server/jobs/router.py)
- [mlflow/server/jobs/utils.py](mlflow/server/jobs/utils.py)
- [mlflow/server/sandbox/__init__.py](mlflow/server/sandbox/__init__.py)
- [mlflow/server/sandbox/container.py](mlflow/server/sandbox/container.py)
- [mlflow/server/sandbox/streaming.py](mlflow/server/sandbox/streaming.py)
- [mlflow/server/security.py](mlflow/server/security.py)
- [mlflow/server/security_utils.py](mlflow/server/security_utils.py)
- [tests/server/assistant/test_session.py](tests/server/assistant/test_session.py)
- [tests/server/assistant/test_session_ownership.py](tests/server/assistant/test_session_ownership.py)
- [tests/server/auth/test_fastapi_job_ownership.py](tests/server/auth/test_fastapi_job_ownership.py)
- [tests/server/conftest.py](tests/server/conftest.py)
- [tests/server/jobs/test_endpoint.py](tests/server/jobs/test_endpoint.py)
- [tests/server/jobs/test_executor_engine.py](tests/server/jobs/test_executor_engine.py)
- [tests/server/jobs/test_executor_registry.py](tests/server/jobs/test_executor_registry.py)
- [tests/server/jobs/test_jobs.py](tests/server/jobs/test_jobs.py)
- [tests/server/jobs/test_router.py](tests/server/jobs/test_router.py)
- [tests/server/jobs/test_utils.py](tests/server/jobs/test_utils.py)
- [tests/server/sandbox/test_container.py](tests/server/sandbox/test_container.py)
- [tests/server/sandbox/test_streaming.py](tests/server/sandbox/test_streaming.py)
- [tests/server/test_fastapi_lifespan.py](tests/server/test_fastapi_lifespan.py)
- [tests/server/test_init.py](tests/server/test_init.py)
- [tests/server/test_security.py](tests/server/test_security.py)
- [tests/server/test_security_integration.py](tests/server/test_security_integration.py)

</details>



The MLflow server infrastructure provides the core execution environment for the tracking server, model registry, and GenAI platform features. It is built primarily on **Flask** (for tracking and UI serving) and **FastAPI** (for newer GenAI, Gateway, and Job APIs) [mlflow/server/__init__.py:72-94](), [mlflow/server/fastapi_app.py:1-8](). The infrastructure handles authentication, asynchronous background task execution, and the serving of the React-based Web UI and AI Assistant.

The infrastructure is designed to be pluggable, supporting various storage backends via SQLAlchemy and execution environments for background jobs.

## Core Components

The server is initialized by creating an application instance that registers routes from the central handler registry [mlflow/server/__init__.py:90-94](). It supports various WSGI/ASGI servers including `gunicorn`, `uvicorn`, and `waitress` [mlflow/server/__init__.py:76-82]().

### Authentication and Authorization
MLflow includes a built-in authentication system, typically referred to as "Basic Auth." It manages users, roles, and resource permissions through a dedicated SQLAlchemy auth store [mlflow/store/tracking/dbmodels/models.py:1-219]().
- **Key Classes**: `AuthServiceClient`, `SqlAlchemyStore`, `User` [mlflow/store/tracking/dbmodels/models.py:1-219]().
- **Logic**: Middleware intercepts requests to validate credentials and check for required permissions like `READ`, `USE`, or `MANAGE` [mlflow/server/__init__.py:85-88](). It supports Role-Based Access Control (RBAC) by mapping users to roles with specific resource patterns. The security middleware is initialized by `security.init_security_middleware` [mlflow/server/__init__.py:88](), which handles DNS rebinding protection, CORS, and security headers [tests/server/test_security.py:46-145]().
- **For details, see [Authentication and Authorization](#14.1)**.

### Async Job Execution
For long-running tasks such as GenAI prompt optimization or issue detection, MLflow provides a server-side async job framework. It utilizes the `huey` library for task queueing and executes jobs in isolated subprocesses [mlflow/server/jobs/utils.py:141-163]().
- **Key Classes**: `SqlJob` [mlflow/store/tracking/dbmodels/models.py:85-107](), `JobStatus` [mlflow/entities/_job_status.py:1-10](), `_SubprocessJobResult` [mlflow/server/jobs/utils.py:83-119]().
- **Logic**: Jobs are defined using the `@job` decorator [mlflow/server/jobs/__init__.py:75-84]() and tracked in the database (`SqlJob` table) [mlflow/store/tracking/dbmodels/models.py:85-107](). The system supports transient error retries with exponential backoff [mlflow/server/jobs/utils.py:73-81]() and ensures jobs resume if the server restarts [tests/server/jobs/test_jobs.py:184-192](). The job execution is managed by an executor, such as `LocalJobExecutor` [mlflow/server/jobs/local_executor.py:1-10](), which can be configured via `MLFLOW_SERVER_JOB_EXECUTION_ENGINE` [mlflow/environment_variables.py:23-24]().
- **For details, see [Async Job Execution](#14.2)**.

### Web UI and AI Assistant
The MLflow UI is a React-based Single Page Application (SPA). It features a modern sidebar navigation and an integrated AI Assistant for code and experiment analysis [mlflow/server/__init__.py:199-201]().
- **Key Components**: `MlflowRouter`, `MlflowSidebar`, and assistant chat panels.
- **Logic**: The UI communicates with the server via specialized AJAX endpoints for telemetry and artifact retrieval [mlflow/server/__init__.py:116-186](). It also includes an MCP (Model Context Protocol) server to expose MLflow tools to AI agents [mlflow/server/mcp_server_api.py:1-10](). The AI Assistant leverages a sandboxed environment for executing code, configurable via `MLFLOW_ENABLE_REMOTE_ASSISTANT` and `MLFLOW_ENABLE_ASSISTANT_SANDBOX` environment variables [mlflow/environment_variables.py:129-147]().
- **For details, see [Web UI Architecture](#14.3)** and **[AI Assistant and MCP Integration](#14.4)**.

Sources: [mlflow/server/__init__.py:72-201](), [mlflow/store/tracking/dbmodels/models.py:1-219](), [mlflow/server/jobs/utils.py:73-163](), [mlflow/server/jobs/__init__.py:75-84](), [tests/server/jobs/test_jobs.py:184-192](), [mlflow/entities/_job_status.py:1-10](), [mlflow/environment_variables.py:129-147](), [mlflow/server/fastapi_app.py:1-8](), [tests/server/test_security.py:46-145](), [mlflow/server/mcp_server_api.py:1-10](), [mlflow/server/jobs/local_executor.py:1-10](), [mlflow/environment_variables.py:23-24]()

---

## System Overview Diagram

The following diagram illustrates the relationship between the HTTP handling layer, the background job workers, and the persistent storage.

### Server Request and Task Flow
```mermaid
graph TD
    Client["ClientSDKOrUI"] -- "REST API HTTP" --> FastAPIApp["FastAPIApp mlflow.server.fastapi_app"]
    FastAPIApp -- "WSGI Middleware" --> FlaskApp["FlaskApp mlflow.server"]

    subgraph "Request_Handling"
        FlaskApp -- "Auth Check" --> SecurityMiddleware["init_security_middleware"]
        SecurityMiddleware -- "Tracking/Registry" --> TrackingStore["SqlAlchemyStore"]
        FastAPIApp -- "Job API" --> JobRouter["job_api_router mlflow.server.job_api"]
        FastAPIApp -- "Assistant API" --> AssistantRouter["assistant_router mlflow.server.assistant.api"]
        FastAPIApp -- "Gateway API" --> GatewayRouter["gateway_router mlflow.server.gateway_api"]
        FastAPIApp -- "MCP Server API" --> MCPServerRouter["mcp_server_router mlflow.server.mcp_server_api"]
    end

    subgraph "Async_Execution"
        JobRouter -- "submit_job" --> HueyQueue["HueyTaskQueue"]
        HueyQueue -- "_start_huey_consumer_proc" --> JobRunner["_job_runner mlflow.server.jobs._job_runner"]
        JobRunner -- "_exec_job_in_subproc" --> Subproc["_job_subproc_entry mlflow.server.jobs._job_subproc_entry"]
        Subproc -- "Update Status" --> JobStore["SqlAlchemyJobStore"]
    end

    TrackingStore --> DB[("SQLDatabase")]
    JobStore --> DB
```
Sources: [mlflow/server/__init__.py:72-94](), [mlflow/server/jobs/utils.py:141-163](), [mlflow/server/jobs/_job_runner.py:1-10](), [mlflow/server/fastapi_app.py:32-45](), [mlflow/server/job_api.py:16](), [mlflow/server/assistant/api.py:1-10](), [mlflow/server/gateway_api.py:1-10](), [mlflow/server/mcp_server_api.py:1-10]()

---

## Database Schema and Entities

MLflow uses SQLAlchemy to manage its schema. The server infrastructure relies on several core tables for operations:

| Table Category | Entity Class / Model | Purpose |
| :--- | :--- | :--- |
| **Auth** | `SqlUser`, `SqlRole`, `SqlRolePermission` | Manages user credentials and Role-Based Access Control. [mlflow/store/tracking/dbmodels/models.py:1-219]() |
| **Jobs** | `SqlJob` | Tracks background task status, parameters, and results. [mlflow/store/tracking/dbmodels/models.py:85-107]() |
| **Workspaces** | `WorkspaceAwareSqlAlchemyJobStore` | Provides multi-tenant isolation for experiments and jobs. [tests/server/jobs/test_jobs.py:50-51]() |
| **Secrets** | `SqlSecret` | Encrypted credential storage for API keys and integrations. [mlflow/store/tracking/dbmodels/models.py:141-159]() |

### Code-to-Entity Mapping
```mermaid
classDiagram
    class SqlUser {
        +String username
        +String password_hash
        +Boolean is_admin
    }
    class SqlAlchemyStore {
        +create_user(username, password)
        +authenticate_user(username, password)
        +get_user(username)
    }
    class _SubprocessJobResult {
        +Boolean succeeded
        +String result
        +Boolean is_transient_error
        +dump(path)
    }
    class SqlJob {
        +String id
        +BigInteger creation_time
        +String job_name
        +Text params
        +Integer status
        +Text result
    }
    class SqlAlchemyJobStore {
        +create_job(job_id, job_name, params)
        +update_job(job_id, status, result)
        +list_jobs(job_name, statuses)
    }
    class WorkspaceAwareSqlAlchemyJobStore {
        +list_jobs_for_workspace(workspace_id)
    }

    SqlAlchemyStore ..> SqlUser : "manages"
    SqlAlchemyJobStore ..> SqlJob : "persists"
    _SubprocessJobResult ..> SqlJob : "updates"
    WorkspaceAwareSqlAlchemyJobStore --|> SqlAlchemyJobStore : "extends"
```
Sources: [mlflow/store/tracking/dbmodels/models.py:1-219](), [mlflow/server/jobs/utils.py:83-119](), [mlflow/store/jobs/sqlalchemy_store.py:1-10](), [tests/server/jobs/test_jobs.py:50-51](), [mlflow/store/jobs/sqlalchemy_workspace_store.py:1-10]()

---

## Child Pages

- **[Authentication and Authorization](#14.1)**: Details on the security model, including `create_app` integration and the RBAC permission model.
- **[Async Job Execution](#14.2)**: Technical details on the `huey` integration, transient error retries, and subprocess isolation [mlflow/server/jobs/utils.py:141-163]().
- **[Web UI Architecture](#14.3)**: Overview of the React frontend, including navigation, experiment tracking views, and the demo data framework.
- **[AI Assistant and MCP Integration](#14.4)**: Documentation of the built-in AI assistant, Model Context Protocol (MCP) server, and AI Commands system.

## Sources
- [mlflow/server/__init__.py:72-201]()
- [mlflow/store/tracking/dbmodels/models.py:1-219]()
- [mlflow/server/jobs/utils.py:73-163]()
- [mlflow/server/jobs/__init__.py:75-84]()
- [tests/server/jobs/test_jobs.py:50-192]()
- [mlflow/entities/_job_status.py:1-10]()
- [mlflow/environment_variables.py:129-147]()
- [mlflow/server/jobs/_job_runner.py:1-10]()
- [mlflow/store/jobs/sqlalchemy_store.py:1-10]()
- [mlflow/server/fastapi_app.py:1-8]()
- [tests/server/test_security.py:46-145]()
- [mlflow/server/mcp_server_api.py:1-10]()
- [mlflow/server/jobs/local_executor.py:1-10]()
- [mlflow/environment_variables.py:23-24]()
- [mlflow/server/job_api.py:16]()
- [mlflow/server/assistant/api.py:1-10]()
- [mlflow/server/gateway_api.py:1-10]()
- [mlflow/server/mcp_server_api.py:1-10]()
- [mlflow/server/jobs/_job_subproc_entry.py:1-10]()
- [mlflow/store/jobs/sqlalchemy_workspace_store.py:1-10]()

---

