<!-- source: DeepWiki mcp.deepwiki.com · repo home-assistant/core · page 3 Data Management · fetched 2026-11-16 -->

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [homeassistant/components/backup/__init__.py](homeassistant/components/backup/__init__.py)
- [homeassistant/components/backup/agent.py](homeassistant/components/backup/agent.py)
- [homeassistant/components/backup/backup.py](homeassistant/components/backup/backup.py)
- [homeassistant/components/backup/config.py](homeassistant/components/backup/config.py)
- [homeassistant/components/backup/config_flow.py](homeassistant/components/backup/config_flow.py)
- [homeassistant/components/backup/coordinator.py](homeassistant/components/backup/coordinator.py)
- [homeassistant/components/backup/diagnostics.py](homeassistant/components/backup/diagnostics.py)
- [homeassistant/components/backup/entity.py](homeassistant/components/backup/entity.py)
- [homeassistant/components/backup/event.py](homeassistant/components/backup/event.py)
- [homeassistant/components/backup/http.py](homeassistant/components/backup/http.py)
- [homeassistant/components/backup/icons.json](homeassistant/components/backup/icons.json)
- [homeassistant/components/backup/manager.py](homeassistant/components/backup/manager.py)
- [homeassistant/components/backup/models.py](homeassistant/components/backup/models.py)
- [homeassistant/components/backup/sensor.py](homeassistant/components/backup/sensor.py)
- [homeassistant/components/backup/services.yaml](homeassistant/components/backup/services.yaml)
- [homeassistant/components/backup/store.py](homeassistant/components/backup/store.py)
- [homeassistant/components/backup/strings.json](homeassistant/components/backup/strings.json)
- [homeassistant/components/backup/util.py](homeassistant/components/backup/util.py)
- [homeassistant/components/backup/websocket.py](homeassistant/components/backup/websocket.py)
- [homeassistant/components/cloud/backup.py](homeassistant/components/cloud/backup.py)
- [homeassistant/components/hassio/backup.py](homeassistant/components/hassio/backup.py)
- [homeassistant/components/kitchen_sink/backup.py](homeassistant/components/kitchen_sink/backup.py)
- [homeassistant/components/number/__init__.py](homeassistant/components/number/__init__.py)
- [homeassistant/components/number/const.py](homeassistant/components/number/const.py)
- [homeassistant/components/recorder/__init__.py](homeassistant/components/recorder/__init__.py)
- [homeassistant/components/recorder/const.py](homeassistant/components/recorder/const.py)
- [homeassistant/components/recorder/core.py](homeassistant/components/recorder/core.py)
- [homeassistant/components/recorder/db_schema.py](homeassistant/components/recorder/db_schema.py)
- [homeassistant/components/recorder/history/__init__.py](homeassistant/components/recorder/history/__init__.py)
- [homeassistant/components/recorder/history/const.py](homeassistant/components/recorder/history/const.py)
- [homeassistant/components/recorder/migration.py](homeassistant/components/recorder/migration.py)
- [homeassistant/components/recorder/models/__init__.py](homeassistant/components/recorder/models/__init__.py)
- [homeassistant/components/recorder/models/context.py](homeassistant/components/recorder/models/context.py)
- [homeassistant/components/recorder/models/state.py](homeassistant/components/recorder/models/state.py)
- [homeassistant/components/recorder/purge.py](homeassistant/components/recorder/purge.py)
- [homeassistant/components/recorder/queries.py](homeassistant/components/recorder/queries.py)
- [homeassistant/components/recorder/statistics.py](homeassistant/components/recorder/statistics.py)
- [homeassistant/components/recorder/tasks.py](homeassistant/components/recorder/tasks.py)
- [homeassistant/components/recorder/util.py](homeassistant/components/recorder/util.py)
- [homeassistant/components/recorder/websocket_api.py](homeassistant/components/recorder/websocket_api.py)
- [homeassistant/components/sensor/__init__.py](homeassistant/components/sensor/__init__.py)
- [homeassistant/components/sensor/const.py](homeassistant/components/sensor/const.py)
- [homeassistant/components/sensor/device_condition.py](homeassistant/components/sensor/device_condition.py)
- [homeassistant/components/sensor/device_trigger.py](homeassistant/components/sensor/device_trigger.py)
- [homeassistant/components/sensor/recorder.py](homeassistant/components/sensor/recorder.py)
- [homeassistant/components/sensor/strings.json](homeassistant/components/sensor/strings.json)
- [homeassistant/const.py](homeassistant/const.py)
- [homeassistant/util/ulid.py](homeassistant/util/ulid.py)
- [homeassistant/util/unit_conversion.py](homeassistant/util/unit_conversion.py)
- [homeassistant/util/unit_system.py](homeassistant/util/unit_system.py)
- [homeassistant/util/uuid.py](homeassistant/util/uuid.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [requirements_test_pre_commit.txt](requirements_test_pre_commit.txt)
- [script/hassfest/__main__.py](script/hassfest/__main__.py)
- [script/hassfest/docker/Dockerfile](script/hassfest/docker/Dockerfile)
- [tests/components/backup/common.py](tests/components/backup/common.py)
- [tests/components/backup/conftest.py](tests/components/backup/conftest.py)
- [tests/components/backup/fixtures/test_backups/c0cb53bd_supervisor.tar.decrypted](tests/components/backup/fixtures/test_backups/c0cb53bd_supervisor.tar.decrypted)
- [tests/components/backup/fixtures/test_backups/c0cb53bd_supervisor.tar.encrypted_v3](tests/components/backup/fixtures/test_backups/c0cb53bd_supervisor.tar.encrypted_v3)
- [tests/components/backup/snapshots/test_backup.ambr](tests/components/backup/snapshots/test_backup.ambr)
- [tests/components/backup/snapshots/test_diagnostics.ambr](tests/components/backup/snapshots/test_diagnostics.ambr)
- [tests/components/backup/snapshots/test_event.ambr](tests/components/backup/snapshots/test_event.ambr)
- [tests/components/backup/snapshots/test_sensors.ambr](tests/components/backup/snapshots/test_sensors.ambr)
- [tests/components/backup/snapshots/test_store.ambr](tests/components/backup/snapshots/test_store.ambr)
- [tests/components/backup/snapshots/test_websocket.ambr](tests/components/backup/snapshots/test_websocket.ambr)
- [tests/components/backup/test_backup.py](tests/components/backup/test_backup.py)
- [tests/components/backup/test_diagnostics.py](tests/components/backup/test_diagnostics.py)
- [tests/components/backup/test_event.py](tests/components/backup/test_event.py)
- [tests/components/backup/test_http.py](tests/components/backup/test_http.py)
- [tests/components/backup/test_manager.py](tests/components/backup/test_manager.py)
- [tests/components/backup/test_sensors.py](tests/components/backup/test_sensors.py)
- [tests/components/backup/test_store.py](tests/components/backup/test_store.py)
- [tests/components/backup/test_util.py](tests/components/backup/test_util.py)
- [tests/components/backup/test_websocket.py](tests/components/backup/test_websocket.py)
- [tests/components/cloud/test_backup.py](tests/components/cloud/test_backup.py)
- [tests/components/conftest.py](tests/components/conftest.py)
- [tests/components/hassio/common.py](tests/components/hassio/common.py)
- [tests/components/hassio/snapshots/test_backup.ambr](tests/components/hassio/snapshots/test_backup.ambr)
- [tests/components/hassio/test_backup.py](tests/components/hassio/test_backup.py)
- [tests/components/history/test_websocket_api.py](tests/components/history/test_websocket_api.py)
- [tests/components/kitchen_sink/test_backup.py](tests/components/kitchen_sink/test_backup.py)
- [tests/components/number/test_init.py](tests/components/number/test_init.py)
- [tests/components/recorder/auto_repairs/statistics/test_duplicates.py](tests/components/recorder/auto_repairs/statistics/test_duplicates.py)
- [tests/components/recorder/test_history.py](tests/components/recorder/test_history.py)
- [tests/components/recorder/test_init.py](tests/components/recorder/test_init.py)
- [tests/components/recorder/test_migrate.py](tests/components/recorder/test_migrate.py)
- [tests/components/recorder/test_migration_from_schema_32.py](tests/components/recorder/test_migration_from_schema_32.py)
- [tests/components/recorder/test_migration_run_time_migrations_remember.py](tests/components/recorder/test_migration_run_time_migrations_remember.py)
- [tests/components/recorder/test_models.py](tests/components/recorder/test_models.py)
- [tests/components/recorder/test_purge.py](tests/components/recorder/test_purge.py)
- [tests/components/recorder/test_purge_v32_schema.py](tests/components/recorder/test_purge_v32_schema.py)
- [tests/components/recorder/test_statistics.py](tests/components/recorder/test_statistics.py)
- [tests/components/recorder/test_statistics_v23_migration.py](tests/components/recorder/test_statistics_v23_migration.py)
- [tests/components/recorder/test_util.py](tests/components/recorder/test_util.py)
- [tests/components/recorder/test_v32_migration.py](tests/components/recorder/test_v32_migration.py)
- [tests/components/recorder/test_websocket_api.py](tests/components/recorder/test_websocket_api.py)
- [tests/components/sensor/common.py](tests/components/sensor/common.py)
- [tests/components/sensor/test_device_condition.py](tests/components/sensor/test_device_condition.py)
- [tests/components/sensor/test_device_trigger.py](tests/components/sensor/test_device_trigger.py)
- [tests/components/sensor/test_init.py](tests/components/sensor/test_init.py)
- [tests/components/sensor/test_recorder.py](tests/components/sensor/test_recorder.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_test_fixtures.py](tests/test_test_fixtures.py)
- [tests/util/test_ulid.py](tests/util/test_ulid.py)
- [tests/util/test_unit_conversion.py](tests/util/test_unit_conversion.py)
- [tests/util/test_unit_system.py](tests/util/test_unit_system.py)
- [tests/util/test_uuid.py](tests/util/test_uuid.py)

</details>



## Purpose and Scope

This document provides an architectural overview of Home Assistant's data persistence layer, focusing on the `recorder` component, long-term statistics, backup management, and the HTTP/storage infrastructure. The `recorder` component is responsible for persisting entity states, system events, and compiled statistics in a relational database, enabling historical tracking, trending, and energy analysis.

As a parent page, this section introduces high-level concepts and links to detailed child pages:
- For database architecture, schema migrations, query strategies, and consumer integrations like History and Logbook, see [Recorder and Statistics](#3.1).
- For backup managers, network/cloud backup agents, and the JSON-based `helpers/storage.py` persistence, see [Backup and Storage Helpers](#3.2).
- For analytical and helper sensors that compute metrics from history and long-term statistics, see [Derived and Analytical Sensors](#3.3).
- For the energy data model, validation, WebSocket API, and utility integrations (`opower`, `tibber`, `dsmr`, etc.), see [Energy Dashboard and Utility Data](#3.4).

Sources: [homeassistant/components/recorder/__init__.py:1-201](), [homeassistant/components/recorder/core.py:1-148]()

## Database Architecture

The persistence layer uses SQLAlchemy as its database abstraction layer, supporting SQLite, MySQL/MariaDB, and PostgreSQL via the `SupportedDialect` enumeration [homeassistant/components/recorder/const.py:62-62](). Database connections are managed via custom pooling strategies (`RecorderPool`, `MutexPool`) in [homeassistant/components/recorder/pool.py]().

| Database | Dialect Identifier | Minimum Version | Connection URL Prefix |
|----------|--------------------|-----------------|-----------------------|
| SQLite | `SupportedDialect.SQLITE` | 3.40.1 [homeassistant/components/recorder/util.py:93-93]() | `sqlite:///` [homeassistant/components/recorder/__init__.py:54-54]() |
| MySQL/MariaDB | `SupportedDialect.MYSQL` | 8.0.0 / 10.3.0 [homeassistant/components/recorder/util.py:79-91]() | `mysql://` or `mysql+pymysql://` |
| PostgreSQL | `SupportedDialect.POSTGRESQL` | 12.0 [homeassistant/components/recorder/util.py:92-92]() | `postgresql://` |

The database schema is versioned via `SCHEMA_VERSION` in [homeassistant/components/recorder/db_schema.py:75-75]() and utilizes declarative models inheriting from `Base` and `LegacyBase` [homeassistant/components/recorder/db_schema.py:79-82]().

Sources: [homeassistant/components/recorder/__init__.py:55-128](), [homeassistant/components/recorder/const.py:45-67](), [homeassistant/components/recorder/db_schema.py:68-96](), [homeassistant/components/recorder/util.py:78-92]()

## Database Schema Overview

```mermaid
erDiagram
    RecorderRuns ||--o{ States : "belongs_to"
    RecorderRuns ||--o{ Events : "belongs_to"
    
    StatesMeta ||--o{ States : "references"
    StateAttributes ||--o{ States : "references"
    EventTypes ||--o{ Events : "references"
    EventData ||--o{ Events : "references"
    
    StatisticsMeta ||--o{ Statistics : "references"
    StatisticsMeta ||--o{ StatisticsShortTerm : "references"
    
    RecorderRuns {
        int run_id PK
        datetime start
        datetime end
        datetime created
    }
    
    States {
        int state_id PK
        int metadata_id FK
        string state
        int attributes_id FK
        datetime last_updated_ts
        datetime last_changed_ts
    }
    
    StatesMeta {
        int metadata_id PK
        string entity_id
    }
    
    Events {
        int event_id PK
        int event_type_id FK
        int data_id FK
        datetime time_fired_ts
        bytes context_id_bin
    }
    
    Statistics {
        int id PK
        int metadata_id FK
        datetime start_ts
        float mean
        float min
        float max
        float sum
        float state
    }
    
    StatisticsMeta {
        int id PK
        string statistic_id
        string source
        string unit_of_measurement
        string unit_class
    }
```

To optimize write throughput and avoid duplicating bulky strings, the schema delegates metadata and attribute dictionaries to specialized table managers:
- `StatesMetaManager`: Maps entity IDs to `metadata_id` [homeassistant/components/recorder/core.py:83-83]()
- `StateAttributesManager`: Deduplicates attribute payloads using content hashing [homeassistant/components/recorder/core.py:81-81]()
- `EventTypeManager`: Maps event type strings to numeric IDs [homeassistant/components/recorder/core.py:79-79]()
- `EventDataManager`: Deduplicates event data payloads [homeassistant/components/recorder/core.py:78-78]()
- `StatisticsMetaManager`: Manages long-term statistics metadata and unit conversions [homeassistant/components/recorder/core.py:84-84]()

For full details, see [Recorder and Statistics](#3.1).

Sources: [homeassistant/components/recorder/db_schema.py:68-96](), [homeassistant/components/recorder/core.py:78-87]()

## The Recorder Component Architecture

### Threaded Execution and Task Queue

```mermaid
graph TB
    subgraph "Main Thread - Event Loop"
        HASS["HomeAssistant"]
        EVENT_BUS["EventBus"]
        STATES["StateMachine"]
        LISTENER["_event_listener"]
    end
    
    subgraph "Recorder Thread Space"
        RECORDER["Recorder instance<br/>(threading.Thread)"]
        QUEUE["_queue: SimpleQueue"]
        SESSION["event_session: Session"]
        
        subgraph "Managers"
            STATES_META["StatesMetaManager"]
            STATE_ATTRS["StateAttributesManager"]
        end
        
        subgraph "Task Loop"
            RUN["run()"]
            PROCESS["_process_one_task_or_event()"]
            COMMIT["_commit_event_session_or_retry()"]
        end
    end
    
    subgraph "Database Executor Pool"
        POOL["DBInterruptibleThreadPoolExecutor"]
    end
    
    subgraph "Database Storage"
        ENG["SQLAlchemy Engine"]
        DB[(Database)]
    end
    
    EVENT_BUS -->|"async_fire"| LISTENER
    STATES -->|"async_set"| EVENT_BUS
    LISTENER -->|"queue.put_nowait"| QUEUE
    
    RECORDER -->|"executes"| RUN
    RUN -->|"queue.get()"| QUEUE
    RUN --> PROCESS
    PROCESS --> SESSION
    PROCESS --> STATES_META
    PROCESS --> STATE_ATTRS
    RUN --> COMMIT
    
    COMMIT --> SESSION
    SESSION --> ENG
    ENG --> DB
    
    HASS -->|"async_add_executor_job"| POOL
    POOL --> ENG
```

The `Recorder` class subclasses `threading.Thread` [homeassistant/components/recorder/core.py:146-146]() and operates asynchronously from the main event loop. Incoming state change events and database tasks are pushed into a thread-safe `SimpleQueue` [homeassistant/components/recorder/core.py:176-176]() and committed in batches according to `commit_interval`. Long-running queries are offloaded to `DBInterruptibleThreadPoolExecutor` [homeassistant/components/recorder/core.py:75-75]().

For details on queue management, session lifecycles, and query optimizations, see [Recorder and Statistics](#3.1).

Sources: [homeassistant/components/recorder/core.py:75-203](), [homeassistant/components/recorder/__init__.py:141-182]()

## Statistics System

The statistics subsystem compiles high-frequency state data into long-term metrics across two intervals:
1. **Short-Term Statistics (5-minute)**: Triggered every 5 minutes by `StatisticsTask` or `CompileMissingStatisticsTask` [homeassistant/components/recorder/tasks.py:94-100](), querying sensor entities via `_get_sensor_states()` [homeassistant/components/sensor/recorder.py:135-157]() and computing aggregates based on `SensorStateClass` [homeassistant/components/sensor/recorder.py:66-75](). Stored in `StatisticsShortTerm` [homeassistant/components/recorder/db_schema.py:100-100]().
2. **Long-Term Statistics (Hourly)**: Aggregates twelve 5-minute intervals into hourly records in `Statistics` [homeassistant/components/recorder/statistics.py:168-191](), supporting arithmetic and circular mean calculations [homeassistant/components/recorder/models.py:102-102]().

For complete implementation details, see [Recorder and Statistics](#3.1). For analytical entities that consume this data, see [Derived and Analytical Sensors](#3.3) and [Energy Dashboard and Utility Data](#3.4).

Sources: [homeassistant/components/recorder/statistics.py:168-203](), [homeassistant/components/sensor/recorder.py:66-157](), [homeassistant/components/recorder/tasks.py:94-106]()

## Schema Migrations and Maintenance

Database schema updates are managed through `migration.py` [homeassistant/components/recorder/migration.py:1-3](). Depending on the target schema version, migrations execute either synchronously at startup (non-live) or asynchronously in the background once startup completes (live migration, supported from schema version 48 onward) [homeassistant/components/recorder/migration.py:131-135](). Automatic purging and repacking utilities (`PurgeTask`) maintain database size constraints [homeassistant/components/recorder/tasks.py:96-96]().

For details on migration workflows and error recovery, see [Recorder and Statistics](#3.1).

Sources: [homeassistant/components/recorder/migration.py:1-145](), [homeassistant/components/recorder/tasks.py:85-104]()

## Backup Management and JSON Storage

Beyond relational data persistence, Home Assistant includes:
- **Backup Manager**: Coordinates system backups, supporting local archives, Supervisor (`hassio`) integration, and cloud/network storage agents (Google Drive, OneDrive, S3, WebDAV) [homeassistant/components/backup/manager.py:1-130](). For details, see [Backup and Storage Helpers](#3.2).
- **Storage Helper**: Located at `helpers/storage.py`, it provides asynchronous JSON file persistence utilizing atomic writes, used extensively by registries (Entity, Device, Area) and component state handlers. For details, see [Backup and Storage Helpers](#3.2).

Sources: [homeassistant/components/backup/manager.py:1-130]()

---

