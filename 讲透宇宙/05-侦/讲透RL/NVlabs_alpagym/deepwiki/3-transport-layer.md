<!-- source: DeepWiki mcp.deepwiki.com · repo NVlabs/alpagym · page 3 Transport Layer · fetched 2026-12-07 -->

# Transport Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/host/src/alpagym_host/conf/transport/disk.yaml](packages/host/src/alpagym_host/conf/transport/disk.yaml)
- [packages/host/src/alpagym_host/conf/transport/nccl.yaml](packages/host/src/alpagym_host/conf/transport/nccl.yaml)

</details>



The Transport Layer in AlpaGym is responsible for moving completed episode data—including observations, trajectories, rewards, and metadata—from the rollout workers to the training workers. Because AlpaGym operates in a distributed environment where rollouts and training may occur on different nodes or processes, the transport layer provides a unified interface to abstract the underlying data movement mechanism.

### The EpisodeWriter Interface

All transport implementations must adhere to the `EpisodeWriter` interface. This ensures that the `EpisodeRunner` and `Cosmos-RL` adapters can remain agnostic of whether data is being written to a local disk or streamed over a high-performance interconnect.

The transport mechanism is determined at runtime via the Hydra configuration system [packages/host/src/alpagym_host/conf/transport/disk.yaml:1-5]() [packages/host/src/alpagym_host/conf/transport/nccl.yaml:1-9]().

### Transport Architecture Overview

The following diagram illustrates how the Transport Layer bridges the gap between the simulation environment and the training loop.

**Transport Data Flow**
```mermaid
graph TD
    subgraph "Rollout Worker (Sender)"
        A["StreamingRolloutWorker"] -- "EpisodeOutput" --> B["EpisodeWriter Interface"]
        B --> C["DiskEpisodeWriter"]
        B --> D["NcclEpisodeWriter"]
    end

    subgraph "Data Plane"
        C -- "JSON/Numpy" --> E[("Local/Shared Disk")]
        D -- "Tensors" --> F["NCCL Collective"]
    end

    subgraph "Trainer Worker (Receiver)"
        E -- "read_episode_json" --> G["Cosmos-RL Adapter"]
        F -- "NcclReceiver" --> G
        G -- "Training Batch" --> H["Policy Optimizer"]
    end
```
**Sources:** [README.md:64-70](), [packages/host/src/alpagym_host/conf/transport/disk.yaml:1-5](), [packages/host/src/alpagym_host/conf/transport/nccl.yaml:1-9]()

---

### Available Implementations

AlpaGym provides two primary transport implementations tailored for different execution environments.

#### 1. Disk Transport
The Disk Transport is the default for local development and single-node validation. It serializes episode data into a JSON artifact schema. This implementation is straightforward and allows for offline inspection of episode results.

*   **Usage:** Local smoke tests, debugging, and small-scale runs.
*   **Storage:** Artifacts are written to the directory specified in `artifact_paths.artifacts_dir` [packages/host/src/alpagym_host/conf/transport/disk.yaml:2-3]().
*   **Details:** See [Disk Transport](#3.1) for details on the `_episode_to_artifact_dict` schema and the `read_episode_json` contract.

#### 2. NCCL Transport
The NCCL Transport is designed for high-throughput distributed training on GPU clusters. It uses a two-plane architecture: a **TCPStore** control plane for metadata/rendezvous and a **NCCL tensor data plane** for bulk data transfer.

*   **Usage:** Multi-node Slurm deployments and large-scale reinforcement learning.
*   **Performance:** Minimizes CPU-GPU copies and bypasses the filesystem bottleneck by streaming tensors directly between GPU memories.
*   **Configuration:** Managed via environment variables like `NCCL_SOCKET_IFNAME` and `NCCL_TIMEOUT` to ensure stability across cluster interconnects (e.g., AWS EFA) [packages/host/src/alpagym_host/conf/transport/nccl.yaml:10-26]().
*   **Details:** See [NCCL Transport](#3.2) for details on the `NcclReceiver` protocol and pipelining.

---

### Implementation Mapping

The following diagram maps the logical transport concepts to their specific code entities within the `alpagym_runtime` package.

**Transport Code Map**
```mermaid
classDiagram
    class EpisodeWriter {
        <<interface>>
        +write(episode_output)
    }
    class DiskEpisodeWriter {
        +write()
        -_episode_to_artifact_dict()
    }
    class NcclEpisodeWriter {
        +write()
        +send_tensors()
    }
    class NcclReceiver {
        +recv_tensors()
    }
    
    EpisodeWriter <|-- DiskEpisodeWriter
    EpisodeWriter <|-- NcclEpisodeWriter
    
    style EpisodeWriter stroke-dasharray: 5 5
```
**Sources:** [packages/host/src/alpagym_host/conf/transport/disk.yaml:5](), [packages/host/src/alpagym_host/conf/transport/nccl.yaml:9]()

| Feature | Disk Transport | NCCL Transport |
| :--- | :--- | :--- |
| **Primary Use Case** | Local Dev / Debugging | Distributed Training |
| **Configuration Kind** | `disk` | `nccl` |
| **Data Format** | JSON / Filesystem | Tensors / Memory |
| **Control Plane** | OS Filesystem | `torch.distributed.TCPStore` |
| **Data Plane** | Local Disk I/O | NCCL Collectives |

**Sources:** [packages/host/src/alpagym_host/conf/transport/disk.yaml:1-6](), [packages/host/src/alpagym_host/conf/transport/nccl.yaml:1-10]()

---

