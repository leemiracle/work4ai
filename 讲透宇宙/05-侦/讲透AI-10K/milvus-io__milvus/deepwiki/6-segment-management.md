<!-- source: DeepWiki mcp.deepwiki.com · repo milvus-io/milvus · page 6 Segment Management · fetched 2026-11-19 -->

# Segment Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/datacoord/handler.go](internal/datacoord/handler.go)
- [internal/datacoord/handler_test.go](internal/datacoord/handler_test.go)
- [internal/datacoord/meta.go](internal/datacoord/meta.go)
- [internal/datacoord/meta_test.go](internal/datacoord/meta_test.go)
- [internal/datacoord/server.go](internal/datacoord/server.go)
- [internal/datacoord/server_test.go](internal/datacoord/server_test.go)
- [internal/datacoord/services.go](internal/datacoord/services.go)
- [internal/datacoord/services_test.go](internal/datacoord/services_test.go)
- [internal/metastore/kv/datacoord/kv_catalog.go](internal/metastore/kv/datacoord/kv_catalog.go)
- [internal/metastore/kv/datacoord/kv_catalog_test.go](internal/metastore/kv/datacoord/kv_catalog_test.go)
- [internal/metastore/kv/datacoord/util.go](internal/metastore/kv/datacoord/util.go)
- [internal/querynodev2/segments/manager.go](internal/querynodev2/segments/manager.go)
- [internal/querynodev2/segments/manager_test.go](internal/querynodev2/segments/manager_test.go)
- [internal/querynodev2/segments/mock_segment.go](internal/querynodev2/segments/mock_segment.go)
- [internal/querynodev2/segments/mock_segment_manager.go](internal/querynodev2/segments/mock_segment_manager.go)
- [internal/querynodev2/segments/retrieve.go](internal/querynodev2/segments/retrieve.go)
- [internal/querynodev2/segments/retrieve_test.go](internal/querynodev2/segments/retrieve_test.go)
- [internal/querynodev2/segments/search.go](internal/querynodev2/segments/search.go)
- [internal/querynodev2/segments/search_test.go](internal/querynodev2/segments/search_test.go)
- [internal/querynodev2/segments/segment.go](internal/querynodev2/segments/segment.go)
- [internal/querynodev2/segments/segment_filter.go](internal/querynodev2/segments/segment_filter.go)
- [internal/querynodev2/segments/segment_interface.go](internal/querynodev2/segments/segment_interface.go)
- [internal/querynodev2/segments/segment_l0.go](internal/querynodev2/segments/segment_l0.go)
- [internal/querynodev2/segments/segment_loader.go](internal/querynodev2/segments/segment_loader.go)
- [internal/querynodev2/segments/segment_loader_test.go](internal/querynodev2/segments/segment_loader_test.go)
- [internal/querynodev2/segments/segment_test.go](internal/querynodev2/segments/segment_test.go)
- [internal/querynodev2/segments/statistics.go](internal/querynodev2/segments/statistics.go)
- [internal/querynodev2/segments/validate.go](internal/querynodev2/segments/validate.go)
- [internal/querynodev2/server_test.go](internal/querynodev2/server_test.go)
- [internal/querynodev2/tasks/query_stream_task.go](internal/querynodev2/tasks/query_stream_task.go)
- [internal/querynodev2/tasks/query_task.go](internal/querynodev2/tasks/query_task.go)
- [internal/querynodev2/tasks/search_task.go](internal/querynodev2/tasks/search_task.go)
- [internal/util/streamrpc/result_cache_size_test.go](internal/util/streamrpc/result_cache_size_test.go)
- [internal/util/streamrpc/streamer.go](internal/util/streamrpc/streamer.go)
- [internal/util/streamrpc/streamer_test.go](internal/util/streamrpc/streamer_test.go)
- [pkg/util/metautil/channel.go](pkg/util/metautil/channel.go)

</details>



This document provides a comprehensive guide to segment lifecycle and state management in Milvus. Segments are the fundamental unit of data organization, transitioning through well-defined states as data is ingested, persisted, indexed, and compacted. Understanding segment management is essential for operating Milvus effectively.

Segments in Milvus exist in different states and levels, managed by `DataCoord` on the coordination side and by `SegmentManager` and `segmentLoader` on `QueryNode` for query execution. The system tracks segment metadata in `meta`, coordinates loading through `segmentLoader`, and maintains in-memory representations via `LocalSegment` and `L0Segment` classes.

