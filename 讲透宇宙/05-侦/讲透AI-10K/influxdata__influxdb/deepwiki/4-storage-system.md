<!-- source: DeepWiki mcp.deepwiki.com · repo influxdata/influxdb · page 4 Storage System · fetched 2026-11-19 -->

# Storage System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [influxdb3/src/commands/create.rs](influxdb3/src/commands/create.rs)
- [influxdb3/src/commands/serve.rs](influxdb3/src/commands/serve.rs)
- [influxdb3/src/commands/update.rs](influxdb3/src/commands/update.rs)
- [influxdb3/tests/cli/api.rs](influxdb3/tests/cli/api.rs)
- [influxdb3/tests/cli/mod.rs](influxdb3/tests/cli/mod.rs)
- [influxdb3/tests/server/mod.rs](influxdb3/tests/server/mod.rs)
- [influxdb3_catalog/Cargo.toml](influxdb3_catalog/Cargo.toml)
- [influxdb3_catalog/src/catalog.rs](influxdb3_catalog/src/catalog.rs)
- [influxdb3_client/src/lib.rs](influxdb3_client/src/lib.rs)
- [influxdb3_processing_engine/Cargo.toml](influxdb3_processing_engine/Cargo.toml)
- [influxdb3_processing_engine/src/lib.rs](influxdb3_processing_engine/src/lib.rs)
- [influxdb3_processing_engine/src/manager.rs](influxdb3_processing_engine/src/manager.rs)
- [influxdb3_processing_engine/src/plugins.rs](influxdb3_processing_engine/src/plugins.rs)
- [influxdb3_py_api/Cargo.toml](influxdb3_py_api/Cargo.toml)
- [influxdb3_py_api/src/lib.rs](influxdb3_py_api/src/lib.rs)
- [influxdb3_py_api/src/system_py.rs](influxdb3_py_api/src/system_py.rs)
- [influxdb3_server/src/all_paths.rs](influxdb3_server/src/all_paths.rs)
- [influxdb3_server/src/http.rs](influxdb3_server/src/http.rs)
- [influxdb3_server/src/lib.rs](influxdb3_server/src/lib.rs)
- [influxdb3_server/tests/lib.rs](influxdb3_server/tests/lib.rs)
- [influxdb3_types/Cargo.toml](influxdb3_types/Cargo.toml)
- [influxdb3_types/src/http.rs](influxdb3_types/src/http.rs)
- [influxdb3_wal/Cargo.toml](influxdb3_wal/Cargo.toml)
- [influxdb3_wal/src/lib.rs](influxdb3_wal/src/lib.rs)
- [influxdb3_wal/src/object_store.rs](influxdb3_wal/src/object_store.rs)
- [influxdb3_write/src/lib.rs](influxdb3_write/src/lib.rs)
- [influxdb3_write/src/paths.rs](influxdb3_write/src/paths.rs)
- [influxdb3_write/src/persister.rs](influxdb3_write/src/persister.rs)
- [influxdb3_write/src/write_buffer/mod.rs](influxdb3_write/src/write_buffer/mod.rs)
- [influxdb3_write/src/write_buffer/persisted_files.rs](influxdb3_write/src/write_buffer/persisted_files.rs)
- [influxdb3_write/src/write_buffer/queryable_buffer.rs](influxdb3_write/src/write_buffer/queryable_buffer.rs)
- [influxdb3_write/src/write_buffer/validator.rs](influxdb3_write/src/write_buffer/validator.rs)

</details>



## Purpose and Scope

This document details the InfluxDB 3 Core storage architecture, covering Parquet file persistence, object store integration, the Write-Ahead Log (WAL), and the `object_store_utils` crate. The storage system provides durability guarantees by combining immediate WAL persistence with long-term optimized Parquet storage.

