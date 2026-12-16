<!-- source: DeepWiki mcp.deepwiki.com · repo PrefectHQ/prefect · page 5 Client and API · fetched 2026-11-19 -->

# Client and API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/v3/advanced/api-client.mdx](docs/v3/advanced/api-client.mdx)
- [src/prefect/_internal/schemas/validators.py](src/prefect/_internal/schemas/validators.py)
- [src/prefect/cli/cloud/__init__.py](src/prefect/cli/cloud/__init__.py)
- [src/prefect/cli/cloud/asset.py](src/prefect/cli/cloud/asset.py)
- [src/prefect/cli/cloud/ip_allowlist.py](src/prefect/cli/cloud/ip_allowlist.py)
- [src/prefect/cli/cloud/webhook.py](src/prefect/cli/cloud/webhook.py)
- [src/prefect/client/base.py](src/prefect/client/base.py)
- [src/prefect/client/cloud.py](src/prefect/client/cloud.py)
- [src/prefect/client/collections.py](src/prefect/client/collections.py)
- [src/prefect/client/orchestration/__init__.py](src/prefect/client/orchestration/__init__.py)
- [src/prefect/client/orchestration/_deployments/client.py](src/prefect/client/orchestration/_deployments/client.py)
- [src/prefect/client/orchestration/_flow_runs/client.py](src/prefect/client/orchestration/_flow_runs/client.py)
- [src/prefect/client/orchestration/_flows/client.py](src/prefect/client/orchestration/_flows/client.py)
- [src/prefect/client/schemas/actions.py](src/prefect/client/schemas/actions.py)
- [src/prefect/client/schemas/filters.py](src/prefect/client/schemas/filters.py)
- [src/prefect/client/schemas/objects.py](src/prefect/client/schemas/objects.py)
- [src/prefect/client/schemas/responses.py](src/prefect/client/schemas/responses.py)
- [src/prefect/server/database/orm_models.py](src/prefect/server/database/orm_models.py)
- [src/prefect/server/schemas/actions.py](src/prefect/server/schemas/actions.py)
- [src/prefect/server/schemas/core.py](src/prefect/server/schemas/core.py)
- [src/prefect/server/schemas/filters.py](src/prefect/server/schemas/filters.py)
- [src/prefect/server/schemas/responses.py](src/prefect/server/schemas/responses.py)
- [src/prefect/utilities/math.py](src/prefect/utilities/math.py)
- [src/prefect/utilities/services.py](src/prefect/utilities/services.py)
- [tests/cli/cloud/__init__.py](tests/cli/cloud/__init__.py)
- [tests/cli/cloud/test_asset.py](tests/cli/cloud/test_asset.py)
- [tests/cli/cloud/test_cloud.py](tests/cli/cloud/test_cloud.py)
- [tests/cli/cloud/test_ip_allowlist.py](tests/cli/cloud/test_ip_allowlist.py)
- [tests/cli/cloud/test_webhook.py](tests/cli/cloud/test_webhook.py)
- [tests/client/api/test_flow_runs.py](tests/client/api/test_flow_runs.py)
- [tests/client/schemas/test_filters.py](tests/client/schemas/test_filters.py)
- [tests/client/test_base_client.py](tests/client/test_base_client.py)
- [tests/client/test_cloud_client.py](tests/client/test_cloud_client.py)
- [tests/client/test_prefect_client.py](tests/client/test_prefect_client.py)
- [tests/utilities/test_math.py](tests/utilities/test_math.py)
- [tests/utilities/test_services.py](tests/utilities/test_services.py)

</details>



## Purpose and Scope

This document provides an overview of Prefect's client library and command-line interface for interacting with the Prefect API. It covers the core architecture of `PrefectClient` and `SyncPrefectClient` classes for programmatic API access, the schema layer that validates requests and responses, and the CLI structure for command-line operations.

