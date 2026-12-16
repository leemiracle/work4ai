<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/zvec · page 3 Database Layer (zvec_db) · fetched 2026-11-19 -->

# Database Layer (zvec_db)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/cmake/sdk-smoke/CMakeLists.txt](.github/cmake/sdk-smoke/CMakeLists.txt)
- [.github/cmake/sdk-smoke/smoke.c](.github/cmake/sdk-smoke/smoke.c)
- [src/db/CMakeLists.txt](src/db/CMakeLists.txt)
- [src/db/collection.cc](src/db/collection.cc)
- [src/db/index/CMakeLists.txt](src/db/index/CMakeLists.txt)
- [src/db/index/column/fts_column/tokenizer/token_filter.h](src/db/index/column/fts_column/tokenizer/token_filter.h)
- [src/db/index/common/delete_store.h](src/db/index/common/delete_store.h)
- [src/db/index/segment/segment.cc](src/db/index/segment/segment.cc)
- [src/db/index/segment/segment.h](src/db/index/segment/segment.h)
- [src/db/index/storage/memory_forward_store.cc](src/db/index/storage/memory_forward_store.cc)
- [src/db/index/storage/memory_forward_store.h](src/db/index/storage/memory_forward_store.h)
- [src/db/sqlengine/planner/doc_filter.cc](src/db/sqlengine/planner/doc_filter.cc)
- [tests/db/collection_test.cc](tests/db/collection_test.cc)
- [tests/db/concurrent_read_test.cc](tests/db/concurrent_read_test.cc)
- [tests/db/index/storage/mem_store_test.cc](tests/db/index/storage/mem_store_test.cc)
- [tests/db/sqlengine/mock_segment.h](tests/db/sqlengine/mock_segment.h)
- [thirdparty/CMakeLists.txt](thirdparty/CMakeLists.txt)

</details>



The `zvec_db` layer forms the core C++ database engine of the zvec project. It orchestrates collections, document ingestion, segment and column management, indexing, and query execution to provide durable, efficient, and high-performance vector and scalar data storage. This layer ensures durability through Write-Ahead Logging (WAL), coordinated metadata management, and persistent segment storage, and exposes a rich query interface powered by a SQL-like engine.

## Architecture Overview

### High-Level Components

- **Collections** represent logical containers of documents and manage segment lifecycles, schema, and concurrency.
- **Segments** are immutable data partitions plus a writable segment for ongoing ingestion, each encapsulating indexing and storage complexities.
- The **SQL Engine (SQLEngine)** parses, plans, and executes vector, inverted, forward, and hybrid queries across segments.
- **Storage and Persistence** include WAL files, RocksDB metadata, and various forward storage implementations for fast access and crash recovery.

### Conceptual to Code Entity Mapping

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    Collection["Collection"]
    Segment["Segment"]
    SQLEngine["SQL Engine"]
    WAL["Write-Ahead Log (WAL)"]
    VersionMgr["VersionManager (Metadata)"]
    Schema["Schema & IndexParams"]
    QueryPlanner["QueryPlanner and Analyzer"]
  end

  subgraph "CodeEntitySpace"
    CollectionImpl["CollectionImpl (src/db/collection.cc)"]
    SegmentImpl["SegmentImpl (src/db/index/segment/segment.cc)"]
    SQLEngineImpl["SQLEngineImpl (src/db/sqlengine/sqlengine.h)"]
    WalFile["WalFile (src/db/index/storage/wal/wal_file.h)"]
    VersionManagerImpl["VersionManager (src/db/index/common/version_manager.h)"]
    FieldSchemaImpl["FieldSchema (src/db/schema.h)"]
    QueryAnalyzer["QueryAnalyzer (src/db/sqlengine/analyzer/query_analyzer.cc)"]
  end

  Collection -->|"Manages lifecycle of"| Segment
  Collection -->|"Delegates queries to"| SQLEngine
  Segment -->|"Handles durability with"| WAL
  Segment -->|"Uses"| VersionMgr
  Collection -->|"Validated against"| Schema
  SQLEngine -->|"Uses"| QueryPlanner
  QueryPlanner -->|"Powered by"| QueryAnalyzer

  CollectionImpl -.-> Collection
  SegmentImpl -.-> Segment
  SQLEngineImpl -.-> SQLEngine
  WalFile -.-> WAL
  VersionManagerImpl -.-> VersionMgr
  FieldSchemaImpl -.-> Schema
