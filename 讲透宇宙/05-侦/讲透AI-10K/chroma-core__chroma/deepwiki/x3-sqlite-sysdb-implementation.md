<!-- source: DeepWiki mcp.deepwiki.com · repo chroma-core/chroma · extra page SQLite SysDB Implementation · fetched 2026-11-19 -->

# SQLite SysDB Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/rust_single_node_integration_test_config.yaml](bin/rust_single_node_integration_test_config.yaml)
- [chromadb/api/rust.py](chromadb/api/rust.py)
- [chromadb/db/mixins/embeddings_queue.py](chromadb/db/mixins/embeddings_queue.py)
- [chromadb/ingest/__init__.py](chromadb/ingest/__init__.py)
- [chromadb/logservice/logservice.py](chromadb/logservice/logservice.py)
- [chromadb/segment/__init__.py](chromadb/segment/__init__.py)
- [chromadb/segment/impl/manager/distributed.py](chromadb/segment/impl/manager/distributed.py)
- [chromadb/segment/impl/manager/local.py](chromadb/segment/impl/manager/local.py)
- [chromadb/segment/impl/metadata/sqlite.py](chromadb/segment/impl/metadata/sqlite.py)
- [chromadb/segment/impl/vector/batch.py](chromadb/segment/impl/vector/batch.py)
- [chromadb/segment/impl/vector/brute_force_index.py](chromadb/segment/impl/vector/brute_force_index.py)
- [chromadb/segment/impl/vector/local_hnsw.py](chromadb/segment/impl/vector/local_hnsw.py)
- [chromadb/segment/impl/vector/local_persistent_hnsw.py](chromadb/segment/impl/vector/local_persistent_hnsw.py)
- [chromadb/test/property/test_filtering.py](chromadb/test/property/test_filtering.py)
- [go/pkg/sysdb/grpc/proto_model_convert.go](go/pkg/sysdb/grpc/proto_model_convert.go)
- [idl/chromadb/proto/chroma.proto](idl/chromadb/proto/chroma.proto)
- [rust/frontend/sample_configs/single_node_full.yaml](rust/frontend/sample_configs/single_node_full.yaml)
- [rust/frontend/src/executor/local.rs](rust/frontend/src/executor/local.rs)
- [rust/frontend/src/impls/in_memory_frontend.rs](rust/frontend/src/impls/in_memory_frontend.rs)
- [rust/frontend/src/impls/service_based_frontend.rs](rust/frontend/src/impls/service_based_frontend.rs)
- [rust/frontend/src/server.rs](rust/frontend/src/server.rs)
- [rust/frontend/tests/proptest_helpers/arbitrary.rs](rust/frontend/tests/proptest_helpers/arbitrary.rs)
- [rust/log/src/local_compaction_manager.rs](rust/log/src/local_compaction_manager.rs)
- [rust/log/src/sqlite_log.rs](rust/log/src/sqlite_log.rs)
- [rust/python_bindings/src/bindings.rs](rust/python_bindings/src/bindings.rs)
- [rust/sqlite/Cargo.toml](rust/sqlite/Cargo.toml)
- [rust/sqlite/src/config.rs](rust/sqlite/src/config.rs)
- [rust/sqlite/src/db.rs](rust/sqlite/src/db.rs)
- [rust/sysdb/src/sqlite.rs](rust/sysdb/src/sqlite.rs)
- [rust/types/src/api_types.rs](rust/types/src/api_types.rs)
- [rust/types/src/collection.rs](rust/types/src/collection.rs)

</details>



This document describes the SQLite-based implementation of ChromaDB's System Database (SysDB), which stores metadata about tenants, databases, collections, and segments. The SQLite implementation is designed for embedded, local, and single-node deployments where a lightweight, file-based or in-memory database is appropriate.

**Scope:** This page covers the `SqliteSysDb` implementation class, its configuration, data model, and operations. For information about the overall SysDB abstraction and role in the system, see [5.1](). For the distributed PostgreSQL-based implementation, see [5.1.2]().

---

## Architecture Overview

### SysDb Abstraction Layer

ChromaDB uses a `SysDB` abstraction to provide a unified interface for different metadata storage backends. In Python, this is defined as an abstract base class `SysDB` [chromadb/db/system.py:13-13](), while in Rust it is typically handled via a `SysDb` enum or trait implementations. The SQLite implementation is primarily provided by `SqlSysDB` in Python [chromadb/db/mixins/sysdb.py:53-53]() and `SqliteSysDb` in Rust [rust/sysdb/src/sqlite.rs:43-54]().

**SysDb Entity Mapping**

