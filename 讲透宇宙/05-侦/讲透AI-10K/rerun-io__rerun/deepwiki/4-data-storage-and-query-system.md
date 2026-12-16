<!-- source: DeepWiki mcp.deepwiki.com · repo rerun-io/rerun · page 4 Data Storage and Query System · fetched 2026-11-19 -->

# Data Storage and Query System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/store/re_chunk/src/batcher.rs](crates/store/re_chunk/src/batcher.rs)
- [crates/store/re_chunk/src/builder.rs](crates/store/re_chunk/src/builder.rs)
- [crates/store/re_chunk/src/chunk.rs](crates/store/re_chunk/src/chunk.rs)
- [crates/store/re_chunk/src/iter.rs](crates/store/re_chunk/src/iter.rs)
- [crates/store/re_chunk/src/lib.rs](crates/store/re_chunk/src/lib.rs)
- [crates/store/re_chunk/src/merge.rs](crates/store/re_chunk/src/merge.rs)
- [crates/store/re_chunk/src/shuffle.rs](crates/store/re_chunk/src/shuffle.rs)
- [crates/store/re_chunk/src/slice.rs](crates/store/re_chunk/src/slice.rs)
- [crates/store/re_chunk/src/transport.rs](crates/store/re_chunk/src/transport.rs)
- [crates/store/re_chunk_store/src/events.rs](crates/store/re_chunk_store/src/events.rs)
- [crates/store/re_chunk_store/src/gc.rs](crates/store/re_chunk_store/src/gc.rs)
- [crates/store/re_chunk_store/src/lib.rs](crates/store/re_chunk_store/src/lib.rs)
- [crates/store/re_chunk_store/src/lineage.rs](crates/store/re_chunk_store/src/lineage.rs)
- [crates/store/re_chunk_store/src/query.rs](crates/store/re_chunk_store/src/query.rs)
- [crates/store/re_chunk_store/src/snapshots/re_chunk_store__lineage__tests__lineage_bootstrapped.snap](crates/store/re_chunk_store/src/snapshots/re_chunk_store__lineage__tests__lineage_bootstrapped.snap)
- [crates/store/re_chunk_store/src/stats.rs](crates/store/re_chunk_store/src/stats.rs)
- [crates/store/re_chunk_store/src/store.rs](crates/store/re_chunk_store/src/store.rs)
- [crates/store/re_chunk_store/src/store_schema.rs](crates/store/re_chunk_store/src/store_schema.rs)
- [crates/store/re_chunk_store/src/writes.rs](crates/store/re_chunk_store/src/writes.rs)
- [crates/store/re_chunk_store/tests/snapshots/formatting__format_chunk_store.snap](crates/store/re_chunk_store/tests/snapshots/formatting__format_chunk_store.snap)
- [crates/store/re_datafusion/src/dataframe_query_provider/cpu_worker.rs](crates/store/re_datafusion/src/dataframe_query_provider/cpu_worker.rs)
- [crates/store/re_datafusion/src/dataframe_query_provider/io_loop.rs](crates/store/re_datafusion/src/dataframe_query_provider/io_loop.rs)
- [crates/store/re_datafusion/src/segment_chunk_manifest.rs](crates/store/re_datafusion/src/segment_chunk_manifest.rs)
- [crates/store/re_entity_db/src/data_meta_per_timeline.rs](crates/store/re_entity_db/src/data_meta_per_timeline.rs)
- [crates/store/re_entity_db/src/entity_db.rs](crates/store/re_entity_db/src/entity_db.rs)
- [crates/store/re_query/src/cache.rs](crates/store/re_query/src/cache.rs)
- [crates/store/re_query/src/latest_at.rs](crates/store/re_query/src/latest_at.rs)
- [crates/store/re_query/src/lib.rs](crates/store/re_query/src/lib.rs)
- [crates/store/re_query/src/range.rs](crates/store/re_query/src/range.rs)
- [crates/store/re_redap_client/src/segment_chunk_provider.rs](crates/store/re_redap_client/src/segment_chunk_provider.rs)
- [crates/store/re_redap_tests/src/tests/snapshots/re_redap_tests__tests__fetch_chunks__simple_dataset_fetch_chunk.snap](crates/store/re_redap_tests/src/tests/snapshots/re_redap_tests__tests__fetch_chunks__simple_dataset_fetch_chunk.snap)
- [crates/store/re_sorbet/src/chunk_batch.rs](crates/store/re_sorbet/src/chunk_batch.rs)
- [crates/store/re_sorbet/src/chunk_schema.rs](crates/store/re_sorbet/src/chunk_schema.rs)
- [crates/store/re_sorbet/src/column_descriptor.rs](crates/store/re_sorbet/src/column_descriptor.rs)
- [crates/store/re_sorbet/src/column_descriptor_ref.rs](crates/store/re_sorbet/src/column_descriptor_ref.rs)
- [crates/store/re_sorbet/src/column_kind.rs](crates/store/re_sorbet/src/column_kind.rs)
- [crates/store/re_sorbet/src/component_column_descriptor.rs](crates/store/re_sorbet/src/component_column_descriptor.rs)
- [crates/store/re_sorbet/src/index_column_descriptor.rs](crates/store/re_sorbet/src/index_column_descriptor.rs)
- [crates/store/re_sorbet/src/lib.rs](crates/store/re_sorbet/src/lib.rs)
- [crates/store/re_sorbet/src/row_id_column_descriptor.rs](crates/store/re_sorbet/src/row_id_column_descriptor.rs)
- [crates/store/re_sorbet/src/sorbet_batch.rs](crates/store/re_sorbet/src/sorbet_batch.rs)
- [crates/store/re_sorbet/src/sorbet_columns.rs](crates/store/re_sorbet/src/sorbet_columns.rs)
- [crates/store/re_sorbet/src/sorbet_schema.rs](crates/store/re_sorbet/src/sorbet_schema.rs)
- [crates/store/re_types_core/src/lib.rs](crates/store/re_types_core/src/lib.rs)
- [crates/store/re_types_core/src/segment_id.rs](crates/store/re_types_core/src/segment_id.rs)
- [crates/store/re_types_core/src/tuid.rs](crates/store/re_types_core/src/tuid.rs)
- [crates/utils/re_byte_size/src/arrow_sizes.rs](crates/utils/re_byte_size/src/arrow_sizes.rs)
- [crates/utils/re_byte_size/src/std_sizes.rs](crates/utils/re_byte_size/src/std_sizes.rs)
- [crates/utils/re_memory/src/accounting_allocator.rs](crates/utils/re_memory/src/accounting_allocator.rs)
- [crates/utils/re_tuid/src/lib.rs](crates/utils/re_tuid/src/lib.rs)
- [crates/viewer/re_selection_panel/tests/snapshots/selection_panel_recording.png](crates/viewer/re_selection_panel/tests/snapshots/selection_panel_recording.png)
- [crates/viewer/re_selection_panel/tests/snapshots/selection_panel_recording_hover_app_id.png](crates/viewer/re_selection_panel/tests/snapshots/selection_panel_recording_hover_app_id.png)

