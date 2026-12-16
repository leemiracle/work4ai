<!-- source: DeepWiki mcp.deepwiki.com · repo milvus-io/milvus · extra page Compaction Execution · fetched 2026-11-19 -->

# 2.8.2 Compaction Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/compaction/common_test.go](internal/compaction/common_test.go)
- [internal/compaction/params.go](internal/compaction/params.go)
- [internal/compaction/params_test.go](internal/compaction/params_test.go)
- [internal/datanode/compactor/clustering_compactor.go](internal/datanode/compactor/clustering_compactor.go)
- [internal/datanode/compactor/clustering_compactor_storage_v2_test.go](internal/datanode/compactor/clustering_compactor_storage_v2_test.go)
- [internal/datanode/compactor/clustering_compactor_test.go](internal/datanode/compactor/clustering_compactor_test.go)
- [internal/datanode/compactor/l0_compactor.go](internal/datanode/compactor/l0_compactor.go)
- [internal/datanode/compactor/l0_compactor_test.go](internal/datanode/compactor/l0_compactor_test.go)
- [internal/datanode/compactor/merge_sort.go](internal/datanode/compactor/merge_sort.go)
- [internal/datanode/compactor/mix_compactor.go](internal/datanode/compactor/mix_compactor.go)
- [internal/datanode/compactor/mix_compactor_storage_v2_test.go](internal/datanode/compactor/mix_compactor_storage_v2_test.go)
- [internal/datanode/compactor/mix_compactor_test.go](internal/datanode/compactor/mix_compactor_test.go)
- [internal/datanode/compactor/namespace_compactor.go](internal/datanode/compactor/namespace_compactor.go)
- [internal/datanode/compactor/namespace_compactor_test.go](internal/datanode/compactor/namespace_compactor_test.go)
- [internal/datanode/compactor/segment_writer.go](internal/datanode/compactor/segment_writer.go)
- [internal/datanode/compactor/sort_compaction_test.go](internal/datanode/compactor/sort_compaction_test.go)
- [internal/flushcommon/syncmgr/pack_writer_v2.go](internal/flushcommon/syncmgr/pack_writer_v2.go)
- [internal/flushcommon/syncmgr/pack_writer_v2_test.go](internal/flushcommon/syncmgr/pack_writer_v2_test.go)
- [internal/flushcommon/syncmgr/pack_writer_v3.go](internal/flushcommon/syncmgr/pack_writer_v3.go)
- [internal/flushcommon/syncmgr/pack_writer_v3_helpers_test.go](internal/flushcommon/syncmgr/pack_writer_v3_helpers_test.go)
- [internal/flushcommon/syncmgr/pack_writer_v3_test.go](internal/flushcommon/syncmgr/pack_writer_v3_test.go)
- [internal/flushcommon/syncmgr/task.go](internal/flushcommon/syncmgr/task.go)
- [internal/flushcommon/syncmgr/task_test.go](internal/flushcommon/syncmgr/task_test.go)
- [internal/storage/binlog_record_writer.go](internal/storage/binlog_record_writer.go)
- [internal/storage/binlog_record_writer_ttl_test.go](internal/storage/binlog_record_writer_ttl_test.go)
- [internal/storage/binlog_record_writer_v3_test.go](internal/storage/binlog_record_writer_v3_test.go)
- [internal/storage/record_writer.go](internal/storage/record_writer.go)
- [internal/storagev2/packed/manifest_commit.go](internal/storagev2/packed/manifest_commit.go)
- [internal/storagev2/packed/manifest_commit_test.go](internal/storagev2/packed/manifest_commit_test.go)
- [internal/storagev2/packed/manifest_ffi.go](internal/storagev2/packed/manifest_ffi.go)
- [internal/storagev2/packed/packed_reader_ffi_test.go](internal/storagev2/packed/packed_reader_ffi_test.go)
- [internal/storagev2/packed/packed_writer_ffi.go](internal/storagev2/packed/packed_writer_ffi.go)
- [internal/storagev2/packed/packed_writer_ffi_test.go](internal/storagev2/packed/packed_writer_ffi_test.go)
- [internal/storagev2/packed/transaction.go](internal/storagev2/packed/transaction.go)
- [internal/storagev2/packed/transaction_test.go](internal/storagev2/packed/transaction_test.go)

</details>



This page documents the implementation details of compaction execution on the DataNode in the Milvus system. It covers the core compaction types supported by DataNode:

