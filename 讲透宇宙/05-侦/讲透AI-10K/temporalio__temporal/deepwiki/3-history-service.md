<!-- source: DeepWiki mcp.deepwiki.com · repo temporalio/temporal · page 3 History Service · fetched 2026-11-19 -->

# History Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/adminservice/v1/request_response.pb.go](api/adminservice/v1/request_response.pb.go)
- [api/adminservice/v1/service.pb.go](api/adminservice/v1/service.pb.go)
- [api/adminservicemock/v1/service.pb.mock.go](api/adminservicemock/v1/service.pb.mock.go)
- [api/historyservice/v1/request_response.pb.go](api/historyservice/v1/request_response.pb.go)
- [client/admin/client.go](client/admin/client.go)
- [common/metrics/defs.go](common/metrics/defs.go)
- [proto/internal/temporal/server/api/adminservice/v1/request_response.proto](proto/internal/temporal/server/api/adminservice/v1/request_response.proto)
- [proto/internal/temporal/server/api/adminservice/v1/service.proto](proto/internal/temporal/server/api/adminservice/v1/service.proto)
- [proto/internal/temporal/server/api/historyservice/v1/request_response.proto](proto/internal/temporal/server/api/historyservice/v1/request_response.proto)
- [service/frontend/admin_handler.go](service/frontend/admin_handler.go)
- [service/frontend/admin_handler_test.go](service/frontend/admin_handler_test.go)
- [service/frontend/operator_handler.go](service/frontend/operator_handler.go)
- [service/frontend/operator_handler_test.go](service/frontend/operator_handler_test.go)
- [service/history/handler.go](service/history/handler.go)

</details>



The History Service is the stateful core of Temporal. It is responsible for maintaining the **Mutable State** of workflow executions, persisting the append-only event history, and orchestrating the lifecycle of workflows through a shard-based architecture.

## Overview and Responsibilities

The History Service implements the `HistoryServiceServer` gRPC interface in the `history.Handler` type [service/history/handler.go:77-115](). It acts as the source of truth for all workflow executions, ensuring that state transitions are durable, consistent, and highly available within a distributed cluster.

Key responsibilities include:

1. **State Management**  
   Maintaining `MutableState`, the in-memory representation of the current workflow progress including timers, activities, signals, and commands.

2. **Event Sourcing**  
   Persisting workflow state changes as an immutable sequence of history events in durable storage.

3. **Task Generation**  
   Producing transfer, timer, visibility, and replication tasks as side effects of workflow state changes, which drive external systems.

4. **Shard Ownership**  
   Managing subsets of the total workflow executions via a partitioned sharding model, ensuring horizontal scalability.

5. **Conflict Resolution and Replication**  
   Handling synchronized state replication across multiple clusters for Global Namespaces using the advanced NDC (Next Generation Cross-cluster) replication system.

---

## Core Components and Code Mapping

This diagram illustrates the main components of the History Service and how they correspond to code entities.

```mermaid
flowchart TD
    subgraph "History Service (service/history)"
        Handler["Handler (service/history/handler.go)"]
        Controller["shard.Controller (service/history/shard/controller.go)"]
        Engine["historyEngineImpl (service/history/history_engine.go)"]
    end

    subgraph "Workflow State and Execution"
        MS["MutableState (service/history/api/mutable_state.go)"]
        CHASM["chasm.Engine (chasm/engine.go)"]
    end

    DB["ExecutionManager (persistence.ExecutionManager interface)"]

    Handler -->|"routes to"| Controller
    Controller -->|"manages shard engines"| Engine
    Engine -->|"loads and mutates"| MS
    Engine -->|"integrates"| CHASM
    Engine -->|"persists state and tasks to"| DB
```

This mapping underscores the flow from the external gRPC layer (`Handler`) down to shard-level orchestration (`Engine`), mutable in-memory workflow state (`MutableState`), and durable persistence (`ExecutionManager`).

Sources: [service/history/handler.go:74-115](), [service/history/history_engine.go:106-145](), [service/history/api/create_workflow_util.go:107-123]()  

---

## Shard-Based Architecture

The History Service partitions the workflow execution space into a fixed number of **shards**, configured cluster-wide. Each shard is responsible for the set of workflows mapped to it.

### Routing Requests to Shards

Requests are routed based on **RoutingOptions**, which encapsulate how to direct a history RPC call to the right shard:

- **Shard ID** provided directly for routing.
- **Workflow ID & Namespace ID** are hashed to identify the shard.
- **Task Token** or **Chasm Component Reference** can also be resolved to a shard.

This mechanism ensures that every workflow-related operation hits the responsible shard engine for consistency and performance [proto/internal/temporal/server/api/historyservice/v1/request_response.proto:44-62]().

