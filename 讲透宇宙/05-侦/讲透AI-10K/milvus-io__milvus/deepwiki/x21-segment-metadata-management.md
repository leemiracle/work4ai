<!-- source: DeepWiki mcp.deepwiki.com · repo milvus-io/milvus · extra page Segment Metadata Management · fetched 2026-11-19 -->

# Segment Metadata Management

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

</details>



This document describes how DataCoord manages segment metadata, including storage, retrieval, updates, and state tracking. Segment metadata includes information about segment states, binlog paths, row counts, timestamps, and various operational flags that govern segment lifecycle.

For information about segment lifecycle states and transitions, see [Segment Lifecycle](#6.1). For details on how segments are allocated and flushed, see [Segment Allocation and Flushing](#2.3.4). For compaction-related metadata operations, see [Compaction System](#2.3.2).

## Overview

DataCoord's segment metadata management provides a centralized system for tracking all segment-related information across the cluster. The metadata layer maintains both in-memory and persistent representations of segments, supporting high-throughput updates while ensuring durability through a catalog abstraction. The system handles metadata for segments across all lifecycle states (growing, sealed, flushed, dropped) and coordinates with DataNodes and QueryNodes through gRPC service calls.

Sources: [internal/datacoord/meta.go:17-65](), [internal/datacoord/server.go:103-170]()

## Core Components

### Meta Structure

The `meta` struct serves as the central metadata manager, coordinating between in-memory caches and persistent storage. It manages segments, collections, channel checkpoints, and specialized metadata for indexing and snapshots.

Title: DataCoord Meta Structure
```mermaid
graph TB
    subgraph "Meta_Structure_[internal/datacoord/meta.go]"
        meta["meta"]
        catalog["catalog<br/>metastore.DataCoordCatalog"]
        collections["collections<br/>ConcurrentMap[UniqueID, collectionInfo]"]
        segments["segments<br/>*SegmentsInfo"]
        channelCPs["channelCPs<br/>*channelCPs"]
        indexMeta["indexMeta<br/>*indexMeta"]
        analyzeMeta["analyzeMeta<br/>*analyzeMeta"]
        partitionStatsMeta["partitionStatsMeta<br/>*partitionStatsMeta"]
        compactionTaskMeta["compactionTaskMeta<br/>*compactionTaskMeta"]
        snapshotMeta["snapshotMeta<br/>*snapshotMeta"]
    end
    
    meta --> catalog
    meta --> collections
    meta --> segments
    meta --> channelCPs
    meta --> indexMeta
    meta --> analyzeMeta
    meta --> partitionStatsMeta
    meta --> compactionTaskMeta
    meta --> snapshotMeta
    
    catalog --> etcdKV["MetaKv_(etcd/TiKV)"]
    segments --> SegMap["segments_map[UniqueID]*SegmentInfo"]
```

**Meta Component Responsibilities:**

| Component | Purpose | Key Fields |
|-----------|---------|------------|
| `catalog` | Persistence layer for segment metadata | [internal/datacoord/meta.go:94]() |
| `collections` | Collection-level metadata cache | [internal/datacoord/meta.go:96]() |
| `segments` | In-memory segment metadata with RW locks | [internal/datacoord/meta.go:98]() |
| `channelCPs` | Channel checkpoint tracking (MsgPosition) | [internal/datacoord/meta.go:105]() |
| `indexMeta` | Index metadata and segment building tasks | [internal/datacoord/meta.go:108]() |
| `partitionStatsMeta` | Partition statistics version tracking | [internal/datacoord/meta.go:110]() |
| `compactionTaskMeta` | Active compaction task tracking | [internal/datacoord/meta.go:111]() |
| `snapshotMeta` | Collection snapshot metadata | [internal/datacoord/meta.go:117]() |

Sources: [internal/datacoord/meta.go:93-118]()

### Segment Information Structure

Each segment is represented by a `SegmentInfo` wrapper around the protobuf `datapb.SegmentInfo`. This structure tracks the physical location of data (binlogs) and the logical state within the stream (checkpoints).

Title: SegmentInfo Code Entity Map
```mermaid
graph TB
    subgraph "SegmentInfo_[internal/datacoord/segment_info.go]"
        SegmentInfo["SegmentInfo_Struct"]
        
        subgraph "datapb.SegmentInfo_Fields"
            Core["ID, CollectionID, PartitionID<br/>State, Level, NumOfRows"]
            Logs["Binlogs, Statslogs, Deltalogs"]
            Pos["StartPosition, DmlPosition"]
        end
        
        subgraph "Extended_Metadata"
            Compaction["IsCompacting, CompactedFrom"]
            Importing["IsImporting"]
            Versions["StorageVersion, PartitionStatsVersion"]
        end
    end
    
    SegmentInfo --> Core
    SegmentInfo --> Logs
    SegmentInfo --> Pos
    SegmentInfo --> Compaction
    SegmentInfo --> Importing
    SegmentInfo --> Versions
```

**Key Segment Metadata Fields:**

| Field Category | Fields | Purpose |
|----------------|--------|---------|
| Identity | `ID`, `CollectionID`, `PartitionID`, `InsertChannel` | Segment identification |
| State | `State`, `Level`, `IsCompacting`, `IsImporting` | Lifecycle and visibility |
| Data | `NumOfRows`, `Binlogs`, `Deltalogs`, `Statslogs` | Data content tracking |
| Position | `StartPosition`, `DmlPosition` | Stream position tracking |
| Versioning | `StorageVersion`, `PartitionStatsVersion` | Schema and stats versioning |

Sources: [internal/datacoord/meta.go:167-177](), [pkg/v3/proto/datapb/data_coord.pb.go]()

## Metadata Operations

### Update Operators Pattern

DataCoord uses an "Operator Pattern" to ensure atomic and consistent updates to segment metadata. Instead of direct field manipulation, callers provide a list of `UpdateOperator` functions that are applied to a cloned version of the metadata.

Title: Metadata Update Flow
```mermaid
sequenceDiagram
    participant S as Server/Coordinator
    participant M as meta.UpdateSegmentsInfo
    participant P as updateSegmentPack
    participant C as DataCoordCatalog
    participant Mem as SegmentsInfo

    S->>M: UpdateSegmentsInfo(ctx, operators...)
    M->>M: segMu.Lock()
    M->>P: NewPack(meta, segments)
    loop For each Operator
        P->>P: Apply Operator (e.g., UpdateStatusOperator)
    end
    P->>P: Validate()
    M->>C: AlterSegments(updatedSegments)
    alt Success
        M->>Mem: Commit changes to in-memory map
        M->>M: Update Metrics (segMetricMutation)
    else Failure
        M->>M: Rollback/Error
    end
    M->>M: segMu.Unlock()
```

**Common Update Operators:**

| Operator | Purpose | Source |
|----------|---------|--------|
| `UpdateStatusOperator` | Transitions segment state (e.g., Growing -> Sealed) | [internal/datacoord/meta.go:954-976]() |
| `AddBinlogsOperator` | Appends new binlog paths after a flush or compaction | [internal/datacoord/meta.go:1091-1128]() |
| `UpdateCheckPointOperator` | Updates the DML position checkpoint for a segment | [internal/datacoord/meta.go:1158-1168]() |
| `SetStorageVersion` | Updates the storage format version for the segment | [internal/datacoord/meta.go:979-997]() |
| `UpdateCompactedOperator` | Marks a segment as having been compacted | [internal/datacoord/meta.go:999-1010]() |

Sources: [internal/datacoord/meta.go:1169-1290](), [internal/datacoord/meta.go:913-1168]()

### Channel Checkpoint Management

Channel checkpoints (`channelCPs`) are critical for recovery. They store the `MsgPosition` for each virtual channel, representing the point from which a DataNode should start consuming messages.

*   **Update Mechanism**: Checkpoints are updated via `UpdateChannelCheckpoint` when segments are flushed or binlogs are saved. [internal/datacoord/meta.go:1608-1648]()
*   **Storage**: Persisted in the catalog under the channel checkpoint prefix. [internal/datacoord/meta.go:140-155]()
*   **Wait Condition**: The system uses a `ContextCond` to allow components to wait for a specific checkpoint to be reached. [internal/datacoord/meta.go:153]()

Sources: [internal/datacoord/meta.go:140-155](), [internal/datacoord/meta.go:1608-1648]()

## Index Metadata Management

The `indexMeta` component tracks the state of vector and scalar indexes for every segment. It maps `BuildID` (the task ID) to `SegmentIndex` metadata.

Title: Index Metadata Relationships
```mermaid
graph LR
    subgraph "Index_Meta_Space"
        IM["indexMeta"]
        IdxMap["indexes: map[CollID]map[IdxID]*model.Index"]
        SegIdxMap["segmentIndexes: map[SegID]map[IdxID]*model.SegmentIndex"]
        BuildInfo["segmentBuildInfo: map[BuildID]*model.SegmentIndex"]
    end
    
    IM --> IdxMap
    IM --> SegIdxMap
    IM --> BuildInfo
    
    BuildInfo -.->|Tracks| State["IndexState:<br/>Unissued/InProgress/Finished/Failed"]
```

*   **Task Tracking**: Uses a `segmentBuildInfo` structure which includes an LRU cache for `IndexTaskStats` to prevent memory bloat while allowing status queries. [internal/datacoord/index_meta.go:107-124]()
*   **Persistence**: Index definitions and segment-index mappings are stored in the catalog. [internal/datacoord/index_meta.go:161-175]()
*   **Parallel Loading**: During DataCoord startup, indexes are reloaded from KV in parallel using `errgroup`. [internal/datacoord/index_meta.go:178-200]()

Sources: [internal/datacoord/index_meta.go:73-89](), [internal/datacoord/index_meta.go:107-124]()

## KV Catalog Persistence Layer

The `Catalog` implements the `DataCoordCatalog` interface, providing a persistent layer for metadata using a Key-Value store (etcd or TiKV).

*   **Prefix-based Storage**: Segments are stored with keys prefixed by collection ID, allowing efficient listing and range queries. [internal/metastore/kv/datacoord/kv_catalog.go:150-156]()
*   **Binlog Handling**: Binlogs (Insert, Delta, Stats, BM25) are stored separately from the main segment metadata and joined during the `ListSegments` operation. [internal/metastore/kv/datacoord/kv_catalog.go:68-111]()
*   **Path Restoration**: During loading, the catalog restores full object storage paths for binlogs to ensure compatibility across different storage configurations. [internal/metastore/kv/datacoord/kv_catalog.go:137-144]()

Sources: [internal/metastore/kv/datacoord/kv_catalog.go:50-65](), [internal/metastore/kv/datacoord/kv_catalog.go:68-111]()

## Garbage Collection (GC)

The `garbageCollector` is responsible for cleaning up physical files in object storage (MinIO/S3) that are no longer referenced by metadata.

*   **Recycle Unused Binlogs**: Scans object storage and compares files against the `meta` registry. Files older than `missingTolerance` without a metadata entry are deleted. [internal/datacoord/garbage_collector.go:459-616]()
*   **Recycle Dropped Segments**: When a segment is marked as `Dropped`, the GC waits for `dropTolerance` before removing its associated binlogs and metadata. [internal/datacoord/garbage_collector.go:378-430]()
*   **Throttling**: The GC monitors system CPU usage via `SystemMetricsListener` and slows down (reduces concurrency) if usage exceeds thresholds. [internal/datacoord/garbage_collector.go:191-213]()

Sources: [internal/datacoord/garbage_collector.go:67-84](), [internal/datacoord/garbage_collector.go:191-213](), [internal/datacoord/garbage_collector.go:459-616]()

## Snapshot Management

DataCoord supports collection-level snapshots for backup and recovery. The `snapshotMeta` tracks the lifecycle of these snapshots.

*   **Snapshot Tracking**: Tracks snapshot metadata and ensures segments included in a snapshot are protected from garbage collection. [internal/datacoord/meta.go:117]()
*   **Catalog Integration**: Snapshots are persisted in the KV store via the `SaveSnapshot` and `ListSnapshots` catalog methods. [internal/metastore/kv/datacoord/kv_catalog.go:108]()

Sources: [internal/datacoord/meta.go:117](), [internal/metastore/kv/datacoord/kv_catalog.go:108]()

---

