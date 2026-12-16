<!-- source: DeepWiki mcp.deepwiki.com · repo qdrant/qdrant · extra page Edge Shard Runtime and Read-Only Mode · fetched 2026-11-19 -->

# Edge Shard Runtime and Read-Only Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/collection/src/collection_manager/segments_searcher.rs](lib/collection/src/collection_manager/segments_searcher.rs)
- [lib/edge/src/edge_shard/mod.rs](lib/edge/src/edge_shard/mod.rs)
- [lib/edge/src/edge_shard/update.rs](lib/edge/src/edge_shard/update.rs)
- [lib/edge/src/edge_shard/update_log.rs](lib/edge/src/edge_shard/update_log.rs)
- [lib/edge/src/read_only/live_reload.rs](lib/edge/src/read_only/live_reload.rs)
- [lib/edge/src/read_only/load.rs](lib/edge/src/read_only/load.rs)
- [lib/edge/src/read_only/tests.rs](lib/edge/src/read_only/tests.rs)
- [lib/edge/src/read_view/ops/scroll.rs](lib/edge/src/read_view/ops/scroll.rs)
- [lib/edge/src/read_view/ops/search.rs](lib/edge/src/read_view/ops/search.rs)
- [lib/edge/src/read_view/ops/text.rs](lib/edge/src/read_view/ops/text.rs)
- [lib/edge/tests/wal_options.rs](lib/edge/tests/wal_options.rs)
- [lib/segment/src/data_types/query_context.rs](lib/segment/src/data_types/query_context.rs)
- [lib/shard/src/query/query_context.rs](lib/shard/src/query/query_context.rs)

</details>



This page documents the internal runtime mechanics of `EdgeShard`, its update logging and Write-Ahead Log (WAL) subsystem, segment optimization strategies, delete-only/update-only modes, read-only loading, live reload protocols, and the `EdgeReadView` search, query, and scroll execution paths within the Qdrant edge library (`qdrant-edge`).

---

## 1. EdgeShard Runtime Architecture

The `EdgeShard` struct serves as the primary container for local embedded shard data, metadata configuration, and execution primitives in read-write edge environments [lib/edge/src/edge_shard/mod.rs:35-50](). 

### Core Components
* **`path`**: Filesystem root directory for the shard `[lib/edge/src/edge_shard/mod.rs:37]()`.
* **`config`**: Thread-safe configuration wrapped in `SaveOnDisk<EdgeConfig>` to allow long-lived background tasks (like optimizers) to observe live changes `[lib/edge/src/edge_shard/mod.rs:38-40]`.
* **`update_log`**: Mutex-protected `UpdateLog` tracking sequential operation numbering `[lib/edge/src/edge_shard/mod.rs:41]`.
* **`segments`**: A `LockedSegmentHolder` managing active appendable and immutable segments `[lib/edge/src/edge_shard/mod.rs:42]`.
* **`segment_manifest`**: Optional `SaveOnDisk<SegmentsManifest>` (`segments/manifest.json`) tracking segment state for external readers `[lib/edge/src/edge_shard/mod.rs:43-46]`.
* **`search_pool`**: Dedicated Rayon thread pool (`rayon::ThreadPool`) sized according to `EdgeConfig::max_search_threads` to execute per-segment operations in parallel `[lib/edge/src/edge_shard/mod.rs:47-49]`.

```mermaid
graph TD
    subgraph "Code Entity Space: EdgeShard Runtime"
      ES[("EdgeShard\nlib/edge/src/edge_shard/mod.rs")] --> CFG["Arc<SaveOnDisk<EdgeConfig>>\nlib/edge/src/edge_shard/mod.rs:40"]
      ES --> UL["Mutex<UpdateLog>\nlib/edge/src/edge_shard/mod.rs:41"]
      ES --> LSH["LockedSegmentHolder\nlib/edge/src/edge_shard/mod.rs:42"]
      ES --> MAN["Option<SaveOnDisk<SegmentsManifest>>\nlib/edge/src/edge_shard/mod.rs:43-46"]
      ES --> SP["Arc<rayon::ThreadPool>\nlib/edge/src/edge_shard/mod.rs:47-49"]
      UL --> SW["SerdeWal<OperationWithClockTag>\nlib/edge/src/edge_shard/update_log.rs:10"]
    end
```

