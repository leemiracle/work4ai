<!-- source: DeepWiki mcp.deepwiki.com · repo milvus-io/milvus · extra page Data Mutation Processing · fetched 2026-11-19 -->

# Data Mutation Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/flushcommon/writebuffer/delta_buffer_test.go](internal/flushcommon/writebuffer/delta_buffer_test.go)
- [internal/flushcommon/writebuffer/sync_policy_test.go](internal/flushcommon/writebuffer/sync_policy_test.go)
- [internal/querynodev2/delegator/deletebuffer/delete_buffer.go](internal/querynodev2/delegator/deletebuffer/delete_buffer.go)
- [internal/querynodev2/delegator/deletebuffer/delete_buffer_test.go](internal/querynodev2/delegator/deletebuffer/delete_buffer_test.go)
- [internal/querynodev2/delegator/deletebuffer/list_delete_buffer.go](internal/querynodev2/delegator/deletebuffer/list_delete_buffer.go)
- [internal/querynodev2/delegator/deletebuffer/list_delete_buffer_test.go](internal/querynodev2/delegator/deletebuffer/list_delete_buffer_test.go)
- [internal/querynodev2/delegator/delta_forward.go](internal/querynodev2/delegator/delta_forward.go)
- [internal/querynodev2/delegator/delta_forward_test.go](internal/querynodev2/delegator/delta_forward_test.go)
- [internal/querynodev2/delegator/exclude_info_test.go](internal/querynodev2/delegator/exclude_info_test.go)
- [internal/querynodev2/pipeline/delete_node.go](internal/querynodev2/pipeline/delete_node.go)
- [internal/querynodev2/pipeline/delete_node_test.go](internal/querynodev2/pipeline/delete_node_test.go)
- [internal/querynodev2/pipeline/filter_node.go](internal/querynodev2/pipeline/filter_node.go)
- [internal/querynodev2/pipeline/filter_node_test.go](internal/querynodev2/pipeline/filter_node_test.go)
- [internal/querynodev2/pipeline/filter_policy.go](internal/querynodev2/pipeline/filter_policy.go)
- [internal/querynodev2/pipeline/insert_node.go](internal/querynodev2/pipeline/insert_node.go)
- [internal/querynodev2/pipeline/insert_node_test.go](internal/querynodev2/pipeline/insert_node_test.go)
- [internal/querynodev2/pipeline/manager.go](internal/querynodev2/pipeline/manager.go)
- [internal/querynodev2/pipeline/manager_test.go](internal/querynodev2/pipeline/manager_test.go)
- [internal/querynodev2/pipeline/message.go](internal/querynodev2/pipeline/message.go)
- [internal/querynodev2/pipeline/pipeline.go](internal/querynodev2/pipeline/pipeline.go)
- [internal/querynodev2/pipeline/pipeline_test.go](internal/querynodev2/pipeline/pipeline_test.go)
- [internal/storage/primary_key.go](internal/storage/primary_key.go)
- [internal/storage/primary_key_test.go](internal/storage/primary_key_test.go)
- [internal/util/pipeline/stream_pipeline.go](internal/util/pipeline/stream_pipeline.go)
- [internal/util/pipeline/stream_pipeline_test.go](internal/util/pipeline/stream_pipeline_test.go)

</details>



## Purpose and Scope

This page documents the detailed implementation of data mutation processing in Milvus QueryNode, focusing on how insert and delete messages are handled, filtered, and applied to segments in memory or managed by worker nodes. Key components including growing segments, delete buffers, delta forward policies, and the DML stream processing pipeline nodes (`filterNode`, `insertNode`, `deleteNode`) are explained. This leaf page complements the broader discussions on segment loading and query processing in Milvus.

## Overview

Data mutation processing in QueryNode concerns the consumption, validation, batching, and application of insert and delete DML messages from streaming pipelines into in-memory and sealed segments.

