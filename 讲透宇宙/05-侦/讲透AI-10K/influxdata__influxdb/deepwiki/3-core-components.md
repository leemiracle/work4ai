<!-- source: DeepWiki mcp.deepwiki.com · repo influxdata/influxdb · page 3 Core Components · fetched 2026-11-19 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [influxdb3/Cargo.toml](influxdb3/Cargo.toml)
- [influxdb3/src/commands/create.rs](influxdb3/src/commands/create.rs)
- [influxdb3/src/commands/serve.rs](influxdb3/src/commands/serve.rs)
- [influxdb3/src/commands/update.rs](influxdb3/src/commands/update.rs)
- [influxdb3/src/main.rs](influxdb3/src/main.rs)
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
- [influxdb3_server/Cargo.toml](influxdb3_server/Cargo.toml)
- [influxdb3_server/src/all_paths.rs](influxdb3_server/src/all_paths.rs)
- [influxdb3_server/src/http.rs](influxdb3_server/src/http.rs)
- [influxdb3_server/src/lib.rs](influxdb3_server/src/lib.rs)
- [influxdb3_server/tests/lib.rs](influxdb3_server/tests/lib.rs)
- [influxdb3_types/Cargo.toml](influxdb3_types/Cargo.toml)
- [influxdb3_types/src/http.rs](influxdb3_types/src/http.rs)
- [influxdb3_wal/Cargo.toml](influxdb3_wal/Cargo.toml)
- [influxdb3_wal/src/lib.rs](influxdb3_wal/src/lib.rs)
- [influxdb3_wal/src/object_store.rs](influxdb3_wal/src/object_store.rs)
- [influxdb3_write/Cargo.toml](influxdb3_write/Cargo.toml)
- [influxdb3_write/src/lib.rs](influxdb3_write/src/lib.rs)
- [influxdb3_write/src/paths.rs](influxdb3_write/src/paths.rs)
- [influxdb3_write/src/persister.rs](influxdb3_write/src/persister.rs)
- [influxdb3_write/src/write_buffer/mod.rs](influxdb3_write/src/write_buffer/mod.rs)
- [influxdb3_write/src/write_buffer/persisted_files.rs](influxdb3_write/src/write_buffer/persisted_files.rs)
- [influxdb3_write/src/write_buffer/queryable_buffer.rs](influxdb3_write/src/write_buffer/queryable_buffer.rs)
- [influxdb3_write/src/write_buffer/validator.rs](influxdb3_write/src/write_buffer/validator.rs)

</details>



This document provides an overview of the main system components that make up InfluxDB 3 Core, describing their responsibilities and interactions through specific code entities. Understanding these components is essential for developers working on the codebase.

## System Component Overview

InfluxDB 3 Core is built around several major components implemented as specific Rust structs and traits. The following diagram shows the primary code entities and their relationships:

```mermaid
graph TD
    HttpApi["HttpApi"] -->|"write_lp()"| WriteBufferImpl["WriteBufferImpl"]
    HttpApi -->|"execute_sql()"| QueryExecutorImpl["QueryExecutorImpl"]
    HttpApi -->|"plugin requests"| ProcessingEngineManagerImpl["ProcessingEngineManagerImpl"]
    
    subgraph "Write Path Components"
        WriteBufferImpl -->|"validate"| WriteValidator["WriteValidator"]
        WriteBufferImpl -->|"write_ops()"| WalObjectStore["WalObjectStore"]
        WriteBufferImpl -->|"update_schema()"| Catalog["Catalog"]
        WriteBufferImpl -->|"get_table_chunks()"| QueryableBuffer["QueryableBuffer"]
        WriteBufferImpl -->|"persist"| Persister["Persister"]
        
        WalObjectStore -->|"notify()"| QueryableBuffer
        QueryableBuffer -->|"buffer_write_ops()"| TableBuffer["TableBuffer"]
    end
    
    subgraph "Query Path Components"
        QueryExecutorImpl -->|"db_schema()"| Catalog
        QueryExecutorImpl -->|"get_table_chunks()"| WriteBufferImpl
        QueryExecutorImpl -->|"last_cache_provider()"| LastCacheProvider["LastCacheProvider"]
        QueryExecutorImpl -->|"distinct_cache_provider()"| DistinctCacheProvider["DistinctCacheProvider"]
    end
    
    subgraph "Storage Layer"
        Persister -->|"put()"| ObjectStore["Arc<dyn ObjectStore>"]
        WalObjectStore -->|"put()"| ObjectStore
        Catalog -->|"persist_catalog()"| ObjectStore
    end
```

Sources:
- [influxdb3_server/src/http.rs:568-577]()
- [influxdb3_write/src/write_buffer/mod.rs:156-172]()
- [influxdb3_server/src/http.rs:1040-1070]()
- [influxdb3_processing_engine/src/lib.rs:109-124]()

## Write System

