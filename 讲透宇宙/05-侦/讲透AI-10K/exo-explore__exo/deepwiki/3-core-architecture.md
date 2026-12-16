<!-- source: DeepWiki mcp.deepwiki.com · repo exo-explore/exo · page 3 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api.md](docs/api.md)
- [src/exo/api/main.py](src/exo/api/main.py)
- [src/exo/api/tests/test_model_not_ready.py](src/exo/api/tests/test_model_not_ready.py)
- [src/exo/main.py](src/exo/main.py)
- [src/exo/master/main.py](src/exo/master/main.py)
- [src/exo/master/tests/test_master.py](src/exo/master/tests/test_master.py)
- [src/exo/master/tests/test_review2_503_second_instance.py](src/exo/master/tests/test_review2_503_second_instance.py)
- [src/exo/shared/apply.py](src/exo/shared/apply.py)
- [src/exo/shared/tests/test_apply/test_apply_task_lifecycle.py](src/exo/shared/tests/test_apply/test_apply_task_lifecycle.py)
- [src/exo/shared/types/commands.py](src/exo/shared/types/commands.py)
- [src/exo/shared/types/events.py](src/exo/shared/types/events.py)
- [src/exo/shared/types/state.py](src/exo/shared/types/state.py)
- [src/exo/worker/main.py](src/exo/worker/main.py)

</details>



This page explains the fundamental architectural patterns that enable the `exo` distributed AI inference system. It covers the master-worker coordination model, event sourcing for state consistency, the topic-based messaging backbone, and major subsystem boundaries.

## Architectural Overview

`exo` implements a **distributed state machine** where multiple nodes coordinate to run large models across heterogeneous hardware devices. The architecture cleanly separates control plane operations (cluster coordination, consensus, task assignment) from data plane operations (model execution, tensor/pipeline parallelism).

### Core Components and Code Entities

```mermaid
graph TB
    subgraph "Node Process [src/exo/main.py]"
        Node["Node [src/exo/main.py:76]"]
        Router["Router [src/exo/routing/router.py]"]
        Worker["Worker [src/exo/worker/main.py:90]"]
        Master["Master [src/exo/master/main.py]"]
        Election["Election [src/exo/shared/election.py]"]
        Membership["Membership [src/exo/routing/membership.py]"]
        API["API [src/exo/api/main.py]"]
        DC["DownloadCoordinator [src/exo/download/coordinator.py]"]
    end
    
    subgraph "State & Event Definitions [src/exo/shared/]"
        State["State [src/exo/shared/types/state.py:31]"]
        Events["Event [src/exo/shared/types/events.py:222]"]
        Commands["Command [src/exo/shared/types/commands.py:152]"]
    end
    
    subgraph "Execution Layer"
        RunnerSupervisor["RunnerSupervisor [src/exo/worker/runner/supervisor.py]"]
    end
    
    Node --> Router
    Node --> Worker
    Node --> Master
    Node --> Election
    Node --> Membership
    Node --> API
    Node --> DC
    
    Worker --> State
    Master --> State
    API --> State
    
    Worker --> Events
    Master --> Events
    Master --> Commands
    
    Worker --> RunnerSupervisor
```

**Sources:** [src/exo/main.py:76-87](), [src/exo/worker/main.py:90-112](), [src/exo/master/main.py:1-62](), [src/exo/shared/types/state.py:31-72]()

### Key Architectural Principles

| Principle | Implementation | Code Pointer | Benefit |
|-----------|---------------|--------------|---------|
| **Event Sourcing** | All state changes are immutable `Event` objects indexed globally | [src/exo/shared/types/events.py:222-258]() | Strong eventual consistency across distributed nodes |
| **Command-Query Separation** | `Command`s represent asynchronous user/system intent; `Event`s represent facts | [src/exo/shared/types/commands.py:152-170]() | Clear separation of request lifecycle from side-effects |
| **Single Master Indexer** | One elected `Master` node assigns global monotonic indices to events | [src/exo/master/main.py:1-62]() | Total ordering enables deterministic state reconstruction |
| **State Replication** | Every node maintains a local `State` replica by folding the event stream | [src/exo/shared/apply.py:100-193]() | Local decision-making without blocking remote RPCs |
| **Process Isolation** | Inference execution runs in isolated child processes | [src/exo/worker/runner/supervisor.py]() | Fault isolation; GPU/metal runner crashes do not kill the node |

**Sources:** [src/exo/shared/apply.py:100-193](), [src/exo/shared/types/commands.py:152-170](), [src/exo/shared/types/events.py:222-258]()

---

## Major Systems & Subsystems

The `exo` runtime is composed of distinct subsystems working together over a topic-based messaging backbone. Detailed specifications are maintained in the following child pages:

