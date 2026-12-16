<!-- source: DeepWiki mcp.deepwiki.com · repo temporalio/temporal · page 5 Worker Service · fetched 2026-11-19 -->

# Worker Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/collection/concurrent_tx_map.go](common/collection/concurrent_tx_map.go)
- [common/tasks/execution_queue_scheduler_test.go](common/tasks/execution_queue_scheduler_test.go)
- [service/matching/task_gc.go](service/matching/task_gc.go)
- [service/worker/parentclosepolicy/client.go](service/worker/parentclosepolicy/client.go)
- [service/worker/parentclosepolicy/client_mock.go](service/worker/parentclosepolicy/client_mock.go)
- [service/worker/parentclosepolicy/processor.go](service/worker/parentclosepolicy/processor.go)
- [service/worker/parentclosepolicy/workflow.go](service/worker/parentclosepolicy/workflow.go)
- [service/worker/parentclosepolicy/workflow_test.go](service/worker/parentclosepolicy/workflow_test.go)
- [service/worker/scanner/executions/mutable_state_validator.go](service/worker/scanner/executions/mutable_state_validator.go)
- [service/worker/scanner/executions/scavenger.go](service/worker/scanner/executions/scavenger.go)
- [service/worker/scanner/executions/task.go](service/worker/scanner/executions/task.go)
- [service/worker/scanner/executor/executor.go](service/worker/scanner/executor/executor.go)
- [service/worker/scanner/scanner.go](service/worker/scanner/scanner.go)
- [service/worker/scanner/scanner_test.go](service/worker/scanner/scanner_test.go)
- [service/worker/scanner/scheduleinvariants/invariants.go](service/worker/scanner/scheduleinvariants/invariants.go)
- [service/worker/scanner/scheduleinvariants/invariants_test.go](service/worker/scanner/scheduleinvariants/invariants_test.go)
- [service/worker/scanner/scheduleinvariants/workflows.go](service/worker/scanner/scheduleinvariants/workflows.go)
- [service/worker/scanner/taskqueue/scavenger.go](service/worker/scanner/taskqueue/scavenger.go)
- [service/worker/scanner/workflow.go](service/worker/scanner/workflow.go)
- [service/worker/worker.go](service/worker/worker.go)

</details>



The Worker Service (`service/worker`) is the Temporal server component responsible for executing internal, platform-level workflows and activities. These internal workflows handle essential background operations that the Temporal cluster requires for its management and maintenance. This includes batch workflow operations, scheduled workflow management, history archival, namespace cleanup, parent-close policy enforcement, and validation scans. The implementations use the Temporal Go SDK, running against the cluster's own Frontend Service as the entry point to dispatch workflows and activities.

This page provides a high-level overview of the Worker Service's architecture, its lifecycle, and key responsibilities, as well as how it uses Uber FX for dependency injection and component initialization. For detailed technical explanations of each subsystem, refer to the child pages:

