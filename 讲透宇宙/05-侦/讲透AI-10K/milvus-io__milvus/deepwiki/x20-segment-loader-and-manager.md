<!-- source: DeepWiki mcp.deepwiki.com · repo milvus-io/milvus · extra page Segment Loader and Manager · fetched 2026-11-19 -->

# Segment Loader and Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/core/src/storage/ThreadPool.cpp](internal/core/src/storage/ThreadPool.cpp)
- [internal/core/src/storage/ThreadPool.h](internal/core/src/storage/ThreadPool.h)
- [internal/core/src/storage/ThreadPoolTest.cpp](internal/core/src/storage/ThreadPoolTest.cpp)
- [internal/core/src/storage/ThreadPools.cpp](internal/core/src/storage/ThreadPools.cpp)
- [internal/core/src/storage/ThreadPools.h](internal/core/src/storage/ThreadPools.h)
- [internal/datanode/pool_stats.go](internal/datanode/pool_stats.go)
- [internal/querynodev2/segments/manager.go](internal/querynodev2/segments/manager.go)
- [internal/querynodev2/segments/manager_test.go](internal/querynodev2/segments/manager_test.go)
- [internal/querynodev2/segments/mock_segment.go](internal/querynodev2/segments/mock_segment.go)
- [internal/querynodev2/segments/mock_segment_manager.go](internal/querynodev2/segments/mock_segment_manager.go)
- [internal/querynodev2/segments/pool.go](internal/querynodev2/segments/pool.go)
- [internal/querynodev2/segments/pool_test.go](internal/querynodev2/segments/pool_test.go)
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
- [pkg/util/conc/options.go](pkg/util/conc/options.go)
- [pkg/util/conc/pool.go](pkg/util/conc/pool.go)
- [pkg/util/conc/pool_test.go](pkg/util/conc/pool_test.go)
- [pkg/util/metautil/channel.go](pkg/util/metautil/channel.go)

</details>



This document details the segment loading pipeline, resource management (OOM protection), disk caching, bloom filter loading, and the `SegmentManager` registry within the QueryNode component of Milvus.

---

## Overview

The segment loading system is responsible for bringing segment data, vector indexes, statistics, and delta logs from remote object storage into QueryNode memory. It ensures robust execution via resource estimation, concurrency limits, and memory reservations.

Sources: [internal/querynodev2/segments/segment_loader.go:78-97](), [internal/querynodev2/segments/manager.go:70-76]()

---

## Architecture and Entity Mapping

The following diagram maps the high-level segment loading and management concepts to their concrete code entities in the Milvus repository.

```mermaid
graph TB
    subgraph "Go Code Space"
        MGR["Manager (segments.Manager)"]
        LDR["segmentLoader (segments.segmentLoader)"]
        SEG["Segment (segments.Segment)"]
        LOC["LocalSegment (segments.LocalSegment)"]
        L0S["L0Segment (segments.L0Segment)"]
    end

    subgraph "C++ Segcore Space"
        CLDR["load_index_c.cpp"]
        CSEG["CSegmentInterface"]
        CMGR["cachinglayer::Manager"]
    end

    subgraph "Storage"
        OBJ["Object Storage (storage.ChunkManager)"]
    end

    MGR -->|"contains"| LDR
    LDR -->|"spawns"| SEG
    SEG --- LOC
    SEG --- L0S
    LDR -->|"FFI / CGO"| CLDR
    CLDR -->|"Resource Management"| CMGR
    LDR -->|"Fetch Data"| OBJ
```

**Key Code Entities:**

| Component | Purpose | Code Location |
|-----------|---------|---------------|
| `Loader` | Interface defining loading operations (`Load`, `LoadDeltaLogs`, `ReopenSegments`). | [internal/querynodev2/segments/segment_loader.go:78-97]() |
| `segmentLoader` | Concrete implementation of the `Loader` interface. | [internal/querynodev2/segments/segment_loader.go:187-196]() |
| `SegmentManager` | Registry interface tracking segments by ID and type. | [internal/querynodev2/segments/manager.go:92-136]() |
| `ResourceEstimate` | Struct capturing peak and final memory/disk cost calculations. | [internal/querynodev2/segments/segment_loader.go:99-105]() |
| `L0Segment` | Specialized segment type handling delete records only. | [internal/querynodev2/segments/segment_interface.go:49-52]() |

Sources: [internal/querynodev2/segments/segment_loader.go:78-115](), [internal/querynodev2/segments/manager.go:92-136](), [internal/querynodev2/segments/segment_interface.go:49-52]()

---

## Segment Loading Pipeline and Resource Management

The loading pipeline executes through `segmentLoader.Load` and `segmentLoader.LoadDeltaLogs`, interacting with C++ components via CGO to enforce memory quotas and prevent Out-Of-Memory (OOM) conditions.

