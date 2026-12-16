<!-- source: DeepWiki mcp.deepwiki.com · repo milvus-io/milvus · extra page Search and Query Execution · fetched 2026-11-19 -->

# Search and Query Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/querynodev2/delegator/delegator.go](internal/querynodev2/delegator/delegator.go)
- [internal/querynodev2/delegator/delegator_data.go](internal/querynodev2/delegator/delegator_data.go)
- [internal/querynodev2/delegator/delegator_data_test.go](internal/querynodev2/delegator/delegator_data_test.go)
- [internal/querynodev2/delegator/delegator_test.go](internal/querynodev2/delegator/delegator_test.go)
- [internal/querynodev2/delegator/distribution.go](internal/querynodev2/delegator/distribution.go)
- [internal/querynodev2/delegator/distribution_test.go](internal/querynodev2/delegator/distribution_test.go)
- [internal/querynodev2/delegator/mock_delegator.go](internal/querynodev2/delegator/mock_delegator.go)
- [internal/querynodev2/handlers.go](internal/querynodev2/handlers.go)
- [internal/querynodev2/segments/manager.go](internal/querynodev2/segments/manager.go)
- [internal/querynodev2/segments/manager_test.go](internal/querynodev2/segments/manager_test.go)
- [internal/querynodev2/segments/mock_segment.go](internal/querynodev2/segments/mock_segment.go)
- [internal/querynodev2/segments/mock_segment_manager.go](internal/querynodev2/segments/mock_segment_manager.go)
- [internal/querynodev2/segments/reducer.go](internal/querynodev2/segments/reducer.go)
- [internal/querynodev2/segments/result.go](internal/querynodev2/segments/result.go)
- [internal/querynodev2/segments/result_test.go](internal/querynodev2/segments/result_test.go)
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
- [internal/querynodev2/services.go](internal/querynodev2/services.go)
- [internal/querynodev2/services_test.go](internal/querynodev2/services_test.go)
- [internal/querynodev2/tasks/query_stream_task.go](internal/querynodev2/tasks/query_stream_task.go)
- [internal/querynodev2/tasks/query_task.go](internal/querynodev2/tasks/query_task.go)
- [internal/querynodev2/tasks/search_task.go](internal/querynodev2/tasks/search_task.go)
- [internal/util/streamrpc/result_cache_size_test.go](internal/util/streamrpc/result_cache_size_test.go)
- [internal/util/streamrpc/streamer.go](internal/util/streamrpc/streamer.go)
- [internal/util/streamrpc/streamer_test.go](internal/util/streamrpc/streamer_test.go)
- [pkg/util/metautil/channel.go](pkg/util/metautil/channel.go)

</details>



## Overview

This document describes how search and query operations are executed on QueryNode, focusing on the mechanics of task execution, segment access, and result aggregation. This covers the lower-level execution details after requests have been validated and planned.

