<!-- source: DeepWiki mcp.deepwiki.com · repo deepseek-ai/DeepInfer · page 6 Distributed Execution and Parallelism · fetched 2026-11-19 -->

# Distributed Execution and Parallelism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepinfer/distributed/__init__.py](deepinfer/distributed/__init__.py)
- [deepinfer/model_executor/eplb/__init__.py](deepinfer/model_executor/eplb/__init__.py)

</details>



This section provides a high-level overview of distributed execution strategies, process group management, expert load balancing, and cluster topology binding in DeepInfer. DeepInfer supports hybrid parallelism including tensor parallelism (TP), data parallelism (DP), context parallelism (CP), and expert parallelism (EP) to efficiently scale large language models across multi-node and multi-GPU/NPU infrastructures.

Sources: `deepinfer/model_executor/parallel_utils/parallel_state.py` [deepinfer/model_executor/parallel_utils/parallel_state.py:51-125]()

---

## 1. Parallelism Strategies Overview

DeepInfer orchestrates multiple dimensions of parallelism to handle massive transformer models and Mixture-of-Experts (MoE) architectures like DeepSeek. Tensor Parallelism splits individual weight matrices across devices, Context Parallelism divides sequence lengths across attention workers, and Expert Parallelism distributes MoE layers across distinct ranks using deep-ep communication primitives.

Process groups are initialized and managed centrally by `ParallelProcessGroup` in `deepinfer/model_executor/parallel_utils/parallel_state.py`, which sets up communication communicators for data parallelism (`dp`), context parallelism (`cp`), expert parallelism (`ep`), and engram parallelism (`enp`).

Title: "Parallel Topology to Code Entities"
```mermaid
graph TD
    A["WorldRank"] --> B["ParallelProcessGroup"]
    B --> C["dp: ProcessGroup"]
    B --> D["cp: ProcessGroup"]
    B --> E["ep: ProcessGroup"]
    B --> F["enp: ProcessGroup"]
    C --> G["cpu_dp_group"]
    D --> H["cpu_cp_group"]
    D --> I["MessageQueue"]
```
Sources: `deepinfer/model_executor/parallel_utils/parallel_state.py` [deepinfer/model_executor/parallel_utils/parallel_state.py:51-125]()

---

## 2. Parallel State and Communication

Managing collective communication across diverse parallel domains requires specialized primitives, process group wrappers, and shared-memory broadcast queues. Context parallel execution relies on efficient sequence sharding and ring/all-gather communication patterns.

For detailed information on parallel state initialization, communication operators, context parallel (`cp.py`) execution, userbuffer integration, and shared-memory broadcast utilities (`ShmRingBuffer`), see [Parallel State and Communication](#6.1).

Sources: `deepinfer/model_executor/parallel_utils/parallel_state.py` [deepinfer/model_executor/parallel_utils/parallel_state.py:1-202](), `deepinfer/distributed/shm_broadcast.py` [deepinfer/distributed/shm_broadcast.py:33-128]()

---

## 3. Expert Parallel Load Balancing (EPLB)

MoE models often suffer from load imbalance where specific routed experts receive a disproportionate number of tokens. DeepInfer implements Expert Parallel Load Balancing (`EPLB`) to dynamically rebalance expert execution by assigning redundant physical replicas to hot logical experts and re-shuffling weights across devices.

Title: "EPLB Architecture and Code Components"
```mermaid
graph TD
    A["ExpertLoadBalancer.step"] --> B["rebalance_experts_global"]
    B --> C["_batch_greedy_indices"]
    A --> D["expert_model_parallel_shuffle_inplace"]
    A --> E["expert_model_parallel_shuffle_inplace_intranode"]
```
Sources: `deepinfer/model_executor/eplb/__init__.py` [deepinfer/model_executor/eplb/__init__.py:42-140]()

The core rebalancing policy is governed by `rebalance_experts_global` in `deepinfer/model_executor/eplb/policy.py`, which computes physical-to-logical expert mappings based on historical token counts. Weight migration is handled in-place by `expert_model_parallel_shuffle_inplace` or intra-node IPC routines (`deepinfer/model_executor/eplb/shuffle.py`).

For details on the EPLB policy, shuffle mechanisms, rearrangement intervals, expert count windows, and validation test suites, see [Expert Parallel Load Balancing (EPLB)](#6.2).

Sources: `deepinfer/model_executor/eplb/__init__.py` [deepinfer/model_executor/eplb/__init__.py:42-140](), `deepinfer/model_executor/eplb/policy.py` [deepinfer/model_executor/eplb/policy.py:73-140](), `deepinfer/model_executor/eplb/shuffle.py` [deepinfer/model_executor/eplb/shuffle.py:65-165]()

---

## 4. Cluster Launch and Topology (deep_cluster)

Scaling execution across large server clusters requires hardware-aware topology binding. The `deep_cluster` module provides device abstractions for both NVIDIA CUDA and Ascend NPU environments, mapping process ranks directly to physical hardware topology, NUMA nodes, and high-speed network interfaces (NICs).

For details on hardware device abstraction, topology binding, and cluster launch utilities, see [Cluster Launch and Topology (deep_cluster)](#6.3).

Sources: `deepinfer/model_executor/parallel_utils/parallel_state.py` [deepinfer/model_executor/parallel_utils/parallel_state.py:80-110]()

---

