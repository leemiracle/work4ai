<!-- source: DeepWiki mcp.deepwiki.com · repo chroma-core/chroma · page 13 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [chromadb/__init__.py](chromadb/__init__.py)
- [chromadb/test/api/test_schema.py](chromadb/test/api/test_schema.py)
- [chromadb/test/api/test_schema_e2e.py](chromadb/test/api/test_schema_e2e.py)
- [chromadb/test/property/test_fork.py](chromadb/test/property/test_fork.py)
- [clients/new-js/packages/chromadb/package.json](clients/new-js/packages/chromadb/package.json)
- [clients/new-js/packages/chromadb/src/api/sdk.gen.ts](clients/new-js/packages/chromadb/src/api/sdk.gen.ts)
- [clients/new-js/packages/chromadb/src/api/types.gen.ts](clients/new-js/packages/chromadb/src/api/types.gen.ts)
- [deployments/aws/chroma.cf.json](deployments/aws/chroma.cf.json)
- [deployments/azure/chroma.tfvars.tf](deployments/azure/chroma.tfvars.tf)
- [deployments/azure/main.tf](deployments/azure/main.tf)
- [deployments/gcp/chroma.tfvars](deployments/gcp/chroma.tfvars)
- [deployments/gcp/main.tf](deployments/gcp/main.tf)
- [idl/chromadb/proto/logservice.proto](idl/chromadb/proto/logservice.proto)
- [rust/api-types/Cargo.toml](rust/api-types/Cargo.toml)
- [rust/api-types/src/get.rs](rust/api-types/src/get.rs)
- [rust/api-types/src/lib.rs](rust/api-types/src/lib.rs)
- [rust/chroma/Cargo.toml](rust/chroma/Cargo.toml)
- [rust/error/Cargo.toml](rust/error/Cargo.toml)
- [rust/frontend/Cargo.toml](rust/frontend/Cargo.toml)
- [rust/frontend/src/lib.rs](rust/frontend/src/lib.rs)
- [rust/frontend/src/types/errors.rs](rust/frontend/src/types/errors.rs)
- [rust/index/src/hnsw.rs](rust/index/src/hnsw.rs)
- [rust/index/src/hnsw_provider.rs](rust/index/src/hnsw_provider.rs)
- [rust/index/src/spann/types.rs](rust/index/src/spann/types.rs)
- [rust/index/src/types.rs](rust/index/src/types.rs)
- [rust/log-service/proptest-regressions/lib.txt](rust/log-service/proptest-regressions/lib.txt)
- [rust/log-service/src/lib.rs](rust/log-service/src/lib.rs)
- [rust/log/src/grpc_log.rs](rust/log/src/grpc_log.rs)
- [rust/log/src/log.rs](rust/log/src/log.rs)
- [rust/segment/Cargo.toml](rust/segment/Cargo.toml)
- [rust/segment/src/distributed_hnsw.rs](rust/segment/src/distributed_hnsw.rs)
- [rust/segment/src/distributed_spann.rs](rust/segment/src/distributed_spann.rs)
- [rust/segment/src/lib.rs](rust/segment/src/lib.rs)
- [rust/segment/src/local_hnsw.rs](rust/segment/src/local_hnsw.rs)
- [rust/segment/src/local_segment_manager.rs](rust/segment/src/local_segment_manager.rs)
- [rust/types/Cargo.toml](rust/types/Cargo.toml)
- [rust/types/src/collection_schema.rs](rust/types/src/collection_schema.rs)
- [rust/types/src/lib.rs](rust/types/src/lib.rs)
- [rust/types/src/validators.rs](rust/types/src/validators.rs)
- [rust/wal3/src/bin/wal3-construct-garbage-from-manifest.rs](rust/wal3/src/bin/wal3-construct-garbage-from-manifest.rs)
- [rust/wal3/src/copy.rs](rust/wal3/src/copy.rs)
- [rust/wal3/src/gc.rs](rust/wal3/src/gc.rs)
- [rust/wal3/src/lib.rs](rust/wal3/src/lib.rs)
- [rust/wal3/src/manifest.rs](rust/wal3/src/manifest.rs)
- [rust/wal3/src/reader.rs](rust/wal3/src/reader.rs)
- [rust/wal3/src/writer.rs](rust/wal3/src/writer.rs)
- [rust/worker/Cargo.toml](rust/worker/Cargo.toml)
- [rust/worker/benches/spann.rs](rust/worker/benches/spann.rs)