- **DML Pipeline & Filtering**: Messages flow through a stream pipeline where `filterNode` strips invalid or out-of-target messages and delegates tracking [internal/querynodev2/pipeline/filter_node.go:37-46]().
- **Insert Processing**: New data points are transformed into `InsertRecord` via `insertNode` [internal/querynodev2/pipeline/insert_node.go:37-49]() and inserted into *growing segments* which are mutable and accept data in real-time.
- **Delete Processing**: Remove operations are processed by `deleteNode` [internal/querynodev2/pipeline/delete_node.go:33-40](), buffered via `deleteBuffer`, and propagated using bloom filter checks (`pkoracle`) and delta forward policies [internal/querynodev2/delegator/delta_forward.go:46-52]().

---

## Core Data Structures and Pipeline Nodes

The primary data carriers for mutation are `InsertData` and `DeleteData`, representing batched insert and delete payloads mapped by segment or partition.

```mermaid
classDiagram
    class InsertData {
        +[]int64 RowIDs
        +[]storage.PrimaryKey PrimaryKeys
        +[]uint64 Timestamps
        +*segcorepb.InsertRecord InsertRecord
        +map[int64]*storage.BM25Stats BM25Stats
        +*msgpb.MsgPosition StartPosition
        +int64 PartitionID
    }
    
    class DeleteData {
        +int64 PartitionID
        +[]storage.PrimaryKey PrimaryKeys
        +[]uint64 Timestamps
        +int64 RowCount
    }
    
    class filterNode {
        +UniqueID collectionID
        +string channel
        +Operate(Msg) Msg
    }
    
    class insertNode {
        +UniqueID collectionID
        +string channel
        +Operate(Msg) Msg
    }
    
    class deleteNode {
        +UniqueID collectionID
        +string channel
        +Operate(Msg) Msg
    }

    filterNode --> insertNode : passes insertNodeMsg
    insertNode --> deleteNode : passes deleteNodeMsg
    insertNode --> InsertData : constructs
    deleteNode --> DeleteData : batches
```

Sources: [internal/querynodev2/pipeline/filter_node.go:37-46](), [internal/querynodev2/pipeline/insert_node.go:37-45](), [internal/querynodev2/pipeline/delete_node.go:33-40]()

---

## DML Stream Processing Pipeline Nodes

The stream pipeline (`streamPipeline`) consumes message packs from the WAL dispatcher and runs them through a sequence of processing nodes [internal/util/pipeline/stream_pipeline.go:44-101]():

1. **`filterNode`**: Validates message alignment, checks collection targets, filters out excluded segments, and handles schema change messages or manual flushes [internal/querynodev2/pipeline/filter_node.go:107-163]().
2. **`insertNode`**: Processes `InsertMsg` elements, applies embedding generation/functions via `FunctionRunnerLocalStore`, transforms payloads into `InsertRecord`, and dispatches insertion records to the `shardDelegator` [internal/querynodev2/pipeline/insert_node.go:47-153]().
3. **`deleteNode`**: Collects delete messages ordered by timestamps, forms `DeleteBatch` groups, invokes `ProcessDeleteBatches` on the delegator, updates collection schema barriers, and advances `tSafe` [internal/querynodev2/pipeline/delete_node.go:43-106]().

```mermaid
sequenceDiagram
    participant StreamPipeline as "streamPipeline.work"
    participant FilterNode as "filterNode.Operate"
    participant InsertNode as "insertNode.Operate"
    participant DeleteNode as "deleteNode.Operate"
    participant Delegator as "shardDelegator"

    StreamPipeline->>FilterNode: Operate(MsgPack)
    FilterNode->>InsertNode: Operate(insertNodeMsg)
    InsertNode->>Delegator: ProcessInsert(insertDatas)
    InsertNode->>DeleteNode: Operate(deleteNodeMsg)
    DeleteNode->>Delegator: ProcessDeleteBatches(batches)
    DeleteNode->>Delegator: UpdateTSafe(timestampMax)
```

Sources: [internal/util/pipeline/stream_pipeline.go:61-101](), [internal/querynodev2/pipeline/filter_node.go:48-104](), [internal/querynodev2/pipeline/insert_node.go:119-163](), [internal/querynodev2/pipeline/delete_node.go:65-106]()

