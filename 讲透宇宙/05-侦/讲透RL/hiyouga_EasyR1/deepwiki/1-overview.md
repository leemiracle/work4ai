<!-- source: DeepWiki mcp.deepwiki.com · repo hiyouga/EasyR1 · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a high-level overview of EasyR1, including its purpose, key features, supported models and algorithms, and core architectural components. For detailed information about specific subsystems, see:
- Installation procedures: [Installation and Setup](#2)
- Detailed architecture: [System Architecture](#3)
- Configuration system: [Configuration System](#4)
- Training workflows: [Training Pipeline](#6)

## What is EasyR1

EasyR1 is a multi-modality reinforcement learning training framework designed for training both language models and vision-language models using various RL algorithms. It is a fork of the [veRL](https://github.com/volcengine/verl) project, extended to support vision-language models and optimized for efficiency and scalability.

The framework is built on three core technologies:
- **Ray**: Distributed orchestration and resource management
- **PyTorch FSDP**: Model sharding for training
- **vLLM**: High-performance inference engine with SPMD mode

The entry point for training is the CLI at [verl/trainer/main_ppo.py:1-500](), which orchestrates the entire training pipeline through the `RayPPOTrainer` class defined in [verl/trainer/ppo/ray_trainer.py:1-800]().

**Sources:** [README.md:1-250]()

## Key Features

EasyR1 provides the following capabilities:

| Feature Category | Capabilities |
|-----------------|--------------|
| **Model Support** | Language models (Llama3, Qwen2/2.5/3), Vision-Language models (Qwen2-VL, Qwen2.5-VL, Qwen3-VL), DeepSeek-R1 distill models |
| **Training Methods** | Full fine-tuning, LoRA fine-tuning |
| **Memory Optimizations** | Padding-free training, CPU parameter offloading, optimizer state offloading |
| **Distributed Training** | Multi-node training via Ray, FSDP model sharding, vLLM tensor parallelism |
| **Checkpointing** | Automatic checkpoint saving, resuming from latest/best checkpoint |
| **Logging & Tracking** | Wandb, SwanLab, Mlflow, TensorBoard integration |
| **Data Processing** | Multi-modal data (text, images, videos), custom dataset formats |

**Sources:** [README.md:13-37]()

## Supported Models and Algorithms

### Supported Model Architectures

| Model Type | Model Names | Configuration Location |
|-----------|-------------|----------------------|
| Language Models | Llama3, Qwen2, Qwen2.5, Qwen3 | [verl/utils/model.py:1-200]() |
| Vision-Language Models | Qwen2-VL, Qwen2.5-VL, Qwen3-VL | [verl/utils/model.py:1-200]() |
| Distilled Models | DeepSeek-R1 distill | Model-specific configurations |

### Supported RL Algorithms

| Algorithm | Description | Implementation |
|-----------|-------------|----------------|
| **GRPO** | Group Relative Policy Optimization | [verl/trainer/ppo/core_algos/grpo.py:1-300]() |
| **DAPO** | Decoupled Advantage Policy Optimization | [verl/trainer/ppo/core_algos/dapo.py:1-300]() |
| **ReMax** | Reward Maximization | [verl/trainer/ppo/core_algos/remax.py:1-300]() |
| **RLOO** | Reinforce Leave-One-Out | [verl/trainer/ppo/core_algos/rloo.py:1-300]() |
| **GSPO** | Token-level loss variant | [verl/trainer/ppo/core_algos/gspo.py:1-300]() |
| **CISPO** | Detached clipping variant | [verl/trainer/ppo/core_algos/cispo.py:1-300]() |
| **SAPO** | Temperature gating variant | [verl/trainer/ppo/core_algos/sapo.py:1-300]() |
| **Reinforce++** | Enhanced Reinforce | [verl/trainer/ppo/core_algos/reinforce_plus_plus.py:1-300]() |

**Sources:** [README.md:15-28]()

## Core Architecture Components

The following diagram maps EasyR1's high-level system components to their corresponding code entities:

```mermaid
graph TB
    subgraph "Entry Point"
        CLI["CLI Entry<br/>main_ppo.py<br/>verl.trainer.main_ppo"]
        ConfigLoader["PPOConfig<br/>verl.trainer.config.PPOConfig"]
    end
    
    subgraph "Training Orchestrator"
        Trainer["RayPPOTrainer<br/>verl.trainer.ppo.ray_trainer.RayPPOTrainer"]
        ResourceMgr["ResourcePoolManager<br/>verl.utils.ray_utils.ResourcePoolManager"]
    end
    
    subgraph "Worker Components"
        FSDPWorker["FSDPWorker<br/>verl.workers.fsdp_workers.FSDPWorker"]
        ActorRole["Actor Role<br/>DataParallelPPOActor<br/>verl.trainer.ppo.workers.fsdp_workers"]
        CriticRole["Critic Role<br/>DataParallelPPOCritic<br/>verl.trainer.ppo.workers.fsdp_workers"]
        RolloutRole["Rollout Role<br/>vLLMRollout<br/>verl.trainer.ppo.rollout.vllm_rollout"]
        RefRole["Reference Role<br/>DataParallelPPORefPolicy<br/>verl.trainer.ppo.workers.fsdp_workers"]
    end
    
    subgraph "Distributed Infrastructure"
        RayCluster["Ray Cluster<br/>ray.init()"]
        FSDP["PyTorch FSDP<br/>torch.distributed.fsdp.FullyShardedDataParallel"]
        vLLMEngine["vLLM Engine<br/>vllm.LLMEngine"]
    end
    
    subgraph "Weight Management"
        ShardMgr["FSDPVLLMShardingManager<br/>verl.utils.fsdp_utils.FSDPVLLMShardingManager"]
        CheckpointMgr["FSDPCheckpointManager<br/>verl.utils.checkpoint.FSDPCheckpointManager"]
    end
    
    subgraph "Data Flow"
        Dataset["RLHFDataset<br/>verl.utils.dataset.RLHFDataset"]
        DataLoader["StatefulDataLoader<br/>verl.utils.dataset.StatefulDataLoader"]
        DataProto["DataProto<br/>verl.protocol.DataProto"]
    end
    
    CLI --> ConfigLoader
    ConfigLoader --> Trainer
    Trainer --> ResourceMgr
    ResourceMgr --> FSDPWorker
    
    FSDPWorker --> ActorRole
    FSDPWorker --> CriticRole
    FSDPWorker --> RolloutRole
    FSDPWorker --> RefRole
    
    Trainer --> RayCluster
    ActorRole --> FSDP
    CriticRole --> FSDP
    RolloutRole --> vLLMEngine
    
    FSDPWorker --> ShardMgr
    Trainer --> CheckpointMgr
    
    Trainer --> Dataset
    Dataset --> DataLoader
    DataLoader --> DataProto
    
    ShardMgr --> FSDP
    ShardMgr --> vLLMEngine
```

**Sources:** [verl/trainer/main_ppo.py:1-500](), [verl/trainer/ppo/ray_trainer.py:1-800](), [verl/workers/fsdp_workers.py:1-1000]()

## Training Workflow: From Input to Model Update

This diagram illustrates the complete training workflow, showing how data flows through different code components:

```mermaid
flowchart TB
    Start["User runs:<br/>bash examples/*.sh"] --> MainEntry["main_ppo.py<br/>main() function"]
    
    MainEntry --> LoadConfig["PPOConfig.from_dict()<br/>Load configuration"]
    LoadConfig --> InitRay["ray.init()<br/>Initialize Ray cluster"]
    
    InitRay --> CreateTrainer["RayPPOTrainer<br/>__init__()"]
    CreateTrainer --> InitWorkers["init_workers()<br/>Create worker groups"]
    
    InitWorkers --> ActorWG["Actor: RayWorkerGroup<br/>FSDPWorker with Actor role"]
    InitWorkers --> CriticWG["Critic: RayWorkerGroup<br/>FSDPWorker with Critic role"]
    InitWorkers --> RolloutWG["Rollout: RayWorkerGroup<br/>FSDPWorker with Rollout role"]
    InitWorkers --> RefWG["Reference: RayWorkerGroup<br/>FSDPWorker with Ref role"]
    
    RefWG --> TrainLoop["fit()<br/>Main training loop"]
    
    subgraph "Training Iteration"
        TrainLoop --> LoadBatch["StatefulDataLoader<br/>next() batch"]
        LoadBatch --> GenerateSeqs["vLLMRollout.generate_sequences()<br/>n=5 samples per prompt"]
        
        GenerateSeqs --> FilterCheck{"online_rejection_sampling?"}
        FilterCheck -->|Yes| Score["Compute rewards<br/>filter by threshold"]
        Score --> Rebalance["balance_and_to_tensor()<br/>Equalize tokens"]
        FilterCheck -->|No| Rebalance
        
        Rebalance --> ComputeReward["apply_reward_fn()<br/>Compute final rewards"]
        ComputeReward --> ActorForward["DataParallelPPOActor<br/>compute_log_prob()"]
        ActorForward --> RefForward["DataParallelPPORefPolicy<br/>compute_ref_log_prob()"]
        RefForward --> CriticForward["DataParallelPPOCritic<br/>compute_values()"]
        
        CriticForward --> ComputeAdv["compute_advantage()<br/>GRPO/GAE/RLOO/etc."]
        ComputeAdv --> UpdateCritic["DataParallelPPOCritic<br/>update_critic()"]
        UpdateCritic --> UpdateActor["DataParallelPPOActor<br/>update_policy()"]
        
        UpdateActor --> SyncWeights["FSDPVLLMShardingManager<br/>update_weight()"]
        SyncWeights --> SaveCheck{"save_freq reached?"}
        SaveCheck -->|Yes| SaveCkpt["FSDPCheckpointManager<br/>save_checkpoint()"]
        SaveCheck -->|No| LogMetrics["Tracker.log_metrics()"]
        SaveCkpt --> LogMetrics
    end
    
    LogMetrics --> TrainLoop
    TrainLoop -->|Complete| Merge["model_merger.py<br/>Merge FSDP shards"]
    Merge --> End["Training complete<br/>HF format model"]
```

**Sources:** [verl/trainer/main_ppo.py:1-500](), [verl/trainer/ppo/ray_trainer.py:1-800](), [verl/trainer/ppo/rollout/vllm_rollout.py:1-600](), [verl/trainer/ppo/workers/fsdp_workers.py:1-1200]()

## Design Philosophy: HybridEngine and vLLM SPMD

EasyR1's efficiency comes from two core design principles:

### HybridEngine Architecture

The HybridEngine design separates training and inference into different execution modes:

| Component | Purpose | Implementation | Memory Strategy |
|-----------|---------|----------------|-----------------|
| **FSDP Training** | Model parameter updates | `torch.distributed.fsdp.FullyShardedDataParallel` | Sharded parameters across GPUs, CPU offloading |
| **vLLM Inference** | Fast sequence generation | `vllm.LLMEngine` with SPMD mode | Tensor parallel, optimized KV cache |
| **Weight Synchronization** | Keep training and inference consistent | `FSDPVLLMShardingManager` | Converts between FSDP shards and vLLM TP format |

The `FSDPVLLMShardingManager` at [verl/utils/fsdp_utils.py:1-800]() handles the conversion between FSDP's sharded format and vLLM's tensor-parallel format, enabling efficient switching between training and generation phases.

### vLLM SPMD Mode

vLLM's SPMD (Single Program Multiple Data) mode enables:
- **Tensor Parallelism**: Model weights distributed across GPUs (e.g., TP=2, TP=8)
- **PagedAttention**: Efficient KV cache management
- **Continuous Batching**: Dynamic batching for variable-length sequences
- **Flash Attention**: Optimized attention computation

The `vLLMRollout` class at [verl/trainer/ppo/rollout/vllm_rollout.py:1-600]() wraps the vLLM engine and provides the interface for generating multiple response candidates per prompt during the rollout phase.

**Sources:** [README.md:11-11](), [verl/utils/fsdp_utils.py:1-800](), [verl/trainer/ppo/rollout/vllm_rollout.py:1-600]()

## Hardware Requirements

The following table shows estimated GPU memory requirements for different model sizes and training methods:

| Method | Precision | 1.5B | 3B | 7B | 32B | 72B |
|--------|-----------|------|-----|-----|------|------|
| GRPO Full Fine-Tuning | AMP | 2×24GB | 4×40GB | 8×40GB | 16×80GB | 32×80GB |
| GRPO Full Fine-Tuning | BF16 | 1×24GB | 1×40GB | 4×40GB | 8×80GB | 16×80GB |
| GRPO LoRA Fine-Tuning | AMP | 1×12GB | 1×24GB | 2×32GB | 2×80GB | 4×80GB |

To enable BF16 training, use configuration parameters:
- `worker.actor.fsdp.torch_dtype=bf16`
- `worker.actor.optim.strategy=adamw_bf16`

**Sources:** [README.md:65-76]()

## Quick Start Example

The simplest way to start training is using the provided shell scripts:

```bash
# Clone and install
git clone https://github.com/hiyouga/EasyR1.git
cd EasyR1
pip install -e .

# Run GRPO training on Qwen2.5-VL
bash examples/qwen2_5_vl_7b_geo3k_grpo.sh

# Merge checkpoint to HuggingFace format
python3 scripts/model_merger.py --local_dir checkpoints/easy_r1/exp_name/global_step_1/actor
```

The shell scripts configure the training by:
1. Setting environment variables for model paths and output directories
2. Calling `python3 -m verl.trainer.main_ppo` with a YAML configuration file
3. The configuration is loaded by `PPOConfig` at [verl/trainer/config/__init__.py:1-300]()

For detailed setup instructions, see [Installation and Setup](#2). For training workflow details, see [Training Pipeline](#6).

**Sources:** [README.md:78-112](), [examples/qwen2_5_vl_7b_geo3k_grpo.sh:1-50]()

---

