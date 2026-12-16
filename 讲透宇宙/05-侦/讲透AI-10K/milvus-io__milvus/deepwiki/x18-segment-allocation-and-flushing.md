<!-- source: DeepWiki mcp.deepwiki.com · repo milvus-io/milvus · extra page Segment Allocation and Flushing · fetched 2026-11-19 -->

# Segment Allocation and Flushing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/design-docs/design_docs/20260817-datacoord-segment-manifest-commit.md](docs/design-docs/design_docs/20260817-datacoord-segment-manifest-commit.md)
- [internal/datacoord/copy_segment_checker.go](internal/datacoord/copy_segment_checker.go)
- [internal/datacoord/copy_segment_checker_test.go](internal/datacoord/copy_segment_checker_test.go)
- [internal/datacoord/copy_segment_inspector.go](internal/datacoord/copy_segment_inspector.go)
- [internal/datacoord/copy_segment_inspector_test.go](internal/datacoord/copy_segment_inspector_test.go)
- [internal/datacoord/copy_segment_job.go](internal/datacoord/copy_segment_job.go)
- [internal/datacoord/copy_segment_job_test.go](internal/datacoord/copy_segment_job_test.go)
- [internal/datacoord/copy_segment_meta.go](internal/datacoord/copy_segment_meta.go)
- [internal/datacoord/copy_segment_meta_test.go](internal/datacoord/copy_segment_meta_test.go)
- [internal/datacoord/copy_segment_task.go](internal/datacoord/copy_segment_task.go)
- [internal/datacoord/copy_segment_task_test.go](internal/datacoord/copy_segment_task_test.go)
- [internal/datacoord/ddl_callbacks_batch_update_manifest.go](internal/datacoord/ddl_callbacks_batch_update_manifest.go)
- [internal/datacoord/import_task_import.go](internal/datacoord/import_task_import.go)
- [internal/datacoord/mock_segment_manager.go](internal/datacoord/mock_segment_manager.go)
- [internal/datacoord/segment_allocation_policy.go](internal/datacoord/segment_allocation_policy.go)
- [internal/datacoord/segment_allocation_policy_test.go](internal/datacoord/segment_allocation_policy_test.go)
- [internal/datacoord/segment_manager.go](internal/datacoord/segment_manager.go)
- [internal/datacoord/segment_manager_test.go](internal/datacoord/segment_manager_test.go)
- [internal/datacoord/segment_manifest_commit.go](internal/datacoord/segment_manifest_commit.go)
- [internal/datacoord/segment_manifest_commit_test.go](internal/datacoord/segment_manifest_commit_test.go)
- [internal/datacoord/snapshot_manager.go](internal/datacoord/snapshot_manager.go)

</details>



## Purpose and Scope

This document explains how DataCoord allocates segments to DataNodes/StreamingNodes for data ingestion and how it processes binlog path updates, flushing operations, and the snapshot/restore pipeline. It covers:

- Segment allocation mechanisms (`AssignSegmentID` and `AllocSegment`)
- The `SaveBinlogPaths` operation for binlog path persistence and the segment manifest commit framework (`CommitSegmentManifest`)
- Segment flushing and state transitions
- The Snapshot system for point-in-time collection backups
- The Copy-Segment restore mechanism via `CopySegmentTask` and `copySegmentInspector`
- Special handling for L0 (delete-only) segments and segment allocation policies (`AllocatePolicyL1`, seal policies)

For information about segment metadata structures and storage, see [Segment Metadata Management (2.3.1)](). For information about segment compaction after flushing, see [Compaction System (2.3.2)]().

---

## Segment Allocation Overview

DataCoord manages segment allocation through main API endpoints that serve different ingestion models: traditional DataNode ingestion and streaming node-driven allocation (`AllocNewGrowingSegment`).

