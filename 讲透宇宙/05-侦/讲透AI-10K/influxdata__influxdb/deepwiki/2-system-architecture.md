<!-- source: DeepWiki mcp.deepwiki.com · repo influxdata/influxdb · page 2 System Architecture · fetched 2026-11-19 -->

# System Architecture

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



## Purpose and Scope

This document provides a high-level overview of InfluxDB 3.x Core's modular Rust-based architecture and design principles. It covers the major functional components, their relationships, and the overall data flow through the system. 

For detailed information about specific component implementations, see [Core Components](#3). For data ingestion and query processing flows, see [Data Flow](#2.2). For development and deployment guidance, see [Development Guide](#6) and [Deployment Options](#7).

## Architecture Overview

InfluxDB 3.x Core is built as a modular, cloud-native time-series database with a Rust-based architecture. The system is organized into specialized Rust crates within a Cargo workspace, each handling specific responsibilities from data ingestion to query processing.

### Workspace Structure

The InfluxDB 3 Core system is implemented as a Rust workspace containing 20+ specialized crates and a set of shared core utilities:

```mermaid
graph TB
    subgraph "Main Binary"
        influxdb3["influxdb3<br/>Main application binary"]
    end
    
    subgraph "Core Service Layer"
        server["influxdb3_server<br/>HttpApi, QueryExecutorImpl"]
        write["influxdb3_write<br/>WriteBufferImpl, Persister"]
        catalog["influxdb3_catalog<br/>Catalog, Repository"]
        wal["influxdb3_wal<br/>WalObjectStore"]
    end
    
    subgraph "Cache & Processing"
        cache["influxdb3_cache<br/>LastCacheProvider, DistinctCacheProvider"]
        processing["influxdb3_processing_engine<br/>ProcessingEngineManagerImpl"]
        pyapi["influxdb3_py_api<br/>Python VM integration"]
    end
    
    subgraph "Infrastructure"
        authz["influxdb3_authz<br/>TokenAuthenticator"]
        telemetry["influxdb3_telemetry<br/>TelemetryStore"]
        shutdown["influxdb3_shutdown<br/>ShutdownManager"]
        client["influxdb3_client<br/>Client library"]
    end
    
    subgraph "Type System"
        types["influxdb3_types<br/>HTTP types"]
        id["influxdb3_id<br/>DbId, TableId, ParquetFileId"]
        internal_api["influxdb3_internal_api<br/>QueryExecutor trait"]
    end
    
    influxdb3 --> server
    server --> write
    server --> processing
    write --> catalog
    write --> wal
    write --> cache
    processing --> pyapi
    server --> authz
    server --> telemetry
```

Sources: [Cargo.toml:3-89](), [influxdb3/Cargo.toml:37-54](), [influxdb3_write/Cargo.toml:26-34](), [influxdb3_server/Cargo.toml:36-52]()

### Design Principles

The architecture follows several key design principles for technical robustness:

| Principle | Implementation | Benefits |
|-----------|----------------|----------|
| **Modularity** | 20+ separate local crates with clear interfaces | Independent development, testing, and dependency management |
| **Async-First** | Tokio-based runtime and `async-trait` usage | High concurrency for I/O bound tasks |
| **Type Safety** | Strong typing with custom ID types like `DbId` and `TableId` | Compile-time correctness guarantees across crate boundaries |
| **Cloud-Native** | `object_store` abstraction layer | Native support for S3, GCS, Azure, and local storage |
| **Extensibility** | Plugin system with embedded Python VM via `pyo3` | Custom processing logic without core Rust changes |

Sources: [Cargo.toml:92](), [influxdb3_id/src/lib.rs:1-50](), [influxdb3_processing_engine/src/lib.rs:1-104](), [influxdb3_write/src/lib.rs:66-103]()

## Component Relationships

### Core Component Architecture

The following diagram bridges the natural language concepts to the actual Rust structs and traits used in the codebase:

```mermaid
graph TB
    subgraph "External Interfaces"
        HTTP["HttpApi<br/>influxdb3_server::http::HttpApi"]
        gRPC["FlightServer<br/>service_grpc_flight"]
        CLI["influxdb3 CLI binary"]
    end
    
    subgraph "Core Components"
        WriteBuffer["WriteBufferImpl<br/>write_buffer::WriteBufferImpl"]
        QueryExecutor["QueryExecutorImpl<br/>query_executor::QueryExecutorImpl"]
        Catalog["Catalog<br/>catalog::Catalog"]
        QueryableBuffer["QueryableBuffer<br/>queryable_buffer::QueryableBuffer"]
    end
    
    subgraph "Persistence Layer"
        WAL["WalObjectStore<br/>wal::object_store::WalObjectStore"]
        Persister["Persister<br/>persister::Persister"]
        PersistedFiles["PersistedFiles<br/>persisted_files::PersistedFiles"]
    end
    
    subgraph "Cache Providers"
        LastCache["LastCacheProvider<br/>last_cache::LastCacheProvider"]
        DistinctCache["DistinctCacheProvider<br/>distinct_cache::DistinctCacheProvider"]
        ParquetCache["ParquetCacheOracle<br/>parquet_cache::ParquetCacheOracle"]
    end
    
    subgraph "Object Storage"
        ObjectStore["Arc<dyn ObjectStore><br/>S3/GCS/Azure/Local"]
    end
    
    HTTP --> WriteBuffer
    HTTP --> QueryExecutor
    gRPC --> QueryExecutor
    CLI --> HTTP
    
    WriteBuffer --> QueryableBuffer
    WriteBuffer --> WAL
    WriteBuffer --> Catalog
    WriteBuffer --> LastCache
    WriteBuffer --> DistinctCache
    WriteBuffer --> PersistedFiles
    
    QueryExecutor --> WriteBuffer
    QueryExecutor --> Catalog
    QueryableBuffer --> Persister
    
    WAL --> ObjectStore
    Persister --> ObjectStore
    ParquetCache --> ObjectStore
```

Sources: [influxdb3_server/src/http.rs:195-250](), [influxdb3_write/src/write_buffer/mod.rs:158-174](), [influxdb3/src/commands/serve.rs:28-50](), [influxdb3_write/src/write_buffer/queryable_buffer.rs:41-54]()

For a detailed view of interface contracts and dependency graphs between these crates, see [Component Relationships](#2.1).

## Data Flow

### Write Path Data Flow

The write path traces data from HTTP ingestion through the Write-Ahead Log (WAL) to in-memory buffers:

```mermaid
sequenceDiagram
    participant Client
    participant HttpApi as "HttpApi::write_lp"
    participant Validator as "WriteValidator"
    participant WriteBuffer as "WriteBufferImpl::write_lp"
    participant WAL as "WalObjectStore::write_ops"
    participant QueryableBuffer as "QueryableBuffer::buffer_wal_contents"
    participant ObjectStore as "Arc<dyn ObjectStore>"
    
    Client->>HttpApi: "POST /api/v3/write_lp"
    HttpApi->>Validator: "validate_and_parse"
    Validator->>WriteBuffer: "write_lp(db, lp, time)"
    
    WriteBuffer->>WAL: "write_ops(vec![WalOp::Write])"
    WAL->>ObjectStore: "put(wal_path, data)"
    WAL->>QueryableBuffer: "buffer_wal_contents(Arc<WalContents>)"
    QueryableBuffer->>QueryableBuffer: "buffer_write_ops()"
    
    WriteBuffer-->>HttpApi: "BufferedWriteRequest"
    HttpApi-->>Client: "204 No Content"
```

Sources: [influxdb3_server/src/http.rs:625-650](), [influxdb3_write/src/write_buffer/mod.rs:280-350](), [influxdb3_write/src/write_buffer/queryable_buffer.rs:155-160](), [influxdb3_wal/src/object_store.rs:100-150]()

### Query Execution Data Flow

Queries leverage both the in-memory `TableBuffer` and persisted Parquet files:

```mermaid
sequenceDiagram
    participant Client
    participant HttpApi as "HttpApi::query_sql"
    participant QueryExecutor as "QueryExecutorImpl::execute_query"
    participant WriteBuffer as "WriteBufferImpl::get_table_chunks"
    participant QueryableBuffer as "QueryableBuffer::get_table_chunks"
    participant PersistedFiles as "PersistedFiles::get_files_filtered"
    participant DataFusion as "DataFusion Executor"
    
    Client->>HttpApi: "POST /api/v3/query_sql"
    HttpApi->>QueryExecutor: "execute_query(db, query)"
    QueryExecutor->>WriteBuffer: "get_table_chunks(db, table, filter)"
    
    par Memory Chunks
        WriteBuffer->>QueryableBuffer: "get_table_chunks() -> BufferChunk"
    and Persistent Chunks  
        WriteBuffer->>PersistedFiles: "get_files_filtered() -> ParquetFile"
    end
    
    WriteBuffer-->>QueryExecutor: "Vec<Arc<dyn QueryChunk>>"
    QueryExecutor->>DataFusion: "execute_stream()"
    DataFusion-->>HttpApi: "SendableRecordBatchStream"
    HttpApi-->>Client: "Arrow Results"
```

Sources: [influxdb3_server/src/http.rs:450-500](), [influxdb3_write/src/write_buffer/mod.rs:355-448](), [influxdb3_write/src/write_buffer/queryable_buffer.rs:99-144](), [influxdb3_write/src/write_buffer/persisted_files.rs:1-100]()

For a deep dive into the write path lifecycle, snapshot process, and startup recovery, see [Data Flow](#2.2).

## Storage and Persistence

The system uses a tiered storage architecture centered around the `object_store` crate. Data is first written to a `WalObjectStore` for durability and then periodically snapshotted into Parquet files by the `Persister`.

| Component | Responsibility | Code Entity |
|-----------|----------------|-------------|
| **WAL** | Sequential write durability | `influxdb3_wal::object_store::WalObjectStore` |
| **Buffer** | In-memory queryable state | `influxdb3_write::write_buffer::queryable_buffer::QueryableBuffer` |
| **Persistence** | Background Parquet serialization | `influxdb3_write::persister::Persister` |
| **Catalog** | Metadata and schema management | `influxdb3_catalog::catalog::Catalog` |

Sources: [influxdb3_wal/src/object_store.rs:35-47](), [influxdb3_write/src/write_buffer/queryable_buffer.rs:41-54](), [influxdb3_write/src/persister.rs:80-100](), [influxdb3_catalog/src/catalog.rs:95-102]()

## Extension and Processing

InfluxDB 3 Core includes a `ProcessingEngineManagerImpl` that manages plugins written in Python. These plugins can be triggered by WAL events, schedules, or specific HTTP request paths.

```mermaid
graph LR
    subgraph "Triggers"
        W[WalEvent]
        S[ScheduleEvent]
        R[RequestEvent]
    end
    
    subgraph "Engine"
        PEM[ProcessingEngineManagerImpl]
        PChannels[PluginChannels]
    end
    
    subgraph "Python VM"
        Py[PyO3 Runtime]
        Plugin[User Plugin]
    end
    
    W --> PChannels
    S --> PChannels
    R --> PChannels
    PChannels --> PEM
    PEM --> Py
    Py --> Plugin
```

Sources: [influxdb3_processing_engine/src/lib.rs:109-124](), [influxdb3_processing_engine/src/lib.rs:127-134](), [influxdb3_processing_engine/src/lib.rs:140-180]()

---

