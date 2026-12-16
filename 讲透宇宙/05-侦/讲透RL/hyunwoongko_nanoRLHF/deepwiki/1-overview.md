<!-- source: DeepWiki mcp.deepwiki.com · repo hyunwoongko/nanoRLHF · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/one_step.png](assets/one_step.png)
- [nanorlhf/nanosets/io/json_io.py](nanorlhf/nanosets/io/json_io.py)
- [nanorlhf/nanosets/utils.py](nanorlhf/nanosets/utils.py)

</details>



This page introduces nanoRLHF as an educational RLHF (Reinforcement Learning from Human Feedback) training system. It explains the project's purpose, design philosophy, and the six core modules that compose into a complete training pipeline. For detailed installation instructions and getting started guides, see [Installation and Getting Started](#1.2). For information about the overall system architecture and module interactions, see [System Architecture](#1.1).

## Purpose and Scope

nanoRLHF is a minimal, educational reimplementation of large-scale RLHF training infrastructure. The project implements nearly all core components from scratch (except PyTorch and Triton) to facilitate understanding of how modern LLM training systems work at a fundamental level. The implementation trains a Qwen3-0.6B model on open-source math datasets through supervised fine-tuning (SFT) followed by PPO-based reinforcement learning.

The codebase is structured as six independent modules that compose into a complete system:
- **Data handling**: Zero-copy dataset storage and loading
- **Distributed execution**: Task scheduling and worker management
- **Model parallelism**: 3D parallelism for multi-GPU training
- **GPU optimization**: Custom kernels for performance-critical operations
- **Inference**: High-throughput LLM generation
- **RLHF orchestration**: SFT and RL training workflows

Sources: [README.md:1-13]()

## Design Philosophy