- **Mix compaction**: Merges multiple segments and splits them into new target-sized segments.
- **L0 compaction**: Targeted compaction for L0 (Level 0) segments to propagate deletes to L1/L2 segments.
- **Clustering compaction**: Reorganizes data based on a clustering key (scalar or vector) to improve data locality.
- **Sort compaction**: Sorts a single segment by specified fields to optimize query performance.
- **LOB compaction**: Specialized handling for Large Objects (TEXT/LOB) to optimize storage through rewriting or reuse.

---

## Overview

In Milvus, DataNode is responsible for data persistence and compaction execution. Compaction refers to merging multiple segments into fewer, larger ones by rewriting data and applying deletes/expires. This process is managed by the `Compactor` interface, implemented by specific task types.

The compaction execution lifecycle is managed by `compactionInspector` in DataCoord, which schedules tasks to DataNodes [internal/datacoord/compaction_inspector.go:76-95](). On the DataNode, these tasks execute using `BinlogIO` for storage access and `MultiSegmentWriter` for generating new segments.

### Core Execution Entities

```mermaid
classDiagram
    class Compactor {
        <<interface>>
        +Compact() (CompactionPlanResult, error)
    }
    class mixCompactionTask {
        -binlogIO io.BinlogIO
        -plan *datapb.CompactionPlan
        -lobContext *compaction.LOBCompactionContext
        +preCompact() error
        +mergeSplit() ([]*datapb.CompactionSegment, error)
    }
    class clusteringCompactionTask {
        -clusterBuffers []*ClusterBuffer
        -mappingPool *conc.Pool
        +init() error
    }
    class sortCompactionTask {
        -insertLogs []*datapb.FieldBinlog
        +sortSegment() (*CompactionPlanResult, error)
    }
    class MultiSegmentWriter {
        -writer *storage.BinlogValueWriter
        +WriteValue(v *storage.Value) error
        +GetCompactionSegments() []*datapb.CompactionSegment
    }

    Compactor <|-- mixCompactionTask
    Compactor <|-- clusteringCompactionTask
    Compactor <|-- sortCompactionTask
    mixCompactionTask ..> MultiSegmentWriter : uses
    clusteringCompactionTask "1" *-- "many" ClusterBuffer
    ClusterBuffer "1" *-- "1" MultiSegmentWriter
```
**Sources:** [internal/datanode/compactor/mix_compactor.go:51-83](), [internal/datanode/compactor/clustering_compactor.go:64-110](), [internal/datanode/compactor/sort_compaction.go:48-77](), [internal/datanode/compactor/segment_writer.go:45-71]()

---

## 1. Mix Compaction

Mix compaction is the standard compaction type that merges multiple input segments. It uses a "merge-split" strategy where the output is split into multiple segments if the total size exceeds the `targetSize` defined in the plan [internal/datanode/compactor/mix_compactor.go:128-146]().

### Key Features
- **LOB Strategy**: Decisions on whether to rewrite or reuse LOB (Large Object) files are made during `preCompact` [internal/datanode/compactor/mix_compactor.go:158-167]().
- **Merge-Sort Integration**: If `sortByFieldIDs` are provided, it uses `mergeSortMultipleSegments` to produce sorted output segments [internal/datanode/compactor/merge_sort.go:24-36]().

### Code Reference
- **Task Struct**: `mixCompactionTask` [internal/datanode/compactor/mix_compactor.go:51-83]().
- **Core Logic**: `mergeSplit` method handles the iteration over input segments and writing to the `MultiSegmentWriter` [internal/datanode/compactor/mix_compactor.go:200-209]().

Sources: [internal/datanode/compactor/mix_compactor.go:51-83](), [internal/datanode/compactor/mix_compactor.go:128-167](), [internal/datanode/compactor/merge_sort.go:24-36]()

---

## 2. L0 Compaction

L0 compaction handles Level 0 segments, which primarily contain delete records. The goal is to apply these deletes to the target L1/L2 segments.

### Fast Finish Optimization
If an L0 compaction plan contains only L0 input segments and no target L1/L2 segments, it performs a **Fast Finish**. The task directly marks the L0 segments as dropped in the metadata without notifying a DataNode for execution [internal/datacoord/compaction_task_l0.go:99-123]().

### Data Flow
1. **DataCoord** builds the `CompactionRequest` [internal/datacoord/compaction_task_l0.go:89]().
2. If target segments exist, the task is sent to a **DataNode** via `cluster.CreateCompaction` [internal/datacoord/compaction_task_l0.go:125]().
3. **DataNode** applies the delete records to the target segments' data and generates new versions of those segments.

