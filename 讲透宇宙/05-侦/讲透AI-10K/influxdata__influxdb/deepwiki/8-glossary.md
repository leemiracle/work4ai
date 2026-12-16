<!-- source: DeepWiki mcp.deepwiki.com · repo influxdata/influxdb · page 8 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.gitignore](.gitignore)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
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



This glossary defines codebase-specific terms, jargon, and domain concepts used within the InfluxDB 3 Core repository. It serves as a technical reference for onboarding engineers to understand the implementation details and data structures associated with these terms.

## Core Concepts

### Catalog
The **Catalog** is the central metadata repository that manages the hierarchy of databases (namespaces), tables, and columns. It is primarily implemented as an in-memory structure that can be serialized and recovered. It tracks schema evolution and provides unique identifiers (`DbId`, `TableId`) for resources.

*   **Implementation**: The `Catalog` struct uses `Repository` objects to store metadata with bi-directional mapping between names and IDs using `BiHashMap`.
*   **Key Entities**: `DatabaseSchema`, `TableDefinition`, `ColumnType`.
*   **Soft vs Hard Delete**: Supports marking resources for deletion (`Soft`) before they are permanently purged (`Hard`) after a retention period.

**Code Pointers:**
*   `influxdb3_catalog/src/catalog.rs:94-102` (Repository definition)
*   `influxdb3_catalog/src/catalog.rs:43-52` (DeletionStatus)
*   `influxdb3_catalog/src/catalog.rs:32-41` (Reserved names and internal DB)

### Catalog Sequence Number
A monotonically increasing `u64` that tracks the version or "tick" of the catalog state. Every modification to the catalog (adding a table, updating a schema) increments this number. It is used to ensure consistency during WAL replay and persistence.

**Code Pointers:**
*   `influxdb3_catalog/src/catalog.rs:55-72` (`CatalogSequenceNumber` struct)
*   `influxdb3_catalog/src/catalog.rs:80-87` (`CatalogWritePermit` mutex)

### Gen1 Duration
A partitioning concept used during the snapshot process. Data is partitioned by time intervals (e.g., Year/Month) to organize Parquet files in object storage efficiently.

**Code Pointers:**
*   `influxdb3/src/commands/serve.rs:39-39` (Import of Gen1Duration)
*   `influxdb3_write/src/write_buffer/mod.rs:20-20` (Year/Month partitioning utility)

### Line Protocol (LP)
The standard text-based format for InfluxDB writes. The `WriteBuffer` validates incoming LP against the `Catalog` schema before buffering it.

**Code Pointers:**
*   `influxdb3_write/src/write_buffer/mod.rs:151-155` (`WriteRequest` struct)
*   `influxdb3_write/src/lib.rs:70-78` (`write_lp` trait method)

### Parquet Persistence
The process of serializing in-memory buffered data into Apache Parquet files and uploading them to an `ObjectStore`. This occurs during a **Snapshot**.

**Code Pointers:**
*   `influxdb3_write/src/lib.rs:1-5` (Persistence overview)
*   `influxdb3_write/src/write_buffer/queryable_buffer.rs:163-173` (Triggering persistence)

### WAL (Write-Ahead Log)
A durable record of all incoming write operations. Before data is acknowledged to the client, it is appended to the WAL to ensure it can be recovered if the process crashes before the data is snapshotted to Parquet.

*   **WAL Object Store**: The WAL is typically stored as a sequence of files in an object store or local disk.
*   **Replay**: On startup, the system reads the WAL to rebuild the in-memory `WriteBuffer`.

**Code Pointers:**
*   `influxdb3_wal/src/lib.rs` (Crate root)
*   `influxdb3_write/src/write_buffer/mod.rs:44-47` (WAL integration in WriteBuffer)

---

## System Components

### WriteBuffer
The `WriteBuffer` (specifically `WriteBufferImpl`) is the primary ingestion component. It coordinates between the `WriteValidator`, the `Wal`, and the `QueryableBuffer`.

**Data Flow in WriteBuffer:**
1.  **Validate**: Check LP against `Catalog`.
2.  **Log**: Write to `Wal`.
3.  **Buffer**: Insert into `QueryableBuffer` for immediate querying.
4.  **Snapshot**: Periodically flush to Parquet.

**Code Pointers:**
*   `influxdb3_write/src/write_buffer/mod.rs:158-174` (`WriteBufferImpl` struct)
*   `influxdb3_write/src/write_buffer/mod.rs:199-217` (`WriteBufferImpl::new`)

