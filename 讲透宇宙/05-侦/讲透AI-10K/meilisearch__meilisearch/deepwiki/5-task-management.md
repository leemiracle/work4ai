<!-- source: DeepWiki mcp.deepwiki.com · repo meilisearch/meilisearch · page 5 Task Management · fetched 2026-11-19 -->

# Task Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/dump/src/lib.rs](crates/dump/src/lib.rs)
- [crates/index-scheduler/src/dump.rs](crates/index-scheduler/src/dump.rs)
- [crates/index-scheduler/src/insta_snapshot.rs](crates/index-scheduler/src/insta_snapshot.rs)
- [crates/index-scheduler/src/lib.rs](crates/index-scheduler/src/lib.rs)
- [crates/index-scheduler/src/scheduler/autobatcher.rs](crates/index-scheduler/src/scheduler/autobatcher.rs)
- [crates/index-scheduler/src/scheduler/autobatcher_test.rs](crates/index-scheduler/src/scheduler/autobatcher_test.rs)
- [crates/index-scheduler/src/scheduler/create_batch.rs](crates/index-scheduler/src/scheduler/create_batch.rs)
- [crates/index-scheduler/src/scheduler/mod.rs](crates/index-scheduler/src/scheduler/mod.rs)
- [crates/index-scheduler/src/scheduler/process_batch.rs](crates/index-scheduler/src/scheduler/process_batch.rs)
- [crates/index-scheduler/src/scheduler/process_snapshot_creation.rs](crates/index-scheduler/src/scheduler/process_snapshot_creation.rs)
- [crates/index-scheduler/src/test_utils.rs](crates/index-scheduler/src/test_utils.rs)
- [crates/index-scheduler/src/utils.rs](crates/index-scheduler/src/utils.rs)
- [crates/meilisearch-types/src/task_view.rs](crates/meilisearch-types/src/task_view.rs)
- [crates/meilisearch/src/lib.rs](crates/meilisearch/src/lib.rs)

</details>



## Purpose and Scope

Task Management in Meilisearch provides an asynchronous, queued execution system for all operations that modify indexes or system state. This document covers the complete task lifecycle from creation through execution, including task registration, queue persistence, batching strategies, and progress tracking.