1. **Node Orchestration** — Manages the lifecycle of the `Node` orchestrator, topic registration, and background tasks. For details, see [Node Orchestration](#3.1).
2. **Event Sourcing and State Management** — Explains `IndexedEvent`, state reduction via `apply()`, snapshots, and NACK recovery. For details, see [Event Sourcing and State Management](#3.2).
3. **Master and Worker Roles** — Details the `Master` command processor/indexer and the `Worker` plan loop and `RunnerSupervisor` pool. For details, see [Master and Worker Roles](#3.3).
4. **Election and Failover** — Covers the Paxos-style election protocol, heartbeats, session invalidation, and takeover behavior. For details, see [Election and Failover](#3.4).
5. **Membership and Quorum** — Discusses node reachability, tracking via `MembershipView`, quorum rules, and split-brain handling. For details, see [Membership and Quorum](#3.5).
6. **Deployments and Instance Lifecycle** — Explains `DeploymentSpec` revisions, crash-loop windows, tombstones, and how deployments map to `Instance` and `Runner` objects. For details, see [Deployments and Instance Lifecycle](#3.6).

**Sources:** [src/exo/main.py:76-130](), [src/exo/shared/apply.py:100-193](), [src/exo/worker/main.py:90-112]()

---

## Topic-Based Messaging Backbone

Communication across the cluster relies on a topic-based publish-subscribe mechanism built on top of Rust networking bindings (`exo_rs`). The `Router` registers and routes messages across several dedicated topics defined during node initialization [src/exo/main.py:109-115]():

| Topic | Description | Code Symbol |
|-------|-------------|-------------|
| **Global Events** | Master broadcasts indexed events (`IndexedEvent`) to all nodes | `topics.GLOBAL_EVENTS` |
| **Local Events** | Nodes send unindexed events (`LocalForwarderEvent`) to the master | `topics.LOCAL_EVENTS` |
| **State Snapshots** | Full cluster state snapshots sent to nodes catching up | `topics.STATE_SNAPSHOTS` |
| **Commands** | API and workers dispatch imperative `Command` requests to the master | `topics.COMMANDS` |
| **Election Messages** | Nodes negotiate master selection via `ElectionMessage` | `topics.ELECTION_MESSAGES` |
| **Membership** | Heartbeats and liveness updates tracked by membership views | `topics.MEMBERSHIP` |
| **Download Commands** | Master and worker coordinate model shard fetching | `topics.DOWNLOAD_COMMANDS` |

**Sources:** [src/exo/main.py:109-115](), [src/exo/routing/topics.py:1-15]()

---

## State and Event Flow

The sequence below illustrates how an API request is translated into a cluster command, indexed by the master, processed by a worker, and executed by an isolated runner.

```mermaid
sequenceDiagram
    participant API as API [src/exo/api/main.py]
    participant M as Master [src/exo/master/main.py]
    participant W as Worker [src/exo/worker/main.py]
    participant RS as RunnerSupervisor [src/exo/worker/runner/supervisor.py]

    Note over API: Client sends inference request
    API->>M: ForwarderCommand(TextGeneration) [src/exo/shared/types/commands.py]
    M->>M: _command_processor [src/exo/master/main.py:131]
    M->>M: Generate IndexedEvent(TaskCreated) [src/exo/shared/types/events.py]
    M->>W: Broadcast GLOBAL_EVENTS(IndexedEvent)
    
    W->>W: _event_applier calls apply() [src/exo/shared/apply.py:186]
    Note over W: Local State updated with new Task
    W->>W: plan_step() identifies local work [src/exo/worker/plan.py]
    W->>RS: dispatch_task(TextGeneration)
    
    RS->>RS: Execute in isolated process
    RS->>W: RunnerStatusUpdated(Running)
    W->>M: Send LOCAL_EVENTS(RunnerStatusUpdated)
```

**Sources:** [src/exo/master/main.py:131-180](), [src/exo/worker/main.py:157-190](), [src/exo/shared/apply.py:186-193]()

---

### Child Pages
*   [Node Orchestration](#3.1) — Lifecycle, component management, and topic registration.
*   [Event Sourcing and State Management](#3.2) — Deterministic state reduction, `IndexedEvent`, and apply logic.
*   [Master and Worker Roles](#3.3) — Cluster-wide indexing, planning, and runner supervision.
*   [Election and Failover](#3.4) — Master selection protocol and failover handling.
*   [Membership and Quorum](#3.5) — Node states, reachability timers, and quorum management.
*   [Deployments and Instance Lifecycle](#3.6) — Deployment specs, revisions, holds, and tombstones.

---