```

**Sources:** [src/db/collection.cc:70-80](), [src/db/index/segment/segment.cc:80-130](), [src/db/sqlengine/sqlengine.h:30-40](), [src/db/sqlengine/planner/doc_filter.cc:22-34](), [src/db/index/common/version_manager.h:20-30](), [src/db/schema.h:30-40]().

---

## Key Components

### Collection Management (`CollectionImpl`)

`CollectionImpl` is the primary API surface for managing the lifecycle of a collection and its underlying segments.

- **Lifecycle:** Create, open, close, flush, destroy, and recover collections while managing concurrency via shared mutexes to synchronize schema and query operations [src/db/collection.cc:71-180]().
- **Data Mutations:** Insert, upsert, update, and delete documents by forwarding changes to writable segments and coordinating with WAL for durable logging [src/db/collection.cc:120-200]().
- **Schema and Index Control:** Supports DDL operations like add, drop, and alter columns, as well as creating and dropping indexes, with atomic version updates coordinated through a `VersionManager` [src/db/collection.cc:100-130]().
- **Query Interfaces:** Facilitates search queries, multi-queries, and group-by queries directing execution to the SQL engine or segments as appropriate.

**Sources:** [src/db/collection.cc:71-180](), [src/db/collection.cc:120-200](), [src/db/collection.cc:100-130]().

---

### Segment Architecture (`SegmentImpl`)

Segments partition data and indexing for scalable storage and querying.

- **Durability & WAL Integration:** Incoming document changes are appended to WAL files ensuring crash consistency, then applied to various indexes [src/db/index/segment/segment.cc:137-150]().
- **Indexing:** Manages vector indexes (`VectorColumnIndexer`), quantized vector indexes, inverted indexes, and full-text search (FTS) indexes, exposing accessors and index management APIs [src/db/index/segment/segment.cc:152-175]().
- **Forward Storage:** Stores raw document fields using multiple backends (memory, mmap, buffer pool) optimized for differing performance and memory scenarios [src/db/index/segment/segment.cc:55-60]().
- **Batch Access:** Implements Apache Arrow `RecordBatchReader` based scanning and batch fetching that enables efficient columnar data retrieval for queries [src/db/index/segment/segment.h:160-170]().

For details, see [Segment Architecture](#3.1).

**Sources:** [src/db/index/segment/segment.cc:137-150](), [src/db/index/segment/segment.cc:152-175](), [src/db/index/segment/segment.cc:55-60](), [src/db/index/segment/segment.h:160-170]().

---

### SQL Engine and Query Planning

The SQL engine acts as the coordinator across all segments for executing queries.

- **Parsing and Analysis:** `QueryAnalyzer` constructs query ASTs, validates filters, rewrites, and optimizes logical query plans against the collection schema [src/db/sqlengine/planner/doc_filter.cc:22-34]().
- **Plan Generation:** Converts ASTs into execution graphs via Apache Arrow Acero, enabling vector, inverted, and forward index scans [src/db/sqlengine/planner/doc_filter.cc:37-49]().
- **Execution:** Dispatches plans across segments, merges and ranks results for client consumption [src/db/sqlengine/planner/doc_filter.cc:73-86]().

For details, see [SQL Engine and Query Planning](#3.2).

**Sources:** [src/db/sqlengine/planner/doc_filter.cc:22-34](), [src/db/sqlengine/planner/doc_filter.cc:37-49](), [src/db/sqlengine/planner/doc_filter.cc:73-86]().

---

### Storage and Persistence

Data durability and metadata consistency are critical for reliable operation.

- **WAL Logging:** Encapsulates the durable log where all writes are appended prior to indexing, enabling replay on crash recovery.
- **Version Management:** The `VersionManager` tracks schema versions, segment changes, and atomic updates using RocksDB to maintain metadata durability [src/db/index/common/version_manager.h:20-45]().
- **Forward Stores:** Multiple implementations store raw document columns efficiently:
  - `MemForwardStore` for in-memory [src/db/index/storage/memory_forward_store.h:35-48](),
  - `MmapForwardStore` for memory-mapped file access,
  - `BufferPoolForwardStore` leveraging buffer pools for high-throughput I/O [src/db/index/segment/segment.cc:55-60]().

For details, see [Storage and Persistence](#3.3).

**Sources:** [src/db/index/common/version_manager.h:20-45](), [src/db/index/storage/memory_forward_store.h:35-48](), [src/db/index/segment/segment.cc:55-60]().

---

## Data Flow Lifecycle: Document Ingestion and Query Execution

### Document Ingestion Sequence

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Collection as "CollectionImpl"
    participant Segment as "SegmentImpl"
    participant WAL as "WalFile"
    participant ForwardStore as "ForwardStore"

    App->>Collection: "insert(docs)"
    Collection->>Collection: "write_impl(docs, INSERT)"
    Collection->>Segment: "Insert(doc)"
    Segment->>WAL: "Append WAL entry (durable log)"
    WAL->>WAL: "Flush to disk"
    Segment->>ForwardStore: "Store document fields"
    Segment-->>Collection: "Confirmation status"
    Collection-->>App: "WriteResults (success/failure)"
```
**Sources:** [src/db/collection.cc:197-197](), [src/db/collection.cc:119-120](), [src/db/index/segment/segment.cc:141-141](), [src/db/index/storage/memory_forward_store.cc:127-155]()

