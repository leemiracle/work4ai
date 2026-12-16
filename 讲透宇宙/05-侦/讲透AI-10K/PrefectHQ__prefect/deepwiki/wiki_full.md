# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/write-docs/SKILL.md](.claude/skills/write-docs/SKILL.md)
- [.claude/skills/write-docs/template-concept.mdx](.claude/skills/write-docs/template-concept.mdx)
- [.claude/skills/write-docs/template-howto.mdx](.claude/skills/write-docs/template-howto.mdx)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README.md](README.md)
- [client/INFO.md](client/INFO.md)
- [client/README.md](client/README.md)
- [client/build_client.sh](client/build_client.sh)
- [client/client_deploy.py](client/client_deploy.py)
- [client/client_flow.py](client/client_flow.py)
- [client/pyproject.toml](client/pyproject.toml)
- [docs/.mintignore](docs/.mintignore)
- [docs/AGENTS.md](docs/AGENTS.md)
- [docs/styles.css](docs/styles.css)
- [docs/v3/concepts/automations.mdx](docs/v3/concepts/automations.mdx)
- [docs/v3/concepts/slas.mdx](docs/v3/concepts/slas.mdx)
- [docs/v3/concepts/workers.mdx](docs/v3/concepts/workers.mdx)
- [docs/v3/get-started/index.mdx](docs/v3/get-started/index.mdx)
- [docs/v3/how-to-guides/ai/flow-run-log-summaries.mdx](docs/v3/how-to-guides/ai/flow-run-log-summaries.mdx)
- [docs/v3/how-to-guides/ai/index.mdx](docs/v3/how-to-guides/ai/index.mdx)
- [docs/v3/how-to-guides/ai/use-prefect-mcp-server.mdx](docs/v3/how-to-guides/ai/use-prefect-mcp-server.mdx)
- [docs/v3/how-to-guides/deployment_infra/managed-aws-federated-identity.mdx](docs/v3/how-to-guides/deployment_infra/managed-aws-federated-identity.mdx)
- [docs/v3/how-to-guides/deployment_infra/managed.mdx](docs/v3/how-to-guides/deployment_infra/managed.mdx)
- [docs/v3/how-to-guides/deployment_infra/serverless.mdx](docs/v3/how-to-guides/deployment_infra/serverless.mdx)
- [docs/v3/how-to-guides/index.mdx](docs/v3/how-to-guides/index.mdx)
- [docs/v3/resources/recipes.mdx](docs/v3/resources/recipes.mdx)
- [pyproject.toml](pyproject.toml)
- [scripts/all_links_should_be_ok.py](scripts/all_links_should_be_ok.py)
- [scripts/wait-for-server.py](scripts/wait-for-server.py)
- [src/prefect/__init__.py](src/prefect/__init__.py)
- [src/prefect/_experimental/bundles/__init__.py](src/prefect/_experimental/bundles/__init__.py)
- [src/prefect/_experimental/bundles/execute.py](src/prefect/_experimental/bundles/execute.py)
- [src/prefect/bundles/_file_collector.py](src/prefect/bundles/_file_collector.py)
- [src/prefect/deployments/__init__.py](src/prefect/deployments/__init__.py)
- [src/prefect/deployments/flow_runs.py](src/prefect/deployments/flow_runs.py)
- [src/prefect/flow_runs.py](src/prefect/flow_runs.py)
- [src/prefect/main.py](src/prefect/main.py)
- [src/prefect/server/api/_ui_static.py](src/prefect/server/api/_ui_static.py)
- [src/prefect/server/api/server.py](src/prefect/server/api/server.py)
- [src/prefect/telemetry/run_telemetry.py](src/prefect/telemetry/run_telemetry.py)
- [src/prefect/utilities/filesystem/__init__.py](src/prefect/utilities/filesystem/__init__.py)
- [tests/_experimental/bundles/test_bundles.py](tests/_experimental/bundles/test_bundles.py)
- [tests/_experimental/bundles/test_execute.py](tests/_experimental/bundles/test_execute.py)
- [tests/deployment/test_flow_runs.py](tests/deployment/test_flow_runs.py)
- [tests/experimental/test_bundles.py](tests/experimental/test_bundles.py)
- [tests/server/api/test_server.py](tests/server/api/test_server.py)
- [tests/telemetry/test_run_telemetry.py](tests/telemetry/test_run_telemetry.py)
- [tests/test_flow_runs.py](tests/test_flow_runs.py)
- [tests/test_infrastructure_bound_flow.py](tests/test_infrastructure_bound_flow.py)
- [tests/typesafety/test_automations.yml](tests/typesafety/test_automations.yml)
- [tests/typesafety/test_flows.yml](tests/typesafety/test_flows.yml)
- [tests/typesafety/test_tasks.yml](tests/typesafety/test_tasks.yml)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This document provides a high-level architectural overview of Prefect, a workflow orchestration framework for building data pipelines in Python. This page introduces the major components of the system and explains how they interact to enable workflow definition, execution, deployment, and monitoring.

For detailed information about specific subsystems, see:
- Architecture details: [Architecture Overview](#1.1)
- User Interface: [User Interface](#2)
- Core execution mechanics: [Core Execution Engine](#3)
- Deployment patterns: [Deployments and Orchestration](#4)
- API and client interactions: [Client and API](#5)
- Server implementation: [Server and Database](#6)
- Configuration mechanisms: [Configuration System](#7)

## What is Prefect?

Prefect is a workflow orchestration framework designed to elevate standard Python scripts into resilient production workflows [README.md:48-56](). It provides the tools to build dynamic data pipelines that react to external events and recover from unexpected failures.

The system is built around several core concepts:
- **Flows and Tasks**: Python decorators (`@flow` and `@task`) that provide orchestration logic to user functions [src/prefect/__init__.py:185-196]().
- **States**: A robust state machine that tracks the progress of runs (e.g., `SCHEDULED`, `RUNNING`, `COMPLETED`, `FAILED`) [src/prefect/client/schemas/objects.py:19-21]().
- **Deployments**: Server-side representations of flows that enable remote configuration, scheduling, and execution [README.md:106-115]().

Sources: [README.md:48-61](), [src/prefect/__init__.py:177-199](), [src/prefect/flow_runs.py:17-21]()

## System Architecture Overview

Prefect's architecture separates the user's execution environment from the orchestration logic, allowing for flexible deployment models.

**High-Level System Components**

```mermaid
graph TB
    subgraph "User Environment (Client Space)"
        SDK["Prefect SDK<br/>'@flow', '@task' decorators"]
        Engine["Execution Engine<br/>'engine.py' / 'flow_engine.py'"]
        Client["PrefectClient<br/>'src/prefect/client/'"]
        Worker["Worker / Runner<br/>Polls for work"]
    end
    
    subgraph "Orchestration Layer (Server Space)"
        API["FastAPI Server<br/>'src/prefect/server/api/server.py'"]
        Services["Background Services<br/>Scheduler, LateRuns"]
        DB[("Database<br/>SQLAlchemy / PostgreSQL / SQLite")]
    end
    
    subgraph "Observability Layer"
        UIv1["Vue.js Dashboard<br/>'src/prefect/server/ui/'"]
        UIv2["React UI v2<br/>'ui-v2/'"]
        CLI["Prefect CLI<br/>'src/prefect/cli/'"]
    end

    SDK --> Engine
    Engine --> Client
    Client -->|"REST API"| API
    Worker --> Client
    API --> DB
    Services --> API
    UIv1 --> API
    UIv2 --> API
    CLI --> Client
```

**Code-to-System Mapping**

| System Name | Primary Code Entities | Location |
|:---|:---|:---|
| **API Server** | `FastAPI` application | [src/prefect/server/api/server.py:37-133]() |
| **Client SDK** | `get_client`, `flow`, `task` | [src/prefect/__init__.py:177-199]() |
| **API Client** | `PrefectClient`, `SyncPrefectClient` | [src/prefect/client/orchestration.py]() |
| **UI v2 OpenAPI Sync** | `service-sync-ui-v2-openapi` pre-commit hook | [.pre-commit-config.yaml:90-109]() |
| **CLI Entry** | `prefect.cli:app` | [pyproject.toml:134-134]() |

Sources: [src/prefect/server/api/server.py:102-133](), [src/prefect/__init__.py:153-174](), [pyproject.toml:133-134](), [.pre-commit-config.yaml:90-109]()

## Core Components

### Workflow Definition
Users interact with Prefect primarily through the `@flow` and `@task` decorators. These transform Python functions into objects capable of tracking state, handling retries, and reporting metadata to the server.

- **Flows**: The primary unit of orchestration. A flow can contain multiple tasks and other subflows [README.md:89-93]().
- **Tasks**: Discrete units of work within a flow that can be retried and cached independently [README.md:82-87]().

### The Prefect Client
The `PrefectClient` is the primary interface for interacting with the Prefect API. A lightweight version, `prefect-client`, is available for ephemeral execution environments [README.md:134-138](). It handles communication with either a self-hosted Prefect server or Prefect Cloud.

Sources: [client/pyproject.toml:6-10](), [README.md:134-138](), [src/prefect/flow_runs.py:56-63]()

### Orchestration and State
The server maintains the "source of truth" for all workflow activity. It enforces orchestration policies through a set of rules that govern state transitions.

**State Machine Logic**
```mermaid
stateDiagram-v2
    [*] --> PENDING
    PENDING --> RUNNING
    RUNNING --> COMPLETED
    RUNNING --> FAILED
    RUNNING --> PAUSED
    PAUSED --> RUNNING
    RUNNING --> CANCELLED
    FAILED --> [*]
    COMPLETED --> [*]
    CANCELLED --> [*]

    note right of RUNNING
        StateType constants in
        'src/prefect/client/schemas/objects.py'
    end note
```

Sources: [src/prefect/client/schemas/objects.py:18-21](), [src/prefect/flow_runs.py:138-155]()

### Deployments and Execution
Deployments allow flows to be triggered via the API, scheduled, or started in response to events.
- **serve()**: A method to create a long-running process that polls for scheduled runs [README.md:109-115]().
- **Workers/Runners**: Components that manage the lifecycle of flow runs and infrastructure provisioning [docs/v3/concepts/workers.mdx]().

Sources: [README.md:106-118](), [src/prefect/flow_runs.py:57-97]()

## Repository Structure

The repository is organized to separate the core engine, the server implementation, and the user interfaces:

| Directory | Content Description |
|:---|:---|
| `src/prefect/` | Core Python SDK and execution engine [src/prefect/__init__.py:58-60](). |
| `src/prefect/server/` | FastAPI server and background services [src/prefect/server/api/server.py:1-3](). |
| `client/` | Lightweight `prefect-client` package [client/pyproject.toml:6-10](). |
| `ui-v2/` | Next-generation React-based user interface [src/prefect/__init__.py:71-74](). |
| `docs/` | Documentation source files [docs/v3/get-started/index.mdx:1-6](). |

Sources: [src/prefect/__init__.py:57-75](), [pyproject.toml:1-87](), [.pre-commit-config.yaml:84-108]()

For a deeper dive into how these components connect, see the [Architecture Overview](#1.1).

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [client/AGENTS.md](client/AGENTS.md)
- [client/pyproject.toml](client/pyproject.toml)
- [docs/v3/how-to-guides/cloud/manage-users/configure-sso.mdx](docs/v3/how-to-guides/cloud/manage-users/configure-sso.mdx)
- [docs/v3/how-to-guides/deployment_infra/docker.mdx](docs/v3/how-to-guides/deployment_infra/docker.mdx)
- [docs/v3/how-to-guides/deployments/store-flow-code.mdx](docs/v3/how-to-guides/deployments/store-flow-code.mdx)
- [pyproject.toml](pyproject.toml)
- [src/integrations/AGENTS.md](src/integrations/AGENTS.md)
- [src/prefect/AGENTS.md](src/prefect/AGENTS.md)
- [src/prefect/__init__.py](src/prefect/__init__.py)
- [src/prefect/blocks/AGENTS.md](src/prefect/blocks/AGENTS.md)
- [src/prefect/bundles/_file_collector.py](src/prefect/bundles/_file_collector.py)
- [src/prefect/cli/AGENTS.md](src/prefect/cli/AGENTS.md)
- [src/prefect/cli/config.py](src/prefect/cli/config.py)
- [src/prefect/cli/profile.py](src/prefect/cli/profile.py)
- [src/prefect/client/AGENTS.md](src/prefect/client/AGENTS.md)
- [src/prefect/context.py](src/prefect/context.py)
- [src/prefect/deployments/AGENTS.md](src/prefect/deployments/AGENTS.md)
- [src/prefect/deployments/__init__.py](src/prefect/deployments/__init__.py)
- [src/prefect/deployments/deployments.py](src/prefect/deployments/deployments.py)
- [src/prefect/deployments/flow_runs.py](src/prefect/deployments/flow_runs.py)
- [src/prefect/deployments/runner.py](src/prefect/deployments/runner.py)
- [src/prefect/engine.py](src/prefect/engine.py)
- [src/prefect/events/AGENTS.md](src/prefect/events/AGENTS.md)
- [src/prefect/flow_runs.py](src/prefect/flow_runs.py)
- [src/prefect/flows.py](src/prefect/flows.py)
- [src/prefect/futures.py](src/prefect/futures.py)
- [src/prefect/main.py](src/prefect/main.py)
- [src/prefect/runner/AGENTS.md](src/prefect/runner/AGENTS.md)
- [src/prefect/runner/__init__.py](src/prefect/runner/__init__.py)
- [src/prefect/runner/_event_emitter.py](src/prefect/runner/_event_emitter.py)
- [src/prefect/runner/_flow_resolver.py](src/prefect/runner/_flow_resolver.py)
- [src/prefect/runner/_limit_manager.py](src/prefect/runner/_limit_manager.py)
- [src/prefect/runner/_workspace_starter.py](src/prefect/runner/_workspace_starter.py)
- [src/prefect/runner/runner.py](src/prefect/runner/runner.py)
- [src/prefect/runner/server.py](src/prefect/runner/server.py)
- [src/prefect/server/AGENTS.md](src/prefect/server/AGENTS.md)
- [src/prefect/server/api/_ui_static.py](src/prefect/server/api/_ui_static.py)
- [src/prefect/server/api/server.py](src/prefect/server/api/server.py)
- [src/prefect/settings/models/runner.py](src/prefect/settings/models/runner.py)
- [src/prefect/tasks.py](src/prefect/tasks.py)
- [src/prefect/telemetry/run_telemetry.py](src/prefect/telemetry/run_telemetry.py)
- [src/prefect/testing/AGENTS.md](src/prefect/testing/AGENTS.md)
- [src/prefect/utilities/filesystem/__init__.py](src/prefect/utilities/filesystem/__init__.py)
- [tests/AGENTS.md](tests/AGENTS.md)
- [tests/cli/test_config.py](tests/cli/test_config.py)
- [tests/cli/test_profile.py](tests/cli/test_profile.py)
- [tests/deployment/test_flow_runs.py](tests/deployment/test_flow_runs.py)
- [tests/fixtures/AGENTS.md](tests/fixtures/AGENTS.md)
- [tests/runner/test__event_emitter.py](tests/runner/test__event_emitter.py)
- [tests/runner/test__workspace_starter.py](tests/runner/test__workspace_starter.py)
- [tests/runner/test_runner.py](tests/runner/test_runner.py)
- [tests/server/api/test_server.py](tests/server/api/test_server.py)
- [tests/telemetry/test_run_telemetry.py](tests/telemetry/test_run_telemetry.py)
- [tests/test_context.py](tests/test_context.py)
- [tests/test_flow_runs.py](tests/test_flow_runs.py)
- [tests/test_flows.py](tests/test_flows.py)
- [tests/test_futures.py](tests/test_futures.py)
- [tests/test_tasks.py](tests/test_tasks.py)
- [tests/typesafety/test_automations.yml](tests/typesafety/test_automations.yml)
- [tests/typesafety/test_flows.yml](tests/typesafety/test_flows.yml)
- [tests/typesafety/test_tasks.yml](tests/typesafety/test_tasks.yml)
- [ui-v2/src/components/AGENTS.md](ui-v2/src/components/AGENTS.md)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This document describes the high-level architecture of Prefect's workflow orchestration platform, explaining how major subsystems interact to enable flow definition, execution, scheduling, and monitoring. It covers the layered architecture spanning from user-facing interfaces (UI, CLI, SDK) through execution engines to server-side orchestration and persistence.

For detailed information about specific components, see:
- Client SDK and API communication patterns: [5.1]()
- Execution engine internals: [3.2]()
- Server API and orchestration policies: [6]()
- Deployment creation and management: [4]()

---

## System Layers

Prefect's architecture is organized into five distinct layers, each with clearly defined responsibilities:

### Layer Overview Table

| Layer | Primary Components | Key Responsibilities |
|-------|-------------------|---------------------|
| **User Interface** | Vue.js v1 UI, React v2 UI, CLI | User interaction, visualization, command execution |
| **Client SDK** | `Flow`, `Task`, `PrefectClient`, `Block` | Workflow definition, API communication, configuration |
| **Execution** | `engine.py`, `TaskRunner`, `Runner`, `PrefectFuture` | Flow/task execution, concurrency, result handling |
| **Server** | FastAPI, `CoreFlowPolicy`, `CoreTaskPolicy`, Services | API endpoints, state orchestration, scheduling |
| **Persistence** | SQLAlchemy ORM, PostgreSQL/SQLite | Data storage, schema management |

Sources: [src/prefect/flows.py:145-183](), [src/prefect/tasks.py:125-163](), [src/prefect/engine.py:152-181](), [src/prefect/server/api/server.py:102-133]()

---

## High-Level Architecture Diagram

```mermaid
graph TB
    subgraph UI["User Interface Layer"]
        CLI["Prefect CLI<br/>prefect.cli.*"]
        UIv1["UI v1<br/>Vue.js 3"]
        UIv2["UI v2<br/>React"]
    end
    
    subgraph SDK["Client SDK Layer"]
        Flow["Flow class<br/>@flow decorator<br/>src/prefect/flows.py:145"]
        Task["Task class<br/>@task decorator<br/>src/prefect/tasks.py:68"]
        PrefectClient["PrefectClient<br/>src/prefect/client/orchestration.py"]
        Block["Block<br/>src/prefect/blocks/core.py"]
        Context["Runtime Context<br/>FlowRunContext<br/>TaskRunContext"]
    end
    
    subgraph Execution["Execution Layer"]
        Engine["engine.py<br/>run_flow()<br/>run_task()"]
        TaskRunnerImp["TaskRunner<br/>ThreadPoolTaskRunner"]
        Runner["Runner<br/>src/prefect/runner/runner.py"]
        Futures["PrefectFuture<br/>PrefectConcurrentFuture<br/>PrefectDistributedFuture"]
    end
    
    subgraph Server["Server Layer"]
        FastAPI["FastAPI Application<br/>src/prefect/server/api/server.py"]
        Orchestration["Orchestration Policies<br/>CoreFlowPolicy<br/>CoreTaskPolicy"]
        Services["Background Services<br/>Scheduler<br/>LateRuns"]
    end
    
    subgraph Persistence["Persistence Layer"]
        ORM["SQLAlchemy ORM<br/>orm_models.py"]
        DB[("Database<br/>PostgreSQL<br/>SQLite")]
    end
    
    subgraph Infrastructure["Infrastructure Layer"]
        WorkPools["WorkPool<br/>WorkQueue"]
        Workers["Workers<br/>Agents"]
    end
    
    CLI --> Flow
    CLI --> Task
    CLI --> PrefectClient
    UIv1 --> FastAPI
    UIv2 --> FastAPI
    
    Flow --> Engine
    Task --> Engine
    Flow --> Context
    Task --> Context
    Flow --> Block
    
    Engine --> TaskRunnerImp
    Engine --> Futures
    Engine --> PrefectClient
    Runner --> Engine
    Runner --> PrefectClient
    
    PrefectClient --> FastAPI
    
    FastAPI --> Orchestration
    FastAPI --> Services
    Orchestration --> ORM
    Services --> ORM
    ORM --> DB
    
    FastAPI --> WorkPools
    WorkPools --> Workers
    Workers --> Runner
```

**Description**: This diagram shows Prefect's layered architecture with actual class and module names. Users interact through the CLI or UI, define workflows using `Flow` and `Task` decorators from the SDK, which execute via `engine.py` and communicate with the FastAPI server through `PrefectClient`. The server enforces orchestration policies and persists state to the database.

Sources: [src/prefect/flows.py:145-183](), [src/prefect/tasks.py:68-83](), [src/prefect/engine.py:152-181](), [src/prefect/server/api/server.py:102-133](), [src/prefect/context.py:112-143]()

---

## Flow Execution Lifecycle

### Execution Path Diagram

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant FlowDef as Flow class<br/>src/prefect/flows.py
    participant Engine as engine.py<br/>run_flow()
    participant Client as PrefectClient
    participant API as FastAPI<br/>src/prefect/server/api/server.py
    participant Orch as CoreFlowPolicy<br/>src/prefect/server/orchestration/rules.py
    participant DB as Database

    Dev->>FlowDef: @flow decorator
    Dev->>FlowDef: flow.serve() or Runner.start()
    FlowDef->>Client: create_deployment()
    Client->>API: POST /deployments
    API->>DB: store Deployment
    
    Note over API,DB: Scheduler creates FlowRun
    API->>DB: INSERT flow_run
    
    Note over Engine: Runner polls for work
    Engine->>Client: read_flow_run()
    Client->>API: GET /flow_runs/{id}
    API->>DB: SELECT flow_run
    DB-->>Engine: FlowRun object
    
    Engine->>Client: set_flow_run_state(RUNNING)
    Client->>API: POST /flow_runs/{id}/set_state
    API->>Orch: validate_proposed_state()
    Orch->>Orch: apply CoreFlowPolicy rules
    Orch->>DB: INSERT flow_run_state
    API-->>Engine: state accepted
    
    Engine->>Engine: execute flow function
    Engine->>Engine: submit tasks to TaskRunner
    
    Engine->>Client: set_flow_run_state(COMPLETED)
    Client->>API: POST /flow_runs/{id}/set_state
    API->>Orch: validate_proposed_state()
    Orch->>DB: UPDATE flow_run
    API-->>Engine: state accepted
```

**Description**: This sequence diagram traces a complete flow execution. The `Flow` class (line 145 in flows.py) is decorated and served, creating a `Deployment` via `PrefectClient`. The `Runner` polls for scheduled runs, executes them through `engine.py`, and reports state transitions back through the orchestration system.

Sources: [src/prefect/flows.py:145-183](), [src/prefect/engine.py:152-181](), [src/prefect/server/api/server.py:102-133]()

---

## Key Component Details

### Client SDK Layer

The SDK provides decorator-based workflow definitions and programmatic API access.

**Primary Classes:**

- **`Flow`** [src/prefect/flows.py:145](): Wraps functions with workflow metadata (name, version, retries, timeout).
  
- **`Task`** [src/prefect/tasks.py:68](): Wraps functions as workflow units via the `@task` decorator. Supports caching policies and retries.

- **`PrefectClient`** [src/prefect/client/orchestration.py](): Async HTTP client for all server communication.

- **`Block`** [src/prefect/blocks/core.py](): Base class for configuration and storage abstractions.

**Context Management:**

- **`FlowRunContext`** [src/prefect/context.py:178](): Thread-local runtime information during flow execution.
  
- **`TaskRunContext`** [src/prefect/context.py:186](): Thread-local runtime information during task execution.

Sources: [src/prefect/flows.py:145-183](), [src/prefect/tasks.py:125-163](), [src/prefect/context.py:112-143]()

---

### Execution Layer

The execution layer manages flow and task runtime, concurrency, and result handling.

**Core Execution:**

- **`engine.py`** [src/prefect/engine.py:134-181](): Entry point module. When run as `__main__`, it consumes the runner bootstrap environment, loads the flow run and flow code, and initiates execution via `run_flow`.
- **`handle_engine_signals()`** [src/prefect/engine.py:61-132](): Context manager for orchestrator signal handling such as `Abort`, `Pause`, and `TerminationSignal` (cancellation).

**Concurrency:**

- **`TaskRunner`** [src/prefect/task_runners.py:62](): Abstract base for task execution strategies.
  - `ThreadPoolTaskRunner` [src/prefect/task_runners.py:11](): Executes tasks in a thread pool.

**Result Handling:**

- **`PrefectFuture`** [src/prefect/futures.py:37](): Abstract base for asynchronous task results.
  
- **`PrefectWrappedFuture`** [src/prefect/futures.py:170](): A Prefect future that wraps another future object.
  
- **`PrefectDistributedFuture`** [src/prefect/futures.py:230](): Represents results from remote task workers.

Sources: [src/prefect/engine.py:1-181](), [src/prefect/futures.py:37-230](), [src/prefect/task_runners.py:62-115]()

---

### Server Layer

The server provides REST API endpoints, enforces orchestration policies, and runs background services.

**API Structure:**

- **FastAPI Application** [src/prefect/server/api/server.py:37](): Main application with routers for flows, flow_runs, deployments, work_pools, etc.

- **Endpoint Routers** [src/prefect/server/api/server.py:102-133]():
  - `api.flows.router`
  - `api.flow_runs.router`
  - `api.deployments.router`
  - `api.automations.router`

**Orchestration System:**

The orchestration engine validates every state transition request through policy rules defined in the server orchestration layer.

**Background Services:**

- **`Service`** [src/prefect/server/services/base.py:61](): Base class for background services like the Scheduler and LateRuns.

Sources: [src/prefect/server/api/server.py:37-133](), [src/prefect/server/services/base.py:61]()

---

### Persistence Layer

**ORM Models:**

- **`orm_models.py`** [src/prefect/server/database/orm_models.py](): SQLAlchemy models for all entities including `Flow`, `FlowRun`, `TaskRun`, and `Deployment`.

**Database Interface:**

- **`PrefectDBInterface`** [src/prefect/server/database/interface.py](): Abstracts database-specific operations for PostgreSQL and SQLite.

Sources: [src/prefect/server/database/orm_models.py](), [src/prefect/server/database/interface.py]()

---

## Data Flow Patterns

### State Transition Flow

All state changes follow a pattern of proposing a state to the API, which then passes through orchestration rules before being persisted.

```mermaid
graph LR
    Request["State Change Request<br/>(SCHEDULED → RUNNING)"]
    Context["OrchestrationContext<br/>created"]
    Rules["Policy Rules<br/>applied in order"]
    Result["OrchestrationResult<br/>ACCEPT/REJECT/WAIT/ABORT"]
    Persist["Persist to DB<br/>FlowRunState table"]
    
    Request --> Context
    Context --> Rules
    Rules --> Result
    Result --> Persist
```

Sources: [src/prefect/engine.py:61-132](), [src/prefect/server/api/server.py:102-133]()

---

### Deployment to Execution Flow

```mermaid
graph TB
    FlowPy["flow.py<br/>@flow decorated function"]
    Deploy["RunnerDeployment.from_flow()"]
    Runner["Runner.start()"]
    Poll["Poll API for scheduled runs"]
    Subprocess["run_process()<br/>spawns python -m prefect.engine"]
    LoadFlow["load_flow()<br/>loads from entrypoint"]
    Execute["run_flow()<br/>executes flow logic"]
    
    FlowPy --> Deploy
    Deploy --> Runner
    Runner --> Poll
    Poll --> Subprocess
    Subprocess --> LoadFlow
    LoadFlow --> Execute
```

Sources: [src/prefect/engine.py:134-181](), [src/prefect/flows.py:145-183](), [src/prefect/runner/runner.py]()

---

## Summary

Prefect's architecture achieves separation of concerns through clear layering:

1.  **User Interfaces** (CLI, UI) provide accessibility.
2.  **Client SDK** enables workflow definition as Python code.
3.  **Execution Layer** handles runtime with flexible concurrency via `TaskRunner` and signal handling in `engine.py`.
4.  **Server Layer** enforces orchestration policies and schedules work via FastAPI.
5.  **Persistence Layer** provides durable state storage using SQLAlchemy.

Key architectural patterns:
-   **Decorator-based DSL**: Flows and tasks are plain Python functions decorated with `@flow` and `@task`.
-   **Policy-driven orchestration**: All state transitions validated through rule sets.
-   **Distributed futures**: Async result handling via `PrefectFuture`.

Sources: [src/prefect/flows.py:145-183](), [src/prefect/tasks.py:68-83](), [src/prefect/engine.py:1-181](), [src/prefect/server/api/server.py:37-133]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/prefect/settings/models/server/ui.py](src/prefect/settings/models/server/ui.py)
- [tests/server/test_app.py](tests/server/test_app.py)
- [ui-v2/biome.json](ui-v2/biome.json)
- [ui-v2/eslint.config.js](ui-v2/eslint.config.js)
- [ui-v2/package-lock.json](ui-v2/package-lock.json)
- [ui-v2/package.json](ui-v2/package.json)
- [ui-v2/src/components/schemas/__snapshots__/schema-form.snapshot.test.tsx.snap](ui-v2/src/components/schemas/__snapshots__/schema-form.snapshot.test.tsx.snap)
- [ui-v2/src/components/ui/lazy-markdown.tsx](ui-v2/src/components/ui/lazy-markdown.tsx)
- [ui-v2/src/components/ui/mermaid-diagram.test.tsx](ui-v2/src/components/ui/mermaid-diagram.test.tsx)
- [ui-v2/src/components/ui/mermaid-diagram.tsx](ui-v2/src/components/ui/mermaid-diagram.tsx)
- [ui-v2/src/hooks/use-local-storage.test.ts](ui-v2/src/hooks/use-local-storage.test.ts)
- [ui-v2/src/hooks/use-local-storage.ts](ui-v2/src/hooks/use-local-storage.ts)
- [ui-v2/src/utils/utils.test.ts](ui-v2/src/utils/utils.test.ts)
- [ui-v2/src/utils/utils.ts](ui-v2/src/utils/utils.ts)
- [ui-v2/tests/setup.ts](ui-v2/tests/setup.ts)
- [ui-v2/vite.config.ts](ui-v2/vite.config.ts)
- [ui/.nvmrc](ui/.nvmrc)
- [ui/.vscode/settings.json](ui/.vscode/settings.json)
- [ui/package-lock.json](ui/package-lock.json)
- [ui/package.json](ui/package.json)
- [ui/public/decorative_iso-pixel-grid_dark.svg](ui/public/decorative_iso-pixel-grid_dark.svg)
- [ui/public/decorative_iso-pixel-grid_light.svg](ui/public/decorative_iso-pixel-grid_light.svg)
- [ui/src/components/ContextSidebar.vue](ui/src/components/ContextSidebar.vue)
- [ui/src/components/FlowRunGraphs.vue](ui/src/components/FlowRunGraphs.vue)
- [ui/src/components/FlowStats.vue](ui/src/components/FlowStats.vue)
- [ui/src/maps/featureFlag.ts](ui/src/maps/featureFlag.ts)
- [ui/src/pages/Artifact.vue](ui/src/pages/Artifact.vue)
- [ui/src/pages/ConcurrencyLimits.vue](ui/src/pages/ConcurrencyLimits.vue)
- [ui/src/pages/Dashboard.vue](ui/src/pages/Dashboard.vue)
- [ui/src/pages/DeploymentDuplicate.vue](ui/src/pages/DeploymentDuplicate.vue)
- [ui/src/pages/DeploymentEdit.vue](ui/src/pages/DeploymentEdit.vue)
- [ui/src/pages/Event.vue](ui/src/pages/Event.vue)
- [ui/src/pages/Events.vue](ui/src/pages/Events.vue)
- [ui/src/pages/FlowRun.vue](ui/src/pages/FlowRun.vue)
- [ui/src/pages/FlowRunCreate.vue](ui/src/pages/FlowRunCreate.vue)
- [ui/src/pages/Flows.vue](ui/src/pages/Flows.vue)
- [ui/src/router/index.ts](ui/src/router/index.ts)
- [ui/src/types/flagResponse.ts](ui/src/types/flagResponse.ts)
- [ui/src/utilities/permissions.ts](ui/src/utilities/permissions.ts)
- [ui/tailwind.config.ts](ui/tailwind.config.ts)

</details>



Prefect provides two web-based user interfaces for interacting with the orchestration platform: **UI v1** (Vue.js 3) and **UI v2** (React with TanStack). Both interfaces communicate with the same backend API server but offer different implementations and feature sets. UI v1 is the mature, stable interface, while UI v2 represents the next-generation application utilizing modern React patterns and the TanStack ecosystem.

For detailed information about each interface, see:
- [Vue.js Dashboard (UI v1)](#2.1) - The current production UI built with Vue.js 3.
- [React UI v2](#2.2) - The next-generation UI built with React and TanStack.

For information about the server-side API that powers these UIs, see page 6. For CLI interfaces, see page 5.

## Dual UI Architecture

Prefect maintains two separate UI implementations that coexist in the codebase. Both are built using Vite but target different frameworks and dependency trees. The server can serve both, often defaulting to v1 while offering a toggle to v2.

**Diagram: Dual UI Architecture**
```mermaid
graph TB
    subgraph "UI v1 (ui/)"
        UIv1App["main.ts<br/>Vue Application Entry"]
        UIv1Router["router/index.ts<br/>Vue Router"]
        UIv1Pages["pages/*.vue<br/>Page Components"]
        UIv1Build["Vite Build<br/>→ ui/dist/"]
    end
    
    subgraph "UI v2 (ui-v2/)"
        UIv2App["main.tsx<br/>React Application Entry"]
        UIv2Router["router.tsx<br/>TanStack Router"]
        UIv2Routes["routes/**/*.tsx<br/>Route Components"]
        UIv2Build["Vite Build<br/>→ ui-v2/dist/"]
    end
    
    subgraph "Server Integration"
        FastAPIServer["FastAPI Server<br/>src/prefect/server/api/server.py"]
        UISettings["GET /ui-settings<br/>Configuration Endpoint"]
        StaticFiles["Static File Serving"]
    end
    
    subgraph "Backend API"
        APIEndpoints["REST API<br/>/api/*"]
        WebSocket["WebSocket<br/>Real-time Updates"]
    end
    
    UIv1Build --> StaticFiles
    UIv2Build --> StaticFiles
    UIv1App -->|HTTP/WS| APIEndpoints
    UIv1App -->|HTTP| UISettings
    UIv2App -->|HTTP/WS| APIEndpoints
    UIv2App -->|HTTP| UISettings
    
    FastAPIServer --> UISettings
    FastAPIServer --> StaticFiles
    FastAPIServer --> APIEndpoints
```
Sources: [ui/package.json:1-36](), [ui-v2/package.json:1-163](), [tests/server/test_app.py:42-71]()

### Technology Stack Comparison

| Aspect | UI v1 (Vue.js) | UI v2 (React) |
|--------|----------------|---------------|
| **Framework** | Vue 3.5.24 | React 19.2.8 |
| **Routing** | Vue Router 4.5.0 | TanStack Router 1.170.18 |
| **State Management** | Vue Compositions | TanStack Query 5.101.4 |
| **Data Tables** | Custom Components | TanStack Table 8.21.3 |
| **Build Tool** | Vite 8.0.16 | Vite 8.1.5 |
| **Styling** | Tailwind CSS 3.4.16 | Tailwind CSS 4.0.8 |
| **HTTP Client** | Axios 1.18.1 | openapi-fetch 0.17.0 |
| **Testing** | Vitest | Vitest + Playwright |
| **Type Safety** | TypeScript 5.9.2 | TypeScript 6.0.3 |
| **Location** | `ui/` directory | `ui-v2/` directory |

Sources: [ui/package.json:12-34](), [ui-v2/package.json:28-154]()

## UI Settings Configuration

Both UI implementations retrieve runtime configuration from the `/ui-settings` endpoint exposed by the FastAPI server via `create_app` [tests/server/test_app.py:9](). This endpoint provides critical information needed for the UI to establish its connection to the backend.

**Diagram: UI Settings Flow**
```mermaid
graph LR
    subgraph "UI Application Startup"
        UIv1["UI v1<br/>Vue App"]
        UIv2["UI v2<br/>React App"]
    end
    
    subgraph "Server API"
        UISettingsEndpoint["GET /ui-settings<br/>prefect.server.api.server:create_app"]
    end
    
    subgraph "Configuration Response"
        APIUrl["api_url<br/>PREFECT_UI_API_URL"]
        CSRFEnabled["csrf_enabled<br/>PREFECT_SERVER_CSRF_PROTECTION_ENABLED"]
        AuthMode["auth<br/>PREFECT_SERVER_API_AUTH_STRING"]
        FeatureFlags["flags<br/>Feature Toggles"]
    end
    
    UIv1 -->|HTTP GET| UISettingsEndpoint
    UIv2 -->|HTTP GET| UISettingsEndpoint
    UISettingsEndpoint --> APIUrl
    UISettingsEndpoint --> CSRFEnabled
    UISettingsEndpoint --> AuthMode
    UISettingsEndpoint --> FeatureFlags
```
Sources: [tests/server/test_app.py:42-71](), [ui/src/pages/Dashboard.vue:90-103]()

The server returns a JSON object containing:
- `api_url`: The base URL for the Prefect API.
- `csrf_enabled`: Boolean indicating if CSRF protection is active.
- `auth`: "BASIC" if an auth string is configured, otherwise `null`.
- `flags`: A list of enabled feature flags (e.g., `workers`, `artifacts`).
- `available_uis`: A list of UIs the server is configured to serve (e.g., `["v1", "v2"]`).

Sources: [tests/server/test_app.py:62-71](), [ui/src/maps/featureFlag.ts:6-18](), [ui/src/types/flagResponse.ts:1-4]()

## API Communication Patterns

Both UI implementations communicate with the Prefect server API using HTTP REST. While they use different HTTP clients, they both consume the same OpenAPI-defined schemas.

### UI v1 API Integration
UI v1 utilizes the `@prefecthq/prefect-ui-library` which provides a workspace API abstraction and a subscription pattern for reactive data fetching.

```typescript
// Example from ui/src/pages/Dashboard.vue
const api = useWorkspaceApi()
const flowRunsCountAllSubscription = useSubscription(api.flowRuns.getFlowRunsCount, [{}])
```
Sources: [ui/src/pages/Dashboard.vue:98-120]()

### UI v2 API Integration
UI v2 uses `openapi-fetch` [ui-v2/package.json:69]() to provide type-safe API clients generated directly from the server's OpenAPI schema. This is combined with `@tanstack/react-query` [ui-v2/package.json:63]() for caching and state management. The `service-sync` script is used to keep the frontend types in sync with the backend.

```json
// ui-v2/package.json
"service-sync": "uv run ../scripts/generate_oss_openapi_schema.py && npx openapi-typescript oss_schema.json -o src/api/prefect.ts && rm oss_schema.json"
```
Sources: [ui-v2/package.json:23](), [ui-v2/package.json:63](), [ui-v2/package.json:87]()

## Navigation and Routing Structure

Both UIs provide a sidebar-based navigation system to manage core Prefect entities like Flows, Deployments, and Work Pools.

### UI v1 Navigation (Vue Router)
The sidebar in UI v1 is defined in `ContextSidebar.vue` [ui/src/components/ContextSidebar.vue:1-40](). It uses `useCan` [ui/src/components/ContextSidebar.vue:49]() for permission-based rendering and `usePrefectApi` [ui/src/components/ContextSidebar.vue:50]() to fetch server settings for promotional content toggles.

```vue
<!-- ui/src/components/ContextSidebar.vue -->
<p-context-nav-item title="Dashboard" :to="routes.dashboard()" />
<p-context-nav-item title="Runs" :to="routes.runs()" />
<p-context-nav-item v-if="canSeeWorkPools" title="Work Pools" :to="routes.workPools()" />
```
Sources: [ui/src/components/ContextSidebar.vue:8-18](), [ui/src/pages/FlowRun.vue:108-110]()

### UI v2 Navigation (TanStack Router)
UI v2 uses TanStack Router [ui-v2/package.json:65]() with file-based routing. The build process utilizes the `@tanstack/router-plugin` [ui-v2/package.json:101]() to manage route generation, which is reflected in the generated `routeTree.gen.ts` [ui-v2/biome.json:18]().

Sources: [ui-v2/package.json:65](), [ui-v2/package.json:101](), [ui-v2/biome.json:18]()

## Build System and Development

The UI development environment is managed via Vite. Both projects include linting with ESLint and type checking with `vue-tsc` (for v1) or `tsc` (for v2). UI v2 additionally uses `biome` [ui-v2/biome.json:1-67]() for formatting and linting.

| Script | Command (v1) | Command (v2) | Purpose |
|--------|--------------|--------------|---------|
| `dev` / `serve` | `vite --host` | `vite` | Start local dev server |
| `build` | `vite build` | `tsc -b && vite build` | Compile for production |
| `validate:types` | `vue-tsc --noEmit` | `tsc -b --noEmit` | Run type checker |
| `test` | `vitest` | `vitest` | Run unit/component tests |
| `test:e2e` | N/A | `playwright test` | Run end-to-end tests |

Sources: [ui/package.json:5-11](), [ui-v2/package.json:9-27](), [ui-v2/biome.json:1-67]()

---

# Page: Vue.js Dashboard (UI v1)

# Vue.js Dashboard (UI v1)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/prefect/settings/models/server/ui.py](src/prefect/settings/models/server/ui.py)
- [tests/server/test_app.py](tests/server/test_app.py)
- [ui/.nvmrc](ui/.nvmrc)
- [ui/.vscode/settings.json](ui/.vscode/settings.json)
- [ui/package-lock.json](ui/package-lock.json)
- [ui/package.json](ui/package.json)
- [ui/public/decorative_iso-pixel-grid_dark.svg](ui/public/decorative_iso-pixel-grid_dark.svg)
- [ui/public/decorative_iso-pixel-grid_light.svg](ui/public/decorative_iso-pixel-grid_light.svg)
- [ui/src/components/ContextSidebar.vue](ui/src/components/ContextSidebar.vue)
- [ui/src/components/FlowRunGraphs.vue](ui/src/components/FlowRunGraphs.vue)
- [ui/src/components/FlowStats.vue](ui/src/components/FlowStats.vue)
- [ui/src/maps/featureFlag.ts](ui/src/maps/featureFlag.ts)
- [ui/src/pages/Artifact.vue](ui/src/pages/Artifact.vue)
- [ui/src/pages/ConcurrencyLimit.vue](ui/src/pages/ConcurrencyLimit.vue)
- [ui/src/pages/ConcurrencyLimits.vue](ui/src/pages/ConcurrencyLimits.vue)
- [ui/src/pages/Dashboard.vue](ui/src/pages/Dashboard.vue)
- [ui/src/pages/Deployment.vue](ui/src/pages/Deployment.vue)
- [ui/src/pages/DeploymentDuplicate.vue](ui/src/pages/DeploymentDuplicate.vue)
- [ui/src/pages/DeploymentEdit.vue](ui/src/pages/DeploymentEdit.vue)
- [ui/src/pages/Event.vue](ui/src/pages/Event.vue)
- [ui/src/pages/Events.vue](ui/src/pages/Events.vue)
- [ui/src/pages/Flow.vue](ui/src/pages/Flow.vue)
- [ui/src/pages/FlowRun.vue](ui/src/pages/FlowRun.vue)
- [ui/src/pages/FlowRunCreate.vue](ui/src/pages/FlowRunCreate.vue)
- [ui/src/pages/Flows.vue](ui/src/pages/Flows.vue)
- [ui/src/pages/TaskRun.vue](ui/src/pages/TaskRun.vue)
- [ui/src/pages/WorkPool.vue](ui/src/pages/WorkPool.vue)
- [ui/src/pages/WorkPoolQueue.vue](ui/src/pages/WorkPoolQueue.vue)
- [ui/src/router/index.ts](ui/src/router/index.ts)
- [ui/src/types/flagResponse.ts](ui/src/types/flagResponse.ts)
- [ui/src/utilities/permissions.ts](ui/src/utilities/permissions.ts)
- [ui/tailwind.config.ts](ui/tailwind.config.ts)

</details>



This document covers the Vue.js 3-based web dashboard that provides the primary user interface for Prefect Server. This is the first-generation UI (referred to as "UI v1") built with Vue.js, as distinct from the newer React-based [React UI v2](#2.2).

**Scope**: This page documents the Vue.js application structure, component architecture, routing system, API communication patterns, feature flag system, and build configuration. For information about the FastAPI server that serves this UI, see [FastAPI Server](#6.1). For details on API communication patterns, see [Prefect Client](#5.1).

---

## Architecture Overview

UI v1 is a single-page application (SPA) built with Vue.js 3 that runs in the browser and communicates with the Prefect Server API. The application is located in the `ui/` directory and is built using Vite as the bundler.

### Technology Stack

| Technology | Version | Purpose |
|------------|---------|---------|
| Vue.js | 3.5.24 | Core framework |
| Vue Router | 4.5.0 | Client-side routing |
| TypeScript | ^5.9.2 | Type safety |
| Vite | ^8.0.16 | Build tool and dev server |
| Tailwind CSS | 3.4.16 | Styling framework |
| @prefecthq/prefect-ui-library | 3.15.0 | Shared Prefect UI components |
| @prefecthq/prefect-design | 2.16.4 | Prefect design system |
| Axios | ^1.18.1 | HTTP client |

**Sources**: [ui/package.json:12-34]()

### Application Entry Point and Initialization

```mermaid
graph TB
    subgraph "Browser"
        HTML["index.html"]
        Main["src/main.ts"]
        App["App.vue"]
    end
    
    subgraph "Router System"
        RouterIndex["src/router/index.ts"]
        Routes["src/router/routes.ts"]
        AppRouterView["pages/AppRouterView.vue"]
    end
    
    subgraph "Configuration"
        ApiConfig["useApiConfig()"]
        UiSettings["/ui-settings endpoint"]
        PrefectApi["createPrefectApi()"]
    end
    
    subgraph "Providers"
        CanProvider["canKey provider"]
        ApiProvider["prefectApiKey provider"]
        RoutesProvider["workspaceRoutesKey provider"]
    end
    
    HTML --> Main
    Main --> App
    Main --> RouterIndex
    RouterIndex --> Routes
    RouterIndex --> AppRouterView
    
    AppRouterView --> ApiConfig
    ApiConfig --> UiSettings
    ApiConfig --> PrefectApi
    
    AppRouterView --> CanProvider
    AppRouterView --> ApiProvider
    AppRouterView --> RoutesProvider
```

**Diagram: Application Bootstrap Flow**

The application initializes by loading configuration from the `/ui-settings` endpoint, creating the API client, and providing global dependencies via Vue's injection system.

**Sources**: [ui/src/router/index.ts:1-99]()

---

## Project Structure

```
ui/
├── src/
│   ├── pages/              # Route-level page components
│   │   ├── AppRouterView.vue
│   │   ├── Dashboard.vue
│   │   ├── FlowRun.vue
│   │   ├── Deployment.vue
│   │   └── ...
│   ├── components/         # Reusable components
│   │   ├── ContextSidebar.vue
│   │   ├── FlowRunGraphs.vue
│   │   └── ...
│   ├── router/            # Routing configuration
│   │   ├── index.ts       # Router instance and guards
│   │   └── routes.ts      # Route definitions
│   ├── utilities/         # Utility functions
│   │   ├── permissions.ts # Permission types
│   │   ├── uiVersion.ts   # UI v1/v2 switching logic
│   ├── maps/             # Data transformation functions
│   │   └── featureFlag.ts
│   ├── compositions/      # Vue composables
│   ├── services/         # Service layer
│   └── types/            # TypeScript types
├── package.json          # Dependencies
└── vite.config.ts        # Vite configuration
```

**Sources**: [ui/package.json:1-36](), [ui/src/router/index.ts:1-99](), [ui/src/utilities/uiVersion.ts:1-20]()

---

## Routing System

### Route Configuration

The routing system is built on Vue Router 4 and uses lazy-loaded page components for optimal bundle splitting.

```mermaid
graph TB
    subgraph "Router Core"
        CreateRouter["createRouter()"]
        History["createWebHistory(BASE_URL)"]
        RouteRecords["routeRecords[]"]
    end
    
    subgraph "Route Guards"
        BeforeEach["router.beforeEach()"]
        AfterEach["router.afterEach()"]
        RouteGuardExecutioner["RouteGuardExecutioner"]
    end
    
    subgraph "Workspace Routes"
        CreateWorkspaceRoutes["createWorkspaceRouteRecords()"]
        Dashboard["pages/Dashboard.vue"]
        Flows["pages/Flows.vue"]
        FlowRun["pages/FlowRun.vue"]
        Deployments["pages/Deployment.vue"]
        WorkPools["pages/WorkPools.vue"]
        ConcurrencyLimits["pages/ConcurrencyLimits.vue"]
        Blocks["pages/Blocks.vue"]
        Variables["pages/Variables.vue"]
        Automations["pages/Automations.vue"]
        Events["pages/Events.vue"]
    end
    
    subgraph "Public Routes"
        Login["pages/Unauthenticated.vue"]
        NotFound["pages/404.vue"]
    end
    
    CreateRouter --> History
    CreateRouter --> RouteRecords
    RouteRecords --> CreateWorkspaceRoutes
    RouteRecords --> Login
    RouteRecords --> NotFound
    
    CreateWorkspaceRoutes --> Dashboard
    CreateWorkspaceRoutes --> Flows
    CreateWorkspaceRoutes --> FlowRun
    CreateWorkspaceRoutes --> Deployments
    CreateWorkspaceRoutes --> WorkPools
    CreateWorkspaceRoutes --> ConcurrencyLimits
    CreateWorkspaceRoutes --> Blocks
    CreateWorkspaceRoutes --> Variables
    CreateWorkspaceRoutes --> Automations
    CreateWorkspaceRoutes --> Events
    
    BeforeEach --> RouteGuardExecutioner
    AfterEach --> RouteGuardExecutioner
```

**Diagram: Routing System Architecture**

The router uses lazy-loaded components and integrates with `RouteGuardExecutioner` from `@prefecthq/prefect-ui-library` for navigation guards.

**Sources**: [ui/src/router/index.ts:1-99]()

### Route Structure

The router defines workspace-scoped resources and public routes:

1.  **Workspace Routes**: Created by `createWorkspaceRouteRecords()`, covering flows, deployments, runs, work pools, concurrency limits, blocks, variables, automations, and events. [ui/src/router/index.ts:6-44]()
2.  **Public Routes**: Login page and 404 page accessible without authentication. [ui/src/router/index.ts:58-78]()

Key route patterns:
- `/dashboard`
- `/runs`
- `/flow-runs/:flowRunId`
- `/deployments/:deploymentId`
- `/work-pools`
- `/concurrency-limits`
- `/blocks`
- `/variables`
- `/automations`
- `/events`

**Sources**: [ui/src/router/index.ts:46-79]()

### Route Guards

Two navigation guards are registered:
1.  **`beforeEach` Guard**: Executes `RouteGuardExecutioner.before()` to handle authentication checks. [ui/src/router/index.ts:86-88]()
2.  **`afterEach` Guard**: Sets document title and executes post-navigation logic. [ui/src/router/index.ts:90-96]()

---

## Page Components

### Dashboard Page

```mermaid
graph TB
    subgraph "Dashboard.vue"
        PageHeading["PageHeading component"]
        FilterControls["Filter controls<br/>FlowRunTagsInput<br/>DateRangeSelect<br/>Hide subflows toggle"]
        
        subgraph "Main Content"
            Empty["FlowRunsPageEmptyState"]
            Grid["Dashboard grid layout"]
        end
        
        subgraph "Dashboard Cards"
            FlowRunsCard["WorkspaceDashboardFlowRunsCard"]
            TaskRunsCard["CumulativeTaskRunsCard"]
            WorkPoolsCard["DashboardWorkPoolsCard"]
        end
    end
    
    subgraph "Data Layer"
        FilterFromRoute["useWorkspaceDashboardFilterFromRoute()"]
        FlowRunsCount["useSubscription(api.flowRuns.getFlowRunsCount)"]
        ServerSettings["prefectApi.admin.getSettings()"]
    end
    
    PageHeading --> FilterControls
    FilterControls --> FilterFromRoute
    
    FlowRunsCount --> Empty
    FlowRunsCount --> Grid
    
    Grid --> FlowRunsCard
    Grid --> TaskRunsCard
    Grid --> WorkPoolsCard
    
    FlowRunsCard --> FilterFromRoute
    TaskRunsCard --> FilterFromRoute
    WorkPoolsCard --> FilterFromRoute
    
    ServerSettings -.->|show_promotional_content| PageHeading
```

**Diagram: Dashboard Page Component Architecture**

The Dashboard page displays an overview of flow runs with filtering capabilities and various metric cards. It polls for data using `subscriptionIntervalKey` set to 30 seconds. [ui/src/pages/Dashboard.vue:94-96]()

It also includes a banner to promote switching to UI v2 if available. [ui/src/pages/Dashboard.vue:16-38]()

**Sources**: [ui/src/pages/Dashboard.vue:1-144]()

### FlowRun Page

The FlowRun page provides detailed information about a specific flow run, including a visual graph timeline and logs. It uses a 5-second polling interval to refresh data via `useFlowRun`. [ui/src/pages/FlowRun.vue:73]()

-   **Tabs**: Logs, Task Runs, Subflow Runs, Artifacts, Details, Parameters, Job Variables. [ui/src/pages/FlowRun.vue:89-97]()
-   **Conditional Visibility**: Graph and certain tabs are hidden if the run is in a pending state. [ui/src/pages/FlowRun.vue:76-85]()

**Sources**: [ui/src/pages/FlowRun.vue:1-131]()

### Deployment Page

The Deployment page shows configuration and scheduling information:
-   **Tabs**: Details, Runs, Upcoming, Parameters, Configuration, Description. [ui/src/pages/Deployment.vue:81-88]()
-   **Next Run**: Displays the immediate upcoming flow run if scheduled. [ui/src/pages/Deployment.vue:38-44]()
-   **Data Loading**: Uses `useSubscription()` with a 5-minute interval (`300000ms`). [ui/src/pages/Deployment.vue:75-78]()

**Sources**: [ui/src/pages/Deployment.vue:1-133]()

---

## Shared Components

### ContextSidebar

The main navigation sidebar adapts based on user permissions and server configuration.
-   **Work Pools vs Queues**: Shows "Work Pools" if the user has `read.work_pool` permission; otherwise, shows "Work Queues". [ui/src/components/ContextSidebar.vue:12-13](), [ui/src/components/ContextSidebar.vue:58]()
-   **Promotional Content**: Upgrade banners appear only if `PREFECT_SERVER_UI_SHOW_PROMOTIONAL_CONTENT` is enabled in settings. [ui/src/components/ContextSidebar.vue:21-35](), [ui/src/components/ContextSidebar.vue:54]()

**Sources**: [ui/src/components/ContextSidebar.vue:1-68]()

### FlowRunGraphs

Orchestrates multiple sub-components for interactive timeline visualization.
-   **Selection**: Manages selection state for task runs, flow runs, events, and artifacts. [ui/src/components/FlowRunGraphs.vue:69]()
-   **Event Fetching**: Implements `fetchEvents` using `api.events.getEvents` to populate the graph with event data. [ui/src/components/FlowRunGraphs.vue:83-100]()

**Sources**: [ui/src/components/FlowRunGraphs.vue:1-101]()

---

## API Communication

### API Client Setup

The application fetches UI settings from the `/ui-settings` endpoint before creating the API client. This provides the API base URL, CSRF configuration, and feature flags.

```python
# Server-side definition of UI settings
{
    "api_url": PREFECT_UI_API_URL.value(),
    "csrf_enabled": PREFECT_SERVER_CSRF_PROTECTION_ENABLED.value(),
    "auth": "BASIC" if PREFECT_SERVER_API_AUTH_STRING.value() else None,
    "flags": [],
    "default_ui": "v1",
    "available_uis": ["v1", "v2"],
    "v1_base_url": "/",
    "v2_base_url": "/v2",
}
```

**Sources**: [tests/server/test_app.py:60-71]()

---

## Feature Flags

### Feature Flag System

Feature flags are returned from the server and mapped to namespaced permission strings.

```mermaid
graph TB
    subgraph "Server Configuration"
        UiSettingsEndpoint["/ui-settings endpoint<br/>flags: FlagResponse[]"]
    end
    
    subgraph "Mapping Layer"
        MapFunction["mapFlagResponseToFeatureFlag()"]
        Mapping["'workers' → 'access:workers'<br/>'artifacts' → 'access:artifacts'"]
    end
    
    subgraph "Permission System"
        CanKey["canKey: InjectionKey<Can<Permission>>"]
        Permission["Permission = FeatureFlag | WorkspacePermission"]
    end
    
    UiSettingsEndpoint --> MapFunction
    MapFunction --> Mapping
    Mapping --> Permission
    Permission --> CanKey
```

**Diagram: Feature Flag Flow**

**Sources**: [ui/src/maps/featureFlag.ts:1-18](), [ui/src/types/flagResponse.ts:1-4](), [ui/src/utilities/permissions.ts:1-14]()

### Defined Feature Flags

| Server Flag | Mapped Permission |
|-------------|-------------------|
| `workers` | `access:workers` |
| `artifacts` | `access:artifacts` |

**Sources**: [ui/src/maps/featureFlag.ts:6-17]()

---

## Build System

### Build Scripts

| Script | Command | Purpose |
|--------|---------|---------|
| `serve` | `vite --host` | Start dev server |
| `build` | `vite build` | Create production build |
| `lint` | `eslint src --ext .js,.ts,.vue` | Lint source files |
| `validate:types` | `vue-tsc --noEmit` | Type-check source code |

**Sources**: [ui/package.json:5-11]()

### Key Dependencies

-   **Vue.js**: 3.5.24 [ui/package.json:22]()
-   **Vite**: ^8.0.16 [ui/package.json:33]()
-   **Tailwind CSS**: 3.4.16 [ui/package.json:21]()
-   **Prefect UI Library**: 3.15.0 [ui/package.json:14]()
-   **Prefect Design**: 2.16.4 [ui/package.json:13]()

---

# Page: React UI v2

# React UI v2

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ui-v2-e2e-tests.yml](.github/workflows/ui-v2-e2e-tests.yml)
- [ui-v2/AGENTS.md](ui-v2/AGENTS.md)
- [ui-v2/biome.json](ui-v2/biome.json)
- [ui-v2/e2e/.gitkeep](ui-v2/e2e/.gitkeep)
- [ui-v2/e2e/AGENTS.md](ui-v2/e2e/AGENTS.md)
- [ui-v2/e2e/artifacts/artifacts.spec.ts](ui-v2/e2e/artifacts/artifacts.spec.ts)
- [ui-v2/e2e/automations/create-automation.spec.ts](ui-v2/e2e/automations/create-automation.spec.ts)
- [ui-v2/e2e/blocks/block-catalog.spec.ts](ui-v2/e2e/blocks/block-catalog.spec.ts)
- [ui-v2/e2e/blocks/blocks.spec.ts](ui-v2/e2e/blocks/blocks.spec.ts)
- [ui-v2/e2e/concurrency-limits/concurrency-limits.spec.ts](ui-v2/e2e/concurrency-limits/concurrency-limits.spec.ts)
- [ui-v2/e2e/dark-mode-contrast.spec.ts](ui-v2/e2e/dark-mode-contrast.spec.ts)
- [ui-v2/e2e/dashboard/dashboard.spec.ts](ui-v2/e2e/dashboard/dashboard.spec.ts)
- [ui-v2/e2e/deployments/deployment-detail.spec.ts](ui-v2/e2e/deployments/deployment-detail.spec.ts)
- [ui-v2/e2e/deployments/deployments-list.spec.ts](ui-v2/e2e/deployments/deployments-list.spec.ts)
- [ui-v2/e2e/fixtures/api-client.ts](ui-v2/e2e/fixtures/api-client.ts)
- [ui-v2/e2e/fixtures/api-helpers/artifacts.ts](ui-v2/e2e/fixtures/api-helpers/artifacts.ts)
- [ui-v2/e2e/fixtures/api-helpers/automations.ts](ui-v2/e2e/fixtures/api-helpers/automations.ts)
- [ui-v2/e2e/fixtures/api-helpers/blocks.ts](ui-v2/e2e/fixtures/api-helpers/blocks.ts)
- [ui-v2/e2e/fixtures/api-helpers/concurrency-limits.ts](ui-v2/e2e/fixtures/api-helpers/concurrency-limits.ts)
- [ui-v2/e2e/fixtures/api-helpers/deployments.ts](ui-v2/e2e/fixtures/api-helpers/deployments.ts)
- [ui-v2/e2e/fixtures/api-helpers/flow-runs.ts](ui-v2/e2e/fixtures/api-helpers/flow-runs.ts)
- [ui-v2/e2e/fixtures/api-helpers/flows.ts](ui-v2/e2e/fixtures/api-helpers/flows.ts)
- [ui-v2/e2e/fixtures/api-helpers/index.ts](ui-v2/e2e/fixtures/api-helpers/index.ts)
- [ui-v2/e2e/fixtures/api-helpers/server.ts](ui-v2/e2e/fixtures/api-helpers/server.ts)
- [ui-v2/e2e/fixtures/api-helpers/variables.ts](ui-v2/e2e/fixtures/api-helpers/variables.ts)
- [ui-v2/e2e/fixtures/api-helpers/work-pools.ts](ui-v2/e2e/fixtures/api-helpers/work-pools.ts)
- [ui-v2/e2e/fixtures/index.ts](ui-v2/e2e/fixtures/index.ts)
- [ui-v2/e2e/flows/flows-list.spec.ts](ui-v2/e2e/flows/flows-list.spec.ts)
- [ui-v2/e2e/variables/variables.spec.ts](ui-v2/e2e/variables/variables.spec.ts)
- [ui-v2/e2e/work-pools/work-pools.spec.ts](ui-v2/e2e/work-pools/work-pools.spec.ts)
- [ui-v2/eslint.config.js](ui-v2/eslint.config.js)
- [ui-v2/package-lock.json](ui-v2/package-lock.json)
- [ui-v2/package.json](ui-v2/package.json)
- [ui-v2/playwright.config.ts](ui-v2/playwright.config.ts)
- [ui-v2/src/api/artifacts/use-get-artifacts-flow-task-runs/use-get-artifacts-flow-task-runs.ts](ui-v2/src/api/artifacts/use-get-artifacts-flow-task-runs/use-get-artifacts-flow-task-runs.ts)
- [ui-v2/src/api/deployments/deployments.test.ts](ui-v2/src/api/deployments/deployments.test.ts)
- [ui-v2/src/api/deployments/index.ts](ui-v2/src/api/deployments/index.ts)
- [ui-v2/src/api/flow-runs/flow-runs.test.ts](ui-v2/src/api/flow-runs/flow-runs.test.ts)
- [ui-v2/src/api/flow-runs/index.ts](ui-v2/src/api/flow-runs/index.ts)
- [ui-v2/src/api/flows/flows.test.ts](ui-v2/src/api/flows/flows.test.ts)
- [ui-v2/src/api/flows/index.ts](ui-v2/src/api/flows/index.ts)
- [ui-v2/src/api/logs/index.ts](ui-v2/src/api/logs/index.ts)
- [ui-v2/src/api/logs/logs.test.ts](ui-v2/src/api/logs/logs.test.ts)
- [ui-v2/src/api/variables/index.ts](ui-v2/src/api/variables/index.ts)
- [ui-v2/src/api/variables/variables.test.ts](ui-v2/src/api/variables/variables.test.ts)
- [ui-v2/src/components/deployments/data-table/cells.tsx](ui-v2/src/components/deployments/data-table/cells.tsx)
- [ui-v2/src/components/deployments/data-table/data-table.stories.tsx](ui-v2/src/components/deployments/data-table/data-table.stories.tsx)
- [ui-v2/src/components/deployments/data-table/data-table.test.tsx](ui-v2/src/components/deployments/data-table/data-table.test.tsx)
- [ui-v2/src/components/deployments/data-table/index.tsx](ui-v2/src/components/deployments/data-table/index.tsx)
- [ui-v2/src/components/deployments/deployment-configuration.tsx](ui-v2/src/components/deployments/deployment-configuration.tsx)
- [ui-v2/src/components/flow-runs/flow-run-details-page/flow-run-logs.stories.tsx](ui-v2/src/components/flow-runs/flow-run-details-page/flow-run-logs.stories.tsx)
- [ui-v2/src/components/flow-runs/flow-run-details-page/flow-run-logs.test.tsx](ui-v2/src/components/flow-runs/flow-run-details-page/flow-run-logs.test.tsx)
- [ui-v2/src/components/flow-runs/flow-run-details-page/flow-run-logs.tsx](ui-v2/src/components/flow-runs/flow-run-details-page/flow-run-logs.tsx)
- [ui-v2/src/components/flow-runs/flow-runs-scatter-plot/flow-runs-scatter-plot.stories.tsx](ui-v2/src/components/flow-runs/flow-runs-scatter-plot/flow-runs-scatter-plot.stories.tsx)
- [ui-v2/src/components/flow-runs/flow-runs-scatter-plot/flow-runs-scatter-plot.test.tsx](ui-v2/src/components/flow-runs/flow-runs-scatter-plot/flow-runs-scatter-plot.test.tsx)
- [ui-v2/src/components/flow-runs/flow-runs-scatter-plot/flow-runs-scatter-plot.tsx](ui-v2/src/components/flow-runs/flow-runs-scatter-plot/flow-runs-scatter-plot.tsx)
- [ui-v2/src/components/flow-runs/flow-runs-scatter-plot/index.ts](ui-v2/src/components/flow-runs/flow-runs-scatter-plot/index.ts)
- [ui-v2/src/components/flow-runs/flow-runs-scatter-plot/scatter-plot-utils.ts](ui-v2/src/components/flow-runs/flow-runs-scatter-plot/scatter-plot-utils.ts)
- [ui-v2/src/components/flows/cells.tsx](ui-v2/src/components/flows/cells.tsx)
- [ui-v2/src/components/flows/columns.tsx](ui-v2/src/components/flows/columns.tsx)
- [ui-v2/src/components/flows/data-table.tsx](ui-v2/src/components/flows/data-table.tsx)
- [ui-v2/src/components/flows/flows-page.tsx](ui-v2/src/components/flows/flows-page.tsx)
- [ui-v2/src/components/schemas/__snapshots__/schema-form.snapshot.test.tsx.snap](ui-v2/src/components/schemas/__snapshots__/schema-form.snapshot.test.tsx.snap)
- [ui-v2/src/components/task-runs/task-run-logs/index.tsx](ui-v2/src/components/task-runs/task-run-logs/index.tsx)
- [ui-v2/src/components/task-runs/task-run-logs/task-run-logs.stories.tsx](ui-v2/src/components/task-runs/task-run-logs/task-run-logs.stories.tsx)
- [ui-v2/src/components/task-runs/task-run-logs/task-run-logs.test.tsx](ui-v2/src/components/task-runs/task-run-logs/task-run-logs.test.tsx)
- [ui-v2/src/components/ui/data-table.test.tsx](ui-v2/src/components/ui/data-table.test.tsx)
- [ui-v2/src/components/ui/data-table.tsx](ui-v2/src/components/ui/data-table.tsx)
- [ui-v2/src/components/ui/json-input.tsx](ui-v2/src/components/ui/json-input.tsx)
- [ui-v2/src/components/ui/lazy-markdown.tsx](ui-v2/src/components/ui/lazy-markdown.tsx)
- [ui-v2/src/components/ui/mermaid-diagram.test.tsx](ui-v2/src/components/ui/mermaid-diagram.test.tsx)
- [ui-v2/src/components/ui/mermaid-diagram.tsx](ui-v2/src/components/ui/mermaid-diagram.tsx)
- [ui-v2/src/components/ui/run-logs/index.tsx](ui-v2/src/components/ui/run-logs/index.tsx)
- [ui-v2/src/components/ui/run-logs/render-log-message.test.tsx](ui-v2/src/components/ui/run-logs/render-log-message.test.tsx)
- [ui-v2/src/components/ui/run-logs/render-log-message.tsx](ui-v2/src/components/ui/run-logs/render-log-message.tsx)
- [ui-v2/src/components/ui/run-logs/run-logs.stories.tsx](ui-v2/src/components/ui/run-logs/run-logs.stories.tsx)
- [ui-v2/src/components/ui/run-logs/run-logs.test.tsx](ui-v2/src/components/ui/run-logs/run-logs.test.tsx)
- [ui-v2/src/components/variables/data-table/cells.tsx](ui-v2/src/components/variables/data-table/cells.tsx)
- [ui-v2/src/components/variables/data-table/data-table.tsx](ui-v2/src/components/variables/data-table/data-table.tsx)
- [ui-v2/src/components/variables/header.tsx](ui-v2/src/components/variables/header.tsx)
- [ui-v2/src/components/variables/use-delete-variable-confirmation-dialog.test.ts](ui-v2/src/components/variables/use-delete-variable-confirmation-dialog.test.ts)
- [ui-v2/src/components/variables/use-delete-variable-confirmation-dialog.ts](ui-v2/src/components/variables/use-delete-variable-confirmation-dialog.ts)
- [ui-v2/src/components/variables/variable-combobox/variable-combobox.tsx](ui-v2/src/components/variables/variable-combobox/variable-combobox.tsx)
- [ui-v2/src/components/variables/variable-dialog/variable-dialog.tsx](ui-v2/src/components/variables/variable-dialog/variable-dialog.tsx)
- [ui-v2/src/components/work-pools/work-pool-queues-table/work-pool-queues-table.test.tsx](ui-v2/src/components/work-pools/work-pool-queues-table/work-pool-queues-table.test.tsx)
- [ui-v2/src/graphs/AGENTS.md](ui-v2/src/graphs/AGENTS.md)
- [ui-v2/src/hooks/use-local-storage.test.ts](ui-v2/src/hooks/use-local-storage.test.ts)
- [ui-v2/src/hooks/use-local-storage.ts](ui-v2/src/hooks/use-local-storage.ts)
- [ui-v2/src/hooks/use-page-size-preference.test.ts](ui-v2/src/hooks/use-page-size-preference.test.ts)
- [ui-v2/src/hooks/use-page-size-preference.ts](ui-v2/src/hooks/use-page-size-preference.ts)
- [ui-v2/src/lib/linkify.test.ts](ui-v2/src/lib/linkify.test.ts)
- [ui-v2/src/lib/linkify.ts](ui-v2/src/lib/linkify.ts)
- [ui-v2/src/mocks/create-fake-simple-flow-run.ts](ui-v2/src/mocks/create-fake-simple-flow-run.ts)
- [ui-v2/src/mocks/index.ts](ui-v2/src/mocks/index.ts)
- [ui-v2/src/routeTree.gen.ts](ui-v2/src/routeTree.gen.ts)
- [ui-v2/src/routes/deployments/index.tsx](ui-v2/src/routes/deployments/index.tsx)
- [ui-v2/src/routes/flows/index.tsx](ui-v2/src/routes/flows/index.tsx)
- [ui-v2/src/routes/variables/index.tsx](ui-v2/src/routes/variables/index.tsx)
- [ui-v2/src/utils/utils.test.ts](ui-v2/src/utils/utils.test.ts)
- [ui-v2/src/utils/utils.ts](ui-v2/src/utils/utils.ts)
- [ui-v2/tests/setup.ts](ui-v2/tests/setup.ts)
- [ui-v2/tests/utils/handlers.ts](ui-v2/tests/utils/handlers.ts)
- [ui-v2/tests/variables/variables.test.tsx](ui-v2/tests/variables/variables.test.tsx)
- [ui-v2/vite.config.ts](ui-v2/vite.config.ts)

</details>



## Purpose and Scope

React UI v2 is Prefect's next-generation user interface built with modern React tooling. This system provides a web-based dashboard for managing Prefect workflows, flows, tasks, and infrastructure components. It represents a complete rewrite of the user interface using React 19, TypeScript, and the TanStack ecosystem.

This document covers the React-based UI application located in the `ui-v2` directory. For information about the existing Vue.js-based dashboard, see [Vue.js Dashboard (UI v1)](#2.1).

## Architecture Overview

React UI v2 follows a modern React application architecture with clear separation of concerns between data fetching, routing, component composition, and state management.

```mermaid
graph TB
    subgraph "Application Layer"
        App["App Component<br/>QueryClientProvider<br/>RouterProvider"]
        Router["TanStack Router<br/>routeTree.gen<br/>queryClient context"]
    end
    
    subgraph "Layout System"
        MainLayout["MainLayout<br/>ThemeProvider<br/>SidebarProvider"]
        AppSidebar["AppSidebar<br/>Navigation components"]
        Toaster["Toaster<br/>sonner notifications"]
    end
    
    subgraph "Component Library"
        RadixUI["Radix UI Primitives<br/>Accessible components<br/>Unstyled base"]
        UIComponents["UI Components<br/>Button, Dialog, Input<br/>Tailwind styled"]
        CustomComponents["Custom Components<br/>Domain-specific UI<br/>Business logic"]
    end
    
    subgraph "Data Layer"
        ReactQuery["React Query<br/>Server state management<br/>Caching & sync"]
        OpenAPIClient["OpenAPI Client<br/>openapi-fetch<br/>Type-safe API calls"]
        MSW["MSW (Mock Service Worker)<br/>API mocking<br/>Testing & Storybook"]
    end
    
    subgraph "Development Tools"
        Vite["Vite<br/>Build tool<br/>Dev server"]
        Vitest["Vitest<br/>Unit testing<br/>Component testing"]
        Playwright["Playwright<br/>E2E testing<br/>Visual regression"]
    end
    
    App --> Router
    App --> MainLayout
    MainLayout --> AppSidebar
    MainLayout --> Toaster
    CustomComponents --> UIComponents
    UIComponents --> RadixUI
    CustomComponents --> ReactQuery
    ReactQuery --> OpenAPIClient
    MSW --> ReactQuery
    
    Vite --> App
    Vitest --> CustomComponents
    Playwright --> App
```
Sources: [ui-v2/package.json:1-163](), [ui-v2/src/routeTree.gen.ts:1-150]()

## Technology Stack

### Core Framework and Build Tools

| Technology | Version | Purpose |
|------------|---------|---------|
| React | 19.2.8 | UI framework [ui-v2/package.json:90]() |
| TypeScript | 6.0.3 | Type safety [ui-v2/package.json:150]() |
| Vite | 8.1.5 | Build tool and dev server [ui-v2/package.json:152]() |
| TanStack Router | 1.170.18 | Type-safe routing [ui-v2/package.json:65]() |
| TanStack React Query | 5.101.4 | Server state management [ui-v2/package.json:63]() |

Sources: [ui-v2/package.json:1-163]()

### UI Component System

The application uses a layered component architecture built on Radix UI primitives and Tailwind CSS.

```mermaid
graph TB
    subgraph "Component Hierarchy"
        Page["Page Components<br/>ArtifactsPage<br/>DeploymentsDataTable"]
        Domain["Domain Components<br/>ArtifactCard<br/>useDeleteDeploymentConfirmationDialog"]
        UI["UI Layer<br/>DataTable, SearchInput<br/>TagBadgeGroup"]
        Icons["Icon System<br/>lucide-react<br/>FlowIconText"]
    end
    
    Page --> Domain
    Domain --> UI
    UI --> Icons
    
    subgraph "Styling & Forms"
        Tailwind["Tailwind CSS 4.0.8"]
        ReactHookForm["react-hook-form 7.82.0"]
        Zod["zod 3.25.76"]
    end
    
    Domain --> ReactHookForm
    ReactHookForm --> Zod
```
Sources: [ui-v2/package.json:29-102](), [ui-v2/src/components/deployments/data-table/index.tsx:16-43](), [ui-v2/src/components/ui/data-table.tsx:1-30]()

### Data Fetching and API Integration

The application uses a type-safe API integration approach generated from the server's OpenAPI schema.

```mermaid
graph LR
    subgraph "API Generation"
        Schema["oss_schema.json<br/>Generated via Python script"]
        TypeGen["openapi-typescript<br/>src/api/prefect.ts"]
    end
    
    subgraph "Runtime Data"
        QueryService["getQueryService<br/>openapi-fetch client"]
        QueryFactory["queryKeyFactory<br/>Standardized cache keys"]
        Mutations["useMutation hooks<br/>e.g. useCreateDeployment"]
    end
    
    Schema --> TypeGen
    TypeGen --> QueryService
    QueryService --> QueryFactory
    QueryService --> Mutations
```
Sources: [ui-v2/package.json:23](), [ui-v2/src/api/deployments/index.ts:42-56](), [ui-v2/src/api/deployments/index.ts:212-230]()

## Application Structure

### Routing and Navigation

The UI uses file-based routing via TanStack Router. Routes are defined in `ui-v2/src/routes` and aggregated into a generated route tree.

- **Root Route**: `__root.tsx` defines the top-level layout and navigation.
- **Generated Tree**: `routeTree.gen.ts` maps paths like `/deployments`, `/runs`, and `/variables` to their respective components [ui-v2/src/routeTree.gen.ts:11-52]().
- **Dynamic Routing**: Parameters are handled via TanStack's typed path params, such as `$id` for deployment details [ui-v2/src/routeTree.gen.ts:35]().

Sources: [ui-v2/src/routeTree.gen.ts:1-53]()

### Feature Pages

For detailed documentation on specific pages and features, see the following child pages:
- [UI v2 Pages and Components](#2.2.1) — Detailed view of Dashboard, Runs, Deployments, Flows, Blocks, and Variables. Covers the `DataTable` patterns [ui-v2/src/components/ui/data-table.tsx:62-70]() and state badges.
- [UI v2 Automations](#2.2.2) — Documentation for the multi-step automation wizard and management interface.

## Testing Infrastructure

React UI v2 maintains a rigorous testing suite covering unit, component, and end-to-end scenarios.

### Unit and Component Testing (Vitest)
Unit tests use **Vitest** and **React Testing Library**. They utilize **Mock Service Worker (MSW)** to intercept API calls and return mock data.
- **Mocking**: MSW request handlers are centralized in `ui-v2/tests/utils/handlers.ts` to mock endpoints for artifacts, deployments, and flow runs [ui-v2/tests/utils/handlers.ts:7-275]().
- **Component Tests**: `data-table.test.tsx` verifies that the deployments table correctly renders names, statuses, and handles deletion actions [ui-v2/src/components/deployments/data-table/data-table.test.tsx:116-245]().

Sources: [ui-v2/package.json:13-16](), [ui-v2/tests/utils/handlers.ts:1-44](), [ui-v2/src/components/deployments/data-table/data-table.test.tsx:1-245]()

### End-to-End Testing (Playwright)
E2E tests verify complete user flows against a live or staged server.
- **Fixtures**: Custom Playwright fixtures provide an `apiClient` for setup/cleanup and utilities like `waitForServerHealth` [ui-v2/e2e/fixtures/index.ts:1-14]().
- **API Helpers**: Programmatic setup of test data (e.g., `createVariable`, `cleanupVariables`) ensures test isolation [ui-v2/e2e/fixtures/index.ts:17-86]().
- **Coverage**: Includes critical paths like variable creation with JSON values and tag management [ui-v2/e2e/variables/variables.spec.ts:70-212]().

Sources: [ui-v2/package.json:13-16](), [ui-v2/playwright.config.ts:1-50](), [ui-v2/e2e/fixtures/index.ts:1-14](), [ui-v2/e2e/variables/variables.spec.ts:70-212]()

---

# Page: UI v2 Pages and Components

# UI v2 Pages and Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ui-v2/public/marketing-banner-bg-dark.svg](ui-v2/public/marketing-banner-bg-dark.svg)
- [ui-v2/public/marketing-banner-bg-light.svg](ui-v2/public/marketing-banner-bg-light.svg)
- [ui-v2/src/api/admin/admin.test.ts](ui-v2/src/api/admin/admin.test.ts)
- [ui-v2/src/api/admin/admin.ts](ui-v2/src/api/admin/admin.ts)
- [ui-v2/src/api/admin/index.ts](ui-v2/src/api/admin/index.ts)
- [ui-v2/src/api/block-documents/block-documents.test.ts](ui-v2/src/api/block-documents/block-documents.test.ts)
- [ui-v2/src/api/block-documents/block-documents.ts](ui-v2/src/api/block-documents/block-documents.ts)
- [ui-v2/src/api/block-documents/index.ts](ui-v2/src/api/block-documents/index.ts)
- [ui-v2/src/api/flow-runs/constants.ts](ui-v2/src/api/flow-runs/constants.ts)
- [ui-v2/src/api/flow-runs/state-utilities.test.ts](ui-v2/src/api/flow-runs/state-utilities.test.ts)
- [ui-v2/src/api/flow-runs/state-utilities.ts](ui-v2/src/api/flow-runs/state-utilities.ts)
- [ui-v2/src/api/task-runs/index.ts](ui-v2/src/api/task-runs/index.ts)
- [ui-v2/src/api/task-runs/task-runs.test.ts](ui-v2/src/api/task-runs/task-runs.test.ts)
- [ui-v2/src/components/artifacts/artifact/detail-image.tsx](ui-v2/src/components/artifacts/artifact/detail-image.tsx)
- [ui-v2/src/components/artifacts/artifact/detail-markdown.test.tsx](ui-v2/src/components/artifacts/artifact/detail-markdown.test.tsx)
- [ui-v2/src/components/artifacts/artifact/detail-markdown.tsx](ui-v2/src/components/artifacts/artifact/detail-markdown.tsx)
- [ui-v2/src/components/artifacts/key/artifacts-key-header.tsx](ui-v2/src/components/artifacts/key/artifacts-key-header.tsx)
- [ui-v2/src/components/artifacts/key/timeline/timelineCard.tsx](ui-v2/src/components/artifacts/key/timeline/timelineCard.tsx)
- [ui-v2/src/components/artifacts/key/timeline/timelineContainer.tsx](ui-v2/src/components/artifacts/key/timeline/timelineContainer.tsx)
- [ui-v2/src/components/artifacts/key/timeline/timelineRow.tsx](ui-v2/src/components/artifacts/key/timeline/timelineRow.tsx)
- [ui-v2/src/components/automations/automations-create-header/index.ts](ui-v2/src/components/automations/automations-create-header/index.ts)
- [ui-v2/src/components/automations/automations-wizard/index.ts](ui-v2/src/components/automations/automations-wizard/index.ts)
- [ui-v2/src/components/automations/automations-wizard/trigger-step/state-multi-select.test.tsx](ui-v2/src/components/automations/automations-wizard/trigger-step/state-multi-select.test.tsx)
- [ui-v2/src/components/automations/automations-wizard/trigger-step/trigger-json-input.stories.tsx](ui-v2/src/components/automations/automations-wizard/trigger-step/trigger-json-input.stories.tsx)
- [ui-v2/src/components/automations/automations-wizard/trigger-step/trigger-json-input.test.tsx](ui-v2/src/components/automations/automations-wizard/trigger-step/trigger-json-input.test.tsx)
- [ui-v2/src/components/automations/automations-wizard/trigger-step/trigger-json-input.tsx](ui-v2/src/components/automations/automations-wizard/trigger-step/trigger-json-input.tsx)
- [ui-v2/src/components/automations/automations-wizard/trigger-step/trigger-step-utils.ts](ui-v2/src/components/automations/automations-wizard/trigger-step/trigger-step-utils.ts)
- [ui-v2/src/components/automations/trigger-details/trigger-details-work-queue-status.stories.tsx](ui-v2/src/components/automations/trigger-details/trigger-details-work-queue-status.stories.tsx)
- [ui-v2/src/components/automations/trigger-details/trigger-details-work-queue-status.test.tsx](ui-v2/src/components/automations/trigger-details/trigger-details-work-queue-status.test.tsx)
- [ui-v2/src/components/blocks/block-type-details.tsx](ui-v2/src/components/blocks/block-type-details.tsx)
- [ui-v2/src/components/blocks/block-type-page/block-type-page.tsx](ui-v2/src/components/blocks/block-type-page/block-type-page.tsx)
- [ui-v2/src/components/blocks/block-types-multi-select/block-types-multi-select.stories.tsx](ui-v2/src/components/blocks/block-types-multi-select/block-types-multi-select.stories.tsx)
- [ui-v2/src/components/blocks/block-types-multi-select/block-types-multi-select.tsx](ui-v2/src/components/blocks/block-types-multi-select/block-types-multi-select.tsx)
- [ui-v2/src/components/blocks/block-types-multi-select/index.ts](ui-v2/src/components/blocks/block-types-multi-select/index.ts)
- [ui-v2/src/components/blocks/blocks-catalog-page/block-type-card.tsx](ui-v2/src/components/blocks/blocks-catalog-page/block-type-card.tsx)
- [ui-v2/src/components/blocks/blocks-page.tsx](ui-v2/src/components/blocks/blocks-page.tsx)
- [ui-v2/src/components/blocks/default-result-storage-card.stories.tsx](ui-v2/src/components/blocks/default-result-storage-card.stories.tsx)
- [ui-v2/src/components/blocks/default-result-storage-card.test.tsx](ui-v2/src/components/blocks/default-result-storage-card.test.tsx)
- [ui-v2/src/components/blocks/default-result-storage-card.tsx](ui-v2/src/components/blocks/default-result-storage-card.tsx)
- [ui-v2/src/components/concurrency/task-run-concurrency-limits/task-run-concurrency-limit-active-task-runs/index.ts](ui-v2/src/components/concurrency/task-run-concurrency-limits/task-run-concurrency-limit-active-task-runs/index.ts)
- [ui-v2/src/components/concurrency/task-run-concurrency-limits/task-run-concurrency-limit-active-task-runs/task-run-concurrency-limit-active-task-runs.stories.tsx](ui-v2/src/components/concurrency/task-run-concurrency-limits/task-run-concurrency-limit-active-task-runs/task-run-concurrency-limit-active-task-runs.stories.tsx)
- [ui-v2/src/components/concurrency/task-run-concurrency-limits/task-run-concurrency-limit-active-task-runs/task-run-concurrency-limit-active-task-runs.test.tsx](ui-v2/src/components/concurrency/task-run-concurrency-limits/task-run-concurrency-limit-active-task-runs/task-run-concurrency-limit-active-task-runs.test.tsx)
- [ui-v2/src/components/concurrency/task-run-concurrency-limits/task-run-concurrency-limit-active-task-runs/task-run-concurrency-limit-active-task-runs.tsx](ui-v2/src/components/concurrency/task-run-concurrency-limits/task-run-concurrency-limit-active-task-runs/task-run-concurrency-limit-active-task-runs.tsx)
- [ui-v2/src/components/dashboard/flow-runs-accordion/flow-run-state-type-empty.tsx](ui-v2/src/components/dashboard/flow-runs-accordion/flow-run-state-type-empty.tsx)
- [ui-v2/src/components/dashboard/flow-runs-accordion/flow-runs-accordion-content.tsx](ui-v2/src/components/dashboard/flow-runs-accordion/flow-runs-accordion-content.tsx)
- [ui-v2/src/components/dashboard/flow-runs-accordion/flow-runs-accordion-header.tsx](ui-v2/src/components/dashboard/flow-runs-accordion/flow-runs-accordion-header.tsx)
- [ui-v2/src/components/dashboard/flow-runs-accordion/flow-runs-accordion.stories.tsx](ui-v2/src/components/dashboard/flow-runs-accordion/flow-runs-accordion.stories.tsx)
- [ui-v2/src/components/dashboard/flow-runs-accordion/flow-runs-accordion.test.tsx](ui-v2/src/components/dashboard/flow-runs-accordion/flow-runs-accordion.test.tsx)
- [ui-v2/src/components/dashboard/flow-runs-accordion/index.tsx](ui-v2/src/components/dashboard/flow-runs-accordion/index.tsx)
- [ui-v2/src/components/dashboard/flow-runs-card/flow-runs-state-tabs.stories.tsx](ui-v2/src/components/dashboard/flow-runs-card/flow-runs-state-tabs.stories.tsx)
- [ui-v2/src/components/dashboard/flow-runs-card/flow-runs-state-tabs.test.tsx](ui-v2/src/components/dashboard/flow-runs-card/flow-runs-state-tabs.test.tsx)
- [ui-v2/src/components/dashboard/flow-runs-card/flow-runs-state-tabs.tsx](ui-v2/src/components/dashboard/flow-runs-card/flow-runs-state-tabs.tsx)
- [ui-v2/src/components/dashboard/flow-runs-card/index.test.tsx](ui-v2/src/components/dashboard/flow-runs-card/index.test.tsx)
- [ui-v2/src/components/dashboard/flow-runs-card/index.tsx](ui-v2/src/components/dashboard/flow-runs-card/index.tsx)
- [ui-v2/src/components/dashboard/index.ts](ui-v2/src/components/dashboard/index.ts)
- [ui-v2/src/components/dashboard/marketing-banner/index.ts](ui-v2/src/components/dashboard/marketing-banner/index.ts)
- [ui-v2/src/components/dashboard/marketing-banner/marketing-banner.stories.tsx](ui-v2/src/components/dashboard/marketing-banner/marketing-banner.stories.tsx)
- [ui-v2/src/components/dashboard/marketing-banner/marketing-banner.test.tsx](ui-v2/src/components/dashboard/marketing-banner/marketing-banner.test.tsx)
- [ui-v2/src/components/dashboard/marketing-banner/marketing-banner.tsx](ui-v2/src/components/dashboard/marketing-banner/marketing-banner.tsx)
- [ui-v2/src/components/dashboard/task-runs-card/index.test.tsx](ui-v2/src/components/dashboard/task-runs-card/index.test.tsx)
- [ui-v2/src/components/dashboard/task-runs-card/index.tsx](ui-v2/src/components/dashboard/task-runs-card/index.tsx)
- [ui-v2/src/components/dashboard/task-runs-card/task-runs-stats.test.tsx](ui-v2/src/components/dashboard/task-runs-card/task-runs-stats.test.tsx)
- [ui-v2/src/components/dashboard/task-runs-card/task-runs-stats.tsx](ui-v2/src/components/dashboard/task-runs-card/task-runs-stats.tsx)
- [ui-v2/src/components/dashboard/task-runs-card/task-runs-trends.tsx](ui-v2/src/components/dashboard/task-runs-card/task-runs-trends.tsx)
- [ui-v2/src/components/deployments/create-flow-run-form/create-flow-run-form.tsx](ui-v2/src/components/deployments/create-flow-run-form/create-flow-run-form.tsx)
- [ui-v2/src/components/deployments/create-flow-run-form/use-create-flow-run-form.test.tsx](ui-v2/src/components/deployments/create-flow-run-form/use-create-flow-run-form.test.tsx)
- [ui-v2/src/components/deployments/create-flow-run-form/use-create-flow-run-form.tsx](ui-v2/src/components/deployments/create-flow-run-form/use-create-flow-run-form.tsx)
- [ui-v2/src/components/deployments/custom-run-page.tsx](ui-v2/src/components/deployments/custom-run-page.tsx)
- [ui-v2/src/components/deployments/deployment-description.stories.tsx](ui-v2/src/components/deployments/deployment-description.stories.tsx)
- [ui-v2/src/components/deployments/deployment-description.test.tsx](ui-v2/src/components/deployments/deployment-description.test.tsx)
- [ui-v2/src/components/deployments/deployment-description.tsx](ui-v2/src/components/deployments/deployment-description.tsx)
- [ui-v2/src/components/deployments/deployment-details-page.tsx](ui-v2/src/components/deployments/deployment-details-page.tsx)
- [ui-v2/src/components/deployments/deployment-details-runs-tab.tsx](ui-v2/src/components/deployments/deployment-details-runs-tab.tsx)
- [ui-v2/src/components/deployments/deployment-details-tabs.tsx](ui-v2/src/components/deployments/deployment-details-tabs.tsx)
- [ui-v2/src/components/deployments/deployment-details-upcoming-tab.tsx](ui-v2/src/components/deployments/deployment-details-upcoming-tab.tsx)
- [ui-v2/src/components/deployments/deployment-triggers.tsx](ui-v2/src/components/deployments/deployment-triggers.tsx)
- [ui-v2/src/components/flow-runs/activity-chart/activity-chart.test.tsx](ui-v2/src/components/flow-runs/activity-chart/activity-chart.test.tsx)
- [ui-v2/src/components/flow-runs/activity-chart/activity-chart.tsx](ui-v2/src/components/flow-runs/activity-chart/activity-chart.tsx)
- [ui-v2/src/components/flow-runs/activity-chart/flowRunCell.test.tsx](ui-v2/src/components/flow-runs/activity-chart/flowRunCell.test.tsx)
- [ui-v2/src/components/flow-runs/activity-chart/flowRunCell.tsx](ui-v2/src/components/flow-runs/activity-chart/flowRunCell.tsx)
- [ui-v2/src/components/flow-runs/activity-chart/popover.tsx](ui-v2/src/components/flow-runs/activity-chart/popover.tsx)
- [ui-v2/src/components/flow-runs/flow-run-details-page/flow-run-details-page.stories.tsx](ui-v2/src/components/flow-runs/flow-run-details-page/flow-run-details-page.stories.tsx)
- [ui-v2/src/components/flow-runs/flow-run-details-page/flow-run-details-page.test.tsx](ui-v2/src/components/flow-runs/flow-run-details-page/flow-run-details-page.test.tsx)
- [ui-v2/src/components/flow-runs/flow-run-details-page/flow-run-header.stories.tsx](ui-v2/src/components/flow-runs/flow-run-details-page/flow-run-header.stories.tsx)
- [ui-v2/src/components/flow-runs/flow-run-details-page/flow-run-header.test.tsx](ui-v2/src/components/flow-runs/flow-run-details-page/flow-run-header.test.tsx)
- [ui-v2/src/components/flow-runs/flow-run-details-page/flow-run-header.tsx](ui-v2/src/components/flow-runs/flow-run-details-page/flow-run-header.tsx)
- [ui-v2/src/components/flow-runs/flow-run-details-page/index.tsx](ui-v2/src/components/flow-runs/flow-run-details-page/index.tsx)
- [ui-v2/src/components/flow-runs/flow-run-graph/consts.test.ts](ui-v2/src/components/flow-runs/flow-run-graph/consts.test.ts)
- [ui-v2/src/components/flow-runs/flow-run-graph/consts.ts](ui-v2/src/components/flow-runs/flow-run-graph/consts.ts)
- [ui-v2/src/components/flow-runs/flow-run-graph/flow-run-graph-events-popover.stories.tsx](ui-v2/src/components/flow-runs/flow-run-graph/flow-run-graph-events-popover.stories.tsx)
- [ui-v2/src/components/flow-runs/flow-run-graph/flow-run-graph-events-popover.test.tsx](ui-v2/src/components/flow-runs/flow-run-graph/flow-run-graph-events-popover.test.tsx)
- [ui-v2/src/components/flow-runs/flow-run-graph/flow-run-graph-events-popover.tsx](ui-v2/src/components/flow-runs/flow-run-graph/flow-run-graph-events-popover.tsx)
- [ui-v2/src/components/flow-runs/flow-run-graph/flow-run-graph.tsx](ui-v2/src/components/flow-runs/flow-run-graph/flow-run-graph.tsx)
- [ui-v2/src/components/flow-runs/flow-run-not-found.tsx](ui-v2/src/components/flow-runs/flow-run-not-found.tsx)
- [ui-v2/src/components/flow-runs/flow-runs-list/flow-runs-filters/state-filter.test.tsx](ui-v2/src/components/flow-runs/flow-runs-list/flow-runs-filters/state-filter.test.tsx)
- [ui-v2/src/components/flow-runs/flow-runs-list/flow-runs-filters/state-filter.tsx](ui-v2/src/components/flow-runs/flow-runs-list/flow-runs-filters/state-filter.tsx)
- [ui-v2/src/components/flow-runs/flow-runs-list/flow-runs-filters/state-filters.constants.ts](ui-v2/src/components/flow-runs/flow-runs-list/flow-runs-filters/state-filters.constants.ts)
- [ui-v2/src/components/flow-runs/flow-runs-list/flow-runs-list.stories.tsx](ui-v2/src/components/flow-runs/flow-runs-list/flow-runs-list.stories.tsx)
- [ui-v2/src/components/flow-runs/flow-runs-list/flow-runs-list.tsx](ui-v2/src/components/flow-runs/flow-runs-list/flow-runs-list.tsx)
- [ui-v2/src/components/flow-runs/flow-runs-list/flow-runs-pagination.tsx](ui-v2/src/components/flow-runs/flow-runs-list/flow-runs-pagination.tsx)
- [ui-v2/src/components/flow-runs/flow-runs-list/index.ts](ui-v2/src/components/flow-runs/flow-runs-list/index.ts)
- [ui-v2/src/components/flows/detail/deployment-columns.tsx](ui-v2/src/components/flows/detail/deployment-columns.tsx)
- [ui-v2/src/components/flows/detail/flow-deployments-tab.tsx](ui-v2/src/components/flows/detail/flow-deployments-tab.tsx)
- [ui-v2/src/components/flows/detail/index.tsx](ui-v2/src/components/flows/detail/index.tsx)
- [ui-v2/src/components/flows/detail/mini-deployment-activity.tsx](ui-v2/src/components/flows/detail/mini-deployment-activity.tsx)
- [ui-v2/src/components/flows/detail/runs-columns.tsx](ui-v2/src/components/flows/detail/runs-columns.tsx)
- [ui-v2/src/components/flows/flow-link.tsx](ui-v2/src/components/flows/flow-link.tsx)
- [ui-v2/src/components/runs/runs-page.stories.tsx](ui-v2/src/components/runs/runs-page.stories.tsx)
- [ui-v2/src/components/runs/runs-page.test.tsx](ui-v2/src/components/runs/runs-page.test.tsx)
- [ui-v2/src/components/runs/runs-page.tsx](ui-v2/src/components/runs/runs-page.tsx)
- [ui-v2/src/components/runs/save-filter-dialog.test.tsx](ui-v2/src/components/runs/save-filter-dialog.test.tsx)
- [ui-v2/src/components/runs/save-filter-dialog.tsx](ui-v2/src/components/runs/save-filter-dialog.tsx)
- [ui-v2/src/components/runs/use-runs-saved-filters.ts](ui-v2/src/components/runs/use-runs-saved-filters.ts)
- [ui-v2/src/components/task-runs/task-run-details-page/index.tsx](ui-v2/src/components/task-runs/task-run-details-page/index.tsx)
- [ui-v2/src/components/task-runs/task-run-details-page/task-run-details-page.test.tsx](ui-v2/src/components/task-runs/task-run-details-page/task-run-details-page.test.tsx)
- [ui-v2/src/components/task-runs/task-run-state-filter.test.tsx](ui-v2/src/components/task-runs/task-run-state-filter.test.tsx)
- [ui-v2/src/components/task-runs/task-runs-list/task-runs-pagination.tsx](ui-v2/src/components/task-runs/task-runs-list/task-runs-pagination.tsx)
- [ui-v2/src/components/ui-version-switch/actions.test.ts](ui-v2/src/components/ui-version-switch/actions.test.ts)
- [ui-v2/src/components/ui/badge/styles.ts](ui-v2/src/components/ui/badge/styles.ts)
- [ui-v2/src/components/ui/chart.tsx](ui-v2/src/components/ui/chart.tsx)
- [ui-v2/src/components/ui/error-boundary.tsx](ui-v2/src/components/ui/error-boundary.tsx)
- [ui-v2/src/components/ui/flow-run-activity-bar-graph/context.tsx](ui-v2/src/components/ui/flow-run-activity-bar-graph/context.tsx)
- [ui-v2/src/components/ui/flow-run-activity-bar-graph/flow-run-activity-bar-graph.stories.tsx](ui-v2/src/components/ui/flow-run-activity-bar-graph/flow-run-activity-bar-graph.stories.tsx)
- [ui-v2/src/components/ui/flow-run-activity-bar-graph/flow-run-activity-bar-graph.test.tsx](ui-v2/src/components/ui/flow-run-activity-bar-graph/flow-run-activity-bar-graph.test.tsx)
- [ui-v2/src/components/ui/flow-run-activity-bar-graph/index.tsx](ui-v2/src/components/ui/flow-run-activity-bar-graph/index.tsx)
- [ui-v2/src/components/ui/flow-run-activity-bar-graph/utils.test.ts](ui-v2/src/components/ui/flow-run-activity-bar-graph/utils.test.ts)
- [ui-v2/src/components/ui/icons/constants.ts](ui-v2/src/components/ui/icons/constants.ts)
- [ui-v2/src/components/ui/state-badge/index.tsx](ui-v2/src/components/ui/state-badge/index.tsx)
- [ui-v2/src/components/ui/state-badge/state-badge.stories.tsx](ui-v2/src/components/ui/state-badge/state-badge.stories.tsx)
- [ui-v2/src/components/ui/state-badge/state-badge.test.tsx](ui-v2/src/components/ui/state-badge/state-badge.test.tsx)
- [ui-v2/src/components/ui/status-badge/index.tsx](ui-v2/src/components/ui/status-badge/index.tsx)
- [ui-v2/src/components/ui/status-badge/status-badge.test.tsx](ui-v2/src/components/ui/status-badge/status-badge.test.tsx)
- [ui-v2/src/components/ui/tab-error-state.stories.tsx](ui-v2/src/components/ui/tab-error-state.stories.tsx)
- [ui-v2/src/components/ui/tab-error-state.test.tsx](ui-v2/src/components/ui/tab-error-state.test.tsx)
- [ui-v2/src/components/ui/tab-error-state.tsx](ui-v2/src/components/ui/tab-error-state.tsx)
- [ui-v2/src/components/work-pools/work-pool-flow-runs-tab/work-pool-flow-runs-tab.test.tsx](ui-v2/src/components/work-pools/work-pool-flow-runs-tab/work-pool-flow-runs-tab.test.tsx)
- [ui-v2/src/components/work-pools/work-pool-flow-runs-tab/work-pool-flow-runs-tab.tsx](ui-v2/src/components/work-pools/work-pool-flow-runs-tab/work-pool-flow-runs-tab.tsx)
- [ui-v2/src/components/work-pools/work-pool-menu/hooks/use-work-pool-menu.test.ts](ui-v2/src/components/work-pools/work-pool-menu/hooks/use-work-pool-menu.test.ts)
- [ui-v2/src/components/work-pools/work-pool-menu/hooks/use-work-pool-menu.ts](ui-v2/src/components/work-pools/work-pool-menu/hooks/use-work-pool-menu.ts)
- [ui-v2/src/hooks/use-page-title.test.ts](ui-v2/src/hooks/use-page-title.test.ts)
- [ui-v2/src/hooks/use-page-title.ts](ui-v2/src/hooks/use-page-title.ts)
- [ui-v2/src/hooks/use-runs-filters.ts](ui-v2/src/hooks/use-runs-filters.ts)
- [ui-v2/src/mocks/create-fake-flow-run.ts](ui-v2/src/mocks/create-fake-flow-run.ts)
- [ui-v2/src/mocks/create-fake-state.ts](ui-v2/src/mocks/create-fake-state.ts)
- [ui-v2/src/mocks/create-fake-task-run.ts](ui-v2/src/mocks/create-fake-task-run.ts)
- [ui-v2/src/mocks/mock-json-input.tsx](ui-v2/src/mocks/mock-json-input.tsx)
- [ui-v2/src/mocks/mock-use-debounce.ts](ui-v2/src/mocks/mock-use-debounce.ts)
- [ui-v2/src/routes/automations/create.tsx](ui-v2/src/routes/automations/create.tsx)
- [ui-v2/src/routes/blocks/index.tsx](ui-v2/src/routes/blocks/index.tsx)
- [ui-v2/src/routes/dashboard.tsx](ui-v2/src/routes/dashboard.tsx)
- [ui-v2/src/routes/deployments/deployment.$id.tsx](ui-v2/src/routes/deployments/deployment.$id.tsx)
- [ui-v2/src/routes/deployments/deployment_.$id.run.tsx](ui-v2/src/routes/deployments/deployment_.$id.run.tsx)
- [ui-v2/src/routes/flows/flow.$id.tsx](ui-v2/src/routes/flows/flow.$id.tsx)
- [ui-v2/src/routes/runs/flow-run.$id.tsx](ui-v2/src/routes/runs/flow-run.$id.tsx)
- [ui-v2/src/routes/runs/index.tsx](ui-v2/src/routes/runs/index.tsx)
- [ui-v2/src/routes/runs/task-run.$id.tsx](ui-v2/src/routes/runs/task-run.$id.tsx)
- [ui-v2/src/routes/work-pools/-use-redirect-details-tab-on-desktop.ts](ui-v2/src/routes/work-pools/-use-redirect-details-tab-on-desktop.ts)
- [ui-v2/src/routes/work-pools/work-pool.$workPoolName.tsx](ui-v2/src/routes/work-pools/work-pool.$workPoolName.tsx)
- [ui-v2/src/utils/state-colors.test.ts](ui-v2/src/utils/state-colors.test.ts)
- [ui-v2/src/utils/state-colors.ts](ui-v2/src/utils/state-colors.ts)
- [ui-v2/tests/utils/index.ts](ui-v2/tests/utils/index.ts)

</details>



The Prefect UI v2 is a React-based application designed to provide a comprehensive interface for managing and monitoring workflow orchestration. It utilizes a modern stack including **TanStack Query** for state management and **TanStack Table** for data presentation. This page details the implementation of major page components, their hierarchy, and the standardized patterns used for data fetching and status visualization.

## Component Hierarchy and Data Flow

The UI v2 architecture follows a pattern where route-level components (defined in `ui-v2/src/routes/`) handle search parameter validation and data fetching orchestration, passing state down to specialized page components (defined in `ui-v2/src/components/`).

### Route to Page Mapping
| Route | Page Component | Primary API Services |
| :--- | :--- | :--- |
| `/dashboard` | `Dashboard` (impl. in `dashboard.tsx`) | `flow-runs`, `task-runs`, `work-pools` |
| `/runs` | `RunsPage` | `flow-runs`, `task-runs` |
| `/flows/flow/$id` | `FlowDetail` | `flows`, `flow-runs`, `deployments` |
| `/deployments/deployment/$id` | `DeploymentDetailsPage` | `deployments` |
| `/blocks` | `BlocksPage` | `block-documents` |

### System Entity to Code Mapping
The following diagram illustrates how natural language concepts in the Prefect UI map to specific React components and API query factories.

**UI Component Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Dashboard"]
        B["Flow Run Details"]
        C["Global Runs List"]
    end

    subgraph "Code Entity Space"
        direction LR
        R1["route: /dashboard"] --> P1["Dashboard (dashboard.tsx)"]
        R2["route: /runs/flow-run/$id"] --> P2["FlowRunDetailsPage (index.tsx)"]
        R3["route: /runs"] --> P3["RunsPage (runs-page.tsx)"]
        
        P1 --> Q1["buildFilterFlowRunsQuery"]
        P2 --> Q2["buildGetFlowRunDetailsQuery"]
        P3 --> Q3["buildPaginateFlowRunsQuery"]
        
        Q1 -.-> S1["POST /flow_runs/filter"]
        Q2 -.-> S2["GET /flow_runs/{id}"]
        Q3 -.-> S3["POST /flow_runs/paginate"]
    end
```
Sources: [ui-v2/src/routes/dashboard.tsx:1-33](), [ui-v2/src/components/flow-runs/flow-run-details-page/index.tsx:6-15](), [ui-v2/src/routes/runs/index.tsx:12-35]().

---

## Dashboard

The Dashboard provides a high-level overview of the system state. It uses a `LayoutWell` structure to organize various cards.

### Flow Runs Card
The `FlowRunsCard` is a complex component that visualizes run history and provides state-based filtering.
- **Activity Visualization**: Uses `FlowRunActivityBarChart` which implements a `scaleSymlog` from D3 to handle wide ranges of run durations [ui-v2/src/components/ui/flow-run-activity-bar-graph/index.tsx:225-231]().
- **State Tabs**: Aggregates counts into logical groups (e.g., "FAILED" and "CRASHED" are grouped together) using `buildCountFlowRunsQuery` [ui-v2/src/components/dashboard/flow-runs-card/index.tsx:140-153]().
- **Dynamic Sizing**: Uses a `ResizeObserver` within `chartRef` to determine the number of bars to display based on available container width [ui-v2/src/components/dashboard/flow-runs-card/index.tsx:70-82]().

Sources: [ui-v2/src/routes/dashboard.tsx:121-153](), [ui-v2/src/components/dashboard/flow-runs-card/index.tsx:51-82](), [ui-v2/src/components/ui/flow-run-activity-bar-graph/index.tsx:192-231]().

---

## Runs (Flow and Task Runs)

The Runs infrastructure supports both global listing and deep-dive detail views.

### Global Runs List (`RunsPage`)
The `RunsPage` manages two primary tabs: `flow-runs` and `task-runs` [ui-v2/src/routes/runs/index.tsx:50-51]().
- **Filtering**: Implements complex Zod-validated search parameters including `range`, `state`, `flows`, and `tags` [ui-v2/src/routes/runs/index.tsx:50-74]().
- **Pagination**: Uses `buildPaginateFlowRunsQuery` which interacts with the `/flow_runs/paginate` endpoint [ui-v2/src/routes/runs/index.tsx:203-206]().
- **Selection**: Manages row selection state via `useFlowRunsSelectedRows` and `useTaskRunsSelectedRows` [ui-v2/src/components/runs/runs-page.tsx:181-190]().

### Flow Run Details
The `FlowRunDetailsPage` is a tabbed interface providing deep visibility into a specific execution.
- **Polling**: Automatically sets a `refetchInterval` of 5 seconds if the run is in a `RUNNING` or `PENDING` state [ui-v2/src/components/flow-runs/flow-run-details-page/index.tsx:65-71]().
- **Favicon State**: Updates the browser favicon based on the flow run's current `state_type` using `useStateFavicon` [ui-v2/src/components/flow-runs/flow-run-details-page/index.tsx:63]().
- **Components**:
    - `FlowRunGraph`: Visualizes the execution DAG [ui-v2/src/components/flow-runs/flow-run-details-page/index.tsx:120-125]().
    - `FlowRunLogs`: Streams logs via `logsQueryKeyFactory` [ui-v2/src/components/flow-runs/flow-run-details-page/index.tsx:149]().
    - `FlowRunArtifacts`: Displays generated data artifacts [ui-v2/src/components/flow-runs/flow-run-details-page/index.tsx:206]().

Sources: [ui-v2/src/components/flow-runs/flow-run-details-page/index.tsx:31-71](), [ui-v2/src/routes/runs/index.tsx:136-202](), [ui-v2/src/components/runs/runs-page.tsx:120-190]().

---

## Deployments and Flows

The UI provides dedicated detail views for orchestrating flows and deployments.

### Deployment Details
The `DeploymentDetailsPage` uses a `LayoutWellSidebar` to display schedules and triggers [ui-v2/src/components/deployments/deployment-details-page.tsx:57-68]().
- **Schedules**: Managed via `DeploymentSchedules` and configured through `DeploymentScheduleDialog` [ui-v2/src/components/deployments/deployment-details-page.tsx:59-63]().
- **Execution**: Provides a `RunFlowButton` to trigger manual runs [ui-v2/src/components/deployments/deployment-details-page.tsx:79]().

### Flow Details
The `FlowDetail` component aggregates information across three tabs: `runs`, `deployments`, and `details` [ui-v2/src/components/flows/detail/index.tsx:127-129]().
- **Stats Summary**: `FlowStatsSummary` provides high-level metrics for the specific flow [ui-v2/src/components/flows/detail/index.tsx:113]().

Sources: [ui-v2/src/components/deployments/deployment-details-page.tsx:22-109](), [ui-v2/src/components/flows/detail/index.tsx:26-188]().

---

## Data Table Patterns

The UI uses a standardized `DataTable` component built on TanStack Table. This pattern is prominent in Variables, Blocks, and Flow listings.

### Implementation Pattern
1. **Column Definition**: Defined using `createColumnHelper` or standard arrays to ensure type safety with API schemas.
2. **State Management**: Uses hooks like `useReactTable` to manage sorting, pagination, and selection state.
3. **Variable Table**: Implements specialized cells for `Variable` values, including copy-to-clipboard functionality [ui-v2/src/components/variables/data-table/cells.tsx:10-30]().

**Entity Interaction Diagram**
```mermaid
sequenceDiagram
    participant UI as DataTable (React)
    participant TS as TanStack Table State
    participant API as Prefect API (/filter)
    
    UI->>TS: onPaginationChange(page: 2)
    TS-->>UI: New State
    UI->>API: POST /deployments/filter { offset: 10, limit: 10 }
    API-->>UI: DeploymentResponse[]
    UI->>UI: Render rows with StateBadge/StatusBadge
```
Sources: [ui-v2/src/components/variables/data-table/data-table.tsx:20-50](), [ui-v2/src/components/variables/data-table/cells.tsx:10-40]().

---

## State and Status System

The UI distinguishes between **State** (for runs) and **Status** (for infrastructure/deployments).

### State Badges
Used for Flow and Task Runs. The `StateBadge` component maps `StateType` (e.g., `COMPLETED`, `FAILED`, `RUNNING`) to specific visual styles using Tailwind classes [ui-v2/src/components/ui/flow-run-activity-bar-graph/index.tsx:35-53]().
- **Pending Logic**: `isPendingLikeState` is used to determine if a run is currently active or awaiting execution [ui-v2/src/components/flow-runs/flow-run-details-page/index.tsx:9-11]().

### Status Mapping
The UI uses a consistent icon set from `lucide-react` to represent different entity states [ui-v2/src/components/ui/icons/constants.ts:59-115]().

| Entity | Badge/Icon Component | Underlying Field |
| :--- | :--- | :--- |
| Flow Run | `StateBadge` | `state_type` |
| Task Run | `StateBadge` | `state_type` |
| Deployment | `StatusBadge` | `status` |
| Variable | `Variable` icon | Name/Value |

Sources: [ui-v2/src/components/ui/flow-run-activity-bar-graph/index.tsx:35-53](), [ui-v2/src/components/ui/icons/constants.ts:59-115](), [ui-v2/src/components/flow-runs/flow-run-details-page/index.tsx:9-11]().

---

# Page: UI v2 Automations

# UI v2 Automations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/events-coverage](scripts/events-coverage)
- [src/prefect/automations.py](src/prefect/automations.py)
- [src/prefect/client/orchestration/_automations/__init__.py](src/prefect/client/orchestration/_automations/__init__.py)
- [src/prefect/client/orchestration/_automations/client.py](src/prefect/client/orchestration/_automations/client.py)
- [src/prefect/events/__init__.py](src/prefect/events/__init__.py)
- [src/prefect/events/actions.py](src/prefect/events/actions.py)
- [src/prefect/events/filters.py](src/prefect/events/filters.py)
- [src/prefect/events/schemas/automations.py](src/prefect/events/schemas/automations.py)
- [src/prefect/events/schemas/deployment_triggers.py](src/prefect/events/schemas/deployment_triggers.py)
- [tests/events/client/test_automations_server_compatibility.py](tests/events/client/test_automations_server_compatibility.py)
- [tests/events/client/test_deployment_trigger_schema.py](tests/events/client/test_deployment_trigger_schema.py)
- [tests/events/server/actions/test_deleting_flow_run.py](tests/events/server/actions/test_deleting_flow_run.py)
- [tests/test_automations.py](tests/test_automations.py)
- [ui-v2/src/components/automations/action-details/action-details.stories.tsx](ui-v2/src/components/automations/action-details/action-details.stories.tsx)
- [ui-v2/src/components/automations/action-details/action-details.tsx](ui-v2/src/components/automations/action-details/action-details.tsx)
- [ui-v2/src/components/automations/automations-wizard/automation-schema.test.ts](ui-v2/src/components/automations/automations-wizard/automation-schema.test.ts)
- [ui-v2/src/components/automations/automations-wizard/automation-schema.ts](ui-v2/src/components/automations/automations-wizard/automation-schema.ts)
- [ui-v2/src/components/automations/automations-wizard/trigger-step/custom-trigger-fields.tsx](ui-v2/src/components/automations/automations-wizard/trigger-step/custom-trigger-fields.tsx)
- [ui-v2/src/components/automations/automations-wizard/trigger-step/flow-run-state-trigger-fields.stories.tsx](ui-v2/src/components/automations/automations-wizard/trigger-step/flow-run-state-trigger-fields.stories.tsx)
- [ui-v2/src/components/automations/automations-wizard/trigger-step/flow-run-state-trigger-fields.test.tsx](ui-v2/src/components/automations/automations-wizard/trigger-step/flow-run-state-trigger-fields.test.tsx)
- [ui-v2/src/components/automations/automations-wizard/trigger-step/flow-run-state-trigger-fields.tsx](ui-v2/src/components/automations/automations-wizard/trigger-step/flow-run-state-trigger-fields.tsx)
- [ui-v2/src/components/automations/automations-wizard/trigger-step/trigger-step.test.tsx](ui-v2/src/components/automations/automations-wizard/trigger-step/trigger-step.test.tsx)
- [ui-v2/src/components/automations/automations-wizard/use-edit-automation.test.ts](ui-v2/src/components/automations/automations-wizard/use-edit-automation.test.ts)
- [ui-v2/src/components/automations/automations-wizard/use-edit-automation.ts](ui-v2/src/components/automations/automations-wizard/use-edit-automation.ts)
- [ui-v2/src/components/automations/trigger-details/trigger-details-flow-run-state.stories.tsx](ui-v2/src/components/automations/trigger-details/trigger-details-flow-run-state.stories.tsx)
- [ui-v2/src/components/automations/trigger-details/trigger-details-flow-run-state.test.tsx](ui-v2/src/components/automations/trigger-details/trigger-details-flow-run-state.test.tsx)
- [ui-v2/src/components/automations/trigger-details/trigger-details-flow-run-state.tsx](ui-v2/src/components/automations/trigger-details/trigger-details-flow-run-state.tsx)
- [ui-v2/src/components/deployments/deployment-schedules/deployment-schedule-dialog/cron-schedule-form.test.tsx](ui-v2/src/components/deployments/deployment-schedules/deployment-schedule-dialog/cron-schedule-form.test.tsx)
- [ui-v2/src/components/deployments/deployment-schedules/deployment-schedule-dialog/cron-schedule-form.tsx](ui-v2/src/components/deployments/deployment-schedules/deployment-schedule-dialog/cron-schedule-form.tsx)
- [ui-v2/src/components/deployments/deployment-schedules/deployment-schedule-dialog/index.ts](ui-v2/src/components/deployments/deployment-schedules/deployment-schedule-dialog/index.ts)
- [ui-v2/src/components/deployments/deployment-schedules/deployment-schedule-dialog/interval-schedule-form.test.tsx](ui-v2/src/components/deployments/deployment-schedules/deployment-schedule-dialog/interval-schedule-form.test.tsx)
- [ui-v2/src/components/deployments/deployment-schedules/deployment-schedule-dialog/interval-schedule-form.tsx](ui-v2/src/components/deployments/deployment-schedules/deployment-schedule-dialog/interval-schedule-form.tsx)
- [ui-v2/src/components/deployments/deployment-schedules/deployment-schedule-dialog/rrule-schedule-form.tsx](ui-v2/src/components/deployments/deployment-schedules/deployment-schedule-dialog/rrule-schedule-form.tsx)
- [ui-v2/src/components/deployments/deployment-schedules/deployment-schedule-item.test.tsx](ui-v2/src/components/deployments/deployment-schedules/deployment-schedule-item.test.tsx)
- [ui-v2/src/components/deployments/deployment-schedules/deployment-schedule-item.tsx](ui-v2/src/components/deployments/deployment-schedules/deployment-schedule-item.tsx)
- [ui-v2/src/components/deployments/deployment-schedules/get-schedule-title.test.ts](ui-v2/src/components/deployments/deployment-schedules/get-schedule-title.test.ts)
- [ui-v2/src/components/deployments/deployment-schedules/get-schedule-title.ts](ui-v2/src/components/deployments/deployment-schedules/get-schedule-title.ts)
- [ui-v2/src/components/ui/cron-input/cron-input.test.tsx](ui-v2/src/components/ui/cron-input/cron-input.test.tsx)
- [ui-v2/src/components/ui/cron-input/cron-input.tsx](ui-v2/src/components/ui/cron-input/cron-input.tsx)
- [ui-v2/src/components/ui/cron-input/index.ts](ui-v2/src/components/ui/cron-input/index.ts)
- [ui-v2/src/components/ui/cron-input/utils.ts](ui-v2/src/components/ui/cron-input/utils.ts)
- [ui-v2/src/components/ui/schedule-badge/index.tsx](ui-v2/src/components/ui/schedule-badge/index.tsx)
- [ui-v2/src/components/ui/schedule-badge/schedule-badge.test.tsx](ui-v2/src/components/ui/schedule-badge/schedule-badge.test.tsx)
- [ui-v2/src/components/ui/timezone-select/timezone-select.test.tsx](ui-v2/src/components/ui/timezone-select/timezone-select.test.tsx)
- [ui-v2/src/components/ui/timezone-select/timezone-select.tsx](ui-v2/src/components/ui/timezone-select/timezone-select.tsx)

</details>



The Automations feature in UI v2 provides a graphical interface for creating and managing automated responses to system events and state changes. It utilizes a multi-step wizard pattern to guide users through configuring triggers, defining actions, and specifying automation metadata.

## Automation Wizard

The `AutomationWizard` is the central component for creating and editing automations. It uses a multi-step form architecture managed by `react-hook-form` and a schema-driven approach to validation and data transformation.

### Data Flow and Transformation

The wizard operates on a unified form schema defined in `automation-schema.ts`. Because the API structure for automations differs from the flat structure required by UI form fields, the system uses transformation utilities to map between the two. Specifically, the UI uses the constant `UNASSIGNED` to represent resource IDs that should be treated as `null` (inferred) by the backend [ui-v2/src/components/automations/automations-wizard/automation-schema.ts:2,37,43]().

| Direction | Function | Purpose |
| :--- | :--- | :--- |
| **API → Form** | `transformAutomationToFormValues` | Converts an `Automation` object into `AutomationWizardFormInput`. Handles converting `null` resource IDs to the `UNASSIGNED` constant [ui-v2/src/components/automations/automations-wizard/use-edit-automation.ts:241-251](). |
| **Form → API** | `transformFormValuesToApi` | Converts validated `AutomationWizardSchema` output into an `AutomationUpdate` payload. Removes UI-only fields and ensures proper typing for the backend [ui-v2/src/components/automations/automations-wizard/use-edit-automation.ts:258-267](). |

### Wizard Steps

The wizard consists of three distinct steps:

1.  **Trigger Step**: Defines the conditions under which the automation runs.
2.  **Actions Step**: Defines one or more actions to execute when the trigger fires.
3.  **Details Step**: Configures the name and description of the automation.

### Natural Language to Code Entity Mapping: Wizard Flow

The following diagram maps the logical steps of the automation creation process to the React components and hooks that implement them.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Define 'When' (Trigger)"]
        B["Define 'Do' (Actions)"]
        C["Define 'Who' (Metadata)"]
    end

    subgraph "Code Entity Space"
        A --> T_STEP["TriggerStep"]
        B --> A_STEP["ActionsStep"]
        C --> D_STEP["DetailsStep"]
        
        T_STEP --> WIZARD["AutomationWizard (automation-wizard.tsx)"]
        A_STEP --> WIZARD
        D_STEP --> WIZARD
        
        WIZARD --> SCHEMA["AutomationWizardSchema (automation-schema.ts)"]
        WIZARD --> FORM["useForm (react-hook-form)"]
WIZARD --> EDIT_HOOK["useEditAutomation (use-edit-automation.ts)"]
    end
```
**Sources:** [ui-v2/src/components/automations/automations-wizard/automation-schema.ts:224-235](), [ui-v2/src/components/automations/automations-wizard/use-edit-automation.ts:97-102]()

---

## Trigger Configuration

The trigger configuration allows users to select from pre-defined templates or create a custom event trigger.

### Trigger Templates
The UI provides specialized fields for common orchestration events, identified by `TriggerTemplateSchema` [ui-v2/src/components/automations/automations-wizard/automation-schema.ts:116-122]():
*   **Deployment Status**: Configures triggers based on deployment availability.
*   **Flow Run State**: Triggers based on state transitions (e.g., "Failed", "Crashed").
*   **Work Pool/Queue Status**: Monitors the health of infrastructure components.

### Custom Triggers
The `CustomTriggerFields` component enables fine-grained control over `EventTrigger` schemas [ui-v2/src/components/automations/automations-wizard/trigger-step/custom-trigger-fields.tsx:45]():
*   **Posture**: `Reactive` (respond to presence of events) or `Proactive` (respond to absence of events) [src/prefect/events/schemas/automations.py:40-43,183-190]().
*   **Event Matching**: Selecting specific event names in the `expect` field [ui-v2/src/components/automations/automations-wizard/trigger-step/custom-trigger-fields.tsx:55-78]().
*   **Resource Filtering**: Filtering by specific resource IDs in the `match` field using `EventResourceCombobox` [ui-v2/src/components/automations/automations-wizard/trigger-step/custom-trigger-fields.tsx:80-107]().
*   **Thresholds and Duration**: Configuring `threshold` (event count) and `within` (time period) [ui-v2/src/components/automations/automations-wizard/trigger-step/custom-trigger-fields.tsx:109-144](). Proactive triggers require a minimum `within` period of 10 seconds [src/prefect/events/schemas/automations.py:211-215]().

**Sources:** [src/prefect/events/schemas/automations.py:146-208](), [ui-v2/src/components/automations/automations-wizard/trigger-step/custom-trigger-fields.tsx:45-211]()

---

## Action Configuration

Actions represent the "Do" part of an automation. The UI supports a variety of actions, defined in the backend by the `Action` base class [src/prefect/events/actions.py:14-17]().

### Action Types and Resolution
Each action is identified by a `type` string. The `ActionDetails` component uses `ACTION_TYPE_TO_STRING` to provide human-readable labels [ui-v2/src/components/automations/action-details/action-details.tsx:22-41]().

| Action Type | Code Entity | Description |
| :--- | :--- | :--- |
| `run-deployment` | `RunDeployment` | Runs a specific or inferred deployment with parameters [src/prefect/events/actions.py:60-85](). |
| `change-flow-run-state` | `ChangeFlowRunState` | Transitions a flow run to a new `StateType` [src/prefect/events/actions.py:100-121](). |
| `send-notification` | `SendNotification` | Sends a message via a notification block [src/prefect/events/actions.py:160-169](). |
| `call-webhook` | `CallWebhook` | Triggers an external HTTP endpoint [src/prefect/events/actions.py:147-158](). |
| `pause-work-pool` | `PauseWorkPool` | Pauses a specific or inferred work pool [src/prefect/events/actions.py:191-195](). |

### Natural Language to Code Entity Mapping: Action Logic

The following diagram illustrates how an automation action is represented in the system, bridging the gap between the UI components and the Pydantic schemas.

```mermaid
graph LR
    subgraph "Input Action"
        ACT["AutomationAction (action-details.tsx)"]
    end

    subgraph "UI Component Space"
        ACT --> DETAILS["ActionDetailsType"]
        DETAILS --> |"selected"| RES["DeploymentActionDetails"]
        DETAILS --> |"inferred"| INF["InferredAction"]
        DETAILS --> |"notifications"| NOTIF["BlockDocumentActionDetails"]
    end

    subgraph "Backend Schema Space"
        ACT --> PY_ACT["Action (actions.py)"]
        PY_ACT --> RUN["RunDeployment"]
        PY_ACT --> STATE["ChangeFlowRunState"]
        PY_ACT --> NOTI_S["SendNotification"]
    end
```
**Sources:** [src/prefect/events/actions.py:14-202](), [ui-v2/src/components/automations/action-details/action-details.tsx:83-186]()

---

## Editing and Deletion

### Edit Mode
Editing an automation involves a round-trip where the current state is fetched and transformed back into form values. The `useEditAutomation` hook manages this lifecycle:
*   **Fetching**: Retrieves the automation by ID [ui-v2/src/components/automations/automations-wizard/use-edit-automation.ts:92-99]().
*   **Transformation**: The `transformActionToFormValue` function strips the `source` field (re-inferred by Zod during submission) and converts `null` IDs to `UNASSIGNED` [ui-v2/src/components/automations/automations-wizard/use-edit-automation.ts:108-188]().
*   **Updating**: Sends a `PUT` request to the server using the `useReplaceAutomation` mutation [ui-v2/src/components/automations/automations-wizard/use-edit-automation.ts:6-7]().

### Deployment-Linked Automations
The system supports `DeploymentTriggerTypes` which allow triggers to be defined directly within deployment YAML. These are translated into standard automations via the `as_automation()` method on the `Trigger` class [src/prefect/events/schemas/automations.py:81-101](). The `owner_resource` for these automations is typically prefixed with `prefect.deployment.` [src/prefect/events/schemas/automations.py:66-67]().

**Sources:** [src/prefect/events/schemas/automations.py:81-101](), [src/prefect/events/schemas/deployment_triggers.py:1-37](), [ui-v2/src/components/automations/automations-wizard/use-edit-automation.ts:241-267]()

---

# Page: Core Execution Engine

# Core Execution Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/prefect/cli/config.py](src/prefect/cli/config.py)
- [src/prefect/cli/profile.py](src/prefect/cli/profile.py)
- [src/prefect/context.py](src/prefect/context.py)
- [src/prefect/deployments/deployments.py](src/prefect/deployments/deployments.py)
- [src/prefect/deployments/runner.py](src/prefect/deployments/runner.py)
- [src/prefect/engine.py](src/prefect/engine.py)
- [src/prefect/flow_engine.py](src/prefect/flow_engine.py)
- [src/prefect/flows.py](src/prefect/flows.py)
- [src/prefect/futures.py](src/prefect/futures.py)
- [src/prefect/results.py](src/prefect/results.py)
- [src/prefect/runner/__init__.py](src/prefect/runner/__init__.py)
- [src/prefect/runner/runner.py](src/prefect/runner/runner.py)
- [src/prefect/runner/server.py](src/prefect/runner/server.py)
- [src/prefect/states.py](src/prefect/states.py)
- [src/prefect/task_engine.py](src/prefect/task_engine.py)
- [src/prefect/tasks.py](src/prefect/tasks.py)
- [src/prefect/transactions.py](src/prefect/transactions.py)
- [tests/cli/test_config.py](tests/cli/test_config.py)
- [tests/cli/test_profile.py](tests/cli/test_profile.py)
- [tests/results/test_flow_results.py](tests/results/test_flow_results.py)
- [tests/results/test_result_store.py](tests/results/test_result_store.py)
- [tests/results/test_task_results.py](tests/results/test_task_results.py)
- [tests/runner/test_runner.py](tests/runner/test_runner.py)
- [tests/test_context.py](tests/test_context.py)
- [tests/test_flow_engine.py](tests/test_flow_engine.py)
- [tests/test_flows.py](tests/test_flows.py)
- [tests/test_futures.py](tests/test_futures.py)
- [tests/test_states.py](tests/test_states.py)
- [tests/test_task_engine.py](tests/test_task_engine.py)
- [tests/test_tasks.py](tests/test_tasks.py)
- [tests/test_transactions.py](tests/test_transactions.py)

</details>



The Core Execution Engine is the heart of Prefect's workflow orchestration system, responsible for executing flows and tasks, managing their state transitions, and coordinating distributed execution. This system encompasses the fundamental abstractions and runtime components that enable Prefect to execute user-defined workflows reliably and at scale.

This is a **PARENT** page that provides a high-level overview of the execution subsystem.

## Core Components Overview

The execution engine is built around several key abstractions that work together to provide a robust workflow execution platform:

Title: Core Execution Engine Architecture
```mermaid
graph TB
    subgraph "Core Abstractions"
        Flow["Flow Class<br/>prefect.flows.Flow"]
        Task["Task Class<br/>prefect.tasks.Task"] 
        State["State Objects<br/>prefect.states.State"]
        Future["PrefectFuture<br/>prefect.futures.PrefectFuture"]
    end
    
    subgraph "Execution Runtime"
        Engine["Engine Entrypoint<br/>prefect.engine"]
        FlowEngine["Flow Engine<br/>prefect.flow_engine"]
        TaskEngine["Task Engine<br/>prefect.task_engine"]
        TaskRunner["TaskRunner Abstraction<br/>prefect.task_runners.TaskRunner"]
    end
    
    subgraph "State & Results"
        StateManagement["State Transitions<br/>prefect._internal.states"]
        ResultStore["ResultStore<br/>prefect.results.ResultStore"]
        Context["Execution Context<br/>prefect.context.FlowRunContext"]
    end
    
    Flow --> Task
    Task --> TaskRunner
    TaskRunner --> Future
    Engine --> FlowEngine
    FlowEngine --> Flow
    FlowEngine --> State
    State --> StateManagement
    Future --> ResultStore
    FlowEngine --> Context
```

Sources: [src/prefect/engine.py:1-87](), [src/prefect/flows.py:145-182](), [src/prefect/tasks.py:125-162](), [src/prefect/futures.py:37-85](), [src/prefect/context.py:112-142](), [src/prefect/task_engine.py:233-250]()

## Flows and Tasks

Flows and tasks are the primary building blocks of Prefect workflows. 

- **Flows**: Represent the top-level workflow definition. They orchestrate the execution of tasks and subflows, handle parameter validation via Pydantic, and manage the overall flow run lifecycle. Defined via the `@flow` decorator which instantiates the `Flow` class [src/prefect/flows.py:145-182]().
- **Tasks**: The fundamental units of work. They support advanced features like retries with exponential backoff, caching via `CachePolicy`, and concurrent execution via task runners. Defined via the `@task` decorator which instantiates the `Task` class [src/prefect/tasks.py:125-162]().

For details on defining and configuring these entities, see [Flows and Tasks](#3.1).

Sources: [src/prefect/flows.py:145-439](), [src/prefect/tasks.py:30-162]()

## Execution Engine and State Management

The execution engine (found in `engine.py`, `flow_engine.py`, and `task_engine.py`) is responsible for the actual "running" of code. It manages:

- **State Transitions**: Moving runs through states like `Pending`, `Running`, `Completed`, or `Failed` using logic in `prefect.states` and internal state utilities [src/prefect/task_engine.py:92-102]().
- **Signal Handling**: Using `handle_engine_signals` to react to `Abort`, `Pause`, or `TerminationSignal` from the orchestrator to ensure graceful exits [src/prefect/engine.py:62-131]().
- **Result Handling**: Interfacing with the `ResultStore` to persist outputs, handle serialization, and manage caching policies [src/prefect/results.py:79-160]().
- **Transactions**: Managing atomic units of work, isolation levels, and rollback/commit logic via the `Transaction` abstraction [src/prefect/task_engine.py:104-110]().

For details on the internal mechanics of the execution loop and state machine, see [Execution Engine and State Management](#3.2).

Sources: [src/prefect/engine.py:62-131](), [src/prefect/task_engine.py:92-110](), [src/prefect/states.py:78-184](), [src/prefect/results.py:79-160]()

## Task Runners

Task runners provide the strategy for executing tasks. While the flow logic determines *what* to run, the task runner determines *how* and *where* it runs.

- **ThreadPoolTaskRunner**: The default runner that executes tasks concurrently in separate threads within the same process [src/prefect/flows.py:163-164]().
- **ProcessPoolTaskRunner**: Executes tasks in separate processes for true parallelism and CPU-bound isolation.
- **Distributed Runners**: Integrations like Dask and Ray allow for scaling across multiple machines.

For details on the different task runner implementations and their concurrency models, see [Task Runners](#3.3).

Sources: [src/prefect/flows.py:163-164](), [src/prefect/futures.py:192-220]()

## Logging System

Prefect provides a context-aware logging system that automatically associates logs with the correct flow or task run.

- **Contextual Logging**: Functions like `get_run_logger()` retrieve a logger that is pre-configured with the current run's metadata from the `FlowRunContext` or `TaskRunContext` [src/prefect/logging/loggers.py:65-73]().
- **Print Redirection**: Optionally redirects standard `print` statements to the Prefect logger [src/prefect/task_engine.py:78-78]().

For details on logging configuration and usage, see [Logging System](#3.4).

Sources: [src/prefect/logging/loggers.py:65-73](), [src/prefect/task_engine.py:78-78]()

## Bundles and Assets

The execution engine also integrates with systems for packaging code and tracking data lineage:

- **Bundles**: The `prefect.bundles` system allows packaging flow code and its dependencies into distributable archives (e.g., zip files). This ensures consistent execution environments. The `BundleLauncher` [src/prefect/flows.py:111-111]() and `execute_bundle_in_subprocess` [src/prefect/runner/runner.py:87-87]() are key components in this process.
- **Assets**: The `prefect.assets` system, using the `@materialize` decorator, provides a way to track data lineage. It allows users to define and manage data assets produced or consumed by flows and tasks, ensuring visibility into data transformations. `AssetContext` [src/prefect/context.py:136-142]() is used to manage asset-related metadata during execution.

For detailed information on packaging flows and tracking data, see [Bundles and Assets](#3.5).

Sources: [src/prefect/flows.py:111-111](), [src/prefect/runner/runner.py:87-87](), [src/prefect/context.py:136-142]()

## Execution Entry Point

The `prefect.engine` module serves as the primary entry point when a flow run is started in a new process by a worker or runner, typically via `python -m prefect.engine`.

Title: Flow Execution Startup Sequence
```mermaid
sequenceDiagram
    participant OS as Operating System
    participant E as prefect.engine
    participant FE as prefect.flow_engine
    participant C as PrefectClient
    
    OS->>E: python -m prefect.engine [flow_run_id]
    E->>C: load_flow_run(flow_run_id) [src/prefect/engine.py:161]
    C-->>E: FlowRun Object
    E->>FE: load_flow(flow_run) [src/prefect/engine.py:165]
    FE-->>E: Flow Object
    rect "Signal Handling Context"
        E->>E: handle_engine_signals() [src/prefect/engine.py:152]
        E->>FE: run_flow(flow, flow_run) [src/prefect/engine.py:178]
        FE->>FE: Execute User Callable
    end
```

Sources: [src/prefect/engine.py:134-182](), [src/prefect/flow_engine.py:103-103]()

---

# Page: Flows and Tasks

# Flows and Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/prefect/__init__.py](src/prefect/__init__.py)
- [src/prefect/_internal/compatibility/deprecated.py](src/prefect/_internal/compatibility/deprecated.py)
- [src/prefect/assets/__init__.py](src/prefect/assets/__init__.py)
- [src/prefect/assets/core.py](src/prefect/assets/core.py)
- [src/prefect/assets/materialize.py](src/prefect/assets/materialize.py)
- [src/prefect/cache_policies.py](src/prefect/cache_policies.py)
- [src/prefect/cli/config.py](src/prefect/cli/config.py)
- [src/prefect/cli/profile.py](src/prefect/cli/profile.py)
- [src/prefect/client/schemas/schedules.py](src/prefect/client/schemas/schedules.py)
- [src/prefect/context.py](src/prefect/context.py)
- [src/prefect/deployments/__init__.py](src/prefect/deployments/__init__.py)
- [src/prefect/deployments/deployments.py](src/prefect/deployments/deployments.py)
- [src/prefect/deployments/flow_runs.py](src/prefect/deployments/flow_runs.py)
- [src/prefect/deployments/runner.py](src/prefect/deployments/runner.py)
- [src/prefect/engine.py](src/prefect/engine.py)
- [src/prefect/flow_runs.py](src/prefect/flow_runs.py)
- [src/prefect/flows.py](src/prefect/flows.py)
- [src/prefect/futures.py](src/prefect/futures.py)
- [src/prefect/main.py](src/prefect/main.py)
- [src/prefect/runner/__init__.py](src/prefect/runner/__init__.py)
- [src/prefect/runner/runner.py](src/prefect/runner/runner.py)
- [src/prefect/runner/server.py](src/prefect/runner/server.py)
- [src/prefect/server/schemas/schedules.py](src/prefect/server/schemas/schedules.py)
- [src/prefect/server/utilities/server.py](src/prefect/server/utilities/server.py)
- [src/prefect/tasks.py](src/prefect/tasks.py)
- [src/prefect/telemetry/run_telemetry.py](src/prefect/telemetry/run_telemetry.py)
- [src/prefect/types/__init__.py](src/prefect/types/__init__.py)
- [src/prefect/types/_datetime.py](src/prefect/types/_datetime.py)
- [src/prefect/types/names.py](src/prefect/types/names.py)
- [src/prefect/utilities/annotations.py](src/prefect/utilities/annotations.py)
- [src/prefect/utilities/collections.py](src/prefect/utilities/collections.py)
- [src/prefect/utilities/hashing.py](src/prefect/utilities/hashing.py)
- [tests/_internal/compatibility/test_deprecated.py](tests/_internal/compatibility/test_deprecated.py)
- [tests/cli/deployment/test_deployment_run.py](tests/cli/deployment/test_deployment_run.py)
- [tests/cli/test_config.py](tests/cli/test_config.py)
- [tests/cli/test_profile.py](tests/cli/test_profile.py)
- [tests/client/schemas/test_schedules.py](tests/client/schemas/test_schedules.py)
- [tests/deployment/test_flow_runs.py](tests/deployment/test_flow_runs.py)
- [tests/events/client/test_events_schema.py](tests/events/client/test_events_schema.py)
- [tests/events/server/test_events_counts.py](tests/events/server/test_events_counts.py)
- [tests/runner/test_runner.py](tests/runner/test_runner.py)
- [tests/server/api/test_pagination.py](tests/server/api/test_pagination.py)
- [tests/server/orchestration/api/test_run_history.py](tests/server/orchestration/api/test_run_history.py)
- [tests/server/schemas/test_schedules.py](tests/server/schemas/test_schedules.py)
- [tests/server/utilities/test_server.py](tests/server/utilities/test_server.py)
- [tests/telemetry/test_run_telemetry.py](tests/telemetry/test_run_telemetry.py)
- [tests/test_assets.py](tests/test_assets.py)
- [tests/test_cache_policies.py](tests/test_cache_policies.py)
- [tests/test_context.py](tests/test_context.py)
- [tests/test_datetime.py](tests/test_datetime.py)
- [tests/test_flow_runs.py](tests/test_flow_runs.py)
- [tests/test_flows.py](tests/test_flows.py)
- [tests/test_futures.py](tests/test_futures.py)
- [tests/test_tasks.py](tests/test_tasks.py)
- [tests/test_types.py](tests/test_types.py)
- [tests/utilities/test_annotations.py](tests/utilities/test_annotations.py)
- [tests/utilities/test_collections.py](tests/utilities/test_collections.py)
- [tests/utilities/test_hashing.py](tests/utilities/test_hashing.py)

</details>



This page documents the core Prefect abstractions: flows and tasks. Flows represent the top-level workflow definitions that orchestrate computational work, while tasks represent discrete units of work within those workflows. This section covers the `@flow` and `@task` decorators, parameter handling, validation, serialization, caching policies, and hooks.

## Core Abstractions

Prefect's workflow system is built around two primary decorators that transform standard Python functions into orchestrated components:

- `@flow`: Converts functions into orchestrated workflows with built-in observability, error handling, and retry logic. [src/prefect/flows.py:1008-1110]()
- `@task`: Converts functions into trackable, retryable units of work that can be cached and run concurrently. [src/prefect/tasks.py:910-1014]()

### Natural Language to Code Entity Mapping
The following diagram bridges conceptual workflow terms to their specific implementation classes and decorators within the Prefect codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Workflow["'A Workflow'"]
        UnitOfWork["'Unit of Work'"]
        AsyncHandle["'Execution Handle'"]
        Context["'Runtime Context'"]
    end

    subgraph "Code Entity Space"
        FlowDec["@flow (prefect.main.flow)"]
        TaskDec["@task (prefect.main.task)"]
        FlowClass["Flow class (prefect.flows.Flow)"]
        TaskClass["Task class (prefect.tasks.Task)"]
        PrefectFuture["PrefectFuture (prefect.futures.PrefectFuture)"]
        FlowRunCtx["FlowRunContext (prefect.context.FlowRunContext)"]
    end

    Workflow -.-> FlowDec
    FlowDec --> FlowClass
    UnitOfWork -.-> TaskDec
    TaskDec --> TaskClass
    AsyncHandle -.-> PrefectFuture
    Context -.-> FlowRunCtx
```
Sources: [src/prefect/flows.py:145-146](), [src/prefect/tasks.py:300-301](), [src/prefect/futures.py:36-37](), [src/prefect/context.py:177-183](), [src/prefect/main.py:160-171]()

## Flow System Architecture

The `Flow` class wraps user functions to provide an entrypoint to the Prefect engine. It manages parameter validation, retries, and task runner configuration. [src/prefect/flows.py:145-198]()

### Flow Configuration Options
| Option | Description | Source |
| :--- | :--- | :--- |
| `name` | Unique identifier for the flow. Defaults to function name. | [src/prefect/flows.py:155-157]() |
| `task_runner` | The backend used for task execution (e.g., `ThreadPoolTaskRunner`). | [src/prefect/flows.py:163-165]() |
| `retries` | Number of times to retry the flow on failure. | [src/prefect/flows.py:176-176]() |
| `retry_delay_seconds` | Seconds to wait between flow retries. | [src/prefect/flows.py:177-178]() |
| `timeout_seconds` | Maximum runtime before the flow is marked failed. | [src/prefect/flows.py:167-169]() |
| `validate_parameters` | Toggle for Pydantic-based parameter validation. | [src/prefect/flows.py:170-175]()

### Flow Execution Data Flow
When a flow is executed via a subprocess (e.g., by a Worker or Runner), `prefect.engine` handles the signal management and setup before calling the flow engine. [src/prefect/engine.py:61-131]()

```mermaid
sequenceDiagram
    participant OS as Subprocess/OS
    participant Engine as prefect.engine
    participant FlowEngine as flow_engine.run_flow
    participant Flow as Flow Instance
    participant Client as PrefectClient

    OS->>Engine: python -m prefect.engine <flow_run_id>
    Engine->>Engine: handle_engine_signals()
    Engine->>Client: load_flow_run()
    Engine->>FlowEngine: run_flow(flow, flow_run)
    FlowEngine->>Flow: execute user function
    FlowEngine->>Engine: Return Result
    Engine->>Engine: _drive_run_flow_result()
```
Sources: [src/prefect/engine.py:35-59](), [src/prefect/engine.py:61-131](), [src/prefect/engine.py:134-182](), [src/prefect/flows.py:440-576]()

## Task System Architecture

Tasks are the basic unit of execution. They can be called directly (returning the result) or submitted to a task runner (returning a `PrefectFuture`). [src/prefect/tasks.py:645-850]()

### Task Caching and Policies
Tasks support sophisticated caching via `cache_policy` and `cache_key_fn`. [src/prefect/tasks.py:136-140]()
- **`task_input_hash`**: A built-in implementation that hashes task inputs and the function's bytecode to determine if a cached result can be reused. [src/prefect/tasks.py:164-187]()
- **`CachePolicy`**: Defines how the cache is keyed and expired. Prefect provides defaults like `DEFAULT`, `INPUTS`, and `NO_CACHE`. [src/prefect/cache_policies.py:27-34]()

### Task Execution Interface
Tasks provide multiple methods for execution:
1. **`__call__`**: Standard execution. Returns the function result. [src/prefect/tasks.py:645-668]()
2. **`submit`**: Asynchronous execution via the flow's `TaskRunner`. Returns a `PrefectFuture`. [src/prefect/tasks.py:734-770]()
3. **`map`**: Spawns multiple task runs across an iterable of parameters. [src/prefect/tasks.py:772-811]()

Sources: [src/prefect/tasks.py:164-187](), [src/prefect/tasks.py:734-811](), [src/prefect/cache_policies.py:48-50]()

## Parameter Handling and Validation

Prefect uses `pydantic` and internal utilities to ensure parameters are consistent between the client and server.

### Validation Logic
If `validate_parameters` is enabled, Prefect uses `ValidatedFunction` to wrap the flow/task function. This performs type coercion (e.g., string "5" to integer 5) based on type hints. [src/prefect/flows.py:170-175](), [src/prefect/flows.py:578-654]()

### Parameter Serialization
Flows and tasks use `parameter_schema()` to generate an OpenAPI-compatible schema of their arguments. [src/prefect/utilities/callables.py:95-96]()
- **`serialize_parameters`**: Converts Python objects into JSON-compatible dictionaries for API transmission. [src/prefect/flows.py:656-691]()

Sources: [src/prefect/flows.py:578-691](), [src/prefect/utilities/callables.py:92-98]()

## Execution Model and Futures

Tasks executed via `.submit()` return a `PrefectFuture`. This future acts as a handle to the eventual result. [src/prefect/futures.py:36-41]()

### Future Hierarchy
```mermaid
classDiagram
    class PrefectFuture {
        <<abstract>>
        +UUID task_run_id
        +wait(timeout)
        +result(timeout)
    }
    class PrefectTaskRunFuture {
        +State _final_state
    }
    class PrefectConcurrentFuture {
        +concurrent.futures.Future _wrapped_future
    }
    class PrefectDistributedFuture {
        +wait_async()
    }

    PrefectFuture <|-- PrefectTaskRunFuture
    PrefectTaskRunFuture <|-- PrefectConcurrentFuture
    PrefectTaskRunFuture <|-- PrefectDistributedFuture
```
Sources: [src/prefect/futures.py:36-130](), [src/prefect/futures.py:131-158](), [src/prefect/futures.py:191-226](), [src/prefect/futures.py:228-338]()

## Hooks and Lifecycle Events

Flows and tasks support "hooks"—callables triggered on state transitions.

### State Hooks
- **Flow Hooks**: `on_completion`, `on_failure`, `on_cancellation`, `on_crashed`, and `on_running`. [src/prefect/flows.py:237-251]()
- **Task Hooks**: `on_completion`, `on_failure`, `on_running`, `on_rollback`, and `on_commit`. [src/prefect/tasks.py:154-159]()

Hooks receive the flow/task object, the run object (e.g., `FlowRun`), and the current `State`. [src/prefect/flows.py:121-130]()

Sources: [src/prefect/flows.py:121-130](), [src/prefect/flows.py:237-251](), [src/prefect/tasks.py:154-160]()

## Task Runners

The `TaskRunner` abstraction defines how tasks are submitted and mapped. [src/prefect/task_runners.py:62-72]()

| Runner | Implementation | Context |
| :--- | :--- | :--- |
| `ThreadPoolTaskRunner` | Uses `concurrent.futures.ThreadPoolExecutor`. | Default for most flows. [src/prefect/task_runners.py:117-130]() |
| `ProcessPoolTaskRunner` | Uses `concurrent.futures.ProcessPoolExecutor`. | Better for CPU-bound tasks. [src/prefect/task_runners.py:29]() |
| `PrefectTaskRunner` | Base class for distributed runners (Dask/Ray). | Used for high-scale concurrency. [src/prefect/task_runners.py:28]() |

Sources: [src/prefect/task_runners.py:62-130](), [src/prefect/flows.py:163-165]()

---

# Page: Execution Engine and State Management

# Execution Engine and State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/prefect/cli/config.py](src/prefect/cli/config.py)
- [src/prefect/cli/profile.py](src/prefect/cli/profile.py)
- [src/prefect/context.py](src/prefect/context.py)
- [src/prefect/deployments/deployments.py](src/prefect/deployments/deployments.py)
- [src/prefect/deployments/runner.py](src/prefect/deployments/runner.py)
- [src/prefect/engine.py](src/prefect/engine.py)
- [src/prefect/flow_engine.py](src/prefect/flow_engine.py)
- [src/prefect/flows.py](src/prefect/flows.py)
- [src/prefect/futures.py](src/prefect/futures.py)
- [src/prefect/results.py](src/prefect/results.py)
- [src/prefect/runner/__init__.py](src/prefect/runner/__init__.py)
- [src/prefect/runner/runner.py](src/prefect/runner/runner.py)
- [src/prefect/runner/server.py](src/prefect/runner/server.py)
- [src/prefect/runtime/deployment.py](src/prefect/runtime/deployment.py)
- [src/prefect/runtime/flow_run.py](src/prefect/runtime/flow_run.py)
- [src/prefect/runtime/task_run.py](src/prefect/runtime/task_run.py)
- [src/prefect/states.py](src/prefect/states.py)
- [src/prefect/task_engine.py](src/prefect/task_engine.py)
- [src/prefect/tasks.py](src/prefect/tasks.py)
- [src/prefect/transactions.py](src/prefect/transactions.py)
- [tests/cli/test_config.py](tests/cli/test_config.py)
- [tests/cli/test_profile.py](tests/cli/test_profile.py)
- [tests/results/test_flow_results.py](tests/results/test_flow_results.py)
- [tests/results/test_result_store.py](tests/results/test_result_store.py)
- [tests/results/test_task_results.py](tests/results/test_task_results.py)
- [tests/runner/test_runner.py](tests/runner/test_runner.py)
- [tests/runtime/test_deployment.py](tests/runtime/test_deployment.py)
- [tests/runtime/test_flow_run.py](tests/runtime/test_flow_run.py)
- [tests/runtime/test_task_run.py](tests/runtime/test_task_run.py)
- [tests/test_context.py](tests/test_context.py)
- [tests/test_flow_engine.py](tests/test_flow_engine.py)
- [tests/test_flows.py](tests/test_flows.py)
- [tests/test_futures.py](tests/test_futures.py)
- [tests/test_states.py](tests/test_states.py)
- [tests/test_task_engine.py](tests/test_task_engine.py)
- [tests/test_tasks.py](tests/test_tasks.py)
- [tests/test_transactions.py](tests/test_transactions.py)

</details>



## Purpose and Scope

This document details Prefect's execution engine and state management system. The execution engine is responsible for running flows and tasks, coordinating their execution, and managing their lifecycle. The state management system tracks execution progress through well-defined states and enforces business rules via orchestration policies.

This page covers the implementation details of `engine.py`, `flow_engine.py`, and `task_engine.py`, the `BaseTaskRunEngine` and `BaseFlowRunEngine` models, result handling via `ResultStore`, and the `Transaction` abstraction.

---

## Engine Overview

The Prefect execution engine operates primarily through subprocess execution for isolation and crash resistance. When a flow run is scheduled, it is executed in a separate process with signal handling for graceful termination.

### Engine Entry Point

The main engine entry point is `src/prefect/engine.py`, which serves as both a module and an executable script. When run as `__main__`, it loads a flow run by ID and executes it in a controlled environment.

#### Engine Execution Flow

```mermaid
graph TB
    CLI["CLI/API Trigger"] --> LoadFlowRun["load_flow_run(flow_run_id)<br/>src/prefect/flow_engine.py:157"]
    LoadFlowRun --> LoadFlow["load_flow(flow_run)<br/>Hydrates Flow definition<br/>src/prefect/flow_engine.py:165"]
    LoadFlow --> SignalHandler["handle_engine_signals()<br/>src/prefect/engine.py:61-132"]
    SignalHandler --> RunFlow["run_flow(flow, flow_run)<br/>src/prefect/flow_engine.py:178"]
    RunFlow --> TaskExecution["Task Execution<br/>via TaskRunners"]
    RunFlow --> StateProposal["State Transitions<br/>propose_state()"]
    
    SignalHandler -.->|"Abort Exception"| Exit0["exit(0)"]
    SignalHandler -.->|"Pause Exception"| Exit0
    SignalHandler -.->|"TerminationSignal"| Exit0
    SignalHandler -.->|"General Exception"| Exit1["exit(1)"]
```

Sources: [src/prefect/engine.py:61-132](), [src/prefect/engine.py:134-181](), [src/prefect/flow_engine.py:157](), [src/prefect/flow_engine.py:165](), [src/prefect/flow_engine.py:178]()

### Signal Handling

The `handle_engine_signals` context manager provides standardized exception handling for flow execution. It catches orchestration signals (`Abort`, `Pause`, `TerminationSignal`) and unexpected exceptions, converting them to appropriate exit codes.

| Exception Type | Exit Code | Behavior |
|----------------|-----------|----------|
| `Abort` | 0 | Graceful termination requested by orchestrator [src/prefect/engine.py:88-94]() |
| `Pause` | 0 | Flow execution suspended [src/prefect/engine.py:95-101]() |
| `TerminationSignal` | 0 | Cancelled via runner control channel [src/prefect/engine.py:102-115]() |
| `Exception` | 1 | Unexpected error, logged with traceback [src/prefect/engine.py:117-123]() |
| `BaseException` | System-dependent | Critical error, re-raised after logging [src/prefect/engine.py:124-131]() |

Sources: [src/prefect/engine.py:61-132]()

---

## Task Run Engine

Task execution is managed by specialized engine logic that handles the lifecycle of a single task run.

### Task Run Initialization

The engine provides utilities to create task runs locally or via the API. `_create_task_run_locally` is used to instantiate a `TaskRun` object in memory, which is particularly useful for reducing latency in high-frequency task execution.

Key features of the task execution model:
- **Local Run Creation**: `_create_task_run_locally` populates task inputs, dynamic keys, and initial `Pending` states [src/prefect/task_engine.py:133-226]().
- **Dependency Tracking**: The engine infers parent task runs from the execution context to build a dependency graph [src/prefect/task_engine.py:175-180]().
- **Timeout Management**: Tasks can be configured with `timeout_seconds`, which the engine enforces using `timeout` or `timeout_async` utilities [src/prefect/task_engine.py:229-230]().

Sources: [src/prefect/task_engine.py:133-230](), [src/prefect/tasks.py:125-163]()

---

## State Management and Transitions

States represent the execution status of flows and tasks. Every run transitions through a series of states, and each transition is validated by orchestration policies.

### State Object Structure

Each state is represented by a `State` object containing metadata and results.

| Field | Type | Description |
|-------|------|-------------|
| `type` | `StateType` | Enum value (RUNNING, COMPLETED, etc.) [src/prefect/states.py:18]() |
| `name` | `str` | Human-readable state name |
| `data` | `Any` | Result data, `ResultRecord`, or exception details [src/prefect/states.py:62-67]() |
| `state_details` | `StateDetails` | Metadata like `cache_key` and `scheduled_time` |

Sources: [src/prefect/states.py:1-43](), [src/prefect/client/schemas/objects.py]()

### State Transitions

The engine proposes states to the Prefect API, which applies orchestration rules (concurrency limits, retries, caching) before accepting or rejecting the transition.

- **Success**: Execution returns a value, converted to `Completed` state via `return_value_to_state` [src/prefect/task_engine.py:101]().
- **Failure**: Execution raises an exception, converted to `Failed` or `Crashed` state [src/prefect/task_engine.py:99-100]().
- **Retries**: If a task fails, the engine checks the retry policy and may transition the task to `AwaitingRetry` or `Retrying` [src/prefect/task_engine.py:93-98]().

Sources: [src/prefect/task_engine.py:92-102](), [src/prefect/states.py:203-226]()

---

## Result Handling and ResultStore

Prefect uses a `ResultStore` to manage how task and flow results are persisted and retrieved.

### ResultStore Components

The `ResultStore` coordinates between storage blocks and serializers.

- **ResultStorage**: The physical location (e.g., S3, Local File System) where data is saved [src/prefect/results.py:70]().
- **ResultSerializer**: The method used to transform Python objects into bytes (e.g., Pickle, JSON) [src/prefect/results.py:71]().
- **Default Storage**: Prefect resolves default storage from settings, the server, or a local path [src/prefect/results.py:129-160]().

Sources: [src/prefect/results.py:1-213](), [src/prefect/task_engine.py:79-86]()

---

## Transactions

The `Transaction` abstraction allows grouping operations that should be committed or rolled back together, particularly useful for resource management and atomic updates.

### Transaction Lifecycle

```mermaid
graph LR
    Start["transaction() context<br/>src/prefect/transactions.py:107"] --> Execute["Execute Operations"]
    Execute --> Commit{"Success?"}
    Commit -->|Yes| CommitOps["on_commit hooks<br/>src/prefect/tasks.py:159"]
    Commit -->|No| RollbackOps["on_rollback hooks<br/>src/prefect/tasks.py:158"]
```

- **Hooks**: Tasks can define `on_rollback` and `on_commit` hooks that the engine executes based on the transaction outcome [src/prefect/tasks.py:158-159]().
- **Isolation Levels**: Transactions support different isolation levels (e.g., `READ_COMMITTED`) to manage concurrency [src/prefect/task_engine.py:106]().

Sources: [src/prefect/transactions.py:1-110](), [src/prefect/tasks.py:125-163](), [src/prefect/transactions.py:107]()

---

## Result Management with Futures

Futures provide a handle to asynchronous execution results. When a task is submitted, a future is returned immediately.

### Future Type Hierarchy

```mermaid
graph TB
    PrefectFuture["PrefectFuture[R]<br/>src/prefect/futures.py:46"]
    
    PrefectFuture --> TaskFuture["PrefectTaskRunFuture[R]<br/>src/prefect/futures.py:141"]
    TaskFuture --> WrappedFuture["PrefectWrappedFuture[R,F]<br/>src/prefect/futures.py:170"]
    
    WrappedFuture --> ConcurrentFuture["PrefectConcurrentFuture[R]<br/>ThreadPool execution<br/>src/prefect/futures.py:201"]
    TaskFuture --> DistributedFuture["PrefectDistributedFuture[R]<br/>src/prefect/futures.py:239"]
    PrefectFuture --> FlowRunFuture["PrefectFlowRunFuture[R]<br/>src/prefect/futures.py:351"]
```

- **PrefectConcurrentFuture**: Wraps a `concurrent.futures.Future` for local execution [src/prefect/futures.py:201]().
- **PrefectDistributedFuture**: Used for tasks running in remote or distributed environments, using `TaskRunWaiter` for synchronization [src/prefect/futures.py:239]().
- **PrefectFlowRunFuture**: Represents the eventual result of a flow run [src/prefect/futures.py:351]().

Sources: [src/prefect/futures.py:46-351]()

---

## Code-to-Concept Mapping

| Concept | Code Entity | File |
|---------|-------------|------|
| **Main Engine** | `engine.py` | [src/prefect/engine.py]() |
| **Task Engine** | `_create_task_run_locally` | [src/prefect/task_engine.py:133]() |
| **Flow Engine** | `run_flow` | [src/prefect/flow_engine.py]() |
| **Result Storage** | `ResultStore` | [src/prefect/results.py:52]() |
| **Transactions** | `Transaction` | [src/prefect/transactions.py:73]() |
| **Execution Handle** | `PrefectFuture` | [src/prefect/futures.py:46]() |
| **Signal Handling** | `handle_engine_signals` | [src/prefect/engine.py:61]() |

Sources: [src/prefect/engine.py:1-181](), [src/prefect/task_engine.py:1-230](), [src/prefect/futures.py:1-351](), [src/prefect/results.py:1-213]()

---

# Page: Task Runners

# Task Runners

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/v3/api-ref/python/prefect-task_runs.mdx](docs/v3/api-ref/python/prefect-task_runs.mdx)
- [src/prefect/cli/flow_runs_watching.py](src/prefect/cli/flow_runs_watching.py)
- [src/prefect/client/subscriptions.py](src/prefect/client/subscriptions.py)
- [src/prefect/events/clients.py](src/prefect/events/clients.py)
- [src/prefect/events/subscribers.py](src/prefect/events/subscribers.py)
- [src/prefect/logging/clients.py](src/prefect/logging/clients.py)
- [src/prefect/server/api/events.py](src/prefect/server/api/events.py)
- [src/prefect/server/events/pipeline.py](src/prefect/server/events/pipeline.py)
- [src/prefect/server/events/stream.py](src/prefect/server/events/stream.py)
- [src/prefect/server/utilities/subscriptions.py](src/prefect/server/utilities/subscriptions.py)
- [src/prefect/task_runners.py](src/prefect/task_runners.py)
- [src/prefect/task_runs.py](src/prefect/task_runs.py)
- [src/prefect/task_worker.py](src/prefect/task_worker.py)
- [src/prefect/testing/fixtures.py](src/prefect/testing/fixtures.py)
- [tests/cli/test_flow_run_watching.py](tests/cli/test_flow_run_watching.py)
- [tests/client/test_subscriptions.py](tests/client/test_subscriptions.py)
- [tests/events/client/instrumentation/test_task_run_state_change_events.py](tests/events/client/instrumentation/test_task_run_state_change_events.py)
- [tests/events/client/test_events_client.py](tests/events/client/test_events_client.py)
- [tests/events/client/test_events_subscriber.py](tests/events/client/test_events_subscriber.py)
- [tests/events/client/test_flow_run_subscriber.py](tests/events/client/test_flow_run_subscriber.py)
- [tests/events/server/gateway/test_gateway_in.py](tests/events/server/gateway/test_gateway_in.py)
- [tests/events/server/gateway/test_gateway_out.py](tests/events/server/gateway/test_gateway_out.py)
- [tests/logging/test_logs_subscriber.py](tests/logging/test_logs_subscriber.py)
- [tests/test_background_tasks.py](tests/test_background_tasks.py)
- [tests/test_task_runners.py](tests/test_task_runners.py)
- [tests/test_task_worker.py](tests/test_task_worker.py)

</details>



Task runners provide different concurrency models for executing tasks within a flow. A task runner is responsible for submitting tasks to the task run engine and managing their execution lifecycle. Task runners are context managers that return `PrefectFuture` objects, enabling non-blocking task submission and result retrieval.

For information about defining tasks, see [Flows and Tasks (3.1)](). For information about the execution engine that coordinates task runners, see [Execution Engine and State Management (3.2)](). For information about distributed task execution with task workers, see [Workers and Work Pools (4.3)]().

## Purpose and Scope

This document covers:
- The `TaskRunner` abstraction and its implementations
- Concurrency models: thread-based, process-based, and distributed execution
- Task submission patterns including `submit()` and `map()` operations
- Integration with Dask and Ray for high-performance computing
- Future types and result handling
- Configuration and lifecycle management

## Task Runner Architecture

Task runners implement a common abstraction for concurrent task execution while providing different concurrency strategies. All task runners extend the `TaskRunner` base class and are used as context managers within flow execution.

### Task Runner Hierarchy and Resources
Title: Task Runner Architecture
```mermaid
graph TB
    subgraph "Task Runner Hierarchy"
        TaskRunner["TaskRunner[F]<br/>Abstract Base Class<br/>src/prefect/task_runners.py:63"]
        
        ThreadPoolTaskRunner["ThreadPoolTaskRunner<br/>Thread-based concurrency<br/>src/prefect/task_runners.py:234"]
        ProcessPoolTaskRunner["ProcessPoolTaskRunner<br/>Process-based parallelism<br/>src/prefect/task_runners.py:581"]
        PrefectTaskRunner["PrefectTaskRunner<br/>Distributed execution<br/>src/prefect/task_runners.py:892"]
        
        DaskTaskRunner["DaskTaskRunner<br/>prefect_dask/task_runners.py:149"]
        RayTaskRunner["RayTaskRunner<br/>prefect_ray/task_runners.py:165"]
        
        TaskRunner --> ThreadPoolTaskRunner
        TaskRunner --> ProcessPoolTaskRunner
        TaskRunner --> PrefectTaskRunner
        TaskRunner --> DaskTaskRunner
        TaskRunner --> RayTaskRunner
    end
    
    subgraph "Execution Resources"
        ThreadPoolExecutor["ThreadPoolExecutor<br/>concurrent.futures"]
        ProcessPoolExecutor["ProcessPoolExecutor<br/>multiprocessing"]
        DaskCluster["Dask Cluster<br/>distributed.deploy"]
        RayCluster["Ray Cluster<br/>ray.init"]
        
        ThreadPoolTaskRunner --> ThreadPoolExecutor
        ProcessPoolTaskRunner --> ProcessPoolExecutor
        DaskTaskRunner --> DaskCluster
        RayTaskRunner --> RayCluster
    end
    
    subgraph "Future Types"
        PrefectConcurrentFuture["PrefectConcurrentFuture<br/>src/prefect/futures.py:191"]
        PrefectDaskFuture["PrefectDaskFuture<br/>prefect_dask/task_runners.py:113"]
        PrefectRayFuture["PrefectRayFuture<br/>prefect_ray/task_runners.py:117"]
        
        ThreadPoolTaskRunner -.returns.-> PrefectConcurrentFuture
        ProcessPoolTaskRunner -.returns.-> PrefectConcurrentFuture
        DaskTaskRunner -.returns.-> PrefectDaskFuture
        RayTaskRunner -.returns.-> PrefectRayFuture
    end
```

**Sources:** [src/prefect/task_runners.py:63-977](), [src/integrations/prefect-dask/prefect_dask/task_runners.py:113-212](), [src/integrations/prefect-ray/prefect_ray/task_runners.py:117-231]()

## TaskRunner Base Class

The `TaskRunner` abstract base class defines the contract that all task runner implementations must satisfy. It is a generic class parameterized by the future type `F` it returns [src/prefect/task_runners.py:63]().

### Core Methods

| Method | Description | Return Type |
|--------|-------------|-------------|
| `submit(task, parameters, wait_for, dependencies)` | Submit a single task for execution [src/prefect/task_runners.py:89-116]() | `F` (PrefectFuture) |
| `map(task, parameters, wait_for)` | Submit multiple tasks with mapped parameters [src/prefect/task_runners.py:118-219]() | `PrefectFutureList[F]` |
| `duplicate()` | Create a new instance with the same configuration [src/prefect/task_runners.py:84-87]() | `Self` |
| `__enter__() / __exit__()` | Context manager protocol for resource management [src/prefect/task_runners.py:71-72]() | `Self / None` |

### Map Operation

The `map()` method is implemented in the base class and handles parameter expansion for submitting multiple tasks:

1.  **Input Collection**: Collects task run inputs and dependencies from parameters [src/prefect/task_runners.py:148-151]().
2.  **Parameter Resolution**: Resolves top-level futures to mappable data using `resolve_inputs_sync` [src/prefect/task_runners.py:156]().
3.  **Parameter Expansion**: Separates iterable from static parameters and handles `unmapped` values [src/prefect/task_runners.py:161-176]().
4.  **Validation**: Ensures all iterable parameters have the same length [src/prefect/task_runners.py:183-191]().
5.  **Task Submission**: Submits one task per item in the iterable by calling `submit()` iteratively [src/prefect/task_runners.py:196-217]().

**Sources:** [src/prefect/task_runners.py:118-219]()

## ThreadPoolTaskRunner

`ThreadPoolTaskRunner` executes tasks in separate threads using Python's `ThreadPoolExecutor` [src/prefect/task_runners.py:234](). This runner is suitable for I/O-bound tasks.

-   **Concurrency**: Limited by the number of workers. Default is configured via `PREFECT_TASK_RUNNER_THREAD_POOL_MAX_WORKERS` [src/prefect/task_runners.py:312-316]().
-   **Context**: Uses `contextvars.copy_context()` to ensure runtime contexts (like tags) are available in worker threads [src/prefect/task_runners.py:374]().
-   **Async Support**: Async tasks are submitted to the thread pool and executed via `asyncio.run` within the worker thread [src/prefect/task_runners.py:394-401]().

**Sources:** [src/prefect/task_runners.py:234-462](), [tests/test_task_runners.py:117-269]()

## ProcessPoolTaskRunner

`ProcessPoolTaskRunner` executes tasks in separate processes using `ProcessPoolExecutor` [src/prefect/task_runners.py:581](). This runner provides true parallelism for CPU-bound tasks.

### Two-Stage Submission
To avoid pickling issues with un-resolved futures, this runner uses a two-stage approach [src/prefect/task_runners.py:676-724]():

Title: Process Pool Task Submission Logic
```mermaid
sequenceDiagram
    participant Flow as "Flow Run"
    participant Runner as "ProcessPoolTaskRunner"
    participant Resolver as "Resolver Thread Pool<br/>src/prefect/task_runners.py:656"
    participant Subprocess as "Worker Process"
    
    Flow->>Runner: submit(task, parameters)
    Runner->>Resolver: submit(resolve_and_submit)
    Runner-->>Flow: PrefectConcurrentFuture (immediate)
    
    Resolver->>Resolver: wait(wait_for) [src/prefect/task_runners.py:697]
    Resolver->>Resolver: resolve_inputs_sync(parameters) [src/prefect/task_runners.py:702]
    Resolver->>Subprocess: executor.submit(_run_task_in_subprocess) [src/prefect/task_runners.py:716]
    
    Subprocess->>Subprocess: cloudpickle_wrapped_call [src/prefect/utilities/callables.py:45]
    Subprocess-->>Resolver: result (bytes)
    Resolver-->>Flow: result (unpickled)
```

**Sources:** [src/prefect/task_runners.py:581-890](), [tests/test_task_runners.py:481-567]()

## PrefectTaskRunner

The `PrefectTaskRunner` is designed for distributed task execution, leveraging the Prefect API to schedule and manage task runs. It does not execute tasks directly but rather defers their execution to a `TaskWorker` [src/prefect/task_runners.py:892-977]().

### Submission Process
When `submit()` is called on a `PrefectTaskRunner`:
1.  The task's parameters and context are serialized and stored in the configured result storage [src/prefect/task_runners.py:940-941]().
2.  A task run is created in a `Scheduled` state with `deferred=True` [src/prefect/task_runners.py:943-944]().
3.  A `PrefectDistributedFuture` is returned, which can be used to await the result of the task run [src/prefect/task_runners.py:946]().

### Execution by TaskWorker
The actual execution of tasks submitted by a `PrefectTaskRunner` is handled by a `TaskWorker`.
-   `TaskWorker` subscribes to a server-side queue of scheduled task runs via a WebSocket connection [src/prefect/task_worker.py:193](), [src/prefect/client/subscriptions.py:23-36]().
-   When a scheduled task run is detected, the `TaskWorker` retrieves its parameters from result storage [src/prefect/task_worker.py:30-31](), [src/prefect/task_worker.py:290-291]().
-   The task is then executed by the `TaskWorker` using the Prefect engine [src/prefect/task_worker.py:300-301]().
-   State changes and results are reported back to the Prefect API [src/prefect/task_worker.py:303-304]().

Title: PrefectTaskRunner and TaskWorker Interaction
```mermaid
sequenceDiagram
    participant Flow as "Flow Run"
    participant PTR as "PrefectTaskRunner"
    participant API as "Prefect API"
    participant ResultStorage as "Result Storage"
    participant TW as "TaskWorker"
    participant Engine as "Task Engine"

    Flow->>PTR: submit(task, parameters)
    PTR->>ResultStorage: store parameters and context
    PTR->>API: create task run (Scheduled, deferred=True)
    PTR-->>Flow: PrefectDistributedFuture

    loop TaskWorker Polling
        TW->>API: subscribe to scheduled task runs (WebSocket)
        API-->>TW: scheduled task run detected
    end

    TW->>ResultStorage: retrieve parameters and context
    TW->>Engine: execute task with retrieved parameters
    Engine-->>TW: task result/state
    TW->>API: update task run state (e.g., Running, Completed)
    API-->>Flow: notify future of state change
    Flow->>PrefectDistributedFuture: retrieve result
```

**Sources:** [src/prefect/task_runners.py:892-977](), [src/prefect/task_worker.py:80-139](), [src/prefect/task_worker.py:193](), [src/prefect/task_worker.py:290-304](), [src/prefect/client/subscriptions.py:23-36](), [tests/test_background_tasks.py:139-155](), [tests/test_task_worker.py:173-192]()

## Integration Task Runners

Prefect provides first-party integrations for Dask and Ray to scale task execution across clusters.

### DaskTaskRunner
The `DaskTaskRunner` submits tasks to a `dask.distributed` scheduler [src/integrations/prefect-dask/prefect_dask/task_runners.py:149]().
-   **Cluster Management**: Can create a temporary `LocalCluster` or connect to an existing cluster via `address` [src/integrations/prefect-dask/prefect_dask/task_runners.py:166-171]().
-   **Client Wrapper**: Uses `PrefectDaskClient` to handle task metadata and dependency tracking during submission [src/integrations/prefect-dask/prefect_dask/client.py:14]().
-   **Future Handling**: Wraps `distributed.Future` in a `PrefectDaskFuture` to integrate with Prefect's state and result logic [src/integrations/prefect-dask/prefect_dask/task_runners.py:113]().

### RayTaskRunner
The `RayTaskRunner` submits tasks to a Ray cluster [src/integrations/prefect-ray/prefect_ray/task_runners.py:165]().
-   **Parallelism**: Leverages Ray's remote execution model.
-   **Remote Options**: Supports Ray-specific options (CPUs, GPUs) via `RemoteOptionsContext` [src/integrations/prefect-ray/prefect_ray/task_runners.py:102]().
-   **Future Handling**: Wraps `ray.ObjectRef` in a `PrefectRayFuture` [src/integrations/prefect-ray/prefect_ray/task_runners.py:117]().

**Sources:** [src/integrations/prefect-dask/prefect_dask/task_runners.py:149-212](), [src/integrations/prefect-ray/prefect_ray/task_runners.py:165-231]()

## Task Runner Comparison

| Feature | ThreadPoolTaskRunner | ProcessPoolTaskRunner | PrefectTaskRunner | DaskTaskRunner | RayTaskRunner |
|---------|---------------------|----------------------|-------------------|----------------|---------------|
| **Isolation** | Shared Memory | Separate Memory | Distributed (API/Worker) | Distributed Memory | Distributed Memory |
| **Parallelism** | I/O only (GIL) | CPU Parallel | Distributed (via Workers) | Cluster-wide | Cluster-wide |
| **Overhead** | Low | Medium | Medium (API calls) | High | High |
| **Serialization** | None required | cloudpickle | cloudpickle (parameters) | cloudpickle | cloudpickle |
| **Best Use Case** | Web requests, DB ops | Heavy computation | Distributed orchestration | DataFrames, Big Data | AI/ML, Large scale |

**Sources:** [src/prefect/task_runners.py:234-977](), [src/integrations/prefect-dask/prefect_dask/task_runners.py:149](), [src/integrations/prefect-ray/prefect_ray/task_runners.py:165]()

---

# Page: Logging System

# Logging System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/prefect/logging/__init__.py](src/prefect/logging/__init__.py)
- [src/prefect/logging/configuration.py](src/prefect/logging/configuration.py)
- [src/prefect/logging/formatters.py](src/prefect/logging/formatters.py)
- [src/prefect/logging/handlers.py](src/prefect/logging/handlers.py)
- [src/prefect/logging/highlighters.py](src/prefect/logging/highlighters.py)
- [src/prefect/logging/loggers.py](src/prefect/logging/loggers.py)
- [src/prefect/logging/logging.yml](src/prefect/logging/logging.yml)
- [tests/conftest.py](tests/conftest.py)
- [tests/fixtures/client.py](tests/fixtures/client.py)
- [tests/fixtures/database.py](tests/fixtures/database.py)
- [tests/test_highlighters.py](tests/test_highlighters.py)
- [tests/test_log_prints.py](tests/test_log_prints.py)
- [tests/test_logging.py](tests/test_logging.py)

</details>



The Prefect logging system provides transparent, context-aware observability for both internal engine operations and user-defined workflows. It extends the standard Python `logging` library to support automatic metadata attachment (flow and task run IDs), asynchronous batching of logs to the Prefect API, and rich console formatting with syntax highlighting.

## Architecture and Data Flow

Logging in Prefect follows a path from the creation of a `LogRecord` to its eventual destination in either the local console or the Prefect API.

### Log Record Propagation
The following diagram illustrates how a log message travels from a task or flow through the Prefect logging infrastructure.

**Execution to Destination Flow**
```mermaid
graph TD
    subgraph "Execution Context Space"
        A["get_run_logger()"] --> B["PrefectLogAdapter"]
        B --> C["logging.Logger"]
    end

    subgraph "prefect.logging.handlers"
        C --> D{"Handlers"}
        D --> E["PrefectConsoleHandler"]
        D --> F["APILogHandler"]
        D --> K["WorkerAPILogHandler"]
        
        E --> G["PrefectConsoleHighlighter"]
        G --> H["sys.stderr (Rich Console)"]
        
        F --> I["APILogWorker (BatchedQueueService)"]
        I --> J["Prefect API (/logs)"]
    end
```
**Sources:** [src/prefect/logging/handlers.py:114-121](), [src/prefect/logging/loggers.py:101-185](), [src/prefect/logging/configuration.py:81-138]()

## Logging Setup and Configuration

Logging is initialized automatically via `setup_logging`. In remote execution environments where the normal SDK entry point might not trigger configuration, `ensure_logging_setup` is used to verify the process is configured [src/prefect/logging/configuration.py:68-79]().

### Configuration Loading
- **Default Config**: Loaded from `src/prefect/logging/logging.yml` [src/prefect/logging/configuration.py:23-26]().
- **Environment Overrides**: Any setting in the YAML can be overridden using the pattern `PREFECT_LOGGING_[PATH]_[TO]_[KEY]=VALUE`. For example, `PREFECT_LOGGING_HANDLERS_API_LEVEL` overrides the API handler level [src/prefect/logging/configuration.py:48-65](), [tests/test_logging.py:194-195]().
- **Incremental Setup**: On repeated calls, `setup_logging` performs an incremental update to the existing configuration to avoid destructive re-initialization [src/prefect/logging/configuration.py:99-104]().

### Internal Components
- `setup_logging(incremental: bool)`: Configures the Python logging `dictConfig`. It also copies the configuration of the `prefect.extra` logger to any loggers specified in `PREFECT_LOGGING_EXTRA_LOGGERS` [src/prefect/logging/configuration.py:81-138]().
- `load_logging_config(path: Path)`: Reads the YAML file and performs string template substitution using current Prefect settings (e.g., `${PREFECT_LOGGING_LEVEL}`) [src/prefect/logging/configuration.py:32-47]().

**Sources:** [src/prefect/logging/configuration.py:1-138](), [src/prefect/logging/logging.yml:1-130]()

## Context-Aware Logging

Prefect uses `PrefectLogAdapter` to automatically inject run metadata into log records based on the active execution context.

### `get_run_logger`
This is the primary user-facing function for logging within flows and tasks. It identifies the current `FlowRunContext` or `TaskRunContext` and returns a logger configured with the appropriate metadata [src/prefect/logging/loggers.py:101-185]().

- **Task Context**: Attaches `task_run_id`, `task_name`, `flow_run_id`, and `flow_name` [src/prefect/logging/loggers.py:141-148]().
- **Flow Context**: Attaches `flow_run_id` and `flow_name`. If the flow run object is missing, it falls back to a logger with `<unknown>` placeholders [src/prefect/logging/loggers.py:149-175]().

### `PrefectLogAdapter`
A subclass of `logging.LoggerAdapter` that ensures `extra` keyword arguments provided at the call site are merged with the adapter's default metadata rather than overwriting it [src/prefect/logging/loggers.py:35-62]().

**Sources:** [src/prefect/logging/loggers.py:35-185](), [src/prefect/logging/__init__.py:1-4]()

## Log Handlers

### `APILogHandler`
Sends logs to the Prefect API for visibility in the UI.
- **Emission**: It converts `LogRecord` objects into a dictionary format compatible with the `LogCreate` schema [src/prefect/logging/handlers.py:201-245]().
- **Worker Integration**: It hands off records to the `APILogWorker` via `emit_api_log` [src/prefect/logging/handlers.py:158-173]().
- **Missing Context**: If a log is emitted to the API outside of a run context, behavior is governed by `PREFECT_LOGGING_TO_API_WHEN_MISSING_FLOW` (warn, ignore, or raise) [src/prefect/logging/handlers.py:178-199]().

### `APILogWorker`
A `BatchedQueueService` that manages the background transmission of logs to the API [src/prefect/logging/handlers.py:67-112]().
- **Batching**: Controlled by `PREFECT_LOGGING_TO_API_BATCH_SIZE` and `PREFECT_LOGGING_TO_API_BATCH_INTERVAL` [src/prefect/logging/handlers.py:69-79]().
- **Flushing**: Supports both sync `flush()` and async `aflush()`. The sync `flush()` schedules a drain in a new thread to avoid deadlocking the global event loop [src/prefect/logging/handlers.py:121-156]().

### `PrefectConsoleHandler`
A `StreamHandler` that uses the `rich` library to provide highlighted and formatted output to the console [src/prefect/logging/handlers.py:248-301]().

**Sources:** [src/prefect/logging/handlers.py:67-301]()

## Formatters and Highlighters

### `PrefectFormatter`
Dynamically switches log formats based on the logger name. Logs from `prefect.flow_runs` use the `flow_run_fmt`, while `prefect.task_runs` use `task_run_fmt`. It supports standard Python logging styles (`%`, `{`, `$`) [src/prefect/logging/formatters.py:99-157]().

### `JsonFormatter`
Serializes log records to JSON for structured logging. It includes a fallback mechanism (`_make_record_serializable`) that replaces non-serializable objects (like websocket connections) with placeholder strings to prevent serialization errors [src/prefect/logging/formatters.py:19-97]().

### `PrefectConsoleHighlighter`
Applies styles to console output via several sub-highlighters:
- **`LevelHighlighter`**: Styles DEBUG, INFO, WARNING, ERROR, and CRITICAL [src/prefect/logging/highlighters.py:6-17]().
- **`UrlHighlighter`**: Styles web (http/https/ws/wss) and local (file) URLs [src/prefect/logging/highlighters.py:19-27]().
- **`NameHighlighter`**: Styles flow and task names using regex lookbehinds [src/prefect/logging/highlighters.py:29-41]().
- **`StateHighlighter`**: Styles `StateType` values and "Cached" states [src/prefect/logging/highlighters.py:43-52]().

**Sources:** [src/prefect/logging/formatters.py:19-157](), [src/prefect/logging/highlighters.py:1-64]()

## Print Redirection

Prefect can redirect standard Python `print` statements to the Prefect logger. This is typically configured via the `log_prints` parameter on the `@flow` or `@task` decorators [src/prefect/logging/loggers.py:285-287]().

- **`patch_print`**: A context manager that replaces `sys.stdout` with a `StringIO` proxy or redirects the `print` call directly to the run logger [src/prefect/logging/loggers.py:285-307]().

**Sources:** [src/prefect/logging/loggers.py:285-307]()

## Summary of Logging Entities

| Code Entity | Responsibility |
| :--- | :--- |
| `get_run_logger` | Retrieves a `PrefectLogAdapter` with current run metadata [src/prefect/logging/loggers.py:101](). |
| `APILogWorker` | Batches log dictionaries and calls `client.create_logs` [src/prefect/logging/handlers.py:67](). |
| `APILogHandler` | Standard logging handler that prepares records for the API [src/prefect/logging/handlers.py:113](). |
| `PrefectFormatter` | Implements conditional formatting for flows vs tasks [src/prefect/logging/formatters.py:99](). |
| `JsonFormatter` | Formats records as JSON with GCP severity compatibility [src/prefect/logging/formatters.py:56](). |
| `PrefectConsoleHighlighter` | Orchestrates Rich regex highlighting for console logs [src/prefect/logging/highlighters.py:54](). |

**Sources:** [src/prefect/logging/loggers.py:101](), [src/prefect/logging/handlers.py:67-113](), [src/prefect/logging/formatters.py:56-99](), [src/prefect/logging/highlighters.py:54]()

---

# Page: Bundles and Assets

# Bundles and Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README.md](README.md)
- [client/INFO.md](client/INFO.md)
- [client/README.md](client/README.md)
- [client/build_client.sh](client/build_client.sh)
- [client/client_deploy.py](client/client_deploy.py)
- [client/client_flow.py](client/client_flow.py)
- [client/pyproject.toml](client/pyproject.toml)
- [docs/v3/resources/recipes.mdx](docs/v3/resources/recipes.mdx)
- [pyproject.toml](pyproject.toml)
- [scripts/all_links_should_be_ok.py](scripts/all_links_should_be_ok.py)
- [scripts/wait-for-server.py](scripts/wait-for-server.py)
- [src/prefect/__init__.py](src/prefect/__init__.py)
- [src/prefect/_experimental/bundles/__init__.py](src/prefect/_experimental/bundles/__init__.py)
- [src/prefect/_experimental/bundles/execute.py](src/prefect/_experimental/bundles/execute.py)
- [src/prefect/_internal/compatibility/deprecated.py](src/prefect/_internal/compatibility/deprecated.py)
- [src/prefect/assets/__init__.py](src/prefect/assets/__init__.py)
- [src/prefect/assets/core.py](src/prefect/assets/core.py)
- [src/prefect/assets/materialize.py](src/prefect/assets/materialize.py)
- [src/prefect/bundles/_file_collector.py](src/prefect/bundles/_file_collector.py)
- [src/prefect/client/schemas/schedules.py](src/prefect/client/schemas/schedules.py)
- [src/prefect/deployments/__init__.py](src/prefect/deployments/__init__.py)
- [src/prefect/deployments/flow_runs.py](src/prefect/deployments/flow_runs.py)
- [src/prefect/flow_runs.py](src/prefect/flow_runs.py)
- [src/prefect/main.py](src/prefect/main.py)
- [src/prefect/server/api/_ui_static.py](src/prefect/server/api/_ui_static.py)
- [src/prefect/server/api/server.py](src/prefect/server/api/server.py)
- [src/prefect/server/schemas/schedules.py](src/prefect/server/schemas/schedules.py)
- [src/prefect/server/utilities/server.py](src/prefect/server/utilities/server.py)
- [src/prefect/telemetry/run_telemetry.py](src/prefect/telemetry/run_telemetry.py)
- [src/prefect/types/__init__.py](src/prefect/types/__init__.py)
- [src/prefect/types/_datetime.py](src/prefect/types/_datetime.py)
- [src/prefect/types/names.py](src/prefect/types/names.py)
- [src/prefect/utilities/filesystem/__init__.py](src/prefect/utilities/filesystem/__init__.py)
- [tests/_experimental/bundles/test_bundles.py](tests/_experimental/bundles/test_bundles.py)
- [tests/_experimental/bundles/test_execute.py](tests/_experimental/bundles/test_execute.py)
- [tests/_internal/compatibility/test_deprecated.py](tests/_internal/compatibility/test_deprecated.py)
- [tests/cli/deployment/test_deployment_run.py](tests/cli/deployment/test_deployment_run.py)
- [tests/client/schemas/test_schedules.py](tests/client/schemas/test_schedules.py)
- [tests/deployment/test_flow_runs.py](tests/deployment/test_flow_runs.py)
- [tests/events/client/test_events_schema.py](tests/events/client/test_events_schema.py)
- [tests/events/server/test_events_counts.py](tests/events/server/test_events_counts.py)
- [tests/experimental/test_bundles.py](tests/experimental/test_bundles.py)
- [tests/server/api/test_pagination.py](tests/server/api/test_pagination.py)
- [tests/server/api/test_server.py](tests/server/api/test_server.py)
- [tests/server/orchestration/api/test_run_history.py](tests/server/orchestration/api/test_run_history.py)
- [tests/server/schemas/test_schedules.py](tests/server/schemas/test_schedules.py)
- [tests/server/utilities/test_server.py](tests/server/utilities/test_server.py)
- [tests/telemetry/test_run_telemetry.py](tests/telemetry/test_run_telemetry.py)
- [tests/test_assets.py](tests/test_assets.py)
- [tests/test_datetime.py](tests/test_datetime.py)
- [tests/test_flow_runs.py](tests/test_flow_runs.py)
- [tests/test_infrastructure_bound_flow.py](tests/test_infrastructure_bound_flow.py)
- [tests/test_types.py](tests/test_types.py)
- [tests/typesafety/test_automations.yml](tests/typesafety/test_automations.yml)
- [tests/typesafety/test_flows.yml](tests/typesafety/test_flows.yml)
- [tests/typesafety/test_tasks.yml](tests/typesafety/test_tasks.yml)
- [uv.lock](uv.lock)

</details>



This page details Prefect's Bundles and Assets systems. The Bundles system, now generally available in `prefect.bundles`, provides a mechanism for packaging flow code and its dependencies into distributable zip archives. This enables consistent and reproducible execution of flows across different environments. The Assets system, available in `prefect.assets`, focuses on data lineage and tracking data artifacts produced by flows using the `@materialize` decorator, `AssetProperties`, and `AssetContext`.

## Bundles

Prefect Bundles offer a robust way to package and execute Prefect flows, ensuring that all necessary code and dependencies are self-contained and portable. This system is particularly useful for deploying flows to environments where direct access to the source code repository might be limited or where a consistent execution environment is crucial.

### Bundle Creation and Structure

A Prefect Bundle is essentially a zip archive containing the flow's source code and its Python dependencies. The core components involved in creating and managing bundles are:

*   **`FileCollector`**: This utility is responsible for gathering the necessary files from the local filesystem. It can include specific files, directories, and exclude others based on patterns.
*   **`ZipBuilder`**: This class takes the collected files and packages them into a zip archive. It also handles the inclusion of a `requirements.txt` file, which lists the Python dependencies needed for the flow to run.

The bundle creation process typically involves:
1.  Identifying the flow's entrypoint and associated Python files.
2.  Collecting these files along with any other required assets.
3.  Generating a `requirements.txt` file based on the flow's dependencies.
4.  Zipping all these components into a single archive.

#### `FileCollector`

The `FileCollector` [src/prefect/bundles/_file_collector.py]() is a utility class designed to identify and collect files for inclusion in a bundle. It supports:
*   **Inclusion patterns**: Specify files or directories to include.
*   **Exclusion patterns**: Specify files or directories to exclude.
*   **Root directory**: The base directory from which files are collected.

```python
# Example usage of FileCollector
from prefect.bundles._file_collector import FileCollector
from pathlib import Path

# Assuming a project structure like:
# my_project/
# ├── flows/
# │   └── my_flow.py
# ├── utils/
# │   └── helper.py
# └── requirements.txt

project_root = Path("my_project")
collector = FileCollector(
    include=["flows/", "utils/helper.py", "requirements.txt"],
    exclude=["*.pyc", "__pycache__"],
    root=project_root
)
collected_files = collector.collect()
# collected_files would be a dictionary mapping relative paths to file contents
```
Sources: [src/prefect/bundles/_file_collector.py]()

#### `ZipBuilder`

The `ZipBuilder` [src/prefect/_experimental/bundles/__init__.py]() is responsible for creating the actual zip archive. It takes the collected files and an optional `requirements.txt` content, then generates a zip file.

```python
# Example usage of ZipBuilder
from prefect._experimental.bundles import ZipBuilder
from pathlib import Path

# Assuming 'collected_files' is from FileCollector
# and 'requirements_content' is a string of dependencies

builder = ZipBuilder(
    entrypoint="flows/my_flow.py:my_flow",
    collected_files=collected_files,
    requirements_content=requirements_content
)
zip_path = builder.build()
# zip_path will be the path to the created zip file
```
Sources: [src/prefect/_experimental/bundles/__init__.py]()

### Bundle Execution Lifecycle

The execution of a bundled flow involves several steps:

1.  **Upload**: The created zip bundle is uploaded to a storage location, typically a Prefect-compatible storage block (e.g., S3, GCS, Azure Blob Storage).
2.  **Download**: When a flow run is scheduled, the `BundleLauncher` downloads the zip bundle to the execution environment.
3.  **Extraction**: The bundle is extracted to a temporary directory.
4.  **Dependency Installation**: The `requirements.txt` file within the bundle is used to install Python dependencies. This often leverages `uv` for fast and reliable dependency resolution and installation [pyproject.toml:104]().
5.  **Execution**: The flow's entrypoint is invoked within the isolated environment.

#### `BundleLauncher`

The `BundleLauncher` [src/prefect/_experimental/bundles/execute.py]() is the component responsible for orchestrating the execution of a bundled flow. It handles downloading, extracting, and running the flow.

```python
# Conceptual usage of BundleLauncher
from prefect._experimental.bundles.execute import BundleLauncher
from prefect.client.schemas.actions import FlowRunCreate

# Assuming 'storage_path' points to the uploaded bundle
# and 'flow_run_create' is a FlowRunCreate object

launcher = BundleLauncher(
    storage_path="s3://my-bucket/my-flow-bundle.zip",
    entrypoint="flows/my_flow.py:my_flow"
)
# This would typically be called by a Prefect worker or agent
# launcher.execute_flow_run(flow_run_create)
```
Sources: [src/prefect/_experimental/bundles/execute.py]()

#### Bundle Execution Flow

The following diagram illustrates the lifecycle of a Prefect Bundle from creation to execution:

```mermaid
graph TD
    A[Developer writes Flow code] --> B{prefect bundle build};
    B --> C[FileCollector gathers files];
    C --> D[ZipBuilder creates .zip bundle];
    D --> E[Upload bundle to Storage Block];
    E --> F[Prefect Worker/Agent polls for Flow Runs];
    F --> G[BundleLauncher downloads bundle];
    G --> H[Extract bundle contents];
    H --> I[Install dependencies from requirements.txt (using uv)];
    I --> J[Execute flow entrypoint];
    J --> K[Flow Run completes];

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style D fill:#bbf,stroke:#333,stroke-width:2px
    style E fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#bbf,stroke:#333,stroke-width:2px
    style I fill:#bbf,stroke:#333,stroke-width:2px
    style J fill:#bbf,stroke:#333,stroke-width:2px
```
**Diagram: Prefect Bundle Lifecycle**
Sources: [src/prefect/_experimental/bundles/__init__.py](), [src/prefect/_experimental/bundles/execute.py](), [src/prefect/bundles/_file_collector.py](), [pyproject.toml:104]()

### `uv` Integration

Prefect Bundles leverage `uv` for efficient dependency management. `uv` is a fast Python package installer and resolver. When a bundle is executed, `uv` is used to create a virtual environment and install the dependencies specified in the `requirements.txt` file within the bundle. This ensures that the flow runs with the exact dependencies it was built with, preventing dependency conflicts and ensuring reproducibility. The `uv` dependency is specified in `pyproject.toml` under the `bundles` optional dependency group [pyproject.toml:104]().

Sources: [pyproject.toml:104](), [uv.lock:1-10]()

## Assets

The Prefect Assets system provides a way to track data lineage and manage data artifacts produced by flows and tasks. This is achieved through the `@materialize` decorator, `AssetProperties`, and `AssetContext`.

### `@materialize` Decorator

The `@materialize` decorator [src/prefect/assets/core.py]() is used to mark a function as producing a data asset. When a function decorated with `@materialize` is executed within a Prefect flow, Prefect automatically tracks metadata about the produced asset, including its key, type, and associated flow/task run.

```python
from prefect import flow
from prefect.assets import materialize, AssetProperties
from prefect.context import AssetContext

@materialize(
    key="my-data-asset",
    type="dataframe",
    description="A processed dataframe",
    properties=AssetProperties(
        schema_version="1.0",
        source_system="internal_etl"
    )
)
def process_data(input_path: str) -> dict:
    # Simulate data processing
    data = {"processed_rows": 100, "input_file": input_path}
    # Access asset context if needed
    current_asset_context = AssetContext.get()
    if current_asset_context:
        print(f"Materializing asset in flow run: {current_asset_context.flow_run_id}")
    return data

@flow
def data_pipeline():
    result = process_data("raw_data.csv")
    print(f"Materialized data: {result}")

if __name__ == "__main__":
    data_pipeline()
```
Sources: [src/prefect/assets/core.py]()

### `AssetProperties`

`AssetProperties` [src/prefect/assets/core.py]() allows attaching arbitrary key-value pairs as metadata to a materialized asset. This metadata can be used to store information relevant to the asset, such as schema versions, data sources, or quality metrics.

```python
from prefect.assets import AssetProperties

properties = AssetProperties(
    schema_version="1.0",
    source_system="internal_etl",
    data_quality_score=0.95
)
```
Sources: [src/prefect/assets/core.py]()

### `AssetContext`

The `AssetContext` [src/prefect/assets/core.py]() provides runtime information about the current asset materialization. It can be accessed within a `@materialize` decorated function to retrieve details like the associated flow run ID, task run ID, and asset key.

```python
from prefect.context import AssetContext

def my_materialization_function():
    context = AssetContext.get()
    if context:
        print(f"Asset Key: {context.asset_key}")
        print(f"Flow Run ID: {context.flow_run_id}")
        print(f"Task Run ID: {context.task_run_id}")
```
Sources: [src/prefect/assets/core.py]()

### Asset Tracking Flow

The following diagram illustrates how assets are tracked within Prefect:

```mermaid
graph TD
    A[Flow Definition] --> B{Function decorated with @materialize};
    B --> C[Flow Run Execution];
    C --> D[Call to @materialize function];
    D --> E[AssetContext is populated];
    E --> F[Function produces data artifact];
    F --> G[Prefect Server records Asset metadata];
    G --> H[Asset is visible in UI/API for lineage tracking];

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#bbf,stroke:#333,stroke-width:2px
    style E fill:#bbf,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#bbf,stroke:#333,stroke-width:2px
    style H fill:#f9f,stroke:#333,stroke-width:2px
```
**Diagram: Prefect Asset Tracking Flow**
Sources: [src/prefect/assets/core.py]()

---

# Page: Deployments and Orchestration

# Deployments and Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/commands/repro.md](.claude/commands/repro.md)
- [docs/v3/concepts/schedules.mdx](docs/v3/concepts/schedules.mdx)
- [docs/v3/how-to-guides/deployments/run-deployments.mdx](docs/v3/how-to-guides/deployments/run-deployments.mdx)
- [schemas/prefect.yaml.schema.json](schemas/prefect.yaml.schema.json)
- [scripts/generate_prefect_yaml_schema.py](scripts/generate_prefect_yaml_schema.py)
- [src/prefect/agent.py](src/prefect/agent.py)
- [src/prefect/cli/_prompts.py](src/prefect/cli/_prompts.py)
- [src/prefect/cli/concurrency_limit.py](src/prefect/cli/concurrency_limit.py)
- [src/prefect/cli/deploy/_actions.py](src/prefect/cli/deploy/_actions.py)
- [src/prefect/cli/deploy/_commands.py](src/prefect/cli/deploy/_commands.py)
- [src/prefect/cli/deploy/_config.py](src/prefect/cli/deploy/_config.py)
- [src/prefect/cli/deploy/_core.py](src/prefect/cli/deploy/_core.py)
- [src/prefect/cli/deploy/_models.py](src/prefect/cli/deploy/_models.py)
- [src/prefect/cli/deploy/_schedules.py](src/prefect/cli/deploy/_schedules.py)
- [src/prefect/cli/deployment.py](src/prefect/cli/deployment.py)
- [src/prefect/cli/dev.py](src/prefect/cli/dev.py)
- [src/prefect/cli/flow_run.py](src/prefect/cli/flow_run.py)
- [src/prefect/cli/task_run.py](src/prefect/cli/task_run.py)
- [src/prefect/deployments/base.py](src/prefect/deployments/base.py)
- [src/prefect/deployments/schedules.py](src/prefect/deployments/schedules.py)
- [src/prefect/exceptions.py](src/prefect/exceptions.py)
- [src/prefect/infrastructure/__init__.py](src/prefect/infrastructure/__init__.py)
- [src/prefect/infrastructure/base.py](src/prefect/infrastructure/base.py)
- [src/prefect/workers/__init__.py](src/prefect/workers/__init__.py)
- [src/prefect/workers/block.py](src/prefect/workers/block.py)
- [src/prefect/workers/cloud.py](src/prefect/workers/cloud.py)
- [tests/cli/deploy/test_deploy_actions.py](tests/cli/deploy/test_deploy_actions.py)
- [tests/cli/deploy/test_deploy_versioning.py](tests/cli/deploy/test_deploy_versioning.py)
- [tests/cli/deploy/test_format_validation_error.py](tests/cli/deploy/test_format_validation_error.py)
- [tests/cli/deploy/test_prefect_yaml_schema.py](tests/cli/deploy/test_prefect_yaml_schema.py)
- [tests/cli/deploy/test_schedule_config.py](tests/cli/deploy/test_schedule_config.py)
- [tests/cli/deployment/test_deployment_cli.py](tests/cli/deployment/test_deployment_cli.py)
- [tests/cli/test_deploy.py](tests/cli/test_deploy.py)
- [tests/cli/test_dev.py](tests/cli/test_dev.py)
- [tests/cli/test_flow_run.py](tests/cli/test_flow_run.py)
- [tests/cli/test_task_run.py](tests/cli/test_task_run.py)
- [tests/deployment/test_base.py](tests/deployment/test_base.py)
- [tests/deployment/test_schedules.py](tests/deployment/test_schedules.py)
- [tests/test-projects/flows/uses_block.py](tests/test-projects/flows/uses_block.py)
- [tests/test_versioning.py](tests/test_versioning.py)

</details>



This document explains how Prefect deployments enable scheduled and remote execution of flows through two orchestration patterns: local execution via `Runner` and distributed execution via `Worker` infrastructure. For information about defining flows and tasks themselves, see [Flows and Tasks](#3.1). For details on the execution engine that runs both approaches, see [Execution Engine and State Management](#3.2).

## Overview

Deployments are server-side representations of flows that package them for production execution. They enable:
- **Scheduled execution** via cron, interval, or rrule schedules [src/prefect/client/schemas/schedules.py:34-36]().
- **Remote triggering** through the API or CLI [src/prefect/cli/deployment.py:84-92]().
- **Event-based automation** through triggers and SLAs [src/prefect/cli/deploy/_triggers.py:23-26]().
- **Infrastructure provisioning** for distributed execution via workers [src/prefect/deployments/base.py:187-197]().

Prefect supports two orchestration architectures:
1. **Local orchestration** using `Runner` — flows execute as subprocesses on the machine running `serve()`.
2. **Distributed orchestration** using `Worker` — flows execute on provisioned infrastructure (Docker, Kubernetes, etc.) defined by Work Pools.

For details on configuration and schedules, see [Deployment Concepts](#4.1).

## Deployment Concepts

### The RunnerDeployment Class

The `RunnerDeployment` class represents a deployment configuration in the local orchestration model. It stores metadata including:
- `name`: deployment identifier.
- `flow_name`: the flow to execute.
- `schedules`: list of schedule objects [src/prefect/client/schemas/objects.py:100-102]().
- `parameters`: default parameter values for flow runs.
- `work_pool_name`: which work pool should execute runs (for distributed execution).
- `entrypoint`: path to the flow code.

Sources: [src/prefect/deployments/runner.py:125-179](), [src/prefect/cli/deploy/_models.py:43-87]()

### Project-Based Deployments

The `prefect deploy` CLI command uses `prefect.yaml` to manage project-level deployment configurations. This file defines:
- **Build steps**: Managing and building Docker images [src/prefect/deployments/base.py:69-74]().
- **Push steps**: Uploading projects to remote locations [src/prefect/deployments/base.py:78-87]().
- **Pull steps**: Instructions for cloning the project in remote execution environments [src/prefect/deployments/base.py:90-99]().

For details on `prefect.yaml` and deployment steps, see [Deployment Concepts](#4.1). For CLI usage, see [Deployment CLI](#4.4).

## Local Orchestration with Runner

The `Runner` is a lightweight polling component designed for local orchestration. It polls the Prefect API for scheduled flow runs and executes them as subprocesses. It can also manage remote code retrieval using `RunnerStorage` [src/prefect/runner/storage.py:72-120]().

### The serve() Pattern

The `serve()` function creates a `Runner` instance and starts the polling loop. It can manage multiple deployments simultaneously.

**Flow: serve() → Runner → Subprocess Execution**

```mermaid
graph TB
    subgraph "Runner_Lifecycle [src/prefect/runner/runner.py]"
        A["serve()"] --> B["Runner.start()"]
        B --> C["_run_scheduled_flow_runs()"]
    end
    
    subgraph "Polling_Mechanism [src/prefect/runner/_scheduled_run_poller.py]"
        C --> D["ScheduledRunPoller.get_scheduled_flow_runs()"]
        D --> E["Filter_by_deployment_ids"]
    end
    
    subgraph "Execution_Logic [src/prefect/runner/_flow_run_executor.py]"
        E --> F["FlowRunExecutor.execute_flow_run()"]
        F --> G["run_process()"]
        G --> H["python_-m_prefect.engine"]
    end
```
Sources: [src/prefect/runner/runner.py:149-227](), [src/prefect/runner/storage.py:101-105]()

For details on polling and subprocess management, see [Runner and Local Orchestration](#4.2).

## Distributed Execution with Workers

Workers provide a way to distribute flow runs across dynamic infrastructure. Unlike the Runner, Workers use **Work Pools** to bridge the gap between the Prefect API and specific infrastructure like Kubernetes or Docker.

### Work Pool Architecture

Work pools define the "how" and "where" of execution. Each work pool has a `base_job_template` that defines the schema for infrastructure configuration [tests/cli/test_deploy.py:188-206]().

**Work Pool → Worker → Infrastructure**

```mermaid
graph LR
    subgraph "Prefect_API_Entities"
        A["WorkPool [src/prefect/client/schemas/objects.py]"]
        B["WorkQueue [src/prefect/client/schemas/objects.py]"]
        C["FlowRun_(Scheduled)"]
    end
    
    subgraph "Worker_Process [src/prefect/workers/base.py]"
        D["BaseWorker.get_scheduled_flow_runs()"]
        E["BaseWorker._submit_run()"]
    end
    
    subgraph "Infrastructure_Provisioning"
        F["JobConfiguration.prepare_for_flow_run()"]
        G["Worker.run()"]
        H["Kubernetes/Docker/Process"]
    end
    
    A --> B
    B --> C
    C -.poll.-> D
    D --> E
    E --> F
    F --> G
    G --> H
```
Sources: [src/prefect/client/schemas/objects.py:33](), [src/prefect/cli/deploy/_core.py:120-150]()

For details on the base worker class and job templates, see [Workers and Work Pools](#4.3).

## Deployment Steps

Deployment steps are YAML representations of Python functions that execute during the deployment lifecycle (build, push, pull).

| Step Type | Common Functions | Purpose |
|-----------|------------------|---------|
| **Build** | `build_docker_image` | Creates environment for execution [src/prefect/cli/deploy/_core.py:163-165]() |
| **Pull** | `git_clone` | Retrieves code from remote VCS [src/prefect/deployments/steps/pull.py:109-118]() |
| **Pull** | `set_working_directory` | Configures execution context [src/prefect/deployments/steps/pull.py:25-41]() |
| **Utility**| `run_shell_script` | Executes arbitrary commands [src/prefect/deployments/steps/utility.py:27]() |

Sources: [src/prefect/deployments/steps/core.py:142-177](), [src/prefect/deployments/steps/pull.py:1-106]()

## Deployment CLI

The `prefect deploy` command is the primary entry point for managing deployments. It supports interactive initialization and configuration via recipes [src/prefect/deployments/base.py:119-145]().

| Command | Purpose |
|---------|---------|
| `deployment` | Manage deployments and deployment schedules [src/prefect/cli/deployment.py:86-92]() |
| `deployment inspect` | View details about a deployment [src/prefect/cli/deployment.py:140-152]() |
| `deployment run` | Create a flow run from a deployment [src/prefect/cli/deploy/_commands.py:1-100]() |
| `deployment schedule` | Manage deployment schedules [src/prefect/cli/deployment.py:94-99]() |
| `flow-run` | Interact with flow runs [src/prefect/cli/flow_run.py:54-60]() |
| `task-run` | Interact with task runs [src/prefect/cli/task_run.py:30-36]() |
| `concurrency-limit` | Manage task-level concurrency limits [src/prefect/cli/concurrency_limit.py:30-36]() |

For a full reference of commands, see [Deployment CLI](#4.4).
Sources: [src/prefect/cli/deployment.py:86-92](), [src/prefect/cli/flow_run.py:54-60](), [src/prefect/cli/task_run.py:30-36](), [src/prefect/cli/concurrency_limit.py:30-36]()

---

# Page: Deployment Concepts

# Deployment Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/commands/repro.md](.claude/commands/repro.md)
- [docs/v3/advanced/cancel-workflows.mdx](docs/v3/advanced/cancel-workflows.mdx)
- [docs/v3/api-ref/python/prefect-deployments-steps-utility.mdx](docs/v3/api-ref/python/prefect-deployments-steps-utility.mdx)
- [docs/v3/concepts/deployments.mdx](docs/v3/concepts/deployments.mdx)
- [docs/v3/concepts/schedules.mdx](docs/v3/concepts/schedules.mdx)
- [docs/v3/how-to-guides/deployments/deploy-via-python.mdx](docs/v3/how-to-guides/deployments/deploy-via-python.mdx)
- [docs/v3/how-to-guides/deployments/prefect-yaml.mdx](docs/v3/how-to-guides/deployments/prefect-yaml.mdx)
- [schemas/prefect.yaml.schema.json](schemas/prefect.yaml.schema.json)
- [scripts/generate_prefect_yaml_schema.py](scripts/generate_prefect_yaml_schema.py)
- [src/prefect/_internal/compatibility/deprecated.py](src/prefect/_internal/compatibility/deprecated.py)
- [src/prefect/_internal/retries.py](src/prefect/_internal/retries.py)
- [src/prefect/_internal/urls.py](src/prefect/_internal/urls.py)
- [src/prefect/assets/__init__.py](src/prefect/assets/__init__.py)
- [src/prefect/assets/core.py](src/prefect/assets/core.py)
- [src/prefect/assets/materialize.py](src/prefect/assets/materialize.py)
- [src/prefect/cli/_prompts.py](src/prefect/cli/_prompts.py)
- [src/prefect/cli/deploy/_actions.py](src/prefect/cli/deploy/_actions.py)
- [src/prefect/cli/deploy/_commands.py](src/prefect/cli/deploy/_commands.py)
- [src/prefect/cli/deploy/_config.py](src/prefect/cli/deploy/_config.py)
- [src/prefect/cli/deploy/_core.py](src/prefect/cli/deploy/_core.py)
- [src/prefect/cli/deploy/_models.py](src/prefect/cli/deploy/_models.py)
- [src/prefect/cli/deploy/_schedules.py](src/prefect/cli/deploy/_schedules.py)
- [src/prefect/client/schemas/schedules.py](src/prefect/client/schemas/schedules.py)
- [src/prefect/deployments/base.py](src/prefect/deployments/base.py)
- [src/prefect/deployments/schedules.py](src/prefect/deployments/schedules.py)
- [src/prefect/deployments/steps/__init__.py](src/prefect/deployments/steps/__init__.py)
- [src/prefect/deployments/steps/core.py](src/prefect/deployments/steps/core.py)
- [src/prefect/deployments/steps/pull.py](src/prefect/deployments/steps/pull.py)
- [src/prefect/deployments/steps/utility.py](src/prefect/deployments/steps/utility.py)
- [src/prefect/runner/_workspace_resolver.py](src/prefect/runner/_workspace_resolver.py)
- [src/prefect/runner/storage.py](src/prefect/runner/storage.py)
- [src/prefect/server/schemas/schedules.py](src/prefect/server/schemas/schedules.py)
- [src/prefect/server/utilities/server.py](src/prefect/server/utilities/server.py)
- [src/prefect/types/__init__.py](src/prefect/types/__init__.py)
- [src/prefect/types/_datetime.py](src/prefect/types/_datetime.py)
- [src/prefect/types/names.py](src/prefect/types/names.py)
- [tests/_internal/compatibility/test_deprecated.py](tests/_internal/compatibility/test_deprecated.py)
- [tests/_internal/test_retries.py](tests/_internal/test_retries.py)
- [tests/_internal/test_urls.py](tests/_internal/test_urls.py)
- [tests/cli/deploy/test_deploy_actions.py](tests/cli/deploy/test_deploy_actions.py)
- [tests/cli/deploy/test_deploy_versioning.py](tests/cli/deploy/test_deploy_versioning.py)
- [tests/cli/deploy/test_format_validation_error.py](tests/cli/deploy/test_format_validation_error.py)
- [tests/cli/deploy/test_prefect_yaml_schema.py](tests/cli/deploy/test_prefect_yaml_schema.py)
- [tests/cli/deploy/test_schedule_config.py](tests/cli/deploy/test_schedule_config.py)
- [tests/cli/deployment/test_deployment_run.py](tests/cli/deployment/test_deployment_run.py)
- [tests/cli/test_deploy.py](tests/cli/test_deploy.py)
- [tests/client/schemas/test_schedules.py](tests/client/schemas/test_schedules.py)
- [tests/deployment/test_base.py](tests/deployment/test_base.py)
- [tests/deployment/test_schedules.py](tests/deployment/test_schedules.py)
- [tests/deployment/test_steps.py](tests/deployment/test_steps.py)
- [tests/events/client/test_events_schema.py](tests/events/client/test_events_schema.py)
- [tests/events/server/test_events_counts.py](tests/events/server/test_events_counts.py)
- [tests/runner/test__workspace_resolver.py](tests/runner/test__workspace_resolver.py)
- [tests/runner/test_storage.py](tests/runner/test_storage.py)
- [tests/server/api/test_pagination.py](tests/server/api/test_pagination.py)
- [tests/server/orchestration/api/test_run_history.py](tests/server/orchestration/api/test_run_history.py)
- [tests/server/schemas/test_schedules.py](tests/server/schemas/test_schedules.py)
- [tests/server/utilities/test_server.py](tests/server/utilities/test_server.py)
- [tests/test-projects/flows/uses_block.py](tests/test-projects/flows/uses_block.py)
- [tests/test_assets.py](tests/test_assets.py)
- [tests/test_datetime.py](tests/test_datetime.py)
- [tests/test_types.py](tests/test_types.py)
- [tests/test_versioning.py](tests/test_versioning.py)
- [tests/utilities/test_processutils.py](tests/utilities/test_processutils.py)
- [tests/utilities/workspace_resolver_steps.py](tests/utilities/workspace_resolver_steps.py)

</details>





## Purpose and Scope

This document explains the core concepts of Prefect deployments: what they are, how they are configured, and the mechanisms used to package flows for production. A deployment is a server-side configuration that enables a flow to be scheduled, triggered remotely via the API or UI, and executed in various environments. This page covers the `prefect.yaml` configuration file, the `RunnerDeployment` class, deployment actions (build, push, pull), and the relationship between deployments and infrastructure.

## What is a Deployment?

A deployment is a server-side representation of a flow that has been packaged with scheduling, parameterization, and infrastructure configuration. Unlike a flow definition (which is a Python function decorated with `@flow`), a deployment allows the flow to be:

- **Scheduled**: Executed automatically on a recurring schedule (cron, interval, or rrule) [src/prefect/client/schemas/schedules.py:1-42]().
- **Parameterized**: Run with predefined default parameter values [src/prefect/deployments/runner.py:187-189]().
- **Triggered remotely**: Invoked via the Prefect API, UI, or CLI without direct Python code execution.
- **Infrastructure-configured**: Associated with specific execution environments via work pools and job variables [src/prefect/deployments/runner.py:151-154]().

Each deployment is uniquely identified by the combination of its flow name and deployment name (e.g., `my-flow/production-deployment`).

Sources: [src/prefect/deployments/runner.py:125-189](), [src/prefect/flows.py:693-831]()

---

## Deployment Data Model

The following diagram illustrates the relationship between code entities and the deployment system.

### Code Entity Relationship
```mermaid
classDiagram
    class Flow {
        +str name
        +Callable fn
        +to_deployment() RunnerDeployment
        +serve()
    }
    
    class RunnerDeployment {
        +str name
        +str flow_name
        +str entrypoint
        +List~DeploymentScheduleCreate~ schedules
        +dict parameters
        +str work_pool_name
        +dict job_variables
        +apply()
    }
    
    class RunnerStorage {
        <<interface>>
        +pull_code()
        +to_pull_step()
    }

    class GitRepository {
        +str url
        +str branch
        +pull_code()
    }
    
    Flow "1" -- "n" RunnerDeployment : creates
    RunnerDeployment "1" -- "0..1" RunnerStorage : uses
    RunnerStorage <|-- GitRepository : implements
    RunnerDeployment "1" -- "n" DeploymentScheduleCreate : contains
```
Sources: [src/prefect/flows.py:693-831](), [src/prefect/deployments/runner.py:125-250](), [src/prefect/runner/storage.py:73-120]()

---

## The `prefect.yaml` Configuration

The `prefect.yaml` file is the standard way to manage multiple deployments and their build/push/pull lifecycles. It is typically initialized via `prefect init` [docs/v3/how-to-guides/deployments/prefect-yaml.mdx:11-13]().

### Structure of `prefect.yaml`

```yaml
# generic metadata
prefect-version: null
name: null

# preparation steps
build: null
push: null

# runtime steps
pull: null

# deployment configurations
deployments:
- # base metadata
  name: null
  version: null
  tags: []
  description: null

  # flow-specific fields
  entrypoint: null
  parameters: {}

  # infra-specific fields
  work_pool:
    name: null
    work_queue_name: null
    job_variables: {}
```
Sources: [src/prefect/deployments/base.py:26-116](), [docs/v3/how-to-guides/deployments/prefect-yaml.mdx:47-79]()

### Deployment Actions (Steps)

Deployment actions control the lifecycle of a deployment. Each action consists of a list of "steps" executed in sequence [docs/v3/how-to-guides/deployments/prefect-yaml.mdx:95-109]().

1.  **Build**: Steps to prepare artifacts, such as building Docker images [docs/v3/how-to-guides/deployments/prefect-yaml.mdx:123-159]().
2.  **Push**: Steps to upload artifacts to remote locations (e.g., Docker registries, S3) [src/prefect/deployments/base.py:77-87]().
3.  **Pull**: **Required.** Defines how the execution environment retrieves the code. Common steps include `git_clone` and `set_working_directory` [src/prefect/deployments/steps/pull.py:108-118](), [src/prefect/deployments/steps/pull.py:25-41]().

Steps are executed by `run_step` and `run_steps` functions, which resolve block references and environment variables before execution [src/prefect/deployments/steps/core.py:142-177](), [tests/deployment/test_steps.py:51-139]().

---

## The RunnerDeployment Class

`RunnerDeployment` is the primary Python class for managing deployments programmatically. It is used by `flow.to_deployment()` to convert a flow into a deployable entity [src/prefect/flows.py:693-831]().

### Key Attributes Table

| Attribute | Type | Purpose |
|-----------|------|---------|
| `name` | `str` | Deployment identifier (unique per flow) [src/prefect/deployments/runner.py:133]() |
| `entrypoint` | `str` | Path to flow code (e.g., `path/to/file.py:flow_func`) [src/prefect/deployments/runner.py:141]() |
| `schedules` | `List` | List of `DeploymentScheduleCreate` objects [src/prefect/deployments/runner.py:144]() |
| `work_pool_name`| `str` | The work pool to poll this deployment [src/prefect/deployments/runner.py:151]() |
| `job_variables` | `dict` | Overrides for the work pool's job template [src/prefect/deployments/runner.py:154]() |
| `parameters` | `dict` | Default values for flow parameters [src/prefect/deployments/runner.py:187]() |

Sources: [src/prefect/deployments/runner.py:125-250]()

---

## Deployment Storage

Prefect uses `RunnerStorage` to abstract how code is retrieved.

### Implementation Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Git Repository"]
        B["Local Folder"]
        C["S3/Cloud Storage"]
    end

    subgraph "Code Entity Space (src/prefect/runner/storage.py)"
        A --> GitRepo["GitRepository class"]
        B --> LocalSt["LocalStorage class"]
        C --> RemoteSt["RemoteStorage class"]
    end

    GitRepo -- "pull_code()" --> Execute["Subprocess: git clone"]
    LocalSt -- "pull_code()" --> NoOp["No-op (Local Path)"]
    RemoteSt -- "pull_code()" --> Fsspec["fsspec.get()"]
```
Sources: [src/prefect/runner/storage.py:159-201](), [src/prefect/runner/storage.py:73-120](), [tests/runner/test_storage.py:43-100]()

The `GitRepository` class handles authentication by formatting URLs with credentials from blocks like `GitCredentials` or provider-specific blocks that implement `_GitCredentialsFormatter` (e.g., `GitLabCredentials`) [src/prefect/runner/storage.py:121-158](), [tests/runner/test_storage.py:118-163]().

---

## Deployment Lifecycle and CLI

### The `deploy` Command
The `prefect deploy` command orchestrates the deployment process by:
1.  Loading configuration from `prefect.yaml` [src/prefect/cli/deploy/_core.py:72-82]().
2.  Executing `build` steps [src/prefect/cli/deploy/_core.py:89]().
3.  Executing `push` steps [src/prefect/cli/deploy/_core.py:90]().
4.  Registering the deployment with the Prefect API via `RunnerDeployment.apply()` [src/prefect/deployments/runner.py:724-962]().

### Initialization and Recipes
`initialize_project` creates the base structure. It can use "recipes" (e.g., `docker`, `git`, `local`) to pre-populate `prefect.yaml` based on the environment [src/prefect/deployments/base.py:148-208]().

### Interactive Prompts
The CLI uses `prefect.cli._prompts` to gather missing information during deployment, such as searching for flow functions or configuring schedules [src/prefect/cli/_prompts.py:74-107](), [src/prefect/cli/_prompts.py:109-118]().

Sources: [src/prefect/deployments/base.py:119-145](), [tests/cli/test_deploy.py:93-121](), [src/prefect/cli/deploy/_core.py:67-161]()

---

## Relationship to Infrastructure

Deployments bridge flow code and execution infrastructure through **Work Pools**.

1.  **Job Variables**: Deployments provide `job_variables` that are injected into the work pool's `base_job_template` [src/prefect/deployments/runner.py:154]().
2.  **Pull Steps**: The `pull` action defined in the deployment is transmitted to the worker. The worker executes these steps (e.g., `git_clone`) within the dynamically provisioned infrastructure before starting the flow run [src/prefect/deployments/steps/pull.py:109-118]().
3.  **Runner Polling**: The `Runner` or `Worker` polls for scheduled runs. `Runner.add_flow()` explicitly assigns work pool and work queue names to signal whether a deployment should be managed by the runner or a remote worker [src/prefect/runner/AGENTS.md:88-90]().

Sources: [src/prefect/deployments/runner.py:147-154](), [src/prefect/runner/AGENTS.md:1-27](), [src/prefect/cli/deploy/_core.py:120-150]()

---

# Page: Runner and Local Orchestration

# Runner and Local Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/AGENTS.md](client/AGENTS.md)
- [docs/v3/how-to-guides/cloud/manage-users/configure-sso.mdx](docs/v3/how-to-guides/cloud/manage-users/configure-sso.mdx)
- [docs/v3/how-to-guides/deployment_infra/docker.mdx](docs/v3/how-to-guides/deployment_infra/docker.mdx)
- [docs/v3/how-to-guides/deployments/store-flow-code.mdx](docs/v3/how-to-guides/deployments/store-flow-code.mdx)
- [src/integrations/AGENTS.md](src/integrations/AGENTS.md)
- [src/prefect/AGENTS.md](src/prefect/AGENTS.md)
- [src/prefect/_internal/retries.py](src/prefect/_internal/retries.py)
- [src/prefect/_internal/urls.py](src/prefect/_internal/urls.py)
- [src/prefect/blocks/AGENTS.md](src/prefect/blocks/AGENTS.md)
- [src/prefect/cli/AGENTS.md](src/prefect/cli/AGENTS.md)
- [src/prefect/cli/config.py](src/prefect/cli/config.py)
- [src/prefect/cli/profile.py](src/prefect/cli/profile.py)
- [src/prefect/client/AGENTS.md](src/prefect/client/AGENTS.md)
- [src/prefect/context.py](src/prefect/context.py)
- [src/prefect/deployments/AGENTS.md](src/prefect/deployments/AGENTS.md)
- [src/prefect/deployments/deployments.py](src/prefect/deployments/deployments.py)
- [src/prefect/deployments/runner.py](src/prefect/deployments/runner.py)
- [src/prefect/deployments/steps/__init__.py](src/prefect/deployments/steps/__init__.py)
- [src/prefect/deployments/steps/core.py](src/prefect/deployments/steps/core.py)
- [src/prefect/deployments/steps/pull.py](src/prefect/deployments/steps/pull.py)
- [src/prefect/engine.py](src/prefect/engine.py)
- [src/prefect/events/AGENTS.md](src/prefect/events/AGENTS.md)
- [src/prefect/flows.py](src/prefect/flows.py)
- [src/prefect/futures.py](src/prefect/futures.py)
- [src/prefect/runner/AGENTS.md](src/prefect/runner/AGENTS.md)
- [src/prefect/runner/__init__.py](src/prefect/runner/__init__.py)
- [src/prefect/runner/_event_emitter.py](src/prefect/runner/_event_emitter.py)
- [src/prefect/runner/_flow_resolver.py](src/prefect/runner/_flow_resolver.py)
- [src/prefect/runner/_limit_manager.py](src/prefect/runner/_limit_manager.py)
- [src/prefect/runner/_workspace_resolver.py](src/prefect/runner/_workspace_resolver.py)
- [src/prefect/runner/_workspace_starter.py](src/prefect/runner/_workspace_starter.py)
- [src/prefect/runner/runner.py](src/prefect/runner/runner.py)
- [src/prefect/runner/server.py](src/prefect/runner/server.py)
- [src/prefect/runner/storage.py](src/prefect/runner/storage.py)
- [src/prefect/server/AGENTS.md](src/prefect/server/AGENTS.md)
- [src/prefect/settings/models/runner.py](src/prefect/settings/models/runner.py)
- [src/prefect/tasks.py](src/prefect/tasks.py)
- [src/prefect/testing/AGENTS.md](src/prefect/testing/AGENTS.md)
- [tests/AGENTS.md](tests/AGENTS.md)
- [tests/_internal/test_retries.py](tests/_internal/test_retries.py)
- [tests/_internal/test_urls.py](tests/_internal/test_urls.py)
- [tests/cli/test_config.py](tests/cli/test_config.py)
- [tests/cli/test_profile.py](tests/cli/test_profile.py)
- [tests/deployment/test_steps.py](tests/deployment/test_steps.py)
- [tests/fixtures/AGENTS.md](tests/fixtures/AGENTS.md)
- [tests/runner/test__event_emitter.py](tests/runner/test__event_emitter.py)
- [tests/runner/test__workspace_resolver.py](tests/runner/test__workspace_resolver.py)
- [tests/runner/test__workspace_starter.py](tests/runner/test__workspace_starter.py)
- [tests/runner/test_runner.py](tests/runner/test_runner.py)
- [tests/runner/test_storage.py](tests/runner/test_storage.py)
- [tests/test_context.py](tests/test_context.py)
- [tests/test_flows.py](tests/test_flows.py)
- [tests/test_futures.py](tests/test_futures.py)
- [tests/test_tasks.py](tests/test_tasks.py)
- [tests/utilities/workspace_resolver_steps.py](tests/utilities/workspace_resolver_steps.py)
- [ui-v2/src/components/AGENTS.md](ui-v2/src/components/AGENTS.md)

</details>



## Purpose and Scope

This document describes the **Runner** system, which provides local orchestration for Prefect deployments. The Runner component manages the execution of scheduled flow runs by polling the Prefect API and executing flows in local subprocesses. This system includes specialized components for subprocess management, context serialization, scheduled run polling, and state proposal.

For information about creating deployments that can be served by a Runner, see [Deployment Concepts](#4.1). For details on the worker-based architecture, see [Workers and Work Pools](#4.3).

## Overview

The Runner is responsible for executing flow runs for one or more deployments on a single machine. It provides a lightweight alternative to the Worker/Work Pool architecture when distributed execution is not required.

**Key components:**
- **ScheduledRunPoller**: Periodically queries the Prefect API for scheduled flow runs [src/prefect/runner/_scheduled_run_poller.py:15-102]().
- **FlowRunExecutor**: Orchestrates the submission and execution of flow runs [src/prefect/runner/_flow_run_executor.py:22-145]().
- **StateProposer**: Handles proposing state changes to the Prefect API [src/prefect/runner/_state_proposer.py:12-45]().
- **ProcessManager**: Tracks and manages local subprocesses [src/prefect/runner/_process_manager.py:18-85]().
- **ControlChannel**: Provides a communication bridge between the Runner and the execution subprocess [src/prefect/runner/_control_channel.py:15-110]().

Sources: [src/prefect/runner/runner.py:1-33](), [src/prefect/runner/runner.py:174-261]()

### Architecture Diagram: Code Entity Space

This diagram maps the natural language components to their specific implementation classes and methods within the `prefect.runner` package.

```mermaid
graph TD
    subgraph "Runner Core"
        Runner["Runner (prefect.runner.runner.Runner)"]
        Registry["DeploymentRegistry (prefect.runner._deployment_registry.DeploymentRegistry)"]
        Poller["ScheduledRunPoller (prefect.runner._scheduled_run_poller.ScheduledRunPoller)"]
        Executor["FlowRunExecutor (prefect.runner._flow_run_executor.FlowRunExecutor)"]
    end

    subgraph "Execution Components"
        Starter["ProcessStarter (prefect.runner._flow_run_executor.ProcessStarter)"]
        ProcMgr["ProcessManager (prefect.runner._process_manager.ProcessManager)"]
        Control["ControlChannel (prefect.runner._control_channel.ControlChannel)"]
        StateProp["StateProposer (prefect.runner._state_proposer.StateProposer)"]
    end

    subgraph "Subprocess Space"
        EngineMain["engine.py __main__"]
        RunFlow["run_flow() (prefect.flow_engine.run_flow)"]
    end

    Runner --> Registry
    Runner --> Poller
    Poller -- "Polls API" --> Poller
    Poller -- "Triggers" --> Executor
    Executor --> Starter
    Starter --> ProcMgr
    Starter --> Control
    Executor --> StateProp

    ProcMgr -- "Spawns" --> EngineMain
    EngineMain --> RunFlow
```

Sources: [src/prefect/runner/runner.py:112-122](), [src/prefect/runner/runner.py:174-261](), [src/prefect/engine.py:134-182]()

## Runner Class Implementation

The `Runner` class [src/prefect/runner/runner.py:174-261]() is the central orchestrator for local execution.

### Key Initialization Parameters
The Runner is configured with several orchestration-specific settings [src/prefect/runner/runner.py:175-203]():
- `query_seconds`: Polling frequency for scheduled runs (defaults to `PREFECT_RUNNER_POLL_FREQUENCY`).
- `prefetch_seconds`: How far into the future to prefetch runs (default 10s).
- `limit`: Maximum number of concurrent flow runs (defaults to `PREFECT_RUNNER_PROCESS_LIMIT`).
- `webserver`: Whether to start a health check server [src/prefect/runner/server.py:15-45]().

### Local Orchestration Lifecycle
When a Runner starts, it begins several concurrent service loops [src/prefect/runner/runner.py:464-608]():
1. **Work Polling**: `_get_and_submit_flow_runs` polls the API for work [src/prefect/runner/runner.py:648-770]().
2. **Storage Sync**: `_update_local_deployments` updates code from remote storage [src/prefect/runner/runner.py:1335-1403]().
3. **Crash Detection**: `_check_for_crashed_flow_runs` monitors PIDs [src/prefect/runner/runner.py:1241-1333]().

Sources: [src/prefect/runner/runner.py:174-261](), [src/prefect/runner/runner.py:464-608]()

## Flow Run Execution and Subprocess Management

### Subprocess Execution Flow
The execution of a flow run follows a strict sequence to ensure context is preserved and the process is tracked.

```mermaid
sequenceDiagram
    participant R as Runner
    participant E as FlowRunExecutor
    participant S as ProcessStarter
    participant C as ControlChannel
    participant P as Subprocess (engine.py)

    R->>E: execute_flow_run(flow_run)
    E->>S: start(flow_run)
    S->>C: setup()
    S->>P: run_process(python -m prefect.engine)
    Note over P: Subprocess Starts
    P->>P: configure_from_env()
    P->>P: load_flow_run()
    P->>P: run_flow()
    P-->>S: Exit Code
    S->>C: teardown()
    E->>R: ProcessWorkerResult
```

Sources: [src/prefect/runner/runner.py:783-979](), [src/prefect/engine.py:134-182](), [src/prefect/runner/_starter_direct.py:25-85]()

### Context Serialization
To maintain the orchestration environment within the subprocess, Prefect serializes the current execution context. The `serialize_context` function [src/prefect/context.py:112-143]() captures:
- `flow_run_context`
- `task_run_context`
- `settings_context` (Current profiles and settings)
- `deployment_id` and parameters

The subprocess then uses `hydrated_context` [src/prefect/context.py:147-207]() to restore these values, ensuring that `get_run_logger()` and other context-dependent APIs work correctly in the local process [src/prefect/context.py:86-109]().

Sources: [src/prefect/context.py:112-143](), [src/prefect/context.py:147-207]()

### Subprocess Entrypoint: engine.py
The `prefect.engine` module serves as the entrypoint for all local flow run subprocesses [src/prefect/engine.py:134-182]().

**Key Responsibilities:**
- **Signal Handling**: Uses `handle_engine_signals` context manager to catch `Abort`, `Pause`, and `TerminationSignal` from the orchestrator [src/prefect/engine.py:61-132]().
- **Flow Loading**: Dynamically imports the flow code based on the `FlowRun` metadata [src/prefect/engine.py:165-171]().
- **Execution**: Calls `run_flow` and handles result driving for async/generator flows [src/prefect/engine.py:35-59]().

Sources: [src/prefect/engine.py:35-182]()

## Orchestration Components

### ScheduledRunPoller
The poller [src/prefect/runner/_scheduled_run_poller.py:15-102]() is responsible for identifying work. It queries the API for flow runs in a `Scheduled` state that belong to deployments tracked by the Runner. It uses a prefetch window to ensure runs are submitted slightly before their scheduled start time [src/prefect/runner/runner.py:648-770]().

### StateProposer
The `StateProposer` (interface via `propose_state` [src/prefect/utilities/engine.py:140-141]()) is used by the Runner to transition flow runs through their lifecycle.
- **Pending to Running**: When the subprocess successfully starts.
- **Running to Completed/Failed**: Based on the subprocess exit code and engine results.
- **Running to Crashed**: If the `ProcessManager` detects the PID has disappeared [src/prefect/runner/runner.py:1241-1333]().

### ProcessManager
The `ProcessManager` [src/prefect/runner/_process_manager.py:18-85]() maintains the `_flow_run_process_map`, which associates `flow_run_id` with a local PID [src/prefect/runner/runner.py:144-147](). This map is critical for:
- **Cancellation**: Sending `SIGTERM` to the correct process when a cancellation event is received [src/prefect/runner/runner.py:1131-1239]().
- **Resource Limits**: Tracking how many slots are currently occupied against the Runner's `limit` [src/prefect/runner/runner.py:610-646]().

Sources: [src/prefect/runner/runner.py:610-646](), [src/prefect/runner/runner.py:1131-1239](), [src/prefect/runner/runner.py:1241-1333]()

## Serve and aserve

The `serve` [src/prefect/flows.py:1045-1167]() and `aserve` utilities are the primary user-facing interfaces for local orchestration. They perform the following steps:
1. Register the provided `RunnerDeployment` objects with the Prefect API [src/prefect/deployments/runner.py:465-545]().
2. Instantiate a `Runner` [src/prefect/runner/runner.py:174-261]().
3. Add the deployments to the Runner's registry [src/prefect/runner/_deployment_registry.py:20-85]().
4. Call `runner.start()` to begin the orchestration loops [src/prefect/runner/runner.py:464-608]().

Sources: [src/prefect/flows.py:1045-1167](), [src/prefect/deployments/runner.py:465-545](), [src/prefect/runner/runner.py:464-608]()

---

# Page: Workers and Work Pools

# Workers and Work Pools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/integrations/prefect-redis/prefect_redis/cleanup_queue.py](src/integrations/prefect-redis/prefect_redis/cleanup_queue.py)
- [src/integrations/prefect-redis/tests/test_cleanup_queue.py](src/integrations/prefect-redis/tests/test_cleanup_queue.py)
- [src/prefect/_internal/installation.py](src/prefect/_internal/installation.py)
- [src/prefect/_internal/lazy.py](src/prefect/_internal/lazy.py)
- [src/prefect/cli/_worker_utils.py](src/prefect/cli/_worker_utils.py)
- [src/prefect/cli/artifact.py](src/prefect/cli/artifact.py)
- [src/prefect/cli/global_concurrency_limit.py](src/prefect/cli/global_concurrency_limit.py)
- [src/prefect/cli/variable.py](src/prefect/cli/variable.py)
- [src/prefect/cli/work_pool.py](src/prefect/cli/work_pool.py)
- [src/prefect/cli/work_queue.py](src/prefect/cli/work_queue.py)
- [src/prefect/cli/worker.py](src/prefect/cli/worker.py)
- [src/prefect/infrastructure/provisioners/__init__.py](src/prefect/infrastructure/provisioners/__init__.py)
- [src/prefect/infrastructure/provisioners/cloud_run.py](src/prefect/infrastructure/provisioners/cloud_run.py)
- [src/prefect/infrastructure/provisioners/coiled.py](src/prefect/infrastructure/provisioners/coiled.py)
- [src/prefect/infrastructure/provisioners/container_instance.py](src/prefect/infrastructure/provisioners/container_instance.py)
- [src/prefect/infrastructure/provisioners/ecs.py](src/prefect/infrastructure/provisioners/ecs.py)
- [src/prefect/infrastructure/provisioners/modal.py](src/prefect/infrastructure/provisioners/modal.py)
- [src/prefect/server/api/artifacts.py](src/prefect/server/api/artifacts.py)
- [src/prefect/server/api/collections.py](src/prefect/server/api/collections.py)
- [src/prefect/server/api/collections_data/views/aggregate-worker-metadata.json](src/prefect/server/api/collections_data/views/aggregate-worker-metadata.json)
- [src/prefect/server/api/work_queues.py](src/prefect/server/api/work_queues.py)
- [src/prefect/server/api/workers.py](src/prefect/server/api/workers.py)
- [src/prefect/server/models/artifacts.py](src/prefect/server/models/artifacts.py)
- [src/prefect/server/models/work_queues.py](src/prefect/server/models/work_queues.py)
- [src/prefect/server/models/workers.py](src/prefect/server/models/workers.py)
- [src/prefect/server/services/__init__.py](src/prefect/server/services/__init__.py)
- [src/prefect/server/services/cleanup_reconciler.py](src/prefect/server/services/cleanup_reconciler.py)
- [src/prefect/server/utilities/worker_channel.py](src/prefect/server/utilities/worker_channel.py)
- [src/prefect/server/utilities/worker_channel_cleanup.py](src/prefect/server/utilities/worker_channel_cleanup.py)
- [src/prefect/server/worker_communication/cleanup_queue/__init__.py](src/prefect/server/worker_communication/cleanup_queue/__init__.py)
- [src/prefect/server/worker_communication/cleanup_queue/memory.py](src/prefect/server/worker_communication/cleanup_queue/memory.py)
- [src/prefect/workers/_cleanup.py](src/prefect/workers/_cleanup.py)
- [src/prefect/workers/_worker_channel/__init__.py](src/prefect/workers/_worker_channel/__init__.py)
- [src/prefect/workers/_worker_channel/_protocol.py](src/prefect/workers/_worker_channel/_protocol.py)
- [src/prefect/workers/_worker_channel/_state.py](src/prefect/workers/_worker_channel/_state.py)
- [src/prefect/workers/_worker_channel/_sync.py](src/prefect/workers/_worker_channel/_sync.py)
- [src/prefect/workers/_worker_channel/_transport.py](src/prefect/workers/_worker_channel/_transport.py)
- [src/prefect/workers/base.py](src/prefect/workers/base.py)
- [src/prefect/workers/process.py](src/prefect/workers/process.py)
- [src/prefect/workers/server.py](src/prefect/workers/server.py)
- [src/prefect/workers/utilities.py](src/prefect/workers/utilities.py)
- [tests/_internal/test_installation.py](tests/_internal/test_installation.py)
- [tests/_internal/test_lazy.py](tests/_internal/test_lazy.py)
- [tests/cli/test_artifact.py](tests/cli/test_artifact.py)
- [tests/cli/test_global_concurrency_limit.py](tests/cli/test_global_concurrency_limit.py)
- [tests/cli/test_prompts.py](tests/cli/test_prompts.py)
- [tests/cli/test_variable.py](tests/cli/test_variable.py)
- [tests/cli/test_work_pool.py](tests/cli/test_work_pool.py)
- [tests/cli/test_work_queues.py](tests/cli/test_work_queues.py)
- [tests/cli/test_worker.py](tests/cli/test_worker.py)
- [tests/fixtures/collections_registry.py](tests/fixtures/collections_registry.py)
- [tests/infrastructure/provisioners/test_cloud_run.py](tests/infrastructure/provisioners/test_cloud_run.py)
- [tests/infrastructure/provisioners/test_cloud_run_v2.py](tests/infrastructure/provisioners/test_cloud_run_v2.py)
- [tests/infrastructure/provisioners/test_coiled.py](tests/infrastructure/provisioners/test_coiled.py)
- [tests/infrastructure/provisioners/test_container_instance.py](tests/infrastructure/provisioners/test_container_instance.py)
- [tests/infrastructure/provisioners/test_ecs.py](tests/infrastructure/provisioners/test_ecs.py)
- [tests/infrastructure/provisioners/test_modal.py](tests/infrastructure/provisioners/test_modal.py)
- [tests/server/models/test_artifacts.py](tests/server/models/test_artifacts.py)
- [tests/server/models/test_workers.py](tests/server/models/test_workers.py)
- [tests/server/orchestration/api/test_work_queues.py](tests/server/orchestration/api/test_work_queues.py)
- [tests/server/orchestration/api/test_worker_channel_cleanup_dispatcher.py](tests/server/orchestration/api/test_worker_channel_cleanup_dispatcher.py)
- [tests/server/orchestration/api/test_worker_channel_cleanup_registry.py](tests/server/orchestration/api/test_worker_channel_cleanup_registry.py)
- [tests/server/orchestration/api/test_workers.py](tests/server/orchestration/api/test_workers.py)
- [tests/server/orchestration/api/worker_channel_cleanup_test_utils.py](tests/server/orchestration/api/worker_channel_cleanup_test_utils.py)
- [tests/server/utilities/test_worker_channel_observability.py](tests/server/utilities/test_worker_channel_observability.py)
- [tests/workers/test_base_worker.py](tests/workers/test_base_worker.py)
- [tests/workers/test_cleanup.py](tests/workers/test_cleanup.py)
- [tests/workers/test_process_worker.py](tests/workers/test_process_worker.py)
- [tests/workers/test_utilities.py](tests/workers/test_utilities.py)

</details>



## Purpose and Scope

This page documents Prefect's distributed execution architecture using workers and work pools. Workers are long-running processes that poll work pools for scheduled flow runs, provision infrastructure, and execute flows remotely. This architecture enables horizontal scaling and distributed orchestration across diverse environments ranging from local processes to cloud-native container services.

For local execution without workers, see **4.2 Runner and Local Orchestration**. For deployment configuration, see **4.1 Deployment Concepts**.

## Overview of Distributed Execution

Workers enable remote flow execution by separating the orchestration layer from the execution infrastructure. The core components include:

- **Work Pools**: Server-side abstractions that act as the primary interface for organizing and distributing work. They contain configuration templates for infrastructure.
- **Work Queues**: Prioritized sub-queues within work pools that allow fine-grained control over concurrency and run prioritization [src/prefect/cli/work_queue.py:27-33]().
- **Workers**: Lightweight, infrastructure-specific processes that poll work pools and "bring the infrastructure" to the flow run.
- **Job Configuration**: Templates defining how infrastructure should be provisioned for a specific work pool [src/prefect/workers/base.py:121-150]().

### Distributed Execution Data Flow

```mermaid
graph TB
    subgraph "Deployment & API"
        A["Flow.deploy()"] --> B["Deployment (with work_pool_name)"]
        B --> C["Prefect Server API"]
        C --> D["WorkPool (ORM)"]
        D --> E["WorkQueue (ORM)"]
    end
    
    subgraph "Worker Process [BaseWorker]"
        F["critical_service_loop()"] -- "polls every Ns" --> G["get_scheduled_flow_runs()"]
        G -- "HTTP POST /get_runs" --> C
        C -- "WorkerFlowRunResponse" --> G
        G --> H["BaseJobConfiguration.prepare_for_flow_run()"]
        H --> I["execute_flow_run()"]
    end
    
    subgraph "Infrastructure Execution"
        I --> J["provision_infrastructure()"]
        J --> K["Subprocess / Container / Cloud Task"]
        K --> L["prefect.engine execution"]
        L --> M["Flow Run Logic"]
    end
```

**Diagram: Distributed Execution Flow from Deployment to Infrastructure**
Sources: [src/prefect/workers/base.py:541-676](), [src/prefect/server/api/workers.py:64-67](), [src/prefect/workers/process.py:177-184]().

## Worker Architecture

### BaseWorker Abstract Class

The `BaseWorker` class in `src/prefect/workers/base.py` provides the foundational logic for all worker implementations. It manages the lifecycle of polling, heartbeats, and infrastructure preparation.

```mermaid
classDiagram
    class BaseWorker {
        <<abstract>>
        +str type
        +Type job_configuration
        +str work_pool_name
        +UUID worker_id
        +sync_with_backend() async
        +get_scheduled_flow_runs() async
        +execute_flow_run() async
        +run() async*
    }
    
    class ProcessWorker {
        +type: "process"
        +job_configuration: ProcessJobConfiguration
        +run() async
    }
    
    class BaseJobConfiguration {
        +str command
        +dict env
        +dict labels
        +from_template_and_values()
        +prepare_for_flow_run()
    }
    
    BaseWorker <|-- ProcessWorker
    BaseWorker ..> BaseJobConfiguration
```

**Diagram: Worker Class Hierarchy**
Sources: [src/prefect/workers/base.py:379-438](), [src/prefect/workers/process.py:129-135]().

### Worker Lifecycle and Communication

Workers maintain a persistent connection or high-frequency polling with the Prefect API. A key feature is the **Worker Channel**, which uses WebSockets for real-time communication between the worker and the server [src/prefect/server/api/workers.py:236-250]().

1.  **Initialization**: The worker validates the `PREFECT_API_URL` and initializes its identity [src/prefect/workers/base.py:440-470]().
2.  **Registration & Sync**: Through `sync_with_backend`, the worker registers itself with the server and ensures the target work pool exists (if `create_pool_if_not_found` is enabled) [src/prefect/workers/base.py:678-710]().
3.  **Heartbeats**: The worker sends periodic heartbeats to indicate it is active. If heartbeats stop, the server marks the worker as offline [src/prefect/workers/base.py:73-77]().
4.  **Flow Run Submission**: When a run is retrieved, the worker uses the `job_configuration` to template the environment and then calls `execute_flow_run` to launch the infrastructure [src/prefect/workers/base.py:580-610]().

Sources: [src/prefect/workers/base.py:440-792](), [src/prefect/server/api/workers.py:236-250]().

## Job Configuration and Templates

### BaseJobConfiguration

The `BaseJobConfiguration` class defines the schema for infrastructure provisioning. It handles the merging of base templates defined at the work pool level with specific overrides from a deployment [src/prefect/workers/base.py:121-150]().

-   **Templating**: Uses Jinja2-style syntax (e.g., `{{ ctx.flow_run.name }}`) to inject runtime metadata into infrastructure commands or environment variables [src/prefect/workers/base.py:146-148]().
-   **Validation**: Ensures that provided variables match the schema defined in the work pool's `base_job_template` [src/prefect/workers/base.py:184-204]().

### Infrastructure Provisioning Context

The `prepare_for_flow_run` method enriches the execution context by injecting:
-   **Environment Variables**: Such as `PREFECT_API_URL` and `PREFECT_FLOW_RUN_ID` [src/prefect/workers/base.py:313-317]().
-   **Labels**: Standardized labels for tracking resources, including `prefect.io/worker-name` and `prefect.io/work-pool-id` [src/prefect/workers/base.py:328-357]().

Sources: [src/prefect/workers/base.py:121-357]().

## Specific Worker Implementations

### Process Worker
The `ProcessWorker` executes flow runs as local subprocesses. It is the default for local distributed testing and simple use cases [src/prefect/workers/process.py:129-135]().
-   **Configuration**: Manages `working_dir` and `stream_output` [src/prefect/workers/process.py:60-63]().
-   **Execution**: Uses `anyio.open_process` to spawn the flow run engine [src/prefect/workers/process.py:174-184]().

### Cloud Provisioners
Prefect includes "Infrastructure Provisioners" that automate the setup of cloud resources required for specific work pool types.

| Provisioner | Cloud Service | Key Resources Created | File |
| :--- | :--- | :--- | :--- |
| `ECSProvisioner` | AWS ECS | Task Definitions, Clusters, IAM Roles | [src/prefect/infrastructure/provisioners/ecs.py]() |
| `CloudRunProvisioner` | GCP Cloud Run | Cloud Run Services, IAM Bindings | [src/prefect/infrastructure/provisioners/cloud_run.py]() |
| `ContainerInstanceProvisioner` | Azure ACI | Container Groups, Managed Identities | [src/prefect/infrastructure/provisioners/container_instance.py]() |

Sources: [src/prefect/infrastructure/provisioners/ecs.py](), [src/prefect/infrastructure/provisioners/cloud_run.py](), [src/prefect/infrastructure/provisioners/container_instance.py]().

## CLI Management

The Prefect CLI provides comprehensive commands for managing the worker ecosystem.

### Work Pool Commands
-   `prefect work-pool create <name> --type <type>`: Initializes a new work pool with a default job template [src/prefect/cli/work_pool.py:321-340]().
-   `prefect work-pool ls`: Lists all available work pools and their status [src/prefect/cli/work_pool.py:530-550]().
-   `prefect work-pool get-default-base-job-template`: Retrieves the standard template for a worker type [src/prefect/cli/work_pool.py:650-670]().

### Work Queue Commands
-   `prefect work-queue create <name>`: Adds a new queue to a pool to manage prioritization [src/prefect/cli/work_queue.py:66-95]().
-   `prefect work-queue set-concurrency-limit <name> <limit>`: Constrains the number of simultaneous runs in a queue [src/prefect/cli/work_queue.py:135-152]().

### Worker Commands
-   `prefect worker start --pool <pool_name>`: Starts a worker process to poll the specified pool [src/prefect/cli/worker.py:36-114]().

Sources: [src/prefect/cli/work_pool.py](), [src/prefect/cli/work_queue.py](), [src/prefect/cli/worker.py]().

---

# Page: Deployment CLI

# Deployment CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/v3/how-to-guides/deployments/run-deployments.mdx](docs/v3/how-to-guides/deployments/run-deployments.mdx)
- [src/prefect/agent.py](src/prefect/agent.py)
- [src/prefect/cli/artifact.py](src/prefect/cli/artifact.py)
- [src/prefect/cli/concurrency_limit.py](src/prefect/cli/concurrency_limit.py)
- [src/prefect/cli/deployment.py](src/prefect/cli/deployment.py)
- [src/prefect/cli/dev.py](src/prefect/cli/dev.py)
- [src/prefect/cli/flow_run.py](src/prefect/cli/flow_run.py)
- [src/prefect/cli/global_concurrency_limit.py](src/prefect/cli/global_concurrency_limit.py)
- [src/prefect/cli/task_run.py](src/prefect/cli/task_run.py)
- [src/prefect/cli/variable.py](src/prefect/cli/variable.py)
- [src/prefect/cli/work_pool.py](src/prefect/cli/work_pool.py)
- [src/prefect/cli/work_queue.py](src/prefect/cli/work_queue.py)
- [src/prefect/exceptions.py](src/prefect/exceptions.py)
- [src/prefect/infrastructure/__init__.py](src/prefect/infrastructure/__init__.py)
- [src/prefect/infrastructure/base.py](src/prefect/infrastructure/base.py)
- [src/prefect/server/api/collections.py](src/prefect/server/api/collections.py)
- [src/prefect/server/api/collections_data/views/aggregate-worker-metadata.json](src/prefect/server/api/collections_data/views/aggregate-worker-metadata.json)
- [src/prefect/workers/__init__.py](src/prefect/workers/__init__.py)
- [src/prefect/workers/block.py](src/prefect/workers/block.py)
- [src/prefect/workers/cloud.py](src/prefect/workers/cloud.py)
- [src/prefect/workers/utilities.py](src/prefect/workers/utilities.py)
- [tests/cli/deployment/test_deployment_cli.py](tests/cli/deployment/test_deployment_cli.py)
- [tests/cli/test_artifact.py](tests/cli/test_artifact.py)
- [tests/cli/test_dev.py](tests/cli/test_dev.py)
- [tests/cli/test_flow_run.py](tests/cli/test_flow_run.py)
- [tests/cli/test_global_concurrency_limit.py](tests/cli/test_global_concurrency_limit.py)
- [tests/cli/test_task_run.py](tests/cli/test_task_run.py)
- [tests/cli/test_variable.py](tests/cli/test_variable.py)
- [tests/cli/test_work_pool.py](tests/cli/test_work_pool.py)
- [tests/cli/test_work_queues.py](tests/cli/test_work_queues.py)
- [tests/fixtures/collections_registry.py](tests/fixtures/collections_registry.py)
- [tests/workers/test_utilities.py](tests/workers/test_utilities.py)

</details>



This document covers the command-line interface for managing and executing Prefect deployments, including the `prefect deployment` CLI commands and related orchestration CLI commands for flow runs, task runs, variables, artifacts, and concurrency limits.

## Overview

The deployment CLI provides commands for inspecting, listing, running, and managing deployment schedules. Commands are organized under the `prefect deployment` namespace using the `cyclopts` library for command parsing and execution.

**Command Structure**

```mermaid
graph TB
    deployment_app["deployment_app<br/>(cyclopts.App)"]
    schedule_app["schedule_app<br/>(cyclopts.App)"]
    
    deployment_app --> run["run<br/>Create flow runs"]
    deployment_app --> inspect["inspect<br/>View details"]
    deployment_app --> ls["ls<br/>List deployments"]
    deployment_app --> delete["delete<br/>Delete deployment"]
    deployment_app --> schedule_app
    
    schedule_app --> create["create<br/>Create schedules"]
    schedule_app --> delete_sched["delete<br/>Delete schedule"]
    schedule_app --> pause["pause<br/>Pause schedules"]
    schedule_app --> resume["resume<br/>Resume schedules"]
    schedule_app --> ls_sched["ls<br/>List schedules"]
    schedule_app --> clear["clear<br/>Clear all schedules"]
```

Sources: [src/prefect/cli/deployment.py:85-99]()

## Deployment Commands

### Run Command

The `prefect deployment run` command creates flow runs from a deployment. It supports parameter overrides, job variable overrides, and scheduling runs in the future.

**Command Options:**

| Option | Type | Description |
|--------|------|-------------|
| `name` | str | Deployment name in format `<flow-name>/<deployment-name>` |
| `--id` | UUID | Deployment ID (alternative to name) |
| `--param`, `-p` | key=value | Flow parameters (JSON values, repeatable) |
| `--params` | JSON | Parameter mapping as a single JSON string |
| `--job-variable`, `-jv` | key=value | Job variables for infrastructure overrides |
| `--start-in` | str | Delay start (e.g., "5 minutes") |
| `--start-at` | str | Specific start time (e.g., "2024-01-01 12:00") |
| `--watch` | bool | Poll the flow run until it reaches a terminal state |

The command performs parameter validation by comparing provided values against the deployment's `parameter_openapi_schema` [src/prefect/cli/deployment.py:961-976](). It utilizes `load_json_key_values` to parse complex types from the CLI [src/prefect/cli/deployment.py:1044-1089]().

Sources: [src/prefect/cli/deployment.py:795-1043](), [src/prefect/cli/_utilities.py:28-30]()

### Inspect Command

The `prefect deployment inspect` command retrieves and displays detailed metadata for a deployment.

**Implementation Detail:**
If the deployment has an `infrastructure_document_id`, the command asynchronously loads the associated `Block` to include infrastructure details in the output [src/prefect/cli/deployment.py:211-217](). It also fetches related automations using `client.read_resource_related_automations` [src/prefect/cli/deployment.py:219-224]().

Sources: [src/prefect/cli/deployment.py:140-233]()

### List Command

The `prefect deployment ls` command lists deployments with optional filtering by flow name.

**Display Logic:**
The command uses `client.read_deployments` [src/prefect/cli/deployment.py:266-270]() and fetches associated flows to display the full `<flow-name>/<deployment-name>` identifier [src/prefect/cli/deployment.py:271-277](). It renders a `rich.table.Table` showing Name, ID, and Work Pool [src/prefect/cli/deployment.py:301-319]().

Sources: [src/prefect/cli/deployment.py:193-323]()

### Delete Command

The `prefect deployment delete` command removes a deployment. It requires confirmation in interactive mode [src/prefect/cli/deployment.py:760-764]().

Sources: [src/prefect/cli/deployment.py:749-792]()

## Schedule Management

Schedules are managed under the `schedule_app` sub-app [src/prefect/cli/deployment.py:93-99]().

### Create Schedule

The `create` command adds a new schedule to a deployment. It supports three types of schedules:
- **Cron**: via `--cron` [src/prefect/cli/deployment.py:371]()
- **Interval**: via `--interval` [src/prefect/cli/deployment.py:367]()
- **RRule**: via `--rrule` [src/prefect/cli/deployment.py:375]()

If the `--replace` flag is used, all existing schedules are deleted before the new one is added [src/prefect/cli/deployment.py:488-501]().

Sources: [src/prefect/cli/deployment.py:351-508]()

### Pause and Resume

The `pause` and `resume` commands modify the `active` status of deployment schedules. These commands can target a specific schedule by ID or all schedules for a deployment using the `--all` flag [src/prefect/cli/deployment.py:550-555]().

**Data Flow for Bulk Activation:**

```mermaid
graph TD
    pause["pause --all"]
    get_dep["PrefectClient.read_deployment_by_name()"]
    filter_sched["Filter DeploymentResponse.schedules where active=True"]
    confirm["Confirm with user"]
    update["PrefectClient.update_deployment_schedule()<br/>active=False"]
    
    pause --> get_dep
    get_dep --> filter_sched
    filter_sched --> confirm
    confirm --> update
```

Sources: [src/prefect/cli/deployment.py:550-704](), [src/prefect/client/orchestration.py:1-20]()

### List Schedules

The `prefect deployment schedule ls` command lists all schedules for a given deployment [src/prefect/cli/deployment.py:511-547]().

Sources: [src/prefect/cli/deployment.py:511-547]()

### Delete Schedule

The `prefect deployment schedule delete` command removes a specific schedule by ID or all schedules for a deployment using the `--all` flag [src/prefect/cli/deployment.py:707-746]().

Sources: [src/prefect/cli/deployment.py:707-746]()

### Clear Schedules

The `prefect deployment schedule clear` command removes all schedules from a deployment [src/prefect/cli/deployment.py:470-508]().

Sources: [src/prefect/cli/deployment.py:470-508]()

## Other Orchestration Commands

### Flow Run CLI

The `flow_run_app` command group allows for management of individual flow run instances [src/prefect/cli/flow_run.py:54-60]().

- **`inspect`**: Displays detailed flow run metadata. Supports a `--web` flag to open the run in the Prefect UI via `webbrowser.open_new_tab` [src/prefect/cli/flow_run.py:107-154]().
- **`ls`**: Lists recent flow runs with filters for `flow-name`, `state`, and `state-type` [src/prefect/cli/flow_run.py:158-203]().
- **`cancel`**: Attempts to cancel a running flow run by proposing a `Cancelled` state using `propose_state_sync` [src/prefect/cli/flow_run.py:441-475]().
- **`delete`**: Removes a flow run from the database [src/prefect/cli/flow_run.py:479-509]().
- **`execute`**: Executes a flow run locally. This command is primarily for internal use by workers [src/prefect/cli/flow_run.py:512-600]().
- **`watch`**: Watches a flow run's state and logs in real-time [src/prefect/cli/flow_run.py:603-640]().
- **`logs`**: Retrieves and displays logs for a specific flow run [src/prefect/cli/flow_run.py:643-729]().

Sources: [src/prefect/cli/flow_run.py:54-729]()

### Task Run CLI

The `task_run_app` command group provides commands for interacting with task runs [src/prefect/cli/task_run.py:27-33]().

- **`inspect`**: Displays detailed information about a specific task run [src/prefect/cli/task_run.py:36-79]().
- **`ls`**: Lists task runs, with options to filter by flow run ID, flow name, or task name [src/prefect/cli/task_run.py:82-149]().
- **`logs`**: Retrieves and displays logs for a specific task run [src/prefect/cli/task_run.py:152-219]().

Sources: [src/prefect/cli/task_run.py:27-219]()

### Work Pool and Work Queue CLI

Work pools and queues are managed via `work_pool_app` and `work_queue_app`.

- **Work Pool Create**: `prefect work-pool create <name> --type <type>` [src/prefect/cli/work_pool.py:221-267]().
- **Work Queue Concurrency**: `prefect work-queue set-concurrency-limit <name> <limit>` [src/prefect/cli/work_queue.py:135-183]().

Sources: [src/prefect/cli/work_pool.py:26-32](), [src/prefect/cli/work_queue.py:27-33]()

### Concurrency Limits (Task-Level)

The `concurrency_limit_app` manages tag-based concurrency limits for tasks [src/prefect/cli/concurrency_limit.py:23-29]().

- **`create`**: Associates a concurrency limit with a specific tag [src/prefect/cli/concurrency_limit.py:34-59]().
- **`inspect`**: Shows active task run IDs currently occupying slots for a tag [src/prefect/cli/concurrency_limit.py:63-120]().
- **`reset`**: Clears all active slots for a specific tag using `client.reset_concurrency_limit_by_tag` [src/prefect/cli/concurrency_limit.py:193-205]().
- **`ls`**: Lists all task-level concurrency limits [src/prefect/cli/concurrency_limit.py:124-189]().
- **`delete`**: Deletes a task-level concurrency limit by tag [src/prefect/cli/concurrency_limit.py:208-224]().

Sources: [src/prefect/cli/concurrency_limit.py:23-224]()

### Global Concurrency Limits (V2)

The `global_concurrency_limit_app` manages the V2 concurrency system, which supports slot decay and more granular control [src/prefect/cli/global_concurrency_limit.py:25-31]().

- **`create`**: Creates a named global limit [src/prefect/cli/global_concurrency_limit.py:34-70]().
- **`ls`**: Lists all global limits including `active_slots` and `slot_decay_per_second` [src/prefect/cli/global_concurrency_limit.py:145-195]().
- **`inspect`**: Displays details for a specific global concurrency limit [src/prefect/cli/global_concurrency_limit.py:73-142]().
- **`delete`**: Deletes a global concurrency limit by name [src/prefect/cli/global_concurrency_limit.py:198-214]().

Sources: [src/prefect/cli/global_concurrency_limit.py:25-214]()

### Variable CLI

The `variable_app` command group allows for managing variables stored in the Prefect backend [src/prefect/cli/variable.py:27-33]().

- **`create`**: Creates a new variable with a given name and value [src/prefect/cli/variable.py:36-64]().
- **`inspect`**: Displays the value of a variable [src/prefect/cli/variable.py:67-100]().
- **`ls`**: Lists all variables [src/prefect/cli/variable.py:103-148]().
- **`set`**: Updates the value of an existing variable [src/prefect/cli/variable.py:151-180]().
- **`delete`**: Deletes a variable by name [src/prefect/cli/variable.py:183-200]().

Sources: [src/prefect/cli/variable.py:27-200]()

### Artifact CLI

The `artifact_app` command group provides commands for interacting with artifacts [src/prefect/cli/artifact.py:27-33]().

- **`ls`**: Lists artifacts, with options to filter by flow run ID, task run ID, or artifact type [src/prefect/cli/artifact.py:36-109]().
- **`inspect`**: Displays detailed information about a specific artifact [src/prefect/cli/artifact.py:112-155]().

Sources: [src/prefect/cli/artifact.py:27-155]()

## CLI Utilities and Error Handling

Most CLI commands are wrapped with the `@with_cli_exception_handling` decorator [src/prefect/cli/_utilities.py:29](). This ensures that `PrefectHTTPStatusError` (e.g., 404 Not Found) and other Prefect-specific exceptions are caught and displayed as user-friendly error messages instead of stack traces.

**Deployment Resolution Logic:**
The helper `_get_deployment` is used across multiple commands to resolve a deployment from either a name string or a UUID [src/prefect/cli/deployment.py:112-130]().

**Entity Mapping Diagram:**

```mermaid
graph LR
    subgraph "Natural Language Space"
        CLI_CMD["'prefect deployment run'"]
        FLOW_ID["'my-flow/my-deploy'"]
    end

    subgraph "Code Entity Space"
        D_APP["deployment_app (cyclopts.App)"]
        RUN_FUNC["run() in deployment.py"]
        GET_DEP["_get_deployment()"]
        CLIENT["PrefectClient.read_deployment_by_name()"]
    end

    CLI_CMD --> D_APP
    D_APP --> RUN_FUNC
    RUN_FUNC --> GET_DEP
    FLOW_ID --> GET_DEP
    GET_DEP --> CLIENT
```

Sources: [src/prefect/cli/deployment.py:85-130](), [src/prefect/cli/flow_run.py:67-103](), [src/prefect/cli/_utilities.py:25-33]()

---

# Page: Client and API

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

# Page: Prefect Client

# Prefect Client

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
- [src/prefect/client/utilities.py](src/prefect/client/utilities.py)
- [src/prefect/input/__init__.py](src/prefect/input/__init__.py)
- [src/prefect/input/actions.py](src/prefect/input/actions.py)
- [src/prefect/input/run_input.py](src/prefect/input/run_input.py)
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
- [tests/input/test_actions.py](tests/input/test_actions.py)
- [tests/input/test_run_input.py](tests/input/test_run_input.py)
- [tests/utilities/test_math.py](tests/utilities/test_math.py)
- [tests/utilities/test_services.py](tests/utilities/test_services.py)

</details>



The `PrefectClient` is the primary interface for programmatic interaction with the Prefect API server. It provides methods for creating, reading, updating, and deleting orchestration objects such as flows, deployments, flow runs, task runs, blocks, and work pools. The client handles HTTP communication, authentication, exception mapping, and both synchronous and asynchronous execution patterns.

## Client Architecture

The Prefect client system is organized into a modular architecture with specialized client classes for different resource types. The main `PrefectClient` and `SyncPrefectClient` classes inherit from multiple mixins, each providing functionality for specific orchestration domains.

### Code Entity Space to Natural Language Space

The following diagram maps the logical orchestration concepts to the specific code entities that implement them within the client package.

```mermaid
graph TB
    subgraph "Client Classes [src/prefect/client/orchestration/__init__.py]"
        PrefectClient["PrefectClient (Async)"]
        SyncPrefectClient["SyncPrefectClient (Sync)"]
        BaseClient["PrefectHttpxAsyncClient / PrefectHttpxSyncClient"]
    end

    subgraph "Orchestration Mixins [src/prefect/client/orchestration/]"
        DeploymentClient["_deployments.DeploymentAsyncClient"]
        FlowClient["_flows.FlowAsyncClient"]
        FlowRunClient["_flow_runs.FlowRunAsyncClient"]
        WorkPoolClient["_work_pools.WorkPoolAsyncClient"]
        ArtifactClient["_artifacts.ArtifactAsyncClient"]
        AutomationClient["_automations.AutomationAsyncClient"]
        LogClient["_logs.LogAsyncClient"]
        VariableClient["_variables.VariableAsyncClient"]
        BlocksDocumentClient["_blocks_documents.BlocksDocumentAsyncClient"]
        BlocksSchemaClient["_blocks_schemas.BlocksSchemaAsyncClient"]
        BlocksTypeClient["_blocks_types.BlocksTypeAsyncClient"]
        EventClient["_events.EventAsyncClient"]
        ConcurrencyLimitClient["_concurrency_limits.ConcurrencyLimitAsyncClient"]
        SlaClient["_experimental.sla.SlaAsyncClient"]
    end

    subgraph "Communication Layer [src/prefect/client/base.py]"
        PrefectResponse["PrefectResponse"]
        app_lifespan["app_lifespan_context"]
    end

    PrefectClient -- "Inherits" --> DeploymentClient
    PrefectClient -- "Inherits" --> FlowClient
    PrefectClient -- "Inherits" --> FlowRunClient
    PrefectClient -- "Inherits" --> WorkPoolClient
    PrefectClient -- "Inherits" --> ArtifactClient
    PrefectClient -- "Inherits" --> AutomationClient
    PrefectClient -- "Inherits" --> LogClient
    PrefectClient -- "Inherits" --> VariableClient
    PrefectClient -- "Inherits" --> BlocksDocumentClient
    PrefectClient -- "Inherits" --> BlocksSchemaClient
    PrefectClient -- "Inherits" --> BlocksTypeClient
    PrefectClient -- "Inherits" --> EventClient
    PrefectClient -- "Inherits" --> ConcurrencyLimitClient
    PrefectClient -- "Inherits" --> SlaClient

    SyncPrefectClient -- "Wraps" --> PrefectClient
    PrefectClient -- "Uses" --> BaseClient
    BaseClient -- "Returns" --> PrefectResponse
```

Sources: [src/prefect/client/orchestration/__init__.py:22-86](), [src/prefect/client/base.py:147-154](), [src/prefect/client/orchestration/__init__.py:152-159]()

### Orchestration Client Modules

| Module / Mixin | Resource Type | Key Operations |
|---|---|---|
| `DeploymentAsyncClient` | Deployments | `create_deployment`, `read_deployment`, `update_deployment`, `delete_deployment` |
| `FlowAsyncClient` | Flows | `create_flow`, `read_flow`, `read_flows` |
| `FlowRunAsyncClient` | Flow Runs | `create_flow_run`, `read_flow_run`, `set_flow_run_state` |
| `WorkPoolAsyncClient` | Work Pools | `create_work_pool`, `read_work_pool`, `update_work_pool` |
| `ArtifactAsyncClient` | Artifacts | `create_artifact`, `read_artifact`, `delete_artifact` |
| `AutomationAsyncClient` | Automations | `create_automation`, `read_automation`, `pause_automation` |
| `LogAsyncClient` | Logs | `create_logs`, `read_logs` |
| `VariableAsyncClient` | Variables | `create_variable`, `read_variable_by_name`, `update_variable` |
| `BlocksDocumentAsyncClient` | Block Documents | `create_block_document`, `read_block_document`, `update_block_document` |
| `BlocksSchemaAsyncClient` | Block Schemas | `read_block_schema`, `read_block_schemas` |
| `BlocksTypeAsyncClient` | Block Types | `read_block_type`, `read_block_types` |
| `EventAsyncClient` | Events | `emit_event` |
| `ConcurrencyLimitAsyncClient` | Concurrency Limits | `create_concurrency_limit`, `read_concurrency_limit`, `update_concurrency_limit` |
| `SlaAsyncClient` | SLAs | `create_sla`, `read_sla`, `update_sla` |

Sources: [src/prefect/client/orchestration/__init__.py:22-86]()

## Communication Patterns

### HTTP Client and Retries
The client uses `httpx` as its underlying transport. `PrefectHttpxAsyncClient` extends `httpx.AsyncClient` to include automatic retries for specific status codes and network errors.

- **Retry Logic**: Uses an exponential backoff with jitter. The maximum number of retries is controlled by `PREFECT_CLIENT_MAX_RETRIES` [src/prefect/client/base.py:28-36]().
- **Retryable Codes**: By default, the client retries on 408, 429, 502, 503, and 504. Users can configure additional codes via `PREFECT_CLIENT_RETRY_EXTRA_CODES` [src/prefect/client/base.py:29-30]().
- **Response Handling**: `PrefectResponse` overrides `raise_for_status()` to provide detailed `PrefectHTTPStatusError` exceptions containing the response body [src/prefect/client/base.py:154-165]().

### Ephemeral Server Mode
If `PREFECT_API_URL` is not set and `PREFECT_SERVER_EPHEMERAL_ENABLED` is enabled, the client will automatically start a `SubprocessASGIServer` to host a local API for the duration of the client's lifecycle [src/prefect/client/orchestration/__init__.py:245-254]().

Sources: [src/prefect/client/base.py:147-165](), [src/prefect/client/orchestration/__init__.py:245-254]()

## Client Instantiation

The `get_client()` function is the primary entry point for obtaining a client. It manages caching and ensures the client is associated with the correct `AsyncClientContext` or `SyncClientContext` [src/prefect/client/orchestration/__init__.py:200-244]().

```python
from prefect.client.orchestration import get_client

# Asynchronous usage
async with get_client() as client:
    flow_run = await client.read_flow_run(flow_run_id)

# Synchronous usage
with get_client(sync_client=True) as client:
    client.hello()
```

Sources: [src/prefect/client/orchestration/__init__.py:200-244](), [tests/client/test_prefect_client.py:116-128]()

## Filtering and Schemas

The client uses Pydantic schemas for both data transfer (Actions) and server responses (Objects). Filtering is handled by complex filter models that are translated into SQL on the server.

### Filtering Data Flow

```mermaid
sequenceDiagram
    participant User
    participant Client as PrefectClient
    participant Schema as FlowRunFilter
    participant API as FastAPI Server
    participant DB as SQLAlchemy / DBInterface

    User->>Client: read_flow_runs(flow_run_filter=...)
    Client->>Schema: model_dump(json)
    Client->>API: POST /flow_runs/filter
    API->>DB: as_sql_filter()
    DB->>User: List[FlowRun]
```

Sources: [src/prefect/server/schemas/filters.py:53-61](), [src/prefect/client/schemas/filters.py:195-208]()

### Key Filter Components
- **FlowFilter**: Filter by ID, name, or tags [src/prefect/server/schemas/filters.py:195-208]().
- **FlowRunFilter**: Filter by ID, name, state (type/name), start/end time, and deployment ID [src/prefect/server/schemas/filters.py:461-570]().
- **TaskRunFilter**: Filter by ID, name, state, and parent flow run ID [src/prefect/server/schemas/filters.py:756-834]().

## Cloud Client

The `CloudClient` is a specialized client for interacting with Prefect Cloud-specific endpoints, such as workspace management and account settings.

- **Workspace Management**: Methods like `read_workspaces()` allow users to navigate their Cloud account [src/prefect/client/cloud.py:126-138]().
- **Authentication**: Uses an API Key in the `Authorization` header [src/prefect/client/cloud.py:86]().
- **IP Allowlisting**: Provides methods to manage account-level IP restrictions [src/prefect/client/cloud.py:157-170]().

Sources: [src/prefect/client/cloud.py:74-171]()

## Schedule Schemas

The client supports several schedule types for deployments, defined in `prefect.client.schemas.schedules`:

| Schedule Type | Description | Key Parameters |
|---|---|---|
| `IntervalSchedule` | Periodic execution based on a timedelta | `interval`, `anchor_date`, `timezone` |
| `CronSchedule` | Standard cron-tab string execution | `cron`, `timezone`, `day_or` |
| `RRuleSchedule` | iCalendar RFC 5545 recurrence rules | `rrule`, `timezone` |
| `NoSchedule` | Represents no schedule | N/A |

Sources: [src/prefect/client/schemas/schedules.py:46-185](), [src/prefect/server/schemas/schedules.py:77-125]()

## Deployment CRUD and Validation

The `DeploymentClient` handles the lifecycle of deployments. When creating a deployment, the server validates job variables against the work pool's base job template [src/prefect/server/schemas/actions.py:205-208]().

- **Deployment Creation**: Upserts a deployment based on `flow_id` and `name` [src/prefect/server/schemas/actions.py:177-187]().
- **Scheduled Run Management**: When a deployment is updated, the server deletes future auto-scheduled runs to ensure they comply with the new deployment configuration [src/prefect/server/schemas/actions.py:290-293]().
- **Concurrency Limits**: Deployments can be associated with a `global_concurrency_limit_id` to control execution throughput [src/prefect/server/schemas/actions.py:201-204]().

Sources: [src/prefect/server/schemas/actions.py:177-300](), [src/prefect/server/schemas/core.py:300-310]()

---

# Page: CLI Commands

# CLI Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/v3/how-to-guides/deployments/run-deployments.mdx](docs/v3/how-to-guides/deployments/run-deployments.mdx)
- [src/prefect/agent.py](src/prefect/agent.py)
- [src/prefect/blocks/core.py](src/prefect/blocks/core.py)
- [src/prefect/cli/_cloud_utils.py](src/prefect/cli/_cloud_utils.py)
- [src/prefect/cli/_server_utils.py](src/prefect/cli/_server_utils.py)
- [src/prefect/cli/artifact.py](src/prefect/cli/artifact.py)
- [src/prefect/cli/block.py](src/prefect/cli/block.py)
- [src/prefect/cli/concurrency_limit.py](src/prefect/cli/concurrency_limit.py)
- [src/prefect/cli/deployment.py](src/prefect/cli/deployment.py)
- [src/prefect/cli/dev.py](src/prefect/cli/dev.py)
- [src/prefect/cli/flow.py](src/prefect/cli/flow.py)
- [src/prefect/cli/flow_run.py](src/prefect/cli/flow_run.py)
- [src/prefect/cli/global_concurrency_limit.py](src/prefect/cli/global_concurrency_limit.py)
- [src/prefect/cli/server.py](src/prefect/cli/server.py)
- [src/prefect/cli/task_run.py](src/prefect/cli/task_run.py)
- [src/prefect/cli/variable.py](src/prefect/cli/variable.py)
- [src/prefect/cli/work_pool.py](src/prefect/cli/work_pool.py)
- [src/prefect/cli/work_queue.py](src/prefect/cli/work_queue.py)
- [src/prefect/exceptions.py](src/prefect/exceptions.py)
- [src/prefect/infrastructure/__init__.py](src/prefect/infrastructure/__init__.py)
- [src/prefect/infrastructure/base.py](src/prefect/infrastructure/base.py)
- [src/prefect/serializers.py](src/prefect/serializers.py)
- [src/prefect/server/api/background_workers.py](src/prefect/server/api/background_workers.py)
- [src/prefect/server/api/collections.py](src/prefect/server/api/collections.py)
- [src/prefect/server/api/collections_data/views/aggregate-worker-metadata.json](src/prefect/server/api/collections_data/views/aggregate-worker-metadata.json)
- [src/prefect/server/events/services/actions.py](src/prefect/server/events/services/actions.py)
- [src/prefect/server/events/services/event_logger.py](src/prefect/server/events/services/event_logger.py)
- [src/prefect/server/events/services/event_persister.py](src/prefect/server/events/services/event_persister.py)
- [src/prefect/server/events/services/triggers.py](src/prefect/server/events/services/triggers.py)
- [src/prefect/server/services/base.py](src/prefect/server/services/base.py)
- [src/prefect/server/services/perpetual_services.py](src/prefect/server/services/perpetual_services.py)
- [src/prefect/settings/models/api.py](src/prefect/settings/models/api.py)
- [src/prefect/settings/models/server/api.py](src/prefect/settings/models/server/api.py)
- [src/prefect/settings/models/server/events.py](src/prefect/settings/models/server/events.py)
- [src/prefect/testing/cli.py](src/prefect/testing/cli.py)
- [src/prefect/utilities/templating/__init__.py](src/prefect/utilities/templating/__init__.py)
- [src/prefect/workers/__init__.py](src/prefect/workers/__init__.py)
- [src/prefect/workers/block.py](src/prefect/workers/block.py)
- [src/prefect/workers/cloud.py](src/prefect/workers/cloud.py)
- [src/prefect/workers/utilities.py](src/prefect/workers/utilities.py)
- [tests/blocks/test_core.py](tests/blocks/test_core.py)
- [tests/cli/deployment/test_deployment_cli.py](tests/cli/deployment/test_deployment_cli.py)
- [tests/cli/test_artifact.py](tests/cli/test_artifact.py)
- [tests/cli/test_block.py](tests/cli/test_block.py)
- [tests/cli/test_dev.py](tests/cli/test_dev.py)
- [tests/cli/test_flow.py](tests/cli/test_flow.py)
- [tests/cli/test_flow_run.py](tests/cli/test_flow_run.py)
- [tests/cli/test_global_concurrency_limit.py](tests/cli/test_global_concurrency_limit.py)
- [tests/cli/test_server_services.py](tests/cli/test_server_services.py)
- [tests/cli/test_start_server.py](tests/cli/test_start_server.py)
- [tests/cli/test_task_run.py](tests/cli/test_task_run.py)
- [tests/cli/test_variable.py](tests/cli/test_variable.py)
- [tests/cli/test_work_pool.py](tests/cli/test_work_pool.py)
- [tests/cli/test_work_queues.py](tests/cli/test_work_queues.py)
- [tests/events/server/storage/test_event_persister.py](tests/events/server/storage/test_event_persister.py)
- [tests/fixtures/collections_registry.py](tests/fixtures/collections_registry.py)
- [tests/fixtures/storage.py](tests/fixtures/storage.py)
- [tests/results/test_result_record.py](tests/results/test_result_record.py)
- [tests/server/services/test_perpetual_services.py](tests/server/services/test_perpetual_services.py)
- [tests/server/services/test_repossessor.py](tests/server/services/test_repossessor.py)
- [tests/server/services/test_service_subsets.py](tests/server/services/test_service_subsets.py)
- [tests/test_serializers.py](tests/test_serializers.py)
- [tests/utilities/test_templating.py](tests/utilities/test_templating.py)
- [tests/workers/test_utilities.py](tests/workers/test_utilities.py)

</details>



This page documents the Prefect command-line interface (CLI), its architecture, major command groups, and execution patterns. Prefect has migrated its CLI engine to **Cyclopts**, providing a more robust and type-safe interface for managing flows, deployments, work pools, blocks, and server configuration.

## CLI Architecture

The Prefect CLI is built using [Cyclopts](https://github.com/brentyi/cyclopts), which replaced the previous Typer-based implementation. The CLI is organized into a hierarchical structure of command groups, each handling a specific domain of operations.

### Command Group Structure

```mermaid
graph TB
    root["prefect<br/>(root app)"]
    
    deployment["deployment<br/>(deployment_app)"]
    block["block<br/>(block_app)"]
    server["server<br/>(server_app)"]
    dev["dev<br/>(dev_app)"]
    flow_run["flow-run<br/>(flow_run_app)"]
    worker["worker<br/>(worker_app)"]
    work_pool["work-pool<br/>(work_pool_app)"]
    concurrency["concurrency-limit<br/>(concurrency_limit_app)"]
    variable["variable<br/>(variable_app)"]
    artifact["artifact<br/>(artifact_app)"]
    flow["flow<br/>(flow_app)"]
    task_run["task-run<br/>(task_run_app)"]
    work_queue["work-queue<br/>(work_queue_app)"]
    config["config<br/>(config_app)"]
    profile["profile<br/>(profile_app)"]
    global_concurrency_limit["global-concurrency-limit<br/>(global_concurrency_limit_app)"]
    
    block_type["type<br/>(block_type_app)"]
    server_db["database<br/>(database_app)"]
    server_svc["services<br/>(services_app)"]
    deployment_sch["schedule<br/>(schedule_app)"]
    wp_storage["storage<br/>(work_pool_storage_app)"]
    wp_storage_configure["configure<br/>(work_pool_storage_configure_app)"]
    
    root --> deployment
    root --> block
    root --> server
    root --> dev
    root --> flow_run
    root --> worker
    root --> work_pool
    root --> concurrency
    root --> variable
    root --> artifact
    root --> flow
    root --> task_run
    root --> work_queue
    root --> config
    root --> profile
    root --> global_concurrency_limit
    
    deployment --> deployment_sch
    block --> block_type
    server --> server_db
    server --> server_svc
    work_pool --> wp_storage
    wp_storage --> wp_storage_configure
```

**Diagram: Hierarchical CLI Command Structure (Cyclopts)**

The CLI uses `cyclopts.App` instances to define command groups. These apps are imported and attached to the main entry point in `prefect.cli._app`.

Sources: [src/prefect/cli/deployment.py:85-99](), [src/prefect/cli/server.py:29-42](), [src/prefect/cli/dev.py:36-41](), [src/prefect/cli/work_pool.py:26-50](), [src/prefect/cli/flow_run.py:54-60]()

### Lazy Loading Pattern
To maintain fast startup times, Prefect uses a lazy-loading pattern for CLI modules. Attributes of the `prefect.cli` package are loaded on-demand using `__getattr__`.

```python
def __getattr__(name: str) -> ModuleType:
    module_name = f"{__name__}.{name}"
    module = import_module(module_name)
    globals()[name] = module
    return module
```

Sources: [src/prefect/agent.py:9-10]()

## Deployment and Flow Run Commands

The `deployment` and `flow-run` groups are the primary interfaces for managing orchestrated execution.

### Deployment Inspection Flow

```mermaid
sequenceDiagram
    participant User
    participant CLI as "CLI (deployment.py)"
    participant API as "PrefectClient"
    participant Block as "Block System"
    
    User->>CLI: prefect deployment inspect "flow/deploy"
    CLI->>API: read_deployment_by_name()
    API-->>CLI: DeploymentResponse
    CLI->>Block: Block.load_from_ref(infrastructure_document_id)
    Block-->>CLI: Infrastructure Block
    CLI->>API: read_resource_related_automations()
    API-->>CLI: Automation List
    CLI->>User: Print JSON/Pretty output
```

**Diagram: Deployment Inspection Data Flow**

Sources: [src/prefect/cli/deployment.py:138-191](), [src/prefect/blocks/core.py:1050-1051]()

### Key Commands

| Command Group | Command | Purpose |
|---------------|---------|---------|
| `deployment` | `ls` | Lists deployments with optional flow name filtering. [src/prefect/cli/deployment.py:232-281]() |
| `deployment` | `run` | Creates a flow run from a deployment. [src/prefect/cli/deployment.py:284-350]() |
| `flow-run` | `ls` | Lists recent flow runs with state and limit filters. [src/prefect/cli/flow_run.py:156-203]() |
| `flow-run` | `inspect` | Shows detailed flow run data, including a `--web` option to open in UI. [src/prefect/cli/flow_run.py:105-153]() |
| `flow-run` | `execute` | Executes a flow run locally, typically used by workers. [src/prefect/cli/flow_run.py:280-390]() |
| `flow` | `ls` | Lists flows. [src/prefect/cli/flow.py:40-70]() |
| `flow` | `inspect` | View details about a flow. [src/prefect/cli/flow.py:73-103]() |
| `task-run` | `ls` | Lists task runs. [src/prefect/cli/task_run.py:40-70]() |
| `task-run` | `inspect` | View details about a task run. [src/prefect/cli/task_run.py:73-103]() |

Sources: [src/prefect/cli/deployment.py:232-350](), [src/prefect/cli/flow_run.py:105-390](), [src/prefect/cli/flow.py:40-103](), [src/prefect/cli/task_run.py:40-103]()

## Work Pool and Worker Commands

These commands manage the infrastructure and polling mechanisms for flow runs.

### Worker Startup Sequence
The `prefect worker start` command resolves the necessary worker class and environment before entering the polling loop.

1.  **Resolve Work Pool**: Checks if the pool exists and if it is paused. [src/prefect/cli/worker.py:132-152]()
2.  **Determine Worker Type**: Retrieves the `type` from the work pool metadata. [src/prefect/cli/worker.py:169-173]()
3.  **Install/Load Class**: Uses the `install_policy` to ensure the integration library (e.g., `prefect-kubernetes`) is available. [src/prefect/cli/worker.py:181-210]()
4.  **Signal Handling**: Sets up handlers for graceful shutdown. [src/prefect/cli/worker.py:212-215]()

Sources: [src/prefect/cli/worker.py:34-114](), [src/prefect/cli/worker.py:132-216]()

### Key Commands

| Command Group | Command | Purpose |
|---------------|---------|---------|
| `work-pool` | `create` | Creates a new work pool. [src/prefect/cli/work_pool.py:244-309]() |
| `work-pool` | `ls` | Lists all work pools. [src/prefect/cli/work_pool.py:312-350]() |
| `work-pool` | `inspect` | View details about a work pool. [src/prefect/cli/work_pool.py:353-404]() |
| `work-pool` | `set-paused` | Pause or resume a work pool. [src/prefect/cli/work_pool.py:407-444]() |
| `work-pool` | `delete` | Delete a work pool. [src/prefect/cli/work_pool.py:447-484]() |
| `work-pool` | `storage configure` | Configure storage for a work pool. [src/prefect/cli/work_pool.py:500-600]() |
| `work-queue` | `create` | Creates a new work queue. [src/prefect/cli/work_queue.py:100-150]() |
| `work-queue` | `ls` | Lists all work queues. [src/prefect/cli/work_queue.py:153-191]() |
| `work-queue` | `inspect` | View details about a work queue. [src/prefect/cli/work_queue.py:194-232]() |
| `work-queue` | `set-paused` | Pause or resume a work queue. [src/prefect/cli/work_queue.py:235-272]() |
| `work-queue` | `delete` | Delete a work queue. [src/prefect/cli/work_queue.py:275-312]() |
| `worker` | `start` | Start a worker process. [src/prefect/cli/worker.py:117-216]() |

Sources: [src/prefect/cli/work_pool.py:244-600](), [src/prefect/cli/work_queue.py:100-312](), [src/prefect/cli/worker.py:117-216]()

## Block Commands

The `block` command group manages Prefect Blocks, which are a way to store and manage configuration for external systems.

### Block Registration Flow

```mermaid
sequenceDiagram
    participant User
    participant CLI as "CLI (block.py)"
    participant Python as "Python Module/File"
    participant BlockCore as "prefect.blocks.core.Block"
    participant API as "PrefectClient"
    
    User->>CLI: prefect block register -f my_blocks.py
    CLI->>Python: load_script_as_module(my_blocks.py)
    Python-->>CLI: ModuleType
    CLI->>BlockCore: Block.is_block_class(cls)
    alt If Block Class
        CLI->>BlockCore: cls.register_type_and_schema()
        BlockCore->>API: create_block_type()
        API-->>BlockCore: BlockType
        BlockCore->>API: create_block_schema()
        API-->>BlockCore: BlockSchema
    end
    CLI->>User: Confirmation/Error
```

**Diagram: Block Registration Data Flow**

Sources: [src/prefect/cli/block.py:161-218](), [src/prefect/blocks/core.py:1050-1051]()

### Key Commands

| Command Group | Command | Purpose |
|---------------|---------|---------|
| `block` | `register` | Registers block types from a Python module or file. [src/prefect/cli/block.py:161-218]() |
| `block` | `ls` | Lists all configured block documents. [src/prefect/cli/block.py:221-260]() |
| `block` | `inspect` | View details about a block document. [src/prefect/cli/block.py:263-300]() |
| `block` | `delete` | Delete a block document. [src/prefect/cli/block.py:303-340]() |
| `block type` | `ls` | Lists all registered block types. [src/prefect/cli/block.py:343-381]() |
| `block type` | `inspect` | View details about a block type. [src/prefect/cli/block.py:384-421]() |
| `block type` | `delete` | Delete a block type. [src/prefect/cli/block.py:424-461]() |

Sources: [src/prefect/cli/block.py:161-461]()

## Server and Database Commands

The `server` group manages the lifecycle of the Prefect orchestration server and its underlying database.

### Server Configuration
The `prefect server start` command initializes the FastAPI application, optional background services, and the UI.

| Option | Setting Override | Default |
|--------|------------------|---------|
| `--host` | `PREFECT_SERVER_API_HOST` | `127.0.0.1` |
| `--port` | `PREFECT_SERVER_API_PORT` | `4200` |
| `--scheduler` | `PREFECT_SERVER_SERVICES_SCHEDULER_ENABLED` | `True` |
| `--ui` | `PREFECT_SERVER_UI_ENABLED` | `True` |

Sources: [src/prefect/cli/server.py:47-115](), [src/prefect/cli/server.py:141-161]()

### Key Commands

| Command Group | Command | Purpose |
|---------------|---------|---------|
| `server` | `start` | Starts a Prefect server instance. [src/prefect/cli/server.py:45-224]() |
| `server` | `stop` | Stops a running Prefect server instance. [src/prefect/cli/server.py:227-264]() |
| `server database` | `reset` | Resets the Prefect database. [src/prefect/cli/server.py:267-304]() |
| `server database` | `upgrade` | Upgrades the Prefect database schema. [src/prefect/cli/server.py:307-344]() |
| `server services` | `ls` | Lists all server services. [src/prefect/cli/server.py:347-384]() |
| `server services` | `start` | Starts a specific server service. [src/prefect/cli/server.py:387-424]() |
| `server services` | `stop` | Stops a specific server service. [src/prefect/cli/server.py:427-464]() |

Sources: [src/prefect/cli/server.py:45-464]()

## Configuration and Profile Commands

These commands manage Prefect's configuration settings and profiles.

### Key Commands

| Command Group | Command | Purpose |
|---------------|---------|---------|
| `config` | `ls` | Lists all current Prefect settings. |
| `config` | `set` | Sets a Prefect setting. |
| `config` | `unset` | Unsets a Prefect setting. |
| `profile` | `ls` | Lists all configured profiles. |
| `profile` | `create` | Creates a new profile. |
| `profile` | `use` | Sets the active profile. |
| `profile` | `delete` | Deletes a profile. |
| `profile` | `rename` | Renames a profile. |
| `profile` | `inspect` | Inspects a profile's settings. |

Sources: [src/prefect/cli/config.py](), [src/prefect/cli/profile.py]()

## Other Commands

### Key Commands

| Command Group | Command | Purpose |
|---------------|---------|---------|
| `concurrency-limit` | `create` | Creates a new concurrency limit. [src/prefect/cli/concurrency_limit.py:60-100]() |
| `concurrency-limit` | `ls` | Lists all concurrency limits. [src/prefect/cli/concurrency_limit.py:103-141]() |
| `concurrency-limit` | `inspect` | View details about a concurrency limit. [src/prefect/cli/concurrency_limit.py:144-181]() |
| `concurrency-limit` | `delete` | Deletes a concurrency limit. [src/prefect/cli/concurrency_limit.py:184-221]() |
| `global-concurrency-limit` | `create` | Creates a new global concurrency limit. [src/prefect/cli/global_concurrency_limit.py:60-100]() |
| `global-concurrency-limit` | `ls` | Lists all global concurrency limits. [src/prefect/cli/global_concurrency_limit.py:103-141]() |
| `global-concurrency-limit` | `inspect` | View details about a global concurrency limit. [src/prefect/cli/global_concurrency_limit.py:144-181]() |
| `global-concurrency-limit` | `delete` | Deletes a global concurrency limit. [src/prefect/cli/global_concurrency_limit.py:184-221]() |
| `variable` | `create` | Creates a new variable. [src/prefect/cli/variable.py:57-97]() |
| `variable` | `ls` | Lists all variables. [src/prefect/cli/variable.py:100-138]() |
| `variable` | `inspect` | View details about a variable. [src/prefect/cli/variable.py:141-178]() |
| `variable` | `set` | Sets the value of an existing variable. [src/prefect/cli/variable.py:181-221]() |
| `variable` | `delete` | Deletes a variable. [src/prefect/cli/variable.py:224-261]() |
| `artifact` | `ls` | Lists artifacts. [src/prefect/cli/artifact.py:40-70]() |
| `artifact` | `inspect` | View details about an artifact. [src/prefect/cli/artifact.py:73-103]() |

Sources: [src/prefect/cli/concurrency_limit.py:60-221](), [src/prefect/cli/global_concurrency_limit.py:60-221](), [src/prefect/cli/variable.py:57-261](), [src/prefect/cli/artifact.py:40-103]()

## Development Commands

The `dev` command group contains internal utilities for Prefect contributors. These commands require an **editable installation**.

| Command | Description | Implementation |
|---------|-------------|----------------|
| `build-docs` | Generates the OpenAPI `schema.json` for the REST API. | [src/prefect/cli/dev.py:59-82]() |
| `build-ui` | Installs dependencies and builds the static UI assets (Vue v1 or React v2). | [src/prefect/cli/dev.py:85-159]() |
| `api` | Starts a hot-reloading development API using `uvicorn` and `watchfiles`. | [src/prefect/cli/dev.py:178-231]() |
| `ui` | Starts a hot-reloading development UI. | [src/prefect/cli/dev.py:162-175]() |

Sources: [src/prefect/cli/dev.py:44-57](), [src/prefect/cli/dev.py:85-159](), [src/prefect/cli/dev.py:162-175](), [src/prefect/cli/dev.py:178-231]()

## CLI Testing Utilities

Prefect uses a specialized test runner, `CycloptsCliRunner`, to test the CLI in-process while isolating global state.

### `CycloptsCliRunner` Features
- **TTY Emulation**: Uses `_TTYStringIO` to report `isatty()=True`, allowing interactive prompts to function during tests. [src/prefect/testing/cli.py:30-41]()
- **ANSI Stripping**: Automatically removes ANSI escape codes from output to simplify assertions. [src/prefect/testing/cli.py:20-27]()
- **Result Assertion**: The `invoke_and_assert` utility provides a high-level API for verifying exit codes and output content. [src/prefect/testing/cli.py:161-170]()

Sources: [src/prefect/testing/cli.py:66-85](), [src/prefect/testing/cli.py:161-170]()

---

**Sources:**
- [src/prefect/cli/deployment.py:1-229]()
- [src/prefect/cli/flow_run.py:1-203]()
- [src/prefect/cli/work_pool.py:1-50]()
- [src/prefect/cli/worker.py:1-216]()
- [src/prefect/cli/server.py:1-161]()
- [src/prefect/cli/dev.py:1-231]()
- [src/prefect/testing/cli.py:1-181]()
- [src/prefect/agent.py:9-10]()
- [src/prefect/blocks/core.py:1050-1051]()
- [src/prefect/cli/deployment.py:232-350]()
- [src/prefect/cli/flow_run.py:105-390]()
- [src/prefect/cli/flow.py:40-103]()
- [src/prefect/cli/task_run.py:40-103]()
- [src/prefect/cli/work_pool.py:244-600]()
- [src/prefect/cli/work_queue.py:100-312]()
- [src/prefect/cli/worker.py:117-216]()
- [src/prefect/cli/block.py:161-218]()
- [src/prefect/cli/block.py:161-461]()
- [src/prefect/cli/server.py:45-464]()
- [src/prefect/cli/config.py]()
- [src/prefect/cli/profile.py]()
- [src/prefect/cli/concurrency_limit.py:60-221]()
- [src/prefect/cli/global_concurrency_limit.py:60-221]()
- [src/prefect/cli/variable.py:57-261]()
- [src/prefect/cli/artifact.py:40-103]()
- [src/prefect/cli/dev.py:162-175]()
- [src/prefect/cli/dev.py:178-231]()

---

# Page: Events and Automations

# Events and Automations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/v3/api-ref/python/prefect-events-actions.mdx](docs/v3/api-ref/python/prefect-events-actions.mdx)
- [docs/v3/api-ref/python/prefect-logging-handlers.mdx](docs/v3/api-ref/python/prefect-logging-handlers.mdx)
- [docs/v3/api-ref/python/prefect-server-api-clients.mdx](docs/v3/api-ref/python/prefect-server-api-clients.mdx)
- [docs/v3/api-ref/python/prefect-server-events-actions.mdx](docs/v3/api-ref/python/prefect-server-events-actions.mdx)
- [docs/v3/api-ref/python/prefect-server-events-triggers.mdx](docs/v3/api-ref/python/prefect-server-events-triggers.mdx)
- [docs/v3/api-ref/python/prefect-server-utilities-subscriptions.mdx](docs/v3/api-ref/python/prefect-server-utilities-subscriptions.mdx)
- [docs/v3/api-ref/python/prefect-task_runs.mdx](docs/v3/api-ref/python/prefect-task_runs.mdx)
- [scripts/events-coverage](scripts/events-coverage)
- [src/prefect/automations.py](src/prefect/automations.py)
- [src/prefect/cli/flow_runs_watching.py](src/prefect/cli/flow_runs_watching.py)
- [src/prefect/client/orchestration/_automations/__init__.py](src/prefect/client/orchestration/_automations/__init__.py)
- [src/prefect/client/orchestration/_automations/client.py](src/prefect/client/orchestration/_automations/client.py)
- [src/prefect/client/subscriptions.py](src/prefect/client/subscriptions.py)
- [src/prefect/events/__init__.py](src/prefect/events/__init__.py)
- [src/prefect/events/actions.py](src/prefect/events/actions.py)
- [src/prefect/events/clients.py](src/prefect/events/clients.py)
- [src/prefect/events/filters.py](src/prefect/events/filters.py)
- [src/prefect/events/schemas/automations.py](src/prefect/events/schemas/automations.py)
- [src/prefect/events/schemas/deployment_triggers.py](src/prefect/events/schemas/deployment_triggers.py)
- [src/prefect/events/subscribers.py](src/prefect/events/subscribers.py)
- [src/prefect/logging/clients.py](src/prefect/logging/clients.py)
- [src/prefect/server/api/automations.py](src/prefect/server/api/automations.py)
- [src/prefect/server/api/clients.py](src/prefect/server/api/clients.py)
- [src/prefect/server/api/events.py](src/prefect/server/api/events.py)
- [src/prefect/server/api/templates.py](src/prefect/server/api/templates.py)
- [src/prefect/server/api/validation.py](src/prefect/server/api/validation.py)
- [src/prefect/server/events/actions.py](src/prefect/server/events/actions.py)
- [src/prefect/server/events/clients.py](src/prefect/server/events/clients.py)
- [src/prefect/server/events/jinja_filters.py](src/prefect/server/events/jinja_filters.py)
- [src/prefect/server/events/models/automations.py](src/prefect/server/events/models/automations.py)
- [src/prefect/server/events/models/composite_trigger_child_firing.py](src/prefect/server/events/models/composite_trigger_child_firing.py)
- [src/prefect/server/events/pipeline.py](src/prefect/server/events/pipeline.py)
- [src/prefect/server/events/schemas/automations.py](src/prefect/server/events/schemas/automations.py)
- [src/prefect/server/events/stream.py](src/prefect/server/events/stream.py)
- [src/prefect/server/events/triggers.py](src/prefect/server/events/triggers.py)
- [src/prefect/server/utilities/subscriptions.py](src/prefect/server/utilities/subscriptions.py)
- [src/prefect/server/utilities/user_templates.py](src/prefect/server/utilities/user_templates.py)
- [src/prefect/task_runs.py](src/prefect/task_runs.py)
- [src/prefect/task_worker.py](src/prefect/task_worker.py)
- [src/prefect/testing/fixtures.py](src/prefect/testing/fixtures.py)
- [src/prefect/utilities/schema_tools/hydration.py](src/prefect/utilities/schema_tools/hydration.py)
- [tests/cli/test_flow_run_watching.py](tests/cli/test_flow_run_watching.py)
- [tests/client/test_subscriptions.py](tests/client/test_subscriptions.py)
- [tests/events/client/test_automations_server_compatibility.py](tests/events/client/test_automations_server_compatibility.py)
- [tests/events/client/test_deployment_trigger_schema.py](tests/events/client/test_deployment_trigger_schema.py)
- [tests/events/client/test_events_client.py](tests/events/client/test_events_client.py)
- [tests/events/client/test_events_subscriber.py](tests/events/client/test_events_subscriber.py)
- [tests/events/client/test_flow_run_subscriber.py](tests/events/client/test_flow_run_subscriber.py)
- [tests/events/server/actions/test_actions_service.py](tests/events/server/actions/test_actions_service.py)
- [tests/events/server/actions/test_calling_webhook.py](tests/events/server/actions/test_calling_webhook.py)
- [tests/events/server/actions/test_cancelling_flow_run.py](tests/events/server/actions/test_cancelling_flow_run.py)
- [tests/events/server/actions/test_changing_flow_run_state.py](tests/events/server/actions/test_changing_flow_run_state.py)
- [tests/events/server/actions/test_deleting_flow_run.py](tests/events/server/actions/test_deleting_flow_run.py)
- [tests/events/server/actions/test_jinja_templated_action.py](tests/events/server/actions/test_jinja_templated_action.py)
- [tests/events/server/actions/test_pausing_resuming_automation.py](tests/events/server/actions/test_pausing_resuming_automation.py)
- [tests/events/server/actions/test_pausing_resuming_deployment.py](tests/events/server/actions/test_pausing_resuming_deployment.py)
- [tests/events/server/actions/test_pausing_resuming_work_pool.py](tests/events/server/actions/test_pausing_resuming_work_pool.py)
- [tests/events/server/actions/test_pausing_resuming_work_queue.py](tests/events/server/actions/test_pausing_resuming_work_queue.py)
- [tests/events/server/actions/test_running_deployment.py](tests/events/server/actions/test_running_deployment.py)
- [tests/events/server/actions/test_sending_notification.py](tests/events/server/actions/test_sending_notification.py)
- [tests/events/server/actions/test_suspending_flow_run.py](tests/events/server/actions/test_suspending_flow_run.py)
- [tests/events/server/conftest.py](tests/events/server/conftest.py)
- [tests/events/server/gateway/test_gateway_in.py](tests/events/server/gateway/test_gateway_in.py)
- [tests/events/server/gateway/test_gateway_out.py](tests/events/server/gateway/test_gateway_out.py)
- [tests/events/server/models/test_automations.py](tests/events/server/models/test_automations.py)
- [tests/events/server/models/test_composite_trigger_child_firing.py](tests/events/server/models/test_composite_trigger_child_firing.py)
- [tests/events/server/test_automations_api.py](tests/events/server/test_automations_api.py)
- [tests/events/server/test_clients.py](tests/events/server/test_clients.py)
- [tests/events/server/triggers/conftest.py](tests/events/server/triggers/conftest.py)
- [tests/events/server/triggers/test_basics.py](tests/events/server/triggers/test_basics.py)
- [tests/events/server/triggers/test_composite_triggers.py](tests/events/server/triggers/test_composite_triggers.py)
- [tests/events/server/triggers/test_find_interested_triggers.py](tests/events/server/triggers/test_find_interested_triggers.py)
- [tests/events/server/triggers/test_flow_run_slas.py](tests/events/server/triggers/test_flow_run_slas.py)
- [tests/events/server/triggers/test_regressions.py](tests/events/server/triggers/test_regressions.py)
- [tests/events/server/triggers/test_service.py](tests/events/server/triggers/test_service.py)
- [tests/logging/test_logs_subscriber.py](tests/logging/test_logs_subscriber.py)
- [tests/server/api/test_clients.py](tests/server/api/test_clients.py)
- [tests/server/orchestration/api/test_validation.py](tests/server/orchestration/api/test_validation.py)
- [tests/server/utilities/test_user_templates.py](tests/server/utilities/test_user_templates.py)
- [tests/test_automations.py](tests/test_automations.py)
- [tests/test_task_worker.py](tests/test_task_worker.py)
- [tests/utilities/schema_tools/test_hydration.py](tests/utilities/schema_tools/test_hydration.py)
- [ui-v2/src/components/automations/action-details/action-details.stories.tsx](ui-v2/src/components/automations/action-details/action-details.stories.tsx)
- [ui-v2/src/components/automations/action-details/action-details.tsx](ui-v2/src/components/automations/action-details/action-details.tsx)

</details>



The Prefect Events and Automations system provides a real-time observation and response framework. It allows Prefect to emit granular data about the state of the world (Events), evaluate those events against user-defined criteria (Triggers), and execute automated responses (Actions).

## 1. The Events System

Events are the primary data points for observability in Prefect. Every state change, heart-beat, or custom observation is captured as an `Event` object.

### 1.1. Event Schemas and Structure
An `Event` represents a discrete occurrence. It consists of a name, a primary resource, related resources, and a payload.
- **Resource**: The primary object the event is about (e.g., a Flow Run). [src/prefect/server/events/schemas/events.py:12-30]()
- **Related Resources**: Other objects associated with the event (e.g., the Flow, Deployment, or Work Pool associated with that Flow Run). [src/prefect/server/events/schemas/events.py:33-45]()
- **Payload**: Arbitrary metadata describing the event. [src/prefect/events/utilities.py:35-36]()

### 1.2. Emitting Events
Events are typically emitted using the `emit_event` utility. This function handles the interaction with the `EventsWorker`, which buffers events and sends them to the server asynchronously to avoid blocking execution.

| Component | Responsibility |
| :--- | :--- |
| `emit_event` | High-level API for creating and sending events. [src/prefect/events/utilities.py:30-59]() |
| `EventsWorker` | A `QueueService` that manages a background thread for event delivery. [src/prefect/events/worker.py:64-81]() |
| `EventsClient` | Abstract interface for sending events to an API. [src/prefect/events/clients.py:171-208]() |
| `PrefectEventsClient` | WebSocket-based client for Prefect Server. [src/prefect/events/clients.py:260-275]() |
| `PrefectCloudEventsClient` | Specialized client for Prefect Cloud with specific auth headers. [src/prefect/events/clients.py:370-385]() |

The `get_events_client` function determines which client implementation to return based on the `PREFECT_API_URL` setting. If `PREFECT_SERVER_ALLOW_EPHEMERAL_MODE` is enabled and no API URL is set, it can start an ephemeral server. [src/prefect/events/clients.py:101-133]()

### 1.3. Event Flow: From Code to Server
The following diagram illustrates how an event generated in a flow run reaches the Prefect Server.

**Event Emission Pipeline**
```mermaid
graph TD
    subgraph "Execution_Environment"
        A["emit_event()"] --> B["EventsWorker.instance()"]
        B --> C["QueueService._queue"]
        C --> D["EventsWorker._handle()"]
        D --> E["EventsClient.emit()"]
    end

    subgraph "Network"
        E -- "WebSocket (wss://.../events/in)" --> F["Prefect_API_/events/in"]
    end

    subgraph "Prefect_Server"
        F --> G["EventsPipeline"]
        G --> H["EventPersister"]
    end
```
**Sources:** [src/prefect/events/utilities.py:30-112](), [src/prefect/events/worker.py:64-105](), [src/prefect/events/clients.py:93-94](), [src/prefect/server/events/pipeline.py:34-34](), [src/prefect/server/api/events.py:64-76]()

### 1.4. Event Subscription
The `PrefectEventSubscriber` allows clients to receive a stream of events from the Prefect API. It establishes a WebSocket connection to the `/events/out` endpoint and can filter events based on `EventFilter` criteria. It also supports backfilling events. [src/prefect/events/subscribers.py:100-115](), [src/prefect/server/api/events.py:83-160]()

The `get_events_subscriber` function, similar to `get_events_client`, selects the appropriate subscriber based on the API URL and ephemeral mode settings. [src/prefect/events/clients.py:136-170]()

**Event Subscription Pipeline**
```mermaid
graph TD
    subgraph "Prefect_Server"
        A["EventsPipeline"] --> B["EventPublisher"]
        B --> C["Prefect_API_/events/out"]
    end

    subgraph "Network"
        C -- "WebSocket (wss://.../events/out)" --> D["PrefectEventSubscriber"]
    end

    subgraph "Client_Environment"
        D --> E["EventFilter"]
        E --> F["Client_Application"]
    end
```
**Sources:** [src/prefect/events/subscribers.py:100-115](), [src/prefect/server/api/events.py:83-160](), [src/prefect/events/clients.py:97-98]()

## 2. Automations and Triggers

Automations are the logic layer that connects Events to Actions. An `Automation` consists of a `Trigger` and one or more `Actions`.

### 2.1. Triggers
Triggers define the conditions under which an automation should fire. Prefect supports several postures:
- **Reactive**: Fires when a certain number of matching events are observed within a time window. [src/prefect/events/schemas/automations.py:184]()
- **Proactive**: Fires when expected events *fail* to arrive within a specific timeframe (e.g., a "Late" run). [src/prefect/events/schemas/automations.py:184]()
- **Metric**: A posture for triggers that are designed to track metrics over time, not directly fire actions. [src/prefect/events/schemas/automations.py:43]()
- **Composite**: Combines multiple triggers using `Any` or `All` logic via `CompositeTrigger`. [src/prefect/server/events/schemas/automations.py:53-54]()

The `evaluate` function in `src/prefect/server/events/triggers.py` is responsible for checking if an incoming event or a proactive check satisfies an automation's trigger conditions. It manages "buckets" of events to count occurrences within specified time windows. [src/prefect/server/events/triggers.py:88-94]()

### 2.2. Automations API
The server provides a REST API for managing automations. The `PrefectClient` provides methods to create, read, update, and delete these entities, while the server-side logic is handled by the `automations` router. [src/prefect/server/api/automations.py:1-50]()

**Triggers and Actions Code Mapping**
```mermaid
classDiagram
    class Automation {
        +UUID id
        +str name
        +Trigger trigger
        +List~Action~ actions
    }
    class Trigger {
        <<abstract>>
        +str type
        +describe_for_cli()
        +set_deployment_id(UUID)
        +owner_resource(): Optional~str~
        +actions(): List~ActionTypes~
        +as_automation(): AutomationCore
    }
    class ResourceTrigger {
        +ResourceSpecification match
        +Union~ResourceSpecification, List~ResourceSpecification~~ match_related
    }
    class EventTrigger {
        +Set~str~ after
        +Set~str~ expect
        +Set~str~ for_each
        +Posture posture
        +int threshold
        +timedelta within
    }
    class CompositeTrigger {
        +Literal~"any", "all"~ operator
        +List~TriggerTypes~ triggers
    }
    class Action {
        <<abstract>>
        +str type
        +act(TriggeredAction)
        +fail(TriggeredAction, str)
    }
    class RunDeployment {
        +Literal~"selected", "inferred"~ source
        +Optional~UUID~ deployment_id
        +Optional~Dict~str, Any~~ parameters
        +Optional~Dict~str, Any~~ job_variables
        +NonNegativeTimeDelta schedule_after
    }
    class PauseDeployment
    class ResumeDeployment
    class ChangeFlowRunState
    class CancelFlowRun
    class DeleteFlowRun
    class ResumeFlowRun
    class SuspendFlowRun
    class CallWebhook
    class SendNotification
    class PauseWorkPool
    class ResumeWorkPool
    class PauseWorkQueue
    class ResumeWorkQueue

    Automation "1" *-- "1" Trigger
    Automation "1" *-- "n" Action
    Trigger <|-- ResourceTrigger
    ResourceTrigger <|-- EventTrigger
    Trigger <|-- CompositeTrigger
    Action <|-- RunDeployment
    Action <|-- PauseDeployment
    Action <|-- ResumeDeployment
    Action <|-- ChangeFlowRunState
    Action <|-- CancelFlowRun
    Action <|-- DeleteFlowRun
    Action <|-- ResumeFlowRun
    Action <|-- SuspendFlowRun
    Action <|-- CallWebhook
    Action <|-- SendNotification
    Action <|-- PauseWorkPool
    Action <|-- ResumeWorkPool
    Action <|-- PauseWorkQueue
    Action <|-- ResumeWorkQueue
```
**Sources:** [src/prefect/events/schemas/automations.py:46-152](), [src/prefect/server/events/actions.py:114-128](), [src/prefect/server/events/schemas/automations.py:51-60](), [src/prefect/events/schemas/automations.py:104-145](), [src/prefect/events/schemas/automations.py:147-207](), [src/prefect/events/schemas/automations.py:209-220](), [src/prefect/events/actions.py:114-128](), [src/prefect/events/actions.py:60-86](), [src/prefect/events/actions.py:88-94](), [src/prefect/events/actions.py:96-102](), [src/prefect/events/actions.py:104-121](), [src/prefect/events/actions.py:123-129](), [src/prefect/events/actions.py:131-137](), [src/prefect/events/actions.py:139-145](), [src/prefect/events/actions.py:147-153](), [src/prefect/events/actions.py:155-166](), [src/prefect/events/actions.py:168-179](), [src/prefect/events/actions.py:192-198](), [src/prefect/events/actions.py:200-206](), [src/prefect/events/actions.py:219-225](), [src/prefect/events/actions.py:227-233]()

## 3. Automated Responses (Actions)

When a trigger's criteria are met, the server generates a `TriggeredAction` which is then processed by an action handler. The `Action` base class defines the `act` method that concrete actions must implement. [src/prefect/server/events/actions.py:126-128]()

### 3.1. Common Action Types
- **RunDeployment**: Triggers a new flow run for a specific deployment using `DeploymentFlowRunCreate`. [src/prefect/events/actions.py:60-86]()
- **Pause/Resume Deployment**: Modifies the schedule or status of a deployment. [src/prefect/events/actions.py:88-102]()
- **ChangeFlowRunState**: Changes the state of a flow run. [src/prefect/events/actions.py:104-121]()
- **CancelFlowRun**: Cancels a flow run. [src/prefect/events/actions.py:123-129]()
- **DeleteFlowRun**: Deletes a flow run. [src/prefect/events/actions.py:131-137]()
- **ResumeFlowRun**: Resumes a suspended flow run. [src/prefect/events/actions.py:139-145]()
- **SuspendFlowRun**: Suspends a flow run. [src/prefect/events/actions.py:147-153]()
- **CallWebhook**: Sends an HTTP request to an external service via the `Webhook` block. [src/prefect/events/actions.py:155-166]()
- **SendNotification**: Sends a message via a `NotificationBlock` (e.g., Slack, Email). [src/prefect/events/actions.py:168-179]()
- **Pause/Resume Work Pool**: Changes the status of a work pool. [src/prefect/events/actions.py:192-206]()
- **Pause/Resume Work Queue**: Changes the status of a work queue. [src/prefect/events/actions.py:219-233]()

The `ActionFailed` exception is raised when an action cannot be completed, leading to an `automation.action.failed` event being emitted. [src/prefect/server/events/actions.py:109-112](), [src/prefect/server/events/actions.py:198-201]()

### 3.2. Template Rendering
Actions often use Jinja2 templates to include event data in their execution. The `render_user_template` utility is used to inject `event` and `target` data into action payloads. This allows for dynamic content in notifications, webhooks, and other actions. [src/prefect/server/events/actions.py:77-85](), [src/prefect/server/utilities/user_templates.py:83-84]()
The `HydrationContext` and `hydrate` functions are used to process templates and resolve variables, including `WorkspaceVariable` and `ValidJinja` placeholders. [src/prefect/utilities/schema_tools/hydration.py:10-11](), [src/prefect/utilities/schema_tools/hydration.py:100-101]()

## 4. Deployment Triggers
Deployment triggers are a specialized form of automation defined directly on a deployment. They allow users to define "event-driven" deployments that run automatically when specific events occur in the workspace. [src/prefect/events/schemas/deployment_triggers.py:10-50]()

When a deployment is created with a `triggers` list, the `as_automation()` method on the trigger class is used to translate these into standard `Automation` objects with a `RunDeployment` action pointing back to the deployment. [src/prefect/events/schemas/automations.py:81-101]()

## 5. Summary of Key Classes

| Class | Location | Purpose |
| :--- | :--- | :--- |
| `Event` | `src/prefect/events/schemas/events.py` | The data model for all system observations. |
| `EventsWorker` | `src/prefect/events/worker.py` | Manages background emission of events from the client. |
| `PrefectEventsClient` | `src/prefect/events/clients.py` | Handles WebSocket communication with the API for emitting events. |
| `PrefectEventSubscriber` | `src/prefect/events/subscribers.py` | Handles WebSocket communication with the API for receiving events. |
| `Automation` | `src/prefect/server/events/schemas/automations.py` | The server-side model for an automation rule. |
| `EventTrigger` | `src/prefect/server/events/schemas/automations.py` | Defines conditions for an automation to fire based on events. |
| `Action` | `src/prefect/server/events/actions.py` | Base class for all automated responses. |
| `OrchestrationClient` | `src/prefect/server/api/clients.py` | Internal client used by actions to interact with the Prefect API. |

**Sources:** [src/prefect/events/clients.py:171-208](), [src/prefect/events/worker.py:64-81](), [src/prefect/events/clients.py:260-275](), [src/prefect/events/subscribers.py:100-115](), [src/prefect/server/events/schemas/automations.py:46-52](), [src/prefect/server/events/schemas/automations.py:147-207](), [src/prefect/server/events/actions.py:114-128](), [src/prefect/server/api/clients.py:66-67]()

---

# Page: Server and Database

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

# Page: FastAPI Server

# FastAPI Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [client/pyproject.toml](client/pyproject.toml)
- [docs/v3/api-ref/python/prefect-events-filters.mdx](docs/v3/api-ref/python/prefect-events-filters.mdx)
- [docs/v3/api-ref/python/prefect-server-events-filters.mdx](docs/v3/api-ref/python/prefect-server-events-filters.mdx)
- [docs/v3/api-ref/python/prefect-server-schemas-filters.mdx](docs/v3/api-ref/python/prefect-server-schemas-filters.mdx)
- [docs/v3/api-ref/python/prefect-server-utilities-text_search_parser.mdx](docs/v3/api-ref/python/prefect-server-utilities-text_search_parser.mdx)
- [pyproject.toml](pyproject.toml)
- [src/integrations/prefect-redis/prefect_redis/cleanup_queue.py](src/integrations/prefect-redis/prefect_redis/cleanup_queue.py)
- [src/integrations/prefect-redis/tests/test_cleanup_queue.py](src/integrations/prefect-redis/tests/test_cleanup_queue.py)
- [src/prefect/bundles/_file_collector.py](src/prefect/bundles/_file_collector.py)
- [src/prefect/server/api/_ui_static.py](src/prefect/server/api/_ui_static.py)
- [src/prefect/server/api/artifacts.py](src/prefect/server/api/artifacts.py)
- [src/prefect/server/api/deployments.py](src/prefect/server/api/deployments.py)
- [src/prefect/server/api/flow_runs.py](src/prefect/server/api/flow_runs.py)
- [src/prefect/server/api/flows.py](src/prefect/server/api/flows.py)
- [src/prefect/server/api/saved_searches.py](src/prefect/server/api/saved_searches.py)
- [src/prefect/server/api/server.py](src/prefect/server/api/server.py)
- [src/prefect/server/api/task_runs.py](src/prefect/server/api/task_runs.py)
- [src/prefect/server/api/ui/__init__.py](src/prefect/server/api/ui/__init__.py)
- [src/prefect/server/api/ui/flows.py](src/prefect/server/api/ui/flows.py)
- [src/prefect/server/api/ui/task_runs.py](src/prefect/server/api/ui/task_runs.py)
- [src/prefect/server/api/work_queues.py](src/prefect/server/api/work_queues.py)
- [src/prefect/server/api/workers.py](src/prefect/server/api/workers.py)
- [src/prefect/server/events/counting.py](src/prefect/server/events/counting.py)
- [src/prefect/server/events/filters.py](src/prefect/server/events/filters.py)
- [src/prefect/server/events/schemas/events.py](src/prefect/server/events/schemas/events.py)
- [src/prefect/server/events/storage/database.py](src/prefect/server/events/storage/database.py)
- [src/prefect/server/models/artifacts.py](src/prefect/server/models/artifacts.py)
- [src/prefect/server/models/deployments.py](src/prefect/server/models/deployments.py)
- [src/prefect/server/models/task_runs.py](src/prefect/server/models/task_runs.py)
- [src/prefect/server/models/work_queues.py](src/prefect/server/models/work_queues.py)
- [src/prefect/server/models/workers.py](src/prefect/server/models/workers.py)
- [src/prefect/server/orchestration/core_policy.py](src/prefect/server/orchestration/core_policy.py)
- [src/prefect/server/schemas/states.py](src/prefect/server/schemas/states.py)
- [src/prefect/server/services/__init__.py](src/prefect/server/services/__init__.py)
- [src/prefect/server/services/cleanup_reconciler.py](src/prefect/server/services/cleanup_reconciler.py)
- [src/prefect/server/utilities/database.py](src/prefect/server/utilities/database.py)
- [src/prefect/server/utilities/worker_channel.py](src/prefect/server/utilities/worker_channel.py)
- [src/prefect/server/utilities/worker_channel_cleanup.py](src/prefect/server/utilities/worker_channel_cleanup.py)
- [src/prefect/server/worker_communication/cleanup_queue/__init__.py](src/prefect/server/worker_communication/cleanup_queue/__init__.py)
- [src/prefect/server/worker_communication/cleanup_queue/memory.py](src/prefect/server/worker_communication/cleanup_queue/memory.py)
- [src/prefect/utilities/filesystem/__init__.py](src/prefect/utilities/filesystem/__init__.py)
- [tests/events/server/test_events_queries.py](tests/events/server/test_events_queries.py)
- [tests/server/api/test_server.py](tests/server/api/test_server.py)
- [tests/server/models/test_artifacts.py](tests/server/models/test_artifacts.py)
- [tests/server/models/test_deployments.py](tests/server/models/test_deployments.py)
- [tests/server/models/test_workers.py](tests/server/models/test_workers.py)
- [tests/server/orchestration/api/test_deployments.py](tests/server/orchestration/api/test_deployments.py)
- [tests/server/orchestration/api/test_flow_runs.py](tests/server/orchestration/api/test_flow_runs.py)
- [tests/server/orchestration/api/test_flows.py](tests/server/orchestration/api/test_flows.py)
- [tests/server/orchestration/api/test_task_runs.py](tests/server/orchestration/api/test_task_runs.py)
- [tests/server/orchestration/api/test_work_queues.py](tests/server/orchestration/api/test_work_queues.py)
- [tests/server/orchestration/api/test_worker_channel_cleanup_dispatcher.py](tests/server/orchestration/api/test_worker_channel_cleanup_dispatcher.py)
- [tests/server/orchestration/api/test_worker_channel_cleanup_registry.py](tests/server/orchestration/api/test_worker_channel_cleanup_registry.py)
- [tests/server/orchestration/api/test_workers.py](tests/server/orchestration/api/test_workers.py)
- [tests/server/orchestration/api/worker_channel_cleanup_test_utils.py](tests/server/orchestration/api/worker_channel_cleanup_test_utils.py)
- [tests/server/orchestration/test_core_policy.py](tests/server/orchestration/test_core_policy.py)
- [tests/server/utilities/test_database.py](tests/server/utilities/test_database.py)
- [tests/server/utilities/test_worker_channel_observability.py](tests/server/utilities/test_worker_channel_observability.py)
- [tests/typesafety/test_automations.yml](tests/typesafety/test_automations.yml)
- [tests/typesafety/test_flows.yml](tests/typesafety/test_flows.yml)
- [tests/typesafety/test_tasks.yml](tests/typesafety/test_tasks.yml)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This document covers the Prefect FastAPI server, which provides the REST API layer for orchestrating workflows, managing deployments, and persisting state. The server is implemented as a FastAPI application served via uvicorn and exposes endpoints for flows, deployments, task runs, blocks, and work pools.

The server architecture is designed to be asynchronous, utilizing `anyio` for concurrency and SQLAlchemy's async extension for database interactions [src/prefect/server/api/server.py:30-33](). It handles complex orchestration logic, including state transitions, concurrency limits, and background maintenance tasks.

## Server Architecture

### FastAPI Application Factory

The Prefect server is built using FastAPI and follows a factory pattern for application creation. The core factory function is `create_app()` located in `src/prefect/server/api/server.py`. This function constructs the FastAPI application instance, registers API routers, configures middleware, and optionally initializes background services [src/prefect/server/api/server.py:448-470]().

#### Server Startup Methods

```mermaid
graph TB
    subgraph "Entry Points"
        DevCLI["prefect dev api<br/>(dev.py:132)"]
        ProdCLI["prefect server start"]
        DirectUvi["uvicorn --factory"]
    end

    subgraph "App Construction (server/api/server.py)"
        Factory["create_app()"]
        FastAPIApp["FastAPI() instance"]
        RegisterRoutes["Include API_ROUTERS"]
        ConfigMiddleware["Add Middleware Stack"]
        InitServices["Initialize Services<br/>(Conditional)"]
    end
    
    DevCLI --> Factory
    ProdCLI --> Factory
    DirectUvi --> Factory
    
    Factory --> FastAPIApp
    Factory --> RegisterRoutes
    Factory --> ConfigMiddleware
    Factory --> InitServices
    
    RegisterRoutes --> Routers["flow_runs, deployments,<br/>task_runs, blocks, etc."]
    ConfigMiddleware --> CORS["CORSMiddleware"]
    ConfigMiddleware --> GZip["GZipMiddleware"]
    ConfigMiddleware --> Limit["RequestLimitMiddleware"]
    
    InitServices --> Scheduler["Scheduler service"]
    InitServices --> LateRuns["Late runs service"]
    InitServices --> Foreman["Foreman service"]
```

**Server Startup Modes:**

| Mode | Command | Use Case |
|------|---------|----------|
| **Development** | `prefect dev api` | Local development with hot-reload [src/prefect/cli/dev.py:132-197]() |
| **Production** | `prefect server start` | Production server with services |
| **API-Only** | `uvicorn --factory prefect.server.api.server:create_app` | Stateless API for scaling [src/prefect/server/api/server.py:448]() |

Sources: [src/prefect/server/api/server.py:93-124](), [src/prefect/server/api/server.py:448-470](), [src/prefect/cli/dev.py:132-160]()

### Application Lifecycle and Services

The server supports background services that handle scheduled operations. These services are categorized into `RunInEphemeralServers` (always run) and `RunInWebservers` (configurable via settings) [src/prefect/server/services/__init__.py:10-11]().

#### Application Initialization Flow

```mermaid
graph TB
    Start["create_app(ephemeral=False)"] --> Base["Create FastAPI Instance"]
    Base --> Routers["Include API_ROUTERS"]
    
    subgraph "Middleware Stack"
        Base --> Gzip["GZipMiddleware"]
        Base --> CORS["CORSMiddleware"]
        Base --> ReqLimit["RequestLimitMiddleware"]
    end

    subgraph "Exception Handlers"
        Base --> ValExc["validation_exception_handler"]
        Base --> IntegExc["integrity_exception_handler"]
        Base --> ObjNotFound["ObjectNotFoundError handler"]
    end

    Base --> Lifespan["Lifespan Context Manager"]
    Lifespan --> Services{"Run Services?"}
    
    Services -->|"Yes"| StartSvc["Start Background Services"]
    StartSvc --> Sched["Scheduler"]
    StartSvc --> Late["LateRuns"]
    StartSvc --> Fore["Foreman"]
    StartSvc --> Tele["Telemetry"]
```

**Middleware and Safety:**
- **RequestLimitMiddleware**: Limits concurrent requests to prevent SQLite lock contention [src/prefect/server/api/server.py:181-197]().
- **SQLite Locked Filter**: Suppresses retryable SQLite "database is locked" logs (e.g., `SQLITE_BUSY`) to reduce noise [src/prefect/server/api/server.py:141-163]().
- **GZipMiddleware**: Compresses responses larger than 1000 bytes [src/prefect/server/api/server.py:488]().

Sources: [src/prefect/server/api/server.py:181-230](), [src/prefect/server/api/server.py:448-520](), [src/prefect/server/services/__init__.py:10-11]()

### Async Utilities

The server relies heavily on `prefect.utilities.asyncutils` for interoperability between sync and async contexts.

| Utility | Function | Description |
|---------|----------|-------------|
| `run_coro_as_sync` | Runs a coroutine from a sync context | Schedules coroutines in the "run sync" event loop to prevent deadlocks. |
| `run_sync_in_worker_thread` | Runs sync fn in thread | Uses `anyio.to_thread.run_sync` with a custom capacity limiter. |
| `create_task` | Enhanced `asyncio.create_task` | Prevents garbage collection of background tasks before completion. |

Sources: [src/prefect/utilities/asyncutils.py:1-248]()

## API Endpoints Structure

The API is organized into functional routers defined in `src/prefect/server/api/`.

```mermaid
graph TD
    A[Prefect FastAPI Server] --> B(API Routers)
    B --> FlowRuns["/flow_runs (src/prefect/server/api/flow_runs.py)"]
    B --> Deployments["/deployments (src/prefect/server/api/deployments.py)"]
    B --> TaskRuns["/task_runs (src/prefect/server/api/task_runs.py)"]
    B --> WorkPools["/work_pools (src/prefect/server/api/workers.py)"]
    B --> WorkQueues["/work_queues (src/prefect/server/api/work_queues.py)"]
    B --> Artifacts["/artifacts (src/prefect/server/api/artifacts.py)"]
    B --> Logs["/logs (src/prefect/server/api/logs.py)"]
    B --> Events["/events (src/prefect/server/api/events.py)"]
    B --> Automations["/automations (src/prefect/server/api/automations.py)"]
    B --> ConcurrencyLimits["/concurrency_limits (src/prefect/server/api/concurrency_limits.py)"]
    B --> BlockTypes["/block_types (src/prefect/server/api/block_types.py)"]
    B --> BlockDocuments["/block_documents (src/prefect/server/api/block_documents.py)"]
    B --> Variables["/variables (src/prefect/server/api/variables.py)"]
    B --> Admin["/admin (src/prefect/server/api/admin.py)"]
    B --> UI["/ui (src/prefect/server/api/ui/*.py)"]
```
Sources: [src/prefect/server/api/server.py:102-133]()

### Core Orchestration Endpoints

#### Flow Runs (`/flow_runs`)
Handles the lifecycle of flow executions.
- **POST `/`**: Creates a flow run. If no state is provided, it defaults to `PENDING` [src/prefect/server/api/flow_runs.py:104-131]().
- **PATCH `/{id}`**: Updates flow run metadata, including `job_variables` for scheduled runs [src/prefect/server/api/flow_runs.py:185-202]().
- **POST `/{id}/set_state`**: The primary orchestration endpoint for state transitions [src/prefect/server/api/flow_runs.py:290]().

#### Deployments (`/deployments`)
Manages deployment definitions and scheduling.
- **POST `/`**: Upserts a deployment. If schedules are active, it triggers the creation of flow runs [src/prefect/server/api/deployments.py:65-163]().
- **POST `/{id}/create_flow_run`**: Manually triggers a flow run from a deployment, hydrating parameters and validating job variables [src/prefect/server/api/deployments.py:344-428]().

#### Task Runs (`/task_runs`)
Manages individual task execution state.
- **POST `/`**: Creates a task run, defaulting to `PENDING` if no state is provided [src/prefect/server/api/task_runs.py:51-92]().
- **POST `/history`**: Aggregates task run data over time for UI charts [src/prefect/server/api/task_runs.py:133-174]().

### Work Management and Workers

#### Work Pools (`/work_pools`)
Distributes work to workers.
- **POST `/`**: Creates a work pool [src/prefect/server/api/workers.py:270]().
- **WebSocket `/{name}/worker`**: Established for worker communication, including heartbeats and work pool snapshots [src/prefect/server/api/workers.py:663-710]().

#### Work Queues (`/work_queues`)
Manages queues within work pools.
- **POST `/`**: Creates a work queue [src/prefect/server/api/work_queues.py:60]().
- **POST `/{id}/get_scheduled_flow_runs`**: Retrieves scheduled flow runs for a given work queue [src/prefect/server/api/work_queues.py:200]().

#### Worker Channel Capabilities
The server negotiates capabilities with workers over WebSockets, including:
- `WORKER_HEARTBEAT_CAPABILITY`
- `WORK_POOL_SNAPSHOT_CAPABILITY`
- `CLEANUP_DELIVERY_CAPABILITY` [src/prefect/server/api/workers.py:27-31]()

### Artifacts (`/artifacts`)
Manages artifacts generated by flow and task runs.
- **POST `/`**: Creates an artifact [src/prefect/server/api/artifacts.py:49]().
- **GET `/{id}`**: Retrieves an artifact by ID [src/prefect/server/api/artifacts.py:100]().

### Logs (`/logs`)
Provides access to logs from flow and task runs.
- **POST `/`**: Creates log entries [src/prefect/server/api/logs.py:49]().
- **POST `/filter`**: Retrieves log entries based on filters [src/prefect/server/api/logs.py:100]().

### Events (`/events`)
Handles the ingestion and querying of events.
- **POST `/`**: Ingests a batch of events [src/prefect/server/api/events.py:100]().
- **POST `/filter`**: Queries events based on various filters [src/prefect/server/api/events.py:150]().

### Automations (`/automations`)
Manages automated responses to events.
- **POST `/`**: Creates an automation [src/prefect/server/api/automations.py:60]().
- **POST `/{id}/trigger`**: Manually triggers an automation [src/prefect/server/api/automations.py:200]().

Sources: [src/prefect/server/api/flow_runs.py:68-186](), [src/prefect/server/api/deployments.py:65-428](), [src/prefect/server/api/task_runs.py:51-174](), [src/prefect/server/api/workers.py:27-710](), [src/prefect/server/api/work_queues.py:60-200](), [src/prefect/server/api/artifacts.py:49-100](), [src/prefect/server/api/logs.py:49-100](), [src/prefect/server/api/events.py:100-150](), [src/prefect/server/api/automations.py:60-200]()

## Request and Orchestration Flow

### State Transition Logic

When a client requests a state transition (e.g., via `POST /flow_runs/{id}/set_state`), the server uses an orchestration policy engine.

```mermaid
sequenceDiagram
    participant Client
    participant Router as flow_runs.py
    participant Models as models/flow_runs.py
    participant Engine as OrchestrationEngine
    participant DB as PrefectDBInterface

    Client->>Router: set_flow_run_state(id, state)
    Router->>DB: session_context(begin_transaction=True)
    Router->>Models: set_flow_run_state(session, id, state)
    Models->>Engine: Orchestrate transition
    Note over Engine: Check CoreFlowPolicy & GlobalPolicy
    Engine-->>Models: OrchestrationResult (ACCEPT/REJECT/WAIT)
    Models->>DB: Update FlowRun table
    DB-->>Router: Commit Transaction
    Router-->>Client: OrchestrationResult + New State
```

**Orchestration Results:**
- **ACCEPT**: The state transition is valid and applied [src/prefect/server/schemas/responses.py:30]().
- **REJECT**: The transition violates a policy (e.g., trying to run a cancelled flow) [src/prefect/server/schemas/responses.py:31]().
- **WAIT**: The client should wait (e.g., due to concurrency limits) before retrying [src/prefect/server/schemas/responses.py:33]().

### Orchestration Policies
The server enforces rules via `CoreFlowPolicy` and `CoreTaskPolicy` [src/prefect/server/orchestration/core_policy.py:111-154]().
- **Flow Rules**: `RetryFailedFlows`, `ReleaseFlowConcurrencySlots`, `HandlePausingFlows` [src/prefect/server/orchestration/core_policy.py:133-150]().
- **Task Rules**: `CacheRetrieval`, `CacheInsertion`, `RetryFailedTasks` [src/prefect/server/orchestration/core_policy.py:176-187]().

Sources: [src/prefect/server/api/flow_runs.py:290](), [src/prefect/server/schemas/responses.py:27-166](), [src/prefect/server/orchestration/core_policy.py:111-190]()

## Background Services

The server includes several background services defined in `src/prefect/server/services/`.

| Service | Role | Implementation |
|---------|------|----------------|
| **Scheduler** | Creates flow runs for active deployment schedules [src/prefect/server/services/scheduler.py:35]() | Periodically queries deployments and inserts `Scheduled` runs. |
| **LateRuns** | Identifies runs that missed their start time [src/prefect/server/services/late_runs.py:23]() | Transitions `Scheduled` runs to `Late` if they exceed the lateness threshold. |
| **Foreman** | General maintenance and cleanup [src/prefect/server/services/foreman.py:26]() | Handles resource cleanup and background bookkeeping. |
| **CancellationCleanup** | Cleans up artifacts/resources for cancelled runs [src/prefect/server/services/cancellation_cleanup.py:23]() | Ensures infrastructure is released when a run is terminated. |
| **CleanupReconciler** | Reconciles cleanup tasks for workers [src/prefect/server/services/cleanup_reconciler.py:23]() | Manages cleanup tasks that workers are responsible for. |

Sources: [src/prefect/server/services/scheduler.py:35](), [src/prefect/server/services/late_runs.py:23](), [src/prefect/server/services/foreman.py:26](), [src/prefect/server/services/cancellation_cleanup.py:23](), [src/prefect/server/services/cleanup_reconciler.py:23]()

## Server Configuration and Startup

### Development Server with Hot-Reload

The `prefect dev api` command uses `uvicorn` with a process watcher to enable hot-reloading.

```python
# From src/prefect/cli/dev.py:148-158
command = [
    sys.executable,
    "-m",
    "uvicorn",
    "--factory",
    "prefect.server.api.server:create_app",
    "--host", str(host),
    "--port", str(port),
    "--log-level", log_level.lower(),
]
```

It uses `watchfiles.awatch` to monitor the source directory and restart the subprocess on changes [src/prefect/cli/dev.py:170-196]().

### OpenAPI Schema Generation

The server can generate its own OpenAPI specification, which is used for UI client generation [ui-v2/src/api/prefect.ts:1-6]().

```python
# From src/prefect/cli/dev.py:63-78
app = create_app(ephemeral=True)
schema = app.openapi()
# ... customization of schema info ...
with open(schema_path, "w") as f:
    json.dump(schema, f)
```

Sources: [src/prefect/cli/dev.py:56-78](), [src/prefect/cli/dev.py:132-197](), [ui-v2/src/api/prefect.ts:1-40]()

---

# Page: Database Models and Orchestration Policies

# Database Models and Orchestration Policies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benches/bench_block_schemas.py](benches/bench_block_schemas.py)
- [benches/bench_count_flow_runs.py](benches/bench_count_flow_runs.py)
- [docs/v3/advanced/api-client.mdx](docs/v3/advanced/api-client.mdx)
- [src/prefect/_internal/integrations.py](src/prefect/_internal/integrations.py)
- [src/prefect/_internal/schemas/validators.py](src/prefect/_internal/schemas/validators.py)
- [src/prefect/client/orchestration/__init__.py](src/prefect/client/orchestration/__init__.py)
- [src/prefect/client/orchestration/_deployments/client.py](src/prefect/client/orchestration/_deployments/client.py)
- [src/prefect/client/orchestration/_flow_runs/client.py](src/prefect/client/orchestration/_flow_runs/client.py)
- [src/prefect/client/orchestration/_flows/client.py](src/prefect/client/orchestration/_flows/client.py)
- [src/prefect/client/schemas/actions.py](src/prefect/client/schemas/actions.py)
- [src/prefect/client/schemas/filters.py](src/prefect/client/schemas/filters.py)
- [src/prefect/client/schemas/objects.py](src/prefect/client/schemas/objects.py)
- [src/prefect/client/schemas/responses.py](src/prefect/client/schemas/responses.py)
- [src/prefect/server/__init__.py](src/prefect/server/__init__.py)
- [src/prefect/server/api/__init__.py](src/prefect/server/api/__init__.py)
- [src/prefect/server/api/block_documents.py](src/prefect/server/api/block_documents.py)
- [src/prefect/server/api/csrf_token.py](src/prefect/server/api/csrf_token.py)
- [src/prefect/server/api/deployments.py](src/prefect/server/api/deployments.py)
- [src/prefect/server/api/flow_runs.py](src/prefect/server/api/flow_runs.py)
- [src/prefect/server/api/flows.py](src/prefect/server/api/flows.py)
- [src/prefect/server/api/logs.py](src/prefect/server/api/logs.py)
- [src/prefect/server/api/run_history.py](src/prefect/server/api/run_history.py)
- [src/prefect/server/api/saved_searches.py](src/prefect/server/api/saved_searches.py)
- [src/prefect/server/api/task_runs.py](src/prefect/server/api/task_runs.py)
- [src/prefect/server/api/ui/flow_runs.py](src/prefect/server/api/ui/flow_runs.py)
- [src/prefect/server/collection_blocks_data.json](src/prefect/server/collection_blocks_data.json)
- [src/prefect/server/database/_migrations/MIGRATION-NOTES.md](src/prefect/server/database/_migrations/MIGRATION-NOTES.md)
- [src/prefect/server/database/_migrations/env.py](src/prefect/server/database/_migrations/env.py)
- [src/prefect/server/database/_migrations/versions/postgresql/2026_05_05_000000_7218aad17905_add_block_document_reference_self_check.py](src/prefect/server/database/_migrations/versions/postgresql/2026_05_05_000000_7218aad17905_add_block_document_reference_self_check.py)
- [src/prefect/server/database/_migrations/versions/postgresql/2026_07_20_000000_50737cdaee36_add_event_resources_event_id_index.py](src/prefect/server/database/_migrations/versions/postgresql/2026_07_20_000000_50737cdaee36_add_event_resources_event_id_index.py)
- [src/prefect/server/database/_migrations/versions/sqlite/2026_05_05_000000_2095de406cbe_add_block_document_reference_self_check.py](src/prefect/server/database/_migrations/versions/sqlite/2026_05_05_000000_2095de406cbe_add_block_document_reference_self_check.py)
- [src/prefect/server/database/_migrations/versions/sqlite/2026_07_20_000000_14806cb26270_add_event_resources_event_id_index.py](src/prefect/server/database/_migrations/versions/sqlite/2026_07_20_000000_14806cb26270_add_event_resources_event_id_index.py)
- [src/prefect/server/database/configurations.py](src/prefect/server/database/configurations.py)
- [src/prefect/server/database/dependencies.py](src/prefect/server/database/dependencies.py)
- [src/prefect/server/database/interface.py](src/prefect/server/database/interface.py)
- [src/prefect/server/database/orm_models.py](src/prefect/server/database/orm_models.py)
- [src/prefect/server/database/query_components.py](src/prefect/server/database/query_components.py)
- [src/prefect/server/models/__init__.py](src/prefect/server/models/__init__.py)
- [src/prefect/server/models/block_documents.py](src/prefect/server/models/block_documents.py)
- [src/prefect/server/models/block_registration.py](src/prefect/server/models/block_registration.py)
- [src/prefect/server/models/block_schemas.py](src/prefect/server/models/block_schemas.py)
- [src/prefect/server/models/block_types.py](src/prefect/server/models/block_types.py)
- [src/prefect/server/models/concurrency_limits.py](src/prefect/server/models/concurrency_limits.py)
- [src/prefect/server/models/concurrency_limits_v2.py](src/prefect/server/models/concurrency_limits_v2.py)
- [src/prefect/server/models/csrf_token.py](src/prefect/server/models/csrf_token.py)
- [src/prefect/server/models/deployments.py](src/prefect/server/models/deployments.py)
- [src/prefect/server/models/flow_runs.py](src/prefect/server/models/flow_runs.py)
- [src/prefect/server/models/flows.py](src/prefect/server/models/flows.py)
- [src/prefect/server/models/logs.py](src/prefect/server/models/logs.py)
- [src/prefect/server/models/storage_defaults.py](src/prefect/server/models/storage_defaults.py)
- [src/prefect/server/orchestration/core_policy.py](src/prefect/server/orchestration/core_policy.py)
- [src/prefect/server/orchestration/global_policy.py](src/prefect/server/orchestration/global_policy.py)
- [src/prefect/server/orchestration/policies.py](src/prefect/server/orchestration/policies.py)
- [src/prefect/server/orchestration/rules.py](src/prefect/server/orchestration/rules.py)
- [src/prefect/server/schemas/__init__.py](src/prefect/server/schemas/__init__.py)
- [src/prefect/server/schemas/actions.py](src/prefect/server/schemas/actions.py)
- [src/prefect/server/schemas/core.py](src/prefect/server/schemas/core.py)
- [src/prefect/server/schemas/filters.py](src/prefect/server/schemas/filters.py)
- [src/prefect/server/schemas/graph.py](src/prefect/server/schemas/graph.py)
- [src/prefect/server/schemas/responses.py](src/prefect/server/schemas/responses.py)
- [src/prefect/server/schemas/sorting.py](src/prefect/server/schemas/sorting.py)
- [src/prefect/server/schemas/states.py](src/prefect/server/schemas/states.py)
- [src/prefect/settings/models/server/database.py](src/prefect/settings/models/server/database.py)
- [tests/_internal/test_integrations.py](tests/_internal/test_integrations.py)
- [tests/client/api/test_flow_runs.py](tests/client/api/test_flow_runs.py)
- [tests/client/schemas/test_filters.py](tests/client/schemas/test_filters.py)
- [tests/client/test_prefect_client.py](tests/client/test_prefect_client.py)
- [tests/server/api/test_csrf_token.py](tests/server/api/test_csrf_token.py)
- [tests/server/api/test_logs.py](tests/server/api/test_logs.py)
- [tests/server/database/test_configurations.py](tests/server/database/test_configurations.py)
- [tests/server/database/test_dependencies.py](tests/server/database/test_dependencies.py)
- [tests/server/database/test_migrations.py](tests/server/database/test_migrations.py)
- [tests/server/logs/test_messaging.py](tests/server/logs/test_messaging.py)
- [tests/server/models/test_block_documents.py](tests/server/models/test_block_documents.py)
- [tests/server/models/test_block_registration.py](tests/server/models/test_block_registration.py)
- [tests/server/models/test_block_schemas.py](tests/server/models/test_block_schemas.py)
- [tests/server/models/test_block_types.py](tests/server/models/test_block_types.py)
- [tests/server/models/test_concurrency_limits_v2.py](tests/server/models/test_concurrency_limits_v2.py)
- [tests/server/models/test_csrf_token.py](tests/server/models/test_csrf_token.py)
- [tests/server/models/test_deployments.py](tests/server/models/test_deployments.py)
- [tests/server/models/test_flow_run_states.py](tests/server/models/test_flow_run_states.py)
- [tests/server/models/test_flow_runs.py](tests/server/models/test_flow_runs.py)
- [tests/server/models/test_logs.py](tests/server/models/test_logs.py)
- [tests/server/models/test_orm.py](tests/server/models/test_orm.py)
- [tests/server/models/test_storage_defaults.py](tests/server/models/test_storage_defaults.py)
- [tests/server/models/test_task_run_states.py](tests/server/models/test_task_run_states.py)
- [tests/server/orchestration/api/test_block_documents.py](tests/server/orchestration/api/test_block_documents.py)
- [tests/server/orchestration/api/test_deployments.py](tests/server/orchestration/api/test_deployments.py)
- [tests/server/orchestration/api/test_flow_run_graph_v2.py](tests/server/orchestration/api/test_flow_run_graph_v2.py)
- [tests/server/orchestration/api/test_flow_runs.py](tests/server/orchestration/api/test_flow_runs.py)
- [tests/server/orchestration/api/test_flows.py](tests/server/orchestration/api/test_flows.py)
- [tests/server/orchestration/api/test_task_runs.py](tests/server/orchestration/api/test_task_runs.py)
- [tests/server/orchestration/api/ui/test_flow_runs.py](tests/server/orchestration/api/ui/test_flow_runs.py)
- [tests/server/orchestration/test_core_policy.py](tests/server/orchestration/test_core_policy.py)
- [tests/server/orchestration/test_policies.py](tests/server/orchestration/test_policies.py)
- [tests/server/orchestration/test_rules.py](tests/server/orchestration/test_rules.py)
- [tests/server/schemas/test_filters.py](tests/server/schemas/test_filters.py)

</details>



## Purpose and Scope

This document describes the database persistence layer and orchestration policy system that enforces business rules during workflow execution. It covers the SQLAlchemy ORM models, the state transition engine, orchestration policies (core and global), and concurrency management systems.

- **SQLAlchemy ORM Models**: Database table definitions and relationships in [src/prefect/server/database/orm_models.py]().
- **Orchestration Policies**: Rule-based validation system for state transitions defined in [src/prefect/server/orchestration/core_policy.py]().
- **State Transition Rules**: Logic for retries, caching, and terminal states in [src/prefect/server/orchestration/rules.py]().
- **Concurrency Management**: Slot-based execution control (v1) and the newer lease-based Global Concurrency (v2).
- **Database Interface**: The abstraction layer for interacting with different database backends (SQLite/PostgreSQL) via `PrefectDBInterface` [src/prefect/server/database/interface.py]().

---

## Database Architecture and ORM Layer

The Prefect server uses **SQLAlchemy 2.0** with `asyncio` support as its ORM layer. It supports **PostgreSQL** (via `asyncpg`) and **SQLite** (via `aiosqlite`).

### Core ORM Models
All models inherit from a common `Base` class which provides standard fields like `id` (UUID), `created`, and `updated` timestamps [src/prefect/server/database/orm_models.py:57-136]().

| Code Entity (Class) | Table Name | Purpose |
|:---|:---|:---|
| `Flow` | `flow` | Metadata for a flow definition [src/prefect/server/database/orm_models.py:138-159](). |
| `FlowRun` | `flow_run` | Record of a specific flow execution [src/prefect/server/database/orm_models.py:245-319](). |
| `TaskRun` | `task_run` | Record of a specific task execution [src/prefect/server/database/orm_models.py:328-409](). |
| `FlowRunState` | `flow_run_state` | Historical record of flow run state changes [src/prefect/server/database/orm_models.py:161-203](). |
| `TaskRunState` | `task_run_state` | Historical record of task run state changes [src/prefect/server/database/orm_models.py:206-242](). |
| `Deployment` | `deployment` | Configuration for running a flow on a schedule [src/prefect/server/database/orm_models.py:432-531](). |
| `ConcurrencyLimitV2` | `concurrency_limit_v2` | Global concurrency limit configuration [src/prefect/server/database/orm_models.py:1256-1268](). |

### Entity Relationship Mapping

```mermaid
erDiagram
    "orm_models.Flow" ||--o{ "orm_models.FlowRun" : "executes"
    "orm_models.Flow" ||--o{ "orm_models.Deployment" : "configures"
    "orm_models.FlowRun" ||--o{ "orm_models.TaskRun" : "contains"
    "orm_models.FlowRun" ||--o{ "orm_models.FlowRunState" : "transitions"
    "orm_models.TaskRun" ||--o{ "orm_models.TaskRunState" : "transitions"
    "orm_models.Deployment" ||--o{ "orm_models.FlowRun" : "schedules"
    "orm_models.FlowRunState" }|--o| "orm_models.Artifact" : "links_result"
```
**Sources**: [src/prefect/server/database/orm_models.py:145-150](), [src/prefect/server/database/orm_models.py:270-280]().

---

## Orchestration Policy System

The orchestration system intercepts every state transition request. It uses **Policies** (collections of rules) to decide if a transition should be accepted, rejected, or modified.

### Orchestration Context and Rules
An `OrchestrationContext` is initialized for every transition, containing the current run record, the `initial_state`, and the `proposed_state` [src/prefect/server/orchestration/rules.py:210-244]().

- **BaseOrchestrationRule**: Logic that runs before a transition is committed. It can return `ACCEPT`, `REJECT`, `WAIT`, or `ABORT` [src/prefect/server/orchestration/rules.py:353-392]().
- **BaseUniversalTransform**: Logic that runs after a transition is accepted to perform side effects (e.g., updating timestamps) [src/prefect/server/orchestration/rules.py:465-481]().

### Core Flow Policy
The `CoreFlowPolicy` defines the priority-ordered rules for flow runs [src/prefect/server/orchestration/core_policy.py:111-151]().

1. `PreserveDeploymentConcurrencyLeaseId`: Ensures the deployment concurrency lease ID is maintained across state transitions [src/prefect/server/orchestration/core_policy.py:133-133]().
2. `PreventDuplicateTransitions`: Ensures idempotency [src/prefect/server/orchestration/core_policy.py:134-134]().
3. `HandleFlowTerminalStateTransitions`: Manages actions when a flow run reaches a terminal state [src/prefect/server/orchestration/core_policy.py:135-135]().
4. `EnforceCancellingToCancelledTransition`: Ensures proper transition from `CANCELLING` to `CANCELLED` [src/prefect/server/orchestration/core_policy.py:136-136]().
5. `BypassCancellingFlowRunsWithNoInfra`: Allows `CANCELLING` flow runs without infrastructure to transition directly to `CANCELLED` [src/prefect/server/orchestration/core_policy.py:137-137]().
6. `PreventPendingTransitions`: Prevents invalid transitions to `PENDING` [src/prefect/server/orchestration/core_policy.py:138-138]().
7. `ValidateDeploymentConcurrencyAtRunning`: Checks v1 concurrency limits [src/prefect/server/orchestration/core_policy.py:139-139]().
8. `SecureFlowConcurrencySlots`: Acquires v2 global concurrency slots for flow runs [src/prefect/server/orchestration/core_policy.py:140-140]().
9. `RemoveDeploymentConcurrencyLeaseForOldClientVersions`: Handles lease removal for older client versions [src/prefect/server/orchestration/core_policy.py:141-141]().
10. `EnsureOnlyScheduledFlowsMarkedLate`: Ensures only `SCHEDULED` flow runs are marked as late [src/prefect/server/orchestration/core_policy.py:142-142]().
11. `HandlePausingFlows`: Manages pausing flow runs [src/prefect/server/orchestration/core_policy.py:143-143]().
12. `HandleResumingPausedFlows`: Manages resuming paused flow runs [src/prefect/server/orchestration/core_policy.py:144-144]().
13. `CopyScheduledTime`: Copies the scheduled time to the state details [src/prefect/server/orchestration/core_policy.py:145-145]().
14. `WaitForScheduledTime`: Delays transitions until the scheduled time [src/prefect/server/orchestration/core_policy.py:146-146]().
15. `RetryFailedFlows`: Handles flow-level retries [src/prefect/server/orchestration/core_policy.py:147-147]().
16. `InstrumentFlowRunStateTransitions`: Instruments state transitions for monitoring [src/prefect/server/orchestration/core_policy.py:148-148]().
17. `ReleaseFlowConcurrencySlots`: Frees slots on terminal states [src/prefect/server/orchestration/core_policy.py:149-149]().

### Core Task Policy
The `CoreTaskPolicy` manages task execution lifecycle [src/prefect/server/orchestration/core_policy.py:154-189]().

1. `CacheRetrieval`: Checks for existing results based on `cache_key` [src/prefect/server/orchestration/core_policy.py:176-176]().
2. `HandleTaskTerminalStateTransitions`: Manages actions when a task run reaches a terminal state [src/prefect/server/orchestration/core_policy.py:177-177]().
3. `PreventRunningTasksFromStoppedFlows`: Prevents tasks from running if their parent flow is stopped [src/prefect/server/orchestration/core_policy.py:178-178]().
4. `SecureTaskConcurrencySlots`: Acquires global concurrency slots [src/prefect/server/orchestration/core_policy.py:179-179]().
5. `CopyScheduledTime`: Copies the scheduled time to the state details [src/prefect/server/orchestration/core_policy.py:180-180]().
6. `WaitForScheduledTime`: Delays transitions until the scheduled time [src/prefect/server/orchestration/core_policy.py:181-181]().
7. `RetryFailedTasks`: Handles task-level retries [src/prefect/server/orchestration/core_policy.py:182-182]().
8. `RenameReruns`: Renames task runs on rerun [src/prefect/server/orchestration/core_policy.py:183-183]().
9. `UpdateFlowRunTrackerOnTasks`: Updates the flow run tracker for tasks [src/prefect/server/orchestration/core_policy.py:184-184]().
10. `CacheInsertion`: Saves results to the cache upon success [src/prefect/server/orchestration/core_policy.py:185-185]().
11. `ReleaseTaskConcurrencySlots`: Releases concurrency slots for tasks [src/prefect/server/orchestration/core_policy.py:186-186]().

---

## Concurrency Management

Prefect employs two distinct concurrency systems to prevent resource exhaustion.

### Concurrency V1 (Deployment-level)
This system uses simple integer limits on deployments. The `ValidateDeploymentConcurrencyAtRunning` rule checks limits before allowing a flow run to enter a `RUNNING` state [src/prefect/server/orchestration/core_policy.py:139-139]().

### Concurrency V2 (Global/Lease-based)
Concurrency V2 is a more flexible, lease-based system managed by `ConcurrencyLimitV2` [src/prefect/server/database/orm_models.py:1256-1268]().

- **Lease Storage**: Managed via `get_concurrency_lease_storage()`, supporting various backends for tracking active leases [src/prefect/server/concurrency/lease_storage.py:10-10]().
- **Orchestration Integration**: Rules like `SecureTaskConcurrencySlots` and `SecureFlowConcurrencySlots` interact with the lease storage to acquire slots during transitions [src/prefect/server/orchestration/core_policy.py:140-140](), [src/prefect/server/orchestration/core_policy.py:179-179]().
- **ConcurrencyLimitConfig**: Defines the configuration for a concurrency limit, including the `limit`, `collision_strategy`, and `grace_period_seconds` [src/prefect/client/schemas/objects.py:167-180]().
- **ConcurrencyLimitStrategy**: An enumeration defining how to handle collisions when a concurrency limit is reached, either `ENQUEUE` or `CANCEL_NEW` [src/prefect/client/schemas/objects.py:146-151]().

### Concurrency Management Flow

```mermaid
graph TD
    A[Flow Run / Task Run State Transition Request] --> B{Orchestration Policy};
    B -- "CoreFlowPolicy / CoreTaskPolicy" --> C{Concurrency Rules};
    C -- "SecureFlowConcurrencySlots / SecureTaskConcurrencySlots" --> D[Acquire Concurrency Lease];
    D -- "Lease Acquired" --> E[Allow State Transition to RUNNING];
    D -- "Lease Not Acquired (Limit Reached)" --> F{Collision Strategy};
    F -- "ENQUEUE" --> G[Transition to PENDING (Awaiting Concurrency Slot)];
    F -- "CANCEL_NEW" --> H[Transition to CANCELLED];
    E --> I[Run Completes / Fails / Cancels];
    I --> J[Release Concurrency Lease];
    J -- "ReleaseFlowConcurrencySlots / ReleaseTaskConcurrencySlots" --> K[Decrement Active Slots];

    subgraph Concurrency V2 Components
        D -- "get_concurrency_lease_storage()" --> L[Concurrency Lease Storage];
        L -- "read_lease() / revoke_lease()" --> M[ConcurrencyLimitV2 ORM];
        M -- "bulk_decrement_active_slots()" --> N[concurrency_limits_v2 model];
    end
```
**Sources**: [src/prefect/server/orchestration/core_policy.py:140-140](), [src/prefect/server/orchestration/core_policy.py:179-179](), [src/prefect/server/concurrency/lease_storage.py:10-10](), [src/prefect/server/orchestration/core_policy.py:78-109](), [src/prefect/server/models/concurrency_limits_v2.py:10-10]().

---

## Task Caching Logic

Caching is enforced via the `CacheRetrieval` and `CacheInsertion` rules in `CoreTaskPolicy`.

1. **Retrieval**: When a task proposes a `RUNNING` state, `CacheRetrieval` checks the database for a completed `TaskRun` with a matching `cache_key` that has not yet reached its `cache_expiration` [src/prefect/client/schemas/objects.py:196-197](), [src/prefect/server/orchestration/core_policy.py:176-176]().
2. **Action**: If a valid cache entry is found, the orchestration engine rejects the `RUNNING` state and instead proposes the cached `COMPLETED` state.
3. **Insertion**: Upon successful completion, the `CacheInsertion` rule ensures the `cache_key` and `cache_expiration` are persisted to the state details for future runs [src/prefect/server/orchestration/core_policy.py:185-185]().

---

## Data Flow: State Transition Orchestration

This diagram associates natural language concepts with specific code entities involved in a state transition.

```mermaid
sequenceDiagram
    participant API as "server.api.flow_runs.create_flow_run"
    participant Model as "server.models.flow_runs.create_flow_run"
    participant Policy as "server.orchestration.core_policy.CoreFlowPolicy"
    participant Rule as "server.orchestration.rules.BaseOrchestrationRule"
    participant DB as "server.database.orm_models.FlowRunState"

    Note over API: "API endpoint receives state transition request"
    API->>Model: "create_flow_run(flow_run_object, orchestration_parameters)"
    Model->>Policy: "orchestrate_flow_run_state_transition(flow_run, initial_state, proposed_state)"
    loop "For each Rule in Policy.priority()"
        Policy->>Rule: "before_transition(initial_state, proposed_state, context)"
        alt "Rule returns ACCEPT"
            Rule-->>Policy: "OrchestrationResult(status=ACCEPT)"
        else "Rule returns REJECT/WAIT/ABORT"
            Rule-->>Policy: "OrchestrationResult(status=REJECT/WAIT/ABORT)"
            Policy-->>Model: "OrchestrationResult"
            break
        end
    end
    Policy->>Model: "OrchestrationResult(status=ACCEPT)"
    Model->>DB: "INSERT FlowRunState"
    DB-->>Model: "State record created"
    Model-->>API: "FlowRunResponse (with new state)"
```
**Sources**: [src/prefect/server/orchestration/core_policy.py:111-151](), [src/prefect/server/orchestration/rules.py:353-392](), [src/prefect/server/database/orm_models.py:161-170](), [src/prefect/server/api/flow_runs.py:105-173](), [src/prefect/server/models/flow_runs.py:1050-1050]().

---

## Query Components Layer

To handle differences between database dialects (SQLite vs PostgreSQL), Prefect uses a `QueryComponents` abstraction.

- **BaseQueryComponents**: Defines the interface for dialect-specific SQL generation [src/prefect/server/database/query_components.py:10-10]().
- **PostgresQueryComponents**: Implements optimized queries for PostgreSQL, such as using `JSONB` for labels and specific operators [src/prefect/server/database/orm_models.py:54-54](), [src/prefect/server/models/deployments.py:17-17]().
- **SqliteQueryComponents**: Implements fallback logic for SQLite which lacks certain advanced JSON features or window functions.

**Sources**: [src/prefect/server/database/orm_models.py:54-54](), [src/prefect/server/database/query_components.py:10-10](), [src/prefect/server/models/deployments.py:17-17](), [src/prefect/server/database/configurations.py:10-10]().

---

# Page: Background Services

# Background Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/prefect/_internal/concurrency/api.py](src/prefect/_internal/concurrency/api.py)
- [src/prefect/_internal/concurrency/calls.py](src/prefect/_internal/concurrency/calls.py)
- [src/prefect/_internal/concurrency/cancellation.py](src/prefect/_internal/concurrency/cancellation.py)
- [src/prefect/_internal/concurrency/services.py](src/prefect/_internal/concurrency/services.py)
- [src/prefect/_internal/concurrency/threads.py](src/prefect/_internal/concurrency/threads.py)
- [src/prefect/_internal/concurrency/waiters.py](src/prefect/_internal/concurrency/waiters.py)
- [src/prefect/cli/_cloud_utils.py](src/prefect/cli/_cloud_utils.py)
- [src/prefect/cli/_server_utils.py](src/prefect/cli/_server_utils.py)
- [src/prefect/cli/server.py](src/prefect/cli/server.py)
- [src/prefect/events/related.py](src/prefect/events/related.py)
- [src/prefect/events/schemas/events.py](src/prefect/events/schemas/events.py)
- [src/prefect/events/utilities.py](src/prefect/events/utilities.py)
- [src/prefect/events/worker.py](src/prefect/events/worker.py)
- [src/prefect/locking/_filelock.py](src/prefect/locking/_filelock.py)
- [src/prefect/server/api/background_workers.py](src/prefect/server/api/background_workers.py)
- [src/prefect/server/database/_migrations/versions/postgresql/2026_02_19_200000_add_scheduler_schedule_id_index.py](src/prefect/server/database/_migrations/versions/postgresql/2026_02_19_200000_add_scheduler_schedule_id_index.py)
- [src/prefect/server/database/_migrations/versions/sqlite/2026_02_19_200000_add_scheduler_schedule_id_index.py](src/prefect/server/database/_migrations/versions/sqlite/2026_02_19_200000_add_scheduler_schedule_id_index.py)
- [src/prefect/server/events/ordering/__init__.py](src/prefect/server/events/ordering/__init__.py)
- [src/prefect/server/events/ordering/db.py](src/prefect/server/events/ordering/db.py)
- [src/prefect/server/events/ordering/memory.py](src/prefect/server/events/ordering/memory.py)
- [src/prefect/server/events/services/actions.py](src/prefect/server/events/services/actions.py)
- [src/prefect/server/events/services/event_logger.py](src/prefect/server/events/services/event_logger.py)
- [src/prefect/server/events/services/event_persister.py](src/prefect/server/events/services/event_persister.py)
- [src/prefect/server/events/services/triggers.py](src/prefect/server/events/services/triggers.py)
- [src/prefect/server/models/events.py](src/prefect/server/models/events.py)
- [src/prefect/server/services/base.py](src/prefect/server/services/base.py)
- [src/prefect/server/services/cancellation_cleanup.py](src/prefect/server/services/cancellation_cleanup.py)
- [src/prefect/server/services/db_vacuum.py](src/prefect/server/services/db_vacuum.py)
- [src/prefect/server/services/foreman.py](src/prefect/server/services/foreman.py)
- [src/prefect/server/services/late_runs.py](src/prefect/server/services/late_runs.py)
- [src/prefect/server/services/pause_expirations.py](src/prefect/server/services/pause_expirations.py)
- [src/prefect/server/services/perpetual_services.py](src/prefect/server/services/perpetual_services.py)
- [src/prefect/server/services/scheduler.py](src/prefect/server/services/scheduler.py)
- [src/prefect/server/services/task_run_recorder.py](src/prefect/server/services/task_run_recorder.py)
- [src/prefect/server/services/telemetry.py](src/prefect/server/services/telemetry.py)
- [src/prefect/settings/models/api.py](src/prefect/settings/models/api.py)
- [src/prefect/settings/models/events.py](src/prefect/settings/models/events.py)
- [src/prefect/settings/models/server/api.py](src/prefect/settings/models/server/api.py)
- [src/prefect/settings/models/server/events.py](src/prefect/settings/models/server/events.py)
- [src/prefect/utilities/timeout.py](src/prefect/utilities/timeout.py)
- [tests/_internal/concurrency/test_api.py](tests/_internal/concurrency/test_api.py)
- [tests/_internal/concurrency/test_calls.py](tests/_internal/concurrency/test_calls.py)
- [tests/_internal/concurrency/test_services.py](tests/_internal/concurrency/test_services.py)
- [tests/_internal/concurrency/test_threads.py](tests/_internal/concurrency/test_threads.py)
- [tests/_internal/concurrency/test_waiters.py](tests/_internal/concurrency/test_waiters.py)
- [tests/cli/test_server_services.py](tests/cli/test_server_services.py)
- [tests/cli/test_start_server.py](tests/cli/test_start_server.py)
- [tests/events/client/conftest.py](tests/events/client/conftest.py)
- [tests/events/client/instrumentation/test_block_events_instrumentation.py](tests/events/client/instrumentation/test_block_events_instrumentation.py)
- [tests/events/client/instrumentation/test_events_workers_instrumentation.py](tests/events/client/instrumentation/test_events_workers_instrumentation.py)
- [tests/events/client/test_bounded_queue.py](tests/events/client/test_bounded_queue.py)
- [tests/events/client/test_events_emit_event.py](tests/events/client/test_events_emit_event.py)
- [tests/events/client/test_events_related_from_context.py](tests/events/client/test_events_related_from_context.py)
- [tests/events/client/test_events_worker.py](tests/events/client/test_events_worker.py)
- [tests/events/client/test_resource_schema.py](tests/events/client/test_resource_schema.py)
- [tests/events/jinja_filters/test_flow_run_id.py](tests/events/jinja_filters/test_flow_run_id.py)
- [tests/events/jinja_filters/test_ui_url.py](tests/events/jinja_filters/test_ui_url.py)
- [tests/events/server/schemas/test_automations.py](tests/events/server/schemas/test_automations.py)
- [tests/events/server/storage/test_event_persister.py](tests/events/server/storage/test_event_persister.py)
- [tests/events/server/test_db_ordering.py](tests/events/server/test_db_ordering.py)
- [tests/events/server/test_events_schema.py](tests/events/server/test_events_schema.py)
- [tests/events/server/test_in_memory_ordering.py](tests/events/server/test_in_memory_ordering.py)
- [tests/events/server/test_resource_schema.py](tests/events/server/test_resource_schema.py)
- [tests/locking/test_filelock.py](tests/locking/test_filelock.py)
- [tests/public/flows/test_flow_crashes.py](tests/public/flows/test_flow_crashes.py)
- [tests/server/orchestration/test_flow_run_instrumentation_policies.py](tests/server/orchestration/test_flow_run_instrumentation_policies.py)
- [tests/server/schemas/test_actions.py](tests/server/schemas/test_actions.py)
- [tests/server/schemas/test_core.py](tests/server/schemas/test_core.py)
- [tests/server/services/test_cancellation_cleanup.py](tests/server/services/test_cancellation_cleanup.py)
- [tests/server/services/test_db_vacuum.py](tests/server/services/test_db_vacuum.py)
- [tests/server/services/test_foreman.py](tests/server/services/test_foreman.py)
- [tests/server/services/test_late_runs.py](tests/server/services/test_late_runs.py)
- [tests/server/services/test_perpetual_services.py](tests/server/services/test_perpetual_services.py)
- [tests/server/services/test_repossessor.py](tests/server/services/test_repossessor.py)
- [tests/server/services/test_scheduler.py](tests/server/services/test_scheduler.py)
- [tests/server/services/test_service_subsets.py](tests/server/services/test_service_subsets.py)
- [tests/server/services/test_task_run_recorder.py](tests/server/services/test_task_run_recorder.py)
- [tests/server/services/test_telemetry.py](tests/server/services/test_telemetry.py)
- [tests/utilities/test_timeout.py](tests/utilities/test_timeout.py)

</details>



The Prefect server relies on a suite of background services to maintain the state of the system, manage orchestration lifecycles, and handle high-throughput data persistence. These services operate independently of the main FastAPI request-response cycle, typically running as perpetual loops or message consumers.

## Perpetual Service Pattern

Most background services follow a common lifecycle managed by the `Service` base class [src/prefect/server/services/base.py:49-126](). Services are categorized by where they are allowed to run:
- `RunInEphemeralServers`: Services that should run even in a local, ephemeral environment [src/prefect/server/services/base.py:128-134]().
- `RunInWebservers`: Services specifically for full API server deployments [src/prefect/server/services/base.py:136-142]().

The `perpetual_service` decorator is used to define services that run on a fixed schedule, often using a "find and flood" pattern where a monitor identifies work and dispatches it to a task queue via the `docket` library [src/prefect/server/services/perpetual_services.py:1-40]().

### Service Discovery and Configuration
The server determines which services to start based on the `prefect.settings` configuration [src/prefect/settings/models/server/services.py:11-16]().
- **Service Subsets**: The server can run subsets of services (e.g., `TaskRunRecorder`, `EventPersister`) depending on whether it is in ephemeral or webserver mode [src/prefect/server/services/base.py:83-112]().
- **Settings**: Each service typically has a corresponding settings model in `ServerServices...Settings` to control its `enabled` status and loop intervals [src/prefect/settings/models/server/services.py:18-46]().

**Sources:**
- `Service` definition: [src/prefect/server/services/base.py:49-142]()
- Perpetual service registry: [src/prefect/server/services/perpetual_services.py:1-40]()
- Settings models: [src/prefect/settings/models/server/services.py:11-46]()

## Orchestration Services

### Scheduler
The `Scheduler` service is responsible for creating new flow runs based on deployment schedules. It queries the database for deployments that need runs and inserts `Scheduled` state runs into the `flow_run` table [src/prefect/server/services/scheduler.py:1-50]().

The service uses two main query patterns:
1. `_get_select_deployments_to_schedule_query`: Finds deployments where active schedules have fewer than `min_runs` or whose max scheduled time is too close [src/prefect/server/services/scheduler.py:35-127]().
2. `_get_select_recent_deployments_to_schedule_query`: Specifically targets deployments updated within the last loop interval to ensure immediate scheduling [src/prefect/server/services/scheduler.py:130-167]().

### LateRuns
The `LateRuns` service monitors flow runs that have stayed in a `Scheduled` state past their expected start time. If a run is overdue beyond a configurable threshold, the service transitions it to a `Late` state [src/prefect/server/services/late_runs.py:1-40]().

### CancellationCleanup
This service ensures that when a parent flow run is cancelled, all associated child task runs and subflow runs are also moved to a terminal `Cancelled` state [src/prefect/server/services/cancellation_cleanup.py:1-11]().

**Data Flow: Cancellation Cleanup**
1. `monitor_cancelled_flow_runs` identifies flow runs in a `CANCELLED` state [src/prefect/server/services/cancellation_cleanup.py:104-140]().
2. It adds a task to the `Docket` to `cancel_child_task_runs` [src/prefect/server/services/cancellation_cleanup.py:101-129]().
3. The service also monitors for subflow runs that need to be transitioned via `monitor_subflow_runs` [src/prefect/server/services/cancellation_cleanup.py:132-193]().
4. It manages a `WorkerCleanupQueue` to communicate teardown requirements to workers [src/prefect/server/services/cancellation_cleanup.py:42-50]().

### Foreman
The `Foreman` service acts as a supervisor for work pools and work queues. It handles the "repossessing" of flow runs from workers that have stopped heartbeating, ensuring that runs are not left in an orphaned `Running` state [src/prefect/server/services/foreman.py:1-60]().

**Sources:**
- Scheduler implementation: [src/prefect/server/services/scheduler.py:1-167]()
- Cancellation logic: [src/prefect/server/services/cancellation_cleanup.py:1-202]()
- Service markers: [src/prefect/server/services/base.py:128-142]()

## Data and Event Services

### EventPersister
The `EventPersister` is a high-throughput consumer that moves events from the message bus (e.g., Redis or In-Memory) to the permanent database storage [src/prefect/server/events/services/event_persister.py:36-53]().

**Implementation Details:**
- **Consumer**: It uses `create_consumer` to subscribe to the "events" topic [src/prefect/server/events/services/event_persister.py:61-66]().
- **Batching**: Events are buffered in an `asyncio.Queue` and written to the database in batches defined by `batch_size` or when the `flush_interval` is reached [src/prefect/server/events/services/event_persister.py:100-125]().
- **Persistence**: `write_events` is called to perform the bulk insert into the database [src/prefect/server/events/services/event_persister.py:151]().

### Task Run Recorder
The `TaskRunRecorder` service observes events on the message bus and updates the `task_run` and `task_run_state` tables. This allows the server to track task execution without requiring every state change to be a synchronous API call [src/prefect/server/services/task_run_recorder.py:227-245]().

**Task Run Persistence Flow**
```mermaid
graph TD
    A["Event Bus (Redis/Memory)"] -- "Message" --> B["TaskRunRecorder.consumer"]
    B -- "ReceivedEvent" --> C["task_run_from_event()"]
    C -- "TaskRun Schema" --> D["record_bulk_task_run_events()"]
    D -- "SQLAlchemy" --> E[("Prefect DB (TaskRun Table)")]
    D -- "SQLAlchemy" --> F[("Prefect DB (TaskRunState Table)")]
```
*Sources: [src/prefect/server/services/task_run_recorder.py:76-101](), [src/prefect/server/services/task_run_recorder.py:179-225]()*

### DbVacuum
The `DbVacuum` service performs periodic maintenance by deleting old data. It is configurable to clean up different types of records [src/prefect/server/services/db_vacuum.py:1-30]():
- **Flow Runs**: Deletes flow runs older than the `retention_period` [src/prefect/settings/models/server/services.py:126-130]().
- **Events**: Cleans up events from the `events` table based on global or per-event-type retention overrides [src/prefect/settings/models/server/services.py:138-144]().
- **Artifacts and Logs**: Vacuums orphaned logs and stale artifact collections [src/prefect/server/api/background_workers.py:50-55]().

**Sources:**
- `EventPersister`: [src/prefect/server/events/services/event_persister.py:36-151]()
- `TaskRunRecorder`: [src/prefect/server/services/task_run_recorder.py:1-245]()
- `DbVacuum` tasks: [src/prefect/server/api/background_workers.py:19-56]()

## Messaging and Database Connectivity

### PostgreSQL Listener
For real-time updates, Prefect uses a `PostgresListener` to handle `LISTEN/NOTIFY` commands. This allows services to react to database changes without constant polling [src/prefect/server/utilities/postgres_listener.py:1-20]().
- **Connection**: `get_pg_notify_connection` establishes a raw `asyncpg` connection outside the standard SQLAlchemy pool to avoid blocking [src/prefect/server/utilities/postgres_listener.py:83-177]().
- **Normalization**: DSNs are normalized to be compatible with `asyncpg` [src/prefect/server/utilities/postgres_listener.py:21-80]().

### Entity Association: Background Infrastructure
```mermaid
graph TD
    subgraph "Prefect Server"
        A[("FastAPI App")] --> B(BackgroundWorkers)
        B --> C(Scheduler)
        B --> D(LateRuns)
        B --> E(CancellationCleanup)
        B --> F(Foreman)
        B --> G(PauseExpirations)
        B --> H(Telemetry)
        B --> I(DbVacuum)
        B --> J(EventPersister)
        B --> K(TaskRunRecorder)
    end

    subgraph "Concurrency Internals"
        L[(_QueueServiceBase)] --> M(WorkerThread)
        L --> N(EventLoopThread)
        O[(_active_services)] -- "Tracks instances" --> L
        P[(_reset_services_after_fork)] -- "Called on fork" --> O
    end

    subgraph "Event System"
        Q[("EventsWorker")] -- "Emits events" --> R(EventsClient)
        R -- "Sends to" --> S(MessageBroker)
        S -- "Consumed by" --> J
        S -- "Consumed by" --> K
    end

    subgraph "Database"
        T[("Prefect DB")]
        J --> T
        K --> T
        C --> T
        D --> T
        E --> T
        F --> T
        G --> T
        I --> T
    end

    subgraph "CLI"
        U[("prefect server start")] --> B
        U --> V[("prefect server services")]
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#ccf,stroke:#333,stroke-width:1px
    style D fill:#ccf,stroke:#333,stroke-width:1px
    style E fill:#ccf,stroke:#333,stroke-width:1px
    style F fill:#ccf,stroke:#333,stroke-width:1px
    style G fill:#ccf,stroke:#333,stroke-width:1px
    style H fill:#ccf,stroke:#333,stroke-width:1px
    style I fill:#ccf,stroke:#333,stroke-width:1px
    style J fill:#ccf,stroke:#333,stroke-width:1px
    style K fill:#ccf,stroke:#333,stroke-width:1px
    style L fill:#fcf,stroke:#333,stroke-width:1px
    style M fill:#fcf,stroke:#333,stroke-width:1px
    style N fill:#fcf,stroke:#333,stroke-width:1px
    style O fill:#fcf,stroke:#333,stroke-width:1px
    style P fill:#fcf,stroke:#333,stroke-width:1px
    style Q fill:#ccf,stroke:#333,stroke-width:1px
    style R fill:#ccf,stroke:#333,stroke-width:1px
    style S fill:#ccf,stroke:#333,stroke-width:1px
    style T fill:#ccf,stroke:#333,stroke-width:1px
    style U fill:#f9f,stroke:#333,stroke-width:2px
    style V fill:#f9f,stroke:#333,stroke-width:2px
```
*Sources: [src/prefect/cli/server.py:45-117](), [src/prefect/server/api/background_workers.py:1-88](), [src/prefect/_internal/concurrency/services.py:57-99](), [src/prefect/_internal/concurrency/threads.py:28-60](), [src/prefect/events/worker.py:64-80](), [src/prefect/server/events/services/event_persister.py:36-53](), [src/prefect/server/services/task_run_recorder.py:227-245]()*

| System Name | Code Entity | File |
| :--- | :--- | :--- |
| Background Task Registry | `task_functions` | [src/prefect/server/api/background_workers.py:37]() |
| Background Worker | `background_worker` | [src/prefect/server/api/background_workers.py:60]() |
| Database Listener | `pg_listen` | [src/prefect/server/utilities/postgres_listener.py:180]() |
| Event Extraction | `db_recordable_task_run_from_event` | [src/prefect/server/services/task_run_recorder.py:134]() |
| Queue Service Base | `_QueueServiceBase` | [src/prefect/_internal/concurrency/services.py:57]() |
| Worker Thread | `WorkerThread` | [src/prefect/_internal/concurrency/threads.py:63]() |
| Event Loop Thread | `EventLoopThread` | [src/prefect/_internal/concurrency/threads.py:171]() |
| Events Worker | `EventsWorker` | [src/prefect/events/worker.py:64]() |
| Server Start CLI | `server_app.command(start)` | [src/prefect/cli/server.py:45]() |
| Services CLI | `server_app.command(services_app)` | [src/prefect/cli/server.py:42]() |

## Other Services

- **Telemetry**: Periodically reports anonymous usage metrics to Prefect via `send_telemetry_heartbeat` [src/prefect/server/services/telemetry.py:1-20]().
- **PauseExpirations**: Automatically resumes or fails flow runs that have been paused longer than their timeout period using `fail_expired_pause` [src/prefect/server/services/pause_expirations.py:1-35]().
- **Repossessor**: Revokes expired leases on concurrency slots via `revoke_expired_lease` [src/prefect/server/api/background_workers.py:32-49]().

**Sources:**
- Telemetry: [src/prefect/server/services/telemetry.py:1-20]()
- Pause Expirations: [src/prefect/server/services/pause_expirations.py:1-35]()
- Background Worker registry: [src/prefect/server/api/background_workers.py:1-88]()

---

# Page: Development Server Commands

# Development Server Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/integrations/prefect-aws/index.mdx](docs/integrations/prefect-aws/index.mdx)
- [docs/integrations/prefect-azure/index.mdx](docs/integrations/prefect-azure/index.mdx)
- [docs/integrations/prefect-bitbucket/index.mdx](docs/integrations/prefect-bitbucket/index.mdx)
- [docs/integrations/prefect-dask/index.mdx](docs/integrations/prefect-dask/index.mdx)
- [docs/integrations/prefect-dbt/index.mdx](docs/integrations/prefect-dbt/index.mdx)
- [docs/integrations/prefect-docker/index.mdx](docs/integrations/prefect-docker/index.mdx)
- [docs/integrations/prefect-email/index.mdx](docs/integrations/prefect-email/index.mdx)
- [docs/integrations/prefect-gcp/gcp-worker-guide.mdx](docs/integrations/prefect-gcp/gcp-worker-guide.mdx)
- [docs/integrations/prefect-gcp/index.mdx](docs/integrations/prefect-gcp/index.mdx)
- [docs/integrations/prefect-github/index.mdx](docs/integrations/prefect-github/index.mdx)
- [docs/integrations/prefect-gitlab/index.mdx](docs/integrations/prefect-gitlab/index.mdx)
- [docs/integrations/prefect-kubernetes/index.mdx](docs/integrations/prefect-kubernetes/index.mdx)
- [docs/integrations/prefect-ray/index.mdx](docs/integrations/prefect-ray/index.mdx)
- [docs/integrations/prefect-shell/index.mdx](docs/integrations/prefect-shell/index.mdx)
- [docs/integrations/prefect-slack/index.mdx](docs/integrations/prefect-slack/index.mdx)
- [docs/integrations/prefect-snowflake/index.mdx](docs/integrations/prefect-snowflake/index.mdx)
- [docs/integrations/prefect-sqlalchemy/index.mdx](docs/integrations/prefect-sqlalchemy/index.mdx)
- [docs/v3/advanced/index.mdx](docs/v3/advanced/index.mdx)
- [docs/v3/advanced/self-hosted.mdx](docs/v3/advanced/self-hosted.mdx)
- [docs/v3/advanced/server-helm.mdx](docs/v3/advanced/server-helm.mdx)
- [docs/v3/api-ref/python/prefect-events-schemas-labelling.mdx](docs/v3/api-ref/python/prefect-events-schemas-labelling.mdx)
- [docs/v3/api-ref/python/prefect-server-events-schemas-labelling.mdx](docs/v3/api-ref/python/prefect-server-events-schemas-labelling.mdx)
- [docs/v3/api-ref/python/prefect-settings-context.mdx](docs/v3/api-ref/python/prefect-settings-context.mdx)
- [docs/v3/api-ref/python/prefect-utilities-collections.mdx](docs/v3/api-ref/python/prefect-utilities-collections.mdx)
- [docs/v3/concepts/server.mdx](docs/v3/concepts/server.mdx)
- [docs/v3/how-to-guides/deployments/run-deployments.mdx](docs/v3/how-to-guides/deployments/run-deployments.mdx)
- [docs/v3/how-to-guides/self-hosted/server-cli.mdx](docs/v3/how-to-guides/self-hosted/server-cli.mdx)
- [docs/v3/how-to-guides/self-hosted/server-docker.mdx](docs/v3/how-to-guides/self-hosted/server-docker.mdx)
- [justfile](justfile)
- [scripts/generate_api_ref.py](scripts/generate_api_ref.py)
- [scripts/generate_settings_types.py](scripts/generate_settings_types.py)
- [scripts/run_precommit_generation_scripts.py](scripts/run_precommit_generation_scripts.py)
- [src/integrations/prefect-aws/README.md](src/integrations/prefect-aws/README.md)
- [src/integrations/prefect-azure/README.md](src/integrations/prefect-azure/README.md)
- [src/integrations/prefect-azure/prefect_azure/plugins.py](src/integrations/prefect-azure/prefect_azure/plugins.py)
- [src/integrations/prefect-azure/prefect_azure/settings.py](src/integrations/prefect-azure/prefect_azure/settings.py)
- [src/integrations/prefect-azure/tests/test_plugins.py](src/integrations/prefect-azure/tests/test_plugins.py)
- [src/prefect/agent.py](src/prefect/agent.py)
- [src/prefect/cli/concurrency_limit.py](src/prefect/cli/concurrency_limit.py)
- [src/prefect/cli/deployment.py](src/prefect/cli/deployment.py)
- [src/prefect/cli/dev.py](src/prefect/cli/dev.py)
- [src/prefect/cli/flow_run.py](src/prefect/cli/flow_run.py)
- [src/prefect/cli/task_run.py](src/prefect/cli/task_run.py)
- [src/prefect/events/schemas/labelling.py](src/prefect/events/schemas/labelling.py)
- [src/prefect/exceptions.py](src/prefect/exceptions.py)
- [src/prefect/infrastructure/__init__.py](src/prefect/infrastructure/__init__.py)
- [src/prefect/infrastructure/base.py](src/prefect/infrastructure/base.py)
- [src/prefect/server/events/schemas/labelling.py](src/prefect/server/events/schemas/labelling.py)
- [src/prefect/settings/context.py](src/prefect/settings/context.py)
- [src/prefect/workers/__init__.py](src/prefect/workers/__init__.py)
- [src/prefect/workers/block.py](src/prefect/workers/block.py)
- [src/prefect/workers/cloud.py](src/prefect/workers/cloud.py)
- [tests/cli/deployment/test_deployment_cli.py](tests/cli/deployment/test_deployment_cli.py)
- [tests/cli/test_dev.py](tests/cli/test_dev.py)
- [tests/cli/test_flow_run.py](tests/cli/test_flow_run.py)
- [tests/cli/test_task_run.py](tests/cli/test_task_run.py)

</details>



This document describes the `prefect dev` CLI commands used for local development of the Prefect codebase itself. These commands provide hot-reloading servers, build tools, and containerized development environments for contributors working on Prefect's source code.

**Scope**: This page covers internal development tooling. For deploying and running Prefect flows in production, see [Deployment CLI](#4.4). For general CLI usage, see [CLI Commands](#5.2). For the production FastAPI server, see [FastAPI Server](#6.1).

## Purpose and Prerequisites

The `prefect dev` command group provides utilities for Prefect contributors to run the API server, UI, and documentation generation with automatic reloading during development. These commands are designed for an editable installation and require the development environment setup.

**Editable Install Requirement**: All `prefect dev` commands verify that Prefect is installed in editable mode by checking that the module path is not in `site-packages` and that `pyproject.toml` exists at the development base path [src/prefect/cli/dev.py:44-57](). If not installed correctly, commands exit with an error message.

**Sources**: [src/prefect/cli/dev.py:1-57]()

## Command Overview

The `prefect dev` command group, defined via `cyclopts.App` [src/prefect/cli/dev.py:36-41](), includes the following subcommands:

| Command | Purpose | Dependencies |
|---------|---------|--------------|
| `prefect dev api` | Start hot-reloading FastAPI server | Python, uvicorn, watchfiles |
| `prefect dev ui` | Start hot-reloading UI development server | Node.js, npm |
| `prefect dev start` | Start both API and UI servers concurrently | Python, Node.js, npm |
| `prefect dev build-ui` | Build production UI bundle (v1 and optionally v2) | Node.js, npm |
| `prefect dev build-docs` | Generate OpenAPI schema documentation | Python |

**Sources**: [src/prefect/cli/dev.py:31-41](), [src/prefect/cli/dev.py:59-224]()

## Hot-Reloading Development Servers

### Development Server Architecture

The development server commands enable rapid iteration by automatically restarting services when source files change.

**Natural Language to Code Entity Space: Dev Server Flow**

```mermaid
graph TB
    DevCommand["prefect dev start [src/prefect/cli/dev.py:219]"]
    
    subgraph "API Server Process [src/prefect/cli/dev.py:178]"
        Watchfiles["watchfiles.awatch()<br/>Monitor src/prefect/"]
        UvicornServer["uvicorn --factory<br/>prefect.server.api.server:create_app"]
        SignalHandler["Signal Handler<br/>os.kill(server_pid, signal.SIGTERM)"]
    end
    
    subgraph "UI Server Process [src/prefect/cli/dev.py:162]"
        NpmServe["npm run serve<br/>Vite dev server"]
        ViteWatcher["Vite File Watcher<br/>Monitor ui/ directory"]
    end
    
    subgraph "Environment Variables"
        ServerEnv["PREFECT_API_SERVICES_RUN_IN_APP<br/>PREFECT_API_SERVICES_UI<br/>PREFECT_UI_API_URL"]
    end
    
    subgraph "Source Files"
        PythonSrc["src/prefect/**/*.py"]
        UIFiles["ui/**/*.(vue|ts|js)"]
    end
    
    DevCommand -->|"tg.start_soon(api)"| Watchfiles
    DevCommand -->|"tg.start_soon(ui)"| NpmServe
    
    ServerEnv -->|"configure"| UvicornServer
    Watchfiles -->|"monitors"| PythonSrc
    PythonSrc -->|"file change detected"| Watchfiles
    Watchfiles -->|"triggers"| SignalHandler
    SignalHandler -->|"SIGTERM"| UvicornServer
    SignalHandler -->|"restart"| UvicornServer
    
    ViteWatcher -->|"monitors"| UIFiles
    UIFiles -->|"file change detected"| ViteWatcher
    ViteWatcher -->|"hot module reload"| NpmServe
```

**Sources**: [src/prefect/cli/dev.py:162-176](), [src/prefect/cli/dev.py:178-217](), [src/prefect/cli/dev.py:219-251]()

### `prefect dev api`

Starts the FastAPI server with automatic reloading when Python source files change.

**Command Signature**:
```bash
prefect dev api [OPTIONS]
```

**Options**:
- `--host`: API host address (default: from `PREFECT_SERVER_API_HOST` setting) [src/prefect/cli/dev.py:182-185]()
- `--port`: API port number (default: from `PREFECT_SERVER_API_PORT` setting) [src/prefect/cli/dev.py:186-189]()
- `--log-level`: Logging level (default: "DEBUG") [src/prefect/cli/dev.py:190-193]()
- `--services/--no-services`: Enable/disable background services (default: True) [src/prefect/cli/dev.py:194-197]()

**Implementation Details**:

The command uses `watchfiles.awatch()` to monitor the `src/prefect/` module path for changes [src/prefect/cli/dev.py:243-246](). When a change is detected:

1. The current server process receives a `signal.SIGTERM` [src/prefect/cli/dev.py:248]()
2. A new server process starts via `tg.start_soon(start_command)` [src/prefect/cli/dev.py:249]()

The server runs through `uvicorn --factory` mode, invoking `prefect.server.api.server:create_app` [src/prefect/cli/dev.py:224]().

**Environment Configuration**:
```python
server_env["PREFECT_API_SERVICES_RUN_IN_APP"] = str(services)
server_env["PREFECT_API_SERVICES_UI"] = "False"
server_env["PREFECT_UI_API_URL"] = f"http://{resolved_host}:{resolved_port}/api"
```
[src/prefect/cli/dev.py:215-217]()

**Sources**: [src/prefect/cli/dev.py:178-217]()

### `prefect dev ui`

Starts the UI development server with hot module replacement (HMR).

**Command Signature**:
```bash
prefect dev ui
```

**Process Flow**:
1. Changes directory to `{development_base_path}/ui` [src/prefect/cli/dev.py:170]()
2. Runs `npm install` to ensure dependencies are current [src/prefect/cli/dev.py:172]()
3. Executes `npm run serve` which starts the development server [src/prefect/cli/dev.py:175]()

**Sources**: [src/prefect/cli/dev.py:162-176]()

### `prefect dev start`

Starts both API and UI servers concurrently using `anyio.create_task_group()`.

**Command Signature**:
```bash
prefect dev start [OPTIONS]
```

**Options**:
- `--no-api`: Exclude API server from startup [src/prefect/cli/dev.py:265-268]()
- `--no-ui`: Exclude UI server from startup [src/prefect/cli/dev.py:269-272]()

Both services run in separate async tasks and can be stopped together with `Ctrl+C`. The command uses `tg.start_soon` to launch the API and UI tasks [src/prefect/cli/dev.py:287-291]().

**Sources**: [src/prefect/cli/dev.py:261-293]()

## Building Production Artifacts

### `prefect dev build-ui`

Builds the UI for production distribution and copies it into the Python package. It can build both the Vue.js v1 UI and the React v2 UI.

**Command Signature**:
```bash
prefect dev build-ui [OPTIONS]
```

**Options**:
- `--no-install`: Skip `npm ci` dependency installation [src/prefect/cli/dev.py:88-95]()
- `--include-v2`: Also build the React UI v2 bundle [src/prefect/cli/dev.py:96-103]()

**Build Process**:
The command uses an internal helper `build_ui_bundle` [src/prefect/cli/dev.py:111-134]() which:
1. Runs `npm ci` in the source directory (unless `--no-install` is set) [src/prefect/cli/dev.py:122-124]()
2. Executes `npm run build` [src/prefect/cli/dev.py:132]()
3. Removes existing static files from the target directory [src/prefect/cli/dev.py:139]()
4. Copies built assets from the distribution directory to the source tree [src/prefect/cli/dev.py:142]()

Target paths are determined by `prefect.__ui_static_path__` and `prefect.__ui_v2_static_path__` [src/prefect/cli/dev.py:148-156]().

**Sources**: [src/prefect/cli/dev.py:85-160]()

### `prefect dev build-docs`

Generates the OpenAPI schema for REST API documentation.

**Command Signature**:
```bash
prefect dev build-docs [SCHEMA_PATH]
```

**Arguments**:
- `schema_path` (optional): Output path for schema JSON file (default: `docs/api-ref/schema.json`) [src/prefect/cli/dev.py:61]()

**Schema Generation Process**:
1. Creates an ephemeral FastAPI application via `create_app(ephemeral=True)` [src/prefect/cli/dev.py:71]()
2. Extracts the OpenAPI schema using `app.openapi()` [src/prefect/cli/dev.py:71]()
3. Writes the schema to the specified JSON file [src/prefect/cli/dev.py:80-81]()

**Sources**: [src/prefect/cli/dev.py:59-83]()

## Justfile Recipes

The `justfile` provides high-level task runner recipes for common development operations, primarily using `uv` for environment management.

**Justfile Recipes for Development Tasks**
```mermaid
graph TD
    J["justfile"]
    subgraph "Development Environment"
        Install["install"]
        Clean["clean"]
        CheckUV["check-uv"]
    end
    subgraph "Documentation Generation"
        GenerateDocs["generate-docs"]
        APIRefAll["api-ref-all"]
        APIRefModule["api-ref *MODULES"]
        APIRefClean["api-ref-clean"]
        GenerateOpenAPI["generate-openapi"]
        GenerateSettings["generate-settings"]
        GeneratePrefectYAMLSchema["generate-prefect-yaml-schema"]
        GenerateCLIDocs["generate-cli-docs"]
        GenerateExamples["generate-examples"]
    end
    subgraph "Release Preparation"
        PrepareRelease["prepare-release VERSION"]
        PrepareIntegrationRelease["prepare-integration-release PACKAGE"]
        UnreleasedIntegrations["unreleased-integrations"]
    end

    J --> Install
    J --> Clean
    J --> GenerateDocs
    J --> APIRefAll
    J --> APIRefModule
    J --> APIRefClean
    J --> GenerateOpenAPI
    J --> GenerateSettings
    J --> GeneratePrefectYAMLSchema
    J --> GenerateCLIDocs
    J --> GenerateExamples
    J --> PrepareRelease
    J --> PrepareIntegrationRelease
    J --> UnreleasedIntegrations

    Install --> CheckUV
    Clean --> CheckUV
    GenerateDocs --> GenerateOpenAPI
    GenerateDocs --> GenerateSettings
    GenerateDocs --> GeneratePrefectYAMLSchema
    GenerateDocs --> APIRefAll
    GenerateDocs --> GenerateCLIDocs
    GenerateDocs --> GenerateExamples
```

| Recipe | Description | Implementation |
|--------|-------------|----------------|
| `install` | Sync development dependencies | `uv sync --group perf` [justfile:26-27]() |
| `generate-docs` | Generate all documentation | Runs OpenAPI, settings, API ref, and CLI docs [justfile:91-105]() |
| `api-ref-all` | Generate Python SDK reference | Uses `uvx` with `mdxify` to process `prefect` module [justfile:39-51]() |
| `generate-settings` | Generate settings schema | Runs `scripts/generate_settings_schema.py` [justfile:78-80]() |
| `generate-openapi` | Generate Mintlify API docs | Runs `scripts/generate_mintlify_openapi_docs.py` [justfile:74-75]() |

**Sources**: [justfile:1-105]()

## Self-Hosted Server Management

The `prefect server` command group provides the interface for managing a self-hosted server instance. This is distinct from the `prefect dev api` command, which is for development purposes. The `prefect server` commands are used for deploying and operating Prefect in production environments, including scaling and high availability configurations.

**Natural Language to Code Entity Space: Server Management**

```mermaid
graph TD
    ServerCLI["prefect server [src/prefect/cli/server.py:29]"]
    StartCmd["start [src/prefect/cli/server.py:45]"]
    DBApp["database [src/prefect/cli/server.py:33]"]
    ServicesApp["services [src/prefect/cli/server.py:36]"]
    
    ServerCLI --> StartCmd
    ServerCLI --> DBApp
    ServerCLI --> ServicesApp
    
    subgraph "Server Start Configuration"
        Workers["--workers [src/prefect/cli/server.py:111]"]
        NoServices["--no-services [src/prefect/cli/server.py:101]"]
        Background["--background [src/prefect/cli/server.py:107]"]
    end
    
    StartCmd --> Workers
    StartCmd --> NoServices
    StartCmd --> Background
```

### Multi-Worker Configuration
When running with `--workers > 1`, the server enters a specialized mode:
1. Services are disabled (`no_services = True`) [src/prefect/cli/server.py:172]().
2. Database validation ensures SQLite is NOT used, as multi-worker mode requires a robust backend like PostgreSQL [src/prefect/cli/server.py:173]().
3. Messaging and lease storage must be configured (typically via Redis) [docs/v3/advanced/self-hosted.mdx:156-162]().

For detailed information on scaling self-hosted Prefect, including architecture, database setup, and Redis configuration, refer to the [How to scale self-hosted Prefect](docs/v3/advanced/self-hosted.mdx) documentation.

**Sources**: [src/prefect/cli/server.py:29-115](), [src/prefect/cli/server.py:171-186](), [docs/v3/advanced/self-hosted.mdx:1-193]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/v3/api-ref/rest-api/server/schema.json](docs/v3/api-ref/rest-api/server/schema.json)
- [docs/v3/api-ref/settings-ref.mdx](docs/v3/api-ref/settings-ref.mdx)
- [schemas/settings.schema.json](schemas/settings.schema.json)
- [src/prefect/cli/_app.py](src/prefect/cli/_app.py)
- [src/prefect/settings/__init__.py](src/prefect/settings/__init__.py)
- [src/prefect/settings/_types.py](src/prefect/settings/_types.py)
- [src/prefect/settings/base.py](src/prefect/settings/base.py)
- [src/prefect/settings/legacy.py](src/prefect/settings/legacy.py)
- [src/prefect/settings/models/experiments.py](src/prefect/settings/models/experiments.py)
- [src/prefect/settings/models/root.py](src/prefect/settings/models/root.py)
- [src/prefect/settings/models/server/services.py](src/prefect/settings/models/server/services.py)
- [src/prefect/settings/profiles.py](src/prefect/settings/profiles.py)
- [src/prefect/settings/profiles.toml](src/prefect/settings/profiles.toml)
- [src/prefect/settings/sources.py](src/prefect/settings/sources.py)
- [tests/test_settings.py](tests/test_settings.py)
- [ui-v2/src/api/prefect.ts](ui-v2/src/api/prefect.ts)
- [ui-v2/src/components/schemas/types/errors.ts](ui-v2/src/components/schemas/types/errors.ts)

</details>



## Purpose and Scope

This document provides an overview of Prefect's configuration system, which manages how Prefect is configured and how configuration data flows through the application. The system comprises four interconnected subsystems:

1.  **Settings and Profiles** - Global configuration through environment variables, TOML files, and named profiles (see [Settings and Profiles](#7.1)).
2.  **Context Management** - Thread-safe runtime context propagation for flows, tasks, and settings (see [Context Management](#7.2)).
3.  **Block System** - Schema-driven configuration for external service integrations (see [Block System](#7.3)).
4.  **Concurrency Management** - Global and task-level execution limits and lease coordination (see [Concurrency Management](#7.4)).

This page focuses on the high-level architecture and how these systems interact. For detailed information on execution contexts within flows and tasks, see [Execution Engine and State Management](#3.2).

## Configuration Architecture Overview

The configuration system provides multiple layers of configuration that are resolved at different points in the application lifecycle.

### Natural Language to Code Entity Mapping: Configuration

The following diagram maps high-level configuration concepts to their specific implementations in the Prefect codebase.

```mermaid
graph TB
    subgraph "Configuration_Sources"
        A["Environment Variables"]
        B["prefect.toml"]
        C["pyproject.toml"]
        D["Profiles (profiles.toml)"]
        E[".env file"]
    end
    
    subgraph "Settings_Layer"
        F["Settings Model<br/>(prefect.settings.Settings)"]
        G["SettingsContext<br/>(prefect.context.SettingsContext)"]
        H["Profile<br/>(prefect.settings.Profile)"]
    end
    
    subgraph "Runtime_Context_Layer"
        I["prefect.context.FlowRunContext"]
        J["prefect.context.TaskRunContext"]
        K["prefect.context.TagsContext"]
        L["prefect.context.AssetContext"]
    end
    
    subgraph "Block_System"
        M["prefect.blocks.core.Block"]
        N["prefect.client.schemas.BlockDocument"]
        O["prefect.client.schemas.BlockSchema"]
        P["prefect.types.SecretDict"]
    end
    
    A --> F
    B --> F
    C --> F
    D --> H
    E --> F
    
    H --> F
    F --> G
    
    G --> I
    G --> J
    
    I --> K
    I --> L
    J --> K
    J --> L
    
    M --> O
    O --> N
    P --> M
    
    F -.influences.-> M
```

**Configuration Resolution Priority:**

| Priority | Source | When Applied | Scope |
| :--- | :--- | :--- | :--- |
| 1 (Highest) | Environment Variables | Process startup | Global |
| 2 | `.env` file | Process startup | Global |
| 3 | `prefect.toml` | Working directory | Project-specific |
| 4 | `pyproject.toml` | Working directory | Project-specific |
| 5 | Active Profile | Profile activation | Context-specific |
| 6 (Lowest) | Defaults | Always | Fallback |

Sources: [src/prefect/settings/sources.py:11-45](), [tests/test_settings.py:55-65](), [docs/v3/api-ref/settings-ref.mdx:6-41]()

## Settings System Architecture

The settings system uses Pydantic models to define, validate, and access configuration values. Settings are organized hierarchically and accessed through typed properties. The root `Settings` model contains sub-models for specific functional areas.

**Key Setting Categories:**

| Category | Model Class | Purpose | Example Settings |
| :--- | :--- | :--- | :--- |
| API | `APISettings` | Server connection | `PREFECT_API_URL`, `PREFECT_API_KEY` |
| Server | `ServerSettings` | Server configuration | `PREFECT_SERVER_API_HOST`, DB URLs |
| Client | `ClientSettings` | Client behavior | `PREFECT_CLIENT_MAX_RETRIES` |
| Logging | `LoggingSettings` | Log configuration | `PREFECT_LOGGING_LEVEL` |
| Results | `ResultsSettings` | Result storage | `PREFECT_RESULTS_PERSIST_BY_DEFAULT` |

Sources: [src/prefect/settings/models/root.py:15-110](), [tests/test_settings.py:73-83](), [schemas/settings.schema.json:3-104]()

## Context Management Architecture

Context management uses Python's `contextvars` module to provide thread-safe, async-compatible context isolation. All contexts inherit from a base `ContextModel`.

```mermaid
graph TB
    subgraph "Context_Hierarchy"
        A["prefect.context.ContextModel"]
        B["prefect.context.RunContext"]
        C["prefect.context.SettingsContext"]
        D["prefect.context.TagsContext"]
        
        H["prefect.context.FlowRunContext"]
        I["prefect.context.TaskRunContext"]
    end
    
    subgraph "Context_Operations"
        J["__enter__()/__exit__()"]
        K["get_run_context()"]
        L["serialize_context()"]
        M["hydrated_context()"]
    end
    
    A --> B
    A --> C
    A --> D
    B --> H
    B --> I
    
    A --> J
    K --> B
    L --> M
```

Sources: [tests/test_settings.py:18-19](), [src/prefect/serializers.py:109-150]()

## Block System Architecture

The Block system provides a type-safe way to configure external service integrations with automatic schema generation, validation, and secret handling. Blocks are registered with the server to enable UI-based configuration.

### Natural Language to Code Entity Mapping: Blocks

```mermaid
graph LR
    subgraph "Block_Definitions"
        A["prefect.blocks.core.Block"]
        B["prefect.blocks.system.Secret"]
        C["prefect.blocks.webhook.Webhook"]
    end
    
    subgraph "Internal_Logic"
        D["_collect_secret_fields()"]
        E["_to_block_schema()"]
        F["register_type_and_schema()"]
    end
    
    subgraph "Persistence"
        G["prefect.client.schemas.BlockDocument"]
        H["Block.load()"]
        I["Block.save()"]
    end
    
    A --> E
    A --> D
    E --> G
    A --> F
    H --> A
    I --> G
```

**Block Secret Handling:**
Blocks identify secret fields using types like `SecretStr`, `SecretBytes`, and `SecretDict`. These are identified during schema generation via `_collect_secret_fields` [src/prefect/blocks/core.py:164-216]() and handled during serialization to ensure sensitive data is not exposed [src/prefect/blocks/core.py:71-72]().

Sources: [src/prefect/blocks/core.py:263-312](), [src/prefect/cli/block.py:137-151](), [tests/blocks/test_core.py:18-28]()

## Concurrency Management

Prefect manages execution limits through a unified system that handles both task-level concurrency and global server-side limits.

*   **ConcurrencyLimitV2**: The core model for managing global concurrency slots.
*   **Lease Storage**: Backends manage the state of active execution slots, supporting sync and async operations.
*   **Repossessor**: A background service that cleans up expired or abandoned concurrency leases.

For details, see [Concurrency Management](#7.4).

## Configuration CLI and Management

Prefect provides a comprehensive CLI for managing settings, profiles, and blocks.

| Command Group | Module | Purpose |
| :--- | :--- | :--- |
| `prefect config` | `prefect.cli.config` | View, set, and validate settings. |
| `prefect profile` | `prefect.cli.profile` | Manage named configuration profiles. |
| `prefect block` | `prefect.cli.block` | Register and manage Block types and documents [src/prefect/cli/block.py:31-46](). |

Sources: [src/prefect/cli/block.py:161-243](), [tests/cli/test_block.py:105-152]()

## Testing and Temporary Configuration

The configuration system provides utilities for testing and temporary overrides, primarily used in the Prefect test suite.

*   **`temporary_settings`**: A context manager to temporarily override settings for the duration of a block [tests/test_settings.py:59-60]().
*   **`CycloptsCliRunner`**: An in-process test runner for isolating CLI global state between test invocations [src/prefect/testing/cli.py:66-85]().
*   **`_TTYStringIO`**: Emulates a TTY for testing interactive CLI prompts [src/prefect/testing/cli.py:30-42]().

Sources: [src/prefect/testing/cli.py:87-101](), [tests/test_settings.py:1-60]()

---

# Page: Settings and Profiles

# Settings and Profiles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/v3/api-ref/rest-api/server/schema.json](docs/v3/api-ref/rest-api/server/schema.json)
- [docs/v3/api-ref/settings-ref.mdx](docs/v3/api-ref/settings-ref.mdx)
- [docs/v3/how-to-guides/deployments/run-deployments.mdx](docs/v3/how-to-guides/deployments/run-deployments.mdx)
- [schemas/settings.schema.json](schemas/settings.schema.json)
- [src/prefect/agent.py](src/prefect/agent.py)
- [src/prefect/cli/_app.py](src/prefect/cli/_app.py)
- [src/prefect/cli/concurrency_limit.py](src/prefect/cli/concurrency_limit.py)
- [src/prefect/cli/deployment.py](src/prefect/cli/deployment.py)
- [src/prefect/cli/dev.py](src/prefect/cli/dev.py)
- [src/prefect/cli/flow_run.py](src/prefect/cli/flow_run.py)
- [src/prefect/cli/task_run.py](src/prefect/cli/task_run.py)
- [src/prefect/exceptions.py](src/prefect/exceptions.py)
- [src/prefect/infrastructure/__init__.py](src/prefect/infrastructure/__init__.py)
- [src/prefect/infrastructure/base.py](src/prefect/infrastructure/base.py)
- [src/prefect/settings/__init__.py](src/prefect/settings/__init__.py)
- [src/prefect/settings/_types.py](src/prefect/settings/_types.py)
- [src/prefect/settings/base.py](src/prefect/settings/base.py)
- [src/prefect/settings/legacy.py](src/prefect/settings/legacy.py)
- [src/prefect/settings/models/experiments.py](src/prefect/settings/models/experiments.py)
- [src/prefect/settings/models/root.py](src/prefect/settings/models/root.py)
- [src/prefect/settings/models/server/services.py](src/prefect/settings/models/server/services.py)
- [src/prefect/settings/profiles.py](src/prefect/settings/profiles.py)
- [src/prefect/settings/profiles.toml](src/prefect/settings/profiles.toml)
- [src/prefect/settings/sources.py](src/prefect/settings/sources.py)
- [src/prefect/workers/__init__.py](src/prefect/workers/__init__.py)
- [src/prefect/workers/block.py](src/prefect/workers/block.py)
- [src/prefect/workers/cloud.py](src/prefect/workers/cloud.py)
- [tests/cli/deployment/test_deployment_cli.py](tests/cli/deployment/test_deployment_cli.py)
- [tests/cli/test_dev.py](tests/cli/test_dev.py)
- [tests/cli/test_flow_run.py](tests/cli/test_flow_run.py)
- [tests/cli/test_task_run.py](tests/cli/test_task_run.py)
- [tests/test_settings.py](tests/test_settings.py)
- [ui-v2/src/api/prefect.ts](ui-v2/src/api/prefect.ts)
- [ui-v2/src/components/schemas/types/errors.ts](ui-v2/src/components/schemas/types/errors.ts)

</details>



This document covers Prefect's configuration system, including hierarchical settings management, multiple configuration sources, and the profile system for environment-specific configurations. The settings system controls all aspects of Prefect behavior including API connections, database configuration, logging, and runtime behavior.

## Overview

Prefect's settings system provides a hierarchical, type-safe configuration management layer built on Pydantic Settings. The system supports multiple configuration sources with defined precedence rules and includes a profile system for managing environment-specific configurations.

## Settings Architecture

### Core Settings Classes

```mermaid
classDiagram
    class PrefectBaseSettings {
        +to_environment_variables()
        +settings_customise_sources()
    }
    
    class Settings {
        +home: Path
        +profiles_path: Path
        +debug_mode: bool
        +api: APISettings
        +server: ServerSettings
        +client: ClientSettings
        +logging: LoggingSettings
    }
    
    class APISettings {
        +url: str
        +key: SecretStr
        +auth_string: SecretStr
        +tls_insecure_skip_verify: bool
    }
    
    class ServerSettings {
        +logging_level: LogLevel
        +database: ServerDatabaseSettings
        +api: ServerAPISettings
    }
    
    class ServerDatabaseSettings {
        +connection_url: SecretStr
        +driver: str
        +host: str
        +port: int
        +user: str
        +password: SecretStr
    }
    
    PrefectBaseSettings <|-- Settings
    PrefectBaseSettings <|-- APISettings
    PrefectBaseSettings <|-- ServerSettings
    PrefectBaseSettings <|-- ServerDatabaseSettings
    Settings --> APISettings
    Settings --> ServerSettings
    ServerSettings --> ServerDatabaseSettings
```

Sources: [src/prefect/settings/base.py:31-89](), [src/prefect/settings/models/root.py:94-210](), [src/prefect/settings/models/api.py:13-47](), [src/prefect/settings/models/server/root.py:26-155](), [src/prefect/settings/models/server/database.py:135-394]()

### Settings Hierarchy

The `Settings` class organizes configuration into logical sub-models defined in `src/prefect/settings/models/`.

| Group | Purpose | Key Settings |
|-------|---------|--------------|
| `api` | API client configuration | `url`, `key`, `auth_string`, `request_timeout` |
| `server` | Server-side orchestration | `database`, `api_host`, `services`, `analytics_enabled` |
| `client` | SDK Client behavior | `max_retries`, `retry_extra_codes`, `metrics` |
| `logging` | Logging configuration | `level`, `extra_loggers`, `to_api_enabled` |
| `flows` | Flow execution defaults | `default_retries`, `heartbeat_frequency` |
| `tasks` | Task execution defaults | `default_retry_delay_seconds`, `scheduling` |
| `deployments` | Deployment behavior | `default_work_pool_name`, `enforce_parameter_schema` |

Sources: [src/prefect/settings/models/root.py:122-210](), [schemas/settings.schema.json:3-167](), [docs/v3/api-ref/settings-ref.mdx:7-156]()

## Configuration Sources and Precedence

### Source Priority Order

Prefect uses a strict precedence order when resolving setting values. Sources higher in the list override those below.

```mermaid
flowchart TD
    Init["1. Initialization Arguments (init_settings)"] --> Env["2. Environment Variables (EnvFilterSettingsSource)"]
    Env --> DotEnv["3. .env Files (FilteredDotEnvSettingsSource)"]
    DotEnv --> FileSecrets["4. File Secrets (file_secret_settings)"]
    FileSecrets --> PrefectToml["5. prefect.toml (PrefectTomlConfigSettingsSource)"]
    PrefectToml --> PyprojectToml["6. pyproject.toml (PyprojectTomlConfigSettingsSource)"]
    PyprojectToml --> Profiles["7. Profile Settings (ProfileSettingsTomlLoader)"]
    Profiles --> Defaults["8. Default Values"]
    
    Init -.-> Final["Final Settings Instance"]
    Env -.-> Final
    DotEnv -.-> Final
    FileSecrets -.-> Final
    PrefectToml -.-> Final
    PyprojectToml -.-> Final
    Profiles -.-> Final
    Defaults -.-> Final
```

Sources: [src/prefect/settings/base.py:48-89](), [src/prefect/settings/sources.py:42-208]()

### Configuration Sources Implementation

The settings system uses custom Pydantic settings sources to handle Prefect-specific logic:

- **`EnvFilterSettingsSource`**: Filters out specific environment variables and handles validation aliases. [src/prefect/settings/sources.py:42-83]()
- **`PrefectTomlConfigSettingsSource`**: Loads settings from a `prefect.toml` file. [src/prefect/settings/sources.py:274-290]()
- **`PyprojectTomlConfigSettingsSource`**: Loads settings from the `[tool.prefect]` section of a `pyproject.toml` file. [src/prefect/settings/sources.py:293-308]()
- **`ProfileSettingsTomlLoader`**: Loads settings from the `profiles.toml` file, typically located in `PREFECT_HOME`. It determines the active profile via `PREFECT_PROFILE` env var or the `active` key in the TOML. [src/prefect/settings/sources.py:123-208]()

## Profile System

Profiles allow users to switch between different sets of configurations (e.g., "local", "production", "cloud") easily.

### Profile Structure

```mermaid
classDiagram
    class Profile {
        +name: str
        +settings: dict
        +source: Path
        +validate_settings()
    }
    
    class ProfilesCollection {
        +profiles: dict<string, Profile>
        +active: str
        +set_active(name)
        +update_profile(name, settings)
    }
    
    ProfilesCollection "1" *-- "many" Profile
```

Sources: [src/prefect/settings/profiles.py:55-111](), [src/prefect/settings/profiles.py:113-273]()

### Profile Management

Profiles are stored in a `profiles.toml` file. The path is controlled by `PREFECT_PROFILES_PATH`, which defaults to `$PREFECT_HOME/profiles.toml`. [src/prefect/settings/constants.py:25-26]()

- **`load_profiles()`**: Reads the TOML file and returns a `ProfilesCollection`. [src/prefect/settings/profiles.py:276-324]()
- **`save_profiles(profiles)`**: Persists a `ProfilesCollection` back to the TOML file. [src/prefect/settings/profiles.py:327-336]()
- **`update_current_profile(settings)`**: Updates the settings for the currently active profile and saves it. [src/prefect/settings/profiles.py:431-461]()

## Settings Context Management

Prefect uses a context-based approach to ensure that settings are consistent within a specific execution scope (like a thread or async task).

### SettingsContext

The `SettingsContext` object holds the current `Settings` instance and the active `Profile`. It is stored in a `ContextVar`.

```python
# Accessing current settings
from prefect.context import get_settings_context
context = get_settings_context()
current_val = context.settings.api.url
```

Sources: [src/prefect/context.py:730-759]()

### Temporary Settings

The `temporary_settings` context manager allows for scoped overrides of specific settings without modifying the underlying profile or environment permanently.

```python
from prefect.settings import temporary_settings, PREFECT_LOGGING_LEVEL

with temporary_settings({PREFECT_LOGGING_LEVEL: "DEBUG"}):
    # Logging level is now DEBUG
    pass
```

Sources: [src/prefect/settings/profiles.py:464-484](), [src/prefect/settings/__init__.py:59]()

## CLI Interface

### `prefect config`

Manages individual setting values within the active profile.

- **`set`**: Sets one or more `VAR=VAL` pairs in the active profile. It validates the setting name and type before saving. [src/prefect/cli/config.py:35-86]()
- **`unset`**: Removes a setting from the profile, reverting it to the next source in the precedence order (usually the default). [src/prefect/cli/config.py:105-159]()
- **`view`**: Displays the current configuration. It can show defaults (`--show-defaults`) and the source of each value (`--show-sources`). [src/prefect/cli/config.py:161-301]()

### `prefect profile`

Manages the collection of profiles.

- **`ls`**: Lists all available profiles and marks the active one with an asterisk. [src/prefect/cli/profile.py:36-81]()
- **`create`**: Creates a new profile, optionally copying from an existing one (`--from`). [src/prefect/cli/profile.py:83-135]()
- **`use`**: Sets a profile as active. It performs a connectivity check to the Prefect API to verify the new configuration. [src/prefect/cli/profile.py:137-207]()
- **`delete`**: Removes a profile from the configuration file. [src/prefect/cli/profile.py:209-245]()

## Settings and Database Initialization

The settings system is critical for database initialization. The `BaseDatabaseConfiguration` class and its implementations (for SQLite and Postgres) consume settings to build SQLAlchemy engines.

```mermaid
flowchart LR
    Settings["get_current_settings()"] --> DB_Settings["server.database"]
    DB_Settings --> Config["BaseDatabaseConfiguration"]
    Config --> Engine["create_async_engine()"]
    
    subgraph "Informed by Settings"
    Timeout["PREFECT_API_DATABASE_TIMEOUT"]
    Echo["PREFECT_API_DATABASE_ECHO"]
    ConnURL["PREFECT_SERVER_DATABASE_CONNECTION_URL"]
    end
    
    Timeout -.-> Config
    Echo -.-> Config
    ConnURL -.-> Config
```

Sources: [src/prefect/server/database/configurations.py:120-170](), [src/prefect/server/database/configurations.py:228-250](), [src/prefect/settings/models/server/database.py:135-150]()

## Settings in Testing

Tests utilize a dedicated `test-session` profile to ensure isolation from the user's local configuration.

1.  **`pytest_sessionstart`**: Creates a temporary `PREFECT_HOME` and initializes a test profile. [tests/conftest.py:352-422]()
2.  **`setup_test_profile`**: A fixture that ensures the test profile is active for the duration of a test. [tests/conftest.py:425-449]()
3.  **`temporary_settings`**: Frequently used in tests to verify behavior under specific configuration states. [tests/test_settings.py:59]()

Sources: [tests/conftest.py:352-449](), [tests/test_settings.py:59-60]()

---

# Page: Context Management

# Context Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/prefect/cli/config.py](src/prefect/cli/config.py)
- [src/prefect/cli/profile.py](src/prefect/cli/profile.py)
- [src/prefect/context.py](src/prefect/context.py)
- [src/prefect/deployments/deployments.py](src/prefect/deployments/deployments.py)
- [src/prefect/deployments/runner.py](src/prefect/deployments/runner.py)
- [src/prefect/engine.py](src/prefect/engine.py)
- [src/prefect/flow_engine.py](src/prefect/flow_engine.py)
- [src/prefect/flows.py](src/prefect/flows.py)
- [src/prefect/futures.py](src/prefect/futures.py)
- [src/prefect/results.py](src/prefect/results.py)
- [src/prefect/runner/__init__.py](src/prefect/runner/__init__.py)
- [src/prefect/runner/runner.py](src/prefect/runner/runner.py)
- [src/prefect/runner/server.py](src/prefect/runner/server.py)
- [src/prefect/runtime/deployment.py](src/prefect/runtime/deployment.py)
- [src/prefect/runtime/flow_run.py](src/prefect/runtime/flow_run.py)
- [src/prefect/runtime/task_run.py](src/prefect/runtime/task_run.py)
- [src/prefect/states.py](src/prefect/states.py)
- [src/prefect/task_engine.py](src/prefect/task_engine.py)
- [src/prefect/tasks.py](src/prefect/tasks.py)
- [src/prefect/transactions.py](src/prefect/transactions.py)
- [tests/cli/test_config.py](tests/cli/test_config.py)
- [tests/cli/test_profile.py](tests/cli/test_profile.py)
- [tests/results/test_flow_results.py](tests/results/test_flow_results.py)
- [tests/results/test_result_store.py](tests/results/test_result_store.py)
- [tests/results/test_task_results.py](tests/results/test_task_results.py)
- [tests/runner/test_runner.py](tests/runner/test_runner.py)
- [tests/runtime/test_deployment.py](tests/runtime/test_deployment.py)
- [tests/runtime/test_flow_run.py](tests/runtime/test_flow_run.py)
- [tests/runtime/test_task_run.py](tests/runtime/test_task_run.py)
- [tests/test_context.py](tests/test_context.py)
- [tests/test_flow_engine.py](tests/test_flow_engine.py)
- [tests/test_flows.py](tests/test_flows.py)
- [tests/test_futures.py](tests/test_futures.py)
- [tests/test_states.py](tests/test_states.py)
- [tests/test_task_engine.py](tests/test_task_engine.py)
- [tests/test_tasks.py](tests/test_tasks.py)
- [tests/test_transactions.py](tests/test_transactions.py)

</details>



This page describes Prefect's runtime context management system, which provides async and thread-safe models for passing runtime data throughout flow and task execution. The context system enables safe access to execution state, client connections, settings, and other metadata from anywhere in a flow or task.

## Overview

The context management system facilitates several critical engine functions:
1.  **Safe state access**: Provides thread-safe and async-safe access to execution state using `contextvars` [src/prefect/context.py:9-16]().
2.  **Distributed execution**: Enables serialization and restoration of context data across process boundaries for remote execution [src/prefect/context.py:112-143]().
3.  **Client lifecycle**: Manages Prefect client instances with proper connection pooling and cleanup [src/prefect/context.py:228-342]().
4.  **Runtime introspection**: Allows flows and tasks to access metadata about their current execution via the `prefect.runtime` module [src/prefect/context.py:1-7]().

## Context Architecture

### ContextModel Base Class

All context types inherit from `ContextModel` (internal base), which manages the lifecycle of context variables. It uses Python's `contextvars.ContextVar` to ensure isolation between concurrent executions in different threads or async tasks.

```mermaid
graph TB
    subgraph "Core Context Models"
    ContextModel["prefect.context.ContextModel"]
    RunContext["prefect.context.RunContext"]
    FlowRunContext["prefect.context.FlowRunContext"]
    TaskRunContext["prefect.context.TaskRunContext"]
    AssetContext["prefect.context.AssetContext"]
    TagsContext["prefect.context.TagsContext"]
    SettingsContext["prefect.context.SettingsContext"]
    end

    subgraph "Client Management"
    SyncClientContext["prefect.context.SyncClientContext"]
    AsyncClientContext["prefect.context.AsyncClientContext"]
    end
    
    ContextModel --> RunContext
    ContextModel --> AssetContext
    ContextModel --> TagsContext
    ContextModel --> SettingsContext
    ContextModel --> SyncClientContext
    ContextModel --> AsyncClientContext
    
    RunContext --> FlowRunContext
    RunContext --> TaskRunContext
```

**Diagram: Context Type Hierarchy**
Sources: [src/prefect/context.py:159-226](), [src/prefect/context.py:373-448](), [src/prefect/context.py:453-494]()

### Context Variable Isolation

Each context class defines a class-level `__var__` that stores the active instance. This ensures that:
- Concurrent flow runs in different threads see their own context [src/prefect/context.py:56-60]().
- Async tasks maintain proper context isolation [src/prefect/context.py:9-16]().
- Nested contexts are properly restored on exit [src/prefect/context.py:94-101]().

## Runtime Contexts

### FlowRunContext

`FlowRunContext` (also referred to as `EngineContext` in engine logic) tracks the execution state of a flow run.

| Attribute | Type | Purpose |
| :--- | :--- | :--- |
| `flow` | `Flow` | The flow instance being executed [src/prefect/context.py:377]() |
| `flow_run` | `FlowRun` | API metadata for the flow run [src/prefect/context.py:378]() |
| `task_runner` | `TaskRunner` | Task runner instance for task execution [src/prefect/context.py:381]() |
| `client` | `PrefectClient` | API client for state updates [src/prefect/context.py:379]() |
| `parameters` | `dict` | Parameters passed to the flow [src/prefect/context.py:384]() |
| `result_store` | `ResultStore` | Storage for persisting results [src/prefect/context.py:385]() |
| `log_prints` | `bool` | Whether to capture print statements [src/prefect/context.py:387]() |

Sources: [src/prefect/context.py:373-448]()

### TaskRunContext

`TaskRunContext` tracks the execution state of a specific task run.

| Attribute | Type | Purpose |
| :--- | :--- | :--- |
| `task` | `Task` | The task instance being executed [src/prefect/tasks.py:60]() |
| `task_run` | `TaskRun` | API metadata for the task run [src/prefect/tasks.py:50]() |
| `client` | `PrefectClient` | API client for state updates [src/prefect/tasks.py:49]() |
| `parameters` | `dict` | Parameters passed to the task [src/prefect/context.py:461]() |
| `result_store` | `ResultStore` | Storage for persisting results [src/prefect/context.py:462]() |

Sources: [src/prefect/context.py:453-494]()

### Accessing Contexts

The `get_run_context()` function is the primary entrypoint for users to retrieve the active context. It prioritizes the `TaskRunContext` if available, otherwise it returns the `FlowRunContext` [src/prefect/context.py:768-801]().

```mermaid
graph TD
    UserCode["prefect.logging.get_run_logger()"] --> GRC["prefect.context.get_run_context()"]
    GRC --> TRC_GET["prefect.context.TaskRunContext.get()"]
    GRC --> FRC_GET["prefect.context.FlowRunContext.get()"]
    
    TRC_GET -- "Found" --> IsSubflow{"Is Subflow?"}
    IsSubflow -- "Yes" --> FRC_RET["Return FlowRunContext"]
    IsSubflow -- "No" --> TRC_RET["Return TaskRunContext"]
    
    TRC_GET -- "None" --> FRC_EXISTS{"FlowRunContext exists?"}
    FRC_EXISTS -- "Yes" --> FRC_RET
    FRC_EXISTS -- "No" --> ERR["Raise MissingContextError"]
```

**Diagram: Context Resolution Logic**
Sources: [src/prefect/context.py:768-801]()

## Client Contexts

`SyncClientContext` and `AsyncClientContext` manage the lifecycle of Prefect API clients. They use a reference-counting stack (`_context_stack`) to ensure that nested context managers share the same client instance and that the client is only closed when the outermost context exits [src/prefect/context.py:228-342]().

- `SyncClientContext`: Manages `SyncPrefectClient` [src/prefect/context.py:286-342]().
- `AsyncClientContext`: Manages `PrefectClient` [src/prefect/context.py:228-284]().

## Context Serialization and Hydration

When Prefect executes code in a separate process (e.g., via a `ProcessPoolTaskRunner` or a `Runner`), the local context must be propagated.

### Serialization

`serialize_context()` captures active contexts (Flow, Task, Tags, Settings, Asset) and deployment-specific metadata into a dictionary [src/prefect/context.py:112-143](). It serializes `_deployment_id` and `_deployment_parameters` for cross-process propagation [src/prefect/context.py:128-129]().

### Hydration

`hydrated_context()` restores a serialized context dictionary. It handles:
1.  **Model Rebuilding**: Calls `model_rebuild()` on `FlowRunContext` and `TaskRunContext` to resolve types like `Flow` and `Task` in the remote environment [src/prefect/context.py:163-164]().
2.  **Task Runner Duplication**: Calls `duplicate()` on the task runner to ensure a fresh instance in the new context [src/prefect/context.py:177]().
3.  **Logging Setup**: Calls `ensure_logging_setup()` before entering contexts [src/prefect/context.py:168]().

```mermaid
sequenceDiagram
    participant P1 as "prefect.engine (Parent)"
    participant P2 as "prefect.engine (Child)"
    
    P1->>P1: serialize_context()
    Note right of P1: Dumps contexts to dict
    P1->>P2: Pass serialized_context
    
    P2->>P2: hydrated_context(serialized_context)
    P2->>P2: FlowRunContext.model_rebuild()
    P2->>P2: Enter SettingsContext
    P2->>P2: Enter FlowRunContext (detached=True)
    Note over P2: Context is now active for execution
    P2->>P2: run_flow()
```

**Diagram: Cross-Process Context Propagation**
Sources: [src/prefect/context.py:112-143](), [src/prefect/context.py:146-197]()

## Specialized Contexts

### TagsContext

Manages tags applied via the `tags()` context manager. Tags are cumulative; nested calls append to `current_tags` [src/prefect/context.py:712-728]().

### AssetContext

Tracks asset lineage for materialization. It records `upstream_assets` (dependencies) and `downstream_assets` (produced assets) [src/prefect/context.py:509-510](). It can be initialized from a task and its inputs using `from_task_and_inputs()` [src/prefect/context.py:537-593]().

### SettingsContext

Stores the active `Settings` and `Profile`. The `GLOBAL_SETTINGS_CONTEXT` is the default root context [src/prefect/context.py:730-759](). Users switch profiles via `use_profile()` [src/prefect/context.py:887-937]().

## Summary of Key Entities

| Entity | File Path | Role |
| :--- | :--- | :--- |
| `FlowRunContext` | [src/prefect/context.py:373]() | Stores state for flow execution. |
| `TaskRunContext` | [src/prefect/context.py:453]() | Stores state for task execution. |
| `serialize_context` | [src/prefect/context.py:112]() | Prepares context for cross-process transport. |
| `hydrated_context` | [src/prefect/context.py:146]() | Restores context from serialized state. |
| `with_context` | [src/prefect/context.py:86]() | Decorator for functions running in `multiprocessing`. |
| `get_run_context` | [src/prefect/context.py:768]() | Utility to retrieve the current execution context. |

Sources: [src/prefect/context.py:1-991](), [src/prefect/engine.py:61-85]()

---

# Page: Block System

# Block System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benches/bench_block_schemas.py](benches/bench_block_schemas.py)
- [src/integrations/prefect-redis/prefect_redis/blocks.py](src/integrations/prefect-redis/prefect_redis/blocks.py)
- [src/integrations/prefect-redis/prefect_redis/locking.py](src/integrations/prefect-redis/prefect_redis/locking.py)
- [src/integrations/prefect-redis/prefect_redis/tasks.py](src/integrations/prefect-redis/prefect_redis/tasks.py)
- [src/integrations/prefect-redis/tests/test_blocks.py](src/integrations/prefect-redis/tests/test_blocks.py)
- [src/integrations/prefect-redis/tests/test_locking.py](src/integrations/prefect-redis/tests/test_locking.py)
- [src/prefect/.prefectignore](src/prefect/.prefectignore)
- [src/prefect/blocks/__init__.py](src/prefect/blocks/__init__.py)
- [src/prefect/blocks/abstract.py](src/prefect/blocks/abstract.py)
- [src/prefect/blocks/core.py](src/prefect/blocks/core.py)
- [src/prefect/blocks/notifications.py](src/prefect/blocks/notifications.py)
- [src/prefect/blocks/redis.py](src/prefect/blocks/redis.py)
- [src/prefect/blocks/system.py](src/prefect/blocks/system.py)
- [src/prefect/blocks/webhook.py](src/prefect/blocks/webhook.py)
- [src/prefect/cli/block.py](src/prefect/cli/block.py)
- [src/prefect/cli/flow.py](src/prefect/cli/flow.py)
- [src/prefect/filesystems.py](src/prefect/filesystems.py)
- [src/prefect/serializers.py](src/prefect/serializers.py)
- [src/prefect/server/api/block_documents.py](src/prefect/server/api/block_documents.py)
- [src/prefect/server/database/_migrations/versions/postgresql/2026_05_05_000000_7218aad17905_add_block_document_reference_self_check.py](src/prefect/server/database/_migrations/versions/postgresql/2026_05_05_000000_7218aad17905_add_block_document_reference_self_check.py)
- [src/prefect/server/database/_migrations/versions/sqlite/2026_05_05_000000_2095de406cbe_add_block_document_reference_self_check.py](src/prefect/server/database/_migrations/versions/sqlite/2026_05_05_000000_2095de406cbe_add_block_document_reference_self_check.py)
- [src/prefect/server/models/block_documents.py](src/prefect/server/models/block_documents.py)
- [src/prefect/server/models/block_schemas.py](src/prefect/server/models/block_schemas.py)
- [src/prefect/server/models/block_types.py](src/prefect/server/models/block_types.py)
- [src/prefect/server/models/storage_defaults.py](src/prefect/server/models/storage_defaults.py)
- [src/prefect/testing/cli.py](src/prefect/testing/cli.py)
- [src/prefect/testing/standard_test_suites/blocks.py](src/prefect/testing/standard_test_suites/blocks.py)
- [src/prefect/utilities/templating/__init__.py](src/prefect/utilities/templating/__init__.py)
- [src/prefect/utilities/urls.py](src/prefect/utilities/urls.py)
- [tests/blocks/test_abstract.py](tests/blocks/test_abstract.py)
- [tests/blocks/test_block_reference.py](tests/blocks/test_block_reference.py)
- [tests/blocks/test_core.py](tests/blocks/test_core.py)
- [tests/blocks/test_notifications.py](tests/blocks/test_notifications.py)
- [tests/blocks/test_redis.py](tests/blocks/test_redis.py)
- [tests/blocks/test_system.py](tests/blocks/test_system.py)
- [tests/blocks/test_webhook.py](tests/blocks/test_webhook.py)
- [tests/cli/test_block.py](tests/cli/test_block.py)
- [tests/cli/test_flow.py](tests/cli/test_flow.py)
- [tests/fixtures/storage.py](tests/fixtures/storage.py)
- [tests/results/test_result_record.py](tests/results/test_result_record.py)
- [tests/server/models/test_block_documents.py](tests/server/models/test_block_documents.py)
- [tests/server/models/test_block_schemas.py](tests/server/models/test_block_schemas.py)
- [tests/server/models/test_block_types.py](tests/server/models/test_block_types.py)
- [tests/server/models/test_storage_defaults.py](tests/server/models/test_storage_defaults.py)
- [tests/server/orchestration/api/test_block_documents.py](tests/server/orchestration/api/test_block_documents.py)
- [tests/server/orchestration/api/test_block_types.py](tests/server/orchestration/api/test_block_types.py)
- [tests/test-projects/tree-project/.hidden](tests/test-projects/tree-project/.hidden)
- [tests/test_filesystems.py](tests/test_filesystems.py)
- [tests/test_serializers.py](tests/test_serializers.py)
- [tests/utilities/test_filesystem.py](tests/utilities/test_filesystem.py)
- [tests/utilities/test_templating.py](tests/utilities/test_templating.py)
- [tests/utilities/test_urls.py](tests/utilities/test_urls.py)

</details>





The Block System provides a schema-driven framework for managing external service configurations with built-in secret protection, type validation, and API persistence. Blocks wrap external integrations (databases, cloud services, etc.) in Pydantic models that can be registered, validated, and securely stored in the Prefect API.

## Core Architecture

The Block System consists of four primary entities that work together to define, validate, and persist block configurations.

### Block System Data Flow
The following diagram illustrates how a Python `Block` class translates into API entities and database records.

**Diagram: Natural Language to Code Entity Space Mapping**

```mermaid
graph TB
    subgraph "Code Entity Space (prefect.blocks.core)"
        Block["class Block(BaseModel, ABC)"]
        BlockSubclass["class CustomBlock(Block)"]
        Registry["prefect.utilities.dispatch.registry"]
    end
    
    subgraph "API Schema Space (prefect.client.schemas)"
        BlockType["BlockType<br/>slug, name, description"]
        BlockSchema["BlockSchema<br/>fields, checksum, version"]
        BlockDocument["BlockDocument<br/>data, name, references"]
    end
    
    subgraph "Server Space (prefect.server.models)"
        Database["PostgreSQL/SQLite<br/>block_documents table"]
        API["PrefectClient / FastAPI Server"]
    end
    
    Block --> BlockSubclass
    BlockSubclass -->|"_to_block_type()"| BlockType
    BlockSubclass -->|"_to_block_schema()"| BlockSchema
    BlockSubclass -->|"_to_block_document()"| BlockDocument
    
    BlockType --> API
    BlockSchema --> API
    BlockSchema --> Registry
    BlockDocument --> Database
    
    API --> Database
    Registry -->|"lookup_type()"| BlockSubclass
```

Sources: [src/prefect/blocks/core.py:314-361](), [src/prefect/client/schemas/objects.py:47-150](), [src/prefect/utilities/dispatch.py:35-68]()

### Entity Relationships

| Entity | Purpose | Key Fields | Lifecycle |
|--------|---------|------------|-----------|
| `Block` | Base class for all blocks | Pydantic fields + metadata | Defined at import time |
| `BlockType` | Metadata about block class | `slug`, `name`, `logo_url`, `description` | Registered once per type |
| `BlockSchema` | JSON schema for validation | `fields`, `checksum`, `capabilities`, `version` | Created per schema version |
| `BlockDocument` | Persisted block instance | `data`, `name`, `block_schema_id` | Created per `.save()` call |

Sources: [src/prefect/blocks/core.py:314-421](), [src/prefect/client/schemas/objects.py:47-150]()

## Block Base Class

The `Block` class extends Pydantic's `BaseModel` and serves as the abstract base for all block implementations. It provides schema generation, secret tracking, and API integration.

### Block Implementation Details
The `Block` class uses a custom `__new__` method to facilitate polymorphic instantiation. When `Block(block_type_slug="...")` is called, it lookups the appropriate subclass in the registry.

**Diagram: Block Class Method Architecture**

```mermaid
graph LR
    subgraph "Block Class Definition"
        BaseModel["pydantic.BaseModel"]
        ABC["abc.ABC"]
        Block["Block"]
    end
    
    subgraph "Key Methods"
        Register["register_type_and_schema()"]
        Save["save(name)"]
        Load["load(name)"]
        ToDoc["_to_block_document()"]
        FromDoc["_from_block_document()"]
    end
    
    BaseModel --> Block
    ABC --> Block
    Block --> Register
    Block --> Save
    Block --> Load
    Block --> ToDoc
    Block --> FromDoc
```

Sources: [src/prefect/blocks/core.py:337-361](), [src/prefect/blocks/core.py:1021-1158](), [src/prefect/blocks/core.py:1204-1298]()

## Schema and Secret Handling

Block schemas are automatically generated from Pydantic field definitions. A critical feature of the Block system is the recursive collection of secret fields to ensure sensitive data is not leaked in plain text.

### Secret Field Collection Logic
The function `_collect_secret_fields` recursively traverses field annotations to identify `SecretStr`, `SecretBytes`, `SecretDict`, and nested `Block` types.

```mermaid
graph TD
    Start["_collect_secret_fields(name, type, secrets)"]
    CheckOrigin{{"get_origin(type) in NestedTypes?"}}
    CheckBaseModel{{"_is_subclass(type, BaseModel)?"}}
    CheckPydanticSecret{{"is Pydantic Secret?"}}
    
    RecurseNested["for arg in get_args(type):<br/>recurse"]
    RecurseFields["for field in model_fields:<br/>recurse"]
    AppendSecret["secrets.append(name)"]
    
    Start --> CheckOrigin
    CheckOrigin -->|Yes| RecurseNested
    CheckOrigin -->|No| CheckBaseModel
    CheckBaseModel -->|Yes| RecurseFields
    CheckBaseModel -->|No| CheckPydanticSecret
    CheckPydanticSecret -->|Yes| AppendSecret
```

Sources: [src/prefect/blocks/core.py:164-216](), [src/prefect/blocks/core.py:278-286](), [src/prefect/blocks/system.py:53-61]()

## Persistence Patterns

### Save and Load Flow
Blocks are persisted to the Prefect API as `BlockDocument` objects.

1.  **Save**: The `save()` method converts the instance to a `BlockDocumentCreate` action. It handles nested blocks by replacing them with references (`$ref`) if they are already saved.
2.  **Load**: The `load()` method retrieves a document by name and slug, then uses `_from_block_document()` to hydrate the correct Python subclass and recursively load nested block references.

Sources: [src/prefect/blocks/core.py:1204-1298](), [src/prefect/blocks/core.py:1300-1366](), [src/prefect/blocks/core.py:816-860]()

## Filesystem Blocks

Prefect uses blocks to abstract file storage. Common implementations include `LocalFileSystem`, `RemoteFileSystem`, and `SMB`.

### Filesystem Interface Hierarchy
Filesystem blocks implement specific capabilities such as `read-path`, `write-path`, `get-directory`, and `put-directory`.

```mermaid
graph TD
    Block["Block"]
    ReadableFS["ReadableFileSystem<br/>(read-path)"]
    WritableFS["WritableFileSystem<br/>(write-path)"]
    LocalFS["LocalFileSystem"]
    
    Block --> ReadableFS
    Block --> WritableFS
    ReadableFS --> LocalFS
    WritableFS --> LocalFS
    
    LocalFS -->|"aget_directory()"| Shutil["shutil.copytree"]
    LocalFS -->|"read_path()"| AnyIO["anyio.Path.read_bytes"]
```

Sources: [src/prefect/filesystems.py:25-74](), [src/prefect/filesystems.py:128-165]()

## Notification Blocks

Notification blocks leverage the `apprise` library to send alerts to various services (Slack, Discord, PagerDuty, etc.).

### Notification Implementation
The `AbstractAppriseNotificationBlock` provides the base logic for initializing an `apprise.Apprise` client and sending asynchronous notifications.

```mermaid
graph LR
    subgraph "Notification Logic"
        Base["NotificationBlock"]
        AppriseBase["AbstractAppriseNotificationBlock"]
        Slack["SlackWebhook"]
    end
    
    subgraph "External Integration"
        AppriseLib["apprise.Apprise"]
        SlackAPI["hooks.slack.com"]
    end
    
    Base --> AppriseBase
    AppriseBase --> Slack
    AppriseBase -->|"anotify()"| AppriseLib
    AppriseLib -->|"notify()"| SlackAPI
```

Sources: [src/prefect/blocks/notifications.py:25-80](), [src/prefect/blocks/notifications.py:154-193]()

## Serialization System

Prefect provides a flexible serialization system for converting objects to bytes and back, used for result storage and state persistence.

### Serializer Types
- **JSONSerializer**: Uses standard `json` with extended support for Prefect types via `prefect_json_object_encoder` and `prefect_json_object_decoder`.
- **PickleSerializer**: Uses `cloudpickle` for complex Python objects, wrapping the result in base64.
- **CompressedSerializer**: Wraps another serializer and applies compression (e.g., `lz4`, `bz2`, `zlib`).

Sources: [src/prefect/serializers.py:109-150](), [src/prefect/serializers.py:197-230](), [src/prefect/serializers.py:59-106]()

## CLI: Prefect Block

The `prefect block` CLI allows for management and registration of blocks via the `cyclopts` implementation.

### Key CLI Commands
- `prefect block register`: Scans a module or file for `Block` subclasses and registers their types and schemas with the API.
- `prefect block ls`: Lists all saved block documents.
- `prefect block type ls`: Lists all available block types in the catalog.
- `prefect block delete`: Deletes a specific block document by slug or ID.

Sources: [src/prefect/cli/block.py:31-46](), [src/prefect/cli/block.py:161-181](), [src/prefect/cli/block.py:257-285]()

### Block Registration CLI Flow
When `prefect block register -m <module>` is called:
1.  The module is imported via `import_module`.
2.  `inspect.getmembers` finds all classes where `Block.is_block_class(cls)` is true.
3.  For each class, `cls.register_type_and_schema()` is called, which interacts with the `PrefectClient`.

Sources: [src/prefect/cli/block.py:137-151](), [src/prefect/cli/block.py:201-209]()

---

# Page: Concurrency Management

# Concurrency Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [integration-tests/test_concurrency_leases.py](integration-tests/test_concurrency_leases.py)
- [src/integrations/prefect-redis/prefect_redis/lease_storage.py](src/integrations/prefect-redis/prefect_redis/lease_storage.py)
- [src/integrations/prefect-redis/tests/test_lease_storage.py](src/integrations/prefect-redis/tests/test_lease_storage.py)
- [src/prefect/cli/artifact.py](src/prefect/cli/artifact.py)
- [src/prefect/cli/global_concurrency_limit.py](src/prefect/cli/global_concurrency_limit.py)
- [src/prefect/cli/variable.py](src/prefect/cli/variable.py)
- [src/prefect/cli/work_pool.py](src/prefect/cli/work_pool.py)
- [src/prefect/cli/work_queue.py](src/prefect/cli/work_queue.py)
- [src/prefect/client/orchestration/_concurrency_limits/__init__.py](src/prefect/client/orchestration/_concurrency_limits/__init__.py)
- [src/prefect/client/orchestration/_concurrency_limits/client.py](src/prefect/client/orchestration/_concurrency_limits/client.py)
- [src/prefect/concurrency/AGENTS.md](src/prefect/concurrency/AGENTS.md)
- [src/prefect/concurrency/_asyncio.py](src/prefect/concurrency/_asyncio.py)
- [src/prefect/concurrency/_leases.py](src/prefect/concurrency/_leases.py)
- [src/prefect/concurrency/_sync.py](src/prefect/concurrency/_sync.py)
- [src/prefect/concurrency/asyncio.py](src/prefect/concurrency/asyncio.py)
- [src/prefect/concurrency/services.py](src/prefect/concurrency/services.py)
- [src/prefect/concurrency/sync.py](src/prefect/concurrency/sync.py)
- [src/prefect/server/api/collections.py](src/prefect/server/api/collections.py)
- [src/prefect/server/api/collections_data/views/aggregate-worker-metadata.json](src/prefect/server/api/collections_data/views/aggregate-worker-metadata.json)
- [src/prefect/server/api/concurrency_limits_v2.py](src/prefect/server/api/concurrency_limits_v2.py)
- [src/prefect/server/concurrency/lease_storage/__init__.py](src/prefect/server/concurrency/lease_storage/__init__.py)
- [src/prefect/server/concurrency/lease_storage/filesystem.py](src/prefect/server/concurrency/lease_storage/filesystem.py)
- [src/prefect/server/concurrency/lease_storage/memory.py](src/prefect/server/concurrency/lease_storage/memory.py)
- [src/prefect/server/services/repossessor.py](src/prefect/server/services/repossessor.py)
- [src/prefect/server/utilities/leasing.py](src/prefect/server/utilities/leasing.py)
- [src/prefect/workers/utilities.py](src/prefect/workers/utilities.py)
- [tests/cli/test_artifact.py](tests/cli/test_artifact.py)
- [tests/cli/test_global_concurrency_limit.py](tests/cli/test_global_concurrency_limit.py)
- [tests/cli/test_variable.py](tests/cli/test_variable.py)
- [tests/cli/test_work_pool.py](tests/cli/test_work_pool.py)
- [tests/cli/test_work_queues.py](tests/cli/test_work_queues.py)
- [tests/concurrency/test_acquire_concurrency_slots.py](tests/concurrency/test_acquire_concurrency_slots.py)
- [tests/concurrency/test_concurrency_asyncio.py](tests/concurrency/test_concurrency_asyncio.py)
- [tests/concurrency/test_concurrency_slot_acquisition_service.py](tests/concurrency/test_concurrency_slot_acquisition_service.py)
- [tests/concurrency/test_concurrency_slot_acquisition_with_lease_service.py](tests/concurrency/test_concurrency_slot_acquisition_with_lease_service.py)
- [tests/concurrency/test_concurrency_sync.py](tests/concurrency/test_concurrency_sync.py)
- [tests/concurrency/test_leases.py](tests/concurrency/test_leases.py)
- [tests/concurrency/test_raise_on_lease_renewal_failure.py](tests/concurrency/test_raise_on_lease_renewal_failure.py)
- [tests/concurrency/test_release_concurrency_slots.py](tests/concurrency/test_release_concurrency_slots.py)
- [tests/fixtures/collections_registry.py](tests/fixtures/collections_registry.py)
- [tests/server/concurrency/test_filesystem_lease_storage.py](tests/server/concurrency/test_filesystem_lease_storage.py)
- [tests/server/concurrency/test_memory_lease_storage.py](tests/server/concurrency/test_memory_lease_storage.py)
- [tests/server/orchestration/api/test_concurrency_limits_v2.py](tests/server/orchestration/api/test_concurrency_limits_v2.py)
- [tests/workers/test_utilities.py](tests/workers/test_utilities.py)

</details>



The Prefect concurrency management system provides mechanisms to limit the number of simultaneous executions at the task or global level. It ensures that infrastructure resources are not overwhelmed and that external rate limits are respected. The system has evolved from a basic database-backed counter (V1) to a robust, lease-based distributed locking system (V2) that supports both concurrency limits and rate limiting with slot decay.

## Concurrency Architecture

The system is split into a client-side SDK for slot acquisition and a server-side orchestration layer that manages state and lease persistence.

### Logic Flow: Slot Acquisition

The following diagram illustrates the interaction between the client execution engine and the server-side concurrency models.

**Concurrency Acquisition Flow**
```mermaid
sequenceDiagram
    participant U as "User Code (@task)"
    participant C as "Concurrency SDK"
    participant S as "ConcurrencySlotAcquisitionWithLeaseService"
    participant API as "FastAPI Server"
    participant DB as "SQLAlchemy/DB"

    U->>C: "with concurrency('my-limit', occupy=1)"
    C->>S: "acquire_concurrency_slots_with_lease(names, slots, ...)"
    S->>API: "POST /v2/concurrency_limits/acquire"
    API->>DB: "bulk_read_concurrency_limits()"
    DB-->>API: "ConcurrencyLimitV2 Models"
    API->>API: "Check availability & increment active_slots"
    API->>DB: "bulk_increment_active_slots()"
    API-->>S: "200 OK (Lease ID)"
    S-->>C: "Response"
    C->>C: "amaintain_concurrency_lease()"
    C-->>U: "Yield to block"
```

Sources: [src/prefect/concurrency/asyncio.py:23-84](), [src/prefect/concurrency/services.py:90-188](), [src/prefect/server/api/concurrency_limits_v2.py:169-236]()

## Global Concurrency (V2)

The `ConcurrencyLimitV2` model is the primary entity for modern concurrency management. Unlike V1, which was strictly for task runs, V2 is a global system that can be used anywhere in a Prefect workflow.

### Key Components
- **ConcurrencyLimitV2**: The server-side schema and database model representing a named limit. It tracks `active_slots` (currently occupied) and `denied_slots` (requests rejected due to capacity). [src/prefect/server/schemas/core.py:26-30]()
- **Slot Decay**: A feature where acquired slots are automatically released over time at a rate defined by `slot_decay_per_second`. This is primarily used for rate-limiting scenarios. [src/prefect/server/api/concurrency_limits_v2.py:193-196](), [src/prefect/server/models/concurrency_limits_v2.py:53-67]()
- **Lease Mechanism**: When slots are acquired, the server issues a `ResourceLease`. This lease must be renewed periodically by the client; otherwise, the slots are reclaimed by the `Repossessor` service. [src/prefect/concurrency/_leases.py:24-42]()

Sources: [src/prefect/server/api/concurrency_limits_v2.py:38-53](), [src/prefect/server/models/concurrency_limits_v2.py:86-101](), [src/prefect/server/schemas/core.py:26-30]()

## Client APIs (Async and Sync)

Prefect provides both asynchronous and synchronous APIs to interact with concurrency limits. These are typically used via context managers.

### Async API
The `concurrency` context manager in `prefect.concurrency.asyncio` handles the lifecycle of slot acquisition, lease maintenance, and release.

| Function | Purpose |
| :--- | :--- |
| `concurrency(...)` | Async context manager for acquiring and releasing slots. [src/prefect/concurrency/asyncio.py:24-84]() |
| `rate_limit(...)` | Async function to block until slots are available (requires decay). [src/prefect/concurrency/asyncio.py:86-123]() |
| `aacquire_concurrency_slots_with_lease` | Internal async call to the service for lease-based slots. [src/prefect/concurrency/_asyncio.py:136-188]() |

### Sync API
The synchronous counterparts wrap the async implementation using Prefect's internal concurrency utilities to allow usage in standard Python functions.

| Function | Purpose |
| :--- | :--- |
| `concurrency(...)` | Sync context manager for slot management. [src/prefect/concurrency/sync.py:22-81]() |
| `rate_limit(...)` | Sync blocking call for rate limiting. [src/prefect/concurrency/sync.py:83-118]() |

Sources: [src/prefect/concurrency/asyncio.py:24-123](), [src/prefect/concurrency/sync.py:22-118](), [src/prefect/concurrency/_asyncio.py:136-188]()

## Concurrency Services and Slot Acquisition

To prevent "thundering herd" problems where hundreds of tasks hit the API simultaneously for the same limit, the client uses `FutureQueueService` implementations.

### ConcurrencySlotAcquisitionWithLeaseService
This service serializes acquisition attempts for a given set of limit names. It maintains a singleton instance per unique set of names. [src/prefect/concurrency/services.py:90-106]()

**Key Logic:**
1. **Caching**: It uses `_no_limits_cache` to skip API calls for tags that are known to have no associated limits. [src/prefect/concurrency/services.py:142-152]()
2. **Retry Logic**: If the server returns `423 LOCKED`, the service waits for the duration specified in the `Retry-After` header before retrying. [src/prefect/concurrency/services.py:173-187]()
3. **Lease Maintenance**: Once acquired, the service starts a background loop (`amaintain_concurrency_lease`) to keep the lease active. [src/prefect/concurrency/_leases.py:211-220]()

Sources: [src/prefect/concurrency/services.py:90-188](), [src/prefect/concurrency/_leases.py:177-220]()

## Lease Storage Backends

The server supports multiple backends for persisting concurrency leases. The storage backend is determined by the `PREFECT_SERVER_CONCURRENCY_LEASE_STORAGE` setting. [tests/server/orchestration/api/test_concurrency_limits_v2.py:37-43]()

| Backend | Class | Description |
| :--- | :--- | :--- |
| **Memory** | `MemoryConcurrencyLeaseStorage` | Stores leases in an in-memory dictionary. Not suitable for multi-server deployments. [src/prefect/server/concurrency/lease_storage/memory.py:1-20]() |
| **Filesystem** | `ConcurrencyLeaseStorage` | Stores leases as JSON files on disk. Uses atomic write-then-rename patterns to prevent corruption. [src/prefect/server/concurrency/lease_storage/filesystem.py:32-60]() |
| **Redis** | `RedisConcurrencyLeaseStorage` | Provided by the `prefect-redis` integration. Uses Redis for distributed lease management. [src/integrations/prefect-redis/prefect_redis/lease_storage.py:1-20]() |

### Filesystem Implementation Detail
The `ConcurrencyLeaseStorage` in the filesystem implementation uses an "expiration index" (`expirations.json`) to quickly identify which leases have timed out without scanning every individual lease file. [src/prefect/server/concurrency/lease_storage/filesystem.py:81-110]()

Sources: [src/prefect/server/concurrency/lease_storage/filesystem.py:32-193](), [tests/server/orchestration/api/test_concurrency_limits_v2.py:37-43]()

## Repossessor Service

The `Repossessor` is a server-side background service responsible for cleaning up "zombie" slots. If a client crashes and fails to renew its lease, the Repossessor:
1. Identifies expired leases in the storage backend.
2. Decrements the `active_slots` count in the database for the associated `ConcurrencyLimitV2` records.
3. Deletes the expired lease record.

This ensures that concurrency slots are eventually released even if the execution environment fails catastrophically.

Sources: [src/prefect/server/services/repossessor.py:1-50]()

## Event Emission

The concurrency system integrates with Prefect Events to provide observability. Events are emitted when slots are acquired and released.

- `prefect.concurrency-limit.acquired`
- `prefect.concurrency-limit.released`

These events include metadata such as the number of slots acquired, the current limit, and related resource IDs (allowing users to see which tasks are competing for the same limit). [tests/concurrency/test_concurrency_sync.py:82-141]()

Sources: [src/prefect/concurrency/_events.py:1-20](), [tests/concurrency/test_concurrency_sync.py:62-141]()

---

# Page: Integrations

# Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/integrations/prefect-aws/index.mdx](docs/integrations/prefect-aws/index.mdx)
- [docs/integrations/prefect-azure/index.mdx](docs/integrations/prefect-azure/index.mdx)
- [docs/integrations/prefect-bitbucket/index.mdx](docs/integrations/prefect-bitbucket/index.mdx)
- [docs/integrations/prefect-dask/index.mdx](docs/integrations/prefect-dask/index.mdx)
- [docs/integrations/prefect-dbt/index.mdx](docs/integrations/prefect-dbt/index.mdx)
- [docs/integrations/prefect-docker/index.mdx](docs/integrations/prefect-docker/index.mdx)
- [docs/integrations/prefect-email/index.mdx](docs/integrations/prefect-email/index.mdx)
- [docs/integrations/prefect-gcp/gcp-worker-guide.mdx](docs/integrations/prefect-gcp/gcp-worker-guide.mdx)
- [docs/integrations/prefect-gcp/index.mdx](docs/integrations/prefect-gcp/index.mdx)
- [docs/integrations/prefect-github/index.mdx](docs/integrations/prefect-github/index.mdx)
- [docs/integrations/prefect-gitlab/index.mdx](docs/integrations/prefect-gitlab/index.mdx)
- [docs/integrations/prefect-kubernetes/index.mdx](docs/integrations/prefect-kubernetes/index.mdx)
- [docs/integrations/prefect-ray/index.mdx](docs/integrations/prefect-ray/index.mdx)
- [docs/integrations/prefect-shell/index.mdx](docs/integrations/prefect-shell/index.mdx)
- [docs/integrations/prefect-slack/index.mdx](docs/integrations/prefect-slack/index.mdx)
- [docs/integrations/prefect-snowflake/index.mdx](docs/integrations/prefect-snowflake/index.mdx)
- [docs/integrations/prefect-sqlalchemy/index.mdx](docs/integrations/prefect-sqlalchemy/index.mdx)
- [docs/v3/advanced/self-hosted.mdx](docs/v3/advanced/self-hosted.mdx)
- [docs/v3/advanced/server-helm.mdx](docs/v3/advanced/server-helm.mdx)
- [docs/v3/how-to-guides/self-hosted/server-cli.mdx](docs/v3/how-to-guides/self-hosted/server-cli.mdx)
- [src/integrations/prefect-aws/README.md](src/integrations/prefect-aws/README.md)
- [src/integrations/prefect-aws/pyproject.toml](src/integrations/prefect-aws/pyproject.toml)
- [src/integrations/prefect-azure/README.md](src/integrations/prefect-azure/README.md)
- [src/integrations/prefect-azure/prefect_azure/plugins.py](src/integrations/prefect-azure/prefect_azure/plugins.py)
- [src/integrations/prefect-azure/prefect_azure/settings.py](src/integrations/prefect-azure/prefect_azure/settings.py)
- [src/integrations/prefect-azure/pyproject.toml](src/integrations/prefect-azure/pyproject.toml)
- [src/integrations/prefect-azure/tests/test_plugins.py](src/integrations/prefect-azure/tests/test_plugins.py)
- [src/integrations/prefect-bitbucket/pyproject.toml](src/integrations/prefect-bitbucket/pyproject.toml)
- [src/integrations/prefect-dask/prefect_dask/__init__.py](src/integrations/prefect-dask/prefect_dask/__init__.py)
- [src/integrations/prefect-dask/prefect_dask/client.py](src/integrations/prefect-dask/prefect_dask/client.py)
- [src/integrations/prefect-dask/prefect_dask/task_runners.py](src/integrations/prefect-dask/prefect_dask/task_runners.py)
- [src/integrations/prefect-dask/pyproject.toml](src/integrations/prefect-dask/pyproject.toml)
- [src/integrations/prefect-dask/tests/conftest.py](src/integrations/prefect-dask/tests/conftest.py)
- [src/integrations/prefect-dask/tests/test_client.py](src/integrations/prefect-dask/tests/test_client.py)
- [src/integrations/prefect-dask/tests/test_task_runners.py](src/integrations/prefect-dask/tests/test_task_runners.py)
- [src/integrations/prefect-dask/tests/test_utils.py](src/integrations/prefect-dask/tests/test_utils.py)
- [src/integrations/prefect-databricks/pyproject.toml](src/integrations/prefect-databricks/pyproject.toml)
- [src/integrations/prefect-dbt/pyproject.toml](src/integrations/prefect-dbt/pyproject.toml)
- [src/integrations/prefect-docker/pyproject.toml](src/integrations/prefect-docker/pyproject.toml)
- [src/integrations/prefect-email/pyproject.toml](src/integrations/prefect-email/pyproject.toml)
- [src/integrations/prefect-gcp/pyproject.toml](src/integrations/prefect-gcp/pyproject.toml)
- [src/integrations/prefect-github/pyproject.toml](src/integrations/prefect-github/pyproject.toml)
- [src/integrations/prefect-gitlab/pyproject.toml](src/integrations/prefect-gitlab/pyproject.toml)
- [src/integrations/prefect-kubernetes/pyproject.toml](src/integrations/prefect-kubernetes/pyproject.toml)
- [src/integrations/prefect-ray/prefect_ray/task_runners.py](src/integrations/prefect-ray/prefect_ray/task_runners.py)
- [src/integrations/prefect-ray/pyproject.toml](src/integrations/prefect-ray/pyproject.toml)
- [src/integrations/prefect-ray/tests/test_task_runners.py](src/integrations/prefect-ray/tests/test_task_runners.py)
- [src/integrations/prefect-shell/pyproject.toml](src/integrations/prefect-shell/pyproject.toml)
- [src/integrations/prefect-sqlalchemy/pyproject.toml](src/integrations/prefect-sqlalchemy/pyproject.toml)
- [src/integrations/prefect-sqlalchemy/tests/conftest.py](src/integrations/prefect-sqlalchemy/tests/conftest.py)

</details>



Prefect integrations are first-party packages designed to extend the core orchestration engine with support for specific cloud providers, data tools, and infrastructure platforms. These integrations provide pre-built [Blocks](/v3/develop/blocks), [Flows](/v3/develop/write-flows), and [Tasks](/v3/develop/write-tasks) that handle common patterns, authentication, and observability for external systems [docs/integrations/prefect-dbt/index.mdx:6-7]().

The integration ecosystem is organized into two primary categories:
1.  **Cloud Providers**: Infrastructure-heavy integrations for running workloads and managing cloud-native resources.
2.  **Data Tools**: Transformation, compute, and version control integrations for data engineering workflows.

### Integration Architecture

Integrations typically register themselves as collections within the Prefect ecosystem using entry points defined in their respective `pyproject.toml` files [src/integrations/prefect-aws/pyproject.toml:64-68](). This allows the Prefect CLI to discover and register block types from the integration module via commands like `prefect block register -m <module_name>` [docs/integrations/prefect-azure/index.mdx:42-44]().

#### Code Entity Mapping: Integration Structure
The following diagram illustrates how integration packages bridge the gap between high-level cloud services and Prefect's internal abstractions.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["AWS ECS Service"]
        B["Azure Blob Storage"]
        C["dbt Cloud Job"]
    end

    subgraph "Code Entity Space"
        A --> D["prefect_aws.workers.ECSWorker"]
        B --> E["prefect_azure.blob_storage.AzureBlobStorageCredentials"]
        C --> F["prefect_dbt.cloud.jobs.DbtCloudJob"]

        D -.-> G["prefect.client.schemas.objects.WorkPool"]
        E -.-> H["prefect.blocks.core.Block"]
        F -.-> H
    end
```
**Sources:** [src/integrations/prefect-aws/pyproject.toml:6-7](), [docs/integrations/prefect-azure/index.mdx:53-55](), [docs/integrations/prefect-dbt/index.mdx:57-58]()

---

## Cloud Provider Integrations

Cloud integrations provide the infrastructure necessary to execute flows in managed environments. They often include specialized **Workers** for container orchestration and **Blocks** for storage and secret management.

*   **AWS**: Includes support for `ECSWorker` infrastructure, `S3Bucket` storage, and `AwsSecret` management via Secrets Manager [docs/integrations/prefect-aws/index.mdx:191-198](). It also supports experimental RDS IAM authentication [docs/integrations/prefect-aws/index.mdx:133-135]().
*   **GCP**: Supports execution on **Cloud Run** and **Vertex AI**, along with `GcsBucket` for storage and `BigQueryWarehouse` for data operations [docs/integrations/prefect-gcp/index.mdx:6-8]().
*   **Azure**: Provides `Azure Container Instance` (ACI) support and `Azure Blob Storage` integration [src/integrations/prefect-azure/pyproject.toml:25-33](). Includes experimental Managed Identity authentication for PostgreSQL [docs/integrations/prefect-azure/index.mdx:132-134]().
*   **Kubernetes**: Features a dedicated `KubernetesWorker` and support for `kopf`-based operators to manage pod lifecycles [src/integrations/prefect-kubernetes/pyproject.toml:6-14]().
*   **Docker**: Provides `DockerWorker` for running flow runs in Docker containers [src/integrations/prefect-docker/pyproject.toml:25]().

For details, see [Cloud Provider Integrations](#8.1).

---

## Data Tool Integrations

Data tool integrations focus on the "middle" of the pipeline: compute, transformation, and code management.

### Compute and Transformation
These integrations allow Prefect to offload heavy computation to specialized engines or trigger transformation jobs in dedicated platforms.

| Integration | Primary Code Entities | Purpose |
| :--- | :--- | :--- |
| **dbt** | `PrefectDbtRunner`, `PrefectDbtOrchestrator` | Execute dbt Core with node-level observability or trigger dbt Cloud [docs/integrations/prefect-dbt/index.mdx:46-51](). |
| **Ray** | `RayTaskRunner` | Distribute tasks across a Ray cluster for parallel execution [src/integrations/prefect-ray/prefect_ray/task_runners.py:165-167](). |
| **Dask** | `DaskTaskRunner` | Use `dask.distributed` to scale tasks across multiple machines [src/integrations/prefect-dask/prefect_dask/task_runners.py:152-155](). |
| **Snowflake** | `SnowflakeWorker`, `SnowflakeWarehouse` | Orchestrate tasks on Snowflake's Snowpark Container Services and manage data in Snowflake warehouses [docs/integrations/prefect-snowflake/index.mdx:6-8](). |
| **Databricks** | `DatabricksJob` | Trigger and monitor Databricks jobs [docs/integrations/prefect-databricks/index.mdx:6-8](). |

### Version Control and Storage
Integrations for Git providers allow Prefect to pull flow code directly from repositories during deployment execution.

*   **GitHub/GitLab/Bitbucket**: Provide `Credentials` and `Repository` blocks (e.g., `GitHubRepository`) to handle private repository authentication and directory fetching [docs/integrations/prefect-bitbucket/index.mdx:116-125]().

#### Code Entity Mapping: Task Runners
This diagram shows how specific task runners implement the base `TaskRunner` interface to interact with external compute clusters.

```mermaid
graph LR
    subgraph "Core Engine"
        TR["prefect.task_runners.TaskRunner"]
    end

    subgraph "Integrations"
        RTR["prefect_ray.task_runners.RayTaskRunner"]
        DTR["prefect_dask.task_runners.DaskTaskRunner"]
    end

    RTR -- "inherits from" --> TR
    DTR -- "inherits from" --> TR

    RTR -- "submits to" --> RC["ray.init() / ray://"]
    DTR -- "submits to" --> DC["distributed.Client"]
```
**Sources:** [src/integrations/prefect-ray/prefect_ray/task_runners.py:165-167](), [src/integrations/prefect-dask/prefect_dask/task_runners.py:152-155]()

For details, see [Data Tool Integrations](#8.2).

---

# Page: Cloud Provider Integrations

# Cloud Provider Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plans/completed/2026-03-25-buildkit-support.md](plans/completed/2026-03-25-buildkit-support.md)
- [src/integrations/prefect-aws/prefect_aws/assume_role_parameters.py](src/integrations/prefect-aws/prefect_aws/assume_role_parameters.py)
- [src/integrations/prefect-aws/prefect_aws/batch.py](src/integrations/prefect-aws/prefect_aws/batch.py)
- [src/integrations/prefect-aws/prefect_aws/client_parameters.py](src/integrations/prefect-aws/prefect_aws/client_parameters.py)
- [src/integrations/prefect-aws/prefect_aws/client_waiter.py](src/integrations/prefect-aws/prefect_aws/client_waiter.py)
- [src/integrations/prefect-aws/prefect_aws/credentials.py](src/integrations/prefect-aws/prefect_aws/credentials.py)
- [src/integrations/prefect-aws/prefect_aws/deployments/steps.py](src/integrations/prefect-aws/prefect_aws/deployments/steps.py)
- [src/integrations/prefect-aws/prefect_aws/glue_job.py](src/integrations/prefect-aws/prefect_aws/glue_job.py)
- [src/integrations/prefect-aws/prefect_aws/lambda_function.py](src/integrations/prefect-aws/prefect_aws/lambda_function.py)
- [src/integrations/prefect-aws/prefect_aws/observers/diagnostics.py](src/integrations/prefect-aws/prefect_aws/observers/diagnostics.py)
- [src/integrations/prefect-aws/prefect_aws/observers/ecs.py](src/integrations/prefect-aws/prefect_aws/observers/ecs.py)
- [src/integrations/prefect-aws/prefect_aws/s3.py](src/integrations/prefect-aws/prefect_aws/s3.py)
- [src/integrations/prefect-aws/prefect_aws/secrets_manager.py](src/integrations/prefect-aws/prefect_aws/secrets_manager.py)
- [src/integrations/prefect-aws/prefect_aws/settings.py](src/integrations/prefect-aws/prefect_aws/settings.py)
- [src/integrations/prefect-aws/prefect_aws/workers/ecs_worker.py](src/integrations/prefect-aws/prefect_aws/workers/ecs_worker.py)
- [src/integrations/prefect-aws/tests/cli/test_ecs_worker.py](src/integrations/prefect-aws/tests/cli/test_ecs_worker.py)
- [src/integrations/prefect-aws/tests/conftest.py](src/integrations/prefect-aws/tests/conftest.py)
- [src/integrations/prefect-aws/tests/deployments/test_steps.py](src/integrations/prefect-aws/tests/deployments/test_steps.py)
- [src/integrations/prefect-aws/tests/observers/test_diagnostics.py](src/integrations/prefect-aws/tests/observers/test_diagnostics.py)
- [src/integrations/prefect-aws/tests/observers/test_ecs_observer.py](src/integrations/prefect-aws/tests/observers/test_ecs_observer.py)
- [src/integrations/prefect-aws/tests/observers/test_ecs_observer_crash.py](src/integrations/prefect-aws/tests/observers/test_ecs_observer_crash.py)
- [src/integrations/prefect-aws/tests/test_assume_role_parameters.py](src/integrations/prefect-aws/tests/test_assume_role_parameters.py)
- [src/integrations/prefect-aws/tests/test_batch.py](src/integrations/prefect-aws/tests/test_batch.py)
- [src/integrations/prefect-aws/tests/test_client_parameters.py](src/integrations/prefect-aws/tests/test_client_parameters.py)
- [src/integrations/prefect-aws/tests/test_client_waiter.py](src/integrations/prefect-aws/tests/test_client_waiter.py)
- [src/integrations/prefect-aws/tests/test_credentials.py](src/integrations/prefect-aws/tests/test_credentials.py)
- [src/integrations/prefect-aws/tests/test_glue_job.py](src/integrations/prefect-aws/tests/test_glue_job.py)
- [src/integrations/prefect-aws/tests/test_lambda_function.py](src/integrations/prefect-aws/tests/test_lambda_function.py)
- [src/integrations/prefect-aws/tests/test_s3.py](src/integrations/prefect-aws/tests/test_s3.py)
- [src/integrations/prefect-aws/tests/test_secrets_manager.py](src/integrations/prefect-aws/tests/test_secrets_manager.py)
- [src/integrations/prefect-aws/tests/workers/test_ecs_worker.py](src/integrations/prefect-aws/tests/workers/test_ecs_worker.py)
- [src/integrations/prefect-azure/prefect_azure/workers/container_instance.py](src/integrations/prefect-azure/prefect_azure/workers/container_instance.py)
- [src/integrations/prefect-azure/tests/test_aci_worker.py](src/integrations/prefect-azure/tests/test_aci_worker.py)
- [src/integrations/prefect-docker/prefect_docker/deployments/steps.py](src/integrations/prefect-docker/prefect_docker/deployments/steps.py)
- [src/integrations/prefect-docker/prefect_docker/worker.py](src/integrations/prefect-docker/prefect_docker/worker.py)
- [src/integrations/prefect-docker/tests/conftest.py](src/integrations/prefect-docker/tests/conftest.py)
- [src/integrations/prefect-docker/tests/deployments/test_steps.py](src/integrations/prefect-docker/tests/deployments/test_steps.py)
- [src/integrations/prefect-docker/tests/test_worker.py](src/integrations/prefect-docker/tests/test_worker.py)
- [src/integrations/prefect-gcp/prefect_gcp/__init__.py](src/integrations/prefect-gcp/prefect_gcp/__init__.py)
- [src/integrations/prefect-gcp/prefect_gcp/models/cloud_run_v2.py](src/integrations/prefect-gcp/prefect_gcp/models/cloud_run_v2.py)
- [src/integrations/prefect-gcp/prefect_gcp/settings.py](src/integrations/prefect-gcp/prefect_gcp/settings.py)
- [src/integrations/prefect-gcp/prefect_gcp/utilities.py](src/integrations/prefect-gcp/prefect_gcp/utilities.py)
- [src/integrations/prefect-gcp/prefect_gcp/workers/cloud_run.py](src/integrations/prefect-gcp/prefect_gcp/workers/cloud_run.py)
- [src/integrations/prefect-gcp/prefect_gcp/workers/cloud_run_v2.py](src/integrations/prefect-gcp/prefect_gcp/workers/cloud_run_v2.py)
- [src/integrations/prefect-gcp/prefect_gcp/workers/vertex.py](src/integrations/prefect-gcp/prefect_gcp/workers/vertex.py)
- [src/integrations/prefect-gcp/tests/test_cloud_run_v2.py](src/integrations/prefect-gcp/tests/test_cloud_run_v2.py)
- [src/integrations/prefect-gcp/tests/test_cloud_run_worker.py](src/integrations/prefect-gcp/tests/test_cloud_run_worker.py)
- [src/integrations/prefect-gcp/tests/test_cloud_run_worker_v2.py](src/integrations/prefect-gcp/tests/test_cloud_run_worker_v2.py)
- [src/integrations/prefect-gcp/tests/test_cloud_run_worker_v2_filtering.py](src/integrations/prefect-gcp/tests/test_cloud_run_worker_v2_filtering.py)
- [src/integrations/prefect-gcp/tests/test_deprecation.py](src/integrations/prefect-gcp/tests/test_deprecation.py)
- [src/integrations/prefect-gcp/tests/test_settings.py](src/integrations/prefect-gcp/tests/test_settings.py)
- [src/integrations/prefect-gcp/tests/test_utilities.py](src/integrations/prefect-gcp/tests/test_utilities.py)
- [src/integrations/prefect-gcp/tests/test_vertex_worker.py](src/integrations/prefect-gcp/tests/test_vertex_worker.py)
- [src/integrations/prefect-kubernetes/README.md](src/integrations/prefect-kubernetes/README.md)
- [src/integrations/prefect-kubernetes/integration_tests/src/prefect_kubernetes_integration_tests/test_crash_detection.py](src/integrations/prefect-kubernetes/integration_tests/src/prefect_kubernetes_integration_tests/test_crash_detection.py)
- [src/integrations/prefect-kubernetes/integration_tests/src/prefect_kubernetes_integration_tests/test_events.py](src/integrations/prefect-kubernetes/integration_tests/src/prefect_kubernetes_integration_tests/test_events.py)
- [src/integrations/prefect-kubernetes/integration_tests/src/prefect_kubernetes_integration_tests/test_eviction.py](src/integrations/prefect-kubernetes/integration_tests/src/prefect_kubernetes_integration_tests/test_eviction.py)
- [src/integrations/prefect-kubernetes/integration_tests/src/prefect_kubernetes_integration_tests/test_filtering.py](src/integrations/prefect-kubernetes/integration_tests/src/prefect_kubernetes_integration_tests/test_filtering.py)
- [src/integrations/prefect-kubernetes/integration_tests/src/prefect_kubernetes_integration_tests/test_jobs.py](src/integrations/prefect-kubernetes/integration_tests/src/prefect_kubernetes_integration_tests/test_jobs.py)
- [src/integrations/prefect-kubernetes/integration_tests/src/prefect_kubernetes_integration_tests/test_suspend.py](src/integrations/prefect-kubernetes/integration_tests/src/prefect_kubernetes_integration_tests/test_suspend.py)
- [src/integrations/prefect-kubernetes/prefect_kubernetes/credentials.py](src/integrations/prefect-kubernetes/prefect_kubernetes/credentials.py)
- [src/integrations/prefect-kubernetes/prefect_kubernetes/diagnostics.py](src/integrations/prefect-kubernetes/prefect_kubernetes/diagnostics.py)
- [src/integrations/prefect-kubernetes/prefect_kubernetes/flows.py](src/integrations/prefect-kubernetes/prefect_kubernetes/flows.py)
- [src/integrations/prefect-kubernetes/prefect_kubernetes/jobs.py](src/integrations/prefect-kubernetes/prefect_kubernetes/jobs.py)
- [src/integrations/prefect-kubernetes/prefect_kubernetes/observer.py](src/integrations/prefect-kubernetes/prefect_kubernetes/observer.py)
- [src/integrations/prefect-kubernetes/prefect_kubernetes/settings.py](src/integrations/prefect-kubernetes/prefect_kubernetes/settings.py)
- [src/integrations/prefect-kubernetes/prefect_kubernetes/utilities.py](src/integrations/prefect-kubernetes/prefect_kubernetes/utilities.py)
- [src/integrations/prefect-kubernetes/prefect_kubernetes/worker.py](src/integrations/prefect-kubernetes/prefect_kubernetes/worker.py)
- [src/integrations/prefect-kubernetes/tests/conftest.py](src/integrations/prefect-kubernetes/tests/conftest.py)
- [src/integrations/prefect-kubernetes/tests/test_async_dispatch.py](src/integrations/prefect-kubernetes/tests/test_async_dispatch.py)
- [src/integrations/prefect-kubernetes/tests/test_credentials.py](src/integrations/prefect-kubernetes/tests/test_credentials.py)
- [src/integrations/prefect-kubernetes/tests/test_diagnostics.py](src/integrations/prefect-kubernetes/tests/test_diagnostics.py)
- [src/integrations/prefect-kubernetes/tests/test_flows.py](src/integrations/prefect-kubernetes/tests/test_flows.py)
- [src/integrations/prefect-kubernetes/tests/test_jobs.py](src/integrations/prefect-kubernetes/tests/test_jobs.py)
- [src/integrations/prefect-kubernetes/tests/test_observer.py](src/integrations/prefect-kubernetes/tests/test_observer.py)
- [src/integrations/prefect-kubernetes/tests/test_settings.py](src/integrations/prefect-kubernetes/tests/test_settings.py)
- [src/integrations/prefect-kubernetes/tests/test_utilities.py](src/integrations/prefect-kubernetes/tests/test_utilities.py)
- [src/integrations/prefect-kubernetes/tests/test_worker.py](src/integrations/prefect-kubernetes/tests/test_worker.py)
- [src/prefect/_internal/installation.py](src/prefect/_internal/installation.py)
- [src/prefect/_internal/lazy.py](src/prefect/_internal/lazy.py)
- [src/prefect/docker/__init__.py](src/prefect/docker/__init__.py)
- [src/prefect/docker/_buildx.py](src/prefect/docker/_buildx.py)
- [src/prefect/docker/docker_image.py](src/prefect/docker/docker_image.py)
- [src/prefect/infrastructure/provisioners/__init__.py](src/prefect/infrastructure/provisioners/__init__.py)
- [src/prefect/infrastructure/provisioners/cloud_run.py](src/prefect/infrastructure/provisioners/cloud_run.py)
- [src/prefect/infrastructure/provisioners/coiled.py](src/prefect/infrastructure/provisioners/coiled.py)
- [src/prefect/infrastructure/provisioners/container_instance.py](src/prefect/infrastructure/provisioners/container_instance.py)
- [src/prefect/infrastructure/provisioners/ecs.py](src/prefect/infrastructure/provisioners/ecs.py)
- [src/prefect/infrastructure/provisioners/modal.py](src/prefect/infrastructure/provisioners/modal.py)
- [tests/_internal/test_installation.py](tests/_internal/test_installation.py)
- [tests/_internal/test_lazy.py](tests/_internal/test_lazy.py)
- [tests/docker/test_buildx.py](tests/docker/test_buildx.py)
- [tests/docker/test_docker_image.py](tests/docker/test_docker_image.py)
- [tests/docker/test_public_api.py](tests/docker/test_public_api.py)
- [tests/infrastructure/provisioners/test_cloud_run.py](tests/infrastructure/provisioners/test_cloud_run.py)
- [tests/infrastructure/provisioners/test_cloud_run_v2.py](tests/infrastructure/provisioners/test_cloud_run_v2.py)
- [tests/infrastructure/provisioners/test_coiled.py](tests/infrastructure/provisioners/test_coiled.py)
- [tests/infrastructure/provisioners/test_container_instance.py](tests/infrastructure/provisioners/test_container_instance.py)
- [tests/infrastructure/provisioners/test_ecs.py](tests/infrastructure/provisioners/test_ecs.py)
- [tests/infrastructure/provisioners/test_modal.py](tests/infrastructure/provisioners/test_modal.py)

</details>



Prefect integrates with major cloud providers (AWS, GCP, Azure) and container orchestration platforms (Kubernetes, Docker) to provide scalable infrastructure for workflow execution. These integrations are primarily implemented through the **Worker** abstraction, which polls for scheduled flow runs and provisions the necessary infrastructure to execute them.

## Base Worker Architecture

All cloud integrations extend the `BaseWorker` class, which defines the standard lifecycle for interacting with Prefect's orchestration engine.

### Key Components

| Class | Role |
| :--- | :--- |
| `BaseWorker` | Abstract base class for all workers. Handles polling, state updates, and heartbeat management [src/prefect/workers/base.py:734-754](). |
| `BaseJobConfiguration` | Defines the schema for job-specific settings (e.g., CPU, Memory, Image) [src/prefect/workers/base.py:116-144](). |
| `BaseVariables` | Template variables used to populate job configurations from Work Pool defaults [src/prefect/workers/base.py:273-281](). |

### Data Flow: Work Pool to Infrastructure

The following diagram illustrates how a worker translates a Flow Run into cloud-native infrastructure using job templates.

**Worker Infrastructure Provisioning Flow**

```mermaid
graph TD
    subgraph "Prefect_Cloud_Server"
        WP["WorkPool (Base Job Template)"]
        FR["FlowRun (Scheduled)"]
    end

    subgraph "Worker_Process"
        BW["BaseWorker.get_and_submit_flow_runs()"]
        CONF["BaseJobConfiguration.from_template_and_values()"]
        RUN["Worker.run()"]
    end

    subgraph "Cloud_Provider"
        INFRA["Infrastructure (ECS Task / K8s Job / etc.)"]
    end

    FR --> BW
    WP --> CONF
    BW --> CONF
    CONF --> RUN
    RUN --> INFRA
```
**Sources:** [src/prefect/workers/base.py:179-184](), [src/prefect/workers/base.py:848-860]().

---

## Amazon Web Services (AWS)

The AWS integration, primarily located in `prefect-aws`, supports running flows on Elastic Container Service (ECS).

### ECS Worker
The `ECSWorker` executes flow runs as ECS Tasks, typically using the **AWS Fargate** launch type [src/integrations/prefect-aws/prefect_aws/workers/ecs_worker.py:23-26]().

*   **Task Definitions**: The worker can either register a new task definition per run or use an existing ARN. It uses `DEFAULT_TASK_DEFINITION_TEMPLATE` for registration [src/integrations/prefect-aws/prefect_aws/workers/ecs_worker.py:121-129]().
*   **Caching**: To reduce AWS API overhead, the worker caches task definitions for deployments in `_TASK_DEFINITION_CACHE` [src/integrations/prefect-aws/prefect_aws/workers/ecs_worker.py:150-150]().
*   **Networking**: Automatically infers subnets from the default VPC if not provided [src/integrations/prefect-aws/prefect_aws/workers/ecs_worker.py:25-27]().

### Supporting AWS Services
*   **S3**: Implemented via `S3Bucket` blocks for remote storage of flow code and results [src/integrations/prefect-aws/prefect_aws/s3.py]().
*   **Secrets Manager**: Integration for secure retrieval of environment variables via `SecretsManager` blocks [src/integrations/prefect-aws/prefect_aws/secrets_manager.py]().
*   **ECS Observer**: Monitors ECS task state changes and replicates them to Prefect Events [src/integrations/prefect-aws/prefect_aws/observers/ecs.py:58-64]().

**Sources:** [src/integrations/prefect-aws/prefect_aws/workers/ecs_worker.py:48-95](), [src/integrations/prefect-aws/prefect_aws/s3.py:1-20](), [src/integrations/prefect-aws/prefect_aws/observers/ecs.py:58-64]().

---

## Google Cloud Platform (GCP)

The `prefect-gcp` integration provides workers for serverless execution and specialized AI workloads.

### Cloud Run v2 Worker
The `CloudRunWorkerV2` provisions Google Cloud Run Jobs [src/integrations/prefect-gcp/prefect_gcp/workers/cloud_run_v2.py:101-107]().

*   **Job Body**: Uses a flexible `job_body` template that allows users to customize the underlying GCP Cloud Run Job specification [src/integrations/prefect-gcp/prefect_gcp/workers/cloud_run_v2.py:161-193]().
*   **Credentials**: Utilizes `GcpCredentials` blocks for authentication [src/integrations/prefect-gcp/prefect_gcp/workers/cloud_run_v2.py:220-222]().
*   **Transient Error Handling**: Implements `_is_transient_http_error` to retry on 429, 500, and 503 statuses [src/integrations/prefect-gcp/prefect_gcp/workers/cloud_run_v2.py:77-80]().

### Vertex AI Worker
For machine learning workflows, the `VertexAIWorker` (found in `prefect_gcp.workers.vertex`) submits flow runs as Vertex AI Custom Jobs.

**Sources:** [src/integrations/prefect-gcp/prefect_gcp/workers/cloud_run_v2.py:161-193](), [src/integrations/prefect-gcp/prefect_gcp/workers/cloud_run_v2.py:59-80]().

---

## Azure

The `prefect-azure` integration provides a worker for running flows on Azure Container Instances.

### Azure Container Instance Worker
The `ContainerInstanceWorker` executes flow runs as Azure Container Instances.

*   **Job Configuration**: The `ContainerInstanceWorkerJobConfiguration` defines settings such as `resource_group_name`, `container_name`, `image`, `cpu`, and `memory` [src/integrations/prefect-azure/prefect_azure/workers/container_instance.py:109-110]().
*   **Resource Management**: The worker handles the creation and deletion of container groups in Azure [src/integrations/prefect-azure/prefect_azure/workers/container_instance.py:300-301]().

**Sources:** [src/integrations/prefect-azure/prefect_azure/workers/container_instance.py:109-110](), [src/integrations/prefect-azure/prefect_azure/workers/container_instance.py:300-301]().

---

## Kubernetes

The Kubernetes integration is the most robust, featuring active observation and diagnostic capabilities.

### Kubernetes Worker
The `KubernetesWorker` creates a `V1Job` for each flow run [src/integrations/prefect-kubernetes/prefect_kubernetes/worker.py:3-12]().

*   **Manifest Templating**: Uses `_get_default_job_manifest_template` which supports placeholders like `{{ image }}`, `{{ command }}`, and `{{ cpu_limit }}` [src/integrations/prefect-kubernetes/prefect_kubernetes/worker.py:178-220]().
*   **Secret Management**: Can automatically create Kubernetes secrets for Prefect API keys if `PREFECT_INTEGRATIONS_KUBERNETES_WORKER_CREATE_SECRET_FOR_API_KEY` is set [src/integrations/prefect-kubernetes/prefect_kubernetes/worker.py:14-22]().

### Kubernetes Observer
The Kubernetes integration includes an **Observer** (using the `kopf` framework) that monitors the cluster for pod events [src/integrations/prefect-kubernetes/prefect_kubernetes/observer.py:14-20]().

*   **State Reconciliation**: Uses `_replicate_pod_event` to sync pod phases (Pending, Running, Succeeded, Failed) with Prefect [src/integrations/prefect-kubernetes/prefect_kubernetes/observer.py:141-160]().
*   **Diagnostics**: Provides `diagnose_k8s_pod` to extract logs and events from failing pods for better debugging in the Prefect UI [src/integrations/prefect-kubernetes/prefect_kubernetes/observer.py:37-38]().
*   **Eviction Handling**: The observer detects pod evictions and marks the corresponding flow run as `Crashed` [src/integrations/prefect-kubernetes/prefect_kubernetes/observer.py:34-35]().

**Sources:** [src/integrations/prefect-kubernetes/prefect_kubernetes/worker.py:178-220](), [src/integrations/prefect-kubernetes/prefect_kubernetes/observer.py:141-160](), [src/integrations/prefect-kubernetes/prefect_kubernetes/observer.py:34-35]().

---

## Infrastructure Provisioners

Provisioners are utility classes that automate the setup of cloud infrastructure required for a specific Work Pool type.

| Provisioner | Target Service | Implementation File |
| :--- | :--- | :--- |
| `ElasticContainerServicePushProvisioner` | AWS ECS / Fargate | [src/prefect/infrastructure/provisioners/ecs.py]() |
| `GCPCloudRunPushProvisioner` | GCP Cloud Run | [src/prefect/infrastructure/provisioners/cloud_run.py]() |
| `AzureContainerInstancePushProvisioner` | Azure Container Instances | [src/prefect/infrastructure/provisioners/container_instance.py]() |

Provisioners manage resources like `VpcResource`, `ClusterResource`, and `ExecutionRoleResource` during the `prefect work-pool create --provision-infra` flow [src/prefect/infrastructure/provisioners/ecs.py]().

**Sources:** [src/prefect/infrastructure/provisioners/__init__.py](), [tests/infrastructure/provisioners/test_ecs.py:14-24]().

---

## Docker Integration

The `DockerWorker` executes flow runs in isolated Docker containers on a host with a Docker daemon [src/integrations/prefect-docker/prefect_docker/worker.py:2-8]().

### Implementation Details
*   **DockerClient**: Uses the `docker-py` library via `docker.from_env()` to communicate with the engine [src/integrations/prefect-docker/prefect_docker/worker.py:39-42]().
*   **Network Management**: Supports custom `networks` and `network_mode` (e.g., "host") [src/integrations/prefect-docker/prefect_docker/worker.py:158-168]().
*   **Auto-Cleanup**: The `auto_remove` flag ensures containers are deleted immediately after the flow execution completes [src/integrations/prefect-docker/prefect_docker/worker.py:169-172]().

**Entity Mapping: Docker Worker**

```mermaid
classDiagram
    class DockerWorker {
        +run(flow_run: FlowRun, configuration: DockerWorkerJobConfiguration)
        +_initiate_run(flow_run, configuration)
    }
    class DockerWorkerJobConfiguration {
        +image: str
        +volumes: list[VolumeStr]
        +networks: list[str]
        +auto_remove: bool
    }
    class DockerClient {
        +containers.create()
        +containers.get()
    }

    DockerWorker ..> DockerWorkerJobConfiguration : uses
    DockerWorker ..> DockerClient : interacts with via docker-py
```
**Sources:** [src/integrations/prefect-docker/prefect_docker/worker.py:107-142](), [src/integrations/prefect-docker/prefect_docker/worker.py:143-178]().

---

# Page: Data Tool Integrations

# Data Tool Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/dbt-benchmarks.yaml](.github/workflows/dbt-benchmarks.yaml)
- [docs/contribute/contribute-integrations.mdx](docs/contribute/contribute-integrations.mdx)
- [docs/integrations/prefect-databricks/api-ref/prefect_databricks-credentials.mdx](docs/integrations/prefect-databricks/api-ref/prefect_databricks-credentials.mdx)
- [docs/integrations/prefect-databricks/api-ref/prefect_databricks-flows.mdx](docs/integrations/prefect-databricks/api-ref/prefect_databricks-flows.mdx)
- [docs/integrations/prefect-databricks/api-ref/prefect_databricks-jobs.mdx](docs/integrations/prefect-databricks/api-ref/prefect_databricks-jobs.mdx)
- [docs/integrations/prefect-databricks/api-ref/prefect_databricks-rest.mdx](docs/integrations/prefect-databricks/api-ref/prefect_databricks-rest.mdx)
- [docs/integrations/prefect-databricks/index.mdx](docs/integrations/prefect-databricks/index.mdx)
- [docs/v3/get-started/whats-new-prefect-3.mdx](docs/v3/get-started/whats-new-prefect-3.mdx)
- [docs/v3/release-notes/integrations/prefect-databricks.mdx](docs/v3/release-notes/integrations/prefect-databricks.mdx)
- [plans/2025-01-31-per-node-dbt-orchestration.md](plans/2025-01-31-per-node-dbt-orchestration.md)
- [scripts/generate_integration_package_tests_matrix.py](scripts/generate_integration_package_tests_matrix.py)
- [src/integrations/prefect-aws/pyproject.toml](src/integrations/prefect-aws/pyproject.toml)
- [src/integrations/prefect-azure/pyproject.toml](src/integrations/prefect-azure/pyproject.toml)
- [src/integrations/prefect-bitbucket/prefect_bitbucket/credentials.py](src/integrations/prefect-bitbucket/prefect_bitbucket/credentials.py)
- [src/integrations/prefect-bitbucket/prefect_bitbucket/repository.py](src/integrations/prefect-bitbucket/prefect_bitbucket/repository.py)
- [src/integrations/prefect-bitbucket/pyproject.toml](src/integrations/prefect-bitbucket/pyproject.toml)
- [src/integrations/prefect-bitbucket/tests/test_credentials.py](src/integrations/prefect-bitbucket/tests/test_credentials.py)
- [src/integrations/prefect-bitbucket/tests/test_repository.py](src/integrations/prefect-bitbucket/tests/test_repository.py)
- [src/integrations/prefect-dask/prefect_dask/__init__.py](src/integrations/prefect-dask/prefect_dask/__init__.py)
- [src/integrations/prefect-dask/prefect_dask/client.py](src/integrations/prefect-dask/prefect_dask/client.py)
- [src/integrations/prefect-dask/prefect_dask/task_runners.py](src/integrations/prefect-dask/prefect_dask/task_runners.py)
- [src/integrations/prefect-dask/pyproject.toml](src/integrations/prefect-dask/pyproject.toml)
- [src/integrations/prefect-dask/tests/conftest.py](src/integrations/prefect-dask/tests/conftest.py)
- [src/integrations/prefect-dask/tests/test_client.py](src/integrations/prefect-dask/tests/test_client.py)
- [src/integrations/prefect-dask/tests/test_task_runners.py](src/integrations/prefect-dask/tests/test_task_runners.py)
- [src/integrations/prefect-dask/tests/test_utils.py](src/integrations/prefect-dask/tests/test_utils.py)
- [src/integrations/prefect-databricks/justfile](src/integrations/prefect-databricks/justfile)
- [src/integrations/prefect-databricks/prefect_databricks/credentials.py](src/integrations/prefect-databricks/prefect_databricks/credentials.py)
- [src/integrations/prefect-databricks/prefect_databricks/flows.py](src/integrations/prefect-databricks/prefect_databricks/flows.py)
- [src/integrations/prefect-databricks/prefect_databricks/jobs.py](src/integrations/prefect-databricks/prefect_databricks/jobs.py)
- [src/integrations/prefect-databricks/prefect_databricks/models/jobs.py](src/integrations/prefect-databricks/prefect_databricks/models/jobs.py)
- [src/integrations/prefect-databricks/prefect_databricks/rest.py](src/integrations/prefect-databricks/prefect_databricks/rest.py)
- [src/integrations/prefect-databricks/prefect_databricks/schemas/jobs-2.1-aws.yaml](src/integrations/prefect-databricks/prefect_databricks/schemas/jobs-2.1-aws.yaml)
- [src/integrations/prefect-databricks/prefect_databricks/schemas/original/jobs-2.1-aws.yaml](src/integrations/prefect-databricks/prefect_databricks/schemas/original/jobs-2.1-aws.yaml)
- [src/integrations/prefect-databricks/pyproject.toml](src/integrations/prefect-databricks/pyproject.toml)
- [src/integrations/prefect-databricks/tests/test_credentials.py](src/integrations/prefect-databricks/tests/test_credentials.py)
- [src/integrations/prefect-databricks/tests/test_flows.py](src/integrations/prefect-databricks/tests/test_flows.py)
- [src/integrations/prefect-databricks/tests/test_rest.py](src/integrations/prefect-databricks/tests/test_rest.py)
- [src/integrations/prefect-dbt/benches/bench_orchestrator.py](src/integrations/prefect-dbt/benches/bench_orchestrator.py)
- [src/integrations/prefect-dbt/prefect_dbt/cli/commands.py](src/integrations/prefect-dbt/prefect_dbt/cli/commands.py)
- [src/integrations/prefect-dbt/prefect_dbt/cli/configs/base.py](src/integrations/prefect-dbt/prefect_dbt/cli/configs/base.py)
- [src/integrations/prefect-dbt/prefect_dbt/cli/configs/bigquery.py](src/integrations/prefect-dbt/prefect_dbt/cli/configs/bigquery.py)
- [src/integrations/prefect-dbt/prefect_dbt/cli/configs/postgres.py](src/integrations/prefect-dbt/prefect_dbt/cli/configs/postgres.py)
- [src/integrations/prefect-dbt/prefect_dbt/cli/configs/snowflake.py](src/integrations/prefect-dbt/prefect_dbt/cli/configs/snowflake.py)
- [src/integrations/prefect-dbt/prefect_dbt/cli/credentials.py](src/integrations/prefect-dbt/prefect_dbt/cli/credentials.py)
- [src/integrations/prefect-dbt/prefect_dbt/cloud/__init__.py](src/integrations/prefect-dbt/prefect_dbt/cloud/__init__.py)
- [src/integrations/prefect-dbt/prefect_dbt/cloud/_executor.py](src/integrations/prefect-dbt/prefect_dbt/cloud/_executor.py)
- [src/integrations/prefect-dbt/prefect_dbt/cloud/clients.py](src/integrations/prefect-dbt/prefect_dbt/cloud/clients.py)
- [src/integrations/prefect-dbt/prefect_dbt/cloud/credentials.py](src/integrations/prefect-dbt/prefect_dbt/cloud/credentials.py)
- [src/integrations/prefect-dbt/prefect_dbt/cloud/exceptions.py](src/integrations/prefect-dbt/prefect_dbt/cloud/exceptions.py)
- [src/integrations/prefect-dbt/prefect_dbt/cloud/jobs.py](src/integrations/prefect-dbt/prefect_dbt/cloud/jobs.py)
- [src/integrations/prefect-dbt/prefect_dbt/cloud/models.py](src/integrations/prefect-dbt/prefect_dbt/cloud/models.py)
- [src/integrations/prefect-dbt/prefect_dbt/cloud/runs.py](src/integrations/prefect-dbt/prefect_dbt/cloud/runs.py)
- [src/integrations/prefect-dbt/prefect_dbt/cloud/utils.py](src/integrations/prefect-dbt/prefect_dbt/cloud/utils.py)
- [src/integrations/prefect-dbt/prefect_dbt/core/_artifacts.py](src/integrations/prefect-dbt/prefect_dbt/core/_artifacts.py)
- [src/integrations/prefect-dbt/prefect_dbt/core/_cache.py](src/integrations/prefect-dbt/prefect_dbt/core/_cache.py)
- [src/integrations/prefect-dbt/prefect_dbt/core/_executor.py](src/integrations/prefect-dbt/prefect_dbt/core/_executor.py)
- [src/integrations/prefect-dbt/prefect_dbt/core/_freshness.py](src/integrations/prefect-dbt/prefect_dbt/core/_freshness.py)
- [src/integrations/prefect-dbt/prefect_dbt/core/_manifest.py](src/integrations/prefect-dbt/prefect_dbt/core/_manifest.py)
- [src/integrations/prefect-dbt/prefect_dbt/core/_orchestrator.py](src/integrations/prefect-dbt/prefect_dbt/core/_orchestrator.py)
- [src/integrations/prefect-dbt/prefect_dbt/core/_tracker.py](src/integrations/prefect-dbt/prefect_dbt/core/_tracker.py)
- [src/integrations/prefect-dbt/prefect_dbt/core/runner.py](src/integrations/prefect-dbt/prefect_dbt/core/runner.py)
- [src/integrations/prefect-dbt/prefect_dbt/core/settings.py](src/integrations/prefect-dbt/prefect_dbt/core/settings.py)
- [src/integrations/prefect-dbt/prefect_dbt/utilities.py](src/integrations/prefect-dbt/prefect_dbt/utilities.py)
- [src/integrations/prefect-dbt/pyproject.toml](src/integrations/prefect-dbt/pyproject.toml)
- [src/integrations/prefect-dbt/tests/cli/configs/test_base.py](src/integrations/prefect-dbt/tests/cli/configs/test_base.py)
- [src/integrations/prefect-dbt/tests/cli/configs/test_bigquery.py](src/integrations/prefect-dbt/tests/cli/configs/test_bigquery.py)
- [src/integrations/prefect-dbt/tests/cli/configs/test_snowflake.py](src/integrations/prefect-dbt/tests/cli/configs/test_snowflake.py)
- [src/integrations/prefect-dbt/tests/cli/test_commands.py](src/integrations/prefect-dbt/tests/cli/test_commands.py)
- [src/integrations/prefect-dbt/tests/cli/test_credentials.py](src/integrations/prefect-dbt/tests/cli/test_credentials.py)
- [src/integrations/prefect-dbt/tests/cloud/test_clients.py](src/integrations/prefect-dbt/tests/cloud/test_clients.py)
- [src/integrations/prefect-dbt/tests/cloud/test_jobs.py](src/integrations/prefect-dbt/tests/cloud/test_jobs.py)
- [src/integrations/prefect-dbt/tests/cloud/test_runs.py](src/integrations/prefect-dbt/tests/cloud/test_runs.py)
- [src/integrations/prefect-dbt/tests/cloud/test_utils.py](src/integrations/prefect-dbt/tests/cloud/test_utils.py)
- [src/integrations/prefect-dbt/tests/conftest.py](src/integrations/prefect-dbt/tests/conftest.py)
- [src/integrations/prefect-dbt/tests/core/conftest.py](src/integrations/prefect-dbt/tests/core/conftest.py)
- [src/integrations/prefect-dbt/tests/core/test_cloud_executor.py](src/integrations/prefect-dbt/tests/core/test_cloud_executor.py)
- [src/integrations/prefect-dbt/tests/core/test_executor.py](src/integrations/prefect-dbt/tests/core/test_executor.py)
- [src/integrations/prefect-dbt/tests/core/test_freshness.py](src/integrations/prefect-dbt/tests/core/test_freshness.py)
- [src/integrations/prefect-dbt/tests/core/test_freshness_integration.py](src/integrations/prefect-dbt/tests/core/test_freshness_integration.py)
- [src/integrations/prefect-dbt/tests/core/test_manifest.py](src/integrations/prefect-dbt/tests/core/test_manifest.py)
- [src/integrations/prefect-dbt/tests/core/test_orchestrator_artifacts.py](src/integrations/prefect-dbt/tests/core/test_orchestrator_artifacts.py)
- [src/integrations/prefect-dbt/tests/core/test_orchestrator_cache.py](src/integrations/prefect-dbt/tests/core/test_orchestrator_cache.py)
- [src/integrations/prefect-dbt/tests/core/test_orchestrator_integration.py](src/integrations/prefect-dbt/tests/core/test_orchestrator_integration.py)
- [src/integrations/prefect-dbt/tests/core/test_orchestrator_per_node.py](src/integrations/prefect-dbt/tests/core/test_orchestrator_per_node.py)
- [src/integrations/prefect-dbt/tests/core/test_orchestrator_per_wave.py](src/integrations/prefect-dbt/tests/core/test_orchestrator_per_wave.py)
- [src/integrations/prefect-dbt/tests/core/test_orchestrator_postgres_integration.py](src/integrations/prefect-dbt/tests/core/test_orchestrator_postgres_integration.py)
- [src/integrations/prefect-dbt/tests/core/test_orchestrator_test_strategies.py](src/integrations/prefect-dbt/tests/core/test_orchestrator_test_strategies.py)
- [src/integrations/prefect-dbt/tests/core/test_runner.py](src/integrations/prefect-dbt/tests/core/test_runner.py)
- [src/integrations/prefect-dbt/tests/core/test_settings.py](src/integrations/prefect-dbt/tests/core/test_settings.py)
- [src/integrations/prefect-dbt/tests/core/test_tracker.py](src/integrations/prefect-dbt/tests/core/test_tracker.py)
- [src/integrations/prefect-dbt/tests/test_utilities.py](src/integrations/prefect-dbt/tests/test_utilities.py)
- [src/integrations/prefect-docker/pyproject.toml](src/integrations/prefect-docker/pyproject.toml)
- [src/integrations/prefect-email/pyproject.toml](src/integrations/prefect-email/pyproject.toml)
- [src/integrations/prefect-gcp/pyproject.toml](src/integrations/prefect-gcp/pyproject.toml)
- [src/integrations/prefect-github/prefect_github/__init__.py](src/integrations/prefect-github/prefect_github/__init__.py)
- [src/integrations/prefect-github/prefect_github/credentials.py](src/integrations/prefect-github/prefect_github/credentials.py)
- [src/integrations/prefect-github/prefect_github/graphql.py](src/integrations/prefect-github/prefect_github/graphql.py)
- [src/integrations/prefect-github/prefect_github/repository.py](src/integrations/prefect-github/prefect_github/repository.py)
- [src/integrations/prefect-github/prefect_github/schemas/graphql_schema.py](src/integrations/prefect-github/prefect_github/schemas/graphql_schema.py)
- [src/integrations/prefect-github/pyproject.toml](src/integrations/prefect-github/pyproject.toml)
- [src/integrations/prefect-github/tests/test_credentials.py](src/integrations/prefect-github/tests/test_credentials.py)
- [src/integrations/prefect-github/tests/test_graphql.py](src/integrations/prefect-github/tests/test_graphql.py)
- [src/integrations/prefect-github/tests/test_repository.py](src/integrations/prefect-github/tests/test_repository.py)
- [src/integrations/prefect-gitlab/prefect_gitlab/credentials.py](src/integrations/prefect-gitlab/prefect_gitlab/credentials.py)
- [src/integrations/prefect-gitlab/prefect_gitlab/repositories.py](src/integrations/prefect-gitlab/prefect_gitlab/repositories.py)
- [src/integrations/prefect-gitlab/pyproject.toml](src/integrations/prefect-gitlab/pyproject.toml)
- [src/integrations/prefect-gitlab/tests/test_credentials.py](src/integrations/prefect-gitlab/tests/test_credentials.py)
- [src/integrations/prefect-gitlab/tests/test_repositories.py](src/integrations/prefect-gitlab/tests/test_repositories.py)
- [src/integrations/prefect-kubernetes/pyproject.toml](src/integrations/prefect-kubernetes/pyproject.toml)
- [src/integrations/prefect-ray/prefect_ray/task_runners.py](src/integrations/prefect-ray/prefect_ray/task_runners.py)
- [src/integrations/prefect-ray/pyproject.toml](src/integrations/prefect-ray/pyproject.toml)
- [src/integrations/prefect-ray/tests/test_task_runners.py](src/integrations/prefect-ray/tests/test_task_runners.py)
- [src/integrations/prefect-redis/prefect_redis/client.py](src/integrations/prefect-redis/prefect_redis/client.py)
- [src/integrations/prefect-redis/prefect_redis/messaging.py](src/integrations/prefect-redis/prefect_redis/messaging.py)
- [src/integrations/prefect-redis/prefect_redis/ordering.py](src/integrations/prefect-redis/prefect_redis/ordering.py)
- [src/integrations/prefect-redis/tests/conftest.py](src/integrations/prefect-redis/tests/conftest.py)
- [src/integrations/prefect-redis/tests/test_client.py](src/integrations/prefect-redis/tests/test_client.py)
- [src/integrations/prefect-redis/tests/test_messaging.py](src/integrations/prefect-redis/tests/test_messaging.py)
- [src/integrations/prefect-redis/tests/test_ordering.py](src/integrations/prefect-redis/tests/test_ordering.py)
- [src/integrations/prefect-shell/pyproject.toml](src/integrations/prefect-shell/pyproject.toml)
- [src/integrations/prefect-snowflake/prefect_snowflake/__init__.py](src/integrations/prefect-snowflake/prefect_snowflake/__init__.py)
- [src/integrations/prefect-snowflake/prefect_snowflake/credentials.py](src/integrations/prefect-snowflake/prefect_snowflake/credentials.py)
- [src/integrations/prefect-snowflake/prefect_snowflake/database.py](src/integrations/prefect-snowflake/prefect_snowflake/database.py)
- [src/integrations/prefect-snowflake/prefect_snowflake/experimental/workers/__init__.py](src/integrations/prefect-snowflake/prefect_snowflake/experimental/workers/__init__.py)
- [src/integrations/prefect-snowflake/prefect_snowflake/experimental/workers/spcs.py](src/integrations/prefect-snowflake/prefect_snowflake/experimental/workers/spcs.py)
- [src/integrations/prefect-snowflake/pyproject.toml](src/integrations/prefect-snowflake/pyproject.toml)
- [src/integrations/prefect-snowflake/tests/conftest.py](src/integrations/prefect-snowflake/tests/conftest.py)
- [src/integrations/prefect-snowflake/tests/experimental/test_spcs_worker.py](src/integrations/prefect-snowflake/tests/experimental/test_spcs_worker.py)
- [src/integrations/prefect-snowflake/tests/test_credentials.py](src/integrations/prefect-snowflake/tests/test_credentials.py)
- [src/integrations/prefect-snowflake/tests/test_database.py](src/integrations/prefect-snowflake/tests/test_database.py)
- [src/integrations/prefect-sqlalchemy/pyproject.toml](src/integrations/prefect-sqlalchemy/pyproject.toml)
- [src/integrations/prefect-sqlalchemy/tests/conftest.py](src/integrations/prefect-sqlalchemy/tests/conftest.py)
- [src/prefect/server/events/messaging.py](src/prefect/server/events/messaging.py)
- [src/prefect/server/utilities/messaging/__init__.py](src/prefect/server/utilities/messaging/__init__.py)
- [src/prefect/server/utilities/messaging/memory.py](src/prefect/server/utilities/messaging/memory.py)
- [tests/server/utilities/test_messaging.py](tests/server/utilities/test_messaging.py)
- [tests/test_exceptions.py](tests/test_exceptions.py)
- [ui-v2/src/api/deployments/use-list-deployments-with-flows/use-list-deployments-with-flows.test.ts](ui-v2/src/api/deployments/use-list-deployments-with-flows/use-list-deployments-with-flows.test.ts)

</details>



Prefect integrates with a wide variety of data tools to provide specialized orchestration capabilities, ranging from analytics engineering with dbt to distributed computing with Ray and Dask. These integrations are typically housed in the `src/integrations/` directory as first-party packages.

## dbt Integration

The dbt integration provides several layers of interaction: CLI command execution, Cloud job orchestration, and advanced "per-node" orchestration that maps dbt models directly to Prefect tasks and assets.

### Core Orchestration Logic

The `PrefectDbtOrchestrator` is the primary engine for executing dbt projects with granular control [src/integrations/prefect-dbt/prefect_dbt/core/_orchestrator.py:18-59](). It supports two primary execution modes:

*   **`PER_WAVE`**: Each wave is a single `dbt build` invocation containing all nodes in that wave. This has lower overhead but treats the entire wave as a single unit of failure for retries [src/integrations/prefect-dbt/prefect_dbt/core/_orchestrator.py:64-69]().
*   **`PER_NODE`**: Every dbt node (model, seed, snapshot, test) is executed as an individual Prefect task. This allows for per-node retries, individual concurrency limits, and detailed asset tracking [src/integrations/prefect-dbt/prefect_dbt/core/_orchestrator.py:70-77]().

### Manifest Parsing and DAG Resolution

To enable per-node orchestration, Prefect parses the dbt `manifest.json`. The `ManifestParser` resolves the dbt selection syntax and builds an internal representation of the dependency graph [src/integrations/prefect-dbt/prefect_dbt/core/_manifest.py:52-57]().

### Execution Flow: Per-Node Orchestration

The following diagram illustrates how a dbt project is transformed into Prefect entities during a `PER_NODE` run.

**dbt to Prefect Entity Mapping**

```mermaid
graph TD
    subgraph "dbt Project Space"
        M1["ManifestNode (Model)"]
        M2["ManifestNode (Seed)"]
        T1["ManifestNode (Test)"]
    end

    subgraph "Prefect Execution Space"
        T_M1["MaterializingTask (Model)"]
        T_M2["MaterializingTask (Seed)"]
        T_T1["Task (Test)"]
        
        A1["Asset (M1)"]
        A2["Asset (M2)"]
    end

    M1 -->|"Parsed by ManifestParser"| T_M1
    M2 -->|"Parsed by ManifestParser"| T_M2
    T1 -->|"Parsed by ManifestParser"| T_T1

    T_M1 -->|"Materializes"| A1
    T_M2 -->|"Materializes"| A2
    
    T_M2 -.->|"Dependency"| T_M1
    T_M1 -.->|"Dependency"| T_T1
```

Sources:
- `src/integrations/prefect-dbt/prefect_dbt/core/_orchestrator.py:64-77`
- `src/integrations/prefect-dbt/prefect_dbt/core/_manifest.py:52-57`
- `src/integrations/prefect-dbt/prefect_dbt/core/runner.py:83-91`
- `src/integrations/prefect-dbt/prefect_dbt/core/runner.py:128-146`

### dbt CLI and Cloud

For simpler use cases, Prefect provides tasks to trigger dbt CLI commands or dbt Cloud jobs:

*   **CLI Commands**: `trigger_dbt_cli_command` uses `dbtRunner` to execute arbitrary commands like `dbt run` or `dbt test`. It captures logs via callbacks and can generate markdown artifacts summarizing the run results [src/integrations/prefect-dbt/prefect_dbt/cli/commands.py:154-180]().
*   **Cloud Jobs**: The `run_dbt_cloud_job` task triggers existing jobs in dbt Cloud and polls for their completion [src/integrations/prefect-dbt/prefect_dbt/cloud/jobs.py:1-20]().

## Distributed Task Runners

Prefect supports offloading task execution to distributed compute clusters via specialized `TaskRunner` implementations.

### Ray Task Runner
The `RayTaskRunner` allows Prefect to submit tasks to a Ray cluster. It handles the serialization of the Prefect context so that tasks running on remote Ray workers can still communicate with the Prefect API [src/integrations/prefect-ray/prefect_ray/task_runners.py:165-190]().

*   **`PrefectRayFuture`**: A wrapper around `ray.ObjectRef` that integrates with Prefect's state system [src/integrations/prefect-ray/prefect_ray/task_runners.py:117-152]().
*   **Context Propagation**: Uses `serialize_context` to ensure remote tasks have access to the correct settings and run metadata [src/integrations/prefect-ray/prefect_ray/task_runners.py:91-92]().

### Dask Task Runner
The `DaskTaskRunner` integrates with `dask.distributed` to run tasks in parallel across a Dask cluster [src/integrations/prefect-dask/prefect_dask/task_runners.py:149-184]().

*   **`PrefectDaskFuture`**: Wraps a `distributed.Future` and provides a `result()` method that returns Prefect `State` objects [src/integrations/prefect-dask/prefect_dask/task_runners.py:113-147]().
*   **Cluster Management**: Can connect to an existing cluster via an `address` or manage a temporary cluster using `cluster_class` (e.g., `LocalCluster` or `KubeCluster`) [src/integrations/prefect-dask/prefect_dask/task_runners.py:214-222]().

**Task Runner Implementation Mapping**

```mermaid
graph LR
    subgraph "Prefect Engine"
        FE["FlowRunEngine"]
        TR["TaskRunner Interface"]
    end

    subgraph "Distributed Frameworks"
        RAY["RayTaskRunner"]
        DASK["DaskTaskRunner"]
    end

    subgraph "Remote Entities"
        RO["ray.ObjectRef"]
        DF["distributed.Future"]
    end

    FE --> TR
    TR --> RAY
    TR --> DASK
    
    RAY -->|"yields"| PRF["PrefectRayFuture"]
    DASK -->|"yields"| PDF["PrefectDaskFuture"]
    
    PRF -->|"wraps"| RO
    PDF -->|"wraps"| DF
```

Sources:
- `src/integrations/prefect-ray/prefect_ray/task_runners.py:117-231`
- `src/integrations/prefect-dask/prefect_dask/task_runners.py:113-212`

## Snowflake Integration

The Snowflake integration provides blocks for database connectivity and specialized infrastructure workers.

### Snowflake Database Block
The `SnowflakeConnector` (and associated `SnowflakeDatabase` block) manages credentials and provides a standard interface for executing queries against Snowflake [src/integrations/prefect-snowflake/prefect_snowflake/database.py:1-20]().

### SPCS Worker
The `SnowflakePSCSWorker` is a specialized worker implementation that allows Prefect to execute flow runs as containers within Snowflake's managed infrastructure (Snowflake Project Container Services) [src/integrations/prefect-snowflake/prefect_snowflake/experimental/workers/spcs.py:1-30](). It handles the creation of Snowflake Compute Pools and Services required to host the execution environment.

Sources:
- `src/integrations/prefect-snowflake/prefect_snowflake/database.py:1-20`
- `src/integrations/prefect-snowflake/prefect_snowflake/experimental/workers/spcs.py:1-30`

## Git Repository Integrations

Prefect integrates with major Git hosting providers to enable "pull-based" deployment patterns where flow code is retrieved from a repository at runtime.

| Provider | Block Class | Implementation Details |
| :--- | :--- | :--- |
| **GitHub** | `GitHubRepository` | Supports public and private repos via access tokens [src/integrations/prefect-github/prefect_github/repository.py:1-15](). |
| **GitLab** | `GitLabRepository` | Supports GitLab personal/project access tokens [src/integrations/prefect-gitlab/prefect_gitlab/repositories.py:1-20](). |
| **Bitbucket** | `BitbucketRepository` | Handles Bitbucket Cloud and Data Center authentication [src/integrations/prefect-bitbucket/prefect_bitbucket/repository.py:1-20](). |

These blocks are used in the `pull` step of a `prefect.yaml` file to clone the repository into the execution environment before the flow starts.

Sources:
- `src/integrations/prefect-github/prefect_github/repository.py:1-15`
- `src/integrations/prefect-bitbucket/prefect_bitbucket/repository.py:1-20`
- `src/integrations/prefect-gitlab/prefect_gitlab/repositories.py:1-20`

## Messaging Integrations (Redis)

Prefect supports Redis as a high-performance messaging broker and cache for events and state synchronization.

*   **`RedisMessagingPublisher`**: Handles batching and deduplication of messages sent to Redis streams [src/integrations/prefect-redis/prefect_redis/messaging.py:67-91]().
*   **`RedisMessagingConsumer`**: Manages consumer groups and reliable delivery of messages from Redis streams, including dead-letter queue (DLQ) handling [src/integrations/prefect-redis/prefect_redis/messaging.py:93-124]().
*   **`Cache`**: Implements the Prefect cache interface using Redis for deduplication and recently seen message tracking [src/integrations/prefect-redis/prefect_redis/messaging.py:161-194]().

**Redis Messaging Architecture**

```mermaid
graph TD
    Publisher[("RedisMessagingPublisher")] -->|Publishes messages to| RedisStream["Redis Stream (topic)"]
    RedisStream -->|Messages consumed by| ConsumerGroup["Redis Consumer Group"]
    ConsumerGroup -->|Delivers messages to| Consumer1[("RedisMessagingConsumer 1")]
    ConsumerGroup -->|Delivers messages to| Consumer2[("RedisMessagingConsumer 2")]
    Consumer1 -->|Processes messages| MessageHandler1["Message Handler 1"]
    Consumer2 -->|Processes messages| MessageHandler2["Message Handler 2"]
    Publisher -- "Deduplicates via" --> Cache[("Redis Cache")]
    ConsumerGroup -- "Handles failed messages" --> DLQ["Dead Letter Queue (DLQ)"]
```

Sources:
- `src/integrations/prefect-redis/prefect_redis/messaging.py:67-124`
- `src/integrations/prefect-redis/prefect_redis/messaging.py:161-207`
- `src/integrations/prefect-redis/prefect_redis/messaging.py:129-131`
- `src/integrations/prefect-redis/prefect_redis/messaging.py:147-151`

## Databricks Integration

The Databricks integration primarily focuses on managing credentials for interacting with Databricks services.

*   **`DatabricksCredentials`**: A block for securely storing and retrieving Databricks access tokens or other authentication details [src/integrations/prefect-databricks/prefect_databricks/credentials.py:1-15](). This block can then be used by other tasks or flows that need to authenticate with Databricks APIs (e.g., to submit jobs, manage clusters, or interact with Unity Catalog).

Sources:
- `src/integrations/prefect-databricks/prefect_databricks/credentials.py:1-15`

---

# Page: Development and Operations

# Development and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/agents-md-sync/SKILL.md](.claude/skills/agents-md-sync/SKILL.md)
- [.claude/skills/document-changes/SKILL.md](.claude/skills/document-changes/SKILL.md)
- [.github/codeql-config.yml](.github/codeql-config.yml)
- [.github/workflows/agents-md-update.yml](.github/workflows/agents-md-update.yml)
- [.github/workflows/api-compatibility-tests.yaml](.github/workflows/api-compatibility-tests.yaml)
- [.github/workflows/benchmarks.yaml](.github/workflows/benchmarks.yaml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/codspeed-benchmarks.yaml](.github/workflows/codspeed-benchmarks.yaml)
- [.github/workflows/docker-images.yaml](.github/workflows/docker-images.yaml)
- [.github/workflows/docs-broken-links.yaml](.github/workflows/docs-broken-links.yaml)
- [.github/workflows/docs-update.yml](.github/workflows/docs-update.yml)
- [.github/workflows/helm-chart-release.yaml](.github/workflows/helm-chart-release.yaml)
- [.github/workflows/integration-package-release.yaml](.github/workflows/integration-package-release.yaml)
- [.github/workflows/integration-package-tests.yaml](.github/workflows/integration-package-tests.yaml)
- [.github/workflows/integration-tests.yaml](.github/workflows/integration-tests.yaml)
- [.github/workflows/k8s-integration-tests.yaml](.github/workflows/k8s-integration-tests.yaml)
- [.github/workflows/markdown-tests.yaml](.github/workflows/markdown-tests.yaml)
- [.github/workflows/nightly-release.yaml](.github/workflows/nightly-release.yaml)
- [.github/workflows/notify-on-failure.yaml](.github/workflows/notify-on-failure.yaml)
- [.github/workflows/npm_update_latest_prefect.yaml](.github/workflows/npm_update_latest_prefect.yaml)
- [.github/workflows/prefect-aws-docker-images.yaml](.github/workflows/prefect-aws-docker-images.yaml)
- [.github/workflows/prefect-aws-docker-test.yaml](.github/workflows/prefect-aws-docker-test.yaml)
- [.github/workflows/prefect-azure-docker-images.yaml](.github/workflows/prefect-azure-docker-images.yaml)
- [.github/workflows/prefect-azure-docker-test.yaml](.github/workflows/prefect-azure-docker-test.yaml)
- [.github/workflows/prefect-client-publish.yaml](.github/workflows/prefect-client-publish.yaml)
- [.github/workflows/prefect-client.yaml](.github/workflows/prefect-client.yaml)
- [.github/workflows/prefect-gcp-docker-images.yaml](.github/workflows/prefect-gcp-docker-images.yaml)
- [.github/workflows/prefect-gcp-docker-test.yaml](.github/workflows/prefect-gcp-docker-test.yaml)
- [.github/workflows/proxy-test.yaml](.github/workflows/proxy-test.yaml)
- [.github/workflows/python-package.yaml](.github/workflows/python-package.yaml)
- [.github/workflows/python-tests.yaml](.github/workflows/python-tests.yaml)
- [.github/workflows/sqlite-builder.yaml](.github/workflows/sqlite-builder.yaml)
- [.github/workflows/static-analysis.yaml](.github/workflows/static-analysis.yaml)
- [.github/workflows/time-docker-build.yaml](.github/workflows/time-docker-build.yaml)
- [.github/workflows/ui-tests.yml](.github/workflows/ui-tests.yml)
- [.github/workflows/ui-v2-checks.yml](.github/workflows/ui-v2-checks.yml)
- [.github/workflows/validate_worker_metadata.yaml](.github/workflows/validate_worker_metadata.yaml)
- [.github/workflows/windows-tests.yaml](.github/workflows/windows-tests.yaml)
- [Dockerfile](Dockerfile)
- [Dockerfile.sqlite-builder](Dockerfile.sqlite-builder)
- [benches/README.md](benches/README.md)
- [benches/bench_cli.py](benches/bench_cli.py)
- [benches/bench_flows.py](benches/bench_flows.py)
- [benches/bench_import.py](benches/bench_import.py)
- [benches/bench_tasks.py](benches/bench_tasks.py)
- [benches/cli-bench.toml](benches/cli-bench.toml)
- [client/Dockerfile](client/Dockerfile)
- [client/prefect-cli-stub](client/prefect-cli-stub)
- [scripts/run-integration-flows.py](scripts/run-integration-flows.py)
- [scripts/validate_collection_view_content.py](scripts/validate_collection_view_content.py)
- [src/integrations/prefect-azure/Dockerfile](src/integrations/prefect-azure/Dockerfile)
- [src/integrations/prefect-gcp/Dockerfile](src/integrations/prefect-gcp/Dockerfile)
- [src/prefect/cli/__init__.py](src/prefect/cli/__init__.py)
- [tests/test_import_smoke.py](tests/test_import_smoke.py)

</details>





This page provides an overview of the development and operations infrastructure used to develop, test, and release Prefect. The system encompasses four major areas:

- **CI/CD Pipeline** ([CI/CD Pipeline](#9.1)): GitHub Actions workflows for automated testing, building, and publishing.
- **Development Tools** ([Development Tools](#9.2)): Local development tools including the `prefect dev` CLI, hot-reloading, and environment management.
- **Testing Infrastructure** ([Testing Infrastructure](#9.3)): Pytest-based infrastructure with specialized fixtures for databases, clients, and API servers.
- **Documentation System** ([Documentation System](#9.4)): MkDocs and Mintlify-based documentation with automated API reference and schema generation.

These systems work together to ensure code quality, enable rapid development, and automate the distribution of Prefect artifacts.

## System Architecture

The development lifecycle is anchored by `uv` for dependency management and GitHub Actions for validation. Local development is supported by native CLI commands that orchestrate UI and API services.

**Development Lifecycle Architecture**

```mermaid
graph TB
    subgraph "Local Development"
        DEV["Developer"]
        PRECOMMIT["pre-commit hooks"]
        PREFECT_DEV["prefect dev commands"]
    end
    
    subgraph "CI/CD Pipeline (9.1)"
        TESTS["python-tests.yaml"]
        STATIC["static-analysis.yaml"]
        INTEGRATION["integration-tests.yaml"]
        DOCKER["docker-images.yaml"]
        PYPI["python-package.yaml"]
    end
    
    subgraph "Development Tools (9.2)"
        JUST["justfile tasks"]
        UV["uv dependency manager"]
        SCRIPTS["scripts/ utilities"]
    end
    
    subgraph "Testing (9.3)"
        CONFTEST["conftest.py fixtures"]
        DB_FIX["database fixtures"]
        CLIENT_FIX["client fixtures"]
    end
    
    subgraph "Documentation (9.4)"
        MINTLIFY["Mintlify / MkDocs"]
        SCHEMA_GEN["OpenAPI generation"]
    end
    
    DEV --> PRECOMMIT
    DEV --> PREFECT_DEV
    PRECOMMIT --> TESTS
    
    TESTS --> PYPI
    DOCKER --> IMAGES["Docker Hub"]
    
    PREFECT_DEV --> UV
    UV --> TESTS
    PYTEST["pytest"] --> TESTS
    CONFTEST --> PYTEST
    
    PREFECT_DEV --> SCHEMA_GEN
    SCHEMA_GEN --> MINTLIFY
```

**Sources:** [.github/workflows/python-tests.yaml:1-34](), [.github/workflows/static-analysis.yaml:1-25](), [.github/workflows/benchmarks.yaml:40-49]()

## CI/CD Pipeline Overview

The CI/CD pipeline consists of multiple GitHub Actions workflows that run on pull requests and releases. For details, see [CI/CD Pipeline](#9.1).

| Workflow | Purpose | Trigger |
|----------|---------|---------|
| `python-tests.yaml` | Unit and integration tests across Python 3.10-3.14 | PR, push to main [.github/workflows/python-tests.yaml:8-30]() |
| `static-analysis.yaml` | Pre-commit checks and Pyright type checking | PR, push to main [.github/workflows/static-analysis.yaml:3-9]() |
| `integration-tests.yaml` | End-to-end flow and client compatibility tests | PR, push to main [.github/workflows/integration-tests.yaml:4-25]() |
| `docker-images.yaml` | Build multi-arch images for `prefect` and `prefect-client` | Release events [.github/workflows/docker-images.yaml:3-20]() |
| `benchmarks.yaml` | Performance regression and CLI startup benchmarks | PR, push to main [.github/workflows/benchmarks.yaml:6-18]() |
| `nightly-release.yaml` | Automated development releases | Daily schedule [.github/workflows/nightly-release.yaml:3-7]() |
| `windows-tests.yaml` | Windows-specific tests, including UNC paths | PR, workflow_dispatch [.github/workflows/windows-tests.yaml:3-27]() |
| `integration-package-tests.yaml` | Tests for integration packages (e.g., `prefect-aws`, `prefect-dbt`) | PR, push to main [.github/workflows/integration-package-tests.yaml:3-15]() |

**Sources:** [.github/workflows/python-tests.yaml:151-160](), [.github/workflows/static-analysis.yaml:69-96](), [.github/workflows/docker-images.yaml:22-40](), [.github/workflows/benchmarks.yaml:1-25](), [.github/workflows/windows-tests.yaml:3-27](), [.github/workflows/integration-package-tests.yaml:3-15]()

## Development Tools Overview

The `prefect dev` CLI provides commands for local development, including hot-reloading for both the API and UI. For details, see [Development Tools](#9.2).

**prefect dev Command Structure**

```mermaid
graph TB
    subgraph "prefect dev [command]"
        BUILD_UI["build-ui"]
        UI_DEV["ui"]
        API_DEV["api"]
        START["start"]
        BUILD_IMAGE["build-image"]
    end
    
    subgraph "UI Tooling"
        NPM_CI["npm ci"]
        VITE["Vite / npm run build"]
    end
    
    subgraph "API Tooling"
        UVICORN["uvicorn --factory"]
        WATCH["watchfiles"]
        SERVER_FACTORY["prefect.server.api.server:create_app"]
    end
    
    BUILD_UI --> NPM_CI
    UI_DEV --> VITE
    
    API_DEV --> UVICORN
    UVICORN --> WATCH
    WATCH --> SERVER_FACTORY
    
    START --> UI_DEV
    START --> API_DEV
```

**Sources:** [Dockerfile:40-45](), [Dockerfile:65-70](), [.github/workflows/python-package.yaml:43-47](), [.github/workflows/integration-package-tests.yaml:87-89]()

## Testing Infrastructure Overview

Prefect utilizes a comprehensive testing suite powered by `pytest`. The infrastructure provides fixtures for ephemeral API servers, database sessions, and authenticated clients. For details, see [Testing Infrastructure](#9.3).

The test suite is partitioned to allow parallel execution in CI:
- **Server Tests**: Core API logic and background services [.github/workflows/python-tests.yaml:88-89]().
- **Database Tests**: SQLAlchemy models and migrations across SQLite and Postgres [.github/workflows/python-tests.yaml:90-91]().
- **Orchestration Tests**: State machine transitions and orchestration policies [.github/workflows/python-tests.yaml:92-95]().
- **Client Tests**: SDK functionality and CLI commands [.github/workflows/python-tests.yaml:96-150]().
- **Windows Tests**: Specific tests for Windows compatibility, including UNC paths [.github/workflows/windows-tests.yaml:69-78]().
- **Integration Package Tests**: Tests for individual integration packages, run conditionally based on changes [.github/workflows/integration-package-tests.yaml:61-182]().

**Sources:** [.github/workflows/python-tests.yaml:87-150](), [.github/workflows/integration-tests.yaml:101-108](), [.github/workflows/windows-tests.yaml:67-71](), [.github/workflows/integration-package-tests.yaml:61-182]()

## Documentation System Overview

The documentation system manages both user-facing guides and technical API references. For details, see [Documentation System](#9.4).

Automated documentation tasks include:
1. **Static Analysis**: Documentation consistency is checked during pre-commit [.github/workflows/static-analysis.yaml:54-56]().
2. **Schema Generation**: OpenAPI schemas are generated to support Mintlify/MkDocs builds.
3. **Markdown Validation**: Workflows verify link integrity and formatting [.github/workflows/markdown-tests.yaml:1-10]().

**Sources:** [.github/workflows/static-analysis.yaml:48-56](), [.github/workflows/markdown-tests.yaml:1-10]()

## Build and Release Artifacts

The release process produces multiple artifacts distributed through PyPI and Docker Hub.

**Artifact Distribution Mapping**

| Artifact | Source File / Workflow | Destination |
|----------|------------------------|-------------|
| `prefect` (sdist/wheel) | `.github/workflows/python-package.yaml` | PyPI [.github/workflows/python-package.yaml:53-65]() |
| `prefect-client` (sdist/wheel) | `.github/workflows/prefect-client-publish.yaml` | PyPI |
| `prefecthq/prefect` (Docker) | `Dockerfile` | Docker Hub [.github/workflows/docker-images.yaml:123-142]() |
| `prefecthq/prefect-client` (Docker) | `client/Dockerfile` | Docker Hub [.github/workflows/docker-images.yaml:127-127]() |
| Integration Packages | `.github/workflows/integration-package-release.yaml` | PyPI [.github/workflows/integration-package-release.yaml:100-118]() |

**Sources:** [.github/workflows/python-package.yaml:60-64](), [.github/workflows/docker-images.yaml:123-141](), [.github/workflows/integration-package-release.yaml:1-7](), [Dockerfile:1-24](), [client/Dockerfile:1-10]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/agents-md-sync/SKILL.md](.claude/skills/agents-md-sync/SKILL.md)
- [.claude/skills/document-changes/SKILL.md](.claude/skills/document-changes/SKILL.md)
- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [.github/ISSUE_TEMPLATE/1_bug_report.yaml](.github/ISSUE_TEMPLATE/1_bug_report.yaml)
- [.github/ISSUE_TEMPLATE/2_feature_enhancement.yaml](.github/ISSUE_TEMPLATE/2_feature_enhancement.yaml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/codeql-config.yml](.github/codeql-config.yml)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/release.yml](.github/release.yml)
- [.github/workflows/agents-md-update.yml](.github/workflows/agents-md-update.yml)
- [.github/workflows/api-compatibility-tests.yaml](.github/workflows/api-compatibility-tests.yaml)
- [.github/workflows/benchmarks.yaml](.github/workflows/benchmarks.yaml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/codspeed-benchmarks.yaml](.github/workflows/codspeed-benchmarks.yaml)
- [.github/workflows/docker-images.yaml](.github/workflows/docker-images.yaml)
- [.github/workflows/docs-broken-links.yaml](.github/workflows/docs-broken-links.yaml)
- [.github/workflows/docs-update.yml](.github/workflows/docs-update.yml)
- [.github/workflows/helm-chart-release.yaml](.github/workflows/helm-chart-release.yaml)
- [.github/workflows/integration-package-release.yaml](.github/workflows/integration-package-release.yaml)
- [.github/workflows/integration-package-tests.yaml](.github/workflows/integration-package-tests.yaml)
- [.github/workflows/integration-tests.yaml](.github/workflows/integration-tests.yaml)
- [.github/workflows/k8s-integration-tests.yaml](.github/workflows/k8s-integration-tests.yaml)
- [.github/workflows/markdown-tests.yaml](.github/workflows/markdown-tests.yaml)
- [.github/workflows/nightly-release.yaml](.github/workflows/nightly-release.yaml)
- [.github/workflows/notify-on-failure.yaml](.github/workflows/notify-on-failure.yaml)
- [.github/workflows/npm_update_latest_prefect.yaml](.github/workflows/npm_update_latest_prefect.yaml)
- [.github/workflows/prefect-aws-docker-images.yaml](.github/workflows/prefect-aws-docker-images.yaml)
- [.github/workflows/prefect-aws-docker-test.yaml](.github/workflows/prefect-aws-docker-test.yaml)
- [.github/workflows/prefect-azure-docker-images.yaml](.github/workflows/prefect-azure-docker-images.yaml)
- [.github/workflows/prefect-azure-docker-test.yaml](.github/workflows/prefect-azure-docker-test.yaml)
- [.github/workflows/prefect-client-publish.yaml](.github/workflows/prefect-client-publish.yaml)
- [.github/workflows/prefect-client.yaml](.github/workflows/prefect-client.yaml)
- [.github/workflows/prefect-gcp-docker-images.yaml](.github/workflows/prefect-gcp-docker-images.yaml)
- [.github/workflows/prefect-gcp-docker-test.yaml](.github/workflows/prefect-gcp-docker-test.yaml)
- [.github/workflows/proxy-test.yaml](.github/workflows/proxy-test.yaml)
- [.github/workflows/python-package.yaml](.github/workflows/python-package.yaml)
- [.github/workflows/python-tests.yaml](.github/workflows/python-tests.yaml)
- [.github/workflows/sqlite-builder.yaml](.github/workflows/sqlite-builder.yaml)
- [.github/workflows/static-analysis.yaml](.github/workflows/static-analysis.yaml)
- [.github/workflows/time-docker-build.yaml](.github/workflows/time-docker-build.yaml)
- [.github/workflows/ui-tests.yml](.github/workflows/ui-tests.yml)
- [.github/workflows/ui-v2-checks.yml](.github/workflows/ui-v2-checks.yml)
- [.github/workflows/validate_worker_metadata.yaml](.github/workflows/validate_worker_metadata.yaml)
- [.github/workflows/windows-tests.yaml](.github/workflows/windows-tests.yaml)
- [AGENTS.md](AGENTS.md)
- [Dockerfile](Dockerfile)
- [Dockerfile.sqlite-builder](Dockerfile.sqlite-builder)
- [benches/README.md](benches/README.md)
- [benches/bench_cli.py](benches/bench_cli.py)
- [benches/bench_flows.py](benches/bench_flows.py)
- [benches/bench_import.py](benches/bench_import.py)
- [benches/bench_tasks.py](benches/bench_tasks.py)
- [benches/cli-bench.toml](benches/cli-bench.toml)
- [client/Dockerfile](client/Dockerfile)
- [client/prefect-cli-stub](client/prefect-cli-stub)
- [docs/contribute/dev-contribute.mdx](docs/contribute/dev-contribute.mdx)
- [docs/contribute/index.mdx](docs/contribute/index.mdx)
- [docs/script.js](docs/script.js)
- [docs/v3/img/ui/marvin-ai.png](docs/v3/img/ui/marvin-ai.png)
- [scripts/run-integration-flows.py](scripts/run-integration-flows.py)
- [scripts/validate_collection_view_content.py](scripts/validate_collection_view_content.py)
- [src/integrations/prefect-azure/Dockerfile](src/integrations/prefect-azure/Dockerfile)
- [src/integrations/prefect-gcp/Dockerfile](src/integrations/prefect-gcp/Dockerfile)
- [src/prefect/cli/__init__.py](src/prefect/cli/__init__.py)
- [tests/test_import_smoke.py](tests/test_import_smoke.py)

</details>



This document describes the automated continuous integration and continuous deployment workflows that test, build, and publish Prefect releases. The CI/CD system uses GitHub Actions to validate pull requests, run comprehensive test suites, and publish release artifacts to PyPI and DockerHub.

For information about local development commands and tools, see [Development Tools](9.2). For documentation build processes, see [Documentation System](9.4).

## Overview

The CI/CD pipeline consists of two main phases:

**Pull Request Validation**: Automated checks that run on every PR to ensure code quality and functionality before merging. This includes unit tests, integration tests, static analysis, UI tests, and benchmarks.

**Release Publishing**: Automated builds triggered by GitHub releases that compile UI assets, build Python packages, create Docker images, and publish artifacts to package repositories.

All workflows are defined in `.github/workflows/` and use `uv` for Python dependency management and `docker buildx` for multi-architecture container builds.

### CI/CD Workflow Architecture

```mermaid
graph TB
    subgraph "Trigger Events"
        PR["Pull Request<br/>(push, synchronize)"]
        MainPush["Push to main"]
        Release["GitHub Release<br/>(published)"]
        Nightly["Schedule (0 8 * * *)"]
        IntegrationTag["Push Tag<br/>(prefect-*-*)"]
    end
    
    subgraph "Pull Request Validation"
        UnitTests["python-tests.yaml<br/>Unit test matrix<br/>Sharded groups × 5 Python versions"]
        StaticAnalysis["static-analysis.yaml<br/>pre-commit + pyright"]
        UITests["ui-tests.yml<br/>Build UI v1 & v2"]
        Benchmarks["benchmarks.yaml<br/>Performance regression checks"]
        IntegTests["integration-tests.yaml<br/>Compatibility checks"]
        WindowsTests["windows-tests.yaml<br/>Windows compatibility"]
        CodeQL["codeql-analysis.yml<br/>Security scanning"]
    end
    
    subgraph "Release Artifacts"
        BuildPkg["python-package.yaml<br/>Build wheel + sdist"]
        BuildDocker["docker-images.yaml<br/>Multi-arch images<br/>5 Python × 3 flavors"]
        IntegPkgBuild["integration-package-release.yaml<br/>Build integration packages"]
        ClientPkgBuild["prefect-client-publish.yaml<br/>Build prefect-client"]
    end
    
    subgraph "Publishing"
        PyPI["PyPI<br/>prefect + prefect-client"]
        DockerHub["DockerHub<br/>prefecthq/prefect<br/>prefecthq/prefect-client"]
        IntegPyPI["PyPI<br/>prefect-aws, etc."]
    end
    
    PR --> UnitTests
    PR --> StaticAnalysis
    PR --> UITests
    PR --> Benchmarks
    PR --> IntegTests
    PR --> WindowsTests
    PR --> CodeQL
    
    MainPush --> UnitTests
    MainPush --> StaticAnalysis
    MainPush --> Benchmarks
    MainPush --> CodeQL
    
    Release --> BuildPkg
    Release --> BuildDocker
    Release --> ClientPkgBuild
    
    Nightly --> NightlyRel["nightly-release.yaml<br/>Create .devN tag"]
    NightlyRel --> Release
    
    IntegrationTag --> IntegPkgBuild
    
    BuildPkg --> PyPI
    BuildDocker --> DockerHub
    ClientPkgBuild --> PyPI
    
    IntegPkgBuild --> IntegPyPI
```

**Sources:** [.github/workflows/python-tests.yaml:1-30](), [.github/workflows/docker-images.yaml:1-20](), [.github/workflows/python-package.yaml:1-12](), [.github/workflows/static-analysis.yaml:1-9](), [.github/workflows/nightly-release.yaml:1-7](), [.github/workflows/integration-package-release.yaml:1-7](), [.github/workflows/prefect-client-publish.yaml:1-7](), [.github/workflows/windows-tests.yaml:1-9](), [.github/workflows/codeql-analysis.yml:1-9]()

## Pull Request Validation

### Unit Test Matrix

The primary testing workflow is `python-tests.yaml`, which runs a comprehensive matrix of tests sharded into groups to enable parallelism.

| Test Group | Modules Covered | Database Support |
|------------|----------------|------------------|
| Server Tests | `tests/server/`, `tests/events/server` | PostgreSQL, SQLite |
| Database Tests | `tests/server/database/` | PostgreSQL, SQLite |
| Orchestration Tests | `tests/server/orchestration/` | PostgreSQL, SQLite |
| Client Tests | `tests/` (excluding server, CLI, workers) | PostgreSQL, SQLite |
| Runner, Worker, CLI Tests | `tests/test_task_runners.py`, `tests/runner`, `tests/workers`, `tests/cli/` | PostgreSQL, SQLite |

The matrix runs across:
- **Python versions**: 3.10, 3.11, 3.12, 3.13, 3.14 [[.github/workflows/python-tests.yaml:155-159]()]
- **Databases**: `postgres:14`, `sqlite` [[.github/workflows/python-tests.yaml:151-153]()]

**Test Execution Configuration:**
Tests use `pytest` with specific module filters to avoid overlap. The workflow also starts containerized services that tests depend on:

- **PostgreSQL Database** [[.github/workflows/python-tests.yaml:64-83]()]: Image configured via matrix, using `pg_isready` for health checks.
- **Redis Cache** [[.github/workflows/python-tests.yaml:54-63]()]: Image `redis:latest` used for testing distributed concurrency and caching.

**Sources:** [.github/workflows/python-tests.yaml:49-160]()

### Static Analysis

The `static-analysis.yaml` workflow enforces code quality standards:

**Pre-commit Checks** [[.github/workflows/static-analysis.yaml:27-68]()]:
- Installs `uv` and `NodeJS` to support both Python and UI linting.
- Runs `uv run pre-commit run --all-files`.
- Includes a fake NVM setup [[.github/workflows/static-analysis.yaml:62-63]()] to prevent environment clobbering during UI checks.

**Type Checking** [[.github/workflows/static-analysis.yaml:69-96]()]:
- Runs `uv run pyright --verifytypes prefect` for type completeness.
- Runs `uv run pyright -p .github/pyrightconfig-ci.json` for CI-specific strictness.
- Uses Python 3.12 as the baseline for type checking.

**Sources:** [.github/workflows/static-analysis.yaml:27-96]()

### Integration Tests

The `integration-tests.yaml` workflow validates compatibility between different versions of Prefect components:

- **Compatibility Tests** [[.github/workflows/integration-tests.yaml:27-114]()]: Runs integration flows against a Prefect server. It uses `scripts/wait-for-server.py` [[.github/workflows/integration-tests.yaml:99]()] to ensure the API is ready.
- **Client Compatibility** [[.github/workflows/integration-tests.yaml:115-199]()]: Specifically builds the `prefect-client` using `client/build_client.sh` and verifies it can interact with a full server.
- **SQLite Compatibility** [[.github/workflows/integration-tests.yaml:200-207]()]: Tests against legacy SQLite versions (e.g., 3.24.0) to ensure backward compatibility.

**Sources:** [.github/workflows/integration-tests.yaml:27-207](), [client/build_client.sh]()

### Benchmarking

The `benchmarks.yaml` workflow tracks performance regressions:

- **Standard Benchmarks** [[.github/workflows/benchmarks.yaml:28-99]()]: Runs `python -m benches` and uses `actions/cache` [[.github/workflows/benchmarks.yaml:54-64]()] to compare results against the `main` branch.
- **CLI Startup Benchmarks** [[.github/workflows/benchmarks.yaml:121-213]()]: Uses `hyperfine` [[.github/workflows/benchmarks.yaml:148]()] to measure CLI command latency. It shards benchmarks across 4 runners [[.github/workflows/benchmarks.yaml:130]()] by parsing `benches/cli-bench.toml`.

**Sources:** [.github/workflows/benchmarks.yaml:28-213](), [benches/cli-bench.toml]()

### UI Tests

The `ui-tests.yml` workflow builds and tests the Prefect UI applications. It includes:
- Building the Vue.js v1 UI.
- Building the React v2 UI.
- Running Playwright tests for the React v2 UI.

**Sources:** [.github/workflows/ui-tests.yml]()

### Docker Tests

The `time-docker-build.yaml` workflow measures the time it takes to build the Docker image, providing insights into build performance.

**Sources:** [.github/workflows/time-docker-build.yaml]()

### Windows Tests

The `windows-tests.yaml` workflow ensures Prefect is compatible with Windows environments by running a subset of unit tests on a Windows runner.

**Sources:** [.github/workflows/windows-tests.yaml]()

### CodeQL Security Scanning

The `codeql-analysis.yml` workflow performs CodeQL analysis on the codebase to identify potential security vulnerabilities. This runs on `push` to `main` and `pull_request` events.

**Sources:** [.github/workflows/codeql-analysis.yml:1-9](), [.github/codeql-config.yml]()

## Release Process

### Python Package Publishing

The `python-package.yaml` workflow builds and publishes packages to PyPI when a GitHub release is published.

**Build Process** [[.github/workflows/python-package.yaml:14-65]()]:
1. **Environment Setup**: Configures `uv`, `Python 3.10`, and `NodeJS`.
2. **Build UI**: Runs `uv run prefect dev build-ui --include-v2` [[.github/workflows/python-package.yaml:47]()] to compile both Vue and React bundles.
3. **Package**: Runs `uv build --sdist --wheel` [[.github/workflows/python-package.yaml:58]()].
4. **Publish**: Uses `pypa/gh-action-pypi-publish` [[.github/workflows/python-package.yaml:92]()] for trusted publishing.

**Sources:** [.github/workflows/python-package.yaml:14-93]()

### Docker Image Publishing

The `docker-images.yaml` workflow builds and publishes multi-architecture Docker images.

**Image Matrix** [[.github/workflows/docker-images.yaml:22-46]()]:
- Images: `prefecthq/prefect`, `prefecthq/prefect-client`.
- Python Versions: 3.10 through 3.14.
- Flavors: Default, `-conda`, and `-kubernetes`.

**Dockerfile Structure** [[Dockerfile:1-221]()]:
- **Multi-stage build**:
    - `sqlite-builder`: Pulls pre-compiled SQLite binaries [[Dockerfile:24]()].
    - `ui-builder`: Compiles Vue.js v1 [[Dockerfile:27]()].
    - `ui-v2-builder`: Compiles React v2 [[Dockerfile:48]()].
    - `python-builder`: Bundles UI assets and builds the source distribution via `uv build` [[Dockerfile:102]()].
    - `final`: Installs Prefect into the base image (Debian slim or Conda) [[Dockerfile:122]()].

**Sources:** [.github/workflows/docker-images.yaml:22-142](), [Dockerfile:1-187]()

### Nightly Development Release

The `nightly-release.yaml` workflow automates development releases:

1. **Schedule**: Runs daily at 8AM UTC [[.github/workflows/nightly-release.yaml:5]()].
2. **Change Detection**: Checks for changes in `.py` files and core config since the last tag [[.github/workflows/nightly-release.yaml:58-61]()].
3. **Version Calculation**: Increments the `.devN` counter [[.github/workflows/nightly-release.yaml:85]()].
4. **Release Creation**: Uses `softprops/action-gh-release` [[.github/workflows/nightly-release.yaml:92]()] to trigger subsequent build workflows.

**Sources:** [.github/workflows/nightly-release.yaml:1-100]()

### Integration Package Releases

The `integration-package-release.yaml` workflow publishes integration packages (e.g., `prefect-aws`) when specific tags are pushed:

- **Tag Pattern**: `prefect-\w+-[0-9]+.*` [[.github/workflows/integration-package-release.yaml:6]()].
- **AWS Special Handling**: Generates CloudFormation templates using `just generate-cfn` [[.github/workflows/integration-package-release.yaml:75]()] and verifies they are committed [[.github/workflows/integration-package-release.yaml:80-86]()].
- **Trigger**: Triggers the building of corresponding Docker images via `prefect-aws-docker-images.yaml` [[.github/workflows/integration-package-release.yaml:139]()].

**Sources:** [.github/workflows/integration-package-release.yaml:1-144]()

### Prefect Client Package Publishing

The `prefect-client-publish.yaml` workflow builds and publishes the `prefect-client` package to PyPI. This is a separate package that contains only the client-side components of Prefect.

**Sources:** [.github/workflows/prefect-client-publish.yaml]()

## CI/CD Service Dependencies

The following diagram associates CI/CD workflow names with the code entities and services they manage.

```mermaid
graph LR
    subgraph "Code Entities"
        CLI["src/prefect/cli/"]
        Server["src/prefect/server/"]
        Client["src/prefect/client/"]
        UIv1["ui/ (Vue.js)"]
        UIv2["ui-v2/ (React)"]
        Integrations["src/integrations/"]
        PrefectClientPackage["client/"]
    end

    subgraph "Workflows"
        WF_PythonTests["python-tests.yaml"]
        WF_StaticAnalysis["static-analysis.yaml"]
        WF_IntegrationTests["integration-tests.yaml"]
        WF_UITests["ui-tests.yml"]
        WF_Benchmarks["benchmarks.yaml"]
        WF_WindowsTests["windows-tests.yaml"]
        WF_CodeQL["codeql-analysis.yml"]
        WF_PythonPackage["python-package.yaml"]
        WF_DockerImages["docker-images.yaml"]
        WF_NightlyRelease["nightly-release.yaml"]
        WF_IntegrationPackageRelease["integration-package-release.yaml"]
        WF_PrefectClientPublish["prefect-client-publish.yaml"]
    end

    subgraph "External Services"
        PG["PostgreSQL (postgres:14)"]
        RD["Redis (redis:latest)"]
        PyPI["PyPI"]
        DockerHub["DockerHub"]
    end

    WF_PythonTests --> PG
    WF_PythonTests --> RD
    WF_PythonTests -.-> CLI
    WF_PythonTests -.-> Server
    WF_PythonTests -.-> Client
    
    WF_StaticAnalysis -.-> CLI
    WF_StaticAnalysis -.-> Server
    WF_StaticAnalysis -.-> Client
    WF_StaticAnalysis -.-> UIv1
    WF_StaticAnalysis -.-> UIv2
    
    WF_IntegrationTests --> PG
    WF_IntegrationTests -.-> Server
    WF_IntegrationTests -.-> Client
    WF_IntegrationTests -.-> PrefectClientPackage
    
    WF_UITests -.-> UIv1
    WF_UITests -.-> UIv2
    
    WF_Benchmarks --> PG
    WF_Benchmarks -.-> CLI
    WF_Benchmarks -.-> Server
    
    WF_WindowsTests -.-> CLI
    WF_WindowsTests -.-> Server
    WF_WindowsTests -.-> Client
    
    WF_CodeQL -.-> CLI
    WF_CodeQL -.-> Server
    WF_CodeQL -.-> Client
    WF_CodeQL -.-> Integrations
    
    WF_PythonPackage --> UIv1
    WF_PythonPackage --> UIv2
    WF_PythonPackage --> PyPI
    WF_PythonPackage -.-> Server
    WF_PythonPackage -.-> Client
    
    WF_DockerImages --> DockerHub
    WF_DockerImages -.-> Server
    WF_DockerImages -.-> Client
    WF_DockerImages -.-> UIv1
    WF_DockerImages -.-> UIv2
    WF_DockerImages -.-> PrefectClientPackage
    
    WF_NightlyRelease -.-> Server
    WF_NightlyRelease -.-> Client
    WF_NightlyRelease -.-> UIv1
    WF_NightlyRelease -.-> UIv2
    WF_NightlyRelease -.-> PrefectClientPackage
    
    WF_IntegrationPackageRelease --> PyPI
    WF_IntegrationPackageRelease -.-> Integrations
    
    WF_PrefectClientPublish --> PyPI
    WF_PrefectClientPublish -.-> PrefectClientPackage
```

**Sources:** [.github/workflows/python-tests.yaml:53-83](), [.github/workflows/python-package.yaml:43-55](), [.github/workflows/docker-images.yaml:63-68](), [.github/workflows/integration-tests.yaml:33-45](), [.github/workflows/benchmarks.yaml:65-71](), [.github/workflows/static-analysis.yaml:27-96](), [.github/workflows/ui-tests.yml](), [.github/workflows/time-docker-build.yaml](), [.github/workflows/windows-tests.yaml](), [.github/workflows/codeql-analysis.yml](), [.github/workflows/prefect-client-publish.yaml]()

---

# Page: Development Tools

# Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [.github/ISSUE_TEMPLATE/1_bug_report.yaml](.github/ISSUE_TEMPLATE/1_bug_report.yaml)
- [.github/ISSUE_TEMPLATE/2_feature_enhancement.yaml](.github/ISSUE_TEMPLATE/2_feature_enhancement.yaml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/release.yml](.github/release.yml)
- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [docs/contribute/dev-contribute.mdx](docs/contribute/dev-contribute.mdx)
- [docs/contribute/index.mdx](docs/contribute/index.mdx)
- [docs/script.js](docs/script.js)
- [docs/v3/advanced/index.mdx](docs/v3/advanced/index.mdx)
- [docs/v3/api-ref/python/prefect-events-schemas-labelling.mdx](docs/v3/api-ref/python/prefect-events-schemas-labelling.mdx)
- [docs/v3/api-ref/python/prefect-server-events-schemas-labelling.mdx](docs/v3/api-ref/python/prefect-server-events-schemas-labelling.mdx)
- [docs/v3/api-ref/python/prefect-settings-context.mdx](docs/v3/api-ref/python/prefect-settings-context.mdx)
- [docs/v3/api-ref/python/prefect-utilities-collections.mdx](docs/v3/api-ref/python/prefect-utilities-collections.mdx)
- [docs/v3/concepts/server.mdx](docs/v3/concepts/server.mdx)
- [docs/v3/how-to-guides/deployments/run-deployments.mdx](docs/v3/how-to-guides/deployments/run-deployments.mdx)
- [docs/v3/how-to-guides/self-hosted/server-docker.mdx](docs/v3/how-to-guides/self-hosted/server-docker.mdx)
- [docs/v3/img/ui/marvin-ai.png](docs/v3/img/ui/marvin-ai.png)
- [justfile](justfile)
- [scripts/entrypoint.sh](scripts/entrypoint.sh)
- [scripts/generate-lower-bounds.py](scripts/generate-lower-bounds.py)
- [scripts/generate_api_ref.py](scripts/generate_api_ref.py)
- [scripts/generate_settings_types.py](scripts/generate_settings_types.py)
- [scripts/run_precommit_generation_scripts.py](scripts/run_precommit_generation_scripts.py)
- [src/prefect/_internal/send_entrypoint_logs.py](src/prefect/_internal/send_entrypoint_logs.py)
- [src/prefect/agent.py](src/prefect/agent.py)
- [src/prefect/cli/concurrency_limit.py](src/prefect/cli/concurrency_limit.py)
- [src/prefect/cli/deployment.py](src/prefect/cli/deployment.py)
- [src/prefect/cli/dev.py](src/prefect/cli/dev.py)
- [src/prefect/cli/flow_run.py](src/prefect/cli/flow_run.py)
- [src/prefect/cli/task_run.py](src/prefect/cli/task_run.py)
- [src/prefect/events/schemas/labelling.py](src/prefect/events/schemas/labelling.py)
- [src/prefect/exceptions.py](src/prefect/exceptions.py)
- [src/prefect/infrastructure/__init__.py](src/prefect/infrastructure/__init__.py)
- [src/prefect/infrastructure/base.py](src/prefect/infrastructure/base.py)
- [src/prefect/server/events/schemas/labelling.py](src/prefect/server/events/schemas/labelling.py)
- [src/prefect/settings/context.py](src/prefect/settings/context.py)
- [src/prefect/workers/__init__.py](src/prefect/workers/__init__.py)
- [src/prefect/workers/block.py](src/prefect/workers/block.py)
- [src/prefect/workers/cloud.py](src/prefect/workers/cloud.py)
- [tests/_internal/test_send_entrypoint_logs.py](tests/_internal/test_send_entrypoint_logs.py)
- [tests/cli/deployment/test_deployment_cli.py](tests/cli/deployment/test_deployment_cli.py)
- [tests/cli/test_dev.py](tests/cli/test_dev.py)
- [tests/cli/test_flow_run.py](tests/cli/test_flow_run.py)
- [tests/cli/test_task_run.py](tests/cli/test_task_run.py)
- [tests/scripts/test_generate_lower_bounds.py](tests/scripts/test_generate_lower_bounds.py)

</details>



This document covers the local development tools and utilities used for Prefect development, including CLI development commands, hot-reloading, Docker development containers, task automation, and documentation generation. For information about automated CI/CD pipelines and release processes, see [CI/CD Pipeline](#9.1).

## Overview

Prefect's development environment relies on modern Python tooling to ensure code quality, manage dependencies, and automate common development tasks. The development toolchain centers around `uv` for fast dependency management, `just` for task automation, and the `prefect dev` CLI for managing the local development server and UI.

## Prefect Dev CLI

The `prefect dev` command group provides a suite of tools for local development of the Prefect server, API, and User Interface. These commands are implemented using the `cyclopts` library and are defined in `src/prefect/cli/dev.py`.

### Editable Installation Requirement
All `prefect dev` commands require an **editable installation**. The utility function `_exit_with_error_if_not_editable_install` checks if the current Prefect module path is within `site-packages` or if a `pyproject.toml` exists in the development base path to ensure the developer has the full source repository available. [src/prefect/cli/dev.py:44-57]()

**Sources:** [src/prefect/cli/dev.py:44-57]()

### Development Commands

| Command | Function | Description |
| :--- | :--- | :--- |
| `prefect dev api` | `api()` | Starts a hot-reloading development API using `uvicorn` and `watchfiles`. |
| `prefect dev ui` | `ui()` | Starts a hot-reloading development UI server (Vite) using `npm run serve`. |
| `prefect dev start` | `start()` | Orchestrates both the API and UI simultaneously using a task group. |
| `prefect dev build-ui` | `build_ui()` | Installs dependencies and builds the UI locally, copying it to the static path. |
| `prefect dev build-docs` | `build_docs()` | Generates the OpenAPI `schema.json` from the server instance. |

**Sources:** [src/prefect/cli/dev.py:59-221]()

### Hot-Reloading Implementation
The `prefect dev api` command uses `watchfiles.awatch` to monitor the Prefect source directory. When changes are detected, it sends a `signal.SIGTERM` to the existing server process and restarts it.

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Watch as "watchfiles.awatch"
    participant Proc as "run_process (Uvicorn)"
    
    Dev->>Proc: "prefect dev api"
    Note over Proc: "Server starts via create_app()"
    Watch->>Dev: "Monitoring src/prefect"
    Dev->>Dev: "Edits src/prefect/server/api/server.py"
    Watch->>Proc: "Change detected"
    Watch->>Proc: "os.kill(server_pid, SIGTERM)"
    Note over Proc: "Server terminates"
    Watch->>Proc: "start_command()"
    Note over Proc: "Server restarts with new code"
```

**Sources:** [src/prefect/cli/dev.py:178-236]()

## Docker Development Infrastructure

Prefect uses a sophisticated Docker setup for both production images and local development/testing environments.

### The Multi-Stage Dockerfile
The primary `Dockerfile` uses multiple stages to build the V1 UI, V2 UI, and the Python distributable separately before combining them into a final image.

1.  **`sqlite-builder`**: Pulls pre-compiled SQLite binaries (built by `sqlite-builder.yaml`) to avoid compilation overhead. [Dockerfile:24-24]()
2.  **`ui-builder`**: Builds the Vue.js V1 UI from the `/ui` directory. [Dockerfile:27-46]()
3.  **`ui-v2-builder`**: Builds the React V2 UI from the `/ui-v2` directory (requires Node 22+). [Dockerfile:48-70]()
4.  **`python-builder`**: Uses `uv build` to create a source distribution (`.tar.gz`). [Dockerfile:75-103]()
5.  **`final`**: The runtime image based on `python-slim` or `conda`, installing the sdist and system dependencies like `git` (>= 2.47.3) and `tini`. [Dockerfile:122-188]()

**Sources:** [Dockerfile:1-188](), [.github/workflows/docker-images.yaml:118-142]()

## Task Automation with just

The `justfile` provides a unified interface for common development operations, replacing complex shell scripts with readable recipes.

### Documentation and Schema Generation
The `just` runner automates the generation of various schemas and reference docs by invoking scripts in the `scripts/` directory.

```mermaid
graph TD
    subgraph "Just Recipes"
        GenDocs["generate-docs"]
        GenOpenAPI["generate-openapi"]
        GenSettings["generate-settings"]
        GenYAML["generate-prefect-yaml-schema"]
        GenCLIDocs["generate-cli-docs"]
        GenExamples["generate-examples"]
    end

    subgraph "Code Entity Space"
        S1["scripts/generate_mintlify_openapi_docs.py"]
        S2["scripts/generate_settings_types.py"]
        S3["scripts/generate_settings_ref.py"]
        S4["scripts/generate_prefect_yaml_schema.py"]
        S5["scripts/generate_cli_docs.py"]
        S6["scripts/generate_example_pages.py"]
        API["prefect.server.api.server:create_app"]
    end

    GenDocs --> GenOpenAPI
    GenDocs --> GenSettings
    GenDocs --> GenYAML
    GenDocs --> GenCLIDocs
    GenDocs --> GenExamples

    GenOpenAPI --> API
    GenOpenAPI --> S1
    GenSettings --> S2
    GenSettings --> S3
    GenYAML --> S4
    GenCLIDocs --> S5
    GenExamples --> S6
```

**Sources:** [justfile:73-104](), [src/prefect/cli/dev.py:59-83](), [scripts/generate_settings_types.py:1-10]()

## CLI Utilities and Command Management

The CLI development tools also manage the lifecycle of various Prefect entities.

### Command Structure
Prefect uses `cyclopts` to define its CLI. The `dev` command is integrated into the main application via `prefect.cli._app`.

```mermaid
graph LR
    subgraph "Natural Language Space"
        DevCmd["'prefect dev' commands"]
        DeployCmd["'prefect deployment' commands"]
        FlowRunCmd["'prefect flow-run' commands"]
        TaskRunCmd["'prefect task-run' commands"]
        ConcurrencyLimitCmd["'prefect concurrency-limit' commands"]
    end

    subgraph "Code Entity Space"
        DEV_APP["prefect.cli.dev:dev_app"]
        DEPLOY_APP["prefect.cli.deployment:deployment_app"]
        FLOW_RUN_APP["prefect.cli.flow_run:flow_run_app"]
        TASK_RUN_APP["prefect.cli.task_run:task_run_app"]
        CONCURRENCY_LIMIT_APP["prefect.cli.concurrency_limit:concurrency_limit_app"]
        UTIL["prefect.cli._utilities:with_cli_exception_handling"]
    end

    DevCmd --> DEV_APP
    DeployCmd --> DEPLOY_APP
    FlowRunCmd --> FLOW_RUN_APP
    TaskRunCmd --> TASK_RUN_APP
    ConcurrencyLimitCmd --> CONCURRENCY_LIMIT_APP

    DEV_APP --> UTIL
    DEPLOY_APP --> UTIL
    FLOW_RUN_APP --> UTIL
    TASK_RUN_APP --> UTIL
    CONCURRENCY_LIMIT_APP --> UTIL
```

**Sources:** [src/prefect/cli/dev.py:36-41](), [src/prefect/cli/deployment.py:85-91](), [src/prefect/cli/flow_run.py:54-60](), [src/prefect/cli/task_run.py:30-36](), [src/prefect/cli/concurrency_limit.py:24-29]()

## Summary of Scripts Utilities

The `scripts/` directory contains various utilities for maintaining the codebase and its metadata:

| Script | Purpose |
| :--- | :--- |
| `generate_api_ref.py` | Orchestrates the generation of Python SDK reference documentation using `mdxify`. [scripts/generate_api_ref.py:1-10]() |
| `generate_settings_types.py` | Generates Python types and validation for `PrefectSettings` based on the settings schema. [scripts/generate_settings_types.py:1-10]() |
| `generate_settings_ref.py` | Generates the documentation for Prefect settings. |
| `generate_prefect_yaml_schema.py` | Generates the JSON schema for `prefect.yaml` files, used for IDE support. |
| `generate_cli_docs.py` | Generates documentation for CLI commands. |
| `generate_example_pages.py` | Generates example pages for the documentation. |
| `generate-lower-bounds.py` | Calculates the minimum supported versions for dependencies based on `pyproject.toml`. [scripts/generate-lower-bounds.py:1-10]() |
| `run_precommit_generation_scripts.py` | A wrapper to run all automated generation scripts during pre-commit hooks. [scripts/run_precommit_generation_scripts.py:1-10]() |
| `entrypoint.sh` | The standard entrypoint for Prefect Docker images, handling `tini` and environment setup. [scripts/entrypoint.sh:1-10]()
| `prepare_release_notes.py` | Prepares release notes for Prefect core from a GitHub draft release. [justfile:109-135]() |
| `prepare_integration_release_notes.py` | Prepares release notes for integration packages. [justfile:138-172]() |

**Sources:** [scripts/generate_api_ref.py:1-10](), [scripts/generate_settings_types.py:1-10](), [scripts/generate-lower-bounds.py:1-10](), [scripts/entrypoint.sh:1-10](), [justfile:109-172]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker-images.yaml](.github/workflows/docker-images.yaml)
- [.github/workflows/integration-tests.yaml](.github/workflows/integration-tests.yaml)
- [.github/workflows/prefect-aws-docker-images.yaml](.github/workflows/prefect-aws-docker-images.yaml)
- [.github/workflows/prefect-aws-docker-test.yaml](.github/workflows/prefect-aws-docker-test.yaml)
- [.github/workflows/prefect-azure-docker-images.yaml](.github/workflows/prefect-azure-docker-images.yaml)
- [.github/workflows/prefect-azure-docker-test.yaml](.github/workflows/prefect-azure-docker-test.yaml)
- [.github/workflows/prefect-gcp-docker-images.yaml](.github/workflows/prefect-gcp-docker-images.yaml)
- [.github/workflows/prefect-gcp-docker-test.yaml](.github/workflows/prefect-gcp-docker-test.yaml)
- [.github/workflows/python-tests.yaml](.github/workflows/python-tests.yaml)
- [.github/workflows/sqlite-builder.yaml](.github/workflows/sqlite-builder.yaml)
- [.github/workflows/time-docker-build.yaml](.github/workflows/time-docker-build.yaml)
- [.github/workflows/windows-tests.yaml](.github/workflows/windows-tests.yaml)
- [Dockerfile](Dockerfile)
- [Dockerfile.sqlite-builder](Dockerfile.sqlite-builder)
- [benches/cli-bench.toml](benches/cli-bench.toml)
- [client/Dockerfile](client/Dockerfile)
- [client/prefect-cli-stub](client/prefect-cli-stub)
- [scripts/run-integration-flows.py](scripts/run-integration-flows.py)
- [src/integrations/prefect-azure/Dockerfile](src/integrations/prefect-azure/Dockerfile)
- [src/integrations/prefect-gcp/Dockerfile](src/integrations/prefect-gcp/Dockerfile)
- [src/prefect/cli/__init__.py](src/prefect/cli/__init__.py)
- [src/prefect/logging/__init__.py](src/prefect/logging/__init__.py)
- [src/prefect/logging/configuration.py](src/prefect/logging/configuration.py)
- [src/prefect/logging/formatters.py](src/prefect/logging/formatters.py)
- [src/prefect/logging/handlers.py](src/prefect/logging/handlers.py)
- [src/prefect/logging/highlighters.py](src/prefect/logging/highlighters.py)
- [src/prefect/logging/loggers.py](src/prefect/logging/loggers.py)
- [src/prefect/logging/logging.yml](src/prefect/logging/logging.yml)
- [src/prefect/testing/utilities.py](src/prefect/testing/utilities.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/fixtures/api.py](tests/fixtures/api.py)
- [tests/fixtures/client.py](tests/fixtures/client.py)
- [tests/fixtures/database.py](tests/fixtures/database.py)
- [tests/test_highlighters.py](tests/test_highlighters.py)
- [tests/test_log_prints.py](tests/test_log_prints.py)
- [tests/test_logging.py](tests/test_logging.py)
- [tests/testing/test_utilites.py](tests/testing/test_utilites.py)

</details>



The Prefect testing infrastructure is designed to provide a robust, isolated, and scalable environment for validating the workflow orchestration engine, server API, and CLI. It leverages `pytest` as its primary runner and utilizes an extensive collection of fixtures to manage database state, API lifespans, and configuration profiles.

## Overview and Configuration

The base configuration for testing is defined in `tests/conftest.py` [tests/conftest.py:1-18](). This file modifies `pytest` behavior to:
*   Inject service flags into the CLI to include or exclude specific integration tests [tests/conftest.py:111-137]().
*   Override the test event loop to support asynchronous session-scoped and module-scoped fixtures [tests/conftest.py:169-173]().
*   Initialize a temporary Prefect settings profile before test collection to ensure a clean environment [tests/conftest.py:8-11]().
*   Register assertion rewrites for `prefect.testing.utilities` to improve diff display [tests/conftest.py:55-57]().

### CI Matrix and Test Selection
The `python-tests.yaml` workflow defines a complex matrix to cover multiple Python versions (3.10 to 3.14) and database backends (SQLite, Postgres) [.github/workflows/python-tests.yaml:151-159](). Tests are partitioned into logical groups:
*   **Server Tests**: `tests/server/` and `tests/events/server` [.github/workflows/python-tests.yaml:88-89]().
*   **Database Tests**: `tests/server/database/` [.github/workflows/python-tests.yaml:90-91]().
*   **Execution Tests**: Focused on the engine, including `test_flow_engine.py` and `test_task_engine.py` [.github/workflows/python-tests.yaml:134-148]().

**Sources:** [tests/conftest.py:1-173](), [.github/workflows/python-tests.yaml:49-160]()

## Database Fixtures

Database testing is centered around `PrefectDBInterface`, which abstracts the underlying storage (SQLite or PostgreSQL).

### Key Fixtures
*   **`db`**: Provides the active `PrefectDBInterface` instance [tests/fixtures/database.py:38-39]().
*   **`database_engine`**: Produces a SQLAlchemy engine and ensures all connections are disposed of after the test session by clearing the `ENGINES` and `TRACKER` globals [tests/fixtures/database.py:43-67]().
*   **`setup_db`**: Handles the creation of all database objects via `db.create_db()` prior to test execution [tests/fixtures/database.py:78-83]().
*   **`clear_db`**: An `autouse` fixture that deletes data from all tables before each test. It specifically targets `orm_models.Agent`, `orm_models.WorkPool`, and all tables in `orm_models.Base.metadata` [tests/fixtures/database.py:106-111](). It also clears the `ConcurrencyLeaseStorage` singleton to prevent test pollution [tests/fixtures/database.py:123-130]().
*   **`session`**: Provides an `AsyncSession` for interacting with the database within a test [tests/fixtures/database.py:135-138]().

### Data Flow: Database Test Setup
```mermaid
graph TD
    subgraph "Pytest Lifecycle"
        A["pytest_sessionstart"] --> B["setup_db fixture"]
        B --> C["db.create_db()"]
        C --> D["clear_db (autouse)"]
    end

    subgraph "Data Entities"
        D --> E["orm_models.Base.metadata"]
        E --> F["Delete all tables"]
        F --> G["Reset ConcurrencyLeaseStorage"]
    end

    subgraph "Test Execution"
        G --> H["session fixture"]
        H --> I["Test Logic"]
    end
```
**Sources:** [tests/fixtures/database.py:37-138](), [tests/conftest.py:157-197]()

## API and Client Fixtures

Prefect uses `FastAPI`'s `TestClient` and `httpx.AsyncClient` to test the orchestration API.

*   **`app`**: Creates a `FastAPI` application instance with a unique `PREFECT_SERVER_DOCKET_NAME` for each test to avoid Redis key collisions when using the `memory://` backend [tests/fixtures/api.py:20-26]().
*   **`client`**: Yields an `httpx.AsyncClient` configured with an `ASGITransport` to communicate directly with the app without network overhead [tests/fixtures/api.py:35-42]().
*   **`ephemeral_client_with_lifespan`**: Similar to `client`, but wraps the client in an `app_lifespan_context`, ensuring that background services are initialized [tests/fixtures/api.py:66-79]().
*   **`hosted_api_client`**: Used for testing against a real server URL (e.g., in integration tests) with a generous 30s timeout to handle CPU pressure during parallel runs [tests/fixtures/api.py:51-62]().

**Sources:** [tests/fixtures/api.py:20-111]()

## Logging Fixtures

The logging infrastructure is tested to ensure logs are correctly formatted, filtered, and transmitted to the API.

*   **`setup_logging`**: The core function that initializes the logging system based on `logging.yml` [src/prefect/logging/configuration.py:38-41]().
*   **`APILogHandler`**: A handler that sends logs to the `APILogWorker` for batched background transmission to the Prefect API [src/prefect/logging/handlers.py:113-119]().
*   **`dictConfigMock`**: A fixture used in tests to verify that `logging.config.dictConfig` is called with the expected configuration dictionary [tests/test_logging.py:106-114]().
*   **`LogEavesdropper`**: A utility to capture and inspect logs emitted during a test [prefect/logging/__init__.py:1-1]().

**Sources:** [src/prefect/logging/handlers.py:113-177](), [tests/test_logging.py:106-114](), [src/prefect/logging/logging.yml:1-130]()

## Testing Utilities

The `prefect.testing.utilities` module provides specialized tools for common testing patterns:

| Utility | Purpose |
| :--- | :--- |
| `prefect_test_harness` | Context manager that runs flows against a temporary local SQLite database and a `SubprocessASGIServer` [src/prefect/testing/utilities.py:121-190](). |
| `assert_does_not_warn` | Asserts that no warnings (or only specific ones) are raised during a block of code [src/prefect/testing/utilities.py:97-118](). |
| `exceptions_equal` | Compares exceptions by type and arguments, accounting for serialization [src/prefect/testing/utilities.py:44-52](). |
| `SubprocessASGIServer` | Spawns a real server in a subprocess for end-to-end testing [src/prefect/testing/utilities.py:34](). |
| `EventsWorker` | Used to test event processing by manually draining the worker [src/prefect/testing/utilities.py:25](). |

**Sources:** [src/prefect/testing/utilities.py:44-190]()

## Integration and End-to-End Testing

Integration tests are located in the `integration-tests/` directory and are executed via GitHub Actions to validate compatibility between different server and client versions.

### Workflow: Integration Tests
The `integration-tests.yaml` workflow sets up a complete environment:
1.  **Services**: Starts a `PostgreSQL` container [.github/workflows/integration-tests.yaml:32-45]().
2.  **Server**: Starts a Prefect server using `uv run prefect server start` [.github/workflows/integration-tests.yaml:89-99]().
3.  **Wait Utility**: Uses `scripts/wait-for-server.py` to ensure the API is reachable before proceeding [.github/workflows/integration-tests.yaml:99]().
4.  **Execution**: Runs `pytest integration-tests/` with `pytest-xdist` for parallelism [.github/workflows/integration-tests.yaml:107]().

### System Component Mapping
The following diagram maps the natural language testing concepts to their specific code entities used in the integration pipeline.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Direction1["E2E Flow Test"]
        Direction2["API Compatibility"]
        Direction3["Logging Validation"]
    end

    subgraph "Code Entity Space"
        Flow1["integration-tests/"]
        Client1["prefect-client-compatibility-tests"]
        Log1["APILogHandler"]
        
        Flow1 --> Server1["prefect server start"]
        Server1 --> DB1["postgresql+asyncpg"]
        Client1 --> Script1["scripts/wait-for-server.py"]
        Log1 --> Worker1["APILogWorker"]
    end
```

**Sources:** [.github/workflows/integration-tests.yaml:1-110](), [src/prefect/testing/utilities.py:121-181](), [src/prefect/logging/handlers.py:67-119]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/write-docs/SKILL.md](.claude/skills/write-docs/SKILL.md)
- [.claude/skills/write-docs/template-concept.mdx](.claude/skills/write-docs/template-concept.mdx)
- [.claude/skills/write-docs/template-howto.mdx](.claude/skills/write-docs/template-howto.mdx)
- [docs/.mintignore](docs/.mintignore)
- [docs/AGENTS.md](docs/AGENTS.md)
- [docs/docs.json](docs/docs.json)
- [docs/integrations/prefect-kubernetes/api-ref/prefect_kubernetes-flows.mdx](docs/integrations/prefect-kubernetes/api-ref/prefect_kubernetes-flows.mdx)
- [docs/integrations/prefect-kubernetes/api-ref/prefect_kubernetes-observer.mdx](docs/integrations/prefect-kubernetes/api-ref/prefect_kubernetes-observer.mdx)
- [docs/styles.css](docs/styles.css)
- [docs/v3/advanced/infrastructure-as-code.mdx](docs/v3/advanced/infrastructure-as-code.mdx)
- [docs/v3/api-ref/python/prefect-cli-block.mdx](docs/v3/api-ref/python/prefect-cli-block.mdx)
- [docs/v3/api-ref/python/prefect-cli-flow_run.mdx](docs/v3/api-ref/python/prefect-cli-flow_run.mdx)
- [docs/v3/api-ref/python/prefect-cli-server.mdx](docs/v3/api-ref/python/prefect-cli-server.mdx)
- [docs/v3/api-ref/python/prefect-cli-work_pool.mdx](docs/v3/api-ref/python/prefect-cli-work_pool.mdx)
- [docs/v3/api-ref/python/prefect-client-orchestration-__init__.mdx](docs/v3/api-ref/python/prefect-client-orchestration-__init__.mdx)
- [docs/v3/api-ref/python/prefect-client-schemas-actions.mdx](docs/v3/api-ref/python/prefect-client-schemas-actions.mdx)
- [docs/v3/api-ref/python/prefect-client-schemas-filters.mdx](docs/v3/api-ref/python/prefect-client-schemas-filters.mdx)
- [docs/v3/api-ref/python/prefect-client-schemas-objects.mdx](docs/v3/api-ref/python/prefect-client-schemas-objects.mdx)
- [docs/v3/api-ref/python/prefect-concurrency-asyncio.mdx](docs/v3/api-ref/python/prefect-concurrency-asyncio.mdx)
- [docs/v3/api-ref/python/prefect-concurrency-sync.mdx](docs/v3/api-ref/python/prefect-concurrency-sync.mdx)
- [docs/v3/api-ref/python/prefect-deployments-runner.mdx](docs/v3/api-ref/python/prefect-deployments-runner.mdx)
- [docs/v3/api-ref/python/prefect-deployments-steps-core.mdx](docs/v3/api-ref/python/prefect-deployments-steps-core.mdx)
- [docs/v3/api-ref/python/prefect-deployments-steps-pull.mdx](docs/v3/api-ref/python/prefect-deployments-steps-pull.mdx)
- [docs/v3/api-ref/python/prefect-events-clients.mdx](docs/v3/api-ref/python/prefect-events-clients.mdx)
- [docs/v3/api-ref/python/prefect-events-worker.mdx](docs/v3/api-ref/python/prefect-events-worker.mdx)
- [docs/v3/api-ref/python/prefect-flow_engine.mdx](docs/v3/api-ref/python/prefect-flow_engine.mdx)
- [docs/v3/api-ref/python/prefect-flows.mdx](docs/v3/api-ref/python/prefect-flows.mdx)
- [docs/v3/api-ref/python/prefect-futures.mdx](docs/v3/api-ref/python/prefect-futures.mdx)
- [docs/v3/api-ref/python/prefect-logging-configuration.mdx](docs/v3/api-ref/python/prefect-logging-configuration.mdx)
- [docs/v3/api-ref/python/prefect-runner-runner.mdx](docs/v3/api-ref/python/prefect-runner-runner.mdx)
- [docs/v3/api-ref/python/prefect-runner-storage.mdx](docs/v3/api-ref/python/prefect-runner-storage.mdx)
- [docs/v3/api-ref/python/prefect-server-api-server.mdx](docs/v3/api-ref/python/prefect-server-api-server.mdx)
- [docs/v3/api-ref/python/prefect-server-api-work_queues.mdx](docs/v3/api-ref/python/prefect-server-api-work_queues.mdx)
- [docs/v3/api-ref/python/prefect-server-api-workers.mdx](docs/v3/api-ref/python/prefect-server-api-workers.mdx)
- [docs/v3/api-ref/python/prefect-server-database-configurations.mdx](docs/v3/api-ref/python/prefect-server-database-configurations.mdx)
- [docs/v3/api-ref/python/prefect-server-database-orm_models.mdx](docs/v3/api-ref/python/prefect-server-database-orm_models.mdx)
- [docs/v3/api-ref/python/prefect-server-events-clients.mdx](docs/v3/api-ref/python/prefect-server-events-clients.mdx)
- [docs/v3/api-ref/python/prefect-server-models-artifacts.mdx](docs/v3/api-ref/python/prefect-server-models-artifacts.mdx)
- [docs/v3/api-ref/python/prefect-server-models-deployments.mdx](docs/v3/api-ref/python/prefect-server-models-deployments.mdx)
- [docs/v3/api-ref/python/prefect-server-models-task_runs.mdx](docs/v3/api-ref/python/prefect-server-models-task_runs.mdx)
- [docs/v3/api-ref/python/prefect-server-models-work_queues.mdx](docs/v3/api-ref/python/prefect-server-models-work_queues.mdx)
- [docs/v3/api-ref/python/prefect-server-models-workers.mdx](docs/v3/api-ref/python/prefect-server-models-workers.mdx)
- [docs/v3/api-ref/python/prefect-server-schemas-actions.mdx](docs/v3/api-ref/python/prefect-server-schemas-actions.mdx)
- [docs/v3/api-ref/python/prefect-server-schemas-core.mdx](docs/v3/api-ref/python/prefect-server-schemas-core.mdx)
- [docs/v3/api-ref/python/prefect-server-services-task_run_recorder.mdx](docs/v3/api-ref/python/prefect-server-services-task_run_recorder.mdx)
- [docs/v3/api-ref/python/prefect-server-utilities-worker_channel.mdx](docs/v3/api-ref/python/prefect-server-utilities-worker_channel.mdx)
- [docs/v3/api-ref/python/prefect-settings-models-server-database.mdx](docs/v3/api-ref/python/prefect-settings-models-server-database.mdx)
- [docs/v3/api-ref/python/prefect-settings-sources.mdx](docs/v3/api-ref/python/prefect-settings-sources.mdx)
- [docs/v3/api-ref/python/prefect-states.mdx](docs/v3/api-ref/python/prefect-states.mdx)
- [docs/v3/api-ref/python/prefect-task_engine.mdx](docs/v3/api-ref/python/prefect-task_engine.mdx)
- [docs/v3/api-ref/python/prefect-task_runners.mdx](docs/v3/api-ref/python/prefect-task_runners.mdx)
- [docs/v3/api-ref/python/prefect-tasks.mdx](docs/v3/api-ref/python/prefect-tasks.mdx)
- [docs/v3/api-ref/python/prefect-testing-utilities.mdx](docs/v3/api-ref/python/prefect-testing-utilities.mdx)
- [docs/v3/api-ref/python/prefect-utilities-engine.mdx](docs/v3/api-ref/python/prefect-utilities-engine.mdx)
- [docs/v3/api-ref/python/prefect-utilities-processutils.mdx](docs/v3/api-ref/python/prefect-utilities-processutils.mdx)
- [docs/v3/api-ref/python/prefect-utilities-templating.mdx](docs/v3/api-ref/python/prefect-utilities-templating.mdx)
- [docs/v3/concepts/automations.mdx](docs/v3/concepts/automations.mdx)
- [docs/v3/concepts/slas.mdx](docs/v3/concepts/slas.mdx)
- [docs/v3/concepts/task-runners.mdx](docs/v3/concepts/task-runners.mdx)
- [docs/v3/concepts/workers.mdx](docs/v3/concepts/workers.mdx)
- [docs/v3/examples/resume-flow-run-on-pr-merge.mdx](docs/v3/examples/resume-flow-run-on-pr-merge.mdx)
- [docs/v3/get-started/index.mdx](docs/v3/get-started/index.mdx)
- [docs/v3/how-to-guides/ai/flow-run-log-summaries.mdx](docs/v3/how-to-guides/ai/flow-run-log-summaries.mdx)
- [docs/v3/how-to-guides/ai/index.mdx](docs/v3/how-to-guides/ai/index.mdx)
- [docs/v3/how-to-guides/ai/use-prefect-mcp-server.mdx](docs/v3/how-to-guides/ai/use-prefect-mcp-server.mdx)
- [docs/v3/how-to-guides/deployment_infra/managed-aws-federated-identity.mdx](docs/v3/how-to-guides/deployment_infra/managed-aws-federated-identity.mdx)
- [docs/v3/how-to-guides/deployment_infra/managed.mdx](docs/v3/how-to-guides/deployment_infra/managed.mdx)
- [docs/v3/how-to-guides/deployment_infra/serverless.mdx](docs/v3/how-to-guides/deployment_infra/serverless.mdx)
- [docs/v3/how-to-guides/index.mdx](docs/v3/how-to-guides/index.mdx)
- [docs/v3/release-notes/cloud/index.mdx](docs/v3/release-notes/cloud/index.mdx)
- [docs/v3/release-notes/oss/version-3-0.mdx](docs/v3/release-notes/oss/version-3-0.mdx)
- [docs/v3/release-notes/oss/version-3-1.mdx](docs/v3/release-notes/oss/version-3-1.mdx)
- [docs/v3/release-notes/oss/version-3-2.mdx](docs/v3/release-notes/oss/version-3-2.mdx)
- [docs/v3/release-notes/oss/version-3-3.mdx](docs/v3/release-notes/oss/version-3-3.mdx)
- [docs/v3/release-notes/oss/version-3-4.mdx](docs/v3/release-notes/oss/version-3-4.mdx)
- [docs/v3/release-notes/oss/version-3-7.mdx](docs/v3/release-notes/oss/version-3-7.mdx)
- [examples/resume_flow_run_on_pr_merge.py](examples/resume_flow_run_on_pr_merge.py)
- [scripts/backfill_release_notes.py](scripts/backfill_release_notes.py)
- [scripts/prepare_release_notes.py](scripts/prepare_release_notes.py)

</details>



## Purpose and Scope

The Prefect documentation system is a multi-layered infrastructure designed to generate, validate, and host technical content. It currently supports two primary documentation engines: **Mintlify** (for the modern user-facing docs at `docs.prefect.io`) and **MkDocs** (for the SDK-specific reference). The system automates the generation of OpenAPI schemas, Python API references, and settings documentation directly from the source code.

## Documentation Configuration and Structure

### Mintlify Configuration (`docs.json`)
The primary documentation configuration is defined in `docs/docs.json`. This file adheres to the Mintlify schema and controls the global appearance, navigation, and integrations of the documentation site.

- **Navigation**: Organized into tabs (e.g., "Getting Started", "Concepts", "How-to Guides") with nested groups and pages [docs/docs.json:58-128]().
- **Appearance**: Defines brand colors (Prefect Blue: `#2D6DF6`) and logo paths [docs/docs.json:12-16](), [docs/docs.json:46-50]().
- **Integrations**: Includes Google Analytics 4 (GA4) and Google Tag Manager (GTM) for engagement tracking [docs/docs.json:38-45]().
- **Contextual Menu**: Configured to allow users to "copy" and "view" markdown directly from the rendered pages [docs/docs.json:17-22]().

### Content Organization
The documentation source files are primarily MDX (Markdown with JSX), allowing for interactive components.

| Directory | Content Type |
| :--- | :--- |
| `docs/v3/concepts/` | High-level architectural and functional explanations [docs/docs.json:73-128](). |
| `docs/v3/how-to-guides/` | Task-oriented guides for workflows and deployments [docs/docs.json:129-206](). |
| `docs/v3/api-ref/` | Auto-generated reference for Python and REST APIs [docs/v3/api-ref/python/prefect-server-api-server.mdx:1-6](). |
| `docs/v3/release-notes/` | Version-specific changes for OSS and Integrations [docs/v3/release-notes/index.mdx:7-43](). |

Sources: [docs/docs.json:1-128](), [docs/v3/release-notes/index.mdx:1-50]()

## Automated Reference Generation

Prefect uses scripts to ensure documentation stays in sync with the codebase. These scripts extract metadata from Python classes and Pydantic models.

### Settings Reference Generation
The documentation system includes a comprehensive reference for all `prefect.settings` configurations. This documents every configuration option available, including:
- **Type**: Data type (e.g., `string`, `boolean`).
- **Default Value**: The out-of-the-box setting.
- **Environment Variables**: The `PREFECT_*` mapping for each setting (e.g., `PREFECT_SERVER_SERVICES_SCHEDULER_ENABLED`).
- **Migration Mapping**: Legacy names (e.g., `PREFECT_API_DATABASE_*`) are documented as replaced by modern names (e.g., `PREFECT_SERVER_DATABASE_*`) [docs/v3/release-notes/oss/version-3-7.mdx:29]().

### API Reference (Mdxify)
For integration packages (like `prefect-aws` and `prefect-redis`), the system uses a process referred to as `mdxify` to generate API reference docs [docs/v3/release-notes/integrations/prefect-aws.mdx:68](), [docs/v3/release-notes/integrations/prefect-redis.mdx:62](). This converts Python docstrings into MDX files with GitHub source links.

**API Doc Data Flow**
```mermaid
graph TD
    subgraph "SourceCodeSpace [Source Code Space]"
        BaseWorker["BaseWorker Class<br/>src/prefect/workers/base.py"]
        Settings["Settings Model<br/>src/prefect/settings.py"]
        ServerAPI["FastAPI Server<br/>src/prefect/server/api/server.py"]
    end

    subgraph "GenerationScripts [Generation Scripts]"
        GenSettings["scripts/generate_settings_ref.py"]
        Mdxify["Mdxify / API Ref Scripts"]
        GenCLI["justfile: generate-cli-docs"]
    end

    subgraph "DocumentationSpace [Documentation Space]"
        SettingsMDX["docs/v3/api-ref/settings-ref.mdx"]
        WorkerMDX["docs/v3/api-ref/python/prefect-workers-base.mdx"]
        ServerMDX["docs/v3/api-ref/python/prefect-server-api-server.mdx"]
    end

    Settings --> GenSettings
    GenSettings --> SettingsMDX
    BaseWorker --> Mdxify
    Mdxify --> WorkerMDX
    ServerAPI --> Mdxify
    Mdxify --> ServerMDX
```
Sources: [docs/v3/api-ref/python/prefect-workers-base.mdx:102-166](), [docs/v3/api-ref/python/prefect-server-api-server.mdx:1-10](), [docs/v3/release-notes/integrations/prefect-aws.mdx:68](), [docs/v3/release-notes/oss/version-3-4.mdx:25]()

## Documentation Build and Validation

### Broken Link Checking
The repository includes a GitHub Action workflow `.github/workflows/docs-broken-links.yaml` that periodically scans the documentation for dead internal and external links [.github/workflows/docs-broken-links.yaml]().

### Build Tools
- **Justfile**: The `justfile` includes recipes like `generate-cli-docs` to automate the extraction of CLI command help text into documentation [docs/v3/release-notes/oss/version-3-4.mdx:25]().
- **Mintlify CLI**: Developers can preview docs locally using the Mintlify environment.

**Documentation Build Pipeline**
```mermaid
graph LR
    subgraph "InputSpace [Input]"
        MDX["MDX/Markdown Files"]
        PySource["Python Source Code"]
        DocsJSON["docs/docs.json Config"]
    end

    subgraph "ProcessingSpace [Processing]"
        Scripts["scripts/prepare_release_notes.py"]
        Mintlify["Mintlify Engine"]
        MdxifyTool["mdxify (API Ref Gen)"]
    end

    subgraph "OutputSpace [Output]"
        CloudDocs["docs.prefect.io<br/>(User Guides & API Ref)"]
    end

    MDX --> Mintlify
    DocsJSON --> Mintlify
    PySource --> MdxifyTool
    MdxifyTool --> MDX
    PySource --> Scripts
    Scripts --> MDX
    Mintlify --> CloudDocs
```
Sources: [docs/v3/release-notes/oss/version-3-4.mdx:25](), [docs/docs.json:1-50](), [scripts/prepare_release_notes.py]()

## Release Notes System
Release notes are organized by version and category (OSS vs. Integrations).
- **Structure**: Notes are categorized into "Enhancements", "Bug Fixes", "Development & Tidiness", and "Documentation" [docs/v3/release-notes/oss/version-3-6.mdx:9-27]().
- **Automation**: The script `scripts/prepare_release_notes.py` assists in aggregating PR titles and authors for new releases [scripts/prepare_release_notes.py]().
- **Integration Specifics**: Integration notes (e.g., `prefect-aws`, `prefect-redis`) track the minimum required `prefect` version to ensure compatibility [docs/v3/release-notes/integrations/prefect-aws.mdx:27](), [docs/v3/release-notes/integrations/prefect-redis.mdx:20]().

Sources: [docs/v3/release-notes/index.mdx:7-43](), [docs/v3/release-notes/oss/version-3-6.mdx:5-29](), [docs/v3/release-notes/integrations/prefect-aws.mdx:1-180]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/v3/api-ref/rest-api/server/schema.json](docs/v3/api-ref/rest-api/server/schema.json)
- [docs/v3/api-ref/settings-ref.mdx](docs/v3/api-ref/settings-ref.mdx)
- [schemas/settings.schema.json](schemas/settings.schema.json)
- [scripts/events-coverage](scripts/events-coverage)
- [src/prefect/_internal/compatibility/deprecated.py](src/prefect/_internal/compatibility/deprecated.py)
- [src/prefect/assets/__init__.py](src/prefect/assets/__init__.py)
- [src/prefect/assets/core.py](src/prefect/assets/core.py)
- [src/prefect/assets/materialize.py](src/prefect/assets/materialize.py)
- [src/prefect/automations.py](src/prefect/automations.py)
- [src/prefect/blocks/core.py](src/prefect/blocks/core.py)
- [src/prefect/cli/_app.py](src/prefect/cli/_app.py)
- [src/prefect/cli/_worker_utils.py](src/prefect/cli/_worker_utils.py)
- [src/prefect/cli/block.py](src/prefect/cli/block.py)
- [src/prefect/cli/config.py](src/prefect/cli/config.py)
- [src/prefect/cli/flow.py](src/prefect/cli/flow.py)
- [src/prefect/cli/profile.py](src/prefect/cli/profile.py)
- [src/prefect/cli/worker.py](src/prefect/cli/worker.py)
- [src/prefect/client/orchestration/_automations/__init__.py](src/prefect/client/orchestration/_automations/__init__.py)
- [src/prefect/client/orchestration/_automations/client.py](src/prefect/client/orchestration/_automations/client.py)
- [src/prefect/client/schemas/schedules.py](src/prefect/client/schemas/schedules.py)
- [src/prefect/context.py](src/prefect/context.py)
- [src/prefect/deployments/deployments.py](src/prefect/deployments/deployments.py)
- [src/prefect/deployments/runner.py](src/prefect/deployments/runner.py)
- [src/prefect/engine.py](src/prefect/engine.py)
- [src/prefect/events/__init__.py](src/prefect/events/__init__.py)
- [src/prefect/events/actions.py](src/prefect/events/actions.py)
- [src/prefect/events/filters.py](src/prefect/events/filters.py)
- [src/prefect/events/schemas/automations.py](src/prefect/events/schemas/automations.py)
- [src/prefect/events/schemas/deployment_triggers.py](src/prefect/events/schemas/deployment_triggers.py)
- [src/prefect/flow_engine.py](src/prefect/flow_engine.py)
- [src/prefect/flows.py](src/prefect/flows.py)
- [src/prefect/futures.py](src/prefect/futures.py)
- [src/prefect/results.py](src/prefect/results.py)
- [src/prefect/runner/__init__.py](src/prefect/runner/__init__.py)
- [src/prefect/runner/runner.py](src/prefect/runner/runner.py)
- [src/prefect/runner/server.py](src/prefect/runner/server.py)
- [src/prefect/serializers.py](src/prefect/serializers.py)
- [src/prefect/server/schemas/schedules.py](src/prefect/server/schemas/schedules.py)
- [src/prefect/server/utilities/server.py](src/prefect/server/utilities/server.py)
- [src/prefect/settings/__init__.py](src/prefect/settings/__init__.py)
- [src/prefect/settings/_types.py](src/prefect/settings/_types.py)
- [src/prefect/settings/base.py](src/prefect/settings/base.py)
- [src/prefect/settings/legacy.py](src/prefect/settings/legacy.py)
- [src/prefect/settings/models/experiments.py](src/prefect/settings/models/experiments.py)
- [src/prefect/settings/models/root.py](src/prefect/settings/models/root.py)
- [src/prefect/settings/models/server/services.py](src/prefect/settings/models/server/services.py)
- [src/prefect/settings/profiles.py](src/prefect/settings/profiles.py)
- [src/prefect/settings/profiles.toml](src/prefect/settings/profiles.toml)
- [src/prefect/settings/sources.py](src/prefect/settings/sources.py)
- [src/prefect/states.py](src/prefect/states.py)
- [src/prefect/task_engine.py](src/prefect/task_engine.py)
- [src/prefect/tasks.py](src/prefect/tasks.py)
- [src/prefect/testing/cli.py](src/prefect/testing/cli.py)
- [src/prefect/transactions.py](src/prefect/transactions.py)
- [src/prefect/types/__init__.py](src/prefect/types/__init__.py)
- [src/prefect/types/_datetime.py](src/prefect/types/_datetime.py)
- [src/prefect/types/names.py](src/prefect/types/names.py)
- [src/prefect/utilities/templating/__init__.py](src/prefect/utilities/templating/__init__.py)
- [src/prefect/workers/_cleanup.py](src/prefect/workers/_cleanup.py)
- [src/prefect/workers/_worker_channel/__init__.py](src/prefect/workers/_worker_channel/__init__.py)
- [src/prefect/workers/_worker_channel/_protocol.py](src/prefect/workers/_worker_channel/_protocol.py)
- [src/prefect/workers/_worker_channel/_state.py](src/prefect/workers/_worker_channel/_state.py)
- [src/prefect/workers/_worker_channel/_sync.py](src/prefect/workers/_worker_channel/_sync.py)
- [src/prefect/workers/_worker_channel/_transport.py](src/prefect/workers/_worker_channel/_transport.py)
- [src/prefect/workers/base.py](src/prefect/workers/base.py)
- [src/prefect/workers/process.py](src/prefect/workers/process.py)
- [src/prefect/workers/server.py](src/prefect/workers/server.py)
- [tests/_internal/compatibility/test_deprecated.py](tests/_internal/compatibility/test_deprecated.py)
- [tests/blocks/test_core.py](tests/blocks/test_core.py)
- [tests/cli/deployment/test_deployment_run.py](tests/cli/deployment/test_deployment_run.py)
- [tests/cli/test_block.py](tests/cli/test_block.py)
- [tests/cli/test_config.py](tests/cli/test_config.py)
- [tests/cli/test_flow.py](tests/cli/test_flow.py)
- [tests/cli/test_profile.py](tests/cli/test_profile.py)
- [tests/cli/test_prompts.py](tests/cli/test_prompts.py)
- [tests/cli/test_worker.py](tests/cli/test_worker.py)
- [tests/client/schemas/test_schedules.py](tests/client/schemas/test_schedules.py)
- [tests/events/client/test_automations_server_compatibility.py](tests/events/client/test_automations_server_compatibility.py)
- [tests/events/client/test_deployment_trigger_schema.py](tests/events/client/test_deployment_trigger_schema.py)
- [tests/events/client/test_events_schema.py](tests/events/client/test_events_schema.py)
- [tests/events/server/actions/test_deleting_flow_run.py](tests/events/server/actions/test_deleting_flow_run.py)
- [tests/events/server/test_events_counts.py](tests/events/server/test_events_counts.py)
- [tests/fixtures/storage.py](tests/fixtures/storage.py)
- [tests/results/test_flow_results.py](tests/results/test_flow_results.py)
- [tests/results/test_result_record.py](tests/results/test_result_record.py)
- [tests/results/test_result_store.py](tests/results/test_result_store.py)
- [tests/results/test_task_results.py](tests/results/test_task_results.py)
- [tests/runner/test_runner.py](tests/runner/test_runner.py)
- [tests/server/api/test_pagination.py](tests/server/api/test_pagination.py)
- [tests/server/orchestration/api/test_run_history.py](tests/server/orchestration/api/test_run_history.py)
- [tests/server/schemas/test_schedules.py](tests/server/schemas/test_schedules.py)
- [tests/server/utilities/test_server.py](tests/server/utilities/test_server.py)
- [tests/test_assets.py](tests/test_assets.py)
- [tests/test_automations.py](tests/test_automations.py)
- [tests/test_context.py](tests/test_context.py)
- [tests/test_datetime.py](tests/test_datetime.py)
- [tests/test_flow_engine.py](tests/test_flow_engine.py)
- [tests/test_flows.py](tests/test_flows.py)
- [tests/test_futures.py](tests/test_futures.py)
- [tests/test_serializers.py](tests/test_serializers.py)
- [tests/test_settings.py](tests/test_settings.py)
- [tests/test_states.py](tests/test_states.py)
- [tests/test_task_engine.py](tests/test_task_engine.py)
- [tests/test_tasks.py](tests/test_tasks.py)
- [tests/test_transactions.py](tests/test_transactions.py)
- [tests/test_types.py](tests/test_types.py)
- [tests/utilities/test_templating.py](tests/utilities/test_templating.py)
- [tests/workers/test_base_worker.py](tests/workers/test_base_worker.py)
- [tests/workers/test_cleanup.py](tests/workers/test_cleanup.py)
- [tests/workers/test_process_worker.py](tests/workers/test_process_worker.py)
- [ui-v2/src/api/prefect.ts](ui-v2/src/api/prefect.ts)
- [ui-v2/src/components/automations/action-details/action-details.stories.tsx](ui-v2/src/components/automations/action-details/action-details.stories.tsx)
- [ui-v2/src/components/automations/action-details/action-details.tsx](ui-v2/src/components/automations/action-details/action-details.tsx)
- [ui-v2/src/components/schemas/types/errors.ts](ui-v2/src/components/schemas/types/errors.ts)

</details>



This glossary defines codebase-specific terms, jargon, and domain concepts used throughout the Prefect repository. It provides technical definitions and maps these concepts to their primary implementations in the code.

## Core Concepts

### Flow
A **Flow** is the basic unit of a Prefect workflow. It is defined using the `@flow` decorator, which wraps a Python function and provides it with an entrypoint to the Prefect engine. Flows manage state transitions, handle retries, and provide a structured execution context for tasks.

*   **Implementation**: The `Flow` class encapsulates the workflow logic and configuration [src/prefect/flows.py:145-182]().
*   **Decorator**: The `@flow` decorator is the primary interface for users to define workflows [src/prefect/flows.py:1021-1050]().
*   **Execution**: Flows are executed by the `run_flow` function within the engine [src/prefect/engine.py:178-181]().

### Task
A **Task** is a discrete unit of work within a flow. Tasks are defined using the `@task` decorator. Unlike regular functions, tasks can be retried, cached, and their execution is tracked by the Prefect API.

*   **Implementation**: Defined in the `Task` class [src/prefect/tasks.py:448-470]().
*   **Configuration**: Options such as `retries`, `cache_policy`, and `timeout_seconds` are managed via `TaskOptions` [src/prefect/tasks.py:125-162]().
*   **Hashing**: Task inputs can be hashed to support caching via `task_input_hash` [src/prefect/tasks.py:165-188]().

### State
**States** represent the status of a flow or task run at a specific point in time (e.g., `Scheduled`, `Pending`, `Running`, `Completed`, `Failed`). State transitions are governed by orchestration policies.

*   **Definitions**: Located in the `prefect.states` module [src/prefect/states.py:1-50]().
*   **Transitions**: Managed during execution to reflect the current lifecycle stage of a run [src/prefect/task_engine.py:92-102]().

### Prefect Future
A **Prefect Future** is a handle to the asynchronous execution of a task or flow run. It allows the caller to wait for a result or check the state of an execution happening in a separate thread, process, or infrastructure.

*   **Base Class**: `PrefectFuture` defines the abstract interface for waiting and retrieving results [src/prefect/futures.py:37-130]().
*   **Task Futures**: `PrefectTaskRunFuture` represents the eventual result of a task run [src/prefect/futures.py:141-160]().
*   **Concurrent Futures**: `PrefectWrappedFuture` wraps another future object [src/prefect/futures.py:170-187]().

Sources: [src/prefect/engine.py:178-181](), [src/prefect/flows.py:145-182](), [src/prefect/flows.py:1021-1050](), [src/prefect/futures.py:37-130](), [src/prefect/futures.py:141-160](), [src/prefect/futures.py:170-187](), [src/prefect/states.py:1-50](), [src/prefect/task_engine.py:92-102](), [src/prefect/tasks.py:125-162](), [src/prefect/tasks.py:165-188](), [src/prefect/tasks.py:448-470]()

---

## Infrastructure & Orchestration

### Deployment
A **Deployment** is a server-side concept that encapsulates a flow, its configuration, and its schedule. It allows flows to be triggered via the API or on a recurring basis.

*   **Runner Deployment**: Used by the `Runner` to manage local or remote execution of flows [src/prefect/deployments/runner.py:45-50]().
*   **Storage**: Deployments can use various storage backends, such as `LocalFileSystem` or `ReadableDeploymentStorage` [src/prefect/flows.py:70-71]().

### Worker
A **Worker** is a long-running process that polls a **Work Pool** for scheduled flow runs. When a run is found, the worker is responsible for "spinning up" the necessary infrastructure (e.g., a Kubernetes job or a Docker container) to execute the flow.

*   **Base Class**: `BaseWorker` provides the foundation for all worker implementations [src/prefect/workers/base.py:1-100]().
*   **Job Configuration**: Workers use a `BaseJobConfiguration` to define how infrastructure should be provisioned [src/prefect/workers/base.py:129-158]().

### Runner
The **Runner** is a lighter-weight alternative to workers, designed for users who want to manage their own long-running processes to execute flows without dynamic infrastructure provisioning.

*   **Implementation**: Managed by the `Runner` class in `prefect.runner.runner` [src/prefect/runner/runner.py:60-70]().

Sources: [src/prefect/deployments/runner.py:45-50](), [src/prefect/flows.py:70-71](), [src/prefect/runner/runner.py:60-70](), [src/prefect/workers/base.py:1-100](), [src/prefect/workers/base.py:129-158]()

---

## System Glossary Diagram: Execution Flow

The following diagram maps natural language concepts of "Running a Flow" to the specific code entities that handle each step.

"Natural Language to Code Mapping: Execution"
```mermaid
graph TD
    subgraph "User Space"
        A["@flow decorator"] --> B["Flow Object (prefect.flows.Flow)"]
    end

    subgraph "Engine Space (src/prefect/engine.py)"
        B --> C["run_flow()"]
        C --> D["handle_engine_signals()"]
        D --> E["FlowRunContext (prefect.context.FlowRunContext)"]
    end

    subgraph "Task Execution (src/prefect/task_engine.py)"
        E --> F["Task.submit()"]
        F --> G["PrefectFuture (prefect.futures.PrefectFuture)"]
        G --> H["SyncTaskRunEngine (prefect.task_engine.SyncTaskRunEngine)"]
    end

    subgraph "State & Storage"
        H --> I["ResultStore (prefect.results.ResultStore)"]
        H --> J["State Transition (prefect.states.State)"]
    end

    style A stroke-dasharray: 5 5
    style B fill:none
    style C fill:none
    style G fill:none
```
Sources: [src/prefect/engine.py:62-101](), [src/prefect/flows.py:145-182](), [src/prefect/futures.py:37-52](), [src/prefect/tasks.py:448-470](), [src/prefect/task_engine.py:133-149](), [src/prefect/context.py:163-164](), [src/prefect/results.py:1-50](), [src/prefect/states.py:1-50]()

---

## Configuration & Context

### Block
**Blocks** are a primitive for storing configuration and providing a consistent interface to external systems (e.g., S3 buckets, Slack webhooks, Database credentials). Blocks are versioned and their schemas are stored on the Prefect Server.

*   **Base Class**: `Block` inherits from Pydantic's `BaseModel` and handles registration and encryption [src/prefect/blocks/core.py:29-41]().
*   **Registration**: Handled via `Block.register_type_and_schema()` and `block_schema_to_key` [src/prefect/blocks/core.py:90-97]().

### Context
**Contexts** are thread-local or task-local storage objects used to pass metadata (like the current `flow_run_id` or `settings`) through the call stack without explicit argument passing.

*   **Flow Run Context**: `FlowRunContext` stores information about the currently executing flow [src/prefect/context.py:163-164]().
*   **Task Run Context**: `TaskRunContext` stores information about the currently executing task [src/prefect/context.py:164-165]().
*   **Serialization**: Contexts can be serialized for propagation across processes via `serialize_context` [src/prefect/context.py:112-143]().

### Profile
A **Profile** is a named collection of Prefect settings. Users can switch between profiles (e.g., `default`, `production`) to change which API URL or database they are interacting with.

*   **Implementation**: Managed via the `Profile` class [src/prefect/settings.py:58-58]().
*   **CLI**: The `prefect profile` command group manages these configurations [src/prefect/cli/profile.py:1-20]().

Sources: [src/prefect/blocks/core.py:29-41](), [src/prefect/blocks/core.py:90-97](), [src/prefect/cli/profile.py:1-20](), [src/prefect/context.py:112-143](), [src/prefect/context.py:163-164](), [src/prefect/context.py:164-165](), [src/prefect/settings.py:58-58]()

---

## Technical Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Pydantic** | The library used for data validation and settings management throughout the codebase. | [src/prefect/blocks/core.py:29-41]() |
| **Hydration** | The process of reconstructing a complex Python object (like a Context) from a serialized dictionary. | [src/prefect/context.py:147-164]() |
| **Result Store** | The abstraction responsible for persisting and retrieving the return values of flows and tasks. | [src/prefect/results.py:1-50]() |
| **Transaction** | A scope for atomic operations that can be committed or rolled back, often used with tasks. | [src/prefect/transactions.py:1-50]() |

Sources: [src/prefect/blocks/core.py:29-41](), [src/prefect/context.py:147-164](), [src/prefect/results.py:1-50](), [src/prefect/transactions.py:1-50]()

---

## System Glossary Diagram: Configuration & Storage

The following diagram bridges the "Natural Language" concept of "Storing Configuration" to the "Code Entity Space" of Blocks and Settings.

"Natural Language to Code Mapping: Configuration"
```mermaid
graph LR
    subgraph "Configuration Interface"
        A["prefect.yaml"] -- "Loaded by" --> B["Deployment Config (prefect.deployments.deployments.Deployment)"]
        C["prefect profile"] -- "Updates" --> D["ProfilesCollection (prefect.settings.profiles.ProfilesCollection)"]
    end

    subgraph "Logic Entities"
        D -- "Populates" --> E["SettingsContext (prefect.context.SettingsContext)"]
        F["Block.load()"] -- "Fetches" --> G["BlockDocument (prefect.client.schemas.BlockDocument)"]
    end

    subgraph "Storage & API"
        G -- "Schema defined by" --> H["BlockSchema (prefect.client.schemas.BlockSchema)"]
        H -- "Stored in" --> I["Prefect API Client (prefect.client.orchestration.PrefectClient)"]
        E -- "Environment" --> J["Settings Model (prefect.settings.Settings)"]
    end

    style I stroke-width:2px
    style J fill:none
```
Sources: [src/prefect/blocks/core.py:48-60](), [src/prefect/client/schemas/schedules.py:1-50](), [src/prefect/context.py:125-126](), [src/prefect/deployments/deployments.py:1-50](), [src/prefect/settings.py:1-50](), [src/prefect/settings/sources.py:1-50]()