<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA-NeMo/RL · page 3 Core Architecture · fetched 2026-11-13 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/assets/nsys-multi-report-view.png](docs/assets/nsys-multi-report-view.png)
- [docs/cluster.md](docs/cluster.md)
- [docs/design-docs/logger.md](docs/design-docs/logger.md)
- [docs/design-docs/training-backends.md](docs/design-docs/training-backends.md)
- [docs/nsys-profiling.md](docs/nsys-profiling.md)
- [docs/testing.md](docs/testing.md)
- [nemo_rl/distributed/ray_actor_environment_registry.py](nemo_rl/distributed/ray_actor_environment_registry.py)
- [nemo_rl/distributed/virtual_cluster.py](nemo_rl/distributed/virtual_cluster.py)
- [nemo_rl/distributed/worker_group_utils.py](nemo_rl/distributed/worker_group_utils.py)
- [nemo_rl/distributed/worker_groups.py](nemo_rl/distributed/worker_groups.py)
- [nemo_rl/utils/nsys.py](nemo_rl/utils/nsys.py)
- [nemo_rl/utils/venvs.py](nemo_rl/utils/venvs.py)
- [ray.sub](ray.sub)
- [tests/unit/conftest.py](tests/unit/conftest.py)
- [tests/unit/distributed/test_topology_placement.py](tests/unit/distributed/test_topology_placement.py)
- [tests/unit/distributed/test_virtual_cluster.py](tests/unit/distributed/test_virtual_cluster.py)
- [tests/unit/distributed/test_worker_groups.py](tests/unit/distributed/test_worker_groups.py)

</details>



This page explains the fundamental architecture of NeMo RL, focusing on its distributed computing model, policy abstractions, and backend systems. NeMo RL is designed to scale post-training (RLHF, SFT, DPO) from single-GPU setups to massive multi-node clusters using a modular, actor-based approach.

---

## System Overview

NeMo RL is built on a **distributed actor model** using Ray for resource management. The architecture separates concerns into four primary layers:

1.  **Ray Infrastructure**: Virtual clusters and placement groups manage GPU/CPU resources.
2.  **Worker Groups**: Collections of distributed actors execute training and generation tasks.
3.  **Policy Abstraction**: A unified interface for different training backends (DTensor, Megatron).
4.  **Generation Backends**: Specialized inference engines (vLLM, SGLang, Megatron) for fast rollout generation.

### High-Level Component Diagram

The following diagram maps high-level system components to their corresponding code entities and directories.

```mermaid
graph TB
    subgraph UserLayer["User Interface"]
        CLI["CLI Scripts<br/>examples/run_grpo.py<br/>examples/run_sft.py"]
        YAML["YAML Configs<br/>examples/configs/"]
    end
    
    subgraph AlgoLayer["Training Algorithms"]
        GRPO["GRPO/SFT/DPO<br/>nemo_rl/algorithms/"]
    end
    
    subgraph PolicyLayer["Policy Abstraction"]
        PolicyAPI["Policy Interface<br/>nemo_rl/models/policy/lm_policy.py"]
        DTWorker["DTensorPolicyWorker"]
        MWorker["MegatronPolicyWorker"]
    end
    
    subgraph GenLayer["Generation Backends"]
        VLLMWorker["VllmGenerationWorker"]
        SGWorker["SGLangGenerationWorker"]
        MCoreGen["Megatron Inference"]
    end
    
    subgraph RayLayer["Ray Infrastructure"]
        VCluster["RayVirtualCluster<br/>nemo_rl/distributed/virtual_cluster.py"]
        WGroup["RayWorkerGroup<br/>nemo_rl/distributed/worker_groups.py"]
        Builder["RayWorkerBuilder"]
    end
    
    subgraph EnvLayer["Environment Management"]
        Registry["ACTOR_ENVIRONMENT_REGISTRY<br/>ray_actor_environment_registry.py"]
        Venvs["PY_EXECUTABLES<br/>nemo_rl/distributed/virtual_cluster.py"]
    end
    
    CLI --> YAML
    YAML --> GRPO
    GRPO --> PolicyAPI
    PolicyAPI --> DTWorker
    PolicyAPI --> MWorker
    GRPO --> VLLMWorker
    
    DTWorker --> WGroup
    MWorker --> WGroup
    VLLMWorker --> WGroup
    SGWorker --> WGroup
    
    WGroup --> VCluster
    WGroup --> Builder
    Builder --> Registry
    Registry --> Venvs
```

**Sources:** [nemo_rl/distributed/virtual_cluster.py:55-78](), [nemo_rl/distributed/worker_groups.py:132-139]()

---

## Distributed Computing with Ray

NeMo RL leverages **Ray** to manage distributed execution. This allows the framework to handle complex parallelism strategies (Tensor, Pipeline, Data Parallelism) across heterogeneous clusters.

