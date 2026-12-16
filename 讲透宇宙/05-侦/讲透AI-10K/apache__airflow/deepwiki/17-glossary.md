<!-- source: DeepWiki mcp.deepwiki.com · repo apache/airflow · page 17 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/1-airflow_bug_report.yml](.github/ISSUE_TEMPLATE/1-airflow_bug_report.yml)
- [.github/ISSUE_TEMPLATE/2-feature_request.yml](.github/ISSUE_TEMPLATE/2-feature_request.yml)
- [README.md](README.md)
- [RELEASE_NOTES.rst](RELEASE_NOTES.rst)
- [airflow-core/docs/core-concepts/backfill.rst](airflow-core/docs/core-concepts/backfill.rst)
- [airflow-core/docs/core-concepts/dag-run.rst](airflow-core/docs/core-concepts/dag-run.rst)
- [airflow-core/docs/core-concepts/xcoms.rst](airflow-core/docs/core-concepts/xcoms.rst)
- [airflow-core/docs/installation/supported-versions.rst](airflow-core/docs/installation/supported-versions.rst)
- [airflow-core/docs/installation/upgrading_to_airflow3.rst](airflow-core/docs/installation/upgrading_to_airflow3.rst)
- [airflow-core/docs/migrations-ref.rst](airflow-core/docs/migrations-ref.rst)
- [airflow-core/docs/operators-and-hooks-ref.rst](airflow-core/docs/operators-and-hooks-ref.rst)
- [airflow-core/docs/troubleshooting.rst](airflow-core/docs/troubleshooting.rst)
- [airflow-core/newsfragments/72100.significant.rst](airflow-core/newsfragments/72100.significant.rst)
- [airflow-core/src/airflow/assets/manager.py](airflow-core/src/airflow/assets/manager.py)
- [airflow-core/src/airflow/dag_processing/collection.py](airflow-core/src/airflow/dag_processing/collection.py)
- [airflow-core/src/airflow/jobs/scheduler_job_runner.py](airflow-core/src/airflow/jobs/scheduler_job_runner.py)
- [airflow-core/src/airflow/models/asset.py](airflow-core/src/airflow/models/asset.py)
- [airflow-core/src/airflow/models/dag.py](airflow-core/src/airflow/models/dag.py)
- [airflow-core/src/airflow/models/dagrun.py](airflow-core/src/airflow/models/dagrun.py)
- [airflow-core/src/airflow/models/taskinstance.py](airflow-core/src/airflow/models/taskinstance.py)
- [airflow-core/src/airflow/utils/db.py](airflow-core/src/airflow/utils/db.py)
- [airflow-core/tests/unit/assets/test_manager.py](airflow-core/tests/unit/assets/test_manager.py)
- [airflow-core/tests/unit/dag_processing/test_collection.py](airflow-core/tests/unit/dag_processing/test_collection.py)
- [airflow-core/tests/unit/jobs/test_scheduler_job.py](airflow-core/tests/unit/jobs/test_scheduler_job.py)
- [airflow-core/tests/unit/models/test_cleartasks.py](airflow-core/tests/unit/models/test_cleartasks.py)
- [airflow-core/tests/unit/models/test_dag.py](airflow-core/tests/unit/models/test_dag.py)
- [airflow-core/tests/unit/models/test_dagrun.py](airflow-core/tests/unit/models/test_dagrun.py)
- [airflow-core/tests/unit/models/test_taskinstance.py](airflow-core/tests/unit/models/test_taskinstance.py)
- [airflow-core/tests/unit/timetables/test_assets_timetable.py](airflow-core/tests/unit/timetables/test_assets_timetable.py)
- [docs/spelling_wordlist.txt](docs/spelling_wordlist.txt)
- [generated/PYPI_README.md](generated/PYPI_README.md)
- [providers/common/ai/README.rst](providers/common/ai/README.rst)
- [providers/common/ai/docs/connections/pydantic_ai.rst](providers/common/ai/docs/connections/pydantic_ai.rst)
- [providers/common/ai/docs/connections/pydantic_ai_azure.rst](providers/common/ai/docs/connections/pydantic_ai_azure.rst)
- [providers/common/ai/docs/connections/pydantic_ai_bedrock.rst](providers/common/ai/docs/connections/pydantic_ai_bedrock.rst)
- [providers/common/ai/docs/connections/pydantic_ai_vertex.rst](providers/common/ai/docs/connections/pydantic_ai_vertex.rst)
- [providers/common/ai/docs/hooks/pydantic_ai.rst](providers/common/ai/docs/hooks/pydantic_ai.rst)
- [providers/common/ai/docs/index.rst](providers/common/ai/docs/index.rst)
- [providers/common/ai/docs/operators/document_loader.rst](providers/common/ai/docs/operators/document_loader.rst)
- [providers/common/ai/docs/operators/index.rst](providers/common/ai/docs/operators/index.rst)
- [providers/common/ai/docs/self_hosted_models.rst](providers/common/ai/docs/self_hosted_models.rst)
- [providers/common/ai/provider.yaml](providers/common/ai/provider.yaml)
- [providers/common/ai/pyproject.toml](providers/common/ai/pyproject.toml)
- [providers/common/ai/src/airflow/providers/common/ai/example_dags/example_agent_spec.yaml](providers/common/ai/src/airflow/providers/common/ai/example_dags/example_agent_spec.yaml)
- [providers/common/ai/src/airflow/providers/common/ai/example_dags/example_document_loader.py](providers/common/ai/src/airflow/providers/common/ai/example_dags/example_document_loader.py)
- [providers/common/ai/src/airflow/providers/common/ai/example_dags/example_pydantic_ai_hook.py](providers/common/ai/src/airflow/providers/common/ai/example_dags/example_pydantic_ai_hook.py)
- [providers/common/ai/src/airflow/providers/common/ai/get_provider_info.py](providers/common/ai/src/airflow/providers/common/ai/get_provider_info.py)
- [providers/common/ai/src/airflow/providers/common/ai/hooks/pydantic_ai.py](providers/common/ai/src/airflow/providers/common/ai/hooks/pydantic_ai.py)
- [providers/common/ai/src/airflow/providers/common/ai/operators/document_loader.py](providers/common/ai/src/airflow/providers/common/ai/operators/document_loader.py)
- [providers/common/ai/tests/unit/common/ai/hooks/test_pydantic_ai.py](providers/common/ai/tests/unit/common/ai/hooks/test_pydantic_ai.py)
- [providers/common/ai/tests/unit/common/ai/operators/test_document_loader.py](providers/common/ai/tests/unit/common/ai/operators/test_document_loader.py)
- [reproducible_build.yaml](reproducible_build.yaml)
- [scripts/ci/prek/supported_versions.py](scripts/ci/prek/supported_versions.py)
- [shared/listeners/src/airflow_shared/listeners/listener.py](shared/listeners/src/airflow_shared/listeners/listener.py)
- [shared/listeners/tests/listeners/test_listener_manager.py](shared/listeners/tests/listeners/test_listener_manager.py)
- [shared/observability/src/airflow_shared/observability/traces/__init__.py](shared/observability/src/airflow_shared/observability/traces/__init__.py)
- [shared/observability/tests/observability/test_traces.py](shared/observability/tests/observability/test_traces.py)
- [task-sdk/src/airflow/sdk/bases/xcom.py](task-sdk/src/airflow/sdk/bases/xcom.py)
- [task-sdk/tests/task_sdk/bases/test_xcom.py](task-sdk/tests/task_sdk/bases/test_xcom.py)

