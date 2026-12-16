<!-- source: DeepWiki mcp.deepwiki.com · repo milvus-io/milvus · extra page Segment Assignment and Distribution · fetched 2026-11-19 -->

# Segment Assignment and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/mocks/mock_querynode.go](internal/mocks/mock_querynode.go)
- [internal/mocks/mock_querynode_client.go](internal/mocks/mock_querynode_client.go)
- [internal/querycoordv2/balance/mock_balancer.go](internal/querycoordv2/balance/mock_balancer.go)
- [internal/querycoordv2/balance/utils.go](internal/querycoordv2/balance/utils.go)
- [internal/querycoordv2/checkers/balance_checker.go](internal/querycoordv2/checkers/balance_checker.go)
- [internal/querycoordv2/checkers/balance_checker_test.go](internal/querycoordv2/checkers/balance_checker_test.go)
- [internal/querycoordv2/checkers/channel_checker.go](internal/querycoordv2/checkers/channel_checker.go)
- [internal/querycoordv2/checkers/channel_checker_test.go](internal/querycoordv2/checkers/channel_checker_test.go)
- [internal/querycoordv2/checkers/checker.go](internal/querycoordv2/checkers/checker.go)
- [internal/querycoordv2/checkers/controller.go](internal/querycoordv2/checkers/controller.go)
- [internal/querycoordv2/checkers/controller_base_test.go](internal/querycoordv2/checkers/controller_base_test.go)
- [internal/querycoordv2/checkers/controller_test.go](internal/querycoordv2/checkers/controller_test.go)
- [internal/querycoordv2/checkers/index_checker.go](internal/querycoordv2/checkers/index_checker.go)
- [internal/querycoordv2/checkers/index_checker_test.go](internal/querycoordv2/checkers/index_checker_test.go)
- [internal/querycoordv2/checkers/leader_checker.go](internal/querycoordv2/checkers/leader_checker.go)
- [internal/querycoordv2/checkers/leader_checker_test.go](internal/querycoordv2/checkers/leader_checker_test.go)
- [internal/querycoordv2/checkers/segment_checker.go](internal/querycoordv2/checkers/segment_checker.go)
- [internal/querycoordv2/checkers/segment_checker_test.go](internal/querycoordv2/checkers/segment_checker_test.go)
- [internal/querycoordv2/handlers.go](internal/querycoordv2/handlers.go)
- [internal/querycoordv2/meta/coordinator_broker.go](internal/querycoordv2/meta/coordinator_broker.go)
- [internal/querycoordv2/meta/coordinator_broker_test.go](internal/querycoordv2/meta/coordinator_broker_test.go)
- [internal/querycoordv2/meta/mock_broker.go](internal/querycoordv2/meta/mock_broker.go)
- [internal/querycoordv2/mocks/mock_querynode.go](internal/querycoordv2/mocks/mock_querynode.go)
- [internal/querycoordv2/session/cluster.go](internal/querycoordv2/session/cluster.go)
- [internal/querycoordv2/session/mock_cluster.go](internal/querycoordv2/session/mock_cluster.go)
- [internal/querycoordv2/task/action.go](internal/querycoordv2/task/action.go)
- [internal/querycoordv2/task/executor.go](internal/querycoordv2/task/executor.go)
- [internal/querycoordv2/task/mock_scheduler.go](internal/querycoordv2/task/mock_scheduler.go)
- [internal/querycoordv2/task/scheduler.go](internal/querycoordv2/task/scheduler.go)
- [internal/querycoordv2/task/task.go](internal/querycoordv2/task/task.go)
- [internal/querycoordv2/task/task_test.go](internal/querycoordv2/task/task_test.go)
- [internal/querycoordv2/task/utils.go](internal/querycoordv2/task/utils.go)
- [internal/querycoordv2/task/utils_test.go](internal/querycoordv2/task/utils_test.go)
- [internal/util/mock/grpc_querynode_client.go](internal/util/mock/grpc_querynode_client.go)
- [internal/util/wrappers/qn_wrapper.go](internal/util/wrappers/qn_wrapper.go)
- [pkg/metrics/querycoord_metrics.go](pkg/metrics/querycoord_metrics.go)
- [tests/integration/replicas/load/load_test.go](tests/integration/replicas/load/load_test.go)
- [tests/integration/util_collection.go](tests/integration/util_collection.go)
- [tests/integration/util_insert_test.go](tests/integration/util_insert_test.go)

</details>



## Purpose and Scope

