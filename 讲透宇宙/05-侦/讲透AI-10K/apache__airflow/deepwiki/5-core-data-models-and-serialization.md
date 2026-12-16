<!-- source: DeepWiki mcp.deepwiki.com · repo apache/airflow · page 5 Core Data Models and Serialization · fetched 2026-11-19 -->

# Core Data Models and Serialization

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

This page provides a high-level overview of Apache Airflow's core data models and serialization systems that underpin its workflow orchestration capabilities. It introduces key persistent ORM models—such as `DagModel` [airflow-core/src/airflow/models/dag.py:53-56](), `DagRun` [airflow-core/src/airflow/models/dagrun.py:64-70](), and `TaskInstance` [airflow-core/src/airflow/models/taskinstance.py:70-75]()—which manage workflow metadata and execution state in the metadata database. It also summarizes Airflow’s DAG and operator serialization architecture, which enables distributed scheduling without requiring Python code execution at runtime.

As a parent page, this document summarizes high-level architectural concepts. For deep dives into database schema details, serialization internals, and task lifecycle management, refer to the following child pages:
- [Database Schema and ERD](#5.1) — Document the database schema, entity relationships, migrations, and key tables.
- [DAG and Operator Serialization](#5.2) — Explain `BaseSerialization`, `DagSerialization`, type encoding, and JSON schema validation.
- [TaskInstance and DagRun Lifecycle](#5.3) — Detail `TaskInstance` state machine, `DagRun` creation, and state transition logic.

---

## Core Data Models Overview

Airflow’s core data model captures DAG definitions, run instances, and task executions as ORM models persisted in the metadata database via SQLAlchemy. The relationships among these models represent the lifecycle of workflows and tasks.

Diagram: Core Data Model Entity Relationships and Code Mapping
```mermaid
graph TB
    subgraph "ORM Database Models (airflow.models)"
    DM["DagModel (dag.py)"]
    DR["DagRun (dagrun.py)"]
    TI["TaskInstance (taskinstance.py)"]
    SDM["SerializedDagModel (serialized_dag.py)"]
    DV["DagVersion (dag_version.py)"]
    end

    DM -- "1-to-many" --> DR
    DR -- "1-to-many" --> TI
    DM -- "1-to-many" --> SDM
    DV -- "many-to-1" --> SDM
    DR -- "many-to-1" --> DV
    TI -- "many-to-1" --> DV
```
Sources: [airflow-core/src/airflow/models/dag.py:53-67](), [airflow-core/src/airflow/models/dagrun.py:64-103](), [airflow-core/src/airflow/models/taskinstance.py:70-110]()

- `DagModel` [airflow-core/src/airflow/models/dag.py:53-56]() contains DAG metadata and acts as the blueprint container.  
- `DagRun` [airflow-core/src/airflow/models/dagrun.py:64-70]() represents specific execution attempts of a DAG.  
- `TaskInstance` [airflow-core/src/airflow/models/taskinstance.py:70-75]() tracks execution attempts of individual tasks within a `DagRun`.  
- `SerializedDagModel` [airflow-core/src/airflow/models/serialized_dag.py]() stores JSON-serialized DAG objects for scheduler and webserver use.  
- `DagVersion` [airflow-core/src/airflow/models/dag_version.py]() facilitates versioning of DAGs for reproducibility and cache consistency.

For details on entity relationships, migrations, and table definitions, see [Database Schema and ERD](#5.1).

Sources: [airflow-core/src/airflow/models/dag.py:53-67](), [airflow-core/src/airflow/models/dagrun.py:64-103](), [airflow-core/src/airflow/models/taskinstance.py:70-110]()

---

## 5.1 Database Schema and ERD

The Airflow database schema is managed via Alembic migrations (`airflow/utils/db.py`) and defines relational tables for DAGs, runs, task instances, logs, assets, pools, and connections. ORM models map directly to these tables to facilitate transactional state updates by the scheduler, triggerer, and execution API.

For details on Alembic migrations, database utility functions in `db.py`, settings, and the DAG collection model (`collection.py`), see [Database Schema and ERD](#5.1).

Sources: [airflow-core/src/airflow/utils/db.py:99-116](), [airflow-core/src/airflow/dag_processing/collection.py:151-168]()

---

## 5.2 DAG and Operator Serialization

Airflow serializes DAG and operator Python objects into JSON-compatible dictionaries stored in the `serialized_dag` table. This design enables distributed scheduling and dynamic DAG retrieval without requiring the import and execution of user Python code in the scheduler or webserver.

Diagram: Serialization Workflow and Code Entities
```mermaid
graph TB
    subgraph "Task SDK Layer"
        SDKDAG["DAG (airflow.sdk.definitions.dag)"]
    end

    subgraph "Core Serialization Layer"
        BaseSer["BaseSerialization (airflow.serialization.serialized_objects)"]
        DagSer["DagSerialization (airflow.serialization.serialized_objects)"]
    end

    subgraph "Persistence Layer"
        SModel["SerializedDagModel (airflow.models.serialized_dag)"]
        SDTable["serialized_dag table"]
    end

    subgraph "Deserialization & Runtime"
        LazyDAG["LazyDeserializedDAG (airflow.serialization.serialized_objects)"]
    end

    SDKDAG -->|"serialize()"| DagSer
    DagSer --> BaseSer
    BaseSer -->|"store JSON"| SModel
    SModel --> SDTable
    SDTable --> LazyDAG
```
Sources: [airflow-core/src/airflow/dag_processing/collection.py:69-71]()

- The Task SDK layer provides authoring classes such as `DAG`.
- `DagSerialization` and `BaseSerialization` handle recursive type encoding into JSON-safe structures [airflow-core/src/airflow/dag_processing/collection.py:69-71]().
- Serialized DAGs are stored via `SerializedDagModel`.
- `LazyDeserializedDAG` [airflow-core/src/airflow/dag_processing/collection.py:69-71]() provides lazy access to deserialized objects at runtime.

For details on encoding rules, JSON schema validation, DAG versioning, and bundle management, see [DAG and Operator Serialization](#5.2).

Sources: [airflow-core/src/airflow/dag_processing/collection.py:69-71]()

---

## 5.3 TaskInstance and DagRun Lifecycle

Both `DagRun` and `TaskInstance` entities transition through defined state machines controlled by the scheduler and execution API. Managing execution attempts, clearing task instances, and handling backfills are core responsibilities of the orchestration engine.

For details on state transition logic, `TaskInstance` state machines, clearing tasks, and configuration models (connections, variables, pools), see [TaskInstance and DagRun Lifecycle](#5.3).

Sources: [airflow-core/src/airflow/models/dagrun.py:64-120](), [airflow-core/src/airflow/models/taskinstance.py:70-142]()

---

## Child Pages

For further details, refer to:
- [Database Schema and ERD](#5.1)
- [DAG and Operator Serialization](#5.2)
- [TaskInstance and DagRun Lifecycle](#5.3)

---

**Sources Summary:**
- Core DAG model: [airflow-core/src/airflow/models/dag.py:53-67]()
- DagRun model: [airflow-core/src/airflow/models/dagrun.py:64-103]()
- TaskInstance model: [airflow-core/src/airflow/models/taskinstance.py:37-110]()
- Serialization & Collection: [airflow-core/src/airflow/dag_processing/collection.py:69-71]()
- Database management: [airflow-core/src/airflow/utils/db.py:99-116]()

---