</details>



This page provides definitions for codebase-specific terms, jargon, abbreviations, and domain concepts within the Apache Airflow project. It aims to clarify terminology for new and experienced engineers, offering insights into implementation details, data flow, and key code entities across `airflow-core`, `task-sdk`, and providers.

---

## Core Concepts and Data Models

### DAG (Directed Acyclic Graph)
The core abstraction in Airflow representing a collection of tasks with directional dependencies, ensuring no infinite loops exist.
*   **Implementation & Storage**: Defined via the Task SDK or Core and serialized for execution. Represented in the database by `DagModel`.
*   **Code Pointers**:
    *   `DAG` definition: [task-sdk/src/airflow/sdk/definitions/dag.py:1-50]()
    *   Database model `DagModel`: [airflow-core/src/airflow/models/dag.py:101-105]()

Sources:
- [task-sdk/src/airflow/sdk/definitions/dag.py:1-50]()
- [airflow-core/src/airflow/models/dag.py:101-105]()

### DagRun
An instantiation of a DAG executing at a specific logical time interval or triggered manually/by an asset.
*   **State Machine**: Moves through states like `queued`, `running`, `success`, and `failed`.
*   **Code Pointers**:
    *   `DagRun` model: [airflow-core/src/airflow/models/dagrun.py:89-95]()
    *   `DagRunState` enum: [airflow-core/src/airflow/models/dagrun.py:110-115]()

