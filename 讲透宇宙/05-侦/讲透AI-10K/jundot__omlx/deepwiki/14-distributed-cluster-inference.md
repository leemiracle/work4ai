<!-- source: DeepWiki mcp.deepwiki.com · repo jundot/omlx · page 14 Distributed Cluster Inference · fetched 2026-11-19 -->

# Distributed Cluster Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omlx/cluster/inference_worker.py](omlx/cluster/inference_worker.py)
- [omlx/cluster/launch.py](omlx/cluster/launch.py)
- [omlx/cluster/liveness.py](omlx/cluster/liveness.py)
- [omlx/cluster/node_role.py](omlx/cluster/node_role.py)
- [omlx/cluster/routes.py](omlx/cluster/routes.py)
- [omlx/cluster/runtime.py](omlx/cluster/runtime.py)
- [omlx/cluster/ssh_keys.py](omlx/cluster/ssh_keys.py)
- [omlx/engine/distributed.py](omlx/engine/distributed.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_cluster_discovery.py](tests/test_cluster_discovery.py)
- [tests/test_cluster_engine_pool.py](tests/test_cluster_engine_pool.py)
- [tests/test_cluster_inference_worker.py](tests/test_cluster_inference_worker.py)
- [tests/test_cluster_interpreter_parity.py](tests/test_cluster_interpreter_parity.py)
- [tests/test_cluster_launch.py](tests/test_cluster_launch.py)
- [tests/test_cluster_liveness.py](tests/test_cluster_liveness.py)
- [tests/test_cluster_routes.py](tests/test_cluster_routes.py)
- [tests/test_cluster_runtime_version_source.py](tests/test_cluster_runtime_version_source.py)
- [tests/test_cluster_ssh_keys.py](tests/test_cluster_ssh_keys.py)
- [tests/test_distributed_engine.py](tests/test_distributed_engine.py)
- [tests/test_thinking_budget.py](tests/test_thinking_budget.py)

</details>



oMLX provides a high-performance distributed inference system capable of pooling resources across multiple Apple Silicon Macs and heterogeneous environments containing both Mac and NVIDIA nodes. By leveraging **Pipeline Parallelism** and **Tensor Parallelism**, oMLX allows users to serve large language models that exceed the memory capacity of a single machine [omlx/engine/distributed.py:2-22]().

The system is designed for ease of use, featuring SSH-based peer discovery, automatic memory-aware shard planner routing [omlx/cluster/planner.py:93-106](), and a unified API proxy (`DistributedBatchedEngine`) that makes a cluster appear as a single local engine to client applications [omlx/engine/distributed.py:2-3]().

### Core Components

The distributed architecture relies on a coordinator-worker model where a single node acts as the API gateway and supervisor, while others contribute compute and memory via remote ranks [omlx/cluster/launch.py:2-40]().

| Component | Code Entity | Role |
| :--- | :--- | :--- |
| **Coordinator Proxy** | `DistributedBatchedEngine` | Exposes the OpenAI/Anthropic API and manages cluster job lifecycle [omlx/engine/distributed.py:2-17](). |
| **Job Supervisor** | `DistributedJobSupervisor` | Manages SSH connections, monitors rank health, and handles process cleanup [omlx/cluster/launch.py:2-30](). |
| **Inference Worker** | `omlx.cluster.inference_worker` | The rank process running on each node that executes local layers [omlx/cluster/inference_worker.py:2-41](). |
| **Fabric Probe** | `run_cuda_fabric_probe` | Validates high-speed interconnects (NCCL/RDMA) for NVIDIA nodes [omlx/cluster/launch.py:72-76](). |

**Sources:**
- [omlx/engine/distributed.py:2-17]()
- [omlx/cluster/launch.py:2-40]()
- [omlx/cluster/inference_worker.py:2-41]()

---

### Distributed Architecture Overview

The following diagram bridges natural language descriptions to code entities, illustrating how `DistributedBatchedEngine` orchestrates communication between the coordinator and remote ranks using `DistributedJobSupervisor` and `inference_worker.py`.

#### Cluster Execution Flow
```mermaid
graph TD
    subgraph "CoordinatorNode"
        API["FastAPI /v1/chat/completions"] --> DBE["DistributedBatchedEngine"]
        DBE --> DS["DistributedJobSupervisor"]
        DS --> SSH["ssh_policy.py"]
    end

    subgraph "WorkerNodeA"
        SSH -- "launch rank" --> IW0["inference_worker.py (Rank 0)"]
        IW0 -- "Ring/NCCL" --> IW1
    end

    subgraph "WorkerNodeB"
        IW1["inference_worker.py (Rank 1)"]
    end

    DBE -- "HTTP Proxy" --> IW0
    IW0 -- "Tokens" --> DBE
```
**Sources:**
- [omlx/engine/distributed.py:172-200]()
- [omlx/cluster/launch.py:60-91]()
- [omlx/cluster/inference_worker.py:53-89]()

---

