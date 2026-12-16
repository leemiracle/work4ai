<!-- source: DeepWiki mcp.deepwiki.com · repo temporalio/temporal · page 8 Advanced Features · fetched 2026-11-19 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chasm/context.go](chasm/context.go)
- [chasm/context_mock.go](chasm/context_mock.go)
- [chasm/field.go](chasm/field.go)
- [chasm/field_internal.go](chasm/field_internal.go)
- [chasm/field_test.go](chasm/field_test.go)
- [chasm/field_type.go](chasm/field_type.go)
- [chasm/fields_iterator.go](chasm/fields_iterator.go)
- [chasm/fields_iterator_test.go](chasm/fields_iterator_test.go)
- [chasm/lib/activity/library.go](chasm/lib/activity/library.go)
- [chasm/lib/workflow/library.go](chasm/lib/workflow/library.go)
- [chasm/lib/workflow/workflow_test.go](chasm/lib/workflow/workflow_test.go)
- [chasm/library_core.go](chasm/library_core.go)
- [chasm/test_component_test.go](chasm/test_component_test.go)
- [chasm/test_library_test.go](chasm/test_library_test.go)
- [chasm/tree.go](chasm/tree.go)
- [chasm/tree_test.go](chasm/tree_test.go)
- [service/history/interfaces/chasm_tree.go](service/history/interfaces/chasm_tree.go)
- [service/history/interfaces/chasm_tree_mock.go](service/history/interfaces/chasm_tree_mock.go)
- [service/history/workflow/noop_chasm_tree.go](service/history/workflow/noop_chasm_tree.go)

</details>



This page offers a high-level overview of the advanced capabilities in the Temporal server. These include the CHASM component system for stateful workflow state management, the Nexus operation framework for external/internal workflow operations, sophisticated cross-datacenter replication (NDC) mechanisms, management of history branches, and the namespace system that governs multi-tenant isolation and configuration. Each section introduces a key feature and links to child pages with in-depth coverage.

These advanced subsystems form the backbone of Temporal’s extensibility, consistency, and distributed operation. They interact tightly with the core MutableState and History Service layers but present distinct architectural and code boundaries.

