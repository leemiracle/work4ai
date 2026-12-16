<!-- source: DeepWiki mcp.deepwiki.com · repo qdrant/qdrant · page 6 Data Updates and Consistency · fetched 2026-11-19 -->

# Data Updates and Consistency

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/collection/src/tests/hw_metrics.rs](lib/collection/src/tests/hw_metrics.rs)
- [lib/collection/src/update_workers/update_worker.rs](lib/collection/src/update_workers/update_worker.rs)
- [lib/common/common/Cargo.toml](lib/common/common/Cargo.toml)
- [lib/common/common/src/ambient/context.rs](lib/common/common/src/ambient/context.rs)
- [lib/common/common/src/ambient/future.rs](lib/common/common/src/ambient/future.rs)

</details>



This page explains how data updates are processed, persisted, and kept consistent across replicas in Qdrant. It covers the complete update pipeline from API request reception through Write-Ahead Log (WAL) recording, worker processing, segment modification, and eventual persistence to disk.

For detailed information about search and query operations, see [Search and Query Processing](#5). For distributed system features including consensus and replication, see [Distributed System Features](#7).

## Overview

Qdrant's update system provides durability, consistency, and efficient processing of write operations across single nodes and distributed clusters. The system consists of three main subsystems:

1.  **Update Processing Pipeline** ([Update Processing Pipeline](#6.1)): WAL-based durability, async worker processing, and segment modification.
2.  **Segment Optimization System** ([Segment Optimization System](#6.2)): Background maintenance tasks including merging, indexing, and vacuum operations.
3.  **Write Consistency and Replication** ([Write Consistency and Replication](#6.3)): Clock-based ordering and replica coordination across multiple consistency levels.

The architecture separates concerns into distinct layers:

| Layer | Component | Purpose |
| :--- | :--- | :--- |
| Durability | `RecoverableWal` | Persist operations before applying them [lib/collection/src/wal_delta.rs:14-30]() |
| Ordering | `ClockMap` | Enable distributed conflict resolution via clock tags [lib/collection/src/shards/local_shard/clock_map.rs:14-20]() |
| Processing | `UpdateWorkers` | Apply operations asynchronously to segments [lib/collection/src/update_workers/mod.rs]() |
| Optimization | `SegmentOptimizer` | Merge segments, build indexes, vacuum deleted points [lib/collection/src/update_handler.rs:34-34]() |
| Persistence | `AppliedSeqHandler` | Periodically persist applied operation numbers to disk [lib/collection/src/update_workers/applied_seq.rs]() |

All update operations flow through these layers to ensure data consistency, recoverability, and optimal performance.

Sources: [lib/collection/src/update_handler.rs:76-138](), [lib/collection/src/wal_delta.rs:14-30](), [lib/collection/src/shards/local_shard/clock_map.rs:14-20]()

## Update Architecture Components

### UpdateHandler Structure

The `UpdateHandler` is the core component that manages the lifecycle of updates and background maintenance within a shard. It orchestrates three primary background workers.

Diagram: UpdateHandler and LocalShard Architecture
```mermaid
graph TB
    subgraph LocalShard["LocalShard"]
        Segments["LockedSegmentHolder"]
        WAL["RecoverableWal"]
        UpdateTracker["UpdateTracker"]
        Clocks["LocalShardClocks"]
    end
    
    subgraph UpdateHandler["UpdateHandler"]
        Optimizers["Arc<Vec<Arc<Optimizer>>>"]
        UpdateWorker["update_worker"]
        OptimWorker["optimizer_worker"]
        FlushWorker["flush_worker"]
    end
    
    UpdateWorker -.->|"applies_ops_to"| Segments
    OptimWorker -.->|"triggers"| Optimizers
    Optimizers -.->|"modifies"| Segments
    FlushWorker -.->|"persists"| Segments
    FlushWorker -.->|"truncates"| WAL
```

**UpdateHandler Components:**

| Component | Type | Purpose |
| :--- | :--- | :--- |
| `wal` | `LockedWal` | Write-ahead log required for recovery and operations [lib/collection/src/update_handler.rs:105-105]() |
| `optimizers` | `Arc<Vec<Arc<Optimizer>>>` | List of configured optimizers (Merge, Indexing, Vacuum, etc.) [lib/collection/src/update_handler.rs:80-80]() |
| `segments` | `LockedSegmentHolder` | Thread-safe access to data segments [lib/collection/src/update_handler.rs:91-91]() |
| `update_worker` | `Option<JoinHandle<...>>` | Process that listens for `UpdateSignal` and performs updates [lib/collection/src/update_handler.rs:94-96]() |
| `optimizer_worker` | `Option<JoinHandle<()>>` | Process that listens for post-update signals and plans optimization [lib/collection/src/update_handler.rs:98-98]() |
| `flush_worker` | `Option<JoinHandle<()>>` | Process that periodically flushes segments and tries to truncate WAL [lib/collection/src/update_handler.rs:99-100]() |

Sources: [lib/collection/src/update_handler.rs:75-137](), [lib/collection/src/shards/local_shard/mod.rs:108-149]()

## Update Processing Pipeline

Updates are initiated by sending a `CollectionUpdateOperations` request. These operations are split by shard if necessary before being processed by the local shard update logic.

Diagram: Update Processing Sequence
```mermaid
sequenceDiagram
    participant API as "API/Request"
    participant Splitter as "SplitByShard"
    participant LocalShard as "LocalShard"
    participant WAL as "RecoverableWal"
    participant Handler as "UpdateHandler"
    participant Worker as "UpdateWorker"

    API->>Splitter: "CollectionUpdateOperations"
    Splitter->>LocalShard: "update(OperationWithClockTag)"
    LocalShard->>WAL: "lock_and_write(&mut operation)"
    WAL-->>LocalShard: "(op_num, wal_lock)"
    LocalShard->>Handler: "send(UpdateSignal::Operation)"
    Handler->>Worker: "update_worker_fn"
    Note right of Worker: "CollectionUpdater::update"
    Worker-->>API: "InternalUpdateResult"
```

**Update Flow Details:**
*   **WAL Durability**: Before being sent to the worker, every update is recorded in the `RecoverableWal` [lib/collection/src/wal_delta.rs:50-72]().
*   **Signaling**: The `UpdateHandler` communicates with the update worker via `UpdateSignal`, which can be a specific `OperationData`, a `Nop` (to trigger optimizers), or a `Plunger` (to ensure previous updates are applied) [lib/collection/src/update_handler.rs:54-61]().
*   **Async Processing**: For performance, updates are typically processed asynchronously. The `UpdateHandler` manages `JoinHandle`s for the workers to ensure lifecycle management [lib/collection/src/update_handler.rs:94-100]().

For details, see [Update Processing Pipeline](#6.1).

Sources: [lib/collection/src/update_handler.rs:54-61](), [lib/collection/src/wal_delta.rs:50-72](), [lib/collection/src/shards/local_shard/mod.rs:108-120]()

## Segment Optimization System

Optimization is a background process that transforms segments to maintain search performance and reclaim storage.

| Optimizer Type | Role | Implementation |
| :--- | :--- | :--- |
| **Merge** | Combines small segments into larger ones to reduce search overhead | `MergeOptimizer` |
| **Indexing** | Builds HNSW or payload indexes once segments reach a size threshold | `IndexingOptimizer` |
| **Vacuum** | Reclaims space by rebuilding segments with high delete ratios | `VacuumOptimizer` |
| **Config Mismatch** | Re-indexes segments if collection parameters change | `ConfigMismatchOptimizer` |

**Optimization Lifecycle:**
1.  The `optimizer_worker` in `UpdateHandler` waits for `OptimizerSignal` [lib/collection/src/update_handler.rs:64-72]().
2.  It calls `plan_optimizations` to identify segments meeting thresholds defined in `OptimizersConfig` [lib/collection/src/shards/local_shard/mod.rs:76-76]().
3.  It respects a `ResourceBudget` (CPU/IO) to prevent background tasks from starving search requests [lib/collection/src/update_handler.rs:85-87]().

For details, see [Segment Optimization System](#6.2).

Sources: [lib/collection/src/update_handler.rs:34-34](), [lib/collection/src/update_handler.rs:64-72](), [lib/collection/src/tests/mod.rs:54-160]()

## Write Consistency and Replication

Qdrant provides tunable consistency for distributed updates. Users can define a `WriteOrdering` to balance performance and reliability.

| Level | Description |
| :--- | :--- |
| `Weak` | Write operations may be reordered; highest performance [lib/collection/src/operations/point_ops.rs:57-57](). |
| `Medium` | Operations go through a dynamically selected leader [lib/collection/src/operations/point_ops.rs:58-58](). |
| `Strong` | Operations go through a permanent leader; highest consistency [lib/collection/src/operations/point_ops.rs:59-59](). |

**Conflict Resolution**: Distributed consistency is maintained using `ClockTag` and `ClockMap`. The `RecoverableWal` uses `advance_clock_and_correct_tag` to ensure that stale updates (those with older clock ticks) are rejected or corrected [lib/collection/src/shards/local_shard/clock_map.rs:59-83](). This mechanism is critical during shard transfers, where `QueueProxyShard` tracks WAL versions to ensure consistency [lib/collection/src/shards/queue_proxy_shard.rs:61-68]().

For details, see [Write Consistency and Replication](#6.3).

Sources: [lib/collection/src/shards/local_shard/clock_map.rs:59-83](), [lib/collection/src/wal_delta.rs:55-65](), [lib/collection/src/shards/queue_proxy_shard.rs:61-68]()

---