Sources:
- [airflow-core/src/airflow/models/dagrun.py:89-115]()

### TaskInstance (TI)
An individual run of a single task within a specific `DagRun`. It tracks state, execution attempts, retry counts, and execution metrics.
*   **Code Pointers**:
    *   `TaskInstance` model: [airflow-core/src/airflow/models/taskinstance.py:153-155]()
    *   Execution API task running: [airflow-core/src/airflow/api_fastapi/execution_api/routes/task_instances.py:133-141]()

Sources:
- [airflow-core/src/airflow/models/taskinstance.py:153-155]()
- [airflow-core/src/airflow/api_fastapi/execution_api/routes/task_instances.py:133-141]()

### Asset
A representation of a data dependency or data dataset event in Airflow. Assets can trigger DAG runs when updated.
*   **Code Pointers**:
    *   `Asset` class: [task-sdk/src/airflow/sdk/definitions/asset.py:65-75]()
    *   `AssetModel` database table: [airflow-core/src/airflow/models/asset.py:84-90]()

Sources:
- [task-sdk/src/airflow/sdk/definitions/asset.py:65-75]()
- [airflow-core/src/airflow/models/asset.py:84-90]()

### XCom (Cross-communication)
A key-value communication mechanism enabling tasks to exchange small pieces of metadata or data state.
*   **Code Pointers**:
    *   `BaseXCom` / SDK XCom: [task-sdk/src/airflow/sdk/execution_time/xcom.py:39]()
    *   `XComModel` database mapping: [airflow-core/src/airflow/models/xcom.py:96-102]()

Sources:
- [task-sdk/src/airflow/sdk/execution_time/xcom.py:39]()
- [airflow-core/src/airflow/models/xcom.py:96-102]()

### DagBag
A collection of loaded DAGs in memory or cached via database structures, used by the scheduler and DAG processor to inspect and execute workflows.
*   **Code Pointers**:
    *   `DagBag` class: [airflow-core/src/airflow/models/dagbag.py:59-65]()

Sources:
- [airflow-core/src/airflow/models/dagbag.py:59-65]()

### SerializedDAG
A JSON-serialized representation of a DAG stored in the database, allowing downstream components (like the webserver and scheduler) to parse and render DAG structures without importing arbitrary Python code files repeatedly.
*   **Code Pointers**:
    *   `SerializedDagModel`: [airflow-core/src/airflow/models/serialized_dag.py:109-115]()

Sources:
- [airflow-core/src/airflow/models/serialized_dag.py:109-115]()

### Bundle / DagBundle
An abstraction representing a version-controlled or localized source of DAG files (e.g., Git repositories or local folder paths) managed via `DagBundlesManager`.
*   **Code Pointers**:
    *   `BaseDagBundle`: [task-sdk/src/airflow/sdk/execution_time/bundles.py:1-30]()

Sources:
- [task-sdk/src/airflow/sdk/execution_time/bundles.py:1-30]()

### Trigger
An asynchronous event listener used in deferrable operators to wait for an external condition without blocking worker execution threads.
*   **Code Pointers**:
    *   `Trigger` model: [airflow-core/src/airflow/models/trigger.py:113-120]()

Sources:
- [airflow-core/src/airflow/models/trigger.py:113-120]()

### Backfill
The process of executing a DAG over a historical time range, creating and running past `DagRun` instances sequentially or concurrently.
*   **Code Pointers**:
    *   `Backfill` model: [airflow-core/src/airflow/models/backfill.py:92-98]()

Sources:
- [airflow-core/src/airflow/models/backfill.py:92-98]()

---

## Execution and Orchestration Infrastructure

### Scheduler
The core long-running daemon responsible for inspecting DAG state, evaluating schedules, calculating task dependencies, and queuing task instances for execution.
*   **Code Pointers**:
    *   `SchedulerJobRunner`: [airflow-core/src/airflow/jobs/scheduler_job_runner.py:72-180]()

Sources:
- [airflow-core/src/airflow/jobs/scheduler_job_runner.py:72-180]()

### Executor
A pluggable component responsible for receiving queued task instances and managing their physical execution (e.g., `LocalExecutor`, `CeleryExecutor`, `KubernetesExecutor`, `EdgeExecutor`).
*   **Code Pointers**:
    *   `ExecutorLoader`: [airflow-core/src/airflow/jobs/scheduler_job_runner.py:71-75]()

Sources:
- [airflow-core/src/airflow/jobs/scheduler_job_runner.py:71-75]()

