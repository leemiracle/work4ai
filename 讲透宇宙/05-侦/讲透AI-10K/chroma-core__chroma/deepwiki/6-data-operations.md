<!-- source: DeepWiki mcp.deepwiki.com · repo chroma-core/chroma · page 6 Data Operations · fetched 2026-11-19 -->

# Data Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chromadb/api/rust.py](chromadb/api/rust.py)
- [go/pkg/sysdb/grpc/proto_model_convert.go](go/pkg/sysdb/grpc/proto_model_convert.go)
- [idl/chromadb/proto/chroma.proto](idl/chromadb/proto/chroma.proto)
- [rust/frontend/src/executor/local.rs](rust/frontend/src/executor/local.rs)
- [rust/frontend/src/impls/in_memory_frontend.rs](rust/frontend/src/impls/in_memory_frontend.rs)
- [rust/frontend/src/impls/service_based_frontend.rs](rust/frontend/src/impls/service_based_frontend.rs)
- [rust/frontend/src/server.rs](rust/frontend/src/server.rs)
- [rust/frontend/tests/proptest_helpers/arbitrary.rs](rust/frontend/tests/proptest_helpers/arbitrary.rs)
- [rust/python_bindings/src/bindings.rs](rust/python_bindings/src/bindings.rs)
- [rust/sysdb/src/sqlite.rs](rust/sysdb/src/sqlite.rs)
- [rust/types/src/api_types.rs](rust/types/src/api_types.rs)
- [rust/types/src/collection.rs](rust/types/src/collection.rs)
- [rust/worker/src/execution/functions/statistics.rs](rust/worker/src/execution/functions/statistics.rs)
- [rust/worker/src/execution/operators/knn_hnsw.rs](rust/worker/src/execution/operators/knn_hnsw.rs)
- [rust/worker/src/execution/operators/knn_merge.rs](rust/worker/src/execution/operators/knn_merge.rs)
- [rust/worker/src/execution/operators/mod.rs](rust/worker/src/execution/operators/mod.rs)
- [rust/worker/src/execution/orchestration/attached_function_orchestrator.rs](rust/worker/src/execution/orchestration/attached_function_orchestrator.rs)
- [rust/worker/src/execution/orchestration/compact.rs](rust/worker/src/execution/orchestration/compact.rs)
- [rust/worker/src/execution/orchestration/log_fetch_orchestrator.rs](rust/worker/src/execution/orchestration/log_fetch_orchestrator.rs)
- [rust/worker/src/execution/orchestration/mod.rs](rust/worker/src/execution/orchestration/mod.rs)

</details>



This page provides an overview of data operations in ChromaDB, covering the complete lifecycle of data from ingestion through querying to compaction. Data operations encompass write operations (add, update, upsert, delete), read operations (get, query, search, count), and background maintenance operations (compaction, garbage collection).

