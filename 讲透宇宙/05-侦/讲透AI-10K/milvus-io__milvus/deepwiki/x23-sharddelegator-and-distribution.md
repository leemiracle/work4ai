<!-- source: DeepWiki mcp.deepwiki.com · repo milvus-io/milvus · extra page ShardDelegator and Distribution · fetched 2026-11-19 -->

# ShardDelegator and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/querynodev2/delegator/delegator.go](internal/querynodev2/delegator/delegator.go)
- [internal/querynodev2/delegator/delegator_data.go](internal/querynodev2/delegator/delegator_data.go)
- [internal/querynodev2/delegator/delegator_data_test.go](internal/querynodev2/delegator/delegator_data_test.go)
- [internal/querynodev2/delegator/delegator_test.go](internal/querynodev2/delegator/delegator_test.go)
- [internal/querynodev2/delegator/distribution.go](internal/querynodev2/delegator/distribution.go)
- [internal/querynodev2/delegator/distribution_test.go](internal/querynodev2/delegator/distribution_test.go)
- [internal/querynodev2/delegator/idf_oracle.go](internal/querynodev2/delegator/idf_oracle.go)
- [internal/querynodev2/delegator/idf_oracle_test.go](internal/querynodev2/delegator/idf_oracle_test.go)
- [internal/querynodev2/delegator/mock_delegator.go](internal/querynodev2/delegator/mock_delegator.go)
- [internal/querynodev2/handlers.go](internal/querynodev2/handlers.go)
- [internal/querynodev2/segments/reducer.go](internal/querynodev2/segments/reducer.go)
- [internal/querynodev2/segments/result.go](internal/querynodev2/segments/result.go)
- [internal/querynodev2/segments/result_test.go](internal/querynodev2/segments/result_test.go)
- [internal/querynodev2/services.go](internal/querynodev2/services.go)
- [internal/querynodev2/services_test.go](internal/querynodev2/services_test.go)
- [internal/storage/stats.go](internal/storage/stats.go)
- [internal/storage/stats_test.go](internal/storage/stats_test.go)
- [internal/util/fileresource/manager.go](internal/util/fileresource/manager.go)
- [internal/util/fileresource/manager_test.go](internal/util/fileresource/manager_test.go)
- [internal/util/fileresource/util.go](internal/util/fileresource/util.go)

</details>



This page documents the `ShardDelegator` pattern, distribution snapshots, version management, `channelQueryView`, `IDFOracle` for BM25 full-text search, and growing flush source coordination within the Milvus QueryNode component.

---

## Overview and Purpose

The `ShardDelegator` (`shardDelegator`) is the central coordinator for a single DML channel (shard) within a QueryNode. Each delegator instance:
- **Routes and executes** search (`Search`) and query (`Query`, `QueryStream`) requests across local and remote worker nodes [internal/querynodev2/delegator/delegator.go:80-92]().
- **Tracks segment distribution** via the `distribution` subsystem, maintaining point-in-time snapshots for lock-free concurrent reads [internal/querynodev2/delegator/distribution.go:109-136]().
- **Manages streaming data mutations** by processing insert (`ProcessInsert`) and delete (`ProcessDelete`, `ProcessDeleteBatches`) operations [internal/querynodev2/delegator/delegator.go:94-96]().
- **Enforces consistency and versioning** through target version synchronization (`SyncTargetVersion`) with QueryCoord [internal/querynodev2/delegator/delegator.go:101]().
- **Coordinates BM25 term frequency statistics** using the `IDFOracle` (`idfOracle`) [internal/querynodev2/delegator/delegator.go:161-162]().

Sources: [internal/querynodev2/delegator/delegator.go:17-123](), [internal/querynodev2/delegator/distribution.go:17-76]()

---

## Architecture Overview