### Segment Allocation Data Flow
```mermaid
graph TB
    subgraph "DataNode Space"
    DN["DataNode"]
    end

    subgraph "StreamingNode Space"
    SN["StreamingNode"]
    end

    subgraph "DataCoord Entity Space"
    DC["Server (services.go)"]
    SM["SegmentManager (segment_manager.go)"]
    META["meta (meta.go)"]
    end
    
    DN -->|"AssignSegmentID()"| DC
    SN -->|"AllocSegment()"| DC
    DC -->|"AllocSegment()"| SM
    DC -->|"AllocNewGrowingSegment()"| SM
    SM -->|"AddSegment()"| META
    
    SM -.->|"Returns Allocation"| DC
    DC -.->|"datapb.SegmentIDAssignment"| DN
    DC -.->|"datapb.SegmentInfo"| SN
```
**Sources:** [internal/datacoord/services.go:258-350](), [internal/datacoord/segment_manager.go:88-112]()

### AssignSegmentID (Legacy)

The `AssignSegmentID` method is the traditional allocation API used by DataNodes. It handles batch allocation requests for multiple channels and partitions.

**Request Flow:**
1. **Request Reception**: DataNode sends `AssignSegmentIDRequest` with multiple `SegmentIDRequest` entries [internal/datacoord/services.go:258-262]().
2. **Collection Validation**: DataCoord loads collection schema from the handler [internal/datacoord/services.go:277-281]().
3. **Segment Allocation**: Calls `SegmentManager.AllocSegment()` to allocate rows [internal/datacoord/services.go:285-286]().
4. **Response Building**: Returns `SegmentIDAssignment` with segment IDs, expiration times, and row counts [internal/datacoord/services.go:303-311]().

**Sources:** [internal/datacoord/services.go:258-317](), [internal/datacoord/segment_manager.go:91-92]()

### AllocSegment (StreamingNode)

The `AllocSegment` method is used by StreamingNode for direct segment allocation with pre-assigned segment IDs via `AllocNewGrowingSegmentRequest` [internal/datacoord/segment_manager.go:75-83]().

**Key Characteristics:**
- Allocates a new growing segment immediately via `SegmentManager.AllocNewGrowingSegment()` [internal/datacoord/segment_manager.go:94-95]().
- Returns full `SegmentInfo` describing the growing segment state [internal/datacoord/segment_manager.go:95]().

**Sources:** [internal/datacoord/segment_manager.go:75-112](), [internal/datacoord/segment_manager_test.go:112-180]()

---

## SaveBinlogPaths and Segment Manifest Commit Framework

`SaveBinlogPaths` is the operation where DataNodes report binlog paths, checkpoints, and segment state changes back to DataCoord. For StorageV3 segments, DataCoord utilizes a dedicated segment-scoped manifest commit framework (`CommitSegmentManifest`) to serialize manifest updates and prevent out-of-order writes [docs/design-docs/design_docs/20260817-datacoord-segment-manifest-commit.md:1-137]().

### Request Processing Flow
```mermaid
sequenceDiagram
    participant DN as DataNode
    participant DC as Server (services.go)
    participant SNM as NodeManager (session/node_manager.go)
    participant META as meta (meta.go)
    
    DN->>DC: SaveBinlogPaths(segmentID, binlogs, checkpoint)
    DC->>DC: CheckHealthy()
    DC->>SNM: GetLatestWALLocated(channel)
    SNM-->>DC: nodeID
    
    alt L0 Segment
        DC->>DC: CreateL0Operator()
    else Regular Segment
        DC->>META: GetSegment(segmentID)
        DC->>DC: Build UpdateOperators
    end
    
    DC->>META: UpdateSegmentsInfo(operators)
    
    opt Flushed segment
        DC->>DC: Trigger Index Building (flushCh)
        DC->>DC: Trigger Compaction (compactionTrigger)
    end
    
    DC-->>DN: datapb.Status (Success)
```
**Sources:** [internal/datacoord/services.go:568-722](), [internal/datacoord/segment_manifest_commit.go:105-133]()

### Segment-Scoped Manifest Commit (`CommitSegmentManifest`)

`CommitSegmentManifest` serializes manifest writes per segment using a keyed lock (`segmentManifestLocks`) [internal/datacoord/segment_manifest_commit.go:118-125](). It guarantees that concurrent post-flush async jobs (stats sort, index build, GC, compaction) cannot race or publish stale manifest revisions.

