<!-- source: DeepWiki mcp.deepwiki.com · repo milvus-io/milvus · extra page Compaction System · fetched 2026-11-19 -->

# Compaction System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/datacoord/compaction_inspector.go](internal/datacoord/compaction_inspector.go)
- [internal/datacoord/compaction_inspector_test.go](internal/datacoord/compaction_inspector_test.go)
- [internal/datacoord/compaction_l0_view.go](internal/datacoord/compaction_l0_view.go)
- [internal/datacoord/compaction_l0_view_test.go](internal/datacoord/compaction_l0_view_test.go)
- [internal/datacoord/compaction_policy_clustering.go](internal/datacoord/compaction_policy_clustering.go)
- [internal/datacoord/compaction_policy_clustering_test.go](internal/datacoord/compaction_policy_clustering_test.go)
- [internal/datacoord/compaction_policy_l0.go](internal/datacoord/compaction_policy_l0.go)
- [internal/datacoord/compaction_policy_l0_test.go](internal/datacoord/compaction_policy_l0_test.go)
- [internal/datacoord/compaction_policy_single.go](internal/datacoord/compaction_policy_single.go)
- [internal/datacoord/compaction_policy_single_test.go](internal/datacoord/compaction_policy_single_test.go)
- [internal/datacoord/compaction_queue.go](internal/datacoord/compaction_queue.go)
- [internal/datacoord/compaction_queue_test.go](internal/datacoord/compaction_queue_test.go)
- [internal/datacoord/compaction_task_meta.go](internal/datacoord/compaction_task_meta.go)
- [internal/datacoord/compaction_task_meta_test.go](internal/datacoord/compaction_task_meta_test.go)
- [internal/datacoord/compaction_trigger.go](internal/datacoord/compaction_trigger.go)
- [internal/datacoord/compaction_trigger_test.go](internal/datacoord/compaction_trigger_test.go)
- [internal/datacoord/compaction_trigger_v2.go](internal/datacoord/compaction_trigger_v2.go)
- [internal/datacoord/compaction_trigger_v2_test.go](internal/datacoord/compaction_trigger_v2_test.go)
- [internal/datacoord/compaction_util.go](internal/datacoord/compaction_util.go)
- [internal/datacoord/compaction_view.go](internal/datacoord/compaction_view.go)
- [internal/datacoord/stats_inspector.go](internal/datacoord/stats_inspector.go)
- [internal/datacoord/stats_inspector_test.go](internal/datacoord/stats_inspector_test.go)
- [internal/datacoord/stats_task_meta.go](internal/datacoord/stats_task_meta.go)
- [internal/datacoord/stats_task_meta_test.go](internal/datacoord/stats_task_meta_test.go)
- [tests/go_client/testcases/external_table_json_shredding_e2e_test.go](tests/go_client/testcases/external_table_json_shredding_e2e_test.go)

</details>



## Purpose and Scope

The Compaction System is responsible for optimizing segment storage in Milvus by merging small segments, applying delete operations, and reorganizing data for better query performance. This document covers the compaction mechanisms within DataCoord and DataNode, including trigger logic (v1/v2), planning policies (L0, single, clustering, force-merge, storage-version, bump-schema), task execution, segment merging, and Large Object (LOB) compaction.

Sources: [internal/datacoord/compaction_trigger.go:1-42](), [internal/datacoord/compaction_trigger_v2.go:1-57]()

---

## Overview

The compaction system in DataCoord performs several types of optimizations to maintain storage efficiency and query performance. It operates asynchronously and is triggered either automatically (based on configured intervals and heuristics) or manually.

**Key Design Principles:**
- **Non-blocking**: Compaction runs asynchronously without blocking data ingestion [internal/datacoord/compaction_trigger.go:157-195]().
- **Incremental**: Small, incremental compactions avoid long-running operations [internal/datacoord/compaction_trigger_v2.go:136-192]().
- **Configurable**: Various parameters control when and how compaction triggers [internal/datacoord/compaction_trigger_v2.go:102-133]().
- **Safe**: Segments are never modified in-place; new segments are created instead [internal/datacoord/compaction_util.go:32-69]().

Sources: [internal/datacoord/compaction_trigger.go:1-42](), [internal/datacoord/compaction_trigger_v2.go:1-40]()

---

## Compaction Types and Policies

Milvus V2.5+ uses a modernized trigger system (`CompactionTriggerManager`) defined in `internal/datacoord/compaction_trigger_v2.go` that supports multiple specialized policies [internal/datacoord/compaction_trigger_v2.go:126-192]().