```mermaid
graph TB
    subgraph "QueryNode Service Layer"
        QueryNodeSvc["QueryNode<br/>(services.go)"]
    end
    
    subgraph "ShardDelegator Subsystem"
        SD["shardDelegator<br/>(delegator.go:145)"]
        Dist["distribution<br/>(distribution.go:109)"]
        QueryView["channelQueryView<br/>(distribution.go:66)"]
        IDF["IDFOracle<br/>(idf_oracle.go:55)"]
        DelBuf["DeleteBuffer<br/>(deletebuffer.go)"]
    end
    
    subgraph "Execution and Storage"
        WorkerMgr["cluster.Manager<br/>(workerManager)"]
        SegMgr["segments.SegmentManager<br/>(segmentManager)"]
        Loader["segments.Loader<br/>(loader)"]
    end
    
    QueryNodeSvc -->|"WatchDmChannels<br/>Search/Query"| SD
    SD -->|"manages"| Dist
    SD -->|"reads view"| QueryView
    SD -->|"computes BM25"| IDF
    SD -->|"buffers deletes"| DelBuf
    
    Dist -->|"snapshot queries"| WorkerMgr
    SD -->|"local growing"| SegMgr
    SD -->|"load info"| Loader
```

**Figure 1: ShardDelegator and Distribution Architecture**

This diagram illustrates how the `shardDelegator` interacts with the `distribution` module, `channelQueryView`, `IDFOracle`, and worker cluster managers to process incoming requests.

Sources: [internal/querynodev2/delegator/delegator.go:128-174](), [internal/querynodev2/delegator/distribution.go:66-136]()

---

## ShardDelegator Interface and Structure

### Interface Definition

The `ShardDelegator` interface defines the core contract for shard-level data management and query routing.

```mermaid
classDiagram
    class ShardDelegator {
        <<interface>>
        +Collection() int64
        +Version() int64
        +GetSegmentInfo(readable bool)
        +SyncDistribution(ctx, entries)
        +Search(ctx, req) results
        +Query(ctx, req) results
        +ProcessInsert(insertRecords)
        +ProcessDelete(deleteData, ts)
        +LoadGrowing(ctx, infos, version)
        +LoadL0(ctx, infos, version)
        +SyncTargetVersion(action, partitions)
        +GetChannelQueryView() *channelQueryView
        +Serviceable() bool
        +Start()
        +Close()
    }
    
    class shardDelegator {
        -collectionID int64
        -replicaID int64
        -vchannelName string
        -version int64
        -collection *segments.Collection
        -distribution *distribution
        -idfOracle atomic.Pointer[idfOracleHolder]
        -segmentManager segments.SegmentManager
        -deleteBuffer deletebuffer.DeleteBuffer
        -loader segments.Loader
        -latestTsafe *atomic.Uint64
    }
    
    ShardDelegator <|.. shardDelegator : implements
```

**Figure 2: ShardDelegator Code Entity Relationship**

The `shardDelegator` struct implements the `ShardDelegator` interface, aggregating collection metadata, segment managers, distribution views, and delete buffers.

Sources: [internal/querynodev2/delegator/delegator.go:79-123](), [internal/querynodev2/delegator/delegator.go:145-174]()

### Key Fields

| Field | Type | Purpose |
|-------|------|---------|
| `collectionID` | int64 | Identifies the parent collection |
| `vchannelName` | string | Virtual channel name assigned to this shard |
| `version` | int64 | Current version of the shard delegator |
| `distribution` | `*distribution` | Tracks segment hosting across cluster worker nodes |
| `idfOracle` | `atomic.Pointer[idfOracleHolder]` | Manages BM25 term frequency statistics |
| `deleteBuffer` | `deletebuffer.DeleteBuffer` | Buffers incoming streaming delete mutations |
| `segmentManager` | `segments.SegmentManager` | Registry for local growing and sealed segments |
| `loader` | `segments.Loader` | Pipeline for loading segments from remote storage |
| `latestTsafe` | `*atomic.Uint64` | Latest synchronized time tick for MVCC evaluation |