### Cluster Architecture and Setup
oMLX uses a pipeline-parallel architecture where model layers are distributed across available nodes [omlx/cluster/planner.py:93-106](). Peer discovery is handled via Bonjour (mDNS) or manual SSH target configuration [omlx/cluster/discovery.py:58-62](). The system ensures that all nodes run compatible versions of `omlx`, `mlx`, and `python` before initiating a job [omlx/cluster/launch.py:26-30]().

**Key Features:**
- **SSH-based Deployment:** No permanent agent is required on worker nodes; oMLX stages the necessary worker code via SSH [omlx/cluster/launch.py:2-40]().
- **Rank Assignment:** The coordinator assigns specific layer ranges to each node based on their available unified memory [omlx/cluster/planner.py:93-106]().
- **Liveness Monitoring:** A `PeerWatchdog` monitors the health of all ranks, ensuring the cluster fails closed if a node becomes unreachable [omlx/cluster/liveness.py:31-35]().

For details, see [Cluster Architecture and Setup](#14.1).

**Sources:**
- [omlx/cluster/launch.py:26-40]()
- [omlx/cluster/inference_worker.py:24-31]()
- [omlx/cluster/liveness.py:31-35]()

---

### Cluster Planning and Tensor Strategies
Before loading a model, oMLX performs a dry run using `ShardPlan` to determine the optimal distribution of weights [omlx/cluster/planner.py:93-106](). This process reads the `safetensors` headers to calculate exact memory requirements.

**Planning Strategies:**
- **Unequal Pipeline Parallelism:** Automatically balances layers across Macs with different RAM capacities (`plan_unequal_pipeline`) [omlx/cluster/planner.py:100-102]().
- **Tensor Parallelism (TP):** For very large models, layers can be split across nodes to reduce per-node memory pressure and latency.
- **Performance Profiles:** The planner accounts for interconnect bandwidth to minimize pipeline bubbles [omlx/cluster/routes.py:88-92]().

For details, see [Cluster Planning and Tensor Strategies](#14.2).

**Sources:**
- [omlx/cluster/routes.py:88-92]()
- [omlx/cluster/planner.py:93-106]()
- [tests/test_cluster_launch.py:37-52]()

---

### Heterogeneous Mac + NVIDIA Clusters
oMLX supports mixed-hardware clusters by integrating an **MLX Ring** compatibility path [omlx/cluster/routes.py:41-45](). While Apple Silicon nodes use MLX's native collective communication, NVIDIA nodes are bootstrapped into the cluster using a specialized CUDA worker bundle [omlx/cluster/worker_bundle.py:101]().

#### Heterogeneous Node Integration
```mermaid
graph LR
    subgraph "MacFleet"
        M0["inference_worker.py (Rank 0)"]
        M1["inference_worker.py (Rank 1)"]
    end

    subgraph "NVIDIAFleet"
        N2["CudaWorker (Rank 2)"]
        N3["CudaWorker (Rank 3)"]
    end

    M0 <--> M1
    M1 <--> N2
    N2 -- "run_cuda_fabric_probe / NCCL" --> N3

    style N2 stroke-dasharray: 5 5
    style N3 stroke-dasharray: 5 5
```

**Key Features:**
- **CUDA Worker Bootstrap:** The coordinator generates a one-time join command via `build_cuda_join_command` that installs a minimal `omlx` runtime [omlx/cluster/worker_bundle.py:101]().
- **NCCL Fabric Probing:** The system uses `run_cuda_fabric_probe` to verify that NVIDIA nodes have sufficient peer-to-peer bandwidth for efficient inference [omlx/cluster/launch.py:72-76]().
- **Unified Model Pool:** The engine pool treats the entire cluster as a single logical entity, allowing for seamless model unloading and switching [omlx/cluster/routes.py:83-87]().

For details, see [Heterogeneous Mac + NVIDIA Clusters](#14.3).

**Sources:**
- [omlx/cluster/launch.py:72-76]()
- [omlx/cluster/routes.py:83-87]()
- [omlx/cluster/worker_bundle.py:101]()

---

### Cluster Transport, Telemetry, and Control Plane
Distributed inference requires a robust control plane to handle configuration sync, link diagnostics, and real-time telemetry [omlx/cluster/routes.py:2-40](). oMLX implements a side-channel transport layer supporting RDMA and JACCL leases to maintain high-throughput synchronization across nodes [omlx/cluster/jaccl_lease.py:30-35]().

**Key Features:**
- **RDMA/JACCL Side Channel:** High-performance transport layer configured via `configure_link` and `assess_link` [omlx/cluster/transport.py:134-144]().
- **Control Plane Proxy:** Manages live runtime markers and incident logging across cluster ranks [omlx/cluster/routes.py:63-66]().
- **Prompt Snapshot Cache:** Coordinated cache clearance and distributed storage tracking across all nodes [omlx/cluster/staging.py:118-131]().

For details, see [Cluster Transport, Telemetry, and Control Plane](#14.4).

**Sources:**
- [omlx/cluster/routes.py:63-66]()
- [omlx/cluster/transport.py:134-144]()
- [omlx/cluster/staging.py:118-131]()

---