### 1. Level Zero (L0) Compaction
L0 compaction applies delete records from L0 segments (containing only deltalogs) to sealed L1 segments [internal/datacoord/compaction_policy_l0.go:20-36]().
- **Trigger**: `TriggerTypeLevelZeroViewChange`, `TriggerTypeLevelZeroViewIDLE`, or `TriggerTypeLevelZeroViewManual` [internal/datacoord/compaction_trigger_v2.go:45-48]().
- **Goal**: Propagate deletes to data segments to reduce the cost of filtering during queries [internal/datacoord/compaction_l0_view.go:34-45]().
- **Fast Finish**: If no target L1 segments are affected by the L0 deletes, the task can "fast finish" by simply dropping the L0 segments [internal/datacoord/compaction_policy_l0.go:51-102]().

Sources: [internal/datacoord/compaction_trigger_v2.go:43-86](), [internal/datacoord/compaction_policy_l0.go:20-36]()

### 2. Mix Compaction
Merges multiple small L1 segments into larger ones [internal/datacoord/compaction_trigger_v2.go:49-55]().
- **Policies**: Includes `singleCompactionPolicy` and `forceMergeCompactionPolicy` [internal/datacoord/compaction_trigger_v2.go:147-152]().
- **Subtype - Sort Compaction**: Reorganizes a single segment to improve data locality or upgrade storage formats [internal/datacoord/compaction_policy_single.go:90-159]().

Sources: [internal/datacoord/compaction_trigger_v2.go:43-86](), [internal/datacoord/compaction_policy_single.go:37-48]()

### 3. Clustering Compaction
Reorganizes data based on a clustering key (scalar or vector field) [internal/datacoord/compaction_policy_clustering.go:37-58]().
- **Process**: For vector keys, it requires an **Analyze** phase to determine data distribution before the **Compact** phase [internal/datacoord/compaction_policy_clustering.go:60-88]().
- **Result**: Segments are reorganized into L2 segments with partition statistics for query pruning [internal/datacoord/compaction_policy_clustering.go:112-169]().

Sources: [internal/datacoord/compaction_policy_clustering.go:37-58](), [internal/datacoord/compaction_policy_clustering.go:60-88]()

### 4. Storage Version & Schema Upgrade
- **StorageVersionUpgrade**: Compaction triggered to migrate data to a newer storage format [internal/datacoord/compaction_trigger_v2.go:79-80]().
- **BumpSchemaVersion**: Compaction to align segments with a newer collection schema [internal/datacoord/compaction_trigger_v2.go:81-82]().

Sources: [internal/datacoord/compaction_trigger_v2.go:43-86]()

---

## Architecture and Components

The compaction system is split between **DataCoord** (Planning & Orchestration) and **DataNode** (Execution) [internal/datacoord/compaction_inspector.go:52-64]().

### DataCoord: Planning and Triggers
The `CompactionTriggerManager` manages several `CompactionPolicy` implementations [internal/datacoord/compaction_trigger_v2.go:126-192]().

Diagram: DataCoord Compaction Planning (Code Entity Space)
```mermaid
graph TB
    subgraph "DataCoord Planning Space"
        CTM["CompactionTriggerManager (compaction_trigger_v2.go)"]
        L0P["l0CompactionPolicy (compaction_policy_l0.go)"]
        CP["clusteringCompactionPolicy (compaction_policy_clustering.go)"]
        SP["singleCompactionPolicy (compaction_policy_single.go)"]
        CI["compactionInspector (compaction_inspector.go)"]
    end

    CTM -->|"Trigger()"| L0P
    CTM -->|"Trigger()"| CP
    CTM -->|"Trigger()"| SP
    L0P -->|"TriggerTypeLevelZeroViewChange"| CI
    CP -->|"TriggerTypeClustering"| CI
    SP -->|"TriggerTypeSingle"| CI
```
Sources: [internal/datacoord/compaction_trigger_v2.go:126-192](), [internal/datacoord/compaction_inspector.go:52-64]()

### DataNode: Execution
DataNode receives a `CompactionPlan` and executes it using specialized compactors and utility functions [internal/datacoord/compaction_util.go:83-86]().