Sources: [internal/querynodev2/delegator/delegator.go:145-174]()

---

## Distribution System and Snapshots

The `distribution` struct tracks active growing and sealed segments across the cluster and generates immutable `snapshot` instances for lock-free read operations.

### Snapshot Lifecycle and Data Flow

```mermaid
graph TB
    subgraph "Mutation Source"
        SyncDist["SyncDistribution<br/>(delegator.go)"]
        AddGrowing["AddGrowing<br/>(distribution.go)"]
    end
    
    subgraph "Distribution State"
        Dist["distribution struct<br/>(distribution.go:109)"]
        GrowingMap["growingSegments<br/>map[UniqueID]SegmentEntry"]
        SealedMap["sealedSegments<br/>map[UniqueID]SegmentEntry"]
        SnapshotMap["snapshots<br/>ConcurrentMap[int64, *snapshot]"]
        CurrentPtr["current<br/>atomic.Pointer[snapshot]"]
    end
    
    subgraph "Query Execution"
        PinReadable["PinReadableSegments<br/>(distribution.go:175)"]
        Snapshot["snapshot<br/>(immutable read view)"]
    end
    
    SyncDist -->|"updates"| SealedMap
    AddGrowing -->|"updates"| GrowingMap
    SealedMap -->|"triggers genSnapshot()"| Dist
    GrowingMap -->|"triggers genSnapshot()"| Dist
    Dist -->|"stores"| SnapshotMap
    Dist -->|"publishes"| CurrentPtr
    CurrentPtr -->|"reads from"| PinReadable
    PinReadable -->|"references"| Snapshot
```

**Figure 3: Distribution Snapshot Data Flow**

When distribution entries or growing segments change, `distribution.genSnapshot()` builds an immutable `snapshot` and atomically swaps the `current` pointer, allowing search and query routines to pin readable segments without holding global write locks.

Sources: [internal/querynodev2/delegator/distribution.go:109-166](), [internal/querynodev2/delegator/distribution.go:175-200]()

### SegmentEntry and Target Versions

Each segment is wrapped in a `SegmentEntry` containing tracking metadata and candidate index references:

| Field | Type | Description |
|-------|------|-------------|
| `NodeID` | int64 | Worker node hosting the segment |
| `SegmentID` | UniqueID | Unique identifier of the segment |
| `PartitionID` | UniqueID | Partition owning the segment |
| `Version` | int64 | Version when loaded |
| `TargetVersion` | int64 | Target version synchronized by QueryCoord |
| `Candidate` | `pkoracle.Candidate` | `BloomFilterSet` for sealed segments or `LocalSegment` for growing segments |

**Target Version Constants:**
- `unreadableTargetVersion` (`-2`): Loaded by worker but not yet synchronized by QueryCoord [internal/querynodev2/delegator/distribution.go:47]().
- `redundantTargetVersion` (`-1`): Growing segment no longer present in target definitions [internal/querynodev2/delegator/distribution.go:44]().
- `initialTargetVersion` (`0`): Default state for growing segments consumed from DML channels [internal/querynodev2/delegator/distribution.go:41]().

Sources: [internal/querynodev2/delegator/distribution.go:136-151]()

---

## channelQueryView and Version Management

The `channelQueryView` defines the expected segment state for search and query operations as dictated by QueryCoord targets.

### Key Fields and Serviceability

