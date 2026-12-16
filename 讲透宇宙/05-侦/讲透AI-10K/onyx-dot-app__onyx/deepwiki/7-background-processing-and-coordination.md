<!-- source: DeepWiki mcp.deepwiki.com · repo onyx-dot-app/onyx · page 7 Background Processing and Coordination · fetched 2026-11-19 -->

# Background Processing and Coordination

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/ee/onyx/background/celery/apps/primary.py](backend/ee/onyx/background/celery/apps/primary.py)
- [backend/ee/onyx/background/celery/tasks/beat_schedule.py](backend/ee/onyx/background/celery/tasks/beat_schedule.py)
- [backend/onyx/background/celery/apps/app_base.py](backend/onyx/background/celery/apps/app_base.py)
- [backend/onyx/background/celery/apps/beat.py](backend/onyx/background/celery/apps/beat.py)
- [backend/onyx/background/celery/apps/heavy.py](backend/onyx/background/celery/apps/heavy.py)
- [backend/onyx/background/celery/apps/light.py](backend/onyx/background/celery/apps/light.py)
- [backend/onyx/background/celery/apps/primary.py](backend/onyx/background/celery/apps/primary.py)
- [backend/onyx/background/celery/tasks/beat_schedule.py](backend/onyx/background/celery/tasks/beat_schedule.py)
- [backend/onyx/background/celery/tasks/monitoring/tasks.py](backend/onyx/background/celery/tasks/monitoring/tasks.py)
- [backend/onyx/configs/constants.py](backend/onyx/configs/constants.py)
- [backend/onyx/document_index/factory.py](backend/onyx/document_index/factory.py)
- [backend/onyx/utils/telemetry.py](backend/onyx/utils/telemetry.py)
- [backend/scripts/dev_run_background_jobs.py](backend/scripts/dev_run_background_jobs.py)
- [backend/supervisord.conf](backend/supervisord.conf)
- [backend/tests/unit/onyx/utils/test_telemetry.py](backend/tests/unit/onyx/utils/test_telemetry.py)
- [web/src/components/icons/icons.tsx](web/src/components/icons/icons.tsx)
- [web/src/lib/connectors/connectors.tsx](web/src/lib/connectors/connectors.tsx)
- [web/src/lib/types.ts](web/src/lib/types.ts)

</details>



## Purpose and Scope

This document provides a high-level overview of Onyx's background processing system built on Celery with Redis-based coordination [backend/supervisord.conf:30-123](). The system orchestrates asynchronous workflows necessary for the platform’s core functionalities, including document indexing, connector lifecycle management, metadata synchronization, permission syncing, and health monitoring.

To separate concerns, heavy workloads, periodic tasks, and coordination responsibilities are distributed among specialized Celery worker pools, coordinated via Redis locks and fencing patterns [backend/supervisord.conf:30-123](), [backend/onyx/background/celery/apps/beat.py:26-80](). Dynamic scheduling adapts to the multi-tenant environment to optimize task dispatch and resource utilization [backend/onyx/background/celery/apps/beat.py:81-153]().