Diagram: DataNode Execution and Merge Utilities (Code Entity Space)
```mermaid
graph LR
    subgraph "DataNode Execution Space"
        Task["CompactionTask (compaction_inspector.go)"]
        MS["PreAllocateBinlogIDs (compaction_util.go)"]
        L0View["LevelZeroCompactionView (compaction_l0_view.go)"]
    end

    Task -->|"pre-allocates IDs"| MS
    L0View -->|"resolves delete position"| Task
```
Sources: [internal/datacoord/compaction_inspector.go:77-96](), [internal/datacoord/compaction_util.go:32-69](), [internal/datacoord/compaction_l0_view.go:15-32]()

---

## Execution Logic and Segment Merging

### ID Pre-Allocation and Binlogs
To avoid ID collision during compaction output writing, DataCoord pre-allocates IDs using `PreAllocateBinlogIDs` [internal/datacoord/compaction_util.go:32-36]().
- **Binlog Counting**: Iterates over statistics, insert counts, and delta log counts [internal/datacoord/compaction_util.go:37-51]().
- **Expansion Factor**: Multiplied by `CompactionPreAllocateIDExpansionFactor` [internal/datacoord/compaction_util.go:66-68]().

Sources: [internal/datacoord/compaction_util.go:32-69]()

### Level Zero View Management
`LevelZeroCompactionView` groups L0 segments by partition and channel, resolving delete positions for L1 propagation [internal/datacoord/compaction_l0_view.go:34-45]().
- **Force Select All**: When enabled via `LevelZeroCompactionForceSelectAll`, forces selection of all segments [internal/datacoord/compaction_l0_view.go:15-32]().

Sources: [internal/datacoord/compaction_l0_view.go:1-45]()

---

## Compaction Task Lifecycle

Tasks in DataCoord transition through several states managed by `compactionInspector` and `summaryCompactionState` [internal/datacoord/compaction_inspector.go:103-163]().

| State | Description |
| :--- | :--- |
| `pipelining` | Task is waiting in the queue or pipeline [internal/datacoord/compaction_inspector.go:115-116](). |
| `analyzing` | (Clustering only) Analyzing data distribution [internal/datacoord/compaction_inspector.go:123-124](). |
| `executing` | Task is currently running on a DataNode [internal/datacoord/compaction_inspector.go:113-114](). |
| `meta_saved` | DataNode finished; DataCoord is updating metadata in Etcd [internal/datacoord/compaction_inspector.go:129-130](). |
| `completed` | Task finished successfully [internal/datacoord/compaction_inspector.go:117-118](). |
| `failed` | Task failed and reached max retries [internal/datacoord/compaction_inspector.go:119-120](). |

Sources: [internal/datacoord/compaction_inspector.go:103-163]()

---

## Implementation Details

### Compaction ID Allocation Block
`compactionIDBlock` handles fixed segment ID ranges and prevents future metadata over-consumption [internal/datacoord/compaction_trigger_v2_test.go:58-99]().
- **Batch Validation**: Rejects overly large allocations exceeding limits [internal/datacoord/compaction_trigger_v2_test.go:102-115]().

Sources: [internal/datacoord/compaction_trigger_v2_test.go:58-133]()

### Statistics Task Meta
The `statsTaskMeta` manager handles persistence and cleanup of stats tasks and deprecated sort tasks [internal/datacoord/stats_task_meta.go:39-65]().
- **Reloading**: Reloads tasks from the underlying catalog KV store [internal/datacoord/stats_task_meta.go:71-96]().
- **Cleanup**: Asynchronously cleans up deprecated sort tasks [internal/datacoord/stats_task_meta.go:98-139]().

Sources: [internal/datacoord/stats_task_meta.go:39-139]()

---

## Configuration Summary

| Parameter | Purpose |
| :--- | :--- |
| `EnableAutoCompaction` | Global toggle for the compaction system [internal/datacoord/compaction_trigger.go:175-178](). |
| `MixCompactionTriggerInterval` | How often the system checks for mergeable segments [internal/datacoord/compaction_trigger.go:157-159](). |
| `ClusteringCompactionEnable` | Enables clustering compaction policy [internal/datacoord/compaction_policy_clustering.go:50-54](). |
| `CompactionPreAllocateIDExpansionFactor` | Multiplier for ID batch allocation [internal/datacoord/compaction_util.go:66-68](). |
| `LevelZeroCompactionForceSelectAll` | Force select all segments during L0 view resolution [internal/datacoord/compaction_l0_view.go:15-32](). |

Sources: [internal/datacoord/compaction_trigger.go:157-195](), [internal/datacoord/compaction_policy_clustering.go:50-54](), [internal/datacoord/compaction_util.go:66-68](), [internal/datacoord/compaction_l0_view.go:15-32]()

---