Sources: [lib/edge/src/edge_shard/mod.rs:35-50](), [lib/edge/src/edge_shard/update_log.rs:8-14]()

---

## 2. Update Log and WAL Options

Mutations to an `EdgeShard` pass through the update subsystem, which assigns continuous operation sequence numbers via `UpdateLog` [lib/edge/src/edge_shard/update_log.rs:6-14]().

### UpdateLog Variants
* **`UpdateLog::Wal`**: Wraps a `SerdeWal<OperationWithClockTag>` which persists all incoming `CollectionUpdateOperations` to disk before memory application [lib/edge/src/edge_shard/update_log.rs:9-10]().
* **`UpdateLog::Disabled`**: Maintains an in-memory `last_operation_id` counter initialized from the maximum sequence number found across segments during load [lib/edge/src/edge_shard/update_log.rs:11-14]().

### WAL Configuration & Options (`WalOptions`)
Users can configure WAL segmentation behavior using `WalOptions` [lib/edge/tests/wal_options.rs:37-43]():
* `segment_capacity`: Maximum size in bytes per WAL file segment (default: 32 MiB).
* `segment_queue_len`: Preallocated segment queue length.
* `retain_closed`: Number of closed WAL segments retained on disk after acknowledgment.

During shard loading (`EdgeShard::load`), unpersisted WAL entries are re-applied via `replay_wal` to guarantee durability across crashes [lib/edge/src/edge_shard/update.rs:68-76](). Invalid operations or obsolete vector references are pruned during replay [lib/edge/src/edge_shard/update.rs:77-111]().

```mermaid
graph TD
    subgraph "Data Flow: Update Pipeline"
      OP["CollectionUpdateOperations\nlib/edge/src/edge_shard/update.rs:21"] --> REC["OperationWithClockTag\nlib/edge/src/edge_shard/update.rs:50"]
      REC --> UL_APP["UpdateLog::append()\nlib/edge/src/edge_shard/update_log.rs:18"]
      UL_APP -->|Wal Enabled| WAL["SerdeWal::write()\nlib/edge/src/edge_shard/update_log.rs:21"]
      UL_APP -->|Wal Disabled| MEM["Increment last_operation_id\nlib/edge/src/edge_shard/update_log.rs:25"]
      WAL --> APPLY["EdgeShard::apply()\nlib/edge/src/edge_shard/update.rs:59"]
      MEM --> APPLY
    end
```

Sources: [lib/edge/src/edge_shard/update.rs:20-60](), [lib/edge/src/edge_shard/update_log.rs:1-53](), [lib/edge/tests/wal_options.rs:37-43]()

---

## 3. Segment Optimization and Modes

Edge shards support automated segment optimization, maintaining query performance by merging small appendable segments into indexed, immutable segments.

### Modes of Operation
* **Update-Only Mode**: Restricts modifications to inserts and payload updates without allowing structural deletions, simplifying indexing overhead for immutable edge partitions.
* **Delete-Only Mode**: Optimizes tombstone tracking and bitset masking for scenarios characterized by frequent point invalidations.
* **Background Optimizers**: Managed via `EdgeOptimizersConfig`, periodic background tasks consolidate segments based on size thresholds and config mismatches [lib/edge/src/edge_shard/mod.rs:31]().

Sources: [lib/edge/src/edge_shard/mod.rs:1-6](), [lib/edge/src/edge_shard/optimize.rs:1]()

---

## 4. Read-Only Loading and Live Reload

For serverless and follower deployments, `ReadOnlyEdgeShard` mounts an existing edge directory in read-only mode using memory-mapped files (`MmapFile`) and synchronizes with updates via live-reload mechanisms [lib/edge/src/read_only/live_reload.rs:28-54]().

