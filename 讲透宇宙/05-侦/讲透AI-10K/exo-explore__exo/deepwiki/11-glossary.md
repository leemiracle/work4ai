<!-- source: DeepWiki mcp.deepwiki.com · repo exo-explore/exo · page 11 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/exo/shared/apply.py](src/exo/shared/apply.py)
- [src/exo/shared/constants.py](src/exo/shared/constants.py)
- [src/exo/shared/tests/test_apply/test_apply_task_lifecycle.py](src/exo/shared/tests/test_apply/test_apply_task_lifecycle.py)
- [src/exo/shared/types/commands.py](src/exo/shared/types/commands.py)
- [src/exo/shared/types/common.py](src/exo/shared/types/common.py)
- [src/exo/shared/types/events.py](src/exo/shared/types/events.py)
- [src/exo/shared/types/state.py](src/exo/shared/types/state.py)
- [src/exo/shared/types/tasks.py](src/exo/shared/types/tasks.py)
- [src/exo/shared/types/worker/runners.py](src/exo/shared/types/worker/runners.py)

</details>



This page provides full technical definitions of codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the **exo** distributed AI inference system. It details their implementation, data flow, key classes, and functions with precise code pointers.

---

## 1. Core System Entities

### Node
The top-level orchestrator that encapsulates all sub-services (Master, Worker, API, Election, Membership, and DownloadCoordinator) on a single machine. It manages the lifecycle of these components and coordinates their interaction through a local event router.
*   **Implementation**: `Node` class in [src/exo/main.py:37-50]().
*   **Key Function**: `Node.create` initializes the networking stack, configures storage paths, and registers mandatory topics [src/exo/main.py:53-67]().

### Master
The cluster-wide coordinator (at most one active per cluster). It is responsible for processing commands, indexing events, maintaining the global state snapshot, and generating execution/placement plans for workers.
*   **Implementation**: `Master` class in [src/exo/master/main.py:122-149]().
*   **Lifecycle**: Managed via the `Election` protocol and session management [src/exo/main.py:128-139]().

### Worker
The local execution manager on every node. It monitors the global state, identifies tasks assigned to its `NodeId`, manages `RunnerSupervisor` instances to execute inference, and runs the main planning loop.
*   **Implementation**: `Worker` class in [src/exo/worker/main.py:65-101]().
*   **Key Function**: `plan_step` loop which evaluates the current state against node resources to determine local tasks [src/exo/worker/main.py:112]().

### Runner
A dedicated execution component (typically a spawned subprocess) that performs the actual MLX inference or image generation. It maintains an explicit state machine (`RunnerIdle` through `RunnerReady`, `RunnerRunning`, and `RunnerFailed`) and communicates with the Worker via inter-process communication (IPC) channels.
*   **Implementation**: `Runner` class in [src/exo/worker/runner/runner.py:84-127]().
*   **Management**: Handled by `RunnerSupervisor`, which controls process isolation, stdio redirection, and task dispatching [src/exo/worker/main.py:62]().

### Instance
A running logical model representation across the cluster. An `Instance` defines which nodes and runners participate in executing a specific model shard topology (e.g., pipeline-parallel or tensor-parallel).
*   **Implementation**: `Instance` dataclass and union types in [src/exo/shared/types/worker/instances.py:1-65]().

### Deployment
A user-initiated persistent model intent that the cluster keeps running. A `Deployment` encapsulates a `DeploymentSpec`, deployment revisions, hold states, crash-loop windows, and maps directly to an active `Instance`.
*   **Implementation**: `Deployment` model and states in [src/exo/shared/types/deployments.py:1-40](), managed in [src/exo/master/deployments.py:1-80]().

Sources: [src/exo/main.py:37-67](), [src/exo/master/main.py:122-149](), [src/exo/worker/main.py:62-112](), [src/exo/shared/types/deployments.py:1-40]()

---

## 2. State & Messaging Concepts

### Event and Command
*   **Command**: An instruction sent by a client or node to the cluster (e.g., `CreateDeployment`, `TextGeneration`, `ResumeDeployment`). Commands are processed by the Master and turned into events. Defined in [src/exo/shared/types/commands.py:22-170]().
*   **Event**: An immutable fact or state transition emitted across the cluster (e.g., `InstanceCreated`, `TaskStatusUpdated`, `NodeTimedOut`). Events are wrapped as `IndexedEvent` objects with a globally unique monotonically increasing index (`idx`). Defined in [src/exo/shared/types/events.py:39-258]().

### State Snapshot
A complete serialization of the global cluster `State` at a given event index. Used when a new node joins or reconnects and requests the event log or state snapshot via `RequestEventLog`.
*   **Implementation**: `State` class in [src/exo/shared/types/state.py:31-79]().

### Namespace
A logical isolation boundary configured via CLI flags or environment variables to separate distinct clusters or testing environments running on the same physical network.
*   **Implementation**: Configured through constants and CLI parsing in [src/exo/shared/constants.py:1-28]().

