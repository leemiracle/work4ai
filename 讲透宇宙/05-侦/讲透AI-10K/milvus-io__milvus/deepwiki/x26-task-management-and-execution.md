<!-- source: DeepWiki mcp.deepwiki.com · repo milvus-io/milvus · extra page Task Management and Execution · fetched 2026-11-19 -->

# Task Management and Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/proxy/impl.go](internal/proxy/impl.go)
- [internal/proxy/impl_test.go](internal/proxy/impl_test.go)
- [internal/proxy/meta_cache.go](internal/proxy/meta_cache.go)
- [internal/proxy/meta_cache_test.go](internal/proxy/meta_cache_test.go)
- [internal/proxy/mock_cache.go](internal/proxy/mock_cache.go)
- [internal/proxy/proxy_test.go](internal/proxy/proxy_test.go)
- [internal/proxy/search_pipeline.go](internal/proxy/search_pipeline.go)
- [internal/proxy/search_pipeline_test.go](internal/proxy/search_pipeline_test.go)
- [internal/proxy/search_util.go](internal/proxy/search_util.go)
- [internal/proxy/task.go](internal/proxy/task.go)
- [internal/proxy/task_delete.go](internal/proxy/task_delete.go)
- [internal/proxy/task_delete_test.go](internal/proxy/task_delete_test.go)
- [internal/proxy/task_index.go](internal/proxy/task_index.go)
- [internal/proxy/task_index_test.go](internal/proxy/task_index_test.go)
- [internal/proxy/task_insert.go](internal/proxy/task_insert.go)
- [internal/proxy/task_insert_test.go](internal/proxy/task_insert_test.go)
- [internal/proxy/task_query.go](internal/proxy/task_query.go)
- [internal/proxy/task_query_namespace_test.go](internal/proxy/task_query_namespace_test.go)
- [internal/proxy/task_query_test.go](internal/proxy/task_query_test.go)
- [internal/proxy/task_search.go](internal/proxy/task_search.go)
- [internal/proxy/task_search_namespace_test.go](internal/proxy/task_search_namespace_test.go)
- [internal/proxy/task_search_test.go](internal/proxy/task_search_test.go)
- [internal/proxy/task_statistic.go](internal/proxy/task_statistic.go)
- [internal/proxy/task_statistic_test.go](internal/proxy/task_statistic_test.go)
- [internal/proxy/task_test.go](internal/proxy/task_test.go)
- [internal/proxy/task_upsert.go](internal/proxy/task_upsert.go)
- [internal/proxy/task_upsert_test.go](internal/proxy/task_upsert_test.go)
- [internal/proxy/util.go](internal/proxy/util.go)
- [internal/proxy/util_test.go](internal/proxy/util_test.go)
- [pkg/util/paramtable/autoindex_param.go](pkg/util/paramtable/autoindex_param.go)
- [pkg/util/typeutil/schema.go](pkg/util/typeutil/schema.go)
- [pkg/util/typeutil/schema_test.go](pkg/util/typeutil/schema_test.go)

</details>



## Purpose and Scope

This document describes the task-based execution model used by the Proxy component in Milvus to handle client requests. The Proxy processes all incoming operations—including Data Definition Language (DDL), Data Manipulation Language (DML), and Data Query Language (DQL)—as discrete tasks that are enqueued, validated, executed, and synchronized. This architecture enables request coordination, timestamp allocation, and consistent execution across distributed components.

For information about request validation and schema processing, see [2.1.2 Request Validation and Schema Processing](). For details on metadata caching used during task execution, see [2.1.3 Meta Cache and ID Management]().

Sources: [internal/proxy/task.go:91-137](), [internal/proxy/impl.go:90-100]()

## Task Interface and Abstraction

All operations in the Proxy are represented as tasks implementing a common interface. The `task` interface defines the complete lifecycle, metadata, and execution hooks for any operation.

### Core Task Interface