The write system is implemented through the `WriteBufferImpl` struct and associated components that handle data ingestion, validation, and persistence. For details, see [Write System](#3.1).

### WriteBufferImpl Class Hierarchy

```mermaid
graph TD
    WriteBufferImpl["WriteBufferImpl"] -.->|"implements"| Bufferer["trait Bufferer"]
    WriteBufferImpl -.->|"implements"| ChunkContainer["trait ChunkContainer"] 
    WriteBufferImpl -.->|"implements"| DistinctCacheManager["trait DistinctCacheManager"]
    WriteBufferImpl -.->|"implements"| LastCacheManager["trait LastCacheManager"]
    WriteBufferImpl -.->|"implements"| WriteBuffer["trait WriteBuffer"]
    
    subgraph "WriteBufferImpl Fields"
        WriteBufferImplFields["catalog: Arc<Catalog><br/>persister: Arc<Persister><br/>wal: Arc<dyn Wal><br/>buffer: Arc<QueryableBuffer><br/>last_cache: Arc<LastCacheProvider><br/>distinct_cache: Arc<DistinctCacheProvider>"]
    end
    
    WriteBufferImpl --> WriteBufferImplFields
```

### Key WriteBufferImpl Methods

The `WriteBufferImpl` orchestrates the write path through these key methods:

| Method | Purpose | Key Implementation Details |
|--------|---------|---------------------------|
| `write_lp()` | Main entry point for writes | Calls `WriteValidator::initialize()` then `write_ops()` |
| `get_table_chunks()` | Provides data for queries | Combines buffer chunks with persisted Parquet files |
| `wal()` | Returns the WAL instance | Access to the `Wal` trait implementation |

Sources:
- [influxdb3_write/src/write_buffer/mod.rs:156-172]()
- [influxdb3_write/src/lib.rs:67-103]()
- [influxdb3_write/src/write_buffer/mod.rs:218-280]()

### WriteValidator Component

The `WriteValidator` validates line protocol against the catalog schema. It ensures that incoming data matches existing column types and updates the catalog for new tables or columns.

Sources:
- [influxdb3_write/src/write_buffer/validator.rs:1-50]()
- [influxdb3_write/src/write_buffer/mod.rs:11-23]()

## Write-Ahead Log (WAL)

The WAL provides durability guarantees by logging operations before they are acknowledged. For details, see [Write-Ahead Log (WAL)](#3.2).

### WalObjectStore Implementation

The `WalObjectStore` struct implements the `Wal` trait and provides durability using object storage.

| Component | Responsibility |
|-----------|---------------|
| `WalConfig` | Configures flush intervals and segment sizes |
| `WalFileNotifier` | Notifies the system when WAL segments are persisted |
| `WalOp` | Represents a single operation (Write, Delete, etc.) |

Sources:
- [influxdb3_wal/src/lib.rs:1-115]()
- [influxdb3_write/src/write_buffer/mod.rs:44-47]()

## Query System

The query system processes SQL and InfluxQL queries using DataFusion. For details, see [Query System](#3.3).

### QueryExecutorImpl Structure

The `QueryExecutorImpl` is the primary entry point for query execution, managing planning and execution against both the `WriteBuffer` and persisted storage.

Sources:
- [influxdb3/src/commands/serve.rs:28-28]()
- [influxdb3_server/src/http.rs:39-41]()

## Catalog and Schema Management

The catalog manages the metadata for databases, tables, and columns. For details, see [Catalog and Schema Management](#3.4).

### Catalog Component Structure

```mermaid
graph TD
    Catalog["Catalog"] --> InnerCatalog["InnerCatalog"]
    InnerCatalog --> Repository["Repository<DbId, DatabaseSchema>"]
    DatabaseSchema --> TableRepository["Repository<TableId, TableDefinition>"]
    TableDefinition --> Schema["Schema"]
```

Sources:
- [influxdb3_catalog/src/catalog.rs:94-102]()
- [influxdb3_catalog/src/catalog.rs:201-216]()
- [influxdb3_write/src/lib.rs:31-32]()

## Cache System

The cache system provides high-performance access to specific data patterns, such as last-values or distinct values. For details, see [Cache System](#3.5).

### Cache Provider Implementations

| Provider | Purpose |
|----------|---------|
| `LastCacheProvider` | Stores the most recent value for specific tags/fields. |
| `DistinctCacheProvider` | Stores unique values for specific columns. |
| `ParquetCache` | Caches Parquet file metadata and data. |

Sources:
- [influxdb3_cache/src/lib.rs:1-50]()
- [influxdb3_write/src/write_buffer/mod.rs:31-38]()

## Processing Engine

The processing engine runs Python-based plugins in response to system events. For details, see [Processing Engine](#3.6).

### ProcessingEngineManagerImpl Structure

The `ProcessingEngineManagerImpl` coordinates the lifecycle of plugins and dispatches events like `WalEvent` or `ScheduleEvent` to the embedded Python VM.

Sources:
- [influxdb3_processing_engine/src/lib.rs:109-124]()
- [influxdb3_processing_engine/src/lib.rs:138-180]()

## System Tables and Observability

The system provides internal visibility through the `system.*` schema and event tracking. For details, see [System Tables and Observability](#3.7).

### Observability Components

| Component | Responsibility |
|-----------|---------------|
| `SysEventStore` | Tracks internal system events (snapshots, errors, etc.). |
| `TelemetryStore` | Manages usage metrics and telemetry reporting. |

Sources:
- [influxdb3/src/commands/serve.rs:34-38]()
- [influxdb3_server/src/lib.rs:33-33]()

## Data Flow

### Write Path Data Flow

```mermaid
sequenceDiagram
    participant Client
    participant HttpApi
    participant WriteBufferImpl
    participant WriteValidator
    participant WalObjectStore
    participant QueryableBuffer
    
    Client->>HttpApi: POST /api/v3/write
    HttpApi->>WriteBufferImpl: write_lp()
    WriteBufferImpl->>WriteValidator: validate schema
    WriteBufferImpl->>WalObjectStore: write_ops()
    WalObjectStore-->>WriteBufferImpl: ack
    WriteBufferImpl->>QueryableBuffer: buffer_wal_contents()
    HttpApi-->>Client: 204 No Content
```

Sources:
- [influxdb3_server/src/http.rs:1040-1070]()
- [influxdb3_write/src/write_buffer/mod.rs:289-353]()
- [influxdb3_write/src/write_buffer/queryable_buffer.rs:153-159]()

---