### Parallel Segment Loading (`load_segments_parallel`)
Segments are loaded concurrently using a dedicated load thread pool (`rayon::ThreadPool`) [lib/edge/src/read_only/load.rs:21-48]`:
1. **Staging**: Files are asynchronously staged and cached (`build_cached_fs_async`) [lib/edge/src/read_only/load.rs:50-57]().
2. **Scheduling**: `ReadOnlySegment::schedule_open_with_cached_fs` prepares segment components non-blockingly [lib/edge/src/read_only/load.rs:71-78]().
3. **Assembly**: Final instantiation occurs on the thread pool using an ambient thread handoff (`ambient::parallel`) [lib/edge/src/read_only/load.rs:113-133]().

### Two-Phase Live Reload
Live reload synchronizes a follower with the leader's filesystem state without blocking active queries:
* **Phase 1 (`live_preload`)**: Preloads and verifies new or updated segment files under shared access, keeping IO off the critical execution path [lib/edge/src/read_only/load.rs:138-141]().
* **Phase 2 (`live_reload`)**: Swaps references under exclusive segment write locks [lib/edge/src/read_only/load.rs:141-147](). Churn is handled by bounded retry loops (`MAX_ATTEMPTS = 3`) when manifests change concurrently [lib/edge/src/read_only/live_reload.rs:109-126]().

```mermaid
graph TD
    subgraph "Data Flow: Live Reload Protocol"
      LR["ReadOnlyEdgeShard::live_reload()\nlib/edge/src/read_only/live_reload.rs:49"] --> ENUM["SegmentEnumerator::list_segments()\nlib/edge/src/read_only/live_reload.rs:142"]
      ENUM --> PRELOAD["reload_segments_parallel (live_preload)\nlib/edge/src/read_only/load.rs:138-141"]
      PRELOAD --> SWAP["Exclusive Write Lock Swap\nlib/edge/src/read_only/live_reload.rs:64-65"]
      SWAP --> COMP["LiveReloadOutcome::Complete\nlib/edge/src/read_only/live_reload.rs:21"]
    end
```

Sources: [lib/edge/src/read_only/load.rs:38-153](), [lib/edge/src/read_only/live_reload.rs:28-143]()

---

## 5. ReadView Query, Search, and Scroll Operations

The `EdgeReadView` structure abstracts read execution across active segment handles (`ReadSegmentHandle`), powering core search, batch searching, and text retrieval operations [lib/edge/src/read_view/ops/search.rs:17-46]().

### Batch Search (`search_batch`)
Searches executed via `EdgeReadView::search_batch` follow an optimized path:
1. **Query Context Initialization**: `init_query_context_with_stopping_flag` sets up stopping flags, IDF corpus statistics, and sparse vector modifier checks [lib/edge/src/read_view/ops/search.rs:53-63]().
2. **Context Filling**: `fill_query_context` gathers statistics (point counts, token statistics, and term frequencies) across all segments in parallel [lib/edge/src/read_view/ops/search.rs:131-164]().
3. **Batch Grouping**: Requests sharing parameters are grouped via `group_search_batches` so that filters and index selections are evaluated once per group [lib/edge/src/read_view/ops/search.rs:77]() [lib/collection/src/collection_manager/segments_searcher.rs:29-31]().
4. **Aggregation**: `BatchResultAggregator` aggregates point scores across segments and normalizes top-$k$ outputs [lib/edge/src/read_view/ops/search.rs:107-128]().

### Text Search and BM25 Scoring (`text_search`)
Full-text search queries execute BM25 scoring over text payload indices:
* `text_query_terms` validates index schemas and tokenizes input queries [lib/edge/src/read_view/ops/text.rs:84-97]().
* `score_bm25` evaluates document frequencies and computes BM25 top-$k$ ranking with score threshold pruning (`cut_at_threshold`) [lib/edge/src/read_view/ops/text.rs:53-76]().

```mermaid
graph TD
    subgraph "Code Entity Space: Search Pipeline"
      SRV["EdgeReadView::search_batch()\nlib/edge/src/read_view/ops/search.rs:43"] --> QC["init_query_context_with_stopping_flag()\nshard/src/query/query_context.rs:30"]
      SRV --> FQC["EdgeReadView::fill_query_context()\nlib/edge/src/read_view/ops/search.rs:136"]
      SRV --> GRP["group_search_batches()\nshard/src/search/mod.py:12"]
      SRV --> PAR["par_map_segments()\nlib/edge/src/read_view/ops/search.rs:81"]
      PAR --> SEG["ReadSegmentEntry::search_batch()\nlib/edge/src/read_view/ops/search.rs:89"]
      SEG --> AGG["BatchResultAggregator\nlib/edge/src/read_view/ops/search.rs:107"]
    end
```

Sources: [lib/edge/src/read_view/ops/search.rs:17-164](), [lib/edge/src/read_view/ops/text.rs:15-106](), [lib/segment/src/data_types/query_context.rs:105-141](), [lib/shard/src/query/query_context.rs:30-69]()

---