Sources: [internal/datacoord/compaction_task_l0.go:43-51](), [internal/datacoord/compaction_task_l0.go:99-146]()

---

## 3. Clustering Compaction

Clustering compaction reorganizes data to improve search performance by grouping similar data together. It involves an `analyze` phase followed by the `compact` phase.

### Execution Phases
1. **Analyze**: If the clustering key is a vector, an analyze task is submitted to calculate centroids or partitions [internal/datacoord/compaction_task_clustering.go:120-126]().
2. **Compact**: Data is routed to specific `ClusterBuffer` instances based on the clustering key [internal/datanode/compactor/clustering_compactor.go:98-102]().

### Cluster Buffering
Each `ClusterBuffer` maintains its own `MultiSegmentWriter`. As entities are read from input segments, they are dispatched to the appropriate buffer using `keyToBufferFunc` (for scalar) or `offsetToBufferFunc` (for vector) [internal/datanode/compactor/clustering_compactor.go:98-102]().

Sources: [internal/datacoord/compaction_task_clustering.go:52-66](), [internal/datanode/compactor/clustering_compactor.go:64-118]()

---

## 4. Sort Compaction

Sort compaction is a specialized task that handles exactly one segment, reordering its rows based on specified `sortByFieldIDs` [internal/datanode/compactor/sort_compaction.go:109-114]().

### Implementation Details
- **Memory Allocation**: Uses a `LocalAllocator` initialized with pre-allocated IDs from the plan [internal/datanode/compactor/sort_compaction.go:169-170]().
- **Sorting Logic**: It downloads the segment, applies existing deletes, and uses `storage.Sort` to reorder the records [internal/datanode/compactor/sort_compaction.go:207-215]().

Sources: [internal/datanode/compactor/sort_compaction.go:81-101](), [internal/datanode/compactor/sort_compaction.go:155-215]()

---

## 5. Segment Writer and Merge-Sort Utilities

### MultiSegmentWriter
The `MultiSegmentWriter` is the primary utility for generating new segments during compaction. It manages the rotation of segments when they reach the target size [internal/datanode/compactor/segment_writer.go:176-202]().

- **ID Management**: It uses a `compactionAlloactor` to consume pre-allocated segment and log IDs [internal/datanode/compactor/segment_writer.go:73-77]().
- **Writer Rotation**: When a segment exceeds `segmentSize`, `rotateWriter` is called to start a new segment [internal/datanode/compactor/segment_writer.go:176-202]().

### Merge-Sort Utility
`mergeSortMultipleSegments` provides a high-level API to merge multiple segments while maintaining sort order and applying entity filters (Deletes/TTL) [internal/datanode/compactor/merge_sort.go:24-36]().

```mermaid
sequenceDiagram
    participant DN as DataNode Task
    participant MS as mergeSortMultipleSegments
    participant SR as RecordReader
    participant SW as MultiSegmentWriter
    participant S as storage.MergeSort

    DN->>MS: Call with binlogs & sort fields
    MS->>SW: NewMultiSegmentWriter()
    loop for each binlog
        MS->>SR: New RecordReader & EntityFilter
    end
    MS->>S: storage.MergeSort(readers, writer, predicate, sortFields)
    S->>SR: Read Record
    S->>MS: Check Predicate (Filter Delete/TTL)
    S->>SW: WriteValue()
    MS->>SW: Close()
    MS->>DN: Return []*CompactionSegment
```
**Sources:** [internal/datanode/compactor/segment_writer.go:103-128](), [internal/datanode/compactor/merge_sort.go:24-53](), [internal/datanode/compactor/merge_sort.go:135-151]()

---

## 6. LOB Compaction Strategy

LOB (Large Object) compaction optimizes the storage of `TEXT` fields by deciding between two strategies in `LOBCompactionContext`:
1. **REWRITE_ALL**: All LOB data is rewritten into new files. This is used when the estimated output segments are few or data is heavily fragmented [internal/datanode/compactor/mix_compactor.go:176-192]().
2. **REUSE_ALL**: New segments point to existing LOB files to avoid expensive IO. This is triggered when there are no deletes/expirations and the segment is already in a packed format [internal/datanode/compactor/mix_compactor_test.go:59-93]().

Sources: [internal/datanode/compactor/mix_compactor.go:76-83](), [internal/datanode/compactor/mix_compactor.go:176-198](), [internal/datanode/compactor/mix_compactor_test.go:59-93]()

---