The `task` interface provides a unified contract for the task scheduler to manage execution flow, metrics tracking, and timing.

```go
type task interface {
	TraceCtx() context.Context
	ID() UniqueID       // return ReqID
	SetID(uid UniqueID) // set ReqID
	Name() string
	Type() commonpb.MsgType
	BeginTs() Timestamp
	EndTs() Timestamp
	SetTs(ts Timestamp)
	OnEnqueue() error
	PreExecute(ctx context.Context) error
	Execute(ctx context.Context) error
	PostExecute(ctx context.Context) error
	WaitToFinish() error
	Notify(err error)
	CanSkipAllocTimestamp() bool
	SetOnEnqueueTime()
	GetDurationInQueue() time.Duration
	IsSubTask() bool
	SetExecutingTime()
	GetDurationInExecuting() time.Duration
}
```

Most tasks embed `baseTask` and use a `Condition` for synchronization. `baseTask` implements methods to track how long a task spent in the queue versus active execution.

Sources: [internal/proxy/task.go:91-137](), [internal/proxy/task_search.go:66-131]()

## Task Queue Architecture

The Proxy organizes tasks into specialized queues managed by a task scheduler. This separation allows for different concurrency policies based on the operation type (DD, DM, DQ queues).

Title: "Proxy Task Queuing Architecture and Code Entity Mapping"
```mermaid
---
title: "Proxy Task Queuing Architecture and Code Entity Mapping"
---
graph TB
    subgraph "Client Request Layer"
        C1["grpc.SearchRequest"]
        C2["grpc.InsertRequest"]
        C3["grpc.CreateIndexRequest"]
    end
    
    subgraph "Code Task Entities (internal/proxy)"
        T1["proxy.searchTask"]
        T2["proxy.insertTask"]
        T3["proxy.createIndexTask"]
    end

    subgraph "taskScheduler Queues"
        DQ["DQQueue (Data Query)"]
        DM["DMQueue (Data Manipulation)"]
        DD["DDQueue (Data Definition)"]
    end
    
    C1 --> T1
    C2 --> T2
    C3 --> T3
    
    T1 -->|"Enqueue()"| DQ
    T2 -->|"Enqueue()"| DM
    T3 -->|"Enqueue()"| DD
    
    DQ -->|"Concurrent Execution"| QW["Query Workers"]
    DM -->|"Concurrent Execution"| MW["Mutation Workers"]
    DD -->|"Serial Execution"| DW["Definition Workers"]
```
Sources: [internal/proxy/task.go:91-137](), [internal/proxy/task_index.go:78-113](), [internal/proxy/task_search.go:66-131]()

### Queue Types and Concurrency

| Queue | Purpose | Implementation Task Names | Concurrency Policy |
| :--- | :--- | :--- | :--- |
| **DD Queue** | Data Definition (DDL) | `CreateCollectionTask`, `DropCollectionTask`, `CreatePartitionTask`, `CreateIndexTask` | Serial (to prevent metadata conflicts) |
| **DM Queue** | Data Manipulation (DML) | `InsertTask`, `DeleteTask`, `UpsertTask` | Concurrent (limited by worker pool) |
| **DQ Queue** | Data Query (DQL) | `SearchTask`, `QueryTask` (`RetrieveTask`) | Concurrent (highly parallel) |

Sources: [internal/proxy/task.go:91-137](), [internal/proxy/task_index.go:46-52]()

## Task Execution Lifecycle

Every task follows a standardized lifecycle consisting of four primary stages managed by the scheduler and worker pools.

