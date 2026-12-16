<!-- source: DeepWiki mcp.deepwiki.com · repo quickwit-oss/tantivy · page 3 Indexing System · fetched 2026-11-19 -->

# Indexing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.toml](Cargo.toml)
- [src/indexer/delete_queue.rs](src/indexer/delete_queue.rs)
- [src/indexer/index_writer.rs](src/indexer/index_writer.rs)
- [src/indexer/merge_policy.rs](src/indexer/merge_policy.rs)
- [src/indexer/mod.rs](src/indexer/mod.rs)
- [src/indexer/segment_entry.rs](src/indexer/segment_entry.rs)
- [src/indexer/segment_manager.rs](src/indexer/segment_manager.rs)
- [src/indexer/segment_register.rs](src/indexer/segment_register.rs)
- [src/indexer/segment_updater.rs](src/indexer/segment_updater.rs)
- [src/lib.rs](src/lib.rs)

</details>



## Purpose and Scope

This document provides an overview of Tantivy's indexing pipeline, covering how documents flow from the `IndexWriter` entry point through parallel worker threads to persistent segments on disk. It describes the role of the `SegmentUpdater` in coordinating segment lifecycle operations and the progression of segments from creation through merging.

For detailed information about:
- Internal segment construction mechanics, see [Segment Writer and Index Construction](#3.1)
- Merge policies and merge execution, see [Segment Merging and Management](#3.2)
- Delete operation handling, see [Delete Operations](#3.3)
- Query execution across segments, see [Query System](#5)
- Storage layer details, see [Storage System](#8)

---

## Architecture Overview

The indexing system is designed around a multi-threaded producer-consumer architecture where a single `IndexWriter` distributes documents to multiple worker threads, each building independent segments in parallel. A single-threaded `SegmentUpdater` coordinates segment lifecycle operations to ensure consistency.

**High-Level Indexing Architecture**

```mermaid
graph TB
    Client["Client Code"]
    IW["IndexWriter<br/>(Main Thread)"]
    Channel["crossbeam_channel<br/>Bounded Queue<br/>(10,000 docs)"]
    
    subgraph "Worker Threads (Parallel)"
        W1["Worker 1"]
        W2["Worker 2"]
        WN["Worker N"]
    end
    
    subgraph "Per-Worker State"
        SW1["SegmentWriter 1<br/>(Memory Buffer)"]
        SW2["SegmentWriter 2<br/>(Memory Buffer)"]
        SWN["SegmentWriter N<br/>(Memory Buffer)"]
    end
    
    subgraph "Coordination (Single Thread)"
        SU["SegmentUpdater<br/>(Coordination)"]
        SM["SegmentManager<br/>(State Tracking)"]
    end
    
    subgraph "Persistence"
        UncommittedSegs["Uncommitted Segments<br/>(On Disk)"]
        CommittedSegs["Committed Segments<br/>(meta.json)"]
    end
    
    Client --> |"add_document()"| IW
    IW --> |"send"| Channel
    Channel --> W1
    Channel --> W2
    Channel --> WN
    
    W1 --> |"uses"| SW1
    W2 --> |"uses"| SW2
    WN --> |"uses"| SWN
    
    SW1 --> |"finalize()<br/>(memory full)"| UncommittedSegs
    SW2 --> |"finalize()"| UncommittedSegs
    SWN --> |"finalize()"| UncommittedSegs
    
    UncommittedSegs --> |"schedule_add_segment()"| SU
    SU --> |"manages"| SM
    SU --> |"commit()<br/>persist"| CommittedSegs
    SU --> |"consider_merge_options()"| SU
    
    CommittedSegs -.-> |"merge"| CommittedSegs
```

Sources: [src/indexer/index_writer.rs:1-800](), [src/indexer/segment_updater.rs:1-100](), [src/indexer/segment_manager.rs:1-80]()

---

## IndexWriter: Entry Point

The `IndexWriter` is the primary entry point for all indexing operations. It holds an exclusive write lock on the index and manages the indexing pipeline.

### Key Components

| Component | Type | Purpose |
|-----------|------|---------|
| `operation_sender` | `AddBatchSender<D>` | Sends documents to worker threads |
| `workers_join_handle` | `Vec<JoinHandle>` | Tracks worker thread handles |
| `segment_updater` | `SegmentUpdater` | Coordinates segment lifecycle |
| `delete_queue` | `DeleteQueue` | Broadcasts delete operations |
| `stamper` | `Stamper` | Generates monotonic opstamps |
| `_directory_lock` | `DirectoryLock` | Ensures exclusive write access |

### Configuration Options

The `IndexWriterOptions` struct controls indexing behavior:

```rust
IndexWriterOptions {
    memory_budget_per_thread: usize,  // Default: 15MB minimum
    num_worker_threads: usize,        // Default: 1
    num_merge_threads: usize,         // Default: 4
}
```

**Memory Management:**
- `MEMORY_BUDGET_NUM_BYTES_MIN = 15,000,000` bytes per thread
- `MARGIN_IN_BYTES = 1,000,000` bytes safety margin
- When buffer reaches `memory_budget - MARGIN_IN_BYTES`, segment is flushed

**Pipeline Capacity:**
- `PIPELINE_MAX_SIZE_IN_DOCS = 10,000` documents in flight
- Backpressure applied when queue is full

Sources: [src/indexer/index_writer.rs:27-40](), [src/indexer/index_writer.rs:48-63](), [src/indexer/index_writer.rs:265-340]()

---

## Document Indexing Pipeline

Documents flow through the indexing pipeline in several distinct stages, each with specific responsibilities.

**Document Flow Through Indexing Pipeline**

```mermaid
graph TD
    AddDoc["IndexWriter::add_document()"]
    Stamp["Stamper::stamp()<br/>(assign opstamp)"]
    Send["operation_sender.send()"]
    Queue["crossbeam_channel<br/>(bounded queue)"]
    
    subgraph "Worker Thread Loop"
        Receive["document_receiver.iter()"]
        Peek["peek() batch"]
        CreateSeg["index.new_segment()"]
        CreateWriter["SegmentWriter::for_segment()"]
        
        subgraph "Indexing Loop"
            AddToSeg["segment_writer.add_document()"]
            CheckMem["check mem_usage()"]
            MemFull{"memory >= budget?"}
        end
        
        Finalize["segment_writer.finalize()"]
        ApplyDel["apply_deletes()"]
        Schedule["segment_updater<br/>.schedule_add_segment()"]
    end
    
    AddDoc --> Stamp
    Stamp --> |"AddOperation<br/>{opstamp, document}"| Send
    Send --> Queue
    
    Queue --> Receive
    Receive --> Peek
    Peek --> CreateSeg
    CreateSeg --> CreateWriter
    
    CreateWriter --> AddToSeg
    AddToSeg --> CheckMem
    CheckMem --> MemFull
    MemFull --> |"No"| AddToSeg
    MemFull --> |"Yes"| Finalize
    
    Finalize --> |"Vec<Opstamp>"| ApplyDel
    ApplyDel --> |"SegmentEntry"| Schedule
    Schedule --> |"loop"| Receive
```

Sources: [src/indexer/index_writer.rs:720-731](), [src/indexer/index_writer.rs:182-226](), [src/indexer/index_writer.rs:414-462]()

### Pipeline Stages

**1. Document Submission** (`add_document`)
- Client calls `IndexWriter::add_document(doc)` 
- `Stamper` assigns monotonic `Opstamp`
- Creates `AddOperation { opstamp, document }`
- Sends to bounded channel (blocks if full)

**2. Worker Thread Processing** (`index_documents`)
- Worker thread receives batch from channel
- Creates new `Segment` via `index.new_segment()`
- Initializes `SegmentWriter::for_segment(memory_budget, segment)`
- Processes documents until memory budget exceeded

**3. Segment Construction**
- Each `add_document()` call updates in-memory structures
- Memory usage tracked via `segment_writer.mem_usage()`
- When `mem_usage >= memory_budget - MARGIN_IN_BYTES`, triggers finalization

**4. Segment Finalization**
- `segment_writer.finalize()` returns `Vec<Opstamp>` for all documents
- `apply_deletes()` checks delete queue and creates alive bitset if needed
- Creates `SegmentEntry` with metadata, delete cursor, and optional alive bitset

**5. Segment Registration**
- `segment_updater.schedule_add_segment(segment_entry)` queues segment
- `SegmentUpdater` adds to `SegmentManager` as uncommitted
- Triggers `consider_merge_options()` to check if merges needed

Sources: [src/indexer/index_writer.rs:182-226](), [src/indexer/index_writer.rs:229-263]()

---

## Segment Lifecycle States

Segments progress through distinct lifecycle states managed by the `SegmentManager`.

**Segment State Transitions**

```mermaid
stateDiagram-v2
    [*] --> Creating: new_segment()
    Creating --> Uncommitted: finalize() + schedule_add_segment()
    Uncommitted --> Committed: commit()
    Committed --> InMerge: start_merge()
    InMerge --> MergedUncommitted: merge complete
    MergedUncommitted --> Committed: commit()
    Committed --> [*]: garbage_collect()
    
    note right of Creating
        Worker thread building
        segment in memory
    end note
    
    note right of Uncommitted
        Flushed to disk, tracked by
        SegmentManager.uncommitted
    end note
    
    note right of Committed
        Persisted in meta.json,
        visible to searchers
    end note
    
    note right of InMerge
        Being merged with other segments,
        tracked by MergeOperationInventory
    end note
```

### State Details

| State | Location | Searchable | Description |
|-------|----------|------------|-------------|
| **Creating** | Worker thread memory | No | `SegmentWriter` buffering documents |
| **Uncommitted** | Disk + `SegmentRegister.uncommitted` | No | Flushed but not in meta.json |
| **Committed** | Disk + `SegmentRegister.committed` | Yes | Persisted in meta.json |
| **InMerge** | Disk (marked) | Yes | Being merged, excluded from new merges |
| **Deleted** | - | No | Removed after GC |

### State Management Code Entities

The `SegmentManager` maintains two separate `SegmentRegister` instances:

```rust
struct SegmentRegisters {
    uncommitted: SegmentRegister,  // Not in meta.json
    committed: SegmentRegister,     // In meta.json, searchable
}
```

Operations that trigger state transitions:
- `SegmentManager::add_segment()` - adds to uncommitted
- `SegmentManager::commit()` - moves all to committed, clears uncommitted
- `SegmentManager::start_merge()` - marks segments (doesn't move them)
- `SegmentManager::end_merge()` - replaces source segments with merged segment

Sources: [src/indexer/segment_manager.rs:11-44](), [src/indexer/segment_manager.rs:137-144](), [src/indexer/segment_manager.rs:151-178]()

---

## SegmentUpdater: Coordination Hub

The `SegmentUpdater` runs on a dedicated single thread to ensure consistency of all segment lifecycle operations. It coordinates between parallel indexing workers and sequential operations like commits and merges.

### Responsibilities

| Operation | Method | Description |
|-----------|--------|-------------|
| Add Segment | `schedule_add_segment()` | Register new uncommitted segment |
| Commit | `schedule_commit()` | Apply deletes, move to committed, save meta.json |
| Merge | `start_merge()` | Execute merge operation on thread pool |
| GC | `schedule_garbage_collect()` | Remove unreferenced files |
| Policy | `consider_merge_options()` | Check merge policy and schedule merges |

### Threading Model

```mermaid
graph LR
    subgraph "Worker Threads (N threads)"
        W1["Worker 1"]
        W2["Worker 2"]
        WN["Worker N"]
    end
    
    subgraph "SegmentUpdater Thread (1 thread)"
        Pool["ThreadPool<br/>(1 thread)"]
        Queue["Task Queue"]
    end
    
    subgraph "Merge Threads (4 threads default)"
        MT1["Merge Thread 1"]
        MT2["Merge Thread 2"]
        MT3["Merge Thread 3"]
        MT4["Merge Thread 4"]
    end
    
    W1 --> |"schedule_add_segment()"| Queue
    W2 --> |"schedule_add_segment()"| Queue
    WN --> |"schedule_add_segment()"| Queue
    
    Queue --> Pool
    Pool --> |"consider_merge_options()"| Pool
    Pool --> |"start_merge()"| MT1
    Pool --> |"start_merge()"| MT2
    Pool --> |"start_merge()"| MT3
    Pool --> |"start_merge()"| MT4
```

**Single-Threaded Execution Guarantee:**
- All state changes processed serially on `SegmentUpdater` thread
- Prevents race conditions in segment state transitions
- Merge execution happens on separate thread pool (CPU-intensive)
- Coordination returns to `SegmentUpdater` thread after merge completes

### Task Scheduling

The `SegmentUpdater` uses `schedule_task()` to queue operations:

```rust
fn schedule_task<T, F>(&self, task: F) -> FutureResult<T>
where F: FnOnce() -> crate::Result<T> + Send + 'static
```

All tasks execute on the single-threaded pool, returning `FutureResult<T>` for async waiting.

Sources: [src/indexer/segment_updater.rs:253-320](), [src/indexer/segment_updater.rs:331-355](), [src/indexer/segment_updater.rs:290-307]()

---

## Commit Process

The commit process makes indexed documents searchable by moving segments from uncommitted to committed state and persisting metadata.

**Commit Sequence**

```mermaid
sequenceDiagram
    participant Client
    participant IndexWriter
    participant Workers
    participant SegmentUpdater
    participant SegmentManager
    participant Directory
    
    Client->>IndexWriter: commit()
    IndexWriter->>IndexWriter: prepare_commit()
    IndexWriter->>IndexWriter: recreate_document_channel()
    Note over IndexWriter: Drop old sender,<br/>create new channel
    
    IndexWriter->>Workers: (channel closed)
    Workers->>Workers: finish current segment
    Workers->>SegmentUpdater: schedule_add_segment()
    Workers-->>IndexWriter: join() complete
    
    IndexWriter->>IndexWriter: add_indexing_worker() × N
    Note over IndexWriter: Restart workers with new channel
    
    IndexWriter->>SegmentUpdater: schedule_commit(opstamp)
    
    SegmentUpdater->>SegmentUpdater: purge_deletes(opstamp)
    Note over SegmentUpdater: Apply pending deletes<br/>to all segments
    
    SegmentUpdater->>SegmentManager: commit(segment_entries)
    Note over SegmentManager: Move uncommitted → committed<br/>Clear uncommitted register
    
    SegmentUpdater->>SegmentUpdater: save_metas(opstamp)
    SegmentUpdater->>Directory: atomic_write(meta.json)
    Directory-->>SegmentUpdater: OK
    
    SegmentUpdater->>SegmentUpdater: garbage_collect_files()
    SegmentUpdater->>SegmentUpdater: consider_merge_options()
    
    SegmentUpdater-->>IndexWriter: Opstamp
    IndexWriter-->>Client: Opstamp
```

### Commit Steps Detail

**1. Prepare Commit** (`prepare_commit`)
- Closes current document channel sender
- Waits for all worker threads to finish current segments
- Restarts workers with fresh channel
- Returns `PreparedCommit` object

**2. Purge Deletes** (`purge_deletes`)
- Applies all delete operations up to commit opstamp
- Updates each segment's alive bitset
- Writes `.del` files if needed via `advance_deletes()`

**3. Move to Committed** (`SegmentManager::commit`)
- Clears both uncommitted and committed registers
- Adds all segment entries to committed register
- Atomic state transition

**4. Persist Metadata** (`save_metas`)
- Serializes `IndexMeta` to JSON
- Calls `directory.atomic_write(META_FILEPATH, buffer)`
- Ensures atomic update of meta.json

**5. Post-Commit** 
- Triggers garbage collection of unreferenced files
- Checks merge policy for merge opportunities

Sources: [src/indexer/index_writer.rs:618-649](), [src/indexer/index_writer.rs:664-666](), [src/indexer/segment_updater.rs:441-455](), [src/indexer/segment_updater.rs:383-419]()

---

## Opstamp Ordering

Opstamps provide total ordering of all index operations (adds and deletes) to ensure consistency.

### Stamper Mechanism

The `Stamper` wraps an `Arc<AtomicU64>` to provide thread-safe monotonic stamp generation:

```rust
pub struct Stamper(Arc<AtomicU64>);

impl Stamper {
    pub fn stamp(&self) -> Opstamp {
        self.0.fetch_add(1u64, Ordering::SeqCst)
    }
    
    pub fn stamps(&self, n: u64) -> Range<Opstamp> {
        let start = self.0.fetch_add(n, Ordering::SeqCst);
        Range { start, end: start + n }
    }
}
```

### Operation Ordering Rules

| Rule | Implication |
|------|-------------|
| **Monotonic** | Opstamps never decrease |
| **Atomic** | Each operation gets unique opstamp |
| **Ordering** | Operations visible in opstamp order |
| **Delete Semantics** | Delete with opstamp N only affects docs with opstamp < N |

### Usage in Indexing

**Single Document:**
```rust
pub fn add_document(&self, document: D) -> crate::Result<Opstamp> {
    let opstamp = self.stamper.stamp();
    self.send_add_documents_batch(smallvec![AddOperation { opstamp, document }])
}
```

**Batch Operations:**
```rust
pub fn run<I>(&self, user_operations: I) -> crate::Result<Opstamp>
where I: IntoIterator<Item = UserOperation<D>>
{
    let count = user_operations_it.len() as u64;
    let (batch_opstamp, stamps) = self.get_batch_opstamps(count);
    // Assigns contiguous opstamps to all operations in batch
    for (user_op, opstamp) in user_operations_it.zip(stamps) { ... }
}
```

**Delete Operations:**
- Deletes also receive opstamps from same stamper
- Delete with opstamp N affects documents with opstamp < N
- Ensures causal consistency across adds and deletes

Sources: [src/indexer/stamper.rs:1-39](), [src/indexer/index_writer.rs:720-731](), [src/indexer/index_writer.rs:762-796]()

---

## Merge Integration

While detailed merge mechanics are covered in [Segment Merging and Management](#3.2), the indexing system integrates merge operations at key points.

### Merge Trigger Points

```mermaid
graph TD
    AddSeg["schedule_add_segment()"]
    Commit["schedule_commit()"]
    Consider["consider_merge_options()"]
    GetPolicy["get_merge_policy()"]
    Compute["MergePolicy::compute_merge_candidates()"]
    HasCandidates{"candidates?"}
    StartMerge["start_merge()"]
    MergePool["merge_thread_pool.spawn()"]
    
    AddSeg --> Consider
    Commit --> Consider
    Consider --> GetPolicy
    GetPolicy --> Compute
    Compute --> HasCandidates
    HasCandidates --> |"Yes"| StartMerge
    HasCandidates --> |"No"| Consider
    StartMerge --> MergePool
```

**When Merges Are Considered:**
1. After adding new segment (`schedule_add_segment`)
2. After commit (`schedule_commit`)
3. Merge policy evaluates current segment state
4. If candidates found, merge scheduled on thread pool

**Merge Isolation:**
- Segments in merge tracked by `MergeOperationInventory`
- `SegmentManager::get_mergeable_segments()` excludes in-merge segments
- Prevents conflicting concurrent merges

Sources: [src/indexer/segment_updater.rs:494-542](), [src/indexer/merge_operation.rs:1-78](), [src/indexer/segment_manager.rs:79-92]()

---

## Error Handling and Cleanup

The indexing system includes mechanisms for handling failures and ensuring cleanup.

### Worker Thread Failures

**IndexWriterStatus Bomb Pattern:**
- Each worker holds an `IndexWriterBomb` 
- If worker panics or exits unexpectedly, bomb not defused
- Kills the operation receiver, preventing further indexing
- Forces users to recreate `IndexWriter`

```rust
let index_writer_bomb = self.index_writer_status.create_bomb();
// ... worker operations ...
index_writer_bomb.defuse();  // Only if successful
```

### Rollback

The `rollback()` operation reverts to last committed state:

1. Kills current `SegmentUpdater` (marks as not alive)
2. Takes `DirectoryLock` from old writer
3. Creates fresh `IndexWriter` with same lock
4. Reverts `Stamper` to `committed_opstamp`
5. Old writer dropped, channels drained

### Resource Cleanup

**Segment Resource Tracking:**
- Uncommitted segments tracked until commit or rollback
- Inventory system via `TrackedObject` and `Inventory`
- Automatic cleanup when `SegmentEntry` dropped

**File Garbage Collection:**
- `schedule_garbage_collect()` removes unreferenced files
- Lists all files from `SegmentMeta` of committed segments
- Deletes files not in current meta.json
- Uses `ManagedDirectory` for safe deletion

Sources: [src/indexer/index_writer.rs:564-595](), [src/indexer/segment_updater.rs:421-439](), [src/indexer/index_writer_status.rs:1-100]()

---

## Configuration and Tuning

Key configuration parameters affect indexing performance and resource usage.

### Memory Configuration

| Parameter | Default | Range | Impact |
|-----------|---------|-------|--------|
| `memory_budget_per_thread` | 15 MB | 15 MB - 4 GB | Segment size, flush frequency |
| `num_worker_threads` | 1 | 1-8 | Indexing throughput, segment count |
| `num_merge_threads` | 4 | 1+ | Merge throughput |

**Memory Budget Calculation:**
- Total memory = `memory_budget_per_thread × num_worker_threads`
- Higher budget = larger segments, fewer files, less frequent flushes
- Lower budget = smaller segments, more files, more frequent flushes

### Thread Configuration

**Worker Threads:**
- More workers = higher indexing throughput
- More workers = more concurrent segments
- Trade-off: more segments require more merges

**Merge Threads:**
- Independent of worker threads
- CPU-intensive operations
- Usually set to number of CPU cores

### Pipeline Configuration

**Document Queue:**
- Fixed at `PIPELINE_MAX_SIZE_IN_DOCS = 10,000`
- Provides backpressure when workers fall behind
- Prevents unbounded memory growth

Sources: [src/indexer/index_writer.rs:27-36](), [src/indexer/index_writer.rs:48-63](), [src/indexer/index_writer.rs:285-301]()

---