For information about the overall search flow from Proxy to QueryNode, see [Search Execution Flow](#5.2). For query planning and validation, see [Query Planning and Validation](#5.1). For segment loading and management, see [Segment Loader and Manager](#2.5.1). For the ShardDelegator coordination pattern, see [ShardDelegator and Distribution](#2.5.2).

The execution pipeline involves:
1. Receiving search/query requests at the delegator (`delegator.ShardDelegator`) [internal/querynodev2/delegator/delegator.go:87-90]().
2. Organizing work across sealed and growing segments (`segments.SegmentManager`) [internal/querynodev2/segments/manager.go:92-136]().
3. Pinning segments to prevent eviction during execution [internal/querynodev2/segments/segment_interface.go:69-72]().
4. Executing searches/queries in parallel on worker nodes [internal/querynodev2/services.go:142-167]().
5. Reducing and merging results from multiple segments [internal/querynodev2/segments/result.go:43-48]().
6. Handling consistency guarantees through TSafe synchronization [internal/querynodev2/delegator/delegator.go:109-112]().
7. Supporting advanced search aggregation features like `group-by`, `order-by`, and the `search_agg` pipeline [internal/core/src/exec/operator/search-groupby/SearchGroupByOperator.h:23-45]().

Sources:
- [internal/querynodev2/delegator/delegator.go:80-123]()
- [internal/querynodev2/segments/manager.go:92-136]()
- [internal/querynodev2/segments/segment_interface.go:69-72]()
- [internal/querynodev2/services.go:119-180]()

## Search and Query Entry Points

QueryNode exposes two main APIs for search and query operations, each with both delegator (leader) and worker variants.

**Search APIs:**
- `Search()` - Called by Proxy, delegates to shard delegator for a channel [internal/querynodev2/delegator/delegator.go:87]().
- `SearchSegments()` - Called by delegator, executes on specific segment list [internal/querynodev2/segments/segment_interface.go:121-126]().

**Query (Retrieve) APIs:**
- `Query()` - Called by Proxy, delegates to shard delegator for a channel [internal/querynodev2/delegator/delegator.go:88]().
- `QuerySegments()` - Called by delegator, executes on specific segment list [internal/querynodev2/segments/segment_interface.go:121-126]().

Title: QueryNode Search and Query API Routing Flow

```mermaid
graph TB
    Proxy["Proxy Service"]
    QueryNodeService["QueryNode Services"]
    
    subgraph "Delegator Leader APIs"
        SearchAPI["ShardDelegator.Search"]
        QueryAPI["ShardDelegator.Query"]
    end
    
    subgraph "Worker Execution"
        SearchSegs["segments.Segment.Search"]
        QuerySegs["segments.Segment.Retrieve"]
    end
    
    subgraph "Task Scheduler"
        Scheduler["scheduler.TaskScheduler"]
        SearchTask["tasks.SearchTask"]
        QueryTask["tasks.QueryTask"]
    end
    
    Proxy -->|"gRPC Request"| QueryNodeService
    QueryNodeService --> SearchAPI
    QueryNodeService --> QueryAPI
    
    SearchAPI -->|"Distribute Subtasks"| Scheduler
    QueryAPI -->|"Distribute Subtasks"| Scheduler
    
    Scheduler --> SearchTask
    Scheduler --> QueryTask
    
    SearchTask --> SearchSegs
    QueryTask --> QuerySegs
```

Sources:
- [internal/querynodev2/delegator/delegator.go:87-90]()
- [internal/querynodev2/tasks/query_task.go:111-174]()
- [internal/querynodev2/tasks/search_task.go:1-100]()

## Search Execution Flow

The search execution flow handles vector similarity search requests. The process involves multiple stages from request receipt to final result aggregation.

### Task Execution and Scheduling

When a request reaches a QueryNode worker, it is wrapped into a `SearchTask` or `QueryTask` and submitted to the task scheduler.

**QueryTask Execution:**
1. **Plan Generation**: Unmarshals the serialized expression plan and creates a `RetrievePlan` [internal/querynodev2/tasks/query_task.go:98-121]().
2. **Segment Retrieval**: Calls `segments.Retrieve` to execute the plan across target segments [internal/querynodev2/tasks/query_task.go:123]().
3. **Pinning**: Target segments are pinned during execution to prevent eviction [internal/querynodev2/tasks/query_task.go:124]().
4. **Pipeline Execution**: Runs the query pipeline for result reduction and merging [internal/querynodev2/tasks/query_task.go:137-140]().

### Retrieve on Segments

The retrieve function executes query plans on multiple segments in parallel:

**Key Features:**
1. **Ignore Non-PK Optimization**: If querying multiple segments with a limit, the system can retrieve only primary keys initially to reduce data transfer [internal/querynodev2/segments/retrieve.go:108-111]().
2. **Parallel Execution**: Each segment retrieval runs concurrently using Go error groups and goroutines [internal/querynodev2/segments/retrieve.go:126-160]().
3. **Stream Support**: Allows results to be streamed back to the Proxy as they are generated [internal/querynodev2/segments/retrieve.go:113-164]().

Sources:
- [internal/querynodev2/segments/retrieve.go:44-164]()
- [internal/querynodev2/tasks/query_task.go:98-174]()

## Segment Pinning Mechanism

Segment pinning prevents segments from being evicted or released during active search or query operations.

### Pin/Unpin Pattern

The `Segment` interface provides `PinIfNotReleased()` and `Unpin()` methods [internal/querynodev2/segments/segment_interface.go:69-72]().
- **Pinning**: Before execution, segments are pinned [internal/querynodev2/tasks/query_task.go:123-124]().
- **Unpinning**: Once execution is complete, segments must be unpinned to allow resource reclamation [internal/querynodev2/tasks/query_task.go:124]().

For L0 segments (which only contain delete data), pinning is a no-op as they are always present in memory [internal/querynodev2/segments/segment_l0.go:81-85]().

Sources:
- [internal/querynodev2/segments/segment_interface.go:69-72]()
- [internal/querynodev2/segments/segment_l0.go:81-85]()
- [internal/querynodev2/tasks/query_task.go:123-124]()

## Search Aggregation, Order-By, Group-By, and Result Reduction

Milvus supports complex result processing including `group-by`, `order-by`, and advanced reduction pipelines (`search_agg`).

### Search Aggregation Pipeline
- **Group-By**: In C++ Segcore, `SearchGroupByOperator` manages grouping logic using hash tables to restrict duplicate top-k entries per group [internal/core/src/exec/operator/search-groupby/SearchGroupByOperator.h:23-45]().
- **Order-By**: Results can be sorted by scalar fields during retrieval [internal/querynodev2/segments/retrieve.go:105-107]().

### Result Reduction
The reduction module coordinates the merging of search results from different shards and segments [internal/querynodev2/segments/result.go:43-48]().

| Function | Purpose |
| :--- | :--- |
| `ReduceSearchResults` | Merges standard search results, handling Top-K and metric types [internal/querynodev2/segments/result.go:50-135](). |
| `ReduceAdvancedSearchResults` | Handles complex search results, typically used for hybrid search or multi-vector search [internal/querynodev2/segments/result.go:137-176](). |
| `InitSearchReducer` | Initializes the reducer based on result metadata such as NQ and TopK [internal/querynodev2/segments/result.go:98](). |

Sources:
- [internal/querynodev2/segments/result.go:43-176]()
- [internal/querynodev2/segments/retrieve.go:105-107]()
- [internal/core/src/exec/operator/search-groupby/SearchGroupByOperator.h:23-45]()

## Segment Types and Execution

Search and query behavior varies depending on the segment type.

### L0 Segments
L0 segments contain only delete records (`pks` and timestamps) [internal/querynodev2/segments/segment_l0.go:37-43]().
- **Search/Retrieve**: L0 segments return `nil` results for search and retrieve because they do not contain insert data [internal/querynodev2/segments/segment_l0.go:153-163]().
- **Delete Records**: They provide `DeleteRecords()` to allow other segments to apply deletes during execution [internal/querynodev2/segments/segment_l0.go:184-189]().

### Local Segments (Sealed/Growing)
- **Growing Segments**: Data is searched in memory. The system can skip Bloom Filter checks for growing segments if configured [internal/querynodev2/segments/segment.go:113-114]().
- **Sealed Segments**: Can be loaded as "Lazy Load", where indices are loaded into memory on demand [internal/querynodev2/segments/segment_interface.go:135-142]().

Sources:
- [internal/querynodev2/segments/segment_l0.go:37-189]()
- [internal/querynodev2/segments/segment.go:101-157]()
- [internal/querynodev2/segments/segment_interface.go:49-142]()

## Data Flow: Code Entity Space

The following diagrams map the logical execution flow to the specific Go and C++ entities involved in search and query operations.

Title: Search and Query Code Entity Architecture

```mermaid
graph TD
    subgraph "Go Layer QueryNode"
        QueryTask["tasks.QueryTask"]
        SearchTask["tasks.SearchTask"]
        SegmentManager["segments.Manager"]
        SegmentLoader["segments.segmentLoader"]
        RetrievePlan["segments.RetrievePlan"]
    end

    subgraph "C Plus Plus Layer Segcore"
        C_Search["C.MilvusSearch"]
        C_Retrieve["C.MilvusRetrieve"]
        SearchGroupByOperator["SearchGroupByOperator"]
        HashTable["HashTable"]
    end

    QueryTask -->|"parses"| RetrievePlan
    QueryTask -->|"pins via"| SegmentManager
    RetrievePlan -->|"FFI call"| C_Retrieve
    SearchTask -->|"FFI call"| C_Search
    C_Search --> SearchGroupByOperator
    SearchGroupByOperator --> HashTable
    SegmentLoader -->|"loads segments into"| SegmentManager
```

Sources:
- [internal/querynodev2/tasks/query_task.go:98-125]()
- [internal/querynodev2/segments/segment_loader.go:179-196]()
- [internal/core/src/exec/operator/search-groupby/SearchGroupByOperator.h:23-45]()

Title: Execution Result Reduction Flow

```mermaid
graph LR
    subgraph "ShardDelegator"
        SearchAPI["delegator.Search"]
    end

    subgraph "Workers"
        WorkerNode1["QueryNode Worker 1"]
        WorkerNode2["QueryNode Worker 2"]
    end

    subgraph "Reducer Pipeline"
        InitReducer["segments.InitSearchReducer"]
        ReduceResults["segments.ReduceSearchResults"]
        AdvancedReduce["segments.ReduceAdvancedSearchResults"]
    end

    SearchAPI -->|"dispatch"| WorkerNode1
    SearchAPI -->|"dispatch"| WorkerNode2
    WorkerNode1 -->|"SearchResult"| InitReducer
    WorkerNode2 -->|"SearchResult"| InitReducer
    InitReducer --> ReduceResults
    ReduceResults --> AdvancedReduce
```

Sources:
- [internal/querynodev2/delegator/delegator.go:80-90]()
- [internal/querynodev2/segments/result.go:43-176]()

---