This page documents the lifecycle of segment assignment and distribution within the Milvus QueryCoord and QueryNode components. It covers how segments are tracked in metadata, how loading requests are scheduled and executed, and how distribution snapshots are maintained to ensure query consistency. This includes the roles of the `TargetManager`, `CollectionObserver`, `TaskScheduler`, and `DistributionManager`.

## Overview

Segment assignment is the process by which QueryCoord determines which QueryNodes should host specific segments and manages the transition of these segments from storage to memory. Distribution refers to the live state of which segments are currently loaded on which nodes.

The system uses a **Target-based model**:
1.  **Next Target**: The desired state of segment distribution (what should be loaded).
2.  **Current Target**: The state currently being served to clients.
3.  **Distribution**: The actual physical location of segments reported by QueryNodes.

**Diagram: Segment Assignment and Distribution Architecture**

```mermaid
graph TD
    subgraph "QueryCoord v2"
        TM["TargetManager<br/>internal/querycoordv2/meta/target_manager.go"]
        TO["TargetObserver<br/>internal/querycoordv2/observers/target_observer.go"]
        CO["CollectionObserver<br/>internal/querycoordv2/observers/collection_observer.go"]
        TS["TaskScheduler<br/>internal/querycoordv2/task/scheduler.go"]
        EX["Executor<br/>internal/querycoordv2/task/executor.go"]
        DM["DistributionManager<br/>internal/querycoordv2/meta/segment_dist_manager.go"]
    end

    subgraph "QueryNode"
        DH["DistHandler<br/>internal/querycoordv2/dist/dist_handler.go"]
        QN["QueryNode Service"]
    end

    TO -->|"Update Next Target"| TM
    CO -->|"Monitor Load Status"| TM
    TS -->|"Schedule Load/Move"| EX
    EX -->|"LoadSegments RPC"| QN
    QN -->|"Heartbeat/Dist"| DH
    DH -->|"Update Distribution"| DM
    TM -.->|"Compare with Dist"| TS
```
Sources: [internal/querycoordv2/server.go:91-117](), [internal/querycoordv2/meta/target_manager.go:79-88](), [internal/querycoordv2/observers/target_observer.go:76-84]()

## Target Management

The `TargetManager` maintains the mapping of segments to collections and partitions for both "Current" and "Next" targets.

### Target Scopes
Milvus defines multiple scopes for targets to handle transitions:
- `CurrentTarget`: The version of segments currently used for search/query [internal/querycoordv2/meta/target_manager.go:46]().
- `NextTarget`: The goal state containing newly added segments or updated configurations [internal/querycoordv2/meta/target_manager.go:47]().

### Target Update Flow
1.  **Next Target Update**: The `TargetObserver` periodically pulls recovery info from DataCoord via the `Broker` [internal/querycoordv2/observers/target_observer.go:165-195]().
2.  **Recovery Info**: `GetRecoveryInfoV2` provides the list of VChannels and Sealed Segments that need to be loaded [internal/querycoordv2/meta/target_manager.go:140-153]().
3.  **Promotion**: Once the segments in the `NextTarget` are fully loaded across all replicas, the `CollectionObserver` promotes the `NextTarget` to `CurrentTarget` [internal/querycoordv2/meta/target_manager.go:102-134]().

Sources: [internal/querycoordv2/meta/target_manager.go:43-77](), [internal/querycoordv2/meta/target_manager.go:139-153](), [internal/querycoordv2/observers/target_observer.go:162-206]()

## Task Scheduling and Execution

The `task.Scheduler` and `task.Executor` handle the asynchronous execution of segment loading, releasing, and moving.

### Task Types
The system defines several task types for segment management:
- `TaskTypeGrow`: Load new segments or subscribe to channels [internal/querycoordv2/task/scheduler.go:48]().
- `TaskTypeReduce`: Release segments or unsubscribe from channels [internal/querycoordv2/task/scheduler.go:49]().
- `TaskTypeMove`: Balance segments between nodes [internal/querycoordv2/task/scheduler.go:50]().
- `TaskTypeUpdate`: Update segment metadata or load scope [internal/querycoordv2/task/scheduler.go:51]().

### Execution Capacity
The `Executor` calculates execution capacity based on node CPU resources and configured parallelism factors:
- **Total Capacity**: Calculated as `CPUNum * QueryNodeTaskParallelismFactor` [internal/querycoordv2/task/executor.go:105-114]().
- **Channel Task Capacity**: Reserved fraction of total capacity for channel-related tasks [internal/querycoordv2/task/executor.go:117-131]().
- **Non-Channel Task Capacity**: Remaining capacity for segment and leader tasks [internal/querycoordv2/task/executor.go:137-144]().