---

## Insert Processing Flow

The `insertNode` batches insert messages by segment ID, handles schema transitions, fills function output fields if necessary, and calls `ProcessInsert` [internal/querynodev2/pipeline/insert_node.go:119-154]().

- **Primary Key Extraction**: Extracts primary keys (`Int64PrimaryKey` or `VarCharPrimaryKey`) using `segments.GetPrimaryKeys` [internal/querynodev2/pipeline/insert_node.go:97-101](), implemented under [internal/storage/primary_key.go:30-42]().
- **Segment Assignment**: The delegator looks up or creates growing segments in memory and records the incoming rows, row IDs, and timestamps [internal/querynodev2/delegator/delegator_data.go:162-203]().

Sources: [internal/querynodev2/pipeline/insert_node.go:119-154](), [internal/storage/primary_key.go:30-42]()

---

## Delete Processing and Delete Buffer

### Delete Buffer Implementation

The `listDeleteBuffer` implementation of `DeleteBuffer` stores time-ordered delete operations in fixed-size blocks (`cacheBlock`) and manages Level 0 (L0) delete-only segments [internal/querynodev2/delegator/deletebuffer/list_delete_buffer.go:31-66]().

```mermaid
classDiagram
    class DeleteBuffer {
        <<interface>>
        +Put(T)
        +ListAfter(uint64) []T
        +RegisterL0(...Segment)
        +ListL0() []Segment
        +UnRegister(uint64)
        +TryDiscard(uint64)
        +Clear()
    }
    
    class listDeleteBuffer {
        +sync.RWMutex mut
        +[]*cacheBlock list
        +uint64 safeTs
        +int64 sizePerBlock
        +[]segments.Segment l0Segments
        +map[uint64]map[int64]struct{} pinnedTimestamps
        +Put(entry T)
        +tryCleanDelete(ts uint64)
    }

    DeleteBuffer <|-- listDeleteBuffer
```

- **L0 Segment Registration**: L0 segments are registered in the delete buffer during channel watch initialization [internal/querynodev2/delegator/deletebuffer/list_delete_buffer.go:68-80]().
- **Buffer Cleanup**: Timestamps are un-registered or discarded once acknowledged by coordinator sync actions, subject to pinned timestamp protections [internal/querynodev2/delegator/deletebuffer/list_delete_buffer.go:91-114, 168-176]().

Sources: [internal/querynodev2/delegator/deletebuffer/list_delete_buffer.go:31-66, 68-114, 168-176]()

### Delta Forward Policies

When deletes occur, they are forwarded to segments using configurable policies (`l0ForwardPolicy` and `StreamingDeltaForwardPolicy`) [internal/querynodev2/delegator/delta_forward.go:46-84]():
- `FilterByBF`: Uses bloom filters (`pkoracle.BloomFilterSet`) to test candidate segment hits before issuing delete commands [internal/querynodev2/delegator/delta_forward.go:48-50, 129-149]().
- `RemoteLoad`: Forwards L0 delta logs directly to worker nodes for remote loading [internal/querynodev2/delegator/delta_forward.go:49, 151-175]().
- `Direct`: Forwards deletions directly without bloom filter pre-filtering when payload sizes warrant direct application [internal/querynodev2/delegator/delta_forward.go:51, 75-81]().

Sources: [internal/querynodev2/delegator/delta_forward.go:46-175]()

---

## Sources

- [internal/querynodev2/delegator/delta_forward.go]()
- [internal/querynodev2/pipeline/insert_node.go]()
- [internal/querynodev2/pipeline/filter_node.go]()
- [internal/querynodev2/pipeline/delete_node.go]()
- [internal/querynodev2/pipeline/pipeline.go]()
- [internal/util/pipeline/stream_pipeline.go]()
- [internal/querynodev2/delegator/deletebuffer/list_delete_buffer.go]()
- [internal/storage/primary_key.go]()

---

