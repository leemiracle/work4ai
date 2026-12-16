<!-- source: DeepWiki mcp.deepwiki.com · repo cvat-ai/cvat · page 4 Data Layer · fetched 2026-11-19 -->

# Data Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [cvat-cli/pyproject.toml](cvat-cli/pyproject.toml)
- [cvat-cli/src/cvat_cli/version.py](cvat-cli/src/cvat_cli/version.py)
- [cvat-sdk/gen/generate.sh](cvat-sdk/gen/generate.sh)
- [cvat-ui/package.json](cvat-ui/package.json)
- [cvat/__init__.py](cvat/__init__.py)
- [cvat/apps/engine/backup.py](cvat/apps/engine/backup.py)
- [cvat/apps/engine/cache.py](cvat/apps/engine/cache.py)
- [cvat/apps/engine/cloud_provider.py](cvat/apps/engine/cloud_provider.py)
- [cvat/apps/engine/frame_provider.py](cvat/apps/engine/frame_provider.py)
- [cvat/apps/engine/media_extractors.py](cvat/apps/engine/media_extractors.py)
- [cvat/apps/engine/models.py](cvat/apps/engine/models.py)
- [cvat/apps/engine/serializers.py](cvat/apps/engine/serializers.py)
- [cvat/apps/engine/task.py](cvat/apps/engine/task.py)
- [cvat/apps/engine/tests/test_rest_api.py](cvat/apps/engine/tests/test_rest_api.py)
- [cvat/apps/engine/utils.py](cvat/apps/engine/utils.py)
- [cvat/apps/engine/views.py](cvat/apps/engine/views.py)
- [cvat/schema.yml](cvat/schema.yml)
- [cvat/settings/base.py](cvat/settings/base.py)
- [docker-compose.yml](docker-compose.yml)
- [helm-chart/Chart.yaml](helm-chart/Chart.yaml)
- [helm-chart/values.yaml](helm-chart/values.yaml)
- [utils/dataset_manifest/core.py](utils/dataset_manifest/core.py)
- [utils/dataset_manifest/create.py](utils/dataset_manifest/create.py)
- [utils/dataset_manifest/utils.py](utils/dataset_manifest/utils.py)

</details>



## Purpose and Scope

This document outlines the multi-tier data storage architecture employed by CVAT, focusing on the key systems for persistence, caching, and analytics. It introduces the main components involved in storing task and annotation metadata, ephemeral cache, media files, and analytics data, and describes their primary roles and interactions.

This is a high-level overview intended as the parent page for the detailed storage subsystem documentation. For deeper insights, please refer to the linked child pages:

