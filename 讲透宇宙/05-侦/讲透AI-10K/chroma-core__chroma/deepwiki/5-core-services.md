<!-- source: DeepWiki mcp.deepwiki.com · repo chroma-core/chroma · page 5 Core Services · fetched 2026-11-19 -->

# Core Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [chromadb/test/property/test_add_mcmr.py](chromadb/test/property/test_add_mcmr.py)
- [rust/api-types/Cargo.toml](rust/api-types/Cargo.toml)
- [rust/api-types/src/get.rs](rust/api-types/src/get.rs)
- [rust/api-types/src/lib.rs](rust/api-types/src/lib.rs)
- [rust/chroma/Cargo.toml](rust/chroma/Cargo.toml)
- [rust/error/Cargo.toml](rust/error/Cargo.toml)
- [rust/frontend/Cargo.toml](rust/frontend/Cargo.toml)
- [rust/frontend/src/lib.rs](rust/frontend/src/lib.rs)
- [rust/frontend/src/types/errors.rs](rust/frontend/src/types/errors.rs)
- [rust/types/Cargo.toml](rust/types/Cargo.toml)
- [rust/types/src/lib.rs](rust/types/src/lib.rs)
- [rust/worker/Cargo.toml](rust/worker/Cargo.toml)
- [rust/worker/chroma_config.yaml](rust/worker/chroma_config.yaml)
- [rust/worker/chroma_mcmr.yaml](rust/worker/chroma_mcmr.yaml)
- [rust/worker/chroma_mcmr2.yaml](rust/worker/chroma_mcmr2.yaml)
- [rust/worker/src/config.rs](rust/worker/src/config.rs)
- [rust/worker/src/lib.rs](rust/worker/src/lib.rs)
- [rust/worker/src/server.rs](rust/worker/src/server.rs)

</details>



This document describes the backend microservices that power ChromaDB's distributed architecture. These services handle metadata management, write-ahead logging, query execution, background compaction, and garbage collection. Each service can be deployed independently in distributed mode or run in-process for embedded deployments.