### Wire Version
A strict compatibility version identifier used across the networking layer to ensure nodes running different software revisions do not corrupt the shared state or exchange incompatible serialization structures.
*   **Implementation**: Enforced via `wire.py`, `wire_versions.txt`, and schema validation.

### Quorum
The requirement for a minimum number of reachable nodes to participate in master election and split-brain resolution. Implemented via majority/minority checks in membership routing.
*   **Implementation**: Membership tracking in [src/exo/routing/membership.py]() and Rust networking in `rust/networking/src/membership.rs`.

### Tombstone
A historical record kept for deleted entities (such as removed deployments via `DeploymentRemoved`) to prevent them from resurrecting or being automatically redeployed after a master restart or network partition heal.
*   **Implementation**: `removed_deployments` mapping in [src/exo/shared/types/state.py:78]() and handling in [src/exo/shared/apply.py:122-123]().

Sources: [src/exo/shared/types/commands.py:22-170](), [src/exo/shared/types/events.py:39-258](), [src/exo/shared/types/state.py:31-79](), [src/exo/shared/apply.py:120-123]()

---

## 3. Model Placement & Sharding Concepts

### Shard
A partitioned subset of model weights and layers assigned to a specific node/runner for execution. Shards can be structured as pipeline shards (`PipelineShardMetadata`) or tensor shards (`TensorShardMetadata`).
*   **Implementation**: Shard metadata definitions in [src/exo/shared/types/worker/shards.py:1-60]().

### Cycle
A closed loop of interconnected nodes discovered in the physical network topology graph (especially via Thunderbolt bridges or high-speed links) that enables high-performance ring-based parallel execution.
*   **Implementation**: Topology cycle detection in [src/exo/shared/topology.py]() and state tracking (`thunderbolt_bridge_cycles`) in [src/exo/shared/types/state.py:67]().

### MlxRing and MlxJaccl
*   **MlxRing**: An execution instance type where model shards communicate sequentially or in a ring over standard TCP/IP networking or point-to-point links.
*   **MlxJaccl**: An execution instance type optimized for **RDMA** (Remote Direct Memory Access) and high-speed device fabrics (such as Apple Thunderbolt bridge networks) to bypass kernel TCP overhead.
*   **Implementation**: Instance creation and MLX backend setup in [src/exo/worker/engines/mlx/utils_mlx.py:1-150]().

### CFG Parallel
Classifier-Free Guidance (CFG) parallelism, a technique used in image generation pipelines (like FLUX) where conditional and unconditional prompt passes are split across available nodes or runners to accelerate sampling.
*   **Implementation**: `DistributedImageModel` and image generation pipelines in [src/exo/worker/engines/image/].

Sources: [src/exo/shared/types/state.py:67](), [src/exo/shared/types/worker/shards.py:1-60](), [src/exo/worker/engines/mlx/utils_mlx.py:1-150]()

---

## 4. Inference & Execution Concepts

### Prefill
The initial phase of LLM inference where the entire input token sequence (prompt) is processed in parallel to populate the Key-Value cache before token-by-token generation begins.
*   **Implementation**: Prefill execution logic in [src/exo/worker/engines/mlx/generator/generate.py:164]().

### KVPrefixCache
An optimization cache that stores and reuses computed Key-Value (KV) attention pairs for common prompt prefixes across multiple requests, avoiding redundant re-computation.
*   **Implementation**: Caching structures in [src/exo/worker/engines/mlx/generator/generate.py:44]().

### Model Card
A structured TOML-based or programmatic metadata definition describing a model's architecture, default parameters, layer counts, sizes, and family compatibility.
*   **Implementation**: `ModelCard` class and registry in [src/exo/shared/models/model_cards.py:1-160]().

### Membership States
The lifecycle states of nodes tracked by the membership subsystem: `Alive`, `Resuming`, `Suspect`, and `Gone`. These states determine reachability timers, timeouts, and when cluster shards should be re-placed.
*   **Implementation**: Membership states in [src/exo/routing/membership.py]() and `rust/networking/src/membership.rs`.

Sources: [src/exo/shared/models/model_cards.py:1-160](), [src/exo/worker/engines/mlx/generator/generate.py:44-164]()

---

## 5. System to Code Architecture Bridges

### Natural Language Request to Code Execution Mapping
The following diagram bridges user-facing terminology (API request, Master placement, Worker task) directly to code entities and file paths.

```mermaid
graph TD
    User[""User API Request""` /v1/chat/completions ] --> API[""API Router""` src/exo/api/main.py ]
    API -- ""Command Sender"" --> Command[""CreateDeployment Command""` src/exo/shared/types/commands.py ]
    Command -- ""COMMANDS Topic"" --> Master[""Master Coordinator""` src/exo/master/main.py ]
    
    subgraph "Master Processing"
        Master --> Placement[""Placement Engine""` src/exo/master/placement.py ]
        Placement --> Event[""InstanceCreated Event""` src/exo/shared/types/events.py ]
    end
    
    Event -- ""GLOBAL_EVENTS Topic"" --> Worker[""Worker Supervisor""` src/exo/worker/main.py ]
    
    subgraph "Worker Execution"
        Worker --> Plan[""Worker Plan Logic""` src/exo/worker/main.py:112 ]
        Plan --> Task[""LoadModel / CreateRunner Task""` src/exo/shared/types/tasks.py ]
        Task --> Supervisor[""RunnerSupervisor""` src/exo/worker/runner/runner.py ]
    end
    
    Supervisor -- ""IPC / Stdio"" --> Runner[""MLX Runner Process""` src/exo/worker/runner/runner.py ]