**Key Components:**
- `meta` (DataCoord) - Tracks segment metadata, states, and binlog paths. [internal/datacoord/meta.go:90-115]()
- `SegmentManager` (QueryNode) - Manages loaded segments and resource allocation. [internal/querynodev2/segments/manager.go:74-79]()
- `segmentLoader` - Handles loading binlogs and indexes from object storage. [internal/querynodev2/segments/segment_loader.go:183-196]()
- `LocalSegment` - In-memory segment representation wrapping C++ Segcore. [internal/querynodev2/segments/segment.go:101-117]()

Sources: [internal/datacoord/meta.go:90-115](), [internal/querynodev2/segments/segment_loader.go:183-196](), [internal/querynodev2/segments/segment.go:101-117]()

## Segment Architecture Overview

Milvus organizes data into segments, which are managed differently on `DataCoord` (coordination) and `QueryNode` (execution).

### Segment Management Components

```mermaid
graph TB
    subgraph "DataCoord_Coordination_Side"
        meta["meta (internal/datacoord/meta.go)"]
        SegmentsInfo["SegmentsInfo (internal/datacoord/meta.go)"]
        segmentManager["Manager (internal/datacoord/server.go)"]
        catalog["DataCoordCatalog (internal/metastore/kv/datacoord/kv_catalog.go)"]
    end
    
    subgraph "QueryNode_Execution_Side"
        Manager["Manager (internal/querynodev2/segments/manager.go)"]
        SegmentManager["SegmentManager (internal/querynodev2/segments/manager.go)"]
        segmentLoader["segmentLoader (internal/querynodev2/segments/segment_loader.go)"]
    end
    
    subgraph "In_Memory_Entities"
        LocalSegment["LocalSegment (internal/querynodev2/segments/segment.go)"]
        L0Segment["L0Segment (internal/querynodev2/segments/segment_l0.go)"]
        csegment["C.CSegmentInterface (segcore/segment_c.h)"]
    end
    
    meta --> SegmentsInfo
    meta --> segmentManager
    meta --> catalog
    
    Manager --> SegmentManager
    Manager --> segmentLoader
    
    SegmentManager --> LocalSegment
    SegmentManager --> L0Segment
    LocalSegment --> csegment
    L0Segment --> csegment
    
    segmentLoader -.->|"Load()"| LocalSegment
```

Sources: [internal/datacoord/meta.go:90-115](), [internal/querynodev2/segments/segment_loader.go:183-196](), [internal/querynodev2/segments/segment.go:101-117](), [internal/datacoord/server.go:109-110](), [internal/metastore/kv/datacoord/kv_catalog.go:50-56]()

### Segment Components Table

| Component | Location | Purpose | Key Methods |
|-----------|----------|---------|-------------|
| `meta` | DataCoord | Track segment metadata and states | `AddSegment()`, `UpdateSegmentsInfo()` [internal/datacoord/meta.go:68-72]() |
| `SegmentsInfo` | DataCoord | Registry of all segments | `SetSegment()`, `GetSegment()` [internal/datacoord/meta.go:99]() |
| `segmentManager` | DataCoord | Allocate and seal segments | `SealAllSegments()` [internal/datacoord/services.go:138-146]() |
| `segmentLoader` | QueryNode | Load segments from storage | `Load()`, `LoadDeltaLogs()`, `LoadBloomFilterSet()` [internal/querynodev2/segments/segment_loader.go:81-88]() |
| `LocalSegment` | QueryNode | In-memory sealed/growing segment | `Search()`, `Retrieve()` [internal/querynodev2/segments/segment.go:300-301]() |
| `L0Segment` | QueryNode | Delta-only segment for deletes | `Delete()` [internal/querynodev2/segments/segment_l0.go:100]() |

Sources: [internal/datacoord/meta.go:90-115](), [internal/querynodev2/segments/segment_loader.go:81-88](), [internal/datacoord/services.go:138-146](), [internal/querynodev2/segments/segment.go:300-301](), [internal/querynodev2/segments/segment_l0.go:100]()

## Segment Lifecycle