For client-side APIs and deployment configurations, see [Client Libraries](#2) and [Deployment](#8). For data structures and indexing details, see [Storage Layer](#7).

---

## Service Architecture Overview

ChromaDB's core services communicate via gRPC and coordinate through a metadata layer (SysDB) and a log service (WAL). The following diagram maps high-level service names to their primary code implementations:

```mermaid
graph TB
    subgraph "Core Services"
        SysDB["SysDB Service<br/>(Coordinator/Catalog)"]
        LogService["Log Service<br/>(WAL3 + gRPC)"]
        QueryService["Query Service<br/>(WorkerServer)"]
        CompactionService["Compaction Service<br/>(CompactionManager)"]
        GCService["Garbage Collection Service<br/>(GarbageCollector)"]
        WorkQueue["Work Queue Service<br/>(Async Tasks)"]
        FnConsumerService["FnConsumer Service<br/>(FnConsumer)"]
    end
    
    subgraph "Key Code Entities"
        SysDBEnum["SysDb<br/>rust/sysdb/src/sysdb.rs"]
        SqliteSysDb["SqliteSysDb<br/>rust/sysdb/src/sqlite.rs"]
        LogEnum["Log<br/>rust/log/src/lib.rs"]
        WorkerServerStruct["WorkerServer<br/>rust/worker/src/server.rs"]
        CompactionManagerStruct["CompactionManager<br/>rust/worker/src/compactor/compaction_manager.rs"]
        WorkQueueServiceConfig["WorkQueueServiceConfig<br/>rust/worker/src/config.rs"]
        FnConsumerServiceConfig["FnConsumerServiceConfig<br/>rust/worker/src/config.rs"]
    end
    
    SysDB --> SysDBEnum
    SysDBEnum --> SqliteSysDb
    LogService --> LogEnum
    QueryService --> WorkerServerStruct
    CompactionService --> CompactionManagerStruct
    WorkQueue --> WorkQueueServiceConfig
    FnConsumerService --> FnConsumerServiceConfig
    
    WorkerServerStruct -->|"gRPC"| SysDBEnum
    WorkerServerStruct -->|"gRPC"| LogEnum
    CompactionManagerStruct -->|"gRPC"| SysDBEnum
    CompactionManagerStruct -->|"gRPC"| LogEnum
    
    style SysDB fill:#ffe1e1
    style LogService fill:#e1ffe1
    style QueryService fill:#f0e1ff
    style CompactionService fill:#fff4e1
    style GCService fill:#e1f5ff
    style WorkQueue fill:#fff9c4
    style FnConsumerService fill:#d4edda
```

**Sources:** [rust/sysdb/src/sysdb.rs:101-108](), [rust/worker/src/server.rs:61-68](), [rust/worker/src/compactor/compaction_manager.rs:100-110](), [rust/worker/src/config.rs:20-48](), [rust/worker/src/config.rs:71-130]()

---

## Service Communication Flow

The following sequence diagram shows how services interact during a typical write-query-compact cycle:

```mermaid
sequenceDiagram
    participant Client
    participant Frontend["FrontendServer<br/>(rust/frontend/src/server.rs)"]
    participant SysDB["SysDb<br/>(rust/sysdb/src/sysdb.rs)"]
    participant LogSvc["Log<br/>(rust/log/src/lib.rs)"]
    participant QuerySvc["WorkerServer<br/>(rust/worker/src/server.rs)"]
    
    rect rgb(240, 240, 240)
        Note over Client,LogSvc: Write Path
        Client->>Frontend: POST /collections/{id}/add
        Frontend->>SysDB: get_collection(id)
        SysDB-->>Frontend: Collection metadata
        Frontend->>LogSvc: push_logs(records)
        LogSvc-->>Frontend: Success
        Frontend-->>Client: 201 Created
    end
    
    rect rgb(240, 240, 240)
        Note over Client,QuerySvc: Query Path
        Client->>Frontend: POST /collections/{id}/query
        Frontend->>SysDB: get_collection_with_segments(id)
        SysDB-->>Frontend: Collection + Segments
        Frontend->>QuerySvc: execute_knn(plan)
        QuerySvc->>LogSvc: pull_logs(offset)
        LogSvc-->>QuerySvc: LogRecords
        QuerySvc-->>Frontend: Results
        Frontend-->>Client: Query response
    end
```

**Sources:** [rust/frontend/src/server.rs:158-168](), [rust/frontend/src/impls/service_based_frontend.rs:7-21](), [rust/sysdb/src/sysdb.rs:244-250]()

---

## 5.1 System Database (SysDB)

### Purpose and Architecture
SysDB manages all system metadata including tenants, databases, collections, and segments. It provides a unified abstraction layer via the `SysDb` enum, allowing the system to switch between local and distributed implementations.

### Implementations
*   **SQLite SysDB**: Used for local and single-node deployments. It handles persistence via a local `chroma.sqlite3` file. [rust/sysdb/src/sysdb.rs:105]()
*   **gRPC SysDB**: Used in distributed deployments to communicate with a centralized Go-based coordinator or a Rust-native SysDB service. [rust/sysdb/src/sysdb.rs:104]()
*   **Test SysDB**: An in-memory mock implementation for integration testing. [rust/sysdb/src/test_sysdb.rs:48-50]()

For details on implementation specifics, see [System Database (SysDB)](#5.1).

**Sources:** [rust/sysdb/src/sysdb.rs:101-108](), [rust/sysdb/src/test_sysdb.rs:48-84]()

---

## 5.2 Log Service Architecture

### Purpose and Implementation
The Log Service provides a distributed write-ahead log (WAL) for operation records. It ensures that writes are durable and ordered before they are eventually compacted into permanent segments. The implementation uses `wal3` for managing log fragments and manifests, typically backed by S3 or local storage.

### Core Operations
*   **PushLogs**: Appends new records to the log. [rust/log/src/lib.rs:46]()
*   **PullLogs**: Retrieves records starting from a specific offset, used by Query and Compaction services. [rust/log/src/lib.rs:46]()
*   **Dirty Log Tracking**: Monitors which collections have uncompacted data to trigger background jobs.

For details, see [Log Service Architecture](#5.2).

**Sources:** [rust/log/src/lib.rs:46](), [rust/worker/chroma_config.yaml:38-47]()

---

## 5.3 Query Service

### Purpose and Architecture
The Query Service (implemented as `WorkerServer` [rust/worker/src/server.rs:61]()) is responsible for executing search and retrieval plans. It orchestrates the process of loading segments from storage, fetching recent uncompacted logs, and performing KNN or metadata filtering. The configuration for the Query Service is defined by `QueryServiceConfig` [rust/worker/src/config.rs:220-250]().

### Query Pipeline
1.  Receive `QueryRequest` via gRPC.
2.  Load collection segments (Vector, Metadata, etc.).
3.  Pull recent records from the `LogService`.
4.  Execute the `KnnBatch` or `Scan` operators. [rust/types/src/operators.rs:10-15]()
5.  Merge and project results for the client.

For details, see [Query Service](#5.3).

**Sources:** [rust/worker/src/server.rs:47-64](), [rust/types/src/operators.rs:10-15](), [rust/worker/src/config.rs:220-250]()

---

## 5.4 Compaction Service

### Purpose and Architecture
The Compaction Service manages the lifecycle of data by converting log-based records into optimized, read-only segments (like HNSW indexes or Arrow blockfiles). It ensures that the `LogService` doesn't grow indefinitely and that query performance remains high. The `CompactionServiceConfig` [rust/worker/src/config.rs:253-283]() defines its operational parameters.

### Compaction Workflow
*   **Scheduler**: Identifies collections needing compaction based on log size or time.
*   **Compaction Manager**: Orchestrates the pulling of logs and the rebuilding of segment files. [rust/worker/src/compactor/compaction_manager.rs:100-110]()
*   **Registration**: Atomically updates SysDB with new segment paths and log offsets.

For details, see [Compaction Service](#5.4).

**Sources:** [rust/worker/src/compactor/compaction_manager.rs:100-110](), [rust/worker/chroma_config.yaml:120-126](), [rust/worker/src/config.rs:253-283]()

---

## 5.5 Garbage Collection Service

### Purpose and Architecture
The Garbage Collector (GC) service is responsible for cleaning up orphaned data and old versions of collections. In Chroma's versioned architecture, compaction creates new files; the GC service reclaims storage by deleting files that are no longer referenced by any active collection version in SysDB.

For details, see [Garbage Collection Service](#5.5).

**Sources:** [rust/worker/chroma_config.yaml:225-231](), [rust/sysdb/src/sysdb.rs:25-29]()

---

## 5.6 Attached Functions and Work Queue

### Purpose and Architecture
Chroma supports "Attached Functions"—asynchronous tasks that run automatically on collection data, typically triggered during or after compaction. These are managed via a `WorkQueueService` [rust/worker/src/config.rs:20-48]() and executed by `FnConsumer` instances [rust/worker/src/config.rs:71-130]().

### Built-in Function Types
*   **Statistics**: Computes data distributions.
*   **Revision History**: Maintains record lineage.
*   **HTTP Generate/Currents**: Integrates with external APIs for data processing.
*   **Count to File**: Asynchronously exports record counts.

For details, see [Attached Functions and Work Queue](#5.6).

**Sources:** [rust/worker/src/config.rs:20-48](), [rust/worker/src/config.rs:71-130](), [rust/worker/chroma_config.yaml:187-191]()

---