For detailed documentation on:
- Client methods and usage patterns, see [Prefect Client](#5.1)
- CLI command reference and examples, see [CLI Commands](#5.2)
- Events and automated responses, see [Events and Automations](#5.3)
- Server API endpoints and orchestration, see [FastAPI Server](#6.1)

**Sources:** [src/prefect/client/orchestration/__init__.py:1-100](), [src/prefect/client/base.py:1-47]()

---

## Architecture Overview

The client and API layer sits between user code and the Prefect server, providing two primary interfaces for communication:

### System Interaction Diagram
"Code Entity Space" mapping of client components to implementation files.

```mermaid
graph TB
    subgraph "User Layer"
        UserCode["User Python Code<br/>@flow, @task"]
        CLIUser["CLI Commands<br/>prefect deployment run"]
    end
    
    subgraph "Client Layer"
        GetClient["get_client()<br/>src/prefect/client/orchestration/__init__.py"]
        PrefectClient["PrefectClient<br/>Async HTTP client"]
        SyncClient["SyncPrefectClient<br/>Sync wrapper"]
        InjectClient["@inject_client<br/>src/prefect/client/utilities.py"]
        
        subgraph "Schema Layer"
            Objects["objects.py<br/>Flow, FlowRun, State, etc.<br/>src/prefect/client/schemas/objects.py"]
            Actions["actions.py<br/>FlowCreate, DeploymentCreate<br/>src/prefect/client/schemas/actions.py"]
            Filters["filters.py<br/>FlowFilter, FlowRunFilter<br/>src/prefect/client/schemas/filters.py"]
            Responses["responses.py<br/>SetStateStatus, OrchestrationResult<br/>src/prefect/client/schemas/responses.py"]
        end
    end
    
    subgraph "Network Layer"
        HTTPClient["PrefectHttpxAsyncClient<br/>src/prefect/client/base.py"]
        RESTEndpoints["REST API Endpoints<br/>/flow_runs, /deployments"]
    end
    
    subgraph "Server Layer"
        FastAPI["FastAPI Application<br/>src/prefect/server/api/server.py"]
    end
    
    UserCode --> GetClient
    UserCode --> InjectClient
    
    GetClient --> PrefectClient
    GetClient --> SyncClient
    InjectClient --> PrefectClient
    
    PrefectClient --> Objects
    PrefectClient --> Actions
    PrefectClient --> Filters
    SyncClient --> PrefectClient
    
    PrefectClient --> HTTPClient
    SyncClient --> HTTPClient
    HTTPClient --> RESTEndpoints
    RESTEndpoints --> FastAPI
    
    PrefectClient -.validates.-> Objects
    PrefectClient -.validates.-> Actions
    PrefectClient -.validates.-> Responses
```

**Sources:** [src/prefect/client/orchestration/__init__.py:31-100](), [src/prefect/client/base.py:147-175](), [src/prefect/client/schemas/filters.py:1-100]()

---

## Client Instantiation and Lifecycle

The `get_client()` function is the primary entry point for creating client instances. It handles configuration, ephemeral server startup via `SubprocessASGIServer`, and proxy detection.

### Client Initialization Flow
How `get_client` bridges configuration settings to a functional `PrefectClient`.

```mermaid
graph TD
    Start["get_client()"]
    CheckSettings["Load PREFECT_API_URL<br/>PREFECT_API_KEY<br/>PREFECT_CLIENT_CSRF_SUPPORT_ENABLED"]
    EphemeralCheck{"Ephemeral<br/>server<br/>allowed?"}
    StartServer["SubprocessASGIServer.start()<br/>src/prefect/server/api/server.py"]
    CreateHTTPClient["PrefectHttpxAsyncClient<br/>retries=3"]
    WrapTransport["Configure retry transport<br/>httpcore.AsyncConnectionPool"]
    ReturnClient["Return PrefectClient instance"]
    
    Start --> CheckSettings
    CheckSettings --> EphemeralCheck
    EphemeralCheck -->|Yes| StartServer
    EphemeralCheck -->|No| CreateHTTPClient
    StartServer --> CreateHTTPClient
    CreateHTTPClient --> WrapTransport
    WrapTransport --> ReturnClient
```

**Client Context Manager Behavior:**
The client uses `app_lifespan_context` to manage application startup/shutdown hooks, especially for ephemeral servers [src/prefect/client/base.py:64-92](). It uses reference counting in `APP_LIFESPANS_REF_COUNTS` to support nested client contexts without prematurely closing resources [src/prefect/client/base.py:136-145]().

**Sources:** [src/prefect/client/orchestration/__init__.py:175-260](), [src/prefect/client/base.py:63-146](), [tests/client/test_prefect_client.py:129-148]()

---

## PrefectClient Core Interface

`PrefectClient` is an async HTTP client composed of specialized sub-clients for different domains.

| Sub-Client | Responsibility | File Path |
|------------|----------------|-----------|
| `FlowClient` | Flow CRUD operations | [src/prefect/client/orchestration/_flows/client.py]() |
| `FlowRunClient` | Flow run orchestration and state updates | [src/prefect/client/orchestration/_flow_runs/client.py]() |
| `DeploymentClient` | Deployment and schedule management | [src/prefect/client/orchestration/_deployments/client.py]() |
| `WorkPoolClient` | Work pool and queue configuration | [src/prefect/client/orchestration/_work_pools/client.py]() |
| `EventClient` | Interacting with the Prefect Events API | [src/prefect/client/orchestration/_events/client.py]() |
| `AutomationClient` | Managing automations | [src/prefect/client/orchestration/_automations/client.py]() |
| `ArtifactClient` | Managing artifacts | [src/prefect/client/orchestration/_artifacts/client.py]() |
| `ConcurrencyLimitClient` | Managing concurrency limits | [src/prefect/client/orchestration/_concurrency_limits/client.py]() |
| `VariableClient` | Managing variables | [src/prefect/client/orchestration/_variables/client.py]() |
| `BlocksDocumentClient` | Managing block documents | [src/prefect/client/orchestration/_blocks_documents/client.py]() |
| `BlocksSchemaClient` | Managing block schemas | [src/prefect/client/orchestration/_blocks_schemas/client.py]() |
| `BlocksTypeClient` | Managing block types | [src/prefect/client/orchestration/_blocks_types/client.py]() |

**Key Architectural Features:**
- **Retry Logic:** Implemented in `get_client` by setting `retries=3` on the `httpcore.AsyncConnectionPool` [tests/client/test_prefect_client.py:170-175]().
- **Response Handling:** Uses `PrefectResponse` to wrap `httpx.Response`, providing detailed error messages via `PrefectHTTPStatusError` [src/prefect/client/base.py:147-165]().
- **Proxy Awareness:** Implementation ensures that custom transports for retries do not circumvent system proxy settings [tests/client/test_prefect_client.py:149-176]().

**Sources:** [src/prefect/client/orchestration/__init__.py:22-86](), [src/prefect/client/base.py:147-175](), [tests/client/test_prefect_client.py:156-176]()

---

## SyncPrefectClient

`SyncPrefectClient` provides a synchronous wrapper around `PrefectClient` for use in non-async contexts. It leverages `prefect.utilities.asyncutils` to run asynchronous coroutines in a synchronous manner [src/prefect/client/orchestration/__init__.py:213-219]().

| Aspect | PrefectClient | SyncPrefectClient |
|--------|--------------|-------------------|
| Method signatures | `async def` | `def` (sync) |
| Usage | `await client.read_flow(id)` | `client.read_flow(id)` |
| Context manager | `async with` | `with` |
| Internal Loop | Uses existing event loop | Manages loop via `anyio` |

**Sources:** [src/prefect/client/orchestration/__init__.py:197-219](), [src/prefect/client/base.py:179-186]()

---

## Schema Layer and Filtering

The schema layer defines the REST API contract using Pydantic. It is divided into `objects` (representations of entities), `actions` (data required for creation/updates), and `filters` (query parameters).

### Filtering Logic
Filters in Prefect provide a unified interface for querying the API. While the client-side schemas in `src/prefect/client/schemas/filters.py` define the structure, the server-side counterparts in `src/prefect/server/schemas/filters.py` include `as_sql_filter` logic to transform these models into SQLAlchemy `where` clauses [src/prefect/server/schemas/filters.py:53-61]().

**Key Filter Components:**
- **Operator:** `and_` or `or_` for combining criteria [src/prefect/server/schemas/filters.py:41-46]().
- **FlowFilter:** Filters by `id`, `name`, or `tags` [src/prefect/server/schemas/filters.py:195-207]().
- **FlowRunFilter:** Filters by `state`, `start_time`, `deployment_id`, etc.

**Sources:** [src/prefect/client/schemas/filters.py:1-100](), [src/prefect/server/schemas/filters.py:41-87](), [src/prefect/client/schemas/objects.py:84-152]()

---

## Deployments and Actions

The API uses "Action" schemas to handle creation and update requests. For example, `DeploymentCreate` handles the complex logic of upserting a deployment and reconciling its schedules [src/prefect/server/schemas/actions.py:177-240]().

### Deployment Creation Logic
When a deployment is created via the API, the server validates work pools and job variables before persisting the ORM model. The `DeploymentCreate` schema in `src/prefect/client/schemas/actions.py` defines the structure for creating a deployment, including its name, flow ID, schedules, and concurrency options [src/prefect/client/schemas/actions.py:177-210](). The server-side `DeploymentCreate` in `src/prefect/server/schemas/actions.py` includes additional validation logic, such as `validate_schedule_max_scheduled_runs` [src/prefect/server/schemas/actions.py:134-140]() and `remove_old_deployment_fields` for backward compatibility [src/prefect/_internal/schemas/validators.py:188-202]().

```mermaid
graph TD
    API["POST /deployments/"]
    ClientAction["DeploymentCreate (Client)<br/>src/prefect/client/schemas/actions.py"]
    ServerAction["DeploymentCreate (Server)<br/>src/prefect/server/schemas/actions.py"]
    ValidatePool["Validate Work Pool<br/>models.workers.read_work_pool_by_name"]
    ValidateJob["Validate Job Variables<br/>validate_job_variables_for_deployment"]
    ORMModel["ORM Deployment Model<br/>src/prefect/server/database/orm_models.py::Deployment"]
    DB["Database (SQLAlchemy)"]
    
    API --> ClientAction
    ClientAction --> ServerAction
    ServerAction --> ValidatePool
    ServerAction --> ValidateJob
    ValidatePool --> ORMModel
    ValidateJob --> ORMModel
    ORMModel --> DB
```

**Sources:** [src/prefect/server/schemas/actions.py:177-210](), [src/prefect/client/schemas/actions.py:177-210](), [src/prefect/_internal/schemas/validators.py:188-202](), [src/prefect/server/database/orm_models.py:300-309]()

---

## Client Utilities

The client library includes utilities for context management and dependency injection:
- `inject_client`: A decorator that provides a client instance to a function if one is not explicitly passed [src/prefect/client/utilities.py]().
- `run_input`: Utilities for handling interactive flow run inputs during execution [src/prefect/input/run_input.py]().

**Sources:** [src/prefect/client/utilities.py](), [src/prefect/input/run_input.py:1-50]()

---