### QueryableBuffer
An in-memory, queryable storage for data that has been written but not yet persisted to Parquet. It implements the `ChunkContainer` trait, allowing the query engine to treat in-memory data as `QueryChunk`s.

**Code Pointers:**
*   `influxdb3_write/src/write_buffer/queryable_buffer.rs:41-54` (`QueryableBuffer` struct)
*   `influxdb3_write/src/write_buffer/queryable_buffer.rs:99-116` (`get_table_chunks` implementation)

### Persister
The component responsible for taking a `Snapshot` of the in-memory buffer and writing it to Parquet files in the configured `ObjectStore`.

**Code Pointers:**
*   `influxdb3_write/src/persister.rs` (Implementation)
*   `influxdb3_write/src/write_buffer/mod.rs:18-18` (Import in WriteBuffer)

---

## Diagrams

### Mapping Natural Language to Code Entities (Write Path)

The following diagram bridges the domain concepts of "Writing Data" to the specific Rust structs and traits that handle them.

**Write Path Entity Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        LP["Line Protocol"]
        Validation["Schema Validation"]
        Durability["Durability (WAL)"]
        Memory["In-Memory Buffering"]
    end

    subgraph "Code Entity Space"
        WR["WriteRequest (influxdb3_write/src/write_buffer/mod.rs)"]
        WV["WriteValidator (influxdb3_write/src/write_buffer/validator.rs)"]
        WAL["Wal trait (influxdb3_wal/src/lib.rs)"]
        QB["QueryableBuffer (influxdb3_write/src/write_buffer/queryable_buffer.rs)"]
        CAT["Catalog (influxdb3_catalog/src/catalog.rs)"]
    end

    LP -.-> WR
    Validation -.-> WV
    WV --> CAT
    Durability -.-> WAL
    Memory -.-> QB
```
**Sources:** `[influxdb3_write/src/write_buffer/mod.rs:151-155]()`, `[influxdb3_write/src/write_buffer/validator.rs:1-20]()`, `[influxdb3_catalog/src/catalog.rs:1-10]()`.

### System Hierarchy and Data Lifecycle

This diagram shows how data moves from a raw HTTP request through the internal system entities.

**Data Lifecycle Diagram**
```mermaid
sequenceDiagram
    participant H as HttpApi (influxdb3_server/src/http.rs)
    participant WB as WriteBufferImpl (influxdb3_write/src/write_buffer/mod.rs)
    participant WAL as WalObjectStore (influxdb3_wal/src/object_store.rs)
    participant QB as QueryableBuffer (influxdb3_write/src/write_buffer/queryable_buffer.rs)
    participant P as Persister (influxdb3_write/src/persister.rs)
    participant OS as ObjectStore (object_store crate)

    H->>WB: write_lp()
    WB->>WAL: write_op()
    WB->>QB: buffer_write_ops()
    Note over QB: Data is now Queryable
    QB->>P: snapshot()
    P->>OS: put(parquet_file)
```
**Sources:** `[influxdb3_server/src/http.rs:45-50]()`, `[influxdb3_write/src/write_buffer/mod.rs:158-174]()`, `[influxdb3_write/src/write_buffer/queryable_buffer.rs:153-159]()`, `[influxdb3_write/src/persister.rs:1-10]()`.

---

## Abbreviations & Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **LP** | Line Protocol (InfluxDB Ingest Format) | `[core/influxdb_line_protocol/src/lib.rs]()` |
| **WAL** | Write-Ahead Log | `[influxdb3_wal/src/lib.rs]()` |
| **OSS** | Open Source Software (specifically InfluxDB 3 Core) | `[influxdb3_server/src/lib.rs:55-55]()` |
| **RP** | Retention Policy (mapped to Database/Namespace) | `[influxdb3_catalog/src/catalog.rs:33-33]()` |
| **UDTF** | User Defined Table Function (used in query engine) | `[core/iox_query_udf/src/lib.rs]()` |
| **PBS** | Python Build Standalone (used for plugin environment) | `[.circleci/config.yml:147-152]()` |
| **G1D** | Gen1 Duration (Partitioning strategy) | `[influxdb3_wal/src/lib.rs:39-39]()` |

**Sources:** `[influxdb3_catalog/src/catalog.rs:1-100]()`, `[influxdb3_write/src/lib.rs:1-100]()`, `[influxdb3_server/src/lib.rs:1-60]()`, `[.circleci/config.yml:140-160]()`.