```mermaid
sequenceDiagram
    participant Go as "segmentLoader"
    participant CGO as "CGO Bridge"
    participant Cpp as "load_index_c.cpp"
    participant Cache as "cachinglayer::Manager"

    Go->>Go: "GetResourceEstimate()"
    Go->>CGO: "TryReserveLoadingResourceWithTimeout()"
    CGO->>Cpp: "TryReserveLoadingResourceWithTimeout()"
    Cpp->>Cache: "ReserveLoadingResourceWithTimeout()"
    Cache-->>Go: "Resource Reserved"
    
    Go->>Go: "LoadFieldData / LoadIndex"
    Go->>CGO: "ReleaseLoadingResource()"
```

### Resource Management and OOM Protection
- **Disk Memory Ratios:** Disk-backed structures factor in ratios such as `UsedDiskMemoryRatio` (`4`) and `UsedDiskMemoryRatioAisaq` (`64`) to estimate memory overhead.
- **Resource Estimation:** `GetResourceEstimate` converts C++ `LoadResourceRequest` structures into Go `ResourceEstimate` instances tracking `MaxMemoryCost`, `MaxDiskCost`, `FinalMemoryCost`, and `FinalDiskCost`.
- **Global Caching Layer:** `cachinglayer::Manager` acts as the C++ subsystem regulating concurrent loading memory footprints.

Sources: [internal/querynodev2/segments/segment_loader.go:71-115](), [internal/core/src/segcore/load_index_c.cpp:151-193]()

---

## Segment Manager Registry

The `SegmentManager` interface manages active segments within a QueryNode instance. It is implemented by `segmentManager`, using secondary indices per shard.

### Data Organization
Segments are grouped by their shard (`metautil.Channel`) inside a `secondarySegmentIndex`, which maintains separate concurrent maps for growing and sealed segments.

```mermaid
graph LR
    SM["segmentManager"] --> SI["secondarySegmentIndex"]
    SI --> SL["keyLock (lock.KeyLock)"]
    SI --> CM["shardSegments (typeutil.ConcurrentMap)"]
    CM --> S1["Shard (metautil.Channel)"]
    S1 --> G["growingSegments"]
    S1 --> S["sealedSegments"]
```

### Key Registry Operations
- `Put`: Inserts segments into the manager and increases the corresponding collection's reference count.
- `GetAndPinBy` / `GetAndPin`: Retrieves segments while acquiring read pins to prevent concurrent release.
- `Remove` / `RemoveBy`: Ejects segments from tracking and drops collection references when empty.

Sources: [internal/querynodev2/segments/manager.go:92-174]()

---

## Specialized Loading Logic

### Bloom Filter Loading
- `LoadBloomFilterSet`: Fetches stats logs from remote storage and constructs `pkoracle.BloomFilterSet` instances for efficient primary key existence queries without scanning full segment raw data.

Sources: [internal/querynodev2/segments/segment_loader.go:87-89]()

### Delta Log Loading
- `LoadDeltaLogs`: Loads deletion records (`DeltaData`) from object storage and merges them into active segments under memory-safe execution pools.

Sources: [internal/querynodev2/segments/segment_loader.go:83-85](), [internal/querynodev2/segments/segment_loader_test.go:104-160]()

### L0 Segments and Disk Caching
- **L0 Segments:** Specialized segments containing solely delete records (`datapb.SegmentLevel_L0`), utilized for delete propagation across sealed segments.
- **Mmap and Tiered Storage:** The loader integrates with memory-mapped configurations and tiered eviction settings (`TieredEvictionEnabled`, `TieredEvictableMemoryCacheRatio`) to manage large indexes.

Sources: [internal/querynodev2/segments/segment_loader.go:143-160]()

---

## Summary of Segment Interfaces

The `Segment` interface exposes core inspection and mutation methods across all segment implementations:

| Method | Description | Code Location |
|--------|-------------|---------------|
| `ID()` | Returns the unique segment ID. | [internal/querynodev2/segments/segment.go:122-124]() |
| `Type()` | Returns `SegmentTypeGrowing` or `SegmentTypeSealed`. | [internal/querynodev2/segments/segment.go:150-152]() |
| `Insert()` | Appends incoming insert records to growing segments. | [internal/querynodev2/segments/segment_interface.go:91]() |
| `Delete()` | Applies primary key deletion timestamps. | [internal/querynodev2/segments/segment_interface.go:92]() |
| `Retrieve()` | Executes a retrieval plan against the segment. | [internal/querynodev2/segments/segment_interface.go:123]() |
| `PinIfNotReleased()` / `Unpin()` | Manages reference pins to block garbage collection during queries. | [internal/querynodev2/segments/segment_interface.go:69-72]() |

Sources: [internal/querynodev2/segments/segment.go:122-152](), [internal/querynodev2/segments/segment_interface.go:49-142]()

---

