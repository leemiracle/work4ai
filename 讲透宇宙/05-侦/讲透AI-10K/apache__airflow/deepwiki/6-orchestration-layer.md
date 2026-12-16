<!-- source: DeepWiki mcp.deepwiki.com · repo apache/airflow · page 6 Orchestration Layer · fetched 2026-11-19 -->

# Orchestration Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [airflow-core/docs/migrations-ref.rst](airflow-core/docs/migrations-ref.rst)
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
- [shared/listeners/src/airflow_shared/listeners/listener.py](shared/listeners/src/airflow_shared/listeners/listener.py)
- [shared/listeners/tests/listeners/test_listener_manager.py](shared/listeners/tests/listeners/test_listener_manager.py)
- [shared/observability/src/airflow_shared/observability/traces/__init__.py](shared/observability/src/airflow_shared/observability/traces/__init__.py)
- [shared/observability/tests/observability/test_traces.py](shared/observability/tests/observability/test_traces.py)

</details>



## Purpose and Scope

The Orchestration Layer is responsible for scheduling workflows, making decisions on when DAG runs should be created, which tasks are ready to run, and managing task instance lifecycles. Serving as the central bridge between DAG definitions (see [Core Data Models and Serialization](#5)) and task execution (see [Task Execution System](#7)), this layer orchestrates workflow progression from source code to execution.

Key responsibilities include:
- Parsing and serializing DAG files into the metadata database [airflow-core/src/airflow/dag_processing/collection.py:20-26]()
- Creating DAG runs triggered by schedule, manual triggers, or asset events [airflow-core/src/airflow/models/dagrun.py:118-119]()
- Selecting and queuing task instances for execution [airflow-core/src/airflow/models/taskinstance.py:126-126]()
- Managing async triggers for deferrable operators through the triggerer subsystem [airflow-core/src/airflow/models/trigger.py:130-147]()
- Supporting asset-based scheduling and deadline alert mechanisms to enhance orchestration [airflow-core/src/airflow/models/asset.py:80-97]()

This is a PARENT page. For technical details on each component, see their respective child pages:
- Scheduler mechanics: [Scheduler Job Runner](#6.1)
- DAG file processing and parsing: [DAG File Processing and Parsing](#6.2)
- Deferred task management and triggers: [Triggerer for Deferred Tasks](#6.3)
- Asset-based scheduling and deadlines: [Asset-Based Scheduling and Deadlines](#6.4)

Sources: [airflow-core/src/airflow/dag_processing/collection.py:20-26](), [airflow-core/src/airflow/models/dagrun.py:118-119](), [airflow-core/src/airflow/models/taskinstance.py:126-126](), [airflow-core/src/airflow/models/trigger.py:130-147](), [airflow-core/src/airflow/models/asset.py:80-97]()

---

## System Architecture

### Orchestration Layer Components and Data Flow

```mermaid
graph TB
    subgraph "Orchestration Layer Code Entities"
        SchedulerJobRunner["SchedulerJobRunner<br/>(scheduler_job_runner.py)"]
        TriggererJobRunner["TriggererJobRunner<br/>(triggerer_job_runner.py)"]
        AssetEvaluator["AssetEvaluator<br/>(scheduler_job_runner.py)"]
        DBDagBag["DBDagBag<br/>(dagbag.py)"]
    end

    subgraph "Metadata DB Models"
        DagModel["DagModel"]
        SerializedDagModel["SerializedDagModel"]
        DagRun["DagRun"]
        TaskInstance["TaskInstance"]
        Trigger["Trigger"]
    end

    subgraph "External Systems"
        Executor["BaseExecutor"]
    end

    SchedulerJobRunner --> DBDagBag
    DBDagBag --> SerializedDagModel

    SchedulerJobRunner --> DagModel
    SchedulerJobRunner --> DagRun
    SchedulerJobRunner --> TaskInstance
    SchedulerJobRunner --> AssetEvaluator
    SchedulerJobRunner --> Trigger

    TriggererJobRunner --> Trigger
    SchedulerJobRunner --> Executor

    DagModel -->|persisted in| MetadataDB[(Metadata Database)]
    SerializedDagModel -->|persisted in| MetadataDB
    DagRun -->|persisted in| MetadataDB
    TaskInstance -->|persisted in| MetadataDB
    Trigger -->|persisted in| MetadataDB
```

This diagram maps natural language orchestration concepts to concrete code entities and database models within `airflow-core`:
- **`SchedulerJobRunner`**: Implemented in `airflow/jobs/scheduler_job_runner.py`, responsible for the main scheduling loop, task state evaluation, and queue management [airflow-core/src/airflow/jobs/scheduler_job_runner.py:65-75]().
- **`TriggererJobRunner`**: Implemented in `airflow/jobs/triggerer_job_runner.py`, executing the asynchronous loop for deferrable tasks.
- **`AssetEvaluator`**: Located in `airflow/jobs/scheduler_job_runner.py`, evaluating asset changes and queue conditions [airflow-core/src/airflow/jobs/scheduler_job_runner.py:65-67]().
- **`DBDagBag`**: Located in `airflow/models/dagbag.py`, providing database-backed access to serialized DAGs.

Sources: [airflow-core/src/airflow/jobs/scheduler_job_runner.py:65-75](), [airflow-core/src/airflow/models/dagbag.py:108-108](), [airflow-core/src/airflow/models/trigger.py:130-147]()

---

## Scheduler Job Runner

The `SchedulerJobRunner` class implements the main scheduler loop. Its responsibilities include:
- Creating new DAG runs based on schedules or asset triggers [airflow-core/src/airflow/jobs/scheduler_job_runner.py:107-110]()
- Managing state transitions of DAG runs and task instances [airflow-core/src/airflow/utils/state.py:140-142]()
- Applying concurrency controls such as pools and slots to regulate task execution [airflow-core/src/airflow/models/pool.py:106-108]()
- Queuing ready task instances into the executor for asynchronous execution [airflow-core/src/airflow/executors/base_executor.py:63-65]()

### Main Scheduling Loop Workflow

```mermaid
graph TD
    Tick["Scheduler Tick"] --> CreateRuns["Create DAG Runs<br/>(dagrun.py)"]
    CreateRuns --> StartRuns["Start Queued DAG Runs<br/>(state.py)"]
    StartRuns --> ScheduleTasks["Schedule Tasks in Runs<br/>(taskinstance.py)"]
    ScheduleTasks --> EnqueueTasks["Enqueue Selected TaskInstances<br/>(base_executor.py)"]
```

Each scheduling tick proceeds through atomic validation steps using database row locking to prevent race conditions [airflow-core/src/airflow/utils/sqlalchemy.py:138-141]().

For detailed information on locking, concurrency, executor integration, and the scheduling algorithm, see [Scheduler Job Runner](#6.1).

Sources: [airflow-core/src/airflow/jobs/scheduler_job_runner.py:107-110](), [airflow-core/src/airflow/utils/state.py:140-142](), [airflow-core/src/airflow/models/pool.py:106-108](), [airflow-core/src/airflow/executors/base_executor.py:63-65](), [airflow-core/src/airflow/utils/sqlalchemy.py:138-141]()

---

## DAG File Processing and Parsing

Airflow uses a bundle-oriented mechanism to discover and parse DAG files.

### Workflow Components
- **`DagBundleModel`**: Stores configuration and metadata about DAG bundles from various sources such as Git repositories, local directories, or remote stores [airflow-core/src/airflow/models/dagbundle.py:97-99]()
- **Serialization**: Parsed DAGs are serialized into `SerializedDagModel` JSON representations stored in the metadata database for efficient in-memory access during scheduling [airflow-core/src/airflow/models/serialized_dag.py:54-56]()
- **`DagModel`**: Stores metadata about DAGs, including paused state, owners, and bundle bindings [airflow-core/src/airflow/models/dag.py:54-56]()

This subsystem allows scalable parallel parsing and efficient updates, supporting concurrent DAG bundle management.

For detailed DAG parsing flow, version handling, serialization, and error management, see [DAG File Processing and Parsing](#6.2).

Sources: [airflow-core/src/airflow/models/dagbundle.py:97-99](), [airflow-core/src/airflow/models/serialized_dag.py:54-56](), [airflow-core/src/airflow/models/dag.py:54-56]()

---

## Triggerer for Deferred Tasks

Supporting deferrable operators (tasks that yield execution while awaiting external events), Airflow provides an asynchronous Triggerer subsystem.

### Triggering Flow

```mermaid
sequenceDiagram
    participant TaskWorker as "TaskWorker"
    participant DB as "Metadata Database"
    participant TriggererJobRunner as "TriggererJobRunner"
    participant SchedulerJobRunner as "SchedulerJobRunner"

    TaskWorker->>DB: "Task instance defers & inserts Trigger row"
    TriggererJobRunner->>DB: "Query active Trigger records"
    TriggererJobRunner->>TriggererJobRunner: "Async event loop monitors triggers"
    TriggererJobRunner->>DB: "Trigger fires; inserts event"
    SchedulerJobRunner->>DB: "Detects event and queues task instance"
```

- When deferrable operators defer, a `Trigger` record representing the asynchronous wait is created [airflow-core/src/airflow/models/trigger.py:130-147]().
- The `TriggererJobRunner` runs an async event loop monitoring active triggers [airflow-core/src/airflow/jobs/triggerer_job_runner.py:60-69]().
- When a trigger fires, a trigger event record is stored, which the scheduler picks up to queue the corresponding task instance for resumption [airflow-core/src/airflow/jobs/scheduler_job_runner.py:121-125]().

This design decouples the wait for external events from worker slots, enabling efficient task concurrency.

For in-depth details on triggers, event processing, and integration with deferrable operators, see [Triggerer for Deferred Tasks](#6.3).

Sources: [airflow-core/src/airflow/models/trigger.py:130-147](), [airflow-core/src/airflow/jobs/triggerer_job_runner.py:60-69](), [airflow-core/src/airflow/jobs/scheduler_job_runner.py:121-125]()

---

## Asset-Based Scheduling and Deadlines

Airflow extends classic time-based scheduling with asset-aware orchestration and deadlines.

### Asset-Driven Scheduling
- Airflow DAGs can be triggered by external asset state changes, represented by the `AssetModel` and related dependency tables [airflow-core/src/airflow/models/asset.py:82-87]()
- The `AssetEvaluator` component inspects the state of assets and signals to the scheduler whether DAG runs should be triggered in response to these events [airflow-core/src/airflow/jobs/scheduler_job_runner.py:65-67]()

### Deadlines and Alerts
- The `Deadline` model encodes time constraints for DAG or task completion [airflow-core/src/airflow/models/deadline.py:101-103]()
- The scheduler monitors deadlines and raises `DeadlineAlert` entities, alerting users or triggering callbacks if deadlines are missed [airflow-core/src/airflow/models/deadline_alert.py:102-104]()

These mechanisms enable advanced orchestration logic such as multi-team data sharing and SLA enforcement.

For comprehensive coverage of asset models, timetables, scheduling conditions, and deadline alert workflows, see [Asset-Based Scheduling and Deadlines](#6.4).

Sources: [airflow-core/src/airflow/models/asset.py:82-87](), [airflow-core/src/airflow/jobs/scheduler_job_runner.py:65-67](), [airflow-core/src/airflow/models/deadline.py:101-103](), [airflow-core/src/airflow/models/deadline_alert.py:102-104]()

---

## Relationship to Other Layers

The Orchestration Layer is the pivotal coordination point connecting:

| Layer | Relationship to Orchestration | Source Citation |
|-------|-------------------------------|-----------------|
| Core Data Models and Serialization (#5) | Reads and updates DAG, DAG run, and task instance models for scheduling decisions | [airflow-core/src/airflow/models/taskinstance.py:109-112]() |
| Task Execution System (#7) | Submits task instances to executors which run tasks asynchronously | [airflow-core/src/airflow/executors/base_executor.py:63-65]() |
| Executor System (#13) | Uses `ExecutorLoader` to interact with executors for task dispatching | [airflow-core/src/airflow/executors/executor_loader.py:75-77]() |
| Observability and Configuration (#12) | Emits metrics and tracing data to monitor scheduler performance and state | [airflow-core/src/airflow/jobs/scheduler_job_runner.py:57-59]() |

Sources: [airflow-core/src/airflow/models/taskinstance.py:109-112](), [airflow-core/src/airflow/executors/base_executor.py:63-65](), [airflow-core/src/airflow/executors/executor_loader.py:75-77](), [airflow-core/src/airflow/jobs/scheduler_job_runner.py:57-59]()

---

For technical details on each component, see their respective child pages:
- [Scheduler Job Runner](#6.1)
- [DAG File Processing and Parsing](#6.2)
- [Triggerer for Deferred Tasks](#6.3)
- [Asset-Based Scheduling and Deadlines](#6.4)

---

Sources:
- [airflow-core/src/airflow/jobs/scheduler_job_runner.py:57-75]()
- [airflow-core/src/airflow/dag_processing/collection.py:20-26]()
- [airflow-core/src/airflow/models/dagrun.py:118-119]()
- [airflow-core/src/airflow/models/taskinstance.py:109-126]()
- [airflow-core/src/airflow/models/trigger.py:130-147]()
- [airflow-core/src/airflow/models/asset.py:80-97]()
- [airflow-core/src/airflow/models/dagbundle.py:97-99]()
- [airflow-core/src/airflow/models/serialized_dag.py:54-56]()
- [airflow-core/src/airflow/models/dag.py:54-56]()
- [airflow-core/src/airflow/models/deadline.py:101-103]()
- [airflow-core/src/airflow/models/deadline_alert.py:102-104]()
- [airflow-core/src/airflow/executors/base_executor.py:63-65]()
- [airflow-core/src/airflow/executors/executor_loader.py:75-77]()
- [airflow-core/src/airflow/utils/state.py:140-142]()
- [airflow-core/src/airflow/utils/sqlalchemy.py:138-141]()
- [airflow-core/src/airflow/models/pool.py:106-108]()
- [airflow-core/src/airflow/models/dagbag.py:108-108]()
- [airflow-core/src/airflow/jobs/triggerer_job_runner.py:60-69]()

---