The project follows a "nano" philosophy inspired by [nanoGPT](https://github.com/karpathy/nanoGPT): prioritizing clarity and educational value over production readiness or efficiency. Each module is a standalone reimplementation that can be studied independently, with minimal abstractions and explicit implementations of core algorithms.

Key design principles include:

| Principle | Implementation Approach |
|-----------|------------------------|
| **Educational Focus** | Clear code structure with extensive inline documentation explaining design decisions |
| **Minimal Dependencies** | Only PyTorch and Triton as external computation libraries; all other systems built from scratch |
| **Modular Architecture** | Six independent modules that can be understood separately before studying their composition |
| **Single-Node Constraint** | Supports only single-node multi-GPU training to keep distributed coordination simple |
| **Complete Pipeline** | End-to-end workflow from raw data to trained model evaluation |

The implementation intentionally trades performance for understandability. For example, the distributed runtime uses HTTP JSON RPC instead of high-performance protocols, and the attention kernels implement basic optimizations without extensive tuning.

Sources: [README.md:9-12](), [README.md:14-17]()

## Six Core Modules

The system is organized as six modules arranged in a dependency hierarchy. Lower layers provide foundational capabilities that higher layers build upon.

```mermaid
graph TB
    subgraph Infrastructure["Infrastructure Layer"]
        nanosets["nanosets<br/>Zero-Copy Dataset Library"]
        nanoray["nanoray<br/>Distributed Runtime"]
    end
    
    subgraph Compute["Compute Layer"]
        nanotron["nanotron<br/>3D Parallelism Engine"]
        kernels["kernels<br/>Triton Kernel Library"]
    end
    
    subgraph Application["Application Layer"]
        nanovllm["nanovllm<br/>Inference Engine"]
        nanoverl["nanoverl<br/>RLHF Framework"]
    end
    
    nanosets -->|"Data loading"| nanoverl
    nanoray -->|"Worker management"| nanoverl
    nanoray -->|"Actor spawning"| nanovllm
    nanotron -->|"Model parallelism"| nanoverl
    nanotron -->|"Distributed inference"| nanovllm
    kernels -->|"Flash attention"| nanovllm
    kernels -->|"Kernel operations"| nanoverl
    nanovllm -->|"Rollout generation"| nanoverl
```

**Diagram: Module Dependency Architecture**

Sources: [README.md:37-88]()

### Infrastructure Layer

**nanosets** provides Arrow-style columnar data structures with zero-copy operations. The module implements its own `.nano` file format (similar to Apache Arrow's `.arrow` IPC format) that enables memory-mapped file access and efficient batch processing without data copying. Core abstractions include:
- `PrimitiveArray`, `StringArray`, `ListArray`, `StructArray`, `TensorArray` for typed columnar storage
- `RecordBatch` for horizontal slices of columnar data
- `Table` for collections of batches
- `write_table`/`read_table` for IPC serialization

The module converts raw JSONL datasets to `.nano` format for training. See [nanosets: Zero-Copy Data Handling](#2) for details.

**nanoray** implements distributed task scheduling and remote actor execution, inspired by Ray. The module provides:
- `Session` for managing distributed execution context
- `@remote` decorator for creating remote functions and actors
- `PlacementGroup` for resource allocation and worker co-location
- RPC client/server for cross-worker communication

The module coordinates distributed training by spawning workers on different GPUs and routing tasks between them. See [nanoray: Distributed Computing Runtime](#3) for details.

Sources: [README.md:40-55]()

### Compute Layer

**nanotron** implements 3D parallelism (Tensor Parallel, Pipeline Parallel, Data Parallel with ZeRO) for distributing model training across multiple GPUs. Core components include:
- `TensorParallel` wrapper for splitting tensors across GPUs
- `PipelineParallel` wrapper for splitting model layers across GPUs
- `DataParallel` wrapper for data parallelism with ZeRO optimizer
- Model Parallel Unit (MPU) for coordinating parallel execution
- `save_parallelized`/`from_parallelized` for checkpoint management

The module enables training models larger than single GPU memory and provides checkpoint merging utilities. See [nanotron: 3D Parallelism Engine](#4) for details.

**kernels** provides Triton-based GPU kernels for performance-critical operations. Key kernels include:
- `flash_attn_varlen_func` for variable-length prefill attention
- `flash_attn_decode_paged` for split-K decode attention
- `store_kvcache` for efficient KV cache storage
- CUDA graph capture utilities

These kernels optimize inference throughput during RL rollout generation. See [kernels: GPU Optimization Library](#5) for details.

Sources: [README.md:56-71]()

### Application Layer

**nanovllm** implements high-performance LLM inference with continuous batching and paged attention, inspired by vLLM. Core components include:
- `LLMEngine` for orchestrating inference requests
- `ModelRunner` remote actors for distributed generation
- `Scheduler` for managing prefill/decode phases
- `BlockManager` for paged KV cache allocation
- `Context` for tracking execution state

The module generates rollout responses during RL training with high throughput. See [nanovllm: High-Performance Inference Engine](#6) for details.

**nanoverl** orchestrates the complete RLHF training pipeline, including SFT and PPO-based RL. Core components include:
- `SFTTrainer`/`SFTWorker` for supervised fine-tuning
- `RLTrainer` for coordinating RL training
- `ActorCriticRefWorker` for maintaining actor/critic/reference models
- `RolloutWorkerGroup` for distributed rollout generation
- `RewardManager` for computing reward scores

The module integrates all other modules to implement the complete training workflow. See [nanoverl: RLHF Training Framework](#7) for details.

Sources: [README.md:72-88]()

## Training Pipeline Flow

The nanoRLHF pipeline follows a three-phase workflow: data preparation, supervised fine-tuning, and reinforcement learning. Each phase produces artifacts consumed by the next.

```mermaid
graph LR
    subgraph Phase1["Phase 1: Data Preparation"]
        RawSFT["NuminaMath-CoT<br/>JSONL files"]
        RawRL["DeepMath-103K<br/>JSONL files"]
        
        RawSFT -->|"prepare_sft_data.sh<br/>tokenize & pack"| NanoSFT[".nano format<br/>180k train + 1k val"]
        RawRL -->|"prepare_rl_data.sh<br/>tokenize & pack"| NanoRL[".nano format<br/>~84k samples"]
    end
    
    subgraph Phase2["Phase 2: Supervised Fine-Tuning"]
        Base["Qwen3-0.6B-base<br/>HuggingFace"]
        NanoSFT -->|"train_sft.sh<br/>SFTTrainer"| SFTModel["SFT Checkpoint<br/>TP=2 PP=2 DP=2"]
        Base --> SFTModel
        
        SFTModel -->|"merge_sft_model.sh<br/>from_parallelized"| Merged["merged/<br/>pytorch_model.bin"]
        Merged -->|"eval_sft_model.sh<br/>MATH-500"| SFTScore["40-43% accuracy"]
    end
    
    subgraph Phase3["Phase 3: Reinforcement Learning"]
        NanoRL -->|"train_rl.sh<br/>RLTrainer"| RLModel["RL Checkpoint<br/>PPO updates"]
        Merged --> RLModel
        
        RLModel -->|"merge_rl_model.sh<br/>from_parallelized"| RLMerged["merged/<br/>pytorch_model.bin"]
        RLMerged -->|"eval_rl_model.sh<br/>MATH-500"| RLScore["43-47% accuracy"]
    end
```

**Diagram: End-to-End Training Pipeline**

Sources: [README.md:92-189]()

### Phase 1: Data Preparation

Raw datasets in JSONL format are tokenized and converted to `.nano` format for efficient training. The `prepare_sft_data.sh` script processes the NuminaMath-CoT dataset, while `prepare_rl_data.sh` handles the DeepMath-103K dataset.

Key steps in data preparation:
1. Load raw JSONL files using `from_jsonl` from [nanorlhf/nanosets/io/json_io.py:184-219]()
2. Tokenize text using Qwen3 tokenizer
3. Pack sequences with attention masks and position IDs
4. Write to `.nano` format using `write_table`
5. Memory-map files for zero-copy access during training

The `.nano` format uses columnar arrays with bitmap validity tracking, enabling efficient batch construction without data copying. See [IPC Serialization Format](#2.2) for format details.

Sources: [README.md:92-145]()

### Phase 2: Supervised Fine-Tuning

The SFT phase trains Qwen3-0.6B-base using 3D parallelism with configuration:
- Tensor Parallel: 2 (splits attention heads and FFN across 2 GPUs)
- Pipeline Parallel: 2 (splits model layers across 2 stages)
- Data Parallel: 2 (replicates across 2 data parallel groups)
- Total GPUs: 2 × 2 × 2 = 8

Training uses the `SFTTrainer` class which spawns `SFTWorker` remote actors via `nanoray`. Each worker initializes a parallelized model using `nanotron` wrappers and trains on batches from the `.nano` dataset.

The training script `train_sft.sh` runs for ~2109 steps, achieving 40-43% accuracy on MATH-500 evaluation. Checkpoints are saved in parallelized format (e.g., `pytorch_model_tp0_pp1.bin`) and merged using `merge_sft_model.sh` for deployment.

Sources: [README.md:101-135]()

### Phase 3: Reinforcement Learning

The RL phase uses PPO (Proximal Policy Optimization) with one-step off-policy optimization. The `RLTrainer` coordinates three types of workers:

1. **ActorCriticRefWorker**: Maintains actor, critic, and reference models with 3D parallelism
2. **RolloutWorkerGroup**: Runs `nanovllm` inference engines for fast generation
3. **RewardManager**: Computes reward scores for generated responses

```mermaid
graph TB
    Driver["RLTrainer<br/>(driver process)"]
    
    subgraph Workers["Remote Workers (nanoray)"]
        ACR["ActorCriticRefWorker<br/>Actor + Critic + Ref<br/>TP=2 PP=2"]
        RW["RolloutWorkerGroup<br/>nanovllm.LLMEngine<br/>TP=2 replicas"]
    end
    
    Dataset[".nano RL dataset<br/>~84k prompts"]
    Reward["RewardManager<br/>compute_score()"]
    
    Driver -->|"1. load_batch()"| Dataset
    Driver -->|"2. sync_actor_to_rollout()"| ACR
    ACR -->|"copy weights"| RW
    Driver -->|"3. async_generate()"| RW
    RW -->|"responses"| Driver
    Driver -->|"4. compute_score()"| Reward
    Reward -->|"rewards"| Driver
    Driver -->|"5. make_experience()"| ACR
    ACR -->|"advantages"| Driver
    Driver -->|"6. step() PPO update"| ACR
```

**Diagram: RL Training Iteration Flow**

The training loop implements one-step off-policy optimization:
1. Synchronize actor weights to rollout workers
2. Generate rollouts asynchronously while processing current batch
3. Compute rewards and advantages
4. Update actor/critic with PPO loss
5. Save checkpoints and metrics

After ~200 steps, the RL model achieves 43-47% accuracy on MATH-500, showing improvement over SFT (40-43%) but remaining below the reference Qwen3-0.6B non-thinking model (49.8%).

Sources: [README.md:147-189]()

## System Requirements and Constraints

nanoRLHF is designed for single-node multi-GPU training with the following requirements:

| Requirement | Specification |
|-------------|---------------|
| **Hardware** | 8 × H200 or A100 80GB GPUs (single node) |
| **Software** | Python 3.10, PyTorch with CUDA support, Triton |
| **Constraints** | Single-node only (no multi-node distributed training) |
| **Dependencies** | All versions strictly pinned except PyTorch |

The single-node constraint simplifies distributed coordination by avoiding cross-node networking complexity. All communication occurs via NCCL for GPU-to-GPU transfers within the node, and HTTP JSON RPC for driver-to-worker coordination.

The 8-GPU requirement enables full 3D parallelism (TP=2, PP=2, DP=2) for training and evaluation. Smaller configurations may work but have not been tested extensively.

Sources: [README.md:14-35]()

## Module Interaction During Training

The following diagram shows how modules interact during a single RL training step, illustrating the complete system composition:

```mermaid
sequenceDiagram
    participant Trainer as "RLTrainer<br/>(nanoverl)"
    participant Sets as "Dataset<br/>(nanosets)"
    participant Ray as "Session<br/>(nanoray)"
    participant Worker as "ActorCriticRefWorker<br/>(nanotron)"
    participant Rollout as "LLMEngine<br/>(nanovllm)"
    participant Kernel as "flash_attn_decode_paged<br/>(kernels)"
    
    Trainer->>Sets: "load next batch"
    Sets-->>Trainer: "RecordBatch<br/>zero-copy"
    
    Trainer->>Ray: "sync_actor_to_rollout.remote()"
    Ray->>Worker: "RPC call"
    Worker->>Rollout: "copy actor weights"
    
    Trainer->>Ray: "async_generate.remote(prompts)"
    Ray->>Rollout: "generate() call"
    
    loop "Prefill + Decode"
        Rollout->>Kernel: "flash_attn_varlen_func"
        Rollout->>Kernel: "flash_attn_decode_paged"
    end
    
    Rollout-->>Ray: "responses + tokens"
    Ray-->>Trainer: "ObjectRef.get()"
    
    Trainer->>Trainer: "RewardManager.compute_score()"
    
    Trainer->>Ray: "make_experience.remote()"
    Ray->>Worker: "RPC call"
    Worker->>Worker: "compute logprobs (actor, ref)<br/>compute values (critic)<br/>compute GAE advantages"
    Worker-->>Ray: "experience buffer"
    Ray-->>Trainer: "experience info"
    
    Trainer->>Ray: "step.remote()"
    Ray->>Worker: "RPC call"
    
    loop "PPO epochs × mini-batches"
        Worker->>Worker: "forward actor & critic<br/>compute clipped losses<br/>backward & optimizer.step()"
    end
    
    Worker-->>Ray: "training metrics"
    Ray-->>Trainer: "metrics dict"
```

**Diagram: Cross-Module Interaction in RL Training Step**

This sequence demonstrates:
- **nanosets** provides zero-copy data loading
- **nanoray** coordinates remote execution via `Session` and RPC
- **nanotron** parallelizes actor/critic/reference models
- **kernels** optimizes attention during generation
- **nanovllm** generates rollouts with continuous batching
- **nanoverl** orchestrates the complete workflow

Sources: [README.md:38-88]()

---