### RayVirtualCluster and Placement Groups
The `RayVirtualCluster` class is responsible for creating **Placement Groups**, which reserve specific bundles of CPUs and GPUs on the cluster to ensure that distributed workers are co-located or distributed according to the training requirements [nemo_rl/distributed/virtual_cluster.py:22-28](). For details, see [Distributed Computing with Ray](#3.2).

### Isolated Environments (PY_EXECUTABLES)
NeMo RL uses the `PY_EXECUTABLES` abstraction to run different workers in isolated virtual environments [nemo_rl/distributed/virtual_cluster.py:55-78](). This allows a single training job to use `vLLM` for generation and `Megatron-Core` for training, even if they have conflicting library requirements.
*   `FSDP`: Environment for DTensor/PyTorch FSDP2 workers [nemo_rl/distributed/virtual_cluster.py:64-65]().
*   `MCORE`: Environment for Megatron-Core workers [nemo_rl/distributed/virtual_cluster.py:70-71]().
*   `VLLM`: Environment for vLLM generation workers [nemo_rl/distributed/virtual_cluster.py:61-62]().
*   `SGLANG`: Environment for SGLang generation workers [nemo_rl/distributed/virtual_cluster.py:76-77]().

**Sources:** [nemo_rl/distributed/virtual_cluster.py:55-78](), [ray.sub:125-127]()

---

## Policy Abstraction and Lifecycle

The `Policy` class acts as the primary interface for all LLM-based RL operations. It abstracts away the underlying training backend, allowing algorithms like GRPO or DPO to work seamlessly with either Megatron or DTensor.

### Key Interface Methods
*   `train(batch)`: Performs forward, backward, and optimizer steps.
*   `get_logprobs(batch)`: Computes log probabilities for importance sampling.
*   `generate(batch)`: Generates completions using the configured generation backend.

For details on the interface and worker initialization logic, see [Policy Abstraction and Lifecycle](#3.3).

**Sources:** [nemo_rl/distributed/ray_actor_environment_registry.py:37-38]()

---

## Worker Group Management

The `RayWorkerGroup` is the core orchestrator for parallel execution. It manages a set of Ray actors, handles data sharding, and ensures environment variables (like `RANK` and `WORLD_SIZE`) are correctly propagated to every process [nemo_rl/distributed/worker_groups.py:132-139]().

### Data Distribution
NeMo RL uses specialized data structures to manage tensors across distributed workers. It supports:
*   **Sharding**: Splitting global batches into micro-batches for DP ranks.
*   **Sequence Packing**: Efficiently packing multiple short sequences into a single block to minimize padding.

For details on actor management and data flow, see [Worker Group Management](#3.4).

**Sources:** [nemo_rl/distributed/worker_groups.py:132-170](), [nemo_rl/distributed/worker_groups.py:304-350]()

---

## Training and Generation Backends

NeMo RL supports multiple backends to optimize for different model sizes and hardware constraints.

### Training Backends
*   **DTensor (FSDP2)**: Best for models < 70B parameters. Uses PyTorch-native distributed tensors.
*   **Megatron-Core**: Best for very large models (> 70B) or multi-node scaling with 6D parallelism.
For details, see [Training Backends](#3.5).

### Generation Backends
During RL training, rollouts must be generated quickly. NeMo RL supports:
*   **vLLM**: High-throughput PagedAttention-based inference.
*   **SGLang**: Fast inference with optimized prefix caching.
*   **Megatron**: Native inference for Megatron-trained models.
*   **TRT-LLM**: TensorRT-LLM for optimized inference.
For details, see [Generation Backends](#3.6).

**Sources:** [docs/design-docs/training-backends.md:4-8](), [nemo_rl/distributed/ray_actor_environment_registry.py:34-42]()

---

## Component Interaction Diagram

This diagram shows how a training algorithm (e.g., GRPO) interacts with the distributed infrastructure to perform a single training step.

```mermaid
sequenceDiagram
    participant Algo as GRPO Algorithm
    participant WG as RayWorkerGroup
    participant Policy as Policy (LM_Policy)
    participant Cluster as RayVirtualCluster
    
    Algo->>Cluster: Request Resources (Placement Groups)
    Cluster-->>Algo: Resource Handles
    
    Algo->>Policy: Initialize (Weights/Config)
    Policy->>WG: Spawn Workers (DTensor/Megatron)
    
    Note over Algo, WG: Training Loop Start
    
    Algo->>WG: generate(prompts)
    WG-->>Algo: rollouts (BatchedDataDict)
    
    Algo->>WG: train(rollouts + rewards)
    WG->>WG: Shard data across RANKS
    WG-->>Algo: loss/metrics
    
    Note over Algo, WG: Training Loop End
```

**Sources:** [nemo_rl/distributed/worker_groups.py:132-165](), [nemo_rl/distributed/virtual_cluster.py:21-31]()

---