```mermaid
graph TB
    subgraph "Natural Language Space"
        Tenant["Tenant"]
        Database["Database"]
        Collection["Collection"]
        Segment["Segment"]
    end

    subgraph "Code Entity Space (Python)"
        PyTenant["chromadb.types.Tenant"]
        PyDatabase["chromadb.types.Database"]
        PyCollection["chromadb.types.Collection"]
        PySegment["chromadb.types.Segment"]
        SqlSysDB["chromadb.db.mixins.sysdb.SqlSysDB"]
    end

    subgraph "Code Entity Space (Rust)"
        RSSysDB["chroma_sysdb::sqlite::SqliteSysDb"]
        RSLog["chroma_log::sqlite_log::SqliteLog"]
        RSMetadata["chromadb.segment.impl.metadata.sqlite.SqliteMetadataSegment"]
    end

    Tenant --- PyTenant
    Database --- PyDatabase
    Collection --- PyCollection
    Segment --- PySegment

    PyCollection --- RSSysDB
    PySegment --- RSMetadata
    SqlSysDB --- RSSysDB
    SqlSysDB --- RSLog
```
Sources: [chromadb/types.py:70-74](), [chromadb/db/mixins/sysdb.py:53-53](), [rust/sysdb/src/sqlite.rs:43-54](), [rust/log/src/sqlite_log.rs:152-158](), [chromadb/segment/impl/metadata/sqlite.py:43-52]()

### SqliteSysDb Structure

The SQLite SysDB implementation leverages a shared connection pool managed by `SqliteDb` [rust/sqlite/src/db.rs:19-22](). This component handles migrations and provides the underlying `SqlitePool` for executing queries.

**SQLite Data Flow**

```mermaid
graph LR
    subgraph "Request Handling"
        API["FastAPI / Rust Frontend"]
        Exec["LocalExecutor"]
    end

    subgraph "SysDB Implementation"
        SqlSysDB["SqliteSysDb (Rust)"]
        SqliteLog["SqliteLog (Rust)"]
        MetaReader["SqliteMetadataSegment (Python)"]
    end

    subgraph "Storage"
        DB["SqliteDb [rust/sqlite/src/db.rs]"]
        File[".sqlite file / :memory:"]
    end

    API --> Exec
    Exec --> SqlSysDB
    Exec --> SqliteLog
    Exec --> MetaReader
    SqlSysDB --> DB
    SqliteLog --> DB
    MetaReader --> DB
    DB --> File
```
Sources: [rust/sqlite/src/db.rs:19-34](), [rust/frontend/src/executor/local.rs:35-46](), [rust/sysdb/src/sqlite.rs:43-54](), [rust/log/src/sqlite_log.rs:152-169](), [chromadb/segment/impl/metadata/sqlite.py:43-52]()

---

## Configuration

### Configuration Types

The SQLite SysDB is configured through the `SqliteDBConfig` [rust/sqlite/src/config.rs:1-10](). Key parameters include:
- `url`: The connection string. If `None`, it defaults to an in-memory database.
- `migration_mode`: Determines if migrations should be applied automatically (`Apply`) or just verified (`Validate`).
- `hash_type`: The algorithm used to verify migration integrity (MD5 or SHA256).

Sources: [rust/sqlite/src/db.rs:1-6](), [rust/sqlite/src/config.rs:1-10]()

### Initialization and Migrations

Upon startup, the `SqliteDb` component runs migrations defined in `MIGRATION_DIRS` [rust/sqlite/src/db.rs:63-63](). It maintains a `migrations` table to track applied versions and hashes [rust/sqlite/src/db.rs:173-182]().

**Migration Flow:**
1. `initialize_migrations_table()`: Creates the tracking table if it doesn't exist [rust/sqlite/src/db.rs:172-183]().
2. `apply_all_migration()`: Reads migration files from disk, compares them with the database state, and applies unapplied scripts in a transaction [rust/sqlite/src/db.rs:61-76]().

Sources: [rust/sqlite/src/db.rs:61-76](), [rust/sqlite/src/db.rs:172-183]()

---

## Data Model

### Database Schema

The SQLite implementation stores system metadata across several core tables. Unlike the distributed version which uses PostgreSQL, the SQLite version is often used in "Persistent" or "Ephemeral" modes where all metadata and logs reside in a single file.

| Table | Purpose | Code Reference |
|-------|---------|----------------|
| `tenants` | Root organizational unit | [rust/sysdb/src/sqlite.rs:210-210]() |
| `databases` | Logical grouping of collections | [rust/sysdb/src/sqlite.rs:74-75]() |
| `collections` | Vector and metadata storage units | [rust/sysdb/src/sqlite.rs:260-260]() |
| `segments` | Physical storage definitions (HNSW, Metadata, etc.) | [rust/sysdb/src/sqlite.rs:400-400]() |
| `max_seq_id` | Tracks the last applied log record per segment | [chromadb/segment/impl/vector/local_persistent_hnsw.py:155-170]() |

