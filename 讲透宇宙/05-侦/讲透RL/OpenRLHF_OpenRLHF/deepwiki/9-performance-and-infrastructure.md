<!-- source: DeepWiki mcp.deepwiki.com · repo OpenRLHF/OpenRLHF · page 9 Performance and Infrastructure · fetched 2026-11-13 -->

# Performance and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [openrlhf/utils/deepspeed/deepspeed.py](openrlhf/utils/deepspeed/deepspeed.py)
- [openrlhf/utils/deepspeed/deepspeed_utils.py](openrlhf/utils/deepspeed/deepspeed_utils.py)

</details>



OpenRLHF achieves high-throughput RLHF training through a three-layer distributed architecture combining Ray orchestration, vLLM inference acceleration, and DeepSpeed memory-efficient training. This page provides a high-level overview of the infrastructure components, resource allocation strategies, and performance optimizations for scaling models up to 70B+ parameters.

For granular implementation details, refer to the following child pages:
- **[Memory Optimization Strategies](#9.1)** — Detail techniques for reducing memory footprint: ZeRO-3, gradient checkpointing, bf16/fp16, 4-bit quantization, LoRA, sample packing, and DeepSpeed sleep/offload modes.
- **[Performance Tuning Guide](#9.2)** — Explain speed optimizations: Flash Attention, Ring Attention, vLLM tuning, hybrid engine configurations, dynamic batching, and sequence length balancing.
- **[Deployment and Infrastructure Setup](#9.3)** — Cover Docker deployment, SLURM integration, multi-node setup, Ray cluster configuration, and production considerations.
- **[Testing and Continuous Integration](#9.4)** — Document the `tests/` suite, GitHub Actions python-package workflow, pre-commit hooks, and contribution guidelines.

**Key Design Principles:**
- **Hybrid Engine Architecture**: Time-multiplexed GPU sharing between training (`DeepspeedStrategy`) and generation (`RolloutRayActor`) phases [README.md:94-95]().
- **Zero-Copy Weight Synchronization**: Efficient GPU-to-GPU communication via NCCL and CUDA IPC (`update_weight_cuda_ipc`) for weight updates from Actor to vLLM workers [openrlhf/trainer/ray/vllm_engine.py:121-127]().
- **Flexible Resource Allocation**: Ray-based scheduling allows separating or colocating Actor, Reward, Reference, and Critic models to fit available hardware [README.md:91-93]().

---

## Infrastructure Architecture

OpenRLHF's distributed architecture separates concerns across three infrastructure layers, each with specific responsibilities in the training pipeline.

### Three-Layer Architecture

```mermaid
%% Title: OpenRLHF Distributed Infrastructure Architecture
graph TB
    subgraph "CLI Entry Point"
        CLI["train_ppo_ray.py"]
        CLI -- "--actor_num_nodes" --> Job["RayJob"]
    end

    subgraph "Ray Orchestration Layer"
        Job -- "ray job submit" --> PG["placement_group()"]
        PG -- "strategy='PACK'" --> ActorGroup["RayActorGroup"]
        ActorGroup -- "_actor_handlers[]" --> ModelRayActors["ModelRayActors"]
    end

    subgraph "Model Ray Actors"
        ModelRayActors -- "@ray.remote" --> PolicyActor["PolicyModelActor"]
        ModelRayActors -- "@ray.remote" --> CriticActor["CriticModelActor"]
    end

    subgraph "vLLM Generation"
        RolloutActor["RolloutRayActor"] -- "openrlhf.trainer.ray.vllm_engine" --> VLLMEngine["AsyncLLMEngine"]
    end

    subgraph "DeepSpeed Backend"
        Strategy["DeepspeedStrategy"] -- "setup_distributed()" --> DSConfig["get_train_ds_config()"]
        DSConfig -- "deepspeed.init_distributed()" --> Training["DSInit"]
    end

    PolicyActor -- "ActorPPOTrainer" --> Strategy
    CriticActor -- "CriticPPOTrainer" --> Strategy
```

**Sources:** [openrlhf/utils/deepspeed/deepspeed.py:82-117](), [openrlhf/utils/deepspeed/deepspeed_utils.py:7-68](), [openrlhf/trainer/ray/vllm_engine.py:34-64]()

**Layer responsibilities:**

1. **Ray Orchestration Layer**: Manages distributed scheduling. It handles resource allocation using `placement_group` to ensure models are correctly placed on cluster nodes [openrlhf/trainer/ray/vllm_engine.py:9-10]().
2. **vLLM Inference Layer**: Handles sample generation via `RolloutRayActor`. It utilizes `AsyncLLMEngine` for high-throughput token generation and supports multimodal data processing via `AgentExecutorBase` [openrlhf/trainer/ray/vllm_engine.py:14-30](), [openrlhf/trainer/ray/vllm_engine.py:63-153]().
3. **DeepSpeed Training Layer**: Orchestrated by `DeepspeedStrategy`, it provides memory-efficient training via ZeRO-1/2/3, tensor parallelism, and Ring Attention [openrlhf/utils/deepspeed/deepspeed.py:51-78]().

---

## Resource Allocation and Hybrid Engines

OpenRLHF supports colocation modes that trade off between GPU count requirements and memory efficiency. The choice determines whether models share GPUs or run in isolation.

### Colocation Modes

| Mode | CLI Flags | Description |
|------|-----------|-------------|
| **Distributed** | Default | Separate GPUs for each model component. |
| **Actor-Ref Colocation** | `--colocate_actor_ref` | Actor and Reference models share the same GPUs. |
| **Critic-Reward Colocation** | `--colocate_critic_reward` | Critic and Reward models share the same GPUs. |
| **Full Colocation** | `--colocate_all_models` | All models and vLLM engines share GPU resources to maximize utilization. |

### Hybrid Engine Memory Management

Hybrid engine scheduling allows models and vLLM engines to share GPU resources. This is achieved by time-multiplexing execution: when the vLLM engine is generating samples, the DeepSpeed training engine is idle and its states can be offloaded to CPU via `offload_deepspeed_states`, and vice versa [openrlhf/utils/deepspeed/deepspeed_utils.py:151-185](). The vLLM engine also supports `sleep()` and `wake_up()` mechanisms to release and reclaim GPU memory [openrlhf/trainer/ray/vllm_engine.py:136-152]().

```mermaid
%% Title: Hybrid Engine Resource Sharing and Weight Synchronization
graph LR
    Train["DeepspeedStrategy"] -- "offload_deepspeed_states()" --> Offload["CPU Offload"]
    Offload -- "llm.wake_up()" --> Rollout["RolloutRayActor.generate()"]
    Rollout -- "update_weight_cuda_ipc()" --> Worker["WorkerWrap"]
    Worker -- "load_weights()" --> VLLMModel["vLLM Model Runner"]
```

**Sources:** [openrlhf/utils/deepspeed/deepspeed_utils.py:151-211](), [openrlhf/trainer/ray/vllm_engine.py:121-152](), [openrlhf/trainer/ray/vllm_worker_wrap.py:32-70]()

---

## Overview of Child Pages

### 9.1 Memory Optimization Strategies
For techniques on reducing GPU memory overhead, see **[Memory Optimization Strategies](#9.1)**. Topics covered include:
- ZeRO-3 configuration and parameter partitioning via `DeepspeedStrategy` [openrlhf/utils/deepspeed/deepspeed.py:51-57]()
- Gradient checkpointing and parameter offloading (`adam_offload`, `offload_deepspeed_states`) [openrlhf/utils/deepspeed/deepspeed_utils.py:21-28](), [openrlhf/utils/deepspeed/deepspeed_utils.py:151-185]()
- Quantization (`load_in_4bit`) and LoRA parameter-efficient tuning
- DeepSpeed sleep and offload states coordination [openrlhf/trainer/ray/vllm_engine.py:136-152]()

### 9.2 Performance Tuning Guide
For optimization of computational speed and generation throughput, see **[Performance Tuning Guide](#9.2)**. Topics covered include:
- Flash Attention and Ring Attention setup via `setup_ring_attn` [openrlhf/utils/deepspeed/deepspeed.py:118-135]()
- vLLM tuning parameters, GPU memory utilization, prefix caching (`reset_prefix_cache`), and CUDA IPC weight synchronization [openrlhf/trainer/ray/vllm_engine.py:121-131]()
- Hybrid engine configurations, dynamic batching (`use_dynamic_batch`), and sequence length balancing [openrlhf/utils/deepspeed/deepspeed.py:74]()

### 9.3 Deployment and Infrastructure Setup
For production deployment, multi-node configuration, and cluster orchestration, see **[Deployment and Infrastructure Setup](#9.3)**. Topics covered include:
- Docker-based image building and container configuration
- SLURM integration and Ray cluster initialization across multi-node infrastructure
- Distributed process group setup (`init_process_group`, `stateless_init_process_group`) [openrlhf/trainer/ray/vllm_worker_wrap.py:1-30](), [openrlhf/utils/distributed_util.py:13-26]()

### 9.4 Testing and Continuous Integration
For validation, testing suites, and contribution workflows, see **[Testing and Continuous Integration](#9.4)**. Topics covered include:
- The `tests/` validation suite covering experience generation, loss aggregation, and PPO trainers
- GitHub Actions CI workflows and pre-commit hooks
- Contribution guidelines and code standards

---