**Diagram: Task Execution Lifecycle**

```mermaid
sequenceDiagram
    participant S as Scheduler
    participant Q as TaskQueue
    participant E as Executor
    participant QN as QueryNode

    S->>Q: Add(Task)
    S->>E: Execute(Task, Step)
    E->>E: checkCapacity()
    alt Capacity Available
        E->>QN: LoadSegmentsRequest
        QN-->>E: LoadSegmentsResponse
        E->>E: removeTask()
        E-->>S: Task Success
    else Pool Full
        E-->>S: Task Rejected
    end
```
Sources: [internal/querycoordv2/task/scheduler.go:47-54](), [internal/querycoordv2/task/executor.go:105-144](), [internal/querycoordv2/task/executor.go:149-196]()

## Distribution Handling

Distribution management tracks where segments actually reside in the cluster, as reported by QueryNodes.

### DistHandler and Heartbeats
The `DistHandler` processes updates from QueryNodes, typically arriving via heartbeats or explicit distribution reports. It updates the `DistributionManager` which maintains the mapping of `NodeID -> SegmentID`.

### Collection Observer
The `CollectionObserver` is responsible for monitoring the progress of collection loading. It performs two main functions:
1.  **Observe Timeout**: Checks if a collection has exceeded its `LoadTimeoutSeconds`. If so, it cancels the load and releases metadata [internal/querycoordv2/observers/collection_observer.go:175-196]().
2.  **Observe Load Status**: Compares the physical `Distribution` against the `Target`. When the distribution matches the target for all replicas, the collection status is updated to `Loaded` [internal/querycoordv2/observers/collection_observer.go:215-230]().

Sources: [internal/querycoordv2/observers/collection_observer.go:44-61](), [internal/querycoordv2/observers/collection_observer.go:170-173](), [internal/querycoordv2/observers/collection_observer.go:175-213]()

## Load Scope and Segment Actions

Segment loading can be partial or full, defined by the `LoadScope`.

| Action Type | Description |
| :--- | :--- |
| `ActionTypeGrow` | Standard load of a new segment [internal/querycoordv2/task/executor.go:216](). |
| `ActionTypeUpdate` | Update existing loaded segment metadata [internal/querycoordv2/task/executor.go:216](). |
| `ActionTypeStatsUpdate` | Load only JSON statistics for the segment [internal/querycoordv2/task/executor.go:216](). |
| `ActionTypeReopen` | Force reload/reopen of a segment [internal/querycoordv2/task/executor.go:216](). |
| `ActionTypeReduce` | Release/unload a segment [internal/querycoordv2/task/executor.go:220](). |

### Segment Load RPC
When `loadSegment` is called, the QueryCoord sends a `querypb.LoadSegmentsRequest` to the QueryNode. This request includes `SegmentLoadInfo` which contains the storage paths for binlogs and index files [internal/querycoordv2/task/utils.go:128-170]().

Sources: [internal/querycoordv2/task/executor.go:214-222](), [internal/querycoordv2/task/utils.go:128-170]()

## Distribution Synchronization Logic

To maintain consistency, QueryCoord performs periodic synchronization:

1.  **Init Phase**: Upon QueryCoord startup, the `TargetObserver` triggers an initial target update for all collections in meta [internal/querycoordv2/observers/target_observer.go:174-179]().
2.  **Ticker Loop**: A background goroutine runs at `UpdateNextTargetInterval` to refresh targets and clean up stale metadata [internal/querycoordv2/observers/target_observer.go:165-181]().
3.  **Manual Trigger**: Users calling `LoadCollection` or `ReleaseCollection` trigger manual updates through internal coordinator workflows [internal/querycoordv2/observers/target_observer.go:207-228]().

Sources: [internal/querycoordv2/observers/target_observer.go:131-148](), [internal/querycoordv2/observers/target_observer.go:162-181]()

## Error Handling and Retries

The system uses `merr` (Milvus Error) to classify failures during distribution:
- **Retryable Errors**: Errors like `ErrServiceNotReady` or `ErrCollectionNotFullyLoaded` trigger task retries in the scheduler [pkg/util/merr/errors.go:59-76]().
- **Non-Retryable Errors**: Permanent failures like `ErrParameterInvalid` or `ErrCollectionNotFound` cause the task to fail and require manual intervention or higher-level rollbacks [pkg/util/merr/utils.go:72-93]().

Sources: [pkg/util/merr/errors.go:57-90](), [pkg/util/merr/utils.go:72-93]()

---