For information about the Index Scheduler architecture that orchestrates task management, see [Index Scheduler](#2.2). For details on specific batch processing implementations, see [Batch Processing](#5.2). For task queue and batching internals, see [Task Queue and Batching](#5.1).

---

## Task Structure and Types

### Task Data Model

Tasks are represented by the `Task` struct which contains all metadata and processing state:

```mermaid
classDiagram
    class Task {
        +TaskId uid
        +Option~BatchId~ batch_uid
        +KindWithContent kind
        +Status status
        +Option~TaskId~ canceled_by
        +Option~Details~ details
        +Option~ResponseError~ error
        +OffsetDateTime enqueued_at
        +Option~OffsetDateTime~ started_at
        +Option~OffsetDateTime~ finished_at
        +Option~DbTaskNetwork~ network
    }
    
    class KindWithContent {
        <<enumeration>>
        DocumentAdditionOrUpdate
        DocumentDeletion
        DocumentDeletionByFilter
        DocumentEdition
        DocumentClear
        SettingsUpdate
        IndexCreation
        IndexDeletion
        IndexUpdate
        IndexSwap
        TaskCancelation
        TaskDeletion
        SnapshotCreation
        DumpCreation
        Export
        UpgradeDatabase
        IndexCompaction
        NetworkTopologyChange
    }
    
    class Status {
        <<enumeration>>
        Enqueued
        Processing
        Succeeded
        Failed
        Canceled
    }
    
    Task --> KindWithContent
    Task --> Status
```

**Sources:** [crates/meilisearch-types/src/task_view.rs:109-125](), [crates/index-scheduler/src/lib.rs:42-43](), [crates/index-scheduler/src/scheduler/create_batch.rs:9-16]()

### Task Kinds

Each task has a `KindWithContent` variant that determines its behavior and the data it carries:

| Kind | Purpose | Key Fields |
|------|---------|------------|
| `DocumentAdditionOrUpdate` | Add or update documents to index | `primary_key`, `method`, `documents_count`, `allow_index_creation` |
| `DocumentDeletion` | Delete documents by ID | `documents_ids` |
| `DocumentDeletionByFilter` | Delete documents by filter | `filter_expr` |
| `DocumentEdition` | Edit documents by function | `filter_expr`, `context`, `function` |
| `DocumentClear` | Clear all documents from an index | - |
| `SettingsUpdate` | Update index settings | `new_settings`, `is_deletion`, `allow_index_creation` |
| `IndexCreation` | Create new index | `primary_key` |
| `IndexDeletion` | Delete index | - |
| `IndexUpdate` | Update index metadata | `primary_key`, `uid` |
| `IndexSwap` | Swap two indexes | `swaps: Vec<IndexSwap>` |
| `TaskCancelation` | Cancel running tasks | `query`, `tasks` |
| `TaskDeletion` | Delete finished tasks | `query`, `tasks` |
| `SnapshotCreation` | Create database snapshot | - |
| `DumpCreation` | Export all data | `keys`, `instance_uid` |
| `Export` | Export to remote instance | `url`, `api_key`, `payload_size`, `indexes` |
| `UpgradeDatabase` | Upgrade database to new version | `from` |
| `IndexCompaction` | Compact an index | `index_uid` |

**Sources:** [crates/dump/src/lib.rs:106-171](), [crates/index-scheduler/src/scheduler/create_batch.rs:16-71]()

---

## Task Lifecycle

### State Transitions

```mermaid
stateDiagram-v2
    [*] --> Enqueued: register()
    Enqueued --> Processing: create_next_batch()
    Processing --> Succeeded: process_batch() success
    Processing --> Failed: process_batch() error
    Processing --> Canceled: cancel_matched_tasks()
    Enqueued --> Canceled: cancel_matched_tasks()
    Succeeded --> [*]
    Failed --> [*]
    Canceled --> [*]
```

**Task Status Lifecycle:**

1. **Enqueued**: Task is registered and persisted to the queue database but not yet started.
2. **Processing**: Task is part of an active batch being executed by the scheduler.
3. **Succeeded**: Task completed successfully with its desired outcome.
4. **Failed**: Task encountered an error during execution.
5. **Canceled**: Task was explicitly canceled before or during execution.

**Sources:** [crates/meilisearch-types/src/task_view.rs:45](), [crates/index-scheduler/src/scheduler/process_batch.rs:88-119]()

### Critical Timestamps

Each task tracks three timestamps that define its lifecycle:

- `enqueued_at`: Set when task is first registered.
- `started_at`: Set when batch processing begins in `process_batch()`.
- `finished_at`: Set when batch completes (success, failure, or cancellation).

**Sources:** [crates/index-scheduler/src/utils.rs:141-148](), [crates/index-scheduler/src/utils.rs:91-102]()

---

## Task Registration

### Registration Flow

```mermaid
sequenceDiagram
    participant API as HTTP API Route
    participant IS as IndexScheduler
    participant Queue as Queue (LMDB)
    participant Waker as Scheduler Waker
    participant Thread as Scheduler Thread
    
    API->>IS: register(kind, task_id, dry_run)
    IS->>IS: Check queue size (40% threshold)
    IS->>Queue: Write txn
    IS->>Queue: Assign TaskId & persist
    IS->>Queue: Update status/kind/time indexes
    IS->>Queue: Commit txn
    Queue-->>IS: Task persisted
    IS->>Waker: send(ModifiedTasks::StartProcessing)
    Waker->>Thread: Wake up loop
    IS-->>API: Return Task
```

**Sources:** [crates/index-scheduler/src/lib.rs:764-839](), [crates/index-scheduler/src/scheduler/mod.rs:132-134]()

### Queue Size Management

The scheduler enforces a 40% utilization threshold to prevent queue exhaustion:

```rust
const TASK_SCHEDULER_SIZE_THRESHOLD_PERCENT_INT: u64 = 40;

if (self.env.non_free_pages_size()? * 100) / self.env.info().map_size as u64
    > TASK_SCHEDULER_SIZE_THRESHOLD_PERCENT_INT
{
    return Err(Error::NoSpaceLeftInTaskQueue);
}
```

**Sources:** [crates/index-scheduler/src/lib.rs:103](), [crates/index-scheduler/src/lib.rs:798-804]()

---

## Task Queue Persistence

### LMDB Database Structure

The task queue is implemented using multiple LMDB databases for efficient querying:

```mermaid
graph TB
    subgraph "Task Queue Databases (TaskQueue)"
        AllTasks["all_tasks<br/>Database&lt;BEU32, SerdeJson&lt;Task&gt;&gt;"]
        Status["status<br/>Database&lt;Status, RoaringBitmap&gt;"]
        Kind["kind<br/>Database&lt;Kind, RoaringBitmap&gt;"]
        IndexTasks["index_tasks<br/>Database&lt;Str, RoaringBitmap&gt;"]
        CanceledBy["canceled_by<br/>Database&lt;BEU32, RoaringBitmap&gt;"]
        EnqueuedAt["enqueued_at<br/>Database&lt;BEI128, RoaringBitmap&gt;"]
        StartedAt["started_at<br/>Database&lt;BEI128, RoaringBitmap&gt;"]
        FinishedAt["finished_at<br/>Database&lt;BEI128, RoaringBitmap&gt;"]
    end
```

**Sources:** [crates/index-scheduler/src/scheduler/process_snapshot_creation.rs:33-42](), [crates/index-scheduler/src/insta_snapshot.rs:74-108]()

---

## Batching Strategy

### Autobatching Concept

Meilisearch combines multiple compatible tasks into batches. The autobatcher analyzes the task queue and creates batches according to type-specific rules.

**Autobatching Rules:**
- Tasks must affect the same index (usually).
- Task types must be compatible (e.g., multiple document additions can batch).
- Respects `max_number_of_batched_tasks` and `batched_tasks_size_limit` configuration.

**Sources:** [crates/index-scheduler/src/scheduler/autobatcher.rs:1-6](), [crates/index-scheduler/src/scheduler/mod.rs:52-59]()

### Batch Creation

The `create_next_batch()` method implements the decision logic for finding work. For details, see [Task Queue and Batching](#5.1).

---

## Task Processing

### The Scheduler Tick Loop

The scheduler runs in a dedicated thread executing a continuous `tick()` loop.

**Sources:** [crates/index-scheduler/src/lib.rs:10-18](), [crates/index-scheduler/src/scheduler/mod.rs:168-193]()

### Progress Tracking

Tasks report progress through a hierarchical `Progress` system.

```mermaid
graph TB
    BatchProgress["BatchProgress"]
    AtomicTaskStep["AtomicTaskStep"]
    AtomicBatchStep["AtomicBatchStep"]
    
    BatchProgress --> AtomicTaskStep
    BatchProgress --> AtomicBatchStep
```

**Sources:** [crates/index-scheduler/src/processing.rs:1-20](), [crates/index-scheduler/src/utils.rs:150-165]()

---

## Export and Dump System

Meilisearch supports exporting data via Dumps and Exports.

- **Dumps**: A full archive of the instance state, used for version upgrades and backups.
- **Exports**: Streaming data to remote Meilisearch instances.
- **Snapshots**: Point-in-time LMDB environment copies.

For details, see [Export and Dump System](#5.3).

**Sources:** [crates/index-scheduler/src/scheduler/process_dump_creation.rs](), [crates/index-scheduler/src/scheduler/process_snapshot_creation.rs:81-103](), [crates/dump/src/lib.rs:25-30]()

---

## Webhooks

The system can notify external services upon task completion.

- **CLI Configuration**: `--task-webhook-url` and `--task-webhook-authorization-header`.
- **Dynamic Configuration**: Configurable via the API.

For details, see [Webhooks](#5.4).

**Sources:** [crates/index-scheduler/src/lib.rs:130-133](), [crates/index-scheduler/src/lib.rs:82]()

---