For detailed information on specific sub-systems, see the following child pages:
- **[Parquet Persistence](#4.1)** — Serialization details, `Persister` implementation, snapshot/checkpoint lifecycles, and `Gen1 Duration` partitioning.
- **[Object Store Integration](#4.2)** — Supported backends (S3/GCS/Azure/Local), the `object_store_utils` retry logic, and memory caching.

## Storage Architecture Overview

The storage system implements a tiered architecture that bridges high-speed ingestion with cost-effective long-term storage:

```mermaid
graph TB
    subgraph "Ingestion & Durability"
        LP["Line Protocol"] --> WB["WriteBufferImpl"]
        WB --> WAL["WalObjectStore"]
        WAL --> OS_WAL["WAL Files<br/>(Object Store)"]
    end
    
    subgraph "In-Memory Buffer"
        WB --> QB["QueryableBuffer"]
        WAL -.->|Notify| QB
        QB --> TBUF["TableBuffer"]
    end
    
    subgraph "Persistence Engine"
        QB --> PERS["Persister"]
        PERS --> PARQ["Parquet Files<br/>(Object Store)"]
        PERS --> SNAP["Snapshot Metadata<br/>(Object Store)"]
    end

    subgraph "Abstraction Layer"
        OS_WAL --> OSU["object_store_utils"]
        PARQ --> OSU
        SNAP --> OSU
        OSU --> BACKENDS["S3 / GCS / Azure / Local / Mem"]
    end
```

**Storage Architecture Diagram**

The system coordinates data across three primary states:
1.  **Unpersisted (WAL)**: Data is written to `WalObjectStore` for durability before acknowledgment [influxdb3_wal/src/lib.rs:64-67]().
2.  **Buffered (Memory)**: Data is held in `QueryableBuffer` for immediate query access [influxdb3_write/src/write_buffer/queryable_buffer.rs:41-54]().
3.  **Persisted (Parquet)**: Data is periodically snapshotted into compressed Parquet files in object storage [influxdb3_write/src/persister.rs:113-132]().

Sources: [influxdb3_write/src/write_buffer/mod.rs:158-174](), [influxdb3_wal/src/lib.rs:1-4](), [influxdb3_write/src/persister.rs:113-132]()

## Storage Components

### Write-Ahead Log (WAL)
The WAL ensures data durability. The `WalConfig` defines how often data is flushed to the object store and the size of snapshots [influxdb3_wal/src/lib.rs:136-147](). When a WAL file is persisted, the `WalFileNotifier` (implemented by `QueryableBuffer`) is triggered to update in-memory structures [influxdb3_wal/src/lib.rs:118-132]().

### Queryable Buffer
The `QueryableBuffer` manages the `TableBuffer` instances that store `RecordBatch` data in memory [influxdb3_write/src/write_buffer/queryable_buffer.rs:41-54](). It serves as the bridge between the WAL and the persistence layer, coordinating when data is ready to be turned into Parquet files.

### Persister
The `Persister` is the primary interface for writing Parquet data and catalog metadata to object storage [influxdb3_write/src/persister.rs:113-132](). It handles:
- Serializing Arrow `RecordBatch` streams to Parquet bytes [influxdb3_write/src/persister.rs:166-171]().
- Managing `PersistedSnapshot` and `PersistedSnapshotCheckpoint` files to track which Parquet files belong to the current database state [influxdb3_write/src/persister.rs:105-109]().

Sources: [influxdb3_wal/src/lib.rs:136-147](), [influxdb3_write/src/write_buffer/queryable_buffer.rs:41-54](), [influxdb3_write/src/persister.rs:113-132]()

## Data Persistence Lifecycle

Persistence follows a structured lifecycle from ingestion to long-term storage:

| Phase | Component | Action |
| :--- | :--- | :--- |
| **Ingest** | `WriteBufferImpl` | Validates LP and initiates WAL write [influxdb3_write/src/write_buffer/mod.rs:218-230](). |
| **Durability** | `WalObjectStore` | Persists `WalOp` to object storage [influxdb3_wal/src/lib.rs:64-67](). |
| **Buffer** | `QueryableBuffer` | Loads WAL contents into `TableBuffer` for queries [influxdb3_write/src/write_buffer/queryable_buffer.rs:155-159](). |
| **Snapshot** | `Persister` | Converts memory batches to Parquet and updates `snapshot_info.json` [influxdb3_write/src/persister.rs:182-190](). |
| **Checkpoint** | `Persister` | Periodically creates checkpoints to speed up catalog recovery [influxdb3_write/src/persister.rs:126-132](). |

Sources: [influxdb3_write/src/write_buffer/mod.rs:158-174](), [influxdb3_wal/src/lib.rs:64-67](), [influxdb3_write/src/persister.rs:113-132]()

## Object Store and Utilities

The system abstracts storage backends using the `object_store` crate. The `object_store_utils` crate (integrated via `influxdb3_wal` and `influxdb3_write`) provides critical production features:
- **Retry Logic**: Handles transient network failures when communicating with cloud providers.
- **Path Management**: Structured path generation for databases, tables, and WAL segments [influxdb3_write/src/paths.rs]().
- **Caching**: Integration with `influxdb3_cache` for Parquet metadata and data caching to reduce object store latency.

For details on configuration and backend support, see **[Object Store Integration](#4.2)**.

Sources: [influxdb3_write/src/paths.rs:1-15](), [influxdb3_wal/src/object_store.rs:7-15]()

## File Organization and Formats

Data is organized in the object store under a `node_identifier_prefix` to allow multi-node deployments to share buckets safely [influxdb3_write/src/persister.rs:121-122]().

| File Type | Path Pattern | Content |
| :--- | :--- | :--- |
| **WAL** | `wal/{sequence}.wal` | Serialized `WalOp` batches [influxdb3_wal/src/lib.rs:1-4](). |
| **Parquet** | `data/{chunk_time}/{sequence}.parquet` | Compressed Arrow data [influxdb3_write/src/persister.rs:166-171](). |
| **Snapshot** | `snapshots/{sequence}_snapshot_info.json` | Metadata for a set of Parquet files [influxdb3_write/src/persister.rs:182-190](). |
| **Checkpoint** | `checkpoints/{year_month}/{sequence}.json` | Compacted catalog and file state [influxdb3_write/src/persister.rs:105-109](). |

Sources: [influxdb3_write/src/persister.rs:113-132](), [influxdb3_write/src/paths.rs]()

---