</details>



## Purpose and Scope

This document describes Rerun's time-series data storage and query system. It covers the core storage engine (`ChunkStore`), the atomic storage unit (`Chunk`), indexing strategies, query APIs (latest-at, range, and dataframe), caching mechanisms, virtual/remote data management, and garbage collection.

For information about how data flows from SDKs into this storage system, see [Data Flow Pipeline](#2.1). For the viewer's use of these query APIs, see [Application Structure](#5.1).

**Sources:** [crates/store/re_chunk_store/src/lib.rs:1-17]()

---

## Storage Architecture Overview

The storage system is organized in three main layers:

```mermaid
graph TB
    subgraph "High-Level Interface"
        EntityDb["EntityDb<br/>(entity_db.rs)"]
        StorageEngine["StorageEngine<br/>(re_query)"]
    end
    
    subgraph "Core Storage Layer"
        ChunkStore["ChunkStore<br/>(store.rs)"]
        QueryCache["QueryCache<br/>(cache.rs)"]
    end
    
    subgraph "Data Structures"
        Chunks["Chunks<br/>(chunk.rs)"]
        Indices["Temporal & Static Indices"]
    end
    
    subgraph "Virtual Data Management"
        RrdManifestIndex["RrdManifestIndex<br/>(rrd_manifest_index.rs)"]
        ChunkRequests["ChunkRequests<br/>(chunk_requests.rs)"]
    end
    
    EntityDb --> StorageEngine
    StorageEngine --> ChunkStore
    StorageEngine --> QueryCache
    ChunkStore --> Chunks
    ChunkStore --> Indices
    EntityDb --> RrdManifestIndex
    RrdManifestIndex --> ChunkRequests
    QueryCache -.invalidates on.-> ChunkStore
    
    style ChunkStore fill:none
    style QueryCache fill:none
    style RrdManifestIndex fill:none
```

**Diagram: Storage System Layers**

- **`EntityDb`**: High-level interface that owns a `StorageEngine` and provides convenience methods for logging, querying, and managing recordings. Maintains secondary indices like the entity tree and time histograms. [crates/store/re_entity_db/src/entity_db.rs:112-174]()
- **`StorageEngine`**: Encapsulates a `ChunkStore` and `QueryCache` handle, providing safe concurrent access through read guards. Prevents deadlocks by controlling access patterns. [crates/store/re_entity_db/src/entity_db.rs:153-162]()
- **`ChunkStore`**: The core storage engine built on Apache Arrow. Maintains all physical data chunks and indices. Supports O(log n) queries via sorted indices. [crates/store/re_chunk_store/src/lib.rs:1-12]()
- **`QueryCache`**: Lazy caching layer that memoizes query results. Listens to store events and invalidates affected cache entries. [crates/store/re_query/src/cache.rs:141-161]()
- **`RrdManifestIndex`**: Tracks virtual/remote chunks that haven't been loaded yet. Manages prefetching and on-demand loading. [crates/store/re_entity_db/src/rrd_manifest_index.rs:138-181]()

**Sources:** [crates/store/re_entity_db/src/entity_db.rs:112-174](), [crates/store/re_chunk_store/src/store.rs:18-87](), [crates/store/re_query/src/cache.rs:141-161]()

---

## Chunk: The Atomic Storage Unit

### Structure

A `Chunk` is the fundamental unit of storage, containing multiple rows of data for a single entity path. Each chunk is identified by a unique `ChunkId`.

```mermaid
graph TB
    Chunk["Chunk (chunk.rs)"]
    
    Chunk --> ChunkId["id: ChunkId"]
    Chunk --> EntityPath["entity_path: EntityPath"]
    Chunk --> RowIds["row_ids: FixedSizeBinaryArray<br/>(RowId)"]
    Chunk --> Timelines["timelines: IntMap<TimelineName, TimeColumn>"]
    Chunk --> Components["components: ChunkComponents"]
    
    Timelines --> TimeColumn1["TimeColumn (chunk.rs)<br/>timeline: Timeline<br/>times: ScalarBuffer<i64><br/>is_sorted: bool"]
    
    Components --> ComponentCol["SerializedComponentColumn (re_types_core)<br/>descriptor: ComponentDescriptor<br/>list_array: ListArray"]
    
    style Chunk fill:none
    style RowIds fill:none
    style Timelines fill:none
    style Components fill:none
```

**Diagram: Chunk Internal Structure**

| Field | Type | Description |
|-------|------|-------------|
| `id` | `ChunkId` | Unique identifier for this chunk |
| `entity_path` | `EntityPath` | The entity this chunk belongs to |
| `row_ids` | `RowId` column | 128-bit unique row identifiers |
| `timelines` | `IntMap<TimelineName, TimeColumn>` | Time data for each timeline |
| `components` | `ChunkComponents` | Sparse component columns (Arrow ListArrays) |

**Key characteristics:**
- **Arrow-native**: All data stored as Arrow arrays for zero-copy operations. [crates/store/re_chunk/src/chunk.rs:209-215]()
- **Sparse components**: Not every row has data for every component. `ChunkComponents` maps `ComponentIdentifier` to `SerializedComponentColumn`. [crates/store/re_chunk/src/chunk.rs:72-74]()
- **Multi-timeline**: Each chunk can have data on multiple timelines simultaneously. [crates/store/re_chunk/src/chunk.rs:135-149]()
- **Sortedness**: Chunks track whether their `RowId`s and time columns are sorted, which enables optimized binary search queries. [crates/store/re_chunk/src/iter.rs:63-79]()
- **Transport**: Chunks can be converted to/from Arrow `RecordBatch` or `re_sorbet::ChunkBatch` for IPC and storage. [crates/store/re_chunk/src/transport.rs:18-27]()

**Sources:** [crates/store/re_chunk/src/chunk.rs:72-164](), [crates/store/re_chunk/src/iter.rs:55-79](), [crates/store/re_chunk/src/transport.rs:18-140]()

---

## Storage Indices

The `ChunkStore` maintains multiple indices to enable efficient queries:

### Index Structure

```mermaid
graph TB
    subgraph "ChunkStore (store.rs) Indices"
        ChunksById["physical_chunks_per_chunk_id<br/>HashMap<ChunkId, Arc<Chunk>>"]
        ChunksByRowId["physical_chunk_ids_per_min_row_id<br/>BTreeMap<RowId, ChunkId>"]
        
        StaticIndex["static_chunk_ids_per_entity<br/>IntMap<EntityPath,<br/>  IntMap<ComponentIdentifier, ChunkId>>"]
        
        TemporalIndexPerComp["temporal_chunk_ids_per_entity_per_component<br/>IntMap<EntityPath,<br/>  IntMap<TimelineName,<br/>    IntMap<ComponentIdentifier, ChunkIdSetPerTime>>>"]
        
        TemporalIndexGlobal["temporal_chunk_ids_per_entity<br/>IntMap<EntityPath,<br/>  IntMap<TimelineName, ChunkIdSetPerTime>>"]
    end
    
    subgraph "ChunkIdSetPerTime (store.rs)"
        MaxInterval["max_interval_length: u64"]
        PerStart["per_start_time: BTreeMap<TimeInt, ChunkIdSet>"]
        PerEnd["per_end_time: BTreeMap<TimeInt, ChunkIdSet>"]
    end
    
    TemporalIndexPerComp --> PerStart
    TemporalIndexPerComp --> PerEnd
    TemporalIndexGlobal --> PerStart
    TemporalIndexGlobal --> PerEnd
    
    style ChunksById fill:none
    style StaticIndex fill:none
    style TemporalIndexPerComp fill:none
```

**Diagram: ChunkStore Index Organization**

### Index Types

| Index | Purpose | Query Type |
|-------|---------|------------|
| `physical_chunks_per_chunk_id` | Physical chunk storage | Direct chunk access |
| `physical_chunk_ids_per_min_row_id` | Row ID → Chunk mapping | Lookup by RowId |
| `static_chunk_ids_per_entity` | Static data per component | Static latest-at queries |
| `temporal_chunk_ids_per_entity_per_component` | Temporal data with component granularity | Component-specific range/latest-at |
| `temporal_chunk_ids_per_entity` | Temporal data without component granularity | Entity-level queries |

**Sources:** [crates/store/re_chunk_store/src/writes.rs:30-49](), [crates/store/re_chunk_store/src/query.rs:112-162](), [crates/store/re_chunk_store/src/store.rs:11-13]()

---

## Query APIs

### Latest-At Queries

Latest-at queries return the most recent value for each component at or before a given time.

```mermaid
graph TB
    LatestAtQuery["LatestAtQuery (re_chunk)<br/>timeline: TimelineName<br/>at: TimeInt"]
    
    LatestAtQuery --> Cache["QueryCache::latest_at (latest_at.rs)"]
    Cache --> Store["ChunkStore::latest_at_relevant_chunks"]
    
    Store --> StaticCheck{Static data?}
    StaticCheck -->|Yes| StaticIndex["static_chunk_ids_per_entity"]
    StaticCheck -->|No| TemporalLookup["temporal_chunk_ids_per_entity_per_component"]
    
    TemporalLookup --> FindChunks["Find chunks via per_end_time"]
    FindChunks --> ChunkLatestAt["Chunk::latest_at<br/>Binary search within chunk"]
    
    StaticIndex --> ChunkLatestAt
    
    ChunkLatestAt --> Results["LatestAtResults"]
    
    style Cache fill:none
    style Store fill:none
    style Results fill:none
```

**Diagram: Latest-At Query Flow**

**Query-time clears:**
The query system handles `Clear` components at query time. It recursively checks parents for recursive clears and compares the clear's `RowId` and `TimeInt` against the data index to determine visibility. [crates/store/re_query/src/latest_at.rs:62-150]()

**Sources:** [crates/store/re_query/src/latest_at.rs:37-150](), [crates/store/re_chunk_store/src/query.rs:170-187]()

---

### Dataframe Query API

The Dataframe system allows for SQL-like analytics over stored data, including bulk ingestion and projection. It uses a `QueryExpression` to define view contents, filters, and sampling strategies. `QueryHandle` provides an iterator-like interface for consuming results as Arrow `RecordBatch`es.

For details, see [Dataframe Query API](#4.2).

**Sources:** [crates/store/re_chunk_store/src/dataframe.rs:51-54](), [crates/store/re_chunk_store/src/lib.rs:51-54]()

---

## Query Caching

The `QueryCache` memoizes query results to avoid redundant store access. It is keyed by `QueryCacheKey` which includes `EntityPath`, `TimelineName`, and `ComponentIdentifier`. [crates/store/re_query/src/latest_at.rs:101-103]()

### Invalidation Strategy

The cache uses **lazy invalidation**:
1. `QueryCache` subscribes to `ChunkStoreEvent`s via the `StorageEngine`. [crates/store/re_entity_db/src/entity_db.rs:153-163]()
2. When data is inserted or deleted, affected cache keys are marked dirty.
3. On the next query, the cache entry checks for pending invalidations (`handle_pending_invalidation`) before returning data. [crates/store/re_query/src/latest_at.rs:111-113](), [crates/store/re_query/src/range.rs:60]()

**Sources:** [crates/store/re_query/src/latest_at.rs:108-113](), [crates/store/re_query/src/range.rs:58-62]()

---

## Virtual Data and Catalog System

Rerun supports remote dataset management via the **Catalog System**. This includes tracking chunks that exist on a remote server (e.g., via REDAP) but are not yet loaded into local memory. Chunks can be inserted as "virtual" additions using an `RrdManifest`. [crates/store/re_chunk_store/src/writes.rs:31-35]()

### Chunk Tracking
The store can track missing virtual chunks during queries using `ChunkTrackingMode`. If set to `Report`, queries will populate `missing_virtual` lists in results, allowing the viewer to trigger downloads. [crates/store/re_chunk_store/src/lib.rs:120-133](), [crates/store/re_query/src/range.rs:85-108]()

For details, see [Catalog System](#4.3).

**Sources:** [crates/store/re_chunk_store/src/writes.rs:31-156](), [crates/store/re_query/src/range.rs:85-108]()

---

## Garbage Collection

The `ChunkStore` performs garbage collection (GC) to manage memory usage based on a `GarbageCollectionTarget` and `GarbageCollectionOptions`. [crates/store/re_chunk_store/src/gc.rs:29-41](), [crates/store/re_chunk_store/src/gc.rs:72-117]()

### GC Strategies

1. **Time-based GC**: Removes chunks furthest from a specific `TimelinePoint` using `find_temporal_chunks_furthest_from`. [crates/store/re_chunk_store/src/gc.rs:103-110](), [crates/store/re_chunk_store/src/query.rs:42-81]()
2. **RowId-based GC**: Removes chunks based on their insertion order (`RowId`) if time-based collection is insufficient. [crates/store/re_chunk_store/src/gc.rs:175-178]()
3. **Protection**: Chunks can be protected from GC via `protected_chunks`, `protect_latest` (preserving N latest values), or by being within `protected_time_ranges`. [crates/store/re_chunk_store/src/gc.rs:88-101]()

**Sources:** [crates/store/re_chunk_store/src/gc.rs:163-184](), [crates/store/re_chunk_store/src/query.rs:42-81]()

---

## Configuration

### ChunkStoreConfig

Controls the behavior of the storage engine, including compaction thresholds, splitting behavior, and changelog settings. [crates/store/re_chunk_store/src/store.rs:19-32]()

| Field | Default | Description |
|-------|---------|-------------|
| `enable_changelog` | `true` | Whether to emit `ChunkStoreEvent`s on modification. |
| `chunk_max_bytes` | ~393KiB | Threshold for chunk compaction/splitting. [crates/store/re_chunk_store/src/store.rs:149]() |
| `chunk_max_rows` | 4096 | Maximum rows per temporal chunk. [crates/store/re_chunk_store/src/store.rs:153]() |
| `chunk_max_rows_if_unsorted` | 1024 | Maximum rows for non-time-sorted chunks. [crates/store/re_chunk_store/src/store.rs:155]() |

**Sources:** [crates/store/re_chunk_store/src/store.rs:138-156]()

---

