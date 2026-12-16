<!-- source: DeepWiki mcp.deepwiki.com · repo hyunwoongko/nanoRLHF · page 3 nanoray: Distributed Computing Runtime · fetched 2026-12-07 -->

# nanoray: Distributed Computing Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/one_step.png](assets/one_step.png)
- [nanorlhf/nanoray/__init__.py](nanorlhf/nanoray/__init__.py)
- [nanorlhf/nanoray/api/initialization.py](nanorlhf/nanoray/api/initialization.py)
- [nanorlhf/nanoray/core/task.py](nanorlhf/nanoray/core/task.py)
- [nanorlhf/nanoray/scheduler/node_state.py](nanorlhf/nanoray/scheduler/node_state.py)
- [nanorlhf/nanoray/scheduler/scheduler.py](nanorlhf/nanoray/scheduler/scheduler.py)
- [nanorlhf/nanosets/io/json_io.py](nanorlhf/nanosets/io/json_io.py)
- [nanorlhf/nanosets/utils.py](nanorlhf/nanosets/utils.py)
- [tests/nanoray/pg_test.py](tests/nanoray/pg_test.py)

</details>



This document describes `nanoray`, a minimal distributed computing runtime inspired by Ray. It provides the foundational infrastructure for distributed execution across multiple nodes, including task scheduling, resource allocation, remote procedure calls (RPC), and placement group management. The runtime enables coordination between distributed workers in the nanoRLHF system, particularly for orchestrating actor-critic training and rollout generation during RLHF workflows.