### Task Runner
The isolated execution process or thread running the user's task code.
*   **Code Pointers**:
    *   `task_runner` module: [task-sdk/src/airflow/sdk/execution_time/task_runner.py:18-25]()

Sources:
- [task-sdk/src/airflow/sdk/execution_time/task_runner.py:18-25]()

### Supervisor
A supervising process that controls the lifecycle of the task execution subprocess, handles inter-process communication, and interacts with the Execution API on behalf of the task.
*   **Code Pointers**:
    *   `Supervisor` and process monitoring: [task-sdk/src/airflow/sdk/execution_time/supervisor.py:178-185]()

Sources:
- [task-sdk/src/airflow/sdk/execution_time/supervisor.py:178-185]()

### CommsDecoder & IPC Protocol
The high-performance messaging system utilizing MsgPack over socket pairs for communication between the Supervisor and the Task Runner.
*   **Code Pointers**:
    *   `CommsDecoder`: [task-sdk/src/airflow/sdk/execution_time/comms.py:91-100]()

Sources:
- [task-sdk/src/airflow/sdk/execution_time/comms.py:91-100]()

### NodeCoordinator
A runtime coordinator entity (such as used in the TypeScript or alternative language SDK integrations) coordinating task frame transport, communication channels, and execution status.
*   **Code Pointers**:
    *   `SubprocessCoordinator`: [task-sdk/tests/task_sdk/execution_time/test_supervisor.py:86-90]()

Sources:
- [task-sdk/tests/task_sdk/execution_time/test_supervisor.py:86-90]()

### EdgeExecutor & TEI (Task Execution Interface / AIP-72)
An architecture separating task execution code from Airflow core via a stable REST/IPC Execution API, allowing lightweight remote workers (Edge workers) to execute tasks written across multiple languages.
*   **Code Pointers**:
    *   Execution API task routing: [airflow-core/src/airflow/api_fastapi/execution_api/routes/task_instances.py:120-141]()

Sources:
- [airflow-core/src/airflow/api_fastapi/execution_api/routes/task_instances.py:120-141]()

---

## Development and CI/CD Tooling

### Breeze
A comprehensive Docker-based CLI development environment tool (`airflow_breeze`) used for spinning up containerized local development shells, running tests, and managing local database backends.
*   **Code Pointers**:
    *   Global configuration constants: [dev/breeze/src/airflow_breeze/global_constants.py:25-80]()

Sources:
- [dev/breeze/src/airflow_breeze/global_constants.py:25-80]()

### prek
The pre-commit hook validation system used across the monorepo to enforce code formatting, linting rules, and architecture boundaries.
*   **Code Pointers**:
    *   Pre-commit configuration validation framework.

Sources:
- [README.md:29-29]()

### SelectiveChecks
CI optimization logic that inspects git diffs in pull requests to determine the minimal necessary subset of tests and jobs to execute.
*   **Code Pointers**:
    *   Selective test selection routines.

Sources:
- [RELEASE_NOTES.rst:1-50]()

### Constraints
Pinned dependency requirement files generated for specific Python versions to guarantee stable, reproducible installations and testing environments.
*   **Code Pointers**:
    *   Constraint verification utilities: [airflow-core/src/airflow/utils/db.py:105-121]()

Sources:
- [airflow-core/src/airflow/utils/db.py:105-121]()

---

## Authentication, Providers, and Ecosystem

### FAB (Flask AppBuilder)
The legacy web framework and security manager underlying older Airflow UI interfaces and basic role-based access control (RBAC).
*   **Code Pointers**:
    *   FAB app integration modules.

Sources:
- [.github/ISSUE_TEMPLATE/1-airflow_bug_report.yml:160-160]()

### SimpleAuthManager
The built-in lightweight authentication and authorization manager introduced in Airflow 3.0 for managing basic users, roles, and teams without external IdP dependencies.
*   **Code Pointers**:
    *   Configuration options: [airflow-core/src/airflow/config_templates/config.yml:110-116]()

Sources:
- [airflow-core/src/airflow/config_templates/config.yml:110-116]()

### PydanticAIHook & Common AI Provider
The modular provider package (`apache-airflow-providers-common-ai`) providing structured LLM integration primitives, toolsets, and GenAI hooks via Pydantic AI.
*   **Code Pointers**:
    *   `PydanticAIHook`: [providers/common/ai/src/airflow/providers/common/ai/hooks/pydantic_ai.py:20-30]()
    *   Provider manifest `provider.yaml`: [providers/common/ai/provider.yaml:1-25]()