| Field | Type | Purpose |
|-------|------|---------|
| `growingSegments` | `typeutil.UniqueSet` | Set of growing segment IDs expected in the query view [internal/querynodev2/delegator/distribution.go:67]() |
| `sealedSegmentRowCount` | `map[int64]int64` | Mapping of sealed segment IDs to their expected row counts [internal/querynodev2/delegator/distribution.go:68]() |
| `partitions` | `typeutil.UniqueSet` | Active partition IDs included in the view [internal/querynodev2/delegator/distribution.go:69]() |
| `version` | int64 | Target version matching QueryCoord [internal/querynodev2/delegator/distribution.go:70]() |
| `loadedRatio` | `*atomic.Float64` | Proportion of loaded data relative to target (serviceable if `1.0`) [internal/querynodev2/delegator/distribution.go:72]() |
| `syncedByCoord` | bool | Flag indicating whether QueryCoord has completed synchronization [internal/querynodev2/delegator/distribution.go:75]() |

A delegator is considered `Serviceable()` only when `loadedRatio >= 1.0` and `syncedByCoord` is true [internal/querynodev2/delegator/distribution.go:92-101]().

Sources: [internal/querynodev2/delegator/distribution.go:66-101]()

---

## IDFOracle for BM25

The `IDFOracle` (`IDFOracle` interface) manages BM25 term frequencies and Inverse Document Frequency calculations for full-text search fields.

### Key Methods and Responsibilities

- **`LoadSealed` / `LoadSealedForReopen`**: Downloads BM25 statistics binlogs from remote storage (`storage.ChunkManager`) for sealed segments, parses them, and registers them into the oracle [internal/querynodev2/delegator/idf_oracle.go:67-68]().
- **`UpdateGrowing` / `RegisterGrowing`**: Updates term frequency counters as new text data is inserted into growing segments [internal/querynodev2/delegator/idf_oracle.go:59-63]().
- **`BuildIDF`**: Computes sparse float array IDF vectors for query text tokens based on current segment statistics [internal/querynodev2/delegator/idf_oracle.go:71]().
- **`SyncFunctions`**: Validates and updates BM25 function schemas upon schema evolution [internal/querynodev2/delegator/idf_oracle.go:69]().

Sources: [internal/querynodev2/delegator/idf_oracle.go:55-77]()

---

## Data Mutation Processing and Growing Flush Source Coordination

### Insert Processing Flow

When insert requests arrive via `ProcessInsert`, the delegator:
1. Resolves or instantiates a growing segment using `segments.NewSegment` [internal/querynodev2/delegator/delegator_data.go:167-188]().
2. Invokes `growing.Insert` to append row IDs, timestamps, and column data [internal/querynodev2/delegator/delegator_data.go:198]() (refer to [internal/querynodev2/delegator/delegator_data.go:160-200]()).
3. Updates distribution state and registers growing segment stats with the `IDFOracle` if BM25 fields are present.

Sources: [internal/querynodev2/delegator/delegator_data.go:160-218]()

### Growing Flush Source Coordination

Milvus coordinates data flushing between QueryNode and DataNode for growing segments:
- The `EnableGrowingSourceFlush` configuration option dictates whether flushing growing segments delegates to DataNode storage sources.
- Segments tracked through `QueryNode` manage write buffers (`deletebuffer.DeleteBuffer`) to buffer delete mutations prior to persistence [internal/querynodev2/delegator/delegator.go:167]().

Sources: [internal/querynodev2/delegator/delegator.go:165-168](), [internal/querynodev2/delegator/delegator_test.go:107-110]()

---

## Segment Loading Handlers

QueryNode dispatches segment loading tasks through specific handler utilities during `WatchDmChannels` or `LoadSegments` requests:
- **`loadL0Segments`**: Extracts Level 0 (delete-only) segment metadata from watch requests and invokes `delegator.LoadL0` [internal/querynodev2/handlers.go:46-73]().
- **`loadGrowingSegments`**: Identifies unflushed segments with valid binlogs or manifest paths and invokes `delegator.LoadGrowing` [internal/querynodev2/handlers.go:75-114]().
- **`reopenSegments`**: Reloads sealed segments with updated delta logs or index parameters through `loader.ReopenSegments` [internal/querynodev2/handlers.go:147-160]().

Sources: [internal/querynodev2/handlers.go:46-160]()

---

