<!-- source: DeepWiki mcp.deepwiki.com · repo PrefectHQ/prefect · page 10 Glossary · fetched 2026-11-19 -->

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