For information about the underlying storage layer, see [Storage Layer](#7). For details about specific services (Log Service, Query Service, Compaction Service), see [Core Services](#5).

---

## Data Flow Architecture

ChromaDB follows a **log-structured merge tree (LSM)** pattern where writes are immediately appended to a write-ahead log (WAL), reads merge compacted data from storage with recent uncompacted log entries, and background compaction consolidates log entries into optimized segment files.

### Natural Language to Code Entity Mapping

This diagram maps the high-level data operations to the specific code entities that implement them.

```mermaid
graph TB
    subgraph "Natural Language Space"
        Ingest["Data Ingestion"]
        Retrieval["Vector Search"]
        Maintenance["Compaction"]
        Management["Tenant/Database Management"]
    end

    subgraph "Code Entity Space"
        Ingest --> AddMethod["Frontend::add()<br/>rust/frontend/src/impls/service_based_frontend.rs"]
        Ingest --> PushLogs["Log::push_logs()<br/>chroma_log::Log"]
        
        Retrieval --> QueryMethod["Frontend::query()<br/>rust/frontend/src/impls/service_based_frontend.rs"]
        Retrieval --> Worker["WorkerServer<br/>rust/worker/src/server.rs"]
        Retrieval --> KnnOrch["KnnOrchestrator<br/>rust/worker/src/execution/orchestration/knn.rs"]
        
        Maintenance --> CompactionMgr["CompactionManager<br/>rust/worker/src/compactor/compaction_manager.rs"]
        Maintenance --> CompactOrch["CompactionOrchestrator<br/>rust/worker/src/execution/orchestration/compact.rs"]

        Management --> CreateTenant["Frontend::create_tenant()<br/>rust/frontend/src/impls/service_based_frontend.rs"]
        Management --> CreateDatabase["Frontend::create_database()<br/>rust/frontend/src/impls/service_based_frontend.rs"]
        Management --> SysDb["SysDb<br/>chroma_sysdb::SysDb"]
    end
```
Sources: [rust/frontend/src/impls/service_based_frontend.rs:39-57](), [rust/frontend/src/impls/service_based_frontend.rs:136-137](), [rust/worker/src/server.rs:61-85](), [rust/worker/src/execution/orchestration/compact.rs:380-400](), [rust/worker/src/compactor/compaction_manager.rs:115-122](), [rust/sysdb/src/sqlite.rs:68-90](), [rust/sysdb/src/sqlite.rs:73-74]()

### Overall Data Flow Diagram

```mermaid
graph TB
    subgraph "Client Layer"
        Client["Client<br/>(Python/JS/Rust)"]
    end
    
    subgraph "Frontend Service"
        FE["FrontendServer<br/>rust/frontend/src/server.rs"]
        Auth["Authentication<br/>frontend_core::auth"]
        Quota["QuotaEnforcer<br/>crate::quota"]
    end
    
    subgraph "Write Path"
        LogService["Log Service<br/>chroma_log::Log"]
        SysDB_W["SysDb<br/>(Write Metadata)"]
    end
    
    subgraph "Read Path"
        QueryService["WorkerServer<br/>rust/worker/src/server.rs"]
        FetchLogOp["FetchLogOperator<br/>rust/worker/src/execution/operators/fetch_log.rs"]
        KnnMergeOp["KnnMergeOperator<br/>rust/worker/src/execution/operators/knn_merge.rs"]
        SysDB_R["SysDb<br/>(Read Metadata)"]
    end
    
    subgraph "Background Processing"
        CompactionMgr["CompactionManager<br/>rust/worker/src/compactor/compaction_manager.rs"]
        Scheduler["Scheduler<br/>rust/worker/src/compactor/scheduler.rs"]
        CompactOrch["CompactionOrchestrator<br/>rust/worker/src/execution/orchestration/compact.rs"]
        AttachedFnOrch["AttachedFunctionOrchestrator<br/>rust/worker/src/execution/orchestration/attached_function_orchestrator.rs"]
        WorkQueue["WorkQueueClient<br/>rust/worker/src/work_queue/work_queue_client.rs"]
    end
    
    Client -- "API Calls" --> FE
    FE -- "Auth/Quota" --> Auth
    FE -- "Auth/Quota" --> Quota

    FE -- "Write Request (Add/Update/Upsert/Delete)" --> LogService
    LogService -- "Update Collection Metadata" --> SysDB_W

    FE -- "Read Request (Query/Get/Count)" --> QueryService
    QueryService -- "Fetch Logs" --> FetchLogOp
    QueryService -- "Merge Results" --> KnnMergeOp
    QueryService -- "Get Collection/Segment Info" --> SysDB_R
    
    CompactionMgr -- "Schedule Compaction" --> Scheduler
    Scheduler -- "Trigger Compaction" --> CompactOrch
    CompactOrch -- "Fetch Logs" --> FetchLogOp
    CompactOrch -- "Apply Logs to Segments" --> SysDB_W
    CompactOrch -- "Execute Attached Functions" --> AttachedFnOrch
    AttachedFnOrch -- "Queue Async Functions" --> WorkQueue
```
Sources: [rust/frontend/src/server.rs:1-74](), [rust/frontend/src/impls/service_based_frontend.rs:136-137](), [rust/worker/src/server.rs:61-85](), [rust/worker/src/execution/operators/fetch_log.rs:39-40](), [rust/worker/src/execution/operators/knn_merge.rs:1-2](), [rust/worker/src/compactor/compaction_manager.rs:115-122](), [rust/worker/src/compactor/scheduler.rs:72-91](), [rust/worker/src/execution/orchestration/compact.rs:380-400](), [rust/worker/src/execution/orchestration/attached_function_orchestrator.rs:78-103](), [rust/worker/src/work_queue/work_queue_client.rs:1-2]()

---

## Key Components in Data Operations

### Frontend Service
The `FrontendServer` in [rust/frontend/src/server.rs:7] handles all client-facing API operations. It performs authentication via `AuthenticateAndAuthorize` [rust/frontend/src/server.rs:66]() and quota enforcement via `QuotaEnforcer` [rust/frontend/src/server.rs:69](), and routes operations to appropriate backend services.

### Query Service
The `WorkerServer` in [rust/worker/src/server.rs:61-85]() executes read operations by merging compacted segments with recent log entries. It orchestrates complex plans like `KnnOrchestrator`, `SparseKnnOrchestrator`, and `SpannKnnOrchestrator` [rust/worker/src/server.rs:38-44]().

### Compaction Service
The `CompactionManager` in [rust/worker/src/compactor/compaction_manager.rs:115-122]() coordinates background compaction jobs. It uses a `Scheduler` [rust/worker/src/compactor/scheduler.rs:72-91]() to determine which collections need maintenance based on uncompacted log volume.

---

## Write Operations Overview

Writes follow a **fast-path, log-append model**. All mutations (`add`, `update`, `upsert`, `delete`) are converted to `OperationRecord` entries and appended to the log service. The `Frontend` trait defines these operations, implemented by `ServiceBasedFrontend` [rust/frontend/src/impls/service_based_frontend.rs:133-134]().

### Write Operation Mapping

| Operation | Client Method | Frontend Method | Code Entity |
|-----------|---------------|-----------------|-------------|
| **add** | `Collection.add()` | `Frontend::add()` | `AddCollectionRecordsRequest` [rust/frontend/src/impls/service_based_frontend.rs:32]() |
| **update** | `Collection.update()` | `Frontend::update()` | `UpdateCollectionRecordsRequest` [rust/frontend/src/impls/service_based_frontend.rs:53]() |
| **upsert** | `Collection.upsert()` | `Frontend::upsert()` | `UpsertCollectionRecordsRequest` [rust/frontend/src/impls/service_based_frontend.rs:55]() |
| **delete** | `Collection.delete()` | `Frontend::delete()` | `DeleteCollectionRecordsRequest` [rust/frontend/src/impls/service_based_frontend.rs:40]() |

Sources: [rust/frontend/src/impls/service_based_frontend.rs:32-55](), [rust/python_bindings/src/bindings.rs:104-111]()

### Write Path Sequence

```mermaid
sequenceDiagram
    participant Client as Python Client
    participant FE as FrontendServer
    participant Log as Log Service
    participant SysDB as SysDb

    Client->>FE: add(ids, embeddings, metadatas)
    activate FE
    FE->>FE: Validate input (e.g., `validate_name` [rust/types/src/api_types.rs:20]())
    FE->>Log: push_logs(OperationRecord[]) [rust/frontend/src/impls/service_based_frontend.rs:11]
    activate Log
    Log-->>FE: LogOffset
    deactivate Log
    FE->>SysDB: Update collection `log_position` [rust/sysdb/src/sqlite.rs:300-301]()
    activate SysDB
    SysDB-->>FE: Success
    deactivate SysDB
    FE-->>Client: Success
    deactivate FE
```
Sources: [rust/frontend/src/impls/service_based_frontend.rs:11](), [rust/types/src/api_types.rs:20](), [rust/sysdb/src/sqlite.rs:300-301]()

For details, see [Write Path and Log Append](#6.2).

---

## Read Operations Overview

Reads **merge two data sources** to provide consistent views: (1) compacted segments in storage, and (2) recent uncompacted log records. The `Frontend::get()`, `Frontend::query()`, and `Frontend::search()` methods handle these operations [rust/frontend/src/impls/service_based_frontend.rs:48-52]().

### Read Consistency Levels
ChromaDB supports different `ReadLevel` options in [rust/types/src/api_types.rs:18]():
- `INDEX_AND_WAL`: (Default) Read from both compacted index and WAL.
- `INDEX_ONLY`: Read only from the compacted index (faster, but potentially stale).
- `INDEX_AND_BOUNDED_WAL`: Read from index and a limited number of WAL entries.

Sources: [rust/types/src/api_types.rs:18](), [rust/frontend/src/impls/service_based_frontend.rs:48-52]()

For details, see [Query Execution Pipeline](#6.3).

---

## Compaction Workflow Overview

Compaction is a background process that applies accumulated log operations to segments, rebuilding indexes. The `CompactionOrchestrator` manages this process [rust/worker/src/execution/orchestration/compact.rs:380-400]().

### Compaction State Machine
The `CompactionOrchestrator` transitions through several `ExecutionState` steps [rust/worker/src/execution/orchestration/compact.rs:93-98]():
1. **Pending**: Job is initialized.
2. **Partition**: Logs are partitioned for processing.
3. **MaterializeApplyCommitFlush**: The core loop where logs are applied to `CompactWriters` [rust/worker/src/execution/orchestration/compact.rs:121-126]() and flushed to storage.
4. **Register**: The new segment version is registered with SysDB.

```mermaid
graph TD
    A[Pending] --> B{PullLogs/SourceRecord}
    B --> C[Partition]
    C --> D{MaterializeApplyCommitFlush}
    D --> E[Register]
    E --> F[Finished]
```
Sources: [rust/worker/src/execution/orchestration/compact.rs:54-71](), [rust/worker/src/execution/orchestration/compact.rs:93-98](), [rust/worker/src/execution/orchestration/compact.rs:121-126]()

For details, see [Compaction Workflow](#6.4).

---

## Attached Functions

ChromaDB supports **Attached Functions** that run automatically on collection data during compaction. These functions are managed by the `AttachedFunctionOrchestrator` [rust/worker/src/execution/orchestration/attached_function_orchestrator.rs:78-103]().

- **Execution**: The `ExecuteAttachedFunctionOperator` handles the execution of these functions [rust/worker/src/execution/operators/execute_task.rs:34-37]().
- **Types**: Includes built-in functions like `statistics` [rust/worker/src/execution/functions/statistics.rs](), `revision_history`, `http_generate`, `http_currents`, and `count_to_file_async` [rust/types/src/api_types.rs:10-15]().
- **Orchestration**: Uses the `QueueFunctionOperator` to manage async execution via a work queue [rust/worker/src/execution/operators/queue_function.rs:1-2]().

Sources: [rust/worker/src/execution/orchestration/attached_function_orchestrator.rs:1-103](), [rust/worker/src/execution/operators/execute_task.rs:34-37](), [rust/worker/src/execution/functions/statistics.rs:1-2](), [rust/types/src/api_types.rs:10-15](), [rust/worker/src/execution/operators/queue_function.rs:1-2]()

---

## Sub-Topics

For detailed implementation details, see the following child pages:

- **[Multi-Tenancy and Database Management](#6.1)**: Document tenant and database management, isolation, and namespace organization.
- **[Write Path and Log Append](#6.2)**: The write path from client to log service, validation, and backpressure.
- **[Query Execution Pipeline](#6.3)**: Complete query execution flow including filtering and result merging.
- **[Compaction Workflow](#6.4)**: Log pulling, segment application, and index rebuilding.
- **[Segments and Record Management](#6.5)**: Segment types (vector, record, metadata) and lifecycle.
- **[Version Management and Collection Forking](#6.6)**: Version tracking and collection lineage in S3.

---

