<!-- source: DeepWiki mcp.deepwiki.com · repo temporalio/temporal · page 4 Matching Service · fetched 2026-11-19 -->

# Matching Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/matchingservice/v1/request_response.go-helpers.pb.go](api/matchingservice/v1/request_response.go-helpers.pb.go)
- [api/matchingservice/v1/request_response.pb.go](api/matchingservice/v1/request_response.pb.go)
- [api/matchingservice/v1/service.pb.go](api/matchingservice/v1/service.pb.go)
- [api/matchingservice/v1/service_grpc.pb.go](api/matchingservice/v1/service_grpc.pb.go)
- [api/matchingservicemock/v1/service_grpc.pb.mock.go](api/matchingservicemock/v1/service_grpc.pb.mock.go)
- [client/matching/client_gen.go](client/matching/client_gen.go)
- [client/matching/metric_client_gen.go](client/matching/metric_client_gen.go)
- [client/matching/retryable_client_gen.go](client/matching/retryable_client_gen.go)
- [proto/internal/temporal/server/api/matchingservice/v1/request_response.proto](proto/internal/temporal/server/api/matchingservice/v1/request_response.proto)
- [proto/internal/temporal/server/api/matchingservice/v1/service.proto](proto/internal/temporal/server/api/matchingservice/v1/service.proto)
- [service/matching/configs/quotas.go](service/matching/configs/quotas.go)
- [service/matching/handler.go](service/matching/handler.go)

</details>





The Matching Service is the component responsible for dispatching workflow tasks and activity tasks to worker pollers. It manages task queues, buffers unmatched tasks in persistence, and routes pollers to the correct versioned queues. This page covers the service's overall design, its internal object hierarchy, the task dispatch flow, and key configuration.