For details on how nanoray is used in the RLHF training pipeline, see [nanoverl: RLHF Training Framework](#7). For information on 3D parallelism within individual workers, see [nanotron: 3D Parallelism Engine](#4).

**Sources:** [README.md:48-54](), [nanorlhf/nanoray/__init__.py:1-18]()

---

## System Architecture

nanoray implements a **driver-worker** architecture where a central `Session` coordinates task execution across distributed `Worker` nodes. The runtime separates concerns into four key layers:

```mermaid
graph TB
    subgraph "Driver Layer"
        Session["Session<br/>• Scheduler<br/>• Router<br/>• RpcClient<br/>• Local workers"]
    end
    
    subgraph "Scheduling Layer"
        Scheduler["Scheduler<br/>• Task queue<br/>• Policy (RoundRobin/FIFO)<br/>• Resource tracking<br/>• PlacementGroup registry"]
        NodeState["NodeState<br/>• total/used/reserved CPUs<br/>• total/used/reserved GPUs<br/>• custom resources"]
    end
    
    subgraph "Execution Layer"
        Worker["Worker<br/>• ObjectStore<br/>• execute_task()<br/>• Actor management"]
        RemoteWorkerProxy["RemoteWorkerProxy<br/>• RPC forwarding<br/>• execute_task()"]
    end
    
    subgraph "Communication Layer"
        RpcServer["RpcServer<br/>• HTTP endpoint<br/>• Token auth<br/>• JSON request/response"]
        RpcClient["RpcClient<br/>• NodeRegistry<br/>• HTTP requests"]
        Router["Router<br/>• Address resolution<br/>• Token management"]
    end
    
    Session --> Scheduler
    Scheduler --> NodeState
    Scheduler --> Worker
    Scheduler --> RemoteWorkerProxy
    RemoteWorkerProxy --> RpcClient
    RpcClient --> RpcServer
    RpcServer --> Worker
    Session --> Router
```

**Key Components:**

| Component | Purpose | Location |
|-----------|---------|----------|
| `Session` | User-facing API for task submission and object retrieval | [nanorlhf/nanoray/api/session.py]() |
| `Scheduler` | Task queue management, node selection, resource allocation | [nanorlhf/nanoray/scheduler/scheduler.py:37-425]() |
| `NodeState` | Per-node resource tracking (CPUs, GPUs, custom resources) | [nanorlhf/nanoray/scheduler/node_state.py:8-161]() |
| `Worker` | Local task execution and actor lifecycle management | [nanorlhf/nanoray/runtime/worker.py]() |
| `RemoteWorkerProxy` | Proxy for remote workers via RPC | [nanorlhf/nanoray/network/proxy.py]() |
| `RpcServer` | HTTP server for remote task execution | [nanorlhf/nanoray/network/rpc_server.py]() |
| `RpcClient` | HTTP client for submitting remote tasks | [nanorlhf/nanoray/network/rpc_client.py]() |

**Sources:** [nanorlhf/nanoray/api/initialization.py:53-178](), [nanorlhf/nanoray/scheduler/scheduler.py:37-75](), Diagram 3 from system overview

---

## Runtime Initialization

The `init()` function bootstraps the distributed runtime by creating workers, starting RPC servers, and assembling a ready-to-use `Session`.

### NodeConfig Specification

Each node is described by a `NodeConfig` dataclass:

```python
@dataclass(frozen=True)
class NodeConfig:
    cpus: float = 1.0
    gpus: float = 0.0
    resources: Optional[Dict[str, float]] = None
    
    rpc: bool = False
    host: str = "127.0.0.1"
    port: Optional[int] = NANORAY_BASE_PORT
    token: Optional[str] = None
```

**Fields:**
- `cpus`, `gpus`: Resource capacity advertised to the scheduler
- `resources`: Custom named resources (e.g., `{"memory_gb": 64.0}`)
- `rpc`: If `True`, start an `RpcServer` on this node
- `host`, `port`: Bind address for the RPC server (port `0` means ephemeral)
- `token`: Optional bearer token for authentication

**Sources:** [nanorlhf/nanoray/api/initialization.py:22-46]()

### Initialization Flow

```mermaid
sequenceDiagram
    participant User
    participant init as "init()"
    participant NodeRegistry
    participant RpcServer
    participant Scheduler
    participant Session
    
    User->>init: "init(nodes={...})"
    
    loop for each local node
        init->>RpcServer: "start in background thread"
        RpcServer-->>init: "actual_port"
        init->>NodeRegistry: "register(node_id, address, token)"
    end
    
    init->>Scheduler: "create with nodes & policy"
    init->>Session: "init_session(scheduler, router, rpc)"
    init-->>User: "Session"
```

**Steps:**
1. **Zero-arg default:** If `nodes=None`, create a single local node with RPC enabled on an ephemeral port
2. **Local worker creation:** For each local node (host in `127.0.0.1`/`localhost`), create `ObjectStore` and `Worker`
3. **RPC server startup:** If `rpc=True`, start `RpcServer` in a background thread and wait for it to bind
4. **Node registration:** Register each node's address and token in `NodeRegistry`
5. **Worker proxy creation:** For remote execution, wrap each node in `RemoteWorkerProxy` with `RpcClient`
6. **Session assembly:** Create `Scheduler`, `Router`, and `Session` with networking wired in

**Example:**

```python
# Single local node with RPC (zero-arg init)
sess = nanoray.init()

# Multi-node setup
nodes = {
    "node-A": NodeConfig(rpc=True, host="127.0.0.1", port=8001, cpus=2.0, gpus=4.0),
    "node-B": NodeConfig(rpc=True, host="127.0.0.1", port=8002, cpus=2.0, gpus=4.0),
}
sess = nanoray.init(nodes, default_node_id="node-A")
```

**Sources:** [nanorlhf/nanoray/api/initialization.py:53-178](), [tests/nanoray/pg_test.py:18-26]()

### Shutdown

The `shutdown()` function performs best-effort cleanup:
1. Releases all placement group reservations
2. Shuts down local workers (actors, threadpools)
3. Stops RPC servers started during `init()`
4. Clears global state

**Sources:** [nanorlhf/nanoray/api/initialization.py:180-222]()

---

## Task Scheduling and Execution

### Task Representation

A `Task` is an immutable dataclass that describes a single remote function call:

```python
@dataclass(frozen=True)
class Task(Generic[T]):
    task_id: str
    fn: Union[Callable[..., T], dict]
    args: Tuple[Any, ...]
    kwargs: Dict[str, Any]
    
    num_cpus: float = 1.0
    num_gpus: float = 0.0
    resources: Optional[Dict[str, float]] = None
    runtime_env: Optional[RuntimeEnv] = None
    pinned_node_id: Optional[str] = None
    
    placement_group_id: Optional[str] = None
    bundle_index: Optional[int] = None
```

Tasks are created via `Task.from_call()` and submitted to the `Scheduler` for placement.

**Sources:** [nanorlhf/nanoray/core/task.py:10-121]()

### Scheduler Algorithm

The `Scheduler` maintains a priority queue of pending tasks and attempts to place them on eligible nodes:

```mermaid
graph TB
    submit["submit(task)"]
    try_place["try_place(task)"]
    eligible["eligible_nodes(task)"]
    policy["policy.select(candidates)"]
    allocate["allocate resources"]
    execute["worker.execute_task(task)"]
    enqueue["enqueue to heap"]
    
    submit --> try_place
    try_place --> eligible
    eligible -->|"candidates"| policy
    policy -->|"node_id"| allocate
    allocate --> execute
    execute -->|"ObjectRef"| return_ref["return ObjectRef"]
    
    try_place -->|"no eligible node"| enqueue
    enqueue --> drain["drain() later"]
```

**Scheduling Steps:**

1. **Eligibility check:** `eligible_nodes(task)` returns nodes that satisfy:
   - Resource requirements (CPUs, GPUs, custom resources)
   - Pinned node constraint (if any)
   - Placement group constraints (PACK/SPREAD)

2. **Node selection:** The `SchedulingPolicy` (e.g., `RoundRobin`, `FIFO`) picks one eligible node

3. **Resource allocation:** `NodeState.allocate(task)` updates `used_cpus`, `used_gpus`, etc.

4. **Execution:** The selected `WorkerLike` (local `Worker` or `RemoteWorkerProxy`) executes the task

5. **Resource release:** `NodeState.release(task)` frees resources after execution completes

If no eligible node exists, the task is enqueued for later placement via `drain()`.

**Sources:** [nanorlhf/nanoray/scheduler/scheduler.py:102-174](), [nanorlhf/nanoray/scheduler/scheduler.py:296-379]()

### NodeState Resource Tracking

`NodeState` tracks three resource pools per node:

| Pool | Purpose |
|------|---------|
| `total_*` | Maximum capacity (CPUs, GPUs, custom) |
| `used_*` | Currently allocated to running tasks |
| `reserved_*` | Pre-reserved for placement groups |

**Resource check formula:**
```
used + reserved + required <= total
```

**Operations:**
- `can_run(task)`: Check if task fits
- `allocate(task)`: Increment `used_*` when task starts
- `release(task)`: Decrement `used_*` when task completes
- `reserve_bundle(bundle)`: Increment `reserved_*` for placement groups
- `release_bundle(bundle)`: Decrement `reserved_*` when placement group is removed

**Sources:** [nanorlhf/nanoray/scheduler/node_state.py:8-161]()

### Drain Mechanism

`drain()` attempts to place all pending tasks in rounds:

```python
while self.queue and progressed:
    progressed = False
    pending = []
    
    while self.queue:
        seq, task = heapq.heappop(self.queue)
        ref = self.try_place(task)
        
        if ref is None:
            pending.append((seq, task))
        else:
            produced.append(ref)
            progressed = True
    
    for item in pending:
        heapq.heappush(self.queue, item)
```

**Termination:** Stops when either (1) queue is empty, or (2) a full round makes no progress.

**Sources:** [nanorlhf/nanoray/scheduler/scheduler.py:120-174]()

---

## Placement Groups

Placement groups enable **co-location** or **distribution** of related tasks across nodes.

### Bundle and Strategy

A `PlacementGroup` consists of:
- **Bundles:** List of `Bundle(cpus, gpus, resources)` specifying resource requirements
- **Strategy:** `PlacementStrategy.PACK` (same node) or `PlacementStrategy.SPREAD` (different nodes)

```python
from nanorlhf.nanoray.core.placement import Bundle, PlacementStrategy

pg = nanoray.create_placement_group(
    bundles=[
        Bundle(cpus=1.0, gpus=2.0, resources={}),
        Bundle(cpus=1.0, gpus=2.0, resources={}),
    ],
    strategy=PlacementStrategy.PACK,
)
```

**Sources:** [nanorlhf/nanoray/core/placement.py](), [tests/nanoray/pg_test.py:28-54]()

### PACK Strategy

All bundles are placed on a **single node** that can satisfy the total resource requirements.

```mermaid
graph LR
    subgraph Node-A
        Bundle0["Bundle 0<br/>cpus=1.0, gpus=2.0"]
        Bundle1["Bundle 1<br/>cpus=1.0, gpus=2.0"]
    end
    
    subgraph Node-B
        Empty["(empty)"]
    end
```

**Reservation logic:**
1. On first task placement, check if one node can reserve all bundles
2. Lock that node in `placement_group_assignment["__pack__"]`
3. All subsequent tasks with this PG must go to the locked node

**Sources:** [nanorlhf/nanoray/scheduler/scheduler.py:272-282](), [nanorlhf/nanoray/scheduler/scheduler.py:353-361](), [tests/nanoray/pg_test.py:28-54]()

### SPREAD Strategy

Each bundle is placed on a **different node** (if possible).

```mermaid
graph LR
    subgraph Node-A
        Bundle0["Bundle 0<br/>cpus=1.0, gpus=2.0"]
    end
    
    subgraph Node-B
        Bundle1["Bundle 1<br/>cpus=1.0, gpus=2.0"]
    end
```

**Reservation logic:**
1. For each bundle index, select a node not already used by other bundles
2. Lock that node in `placement_group_assignment[bundle_index]`
3. All tasks with the same `bundle_index` must go to the locked node

**Sources:** [nanorlhf/nanoray/scheduler/scheduler.py:284-293](), [nanorlhf/nanoray/scheduler/scheduler.py:362-369](), [tests/nanoray/pg_test.py:56-98]()

### Dummy Bundles

A bundle with `cpus=0.0, gpus=0.0, resources={}` is considered **dummy** and does not trigger placement group logic. This allows flexible task submission without strict placement constraints.

**Sources:** [nanorlhf/nanoray/scheduler/scheduler.py:20-22]()

---

## Remote Execution Patterns

### Remote Functions

Decorate a function with `@nanoray.remote` to enable distributed execution:

```python
@nanoray.remote
def add(x, y):
    return x + y

# Submit task and get ObjectRef
ref = add.remote(1, 2)

# Retrieve result
result = nanoray.get(ref)  # 3
```

**Sources:** [nanorlhf/nanoray/api/remote.py]()

### Remote Actors

Decorate a class with `@nanoray.remote` to create stateful remote actors:

```python
@nanoray.remote
class Counter:
    def __init__(self, start=0):
        self.value = start
    
    def increment(self):
        self.value += 1
        return self.value

# Create actor instance
ref = Counter.remote(start=10)
actor = nanoray.get(ref)

# Call actor methods
result_ref = actor.increment.remote()
nanoray.get(result_ref)  # 11
```

**Actor lifecycle:**
1. Actor creation task is submitted to scheduler
2. Worker instantiates the class and stores it in an actor registry
3. Method calls are routed to the owner worker
4. Actor persists until explicitly destroyed or worker shuts down

**Sources:** [nanorlhf/nanoray/api/remote.py](), [tests/nanoray/pg_test.py:8-14]()

### Blocking vs Non-blocking

**Non-blocking (default):**
```python
ref = fn.remote(x, y)  # Returns immediately
result = nanoray.get(ref)  # Blocks until result is ready
```

**Blocking:**
```python
ref = fn.remote(x, y, blocking=True)  # Waits for result before returning
result = nanoray.get(ref)  # Result already available
```

Blocking mode is useful when you need to ensure a task completes before proceeding, e.g., actor creation.

**Sources:** [nanorlhf/nanoray/api/remote.py]()

---

## RPC Communication

### Protocol

nanoray uses **HTTP JSON-RPC** for cross-node communication:

**Request:**
```json
{
  "jsonrpc": "2.0",
  "method": "execute_task",
  "params": {
    "task": {
      "task_id": "tsk-abc123",
      "fn": {...},
      "args": [...],
      "kwargs": {...},
      "num_cpus": 1.0,
      "num_gpus": 0.0
    }
  },
  "id": 1
}
```

**Response:**
```json
{
  "jsonrpc": "2.0",
  "result": {
    "ref_id": "obj-def456",
    "node_id": "node-A"
  },
  "id": 1
}
```

**Sources:** [nanorlhf/nanoray/network/rpc_server.py](), [nanorlhf/nanoray/network/rpc_client.py]()

### NodeRegistry

The `NodeRegistry` maintains a mapping of `node_id -> (address, token)`:

```python
class NodeRegistry:
    def register(self, node_id: str, address: str, token: Optional[str] = None):
        self.addresses[node_id] = address
        if token:
            self.tokens[node_id] = token
    
    def resolve(self, node_id: str) -> Tuple[str, Optional[str]]:
        return self.addresses[node_id], self.tokens.get(node_id)
```

Used by `RpcClient` to route requests and by `Router` to resolve object locations.

**Sources:** [nanorlhf/nanoray/network/router.py]()

### RemoteWorkerProxy

`RemoteWorkerProxy` implements the `WorkerLike` protocol by forwarding `execute_task()` calls via RPC:

```python
class RemoteWorkerProxy:
    def __init__(self, node_id: str, rpc: RpcClient):
        self.node_id = node_id
        self.rpc = rpc
    
    def execute_task(self, task: Task) -> ObjectRef:
        return self.rpc.execute_task_on_node(self.node_id, task)
```

The scheduler treats local `Worker` and `RemoteWorkerProxy` identically, enabling transparent distributed execution.

**Sources:** [nanorlhf/nanoray/network/proxy.py](), [nanorlhf/nanoray/scheduler/scheduler.py:24-34]()

---

## Integration with RLHF Training

In the nanoRLHF pipeline, nanoray coordinates distributed workers for RL training:

```mermaid
graph TB
    Driver["RLTrainer<br/>(driver process)"]
    
    subgraph "Placement Group: Actor-Critic"
        ACRW0["ActorCriticRefWorker 0<br/>nanoray.remote actor<br/>3D parallelized models"]
        ACRW1["ActorCriticRefWorker 1<br/>nanoray.remote actor<br/>3D parallelized models"]
    end
    
    subgraph "Placement Group: Rollout"
        RW0["RolloutWorker 0<br/>nanoray.remote actor<br/>nanovllm inference"]
        RW1["RolloutWorker 1<br/>nanoray.remote actor<br/>nanovllm inference"]
    end
    
    Driver -->|"sync_actor_to_rollout.remote()"| ACRW0
    Driver -->|"make_experience.remote()"| ACRW0
    Driver -->|"step.remote()"| ACRW0
    Driver -->|"generate.remote()"| RW0
    
    ACRW0 -.->|"parameter sync"| RW0
```

**Key patterns:**
1. **Placement groups:** Separate actor-critic and rollout workers across nodes using SPREAD strategy
2. **Async generation:** Rollout workers generate responses while actor-critic workers process previous batch
3. **Parameter synchronization:** Actor weights are copied to rollout workers after each training step
4. **RPC overhead:** Driver communicates with workers via RPC, while intra-worker GPU communication uses NCCL

**Sources:** Diagram 3 and Diagram 5 from system overview, [nanoverl training infrastructure](#7.1)

---

## Summary

nanoray provides the distributed execution substrate for nanoRLHF:

| Component | Responsibility |
|-----------|----------------|
| `Session` | User-facing API for task submission and object management |
| `Scheduler` | Task queue, node selection, resource allocation |
| `NodeState` | Per-node resource tracking (used/reserved/total) |
| `Worker` | Local task execution and actor lifecycle |
| `RemoteWorkerProxy` | RPC-based remote execution |
| `PlacementGroup` | Co-location (PACK) or distribution (SPREAD) of related tasks |
| `RpcServer`/`RpcClient` | HTTP JSON-RPC communication between nodes |

The runtime enables single-node multi-GPU training (via local workers) and future multi-node extension (via RPC), while maintaining a simple, educational design focused on core distributed systems concepts.

**Sources:** [README.md:48-54](), [nanorlhf/nanoray/__init__.py:1-18](), all referenced files above

---