```
Sources: [src/exo/api/main.py](), [src/exo/master/main.py:122-149](), [src/exo/master/placement.py](), [src/exo/worker/main.py:65-112](), [src/exo/worker/runner/runner.py:84-127]()

### State Evolution and Event Sourcing Mapping
The following diagram illustrates how incoming network events update cluster state via the event application pipeline.

```mermaid
graph LR
    Wire[""Wire Protocol Stream""` src/exo/routing/ ] --> Router[""EventRouter""` src/exo/routing/event_router.py ]
    Router --> Indexed[""IndexedEvent""` src/exo/shared/types/events.py:255 ]
    
    subgraph "State Application"
        Indexed --> Apply[""event_apply()""` src/exo/shared/apply.py:100 ]
        Apply --> Match[""Pattern Match Event Type""` src/exo/shared/apply.py:102 ]
        Match --> NewState[""Updated State""` src/exo/shared/types/state.py:31 ]
    end
    
    NewState --> NodeState[""Node Memory / State Cache""` src/exo/main.py ]
```
Sources: [src/exo/routing/event_router.py:23](), [src/exo/shared/apply.py:100-193](), [src/exo/shared/types/state.py:31-79]()

---

## 6. Comprehensive Glossary Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Node** | Top-level orchestrator encapsulating worker, master, API, and networking services. | [src/exo/main.py:37-50]() |
| **Master** | Cluster-wide coordinator responsible for command processing and state indexing. | [src/exo/master/main.py:122-149]() |
| **Worker** | Local execution manager tracking global state and running tasks. | [src/exo/worker/main.py:65-101]() |
| **Runner** | Subprocess executing model inference with explicit state machine management. | [src/exo/worker/runner/runner.py:84-127]() |
| **Instance** | Logical model execution binding across participating nodes and runners. | [src/exo/shared/types/worker/instances.py:1-65]() |
| **Deployment** | Persistent user-initiated model intent mapped to active instances. | [src/exo/shared/types/deployments.py:1-40]() |
| **Shard** | Partitioned subset of model weights assigned to a node. | [src/exo/shared/types/worker/shards.py:1-60]() |
| **Cycle** | Closed loop of interconnected nodes in the topology graph. | [src/exo/shared/types/state.py:67]() |
| **Namespace** | Isolation boundary separating distinct clusters on the same network. | [src/exo/shared/constants.py:1-28]() |
| **Wire Version** | Protocol version identifier ensuring network node compatibility. | `wire_versions.txt` |
| **Quorum** | Minimum reachable node count required for master election and conflict resolution. | [src/exo/routing/membership.py]() |
| **Tombstone** | Historical record preventing deleted deployments from resurrecting. | [src/exo/shared/apply.py:122-123]() |
| **MlxRing** | Sequential or ring-based instance communication backend. | [src/exo/worker/engines/mlx/utils_mlx.py:1-150]() |
| **MlxJaccl** | RDMA and Thunderbolt-optimized low-latency communication backend. | [src/exo/worker/engines/mlx/utils_mlx.py:51-143]() |
| **RDMA** | Remote Direct Memory Access for high-speed cross-device memory transfers. | [src/exo/shared/types/profiling.py:50]() |
| **Prefill** | Initial parallel prompt token processing phase before token generation. | [src/exo/worker/engines/mlx/generator/generate.py:164]() |
| **KVPrefixCache** | Cache storing attention Key-Value pairs for repeated prompt prefixes. | [src/exo/worker/engines/mlx/generator/generate.py:44]() |
| **CFG parallel** | Classifier-Free Guidance parallelism distributing prompt passes across nodes. | [src/exo/worker/engines/image/]() |
| **Model Card** | TOML metadata describing model architecture, layers, and parameters. | [src/exo/shared/models/model_cards.py:1-160]() |
| **Event / Command** | Immutable state transition facts versus client control instructions. | [src/exo/shared/types/commands.py:22](), [src/exo/shared/types/events.py:39]() |
| **State Snapshot** | Full point-in-time serialization of global cluster state. | [src/exo/shared/types/state.py:31-79]() |
| **Membership states** | Node reachability states (`Alive`, `Resuming`, `Suspect`, `Gone`). | [src/exo/routing/membership.py]() |

Sources: [src/exo/main.py](), [src/exo/master/main.py](), [src/exo/worker/main.py](), [src/exo/shared/apply.py](), [src/exo/shared/types/state.py](), [src/exo/shared/models/model_cards.py]()