</details>



This page provides a comprehensive glossary of codebase-specific terms, architectural concepts, and domain jargon used within the ChromaDB repository. It serves as a technical reference for onboarding engineers to understand how high-level concepts map to the Rust and Python implementation.

## Core Domain Entities

### Collection
The primary organizational unit in Chroma. A collection contains embeddings, metadata, and documents. In the code, it is represented by the `Collection` struct which includes a unique `id` (UUID), a `name`, and `metadata`.
*   **Implementation**: `Collection` struct in [rust/types/src/lib.rs:1-50]().
*   **Python API**: [chromadb/api/models/Collection.py:1-100]().
*   **Schema**: Collections can now be configured with a strict `Schema` defining index types for specific keys. [rust/types/src/collection_schema.rs:131-157]().

### Segment
A fundamental unit of storage and indexing. Chroma partitions collection data into different types of segments to optimize for specific access patterns.
*   **Vector Segment**: Stores and indexes dense embeddings (e.g., using HNSW).
*   **Metadata Segment**: Stores key-value metadata associated with records.
*   **Record Segment**: Stores the raw documents and original IDs.
*   **Code Pointer**: `Segment` struct in [rust/types/src/lib.rs:83]().

### Tenant & Database
Chroma supports multi-tenancy. A **Tenant** is the top-level container, which contains multiple **Databases**. Each database then contains multiple **Collections**.
*   **Code Pointer**: `Tenant` and `Database` types in [rust/types/src/lib.rs:83]().

---

## System Components

### SysDB (System Database)
The catalog service responsible for storing the ground truth of the system's state, including the existence of tenants, databases, collections, and the mapping of collections to segments.
*   **Implementations**:
    *   `SqliteSysDb`: Used for local/single-node deployments [rust/sysdb/src/sqlite.rs:1-100]().
    *   `GrpcSysDb`: A client that communicates with a remote SysDB service [rust/sysdb/src/sysdb.rs:104-108]().
    *   `RustSysDb`: A native Rust implementation using Google Spanner as a backend for multi-region deployments. [rust/log-service/src/lib.rs:15-16](), [rust/log-service/src/lib.rs:48-51]().

### Log Service (WAL3)
The Write-Ahead Log (WAL) service. All writes (inserts, updates, deletes) are first appended to the Log Service before being "compacted" into permanent storage.
*   **WAL3**: The third generation of Chroma's log implementation, utilizing S3/Object Storage for persistence and Parquet for log fragments.
*   **Code Pointer**: `LogWriter` and `LogReader` in [rust/wal3/src/writer.rs:71-85]() and [rust/wal3/src/reader.rs:1-50]().

### Compactor
A background service that pulls records from the **Log Service**, applies them to the existing **Segments**, and produces new versions of the segments.
*   **Logic**: Orchestrated by the `CompactionManager` [rust/worker/src/compactor/compaction_manager.rs:115-130]().
*   **Data Flow**: Pulls logs -> Materializes records -> Rebuilds Indexes -> Flushes to Blockstore.

### Blockstore
A storage abstraction that manages data in immutable "blocks" (typically Arrow-formatted). It is used by segments to store large-scale vector and metadata indices.
*   **Code Pointer**: `BlockfileProvider` in [rust/blockstore/src/arrow/provider.rs:1-50]().

---

## Technical Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **HNSW** | Hierarchical Navigable Small World. The primary algorithm for approximate nearest neighbor search. | [rust/index/src/hnsw.rs:1-100]() |
| **SPANN** | A hybrid vector index designed for billion-scale datasets, combining IVF and HNSW. It manages "Posting Lists" (PL) for clusters. | [rust/index/src/spann/types.rs:49-79]() |
| **OCC** | Optimistic Concurrency Control. Used via `OccReadToken` to ensure consistency during distributed reads. | [rust/api-types/src/lib.rs:1-11]() |
| **CMEK** | Customer Managed Encryption Key. Used for encrypting data at rest in the storage layer. | [rust/types/src/api_types.rs:17-17]() |
| **FTS** | Full Text Search. Usually refers to the Tantivy-based or bitmap-based text indexing. | [rust/types/src/collection_schema.rs:145-145]() |
| **MDAC** | Multi-Dimensional Admission Control. A system for circuit-breaking and rate-limiting based on resource usage. | [rust/worker/Cargo.toml:48-48]() |