### Shard Lifecycle and Ownership

Shard lifecycle is managed by the `shard.Controller`, which handles acquiring, renewing, and releasing ownership leases for shards assigned to the host [service/history/handler.go:101,139](). Each shard provides a `ShardContext` abstraction that encapsulates shard-specific configuration, metrics, and the shard's `historyEngineImpl` instance responsible for workflow processing [service/history/history_engine.go:109]().

For detailed lifecycle management, see [Shard Management](#3.3).

---

## The Engine Model

Each shard runs a dedicated `historyEngineImpl`, the central orchestrator for processing all incoming gRPC requests related to workflow executions within that shard [service/history/history_engine.go:106]().

### Request Dispatching

The `Handler` receives incoming gRPC calls and routes them internally to the correct shard's engine instance based on routing rules encoded in the request [service/history/handler.go:77-115](). This ensures all workflow operations for a given shard are executed serially and consistently.

### Core Subsystems Managed by the Engine

- **Queue Processors:**  
  The engine operates background worker loops processing various task queues: Transfer, Timer, Visibility, and Replication tasks. These execute asynchronous work such as scheduling activities, updating visibility indices, and cross-cluster replication [service/history/history_engine.go:113]().

- **Replication System:**  
  The engine integrates the NDC replication components (`HistoryReplicator`, `WorkflowStateReplicator`) which handle eventual consistency by replicating workflow state and events across clusters [service/history/history_engine.go:115-118]().

- **CHASM Integration:**  
  The Componentized Hierarchical State Machine (CHASM) engine manages complex sub-states of workflows and standalone activities, representing them as trees of state machine nodes [service/history/history_engine.go:141]().

For a detailed look at request handling and the engine, see [History Handler and Engine](#3.1).

---

## Core Subsystems (Links to Child Pages)

The History Service is composed of specialized subsystems. Each subsystem is described in its own child page:

| Subsystem                        | Description                                                                                                    |
|---------------------------------|----------------------------------------------------------------------------------------------------------------|
| [History Handler and Engine](#3.1)        | The main `history.Handler` serving gRPC: handles shard routing, health checks, and CHASM standalone activities.           |
| [Mutable State Management](#3.2)           | Manages the in-memory workflow execution state, applying events, persistence, and transaction output mechanics.               |
| [Shard Management](#3.3)                   | Lifecycle, acquisition, loss, and renewal of shard ownership managed by `shard.Controller` and `ShardContext`.               |
| [Task Generation and Queue Processing](#3.4) | Generation of various asynchronous tasks, queue frameworks, and the executor loops that process tasks.                        |
| [Workflow Updates](#3.5)                   | Implementation of workflow update state machine and update admission, processing, and completion protocols.                  |
| [Replication System](#3.6)                  | NDC cross-cluster replication, including history and workflow state replicators, event reapplication, and transaction handling.|
| [Workflow Task Processing](#3.7)           | Workflow task lifecycle: validation, search attribute handling, event generation, and persistence transaction commits.        |

---

## Service Lifecycle and Startup

The History Service lifecycle is orchestrated using Uber FX dependency injection, ensuring controlled startup and shutdown. The following diagram summarizes the startup flow:

```mermaid
graph TD
    Init["fx.In (NewHandlerArgs)"] --> HandlerStart["Handler.Start()"]
    HandlerStart --> ControllerStart["shard.Controller.Start()"]
    ControllerStart --> AcquireShards["Acquire Shard Leases from Persistence"]
    AcquireShards --> EngineInit["Initialize and Start a historyEngineImpl per Shard"]
    EngineInit --> Serve["Start gRPC HistoryServiceServer Serving"]
    
    Serve --> Stop["Handler.Stop()"]
    Stop --> ControllerStop["shard.Controller.Stop()"]
    ControllerStop --> ShardRelease["Release Shard Contexts and Leases"]
```

The service also integrates health checking and aggregation of health signals from persistence and the history subsystem to report overall health during runtime [service/history/handler.go:126-128]().

---

# Summary

The History Service forms the backbone of Temporal’s durable workflow orchestration, combining careful partitioning via shards, a rich engine model per shard, and subsystems that manage mutable state, tasks, replication, and updates. It exposes a coherent gRPC interface and integrates with advanced features like CHASM and global replication for strong consistency and scalability.

For detailed technical dives, consult each child page linked above.

---

### Sources
- [service/history/handler.go:74-115,117-153]()  
- [service/history/history_engine.go:106-145]()  
- [proto/internal/temporal/server/api/historyservice/v1/request_response.proto:44-62]()  
- [service/history/api/create_workflow_util.go:107-123,165-178]()  
- [client/history/client.go:80-98]()

---