In-depth technical coverage of specific subsystems is provided in the following child pages:
- Celery Worker Architecture: See [Celery Worker Architecture](#7.1)
- Redis Coordination Patterns: See [Redis Coordination Patterns](#7.2)
- Document Indexing Pipeline: See [Document Indexing Pipeline](#7.3)
- Vespa Sync and Maintenance Tasks: See [Vespa Sync and Maintenance Tasks](#7.4)
- Dynamic Task Scheduling: See [Dynamic Task Scheduling](#7.5)
- Connector Lifecycle Operations: See [Connector Lifecycle Operations](#7.6)

Sources: [backend/supervisord.conf:30-123](), [backend/onyx/background/celery/apps/beat.py:26-153]()

---

## System Overview

Onyx leverages Celery as the distributed task queue with Redis serving as both the broker and the core coordination backend. Worker pools are segmented by workload type in `supervisord.conf` to enhance scalability and isolate resources [backend/supervisord.conf:30-123]().

Tasks flow from a central scheduling component (`DynamicTenantScheduler` in `beat.py`) to specialized worker pools, which interact with persistent storage layers such as PostgreSQL, Vespa, and Redis [backend/onyx/background/celery/apps/beat.py:26-153](), [backend/onyx/background/celery/apps/app_base.py:105-124]().

### Background Processing Architecture and Code Mapping

```mermaid
graph TB
    subgraph SchedulingLayer["Scheduling Layer"]
        Beat["DynamicTenantScheduler\n(backend/onyx/background/celery/apps/beat.py)"]
    end

    subgraph WorkerPools["Worker Pools (supervisord.conf)"]
        PrimaryWorker["celery_worker_primary\n(backend/onyx/background/celery/apps/primary.py)"]
        LightWorker["celery_worker_light\n(vespa_metadata_sync, doc_permissions_upsert)"]
        HeavyWorker["celery_worker_heavy\n(connector_pruning, sandbox)"]
        DocFetchWorker["celery_worker_docfetching\n(connector_doc_fetching)"]
        DocProcessWorker["celery_worker_docprocessing\n(docprocessing)"]
    end

    subgraph CoordinationLayer["Coordination Layer"]
        TenantTask["TenantAwareTask\n(backend/onyx/background/celery/apps/app_base.py)"]
        RedisLocks["OnyxRedisLocks\n(backend/onyx/configs/constants.py)"]
    end

    subgraph StorageLayer["Storage Layer"]
        Postgres[("PostgreSQL\n(SqlEngine / Sessions)")]
        Vespa[("Vespa / OpenSearch\n(Document Index)")]
        RedisDB[("Redis\n(RedisPool / TenantRedis)")]
    end

    Beat -->|"Dispatches periodic tasks"| PrimaryWorker
    Beat -->|"Dispatches periodic tasks"| LightWorker
    Beat -->|"Dispatches periodic tasks"| HeavyWorker

    PrimaryWorker -->|"Executes via base class"| TenantTask
    LightWorker -->|"Executes via base class"| TenantTask
    HeavyWorker -->|"Executes via base class"| TenantTask

    TenantTask -.->|"Sets contextvar"| CURRENT_TENANT_ID_CONTEXTVAR
    PrimaryWorker -.->|"Acquires lock"| RedisLocks

    LightWorker --> Postgres
    LightWorker --> Vespa
    DocProcessWorker --> Postgres
    DocProcessWorker --> Vespa

    PrimaryWorker --> RedisDB
    LightWorker --> RedisDB
    HeavyWorker --> RedisDB
```

This diagram bridges natural language concepts to exact code entities, showing how `DynamicTenantScheduler` feeds tasks into worker processes managed by `supervisord.conf`, which execute tasks wrapped by `TenantAwareTask` [backend/onyx/background/celery/apps/beat.py:26-153](), [backend/supervisord.conf:30-123](), [backend/onyx/background/celery/apps/app_base.py:105-124]().

Sources: [backend/onyx/background/celery/apps/beat.py:26-153](), [backend/supervisord.conf:30-123](), [backend/onyx/background/celery/apps/app_base.py:105-124]()

---

## Celery Worker Architecture

Onyx's Celery deployment uses multiple worker pools defined in `supervisord.conf` and executed via versioned apps [backend/supervisord.conf:30-123](), [backend/scripts/dev_run_background_jobs.py:22-138]():

| Worker Pool | App Name | Queues | Purpose |
| --- | --- | --- | --- |
| **Primary** | `celery_worker_primary` | `celery` | Core coordination, singleton cleanup tasks [backend/supervisord.conf:30-40]() |
| **Light** | `celery_worker_light` | `vespa_metadata_sync`, `connector_deletion`, `doc_permissions_upsert`, `checkpoint_cleanup`, `index_attempt_cleanup`, `index_reclaim`, `chat_ttl_deletion`, `capability_checks_draft` | Lightweight metadata sync and database maintenance [backend/supervisord.conf:44-53]() |
| **Heavy** | `celery_worker_heavy` | `connector_pruning`, `connector_doc_permissions_sync`, `connector_external_group_sync`, `csv_generation`, `sandbox`, `connector_hierarchy_fetching`, `capability_checks` | Resource-intensive sync tasks including pruning and permissions [backend/supervisord.conf:55-64]() |
| **DocFetching** | `celery_worker_docfetching` | `connector_doc_fetching` | I/O-bound tasks for pulling external documents [backend/supervisord.conf:102-111]() |
| **DocProcessing** | `celery_worker_docprocessing` | `docprocessing`, `port` | CPU-bound document parsing & embedding generation [backend/supervisord.conf:66-75]() |
| **User File Processing** | `celery_worker_user_file_processing` | `user_file_processing`, `user_file_project_sync`, `user_file_delete`, `user_file_port` | Processing user-uploaded files and project sync [backend/supervisord.conf:77-86]() |
| **Scheduled Tasks** | `celery_worker_scheduled_tasks` | `scheduled_tasks` | Dedicated worker for Craft-related scheduled agent tasks [backend/supervisord.conf:88-100]() |
| **Monitoring** | `celery_worker_monitoring` | `monitoring` | Health checks, telemetry, and monitoring [backend/supervisord.conf:113-122]() |

For more details on worker configuration, concurrency tuning, and pool behavior, see [Celery Worker Architecture](#7.1).

Sources: [backend/supervisord.conf:30-123](), [backend/scripts/dev_run_background_jobs.py:22-138]()

---

## Redis Coordination Patterns

Redis is utilized for task coordination and synchronization across distributed workers:
- **Redis Locks** (`OnyxRedisLocks`) provide distributed locking to enforce singleton or mutually exclusive tasks (e.g., `PRIMARY_WORKER` lock in `primary.py`) [backend/onyx/background/celery/apps/primary.py:157-178]().
- **Fence Pattern** tracks contexts where workers must fence old tasks or coordinate multi-step job executions.
- **TenantRedis and RedisPool** abstractions inject tenant-specific prefixes and provide singleton Redis connections for tenant isolation.

The `TenantAwareTask` base class in `app_base.py` sets up the tenant identification in a context variable (`CURRENT_TENANT_ID_CONTEXTVAR`) per task run to ensure proper multi-tenant scoping throughout task logic [backend/onyx/background/celery/apps/app_base.py:105-124]().

For comprehensive detail on these patterns and classes, refer to [Redis Coordination Patterns](#7.2).

Sources: [backend/onyx/background/celery/apps/app_base.py:105-124](), [backend/onyx/background/celery/apps/primary.py:157-178]()

---

## Document Indexing Pipeline

The pipeline for document indexing is orchestrated via Celery tasks split between:
- **Document Fetching** handled by the DocFetching worker pool (`celery_worker_docfetching`), responsible for retrieving raw data from connectors [backend/supervisord.conf:102-111]().
- **Document Processing** performed by the DocProcessing worker pool (`celery_worker_docprocessing`), executing parsing, chunking, embedding generation, and storing results [backend/supervisord.conf:66-75]().

These pipelines ensure that documents are embedded semantically and indexed efficiently for retrieval and chat use.

For detailed mechanisms of docfetching/docprocessing tasks and document chunking/embedding, see [Document Indexing Pipeline](#7.3).

Sources: [backend/supervisord.conf:66-111]()

---

## Vespa Sync and Maintenance Tasks

To maintain the integrity and freshness of the document search index, Onyx runs periodic maintenance tasks that:
- Synchronize metadata between PostgreSQL and Vespa.
- Handle document set and user group synchronization.
- Perform health checks and resource health refreshes (e.g., `cloud_check_alembic` in `monitoring/tasks.py`) [backend/onyx/background/celery/tasks/monitoring/tasks.py:53-81]().

These tasks run primarily on the Light Worker or Monitoring worker pools and are dispatched by the beat scheduler according to configured intervals [backend/supervisord.conf:44-54](), [backend/supervisord.conf:113-122]().

For full coverage of Sync and Maintenance tasks, see [Vespa Sync and Maintenance Tasks](#7.4).

Sources: [backend/onyx/background/celery/tasks/monitoring/tasks.py:53-81](), [backend/supervisord.conf:44-54]()

---

## Dynamic Task Scheduling

The periodic task schedule in Onyx is dynamically generated by a custom beat scheduler subclass, `DynamicTenantScheduler` in `beat.py` [backend/onyx/background/celery/apps/beat.py:26-80]().

It supports:
- Multi-tenant task expansion: enumerating all tenant IDs via `get_all_tenant_ids()` and generating tenant-scoped periodic tasks [backend/onyx/background/celery/apps/beat.py:120-152]().
- Task scheduling cadence adjustments via a `beat_multiplier` which can throttle how often tasks run [backend/onyx/background/celery/apps/beat.py:167-172]().
- Separate schedules for cloud-wide system tasks and per-tenant tasks [backend/onyx/background/celery/apps/beat.py:81-111]().
- Runtime reloading of schedule configurations without restarting beat, with liveness probes [backend/onyx/background/celery/apps/beat.py:60-79]().

For detailed implementation and task scheduling logic, see [Dynamic Task Scheduling](#7.5).

Sources: [backend/onyx/background/celery/apps/beat.py:26-175](), [backend/onyx/background/celery/tasks/beat_schedule.py:47-120]()

---

## Connector Lifecycle Operations

Connectors have complex lifecycle management that involves a series of Celery tasks covering:
- Pruning stale or orphaned data via pruning queues.
- Connector deletion with safe cleanup of associated documents and permissions.
- Permission and external group synchronization to maintain access controls.
- Hierarchy fetching to update structure information for connectors.

These tasks are triggered by beat scheduled task templates defined in `beat_schedule.py` (e.g., `check-for-indexing`, `check-for-pruning`) [backend/onyx/background/celery/tasks/beat_schedule.py:81-120](), which acquire relevant Redis locks to ensure task serialization.

For full details on pruning workflows, connector deletion, permission syncing tasks, and user file processing tasks, see [Connector Lifecycle Operations](#7.6).

Sources: [backend/onyx/background/celery/tasks/beat_schedule.py:81-120]()

---