---

## Data Flow Diagrams

### Write Path: From Client to Log
This diagram bridges the Natural Language concept of "Upserting data" to the specific Code Entities involved in the write path.

```mermaid
graph TD
    subgraph "Python Client Space"
        A["Collection.upsert()"] -- "HTTP/gRPC" --> B["FastAPI / Rust Frontend"]
    end

    subgraph "Frontend Server Space"
        B -- "validate_name()" --> C["ServiceBasedFrontend"]
        C -- "push_logs()" --> D["Log (Client Wrapper)"]
    end

    subgraph "Log Service Space (WAL3)"
        D -- "gRPC: PushLogs" --> E["LogServiceServer"]
        E -- "append()" --> F["LogWriter"]
        F -- "upload_fragment()" --> G["S3/Object Storage (Parquet)"]
    end
```
**Sources**: [rust/frontend/src/lib.rs:1-50](), [rust/log-service/src/lib.rs:26-37](), [rust/wal3/src/writer.rs:71-85]().

### Compaction Workflow: Log to Blockstore
This diagram shows how the `Compactor` transforms transient log entries into permanent, indexed storage.

```mermaid
graph LR
    subgraph "Compaction Orchestration"
        H["CompactionManager"] -- "spawn" --> I["CompactionTask"]
        I -- "execute" --> J["ApplyLogsOrchestrator"]
    end

    subgraph "Data Transformation"
        J -- "PullLogs" --> K["LogReader (WAL3)"]
        K -- "records" --> L["RecordSegmentWriter"]
        L -- "build index" --> M["HnswIndexProvider"]
        M -- "flush blocks" --> N["BlockfileProvider"]
    end

    subgraph "Persistence"
        N -- "write" --> O["Storage (S3/Local)"]
    end
```
**Sources**: [rust/worker/src/compactor/compaction_manager.rs:115-120](), [rust/blockstore/src/arrow/provider.rs:1-20](), [rust/wal3/src/reader.rs:1-50](), [rust/index/src/hnsw_provider.rs:52-56]().

---

## Detailed Implementation Concepts

### Attached Functions
Functions that are triggered automatically during the compaction process. They can be used for generating statistics, revision history, or custom processing.
*   **Built-in types**: `statistics`, `revision_history`, `count_to_file_async`.
*   **Code Pointer**: `AttachedFunction` enum in [rust/types/src/api_types.rs:10-16]().

### Memberlist
A service discovery mechanism used in distributed deployments to keep track of healthy nodes in the cluster.
*   **Code Pointer**: `Memberlist` trait in [rust/memberlist/src/memberlist_provider.rs:1-50]().
*   **Client Manager**: Handles node assignment and tiering (e.g., `Tier::Log`). [rust/log/src/grpc_log.rs:10-16]().

### Metadata Expression System
Chroma uses a specific internal representation for filters (`where` and `where_document` clauses).
*   **Code Pointer**: `Where` and `WhereDocument` enums in [rust/types/src/api_types.py:30-33]() (Python) and [rust/types/src/metadata.rs:15-16]() (Rust).

### Sparse Vector Support
Chroma supports sparse embeddings (e.g., BM25, SPLADE) which are indexed using a specialized `SparseVectorIndex`.
*   **Implementation**: `SparseVector` type in [rust/api-types/src/lib.rs:11]().
*   **Indexing**: `SparseVectorIndexConfig` in [rust/types/src/collection_schema.py:43-43]().

**Sources**:
*   [rust/types/src/lib.rs]()
*   [rust/sysdb/src/sysdb.rs]()
*   [rust/wal3/src/lib.rs]()
*   [rust/wal3/src/writer.rs]()
*   [rust/log-service/src/lib.rs]()
*   [rust/worker/src/compactor/compaction_manager.rs]()
*   [rust/frontend/src/lib.rs]()
*   [rust/blockstore/src/arrow/provider.rs]()
*   [rust/index/src/hnsw_provider.rs]()
*   [rust/types/src/collection_schema.rs]()
*   [rust/log/src/grpc_log.rs]()