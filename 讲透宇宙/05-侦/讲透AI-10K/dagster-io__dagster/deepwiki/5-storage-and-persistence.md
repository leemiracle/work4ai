<!-- source: DeepWiki mcp.deepwiki.com · repo dagster-io/dagster · page 5 Storage and Persistence · fetched 2026-11-19 -->

# Storage and Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python_modules/dagster/dagster/_cli/debug.py](python_modules/dagster/dagster/_cli/debug.py)
- [python_modules/dagster/dagster/_core/definitions/asset_checks/asset_check_evaluation.py](python_modules/dagster/dagster/_core/definitions/asset_checks/asset_check_evaluation.py)
- [python_modules/dagster/dagster/_core/instance/__init__.py](python_modules/dagster/dagster/_core/instance/__init__.py)
- [python_modules/dagster/dagster/_core/instance/instance.py](python_modules/dagster/dagster/_core/instance/instance.py)
- [python_modules/dagster/dagster/_core/instance/runs/run_domain.py](python_modules/dagster/dagster/_core/instance/runs/run_domain.py)
- [python_modules/dagster/dagster/_core/remote_origin.py](python_modules/dagster/dagster/_core/remote_origin.py)
- [python_modules/dagster/dagster/_core/storage/asset_check_execution_record.py](python_modules/dagster/dagster/_core/storage/asset_check_execution_record.py)
- [python_modules/dagster/dagster/_core/storage/event_log/base.py](python_modules/dagster/dagster/_core/storage/event_log/base.py)
- [python_modules/dagster/dagster/_core/storage/event_log/in_memory.py](python_modules/dagster/dagster/_core/storage/event_log/in_memory.py)
- [python_modules/dagster/dagster/_core/storage/event_log/sql_event_log.py](python_modules/dagster/dagster/_core/storage/event_log/sql_event_log.py)
- [python_modules/dagster/dagster/_core/storage/event_log/sqlite/consolidated_sqlite_event_log.py](python_modules/dagster/dagster/_core/storage/event_log/sqlite/consolidated_sqlite_event_log.py)
- [python_modules/dagster/dagster/_core/storage/event_log/sqlite/sqlite_event_log.py](python_modules/dagster/dagster/_core/storage/event_log/sqlite/sqlite_event_log.py)
- [python_modules/dagster/dagster/_core/storage/legacy_storage.py](python_modules/dagster/dagster/_core/storage/legacy_storage.py)
- [python_modules/dagster/dagster/_core/storage/partition_status_cache.py](python_modules/dagster/dagster/_core/storage/partition_status_cache.py)
- [python_modules/dagster/dagster/_core/storage/runs/in_memory.py](python_modules/dagster/dagster/_core/storage/runs/in_memory.py)
- [python_modules/dagster/dagster/_core/storage/schedules/sqlite/sqlite_schedule_storage.py](python_modules/dagster/dagster/_core/storage/schedules/sqlite/sqlite_schedule_storage.py)
- [python_modules/dagster/dagster/_core/storage/sqlite.py](python_modules/dagster/dagster/_core/storage/sqlite.py)
- [python_modules/dagster/dagster_tests/cli_tests/command_tests/test_concurrency_command.py](python_modules/dagster/dagster_tests/cli_tests/command_tests/test_concurrency_command.py)
- [python_modules/dagster/dagster_tests/core_tests/instance_tests/test_instance.py](python_modules/dagster/dagster_tests/core_tests/instance_tests/test_instance.py)
- [python_modules/dagster/dagster_tests/core_tests/instance_tests/test_instance_lazy_load.py](python_modules/dagster/dagster_tests/core_tests/instance_tests/test_instance_lazy_load.py)
- [python_modules/dagster/dagster_tests/general_tests/compat_tests/snapshot_1_8_12_bad_alembic_stamp/sqlite/history/runs.db](python_modules/dagster/dagster_tests/general_tests/compat_tests/snapshot_1_8_12_bad_alembic_stamp/sqlite/history/runs.db)
- [python_modules/dagster/dagster_tests/general_tests/compat_tests/snapshot_1_8_12_bad_alembic_stamp/sqlite/history/runs.db-shm](python_modules/dagster/dagster_tests/general_tests/compat_tests/snapshot_1_8_12_bad_alembic_stamp/sqlite/history/runs.db-shm)
- [python_modules/dagster/dagster_tests/general_tests/compat_tests/snapshot_1_8_12_bad_alembic_stamp/sqlite/history/runs.db-wal](python_modules/dagster/dagster_tests/general_tests/compat_tests/snapshot_1_8_12_bad_alembic_stamp/sqlite/history/runs.db-wal)
- [python_modules/dagster/dagster_tests/general_tests/compat_tests/snapshot_1_8_12_bad_alembic_stamp/sqlite/history/runs/1fa0cda7-7de3-4372-a32a-b7d61420f723.db](python_modules/dagster/dagster_tests/general_tests/compat_tests/snapshot_1_8_12_bad_alembic_stamp/sqlite/history/runs/1fa0cda7-7de3-4372-a32a-b7d61420f723.db)
- [python_modules/dagster/dagster_tests/general_tests/compat_tests/snapshot_1_8_12_bad_alembic_stamp/sqlite/history/runs/1fa0cda7-7de3-4372-a32a-b7d61420f723.db-shm](python_modules/dagster/dagster_tests/general_tests/compat_tests/snapshot_1_8_12_bad_alembic_stamp/sqlite/history/runs/1fa0cda7-7de3-4372-a32a-b7d61420f723.db-shm)
- [python_modules/dagster/dagster_tests/storage_tests/test_event_log.py](python_modules/dagster/dagster_tests/storage_tests/test_event_log.py)
- [python_modules/dagster/dagster_tests/storage_tests/utils/event_log_storage.py](python_modules/dagster/dagster_tests/storage_tests/utils/event_log_storage.py)