- **Lock Hierarchy**: `segmentManifestLocks[segmentID]` $\rightarrow$ `segMu` $\rightarrow$ `indexMeta.keyLock` [internal/datacoord/segment_manifest_commit.go:106]().
- **Mutation Types**: Supports `ManifestMutationCommitUpdates` (structured packed updates) and `ManifestMutationNoop` (migration adapter for existing pointers) [internal/datacoord/segment_manifest_commit.go:50-59]().

**Sources:** [docs/design-docs/design_docs/20260817-datacoord-segment-manifest-commit.md:94-137](), [internal/datacoord/segment_manifest_commit.go:105-154]()

### L0 Segment Handling

L0 segments are special delete-only segments that store delta logs. When `SegLevel` is `L0`, DataCoord initializes the segment in the meta store as growing with an L0 segment level [internal/datacoord/services.go:618-620]().

**Sources:** [internal/datacoord/services.go:618-620](), [internal/datacoord/segment_manager.go:130-145]()

---

## Flushing Process

Flushing transitions segments from `Growing` to `Sealed` and eventually `Flushed` state, making data persistent and immutable.

### Flush Implementation
The `Flush` RPC ensures that requested segments are sealed. It performs the following:
1. Allocates a sealing timestamp.
2. Invokes `flushCollection` to coordinate sealing across VChannels [internal/datacoord/services.go:93-103]().
3. Retrieves channel checkpoints from `meta` and calls `SegmentManager.SealAllSegments` to seal growing segments [internal/datacoord/segment_manager.go:99-101]().

**Sources:** [internal/datacoord/services.go:78-177](), [internal/datacoord/segment_manager.go:99-101]()

---

## Snapshot System and Point-in-Time Backup

The Snapshot system allows for creating point-in-time backups of collections, supporting copy-segment restore mechanisms.

### Snapshot Metadata and Management
Snapshots are managed by `SnapshotManager` and stored in the catalog [internal/datacoord/snapshot_manager.go:93-125](). They capture collection schemas, partition settings, valid segment manifests, and channel seek positions.

### Copy-Segment Restore Pipeline
Restore operations can use the copy-segment strategy to bypass re-ingesting data from binlogs:
1. **Inspection**: `copySegmentInspector` and `copySegmentChecker` schedule and monitor copy tasks [internal/datacoord/snapshot_manager.go:99-107]().
2. **Worker Execution**: DataNodes execute `CopySegmentTask` via `CreateTaskOnWorker`, copying immutable physical data files and binlogs to the target segment paths [internal/datacoord/copy_segment_task.go:50-78]().
3. **Metadata Synchronization**: Successful tasks update segment binlogs and indexes via `SyncCopySegmentTask`, marking target segments as `Flushed` [internal/datacoord/copy_segment_task.go:62-73]().

**Sources:** [internal/datacoord/snapshot_manager.go:93-137](), [internal/datacoord/copy_segment_task.go:48-78]()

---

## SegmentManager Implementation

The `SegmentManager` handles the logic for choosing which segment to allocate and when to seal them using pluggable policies [internal/datacoord/segment_manager.go:130-145]().

### Key Policies
- **Estimate Policy**: Calculates the upper limit of rows for a segment based on schema size (`calBySchemaPolicy`) [internal/datacoord/segment_allocation_policy.go:37-53]().
- **Allocation Policy**: `AllocatePolicyL1` determines whether to create new segments or allocate space in existing growing segments based on `SegmentMaxSize` and `SegmentSealProportion` [internal/datacoord/segment_allocation_policy.go:55-106]().
- **Seal Policies**: Evaluates conditions such as capacity limits (`sealL1SegmentByCapacity`), lifetime timeouts (`sealL1SegmentByLifetime`), binlog file counts (`sealL1SegmentByBinlogFileNumber`), and idle duration (`sealL1SegmentByIdleTime`) [internal/datacoord/segment_allocation_policy.go:108-160]().

**Sources:** [internal/datacoord/segment_manager.go:130-192](), [internal/datacoord/segment_allocation_policy.go:37-160]()

---