### Query Execution Flow

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant SQLEngine as "SQLEngineImpl"
    participant QueryPlanner as "QueryPlanner"
    participant Segment as "SegmentImpl"
    participant Index as "Vector/Inverted Indexers"

    Client->>SQLEngine: "Execute query"
    SQLEngine->>QueryPlanner: "Build Execution Plan"
    QueryPlanner->>Segment: "Dispatch plan (scan indexes)"
    Segment->>Index: "Vector/Inverted/FTS Scan"
    Index-->>Segment: "Partial results"
    Segment-->>SQLEngine: "Merged segment results"
    SQLEngine-->>Client: "Final sorted/ranked documents"
```
**Sources:** [src/db/sqlengine/planner/doc_filter.cc:22-34](), [src/db/sqlengine/planner/doc_filter.cc:37-49](), [src/db/sqlengine/planner/doc_filter.cc:73-86](), [tests/db/sqlengine/mock_segment.h:88-99]()

---

## Technical Summary

| Component | Description |
|---|---|
| Collection (C++) | Lifecycle manager for segments, schema, DDL/DML, concurrency control |
| Segment (C++) | Storage unit managing WAL replay, indexing, forward stores, batch scan |
| Vector Column Indexer | Manages vector and quantized vector indexes using Proxima and others |
| WAL Files | Write-Ahead Log for crash-safe persistent write buffering |
| Version Manager | RocksDB-backed metadata/version control for atomic consistency |
| Forward Store Types | In-memory, mmap, buffer-pool abstractions for raw document field storage |
| SQL Engine | Query parser, analyzer, planner, and executor based on Apache Arrow |
| Apache Arrow | Columnar data format and execution engine (Acero) for query processing |

**Sources:** [src/db/CMakeLists.txt:36-56]()

---

## Child Pages for Detailed Exploration

- [Segment Architecture](#3.1) — Explores `SegmentImpl` internals: WAL logging, IDMap and DeleteStore coordination, forward stores, column merging readers, crash recovery via WAL replay, and Arrow-based data fetch.
- [SQL Engine and Query Planning](#3.2) — Covers the `SQLEngine` interface, parsing and analysis pipeline (`QueryInfo`, `QueryNode` AST), query optimization, and Arrow Acero execution graph generation for vector, inverted, and forward scans.
- [Storage and Persistence](#3.3) — Focuses on RocksDB metadata and scalar storage, mmap and buffer pool forward stores, Arrow columnar batch layouts, manifest codecs, `VersionManager` atomic updates, WAL files, and on-disk block layout.
- [Full-Text Search Subsystem](#3.4) — Details the FTS column indexer, BM25 scorer, tokenizers, posting iterators, RocksDB reducers, and hybrid FTS plus vector query flows.
- [Column Indexers (Vector, Inverted, Scalar)](#3.5) — Discusses per-column indexers, including vector, inverted, and scalar index engines, dispatch mechanisms, and their integration with core indexing infrastructure.

**Sources:**  
- [src/db/collection.cc:71-200]()  
- [src/db/index/segment/segment.cc:80-180]()  
- [src/db/index/segment/segment_helper.cc:50-165]()  
- [src/db/index/segment/segment.h:44-170]()  
- [src/db/index/column/vector_column/vector_column_indexer.h:37-130]()  
- [src/db/index/storage/wal/wal_file.h:20-60]()  
- [src/db/index/common/version_manager.h:20-45]()
- [src/db/index/common/delete_store.h:28-153]()
- [src/db/index/storage/memory_forward_store.h:35-48]()
- [src/db/sqlengine/planner/doc_filter.cc:22-34]()
- [src/db/CMakeLists.txt:36-56]()

---