Sources:
- [providers/common/ai/src/airflow/providers/common/ai/hooks/pydantic_ai.py:20-30]()
- [providers/common/ai/provider.yaml:1-25]()

### KEDA & PgBouncer
*   **KEDA**: Kubernetes Event-driven Autoscaling component used for scaling Airflow worker pods based on queue depth.
*   **PgBouncer**: A connection pooler deployed in production topologies to manage high volumes of database connections from workers and the scheduler.

Sources:
- [README.md:1-50]()

---

## Architectural Diagrams

### Natural Language to Code Entity Mapping (Core Entities)

Title: Natural Language to Code Entity Mapping (Core)
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CONCEPT_DAG["DAG"]
        CONCEPT_TI["TaskInstance"]
        CONCEPT_ASSET["Asset"]
        CONCEPT_XCOM["XCom"]
    end

    subgraph "CodeEntitySpace"
        CLASS_DAG["DagModel<br/>airflow.models.dag.DagModel"]
        CLASS_TI["TaskInstance<br/>airflow.models.taskinstance.TaskInstance"]
        CLASS_ASSET["AssetModel<br/>airflow.models.asset.AssetModel"]
        CLASS_XCOM["XComModel<br/>airflow.models.xcom.XComModel"]
    end

    CONCEPT_DAG --- CLASS_DAG
    CONCEPT_TI --- CLASS_TI
    CONCEPT_ASSET --- CLASS_ASSET
    CONCEPT_XCOM --- CLASS_XCOM
```
Sources:
- [airflow-core/src/airflow/models/dag.py:101-105]()
- [airflow-core/src/airflow/models/taskinstance.py:153-155]()
- [airflow-core/src/airflow/models/asset.py:84-90]()
- [airflow-core/src/airflow/models/xcom.py:96-102]()

### Natural Language to Code Entity Mapping (Orchestration & Execution)

Title: Natural Language to Code Entity Mapping (Orchestration)
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CONCEPT_SCHEDULER["Scheduler"]
        CONCEPT_SUPERVISOR["Supervisor"]
        CONCEPT_COMMS["CommsDecoder"]
        CONCEPT_HOOK["PydanticAIHook"]
    end

    subgraph "CodeEntitySpace"
        CLASS_SCHEDULER["SchedulerJobRunner<br/>airflow.jobs.scheduler_job_runner.SchedulerJobRunner"]
        CLASS_SUPERVISOR["Supervisor<br/>task_sdk.src.airflow.sdk.execution_time.supervisor"]
        CLASS_COMMS["CommsDecoder<br/>task_sdk.src.airflow.sdk.execution_time.comms.CommsDecoder"]
        CLASS_HOOK["PydanticAIHook<br/>airflow.providers.common.ai.hooks.pydantic_ai.PydanticAIHook"]
    end

    CONCEPT_SCHEDULER --- CLASS_SCHEDULER
    CONCEPT_SUPERVISOR --- CLASS_SUPERVISOR
    CONCEPT_COMMS --- CLASS_COMMS
    CONCEPT_HOOK --- CLASS_HOOK
```
Sources:
- [airflow-core/src/airflow/jobs/scheduler_job_runner.py:72-180]()
- [task-sdk/src/airflow/sdk/execution_time/supervisor.py:178-185]()
- [task-sdk/src/airflow/sdk/execution_time/comms.py:91-100]()
- [providers/common/ai/src/airflow/providers/common/ai/hooks/pydantic_ai.py:20-30]()

### Task Execution Data Flow

Title: Task Execution Data Flow (AIP-72 / TEI)
```mermaid
graph LR
    subgraph "Supervisor Process"
        SUP["supervisor.py"]
        API_CLIENT["sdk.api.client.Client"]
    end

    subgraph "Task Subprocess"
        TR["task_runner.py"]
        SDK_OP["BaseOperator"]
    end

    SUP -- "Fork/Exec" --> TR
    TR -- "MsgPack (ToSupervisor)" --> SUP
    SUP -- "MsgPack (ToTask)" --> TR
    TR -- "Execute" --> SDK_OP
    SUP -- "REST (PATCH /run)" --> API_CLIENT
    API_CLIENT -- "HTTP" --> EXEC_API["Execution API<br/>task_instances.py"]
```
Sources:
- [task-sdk/src/airflow/sdk/execution_time/supervisor.py:129-140]()
- [task-sdk/src/airflow/sdk/execution_time/task_runner.py:88-125]()
- [airflow-core/src/airflow/api_fastapi/execution_api/routes/task_instances.py:120-141]()