<!-- source: DeepWiki mcp.deepwiki.com · repo Tencent-Hunyuan/UniRL · page 6 Distributed Runtime · fetched 2026-11-13 -->

# Distributed Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [unirl/trainer/base.py](unirl/trainer/base.py)

</details>



The UniRL distributed runtime provides the infrastructure for orchestrating large-scale RL training across heterogeneous GPU clusters. It abstracts away the complexities of Ray actor management, device topology, and high-performance tensor movement. The system is built on three pillars: a **Worker/Handle model** for remote execution, a **Tensor Data Plane** for efficient cross-process data sharing, and a **Weight Synchronization** back-edge to keep rollout engines and training stacks aligned.

## Worker Model and Dispatching

UniRL uses a hierarchical model to manage distributed computation. At the lowest level, a `Worker` [unirl/distributed/group/worker.py:16-17]() is a Ray actor assigned to a specific GPU. These workers are organized into a `DevicePool` [unirl/distributed/group/device_pool.py:16-17](), which represents the physical topology of the cluster.

High-level components (like Rollout Engines or Reward Scorers) are implemented as `Remote` objects. A `Remote` is a named role that exists on a subset of workers. The driver interacts with these via a `Handle` [unirl/distributed/group/handle.py:15-16](), which manages the fan-out of requests and the fan-in of results.

### Dispatch Modes
When a `Handle` invokes a method, it uses one of four dispatch modes to distribute data across the workers:
*   **BROADCAST**: Sends the same input to all workers.
*   **SCATTER**: Splits the input list across workers.
*   **DP_SCATTER**: Specialized for Data Parallelism, ensuring inputs are aligned with the worker's rank in a specific group.
*   **DP_SCATTER_HEAD**: Similar to DP_SCATTER but only sends data to the "head" worker of a DP group (e.g., for global operations).

### System Topology Diagram
The following diagram illustrates how the driver orchestrates `Remote` instances across a `DevicePool`.

**Driver to Worker Orchestration**
```mermaid
graph TD
    subgraph "Driver Process"
        D["BaseTrainer"] -- "owns" --> DP["DevicePool"]
        D -- "invokes" --> H["Handle"]
    end

    subgraph "Ray Cluster (DevicePool)"
        subgraph "Node 1"
            W0["Worker (GPU 0)"]
            W1["Worker (GPU 1)"]
        end
        subgraph "Node 2"
            W2["Worker (GPU 2)"]
            W3["Worker (GPU 3)"]
        end
    end

    H -- "Dispatch (e.g. SCATTER)" --> W0
    H -- "Dispatch (e.g. SCATTER)" --> W1
    H -- "Dispatch (e.g. SCATTER)" --> W2
    H -- "Dispatch (e.g. SCATTER)" --> W3

    W0 -- "hosts" --> R0["Remote Instance"]
    W1 -- "hosts" --> R1["Remote Instance"]
```
Sources: [unirl/distributed/group/device_pool.py:16-40](), [unirl/distributed/group/handle.py:15-30](), [unirl/trainer/base.py:74-82]()

For details, see [Worker Model: Remote, Handle, and Dispatch Modes](#6.1).

---

## Tensor Data Plane

The Tensor Data Plane handles the movement of massive tensors (activations, log-probs, latents) between the Rollout Engine, Reward System, and Training Stack. To avoid expensive serialization and RPC overhead, UniRL uses a "dehydrate/hydrate" pattern via the `TensorMeta` proxy.

Instead of sending raw tensors over Ray RPC, workers send a `TensorMeta` object—a small metadata handle. The actual tensor data remains in a high-performance backend and is only "hydrated" (fetched) when needed by the consumer.

### Transport Backends
The system supports three primary backends, configured via `transport_kind` [unirl/trainer/base.py:79-80]():
1.  **colocate_store**: Uses shared memory for workers on the same node.
2.  **gpu_store**: Keeps tensors in GPU memory (for same-process access).
3.  **transfer_queue**: A global backend (e.g., Mooncake RDMA) for cross-node zero-copy transfers.

### Data Flow Diagram
This diagram shows the relationship between code entities involved in tensor movement.

**Tensor Dehydration and Hydration**
```mermaid
graph LR
    subgraph "Producer (e.g. RolloutEngine)"
        T["torch.Tensor"] -- "dehydrate()" --> TM["TensorMeta"]
        TM -- "stores data in" --> B["Transport Backend"]
    end

    subgraph "Control Plane (Ray RPC)"
        TM -- "sent via RPC" --> D["Driver / Consumer"]
    end

    subgraph "Consumer (e.g. TrainStack)"
        D -- "hydrate(TM)" --> T2["torch.Tensor"]
        T2 -- "fetches from" --> B
    end
```
Sources: [unirl/trainer/base.py:14-27](), [unirl/distributed/group/device_pool.py:127-133]()

For details, see [Tensor Data Plane: TensorMeta, Transport Backends, and Layouts](#6.2).

---

## Weight Synchronization

In RL, the Rollout Engine must use the same weights as the Training Stack to ensure the policy gradients are valid. Since training happens on a "train mesh" (often using FSDP), and rollout may happen on a different set of workers (separate layout) or the same workers (colocate layout), UniRL implements a robust weight synchronization back-edge.

The `sync()` operation is a collective operation. Depending on the deployment layout and whether LoRA or full-parameter tuning is used, one of five handlers is selected:
*   **LocalLoraWeightSync**: In-process update (Trainside).
*   **RemoteLoraWeightSync**: RPC-based update for separate LoRA.
*   **NCCLWeightSync**: High-speed GPU-to-GPU sync for full weights.
*   **TensorWeightSync / IPCWeightSync**: Optimized shared-memory transfers.

The system uses a `param_prefix` routing mechanism to ensure the correct weights are applied to the correct sub-modules in the rollout engine, and performs a checksum verification for LoRA adapters to prevent silent drift.

Sources: [unirl/trainer/base.py:102-103](), [unirl/distributed/group/device_pool.py:120-125]()

For details, see [Weight Synchronization: LoRA and Full-Weight Sync](#6.3).

---