</details>



This page documents Dagster's storage layer, which persists execution state, run metadata, asset history, and instigator state. The storage layer provides pluggable backends (SQLite, PostgreSQL, MySQL) and abstractions that enable Dagster to maintain durable state across system restarts.

For information about how asset status is computed and cached, see [Asset System](#3). For information about the DagsterInstance configuration, see [DagsterInstance](#5.1).

---

## Overview

Dagster's storage architecture separates concerns into three primary storage backends, all coordinated through the `DagsterInstance`. The `DagsterInstance` implements `StorageMethods` and `EventMethods` to provide a unified API for interacting with these backends.

Title: Storage Architecture Overview
```mermaid
graph TB
    Instance["DagsterInstance<br/>python_modules/dagster/dagster/_core/instance/instance.py"]
    
    subgraph "Storage Backends"
        EventLog["EventLogStorage<br/>Events & asset history"]
        RunStore["RunStorage<br/>Run metadata & status"]
        ScheduleStore["ScheduleStorage<br/>Instigator state"]
    end
    
    subgraph "Storage Implementations"
        SqliteEvent["SqliteEventLogStorage"]
        PostgresEvent["PostgresEventLogStorage"]
        SqliteRun["SqliteRunStorage"]
        PostgresRun["PostgresRunStorage"]
        InMemory["InMemoryEventLogStorage<br/>InMemoryRunStorage"]
    end
    
    Instance --> EventLog
    Instance --> RunStore
    Instance --> ScheduleStore
    
    EventLog -.implements.-> SqliteEvent
    EventLog -.implements.-> PostgresEvent
    EventLog -.implements.-> InMemory
    
    RunStore -.implements.-> SqliteRun
    RunStore -.implements.-> PostgresRun
    RunStore -.implements.-> InMemory
```

**Sources:** [python_modules/dagster/dagster/_core/instance/instance.py:69-128](), [python_modules/dagster/dagster/_core/storage/legacy_storage.py:77-162]()

---

## DagsterInstance as Storage Coordinator

The `DagsterInstance` serves as the central coordination point for all storage operations. It is a `ConfigurableClass` that loads its storage components based on a `dagster.yaml` file or environment variables.

Title: DagsterInstance Coordination and Configuration
```mermaid
graph LR
    subgraph "DagsterInstance Properties"
        Instance["DagsterInstance"]
        EventStorage["_event_storage:<br/>EventLogStorage"]
        RunStorage["_run_storage:<br/>RunStorage"]
        ScheduleStorage["_schedule_storage:<br/>ScheduleStorage"]
    end
    
    Instance --> EventStorage
    Instance --> RunStorage
    Instance --> ScheduleStorage
    
    subgraph "Configuration Source"
        Config["dagster.yaml"]
        Env["Environment Variables"]
    end
    
    Config -.configures.-> Instance
    Env -.configures.-> Instance
```

The instance is typically accessed via `DagsterInstance.get()` which looks for `$DAGSTER_HOME/dagster.yaml`. For testing, `DagsterInstance.ephemeral()` provides in-memory implementations of all storage backends.

**Sources:** [python_modules/dagster/dagster/_core/instance/instance.py:69-128](), [python_modules/dagster/dagster/_core/instance/instance.py:136-150](), [python_modules/dagster/dagster_tests/core_tests/instance_tests/test_instance.py:60-68]()

---

## Event Log Storage

`EventLogStorage` is responsible for persisting all events that occur during pipeline execution, including asset materializations, observations, checks, and run lifecycle events.

### EventLogStorage Interface

The base `EventLogStorage` class defines the contract for event persistence. It inherits from `MayHaveInstanceWeakref` to maintain a reference back to the coordinating instance.

| Method | Purpose |
|--------|---------|
| `store_event(event)` | Store a single event log entry |
| `get_logs_for_run(run_id)` | Retrieve all events for a specific run |
| `get_event_records(filter)` | Query events across runs with filtering |
| `get_asset_records(asset_keys)` | Get asset materialization history |
| `wipe_asset(asset_key)` | Clear all events related to a specific asset |

**Sources:** [python_modules/dagster/dagster/_core/storage/event_log/base.py:203-330](), [python_modules/dagster/dagster/_core/storage/event_log/base.py:33-33]()

### Event Types and Data Model

Title: Event Entity Mapping
```mermaid
graph TB
    EventLogEntry["EventLogEntry<br/>dagster/_core/events/log.py"]
    DagsterEvent["DagsterEvent<br/>dagster/_core/events/__init__.py"]
    EventTypes["DagsterEventType<br/>Enum of event types"]
    
    subgraph "Event Categories"
        AssetEvents["ASSET_MATERIALIZATION<br/>ASSET_OBSERVATION<br/>ASSET_MATERIALIZATION_PLANNED<br/>ASSET_FAILED_TO_MATERIALIZE"]
        RunEvents["RUN_START<br/>RUN_SUCCESS<br/>RUN_FAILURE<br/>RUN_CANCELED"]
        StepEvents["STEP_START<br/>STEP_SUCCESS<br/>STEP_FAILURE<br/>STEP_OUTPUT"]
        CheckEvents["ASSET_CHECK_EVALUATION<br/>ASSET_CHECK_EVALUATION_PLANNED"]
    end
    
    EventLogEntry --> DagsterEvent
    DagsterEvent --> EventTypes
    EventTypes --> AssetEvents
    EventTypes --> RunEvents
    EventTypes --> StepEvents
    EventTypes --> CheckEvents
```

**Sources:** [python_modules/dagster/dagster_tests/storage_tests/utils/event_log_storage.py:51-62](), [python_modules/dagster/dagster/_core/storage/event_log/base.py:1-56](), [python_modules/dagster/dagster/_core/storage/event_log/sql_event_log.py:43-48]()

### Asset Records and Materialization Tracking

The `AssetRecord` represents the current state of an asset in storage. It encapsulates an `AssetEntry`, which tracks the `last_materialization_record` and `cached_status` for high-performance status retrieval.

Title: Asset Record Entity Relationships
```mermaid
graph TB
    AssetRecord["AssetRecord<br/>storage_id: int<br/>asset_entry: AssetEntry"]
    
    AssetEntry["AssetEntry<br/>asset_key: AssetKey<br/>last_materialization_record<br/>last_observation_record<br/>cached_status: AssetStatusCacheValue"]
    
    EventLogRecord["EventLogRecord<br/>storage_id: int<br/>event_log_entry: EventLogEntry"]
    
    AssetRecord --> AssetEntry
    AssetEntry --> EventLogRecord
```

**Sources:** [python_modules/dagster/dagster/_core/storage/event_log/base.py:133-155](), [python_modules/dagster/dagster/_core/storage/event_log/base.py:64-82](), [python_modules/dagster/dagster/_core/storage/partition_status_cache.py:73-105]()

---

## Run Storage

`RunStorage` manages the lifecycle and metadata of pipeline runs. The `RunDomain` class encapsulates many of the operations for creating and managing these runs.

### RunStorage Interface

| Method | Purpose |
|--------|---------|
| `add_run(dagster_run)` | Create a new run record |
| `handle_run_event(run_id, event)` | Update run status based on events |
| `get_runs(filters)` | Query runs with filtering and pagination |
| `get_run_by_id(run_id)` | Retrieve a specific run |
| `delete_run(run_id)` | Remove a run and its associated metadata |

**Sources:** [python_modules/dagster/dagster/_core/instance/instance.py:77-77](), [python_modules/dagster/dagster/_core/instance/runs/run_domain.py:76-107](), [python_modules/dagster/dagster_tests/core_tests/instance_tests/test_instance.py:102-126]()

### DagsterRun Data Model

The `DagsterRun` class represents a single execution. It tracks the `DagsterRunStatus`, `run_config`, and various snapshots (job snapshot, execution plan snapshot).

**Sources:** [python_modules/dagster/dagster/_core/instance/runs/run_domain.py:86-107](), [python_modules/dagster/dagster/_core/storage/asset_check_execution_record.py:13-13]()

---

## Storage Implementations

### SQLite Storage

`SqliteEventLogStorage` is the default for local development. To improve concurrent performance, it shards event logs into separate database files for each run (e.g., `{run_id}.db`), while maintaining a central `index.db` for cross-run queries.

**Sources:** [python_modules/dagster/dagster/_core/storage/event_log/sqlite/sqlite_event_log.py:70-93](), [python_modules/dagster/dagster/_core/storage/event_log/sqlite/sqlite_event_log.py:174-175]()

### PostgreSQL and MySQL Storage

Production-grade storage implementations are provided via `PostgresRunStorage` and `MySQLEventLogStorage`. These implementations use consolidated tables and support advanced features like connection pooling.

**Sources:** [python_modules/dagster/dagster/_core/storage/event_log/sql_event_log.py:149-188](), [python_modules/dagster/dagster/_core/instance/instance.py:88-95]()

---

## Storage Migrations

Dagster's storage layer uses Alembic for schema versioning. The `SqlEventLogStorage` and `SqliteEventLogStorage` classes include `upgrade()` methods to apply schema changes to existing database files.

Title: Migration System Entities
```mermaid
graph TB
    Migration["Storage Migration"]
    
    subgraph "Schema Migrations"
        Alembic["Alembic<br/>dagster/_core/storage/sql.py"]
        Upgrade["upgrade()<br/>Apply new schemas"]
    end
    
    subgraph "Migration Tracking"
        SecondaryIndex["SecondaryIndexMigrationTable<br/>Tracks completed migrations"]
    end
    
    Migration --> Alembic
    Alembic --> Upgrade
    Upgrade --> SecondaryIndex
```

**Sources:** [python_modules/dagster/dagster/_core/storage/event_log/sqlite/sqlite_event_log.py:127-141](), [python_modules/dagster/dagster/_core/storage/event_log/sql_event_log.py:76-80](), [python_modules/dagster/dagster/_core/storage/event_log/schema.py:89-91]()

---

## Child Pages

For more detailed information on specific storage components, see:

- [DagsterInstance](#5.1) — Explain the DagsterInstance as the central coordination point, its configuration, and how it manages storage backends.
- [Event Log Storage](#5.2) — Deep dive into EventLogStorage interface, SqlEventLogStorage, event indexing, and asset record tracking.
- [Run Storage and Management](#5.3) — Explain RunStorage interface, DagsterRun lifecycle, run status transitions, and run querying.
- [Storage Implementations](#5.4) — Document concrete storage implementations: SQLite, PostgreSQL, MySQL, and their migration systems.

---