Title: "Task Execution Lifecycle State Machine and Method Flow"
```mermaid
---
title: "Task Execution Lifecycle State Machine and Method Flow"
---
stateDiagram-v2
    [*] --> OnEnqueue: "proxy.task.OnEnqueue()"
    OnEnqueue --> PreExecute: "Scheduler Dequeue -> proxy.task.PreExecute()"
    PreExecute --> Execute: "Validation Passed -> proxy.task.Execute()"
    Execute --> PostExecute: "RPC/MQ Success -> proxy.task.PostExecute()"
    PostExecute --> [*]: "proxy.Condition.Notify()"
    
    PreExecute --> Error: "Validation Failed"
    Execute --> Error: "Execution Failed"
    Error --> [*]: "proxy.Condition.Notify(err)"
```
Sources: [internal/proxy/task.go:91-137](), [internal/proxy/task_search.go:161-186]()

### Lifecycle Stages

1. **`OnEnqueue()`**: Initializes basic message metadata such as `MsgType` and `SourceID` before the task enters the scheduler queue [internal/proxy/task_index.go:130-137]().
2. **`PreExecute()`**: Performs parameter validation, schema resolution, and expression planning. For example, `searchTask.PreExecute` validates text storage requirements, parses expressions, and resolves collection IDs via `MetaCache` [internal/proxy/task_search.go:161-186]().
3. **`Execute()`**: Executes the core operation. For DDL/DCL, this invokes RPCs on coordinators (`MixCoord`). For DML, it packs and publishes messages to message streams (`msgstream`). For DQL, it dispatches parallel shard requests across `ShardClient` instances.
4. **`PostExecute()`**: Handles result reduction, metrics collection, and cleanup tasks.

Sources: [internal/proxy/task_search.go:161-186](), [internal/proxy/task_index.go:130-137]()

## Specific Task Implementations

### Search and Query Tasks (`searchTask`, `queryTask`)
- **`searchTask`**: Manages vector search requests (`internalpb.SearchRequest`). It resolves collection schemas, validates search parameters (such as `topk`, `nq`, and metric types), parses expressions, and interacts with `search_agg` for result aggregation [internal/proxy/task_search.go:66-131]().
- **`queryTask`**: Handles retrieve and scalar query requests (`internalpb.RetrieveRequest`). It supports grouping (`GROUP BY`), ordering (`ORDER BY`), and cursor-based iteration [internal/proxy/queryTask:53-93]().

Sources: [internal/proxy/task_search.go:66-131](), [internal/proxy/task_query.go:53-93]()

### Upsert Task (`upsertTask`)
The `upsertTask` implements a read-before-write pattern to handle entity upserts across sharded virtual channels.

- **Internal Retrieve**: Uses `retrieveByPKs` to query existing primary keys under specific read timestamps [internal/proxy/task_upsert.go:177-209]().
- **CAS & Mutation**: Generates conditional update structures (`partialUpdateCASGroups`) and splits payloads into delete and insert messages (`upsertMsg`) [internal/proxy/task_upsert.go:49-90]().

Sources: [internal/proxy/task_upsert.go:49-90]()

### Create Index Task (`createIndexTask`)
The `createIndexTask` handles index creation requests for vector and scalar fields.

- **Parameter Validation**: Validates extra index parameters, Mmap configurations, and index type compatibility using `indexparamcheck` [internal/proxy/task_index.go:146-188]().

Sources: [internal/proxy/task_index.go:78-113](), [internal/proxy/task_index.go:146-188]()

## Timestamp Allocation and Consistency

The Proxy interacts with `RootCoord` (via `MixCoord`) to allocate timestamps for DML operations while allowing read tasks with specific consistency levels (e.g., Bounded or Eventual) to optimize timestamp allocation (`CanSkipAllocTimestamp`) [internal/proxy/task_search.go:133-159]().

Sources: [internal/proxy/task_search.go:133-159]()

## Synchronization and Results

Tasks use the `Condition` interface (backed by Go channels) to bridge asynchronous scheduler execution with synchronous gRPC handler responses via `WaitToFinish()` and `Notify(err)`.

Sources: [internal/proxy/task.go:91-137](), [internal/proxy/task_upsert.go:49-52]()

---