For details on the internal task queue hierarchy (partition manager, physical queue manager, backlog manager), see [Task Queue Architecture](#4.1). For worker versioning and deployment-aware routing, see [Worker Versioning and Deployment](#4.2). For task dispatch and the matching algorithm, see [Task Dispatch and Matching](#4.3).

---

## Role in the System

The Matching Service acts as the intermediary between the History Service and worker processes, handling the dispatch of tasks and supporting queries and Nexus task operations.

- **From History to Matching**: When the History Service schedules a workflow task or activity task, it invokes the Matching Service RPCs `AddWorkflowTask` or `AddActivityTask` to enqueue these tasks for delivery to workers [service/matching/handler.go:176-205]().
- **From Workers to Matching**: Worker SDKs perform long-poll RPC calls such as `PollWorkflowTaskQueue` and `PollActivityTaskQueue` to receive tasks from the Matching Service [api/matchingservice/v1/request_response.pb.go:44-120]().
- **From Frontend to Matching**: The Frontend Service routes workflow queries and Nexus task dispatch RPCs to the Matching Service for execution and delivery to workers [service/matching/handler.go:312-341]().

### Request flow overview

```mermaid
flowchart LR
    H["History Service"]
    F["Frontend Service"]
    W["Worker SDK"]
    MS["matching.Handler\n(service/matching/handler.go)"]
    P["persistence.TaskManager\n(common/persistence)"]

    H -- "AddWorkflowTask\nAddActivityTask" --> MS
    F -- "QueryWorkflow\nDispatchNexusTask" --> MS
    W -- "PollWorkflowTaskQueue\nPollActivityTaskQueue" --> MS
    MS -- "CreateTasks\nGetTasks" --> P
```

Sources: [service/matching/handler.go:176-202](), [service/matching/matching_engine.go:558-640]()

---

## Service Initialization

The Matching Service is constructed using Uber FX dependency injection. The primary assembly point is `NewHandler` in `service/matching/handler.go`, which accepts a parameter struct `HandlerParams` (populated via `fx.In`) to configure and create both the gRPC handler and the Matching Engine implementation [service/matching/handler.go:89-131]().

```
NewHandler(HandlerParams) → Handler
  └─ NewEngine(...) → matchingEngineImpl (implements Engine)
```

- `Handler` implements the gRPC interface `matchingservice.MatchingServiceServer` [service/matching/handler.go:86-86]().
- The handler controls RPC serving start/stop via a `sync.WaitGroup` (`startWG`), ensuring requests are only served after the engine is ready.
- Calling `Handler.Start()` starts the engine and releases request serving; `Handler.Stop()` stops the engine [service/matching/handler.go:134-142]().

Sources: [service/matching/handler.go:89-135](), [service/matching/matching_engine.go:308-319]()

---

## Core Object Hierarchy

The Matching Service organizes task dispatching through a layered hierarchy of manager objects. Each layer has a distinct role managing partitions, physical queues, backlogs, and matching:

```mermaid
flowchart TD
    E["matchingEngineImpl\n(service/matching/matching_engine.go)"]
    PM["taskQueuePartitionManagerImpl\n(service/matching/task_queue_partition_manager.go)"]
    PQM["physicalTaskQueueManagerImpl\n(service/matching/physical_task_queue_manager.go)"]
    BM["backlogManager (interface)\n(service/matching/backlog_manager.go)"]
    M["matcherInterface\n(service/matching/physical_task_queue_manager.go)"]
    UDM["userDataManager\n(service/matching/task_queue_partition_manager.go)"]

    E -- "partitions map[tqid.PartitionKey]" --> PM
    PM -- "versionedQueues map" --> PQM
    PM -- "userDataManager" --> UDM
    PQM -- "backlogMgr" --> BM
    PQM -- "matcher" --> M
```

| Level           | Type                              | Cardinality                                                                                                                                               |
|-----------------|----------------------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------|
| Engine          | `matchingEngineImpl`              | Single instance per Matching node, manages the overall partitions [service/matching/matching_engine.go:143-143]()                                         |
| Partition       | `taskQueuePartitionManagerImpl`  | Handles one partition defined by `(namespace, task_queue_name, task_type, partition_index)` [service/matching/task_queue_partition_manager.go:74-78]()  |
| Physical Queue  | `physicalTaskQueueManagerImpl`    | Manages one physical queue for `(partition, version)` — one unversioned plus one for each active version [service/matching/physical_task_queue_manager.go:63-63]() |
| Backlog         | `backlogManager` (interface)     | One per physical queue; optionally run a second draining backlog during migration [service/matching/physical_task_queue_manager.go:74-76]()              |
| Matcher         | `matcherInterface`                | One matcher per physical queue handling poller-task matching [service/matching/physical_task_queue_manager.go:102-111]()                                  |

Sources: [service/matching/matching_engine.go:143-178](), [service/matching/task_queue_partition_manager.go:72-110](), [service/matching/physical_task_queue_manager.go:63-97]()

---

## Partition and Physical Queue Keys

The Matching Service uses identifiers from the `common/tqid` package to manage and route tasks:

- **TaskQueue**: Defined by namespace ID, task queue name, and task type.
- **Partition** (`tqid.Partition`): Adds a partition index to the TaskQueue to represent logical shards to scale task queue load [service/matching/task_queue_partition_manager.go:74-78]().
- **PhysicalTaskQueueKey**: Extends the partition by adding a version identifier (either a build ID or unversioned). Each partition has exactly one unversioned physical queue and additional ones for each active version due to worker versioning [service/matching/physical_task_queue_manager.go:60-63]().

```mermaid
flowchart LR
    TQ["tqid.TaskQueue\n(namespace + name + task_type)"]
    PRTN["tqid.Partition\n(task_queue + partition_index)"]
    PTQK["PhysicalTaskQueueKey\n(partition + PhysicalTaskQueueVersion)"]

    TQ --> PRTN --> PTQK
```

Sources: [service/matching/matching_engine.go:456-518](), [service/matching/task_queue_partition_manager.go:74-78]()

---

## gRPC Handler: RPC Surface

The `Handler` struct in `service/matching/handler.go` exposes the full `MatchingServiceServer` interface and delegates all logic to the underlying matching engine.

Key RPCs and delegation paths include:

| RPC                     | Handler Method        | Engine Method                  |
|-------------------------|----------------------|-------------------------------|
| Add workflow task       | `AddWorkflowTask`     | `engine.AddWorkflowTask` [service/matching/handler.go:201-205]()          |
| Add activity task       | `AddActivityTask`     | `engine.AddActivityTask` [service/matching/handler.go:176-180]()          |
| Poll workflow task queue| `PollWorkflowTaskQueue`| `engine.PollWorkflowTaskQueue` [service/matching/handler.go:226-230]()    |
| Poll activity task queue| `PollActivityTaskQueue`| `engine.PollActivityTaskQueue` [service/matching/handler.go:251-255]()    |
| Query workflow          | `QueryWorkflow`       | `engine.QueryWorkflow` [service/matching/handler.go:312-316]()             |
| Cancel worker polls     | `CancelOutstandingWorkerPolls` | `engine.CancelOutstandingWorkerPolls` [service/matching/handler.go:334-338]() |

Each handler method applies operation-specific metric tagging using `opMetricsHandler` before forwarding requests [service/matching/handler.go:144-159]().

Sources: [service/matching/handler.go:176-341]()

---

## Task Dispatch Flow

The Matching Service attempts **synchronous matching** first when a new task arrives — it tries to deliver immediately to a waiting poller. If no pollers are available, the task is **spooled** (persisted) and delivered later by a background backlog reader.

**AddTask flow:**

```mermaid
sequenceDiagram
    participant History as "History Service"
    participant Engine as "matchingEngineImpl"
    participant PartitionMgr as "taskQueuePartitionManagerImpl"
    participant PhysicalQueueMgr as "physicalTaskQueueManagerImpl"
    participant Matcher as "matcherInterface"
    participant BacklogMgr as "backlogManager"

    History->>Engine: "AddWorkflowTask()"
    Engine->>PartitionMgr: "getTaskQueuePartitionManager()"
    PartitionMgr->>PhysicalQueueMgr: "getPhysicalQueue()"
    PhysicalQueueMgr->>Matcher: "Offer()"
    alt "poller waiting"
        Matcher-->>PhysicalQueueMgr: "matched"
        PhysicalQueueMgr-->>PartitionMgr: "syncMatched=true"
    else "no poller"
        Matcher-->>PhysicalQueueMgr: "not matched"
        PhysicalQueueMgr->>BacklogMgr: "SpoolTask()"
    end
```

**PollTask flow (from backlog persistence):**

The backlog manager runs a `taskReader` which reads tasks out of persistence and retries matching them. Pollers block in the matcher awaiting tasks.

```mermaid
sequenceDiagram
    participant Worker as "Worker SDK"
    participant Engine as "matchingEngineImpl"
    participant PhysicalQueueMgr as "physicalTaskQueueManagerImpl"
    participant Matcher as "matcherInterface"
    participant TaskReader as "taskReader goroutine"
    participant History as "History Service"

    Worker->>Engine: "PollWorkflowTaskQueue()"
    Engine->>PhysicalQueueMgr: "PollTask()"
    PhysicalQueueMgr->>Matcher: "Poll() [blocks]"
    TaskReader->>TaskReader: "Read from Persistence"
    TaskReader->>Matcher: "AddSpooledTaskToMatcher()"
    Matcher-->>PhysicalQueueMgr: "task"
    PhysicalQueueMgr-->>Engine: "internalTask"
    Engine->>History: "RecordWorkflowTaskStarted()"
    History-->>Engine: "ok"
    Engine-->>Worker: "PollWorkflowTaskQueueResponse"
```

Sources: [service/matching/task_queue_partition_manager.go:310-388](), [service/matching/physical_task_queue_manager.go:451-507](), [service/matching/matching_engine.go:643-826]()

---

## Backlog Manager Variants

The Matching Service supports multiple backlog manager implementations, selected based on configuration and fairness state stored as user data:

| Implementation          | Condition                                                              |
|-------------------------|------------------------------------------------------------------------|
| `backlogManagerImpl` (classic) | Default fallback when `NewMatcher` flag is false [service/matching/backlog_manager_test.go:130-138]() |
| `priBacklogManagerImpl` (priority) | Enabled when `NewMatcher` flag is true but fairness is disabled [service/matching/backlog_manager_test.go:118-129]() |
| `fairBacklogManagerImpl` (fairness) | Enabled when fairness mode is enabled [service/matching/backlog_manager_test.go:106-117]()                 |

During migration between backlog types, a secondary "drain" backlog manager runs in parallel (`drainBacklogMgr`), to drain old-style tasks without dropping them [service/matching/physical_task_queue_manager.go:74-76]().

Sources: [service/matching/physical_task_queue_manager.go:74-76](), [service/matching/backlog_manager_test.go:103-138]()

---

## User Data Management

User data contains per-task-queue metadata held in persistence and disseminated across all partitions in-memory. It includes:

- Worker versioning rules (Build ID assignment and routing)
- Fairness state
- Deployment version routing configuration

**Ownership rule:** The root partition of the *workflow* task queue is the sole writer of user data. All other partitions, including activity queues and non-root partitions, acquire user data by long-polling the root.

The `userDataManager` abstracts fetching, caching, and notifying changes to partition managers, and lives in `task_queue_partition_manager.go` [service/matching/task_queue_partition_manager.go:72-86]().

Sources: [service/matching/task_queue_partition_manager.go:72-86]()

---

## Partition Manager Lifecycle

Partitions (instances of `taskQueuePartitionManagerImpl`) are loaded lazily on-demand and unloaded based on idleness or membership changes.

- **Load triggers** (`loadCause`): Initiated on task addition, poll request, or query request.
- **Unload triggers** (`unloadCause`): Triggered due to inactivity exceeding `MaxTaskQueueIdleTime`, ring membership change causing loss of ownership, or server shutdown.

Sources: [service/matching/matching_engine.go:344-398](), [service/matching/matching_engine.go:428-518]()

---

## Sticky Task Queues

Sticky task queues optimize worker affinity by routing workflow tasks to the same worker that completed a previous task, enabling cache locality:

- Sticky queues are ephemeral and *not* proactively created. The engine accesses sticky task queue partitions with `create=false`.
- If no poller has arrived within a configured `stickyPollerUnavailableWindow` (default 10s), the sticky queue is marked unavailable.
- Sticky queues do not participate in the partition tree or fairness mode.

Sources: [service/matching/matching_engine.go:70-73](), [service/matching/matching_engine.go:566-600]()

---

## Poller Tracking

The Matching Service tracks outstanding pollers by `workerInstanceKey` to allow efficient bulk cancellation during worker shutdown:

| Field              | Type                 | Purpose                                                                   |
|--------------------|----------------------|---------------------------------------------------------------------------|
| `workerPollerTracker` | `workerPollerTracker` | Tracks registered pollers per worker instance for cancellation [service/matching/matching_engine.go:137-140]() |

Sources: [service/matching/matching_engine.go:137-140](), [service/matching/matching_engine.go:164-168]()

---

## Key Configuration

The Matching Service is configured via the `Config` struct in `service/matching/config.go` defining tunable parameters. Important settings include:

| Field              | Dynamic Config Key               | Description                                           |
|--------------------|---------------------------------|-------------------------------------------------------|
| `RangeSize`        | —                               | Size for leasing blocks of task IDs from persistence  |
| `SyncMatchWaitDuration` | `MatchingSyncMatchWaitDuration` | Time duration to wait for pollers in sync match attempts |
| `MaxTaskQueueIdleTime` | `MatchingMaxTaskQueueIdleTime` | Timeout after which idle partitions are unloaded     |
| `NewMatcherSub`    | `MatchingUseNewMatcher`          | Enables priority backlog manager                       |
| `EnableFairnessSub`| `MatchingEnableFairness`         | Enables fairness backlog manager                      |

Sources: [service/matching/config.go:19-134]()

---

## Nexus Task Dispatch

Matching Service supports Nexus task dispatch via synchronous RPC `DispatchNexusTask`:

- The dispatch call blocks until a Nexus task is accepted by a matching poller or the caller's context deadline expires.
- This synchronous dispatch aids operation workflows coordinating external system tasks via the Nexus subsystem [api/matchingservice/v1/service.pb.go:50-60](), [service/matching/physical_task_queue_manager.go:106-108]().

Sources: [service/matching/matching_engine.go:161-161](), [service/matching/physical_task_queue_manager.go:106-108]()

---

## Workflow Query Dispatch

Workflow queries are dispatched synchronously through the Matching Service RPC `QueryWorkflow`:

- The engine creates an in-memory result channel keyed by an internal task ID.
- When the worker responds to the query task, the engine routes the query result back to the awaiting client.

Sources: [service/matching/matching_engine.go:148-148](), [service/matching/matching_engine.go:695-741]()

---

# Code Entity Mapping Diagrams

## Matching Service Logical Components and Code Entities

```mermaid
flowchart TD
    Handler["matching.Handler (service/matching/handler.go)"]
    Engine["matchingEngineImpl (service/matching/matching_engine.go)"]
    PartitionMgr["taskQueuePartitionManagerImpl (service/matching/task_queue_partition_manager.go)"]
    PhysicalQueueMgr["physicalTaskQueueManagerImpl (service/matching/physical_task_queue_manager.go)"]
    BacklogMgr["backlogManager (service/matching/backlog_manager.go)"]
    Matcher["matcherInterface (service/matching/physical_task_queue_manager.go)"]
    UserDataMgr["userDataManager (service/matching/task_queue_partition_manager.go)"]

    Handler --> Engine
    Engine --> PartitionMgr
    PartitionMgr --> PhysicalQueueMgr
    PhysicalQueueMgr --> BacklogMgr
    PhysicalQueueMgr --> Matcher
    PartitionMgr --> UserDataMgr
```

Sources: [service/matching/handler.go:89-131](), [service/matching/matching_engine.go:143-178](), [service/matching/task_queue_partition_manager.go:72-110](), [service/matching/physical_task_queue_manager.go:63-97]()

---

## Matching Service RPC Handlers and Engine Methods

```mermaid
flowchart LR
    AddActivityTask["AddActivityTask RPC\n(service/matching/handler.go)"]
    AddWorkflowTask["AddWorkflowTask RPC\n(service/matching/handler.go)"]
    PollWorkflowTaskQueue["PollWorkflowTaskQueue RPC\n(service/matching/handler.go)"]
    PollActivityTaskQueue["PollActivityTaskQueue RPC\n(service/matching/handler.go)"]
    QueryWorkflow["QueryWorkflow RPC\n(service/matching/handler.go)"]
    CancelPolls["CancelOutstandingWorkerPolls RPC\n(service/matching/handler.go)"]

    EngineAddActivityTask["engine.AddActivityTask()"]
    EngineAddWorkflowTask["engine.AddWorkflowTask()"]
    EnginePollWorkflowTaskQueue["engine.PollWorkflowTaskQueue()"]
    EnginePollActivityTaskQueue["engine.PollActivityTaskQueue()"]
    EngineQueryWorkflow["engine.QueryWorkflow()"]
    EngineCancelPolls["engine.CancelOutstandingWorkerPolls()"]

    AddActivityTask --> EngineAddActivityTask
    AddWorkflowTask --> EngineAddWorkflowTask
    PollWorkflowTaskQueue --> EnginePollWorkflowTaskQueue
    PollActivityTaskQueue --> EnginePollActivityTaskQueue
    QueryWorkflow --> EngineQueryWorkflow
    CancelPolls --> EngineCancelPolls
```

Sources: [service/matching/handler.go:176-341]()

---

# Summary

The Matching Service is the essential Temporal component that matches tasks generated by the History Service with pollers from worker SDKs. It efficiently manages tasks through a hierarchical queue model using partitions, physical queues, and backlog/priority managers, in addition to sophisticated features like versioning and sticky queues. The service exposes a comprehensive gRPC interface handled by a dedicated `Handler` that delegates to the main matching engine implementation. Key operational dynamics include synchronous match attempts, background backlog reads, and integration with worker versioning and Nexus task dispatch.

For detailed information on internal task queue architecture, worker versioning, and task dispatch logic, refer to these child pages:
- [Task Queue Architecture](#4.1)
- [Worker Versioning and Deployment](#4.2)
- [Task Dispatch and Matching](#4.3)

Sources: Full page citations above.

---