For foundational concepts such as task queues and worker dispatch or the persistence layer, see [Matching Service](#4) and [Persistence Layer](#6) respectively.

---

## Feature Overview

| Feature                   | Primary Packages                         | Link                           |
|---------------------------|----------------------------------------|--------------------------------|
| CHASM Component System    | `chasm/`                               | [HSM and CHASM Component Systems](#8.2) |
| Nexus Operations          | `components/nexusoperations/`          | [Nexus Operations](#8.5)       |
| Standalone Activities     | `chasm/lib/activity/`                   | [Standalone Activities](#8.6)  |
| Cross-Datacenter Replication | `service/history/ndc/`                | [Cross-Datacenter Replication](#8.1) |
| History Branch Management | `service/history/workflow/`             | [History Branch Management](#8.3) |
| Namespace System          | `service/worker/namespace/`, `common/namespace/` | [Namespace System](#8.4)       |

**Advanced Feature Architecture - System and Code Entities**

```mermaid
flowchart TB
    subgraph HistoryService["History Service"]
        MutableState["MutableStateImpl"]
        HSM["hsm.Node\n(service/history/hsm/)"]
        ChasmTree["chasm.Node\n(chasm/tree.go)"]
        ChasmEngine["ChasmEngine\n(service/history/chasm_engine.go)"]
        NDC["HistoryReplicator\n(service/history/ndc/)"]
        BranchMgr["HistoryBranchUtil\n(service/history/workflow/)"]
    end

    subgraph FrontendService["Frontend Service"]
        NexusHTTP["NexusHTTPHandler\n(service/frontend/nexus_http_handler.go)"]
        NexusHandler["nexusHandler\n(service/frontend/nexus_handler.go)"]
        CompletionHandler["completionHandler\n(components/nexusoperations/frontend/handler.go)"]
    end

    subgraph NexusOps["Nexus Operations"]
        OpSM["Operation HSM\n(components/nexusoperations/statemachine.go)"]
        CancelSM["Cancelation HSM\n(components/nexusoperations/statemachine.go)"]
        TaskExec["taskExecutor\n(components/nexusoperations/executors.go)"]
        CmdHandler["commandHandler\n(components/nexusoperations/workflow/commands.go)"]
    end

    subgraph NsSystem["Namespace System"]
        NsRegistry["namespace.Registry\n(common/namespace/)"]
        NsReplication["NamespaceReplicationTask"]
    end

    MutableState --> HSM
    MutableState --> ChasmTree
    ChasmEngine --> ChasmTree
    ChasmEngine --> MutableState
    HSM --> OpSM
    OpSM --> CancelSM
    OpSM --> TaskExec
    CmdHandler --> OpSM
    NexusHTTP --> NexusHandler
    NexusHandler --> CmdHandler
    CompletionHandler --> HistoryService
    NDC --> MutableState
    BranchMgr --> MutableState
    NsRegistry --> MutableState
    NsReplication --> NsRegistry
```

Sources: [chasm/tree.go:89-129](), [components/nexusoperations/executors.go:120-122](), [components/nexusoperations/workflow/commands.go:28-32]()

---

## CHASM Component System

CHASM (Component Hierarchy and State Machine) is the foundational component framework enabling durable, hierarchical, stateful execution inside workflows. It models workflow state as a tree of typed components (`Node` structs) that serialize to persistent `ChasmNode` protobuf messages stored in the database. This design supports strong consistency, fine-grained mutation tracking, and automatic task generation integrated with workflow engines.

Component authors define Go structs embedding CHASM field types (e.g., `Field`, `Map`, `Pointer`) representing either data values or subcomponents. The CHASM engine manages:

- Serialization and lazy deserialization
- Dirty state tracking with the `valueState` enum
- Mutation capture and commit via `NodesMutation`
- Versioned state transitions for replication safety
- Pointer resolution between components and data fields

**Key Types in CHASM:**

| Type         | Code Location                 | Role                                                            |
|--------------|------------------------------|-----------------------------------------------------------------|
| `Node`       | [chasm/tree.go:89-141]()     | In-memory representation of persistent node in component tree   |
| `nodeBase`   | [chasm/tree.go:143-180]()    | Shared dependencies, mutation tracking, and metrics             |
| `NodeBackend`| [chasm/tree.go:1176-1193]()  | Interface adapter to `MutableState` persistence and versions    |
| `Engine`     | [chasm/engine.go:16-59]()    | Executor interface driving lifecycle transitions                 |
| `Registry`   | [chasm/tree.go:145]()        | Component type registry for deserialization and instantiation   |

**Node Value Lifecycle State Diagram:**

```mermaid
stateDiagram-v2
    [*] --> valueStateNeedDeserialize: Load from persistence
    valueStateNeedDeserialize --> valueStateSynced: Prepare deserialized value
    valueStateSynced --> valueStateNeedSerialize: Mutate data field
    valueStateSynced --> valueStateNeedSyncStructure: Mutate component structure
    valueStateNeedSerialize --> valueStateSynced: Serialize node data
    valueStateNeedSyncStructure --> valueStateNeedSerialize: Sync subcomponents
```

Two constructors create CHASM trees:

- `NewTreeFromDB` rebuilds from a flat map of persisted `ChasmNode`s [chasm/tree.go:303-333]().
- `NewEmptyTree` creates a fresh root node [chasm/tree.go:359-369]().

For deeper architecture and usage, see [HSM and CHASM Component Systems](#8.2).

Sources: [chasm/tree.go:71-77](), [chasm/tree.go:89-141]()

---

## Nexus Operations

The Nexus framework provides an RPC mechanism for durable asynchronous operations initiated by workflows. Nexus operations encapsulate external calls or internal commands as persistent state machines implemented as CHASM components and HSMs (Hierarchical State Machines).

This framework handles complex lifecycle aspects like invocation, cancellation, retries, result callbacks, and timeout management with persistence guarantees and fault tolerance.

**Typical request -> completion flow:**

```mermaid
sequenceDiagram
    participant Worker
    participant Frontend as "WorkflowHandler"
    participant CmdHandler as "commandHandler"
    participant History as "ChasmEngine"
    participant TaskExec as "taskExecutor"
    participant Handler as "External Nexus Handler"

    Worker->>Frontend: "ScheduleNexusOperation command"
    Frontend->>CmdHandler: "HandleScheduleCommand"
    CmdHandler->>History: "UpdateComponent(Schedule operation)"
    History->>History: "Add Operation HSM node"
    History->>TaskExec: "executeInvocationTask"
    TaskExec->>Handler: "HTTP POST /operation"
    Handler-->>TaskExec: "Result (sync) or pending token"
```

**Nexus Task Types:**

| Task Type       | Trigger                                 | Code Location                        |
|-----------------|---------------------------------------|------------------------------------|
| InvocationTask  | Operation scheduled or rescheduled     | [components/nexusoperations/executors.go:166-166]() |
| CancelationTask | Cancel requested                       | [components/nexusoperations/executors.go:108-113]() |
| BackoffTask    | Retry after transient failure          | [components/nexusoperations/executors.go:84-89]()   |

For comprehensive details, see [Nexus Operations](#8.5).

Sources: [components/nexusoperations/workflow/commands.go:34-40](), [components/nexusoperations/executors.go:73-118]()

---

## Standalone Activities (SAA)

Standalone activities represent an evolution of the Temporal activity model built atop the CHASM framework. Unlike traditional workflow activities tightly coupled with `MutableState`, standalone activities have independent lifecycle management and leverage the CHASM state machine infrastructure.

This design supports advanced behaviors like pause, reset, timeouts, retries, and external dispatch via gRPC handlers, while maintaining semantic parity with workflow activities.

For detailed information, see [Standalone Activities](#8.6).

Sources: [chasm/lib/activity/library.go:5-140]()

---

## Cross-Datacenter Replication (NDC)

The NDC (New Data Consistency) replication subsystem ensures consistency of workflow history and state across multiple Temporal clusters/datacenters.

NDC uses two replication modes:

- **Event-based replication** applies individual history events from remote clusters incrementally.
- **State-based replication** replaces the state when conflicts or divergences occur (via `NodesMutation` snapshots).

The CHASM framework enables mutation tracking at component granularity, facilitating robust state-based replication by serializing and applying `NodesMutation` objects representing all user-state changes for a transaction.

Sources: [chasm/tree.go:154-160](), [tests/xdc/nexus_state_replication_test.go:109-117]()

For full operational model and conflict resolution mechanics, see [Cross-Datacenter Replication](#8.1).

---

## History Branch Management

Temporal manages workflow event histories as *branches* in a versioned fashion. Branches can be forked when workflows are reset or rolled back, enabling parallel histories and enabling consistency and auditability.

Key concepts:

- A **branch token** encapsulates the branch identifier and ancestry for correct event history reconstruction.
- `HistoryBranchUtil` provides utility to create, fork, query, and trim branches and branch tokens in persistent storage.

For in-depth coverage, see [History Branch Management](#8.3).

Sources: [service/history/workflow/history_branch_util.go and related files]()

---

## Namespace System

The namespace system defines Temporal’s multi-tenant isolation and replication domain boundaries.

- Namespaces are registered and updated through the Frontend.
- An in-memory `namespace.Registry` caches namespace metadata actively used by services [common/namespace/registry.go].
- Global namespaces replicate data across clusters with special cross-cluster NDC replication and failover logic.

Namespaces also provide a rich config scoping mechanism for feature gating and policy enforcement.

Sources: [components/nexusoperations/executors.go:167-170](), [components/nexusoperations/workflow/commands.go:41-42]()

For full details, see [Namespace System](#8.4).

---

## Cross-Feature Interaction Summary

The diagram below summarizes how core advanced features integrate around the central MutableState and CHASM tree within the History Service, alongside Nexus operations and Namespace systems.

```mermaid
flowchart LR
    subgraph CoreExecState["Core Execution State"]
        MS["MutableStateImpl"]
        ChasmTree2["chasm.Node tree"]
    end
    MS --> ChasmTree2

    ChasmEngine2["ChasmEngine"] -->|"manages"| ChasmTree2
    ChasmComps["CHASM Components"] -->|"stored in"| ChasmTree2

    NDC2["NDC Replication"] -->|"syncs"| MS
    NsReg["namespace.Registry"] -->|"consulted by"| ChasmEngine2
```

Sources: [chasm/tree.go:89-129](), [components/nexusoperations/executors.go:58-71]()

---

This page introduces the advanced Temporal platform capabilities at a high level and directs readers to dedicated child pages for each feature:

- For the detailed NDC architecture and failover model, see [Cross-Datacenter Replication](#8.1).
- For the full CHASM framework and component authoring guidelines, see [HSM and CHASM Component Systems](#8.2).
- For management of versioned history branches, see [History Branch Management](#8.3).
- For namespace registration, caching, and replication policies, see [Namespace System](#8.4).
- For the Nexus task and state machine framework, see [Nexus Operations](#8.5).
- For the standalone activity lifecycle and dispatch, see [Standalone Activities](#8.6).

Together, these advanced features enable Temporal’s durable, scalable, and extensible orchestration platform for complex distributed workflows.

---

# End of Advanced Features (#8)

---