- [Batch Operations](#5.1)
- [Scheduler Workflow](#5.2)
- [Archiver](#5.3)
- [Scanner and Namespace Management](#5.4)

---

## Role and Responsibilities

The Worker Service acts as the server’s internal worker process, distinct from user-facing external Temporal workers. It polls internal system task queues, particularly in the `temporal-system` namespace and system queues scoped per namespace, to execute workflows and activities that orchestrate Temporal’s platform-level features.

### Core subsystems run by the Worker Service include:

| Subsystem                | Description                                                                                                     |
|--------------------------|-----------------------------------------------------------------------------------------------------------------|
| **Batcher**              | Executes bulk operations (terminate, cancel, signal, delete, reset) on large sets of workflow executions.       |
| **Scheduler**            | Manages the time-based scheduling engine that triggers workflows on a schedule and enforces overlap policies.   |
| **Delete Namespace**     | Workflow-managed deletion of namespaces and all their executions and metadata to safely remove a namespace.     |
| **Scanner**              | Background subsystems that perform scrubbing and cleanup, such as scanning task queues, executions, history branches, and build IDs. |
| **Parent Close Policy**  | Processes parent-child workflow lifecycle policies, enforcing actions like cascading termination or cancellation. |
| **Replicator**           | Applies replication tasks (e.g., for multi-cluster synchronization) using namespace replication task executor.   |
| **Worker Deployment**    | System workflows that manage worker version deployments and rollouts.                                           |
| **DLQ Worker**           | Processes tasks from the dead-letter queue (failed or expired tasks).                                           |
| **Migration**            | Internal migration workflows for schema or data updates.                                                       |

The Worker Service does not expose APIs externally. Instead, it polls system task queues via Temporal SDK clients created internally. This allows the server to run critical management workflows in a fault-tolerant, scalable manner.

Sources: [service/worker/service.go:42-60](), [service/worker/fx.go:47-58]()

---

## FX Initialization

The Worker Service is constructed entirely with the Uber FX dependency injection framework, enabling modular, reliable component wiring and lifecycle management.

### Composition of the Worker Service FX module:

```mermaid
graph TD
    M["worker.Module"]
    M --> A["migration.Module"]
    M --> B["resource.Module"]
    M --> C["deletenamespace.Module"]
    M --> D["chasmscheduler.Module"]
    M --> D2["callback.Module"]
    M --> D3["scheduler.Module"]
    M --> E["batcher.Module"]
    M --> F["workerdeployment.Module"]
    M --> G["wcicomponent.Module"]
    M --> H["dlq.Module"]
    M --> I["dummy.Module"]
    M --> J["fx.Provide(schedulerpb.NewSchedulerServiceLayeredClient)"]
    M --> K["fx.Provide(NewService)"]
    M --> L["fx.Provide(NewWorkerManager)"]
    M --> N["fx.Provide(PerNamespaceWorkerManagerProvider)"]
    M --> O["fx.Invoke(ServiceLifetimeHooks)"]
```

- Each subsystem registers its workflows and activities as "WorkerComponents" with the dependency graph.
- `NewWorkerManager` initializes the core WorkerManager which manages all system-level workers.
- `PerNamespaceWorkerManagerProvider` provides management for workers scoped per namespace.
- The `ServiceLifetimeHooks` set up startup and shutdown lifecycle hooks to start/stop components.

Sources: [service/worker/fx.go:47-113]()

---

## Service Struct and Lifecycle

The main `Service` struct contains all dependencies and runtime state:

```mermaid
classDiagram
    class Service {
        +log.Logger logger
        +cluster.Metadata clusterMetadata
        +client.Bean clientBean
        +membership.Monitor membershipMonitor
        +persistence.ExecutionManager executionManager
        +persistence.TaskManager taskManager
        +namespace.Registry namespaceRegistry
        +manager.VisibilityManager visibilityManager
        +sdk.ClientFactory sdkClientFactory
        +Config config
        +workerManager workerManager
        +PerNamespaceWorkerManager perNamespaceWorkerManager
        +scanner.Scanner scanner
        +matchingservice.MatchingServiceClient matchingClient
        +nsreplication.TaskExecutor namespaceReplicationTaskExecutor
        +grpc.Server server
        +health.Server healthServer
    }
```

### Startup Procedure

1. The `Service.Start()` method creates or verifies the `system` namespace, ensuring system workflows can run.
2. It starts the membership monitor for service discovery and cluster membership.
3. The `workerManager` and `perNamespaceWorkerManager` start the internal Temporal SDK workers for various components.
4. Health server is enabled for readiness checks.
5. Finally, the gRPC server starts, mainly for health and reflection.

```mermaid
sequenceDiagram
    participant S as "Service"
    participant M as "membership.Monitor"
    participant WM as "worker.workerManager"
    participant PNW as "worker.PerNamespaceWorkerManager"
    participant H as "health.Server"
    participant G as "grpc.Server"

    Note over S: fx.Invoke(ServiceLifetimeHooks)
    S->>M: Start()
    S->>WM: Start()
    S->>PNW: Start()
    S->>H: SetServingStatus("temporal.api.workflowservice.v1.WorkerService", SERVING)
    S->>G: Serve(grpcListener)
```

Sources: [service/worker/service.go:37,45-77](), [service/worker/fx.go:197-199]()

---

## Worker Management Architecture

The Worker Service manages SDK workers through two key layers:

```mermaid
graph TD
    subgraph "Worker Management"
        WM["worker.workerManager"]
        PNW["worker.PerNamespaceWorkerManager"]
    end

    subgraph "System Workers (global)"
        WM --> BA["batcher.Module"]
        WM --> SC["scheduler.Module"]
        WM --> DN["deletenamespace.Module"]
        WM --> WD["workerdeployment.Module"]
        WM --> DL["dlq.Module"]
        WM --> MG["migration.Module"]
    end

    subgraph "Per-Namespace Workers"
        PNW --> NS1["namespace-1 worker"]
        PNW --> NS2["namespace-2 worker"]
    end

    PNW --> REG["namespace.Registry"]
    PNW --> SDK["sdk.ClientFactory"]
```

- **workerManager**: Runs a singleton set of SDK workers for core system internal workflows (batcher, scheduler, namespace deletion, migration, etc). Components implement the `WorkerComponent` interface and each registers their workflows and activities [service/worker/common/interface.go:12-25]().

- **PerNamespaceWorkerManager**: Dynamically manages one or more SDK workers per active namespace, primarily for isolated and rate-limited workflows scoped to individual namespaces. It listens for namespace state changes and starts/stops workers accordingly [service/worker/pernamespaceworker.go:44-66,153]().

This separation allows isolation of per-namespace workloads from global platform workflows.

Sources: [service/worker/fx.go:110-111](), [service/worker/service.go:67-68](), [service/worker/pernamespaceworker.go:44-66](), [service/worker/common/interface.go:12-25]()

---

## Subsystem Components Overview

### Batch Operations (Batcher)

The batcher subsystem executes bulk workflow operations such as terminating, cancelling, signaling, deleting, or resetting many workflows in a batch process. It implements workflows and activities to manage lifecycle and rate limiting for operational efficiency.

For full details, see [Batch Operations](#5.1).

Sources: [service/worker/fx.go:54](), [service/worker/service.go:92-94]()

### Scheduler Workflow

The scheduler subsystem provides time-based workflow scheduling with triggers, buffered workflow starts, overlap policies, and associated activities. It orchestrates workflow generators, invokers, and the backfiller for scheduling and retry.

For full details, see [Scheduler Workflow](#5.2).

Sources: [service/worker/fx.go:53]()

### Archiver

The archiver subsystem manages history archival via a workflow, pump, and handler components. It uses an archival queue factory to efficiently juggle transfer of history events to cold storage.

For full details, see [Archiver](#5.3).

Sources: [service/worker/fx.go:55]()

### Scanner and Namespace Management

The Scanner subsystem implements background scrubbing tasks that scan over task queues, executions, history branches, and build IDs. It includes:

- **TaskQueue Scanner**: Scans and cleans abandoned or invalid task queues
- **History Scanner**: Identifies corrupted or stale branch history data
- **Executions Scanner**: Validates workflow execution records
- **BuildId Scavenger**: Cleans up builds IDs for worker versioning
- **Schedule-Invariants Scanner**: Enforces scheduling consistency via CHASM schedules
- **Namespace Management Workflows**: Includes DeleteNamespace and other system workflows.

For full details, see [Scanner and Namespace Management](#5.4).

Sources: [service/worker/scanner/scanner.go:32-154](), [service/worker/scanner/workflow.go:18-194]()

---

## Internal Worker Manager Implementation

The internal `workerManager` maintains the list of SDK workers for core subsystems. It:

- Creates a default SDK worker on the `temporal-system` namespace's default task queue (`primitives.DefaultWorkerTaskQueue`).
- For each registered Worker Component, it registers their workflows and activities.
- Starts dedicated SDK workers for components that require separate workflow or activity workers.
- Manages start and graceful shutdown via atomic states and logging.

This modularity allows distinct internal workflows and activities to be well encapsulated but executed within a shared process context.

Sources: [service/worker/worker.go:18-108]()

---

## SDK Workflows and Activities

Each Worker subsystem implements one or more Temporal workflows and activities, running on the server’s internal task queues. Examples:

- **Scanner Workflows** (`service/worker/scanner/workflow.go`): Implements `TaskQueueScannerWorkflow`, `HistoryScannerWorkflow`, and `ExecutionsScannerWorkflow`, running housekeeping tasks that scan for anomalies and resource cleanup.

- **Parent Close Policy Workflow** (`service/worker/parentclosepolicy/workflow.go`): Receives signals to enforce policies like terminating or cancelling child workflows when parents close.

- **Execution Scavenger Tasks** (`service/worker/scanner/executions/task.go`): Validates mutable state of workflow executions in batches, reporting validation results.

- **Schedule Invariants Activities** (`service/worker/scanner/scheduleinvariants/invariants.go`): Long-running activities that scan for scheduling invariants based on CHASM schedules.

---

## Configuration and Dynamic Config

The Worker Service uses extensive dynamic configuration (`dynamicconfig` collection) for tuning performance and behavior:

| Config Parameter | Description |
|------------------|--------------|
| `PersistenceMaxQPS` | Maximum QPS limit for calls to persistence layers to avoid overload. |
| `EnableBatcher` | Flag to enable or disable the batcher subsystem globally. |
| `BatcherRPS` | Per-namespace rate limit for batch operations (e.g., terminate/cancel/signals). |
| `EnableParentClosePolicyWorker` | Enable processing workflows enforcing parent close policies. |
| `PerNamespaceWorkerCount` | Number of SDK workers instantiated per namespace for that scope. |
| Throttled logging and visibility store settings | Various parameters to optimize visibility read/write, query conversion, shadow reads, etc. |

Dynamic configuration values allow online tuning without restarts.

Sources: [service/worker/service.go:80-108](), [service/worker/fx.go:149-157]()

---

## Relationship with Other Temporal Services

```mermaid
graph LR
    WS["Worker Service"]
    FS["Frontend Service"]
    HS["History Service"]
    MS["Matching Service"]
    DB[("Persistence")]

    WS -- "SDK Polls" --> FS
    WS -- "RPC (HistoryClient)" --> HS
    WS -- "RPC (MatchingClient)" --> MS
    WS -- "Direct Read/Write" --> DB
```

- The Worker Service polls the Frontend Service task queues using Temporal Go SDK system clients.
- It communicates with the History and Matching services via RPC clients for query and task dispatch.
- For persistence, it performs direct database reads and writes where appropriate.
- The Worker Service does not provide external APIs but acts as an internal execution engine.

Sources: [service/worker/service.go:45-77](), [service/worker/fx.go:60-81](), [common/sdk/factory.go:91-118]()

---

# Summary

The Worker Service is an essential internal Temporal component running system-level workflows and background activities. It leverages the Temporal SDK within the server process to orchestrate subsystems responsible for batch processing, scheduling, archival, scanning, and namespace lifecycle management. Managed via Uber FX with a modular worker component architecture, it ensures internal Temporal management operations run reliably and scalably alongside user-facing workflows.

---

## Child Pages

- 5.1 Batch Operations
- 5.2 Scheduler Workflow
- 5.3 Archiver
- 5.4 Scanner and Namespace Management

---

# Diagrams: Mapping Natural Language Subsystems to Code Entities

### Worker Service Subsystem to FX Modules and WorkerManager Components

```mermaid
graph TD
    WS["Worker Service"]
    BA["Batcher subsystem"] 
    SCH["Scheduler subsystem"]
    DNS["DeleteNamespace subsystem"]
    SCN["Scanner subsystem"]
    PCL["ParentClosePolicy subsystem"]
    REP["Replicator subsystem"]
    WD["WorkerDeployment subsystem"]
    DLQ["DLQ subsystem"]
    MG["Migration subsystem"]

    WS --> FX["worker.Module (Uber FX)"]

    FX --> BA["batcher.Module"]
    FX --> SCH["scheduler.Module"]
    FX --> DNS["deletenamespace.Module"]
    FX --> SCN["scanner.Module (implied in scanner package)"]
    FX --> PCL["parentclosepolicy.Module (conceptual)"]
    FX --> REP["nsreplication.TaskExecutor (injection)"]
    FX --> WD["workerdeployment.Module"]
    FX --> DLQ["dlq.Module"]
    FX --> MG["migration.Module"]

    WS --> WM["worker.workerManager"]
    WM --> BA
    WM --> SCH
    WM --> DNS
    WM --> WD
    WM --> DLQ
    WM --> MG

    WS --> PNW["worker.PerNamespaceWorkerManager"]
    PNW --> NSWORKERS["per-namespace workers"]
```

### Internal Worker Manager to SDK Workers and Components

```mermaid
graph TD
    WM["worker.workerManager"]
    SDKCLIENT["sdk.ClientFactory.GetSystemClient()"]
    DW1["defaultWorker on defaultWorkerTaskQueue"]
    WC1["WorkerComponent: BatchWorkflow"]
    WC2["WorkerComponent: SchedulerWorkflow"]
    WC3["WorkerComponent: ScannerWorkflows"]
    WC4["WorkerComponent: ParentClosePolicyWorkflow"]
    WC5["WorkerComponent: DeleteNamespaceWorkflow"]

    WM --> SDKCLIENT
    SDKCLIENT --> DW1
    DW1 --> WC1
    DW1 --> WC2
    DW1 --> WC3
    DW1 --> WC4
    DW1 --> WC5
```

---

# End of Worker Service Overview

Sources:  
- [service/worker/service.go:30-154]()  
- [service/worker/fx.go:47-113,197-199]()  
- [service/worker/worker.go:18-108]()  
- [service/worker/scanner/scanner.go:35-154]()  
- [service/worker/scanner/workflow.go:18-194]()  
- [service/worker/parentclosepolicy/workflow.go:27-165]()  
- [service/worker/common/interface.go:12-25]()  
- [service/worker/pernamespaceworker.go:44-66,153]()  
- [common/sdk/factory.go:91-118]()

---