- [Database Architecture](#4.1) — PostgreSQL schema, Django ORM models, migrations, and data querying strategies across key CVAT apps like `engine`, `iam`, and `organizations`.
- [Caching Strategy](#4.2) — Redis in-memory cache, Kvrocks persistent cache, chunk caching mechanisms, and the `redis_handler` migration system.
- [Storage Systems](#4.3) — Local and cloud file storage (S3/Azure/GCS), media processing workflows, manifest management, and DICOM utilities.
- [Analytics and Events](#4.4) — ClickHouse OLAP database, event log ingestion via Vector, Grafana dashboards, and the `events` app signal/handler architecture.

The data layer forms the backend’s foundation, supporting the entire annotation workflow, responsive UI operations, asynchronous jobs, and data analytics.

## Architecture Overview

CVAT leverages a multi-tiered data storage paradigm to balance access performance, data durability, and scalability. The storage layers serve distinct data types and access patterns optimized for their usage scenarios:

| Tier       | System            | Role                                         | Access Latency | Persistence Model                |
|------------|-------------------|----------------------------------------------|----------------|---------------------------------|
| Hot Cache  | Redis (cvat_redis_inmem)  | Session data, RQ job queues, distributed locks | Sub-millisecond | Snapshots + AOF durability |
| Warm Cache | Kvrocks (cvat_redis_ondisk) | Video chunk and compressed frame cache        | ~100 milliseconds | Disk-backed persistent cache |
| Persistent Storage | PostgreSQL (cvat_db)      | Metadata, annotations, user and org data       | Milliseconds | ACID-compliant relational DB |
| Analytics  | ClickHouse (cvat_clickhouse) | Event logs, metrics, user activity data        | Batch / OLAP | Columnar MergeTree engine |

**Sources:** [docker-compose.yml:8-38](), [cvat/settings/base.py:111-151]()

### Storage Architecture Diagram

The following diagram maps the high-level storage tiers to their respective service containers and roles within the CVAT environment.

```mermaid
graph TB
    subgraph "Application Layer"
        DjangoServer["Django Backend (cvat_server)"]
        BackgroundWorkers["Background Workers (cvat_worker_*)"]
    end
    
    subgraph "Hot Tier - In-Memory Cache"
        RedisInMem["Redis In-Memory<br/>Container: cvat_redis_inmem<br/>Port: 6379"]
    end
    
    subgraph "Warm Tier - Persistent Cache"
        KvrocksCache["Kvrocks On-Disk Cache<br/>Container: cvat_redis_ondisk<br/>Port: 6666"]
    end
    
    subgraph "Persistent Storage - PostgreSQL"
        PostgresDB["PostgreSQL 15<br/>Container: cvat_db<br/>Port: 5432<br/>Database: cvat"]
    end
    
    subgraph "Analytics Tier - OLAP Database"
        ClickHouseDB["ClickHouse<br/>Container: cvat_clickhouse<br/>Port: 8123"]
        VectorCollector["Vector Log Collector<br/>Container: vector<br/>Port: 8282"]
    end
    
    subgraph "File Storage Volumes"
        DataVolume["cvat_data<br/>(/home/django/data)"]
        KeysVolume["cvat_keys<br/>(/home/django/keys)"]
        LogsVolume["cvat_logs<br/>(/home/django/logs)"]
    end
    
    DjangoServer -->|Session & RQ Jobs| RedisInMem
    DjangoServer -->|Chunk Cache| KvrocksCache
    DjangoServer -->|Metadata ORM| PostgresDB
    DjangoServer -->|Event Logging| VectorCollector
    DjangoServer -->|Media Files| DataVolume
    
    BackgroundWorkers -->|Consume Jobs| RedisInMem
    BackgroundWorkers -->|Store Video Chunks| KvrocksCache
    BackgroundWorkers -->|Save Annotations| PostgresDB
    
    VectorCollector -->|Insert Events| ClickHouseDB
```

**Sources:** [docker-compose.yml:41-84](), [docker-compose.yml:331-343]()

## Storage Components

### Redis In-Memory Cache (`cvat_redis_inmem`)

Redis serves as the hot, in-memory cache supporting low-latency storage for ephemeral data critical to user sessions and task coordination:

- **Session management:** Stores Django authentication sessions.
- **Job queues:** Implements `django_rq` for background task metadata and statuses [cvat/settings/base.py:118]().
- **Distributed locking:** Coordinates annotation concurrency and media extraction.

Redis is configured with automatic periodic snapshots every 60 seconds (if >100 keys changed) and enables Append Only File (AOF) for durability [docker-compose.yml:54-66]().

**Sources:** [docker-compose.yml:54-66](), [cvat/settings/base.py:118]()

### Kvrocks Persistent Cache (`cvat_redis_ondisk`)

Kvrocks is a Redis-compatible, on-disk key-value store used primarily for caching video chunks and compressed images. It bridges the gap between volatile RAM cache and slower persistent storage.

- **Chunk Caching:** Stores extracted video chunks to avoid re-extraction overhead [cvat/apps/engine/cache.py:50-55]().
- **Compaction:** Configured with a daily cron job (`0 3 * * *`) to reclaim disk space [docker-compose.yml:82-84]().

**Sources:** [docker-compose.yml:68-84](), [cvat/apps/engine/cache.py:50-55]()

### PostgreSQL Database (`cvat_db`)

PostgreSQL is the authoritative relational database housing structured metadata.

- **Models:** Implements Django ORM models defined in `cvat/apps/engine/models.py`, `cvat/apps/iam/models.py`, and `cvat/apps/organizations/models.py`.
- **Integrity:** Ensures data consistency for complex relationships between Projects, Tasks, Jobs, and Annotations [cvat/apps/engine/models.py:71-91]().
- **Default Config:** Uses `postgres:15-alpine` image with a default database named `cvat` [docker-compose.yml:41-52]().

**Sources:** [cvat/apps/engine/models.py:71-91](), [docker-compose.yml:41-52]()

### ClickHouse Analytics Database (`cvat_clickhouse`)

ClickHouse supports analytic workloads by storing event logs in a columnar store optimized for rapid queries over large data volumes.

- **Event Ingestion:** Receives logs from the `vector` service, which collects logs from the Django server and workers [docker-compose.yml:18-20]().
- **OLAP:** Optimized for calculating metrics and generating quality reports [cvat/apps/quality_control/models.py]().

**Sources:** [docker-compose.yml:331-343](), [docker-compose.yml:18-20]()

## Data Flow Patterns

### Chunk Cache and Worker Interaction

When a user requests a frame, the system checks the `MediaCache`. If the chunk is missing, an asynchronous job is enqueued in Redis for a worker to process.

```mermaid
sequenceDiagram
    participant UI as "UI Client"
    participant API as "Django API"
    participant KV as "Kvrocks Cache"
    participant RQ as "Redis Queue"
    participant W as "Chunk Worker"
    
    UI->>API: GET /api/jobs/{id}/data?number=0
    API->>KV: Check chunk_0 exists
    alt Cache Hit
        KV-->>API: Return chunk data
        API-->>UI: 200 OK (Frame Data)
    else Cache Miss
        API->>RQ: Enqueue chunk extraction job
        API-->>UI: 202 Accepted (In Progress)
        RQ->>W: Process TaskMedia
        W->>KV: Save extracted chunk
        W->>RQ: Mark complete
    end
```

**Sources:** [cvat/apps/engine/views.py:50-55](), [cvat/apps/engine/background.py:49]()

## Volume Management

| Volume Name     | Mount Path                 | Purpose                                 |
|-----------------|----------------------------|-----------------------------------------|
| `cvat_db`       | `/var/lib/postgresql/data` | PostgreSQL persistent data              |
| `cvat_data`     | `/home/django/data`        | Uploaded media, task files, exports     |
| `cvat_keys`     | `/home/django/keys`        | `secret_key.py` and cloud storage keys  |
| `cvat_logs`     | `/home/django/logs`        | Application log files                   |
| `cvat_cache_db` | `/var/lib/kvrocks`         | Persistent chunk cache files            |

**Sources:** [docker-compose.yml:49-50](), [docker-compose.yml:113-116](), [docker-compose.yml:78-79]()

---

For details, see:
- [Database Architecture](#4.1)
- [Caching Strategy](#4.2)
- [Storage Systems](#4.3)
- [Analytics and Events](#4.4)

---