Segments transition through well-defined states managed by `DataCoord`. For a detailed explanation of transitions and garbage collection, see **[Segment Lifecycle](#6.1)**.

### Segment State Machine

```mermaid
stateDiagram-v2
    [*] --> Growing: "DataCoord.AllocSegment()"
    Growing --> Sealed: "Seal trigger (size/time)"
    Sealed --> Flushing: "Flush command"
    Flushing --> Flushed: "SaveBinlogPaths()"
    Flushed --> Dropped: "Collection drop / GC"
    Dropped --> [*]: "GarbageCollector cleanup"

    note right of Growing
        State: SegmentState_Growing
        Accepts: Inserts & Deletes
    end note
    
    note right of Flushed
        State: SegmentState_Flushed
        Storage: MinIO/S3 Binlogs
    end note
```

Sources: [internal/datacoord/services.go:78-115](), [internal/datacoord/meta.go:161-165]()

## Segment Loading on QueryNode

`QueryNode` loads segments from object storage into memory for query execution. For details on the loading pipeline and resource estimation, see **[Segment Loading on QueryNode](#6.2)**.

### Loading Logic
The `segmentLoader` implements resource estimation to prevent OOM. It checks `MaxMemoryCost` and `MaxDiskCost` before proceeding with `Load()`. [internal/querynodev2/segments/segment_loader.go:100-101]()

| Phase | Description | Code Entity |
|-------|-------------|-------------|
| **Estimation** | Calculate memory/disk requirements | `GetResourceEstimate` [internal/querynodev2/segments/segment_loader.go:107-115]() |
| **Allocation** | Reserve logical resources | `requestResource` [internal/querynodev2/segments/segment_loader.go:117-122]() |
| **Execution** | Download and deserialize binlogs | `Load` [internal/querynodev2/segments/segment_loader.go:81-86]() |
| **Lazy Loading** | Load data only on first search | `ReopenSegments` [internal/querynodev2/segments/segment_loader.go:94-97]() |

Sources: [internal/querynodev2/segments/segment_loader.go:117-132](), [internal/querynodev2/segments/segment_loader.go:81-86](), [internal/querynodev2/segments/segment_loader.go:94-97](), [internal/querynodev2/segments/segment_loader.go:107-115]()

## Schema and Field Types

Segments store data according to collection schemas. For a deep dive into dynamic fields and nullable support, see **[Schema and Field Types](#6.3)**.

Milvus supports various `DataType` including scalars (Int, Float, VarChar, JSON) and vectors (FloatVector, BinaryVector, SparseFloatVector). [internal/datacoord/meta.go:172-180]()

- **Dynamic Fields**: Allows storing arbitrary JSON data.
- **Nullable Fields**: Supports null values in scalar fields.
- **Partition Keys**: Optimized data distribution based on field values.

Sources: [internal/datacoord/meta.go:172-180](), [internal/querynodev2/segments/segment.go:43-45]()

## L0 Segments and Delete Propagation

Level 0 (L0) segments are specialized segments that store only delete records. For documentation on how deletes propagate to sealed segments, see **[L0 Segments and Delete Propagation](#6.4)**.

- **L0 Compaction**: Merges small delete logs into L0 segments. [internal/datacoord/handler.go:114-115]()
- **Delete Buffering**: QueryNode maintains a delete buffer for growing segments.
- **Propagation**: Deletes are applied to L1/L2 segments during query execution or compaction.

Sources: [internal/datacoord/handler.go:114-115](), [internal/querynodev2/segments/segment_loader.go:85-86]()

## Metadata Management

`DataCoord` maintains the source of truth for segment locations and states in its `meta` component. [internal/datacoord/meta.go:90-115]()

### Key Metadata Fields
- **Binlogs**: Paths to insert data in object storage. [internal/datacoord/meta.go:185-195]()
- **Statslogs**: Bloom filters and statistics. [internal/datacoord/meta.go:188]()
- **Deltalogs**: Delete record paths. [internal/datacoord/meta.go:186]()
- **Checkpoints**: `DmlPosition` representing the point up to which data is persisted. [internal/datacoord/meta.go:146-147]()

Sources: [internal/datacoord/meta.go:144-147](), [internal/datacoord/services.go:128-131](), [internal/datacoord/meta.go:185-195]()

## Garbage Collection

The `garbageCollector` in `DataCoord` identifies and removes orphaned binlogs and dropped segment data from object storage. [internal/datacoord/server.go:118-119]()

- **Missing Tolerance**: Time to wait before deleting files not found in meta.
- **Drop Tolerance**: Time to wait before deleting files of dropped segments.

Sources: [internal/datacoord/server.go:118-119]()

---