Sources: [rust/sysdb/src/sqlite.rs:74-75](), [rust/sysdb/src/sqlite.rs:210-210](), [rust/sysdb/src/sqlite.rs:260-260](), [rust/sysdb/src/sqlite.rs:400-400](), [chromadb/segment/impl/vector/local_persistent_hnsw.py:155-170]()

---

## Core Operations

### Tenant and Database Management

`SqliteSysDb` implements the standard management interface.
- **Create Database**: Inserts into the `databases` table, linking it to a `tenant_id` [rust/sysdb/src/sqlite.rs:73-87]().
- **Delete Database**: Performs a manual cascade delete (since foreign keys are often disabled by default in SQLite configurations) to remove collections and associated metadata [rust/sysdb/src/sqlite.rs:117-170]().

Sources: [rust/sysdb/src/sqlite.rs:73-87](), [rust/sysdb/src/sqlite.rs:117-170]()

### Collection and Segment Operations

Collections are the primary unit of search. In SQLite mode, the `Collection` object includes a `configuration_json` field for storing HNSW and other index parameters [rust/types/src/collection.rs:108-108]().

Segments represent the physical manifestation of a collection. A typical collection has:
- A **Vector Segment** (e.g., `PersistentLocalHnswSegment`) [chromadb/segment/impl/vector/local_persistent_hnsw.py:116-116]().
- A **Metadata Segment** (e.g., `SqliteMetadataSegment`) [chromadb/segment/impl/metadata/sqlite.py:43-52]().

Sources: [rust/types/src/collection.rs:108-108](), [chromadb/segment/impl/vector/local_persistent_hnsw.py:116-116](), [chromadb/segment/impl/metadata/sqlite.py:43-52]()

### Log and Backfill Coordination

In local/single-node mode, the `LocalExecutor` manages the synchronization between the write-ahead log (stored in SQLite) and the localized segments.

**Backfill Process:**
When a query (Count, Get, or KNN) is executed, the system first ensures the segments are up-to-date by calling `try_backfill_collection` [rust/frontend/src/impls/service_based_frontend.rs:290-300]().
1. The `LocalCompactionManager` pulls logs from the `SqliteLog` [rust/log/src/local_compaction_manager.rs:183-185]().
2. It compares the log's `seq_id` with the segment's `max_seq_id` [rust/log/src/local_compaction_manager.rs:156-179]().
3. It applies missing `LogRecord` entries to the segments [rust/log/src/local_compaction_manager.rs:81-102]().

Sources: [rust/frontend/src/impls/service_based_frontend.rs:290-300](), [rust/log/src/local_compaction_manager.rs:127-155]()

---

## Implementation Details: Rust vs Python

ChromaDB uses a hybrid approach for SQLite SysDB:
- **Python (`SqliteMetadataSegment`)**: Primarily handles metadata filtering and retrieval for segments using `pypika` query building [chromadb/segment/impl/metadata/sqlite.py:151-159]().
- **Rust (`SqliteSysDb` / `SqliteLog`)**: Handles core SysDB operations (tenants, databases, collections, segments) and log management, including pushing and pulling log records [rust/sysdb/src/sqlite.rs:73-87](), [rust/log/src/sqlite_log.rs:198-203]().

### Log Storage in SQLite

The `SqliteLog` component manages the `embeddings_queue` table (or similar topic-based tables). It supports:
- `push_logs`: Appending new operation records [rust/log/src/sqlite_log.rs:47-66]().
- `read`: Pulling logs for a specific collection from a given offset [rust/log/src/sqlite_log.rs:198-203]().

Sources: [rust/log/src/sqlite_log.rs:152-187](), [rust/log/src/sqlite_log.rs:47-66](), [rust/log/src/sqlite_log.rs:198-203]()

---

## Transaction Management

The SQLite implementation uses standard SQL transactions to ensure atomicity. In Python, this is managed via the `tx()` context manager [chromadb/db/impl/sqlite.py:101-101](). In Rust, `SqliteDb` provides methods to execute migrations and queries within the connection pool [rust/sqlite/src/db.rs:101-125]().

**Reset Logic:**
The `reset()` function in `SqliteDb` drops all tables and re-initializes migrations, effectively wiping the system state [rust/sqlite/src/db.rs:40-57]().

Sources: [rust/sqlite/src/db.rs:40-57](), [chromadb/db/impl/sqlite.py:101-101]()

---

