# Page: Overview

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

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/one_step.png](assets/one_step.png)
- [nanorlhf/nanosets/io/json_io.py](nanorlhf/nanosets/io/json_io.py)
- [nanorlhf/nanosets/utils.py](nanorlhf/nanosets/utils.py)

</details>



This document describes the overall architecture of nanoRLHF, explaining how its six core modules (nanosets, nanoray, nanotron, kernels, nanovllm, nanoverl) are structured and how they compose to form a complete RLHF training system. For specific implementation details of each module, see their respective pages: [nanosets](#2), [nanoray](#3), [nanotron](#4), [kernels](#5), [nanovllm](#6), [nanoverl](#7). For end-to-end training workflows, see [Complete Training Workflows](#8).

**Sources:** [README.md:1-208]()

---

## Design Philosophy

nanoRLHF is structured as a **layered, modular educational system** where each module addresses a specific technical concern in large-scale RLHF training. The design emphasizes:

- **Separation of concerns**: Each module has a well-defined responsibility
- **Bottom-up composition**: Lower layers provide foundational capabilities; higher layers orchestrate complex workflows
- **Educational clarity**: Minimal reimplementations focusing on core concepts rather than production optimizations
- **Single-node multi-GPU**: Designed for 8-GPU servers (e.g., 8×H200 or 8×A100), not multi-node clusters

The dependency flow is hierarchical: data infrastructure and distributed computing provide the foundation, model parallelism and kernels enable efficient computation, the inference engine provides fast generation, and the RLHF framework orchestrates the complete training pipeline.

**Sources:** [README.md:9-17]()

---

## Six-Module Architecture

```mermaid
graph TB
    subgraph Layer1["Data Infrastructure Layer"]
        nanosets["nanosets<br/>Zero-Copy Dataset Library"]
    end
    
    subgraph Layer2["Distributed Computing Layer"]
        nanoray["nanoray<br/>Distributed Runtime"]
    end
    
    subgraph Layer3["Model Parallelism Layer"]
        nanotron["nanotron<br/>3D Parallelism Engine"]
    end
    
    subgraph Layer4["Optimization Layer"]
        kernels["kernels<br/>Triton Kernel Library"]
    end
    
    subgraph Layer5["Inference Engine Layer"]
        nanovllm["nanovllm<br/>High-Performance LLM Inference"]
    end
    
    subgraph Layer6["RLHF Framework Layer"]
        nanoverl["nanoverl<br/>RLHF Training Framework"]
    end
    
    nanosets -->|"Efficient data loading"| nanoverl
    nanoray -->|"Distributed execution"| nanoverl
    nanoray -->|"Worker management"| nanovllm
    nanotron -->|"3D parallelism"| nanoverl
    nanotron -->|"Parallelized inference"| nanovllm
    kernels -->|"Optimized operations"| nanovllm
    kernels -->|"Attention kernels"| nanoverl
    nanovllm -->|"Fast rollout generation"| nanoverl
```

**Module Dependency Flow**

| Layer | Module | Key Responsibilities | Depends On |
|-------|--------|---------------------|------------|
| 1 | `nanosets` | Columnar arrays, `.nano` IPC format, zero-copy I/O | None |
| 2 | `nanoray` | Session management, RPC, remote actors, task scheduling | None |
| 3 | `nanotron` | Tensor/Pipeline/Data parallelism, MPU coordination | PyTorch, NCCL |
| 4 | `kernels` | Flash Attention, Paged Attention, CUDA graphs | Triton |
| 5 | `nanovllm` | LLMEngine, ModelRunner, Scheduler, KV cache | `nanoray`, `nanotron`, `kernels` |
| 6 | `nanoverl` | SFT/RL trainers, Actor-Critic, Rollout workers | All above modules |

**Sources:** [README.md:37-88]()

---

## Module 1: nanosets - Data Infrastructure

### Purpose
`nanosets` provides an Arrow-like columnar dataset library with zero-copy operations. It converts raw JSONL datasets into memory-mapped `.nano` files that can be loaded instantly without deserialization overhead.

### Key Components

**Columnar Array Types:**
- `PrimitiveArray`: Fixed-size types (int32, float32, etc.) with bitmap validity tracking
- `StringArray`: Variable-length UTF-8 strings with offset buffers
- `ListArray`: Nested lists with offset buffers
- `StructArray`: Named fields (column groups)
- `TensorArray`: Multi-dimensional tensor data

**I/O Operations:**
- `from_json()` / `from_jsonl()`: Load row-oriented JSON into columnar format
- `to_json()` / `to_jsonl()`: Export tables back to JSON
- `write_table()` / `read_table()`: IPC serialization to `.nano` format with mmap support

**Table Abstraction:**
- `Table`: Collection of `RecordBatch` instances, supports operations like `map()`, `filter()`, `shuffle()`
- `RecordBatch`: Single batch of columnar data

```mermaid
graph LR
    JSONL["Raw JSONL<br/>from_jsonl()"]
    List["Python List<br/>Table.from_list()"]
    Table["Table<br/>RecordBatch[]"]
    Nano[".nano file<br/>write_table()"]
    Mmap["Memory-mapped<br/>read_table()"]
    
    JSONL --> List
    List --> Table
    Table --> Nano
    Nano --> Mmap
    Mmap --> Table
```

**Sources:** [README.md:40-46](), [nanorlhf/nanosets/io/json_io.py:1-219](), [nanorlhf/nanosets/utils.py:1-103]()

---

## Module 2: nanoray - Distributed Coordination

### Purpose
`nanoray` is a minimal Ray-inspired distributed computing engine that manages worker processes, schedules tasks, and coordinates distributed execution across multiple GPUs via RPC.

### Key Components

**Session Management:**
- `Session`: Central coordinator managing scheduler, router, and local/remote workers
- `NodeConfig`: Specifies worker placement (num_cpus, num_gpus per worker)
- `PlacementGroup`: Resource allocation strategy (PACK vs SPREAD)

**Remote Execution:**
- `@nanoray.remote` decorator: Marks functions/classes as remotely executable
- `ObjectRef`: Future-like reference to remote computation results
- `RpcClient` / `RpcServer`: HTTP JSON-RPC communication between driver and workers

**Task Scheduling:**
- `Scheduler`: Queues tasks and dispatches to available workers
- `Router`: Routes RPC calls to appropriate worker endpoints

```mermaid
graph TB
    Driver["Driver Process<br/>Session.init()"]
    
    subgraph Workers["Remote Workers"]
        W1["Worker 0<br/>RpcServer"]
        W2["Worker 1<br/>RpcServer"]
        W3["Worker N<br/>RpcServer"]
    end
    
    Driver -->|"RpcClient<br/>submit task"| W1
    Driver -->|"RpcClient<br/>submit task"| W2
    Driver -->|"RpcClient<br/>submit task"| W3
    
    W1 -.->|"ObjectRef<br/>return result"| Driver
    W2 -.->|"ObjectRef<br/>return result"| Driver
    W3 -.->|"ObjectRef<br/>return result"| Driver
    
    PG["PlacementGroup<br/>resource allocation"]
    PG -.->|"assign GPUs"| Workers
```

**Sources:** [README.md:48-54]()

---

## Module 3: nanotron - 3D Parallelism

### Purpose
`nanotron` implements 3D parallelism (Tensor Parallel, Pipeline Parallel, Data Parallel with ZeRO) to distribute large models across multiple GPUs, enabling training of models that don't fit on a single device.

### Key Components

**Parallelism Wrappers:**
- `TensorParallel`: Splits weights/activations across GPUs (column/row parallel)
- `PipelineParallel`: Divides model layers into stages across GPUs
- `DataParallel`: Replicates model, shards data and optimizer states (ZeRO stages 1-3)

**MPU Coordination:**
- `MPU` (Model Parallel Unit): Manages process groups for TP/PP/DP dimensions
- NCCL-based communication: `all_reduce`, `all_gather`, `reduce_scatter`

**Checkpoint Management:**
- `save_parallelized()`: Saves sharded checkpoints (`pytorch_model_tpX_ppY.bin`)
- `from_parallelized()`: Loads sharded checkpoints back into parallelized model
- Checkpoint merging: Combines shards into single `pytorch_model.bin` for deployment

```mermaid
graph TB
    Model["Model<br/>e.g. Qwen3-0.6B"]
    
    subgraph TP["Tensor Parallel TP=2"]
        TP0["GPU 0<br/>half of weights"]
        TP1["GPU 1<br/>half of weights"]
    end
    
    subgraph PP["Pipeline Parallel PP=2"]
        Stage0["Stage 0<br/>first layers"]
        Stage1["Stage 1<br/>last layers"]
    end
    
    subgraph DP["Data Parallel DP=2"]
        Replica0["Replica 0<br/>batch shard 0"]
        Replica1["Replica 1<br/>batch shard 1"]
    end
    
    Model --> TP
    Model --> PP
    Model --> DP
    
    NCCL["NCCL<br/>all_reduce<br/>all_gather<br/>reduce_scatter"]
    
    TP -.-> NCCL
    PP -.-> NCCL
    DP -.-> NCCL
```

**Default Configuration (8 GPUs):**
- Tensor Parallel: `TP=2` (split weights across 2 GPUs)
- Pipeline Parallel: `PP=2` (2 pipeline stages)
- Data Parallel: `DP=2` (2 data replicas)
- Total: `2 × 2 × 2 = 8 GPUs`

**Sources:** [README.md:56-62]()

---

## Module 4: kernels - GPU Optimizations

### Purpose
`kernels` provides custom Triton kernels for performance-critical operations, primarily attention mechanisms and KV cache management.

### Key Components

**Attention Kernels:**
- `flash_attn_varlen_func`: Variable-length Flash Attention for prefill phase
- `flash_attn_decode_paged`: Paged attention for decode phase with split-K parallelization
- Split-K optimization: Parallelizes attention computation across sequence length dimension

**KV Cache Operations:**
- `store_kvcache`: Efficiently stores key/value tensors into paged blocks
- Block-based memory management: Fixed `block_size=256` tokens per block
- CUDA graph capture: Reduces kernel launch overhead

```mermaid
graph LR
    Prefill["Prefill Phase<br/>flash_attn_varlen_func"]
    Decode["Decode Phase<br/>flash_attn_decode_paged"]
    
    KV["KV Cache<br/>store_kvcache<br/>block_table"]
    
    Prefill --> KV
    KV --> Decode
    
    SplitK["Split-K<br/>parallelization"]
    Decode -.-> SplitK
```

**Sources:** [README.md:64-70]()

---

## Module 5: nanovllm - Inference Engine

### Purpose
`nanovllm` is a vLLM-inspired high-performance inference engine that provides continuous batching, paged KV cache, and distributed model execution for fast rollout generation during RL training.

### Key Components

**LLMEngine:**
- `LLMEngine`: Top-level orchestrator managing distributed ModelRunners
- `ModelRunner`: Remote actor running parallelized model on worker GPUs
- `generate()`: Entrypoint for batch generation requests

**Scheduling:**
- `Scheduler`: Manages sequence lifecycle (WAITING → RUNNING → FINISHED)
- Prefill/Decode separation: Different execution paths for initial tokens vs autoregressive generation
- `BlockManager`: Allocates/frees KV cache blocks for sequences

**Paged Memory:**
- `block_table`: Maps logical KV cache positions to physical memory blocks
- `slot_mapping`: Computes write positions for new tokens
- `Context`: Global state shared across workers

```mermaid
graph TB
    Driver["Driver<br/>generate requests"]
    
    Engine["LLMEngine<br/>orchestration"]
    
    subgraph Workers["ModelRunner Actors"]
        MR0["ModelRunner 0<br/>TP rank 0"]
        MR1["ModelRunner 1<br/>TP rank 1"]
    end
    
    Scheduler["Scheduler<br/>prefill/decode<br/>WAITING/RUNNING/FINISHED"]
    
    BlockMgr["BlockManager<br/>KV cache allocation"]
    
    Driver --> Engine
    Engine --> Scheduler
    Scheduler --> BlockMgr
    Engine -->|"nanoray.remote"| Workers
    
    Workers -->|"flash_attn_decode_paged"| KV["Paged KV Cache<br/>block_table<br/>slot_mapping"]
```

**Sources:** [README.md:72-79]()

---

## Module 6: nanoverl - RLHF Framework

### Purpose
`nanoverl` is the top-level RLHF training framework that orchestrates both Supervised Fine-Tuning (SFT) and Reinforcement Learning (PPO) phases, integrating all other modules into complete training workflows.

### Key Components

**Training Phases:**

1. **SFT Training:**
   - `SFTTrainer`: Driver process coordinating SFT
   - `SFTWorker`: Remote worker with 3D-parallelized model
   - `SFTDataset`: Loads `.nano` files via nanosets
   - Standard cross-entropy loss on next-token prediction

2. **RL Training:**
   - `RLTrainer`: Driver process coordinating PPO
   - `ActorCriticRefWorker`: Remote worker with actor, critic, and reference models (3D parallelized)
   - `RolloutWorkerGroup`: Manages nanovllm inference workers for generation
   - `RewardManager`: Computes reward scores from prompts and responses

**PPO Algorithm:**
- Policy model (actor): Generates responses, updated via PPO loss
- Value model (critic): Estimates state values, updated via value loss
- Reference model: Frozen copy for KL penalty computation
- One-step off-policy optimization: Async generation overlapped with training

```mermaid
graph TB
    Dataset[".nano Dataset<br/>nanosets.load_dataset"]
    
    RLTrainer["RLTrainer<br/>driver process"]
    
    ACR["ActorCriticRefWorker<br/>nanoray.remote actor"]
    
    subgraph Models["3D Parallelized Models"]
        Actor["Actor<br/>policy model"]
        Critic["Critic<br/>value model"]
        Ref["Reference<br/>frozen"]
    end
    
    RWG["RolloutWorkerGroup<br/>nanovllm LLMEngine"]
    
    Reward["RewardManager<br/>compute_score"]
    
    Dataset --> RLTrainer
    RLTrainer -->|"sync_actor_to_rollout"| ACR
    ACR --> Models
    RLTrainer -->|"async_generate"| RWG
    RWG -->|"responses"| Reward
    Reward -->|"scores"| RLTrainer
    RLTrainer -->|"make_experience"| ACR
    RLTrainer -->|"step PPO"| ACR
    
    ACR -.->|"parameter sync"| RWG
```

**Sources:** [README.md:81-88]()

---

## Inter-Module Communication Patterns

### Communication Layers

```mermaid
graph TB
    subgraph Application["Application Layer"]
        Trainer["RLTrainer / SFTTrainer"]
    end
    
    subgraph RPC["RPC Layer - nanoray"]
        Session["Session<br/>RpcClient"]
        Router["Router"]
        Server["RpcServer<br/>on workers"]
    end
    
    subgraph Compute["Compute Layer"]
        Workers["Remote Actors<br/>ActorCriticRefWorker<br/>ModelRunner"]
    end
    
    subgraph GPU["GPU Communication - NCCL"]
        TP["Tensor Parallel<br/>all_reduce"]
        PP["Pipeline Parallel<br/>send/recv"]
        DP["Data Parallel<br/>reduce_scatter"]
    end
    
    Trainer -->|"HTTP JSON-RPC"| Session
    Session --> Router
    Router --> Server
    Server --> Workers
    
    Workers --> TP
    Workers --> PP
    Workers --> DP
```

**Communication Breakdown:**

| Communication Type | Protocol | Use Case | Modules |
|--------------------|----------|----------|---------|
| Driver ↔ Workers | HTTP JSON-RPC | Task submission, result retrieval | nanoray |
| GPU ↔ GPU (intra-node) | NCCL | Tensor/Pipeline/Data parallel collectives | nanotron |
| Actor ↔ Rollout | Parameter sync via RPC | Copy actor weights to inference workers | nanoverl, nanovllm |
| Worker ↔ Storage | Memory-mapped read | Load `.nano` datasets | nanosets |
| Worker ↔ Storage | File I/O | Save/load checkpoints | nanotron |

**Sources:** [README.md:1-208]()

---

## Data Flow Through the System

```mermaid
graph TB
    Raw["Raw JSONL<br/>HuggingFace datasets"]
    
    Prepare["prepare_dataset<br/>tokenize"]
    
    Nano[".nano file<br/>nanosets.write_table<br/>mmap-able"]
    
    Load["load_dataset<br/>nanosets.read_table"]
    
    Table["Table<br/>RecordBatch[]<br/>columnar arrays"]
    
    Loader["DataLoader<br/>batch_size=256"]
    
    subgraph Training["Training Workers"]
        SFT["SFTWorker<br/>3D parallelized"]
        RL["ActorCriticRefWorker<br/>3D parallelized"]
    end
    
    Rollout["RolloutWorkerGroup<br/>nanovllm<br/>paged attention"]
    
    Checkpoint["Parallelized Checkpoint<br/>pytorch_model_tpX_ppY.bin"]
    
    Merge["merge_model.sh<br/>from_parallelized"]
    
    Merged["Merged Checkpoint<br/>pytorch_model.bin"]
    
    Raw --> Prepare
    Prepare --> Nano
    Nano --> Load
    Load --> Table
    Table --> Loader
    Loader --> Training
    Training --> Rollout
    Rollout --> Training
    Training --> Checkpoint
    Checkpoint --> Merge
    Merge --> Merged
```

**Key Data Transformations:**

1. **Preparation:** Raw text → tokenized `.nano` (nanosets)
2. **Loading:** `.nano` → zero-copy `Table` → batched tensors (nanosets + PyTorch)
3. **Training:** Batched tensors → forward/backward → gradients → checkpoints (nanotron + nanoverl)
4. **Inference:** Prompts → paged KV cache → generated tokens (nanovllm + kernels)
5. **Checkpointing:** Sharded parameters → merged single file (nanotron)

**Sources:** [README.md:92-189]()

---

## Example: RL Training Iteration

This diagram shows how all six modules interact during a single RL training iteration:

```mermaid
sequenceDiagram
    participant Driver as RLTrainer
    participant Ray as nanoray.Session
    participant ACR as ActorCriticRefWorker
    participant Rollout as RolloutWorkerGroup
    participant Reward as RewardManager
    participant Sets as nanosets
    
    Note over Driver,Sets: One RL Training Iteration
    
    Driver->>Sets: load_dataset.read_table
    Sets-->>Driver: Table RecordBatch
    
    Driver->>Ray: sync_actor_to_rollout
    Ray->>ACR: copy actor params
    ACR->>Rollout: sync weights
    
    Driver->>Ray: async_generate batch
    Ray->>Rollout: generate.remote
    Rollout->>Rollout: Scheduler.schedule<br/>prefill/decode
    Rollout->>Rollout: flash_attn_decode_paged<br/>split-K kernel
    Rollout-->>Ray: ObjectRef responses
    Ray-->>Driver: responses
    
    Driver->>Reward: compute_score prompts responses
    Reward-->>Driver: reward_scores
    
    Driver->>Ray: make_experience
    Ray->>ACR: make_experience.remote
    
    ACR->>ACR: compute_token_logprobs<br/>actor ref
    ACR->>ACR: compute_values<br/>critic
    ACR->>ACR: compute GAE advantages
    ACR-->>Ray: experience_info
    Ray-->>Driver: experience_info
    
    Driver->>Ray: step
    Ray->>ACR: step.remote
    
    loop PPO Epochs
        ACR->>ACR: Sample mini-batches
        ACR->>ACR: Forward actor critic
        ACR->>ACR: Compute clipped losses
        ACR->>ACR: Backward optimizer.step
    end
    
    ACR-->>Ray: training_metrics
    Ray-->>Driver: training_metrics
```

**Module Responsibilities per Step:**

| Step | Module(s) | Operations |
|------|-----------|------------|
| Load data | nanosets | `read_table()` → `Table` → batches |
| Sync parameters | nanoray, nanoverl | RPC call to copy actor → rollout workers |
| Generate rollouts | nanovllm, kernels | `LLMEngine.generate()` + paged attention |
| Compute rewards | nanoverl | RewardManager scoring |
| Make experience | nanoverl, nanotron | Forward actor/critic/ref with 3D parallelism |
| PPO update | nanoverl, nanotron | Clipped loss + backward with ZeRO optimizer |
| Checkpoint | nanotron | `save_parallelized()` → sharded files |

**Sources:** [README.md:147-159]()

---

## Summary

nanoRLHF's six-module architecture enables large-scale RLHF training through clear separation of concerns:

- **nanosets** handles efficient data storage and loading
- **nanoray** coordinates distributed execution across workers
- **nanotron** enables models larger than single-GPU memory via 3D parallelism
- **kernels** provides GPU-optimized operations for attention and KV cache
- **nanovllm** delivers fast inference for rollout generation
- **nanoverl** orchestrates the complete SFT and RL training pipeline

Each module can be studied independently (see respective pages), yet they compose seamlessly into a complete system. The modular design allows understanding each component's role while appreciating how they integrate to solve the complex problem of RLHF at scale.

**Sources:** [README.md:1-208]()

---

# Page: Installation and Getting Started

# Installation and Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/one_step.png](assets/one_step.png)
- [configs/train_sft.yaml](configs/train_sft.yaml)
- [data/NuminaMath-CoT-Small-Hard-200k/preprocessed/valid.nano](data/NuminaMath-CoT-Small-Hard-200k/preprocessed/valid.nano)
- [nanorlhf/nanosets/io/json_io.py](nanorlhf/nanosets/io/json_io.py)
- [nanorlhf/nanosets/utils.py](nanorlhf/nanosets/utils.py)
- [nanorlhf/nanoverl/dataset/sft_dataset.py](nanorlhf/nanoverl/dataset/sft_dataset.py)
- [scripts/prepare_sft_dataset.sh](scripts/prepare_sft_dataset.sh)

</details>



This page covers environment setup, dependency installation, and initial execution steps for nanoRLHF. It provides hardware requirements, installation procedures, and instructions for running example scripts to verify each module. For complete training workflows, see sections [8.1](#8.1) and [8.2](#8.2).

---

## Hardware Requirements

nanoRLHF is designed for single-node multi-GPU training with specific hardware constraints. Multi-node distributed training is **not supported**.

| Component | Minimum Requirement | Recommended | Notes |
|-----------|-------------------|-------------|-------|
| **GPUs** | 8 x A100 80GB | 8 x H200 | Required for full 3D parallelism experiments |
| **VRAM per GPU** | 80 GB | 80+ GB | Necessary for default model and batch sizes |
| **GPU Interconnect** | NVLink | NVLink 4.0+ | Required for NCCL collective operations |
| **Node Configuration** | Single node | Single node | Multi-node not supported |
| **CUDA Version** | 12.1+ | 12.6+ | Must match PyTorch installation |

**Sources:** [README.md:14-17]()

---

## Installation Overview

```mermaid
graph TD
    Start["Start Installation"]
    Conda["Create Conda Environment<br/>(Python 3.10)"]
    PyTorch["Install PyTorch<br/>(with CUDA support)"]
    Clone["Clone nanoRLHF Repository"]
    Install["pip install -e ."]
    Verify["Run Example Scripts"]
    Done["Installation Complete"]
    
    Start --> Conda
    Conda --> PyTorch
    PyTorch --> Clone
    Clone --> Install
    Install --> Verify
    Verify --> Done
    
    style Start fill:#f9f9f9
    style Done fill:#f9f9f9
```

**Installation Flow Diagram**

**Sources:** [README.md:19-35]()

---

## Step-by-Step Installation

### 1. Create Isolated Environment

nanoRLHF uses pinned dependency versions for internal API compatibility. An isolated Conda environment is **strongly recommended**.

```bash
conda create -n nanorlhf python=3.10
conda activate nanorlhf
```

**Sources:** [README.md:20-26]()

### 2. Install PyTorch

Install PyTorch with CUDA support matching your system. The specific version must be compatible with CUDA 12.1+.

```bash
# Example for CUDA 12.6
pip install torch --index-url https://download.pytorch.org/whl/cu126
```

**Alternative installation methods:** Refer to https://pytorch.org/get-started/locally/ for your specific CUDA version.

**Sources:** [README.md:28-29]()

### 3. Clone and Install nanoRLHF

```bash
git clone https://github.com/hyunwoongko/nanoRLHF
cd nanoRLHF
pip install -e .
```

The `-e` flag installs the package in editable mode, allowing code modifications without reinstallation.

**Sources:** [README.md:31-34]()

### 4. Dependency Pinning

All dependencies except PyTorch are strictly pinned due to internal API usage. The package manager will install exact versions specified in the package configuration.

**Key dependencies installed:**
- `transformers` (tokenization, model loading)
- `triton` (GPU kernel compilation)
- Custom implementations: `nanosets`, `nanoray`, `nanotron`, `kernels`, `nanovllm`, `nanoverl`

**Sources:** [README.md:20]()

---

## Module Architecture and Examples

```mermaid
graph TB
    subgraph "Code Organization"
        Core["nanorlhf/"]
        
        subgraph "Module Implementations"
            NS["nanosets/<br/>columnar data library"]
            NR["nanoray/<br/>distributed runtime"]
            NT["nanotron/<br/>3D parallelism"]
            KN["kernels/<br/>Triton kernels"]
            NV["nanovllm/<br/>inference engine"]
            NL["nanoverl/<br/>RLHF framework"]
        end
        
        subgraph "Example Scripts"
            E_NS["examples/nanosets.py"]
            E_NR["examples/nanoray.py"]
            E_NT["examples/nanotron.py"]
            E_KN["examples/kernels.py"]
            E_NV["examples/nanovllm.py"]
            Scripts["scripts/<br/>train_sft.sh<br/>train_rl.sh"]
        end
        
        Core --> NS
        Core --> NR
        Core --> NT
        Core --> KN
        Core --> NV
        Core --> NL
        
        NS -.->|"tests"| E_NS
        NR -.->|"tests"| E_NR
        NT -.->|"tests"| E_NT
        KN -.->|"tests"| E_KN
        NV -.->|"tests"| E_NV
        NL -.->|"workflows"| Scripts
    end
```

**Module-to-Code Mapping**

| Module | Implementation Path | Example Script | Purpose |
|--------|-------------------|----------------|---------|
| **nanosets** | [nanorlhf/nanosets/]() | [examples/nanosets.py]() | Zero-copy columnar arrays, .nano IPC format |
| **nanoray** | [nanorlhf/nanoray/]() | [examples/nanoray.py]() | Session management, remote actors, RPC |
| **nanotron** | [nanorlhf/nanotron/]() | [examples/nanotron.py]() | TensorParallel, PipelineParallel, DataParallel |
| **kernels** | [nanorlhf/kernels/]() | [examples/kernels.py]() | flash_attn_decode_paged, store_kvcache |
| **nanovllm** | [nanorlhf/nanovllm/]() | [examples/nanovllm.py]() | LLMEngine, ModelRunner, Scheduler |
| **nanoverl** | [nanorlhf/nanoverl/]() | [scripts/train_sft.sh](), [scripts/train_rl.sh]() | SFTTrainer, RLTrainer, ActorCriticRefWorker |

**Sources:** [README.md:37-87]()

---

## Verifying Installation by Module

Run example scripts in dependency order to verify correct installation and understand each module's functionality.

### Module 1: nanosets (Data Layer)

Tests columnar array construction, .nano serialization, and zero-copy operations.

```bash
python3 examples/nanosets.py
```

**Key operations tested:**
- `Table.from_list()` - Convert Python dicts to columnar format
- `write_table()` / `read_table()` - .nano file I/O
- `from_json()` / `to_jsonl()` - JSON interchange

**Expected output:** Demonstrates array construction, memory-mapped file access, and zero-copy slicing.

**Sources:** [README.md:40-46]()

### Module 2: nanoray (Distributed Runtime)

Tests worker spawning, remote function execution, and RPC communication.

```bash
python3 examples/nanoray.py
```

**Key operations tested:**
- `nanoray.init()` - Session initialization with NodeConfig
- `@remote` decorator - Remote function/actor creation
- `put()` / `get()` - ObjectRef operations
- `PlacementGroup` - Resource allocation

**Expected output:** Shows remote task execution, actor communication, and placement group resource management.

**Sources:** [README.md:48-54]()

### Module 3: nanotron (Parallelism Layer)

Tests 3D parallelism wrappers and distributed model initialization.

```bash
python3 examples/nanotron.py
```

**Key operations tested:**
- `TensorParallel()` - Column/row-wise tensor partitioning
- `PipelineParallel()` - Layer-wise model splitting
- `DataParallel()` - ZeRO optimizer stages
- `save_parallelized()` / `from_parallelized()` - Checkpoint management

**Expected output:** Demonstrates model parallelization, distributed forward/backward passes, and checkpoint merging.

**Sources:** [README.md:56-62]()

### Module 4: kernels (GPU Optimization)

Tests Triton kernel compilation and execution.

```bash
python3 examples/kernels.py
```

**Key operations tested:**
- `flash_attn_varlen_func()` - Variable-length attention (prefill)
- `flash_attn_decode_paged()` - Split-K attention (decode)
- `store_kvcache()` - KV cache management
- CUDA graph capture

**Expected output:** Shows kernel performance, memory access patterns, and CUDA graph optimization.

**Sources:** [README.md:64-70]()

### Module 5: nanovllm (Inference Engine)

Tests distributed inference with paged attention.

```bash
python3 examples/nanovllm.py
```

**Key operations tested:**
- `LLMEngine()` - Orchestration initialization
- `ModelRunner` actors - Distributed inference workers
- `Scheduler` - Prefill/decode batching
- Paged KV cache allocation

**Expected output:** Demonstrates continuous batching, sequence scheduling, and memory-efficient generation.

**Sources:** [README.md:72-79]()

### Module 6: nanoverl (RLHF Framework)

Full training workflows require prepared datasets. See sections below for data preparation and training.

**Sources:** [README.md:81-87]()

---

## Data Preparation

### Supervised Fine-Tuning Dataset

nanoRLHF uses the NuminaMath-CoT-Small-Hard-200k dataset for SFT, split into 180k training samples and 1k validation samples.

```bash
bash ./scripts/prepare_sft_data.sh
```

**Script operations:**
1. Loads JSONL files: [data/NuminaMath-CoT-Small-Hard-200k/train-000X-of-0005.jsonl]()
2. Tokenizes with `Qwen/Qwen3-0.6B` tokenizer
3. Applies formatting from [data/math_prompt.json]()
4. Writes to `.nano` format: [data/NuminaMath-CoT-Small-Hard-200k/preprocessed/train.nano]()

**Configuration parameters:**
```bash
tokenizer_name_or_path="Qwen/Qwen3-0.6B"
formatting_prompt="./data/math_prompt.json"
max_length=8192
training_type="sft"
batch_size=256
```

**Sources:** [README.md:92-99](), [scripts/prepare_sft_dataset.sh:1-63]()

### Reinforcement Learning Dataset

Prepares DeepMath-103K dataset for RL training (filtered to ~84k samples).

```bash
bash ./scripts/prepare_rl_data.sh
```

**Dataset filtering:** Removes samples with answers in `['yes', 'no', 'true', 'false']` to focus on mathematical reasoning.

**Sources:** [README.md:137-145]()

---

## Quick Start: SFT Training

Run supervised fine-tuning with default 3D parallelism configuration.

```bash
bash ./scripts/train_sft.sh
```

**Default configuration:** [configs/train_sft.yaml]()
```yaml
tensor_parallel_size: 2    # TP=2
pipeline_parallel_size: 2  # PP=2
data_parallel_size: 2      # DP=2
train_batch_size: 256
train_micro_batch_size_per_gpu: 32
```

**Total GPU requirement:** TP × PP × DP = 2 × 2 × 2 = 8 GPUs

**Expected training time:** ~3-4 hours on 8 x H200 for 3 epochs over 180k samples.

**Monitoring:** If WandB is configured, training metrics are logged to the specified project.

**Sources:** [README.md:101-109](), [configs/train_sft.yaml:1-41]()

---

## Configuration Files

```mermaid
graph LR
    subgraph "Configuration Files"
        SFT_CFG["configs/train_sft.yaml"]
        RL_CFG["configs/train_rl.yaml"]
        PROMPT["data/math_prompt.json"]
    end
    
    subgraph "Configuration Sections"
        DATA["data:<br/>batch_size<br/>data_path<br/>num_workers"]
        MODEL["model:<br/>model_name_or_path<br/>TP/PP/DP sizes<br/>zero_stage"]
        OPTIM["optim:<br/>lr, scheduler<br/>warmup, decay"]
        TRAIN["training:<br/>epochs<br/>save_freq<br/>wandb"]
    end
    
    SFT_CFG --> DATA
    SFT_CFG --> MODEL
    SFT_CFG --> OPTIM
    SFT_CFG --> TRAIN
    
    RL_CFG --> DATA
    RL_CFG --> MODEL
    RL_CFG --> OPTIM
    RL_CFG --> TRAIN
```

**Configuration Structure**

**Key configuration parameters:**

| Parameter | SFT Default | Purpose |
|-----------|-------------|---------|
| `train_data` | `./data/.../train.nano` | Path to preprocessed .nano file |
| `model_name_or_path` | `Qwen/Qwen3-0.6B-base` | Hugging Face model identifier |
| `tensor_parallel_size` | 2 | Column-wise tensor partitioning |
| `pipeline_parallel_size` | 2 | Layer-wise model splitting |
| `data_parallel_size` | 2 | Data-parallel replicas |
| `zero_stage` | 1 | ZeRO optimizer stage (1, 2, or 3) |
| `gradient_checkpointing_enable` | true | Activation checkpointing |
| `lr` | 1e-5 | Peak learning rate |
| `lr_warmup_steps_ratio` | 0.1 | Warmup fraction |
| `save_freq` | 500 | Checkpoint save interval (steps) |

**Sources:** [configs/train_sft.yaml:1-41]()

---

## Data Preprocessing Pipeline

```mermaid
graph TD
    JSONL["JSONL Files<br/>(messages format)"]
    Tokenizer["Tokenizer<br/>Qwen3-0.6B"]
    Format["Formatting Prompt<br/>math_prompt.json"]
    Prepare["prepare_dataset.py"]
    Pack["Sequence Packing<br/>max_length=8192"]
    Write["write_table()<br/>.nano format"]
    Output[".nano File<br/>mmap-able"]
    
    JSONL --> Prepare
    Tokenizer --> Prepare
    Format --> Prepare
    Prepare --> Pack
    Pack --> Write
    Write --> Output
    
    subgraph "Output Fields"
        InputIDs["input_ids"]
        LossMask["loss_mask"]
    end
    
    Output --> InputIDs
    Output --> LossMask
```

**Data Preprocessing Flow**

**Preprocessing script:** [nanorlhf/nanoverl/dataset/prepare_dataset.py]()

**Key operations:**
1. **Load JSONL:** Read raw conversation data with `messages` key
2. **Apply formatting:** Use template from `math_prompt.json`
3. **Tokenize:** Convert text to token IDs using `Qwen3-0.6B` tokenizer
4. **Generate loss mask:** Mark positions for gradient computation
5. **Pack sequences:** Concatenate up to `max_length` (8192 tokens)
6. **Serialize:** Write to `.nano` format via `nanosets.write_table()`

**Output schema:**
```python
{
    "input_ids": List[int],   # Token IDs for model input
    "loss_mask": List[int],   # Binary mask (0=no loss, 1=compute loss)
}
```

**Sources:** [scripts/prepare_sft_dataset.sh:17-63]()

---

## Environment Variables

Optional environment variables for advanced configuration:

| Variable | Purpose | Default |
|----------|---------|---------|
| `CUDA_VISIBLE_DEVICES` | GPU device selection | All available GPUs |
| `NCCL_DEBUG` | NCCL logging level | `WARN` |
| `NCCL_IB_DISABLE` | Disable InfiniBand | `0` (enabled) |
| `MASTER_ADDR` | Distributed master address | `127.0.0.1` |
| `MASTER_PORT` | Distributed master port | From config (23333) |

**Example:**
```bash
export CUDA_VISIBLE_DEVICES=0,1,2,3,4,5,6,7
export NCCL_DEBUG=INFO  # For debugging communication issues
bash ./scripts/train_sft.sh
```

**Sources:** [configs/train_sft.yaml:17-18]()

---

## Troubleshooting Common Installation Issues

### Issue: PyTorch CUDA version mismatch

**Symptom:** `RuntimeError: CUDA error: no kernel image is available for execution`

**Solution:** Ensure PyTorch CUDA version matches system CUDA version:
```bash
python -c "import torch; print(torch.version.cuda)"
nvidia-smi  # Check driver CUDA version
```

### Issue: Out of memory during example execution

**Symptom:** `torch.cuda.OutOfMemoryError`

**Solution:** Reduce batch sizes in configuration files or example scripts. Default configurations assume 80GB VRAM per GPU.

### Issue: NCCL initialization timeout

**Symptom:** `[E ProcessGroupNCCL.cpp:828] Timeout`

**Solution:** 
1. Verify GPU interconnect with `nvidia-smi topo -m`
2. Check NCCL environment variables
3. Ensure no other processes are using GPUs

### Issue: Import errors after installation

**Symptom:** `ModuleNotFoundError: No module named 'nanorlhf'`

**Solution:** Ensure Conda environment is activated and package is installed with `-e`:
```bash
conda activate nanorlhf
pip install -e .
```

**Sources:** [README.md:19-35]()

---

## Next Steps

After successful installation and verification:

1. **Learn module internals:** Study sections [2](#2) through [7](#7) for detailed module documentation
2. **Run complete SFT workflow:** Follow [section 8.1](#8.1) for end-to-end supervised fine-tuning
3. **Run complete RL workflow:** Follow [section 8.2](#8.2) for PPO-based reinforcement learning
4. **Modify configurations:** Edit [configs/train_sft.yaml]() or [configs/train_rl.yaml]() for custom hyperparameters

**Sources:** [README.md:37-189]()

---

# Page: nanosets: Zero-Copy Data Handling

# nanosets: Zero-Copy Data Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/one_step.png](assets/one_step.png)
- [nanorlhf/nanosets/api.py](nanorlhf/nanosets/api.py)
- [nanorlhf/nanosets/io/json_io.py](nanorlhf/nanosets/io/json_io.py)
- [nanorlhf/nanosets/utils.py](nanorlhf/nanosets/utils.py)

</details>



## Purpose and Scope

The `nanosets` module is the data infrastructure layer of nanoRLHF, providing an Arrow-inspired columnar dataset library focused on zero-copy operations and efficient data representation. This module enables fast, memory-efficient loading and manipulation of training data for supervised fine-tuning and reinforcement learning workflows.

**Scope of this page:** This page introduces the high-level architecture, core concepts, and primary components of nanosets. For detailed information on specific subsystems, see:
- Array type system and validity tracking: [Columnar Array System](#2.1)
- Binary serialization and memory-mapping: [IPC Serialization Format](#2.2)
- High-level Dataset API and file I/O: [Dataset API and I/O](#2.3)

**Sources:** [README.md:40-46](), [nanorlhf/nanosets/api.py:1-580]()

## Core Concepts

### Zero-Copy Data Access

Zero-copy refers to accessing data without duplicating underlying memory buffers. Traditional row-oriented Python structures (lists of dictionaries) require constructing new objects for each access. In contrast, nanosets stores data in contiguous memory buffers that can be shared across operations through slicing and pointer manipulation.

**Key benefits:**
- **Memory efficiency**: Multiple views of the same data share underlying buffers
- **Speed**: Eliminates allocation and copying overhead during slicing and batching
- **Memory-mapping**: `.nano` files can be loaded via `mmap`, loading data on-demand without reading entire files into RAM

### Columnar Storage

Instead of storing data as rows (list of dicts), nanosets stores data as columns (arrays). Each column is a typed array containing values for all rows. This organization enables:

- **Cache-friendly access patterns**: Operations on a single column (e.g., filtering by value) access contiguous memory
- **Type-specific optimizations**: Each column has a known type with specialized storage (e.g., null bitmaps for validity tracking)
- **Efficient batching**: RecordBatches represent contiguous slices of columns without reconstructing row objects

### The .nano IPC Format

The `.nano` format is a binary serialization format that stores columnar data with a JSON metadata header and raw buffer sections. Files can be memory-mapped for zero-copy loading. This format is similar in spirit to Apache Arrow's IPC format (`.arrow` files).

**Sources:** [README.md:93-99](), [nanorlhf/nanosets/io/ipc.py:5-6]()

## Architecture Overview

The following diagram shows how the main components of nanosets relate to each other:

```mermaid
graph TB
    subgraph "User-Facing API"
        Dataset["<b>Dataset</b><br/>api.py<br/>High-level operations:<br/>map, filter, shuffle"]
        load_dataset["<b>load_dataset()</b><br/>api.py:487-576<br/>Entry point for loading data"]
    end
    
    subgraph "Columnar Storage Layer"
        Table["<b>Table</b><br/>table/table.py<br/>Collection of RecordBatches<br/>Schema + batches[]"]
        RecordBatch["<b>RecordBatch</b><br/>table/record_batch.py<br/>Single batch of rows<br/>Schema + columns[]"]
    end
    
    subgraph "Array Type System"
        Arrays["<b>Array Types</b><br/>array/ directory<br/>PrimitiveArray, StringArray<br/>ListArray, StructArray, TensorArray"]
        Bitmap["<b>Bitmap</b><br/>array/bitmap.py<br/>Validity tracking"]
        Buffer["<b>Buffer</b><br/>core/buffer.py<br/>Zero-copy memory"]
    end
    
    subgraph "Serialization Layer"
        IPC["<b>IPC Format</b><br/>io/ipc.py<br/>read_table()<br/>write_table()"]
        JSON["<b>JSON I/O</b><br/>io/json_io.py<br/>from_json(), to_json()<br/>from_jsonl(), to_jsonl()"]
    end
    
    Dataset --> Table
    load_dataset --> JSON
    load_dataset --> IPC
    JSON --> Table
    IPC --> Table
    Table --> RecordBatch
    RecordBatch --> Arrays
    Arrays --> Bitmap
    Arrays --> Buffer
```

**Sources:** [nanorlhf/nanosets/api.py:12-46](), [nanorlhf/nanosets/io/json_io.py:1-219]()

## Data Representation: Row-Oriented to Columnar

The following diagram illustrates how nanosets converts row-oriented data (Python dicts) into columnar storage:

```mermaid
graph LR
    subgraph "Row-Oriented Input"
        Rows["[<br/>&nbsp;&nbsp;{id: 1, name: 'Alice', score: 95},<br/>&nbsp;&nbsp;{id: 2, name: 'Bob', score: 87},<br/>&nbsp;&nbsp;{id: 3, name: 'Carol', score: 92}<br/>]"]
    end
    
    subgraph "Conversion Process"
        FromList["<b>RecordBatch.from_list()</b><br/>or Table.from_list()<br/>record_batch.py:40-71<br/>table.py:41-73"]
    end
    
    subgraph "Columnar Storage"
        Schema["<b>Schema</b><br/>[<br/>&nbsp;&nbsp;(id, Int64),<br/>&nbsp;&nbsp;(name, String),<br/>&nbsp;&nbsp;(score, Int64)<br/>]"]
        Col1["<b>PrimitiveArray[Int64]</b><br/>Buffer: [1, 2, 3]<br/>Bitmap: [1, 1, 1]"]
        Col2["<b>StringArray</b><br/>Buffer: 'AliceBobCarol'<br/>Offsets: [0, 5, 8, 13]<br/>Bitmap: [1, 1, 1]"]
        Col3["<b>PrimitiveArray[Int64]</b><br/>Buffer: [95, 87, 92]<br/>Bitmap: [1, 1, 1]"]
        
        Schema --> Col1
        Schema --> Col2
        Schema --> Col3
    end
    
    Rows --> FromList
    FromList --> Schema
```

**Sources:** [nanorlhf/nanosets/table/record_batch.py:40-71](), [nanorlhf/nanosets/table/table.py:41-73]()

## Key Components

### Dataset Class

The `Dataset` class ([api.py:12-485]()) is the primary user-facing interface. It wraps a `Table` and provides convenience methods common in dataset workflows.

**Core operations:**
- **Indexing**: `dataset[i]` returns row as dict, `dataset[slice]` returns list of dicts ([api.py:48-90]())
- **Selection**: `select(indices)` creates subset by row indices ([api.py:281-303]())
- **Transformation**: `map(fn)` applies function to rows ([api.py:334-421]())
- **Filtering**: `filter(predicate)` removes rows ([api.py:423-484]())
- **Shuffling**: `shuffle(seed)` permutes rows ([api.py:305-332]())
- **Column operations**: `select_columns()`, `remove_columns()` ([api.py:228-279]())

**Example usage:**
```python
# Load dataset
ds = load_dataset("train.jsonl", batch_size=1024)

# Filter and transform
ds = ds.filter(lambda r: r["score"] > 80)
ds = ds.map(lambda r: {"text": r["prompt"] + r["response"]})

# Save in zero-copy format
ds.save_to_disk("processed.nano")
```

**Sources:** [nanorlhf/nanosets/api.py:12-485]()

### Table Class

The `Table` class represents a collection of `RecordBatch` objects sharing the same schema. It provides the core columnar container functionality.

**Key methods:**
- `from_list(rows, batch_size=...)`: Convert row-oriented data to columnar form ([table/table.py:41-73]())
- `from_batches(batches)`: Construct from RecordBatch list ([table/table.py:75-106]())
- `concat(tables)`: Concatenate multiple tables ([table/table.py:108-137]())
- `take(indices)`: Select rows by index ([table/table.py:184-232]())
- `select(column_names)`: Select columns by name ([table/table.py:139-159]())
- `to_list()`: Materialize to row dicts ([table/table.py:161-182]())

**Properties:**
- `schema`: Column names and types
- `batches`: List of `RecordBatch` objects
- `length`: Total row count

**Sources:** [nanorlhf/nanosets/table/table.py]()

### RecordBatch Class

A `RecordBatch` ([table/record_batch.py]()) represents a single contiguous batch of rows in columnar form. It consists of a schema and a list of column arrays.

**Key methods:**
- `from_list(rows)`: Build batch from row dicts ([table/record_batch.py:40-71]())
- `to_list()`: Convert to row dicts ([table/record_batch.py:73-91]())
- `slice(offset, length)`: Zero-copy slice ([table/record_batch.py:93-116]())
- `take(indices)`: Select specific rows ([table/record_batch.py:118-141]())

**Zero-copy operations:**
- `slice()` creates a new RecordBatch that shares underlying buffers with the original
- Slicing delegates to each column array's slice method, which uses buffer slicing

**Sources:** [nanorlhf/nanosets/table/record_batch.py]()

### Array Type System

nanosets implements a hierarchy of typed array classes, each optimized for specific data types. The array system provides the foundation for columnar storage with validity tracking.

**Core array types:**

| Array Type | Purpose | Key Features |
|------------|---------|--------------|
| `PrimitiveArray` | Fixed-size numeric types | int8/16/32/64, float32/64, bool |
| `StringArray` | Variable-length UTF-8 strings | Offset buffer for string boundaries |
| `ListArray` | Variable-length lists | Nested array with offset buffer |
| `StructArray` | Record types (dicts) | Named fields, each a child array |
| `TensorArray` | Multi-dimensional arrays | Shape metadata + flattened data buffer |

All arrays include a `Bitmap` for tracking null/valid values at each position.

**For detailed array implementation:** See [Columnar Array System](#2.1)

**Sources:** [nanorlhf/nanosets/api.py:1-10]() (imports), README documentation

### Buffer and Zero-Copy Mechanics

The `Buffer` class ([core/buffer.py]()) wraps contiguous memory (bytes, bytearray, memoryview) and supports zero-copy slicing.

**Key operations:**
- `slice(offset, length)`: Create view of buffer subset without copying
- Memory-mapped files via `mmap.mmap` for on-demand loading
- Int32 packing/unpacking for offset arrays ([utils.py:40-85]())

**Zero-copy guarantee:**
- Slicing a buffer creates a new `Buffer` that shares the same underlying memory
- Array slicing delegates to buffer slicing, preserving zero-copy semantics
- RecordBatch and Table slicing compose zero-copy operations across all columns

**Sources:** [nanorlhf/nanosets/core/buffer.py](), [nanorlhf/nanosets/utils.py:40-85]()

## I/O and Serialization

### The .nano IPC Format

The `.nano` format is a custom binary serialization format that enables zero-copy loading via memory-mapping. The format consists of:

1. **JSON Header**: Schema metadata, buffer offsets, and array structure
2. **Raw Buffers**: Contiguous binary data for all arrays

**Key functions:**
- `write_table(fp, table)`: Serialize Table to binary format ([io/ipc.py:5]())
- `read_table(path)`: Load Table from file, optionally using mmap ([io/ipc.py:5]())

**Usage:**
```python
# Save
with open("data.nano", "wb") as f:
    write_table(f, table)

# Load (supports mmap for zero-copy)
table = read_table("data.nano")
```

**For detailed IPC format specification:** See [IPC Serialization Format](#2.2)

**Sources:** [nanorlhf/nanosets/io/ipc.py:5-6](), [nanorlhf/nanosets/api.py:154-177]()

### JSON and JSONL I/O

nanosets supports row-oriented JSON formats for interoperability:

**Functions:**
- `from_json(path, batch_size)`: Load JSON array into Table ([io/json_io.py:149-181]())
- `from_jsonl(path, batch_size)`: Load JSON Lines into Table ([io/json_io.py:184-219]())
- `to_json(fp, obj, indent)`: Write Table as JSON array ([io/json_io.py:81-114]())
- `to_jsonl(fp, obj)`: Write Table as JSON Lines ([io/json_io.py:117-146]())

**Format notes:**
- JSON uses single array at root: `[{...}, {...}]`
- JSONL uses one JSON object per line (streaming-friendly)
- Both formats materialize rows during conversion (not zero-copy)

**Sources:** [nanorlhf/nanosets/io/json_io.py:1-219]()

### load_dataset Function

The `load_dataset()` function ([api.py:487-576]()) provides a unified entry point for loading data from multiple formats:

```python
def load_dataset(
    data_files: Union[str, List[str]],
    batch_size: Optional[int] = DEFAULT_BATCH_SIZE,
) -> Dataset
```

**Supported formats (auto-detected by extension):**
- `.json` → `from_json()`
- `.jsonl` / `.ndjson` → `from_jsonl()`
- `.nano` → `read_table()`

**Multi-file support:**
- Accepts single path or list of paths
- Concatenates multiple files via `Table.concat()`

**Usage:**
```python
# Single file
ds = load_dataset("train.jsonl")

# Multiple files (concatenated)
ds = load_dataset(["part1.nano", "part2.nano", "part3.nano"])
```

**Sources:** [nanorlhf/nanosets/api.py:487-579]()

## Usage Patterns

### Data Preparation Pipeline

The typical workflow for preparing training data:

```mermaid
graph LR
    Raw["Raw Data<br/>(JSONL)"]
    Load["<b>load_dataset()</b><br/>from_jsonl()"]
    Transform["<b>Dataset Operations</b><br/>map(), filter()<br/>shuffle()"]
    Save["<b>save_to_disk()</b><br/>write_table()"]
    Final[".nano File<br/>(zero-copy)"]
    
    Raw --> Load
    Load --> Transform
    Transform --> Save
    Save --> Final
```

**Example from nanoRLHF:**
```python
# Load raw JSONL
ds = load_dataset("NuminaMath-CoT.jsonl")

# Transform: tokenize and pack sequences
ds = ds.map(lambda row: tokenize_and_pack(row), batched=True)

# Shuffle for training
ds = ds.shuffle(seed=42)

# Save as .nano for fast loading during training
ds.save_to_disk("train.nano")
```

**Sources:** [README.md:93-99](), [nanorlhf/nanosets/api.py:334-421]()

### Training Data Loading

During training, datasets are loaded from `.nano` format for efficient access:

```python
# Load from disk (uses mmap for zero-copy)
train_ds = load_dataset("train.nano")
val_ds = load_dataset("val.nano")

# Select columns needed for training
train_ds = train_ds.select_columns(["input_ids", "loss_mask", "position_ids"])

# Access via DataLoader (converts to tensors)
for batch in DataLoader(train_ds, batch_size=256):
    # batch contains RecordBatch with zero-copy arrays
    input_ids = torch.from_numpy(batch["input_ids"])
```

**Key benefits:**
- `.nano` files support memory-mapping for large datasets
- Columnar layout enables efficient column selection
- Zero-copy slicing in `RecordBatch.slice()` for batch iteration

**Sources:** [nanorlhf/nanosets/api.py:487-576](), README training workflow

### Batch Size Configuration

The `batch_size` parameter controls how rows are grouped into RecordBatches:

**Default value:** `DEFAULT_BATCH_SIZE = 1000` ([utils.py:8]())

**Where it applies:**
- `Dataset.from_list(batch_size=...)`: Controls RecordBatch granularity
- `load_dataset(batch_size=...)`: Used by JSON/JSONL loaders
- `Table.from_list(batch_size=...)`: Splits rows into multiple batches

**Trade-offs:**
- **Larger batches**: Fewer RecordBatches, less overhead, more memory per batch
- **Smaller batches**: More fine-grained access, potentially more iteration overhead

**Sources:** [nanorlhf/nanosets/utils.py:8](), [nanorlhf/nanosets/api.py:120-152]()

## Integration with nanoRLHF

nanosets serves as the data foundation for the entire RLHF training pipeline:

**SFT Training:**
- Dataset preparation: `prepare_sft_data.sh` converts JSONL to `.nano` ([README.md:93-99]())
- `SFTDataset` wraps nanosets Dataset for PyTorch DataLoader
- Zero-copy loading reduces data loading bottleneck

**RL Training:**
- Dataset preparation: `prepare_rl_data.sh` converts prompts to `.nano` ([README.md:138-145]())
- `RLDataset` provides batches to rollout generation
- Efficient column selection (only prompts needed for rollout)

**For complete training workflows:** See [Complete Training Workflows](#8)

**Sources:** [README.md:93-145](), architecture diagrams

---

# Page: Columnar Array System

# Columnar Array System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nanorlhf/nanosets/core/bitmap.py](nanorlhf/nanosets/core/bitmap.py)
- [nanorlhf/nanosets/dtype/dtype_inference.py](nanorlhf/nanosets/dtype/dtype_inference.py)
- [nanorlhf/nanosets/dtype/list_array.py](nanorlhf/nanosets/dtype/list_array.py)
- [nanorlhf/nanosets/dtype/string_array.py](nanorlhf/nanosets/dtype/string_array.py)
- [nanorlhf/nanosets/dtype/struct_array.py](nanorlhf/nanosets/dtype/struct_array.py)
- [nanorlhf/nanosets/dtype/tensor_array.py](nanorlhf/nanosets/dtype/tensor_array.py)

</details>



## Purpose and Scope

This document describes the columnar array type system in nanosets, which provides Arrow-style data structures for efficient in-memory representation of typed data columns. The system includes five concrete array types (`PrimitiveArray`, `StringArray`, `ListArray`, `StructArray`, `TensorArray`) that share a common validity tracking mechanism via `Bitmap` and support zero-copy view operations through optional indices buffers.

For information about serialization of these arrays to the `.nano` IPC format, see [IPC Serialization Format](#2.2). For the high-level Dataset API that uses these arrays, see [Dataset API and I/O](#2.3).

---

## Core Design Principles

The columnar array system follows three fundamental design principles derived from Apache Arrow:

**1. Separation of Values and Validity**

Data values are stored in contiguous buffers (primitive types, bytes, offsets) while null/missing information is tracked separately in a `Bitmap` that uses 1 bit per element. This separation enables:
- Contiguous memory layout for SIMD vectorization
- Efficient cache utilization
- Type-homogeneous value buffers without mixed `None` objects

**2. Zero-Copy View Semantics**

Arrays support non-contiguous selections through an optional `indices` buffer (int32 entries) that maps logical indices to physical indices in the base storage. Views share underlying buffers without copying data:
- Contiguous arrays: `indices = None`, logical index = physical index
- View arrays: `indices != None`, logical index → `indices[logical]` → physical index

**3. Immutable Array Model**

Arrays do not implement `__setitem__`. Modifications produce new arrays (via builders) or new views (via `take`). This simplifies concurrency, enables safe buffer sharing, and matches Arrow's usage model.

Sources: [nanorlhf/nanosets/core/bitmap.py:7-101](), [nanorlhf/nanosets/dtype/string_array.py:10-82](), [nanorlhf/nanosets/dtype/list_array.py:11-73]()

---

## Architecture Overview

```mermaid
graph TB
    subgraph "Base Classes"
        Array["<b>Array</b><br/>dtype: DataType<br/>length: int<br/>values: Optional[Buffer]<br/>validity: Optional[Bitmap]<br/>indices: Optional[Buffer]"]
        ArrayBuilder["<b>ArrayBuilder</b><br/>append(value)<br/>finish() → Array"]
    end
    
    subgraph "Concrete Array Types"
        PrimitiveArray["<b>PrimitiveArray</b><br/>dtype: INT64|FLOAT64|BOOL<br/>values: Buffer (contiguous)"]
        StringArray["<b>StringArray</b><br/>values: Buffer (UTF-8 bytes)<br/>offsets: Buffer (int32)"]
        ListArray["<b>ListArray</b><br/>child: Array<br/>offsets: Buffer (int32)"]
        StructArray["<b>StructArray</b><br/>field_names: List[str]<br/>children: List[Array]"]
        TensorArray["<b>TensorArray</b><br/>tensors: List[Optional[Tensor]]"]
    end
    
    subgraph "Validity Tracking"
        Bitmap["<b>Bitmap</b><br/>buffer: Buffer<br/>num_bits: int<br/>bit_offset: int<br/>__getitem__(i) → bool<br/>__setitem__(i, bool)"]
    end
    
    subgraph "Zero-Copy Infrastructure"
        Buffer["<b>Buffer</b><br/>data: bytearray/memoryview<br/>slice(offset, length)"]
        IndicesBuffer["<b>indices: Buffer</b><br/>int32 entries<br/>logical → physical mapping"]
    end
    
    Array --> PrimitiveArray
    Array --> StringArray
    Array --> ListArray
    Array --> StructArray
    Array --> TensorArray
    
    PrimitiveArray -.->|"uses"| Buffer
    StringArray -.->|"uses"| Buffer
    ListArray -.->|"uses"| Buffer
    
    PrimitiveArray -.->|"null tracking"| Bitmap
    StringArray -.->|"null tracking"| Bitmap
    ListArray -.->|"null tracking"| Bitmap
    StructArray -.->|"null tracking"| Bitmap
    TensorArray -.->|"null tracking"| Bitmap
    
    PrimitiveArray -.->|"view semantics"| IndicesBuffer
    StringArray -.->|"view semantics"| IndicesBuffer
    ListArray -.->|"view semantics"| IndicesBuffer
    TensorArray -.->|"view semantics"| IndicesBuffer
    
    Bitmap --> Buffer
```

**Figure 1: Columnar Array Class Hierarchy**

The system consists of:
- **Base `Array` class**: Stores common metadata (`dtype`, `length`, `validity`, `indices`)
- **Five concrete array types**: Each implements specialized storage for different data patterns
- **`Bitmap`**: Tracks element validity using 1 bit per element
- **`Buffer`**: Wraps contiguous byte storage with zero-copy slicing
- **`indices` buffer**: Enables non-contiguous views without data copying

Sources: [nanorlhf/nanosets/dtype/array.py]() (referenced), [nanorlhf/nanosets/core/bitmap.py:7-101](), [nanorlhf/nanosets/core/buffer.py]() (referenced)

---

## Bitmap Validity Tracking

The `Bitmap` class provides bit-level null tracking for array elements. Each bit represents one element: `1` = valid, `0` = null.

### Storage Layout

```mermaid
graph LR
    subgraph "Logical Elements [1, None, 1, None, 1, 1, None, 1]"
        E0["idx 0<br/>valid"]
        E1["idx 1<br/>null"]
        E2["idx 2<br/>valid"]
        E3["idx 3<br/>null"]
        E4["idx 4<br/>valid"]
        E5["idx 5<br/>valid"]
        E6["idx 6<br/>null"]
        E7["idx 7<br/>valid"]
    end
    
    subgraph "Bitmap Storage"
        Byte0["Byte 0<br/>0b10110101<br/>(bits 0-7)"]
    end
    
    E0 -.->|"bit 0 = 1"| Byte0
    E1 -.->|"bit 1 = 0"| Byte0
    E2 -.->|"bit 2 = 1"| Byte0
    E3 -.->|"bit 3 = 0"| Byte0
    E4 -.->|"bit 4 = 1"| Byte0
    E5 -.->|"bit 5 = 1"| Byte0
    E6 -.->|"bit 6 = 0"| Byte0
    E7 -.->|"bit 7 = 1"| Byte0
```

**Figure 2: Bitmap Bit-Level Encoding**

### Key Operations

| Operation | Implementation | Time Complexity |
|-----------|---------------|-----------------|
| `__getitem__(i)` | `(buffer[i//8] & (1 << (i%8))) != 0` | O(1) |
| `__setitem__(i, val)` | `buffer[i//8] |= (1 << (i%8))` (set) or `buffer[i//8] &= ~(1 << (i%8))` (clear) | O(1) |
| `slice(offset, length)` | Shares buffer with bit_offset, zero-copy | O(1) |
| `from_list(bits)` | Packs 0/1 list into bytes, returns `None` if all 1s | O(n) |

### Bit Offset for Zero-Copy Slicing

The `bit_offset` field enables slicing bitmaps at arbitrary bit boundaries without byte-aligning:

```python
# Example: Original bitmap with bit_offset=3
# Byte 0: [x x x 1 0 1 0 1]  (x = unused bits before bit_offset)
# Byte 1: [1 1 0 0 1 0 0 0]

bitmap = Bitmap(num_bits=13, buffer=..., bit_offset=3)
# First valid bit is at absolute position 3 (4th bit of Byte 0)

sliced = bitmap.slice(offset=5, length=4)
# Results in Bitmap(num_bits=4, bit_offset=0, buffer=sliced_buffer)
```

Sources: [nanorlhf/nanosets/core/bitmap.py:7-352]()

---

## PrimitiveArray

`PrimitiveArray` stores fixed-width numeric/boolean types in a contiguous `Buffer`. Supported dtypes: `INT64`, `FLOAT64`, `BOOL`.

### Storage Structure

| Component | Type | Description |
|-----------|------|-------------|
| `values` | `Buffer` | Contiguous bytes: 8 bytes per INT64/FLOAT64, 1 byte per BOOL |
| `validity` | `Optional[Bitmap]` | Null tracking (1 bit per element) |
| `indices` | `Optional[Buffer]` | Optional int32 view mapping |
| `dtype` | `DataType` | One of `INT64`, `FLOAT64`, `BOOL` |

### Memory Layout Example

```
PrimitiveArray([10, None, 30, 40], dtype=INT64)

values (8 bytes each):
[10, 0, 30, 40]  # 0 is placeholder for None, not read

validity (1 bit each):
[1, 0, 1, 1]  # packed as 0b00001101 in 1 byte

Total memory:
- values: 32 bytes (4 elements × 8 bytes)
- validity: 1 byte (4 bits rounded up to 1 byte)
```

Sources: [nanorlhf/nanosets/dtype/primitive_array.py]() (referenced in inference), [nanorlhf/nanosets/dtype/dtype_inference.py:9-62]()

---

## StringArray

`StringArray` stores variable-length UTF-8 strings using a values buffer (concatenated bytes) and an offsets buffer (int32 boundaries).

### Storage Structure

```mermaid
graph TB
    subgraph "StringArray: ['Hello.', 'I am Kevin.', 'How are you?']"
        L0["Logical[0]<br/>'Hello.'"]
        L1["Logical[1]<br/>'I am Kevin.'"]
        L2["Logical[2]<br/>'How are you?'"]
    end
    
    subgraph "offsets: Buffer (int32)"
        O0["offsets[0] = 0"]
        O1["offsets[1] = 6"]
        O2["offsets[2] = 18"]
        O3["offsets[3] = 30"]
    end
    
    subgraph "values: Buffer (UTF-8 bytes)"
        V["Hello.I am Kevin.How are you?<br/>(30 bytes total)"]
    end
    
    L0 --> O0
    L0 --> O1
    O0 -.->|"[0:6)"| V
    
    L1 --> O1
    L1 --> O2
    O1 -.->|"[6:18)"| V
    
    L2 --> O2
    L2 --> O3
    O2 -.->|"[18:30)"| V
```

**Figure 3: StringArray Storage Layout**

### Key Characteristics

- **Offsets invariant**: Length must be `physical_length + 1` so `offsets[i+1]` is always valid
- **String boundaries**: String `i` occupies `values[offsets[i]:offsets[i+1]]`
- **Null handling**: Null strings have `validity[i] = 0` and `offsets[i] == offsets[i+1]` (zero-length span)
- **Empty vs Null**: Empty string `""` has valid span `[off, off)`, null string returns `None`

### Take Operation Optimization

| Selection Pattern | Array State | Result |
|-------------------|-------------|---------|
| Contiguous slice | Contiguous base | Slice `values` buffer, rebuild offsets rebased to new start |
| Contiguous slice | View (indices exists) | Slice `indices` buffer, share `offsets`/`values` |
| Non-contiguous | Any | Create new `indices` buffer, share `offsets`/`values` |

Sources: [nanorlhf/nanosets/dtype/string_array.py:10-566]()

---

## ListArray

`ListArray` stores variable-length lists using a child array (all elements concatenated) and an offsets buffer (int32 boundaries into the child).

### Storage Structure

```mermaid
graph TB
    subgraph "ListArray: [[1, 2], [], None, [3, 4, 5]]"
        List0["List[0]<br/>[1, 2]"]
        List1["List[1]<br/>[]"]
        List2["List[2]<br/>None"]
        List3["List[3]<br/>[3, 4, 5]"]
    end
    
    subgraph "offsets: Buffer (int32)"
        Off0["offsets[0] = 0"]
        Off1["offsets[1] = 2"]
        Off2["offsets[2] = 2"]
        Off3["offsets[3] = 2"]
        Off4["offsets[4] = 5"]
    end
    
    subgraph "child: PrimitiveArray"
        Child["[1, 2, 3, 4, 5]<br/>(length 5)"]
    end
    
    subgraph "validity: Bitmap"
        Val["[1, 1, 0, 1]"]
    end
    
    List0 --> Off0
    List0 --> Off1
    Off0 -.->|"child[0:2]"| Child
    
    List1 --> Off1
    List1 --> Off2
    Off1 -.->|"child[2:2] = []"| Child
    
    List2 --> Off2
    List2 --> Off3
    List2 -.->|"validity[2] = 0"| Val
    
    List3 --> Off3
    List3 --> Off4
    Off3 -.->|"child[2:5]"| Child
```

**Figure 4: ListArray Nested Structure**

### Key Characteristics

- **Recursive structure**: Child can be any `Array` type (primitive, string, nested list, struct, tensor)
- **Offsets invariant**: Length must be `base_length + 1`
- **Element boundaries**: List `i` spans `child[offsets[i]:offsets[i+1]]`
- **Null lists**: `validity[i] = 0`, offsets repeat (no child elements)
- **Empty lists**: `validity[i] = 1`, `offsets[i] == offsets[i+1]` (zero child elements)

### Type Inference for Nested Lists

The `infer_child_builder()` function recursively determines child array type:

```python
# Example: [[1, 2], [3]] → ListArray(child=PrimitiveArray(dtype=INT64))
# Example: [["a"], ["b", "c"]] → ListArray(child=StringArray())
# Example: [[[1]]] → ListArray(child=ListArray(child=PrimitiveArray(...)))
```

Sources: [nanorlhf/nanosets/dtype/list_array.py:11-601](), [nanorlhf/nanosets/dtype/dtype_inference.py:65-200]()

---

## StructArray

`StructArray` stores structured records with named fields in a columnar layout: one child `Array` per field, with all children aligned by row index.

### Storage Structure

```mermaid
graph TB
    subgraph "StructArray: [{'name': 'Alice', 'age': 30}, None, {'name': 'Bob', 'age': 25}]"
        Row0["Row[0]<br/>{'name': 'Alice', 'age': 30}"]
        Row1["Row[1]<br/>None"]
        Row2["Row[2]<br/>{'name': 'Bob', 'age': 25}"]
    end
    
    subgraph "field_names: List[str]"
        FN["['name', 'age']"]
    end
    
    subgraph "children: List[Array]"
        NameCol["children[0]<br/>StringArray<br/>['Alice', None, 'Bob']"]
        AgeCol["children[1]<br/>PrimitiveArray(INT64)<br/>[30, None, 25]"]
    end
    
    subgraph "validity: Bitmap"
        RowVal["[1, 0, 1]"]
    end
    
    Row0 -.->|"row 0 valid"| RowVal
    Row0 -.->|"name: children[0][0]"| NameCol
    Row0 -.->|"age: children[1][0]"| AgeCol
    
    Row1 -.->|"row 1 null"| RowVal
    
    Row2 -.->|"row 2 valid"| RowVal
    Row2 -.->|"name: children[0][2]"| NameCol
    Row2 -.->|"age: children[1][2]"| AgeCol
    
    FN -.-> NameCol
    FN -.-> AgeCol
```

**Figure 5: StructArray Columnar Layout**

### Key Characteristics

- **Columnar storage**: Each field is a separate `Array` column, not row-wise dicts
- **Row alignment**: All `children` must have identical length
- **Row-level nullness**: `validity` marks entire rows as null, not individual fields
- **Field schema**: `field_names` defines ordered schema, `name_to_index` dict enables O(1) lookup
- **Nested structures**: Child arrays can be `ListArray`, nested `StructArray`, etc.

### Take Semantics

When selecting rows via `take(indices)`:
1. Apply same `indices` to every child array (preserves row alignment)
2. Slice or reconstruct validity for selected rows
3. Return new `StructArray` with transformed children

Sources: [nanorlhf/nanosets/dtype/struct_array.py:10-413](), [nanorlhf/nanosets/dtype/dtype_inference.py:203-293]()

---

## TensorArray

`TensorArray` stores per-row `torch.Tensor` payloads with dtype/device/shape consistency enforcement.

### Storage Structure

```mermaid
graph TB
    subgraph "TensorArray: [tensor([1, 2]), None, tensor([3, 4])]"
        T0["Row[0]<br/>tensor([1, 2])<br/>shape=(2,)<br/>dtype=int64"]
        T1["Row[1]<br/>None"]
        T2["Row[2]<br/>tensor([3, 4])<br/>shape=(2,)<br/>dtype=int64"]
    end
    
    subgraph "tensors: List[Optional[Tensor]]"
        List["[tensor([1,2]), None, tensor([3,4])]"]
    end
    
    subgraph "validity: Bitmap"
        Val["[1, 0, 1]"]
    end
    
    subgraph "prototype: Optional[Tensor]"
        Proto["First non-null tensor<br/>defines schema:<br/>dtype, device, shape"]
    end
    
    T0 --> List
    T1 --> List
    T2 --> List
    
    T0 -.->|"validity[0] = 1"| Val
    T1 -.->|"validity[1] = 0"| Val
    T2 -.->|"validity[2] = 1"| Val
    
    T0 --> Proto
    T2 -.->|"must match"| Proto
```

**Figure 6: TensorArray Structure**

### Key Characteristics

- **Prototype enforcement**: First non-null tensor defines (dtype, device, shape) schema
- **Consistency validation**: All subsequent tensors must match prototype or append fails
- **Base storage**: Tensors stored in Python list (not contiguous buffer)
- **View semantics**: `indices` buffer enables reordering/selection without copying tensor objects

### Builder Validation

```python
builder = TensorArrayBuilder()
builder.append(torch.tensor([1, 2], dtype=torch.int64))  # Sets prototype
builder.append(None)  # OK
builder.append(torch.tensor([3, 4], dtype=torch.int64))  # OK (matches)
builder.append(torch.tensor([5], dtype=torch.int64))  # FAIL: shape mismatch
```

Sources: [nanorlhf/nanosets/dtype/tensor_array.py:12-409]()

---

## Builder Pattern

All array types provide `ArrayBuilder` subclasses that construct arrays incrementally:

```mermaid
graph LR
    subgraph "Builder Lifecycle"
        Init["<b>__init__()</b><br/>Initialize buffers"]
        Append["<b>append(value)</b><br/>Accumulate data<br/>Track validity"]
        Finish["<b>finish()</b><br/>Pack buffers<br/>Create Array"]
    end
    
    Init --> Append
    Append --> Append
    Append --> Finish
    
    subgraph "Concrete Builders"
        PrimBuilder["<b>PrimitiveArrayBuilder</b><br/>dtype: DataType<br/>values: List<br/>validity: List[int]"]
        StrBuilder["<b>StringArrayBuilder</b><br/>offsets: List[int]<br/>data_bytes: bytearray<br/>validity: List[int]"]
        ListBuilder["<b>ListArrayBuilder</b><br/>child_builder: ArrayBuilder<br/>offsets: List[int]<br/>validity: List[int]"]
        StructBuilder["<b>StructArrayBuilder</b><br/>field_names: List[str]<br/>child_builders: List<br/>validity: List[int]"]
        TensorBuilder["<b>TensorArrayBuilder</b><br/>tensors: List<br/>validity: List[int]<br/>prototype: Optional[Tensor]"]
    end
    
    Finish --> PrimBuilder
    Finish --> StrBuilder
    Finish --> ListBuilder
    Finish --> StructBuilder
    Finish --> TensorBuilder
```

**Figure 7: ArrayBuilder Pattern**

### Common Builder Methods

| Method | Purpose | Behavior |
|--------|---------|----------|
| `append(value)` | Add one element | Appends to values/children, records validity (0/1) |
| `append(None)` | Add null element | Appends validity=0, placeholder data (maintains alignment) |
| `finish()` | Finalize array | Packs buffers, creates `Bitmap` from validity, returns `Array` |

### Builder State Management

All builders maintain:
1. **Data accumulation**: Type-specific storage (list, bytearray, child builders)
2. **Validity tracking**: List of 0/1 flags aligned with data
3. **Invariant enforcement**: Length checks, type validation at finish time

Sources: [nanorlhf/nanosets/dtype/string_array.py:425-566](), [nanorlhf/nanosets/dtype/list_array.py:434-601](), [nanorlhf/nanosets/dtype/struct_array.py:284-413](), [nanorlhf/nanosets/dtype/tensor_array.py:277-409]()

---

## Zero-Copy View Semantics

Arrays support zero-copy selection through an optional `indices` buffer that maps logical indices to physical storage:

### Contiguous vs View Arrays

| Array State | `indices` Value | Index Mapping |
|-------------|-----------------|---------------|
| **Contiguous** | `None` | `logical_index == physical_index` |
| **View** | `Buffer` (int32) | `physical_index = unpack_int32(indices, logical_index)` |

### View Creation via Take

```mermaid
graph TB
    subgraph "Original Contiguous Array"
        Base["StringArray<br/>['a', 'b', 'c', 'd', 'e']<br/>indices=None<br/>length=5"]
    end
    
    subgraph "View 1: take([4, 0, 2])"
        View1["StringArray<br/>logical length=3<br/>indices=[4,0,2] (int32)<br/>shares offsets/values"]
        View1Map["Mapping:<br/>logical[0]→physical[4]='e'<br/>logical[1]→physical[0]='a'<br/>logical[2]→physical[2]='c'"]
    end
    
    subgraph "View 2: take([0, 0, 1])"
        View2["StringArray<br/>logical length=3<br/>indices=[0,0,1] (int32)<br/>shares offsets/values"]
        View2Map["Mapping:<br/>logical[0]→physical[0]='a'<br/>logical[1]→physical[0]='a'<br/>logical[2]→physical[1]='b'"]
    end
    
    Base --> View1
    View1 --> View1Map
    
    Base --> View2
    View2 --> View2Map
```

**Figure 8: Zero-Copy View Creation**

### Take Optimization Strategies

The `take(indices)` method optimizes based on selection pattern:

```python
def take(self, indices: Sequence[int]) -> Array:
    # 1. Empty selection → return empty array
    if len(indices) == 0:
        return empty_array()
    
    # 2. Contiguous slice on contiguous base → slice buffers, rebuild offsets
    if is_contiguous_slice and self.is_contiguous():
        return slice_and_rebase(start, length)
    
    # 3. Contiguous slice on view → slice indices buffer
    if is_contiguous_slice and not self.is_contiguous():
        return slice_indices_buffer(start, length)
    
    # 4. Non-contiguous selection → create indices buffer view
    return create_indices_view(base_indices)
```

### Buffer Sharing Example

```
Original StringArray:
  values: "abcde" (5 bytes)
  offsets: [0, 1, 2, 3, 4, 5] (6 int32 = 24 bytes)
  validity: None
  indices: None
  Total: 29 bytes

View 1: take([4, 0, 2])
  values: shared (0 bytes allocated)
  offsets: shared (0 bytes allocated)
  validity: shared (0 bytes allocated)
  indices: [4, 0, 2] (3 int32 = 12 bytes)
  Total: 12 bytes allocated

View 2: take([0, 0, 1])
  values: shared (0 bytes allocated)
  offsets: shared (0 bytes allocated)
  validity: shared (0 bytes allocated)
  indices: [0, 0, 1] (3 int32 = 12 bytes)
  Total: 12 bytes allocated
```

Sources: [nanorlhf/nanosets/dtype/string_array.py:224-363](), [nanorlhf/nanosets/dtype/list_array.py:219-364](), [nanorlhf/nanosets/dtype/tensor_array.py:149-223]()

---

## Type Inference System

The `dtype_inference` module provides automatic type detection for building arrays from Python data:

### Inference Functions

| Function | Input | Output |
|----------|-------|--------|
| `infer_primitive_dtype(values)` | `List[Optional[bool\|int\|float]]` | `BOOL`, `INT64`, or `FLOAT64` (precedence: float > int > bool) |
| `infer_child_builder(rows)` | `List[Optional[Iterable]]` | `ArrayBuilder` for list child elements |
| `inference_builder_for_column(values)` | `List[Optional[Any]]` | `ArrayBuilder` for struct field column |
| `get_struct_array_builder_from_rows(rows)` | `List[Optional[Dict]]` | `StructArrayBuilder` with inferred schema |

### Inference Decision Tree

```mermaid
graph TB
    Start["Sample non-null value"]
    
    IsBool{"isinstance(v, bool)?"}
    IsInt{"isinstance(v, int)?"}
    IsFloat{"isinstance(v, float)?"}
    IsStr{"isinstance(v, str)?"}
    IsTensor{"torch.is_tensor(v)?"}
    IsList{"isinstance(v, (list, tuple))?"}
    IsDict{"isinstance(v, dict)?"}
    
    Start --> IsList
    IsList -->|Yes| ListBuilder["ListArrayBuilder<br/>(recurse for child)"]
    IsList -->|No| IsDict
    
    IsDict -->|Yes| StructBuilder["StructArrayBuilder<br/>(infer per field)"]
    IsDict -->|No| IsStr
    
    IsStr -->|Yes| StringBuilder["StringArrayBuilder"]
    IsStr -->|No| IsTensor
    
    IsTensor -->|Yes| TensorBuilder["TensorArrayBuilder"]
    IsTensor -->|No| IsBool
    
    IsBool -->|Yes| CheckMixed1{"Check all values"}
    CheckMixed1 -->|Only bool| BoolBuilder["PrimitiveArrayBuilder(BOOL)"]
    CheckMixed1 -->|Has int| IsInt
    CheckMixed1 -->|Has float| IsFloat
    
    IsInt -->|Yes| CheckMixed2{"Check all values"}
    CheckMixed2 -->|Only int/bool| IntBuilder["PrimitiveArrayBuilder(INT64)"]
    CheckMixed2 -->|Has float| IsFloat
    
    IsFloat -->|Yes| FloatBuilder["PrimitiveArrayBuilder(FLOAT64)"]
    IsFloat -->|No| Error["TypeError"]
```

**Figure 9: Type Inference Decision Tree**

Sources: [nanorlhf/nanosets/dtype/dtype_inference.py:9-293]()

---

## Summary of Array Types

| Array Type | Primary Use Case | Storage Buffers | Nested? |
|------------|------------------|-----------------|---------|
| **PrimitiveArray** | Fixed-width numerics/booleans | `values` (8 or 1 byte per element) | No |
| **StringArray** | UTF-8 text | `values` (bytes), `offsets` (int32) | No |
| **ListArray** | Variable-length sequences | `child` (any Array), `offsets` (int32) | Yes |
| **StructArray** | Named field records | `children` (Array per field) | Yes |
| **TensorArray** | PyTorch tensors | `tensors` (List of Tensor objects) | No |

All types support:
- **Nullability**: Via `Bitmap` validity tracking (1 bit per element)
- **Zero-copy views**: Via optional `indices` buffer (int32)
- **Immutability**: No `__setitem__`, modifications produce new arrays/views
- **Builder pattern**: Incremental construction with type validation

Sources: All array implementation files referenced above

---

# Page: IPC Serialization Format

# IPC Serialization Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nanorlhf/nanosets/dtype/primitive_array.py](nanorlhf/nanosets/dtype/primitive_array.py)
- [nanorlhf/nanosets/io/ipc.py](nanorlhf/nanosets/io/ipc.py)

</details>



## Purpose and Scope

This page describes the `.nano` binary serialization format used by nanosets for efficient, zero-copy data persistence. The format implements an IPC (Inter-Process Communication) protocol that allows `Table` objects to be written to disk and memory-mapped back without copying data buffers. This page covers the binary file structure, the serialization (`write_table`) and deserialization (`read_table`) functions, and the encoding schemes for different array types.

For information about the array types being serialized (PrimitiveArray, StringArray, etc.), see [Columnar Array System](#2.1). For higher-level dataset operations, see [Dataset API and I/O](#2.3).

---

## File Format Structure

The `.nano` file format uses a simple two-section layout: a JSON header containing metadata and buffer descriptors, followed by raw binary data buffers.

### Binary Layout

```mermaid
graph LR
    File[".nano File"]
    File --> Magic["MAGIC<br/>(5 bytes)<br/>b'NANO0'"]
    Magic --> HdrLen["Header Length<br/>(4 bytes)<br/>uint32 LE"]
    HdrLen --> Header["JSON Header<br/>(variable)<br/>UTF-8"]
    Header --> Buffers["Binary Buffers<br/>(variable)<br/>concatenated blobs"]
    
    Header -.->|describes| Buffers
```

**Sources:** [nanorlhf/nanosets/io/ipc.py:23-76]()

The file begins with a magic string `b"NANO0"` that identifies the file format and version. This is followed by a little-endian 4-byte unsigned integer specifying the JSON header length, the JSON header itself, and finally the concatenated raw binary buffers.

| Component | Size | Encoding | Purpose |
|-----------|------|----------|---------|
| Magic | 5 bytes | ASCII | File format identifier (`b"NANO0"`) |
| Header Length | 4 bytes | uint32 LE | Byte length of JSON header |
| Header | Variable | UTF-8 JSON | Schema, buffer offsets, array metadata |
| Buffers | Variable | Raw bytes | Concatenated data buffers (values, offsets, validity) |

The JSON header contains:
- **schema**: Field names, data types, and nullability flags
- **batches**: Array of record batches, each with column metadata
- **buffers**: Array of buffer descriptors with byte offsets and lengths

**Sources:** [nanorlhf/nanosets/io/ipc.py:41-76]()

---

## Serialization: write_table()

The `write_table()` function serializes a `Table` object into the `.nano` format by encoding arrays into metadata and collecting data buffers.

### Serialization Flow

```mermaid
graph TB
    Table["Table"]
    Table --> Schema["Schema<br/>(fields)"]
    Table --> Batches["RecordBatches"]
    
    Batches --> Columns["columns<br/>(Arrays)"]
    
    Columns --> EncArr["encode_array()"]
    
    EncArr --> Meta["metadata dict"]
    EncArr --> AddBuf["add_buffer()"]
    
    AddBuf --> BlobsList["blobs: List[memoryview]"]
    
    Meta --> Header["header dict"]
    BlobsList --> Header
    
    Header --> JSON["json.dumps()"]
    JSON --> Write["fp.write()"]
    BlobsList --> Write
    
    Write --> File[".nano file"]
```

**Sources:** [nanorlhf/nanosets/io/ipc.py:41-231]()

### Encoding Process

The encoding process follows these steps:

1. **Buffer Collection**: A `blobs` list accumulates all data buffers (values, offsets, validity). Each buffer is assigned an integer index via `add_buffer()`.

2. **Array Encoding**: Each array is recursively encoded by `encode_array()`, which produces:
   - Metadata dictionary describing the array structure
   - Buffer indices referencing positions in the `blobs` list

3. **Header Construction**: The header JSON object contains:
   - Schema definition with field names and types
   - Batch metadata with column descriptors
   - Buffer descriptors with byte offsets and lengths

4. **File Writing**: The file is written sequentially:
   ```
   MAGIC → Header Length → Header JSON → Buffer 0 → Buffer 1 → ... → Buffer N
   ```

**Sources:** [nanorlhf/nanosets/io/ipc.py:77-231]()

### Array Encoding Schemes

Different array types are encoded with different metadata structures:

```mermaid
graph TB
    EncArr["encode_array(array)"]
    
    EncArr --> IsPrim{isinstance<br/>PrimitiveArray?}
    EncArr --> IsStr{isinstance<br/>StringArray?}
    EncArr --> IsList{isinstance<br/>ListArray?}
    EncArr --> IsStruct{isinstance<br/>StructArray?}
    EncArr --> IsTensor{isinstance<br/>TensorArray?}
    
    IsPrim -->|Yes| PrimMeta["meta['kind'] = 'primitive'<br/>meta['values'] = buffer_idx"]
    IsStr -->|Yes| StrMeta["meta['kind'] = 'string'<br/>meta['offsets'] = buffer_idx<br/>meta['values'] = buffer_idx"]
    IsList -->|Yes| ListMeta["meta['kind'] = 'list'<br/>meta['offsets'] = buffer_idx<br/>meta['child'] = encode_array(child)"]
    IsStruct -->|Yes| StructMeta["meta['kind'] = 'struct'<br/>meta['names'] = field_names<br/>meta['children'] = [encode_array(ch), ...]"]
    IsTensor -->|Yes| TensorMeta["encode_tensor_array()<br/>meta['kind'] = 'tensor'<br/>meta['values'] = stacked_tensor_bytes"]
    
    PrimMeta --> AddValid["if validity:<br/>meta['validity'] = buffer_idx"]
    StrMeta --> AddValid
    ListMeta --> AddValid
    StructMeta --> AddValid
    TensorMeta --> AddValid
    
    AddValid --> AddInd["if indices:<br/>meta['indices'] = buffer_idx"]
```

**Sources:** [nanorlhf/nanosets/io/ipc.py:160-201]()

| Array Type | Buffers Required | Metadata Keys |
|------------|------------------|---------------|
| PrimitiveArray | `values`, optional `validity`, `indices` | `kind`, `values`, `length`, `dtype` |
| StringArray | `offsets`, `values`, optional `validity`, `indices` | `kind`, `offsets`, `values`, `length`, `dtype` |
| ListArray | `offsets`, optional `validity`, `indices` + child buffers | `kind`, `offsets`, `child`, `length`, `dtype` |
| StructArray | optional `validity` + children buffers | `kind`, `names`, `children`, `length`, `dtype` |
| TensorArray | stacked tensor bytes, optional `validity`, `indices` | `kind`, `values`, `tensor_dtype`, `tensor_shape`, `base_length` |

### TensorArray Encoding

TensorArray encoding uses a special scheme that stacks all tensors into a single contiguous buffer:

1. **Validation**: All tensors must have the same dtype, shape, and device (CPU only)
2. **Null Handling**: `None` tensors are replaced with zero-filled tensors of the correct shape
3. **Stacking**: Tensors are stacked along dimension 0 and converted to contiguous C-order bytes
4. **Serialization**: The stacked tensor is converted to raw bytes via `torch.Tensor.numpy().tobytes()`

**Sources:** [nanorlhf/nanosets/io/ipc.py:93-159]()

---

## Deserialization: read_table()

The `read_table()` function deserializes a `.nano` file using memory-mapping for zero-copy buffer access.

### Memory-Mapped Deserialization Flow

```mermaid
graph TB
    Path["file path"]
    Path --> Open["open(path, 'rb')"]
    Open --> Mmap["mmap.mmap(fileno, 0,<br/>access=ACCESS_READ)"]
    
    Mmap --> ReadMagic["read MAGIC (5 bytes)"]
    ReadMagic --> Validate{MAGIC ==<br/>b'NANO0'?}
    Validate -->|No| Error["ValueError"]
    Validate -->|Yes| ReadLen["read header_length (4 bytes)"]
    
    ReadLen --> ReadHdr["read header_bytes"]
    ReadHdr --> ParseJSON["json.loads(header_bytes)"]
    
    ParseJSON --> CalcOffset["data_start = mm.tell()"]
    CalcOffset --> BaseView["base_view = memoryview(mm)<br/>[data_start:data_start+total]"]
    
    BaseView --> SliceBuffers["for each buffer descriptor:<br/>buffers[i] = Buffer.from_memoryview(<br/>    base_view[offset:offset+length])"]
    
    SliceBuffers --> DecodeArrays["for each column metadata:<br/>decode_array(meta, buffers)"]
    
    DecodeArrays --> BuildTable["Table(batches)"]
```

**Sources:** [nanorlhf/nanosets/io/ipc.py:233-456]()

### Zero-Copy Memory Architecture

The key insight of `read_table()` is that it never copies buffer data. Instead, it uses memory-mapping and buffer slicing:

```mermaid
graph TB
    subgraph "OS Memory Layers"
        Disk["Disk<br/>.nano file"]
        KernelCache["Kernel Space<br/>Page Cache"]
        UserVirtual["User Virtual<br/>Address Space"]
    end
    
    subgraph "Python Objects"
        Mmap["mmap object<br/>(file mapping)"]
        BaseView["base_view<br/>(memoryview)"]
        BufferSlices["Buffer objects<br/>(sliced views)"]
        Arrays["Array objects<br/>(PrimitiveArray, etc.)"]
    end
    
    Disk -->|"page fault<br/>(on first access)"| KernelCache
    KernelCache -->|"address mapping"| UserVirtual
    UserVirtual -->|"Python wrapper"| Mmap
    
    Mmap -->|"zero-copy slice"| BaseView
    BaseView -->|"zero-copy slice<br/>[offset:offset+length]"| BufferSlices
    BufferSlices -->|"reference"| Arrays
```

**Sources:** [nanorlhf/nanosets/io/ipc.py:233-339]()

**Memory Access Pattern:**

1. **File Opening**: `open(path, "rb")` opens a file descriptor
2. **Memory Mapping**: `mmap.mmap(fd, 0, access=ACCESS_READ)` maps the file into virtual memory
3. **Lazy Loading**: Data remains on disk until accessed (demand paging)
4. **Zero-Copy Slicing**: `memoryview(mm)[start:end]` creates views without copying bytes
5. **Buffer Construction**: `Buffer.from_memoryview()` wraps views into Buffer objects

### Array Decoding

The `decode_array()` function reconstructs array objects from metadata and buffer indices:

```mermaid
graph TB
    Meta["metadata dict"]
    Meta --> Kind{meta['kind']}
    
    Kind -->|primitive| DecPrim["PrimitiveArray(<br/>    dtype, base_length,<br/>    buffers[values_idx],<br/>    validity, indices)"]
    
    Kind -->|string| DecStr["StringArray(<br/>    buffers[offsets_idx],<br/>    base_length,<br/>    buffers[values_idx],<br/>    validity, indices)"]
    
    Kind -->|list| DecList["child = decode_array(child_meta)<br/>ListArray(<br/>    buffers[offsets_idx],<br/>    base_length, child,<br/>    validity, indices)"]
    
    Kind -->|struct| DecStruct["children = [decode_array(cm)<br/>    for cm in children_meta]<br/>StructArray(<br/>    names, children,<br/>    validity)"]
    
    Kind -->|tensor| DecTensor["decode_tensor_array()<br/>torch.frombuffer(buffer)<br/>  .view(base_length, *shape)"]
```

**Sources:** [nanorlhf/nanosets/io/ipc.py:389-434]()

### TensorArray Decoding

TensorArray decoding reverses the stacking operation:

1. **Buffer Access**: Retrieve the raw bytes buffer from `buffers[values_idx]`
2. **Reconstruction**: Use `torch.frombuffer()` to create a 1D tensor from bytes
3. **Reshaping**: View the tensor as `(base_length, *elem_shape)` to recover individual tensors
4. **Slicing**: Extract individual tensors by indexing along dimension 0

**Sources:** [nanorlhf/nanosets/io/ipc.py:346-387]()

---

## Buffer Management and Zero-Copy

The IPC format achieves zero-copy semantics through careful buffer management across three stages:

### Buffer Lifecycle

| Stage | Buffer Representation | Copy Status |
|-------|----------------------|-------------|
| **In Memory (Python)** | `Buffer.data: memoryview` | Original data in memory |
| **During write_table** | Added to `blobs: List[memoryview]` | No copy (references) |
| **Written to Disk** | Sequential bytes in `.nano` file | Copy to disk (unavoidable) |
| **During read_table** | `mmap` object maps file | No copy (OS virtual memory) |
| **Buffer Slicing** | `memoryview(mm)[start:end]` | No copy (view) |
| **Array Construction** | `Buffer.from_memoryview(view)` | No copy (wraps view) |

**Sources:** [nanorlhf/nanosets/io/ipc.py:77-339]()

### Buffer Slicing in write_table

During serialization, the `add_buffer()` helper adds buffer views to the `blobs` list without copying:

```python
blobs: List[memoryview] = []

def add_buffer(b: Buffer) -> int:
    length = len(blobs)
    blobs.append(b.data)  # b.data is already a memoryview
    return length
```

The `blobs` list stores references to the original buffer memory. When writing to the file, each blob's bytes are written sequentially via `fp.write(blob)`.

**Sources:** [nanorlhf/nanosets/io/ipc.py:77-86]()

### Buffer Slicing in read_table

During deserialization, buffers are reconstructed as slices of the memory-mapped region:

```python
base_view = memoryview(mm)[data_start : data_start + total]

buffers: List[Buffer] = []
for buffer in header["buffers"]:
    start = buffer["offset"]
    end = start + buffer["length"]
    buffers.append(Buffer.from_memoryview(base_view[start:end]))
```

Each `buffers[i]` is a zero-copy slice of `base_view`, which itself is a zero-copy view of the `mmap` object. The result is that array values are accessed directly from kernel page cache without intermediate copies.

**Sources:** [nanorlhf/nanosets/io/ipc.py:330-339]()

---

## Key Implementation Details

### Struct Packing

The header length is written using little-endian 4-byte unsigned integer format:

```python
fp.write(struct.pack("<I", len(header_bytes)))
```

This uses Python's `struct` module with format string `"<I"`:
- `<`: little-endian byte order
- `I`: unsigned 4-byte integer

**Sources:** [nanorlhf/nanosets/io/ipc.py:227]()

### Magic String Validation

The magic string `b"NANO0"` serves as a quick file format check:

```python
if mm.read(len(MAGIC)) != MAGIC:
    raise ValueError("Invalid file format: missing magic string")
```

This prevents attempting to parse non-.nano files and allows version detection in the future (e.g., `b"NANO1"`).

**Sources:** [nanorlhf/nanosets/io/ipc.py:23](), [nanorlhf/nanosets/io/ipc.py:323-324]()

### Error Handling

Both `write_table()` and `read_table()` implement validation:

- **write_table**: Validates that TensorArray tensors have consistent dtypes, shapes, and devices
- **read_table**: Validates magic string and wraps exceptions to close file handles properly

**Sources:** [nanorlhf/nanosets/io/ipc.py:122-142](), [nanorlhf/nanosets/io/ipc.py:452-455]()

---

## Comparison with Arrow IPC Format

The `.nano` format is inspired by Apache Arrow's IPC format but simplified for educational purposes:

| Feature | Arrow IPC | .nano Format |
|---------|-----------|--------------|
| **Metadata Format** | Flatbuffers | JSON |
| **Magic** | Custom 6-byte sequence | `b"NANO0"` (5 bytes) |
| **Alignment** | 8-byte or 64-byte | No enforced alignment |
| **Compression** | Supported (LZ4, ZSTD) | Not supported |
| **Streaming** | Supported (stream format) | File format only |
| **Endianness** | Configurable | Little-endian only |
| **Tensors** | Via extension types | Native TensorArray support |

The `.nano` format prioritizes simplicity and readability over features, making it easier to understand the core concepts of columnar serialization and zero-copy memory access.

**Sources:** [nanorlhf/nanosets/io/ipc.py:1-456]()

---

# Page: Dataset API and I/O

# Dataset API and I/O

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/one_step.png](assets/one_step.png)
- [nanorlhf/nanosets/api.py](nanorlhf/nanosets/api.py)
- [nanorlhf/nanosets/io/json_io.py](nanorlhf/nanosets/io/json_io.py)
- [nanorlhf/nanosets/utils.py](nanorlhf/nanosets/utils.py)

</details>



This document covers the high-level `Dataset` API in the nanosets module, which provides user-friendly operations for loading, transforming, and saving datasets. The `Dataset` class wraps the lower-level `Table` abstraction (covered in [Columnar Array System](#2.1) and [IPC Serialization Format](#2.2)) and adds convenience methods for common workflows like indexing, mapping, filtering, and I/O operations.

**Scope**: This page focuses on the `Dataset` class interface, row-oriented conversions (`from_list`, `to_dict`), transformation operations (`map`, `filter`, `shuffle`), and JSON/JSONL/IPC file I/O. For details on the underlying columnar storage format and zero-copy mechanisms, see [IPC Serialization Format](#2.2).

---

## Dataset Class Design

The `Dataset` class serves as a thin wrapper around `Table`, providing user-friendly APIs that are expected in dataset libraries while maintaining the efficient columnar representation underneath.

```mermaid
graph TB
    subgraph "Dataset API Layer"
        Dataset["Dataset<br/>User-facing wrapper"]
    end
    
    subgraph "Table Layer"
        Table["Table<br/>Columnar container"]
        Batches["RecordBatch[]<br/>Batch sequence"]
    end
    
    subgraph "Operations"
        Index["__getitem__<br/>Integer/slice indexing"]
        FromList["from_list()<br/>Row construction"]
        ToDict["to_dict()<br/>Row materialization"]
        Map["map()<br/>Row transformation"]
        Filter["filter()<br/>Row filtering"]
        Shuffle["shuffle()<br/>Random permutation"]
        SelectCols["select_columns()<br/>Column projection"]
    end
    
    Dataset --> Table
    Table --> Batches
    
    Index -.-> Dataset
    FromList -.-> Dataset
    ToDict -.-> Dataset
    Map -.-> Dataset
    Filter -.-> Dataset
    Shuffle -.-> Dataset
    SelectCols -.-> Dataset
```

**Diagram: Dataset API Architecture**

The `Dataset` class stores a reference to an underlying `Table` without copying data. Operations either delegate to `Table` methods (for columnar operations like `select_columns`) or materialize rows temporarily (for operations like `map` and `filter` that require Python-space processing).

**Sources**: [nanorlhf/nanosets/api.py:12-46]()

### Key Design Tradeoffs

| Aspect | Approach | Tradeoff |
|--------|----------|----------|
| **Storage** | Reference to `Table` | No data copying, but shared ownership |
| **Indexing** | Returns Python dict for single row | Convenient but materializes data |
| **Transformations** | Materialize rows for `map`/`filter` | Flexible but increases memory usage |
| **Column ops** | Delegate to `Table.select()` | Zero-copy when possible |

**Sources**: [nanorlhf/nanosets/api.py:19-32]()

---

## Data Loading and Format Support

The `load_dataset` function provides a unified interface for loading data from multiple file formats, automatically detecting the format by file extension.

```mermaid
graph LR
    subgraph "Input Formats"
        JSONFile[".json file<br/>JSON array"]
        JSONLFile[".jsonl/.ndjson file<br/>JSON Lines"]
        NanoFile[".nano file<br/>IPC format"]
    end
    
    subgraph "Loading Functions"
        LoadDataset["load_dataset()<br/>Extension dispatch"]
        FromJSON["from_json()<br/>Parse JSON array"]
        FromJSONL["from_jsonl()<br/>Parse JSON Lines"]
        ReadTable["read_table()<br/>Memory-map IPC"]
    end
    
    subgraph "Output"
        Table1["Table<br/>Columnar batches"]
        Dataset1["Dataset<br/>API wrapper"]
    end
    
    JSONFile --> LoadDataset
    JSONLFile --> LoadDataset
    NanoFile --> LoadDataset
    
    LoadDataset --> FromJSON
    LoadDataset --> FromJSONL
    LoadDataset --> ReadTable
    
    FromJSON --> Table1
    FromJSONL --> Table1
    ReadTable --> Table1
    
    Table1 --> Dataset1
```

**Diagram: Data Loading Flow by Format**

**Sources**: [nanorlhf/nanosets/api.py:487-577]()

### File Format Support

The `load_dataset` function supports three formats:

| Extension | Format | Loader Function | Characteristics |
|-----------|--------|-----------------|-----------------|
| `.json` | JSON array | `from_json()` | Single document, must fit in memory |
| `.jsonl`, `.ndjson` | JSON Lines | `from_jsonl()` | One JSON object per line, streaming-friendly |
| `.nano` | IPC binary | `read_table()` | Zero-copy memory mapping |

**Format Detection**:
```python
# Extension-based dispatch in _load_one()
e = ext(file)
if e == "json":
    return from_json(file, batch_size=batch_size)
if e in ("jsonl", "ndjson"):
    return from_jsonl(file, batch_size=batch_size)
if e == "nano":
    return read_table(file)
```

**Sources**: [nanorlhf/nanosets/api.py:527-549](), [nanorlhf/nanosets/utils.py:88-102]()

### Multiple File Concatenation

When multiple files are provided, `load_dataset` loads each file into a separate `Table` and concatenates them:

```python
# Load multiple files
tables = [_load_one(f) for f in flist]
table = Table.concat(tables) if len(tables) > 1 else tables[0]
return Dataset(table)
```

This concatenation operates at the `RecordBatch` level without rebuilding row data, maintaining efficiency.

**Sources**: [nanorlhf/nanosets/api.py:551-572]()

---

## Row-Oriented Conversions

While nanosets uses columnar storage internally, it provides bidirectional conversion between columnar and row-oriented representations.

```mermaid
graph TB
    subgraph "Row-Oriented (Python)"
        RowList["List[Dict[str, Any]]<br/>Python objects"]
        RowDict["Dict per row<br/>Materialized values"]
    end
    
    subgraph "Columnar (nanosets)"
        Table2["Table<br/>RecordBatch[]"]
        Columns["Columnar arrays<br/>Zero-copy buffers"]
    end
    
    RowList -->|"from_list()"| Table2
    Table2 -->|"to_dict()"| RowDict
    
    Table2 --> Columns
```

**Diagram: Row-Columnar Conversion**

**Sources**: [nanorlhf/nanosets/api.py:119-152](), [nanorlhf/nanosets/api.py:209-226]()

### Creating Datasets from Rows

The `from_list` class method constructs a `Dataset` from row-oriented data:

```python
rows = [
    {"id": 1, "text": "hello"},
    {"id": 2, "text": "world"},
    None,  # Null row supported
]
ds = Dataset.from_list(rows, batch_size=1000)
```

**Parameters**:
- `rows`: List of dicts (or `None` for null rows)
- `strict_keys`: Whether to require all rows to have the same keys
- `batch_size`: Number of rows per `RecordBatch` (default 1000)

The conversion delegates to `Table.from_list()`, which internally uses `RecordBatch.from_list()` to build columnar arrays from the row data.

**Sources**: [nanorlhf/nanosets/api.py:119-152]()

### Materializing to Row Dicts

The `to_dict` method converts the dataset back to row-oriented form:

```python
row_list = ds.to_dict()
# Returns: [{'id': 1, 'text': 'hello'}, {'id': 2, 'text': 'world'}, None]
```

This method iterates through all `RecordBatch`es and calls `batch.to_list()` to materialize Python objects. This is convenient for interoperability but increases memory usage compared to staying in columnar form.

**Sources**: [nanorlhf/nanosets/api.py:209-226]()

### Indexing Behavior

The `Dataset` class supports Python indexing semantics for interactive access:

```python
# Integer indexing - returns single row as dict
row = ds[0]  # {'id': 1, 'text': 'hello'}

# Negative indexing
last_row = ds[-1]  # {'id': 2, 'text': 'world'}

# Slice indexing - returns list of dicts
rows = ds[0:2]  # [{'id': 1, ...}, {'id': 2, ...}]
```

**Implementation**: Integer indexing normalizes negative indices, calls `select([index])` to create a single-row dataset, then materializes it via `to_dict()[0]`. Slice indexing expands the slice into an explicit index list using `range(*slice.indices(len(self)))` and delegates to `select()`.

**Sources**: [nanorlhf/nanosets/api.py:48-90]()

---

## Dataset Operations

The `Dataset` class provides transformation and selection operations that are common in data processing workflows.

### Column Operations

Column operations manipulate schema without changing row count or order:

| Method | Signature | Description |
|--------|-----------|-------------|
| `select_columns()` | `(column_names: List[str])` | Keep only specified columns |
| `remove_columns()` | `(column_names: List[str])` | Drop specified columns |

**Example**:
```python
ds = Dataset.from_list([{"a": 1, "b": 2, "c": 3}])

# Select subset
ds2 = ds.select_columns(["a", "c"])
# Result: [{"a": 1, "c": 3}]

# Remove columns
ds3 = ds.remove_columns(["b"])
# Result: [{"a": 1, "c": 3}]
```

These operations delegate to `Table.select()` and operate on schema/column references without materializing row data.

**Sources**: [nanorlhf/nanosets/api.py:228-279]()

### Row Selection and Shuffling

| Method | Signature | Description |
|--------|-----------|-------------|
| `select()` | `(indices: Sequence[int])` | Select rows by global indices |
| `shuffle()` | `(seed: Optional[int])` | Random permutation of rows |

**Example**:
```python
ds = Dataset.from_list([{"x": 1}, {"x": 2}, {"x": 3}])

# Select by indices (reordering supported)
ds2 = ds.select([2, 0])  # [{"x": 3}, {"x": 1}]

# Shuffle with seed for reproducibility
ds3 = ds.shuffle(seed=42)
```

The `select()` method delegates to `Table.take(indices)`, which uses zero-copy slicing when possible. The `shuffle()` method generates a random permutation of indices `[0..n-1]` and calls `select()`.

**Sources**: [nanorlhf/nanosets/api.py:281-332]()

### Map and Filter Transformations

```mermaid
graph TB
    subgraph "Input Dataset"
        InputTable["Table<br/>Columnar batches"]
    end
    
    subgraph "Transformation Process"
        Materialize["Materialize rows<br/>batch.to_list()"]
        ApplyFunc["Apply function<br/>in Python space"]
        Rebuild["Rebuild batches<br/>RecordBatch.from_list()"]
    end
    
    subgraph "Output Dataset"
        OutputTable["Table<br/>Transformed batches"]
    end
    
    InputTable --> Materialize
    Materialize --> ApplyFunc
    ApplyFunc --> Rebuild
    Rebuild --> OutputTable
```

**Diagram: Map/Filter Transformation Pipeline**

**Sources**: [nanorlhf/nanosets/api.py:334-484]()

#### Map Operation

The `map()` method applies a transformation function to each row (or batch of rows):

```python
# Single-row mapping
ds = Dataset.from_list([{"x": 1}, {"x": 2}])
ds2 = ds.map(lambda row: {"y": row["x"] * 2})
# Result: [{"y": 2}, {"y": 4}]

# Batched mapping (reduces Python call overhead)
ds3 = ds.map(
    lambda rows: [{"y": r["x"] + 10} for r in rows],
    batched=True,
    batch_size=100
)
```

**Parameters**:
- `function`: Callable that transforms rows
  - If `batched=False`: `(Dict) -> Dict`
  - If `batched=True`: `(List[Dict]) -> List[Dict]`
- `batched`: Whether to process rows in batches
- `batch_size`: Buffer size for batched processing

The implementation materializes each `RecordBatch` to a list of dicts, applies the function, and rebuilds columnar batches from the output. Schema is re-inferred from the mapped results.

**Sources**: [nanorlhf/nanosets/api.py:334-421]()

#### Filter Operation

The `filter()` method keeps only rows that satisfy a predicate:

```python
ds = Dataset.from_list([{"x": 1}, {"x": 2}, {"x": 3}])
ds2 = ds.filter(lambda row: row["x"] % 2 == 1)
# Result: [{"x": 1}, {"x": 3}]
```

**Parameters**:
- `predicate`: Function `(Dict) -> bool` that returns `True` to keep a row
- `batch_size`: Number of kept rows per output `RecordBatch`

The implementation iterates through rows, materializes each to a dict, evaluates the predicate, and buffers kept rows. When the buffer reaches `batch_size`, a new `RecordBatch` is constructed. Null rows are skipped without calling the predicate.

**Sources**: [nanorlhf/nanosets/api.py:423-484]()

---

## I/O Operations

The `Dataset` class supports saving and loading data in multiple formats.

```mermaid
graph TB
    subgraph "Input Formats"
        JSONIn["JSON/JSONL files<br/>Text format"]
        NanoIn[".nano files<br/>Binary IPC"]
    end
    
    subgraph "Dataset I/O API"
        LoadFn["load_dataset()<br/>load_from_disk()"]
        SaveFn["save_to_disk()<br/>to_json()<br/>to_jsonl()"]
    end
    
    subgraph "Output Formats"
        JSONOut["JSON/JSONL files<br/>Human-readable"]
        NanoOut[".nano files<br/>Zero-copy mmap"]
    end
    
    JSONIn --> LoadFn
    NanoIn --> LoadFn
    
    SaveFn --> JSONOut
    SaveFn --> NanoOut
    
    LoadFn -.->|"creates"| Dataset2["Dataset"]
    Dataset2 -.->|"methods"| SaveFn
```

**Diagram: Dataset I/O Flow**

**Sources**: [nanorlhf/nanosets/api.py:154-207](), [nanorlhf/nanosets/io/json_io.py:81-219]()

### Binary IPC Format (.nano)

The `save_to_disk()` method writes the dataset to the `.nano` binary format:

```python
ds = Dataset.from_list([{"x": 1}, {"x": 2}])
ds.save_to_disk("data/output.nano")
```

This delegates to `write_table()`, which serializes the columnar structure with a JSON metadata header followed by raw buffer blobs. The corresponding `read_table()` function can memory-map the file for zero-copy access.

**Use case**: Best for efficient storage and loading when data will be read by nanosets. Supports memory mapping for large datasets.

**Sources**: [nanorlhf/nanosets/api.py:154-177]()

### JSON Export

The `to_json()` method exports to JSON or JSON Lines format:

```python
# JSON array format (single document)
ds.to_json("output.json", lines=False)
# Produces: [{"x": 1}, {"x": 2}]

# JSON Lines format (streaming)
ds.to_json("output.jsonl", lines=True)
# Produces:
# {"x": 1}
# {"x": 2}
```

**Parameters**:
- `path`: Output file path
- `lines`: If `True`, writes JSONL (one object per line); if `False`, writes JSON array

The implementation delegates to `to_json()` or `to_jsonl()` from the `json_io` module, which materialize rows and serialize them using Python's `json` module.

**Use case**: JSON array for small datasets and human inspection; JSONL for larger datasets and streaming compatibility.

**Sources**: [nanorlhf/nanosets/api.py:179-207](), [nanorlhf/nanosets/io/json_io.py:81-147]()

### JSON Import

JSON/JSONL files are loaded via `load_dataset()` or directly via module functions:

```python
# Via load_dataset (automatic format detection)
ds = load_dataset("data/input.jsonl")

# Direct import
from nanorlhf.nanosets.io.json_io import from_json, from_jsonl

table = from_json("data.json", batch_size=1000)
table = from_jsonl("data.jsonl", batch_size=1000)
```

**JSON Import Behavior**:
- `from_json()` expects a JSON array at the root: `[{...}, {...}]`
- `from_jsonl()` expects one JSON object per line, skipping empty lines
- Both collect rows into a list, then call `Table.from_list()` to build columnar batches

**Sources**: [nanorlhf/nanosets/io/json_io.py:149-219]()

---

## Batching and Memory Considerations

The `batch_size` parameter appears throughout the API to control memory usage and performance tradeoffs.

### Batch Size Usage

| Operation | Parameter | Effect |
|-----------|-----------|--------|
| `from_list()` | `batch_size` | Rows per `RecordBatch` during construction |
| `load_dataset()` | `batch_size` | Batch size for JSON/JSONL parsing |
| `map()` | `batch_size` | Buffer size for batched function calls |
| `filter()` | `batch_size` | Number of kept rows per output batch |

**Default Value**: `DEFAULT_BATCH_SIZE = 1000` [nanorlhf/nanosets/utils.py:8]()

### Materialization Tradeoffs

Operations that materialize rows into Python objects have different memory characteristics:

| Operation | Materialization | Memory Impact |
|-----------|-----------------|---------------|
| `to_dict()` | Full dataset | All rows converted to Python dicts |
| `map()` | Per-batch | Materializes one batch at a time |
| `filter()` | Per-batch | Materializes to evaluate predicate |
| `to_json()` | Full dataset | For JSON array; JSONL streams |
| `select_columns()` | None | Schema operation only |
| `shuffle()` | Index list only | `O(n)` integers, not full rows |

**Design Philosophy**: The API prioritizes convenience and flexibility by allowing Python-space operations (map, filter) while maintaining efficient columnar storage underneath. Operations that don't require row materialization (column selection, row selection by indices) delegate to zero-copy `Table` methods.

**Sources**: [nanorlhf/nanosets/api.py:19-32](), [nanorlhf/nanosets/utils.py:8]()

### Streaming vs. Batched Loading

The `.nano` format supports streaming access via memory mapping, while JSON formats load into memory:

- **`.nano` files**: `read_table()` memory-maps the file, allowing zero-copy access to buffers. Large datasets can be processed without full materialization.
- **JSON/JSONL files**: Rows are parsed and accumulated in memory before constructing the `Table`. For very large files, this requires sufficient RAM.

**Sources**: [nanorlhf/nanosets/io/json_io.py:149-219]()

---

## Complete Usage Example

This example demonstrates the full lifecycle of dataset operations:

```python
from nanorlhf.nanosets import Dataset, load_dataset

# 1. Create from rows
rows = [
    {"prompt": "What is 2+2?", "response": "4", "score": 1.0},
    {"prompt": "What is 3+3?", "response": "6", "score": 0.9},
    {"prompt": "What is 5+5?", "response": "10", "score": 1.0},
]
ds = Dataset.from_list(rows, batch_size=2)

# 2. Transform data
ds = ds.map(lambda row: {
    **row,
    "length": len(row["response"])
})

# 3. Filter by condition
ds = ds.filter(lambda row: row["score"] > 0.9)

# 4. Column operations
ds = ds.remove_columns(["score"])

# 5. Save in multiple formats
ds.save_to_disk("output.nano")      # Binary IPC
ds.to_json("output.jsonl", lines=True)  # JSONL

# 6. Load and verify
loaded_ds = load_dataset("output.nano")
print(f"Loaded {len(loaded_ds)} rows")
print(loaded_ds[0])  # Access first row
```

**Sources**: [nanorlhf/nanosets/api.py:12-580]()

---

# Page: nanoray: Distributed Computing Runtime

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

# Page: Runtime Initialization

# Runtime Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nanorlhf/nanoray/__init__.py](nanorlhf/nanoray/__init__.py)
- [nanorlhf/nanoray/api/initialization.py](nanorlhf/nanoray/api/initialization.py)
- [nanorlhf/nanoray/core/task.py](nanorlhf/nanoray/core/task.py)
- [nanorlhf/nanoray/scheduler/node_state.py](nanorlhf/nanoray/scheduler/node_state.py)
- [nanorlhf/nanoray/scheduler/scheduler.py](nanorlhf/nanoray/scheduler/scheduler.py)
- [tests/nanoray/pg_test.py](tests/nanoray/pg_test.py)

</details>



## Purpose and Scope

This page explains how nanoray's distributed runtime is initialized using `nanoray.init()`. Runtime initialization establishes the foundation for distributed task execution by creating worker nodes, starting RPC servers, setting up resource tracking, and returning a ready-to-use `Session` object.

The initialization process handles:
- Node configuration and resource specification via `NodeConfig`
- Local worker creation with `ObjectStore` instances
- Optional RPC server startup for network communication
- Remote worker proxy registration for multi-node setups
- Scheduler initialization with resource capacity tracking

For information about using the initialized session to execute tasks, see [Session and Remote Execution](#3.2). For resource allocation strategies, see [Task Scheduling and Placement Groups](#3.3).

**Sources:** [nanorlhf/nanoray/api/initialization.py:1-178]()

---

## NodeConfig Structure

The `NodeConfig` dataclass provides a declarative specification for configuring a node in the nanoray runtime. Each node is identified by a string key (node ID) and associated with a `NodeConfig` instance.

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

### Configuration Fields

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `cpus` | `float` | `1.0` | Advertised CPU capacity for task scheduling |
| `gpus` | `float` | `0.0` | Advertised GPU capacity for task scheduling |
| `resources` | `Optional[Dict[str, float]]` | `None` | Custom named resources (e.g., `{"ram_gb": 16.0}`) |
| `rpc` | `bool` | `False` | Whether to start an RpcServer on this node |
| `host` | `str` | `"127.0.0.1"` | Bind host for RpcServer |
| `port` | `Optional[int]` | `9200` | Bind port for RpcServer (0 for ephemeral) |
| `token` | `Optional[str]` | `None` | Bearer token for authentication |

**Resource Specification**: The `cpus`, `gpus`, and `resources` fields define the node's capacity. The scheduler uses these values to determine task placement eligibility. Tasks with resource requirements exceeding a node's capacity cannot be placed on that node.

**RPC Configuration**: When `rpc=True`, the initialization process starts an RpcServer in a background thread. The `host` and `port` specify the bind address, and `token` enables basic authentication for remote calls.

**Sources:** [nanorlhf/nanoray/api/initialization.py:22-46]()

---

## The init() Function

### Function Signature and Behavior

```python
def init(
    nodes: Optional[Dict[str, NodeConfig]] = None,
    *,
    policy: Optional[SchedulingPolicy] = None,
    default_node_id: Optional[str] = None,
) -> Session
```

The `init()` function is the primary entry point for establishing a nanoray runtime. It mirrors Ray's `ray.init()` philosophy: configure nodes declaratively, and the runtime handles worker creation, server startup, and networking setup.

### Initialization Flow Diagram

```mermaid
flowchart TD
    Start["init(nodes, policy, default_node_id)"]
    CheckNodes{"nodes is None?"}
    DefaultNode["Create default node:<br/>NodeConfig(rpc=True)"]
    BuildRegistry["Create NodeRegistry"]
    
    IterateNodes["For each (node_id, cfg) in nodes"]
    IsLocal{"cfg.host is<br/>localhost?"}
    
    CreateWorker["Create ObjectStore(node_id)<br/>Create Worker(store)"]
    StartRPC{"cfg.rpc == True?"}
    LaunchServer["Start RpcServer in thread<br/>Wait for HTTP bind<br/>Register address in NodeRegistry"]
    
    BuildScheduler["Build WorkerLike map:<br/>Local Worker or RemoteWorkerProxy"]
    CreateRouter["Create Router(registry)"]
    InitSession["init_session(policy, nodes, local_workers)"]
    WireNetworking["sess.router = router<br/>sess.rpc = rpc"]
    
    Return["Return Session"]
    
    Start --> CheckNodes
    CheckNodes -->|Yes| DefaultNode
    CheckNodes -->|No| BuildRegistry
    DefaultNode --> BuildRegistry
    
    BuildRegistry --> IterateNodes
    IterateNodes --> IsLocal
    
    IsLocal -->|Yes| CreateWorker
    CreateWorker --> StartRPC
    StartRPC -->|Yes| LaunchServer
    StartRPC -->|No| BuildScheduler
    LaunchServer --> BuildScheduler
    
    IsLocal -->|No| BuildScheduler
    
    BuildScheduler --> CreateRouter
    CreateRouter --> InitSession
    InitSession --> WireNetworking
    WireNetworking --> Return
```

### Zero-Argument Initialization

When called without arguments, `init()` creates a single local node with RPC enabled:

```python
# Zero-arg initialization
sess = nanoray.init()
```

This automatically creates a node configuration equivalent to:

```python
nodes = {
    platform.node(): NodeConfig(rpc=True)
}
```

The RPC server binds to an ephemeral port (port 0), making this suitable for single-machine development.

**Sources:** [nanorlhf/nanoray/api/initialization.py:53-178](), [nanorlhf/nanoray/api/initialization.py:107-109]()

---

## Local and Remote Worker Architecture

### Worker Creation Strategy

The initialization process distinguishes between **local nodes** and **remote nodes** based on the `host` field in `NodeConfig`:

- **Local nodes**: `host` is `"127.0.0.1"` or `"localhost"`
- **Remote nodes**: `host` is any other address, or the node has a pre-existing RPC endpoint

For local nodes, the runtime creates:
1. An `ObjectStore` instance for managing serialized objects
2. A `Worker` instance bound to that store
3. Optionally, an `RpcServer` for remote access

For remote nodes, the runtime creates:
1. A `RemoteWorkerProxy` that communicates via `RpcClient`

### Architecture Diagram

```mermaid
graph TB
    subgraph "Driver Process"
        Session["Session"]
        Scheduler["Scheduler"]
        RpcClient["RpcClient"]
        Router["Router"]
        
        Session --> Scheduler
        Session --> RpcClient
        Session --> Router
    end
    
    subgraph "Local Node A (127.0.0.1)"
        ObjectStoreA["ObjectStore('A')"]
        WorkerA["Worker(store)"]
        RpcServerA["RpcServer<br/>(port 9200)"]
        
        WorkerA --> ObjectStoreA
        RpcServerA --> WorkerA
    end
    
    subgraph "Local Node B (127.0.0.1)"
        ObjectStoreB["ObjectStore('B')"]
        WorkerB["Worker(store)"]
        RpcServerB["RpcServer<br/>(port 9201)"]
        
        WorkerB --> ObjectStoreB
        RpcServerB --> WorkerB
    end
    
    subgraph "Scheduler Node Map"
        LocalWorkerRef["Local Worker:<br/>Direct reference"]
        RemoteProxyA["RemoteWorkerProxy('A')"]
        RemoteProxyB["RemoteWorkerProxy('B')"]
    end
    
    Scheduler --> LocalWorkerRef
    Scheduler --> RemoteProxyA
    Scheduler --> RemoteProxyB
    
    RpcClient -.->|"HTTP POST /execute"| RpcServerA
    RpcClient -.->|"HTTP POST /execute"| RpcServerB
    
    RemoteProxyA --> RpcClient
    RemoteProxyB --> RpcClient
```

### Local Worker with RPC Server

When a local node has `rpc=True`, the initialization spawns an RPC server in a daemon thread:

```python
if cfg.rpc:
    port = cfg.port if cfg.port is not None else 0
    rpc_server = RpcServer(nid, worker, host=cfg.host, port=port, token=cfg.token)
    thread = threading.Thread(target=rpc_server.start, name=f"rpcd-{nid}", daemon=True)
    thread.start()
    SERVERS[nid] = rpc_server
    SERVER_THREADS[nid] = thread
```

The runtime then waits up to 2 seconds for the HTTP server to bind, retrieves the actual port, and registers the endpoint in the `NodeRegistry`:

```python
actual_port: Optional[int] = None
for _ in range(200):  # ~2s total
    httpd = getattr(rpc_server, "_httpd", None)
    if httpd is not None:
        actual_port = int(getattr(httpd, "server_port"))
        break
    time.sleep(0.01)

registry.register(nid, f"http://{cfg.host}:{actual_port}", token=cfg.token)
```

### WorkerLike Abstraction

The scheduler operates on a `WorkerLike` protocol, which both `Worker` and `RemoteWorkerProxy` satisfy:

```python
class WorkerLike(Protocol):
    def execute_task(self, task: Task) -> ObjectRef: ...
```

This abstraction allows the scheduler to treat local and remote execution uniformly. When a local node has RPC enabled, the scheduler uses a `RemoteWorkerProxy` even for local communication, ensuring consistent behavior across all nodes.

**Sources:** [nanorlhf/nanoray/api/initialization.py:119-165](), [nanorlhf/nanoray/scheduler/scheduler.py:24-35]()

---

## RPC Architecture and Networking

### NodeRegistry and Address Resolution

The `NodeRegistry` maintains a mapping from node IDs to HTTP endpoints and authentication tokens:

```python
registry = NodeRegistry()
# ...
registry.register(nid, f"http://{cfg.host}:{actual_port}", token=cfg.token)
```

This registry is shared with the `RpcClient` and `Router` to enable address resolution for remote calls.

### RpcServer and RpcClient

The **RpcServer** is a lightweight HTTP server that exposes a JSON-RPC interface for task execution. It runs in a background thread and delegates execution to a local `Worker`.

The **RpcClient** sends HTTP POST requests to remote RpcServers. It uses the `NodeRegistry` to look up endpoint URLs and authentication tokens.

### Communication Flow

```mermaid
sequenceDiagram
    participant Driver as "Driver Process"
    participant Scheduler as "Scheduler"
    participant Proxy as "RemoteWorkerProxy"
    participant RpcClient as "RpcClient"
    participant Registry as "NodeRegistry"
    participant RpcServer as "RpcServer (Node A)"
    participant Worker as "Worker"
    
    Driver->>Scheduler: "submit(task)"
    Scheduler->>Scheduler: "Select node A"
    Scheduler->>Proxy: "execute_task(task)"
    Proxy->>RpcClient: "call('execute', task_dict)"
    RpcClient->>Registry: "get_endpoint('A')"
    Registry-->>RpcClient: "http://127.0.0.1:9200, token"
    RpcClient->>RpcServer: "POST /rpc<br/>{'method': 'execute', 'params': {...}}"
    RpcServer->>Worker: "execute_task(task)"
    Worker-->>RpcServer: "ObjectRef"
    RpcServer-->>RpcClient: "{'result': {'type': 'ObjectRef', ...}}"
    RpcClient-->>Proxy: "ObjectRef"
    Proxy-->>Scheduler: "ObjectRef"
    Scheduler-->>Driver: "ObjectRef"
```

### Token-Based Authentication

When a `token` is specified in `NodeConfig`, the RpcServer validates the `Authorization: Bearer <token>` header on incoming requests. The RpcClient automatically includes this header when making calls to authenticated nodes.

**Sources:** [nanorlhf/nanoray/api/initialization.py:147-148](), [nanorlhf/nanoray/network/router.py]() (referenced), [nanorlhf/nanoray/network/rpc_client.py:1-13](), [nanorlhf/nanoray/network/rpc_server.py:1-14]()

---

## Resource Management and Scheduler Integration

### Capacity Dictionary Construction

For each node, the initialization builds a capacity dictionary that describes the node's total resources:

```python
cap = {
    "cpus": cfg.cpus,
    "gpus": cfg.gpus,
    "resources": cfg.resources or {},
}
```

This capacity is passed to the `Scheduler`, which creates a `NodeState` object for tracking resource usage:

```python
for nid, (worker, cap) in nodes.items():
    self.workers[nid] = worker
    self.state[nid] = NodeState(
        total_cpus=cap.get("cpus", 1.0),
        total_gpus=cap.get("gpus", 0.0),
        total_custom=cap.get("resources", {}),
    )
```

### NodeState Tracking

The `NodeState` class maintains three levels of resource accounting:
- **Total**: The node's advertised capacity
- **Used**: Resources currently allocated to running tasks
- **Reserved**: Resources pre-allocated by placement groups

When a task is submitted, the scheduler checks if the node can accommodate it:

```python
def can_run(self, task: Task) -> bool:
    return self.can_run_req(task.num_cpus, task.num_gpus, task.resources)

def can_run_req(self, cpus: float, gpus: float, resources: Optional[Dict[str, float]]) -> bool:
    if self.used_cpus + self.reserved_cpus + float(cpus) > self.total_cpus:
        return False
    if self.used_gpus + self.reserved_gpus + float(gpus) > self.total_gpus:
        return False
    # ... custom resource checks
```

**Sources:** [nanorlhf/nanoray/api/initialization.py:150-165](), [nanorlhf/nanoray/scheduler/scheduler.py:76-93](), [nanorlhf/nanoray/scheduler/node_state.py:43-78]()

---

## Usage Examples

### Single Local Node with RPC

```python
import nanoray

# Single local node with RPC server on port 9200
config = {
    "node-A": nanoray.NodeConfig(
        rpc=True,
        host="127.0.0.1",
        port=9200,
        cpus=4.0,
        gpus=1.0,
        token="secret123"
    )
}

sess = nanoray.init(config, default_node_id="node-A")

# Use the session...
nanoray.shutdown()
```

### Multi-Node Cluster Setup

```python
import nanoray
from nanoray import NodeConfig

# Two local nodes with different resources
nodes = {
    "cpu-node": NodeConfig(
        rpc=True,
        host="127.0.0.1",
        port=9200,
        cpus=8.0,
        gpus=0.0,
    ),
    "gpu-node": NodeConfig(
        rpc=True,
        host="127.0.0.1",
        port=9201,
        cpus=4.0,
        gpus=2.0,
    ),
}

sess = nanoray.init(nodes, default_node_id="cpu-node")
```

### Custom Resource Specification

```python
import nanoray

config = {
    "memory-node": nanoray.NodeConfig(
        rpc=True,
        cpus=2.0,
        gpus=0.0,
        resources={
            "ram_gb": 32.0,
            "disk_tb": 2.0,
            "special_hardware": 1.0,
        }
    )
}

sess = nanoray.init(config)
```

**Sources:** [tests/nanoray/pg_test.py:18-25]()

---

## Shutdown and Cleanup

### The shutdown() Function

The `shutdown()` function performs best-effort cleanup of all resources allocated during initialization:

```python
def shutdown():
    """
    Shutdown the nanoray runtime, including RPC servers and local workers.
    
    1) Cleans up the global session, including placement groups and local workers.
    2) Stops any RPC servers that were started during `init()`.
    """
```

### Cleanup Process

```mermaid
flowchart TD
    Start["nanoray.shutdown()"]
    
    GetSession["Get GLOBAL_SESSION"]
    HasSession{"Session exists?"}
    
    CleanupPGs["For each placement group:<br/>remove_placement_group(pg_id)"]
    ShutdownWorkers["For each local worker:<br/>worker.shutdown()"]
    ClearSession["GLOBAL_SESSION = None"]
    
    StopServers["For each RpcServer in SERVERS:<br/>srv.stop()"]
    ClearGlobals["SERVERS.clear()<br/>SERVER_THREADS.clear()"]
    
    End["Cleanup complete"]
    
    Start --> GetSession
    GetSession --> HasSession
    
    HasSession -->|Yes| CleanupPGs
    HasSession -->|No| StopServers
    
    CleanupPGs --> ShutdownWorkers
    ShutdownWorkers --> ClearSession
    ClearSession --> StopServers
    
    StopServers --> ClearGlobals
    ClearGlobals --> End
```

The cleanup operates in two phases:

1. **Session cleanup**: Releases placement group reservations and shuts down local workers
2. **Server cleanup**: Stops all RpcServer threads and clears global state

All cleanup operations are wrapped in try-except blocks to ensure partial cleanup can succeed even if individual operations fail.

**Sources:** [nanorlhf/nanoray/api/initialization.py:180-222]()

---

## Global State Management

The initialization module maintains global state for managing server lifecycles:

```python
SERVERS: Dict[str, RpcServer] = {}
SERVER_THREADS: Dict[str, threading.Thread] = {}
```

These dictionaries map node IDs to their corresponding RpcServer instances and daemon threads. The `shutdown()` function uses these mappings to stop all servers gracefully.

**Note**: Because these are module-level globals, only one nanoray runtime can exist per Python process. Calling `init()` multiple times without calling `shutdown()` will leak resources.

**Sources:** [nanorlhf/nanoray/api/initialization.py:48-51]()

---

# Page: Session and Remote Execution

# Session and Remote Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nanorlhf/nanoray/api/remote.py](nanorlhf/nanoray/api/remote.py)
- [nanorlhf/nanoray/api/session.py](nanorlhf/nanoray/api/session.py)
- [nanorlhf/nanoray/core/object_store.py](nanorlhf/nanoray/core/object_store.py)
- [nanorlhf/nanoray/network/proxy.py](nanorlhf/nanoray/network/proxy.py)
- [nanorlhf/nanoray/network/rpc_client.py](nanorlhf/nanoray/network/rpc_client.py)
- [nanorlhf/nanoray/network/rpc_server.py](nanorlhf/nanoray/network/rpc_server.py)
- [nanorlhf/nanoray/runtime/worker.py](nanorlhf/nanoray/runtime/worker.py)
- [tests/nanoray/tp_test.py](tests/nanoray/tp_test.py)

</details>



**Purpose and Scope**: This page covers the `Session` class and the `@remote` decorator in nanoray, which provide the driver-side API for distributed execution. The `Session` manages task submission, object storage, and remote execution coordination across local and remote workers. For initialization details including `RpcServer`/`RpcClient` setup, see [Runtime Initialization](#3.1). For scheduling policies and placement groups, see [Task Scheduling and Placement Groups](#3.3).

---

## Core Components Overview

The Session and remote execution system consists of five interconnected components that enable distributed computation:

```mermaid
graph TB
    Session["Session<br/>nanoray/api/session.py<br/>• scheduler: Scheduler<br/>• workers: Dict[node_id, WorkerLike]<br/>• router: Router<br/>• rpc: RpcClient"]
    
    Remote["@remote decorator<br/>nanoray/api/remote.py<br/>• RemoteFunction<br/>• ActorClass"]
    
    ObjectStore["ObjectStore<br/>nanoray/core/object_store.py<br/>• store: Dict[object_id, value]<br/>• put()/get() operations"]
    
    ObjectRef["ObjectRef<br/>nanoray/core/object_ref.py<br/>• object_id: str<br/>• owner_node_id: str<br/>• size_bytes: Optional[int]"]
    
    Worker["Worker<br/>nanoray/runtime/worker.py<br/>• store: ObjectStore<br/>• actors: ActorRuntime<br/>• execute_task()"]
    
    Remote -->|"creates Task"| Session
    Session -->|"submits to scheduler"| Worker
    Worker -->|"stores result in"| ObjectStore
    ObjectStore -->|"returns"| ObjectRef
    Session -->|"get() retrieves via"| ObjectRef
    ObjectRef -->|"references object in"| ObjectStore
```

**Session Component Relationships Diagram**

Sources: [nanorlhf/nanoray/api/session.py:14-68](), [nanorlhf/nanoray/api/remote.py:1-326](), [nanorlhf/nanoray/core/object_store.py:9-42](), [nanorlhf/nanoray/core/object_ref.py](), [nanorlhf/nanoray/runtime/worker.py:19-25]()

---

## Session Class

The `Session` class [nanorlhf/nanoray/api/session.py:14-106]() is the central runtime coordinator that owns a `Scheduler` and provides driver-side utilities for task submission, object storage, and distributed execution.

### Key Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `scheduler` | `Scheduler` | Task scheduler instance managing worker queues |
| `workers` | `Dict[str, WorkerLike]` | All workers (local + remote proxies) |
| `local_workers` | `Dict[str, WorkerLike]` | Only local workers exposing `.store` |
| `default_node_id` | `str` | Default node for `put()` operations |
| `driver_store` | `Optional[ObjectStore]` | Fallback cache for remote-only setups |
| `router` | `Optional[Router]` | Routes object requests to owner nodes |
| `rpc` | `Optional[RpcClient]` | RPC client for remote object transfer |
| `aliases` | `Dict[str, str]` | Maps remote object_id → local cached object_id |

### Global Session API

The module provides convenience functions that operate on a global session singleton:

```mermaid
graph LR
    init_session["init_session(policy, nodes)<br/>nanoray/api/session.py:375-412"]
    get_session["get_session()<br/>nanoray/api/session.py:415-430"]
    convenience["Convenience Functions<br/>• put(value)<br/>• get(ref)<br/>• submit(task)<br/>• drain()"]
    
    init_session -->|"creates and stores"| GLOBAL_SESSION["GLOBAL_SESSION<br/>module variable"]
    GLOBAL_SESSION -->|"retrieved by"| get_session
    get_session -->|"used by"| convenience
```

**Global Session API Flow**

The global session pattern [nanorlhf/nanoray/api/session.py:372-533]() allows users to call `nanoray.put()`, `nanoray.get()`, etc., without explicitly passing a session object.

Sources: [nanorlhf/nanoray/api/session.py:14-106](), [nanorlhf/nanoray/api/session.py:372-533]()

---

## ObjectRef and Object Storage

### ObjectRef Structure

An `ObjectRef` is a lightweight handle that identifies where an object is stored:

| Field | Type | Description |
|-------|------|-------------|
| `object_id` | `str` | Unique identifier (e.g., `"obj-a3f2b1c8"`) |
| `owner_node_id` | `str` | Node that originally created the object |
| `size_bytes` | `Optional[int]` | Serialized size if known |

### ObjectStore

Each worker maintains an `ObjectStore` [nanorlhf/nanoray/core/object_store.py:9-54]() that maps object IDs to in-memory values:

```mermaid
graph TB
    subgraph "ObjectStore (node_id='A')"
        store["store: Dict[str, Any]<br/>{'obj-abc123': 42,<br/>'obj-def456': [1,2,3],<br/>'obj-ghi789': Future(...)}"]
        sizes["sizes: Dict[str, int]<br/>{'obj-abc123': 64}"]
    end
    
    put["put(value)<br/>• Generate object_id<br/>• Store in dict<br/>• Return ObjectRef"]
    
    get["get(ref)<br/>• Lookup by object_id<br/>• Resolve Future if needed<br/>• Return value"]
    
    put_bytes["put_bytes(payload)<br/>• Deserialize with loads()<br/>• Store value<br/>• Record size"]
    
    get_bytes["get_bytes(object_id)<br/>• Serialize with dumps()<br/>• Record size<br/>• Return bytes"]
    
    put --> store
    get --> store
    put_bytes --> store
    get_bytes --> store
```

**ObjectStore Operations**

The store supports both direct value operations (`put`/`get`) and serialized operations (`put_bytes`/`get_bytes`) for RPC transfer [nanorlhf/nanoray/core/object_store.py:90-254]().

### Future Support

The store accepts `Future` objects via `put_future()` [nanorlhf/nanoray/core/object_store.py:119-149](), enabling asynchronous task execution. The future is resolved lazily on the first access, and the result replaces the future in storage.

Sources: [nanorlhf/nanoray/core/object_store.py:9-254](), [nanorlhf/nanoray/api/session.py:180-205]()

---

## Remote Functions

The `@remote` decorator [nanorlhf/nanoray/api/remote.py:307-326]() transforms functions into remotely-executable tasks.

### RemoteFunction Class

```mermaid
graph TB
    decorator["@remote<br/>or @remote(num_cpus=2)"]
    
    RemoteFunction["RemoteFunction<br/>nanoray/api/remote.py:209-224<br/>• fn: Callable<br/>• num_cpus: float<br/>• num_gpus: float<br/>• resources: Dict<br/>• placement_group<br/>• bundle_index<br/>• pinned_node_id<br/>• runtime_env"]
    
    options["options(**kwargs)<br/>Returns new RemoteFunction<br/>with updated settings"]
    
    remote_call["remote(*args, **kwargs)<br/>• Create Task.from_call()<br/>• Submit to session<br/>• Return Optional[ObjectRef]"]
    
    decorator -->|"wraps function"| RemoteFunction
    RemoteFunction --> options
    RemoteFunction --> remote_call
```

**RemoteFunction Structure**

### Usage Pattern

```python
# Define remote function
@nanoray.remote(num_cpus=1.0)
def compute(x, y):
    return x + y

# Invoke with .remote()
ref = compute.remote(10, 20)  # Returns ObjectRef or None
refs = nanoray.drain()         # Advance scheduler
result = nanoray.get(refs[-1]) # result = 30
```

### Task Creation

When `.remote()` is called, `RemoteFunction` creates a `Task` object [nanorlhf/nanoray/api/remote.py:265-304]() via `Task.from_call()` with resource requirements and placement constraints, then submits it to the session's scheduler.

Sources: [nanorlhf/nanoray/api/remote.py:209-305](), [nanorlhf/nanoray/api/remote.py:307-326]()

---

## Remote Actors

Actors are stateful objects that persist across multiple method invocations. The `@remote` decorator applied to a class creates an `ActorClass`.

### Actor Lifecycle

```mermaid
sequenceDiagram
    participant Driver as "Driver<br/>(Session)"
    participant ActorClass as "ActorClass"
    participant Worker as "Worker"
    participant ActorRuntime as "ActorRuntime"
    participant ObjectStore as "ObjectStore"
    
    Note over Driver,ObjectStore: Actor Creation
    Driver->>ActorClass: MyClass.remote(init_args)
    ActorClass->>Driver: submit Task(kind='actor_create')
    Driver->>Worker: execute_task(task)
    Worker->>ActorRuntime: create(cls, init_args, init_kwargs)
    ActorRuntime->>ActorRuntime: Instantiate cls(*args, **kwargs)<br/>in ThreadPoolExecutor
    ActorRuntime-->>Worker: (actor_id, ready_future)
    Worker->>ObjectStore: put_future(ready_future)
    ObjectStore-->>Worker: ObjectRef
    Worker-->>Driver: ObjectRef
    
    Note over Driver,ObjectStore: Resolve ActorRef
    Driver->>Driver: drain() materializes ref
    Driver->>ObjectStore: get(ref)
    ObjectStore-->>Driver: ActorRef(actor_id, owner_node_id)
    
    Note over Driver,ObjectStore: Method Invocation
    Driver->>Driver: actor.method_name.remote(args)
    Driver->>Worker: submit Task(kind='actor_call')
    Worker->>ActorRuntime: call(actor_id, method, args)
    ActorRuntime->>ActorRuntime: actor.method(*args)
    ActorRuntime-->>Worker: result Future
    Worker->>ObjectStore: put_future(result)
    ObjectStore-->>Worker: ObjectRef
    Worker-->>Driver: ObjectRef
```

**Actor Lifecycle Diagram**

### ActorClass, ActorRef, ActorMethod

The actor system consists of three key classes [nanorlhf/nanoray/api/remote.py:14-207]():

| Class | Purpose | Key Methods |
|-------|---------|-------------|
| `ActorClass` | Actor blueprint with resource specs | `options()`, `remote()` to create instances |
| `ActorRef` | Handle to a remote actor instance | `__getattr__()` returns `ActorMethod` |
| `ActorMethod` | Bound method on a remote actor | `options()`, `remote()` to invoke |

### Example Usage

```python
# Define actor class
@nanoray.remote(num_gpus=1.0)
class Counter:
    def __init__(self, start=0):
        self.count = start
    
    def increment(self):
        self.count += 1
        return self.count

# Create actor
actor_ref = Counter.remote(start=10)
actor = nanoray.get(actor_ref)  # ActorRef

# Invoke methods
ref1 = actor.increment.remote()
ref2 = actor.increment.remote()
results = nanoray.get([ref1, ref2])  # [11, 12]
```

### Actor Concurrency

The `max_concurrency` parameter [nanorlhf/nanoray/api/remote.py:39]() controls how many concurrent method calls an actor can handle. The `ActorRuntime` [nanorlhf/nanoray/runtime/worker.py:24]() manages a `ThreadPoolExecutor` per concurrency level to serialize or parallelize method invocations.

Sources: [nanorlhf/nanoray/api/remote.py:14-207](), [nanorlhf/nanoray/runtime/worker.py:47-93]()

---

## put/get Operations

### put: Storing Objects

The `Session.put()` method [nanorlhf/nanoray/api/session.py:180-204]() stores a Python object and returns an `ObjectRef`:

```mermaid
graph TB
    put_call["session.put(value, node_id=None)"]
    
    has_local{"Has local workers?"}
    
    local_path["Store in local worker:<br/>1. Choose node_id or default<br/>2. worker.store.put(value)<br/>3. Return ObjectRef"]
    
    driver_path["Store in driver cache:<br/>1. driver_store.put(value)<br/>2. Return ObjectRef"]
    
    put_call --> has_local
    has_local -->|Yes| local_path
    has_local -->|No| driver_path
```

**put() Logic Flow**

### get: Retrieving Objects

The `Session.get()` method [nanorlhf/nanoray/api/session.py:206-322]() retrieves objects with a sophisticated multi-stage lookup:

```mermaid
graph TB
    get_call["session.get(ref)"]
    
    ref_none{"ref is None?"}
    drain1["drain() once<br/>Use most recent ref"]
    
    alias_check["1. Check alias cache"]
    alias_hit{"Found?"}
    
    owner_check["2. Owner-first lookup<br/>(if owner is local)"]
    owner_hit{"Found?"}
    
    scan_check["3. Scan all local workers"]
    scan_hit{"Found?"}
    
    drain_loop["4. drain() in loop<br/>until no progress"]
    drain_hit{"Found?"}
    
    remote_check{"router && rpc<br/>configured?"}
    remote_fetch["5. Remote fetch:<br/>• router.route_object(ref)<br/>• rpc.get_object(owner, oid)<br/>• cache_store.put_bytes(payload)<br/>• Record alias"]
    
    return_value["Return value"]
    error["RuntimeError:<br/>Object not found"]
    
    get_call --> ref_none
    ref_none -->|Yes| drain1
    ref_none -->|No| alias_check
    drain1 --> alias_check
    
    alias_check --> alias_hit
    alias_hit -->|Yes| return_value
    alias_hit -->|No| owner_check
    
    owner_check --> owner_hit
    owner_hit -->|Yes| return_value
    owner_hit -->|No| scan_check
    
    scan_check --> scan_hit
    scan_hit -->|Yes| return_value
    scan_hit -->|No| drain_loop
    
    drain_loop --> drain_hit
    drain_hit -->|Yes| return_value
    drain_hit -->|No| remote_check
    
    remote_check -->|Yes| remote_fetch
    remote_check -->|No| error
    remote_fetch --> return_value
```

**get() Lookup Order Diagram**

### Alias Cache

The `aliases` dictionary [nanorlhf/nanoray/api/session.py:105]() maps remote object IDs to local cached IDs. After fetching an object via RPC, the session stores it locally with a new ID and records the mapping to avoid redundant network transfers [nanorlhf/nanoray/api/session.py:284-292]().

### Batch get

The `get()` method accepts a list of `ObjectRef`s [nanorlhf/nanoray/api/session.py:299-322]() and returns a list of values, automatically draining until all refs are resolved.

Sources: [nanorlhf/nanoray/api/session.py:180-322]()

---

## submit/drain Workflow

The nanoray scheduler uses an **enqueue-only** submission model [nanorlhf/nanoray/api/session.py:119-164](), separating task submission from execution.

### Submission Model

```mermaid
graph LR
    subgraph "Driver Loop"
        A["Build tasks"]
        B["session.submit(task)<br/>Returns None"]
        C["session.drain()<br/>Returns List[ObjectRef]"]
        D["session.get(refs)"]
    end
    
    A --> B
    B -->|"Enqueue"| B
    B --> C
    C --> D
    D --> A
```

**Enqueue-Only Workflow**

### submit()

The `Session.submit()` method [nanorlhf/nanoray/api/session.py:119-164]() enqueues a task without blocking:

```python
# Enqueue multiple tasks
session.submit(Task.from_call(fn1, args=(1,)))
session.submit(Task.from_call(fn2, args=(2,)))
session.submit(Task.from_call(fn3, args=(3,)))

# Then drain to execute
refs = session.drain()
```

### Blocking Mode

If `blocking=True` is passed [nanorlhf/nanoray/api/session.py:143-162](), `submit()` will drain until the task produces a result and call `get()` on it before returning.

### drain()

The `Session.drain()` method [nanorlhf/nanoray/api/session.py:166-178]() delegates to `Scheduler.drain()`, which repeatedly:
1. Selects a pending task
2. Finds a worker with sufficient resources
3. Calls `worker.execute_task(task)`
4. Collects produced `ObjectRef`s

The process continues until no tasks can progress (resource constraints, empty queue, etc.).

Sources: [nanorlhf/nanoray/api/session.py:119-178]()

---

## Multi-Node Communication

When workers are distributed across multiple nodes, nanoray uses HTTP JSON RPC for communication.

### RPC Architecture

```mermaid
graph TB
    subgraph "Node A (Driver)"
        SessionA["Session<br/>• rpc: RpcClient<br/>• router: Router"]
        WorkerA["Worker<br/>+ ObjectStore A"]
    end
    
    subgraph "Node B (Remote)"
        RpcServerB["RpcServer<br/>host:port 8000<br/>• /rpc/get_object<br/>• /rpc/execute_task"]
        WorkerB["Worker<br/>+ ObjectStore B"]
    end
    
    subgraph "Node C (Remote)"
        RpcServerC["RpcServer<br/>host:port 8001<br/>• /rpc/get_object<br/>• /rpc/execute_task"]
        WorkerC["Worker<br/>+ ObjectStore C"]
    end
    
    SessionA -->|"HTTP POST<br/>JSON + base64"| RpcServerB
    SessionA -->|"HTTP POST<br/>JSON + base64"| RpcServerC
    
    RpcServerB --> WorkerB
    RpcServerC --> WorkerC
```

**Multi-Node RPC Architecture**

### RPC Endpoints

The `RpcServer` [nanorlhf/nanoray/network/rpc_server.py:38-351]() exposes two endpoints:

| Endpoint | Request | Response |
|----------|---------|----------|
| `POST /rpc/get_object` | `{"object_id": str}` | `{"ok": true, "payload_b64": "..."}` |
| `POST /rpc/execute_task` | `{"task_b64": "..."}` | `{"ok": true, "ref": {...}}` |

### RpcClient

The `RpcClient` [nanorlhf/nanoray/network/rpc_client.py:13-138]() provides methods to invoke these endpoints:

```python
# Fetch object from remote node
payload = rpc.get_object(node_id="B", object_id="obj-abc123")

# Execute task on remote node
ref = rpc.execute_task(node_id="C", task=task_obj)
```

### RemoteWorkerProxy

For remote nodes, the session uses `RemoteWorkerProxy` [nanorlhf/nanoray/network/proxy.py:6-33]() instead of direct `Worker` instances. The proxy implements the `WorkerLike` protocol by forwarding `execute_task()` calls via RPC:

```python
class RemoteWorkerProxy:
    def __init__(self, node_id: str, rpc: RpcClient):
        self.node_id = node_id
        self.rpc = rpc
    
    def execute_task(self, task: Task) -> ObjectRef:
        return self.rpc.execute_task(self.node_id, task)
```

### Authentication

The RPC server supports optional bearer token authentication [nanorlhf/nanoray/network/rpc_server.py:75](). If a token is configured, clients must include `Authorization: Bearer <token>` in request headers [nanorlhf/nanoray/network/rpc_client.py:54]().

Sources: [nanorlhf/nanoray/network/rpc_server.py:38-351](), [nanorlhf/nanoray/network/rpc_client.py:13-138](), [nanorlhf/nanoray/network/proxy.py:6-33]()

---

## Complete Example: Multi-Node Actor Execution

The following example from the test suite [tests/nanoray/tp_test.py:1-141]() demonstrates the full workflow:

```python
import nanoray

# 1. Initialize with 8 remote nodes
config = {
    f"rpc-node-{i}": nanoray.NodeConfig(cpus=2.0, rpc=True, port=8100+i)
    for i in range(1, 9)
}
nanoray.init(config, default_node_id="rpc-node-1")

# 2. Define remote actor
@nanoray.remote
class TPShard:
    def __init__(self, rank: int, world_size: int):
        self.rank = rank
        self.weights = np.full((8, 8), rank + 1)
    
    def forward(self, inputs: List[float]) -> List[float]:
        x = np.asarray(inputs)
        return (x + self.weights.sum(axis=0)).tolist()

# 3. Create actors on specific nodes
actor_refs = []
for rank, node_id in enumerate(config.keys()):
    actor_refs.append(
        TPShard.options(pinned_node_id=node_id).remote(
            rank=rank, world_size=8
        )
    )

# 4. Get ActorRefs
actors = [nanoray.get(ref) for ref in actor_refs]

# 5. Invoke methods
batch = [0.1 * i for i in range(8)]
refs = [actor.forward.remote(batch) for actor in actors]
partials = nanoray.get(refs)

# 6. Combine results
combined = np.sum([np.array(p) for p in partials], axis=0)
```

This example demonstrates:
- Multi-node initialization with RPC
- Actor creation with node pinning
- Parallel method invocation across nodes
- Batch result retrieval

Sources: [tests/nanoray/tp_test.py:39-140]()

---

# Page: Task Scheduling and Placement Groups

# Task Scheduling and Placement Groups

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nanorlhf/nanoray/__init__.py](nanorlhf/nanoray/__init__.py)
- [nanorlhf/nanoray/api/initialization.py](nanorlhf/nanoray/api/initialization.py)
- [nanorlhf/nanoray/core/task.py](nanorlhf/nanoray/core/task.py)
- [nanorlhf/nanoray/scheduler/node_state.py](nanorlhf/nanoray/scheduler/node_state.py)
- [nanorlhf/nanoray/scheduler/scheduler.py](nanorlhf/nanoray/scheduler/scheduler.py)
- [tests/nanoray/pg_test.py](tests/nanoray/pg_test.py)

</details>



This document explains how nanoray's scheduler places tasks on distributed nodes, manages resource allocation (CPUs, GPUs, custom resources), and implements placement groups for co-locating or distributing related actors and tasks.

For information about initializing the runtime and configuring nodes, see [Runtime Initialization](#3.1). For details on creating remote functions and actors that submit tasks to the scheduler, see [Session and Remote Execution](#3.2).

## Scheduler Architecture

The `Scheduler` class is the core component that decides **where** (which node) and **when** (immediate or queued) to execute each task. It maintains a queue of pending tasks and attempts to place them based on node resource availability and placement group constraints.

**Scheduler Workflow**

```mermaid
graph TB
    Task["Task<br/>(num_cpus, num_gpus, resources)"]
    Submit["Scheduler.submit()"]
    Eligible["eligible_nodes()"]
    Policy["SchedulingPolicy.select()"]
    Queue["Task Queue<br/>(heapq)"]
    Execute["Worker.execute_task()"]
    Drain["Scheduler.drain()"]
    
    Task --> Submit
    Submit --> Eligible
    Eligible -->|"No eligible nodes"| Queue
    Eligible -->|"Found candidates"| Policy
    Policy --> Execute
    Execute --> Return["ObjectRef"]
    Queue --> Drain
    Drain --> Eligible
    
    subgraph "Node Selection"
        Eligible
        Policy
    end
    
    subgraph "Deferred Execution"
        Queue
        Drain
    end
```

**Sources:** [nanorlhf/nanoray/scheduler/scheduler.py:37-379]()

### Core Components

| Component | Type | Purpose |
|-----------|------|---------|
| `Scheduler` | Class | Coordinates task placement across nodes |
| `NodeState` | Class | Tracks resource usage and availability per node |
| `SchedulingPolicy` | Protocol | Defines node selection strategy (e.g., RoundRobin, FIFO) |
| `WorkerLike` | Protocol | Minimal interface for executing tasks (local or remote) |

**Sources:** [nanorlhf/nanoray/scheduler/scheduler.py:24-76]()

### Initialization

The scheduler is created during `nanoray.init()` with a map of node IDs to `(WorkerLike, capacity)` tuples:

```python
# From nanoray/api/initialization.py
sched_nodes: Dict[str, Tuple[WorkerLike, Dict[str, Any]]] = {}

for nid, cfg in nodes.items():
    cap = {
        "cpus": cfg.cpus,
        "gpus": cfg.gpus,
        "resources": cfg.resources or {},
    }
    # Create Worker or RemoteWorkerProxy
    sched_nodes[nid] = (worker, cap)

sess = init_session(policy=pol, nodes=sched_nodes, ...)
```

The scheduler initializes a `NodeState` for each node to track resource consumption:

```python
# From scheduler.py:82-93
for nid, (worker, cap) in nodes.items():
    self.workers[nid] = worker
    self.state[nid] = NodeState(
        total_cpus=cap.get("cpus", 1.0),
        total_gpus=cap.get("gpus", 0.0),
        total_custom=cap.get("resources", {}),
    )
```

**Sources:** [nanorlhf/nanoray/api/initialization.py:113-166](), [nanorlhf/nanoray/scheduler/scheduler.py:76-100]()

## Resource Management

Each node tracks three categories of resources: **CPUs**, **GPUs**, and **custom resources** (e.g., `{"ram_gb": 16.0, "special_device": 1.0}`). Resources are managed through the `NodeState` class.

### NodeState Tracking

The `NodeState` class maintains total, used, and reserved resource counts:

```python
@dataclass
class NodeState:
    total_cpus: float = 1.0
    total_gpus: float = 0.0
    total_custom: Dict[str, float] = field(default_factory=dict)
    
    used_cpus: float = 0.0
    used_gpus: float = 0.0
    used_custom: Dict[str, float] = field(default_factory=dict)
    
    reserved_cpus: float = 0.0
    reserved_gpus: float = 0.0
    reserved_custom: Dict[str, float] = field(default_factory=dict)
```

**Sources:** [nanorlhf/nanoray/scheduler/node_state.py:8-20]()

### Resource States

| State | Purpose | When Updated |
|-------|---------|--------------|
| `used_*` | Currently allocated to running tasks | `allocate()` / `release()` |
| `reserved_*` | Pre-allocated for placement groups | `reserve_bundle()` / `release_bundle()` |
| `total_*` | Static node capacity | Set during initialization |

**Available capacity** = `total - used - reserved`

**Sources:** [nanorlhf/nanoray/scheduler/node_state.py:1-161]()

### Resource Checking Flow

```mermaid
graph LR
    Check["can_run_req(cpus, gpus, resources)"]
    CPU["used_cpus + reserved_cpus + cpus ≤ total_cpus?"]
    GPU["used_gpus + reserved_gpus + gpus ≤ total_gpus?"]
    Custom["_fit_custom_with_base()"]
    Result["bool"]
    
    Check --> CPU
    CPU -->|"Yes"| GPU
    GPU -->|"Yes"| Custom
    CPU -->|"No"| Fail["False"]
    GPU -->|"No"| Fail
    Custom -->|"All fit"| Result
    Custom -->|"Over capacity"| Fail
```

**Sources:** [nanorlhf/nanoray/scheduler/node_state.py:22-66]()

### Task Resource Requirements

Tasks specify resource requirements through attributes on the `Task` dataclass:

```python
@dataclass(frozen=True)
class Task:
    num_cpus: float = 1.0
    num_gpus: float = 0.0
    resources: Optional[Dict[str, float]] = None
    
    # Placement group affinity
    placement_group_id: Optional[str] = None
    bundle_index: Optional[int] = None
```

**Sources:** [nanorlhf/nanoray/core/task.py:10-66]()

## Task Queuing and Placement

The scheduler uses a priority queue (`heapq`) to manage tasks that cannot be immediately placed.

### Submit and Try-Place

**Task Submission Flow**

```mermaid
sequenceDiagram
    participant Client
    participant Scheduler
    participant NodeState
    participant Worker
    
    Client->>Scheduler: submit(task)
    Scheduler->>Scheduler: try_place(task)
    Scheduler->>Scheduler: eligible_nodes(task)
    Scheduler->>NodeState: can_run(task)?
    NodeState-->>Scheduler: eligible list
    
    alt Node available
        Scheduler->>Scheduler: policy.select(eligible)
        Scheduler->>NodeState: allocate(task)
        Scheduler->>Worker: execute_task(task)
        Worker-->>Scheduler: ObjectRef
        Scheduler->>NodeState: release(task)
        Scheduler-->>Client: ObjectRef
    else No eligible node
        Scheduler->>Scheduler: heapq.heappush(queue, task)
        Scheduler-->>Client: None
    end
```

**Sources:** [nanorlhf/nanoray/scheduler/scheduler.py:102-118](), [nanorlhf/nanoray/scheduler/scheduler.py:296-379]()

### Implementation Details

The `submit()` method attempts immediate placement, otherwise enqueues:

```python
def submit(self, task: Task) -> Optional[ObjectRef]:
    ref = self.try_place(task)
    if ref is not None:
        return ref
    heapq.heappush(self.queue, (self.seq, task))
    self.seq += 1
    return None
```

The `try_place()` method handles resource allocation and execution:

```python
def try_place(self, task: Task) -> Optional[ObjectRef]:
    cands = self.eligible_nodes(task)
    if not cands:
        return None
    
    nid = self.policy.select(cands)
    if nid is None:
        return None
    
    # Handle placement group reservation or direct allocation
    st = self.state[nid]
    st.allocate(task)
    try:
        worker = self.workers[nid]
        return worker.execute_task(task)
    finally:
        st.release(task)
```

**Sources:** [nanorlhf/nanoray/scheduler/scheduler.py:102-379]()

### Drain: Processing the Queue

The `drain()` method repeatedly attempts to place queued tasks until no progress can be made:

```python
def drain(self) -> List[ObjectRef]:
    produced: List[ObjectRef] = []
    progressed = True
    
    while self.queue and progressed:
        progressed = False
        pending: List[Tuple[int, Task]] = []
        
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
    
    return produced
```

**How drain() works:**
1. Pop all tasks from the queue
2. Try to place each one
3. If placed, add `ObjectRef` to results and mark progress
4. If not placed, re-enqueue
5. Repeat until no progress is made in a full round

**Sources:** [nanorlhf/nanoray/scheduler/scheduler.py:120-174]()

## Placement Groups

Placement groups allow users to control the co-location or distribution of related actors and tasks across nodes. This is critical for minimizing communication overhead (PACK) or maximizing fault tolerance (SPREAD).

### PlacementGroup Structure

A `PlacementGroup` consists of:
- A unique `pg_id`
- A list of `Bundle` resource specifications
- A `PlacementStrategy` (PACK or SPREAD)

```python
@dataclass(frozen=True)
class PlacementGroup:
    pg_id: str
    bundles: List[Bundle]
    strategy: PlacementStrategy

@dataclass(frozen=True)
class Bundle:
    cpus: float = 0.0
    gpus: float = 0.0
    resources: Optional[Dict[str, float]] = None
```

**Sources:** [nanorlhf/nanoray/core/placement.py]() (referenced in imports)

### Placement Strategies

| Strategy | Behavior | Use Case |
|----------|----------|----------|
| `PACK` | All bundles on the same node | Minimize inter-actor communication |
| `SPREAD` | Each bundle on a different node | Maximize fault tolerance, load balancing |

**PACK Strategy Visualization**

```mermaid
graph TB
    PG["PlacementGroup<br/>strategy=PACK<br/>bundles=[B0, B1, B2]"]
    Node1["Node A<br/>cpus=4.0, gpus=2.0"]
    Node2["Node B<br/>cpus=4.0, gpus=2.0"]
    
    PG -->|"All bundles"| Node1
    
    Actor0["Actor 0<br/>bundle_index=0"]
    Actor1["Actor 1<br/>bundle_index=1"]
    Actor2["Actor 2<br/>bundle_index=2"]
    
    Actor0 --> Node1
    Actor1 --> Node1
    Actor2 --> Node1
    
    Note1["Reserves sum of all bundles<br/>on the selected node"]
    Note1 -.-> Node1
```

**SPREAD Strategy Visualization**

```mermaid
graph TB
    PG["PlacementGroup<br/>strategy=SPREAD<br/>bundles=[B0, B1, B2]"]
    Node1["Node A<br/>cpus=2.0"]
    Node2["Node B<br/>cpus=2.0"]
    Node3["Node C<br/>cpus=2.0"]
    
    PG -->|"Bundle 0"| Node1
    PG -->|"Bundle 1"| Node2
    PG -->|"Bundle 2"| Node3
    
    Actor0["Actor 0<br/>bundle_index=0"]
    Actor1["Actor 1<br/>bundle_index=1"]
    Actor2["Actor 2<br/>bundle_index=2"]
    
    Actor0 --> Node1
    Actor1 --> Node2
    Actor2 --> Node3
    
    Note1["Each bundle reserves<br/>resources on a different node"]
    Note1 -.-> Node2
```

**Sources:** [tests/nanoray/pg_test.py:28-98]()

### Creating and Using Placement Groups

Placement groups are created via the session API:

```python
# Create a placement group
pg = nanoray.create_placement_group(
    bundles=[
        Bundle(cpus=1.0, gpus=0.0),
        Bundle(cpus=1.0, gpus=0.0),
    ],
    strategy=PlacementStrategy.PACK,
)

# Use it when creating actors
actor0 = MyActor.options(placement_group=pg, bundle_index=0).remote()
actor1 = MyActor.options(placement_group=pg, bundle_index=1).remote()
```

The scheduler registers the placement group:

```python
def register_placement_group(self, pg: PlacementGroup):
    self.placement_groups[pg.pg_id] = pg
    self.placement_group_assignment.setdefault(pg.pg_id, {})
```

**Sources:** [nanorlhf/nanoray/scheduler/scheduler.py:380-388](), [tests/nanoray/pg_test.py:28-54]()

### Placement Group Assignment Tracking

The scheduler maintains a `placement_group_assignment` dictionary to track which nodes have been assigned to each bundle:

| Key | Value | Meaning |
|-----|-------|---------|
| `pg_id -> "__pack__"` | `node_id` | For PACK: the single node where all bundles are reserved |
| `pg_id -> bundle_index` | `node_id` | For SPREAD: the node assigned to each bundle |

**Sources:** [nanorlhf/nanoray/scheduler/scheduler.py:98-100]()

## Resource Allocation Workflow

This section details how the scheduler determines eligible nodes and reserves resources for placement group tasks.

### Eligible Nodes Calculation

The `eligible_nodes()` method filters nodes based on:
1. Resource availability (CPUs, GPUs, custom resources)
2. Placement group strategy and bundle assignments
3. Task pinning (`pinned_node_id`)

**Eligibility Decision Tree**

```mermaid
graph TB
    Start["eligible_nodes(task)"]
    HasPG{"Has placement_group_id?"}
    IsPinned{"Has pinned_node_id?"}
    Strategy{"Placement strategy?"}
    
    Start --> HasPG
    
    HasPG -->|"No"| IsPinned
    IsPinned -->|"No"| AllNodes["Return all nodes<br/>where can_run(task)"]
    IsPinned -->|"Yes"| CheckPinned["Check if pinned node<br/>can run task"]
    
    HasPG -->|"Yes"| GetBundle["Get bundle at bundle_index"]
    GetBundle --> IsDummy{"Is dummy bundle?"}
    IsDummy -->|"Yes"| IsPinned
    IsDummy -->|"No"| Strategy
    
    Strategy -->|"PACK"| PackLogic["Pack Logic:<br/>1. If assigned, return that node<br/>2. Else, find node that can fit<br/>sum of all bundles"]
    Strategy -->|"SPREAD"| SpreadLogic["Spread Logic:<br/>1. If bundle assigned, return that node<br/>2. Else, find unused node<br/>that can fit this bundle"]
    
    PackLogic --> Result["Return eligible list"]
    SpreadLogic --> Result
    CheckPinned --> Result
    AllNodes --> Result
```

**Sources:** [nanorlhf/nanoray/scheduler/scheduler.py:176-294]()

### PACK Strategy Resource Reservation

For PACK, all bundles must fit on a single node:

```python
if pg.strategy == PlacementStrategy.PACK:
    locked = assign.get("__pack__")
    if locked is None:
        # First task in this PG: reserve all bundles
        total_bundle = Bundle(
            cpus=sum(float(b.cpus) for b in pg.bundles),
            gpus=sum(float(b.gpus) for b in pg.bundles),
            resources=sum_custom_resources(pg.bundles),
        )
        return [nid for nid, st in self.state.items() 
                if st.can_reserve_bundle(total_bundle)]
    else:
        # Already assigned: must use that node
        return [locked] if (locked in self.state) else []
```

**When placing the first task:**
```python
if locked is None:
    for b in pg.bundles:
        st.reserve_bundle(b)  # Reserve ALL bundles at once
    assign["__pack__"] = nid
```

**Sources:** [nanorlhf/nanoray/scheduler/scheduler.py:272-282](), [nanorlhf/nanoray/scheduler/scheduler.py:353-360]()

### SPREAD Strategy Resource Reservation

For SPREAD, each bundle must be on a different node:

```python
if pg.strategy == PlacementStrategy.SPREAD:
    chosen = assign.get(bundle_index)
    if chosen:
        return [chosen]
    else:
        # Prefer nodes not already used by this PG
        capacity_ok = [nid for nid, st in self.state.items() 
                      if st.can_reserve_bundle(bundle)]
        used = set(assign.values())
        prefer = [nid for nid in capacity_ok if nid not in used]
        return prefer or capacity_ok
```

**When placing a task:**
```python
chosen = assign.get(bundle_index)
if chosen is None:
    st.reserve_bundle(bundle)
    assign[bundle_index] = nid
```

**Sources:** [nanorlhf/nanoray/scheduler/scheduler.py:284-292](), [nanorlhf/nanoray/scheduler/scheduler.py:362-368]()

### Complete Placement Flow with Placement Groups

```mermaid
sequenceDiagram
    participant Task
    participant Scheduler
    participant NodeState
    participant Assignment
    
    Task->>Scheduler: submit(task with PG)
    Scheduler->>Scheduler: eligible_nodes(task)
    Scheduler->>Assignment: Check pg_assignment[pg_id]
    
    alt First task in PACK group
        Assignment-->>Scheduler: No assignment yet
        Scheduler->>NodeState: can_reserve_bundle(total)?
        NodeState-->>Scheduler: Node X eligible
        Scheduler->>NodeState: reserve_bundle(b0)
        Scheduler->>NodeState: reserve_bundle(b1)
        Scheduler->>NodeState: reserve_bundle(...)
        Scheduler->>Assignment: Set pg_assignment["__pack__"] = X
    else Subsequent task in PACK
        Assignment-->>Scheduler: Node X already assigned
        Scheduler->>Scheduler: Use Node X only
    end
    
    Scheduler->>Scheduler: policy.select([X])
    Scheduler->>NodeState: allocate(task)
    Scheduler->>Scheduler: execute_task(task)
    Scheduler->>NodeState: release(task)
    Scheduler-->>Task: ObjectRef
    
    Note over NodeState: Reserved resources stay<br/>until remove_placement_group()
```

**Sources:** [nanorlhf/nanoray/scheduler/scheduler.py:296-379]()

### Cleanup: Removing Placement Groups

When a placement group is no longer needed, its reserved resources must be released:

```python
def unregister_placement_group(self, pg_id: str):
    pg = self.placement_groups.get(pg_id, None)
    assign = self.placement_group_assignment.get(pg_id, {})
    
    if pg is not None:
        if pg.strategy == PlacementStrategy.PACK:
            locked = assign.get("__pack__")
            if locked and locked in self.state:
                st = self.state[locked]
                for b in pg.bundles:
                    st.release_bundle(b)
        
        elif pg.strategy == PlacementStrategy.SPREAD:
            for k, nid in list(assign.items()):
                if k == "__pack__":
                    continue
                if nid not in self.state:
                    continue
                idx = int(k)
                if idx < 0 or idx >= len(pg.bundles):
                    continue
                self.state[nid].release_bundle(pg.bundles[idx])
    
    self.placement_groups.pop(pg_id, None)
    self.placement_group_assignment.pop(pg_id, None)
```

**Sources:** [nanorlhf/nanoray/scheduler/scheduler.py:390-425]()

## Example: Placement Group Usage in RLHF

In the RLHF training workflow (see [RL Training Deep Dive](#7.4)), placement groups are used to separate actor-critic workers from rollout workers:

```python
# Create placement groups for different worker types
actor_pg = nanoray.create_placement_group(
    bundles=[Bundle(cpus=0.0, gpus=4.0)],  # 4 GPUs for actor-critic
    strategy=PlacementStrategy.PACK,
)

rollout_pg = nanoray.create_placement_group(
    bundles=[Bundle(cpus=0.0, gpus=4.0)],  # 4 GPUs for rollout
    strategy=PlacementStrategy.PACK,
)

# Actors use different placement groups
actor_worker = ActorCriticRefWorker.options(
    placement_group=actor_pg,
    bundle_index=0,
).remote(...)

rollout_worker = RolloutWorker.options(
    placement_group=rollout_pg,
    bundle_index=0,
).remote(...)
```

This ensures that training and inference workers don't share the same GPUs, avoiding memory contention and maximizing throughput.

**Sources:** [nanorlhf/nanoverl/rl/trainer.py]() (referenced in the RLHF workflow)

## Summary

The nanoray scheduler implements a resource-aware task placement system with the following key features:

| Feature | Implementation | Key Classes |
|---------|----------------|-------------|
| **Task queuing** | Priority queue with drain-based retry | `Scheduler`, `heapq` |
| **Resource tracking** | Per-node CPU/GPU/custom resource accounting | `NodeState` |
| **Node selection** | Pluggable scheduling policies | `SchedulingPolicy`, `RoundRobin` |
| **Placement groups** | PACK/SPREAD strategies for co-location control | `PlacementGroup`, `Bundle` |
| **Resource reservation** | Pre-allocation for placement group bundles | `reserve_bundle()`, `release_bundle()` |

The scheduler bridges the gap between high-level distributed abstractions (actors, remote functions) and low-level resource constraints (GPU availability, memory limits), enabling efficient execution of complex RLHF training pipelines.

**Sources:** [nanorlhf/nanoray/scheduler/scheduler.py:1-425](), [nanorlhf/nanoray/scheduler/node_state.py:1-161](), [nanorlhf/nanoray/core/task.py:1-122]()

---

# Page: nanotron: 3D Parallelism Engine

# nanotron: 3D Parallelism Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/one_step.png](assets/one_step.png)
- [examples/nanotron.py](examples/nanotron.py)
- [nanorlhf/nanosets/io/json_io.py](nanorlhf/nanosets/io/json_io.py)
- [nanorlhf/nanosets/utils.py](nanorlhf/nanosets/utils.py)
- [nanorlhf/nanotron/utils/checkpoint.py](nanorlhf/nanotron/utils/checkpoint.py)
- [nanorlhf/nanotron/utils/huggingface.py](nanorlhf/nanotron/utils/huggingface.py)
- [tests/nanotron/train.py](tests/nanotron/train.py)

</details>



## Purpose and Scope

The `nanotron` module provides a 3D parallelism implementation for distributed model training across multiple GPUs. It implements three orthogonal parallelism strategies—Tensor Parallelism (TP), Pipeline Parallelism (PP), and Data Parallelism (DP)—that can be composed together to scale large language models across GPU clusters. The module includes support for ZeRO optimizer stages and comprehensive checkpoint management for parallelized models.

This page covers the parallelism wrappers and their usage. For information about training workflows that use nanotron, see [nanoverl: RLHF Training Framework](#7). For distributed execution infrastructure, see [nanoray: Distributed Computing Runtime](#3).

**Sources:** [README.md:56-62](), [examples/nanotron.py:1-231]()

---

## Why 3D Parallelism?

Large language models often exceed the memory capacity of a single GPU. The three parallelism dimensions address different bottlenecks:

| Parallelism Type | What It Splits | When to Use |
|------------------|----------------|-------------|
| **Tensor Parallel (TP)** | Individual layers across GPUs | Model layer too large for single GPU memory |
| **Pipeline Parallel (PP)** | Model stages (layer groups) across GPUs | Model depth exceeds single GPU memory |
| **Data Parallel (DP)** | Training batch across GPUs | Want faster training via data parallelism |

These strategies compose multiplicatively: a configuration with `TP=2, PP=2, DP=2` requires `2×2×2 = 8` GPUs total.

**Sources:** [README.md:14-17](), [examples/nanotron.py:164-168]()

---

## Model Parallel Unit (MPU)

The `MPU` class manages process groups for distributed training. It creates separate communication groups for each parallelism dimension and coordinates their interaction.

```mermaid
graph TB
    subgraph "MPU Initialization"
        FromTorch["MPU.from_torch()"]
        FromTorch --> CreateGroups["Create Process Groups"]
        CreateGroups --> TensorGroup["TENSOR group"]
        CreateGroups --> PipelineGroup["PIPELINE group"]
        CreateGroups --> DataGroup["DATA group"]
    end
    
    subgraph "Process Group Operations"
        TensorGroup --> GetGroup["mpu.get_group(ParallelMode.TENSOR)"]
        PipelineGroup --> GetGroup
        DataGroup --> GetGroup
        
        TensorGroup --> GetRank["mpu.get_local_rank(mode)"]
        TensorGroup --> GetWorld["mpu.get_world_size(mode)"]
    end
    
    subgraph "8 GPU Example: TP=2, PP=2, DP=2"
        GPU0["GPU 0<br/>TP0,PP0,DP0"]
        GPU1["GPU 1<br/>TP1,PP0,DP0"]
        GPU2["GPU 2<br/>TP0,PP1,DP0"]
        GPU3["GPU 3<br/>TP1,PP1,DP0"]
        GPU4["GPU 4<br/>TP0,PP0,DP1"]
        GPU5["GPU 5<br/>TP1,PP0,DP1"]
        GPU6["GPU 6<br/>TP0,PP1,DP1"]
        GPU7["GPU 7<br/>TP1,PP1,DP1"]
        
        GPU0 -.->|"TENSOR group"| GPU1
        GPU2 -.->|"TENSOR group"| GPU3
        GPU4 -.->|"TENSOR group"| GPU5
        GPU6 -.->|"TENSOR group"| GPU7
        
        GPU0 -.->|"PIPELINE group"| GPU2
        GPU1 -.->|"PIPELINE group"| GPU3
        GPU4 -.->|"PIPELINE group"| GPU6
        GPU5 -.->|"PIPELINE group"| GPU7
        
        GPU0 -.->|"DATA group"| GPU4
        GPU1 -.->|"DATA group"| GPU5
        GPU2 -.->|"DATA group"| GPU6
        GPU3 -.->|"DATA group"| GPU7
    end
```

### Initialization

The `MPU.from_torch()` static method creates an MPU instance from PyTorch distributed initialization:

```python
mpu = MPU.from_torch(
    data_parallel_size=2,
    pipeline_parallel_size=2,
    tensor_parallel_size=2,
    seed=42,
)
```

The method verifies that the product of the three sizes equals the world size from `torch.distributed`, then creates non-overlapping process groups for each parallelism mode.

**Sources:** [examples/nanotron.py:176-181](), [tests/nanotron/train.py:227-232]()

---

## Tensor Parallelism Wrapper

The `TensorParallel` wrapper splits individual model layers across multiple GPUs. This is typically used for large attention and feed-forward layers that don't fit in a single GPU's memory.

```mermaid
graph LR
    subgraph "Single Layer - No TP"
        Input1["input<br/>[B,S,H]"]
        Linear1["Linear<br/>[H,4H]"]
        Output1["output<br/>[B,S,4H]"]
        
        Input1 --> Linear1
        Linear1 --> Output1
    end
    
    subgraph "Single Layer - TP=2"
        Input2["input<br/>[B,S,H]"]
        
        subgraph GPU0_TP
            Linear2A["Linear<br/>[H,2H]<br/>GPU0"]
        end
        
        subgraph GPU1_TP
            Linear2B["Linear<br/>[H,2H]<br/>GPU1"]
        end
        
        AllGather["All-Gather<br/>NCCL"]
        Output2["output<br/>[B,S,4H]"]
        
        Input2 --> Linear2A
        Input2 --> Linear2B
        Linear2A --> AllGather
        Linear2B --> AllGather
        AllGather --> Output2
    end
```

### Usage

Wrap a model with `TensorParallel` after loading from Hugging Face:

```python
from nanorlhf.nanotron import TensorParallel

model = AutoModelForCausalLM.from_pretrained("Qwen/Qwen3-0.6B-base")
model = TensorParallel(model, mpu=mpu)
```

The wrapper intercepts forward passes and coordinates tensor-parallel operations using NCCL communication across the `TENSOR` process group.

**Sources:** [examples/nanotron.py:216](), [examples/nanotron.py:24]()

---

## Pipeline Parallelism Wrapper

The `PipelineParallel` wrapper splits a model into stages (groups of consecutive layers) distributed across GPUs. It uses micro-batching to overlap computation and communication.

```mermaid
graph TB
    subgraph "Pipeline Stages"
        Stage0["Stage 0<br/>Layers 0-11<br/>GPU 0,1 (TP=2)"]
        Stage1["Stage 1<br/>Layers 12-23<br/>GPU 2,3 (TP=2)"]
        
        Stage0 --> Stage1
    end
    
    subgraph "Micro-batch Schedule (PP=2, micro_batch_size=2)"
        M0_S0["Micro 0 → Stage 0"]
        M0_S1["Micro 0 → Stage 1"]
        M1_S0["Micro 1 → Stage 0"]
        M1_S1["Micro 1 → Stage 1"]
        M2_S0["Micro 2 → Stage 0"]
        M2_S1["Micro 2 → Stage 1"]
        
        M0_S0 --> M0_S1
        M0_S0 --> M1_S0
        M1_S0 --> M1_S1
        M1_S0 --> M2_S0
        M2_S0 --> M2_S1
    end
```

### Micro-batching

When `micro_batch_size` is specified, the forward pass returns an iterator over micro-batch outputs:

```python
model = PipelineParallel(model, mpu=mpu, micro_batch_size=2)
model.parallelize()

# Training loop with pipeline parallelism
if mpu.get_world_size(ParallelMode.PIPELINE) > 1:
    micro_losses = []
    for out in model(**batch):  # Iterator over micro-batches
        micro_loss = out.loss
        micro_loss.backward()
        micro_losses.append(micro_loss.detach())
    loss = torch.stack(micro_losses).mean()
else:
    out = model(**batch)
    loss = out.loss
    loss.backward()
```

The wrapper automatically splits the input batch into micro-batches and schedules their execution across pipeline stages to maximize GPU utilization.

**Sources:** [examples/nanotron.py:217](), [examples/nanotron.py:75-86](), [tests/nanotron/train.py:131-142]()

---

## Data Parallelism and ZeRO

The `DataParallel` wrapper replicates the model across multiple GPUs and synchronizes gradients. It supports three ZeRO optimizer stages for memory efficiency.

```mermaid
graph TB
    subgraph "ZeRO Stages"
        Stage0["ZeRO-0<br/>Standard DDP<br/>• Full model on each GPU<br/>• Gradient all-reduce"]
        Stage1["ZeRO-1<br/>Optimizer State Sharding<br/>• Shard optimizer states<br/>• Reduce-scatter gradients"]
        Stage2["ZeRO-2<br/>+ Gradient Sharding<br/>• Shard gradients<br/>• Reduce-scatter in backward"]
        Stage3["ZeRO-3<br/>+ Parameter Sharding<br/>• Shard parameters<br/>• All-gather in forward<br/>• Reduce-scatter in backward"]
    end
    
    subgraph "Memory vs Communication Trade-off"
        Stage0 --> HighMem["Highest Memory"]
        Stage3 --> LowMem["Lowest Memory"]
        
        Stage0 --> LowComm["Lowest Communication"]
        Stage3 --> HighComm["Highest Communication"]
    end
```

### ZeRO Configuration

| Stage | What's Sharded | Memory Savings | Communication Overhead |
|-------|----------------|----------------|------------------------|
| **0** | Nothing | 1x (baseline) | Minimal (gradient all-reduce) |
| **1** | Optimizer states | ~4x | Low (reduce-scatter gradients) |
| **2** | Optimizer + gradients | ~8x | Medium (reduce-scatter per layer) |
| **3** | Optimizer + gradients + parameters | ~N_dp x | High (all-gather + reduce-scatter) |

### Usage

Wrap the model with `DataParallel` and pass the optimizer:

```python
from nanorlhf.nanotron import DataParallel

model, optimizer = DataParallel(
    model,
    mpu=mpu,
    optimizer=optimizer,
    zero_stage=1,  # 0, 1, 2, or 3
)
```

The wrapper modifies the optimizer to implement ZeRO semantics and injects hooks for gradient synchronization.

**Sources:** [examples/nanotron.py:218](), [examples/nanotron.py:168](), [tests/nanotron/train.py:252]()

---

## Composing 3D Parallelism

The three wrappers must be applied in a specific order: **Tensor → Pipeline → Data**.

```mermaid
graph LR
    Base["Base Model<br/>from_pretrained()"]
    
    TP["TensorParallel<br/>wrapper"]
    PP["PipelineParallel<br/>wrapper"]
    DP["DataParallel<br/>wrapper"]
    
    Parallelize["model.parallelize()"]
    Ready["Ready for Training"]
    
    Base --> TP
    TP --> PP
    PP --> DP
    DP --> Parallelize
    Parallelize --> Ready
```

### Complete Wrapping Example

```python
# 1. Load base model
model = AutoModelForCausalLM.from_pretrained("Qwen/Qwen3-0.6B-base")
optimizer = AdamW(model.parameters(), lr=5e-5)

# 2. Apply wrappers in order
model = TensorParallel(model, mpu=mpu)
model = PipelineParallel(model, mpu=mpu, micro_batch_size=2)
model, optimizer = DataParallel(model, mpu=mpu, optimizer=optimizer, zero_stage=1)

# 3. Activate parallelization
model.parallelize()

# Now the model is ready for distributed training
```

The `parallelize()` call activates all the wrappers and sets up the necessary communication patterns. The wrappers store their metadata in `model.__nanotron_wrappers__` for checkpoint management.

**Sources:** [examples/nanotron.py:216-219](), [tests/nanotron/train.py:250-253]()

---

## Checkpoint Management

The nanotron checkpoint system supports both **sharded** (distributed) and **merged** (single-file) formats.

```mermaid
graph TB
    subgraph "Saving Checkpoints"
        Model["Parallelized Model<br/>TP=2, PP=2, DP=2"]
        
        SaveSharded["save_parallelized()<br/>merge_checkpoints=False"]
        SaveMerged["save_parallelized()<br/>merge_checkpoints=True"]
        
        Model --> SaveSharded
        Model --> SaveMerged
        
        SaveSharded --> Shard0["pytorch_model_tp0_pp0.bin<br/>GPU 0"]
        SaveSharded --> Shard1["pytorch_model_tp1_pp0.bin<br/>GPU 1"]
        SaveSharded --> Shard2["pytorch_model_tp0_pp1.bin<br/>GPU 2"]
        SaveSharded --> Shard3["pytorch_model_tp1_pp1.bin<br/>GPU 3"]
        
        SaveMerged --> Merged["pytorch_model.bin<br/>Single file"]
    end
    
    subgraph "Loading Checkpoints"
        LoadSharded["from_parallelized()<br/>from sharded dir"]
        LoadMerged["from_parallelized()<br/>from merged dir"]
        
        Shard0 --> LoadSharded
        Shard1 --> LoadSharded
        Shard2 --> LoadSharded
        Shard3 --> LoadSharded
        
        Merged --> LoadMerged
        
        LoadSharded --> Restored["Restored Model"]
        LoadMerged --> Restored
    end
```

### Saving Sharded Checkpoints

Sharded checkpoints save each GPU's parameters separately for fast distributed saving:

```python
# Save parallelized checkpoint (one file per TP×PP rank)
model.save_parallelized(
    "./checkpoints/step_1000",
    merge_checkpoints=False
)
```

This creates files like:
- `pytorch_model_tp0_pp0.bin`
- `pytorch_model_tp1_pp0.bin`
- `pytorch_model_tp0_pp1.bin`
- `pytorch_model_tp1_pp1.bin`

**Sources:** [examples/nanotron.py:101-108](), [nanorlhf/nanotron/utils/checkpoint.py:154-218]()

### Saving Merged Checkpoints

Merged checkpoints gather all parameters to a single file for easier deployment:

```python
# Save merged checkpoint (single file)
model.save_parallelized(
    "./checkpoints/merged",
    merge_checkpoints=True
)
```

This creates a single `pytorch_model.bin` file that can be loaded with standard Hugging Face `from_pretrained()`.

The merge operation internally:
1. Creates a temporary non-parallelized model
2. Re-wraps it with the same parallelism configuration
3. Calls `parallelize()` then `deparallelize()`
4. Saves the resulting merged state dict

**Sources:** [examples/nanotron.py:121-123](), [nanorlhf/nanotron/utils/checkpoint.py:61-152]()

### Loading Checkpoints

The `from_parallelized()` method loads checkpoints back into a parallelized model:

```python
# Load from sharded checkpoint
model.from_parallelized("./checkpoints/step_1000")

# Or load from merged checkpoint
model.from_parallelized("./checkpoints/merged")
```

The method automatically detects the checkpoint format based on available files:
- If `pytorch_model_tp{tp_rank}_pp{pp_rank}.bin` exists → load sharded
- If `pytorch_model.bin` exists → load merged

**Sources:** [examples/nanotron.py:117](), [nanorlhf/nanotron/utils/checkpoint.py:294-348]()

---

## ZeRO-3 Special Handling

ZeRO-3 requires special checkpoint handling because parameters are sharded across the data-parallel group.

### ZeRO-3 Flat Parameter

When `zero_stage=3`, the `DataParallel` wrapper creates a `flat_param` tensor containing all model parameters:

```python
# The reducer object stores the flat parameter
reducer = model.__nanotron_zero_reducer__
flat_param = reducer.flat_param  # All parameters concatenated
```

### Saving ZeRO-3 Checkpoints

ZeRO-3 checkpoints save each data-parallel rank's parameter shard:

```python
# ZeRO-3 saves one file per DP rank
# ./checkpoints/step_1000/pytorch_model_zero3_dp0.bin
# ./checkpoints/step_1000/pytorch_model_zero3_dp1.bin
```

Each file contains only the `flat_param` tensor for that rank.

### Loading ZeRO-3 Checkpoints

The `load_zero3_flat_param()` function restores the flat parameter:

```python
def load_zero3_flat_param(model, state_dict):
    reducer = model.__nanotron_zero_reducer__
    flat_param = reducer.flat_param
    loaded_flat = state_dict["flat_param"].to(
        device=flat_param.device,
        dtype=flat_param.dtype,
    )
    flat_param.data.copy_(loaded_flat)
```

**Sources:** [nanorlhf/nanotron/utils/checkpoint.py:28-58](), [nanorlhf/nanotron/utils/checkpoint.py:199-206](), [nanorlhf/nanotron/utils/checkpoint.py:326-346]()

---

## Hugging Face Model Integration

The nanotron module integrates with Hugging Face models through helper utilities.

### Causal LM Detection

The `is_causal_lm()` function identifies causal language models by their class name:

```python
def is_causal_lm(model):
    class_name = model.__class__.__qualname__
    return class_name.endswith("CausalLM") or class_name.endswith("LMHeadModel")
```

This determines whether to use causal language modeling loss computation with label shifting.

### Loss Computation

The `post_process_hf_model()` function handles loss computation for different model types:

- **Causal LM**: Shifts labels by one position and computes cross-entropy
- **Sequence Classification**: Pools logits at last non-padding token
- **Token Classification**: Per-token cross-entropy
- **Question Answering**: Separate start/end logits

For tensor-parallel models, it uses `maybe_vocab_parallel_cross_entropy()` to handle vocabulary sharding.

### Gradient Checkpointing

The `run_layer()` function supports gradient checkpointing for memory-efficient training:

```python
def run_layer(layer, inputs, input_param_name, gradient_checkpointing_enable):
    hidden_states = inputs[input_param_name]
    if gradient_checkpointing_enable:
        def fn(hs, **kwargs):
            return layer(**{input_param_name: hs, **kwargs})
        kwargs = {k: v for k, v in inputs.items() if k != input_param_name}
        output = checkpoint(fn, hidden_states, **kwargs, use_reentrant=False)
    else:
        output = layer(**inputs)
    return output
```

**Sources:** [nanorlhf/nanotron/utils/huggingface.py:24-35](), [nanorlhf/nanotron/utils/huggingface.py:95-147](), [nanorlhf/nanotron/utils/huggingface.py:38-69]()

---

## Training Example Workflow

Here's a complete training workflow using all three parallelism modes:

```mermaid
sequenceDiagram
    participant Init as "Initialization"
    participant MPU as "MPU.from_torch()"
    participant Model as "Model + Optimizer"
    participant Wrap as "Apply Wrappers"
    participant Train as "Training Loop"
    participant Save as "Checkpoint Save"
    
    Init->>MPU: Create process groups<br/>TP=2, PP=2, DP=2
    MPU-->>Init: mpu instance
    
    Init->>Model: Load base model<br/>AutoModelForCausalLM
    Init->>Model: Create optimizer<br/>AdamW(lr=5e-5)
    
    Model->>Wrap: TensorParallel(model, mpu)
    Wrap->>Wrap: PipelineParallel(model, mpu, micro_batch_size=2)
    Wrap->>Wrap: DataParallel(model, mpu, optimizer, zero_stage=1)
    Wrap->>Wrap: model.parallelize()
    Wrap-->>Train: Ready for training
    
    loop Each Training Step
        Train->>Train: Load batch
        Train->>Train: Forward (iterate micro-batches if PP>1)
        Train->>Train: Backward (gradient sync via DP)
        Train->>Train: optimizer.step()
    end
    
    Train->>Save: model.save_parallelized(dir, merge=False)
    Save-->>Save: Save sharded checkpoints
```

### Key Points

1. **Initialization Order**: Create MPU → Load model → Apply wrappers → Call `parallelize()`
2. **Forward Pass**: If `PP>1`, iterate over micro-batch outputs
3. **Loss Aggregation**: Average losses across data-parallel ranks
4. **Checkpointing**: Save sharded for efficiency, merge for deployment

**Sources:** [examples/nanotron.py:176-223](), [examples/nanotron.py:58-108]()

---

# Page: Model Parallelization Wrappers

# Model Parallelization Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/nanotron.py](examples/nanotron.py)
- [nanorlhf/nanotron/utils/checkpoint.py](nanorlhf/nanotron/utils/checkpoint.py)
- [nanorlhf/nanotron/utils/huggingface.py](nanorlhf/nanotron/utils/huggingface.py)
- [tests/nanotron/train.py](tests/nanotron/train.py)

</details>



This page describes the three parallelization wrapper classes in `nanotron`: `TensorParallel`, `PipelineParallel`, and `DataParallel`. These wrappers enable 3D parallelism (Tensor, Pipeline, and Data Parallelism) for training large language models across multiple GPUs. The wrappers are applied sequentially to a standard HuggingFace model and modify its forward/backward behavior to distribute computation and memory across a multi-GPU cluster.

For checkpoint management with parallelized models, see [Checkpoint Management](#4.2). For distributed runtime coordination, see [nanoray: Distributed Computing Runtime](#3).

## Wrapper Architecture Overview

The three wrappers operate at different levels of model distribution:

```mermaid
graph TB
    subgraph "Unwrapped Model"
        Base["HuggingFace Model<br/>(nn.Module)"]
    end
    
    subgraph "Wrapper Composition"
        TP["TensorParallel<br/>Splits individual layers<br/>across TP ranks"]
        PP["PipelineParallel<br/>Splits layer sequence<br/>into PP stages"]
        DP["DataParallel<br/>Replicates model<br/>with ZeRO optimization"]
    end
    
    subgraph "Parallelized Model"
        Final["Wrapped Model<br/>__nanotron_wrappers__<br/>__nanotron_zero_reducer__"]
    end
    
    Base -->|"TensorParallel(model, mpu)"| TP
    TP -->|"PipelineParallel(model, mpu)"| PP
    PP -->|"DataParallel(model, mpu, optimizer, zero_stage)"| DP
    DP -->|"model.parallelize()"| Final
    
    subgraph "MPU Coordination"
        MPU["MPU<br/>ParallelMode.TENSOR<br/>ParallelMode.PIPELINE<br/>ParallelMode.DATA"]
    end
    
    MPU -.->|"Process groups"| TP
    MPU -.->|"Process groups"| PP
    MPU -.->|"Process groups"| DP
```

**Sources:** [examples/nanotron.py:215-220](), [tests/nanotron/train.py:250-253]()

Each wrapper stores metadata on the model object:
- `__nanotron_wrappers__`: Dictionary mapping `ParallelMode` to wrapper instance
- `__nanotron_zero_reducer__`: ZeRO reducer for DataParallel (if ZeRO stage > 0)
- `__nanotron_zero_optimizer__`: Wrapped optimizer for ZeRO

## TensorParallel Wrapper

The `TensorParallel` wrapper implements intra-layer model parallelism, splitting individual attention and MLP layers across multiple GPUs. This reduces per-GPU memory by distributing weight matrices across the tensor parallel group.

### Usage Pattern

```python
from nanorlhf.nanotron import TensorParallel, MPU

mpu = MPU.from_torch(tensor_parallel_size=2, ...)
model = TensorParallel(model, mpu=mpu)
```

**Sources:** [examples/nanotron.py:216](), [tests/nanotron/train.py:250]()

### Tensor Parallelism Strategy

```mermaid
graph LR
    subgraph "Input Sequence"
        X["input_ids<br/>[B, S]"]
    end
    
    subgraph "TP Rank 0"
        W0["Weight shard 0<br/>[H/2, D]"]
        O0["Output 0<br/>[B, S, H/2]"]
    end
    
    subgraph "TP Rank 1"
        W1["Weight shard 1<br/>[H/2, D]"]
        O1["Output 1<br/>[B, S, H/2]"]
    end
    
    subgraph "All-Gather"
        Concat["Concatenated Output<br/>[B, S, H]"]
    end
    
    X -->|"Broadcast"| W0
    X -->|"Broadcast"| W1
    W0 --> O0
    W1 --> O1
    O0 -->|"NCCL all_gather"| Concat
    O1 -->|"NCCL all_gather"| Concat
```

The wrapper identifies column-parallel and row-parallel layers in transformers (typically `q_proj`, `k_proj`, `v_proj`, `gate_proj`, `up_proj` are column-parallel; `o_proj`, `down_proj` are row-parallel) and applies appropriate sharding and communication patterns.

**Sources:** [nanorlhf/nanotron/utils/huggingface.py:17-19]()

### Key Operations

| Operation | Description | Communication |
|-----------|-------------|---------------|
| Column-parallel linear | Split weight columns across TP ranks | All-gather on output |
| Row-parallel linear | Split weight rows across TP ranks | All-reduce on output |
| Embedding | Split embedding table rows | All-reduce on gradients |
| Vocab parallel cross-entropy | Split vocabulary across TP ranks | All-reduce on loss |

**Sources:** [nanorlhf/nanotron/core/tp/loss.py:18]() (referenced in huggingface.py)

## PipelineParallel Wrapper

The `PipelineParallel` wrapper implements inter-layer model parallelism, splitting the layer sequence into stages distributed across pipeline parallel ranks. This enables training of very deep models that don't fit on a single GPU.

### Usage Pattern

```python
from nanorlhf.nanotron import PipelineParallel

model = PipelineParallel(
    model, 
    mpu=mpu, 
    micro_batch_size=2  # For pipeline scheduling
)
```

**Sources:** [examples/nanotron.py:217](), [tests/nanotron/train.py:251]()

### Pipeline Scheduling

The wrapper implements GPipe-style pipeline parallelism with microbatch scheduling. The forward pass returns an iterator that yields microbatch outputs:

```mermaid
sequenceDiagram
    participant Caller
    participant PP as "PipelineParallel"
    participant Stage0 as "PP Rank 0<br/>(Layers 0-N/2)"
    participant Stage1 as "PP Rank 1<br/>(Layers N/2-N)"
    
    Caller->>PP: forward(**batch)
    PP->>PP: Split batch into microbatches
    
    loop For each microbatch
        PP->>Stage0: Forward microbatch
        Stage0->>Stage0: Compute layers 0-N/2
        Stage0->>Stage1: Send activations (NCCL)
        Stage1->>Stage1: Compute layers N/2-N
        Stage1->>PP: Yield output
        
        Note over Caller,PP: Backward called on output.loss
        
        Stage1->>Stage1: Backward layers N/2-N
        Stage1->>Stage0: Send gradients (NCCL)
        Stage0->>Stage0: Backward layers 0-N/2
    end
```

**Sources:** [examples/nanotron.py:75-80](), [tests/nanotron/train.py:132-137]()

### Configuration Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `micro_batch_size` | int | Number of samples per microbatch |
| `mpu` | MPU | Model parallel unit for process groups |

The batch size must be divisible by `micro_batch_size` to enable proper pipeline scheduling. Each rank processes one microbatch at a time, enabling pipeline bubbles to overlap computation and communication.

**Sources:** [examples/nanotron.py:159](), [tests/nanotron/train.py:106-107]()

## DataParallel Wrapper with ZeRO

The `DataParallel` wrapper implements data parallelism with optional ZeRO (Zero Redundancy Optimizer) stages. Unlike naive data parallelism, ZeRO stages partition optimizer states, gradients, and parameters across data parallel ranks to reduce memory overhead.

### Usage Pattern

```python
from nanorlhf.nanotron import DataParallel

model, optimizer = DataParallel(
    model, 
    mpu=mpu, 
    optimizer=optimizer,
    zero_stage=1,  # 0, 1, 2, or 3
    accum_steps=1
)
```

**Sources:** [examples/nanotron.py:218](), [tests/nanotron/train.py:252]()

### ZeRO Stages

```mermaid
graph TB
    subgraph "ZeRO Stage 0: Naive DP"
        Z0P["Parameters: Replicated"]
        Z0G["Gradients: All-reduced"]
        Z0O["Optimizer States: Replicated"]
    end
    
    subgraph "ZeRO Stage 1"
        Z1P["Parameters: Replicated"]
        Z1G["Gradients: All-reduced"]
        Z1O["Optimizer States: Partitioned"]
    end
    
    subgraph "ZeRO Stage 2"
        Z2P["Parameters: Replicated"]
        Z2G["Gradients: Partitioned"]
        Z2O["Optimizer States: Partitioned"]
    end
    
    subgraph "ZeRO Stage 3"
        Z3P["Parameters: Partitioned (flat_param)"]
        Z3G["Gradients: Partitioned"]
        Z3O["Optimizer States: Partitioned"]
    end
```

**Sources:** [examples/nanotron.py:168](), [nanorlhf/nanotron/utils/checkpoint.py:86-88]()

### ZeRO-3 Flat Parameter

ZeRO-3 is the most memory-efficient stage, partitioning all model parameters across the data parallel group. The implementation uses a `flat_param` tensor that concatenates all parameters:

| Component | Storage | Access Pattern |
|-----------|---------|----------------|
| `flat_param` | Partitioned across DP ranks | All-gather before forward/backward |
| Model parameters | Views into `flat_param` | Materialized on-demand |
| Optimizer states | Partitioned (momentum, variance) | Local to each DP rank |

**Sources:** [nanorlhf/nanotron/utils/checkpoint.py:28-58](), [nanorlhf/nanotron/utils/checkpoint.py:199-206]()

The reducer object manages parameter gathering and scattering:

```python
# Stored on model as __nanotron_zero_reducer__
reducer = model.__nanotron_zero_reducer__
flat_param = reducer.flat_param  # Partitioned parameter tensor
zero_stage = reducer.zero_stage  # 1, 2, or 3
```

**Sources:** [nanorlhf/nanotron/utils/checkpoint.py:36-38](), [nanorlhf/nanotron/utils/checkpoint.py:122-127]()

## Wrapper Composition and Metadata

The three wrappers are designed to compose in a specific order. The composition is tracked via model attributes:

```mermaid
graph TB
    subgraph "Model Attributes"
        Wrappers["__nanotron_wrappers__<br/>Dict[ParallelMode, Wrapper]"]
        Reducer["__nanotron_zero_reducer__<br/>(if zero_stage > 0)"]
        Optimizer["__nanotron_zero_optimizer__<br/>(if zero_stage > 0)"]
    end
    
    subgraph "Wrapper Registry"
        TPEntry["ParallelMode.TENSOR → TensorParallel"]
        PPEntry["ParallelMode.PIPELINE → PipelineParallel"]
        DPEntry["ParallelMode.DATA → DataParallel"]
    end
    
    Wrappers --> TPEntry
    Wrappers --> PPEntry
    Wrappers --> DPEntry
    
    DPEntry -.->|"Creates if zero_stage > 0"| Reducer
    DPEntry -.->|"Creates if zero_stage > 0"| Optimizer
```

**Sources:** [nanorlhf/nanotron/utils/checkpoint.py:95-116](), [nanorlhf/nanotron/utils/checkpoint.py:228-232]()

### Wrapper Order Requirements

The wrappers must be applied in this order:

1. **TensorParallel first**: Operates on individual layer weights
2. **PipelineParallel second**: Operates on layer sequences
3. **DataParallel last**: Operates on entire model

This ordering ensures that:
- TP transformations happen at the finest granularity (per-layer)
- PP transformations work on already-sharded layers
- DP transformations work on the complete stage assignment

**Sources:** [examples/nanotron.py:216-218](), [tests/nanotron/train.py:250-252]()

## Parallelize and Deparallelize Lifecycle

After wrapping, the model must call `parallelize()` to apply the transformations. The inverse operation `deparallelize()` restores the original model structure:

```mermaid
stateDiagram-v2
    [*] --> Unwrapped: Load HuggingFace model
    Unwrapped --> Wrapped: Apply wrappers (TP, PP, DP)
    Wrapped --> Parallelized: model.parallelize()
    Parallelized --> Training: Forward/Backward
    Training --> Parallelized: Multiple steps
    Parallelized --> Wrapped: model.deparallelize()
    Wrapped --> Merged: Checkpoint merging
    Merged --> [*]: Save single checkpoint
```

**Sources:** [examples/nanotron.py:219](), [nanorlhf/nanotron/utils/checkpoint.py:117](), [nanorlhf/nanotron/utils/checkpoint.py:129]()

### Parallelize Operation

The `parallelize()` method:
- Applies tensor parallel sharding to weight matrices
- Distributes layer stages to pipeline parallel ranks
- Sets up ZeRO reducer for parameter partitioning
- Moves model to appropriate CUDA device

```python
model.parallelize()  # Apply all wrapper transformations
```

**Sources:** [examples/nanotron.py:219](), [tests/nanotron/train.py:253]()

### Deparallelize Operation

The `deparallelize()` method:
- Gathers all tensor parallel shards
- Collects all pipeline stages
- Materializes full parameters from ZeRO partitions
- Produces a standard HuggingFace model

This is primarily used during checkpoint merging when consolidating distributed checkpoints into a single file.

**Sources:** [nanorlhf/nanotron/utils/checkpoint.py:129]()

## Integration with MPU and Process Groups

All three wrappers coordinate through the `MPU` (Model Parallel Unit) object, which manages PyTorch process groups:

```mermaid
graph TB
    subgraph "MPU Process Groups"
        TPGroup["TENSOR process group<br/>tensor_parallel_size ranks"]
        PPGroup["PIPELINE process group<br/>pipeline_parallel_size ranks"]
        DPGroup["DATA process group<br/>data_parallel_size ranks"]
    end
    
    subgraph "Wrapper Communication"
        TPComm["TensorParallel<br/>All-gather / All-reduce<br/>on tensor parallel group"]
        PPComm["PipelineParallel<br/>Send / Recv<br/>between adjacent stages"]
        DPComm["DataParallel<br/>All-reduce gradients<br/>on data parallel group"]
    end
    
    TPGroup -->|"mpu.get_group(TENSOR)"| TPComm
    PPGroup -->|"mpu.get_group(PIPELINE)"| PPComm
    DPGroup -->|"mpu.get_group(DATA)"| DPComm
    
    subgraph "World Size Constraint"
        Constraint["world_size = TP × PP × DP"]
    end
```

**Sources:** [examples/nanotron.py:176-180](), [tests/nanotron/train.py:227-232]()

### Process Group Operations

| Wrapper | Primary Operations | Process Group |
|---------|-------------------|---------------|
| TensorParallel | `all_gather`, `all_reduce` | `ParallelMode.TENSOR` |
| PipelineParallel | `send`, `recv` (point-to-point) | `ParallelMode.PIPELINE` |
| DataParallel | `all_reduce` (gradients) | `ParallelMode.DATA` |

**Sources:** [examples/nanotron.py:88-91](), [tests/nanotron/train.py:144-147]()

## Training Loop with 3D Parallelism

The complete training loop handles outputs differently based on whether pipeline parallelism is enabled:

```mermaid
flowchart TD
    Start["Load batch"]
    Start --> CheckPP{"PP > 1?"}
    
    CheckPP -->|"Yes"| PPLoop["Iterate over<br/>model(**batch)"]
    CheckPP -->|"No"| SingleForward["out = model(**batch)"]
    
    PPLoop --> ExtractMicro["Extract out.loss<br/>for each microbatch"]
    ExtractMicro --> BackwardMicro["loss.backward()"]
    BackwardMicro --> StoreLoss["Store micro losses"]
    StoreLoss --> PPLoop
    PPLoop -->|"Done"| MeanLoss["local_loss = mean(micro_losses)"]
    
    SingleForward --> BackwardSingle["loss.backward()"]
    BackwardSingle --> LocalLoss["local_loss = loss.detach()"]
    
    MeanLoss --> CheckDP{"DP > 1?"}
    LocalLoss --> CheckDP
    
    CheckDP -->|"Yes"| AllReduce["all_reduce(local_loss, DATA group)"]
    CheckDP -->|"No"| NoReduce["global_loss = local_loss"]
    
    AllReduce --> Average["global_loss = sum / dp_size"]
    Average --> Step["optimizer.step()"]
    NoReduce --> Step
    Step --> End["Next iteration"]
```

**Sources:** [examples/nanotron.py:75-95](), [tests/nanotron/train.py:132-152]()

### Gradient Accumulation with ZeRO

The DataParallel wrapper supports gradient accumulation through the `accum_steps` parameter:

```python
model, optimizer = DataParallel(
    model, 
    mpu=mpu, 
    optimizer=optimizer,
    zero_stage=2,
    accum_steps=4  # Accumulate gradients over 4 steps
)
```

With gradient accumulation:
- Forward/backward are called `accum_steps` times
- Gradients are accumulated locally
- `optimizer.step()` synchronizes and updates every `accum_steps` iterations

**Sources:** [nanorlhf/nanotron/utils/checkpoint.py:114]()

## Checkpoint Format with Parallelism

The checkpoint format varies based on the active parallelism strategies:

| Configuration | Checkpoint Files | Naming Pattern |
|--------------|-----------------|----------------|
| No parallelism | 1 file | `pytorch_model.bin` |
| TP and/or PP | TP×PP files | `pytorch_model_tp{rank}_pp{rank}.bin` |
| ZeRO-3 | DP files | `pytorch_model_zero3_dp{rank}.bin` |

**Sources:** [nanorlhf/nanotron/utils/checkpoint.py:198-214](), [nanorlhf/nanotron/utils/checkpoint.py:326-331]()

### Saving Parallelized Models

Two modes are available via `model.save_parallelized()`:

```python
# Save sharded checkpoints (one per TP/PP/DP rank)
model.save_parallelized(save_dir, merge_checkpoints=False)

# Save merged checkpoint (single file, only rank 0)
model.save_parallelized(save_dir, merge_checkpoints=True)
```

**Sources:** [examples/nanotron.py:103](), [examples/nanotron.py:121](), [nanorlhf/nanotron/utils/checkpoint.py:241-286]()

The merge process:
1. Creates a clean unwrapped model
2. Re-applies the same wrapper configuration
3. Loads the sharded state dict
4. Calls `deparallelize()` to materialize full parameters
5. Saves the consolidated state dict

**Sources:** [nanorlhf/nanotron/utils/checkpoint.py:61-152]()

### Loading Parallelized Models

Loading detects the checkpoint format based on available files:

```python
model.from_parallelized(load_dir)
```

The loader:
- Determines TP/PP/DP ranks from MPU
- Constructs the appropriate filename pattern
- Loads the local shard
- For ZeRO-3, loads into `flat_param` instead of `state_dict`

**Sources:** [examples/nanotron.py:117](), [nanorlhf/nanotron/utils/checkpoint.py:294-348]()

## HuggingFace Model Support

The wrappers are designed to work transparently with HuggingFace transformer models. Model-specific post-processing handles different output types:

```python
from transformers.modeling_outputs import (
    CausalLMOutputWithPast,
    SequenceClassifierOutputWithPast,
    TokenClassifierOutput,
    QuestionAnsweringModelOutput,
)
```

**Sources:** [nanorlhf/nanotron/utils/huggingface.py:7-14]()

### Output Types and Loss Computation

Different model types produce different outputs:

| Model Type | Output Class | Loss Computation |
|-----------|-------------|------------------|
| `*CausalLM` | `CausalLMOutputWithPast` | Shifted cross-entropy on logits |
| `*SequenceClassification` | `SequenceClassifierOutputWithPast` | MSE or cross-entropy on pooled logits |
| `*TokenClassification` | `TokenClassifierOutput` | Cross-entropy per token |
| `*QuestionAnswering` | `QuestionAnsweringModelOutput` | Start/end position loss |

**Sources:** [nanorlhf/nanotron/utils/huggingface.py:72-92](), [nanorlhf/nanotron/utils/huggingface.py:95-222]()

### Vocab Parallel Cross-Entropy

For causal language models, the loss computation uses a specialized vocab-parallel cross-entropy that splits the vocabulary across tensor parallel ranks:

```python
loss = maybe_vocab_parallel_cross_entropy(
    shift_logits,  # [B*S, V/tp_size]
    shift_labels,  # [B*S]
    mpu,
    tp_mode=ParallelMode.TENSOR
)
```

This avoids materializing the full vocabulary logits on each rank, reducing memory.

**Sources:** [nanorlhf/nanotron/utils/huggingface.py:140-146]()

---

# Page: Checkpoint Management

# Checkpoint Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/nanotron.py](examples/nanotron.py)
- [nanorlhf/nanotron/utils/checkpoint.py](nanorlhf/nanotron/utils/checkpoint.py)
- [nanorlhf/nanotron/utils/huggingface.py](nanorlhf/nanotron/utils/huggingface.py)
- [tests/nanotron/train.py](tests/nanotron/train.py)

</details>



## Purpose and Scope

This page documents the checkpoint save and load mechanisms in the nanotron module. Checkpoint management handles the serialization and deserialization of 3D-parallelized models, supporting both sharded and merged checkpoint formats. The system accommodates different parallelization strategies (Tensor Parallel, Pipeline Parallel, Data Parallel with ZeRO) and provides utilities to convert between formats.

For information about the parallelization wrappers themselves, see [Model Parallelization Wrappers](#4.1). For end-to-end training workflows that use checkpointing, see [SFT Training Workflow](#8.1) and [RL Training Workflow](#8.2).

## Checkpoint Format Overview

The checkpoint system supports two fundamental formats:

| Format | File Pattern | Use Case |
|--------|--------------|----------|
| **Merged** | `pytorch_model.bin` | Single file containing full model, used for deployment or inference |
| **Sharded (TP/PP)** | `pytorch_model_tp{tp_rank}_pp{pp_rank}.bin` | One file per TP/PP rank, used during distributed training |
| **Sharded (ZeRO-3)** | `pytorch_model_zero3_dp{dp_rank}.bin` | One file per DP rank containing flat_param, used with ZeRO-3 optimizer |

The choice between merged and sharded formats is controlled by the `merge_checkpoints` parameter in `save_parallelized()`. Sharded checkpoints preserve the exact state of each parallel rank, while merged checkpoints reconstruct the full model state by deparallelizing.

**Checkpoint Format Decision Tree**

```mermaid
graph TB
    Start["save_parallelized()"]
    CheckMerge{"merge_checkpoints<br/>parameter"}
    
    Start --> CheckMerge
    CheckMerge -->|"True"| Merge["save_parallelized_with_merge()"]
    CheckMerge -->|"False"| Shard["save_parallelized_without_merge()"]
    
    Merge --> CreateTemp["Create temporary<br/>model instance"]
    CreateTemp --> Parallelize["Apply wrappers<br/>and parallelize()"]
    Parallelize --> LoadState["Load current<br/>state_dict"]
    LoadState --> Deparallel["deparallelize()"]
    Deparallel --> SaveMerged["Save to<br/>pytorch_model.bin<br/>(rank 0 only)"]
    
    Shard --> CheckZero{"ZeRO stage == 3?"}
    CheckZero -->|"Yes"| SaveZero3["Save flat_param<br/>pytorch_model_zero3_dp{dp_rank}.bin"]
    CheckZero -->|"No"| CheckTPPP{"TP > 1 or PP > 1?"}
    CheckTPPP -->|"Yes"| SaveTPPP["Save shard<br/>pytorch_model_tp{tp}_pp{pp}.bin"]
    CheckTPPP -->|"No"| SaveSingle["Save to<br/>pytorch_model.bin<br/>(dp_rank 0 only)"]
    
    SaveMerged --> Barrier["Distributed barriers"]
    SaveZero3 --> Barrier
    SaveTPPP --> Barrier
    SaveSingle --> Barrier
```

Sources: [nanorlhf/nanotron/utils/checkpoint.py:241-292](), [nanorlhf/nanotron/utils/checkpoint.py:61-152](), [nanorlhf/nanotron/utils/checkpoint.py:154-218]()

## Core Save Operations

### save_parallelized Function

The `save_parallelized()` function is the main entry point for checkpoint saving. It is typically called as a method on a parallelized model instance.

**Function Signature:**
```python
def save_parallelized(
    self,
    mpu: MPU,
    save_directory: Union[str, os.PathLike],
    save_config: bool = True,
    state_dict: Optional[Dict[str, Any]] = None,
    save_function: Callable = torch.save,
    merge_checkpoints: bool = False,
)
```

**Key Parameters:**
- `mpu`: Model Parallel Unit managing process groups
- `save_directory`: Target directory for checkpoint files
- `merge_checkpoints`: If `True`, creates single merged checkpoint; if `False`, creates per-rank shards
- `state_dict`: Optional pre-computed state dictionary (if `None`, calls `self.state_dict()`)

The function performs safety checks (verifies not a rollout model, creates directory) and delegates to either `save_parallelized_with_merge()` or `save_parallelized_without_merge()` based on the `merge_checkpoints` parameter. After saving, it synchronizes all ranks using distributed barriers across TP, PP, and DP groups.

**Example Usage (from training script):**
```python
# Save sharded checkpoint during training
model.save_parallelized(shard_dir, merge_checkpoints=False)

# Save merged checkpoint for deployment
model.save_parallelized("./ckpt/merged_checkpoint", merge_checkpoints=True)
```

Sources: [nanorlhf/nanotron/utils/checkpoint.py:241-292](), [examples/nanotron.py:100-108](), [examples/nanotron.py:121-123]()

### Sharded Checkpoint Saving

The `save_parallelized_without_merge()` function saves model parameters as separate files for each parallel rank, preserving the distributed layout.

**Checkpoint Naming Logic:**

```mermaid
graph LR
    Check["Determine checkpoint filename"]
    CheckZero{"zero_stage == 3?"}
    CheckTPPP{"tp_world_size > 1<br/>or pp_world_size > 1?"}
    
    Check --> CheckZero
    CheckZero -->|"Yes"| Zero3Name["pytorch_model_zero3_dp{dp_rank}.bin"]
    CheckZero -->|"No"| CheckTPPP
    CheckTPPP -->|"Yes"| TPPPName["pytorch_model_tp{tp_rank}_pp{pp_rank}.bin"]
    CheckTPPP -->|"No"| CheckDP{"dp_rank == 0?"}
    CheckDP -->|"Yes"| SingleName["pytorch_model.bin"]
    CheckDP -->|"No"| NoSave["Do not save"]
```

**ZeRO-3 Handling:**
When `zero_stage == 3`, the function extracts the `flat_param` from the `__nanotron_zero_reducer__` attribute and saves it instead of the regular state_dict. This flat parameter contains the optimizer-partitioned weights for that DP rank:

```python
flat_param = reducer.flat_param.detach().cpu()
shard_state = {"flat_param": flat_param}
output_model_file = os.path.join(save_directory, f"pytorch_model_zero3_dp{dp_rank}.bin")
save_function(shard_state, output_model_file)
```

**Configuration Saving:**
Only the rank with `tp_rank == 0`, `pp_rank == 0`, and `dp_rank == 0` saves the model configuration using `config.save_pretrained()`. This ensures a single copy of config.json is written.

Sources: [nanorlhf/nanotron/utils/checkpoint.py:154-218](), [nanorlhf/nanotron/utils/checkpoint.py:199-206]()

### Merged Checkpoint Saving

The `save_parallelized_with_merge()` function consolidates all parallel shards into a single `pytorch_model.bin` file by reconstructing and deparallelizing the model.

**Merging Process:**

```mermaid
sequenceDiagram
    participant Orig as "Original Parallelized Model"
    participant Temp as "Temporary Model Instance"
    participant Wrappers as "Parallelization Wrappers"
    participant File as "pytorch_model.bin"
    
    Note over Orig: Model in parallelized state<br/>with sharded parameters
    
    Orig->>Temp: Create new model instance<br/>model.__class__(config)
    
    Note over Temp: Fresh model with<br/>unparallelized structure
    
    Orig->>Wrappers: Extract wrapper metadata<br/>from __nanotron_wrappers__
    Wrappers->>Temp: Apply TensorParallel
    Wrappers->>Temp: Apply PipelineParallel
    Wrappers->>Temp: Apply DataParallel
    
    Temp->>Temp: parallelize()
    
    alt ZeRO-3
        Orig->>Temp: load_zero3_flat_param()
    else Non-ZeRO-3
        Orig->>Temp: load_state_dict(state_dict)
    end
    
    Temp->>Temp: deparallelize()
    
    Note over Temp: Model now in merged state
    
    Temp->>File: Save merged state_dict<br/>(rank 0 only)
```

The key insight is that merging requires recreating the parallelization structure temporarily. The function:

1. Creates a fresh model instance using `self.__class__(self.config)`
2. Extracts parallelization metadata from `__nanotron_wrappers__`
3. Reapplies each wrapper (TensorParallel, PipelineParallel, DataParallel) with the same configuration
4. Calls `parallelize()` to initialize the parallel structure
5. Loads the current state (either via `load_state_dict()` or `load_zero3_flat_param()`)
6. Calls `deparallelize()` to merge all shards
7. Saves the resulting merged state_dict from rank 0 only

Sources: [nanorlhf/nanotron/utils/checkpoint.py:61-152](), [nanorlhf/nanotron/utils/checkpoint.py:90-132]()

## Core Load Operations

### from_parallelized Function

The `from_parallelized()` function loads checkpoint parameters into a parallelized model. Unlike saving, loading does not support a "merge on the fly" option—the checkpoint format must match the current parallelization configuration.

**Function Signature:**
```python
def from_parallelized(
    self,
    mpu: MPU,
    load_directory: Union[str, os.PathLike],
    strict: bool = False,
)
```

**Loading Logic:**

```mermaid
graph TB
    Start["from_parallelized()"]
    
    Start --> GetRanks["Get TP/PP/DP ranks<br/>and world sizes"]
    GetRanks --> CheckZero{"zero_stage == 3?"}
    
    CheckZero -->|"Yes"| DetermineZero["weights_name =<br/>pytorch_model_zero3_dp{dp_rank}.bin"]
    CheckZero -->|"No"| CheckTPPP{"tp_world_size > 1<br/>or pp_world_size > 1?"}
    
    CheckTPPP -->|"Yes"| DetermineTPPP["weights_name =<br/>pytorch_model_tp{tp_rank}_pp{pp_rank}.bin"]
    CheckTPPP -->|"No"| DetermineSingle["weights_name =<br/>pytorch_model.bin"]
    
    DetermineZero --> Load["Load checkpoint from<br/>os.path.join(load_directory, weights_name)"]
    DetermineTPPP --> Load
    DetermineSingle --> Load
    
    Load --> CheckLoadZero{"zero_stage == 3?"}
    CheckLoadZero -->|"Yes"| LoadZ3["load_zero3_flat_param()"]
    CheckLoadZero -->|"No"| LoadNormal["load_state_dict()"]
    
    LoadZ3 --> Done["Checkpoint loaded"]
    LoadNormal --> Done
```

The function determines the checkpoint filename based on the current parallelization configuration and loads the appropriate file. Each rank loads its own shard independently—there is no cross-rank communication during loading.

**Critical Requirement:** The checkpoint must have been saved with the same parallelization configuration (same TP, PP, DP sizes and ZeRO stage). If the configuration has changed, the checkpoint must first be converted using the merge-and-reshard workflow.

Sources: [nanorlhf/nanotron/utils/checkpoint.py:294-349](), [nanorlhf/nanotron/utils/checkpoint.py:326-346]()

### ZeRO-3 Flat Parameter Loading

For models trained with ZeRO-3, checkpoint loading uses the specialized `load_zero3_flat_param()` function. ZeRO-3 partitions model parameters across DP ranks and stores them in a single flattened tensor.

**ZeRO-3 State Dictionary Structure:**
```python
{
    "flat_param": torch.Tensor(...)  # Flattened, partitioned parameters
}
```

The loading process:

1. Retrieves the `__nanotron_zero_reducer__` attribute from the model
2. Extracts the local `flat_param` tensor reference
3. Loads the checkpoint's `flat_param` tensor
4. Verifies size compatibility: `loaded_flat.numel() == flat_param.numel()`
5. Copies the loaded data: `flat_param.data.copy_(loaded_flat)`

```mermaid
graph LR
    Ckpt["Checkpoint<br/>flat_param tensor"]
    Reducer["__nanotron_zero_reducer__"]
    Model["Model Parameters"]
    
    Ckpt -->|"1. Load from disk"| Loaded["Loaded tensor"]
    Reducer -->|"2. Get reference"| FlatParam["flat_param<br/>(pre-allocated)"]
    Loaded -->|"3. Verify numel()"| FlatParam
    FlatParam -->|"4. copy_()"| Model
    
    Note1["Each DP rank loads<br/>its own partition"]
```

After loading, the ZeRO-3 reducer automatically unflatters the parameters back to their original module structure during the next forward pass.

Sources: [nanorlhf/nanotron/utils/checkpoint.py:28-59](), [nanorlhf/nanotron/utils/checkpoint.py:343-346]()

## Checkpoint File Naming Conventions

The checkpoint system uses a deterministic naming scheme based on parallelization ranks:

| Parallelization Config | Filename Pattern | Example |
|------------------------|------------------|---------|
| Single GPU (no parallelism) | `pytorch_model.bin` | `pytorch_model.bin` |
| TP=2, PP=2 (no ZeRO-3) | `pytorch_model_tp{tp_rank}_pp{pp_rank}.bin` | `pytorch_model_tp0_pp1.bin` |
| ZeRO-3 with DP=4 | `pytorch_model_zero3_dp{dp_rank}.bin` | `pytorch_model_zero3_dp2.bin` |

**Total Number of Checkpoint Files:**
- **Merged format:** Always 1 file (`pytorch_model.bin`)
- **Sharded format:** Depends on parallelization:
  - TP × PP files (when TP > 1 or PP > 1, and ZeRO stage < 3)
  - DP files (when ZeRO stage = 3)
  - 1 file (when TP=1, PP=1, DP=1)

**Configuration File:**
The `config.json` file is saved alongside checkpoint files by the rank with all ranks equal to 0 (global rank 0). This file contains model architecture information and is saved via `config.save_pretrained(save_directory)`.

Sources: [nanorlhf/nanotron/utils/checkpoint.py:326-331](), [nanorlhf/nanotron/utils/checkpoint.py:184-189](), [nanorlhf/nanotron/utils/checkpoint.py:134-139]()

## Complete Checkpoint Workflow Example

The following example from the training scripts demonstrates the typical checkpoint save/load/merge workflow:

**Training with Sharded Checkpoints:**

```mermaid
sequenceDiagram
    participant Script as "Training Script"
    participant Model as "Parallelized Model"
    participant MPU as "MPU Instance"
    participant Disk as "Disk Storage"
    
    Note over Script: Training loop running
    
    Script->>Script: Check if (step + 1) % save_iter == 0
    Script->>Disk: Create directory<br/>./ckpt/global_step_{step+1}
    Script->>Model: save_parallelized(shard_dir,<br/>merge_checkpoints=False)
    
    Model->>MPU: Get rank information
    Model->>Disk: Each rank saves its shard<br/>pytorch_model_tp{tp}_pp{pp}.bin
    
    Model->>MPU: Barrier across TP group
    Model->>MPU: Barrier across PP group
    Model->>MPU: Barrier across DP group
    
    Script->>Disk: Write latest_checkpointed_iteration.txt
    
    Note over Script,Disk: Continue training...
```

**Merging Checkpoints for Deployment:**

```mermaid
sequenceDiagram
    participant Script as "Merge Script"
    participant Model as "Parallelized Model"
    participant Disk as "Disk Storage"
    
    Script->>Disk: Read latest_checkpointed_iteration.txt
    Note over Script: Identify latest checkpoint step
    
    Script->>Model: from_parallelized(shard_dir)
    Disk->>Model: Each rank loads its shard
    
    Script->>Model: save_parallelized(merged_dir,<br/>merge_checkpoints=True)
    
    Model->>Model: Create temporary model
    Model->>Model: Apply wrappers & parallelize()
    Model->>Model: Load current state
    Model->>Model: deparallelize()
    
    Model->>Disk: Rank 0 saves<br/>pytorch_model.bin
    
    Note over Script,Disk: Merged checkpoint ready<br/>for inference/deployment
```

**Code Example:**

Training with periodic sharded saves:
```python
# During training (examples/nanotron.py:100-108)
if (save_iter > 0) and ((step + 1) % save_iter == 0):
    shard_dir = f"./ckpt/global_step_{step+1}"
    tokenizer.save_pretrained(shard_dir)
    model.save_parallelized(shard_dir, merge_checkpoints=False)
    with open("./ckpt/latest_checkpointed_iteration.txt", "w") as f:
        f.write(str(step + 1))
```

Merging after training:
```python
# Checkpoint merging (examples/nanotron.py:111-125)
def merge_ckpt(model, tokenizer, mpu):
    latest_checkpoint_file = "./ckpt/latest_checkpointed_iteration.txt"
    with open(latest_checkpoint_file, "r") as f:
        latest_step = int(f.read().strip())
    shard_dir = f"./ckpt/global_step_{latest_step}"
    
    model.from_parallelized(shard_dir)
    model.save_parallelized("./ckpt/merged_checkpoint", merge_checkpoints=True)
    tokenizer.save_pretrained("./ckpt/merged_checkpoint")
```

Sources: [examples/nanotron.py:100-125](), [examples/nanotron.py:221-225]()

## Safety Checks and Rollout Model Restriction

The checkpoint system includes a safety mechanism to prevent saving/loading rollout models. Rollout models are used during RL training for generation and should not be checkpointed independently.

**Rollout Model Detection:**

The `raise_if_rollout_model()` function checks for rollout-specific parallel modes:

```python
def raise_if_rollout_model(self):
    found_rollout_group = False
    if hasattr(self, "__nanotron_wrappers__"):
        for parallel_mode, wrapper in self.__nanotron_wrappers__.items():
            if parallel_mode in [ParallelMode.ROLLOUT_TENSOR, ParallelMode.ROLLOUT_DATA]:
                found_rollout_group = True
                break
    
    if found_rollout_group:
        raise RuntimeError(
            "There's no reason to save/load a rollout model checkpoint to/from specific path."
            "Just use the original model path or name. 😅"
        )
```

This check is performed at the start of both `save_parallelized()` and `from_parallelized()` to ensure users don't accidentally checkpoint rollout workers, which would be redundant since rollout workers synchronize their weights from the actor model.

Sources: [nanorlhf/nanotron/utils/checkpoint.py:220-239](), [nanorlhf/nanotron/utils/checkpoint.py:267](), [nanorlhf/nanotron/utils/checkpoint.py:312]()

## Summary of Key Functions and Their Locations

| Function | Location | Purpose |
|----------|----------|---------|
| `save_parallelized()` | [nanorlhf/nanotron/utils/checkpoint.py:241-292]() | Main entry point for checkpoint saving |
| `save_parallelized_without_merge()` | [nanorlhf/nanotron/utils/checkpoint.py:154-218]() | Saves sharded checkpoints (one per rank) |
| `save_parallelized_with_merge()` | [nanorlhf/nanotron/utils/checkpoint.py:61-152]() | Saves merged checkpoint (single file) |
| `from_parallelized()` | [nanorlhf/nanotron/utils/checkpoint.py:294-349]() | Loads checkpoint into parallelized model |
| `load_zero3_flat_param()` | [nanorlhf/nanotron/utils/checkpoint.py:28-59]() | Loads ZeRO-3 flat parameter |
| `get_any_param_dtype()` | [nanorlhf/nanotron/utils/checkpoint.py:15-25]() | Determines model parameter dtype |
| `raise_if_rollout_model()` | [nanorlhf/nanotron/utils/checkpoint.py:220-239]() | Prevents checkpointing rollout models |

These functions work together to provide a comprehensive checkpoint management system that handles the complexity of 3D-parallelized models while maintaining compatibility with standard PyTorch model formats.

---

# Page: kernels: GPU Optimization Library

# kernels: GPU Optimization Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/one_step.png](assets/one_step.png)
- [nanorlhf/kernels/flash_attn_decode/ops.py](nanorlhf/kernels/flash_attn_decode/ops.py)
- [nanorlhf/kernels/flash_attn_decode/split_k.py](nanorlhf/kernels/flash_attn_decode/split_k.py)
- [nanorlhf/kernels/utils/vllm.py](nanorlhf/kernels/utils/vllm.py)
- [nanorlhf/nanosets/io/json_io.py](nanorlhf/nanosets/io/json_io.py)
- [nanorlhf/nanosets/utils.py](nanorlhf/nanosets/utils.py)
- [nanorlhf/nanovllm/core/scheduler.py](nanorlhf/nanovllm/core/scheduler.py)
- [nanorlhf/nanovllm/core/sequence.py](nanorlhf/nanovllm/core/sequence.py)

</details>



## Purpose and Scope

The `kernels` module provides a collection of custom Triton kernels optimized for Large Language Model (LLM) training and inference. These GPU operations are performance-critical components that directly impact throughput and memory efficiency. The module focuses on two primary areas: Flash Attention implementations for both prefill and decode phases, and efficient KV cache management operations.

This module is primarily consumed by **nanovllm** (see [nanovllm: High-Performance Inference Engine](#6)) for inference operations and by **nanoverl** (see [nanoverl: RLHF Training Framework](#7)) for training with attention optimizations. For the complete inference engine architecture that uses these kernels, see [LLM Engine and Model Runner Architecture](#6.1). For KV cache lifecycle and scheduling, see [Paged KV Cache and Context Management](#6.3).

**Sources:** [README.md:64-71](), [nanorlhf/kernels/flash_attn_decode/ops.py:1-324]()

---

## Architecture Overview

The kernels module is organized into several functional categories, each addressing specific computational bottlenecks in LLM workloads:

```mermaid
graph TB
    subgraph "Kernels Module Architecture"
        FlashAttn["flash_attn_varlen_func<br/>Variable-length prefill attention"]
        PagedDecode["flash_attn_decode_paged<br/>Paged decode attention"]
        SplitK["flash_attn_decode_kernel_split_k_paged<br/>Split-K kernel"]
        ReduceK["flash_attn_decode_kernel_reduce_k<br/>Reduce-K kernel"]
        
        StoreKV["store_kv_to_cache<br/>KV cache store operation"]
        LoadKV["load_kv_from_cache_prefill<br/>KV cache load operation"]
        
        Context["Context<br/>Global state for prefill/decode"]
        PagedForward["paged_flash_attention_forward<br/>Integration entrypoint"]
    end
    
    subgraph "Consumers"
        NanoVLLM["nanovllm<br/>Inference Engine"]
        NanoVerl["nanoverl<br/>Training Framework"]
    end
    
    FlashAttn --> PagedForward
    PagedDecode --> PagedForward
    SplitK --> PagedDecode
    ReduceK --> PagedDecode
    StoreKV --> PagedForward
    LoadKV --> PagedForward
    Context --> PagedForward
    
    PagedForward --> NanoVLLM
    PagedForward --> NanoVerl
```

**Kernel Categories:**

| Category | Purpose | Key Functions |
|----------|---------|---------------|
| **Flash Attention** | Memory-efficient attention computation | `flash_attn_varlen_func`, `flash_attn_decode_paged` |
| **Split-K/Reduce-K** | Parallelization for long sequences | `flash_attn_decode_kernel_split_k_paged`, `flash_attn_decode_kernel_reduce_k` |
| **KV Cache Ops** | Store/load key-value tensors | `store_kv_to_cache`, `load_kv_from_cache_prefill` |
| **Integration Layer** | Context management and dispatch | `Context`, `paged_flash_attention_forward` |

**Sources:** [nanorlhf/kernels/flash_attn_decode/ops.py:1-324](), [nanorlhf/kernels/utils/vllm.py:1-338]()

---

## Flash Attention Operations

### Variable-Length Prefill Attention

During the prefill phase, multiple sequences of varying lengths are processed simultaneously using packed batch representation. The `flash_attn_varlen_func` kernel handles this efficiently without padding overhead.

**Key characteristics:**
- **Input format:** Packed sequences with cumulative sequence length arrays (`cu_seq_lens_q`, `cu_seq_lens_k`)
- **Memory layout:** Contiguous tensor of shape `(total_tokens, num_heads, dim)` where `total_tokens` is the sum of all sequence lengths
- **Causal masking:** Applied automatically when `causal=True`
- **Zero padding overhead:** No padding tokens are processed

**Usage pattern in inference:**
```python
# From compute_prefill in nanorlhf/kernels/utils/vllm.py:96-171
output = flash_attn_varlen_func(
    q,                    # (total_q, num_heads, dim)
    k_bh,                 # (total_k, num_heads, dim) 
    v_bh,                 # (total_k, num_heads, dim)
    cu_seq_lens_q=cu_seq_lens_q,  # [0, len1, len1+len2, ...]
    cu_seq_lens_k=cu_seq_lens_k,
    max_seq_len_q=max_seq_len_q,
    max_seq_len_k=max_seq_len_k,
    softmax_scale=scaling,
    causal=is_causal,
)
```

**Sources:** [nanorlhf/kernels/utils/vllm.py:96-171]()

### Paged Decode Attention

The decode phase processes one token per sequence, requiring efficient access to the growing KV cache. The `flash_attn_decode_paged` function uses a paged memory layout to avoid memory fragmentation and enable preemption.

**Block structure:**
- **Block size:** 256 tokens (defined as `KVCACHE_BLOCK_SIZE`)
- **Block table:** Maps logical KV positions to physical memory blocks
- **Slot mapping:** Converts token positions to cache slots

**Invocation signature:**

[nanorlhf/kernels/flash_attn_decode/ops.py:42-73]()

```python
def flash_attn_decode_paged(
    q_bh: torch.Tensor,           # (batch*heads, 1, dim)
    k_slots: torch.Tensor,        # (num_slots, kv_heads, dim)
    v_slots: torch.Tensor,        # (num_slots, kv_heads, dim)
    block_tables: torch.Tensor,   # (batch, max_blocks)
    context_lens: torch.Tensor,   # (batch,)
    num_heads: int,
    kv_heads: int,
    causal: bool = True,
    softmax_scale: Optional[float] = None,
    block_size_k: int = 64,
    kv_block_size: int = KVCACHE_BLOCK_SIZE,
) -> torch.Tensor
```

**Two-stage execution:**

```mermaid
graph LR
    Query["Query<br/>(batch*heads, 1, dim)"] --> SplitK["Split-K Kernel<br/>Compute partial results"]
    KVCache["Paged KV Cache<br/>(num_slots, kv_heads, dim)"] --> SplitK
    BlockTable["Block Tables<br/>(batch, max_blocks)"] --> SplitK
    
    SplitK --> PartialOut["ez_dot_v<br/>max_q<br/>ez_sum"]
    PartialOut --> ReduceK["Reduce-K Kernel<br/>Aggregate splits"]
    ReduceK --> Output["Output<br/>(batch*heads, 1, dim)"]
```

**Sources:** [nanorlhf/kernels/flash_attn_decode/ops.py:42-173](), [nanorlhf/nanovllm/core/sequence.py:5]()

### Split-K Parallelization Strategy

For decode operations with long KV sequences, the Split-K approach parallelizes computation across the key/value dimension rather than the query dimension (which is always 1 during decode).

**Rationale (from kernel comments):**

[nanorlhf/kernels/flash_attn_decode/split_k.py:49-65]()

> Q. Why Split-K is needed for decoding?
> 
> In decoding, the query length (seq_len_q) is just 1 (for one token at a time), so it does not make sense to split along the query length dimension. However, the key/value cache can grow very long (seq_len_k) as more tokens are generated. To efficiently handle long key/value caches, we split along the key/value length dimension (Split-K).
>
> Q. Can we compute the final output directly in this kernel?
>
> No. We can't directly compute the final softmax output from partial results of each split, because softmax is a non-linear operation. To address this, we call Reduce-K kernel after this kernel. The Reduce-K kernel will aggregate the partial results from all splits to produce the final output.

**Split computation:**

| Stage | Kernel | Computation | Output |
|-------|--------|-------------|--------|
| 1. Split | `flash_attn_decode_kernel_split_k_paged` | Compute `exp(scores - max) * V` for each K split | `ez_dot_v`, `max_q`, `ez_sum` per split |
| 2. Reduce | `flash_attn_decode_kernel_reduce_k` | Aggregate across splits using online softmax | Final attention output |

**Heuristic for split_k selection:**

[nanorlhf/kernels/flash_attn_decode/ops.py:15-39]()

The `get_split_k` function determines the optimal number of splits based on batch size, number of heads, and sequence length. However, for CUDA graph compatibility, `split_k` is fixed to 1 in the current implementation [nanorlhf/kernels/flash_attn_decode/ops.py:78]().

**Sources:** [nanorlhf/kernels/flash_attn_decode/split_k.py:5-191](), [nanorlhf/kernels/flash_attn_decode/ops.py:15-39]()

---

## KV Cache Management

### Paged Memory Architecture

The KV cache uses a block-based allocation scheme to avoid memory fragmentation and enable efficient sequence preemption:

```mermaid
graph TB
    subgraph "Physical Memory"
        Block0["Block 0<br/>256 slots"]
        Block1["Block 1<br/>256 slots"]
        Block2["Block 2<br/>256 slots"]
        BlockN["Block N<br/>256 slots"]
    end
    
    subgraph "Logical Sequences"
        Seq0["Sequence 0<br/>512 tokens"]
        Seq1["Sequence 1<br/>300 tokens"]
    end
    
    subgraph "Block Tables"
        BT0["block_table[0] = [0, 1]"]
        BT1["block_table[1] = [2, N]"]
    end
    
    Seq0 --> BT0
    Seq1 --> BT1
    BT0 --> Block0
    BT0 --> Block1
    BT1 --> Block2
    BT1 --> BlockN
```

**Key parameters:**
- **KVCACHE_BLOCK_SIZE:** 256 tokens per block [nanorlhf/kernels/flash_attn_decode/ops.py:12]()
- **Cache layout:** `(num_blocks, block_size, kv_heads, head_dim)`
- **Slot mapping:** Maps token positions to `(block_id, offset_in_block)`

**Sources:** [nanorlhf/kernels/flash_attn_decode/ops.py:12](), [nanorlhf/nanovllm/core/sequence.py:49]()

### Store Operations

The `store_kv_to_cache` kernel writes new key and value states into the paged cache based on slot mapping:

**Prefill store pattern:**
```python
# Store all tokens in the prefill batch
store_kv_to_cache(
    key_states_not_repeated,    # (bsz, length, kv_heads, dim)
    value_states_not_repeated,
    key_cache,                  # (num_blocks, block_size, kv_heads, dim)
    value_cache,
    slot_mapping,               # (total_tokens,)
)
```

**Decode store pattern:**
```python
# Store only the last token (newly generated)
k_for_cache = key_states_not_repeated[:, -1:, :, :]
v_for_cache = value_states_not_repeated[:, -1:, :, :]
store_kv_to_cache(k_for_cache, v_for_cache, key_cache, value_cache, slot_mapping)
```

**Sources:** [nanorlhf/kernels/utils/vllm.py:64-93]()

### Load Operations

During prefill with cached KV (e.g., for RL training with prompt caching), the `load_kv_from_cache_prefill` kernel reconstructs key and value tensors from the block table:

**Load pattern:**
```python
k_bh, v_bh = load_kv_from_cache_prefill(
    context=context,
    cu_seq_lens_k=cu_seq_lens_k,
    key_cache=key_cache,
    value_cache=value_cache,
    num_heads=num_heads,
    dim=dim,
)
```

This is used when `context.block_tables is not None` during prefill [nanorlhf/kernels/utils/vllm.py:143-151](), indicating that KV states should be loaded from cache rather than computed fresh.

**Sources:** [nanorlhf/kernels/utils/vllm.py:143-151]()

---

## Integration with nanovllm

### Context Mechanism

The `Context` dataclass serves as global state that coordinates kernel selection and parameter passing between prefill and decode phases:

[nanorlhf/kernels/utils/vllm.py:14-26]()

```python
@dataclass
class Context:
    is_prefill: bool = False
    slot_mapping: Optional[torch.Tensor] = None
    context_lens: Optional[torch.Tensor] = None
    block_tables: Optional[torch.Tensor] = None
    cu_seq_lens_q: Optional[torch.Tensor] = None
    cu_seq_lens_k: Optional[torch.Tensor] = None
    max_seq_len_q: Optional[int] = None
    max_seq_len_k: Optional[int] = None
```

**Context lifecycle:**

```mermaid
sequenceDiagram
    participant ModelRunner
    participant set_context
    participant GLOBAL_CONTEXT
    participant paged_flash_attention_forward
    participant Kernel
    
    ModelRunner->>set_context: Configure for prefill/decode
    set_context->>GLOBAL_CONTEXT: Update state
    ModelRunner->>paged_flash_attention_forward: Forward pass
    paged_flash_attention_forward->>GLOBAL_CONTEXT: get_context()
    paged_flash_attention_forward->>Kernel: Dispatch appropriate kernel
    Kernel-->>paged_flash_attention_forward: Output
    paged_flash_attention_forward-->>ModelRunner: Attention output
```

**Usage pattern:**

[nanorlhf/kernels/utils/vllm.py:33-61]()

The context is set before each forward pass and provides all necessary metadata for kernel dispatch. The global `GLOBAL_CONTEXT` variable allows stateless kernel invocations while maintaining execution context.

**Sources:** [nanorlhf/kernels/utils/vllm.py:14-61]()

### Prefill vs Decode Execution Paths

The `paged_flash_attention_forward` function serves as the unified entrypoint for attention computation, dispatching to prefill or decode kernels based on context state:

**Dispatch logic:**

```mermaid
graph TB
    Entry["paged_flash_attention_forward<br/>Unified entrypoint"]
    
    GetCtx["get_context()"]
    StoreCheck{"slot_mapping<br/>not empty?"}
    Store["store_cache()<br/>Write new KV to cache"]
    
    PhaseCheck{"is_prefill?"}
    Prefill["compute_prefill()<br/>flash_attn_varlen_func"]
    Decode["compute_decode()<br/>flash_attn_decode_paged"]
    
    Entry --> GetCtx
    GetCtx --> StoreCheck
    StoreCheck -->|Yes| Store
    StoreCheck -->|No| PhaseCheck
    Store --> PhaseCheck
    PhaseCheck -->|True| Prefill
    PhaseCheck -->|False| Decode
    Prefill --> Output["Return attention output"]
    Decode --> Output
```

**Execution flow:**

| Phase | Context Checks | Kernel Path | KV Cache Behavior |
|-------|---------------|-------------|-------------------|
| **Prefill** | `is_prefill=True`, `cu_seq_lens_q` set | `compute_prefill` → `flash_attn_varlen_func` | Store all tokens via `slot_mapping` |
| **Decode** | `is_prefill=False`, `block_tables` set | `compute_decode` → `flash_attn_decode_paged` | Store only last token |

**Sources:** [nanorlhf/kernels/utils/vllm.py:236-337](), [nanorlhf/kernels/utils/vllm.py:96-171](), [nanorlhf/kernels/utils/vllm.py:174-233]()

---

## CUDA Graph Compatibility

CUDA graphs capture a sequence of kernel launches and replay them with minimal CPU overhead. The kernels module is designed for CUDA graph compatibility with specific considerations:

**Deprecated vs Graph-Compatible Kernels:**

The module includes a deprecated `flash_attn_decode` function [nanorlhf/kernels/flash_attn_decode/ops.py:177-323]() that loads KV tensors in Python before kernel invocation. This approach is incompatible with CUDA graphs because:

1. **Dynamic control flow:** Python-side KV loading introduces dynamic operations that cannot be captured
2. **Variable tensor shapes:** The loading logic adapts to sequence lengths

The current `flash_attn_decode_paged` function resolves this by:

1. **Direct cache access:** The kernel directly accesses the paged KV cache via block tables
2. **Fixed grid dimensions:** Split-K is fixed to 1 to ensure constant grid dimensions [nanorlhf/kernels/flash_attn_decode/ops.py:78]()
3. **No Python preprocessing:** All indexing logic is within the Triton kernel

**Design implications:**

[nanorlhf/kernels/flash_attn_decode/split_k.py:61-65]()

> Q. What is difference between this paged kernel and the deprecated kernel?
> 
> This kernel gets the huge KV cache directly and loads only the needed KV tensors based on the block table. But the deprecated kernel requires preloaded KV tensors by Python code. The problem is the KV cache loading function written in Python can not be used with CUDA graphs, because it has dynamic control flow.

**Sources:** [nanorlhf/kernels/flash_attn_decode/ops.py:77-78](), [nanorlhf/kernels/flash_attn_decode/split_k.py:61-65](), [nanorlhf/kernels/flash_attn_decode/ops.py:204-205]()

---

## Summary

The `kernels` module provides three critical GPU optimizations for nanoRLHF:

1. **Flash Attention implementations** with separate optimized paths for prefill (variable-length batching) and decode (paged access) phases
2. **Split-K/Reduce-K parallelization** to handle long KV sequences efficiently during decode
3. **Paged KV cache operations** with 256-token block granularity for memory efficiency and preemption support

These kernels integrate seamlessly with nanovllm's inference engine through the `Context` mechanism, which coordinates prefill/decode dispatch and manages metadata flow. The design prioritizes CUDA graph compatibility by moving all dynamic logic into Triton kernels and maintaining fixed grid dimensions.

**Sources:** [nanorlhf/kernels/flash_attn_decode/ops.py:1-324](), [nanorlhf/kernels/flash_attn_decode/split_k.py:1-344](), [nanorlhf/kernels/utils/vllm.py:1-338]()

---

# Page: Flash Attention and Paged Attention

# Flash Attention and Paged Attention

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nanorlhf/kernels/flash_attn_decode/ops.py](nanorlhf/kernels/flash_attn_decode/ops.py)
- [nanorlhf/kernels/flash_attn_decode/split_k.py](nanorlhf/kernels/flash_attn_decode/split_k.py)
- [nanorlhf/kernels/utils/vllm.py](nanorlhf/kernels/utils/vllm.py)
- [nanorlhf/nanovllm/core/scheduler.py](nanorlhf/nanovllm/core/scheduler.py)
- [nanorlhf/nanovllm/core/sequence.py](nanorlhf/nanovllm/core/sequence.py)

</details>



## Purpose and Scope

This document covers the GPU optimization kernels that enable efficient attention computation in nanoRLHF's inference engine. Specifically, it explains:

- **Flash Attention with Split-K**: Memory-efficient attention computation optimized for the decode phase using parallel computation along the key/value dimension
- **Paged KV Cache**: Block-based memory management for storing key/value tensors, enabling efficient memory allocation and CUDA graph compatibility
- **Prefill vs Decode Execution**: How the system switches between different attention implementations based on generation phase

For information about how these kernels integrate into the inference engine's execution flow, see [Sequence Scheduling and Lifecycle](#6.2) and [Paged KV Cache and Context Management](#6.3). For the broader optimization library context, see [kernels: GPU Optimization Library](#5).

**Sources**: [nanorlhf/kernels/flash_attn_decode/ops.py:1-324](), [nanorlhf/kernels/flash_attn_decode/split_k.py:1-344](), [nanorlhf/kernels/utils/vllm.py:1-338]()

---

## Flash Attention Split-K Architecture

Flash Attention in nanoRLHF uses a Split-K parallelization strategy specifically optimized for the decode phase of LLM inference. During decoding, each step generates only one token per sequence (query length = 1), but the KV cache grows with every generated token, creating a performance bottleneck.

### Why Split-K for Decoding

```mermaid
graph TB
    subgraph "Prefill Phase"
        P1["Query: [batch, seq_len, heads, dim]<br/>seq_len >> 1"]
        P2["Key/Value: [batch, seq_len, heads, dim]"]
        P3["Parallelize along<br/>query dimension"]
        P1 --> P3
        P2 --> P3
    end
    
    subgraph "Decode Phase"
        D1["Query: [batch, 1, heads, dim]<br/>seq_len = 1"]
        D2["KV Cache: [batch, cached_len, heads, dim]<br/>cached_len grows over time"]
        D3["Cannot parallelize query<br/>Must parallelize K/V (Split-K)"]
        D1 --> D3
        D2 --> D3
    end
    
    style P1 fill:#f9f9f9
    style D1 fill:#f9f9f9
    style D2 fill:#fff4e1
    style D3 fill:#ffe1ff
```

**Explanation**: In prefill, the query sequence is long enough to parallelize across. In decode, query length is 1, so parallelization must occur along the key/value cache dimension instead.

**Sources**: [nanorlhf/kernels/flash_attn_decode/split_k.py:46-66](), [nanorlhf/kernels/flash_attn_decode/ops.py:15-39]()

### Two-Stage Computation

The Split-K approach uses two kernels to handle the non-linearity of softmax:

| Stage | Kernel | Function | Output |
|-------|--------|----------|--------|
| 1. Split | `flash_attn_decode_kernel_split_k_paged` | Computes partial attention for each K/V split | `ez_dot_v`, `max_q`, `ez_sum` per split |
| 2. Reduce | `flash_attn_decode_kernel_reduce_k` | Aggregates partial results across splits | Final attention output |

```mermaid
graph LR
    Q["Query<br/>[bh, 1, dim]"]
    KV["KV Cache<br/>[slots, kv_heads, dim]"]
    
    Q --> Split1["Split 0:<br/>K[0:n/k]"]
    Q --> Split2["Split 1:<br/>K[n/k:2n/k]"]
    Q --> Split3["Split k-1:<br/>K[...]"]
    
    KV --> Split1
    KV --> Split2
    KV --> Split3
    
    Split1 --> P1["Partial:<br/>ez_dot_v_0<br/>max_q_0<br/>ez_sum_0"]
    Split2 --> P2["Partial:<br/>ez_dot_v_1<br/>max_q_1<br/>ez_sum_1"]
    Split3 --> P3["Partial:<br/>ez_dot_v_k<br/>max_q_k<br/>ez_sum_k"]
    
    P1 --> Reduce["Reduce Kernel:<br/>Aggregate with<br/>numerically stable softmax"]
    P2 --> Reduce
    P3 --> Reduce
    
    Reduce --> Output["Output<br/>[bh, 1, dim]"]
    
    style Split1 fill:#e1f5ff
    style Split2 fill:#e1f5ff
    style Split3 fill:#e1f5ff
    style Reduce fill:#c8e6c9
```

**Why two kernels?** Softmax is a non-linear operation: `softmax(x) = exp(x) / sum(exp(x))`. You cannot compute the final softmax from partial sums alone. Instead, the split kernel tracks `exp(scores - max) * values`, `exp(scores - max)`, and `max` separately. The reduce kernel then combines these using numerically stable aggregation.

**Sources**: [nanorlhf/kernels/flash_attn_decode/split_k.py:46-66](), [nanorlhf/kernels/flash_attn_decode/ops.py:42-173]()

---

## Paged KV Cache Architecture

The paged KV cache organizes memory into fixed-size blocks, enabling efficient allocation and CUDA graph compatibility. This is crucial for handling variable-length sequences without fragmentation.

### Block-Based Memory Layout

```mermaid
graph TB
    subgraph "Physical KV Cache Memory"
        KC["key_cache<br/>[num_blocks, block_size, kv_heads, dim]<br/>e.g. [1000, 256, 8, 128]"]
        VC["value_cache<br/>[num_blocks, block_size, kv_heads, dim]"]
    end
    
    subgraph "Sequence Block Table Mapping"
        S1["Sequence 0<br/>token_ids: [1,2,3,...,800]<br/>num_blocks: 4"]
        S2["Sequence 1<br/>token_ids: [10,20,...,400]<br/>num_blocks: 2"]
        
        BT1["block_table[0] = [5, 12, 7, 23]"]
        BT2["block_table[1] = [8, 15, -1, -1]"]
        
        S1 --> BT1
        S2 --> BT2
    end
    
    BT1 --> KC
    BT2 --> KC
    
    subgraph "Block Manager"
        Free["Free blocks: [0,1,2,3,4,6,9,...]"]
        Alloc["allocate()<br/>deallocate()<br/>can_allocate()"]
        Free --> Alloc
    end
    
    Alloc --> BT1
    Alloc --> BT2
    
    style KC fill:#ffccbc
    style VC fill:#ffccbc
    style BT1 fill:#e1f5ff
    style BT2 fill:#e1f5ff
```

**Key Constants**:
- `KVCACHE_BLOCK_SIZE = 256` tokens per block (defined in [nanorlhf/kernels/flash_attn_decode/ops.py:12]())
- Each sequence maintains a `block_table` mapping logical block indices to physical block IDs
- Block tables are padded with `-1` for unused slots

**Sources**: [nanorlhf/kernels/flash_attn_decode/ops.py:12](), [nanorlhf/nanovllm/core/sequence.py:29-214](), [nanorlhf/nanovllm/core/scheduler.py:8-132]()

### Sequence Block Table Management

The `Sequence` class manages block table allocation for each generation request:

| Attribute | Type | Purpose |
|-----------|------|---------|
| `block_table` | `list[int]` | Physical block IDs allocated to this sequence |
| `block_size` | `int` | Tokens per block (256) |
| `num_blocks` | `int` | Total blocks needed: `⌈num_tokens / block_size⌉` |
| `num_cached_blocks` | `int` | Blocks already stored: `num_cached_tokens // block_size` |
| `last_block_num_tokens` | `int` | Tokens in last block: `num_tokens % block_size` |

```mermaid
graph LR
    subgraph "Sequence State"
        Seq["Sequence<br/>token_ids = [1,2,3,...,550]<br/>num_tokens = 550"]
    end
    
    subgraph "Block Calculation"
        Calc["num_blocks = ⌈550/256⌉ = 3<br/>block[0]: tokens 0-255<br/>block[1]: tokens 256-511<br/>block[2]: tokens 512-549 (38 tokens)"]
    end
    
    subgraph "Block Table"
        BT["block_table = [7, 12, 5]<br/>Maps to physical blocks"]
    end
    
    Seq --> Calc
    Calc --> BT
    
    subgraph "Physical Memory Access"
        P1["Block 7: tokens 0-255"]
        P2["Block 12: tokens 256-511"]
        P3["Block 5: tokens 512-549"]
    end
    
    BT --> P1
    BT --> P2
    BT --> P3
```

**Sources**: [nanorlhf/nanovllm/core/sequence.py:29-166]()

### Slot Mapping for Cache Access

During attention computation, the kernel needs to map from token indices to physical cache locations. This is done via `slot_mapping`:

```python
# For token at position kv_idx in the sequence:
block_idx = kv_idx // kv_block_size  # Which logical block?
block_off = kv_idx % kv_block_size   # Offset within block
page_id = block_table[block_idx]     # Physical block ID
slot = page_id * kv_block_size + block_off  # Physical slot index
```

**Implementation in kernel**: [nanorlhf/kernels/flash_attn_decode/split_k.py:134-141]()

**Sources**: [nanorlhf/kernels/flash_attn_decode/split_k.py:130-173]()

---

## Split-K Kernel Implementation

### Kernel Grid Organization

The `flash_attn_decode_kernel_split_k_paged` uses a 3D launch grid:

```mermaid
graph TB
    subgraph "Kernel Launch Grid"
        Grid["grid = (q_blocks, batch*heads, split_k)"]
        
        P0["program_id(0)<br/>Query block index"]
        P1["program_id(1)<br/>Batch-head index (bh)"]
        P2["program_id(2)<br/>Split-K index"]
        
        Grid --> P0
        Grid --> P1
        Grid --> P2
    end
    
    subgraph "Index Decomposition"
        BH["bh = program_id(1)"]
        B["batch = bh // num_heads"]
        H["head = bh % num_heads"]
        KVH["kv_head = head // group_size"]
        
        BH --> B
        BH --> H
        H --> KVH
    end
    
    subgraph "K/V Range Assignment"
        Split["split_id = program_id(2)"]
        Range["k_low = split_id * block_n_per_split<br/>k_high = min((split_id+1) * block_n_per_split, seq_len_k)"]
        
        Split --> Range
    end
    
    style Grid fill:#e1f5ff
    style Range fill:#c8e6c9
```

**Sources**: [nanorlhf/kernels/flash_attn_decode/split_k.py:67-102]()

### Paged KV Loading

The kernel directly accesses the large KV cache tensor using block tables, avoiding Python-side loading:

```mermaid
sequenceDiagram
    participant K as "Kernel Thread"
    participant BT as "block_tables[batch]"
    participant KC as "k_cache[slot, kv_head, dim]"
    
    Note over K: For each kv_idx in [k_low, k_high)
    
    K->>K: block_idx = kv_idx // kv_block_size
    K->>K: block_off = kv_idx % kv_block_size
    
    K->>BT: page_id = block_tables[batch][block_idx]
    BT-->>K: physical block ID
    
    K->>K: slot = page_id * kv_block_size + block_off
    
    K->>KC: k_tile = k_cache[slot, kv_head, :]
    KC-->>K: key tensor
    
    K->>K: scores = q @ k_tile.T * softmax_scale
```

**Key advantage**: This approach is CUDA graph compatible because all memory accesses are direct tensor indexing with no Python control flow. The deprecated `flash_attn_decode` function required Python to preload KV tensors, which broke CUDA graphs.

**Sources**: [nanorlhf/kernels/flash_attn_decode/split_k.py:130-152](), [nanorlhf/kernels/flash_attn_decode/ops.py:61-65]()

### Numerically Stable Softmax Aggregation

The kernel maintains running statistics for numerically stable softmax:

| Variable | Purpose | Update Rule |
|----------|---------|-------------|
| `max_q` | Maximum score seen | `new_max = max(max_q, current_max)` |
| `ez_sum` | Sum of exponentials | `ez_sum = ez_sum * exp(max_q - new_max) + sum(current_ez)` |
| `ez_dot_v` | Weighted value sum | `ez_dot_v = ez_dot_v * exp(max_q - new_max) + ez @ v` |

**Mathematical formulation**:
```
For new scores: s_new = Q @ K^T
current_ez = exp(s_new - new_max)
rescale = exp(old_max - new_max)

ez_sum_new = ez_sum_old * rescale + sum(current_ez)
ez_dot_v_new = ez_dot_v_old * rescale + current_ez @ V
```

This ensures numerical stability even with very large or very small attention scores by tracking the maximum and rescaling accordingly.

**Sources**: [nanorlhf/kernels/flash_attn_decode/split_k.py:154-172]()

---

## Prefill vs Decode Execution Paths

The system uses a global `Context` object to switch between prefill and decode attention implementations:

```mermaid
graph TB
    Request["Generation Request"]
    
    Request --> Check{is_prefill?}
    
    Check -->|True| Prefill["Prefill Phase<br/>Initial prompt processing"]
    Check -->|False| Decode["Decode Phase<br/>Token-by-token generation"]
    
    subgraph "Prefill Path"
        Prefill --> SetPrefill["set_context(is_prefill=True,<br/>cu_seq_lens_q, cu_seq_lens_k,<br/>slot_mapping)"]
        SetPrefill --> FlashVarlen["flash_attn_varlen_func<br/>Variable-length batch attention"]
        FlashVarlen --> StoreKV1["store_kv_to_cache<br/>Store all prompt KVs"]
    end
    
    subgraph "Decode Path"
        Decode --> SetDecode["set_context(is_prefill=False,<br/>block_tables, context_lens,<br/>slot_mapping)"]
        SetDecode --> FlashPaged["flash_attn_decode_paged<br/>Split-K paged attention"]
        FlashPaged --> StoreKV2["store_kv_to_cache<br/>Store last token KV only"]
    end
    
    StoreKV1 --> Output["Generation Output"]
    StoreKV2 --> Output
    
    style SetPrefill fill:#e1f5ff
    style SetDecode fill:#c8e6c9
    style FlashVarlen fill:#fff4e1
    style FlashPaged fill:#ffccbc
```

**Sources**: [nanorlhf/kernels/utils/vllm.py:14-62](), [nanorlhf/kernels/utils/vllm.py:236-337]()

### Context Global State

The `Context` dataclass maintains execution state:

| Field | Prefill | Decode |
|-------|---------|--------|
| `is_prefill` | `True` | `False` |
| `cu_seq_lens_q` | Cumulative query lengths | `None` |
| `cu_seq_lens_k` | Cumulative key lengths | `None` |
| `max_seq_len_q` | Max query length | `None` |
| `max_seq_len_k` | Max key length | `None` |
| `block_tables` | Optional (for cached prefill) | Required |
| `context_lens` | `None` | Required |
| `slot_mapping` | For storing prompt KVs | For storing new token KV |

```mermaid
graph TB
    subgraph "Context Structure"
        CTX["GLOBAL_CONTEXT: Context"]
        
        CTX --> P["Prefill Fields:<br/>cu_seq_lens_q, cu_seq_lens_k<br/>max_seq_len_q, max_seq_len_k"]
        CTX --> D["Decode Fields:<br/>block_tables, context_lens"]
        CTX --> C["Common Fields:<br/>is_prefill, slot_mapping"]
    end
    
    subgraph "Access Functions"
        Get["get_context()"]
        Set["set_context(...)"]
        Reset["reset_context()"]
    end
    
    Get --> CTX
    Set --> CTX
    Reset --> CTX
    
    subgraph "Usage in Forward"
        Fwd["paged_flash_attention_forward"]
        Fwd --> Get
        Get --> Branch{context.is_prefill?}
        Branch -->|True| CP["compute_prefill"]
        Branch -->|False| CD["compute_decode"]
    end
```

**Sources**: [nanorlhf/kernels/utils/vllm.py:14-62]()

### Prefill Implementation

Prefill uses variable-length attention to process multiple sequences of different lengths in a single batch:

```python
# Prefill processes all prompt tokens at once
q = query_states.reshape(-1, num_heads, dim)  # Flatten to [total_tokens, heads, dim]

output = flash_attn_varlen_func(
    q, k, v,
    cu_seq_lens_q=cu_seq_lens_q,  # [0, len1, len1+len2, ...]
    cu_seq_lens_k=cu_seq_lens_k,
    max_seq_len_q=max_seq_len_q,
    max_seq_len_k=max_seq_len_k,
    softmax_scale=scaling,
    causal=is_causal,
)
```

**Key insight**: `cu_seq_lens` (cumulative sequence lengths) allows the kernel to know where each sequence's tokens begin and end in the flattened tensor. This enables efficient packed batching without padding.

**Sources**: [nanorlhf/kernels/utils/vllm.py:96-171]()

### Decode Implementation

Decode uses paged attention with block tables:

```python
# Decode processes one token per sequence
q_bh = query_states.reshape(batch_size * num_heads, 1, dim)

# Reshape cache to slot-based access
k_slots = key_cache.view(num_slots, kv_heads, dim)
v_slots = value_cache.view(num_slots, kv_heads, dim)

output = flash_attn_decode_paged(
    q_bh=q_bh,
    k_slots=k_slots,
    v_slots=v_slots,
    block_tables=block_tables,  # [batch, max_blocks]
    context_lens=context_lens,   # [batch]
    num_heads=num_heads,
    kv_heads=kv_heads,
    causal=is_causal,
    softmax_scale=scaling,
)
```

**Key insight**: The kernel directly indexes into `k_slots` and `v_slots` using block tables, enabling efficient memory access patterns and CUDA graph compatibility.

**Sources**: [nanorlhf/kernels/utils/vllm.py:174-233]()

---

## CUDA Graph Compatibility

CUDA graphs capture kernel launches for replay, eliminating launch overhead. However, they require static control flow and memory access patterns.

### Design Constraints

| Constraint | Paged Implementation | Deprecated Implementation |
|------------|---------------------|--------------------------|
| Control Flow | All paths use same kernels | Dynamic KV loading in Python |
| Memory Access | Direct indexing via block tables | Python pre-loads KV tensors |
| Split-K Value | Fixed `split_k=1` for graphs | Dynamic `split_k` calculation |
| Tensor Shapes | Pre-allocated max size | Variable based on sequence length |

```mermaid
graph TB
    subgraph "CUDA Graph Friendly (flash_attn_decode_paged)"
        G1["Fixed split_k = 1"]
        G2["Pre-allocated tensors<br/>with max_num_blocks"]
        G3["Direct cache indexing<br/>in kernel"]
        G4["Block table on GPU<br/>No Python control flow"]
        
        G1 --> Compatible1["✓ CUDA Graph Compatible"]
        G2 --> Compatible1
        G3 --> Compatible1
        G4 --> Compatible1
    end
    
    subgraph "CUDA Graph Incompatible (flash_attn_decode - deprecated)"
        D1["Dynamic split_k<br/>calculation in Python"]
        D2["Python loads KV<br/>from cache"]
        D3["Variable-size tensors"]
        
        D1 --> Incompatible["✗ Breaks CUDA Graphs"]
        D2 --> Incompatible
        D3 --> Incompatible
    end
    
    style Compatible1 fill:#c8e6c9
    style Incompatible fill:#ffccbc
```

**Trade-off**: Fixed `split_k=1` may be suboptimal for very long sequences, but enables CUDA graph capture for significant performance gains on typical workloads.

**Sources**: [nanorlhf/kernels/flash_attn_decode/ops.py:61-65](), [nanorlhf/kernels/flash_attn_decode/ops.py:78](), [nanorlhf/kernels/flash_attn_decode/ops.py:176-206]()

---

## Integration with nanovllm

The attention kernels integrate with the inference engine through the `paged_flash_attention_forward` function:

```mermaid
graph TB
    subgraph "Model Forward Pass"
        Model["Qwen3Model<br/>transformer layers"]
        Attn["Qwen3FlashAttention2<br/>attention module"]
        
        Model --> Attn
    end
    
    subgraph "Monkey-Patched Forward"
        Attn --> Patched["_flash_attention_forward<br/>= paged_flash_attention_forward"]
    end
    
    subgraph "Context-Aware Execution"
        Patched --> GetCtx["get_context()"]
        GetCtx --> Check{is_prefill?}
        
        Check -->|Yes| PF["compute_prefill<br/>flash_attn_varlen_func"]
        Check -->|No| DF["compute_decode<br/>flash_attn_decode_paged"]
    end
    
    subgraph "KV Cache Management"
        KC["key_cache, value_cache<br/>attributes on attention module"]
        
        PF --> Store1["store_kv_to_cache<br/>all prompt tokens"]
        DF --> Store2["store_kv_to_cache<br/>last token only"]
        
        Store1 --> KC
        Store2 --> KC
    end
    
    PF --> Output["Attention Output"]
    DF --> Output
```

**Monkey-patching mechanism**: The engine replaces the `_flash_attention_forward` method on attention modules with `paged_flash_attention_forward`, which checks the global context and routes to the appropriate kernel.

**Sources**: [nanorlhf/kernels/utils/vllm.py:236-337]()

### KV Cache Storage

The `store_kv_to_cache` function is called during both prefill and decode:

```mermaid
sequenceDiagram
    participant F as "paged_flash_attention_forward"
    participant S as "store_cache"
    participant K as "store_kv_to_cache kernel"
    participant C as "key_cache/value_cache"
    
    alt Prefill
        F->>S: All prompt key/value states
        S->>K: slot_mapping for all tokens
        K->>C: Store KVs at mapped slots
    else Decode
        F->>S: Last token key/value only
        Note over F,S: key_states[:, -1:, :, :]
        S->>K: slot_mapping for new token
        K->>C: Store KV at mapped slot
    end
```

**Key difference**: Prefill stores KVs for all prompt tokens, while decode stores only the newly generated token. Both use the same `store_kv_to_cache` kernel with different `slot_mapping` tensors.

**Sources**: [nanorlhf/kernels/utils/vllm.py:64-94]()

---

## Performance Characteristics

### Memory Efficiency

| Component | Memory Usage | Benefit |
|-----------|--------------|---------|
| Paged KV Cache | Fixed `num_blocks * block_size * kv_heads * dim` | No memory fragmentation |
| Block Tables | `batch * max_blocks * 4 bytes` | Minimal overhead |
| Split-K Buffers | `bh * split_k * seq_len * dim * 4 bytes` | Temporary, reused across calls |

**Example calculation** (8 sequences, 2048 max blocks, 256 block size):
- KV cache: `2048 * 256 * 8 * 128 * 2 * 2 bytes = 2.15 GB`
- Block tables: `8 * (2048/256) * 4 bytes = 256 bytes`
- Split-K buffers (split_k=1): `8 * 32 * 1 * 16 * 128 * 4 bytes = 2.1 MB`

**Sources**: [nanorlhf/kernels/flash_attn_decode/ops.py:88-93]()

### Computational Efficiency

The Split-K approach with `split_k=1` (CUDA graph mode) effectively serializes the KV cache access per batch-head. For typical workloads:

- **Prefill**: Parallelizes across prompt tokens (large parallelism)
- **Decode with split_k=1**: Each (batch, head) pair processes its entire KV cache sequentially
- **Decode with split_k>1**: Would parallelize across KV dimension but breaks CUDA graphs

**Trade-off justification**: CUDA graph capture eliminates ~1-2ms of kernel launch overhead per step, which outweighs the benefit of higher split-K parallelism for typical sequence lengths (<4096 tokens).

**Sources**: [nanorlhf/kernels/flash_attn_decode/ops.py:15-39](), [nanorlhf/kernels/flash_attn_decode/ops.py:78]()

---

## Summary

The flash attention and paged KV cache implementation in nanoRLHF provides:

1. **Split-K Decoding**: Parallelizes attention computation along the KV dimension for efficient one-token-at-a-time generation
2. **Paged Memory**: Block-based KV cache management eliminates fragmentation and enables efficient memory allocation
3. **CUDA Graph Compatibility**: Fixed split-K and kernel-side block table indexing enable graph capture for reduced overhead
4. **Unified Interface**: Single `paged_flash_attention_forward` function handles both prefill and decode via global context

The key innovation is the paged kernel design ([nanorlhf/kernels/flash_attn_decode/split_k.py:6-191]()), which directly accesses the KV cache using block tables without Python intervention, enabling CUDA graph compatibility while maintaining memory efficiency through paging.

---

# Page: nanovllm: High-Performance Inference Engine

# nanovllm: High-Performance Inference Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/one_step.png](assets/one_step.png)
- [nanorlhf/nanosets/io/json_io.py](nanorlhf/nanosets/io/json_io.py)
- [nanorlhf/nanosets/utils.py](nanorlhf/nanosets/utils.py)
- [nanorlhf/nanovllm/core/llm_engine.py](nanorlhf/nanovllm/core/llm_engine.py)
- [nanorlhf/nanovllm/core/model_runner.py](nanorlhf/nanovllm/core/model_runner.py)
- [nanorlhf/nanovllm/utils/config.py](nanorlhf/nanovllm/utils/config.py)
- [tests/nanovllm/test_llm_engine.py](tests/nanovllm/test_llm_engine.py)

</details>



## Purpose and Scope

`nanovllm` is a minimal, educational implementation of a high-performance inference engine for large language models. It provides fast text generation through key optimizations including paged KV cache management, continuous batching, and CUDA graph acceleration. The module is inspired by [vLLM](https://github.com/vllm-project/vllm) and [nano-vllm](https://github.com/GeeeekExplorer/nano-vllm), focusing on clarity over production features.

This page covers the overall architecture and integration of `nanovllm` within the nanoRLHF system. For detailed explanations of specific subsystems:
- **LLM Engine and Model Runner Architecture** → [6.1](#6.1)
- **Sequence Scheduling and Lifecycle** → [6.2](#6.2)
- **Paged KV Cache and Context Management** → [6.3](#6.3)

`nanovllm` is primarily used by `nanoverl` ([7](#7)) for fast rollout generation during RLHF training, but can also be used standalone for inference tasks.

**Sources:** [README.md:72-79](), [nanorlhf/nanovllm/core/llm_engine.py:1-254]()

---

## System Architecture Overview

The `nanovllm` inference engine consists of three hierarchical layers that coordinate to provide efficient distributed LLM inference:

```mermaid
graph TB
    User["User/Application"]
    
    subgraph "Orchestration Layer"
        LLMEngine["LLMEngine<br/>(Driver Process)"]
        Scheduler1["Scheduler (DP=0)"]
        Scheduler2["Scheduler (DP=1)"]
    end
    
    subgraph "Execution Layer - Data Parallel Rank 0"
        MR0_0["ModelRunner<br/>(DP=0, TP=0)"]
        MR0_1["ModelRunner<br/>(DP=0, TP=1)"]
    end
    
    subgraph "Execution Layer - Data Parallel Rank 1"
        MR1_0["ModelRunner<br/>(DP=1, TP=0)"]
        MR1_1["ModelRunner<br/>(DP=1, TP=1)"]
    end
    
    subgraph "Model Layer"
        Model0["TensorParallel<br/>Wrapped Model"]
        Model1["TensorParallel<br/>Wrapped Model"]
    end
    
    User -->|"generate(prompts)"| LLMEngine
    LLMEngine -->|"manages"| Scheduler1
    LLMEngine -->|"manages"| Scheduler2
    
    Scheduler1 -->|"schedule()"| MR0_0
    Scheduler1 -->|"schedule()"| MR0_1
    Scheduler2 -->|"schedule()"| MR1_0
    Scheduler2 -->|"schedule()"| MR1_1
    
    MR0_0 -->|"run(sequences)"| Model0
    MR0_1 -->|"run(sequences)"| Model0
    MR1_0 -->|"run(sequences)"| Model1
    MR1_1 -->|"run(sequences)"| Model1
    
    MR0_0 -.->|"NCCL all_gather"| MR0_1
    MR1_0 -.->|"NCCL all_gather"| MR1_1
```

**Sources:** [nanorlhf/nanovllm/core/llm_engine.py:16-119](), [nanorlhf/nanovllm/core/model_runner.py:15-82]()

---

## Core Components and Responsibilities

| Component | Type | Location | Responsibility |
|-----------|------|----------|----------------|
| `LLMEngine` | Driver Class | [nanorlhf/nanovllm/core/llm_engine.py:16-254]() | Orchestrates distributed inference, manages schedulers, coordinates ModelRunners |
| `ModelRunner` | `@nanoray.remote` Actor | [nanorlhf/nanovllm/core/model_runner.py:15-567]() | Executes model forward passes, manages local KV cache, handles prefill/decode |
| `Scheduler` | Per-DP-Rank Class | Referenced in [llm_engine.py:42]() | Manages sequence lifecycle, allocates KV cache blocks, schedules prefill/decode |
| `Sequence` | Data Class | Referenced in [llm_engine.py:12]() | Tracks individual generation request state |
| `NanoVLLMConfig` | Configuration | [nanorlhf/nanovllm/utils/config.py:12-42]() | Defines model path, parallelism, memory limits, batch sizes |

The division of labor follows a clear pattern:
- **LLMEngine** handles high-level coordination and user-facing API
- **Scheduler** handles sequence state management and resource allocation
- **ModelRunner** handles low-level model execution and sampling

**Sources:** [nanorlhf/nanovllm/core/llm_engine.py:16-254](), [nanorlhf/nanovllm/core/model_runner.py:15-567](), [nanorlhf/nanovllm/utils/config.py:12-42]()

---

## Integration with nanoRLHF Stack

`nanovllm` builds on multiple lower-level modules to provide high-performance inference:

```mermaid
graph TB
    subgraph "nanovllm Components"
        LLMEngine["LLMEngine"]
        ModelRunner["ModelRunner"]
    end
    
    subgraph "nanoray: Distributed Runtime"
        Session["nanoray.Session"]
        Remote["@nanoray.remote"]
        PlacementGroup["PlacementGroup"]
    end
    
    subgraph "nanotron: Model Parallelism"
        TensorParallel["TensorParallel"]
        MPU["MPU"]
        Collectives["Collectives"]
    end
    
    subgraph "kernels: GPU Optimizations"
        FlashAttnDecode["flash_attn_decode_paged"]
        FlashAttnVarlen["flash_attn_varlen_func"]
        StoreKVCache["store_kvcache"]
        PatchKernel["patch_kernel"]
    end
    
    LLMEngine -->|"nanoray.init()"| Session
    LLMEngine -->|"create_placement_group()"| PlacementGroup
    ModelRunner -->|"decorated with"| Remote
    
    ModelRunner -->|"model = TensorParallel(model, mpu)"| TensorParallel
    ModelRunner -->|"self.mpu = MPU(...)"| MPU
    ModelRunner -->|"all_gather logits"| Collectives
    
    ModelRunner -->|"patch_kernel(model)"| PatchKernel
    ModelRunner -->|"prefill attention"| FlashAttnVarlen
    ModelRunner -->|"decode attention"| FlashAttnDecode
    ModelRunner -->|"KV cache writes"| StoreKVCache
```

### Dependency Details

1. **nanoray ([3](#3))**: `LLMEngine` uses `nanoray.init()` to spawn distributed workers and `PlacementGroup` to co-locate tensor parallel replicas. `ModelRunner` is decorated with `@nanoray.remote` to become a distributed actor.

2. **nanotron ([4](#4))**: `ModelRunner` wraps the HuggingFace model with `TensorParallel` to enable tensor parallelism. The `MPU` (Model Parallel Unit) coordinates process groups, and `Collectives` handles all-gather for logits.

3. **kernels ([5](#5))**: Custom Triton kernels are patched into attention modules via `patch_kernel()`. Variable-length flash attention is used for prefill, and paged flash attention with split-K parallelization is used for decode.

**Sources:** [nanorlhf/nanovllm/core/llm_engine.py:37-89](), [nanorlhf/nanovllm/core/model_runner.py:26-82](), [nanorlhf/nanovllm/core/model_runner.py:529-563]()

---

## Basic Usage Pattern

The primary user-facing API is the `LLM` class wrapper (likely aliased from `LLMEngine` in the public API). Here's a typical inference workflow:

```python
from nanorlhf.nanovllm import LLM, SamplingParams

# Initialize engine with model
engine = LLM("Qwen/Qwen3-0.6B-base")

# Define generation parameters
params = SamplingParams(
    max_tokens=32,
    temperature=0.7,
    top_p=0.9
)

# Generate text for multiple prompts
prompts = ["What is the capital of France?", "Explain quantum physics."]
outputs = engine.generate(prompts, sampling_params=params)

# Access results
for output in outputs:
    print(output['text'])          # Generated text
    print(output['token_ids'])     # Token IDs
    print(output['finish_reason']) # Why generation stopped
```

The `generate()` method handles:
1. Tokenizing prompts
2. Creating `Sequence` objects
3. Round-robin distribution across data parallel ranks
4. Continuous batching of prefill and decode
5. Returning results when all sequences finish

**Sources:** [tests/nanovllm/test_llm_engine.py:19-30](), [nanorlhf/nanovllm/core/llm_engine.py:197-253]()

---

## Execution Flow: From Request to Response

The following diagram traces a single generation request through the system:

```mermaid
sequenceDiagram
    participant User
    participant Engine as "LLMEngine"
    participant Sched as "Scheduler"
    participant MR as "ModelRunner<br/>(nanoray.remote)"
    participant Model as "TensorParallel Model"
    
    Note over User,Model: Request Submission
    User->>Engine: generate(prompts, params)
    Engine->>Engine: tokenize prompts
    loop For each prompt
        Engine->>Sched: add_request(Sequence)
    end
    
    Note over User,Model: Prefill Phase
    Engine->>Sched: schedule()
    Sched->>Sched: select WAITING sequences<br/>allocate KV cache blocks
    Sched-->>Engine: sequences, is_prefill=True
    Engine->>MR: run.remote(sequences, True)
    MR->>MR: prepare_prefill()<br/>pack input_ids, position_ids<br/>set flash_attn context
    MR->>Model: forward(packed_input)
    Model->>Model: flash_attn_varlen_func
    Model-->>MR: logits
    MR->>MR: sample(logits)
    MR-->>Engine: token_ids
    Engine->>Sched: postprocess(sequences, tokens)
    Sched->>Sched: append tokens<br/>transition to RUNNING
    
    Note over User,Model: Decode Phase (Loop)
    loop Until all sequences finish
        Engine->>Sched: schedule()
        Sched->>Sched: select RUNNING sequences
        Sched-->>Engine: sequences, is_prefill=False
        Engine->>MR: run.remote(sequences, False)
        MR->>MR: prepare_decode()<br/>or fill_decode_graph_vars()
        alt CUDA Graph Decode
            MR->>MR: graph.replay()
        else Eager Decode
            MR->>Model: forward(single_tokens)
            Model->>Model: flash_attn_decode_paged
        end
        MR->>MR: sample(logits)
        MR-->>Engine: token_ids
        Engine->>Sched: postprocess(sequences, tokens)
        Sched->>Sched: check EOS or max_tokens<br/>mark FINISHED if done
    end
    
    Engine-->>User: outputs (text, tokens, finish_reason)
```

Key phases:
1. **Request Submission**: Prompts are tokenized and wrapped in `Sequence` objects, then distributed to schedulers
2. **Prefill Phase**: All prompt tokens are processed at once using variable-length flash attention
3. **Decode Phase**: One token is generated per iteration using paged flash attention or CUDA graphs
4. **Continuous Batching**: New sequences can be added while others are decoding

**Sources:** [nanorlhf/nanovllm/core/llm_engine.py:156-186](), [nanorlhf/nanovllm/core/model_runner.py:515-566]()

---

## Distributed Parallelism Strategy

`nanovllm` supports two orthogonal dimensions of parallelism:

### Tensor Parallelism (TP)

Splits model weights across GPUs within the same data parallel group. All tensor parallel replicas process the same sequences synchronously and use NCCL all-gather to combine logits.

```python
# Configuration
config = NanoVLLMConfig(
    model="Qwen/Qwen3-0.6B-base",
    tensor_parallel_size=2,  # Split across 2 GPUs
    data_parallel_size=1
)

# ModelRunner initialization
self.mpu = MPU(
    tensor_parallel_size=tensor_parallel_size,
    # ... other params
)
self.model = TensorParallel(model, self.mpu, is_rollout=True)
```

### Data Parallelism (DP)

Replicates the entire model across independent groups that process different sequences. Load is distributed via round-robin across data parallel ranks.

```python
# Example with DP=2, TP=2 (4 GPUs total)
# DP group 0: GPU 0 (TP rank 0), GPU 1 (TP rank 1)
# DP group 1: GPU 2 (TP rank 0), GPU 3 (TP rank 1)

def add_request(self, prompt, sampling_params):
    # Round-robin across data parallel ranks
    data_parallel_rank = self.round_robin_counter
    self.round_robin_counter = (self.round_robin_counter + 1) % self.data_parallel_size
    self.schedulers[data_parallel_rank].add(sequence)
```

**Sources:** [nanorlhf/nanovllm/core/llm_engine.py:30-32](), [nanorlhf/nanovllm/core/llm_engine.py:140-154](), [nanorlhf/nanovllm/core/model_runner.py:56-76]()

---

## Memory Management: Paged KV Cache

Traditional KV cache implementations allocate contiguous memory for each sequence's maximum length, leading to significant fragmentation and waste. `nanovllm` uses paged memory inspired by virtual memory systems:

```mermaid
graph LR
    subgraph "Logical View"
        Seq1["Sequence 1<br/>tokens: [1,2,3,4,5]<br/>block_table: [7,3]"]
        Seq2["Sequence 2<br/>tokens: [10,11,12]<br/>block_table: [1]"]
    end
    
    subgraph "Physical KV Cache"
        Block0["Block 0<br/>(256 slots)<br/>EMPTY"]
        Block1["Block 1<br/>(256 slots)<br/>Seq2: [10,11,12]"]
        Block2["Block 2<br/>(256 slots)<br/>EMPTY"]
        Block3["Block 3<br/>(256 slots)<br/>Seq1: [4,5]"]
        Block7["Block 7<br/>(256 slots)<br/>Seq1: [1,2,3]"]
    end
    
    Seq1 -->|"maps to"| Block7
    Seq1 -->|"maps to"| Block3
    Seq2 -->|"maps to"| Block1
```

### Implementation Details

```python
# Allocate global KV cache during ModelRunner initialization
self.kv_cache = torch.empty(
    2,                              # key and value
    num_hidden_layers,
    num_kvcache_blocks,             # Computed based on GPU memory
    block_size,                     # Default 256 tokens per block
    num_kv_heads // tensor_parallel_size,
    head_dim,
    device="cuda",
    dtype=torch.bfloat16
)

# Reference cache in each attention layer
for module in self.model.modules():
    if "Attention" in module.__class__.__qualname__:
        module.key_cache = self.kv_cache[0, layer_id]
        module.value_cache = self.kv_cache[1, layer_id]
```

The `BlockManager` (part of `Scheduler`) allocates blocks on-demand as sequences grow, avoiding memory waste from pre-allocation.

**Sources:** [nanorlhf/nanovllm/core/model_runner.py:156-201]()

---

## Performance Optimizations

### 1. CUDA Graph Capture for Decode

Decode operations are repetitive and small (batch × 1 token). CUDA graphs eliminate kernel launch overhead by recording and replaying the entire computation graph:

```python
# Capture graphs for different batch size buckets
def capture_decode_cudagraphs(self):
    for batch_size_cap in [1, 2, 4, 8, 16, 32, 64, 128, 256, 512]:
        # Allocate static tensors
        input_ids = torch.zeros((batch_size_cap, 1), device="cuda", dtype=torch.int64)
        # ... other tensors
        
        # Warm up
        _ = self.model(input_ids, attention_mask, position_ids, use_cache=False).logits
        
        # Capture
        graph = torch.cuda.CUDAGraph()
        with torch.cuda.graph(graph, pool=self.graph_pool):
            logits = self.model(input_ids, attention_mask, position_ids, use_cache=False).logits
            last_logits.copy_(logits[:, -1, :])
        
        self.graphs[batch_size_cap] = graph
```

At inference time, the engine selects the smallest bucket that fits the batch size and replays the corresponding graph.

**Sources:** [nanorlhf/nanovllm/core/model_runner.py:387-443](), [nanorlhf/nanovllm/core/model_runner.py:493-512]()

### 2. Continuous Batching

Unlike static batching (waiting for all sequences to finish), continuous batching:
- Adds new sequences as soon as GPU capacity is available
- Removes finished sequences immediately
- Maximizes GPU utilization by keeping the batch full

The `Scheduler` manages this by maintaining separate queues for WAITING, RUNNING, and FINISHED sequences.

### 3. Split-K Paged Attention

The custom `flash_attn_decode_paged` kernel splits attention computation across multiple CUDA thread blocks (split-K parallelization) for better load balancing during decode:

```python
# During decode, attention uses paged kernel
def prepare_decode(self, sequences):
    # Compute slot_mapping for last token of each sequence
    for sequence in sequences:
        offset_in_block = (len(sequence) - 1) % self.block_size
        slot_mapping.append(sequence.block_table[-1] * self.block_size + offset_in_block)
    
    # Set context for paged attention kernel
    set_context(False, slot_mapping, context_lens, block_tables)
```

The kernel accesses KV cache via `block_tables` and `slot_mapping`, avoiding memory copies.

**Sources:** [nanorlhf/nanovllm/core/model_runner.py:297-326]()

---

## Configuration Reference

The `NanoVLLMConfig` dataclass controls all aspects of inference behavior:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model` | str | *required* | HuggingFace model name or path |
| `max_num_batched_tokens` | int | 65536 | Maximum tokens processed in one forward pass |
| `max_num_seqs` | int | 1024 | Maximum concurrent sequences |
| `max_model_len` | int | 8192 | Maximum sequence length (capped by model's context length) |
| `gpu_memory_utilization` | float | 0.9 | Fraction of GPU memory to use for KV cache |
| `kvcache_block_size` | int | 256 | Tokens per KV cache block (must be multiple of 256) |
| `enforce_eager` | bool | False | Disable CUDA graphs (useful for debugging) |
| `tensor_parallel_size` | int | 1 | Number of GPUs for tensor parallelism (1-8) |
| `data_parallel_size` | int | 1 | Number of independent model replicas |
| `backend` | str | "nccl" | Communication backend for tensor parallelism |

Example configuration for high-throughput serving:

```python
config = NanoVLLMConfig(
    model="Qwen/Qwen3-0.6B-base",
    max_num_batched_tokens=131072,   # Large prefill budget
    max_num_seqs=2048,                # Many concurrent requests
    max_model_len=4096,               # Reasonable context length
    gpu_memory_utilization=0.95,      # Maximize KV cache
    tensor_parallel_size=2,           # 2-way TP
    data_parallel_size=4,             # 4 DP groups = 8 GPUs total
)
```

**Sources:** [nanorlhf/nanovllm/utils/config.py:12-42]()

---

## Integration with RLHF Training

While `nanovllm` can be used standalone, its primary purpose in nanoRLHF is to accelerate rollout generation during RL training. The `RolloutWorkerGroup` in `nanoverl` ([7.3](#7.3)) wraps `LLMEngine` to generate policy responses:

```python
# RolloutWorkerGroup creates LLMEngine instances
class RolloutWorkerGroup:
    def __init__(self, config):
        self.llm_engines = [
            LLMEngine(
                model=config.model_name,
                tensor_parallel_size=config.rollout_tensor_parallel_size,
                data_parallel_size=config.rollout_data_parallel_size,
                # ... other config
            )
            for _ in range(num_rollout_groups)
        ]
    
    def generate(self, prompts):
        # Async generation with continuous batching
        return self.llm_engines[0].generate(prompts, sampling_params)
```

This allows the RLHF trainer to generate thousands of responses efficiently during each training iteration, with the paged KV cache preventing memory fragmentation across diverse prompt lengths.

---

## Design Rationale

### Why nanoray for Distribution?

Using `@nanoray.remote` actors instead of manual process spawning provides:
- Clean separation of concerns (driver vs worker logic)
- Automatic RPC handling for method calls
- PlacementGroup support for GPU co-location
- Consistent API with the rest of nanoRLHF

### Why Separate Prefill and Decode?

Prefill and decode have fundamentally different characteristics:
- **Prefill**: Compute-bound, processes many tokens per sequence, benefits from large batches
- **Decode**: Memory-bound, processes one token per sequence, benefits from small batches and CUDA graphs

Scheduling them separately allows optimal batch sizes and kernel selection for each phase.

### Why Paged KV Cache?

Memory efficiency is critical for serving many concurrent requests. Paged KV cache:
- Eliminates fragmentation from varying sequence lengths
- Enables dynamic memory allocation as sequences grow
- Allows higher batch sizes within the same memory budget

### Why CUDA Graphs?

Decode's small batch size and single-token processing creates high kernel launch overhead. CUDA graphs reduce this overhead by 30-50%, significantly improving decode throughput.

**Sources:** [nanorlhf/nanovllm/core/llm_engine.py:45-78](), [nanorlhf/nanovllm/core/model_runner.py:387-443]()

---

## Relationship to Child Pages

This page provides an architectural overview of `nanovllm`. For implementation details:

- **[6.1 LLM Engine and Model Runner Architecture](#6.1)**: Detailed walkthrough of `LLMEngine` initialization, `ModelRunner` actor creation, tensor parallelism setup, and the `generate()` entrypoint.

- **[6.2 Sequence Scheduling and Lifecycle](#6.2)**: In-depth explanation of the `Scheduler` class, `Sequence` state machine (WAITING → RUNNING → FINISHED), `BlockManager` for KV cache allocation, and preemption policies.

- **[6.3 Paged KV Cache and Context Management](#6.3)**: Technical details of paged memory architecture, `block_table` mapping, `slot_mapping` computation, the global `Context` state, and prefill/decode execution paths.

**Sources:** [nanorlhf/nanovllm/core/llm_engine.py:1-254](), [nanorlhf/nanovllm/core/model_runner.py:1-567]()

---

# Page: LLM Engine and Model Runner Architecture

# LLM Engine and Model Runner Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nanorlhf/nanovllm/core/llm_engine.py](nanorlhf/nanovllm/core/llm_engine.py)
- [nanorlhf/nanovllm/core/model_runner.py](nanorlhf/nanovllm/core/model_runner.py)
- [nanorlhf/nanovllm/utils/config.py](nanorlhf/nanovllm/utils/config.py)
- [tests/nanovllm/test_llm_engine.py](tests/nanovllm/test_llm_engine.py)

</details>



## Purpose and Scope

This document explains the architecture of nanovllm's inference engine, focusing on the `LLMEngine` orchestration layer and the `ModelRunner` remote actor implementation. It covers how these components coordinate to provide distributed, high-performance LLM inference with tensor parallelism, data parallelism, and memory-efficient KV cache management.

For details on sequence scheduling and lifecycle management, see [Sequence Scheduling and Lifecycle](#6.2). For paged KV cache implementation details, see [Paged KV Cache and Context Management](#6.3). For the complete RLHF training workflow that uses nanovllm for rollout generation, see [RL Training Deep Dive](#7.4).

**Sources:** [nanorlhf/nanovllm/core/llm_engine.py:1-254](), [nanorlhf/nanovllm/core/model_runner.py:1-567]()

## Architecture Overview

The nanovllm inference engine uses a distributed architecture with two main components: `LLMEngine` (orchestrator) and `ModelRunner` (compute actors). The `LLMEngine` runs in the driver process and coordinates multiple `ModelRunner` remote actors distributed across GPUs.

```mermaid
graph TB
    subgraph "Driver Process"
        LLMEngine["LLMEngine<br/>(orchestrator)"]
        Sched0["Scheduler 0"]
        Sched1["Scheduler 1"]
        Tokenizer["AutoTokenizer"]
        
        LLMEngine --> Sched0
        LLMEngine --> Sched1
        LLMEngine --> Tokenizer
    end
    
    subgraph "Data Parallel Group 0"
        MR00["ModelRunner[0][0]<br/>@nanoray.remote<br/>TP rank 0"]
        MR01["ModelRunner[0][1]<br/>@nanoray.remote<br/>TP rank 1"]
        
        MR00 -.->|"tensor parallel<br/>all_gather logits"| MR01
    end
    
    subgraph "Data Parallel Group 1"
        MR10["ModelRunner[1][0]<br/>@nanoray.remote<br/>TP rank 0"]
        MR11["ModelRunner[1][1]<br/>@nanoray.remote<br/>TP rank 1"]
        
        MR10 -.->|"tensor parallel<br/>all_gather logits"| MR11
    end
    
    LLMEngine -->|"run.remote()<br/>RPC"| MR00
    LLMEngine -->|"run.remote()<br/>RPC"| MR01
    LLMEngine -->|"run.remote()<br/>RPC"| MR10
    LLMEngine -->|"run.remote()<br/>RPC"| MR11
    
    Sched0 -->|"schedule sequences"| MR00
    Sched1 -->|"schedule sequences"| MR10
```

**Key Design Principles:**

- **Data Parallelism:** Multiple independent groups process different batches of sequences
- **Tensor Parallelism:** Within each data parallel group, models are sharded across GPUs
- **Distributed Coordination:** nanoray handles RPC communication and remote actor management
- **Scheduler Per DP Rank:** Each data parallel group has its own scheduler for independent batch management

**Sources:** [nanorlhf/nanovllm/core/llm_engine.py:16-44](), [nanorlhf/nanovllm/core/model_runner.py:15-73]()

## Initialization Flow

The initialization process follows a strict sequence to set up the distributed inference environment:

```mermaid
sequenceDiagram
    participant User
    participant LLMEngine
    participant NanoRay as "nanoray.Session"
    participant PG as "PlacementGroup"
    participant MR as "ModelRunner (remote)"
    
    User->>LLMEngine: __init__(model, **kwargs)
    
    LLMEngine->>LLMEngine: "parse NanoVLLMConfig"
    Note over LLMEngine: "tensor_parallel_size = 2<br/>data_parallel_size = 2<br/>global_world_size = 4"
    
    LLMEngine->>LLMEngine: "init_ray(config)"
    LLMEngine->>NanoRay: "nanoray.init(nodes)"
    Note over NanoRay: "Create NodeConfig for each<br/>global_rank with RPC enabled"
    
    LLMEngine->>PG: "create_placement_group()"
    Note over PG: "Create 4 Bundles (1 CPU, 1 GPU each)<br/>strategy=SPREAD"
    
    LLMEngine->>LLMEngine: "create_model(config)"
    loop "for each DP rank × TP rank"
        LLMEngine->>MR: "ModelRunner.options(...).remote()"
        Note over MR: "global_rank = dp_rank * tp_size + tp_rank"
    end
    
    LLMEngine->>NanoRay: "nanoray.get(object_refs)"
    NanoRay-->>LLMEngine: "resolved ModelRunner actors"
    
    LLMEngine->>MR: "get_config.remote(blocking=True)"
    MR-->>LLMEngine: "model_runner_config"
    
    LLMEngine->>LLMEngine: "Create Scheduler for each DP rank"
    
    LLMEngine-->>User: "Ready for inference"
```

**Sources:** [nanorlhf/nanovllm/core/llm_engine.py:24-44](), [nanorlhf/nanovllm/core/llm_engine.py:45-78](), [nanorlhf/nanovllm/core/llm_engine.py:79-89](), [nanorlhf/nanovllm/core/llm_engine.py:91-118]()

### Configuration Parsing

The `LLMEngine` constructor accepts a model name and optional configuration parameters:

```python
config = NanoVLLMConfig(model, **config_kwargs)
self.tensor_parallel_size = config.tensor_parallel_size
self.data_parallel_size = config.data_parallel_size
self.global_world_size = self.tensor_parallel_size * self.data_parallel_size
```

**Sources:** [nanorlhf/nanovllm/core/llm_engine.py:24-32](), [nanorlhf/nanovllm/utils/config.py:12-43]()

### NanoRay Session Initialization

The `init_ray()` method creates a `NodeConfig` for each GPU rank:

```python
nodes = {}
if self.global_world_size > 1:
    for global_rank in range(self.global_world_size):
        nodes[f"global_rank={global_rank}"] = nanoray.NodeConfig(
            cpus=1.0,
            gpus=1.0,
            rpc=True,
            host=config.host,
            port=NANORAY_BASE_PORT + global_rank,
        )
```

Each node is allocated 1 CPU and 1 GPU, with RPC enabled for communication. The port numbers increment from `NANORAY_BASE_PORT` to avoid conflicts.

**Sources:** [nanorlhf/nanovllm/core/llm_engine.py:45-78]()

### Placement Group Creation

The `create_placement_groups()` method uses nanoray's placement groups to co-locate or distribute workers:

```python
return nanoray.create_placement_group(
    bundles=[Bundle(cpus=1.0, gpus=1.0) for _ in range(self.global_world_size)],
    strategy=PlacementStrategy.SPREAD,
)
```

The `SPREAD` strategy ensures that ModelRunners are distributed across available nodes for maximum resource utilization.

**Sources:** [nanorlhf/nanovllm/core/llm_engine.py:79-89]()

### Model Runner Creation

The `create_model()` method spawns remote `ModelRunner` actors in a 2D layout:

| Data Parallel Rank | Tensor Parallel Rank 0 | Tensor Parallel Rank 1 |
|--------------------|------------------------|------------------------|
| 0                  | ModelRunner[0][0] (global_rank=0) | ModelRunner[0][1] (global_rank=1) |
| 1                  | ModelRunner[1][0] (global_rank=2) | ModelRunner[1][1] (global_rank=3) |

The global rank is computed as: `global_rank = data_parallel_rank * tensor_parallel_size + tensor_parallel_rank`

**Sources:** [nanorlhf/nanovllm/core/llm_engine.py:91-118]()

### Scheduler Initialization

After model runners are created, one `Scheduler` instance is created per data parallel rank:

```python
model_runner_config = self.model_runners[0][0].get_config.remote(blocking=True)
self.schedulers = [Scheduler(nanoray.get(model_runner_config)) for _ in range(self.data_parallel_size)]
```

Each scheduler independently manages sequences for its corresponding data parallel group.

**Sources:** [nanorlhf/nanovllm/core/llm_engine.py:41-42]()

## Model Runner Architecture

The `ModelRunner` is a `@nanoray.remote` actor that handles model inference with tensor parallelism and optimized KV cache management:

```mermaid
graph TB
    subgraph "ModelRunner Actor"
        Init["__init__()<br/>Model loading & setup"]
        Model["TensorParallel(model, mpu)<br/>Sharded model"]
        KVCache["kv_cache tensor<br/>(2, layers, blocks, block_size, heads, head_dim)"]
        Graphs["CUDA Graphs<br/>Dict[batch_size -> CUDAGraph]"]
        
        Init --> Model
        Init --> KVCache
        Init --> Graphs
        
        Run["run(sequences, is_prefill)"]
        Prefill["prepare_prefill()<br/>Variable-length batch"]
        Decode["prepare_decode()<br/>Fixed-length batch"]
        
        Run --> Prefill
        Run --> Decode
        
        Prefill --> Forward["model() forward pass"]
        Decode --> CUDAGraphDecide{"batch_size <= max_graph_batch_size?"}
        
        CUDAGraphDecide -->|Yes| GraphDecode["run_decode_with_graph()"]
        CUDAGraphDecide -->|No| EagerDecode["Eager decode"]
        
        GraphDecode --> Sample["sample(logits, sequences)"]
        EagerDecode --> Sample
        Forward --> Sample
        
        Sample --> Tokens["Return token_ids"]
    end
```

**Sources:** [nanorlhf/nanovllm/core/model_runner.py:15-91](), [nanorlhf/nanovllm/core/model_runner.py:515-566]()

### Component Initialization

The `ModelRunner.__init__()` performs several critical setup steps:

1. **Model Loading:** Load the HuggingFace model with `torch_dtype=torch.bfloat16`
2. **MPU Setup:** Initialize the Model Parallel Unit for distributed coordination
3. **Tensor Parallelism:** Wrap model with `TensorParallel` and call `parallelize()`
4. **Kernel Patching:** Apply paged attention kernels via `patch_kernel()`
5. **Model Warmup:** Run dummy forward pass to initialize caches
6. **KV Cache Allocation:** Allocate paged KV cache based on available GPU memory
7. **CUDA Graph Capture:** Pre-capture graphs for different decode batch sizes

**Sources:** [nanorlhf/nanovllm/core/model_runner.py:26-91]()

### MPU Coordination

The `MPU` (Model Parallel Unit) is initialized with careful consideration of the global process group:

```python
self.mpu = MPU(
    rank=rank,
    local_rank=rank,
    world_size=global_world_size,
    local_world_size=global_world_size,
    data_parallel_size=actor_data_parallel_size,
    pipeline_parallel_size=actor_pipeline_parallel_size,
    tensor_parallel_size=actor_tensor_parallel_size,
    rollout_tensor_parallel_size=config.tensor_parallel_size,
    rollout_data_parallel_size=config.data_parallel_size,
    host=config.host,
    port=config.port,
    backend=config.backend,
    seed=config.seed,
)
```

When used for RL rollout generation (with `actor_config` provided), the MPU accounts for both actor-critic workers and rollout workers in the global world size calculation.

**Sources:** [nanorlhf/nanovllm/core/model_runner.py:43-70]()

### Tensor Parallelism Setup

The model is wrapped with `TensorParallel` and parallelized:

```python
self.model = TensorParallel(model, self.mpu, is_rollout=True)
self.model.parallelize()
```

The `is_rollout=True` flag indicates this is for inference (rollout) rather than training. Tensor parallel operations use the `ParallelMode.ROLLOUT_TENSOR` group.

**Sources:** [nanorlhf/nanovllm/core/model_runner.py:72-73]()

### KV Cache Allocation

The `allocate_kv_cache()` method dynamically sizes the KV cache based on available GPU memory:

```python
free, total = torch.cuda.mem_get_info()
used = total - free
peak = torch.cuda.max_memory_allocated()
current = torch.cuda.memory_allocated()

block_bytes = 2 * hf_config.num_hidden_layers * config.kvcache_block_size * num_kv_heads * head_dim * itemsize
config.num_kvcache_blocks = int(total * config.gpu_memory_utilization - used - peak + current) // block_bytes
```

The cache is allocated as a single contiguous tensor: `(2, num_layers, num_blocks, block_size, num_heads, head_dim)`, then sliced and assigned to each attention layer.

**Sources:** [nanorlhf/nanovllm/core/model_runner.py:156-201]()

### CUDA Graph Capture

The `capture_decode_cudagraphs()` method pre-captures CUDA graphs for different batch size buckets:

```python
graph_batch_size_list = [1, 2, 4, 8, 16, 32, 64, 128, 256, 512]
```

For each batch size bucket, it:
1. Allocates static buffers (input_ids, position_ids, block_tables, etc.)
2. Runs a warm-up forward pass in eager mode
3. Captures the forward pass within `torch.cuda.graph()`
4. Stores the graph and its variables for later replay

This eliminates CPU overhead during decode by replaying the pre-captured graph.

**Sources:** [nanorlhf/nanovllm/core/model_runner.py:387-443]()

## Execution Paths: Prefill vs Decode

The `ModelRunner.run()` method handles both prefill and decode phases:

```mermaid
graph TB
    Start["run(sequences, is_prefill)"]
    
    Start --> CheckPhase{"is_prefill?"}
    
    CheckPhase -->|Yes| Prefill["prepare_prefill(sequences)"]
    CheckPhase -->|No| CheckGraph{"batch_size <= max_graph<br/>and not enforce_eager?"}
    
    Prefill --> PrefillData["Packed sequences<br/>cu_seq_lens_q/k<br/>slot_mapping"]
    PrefillData --> ForwardPrefill["model() forward"]
    ForwardPrefill --> ExtractPrefill["Extract last token logits<br/>using cu_seq_lens_q"]
    
    CheckGraph -->|Yes| GraphDecode["run_decode_with_graph()"]
    CheckGraph -->|No| EagerDecode["prepare_decode()"]
    
    GraphDecode --> FillVars["fill_decode_graph_vars()"]
    FillVars --> Replay["graph.replay()"]
    Replay --> ExtractGraph["Extract logits from graph_vars"]
    
    EagerDecode --> DecodeData["Per-sequence tensors<br/>block_tables<br/>slot_mapping"]
    DecodeData --> ForwardDecode["model() forward"]
    ForwardDecode --> ExtractDecode["logits[:, -1, :]"]
    
    ExtractPrefill --> Gather["Tensor Parallel?"]
    ExtractGraph --> Gather
    ExtractDecode --> Gather
    
    Gather -->|Yes| AllGather["all_gather(logits, dim=-1)"]
    Gather -->|No| Sample["sample(logits, sequences)"]
    AllGather --> Sample
    
    Sample --> Return["Return token_ids"]
```

**Sources:** [nanorlhf/nanovllm/core/model_runner.py:515-566]()

### Prefill Path

The prefill path processes newly submitted sequences or sequences with cached prefixes:

```python
def prepare_prefill(self, sequences):
    lengths = [len(s) for s in sequences]
    seq_lens_q = []
    seq_lens_k = []
    packed_ids = []
    packed_positions = []
    slot_mapping = []
    
    for sequence in sequences:
        length = len(sequence)
        prefix = int(sequence.num_cached_tokens)
        suffix_ids = list(sequence.token_ids[prefix:length])
        suffix_length = len(suffix_ids)
        
        packed_ids.extend(suffix_ids)
        packed_positions.extend(range(prefix, length))
        seq_lens_q.append(suffix_length)
        seq_lens_k.append(length)
        # ... compute slot_mapping for KV cache writes
```

Key characteristics:
- **Variable-length batching:** Sequences are packed into a single tensor
- **Prefix caching support:** Only non-cached suffix tokens are processed
- **Context setup:** Uses `cu_seq_lens_q` and `cu_seq_lens_k` for variable-length attention

**Sources:** [nanorlhf/nanovllm/core/model_runner.py:219-295]()

### Decode Path

The decode path processes one new token per sequence:

```python
def prepare_decode(self, sequences):
    input_ids, position_ids = [], []
    slot_mapping, context_lens = [], []
    
    for sequence in sequences:
        length = len(sequence)
        input_ids.append(sequence.last_token)
        position_ids.append(length - 1)
        context_lens.append(length)
        offset_in_block = (length - 1) % self.block_size
        slot_mapping.append(sequence.block_table[-1] * self.block_size + offset_in_block)
```

Key characteristics:
- **Fixed batch size:** Each sequence contributes exactly one token
- **Block table lookup:** Uses `block_table` to find KV cache locations
- **CUDA graph optimization:** Can use pre-captured graphs for common batch sizes

**Sources:** [nanorlhf/nanovllm/core/model_runner.py:297-326]()

### CUDA Graph Decode Execution

When batch size fits within a captured bucket and eager mode is not enforced:

```python
def run_decode_with_graph(self, sequences: List[Sequence]) -> torch.Tensor:
    batch_size = len(sequences)
    batch_size_cap = self.select_batch_size_bucket(batch_size)
    actual_batch_size = self.fill_decode_graph_vars(sequences, batch_size_cap)
    
    graph = self.graphs[batch_size_cap]
    graph.replay()
    
    output = self.graph_vars[batch_size_cap]["last_logits_out"][:actual_batch_size]
    return output
```

The method fills pre-allocated buffers with current sequence data, then replays the captured graph. This avoids all Python overhead and kernel launch latency.

**Sources:** [nanorlhf/nanovllm/core/model_runner.py:493-512]()

### Sampling

After obtaining logits, the `sample()` method implements temperature and top-p sampling:

```python
def sample(self, logits, sequences):
    temperatures = torch.tensor([seq.temperature for seq in sequences])
    top_ps = torch.tensor([seq.top_p for seq in sequences])
    
    greedy_mask = temperatures <= MIN_TEMPERATURE
    if greedy_mask.any():
        output_token_ids[greedy_mask] = logits[greedy_mask].argmax(dim=-1)
    
    sampling_mask = ~greedy_mask
    if sampling_mask.any():
        # Temperature scaling
        logits_sampling.div_(temps_sampling)
        # Top-p filtering
        sorted_logits, sorted_indices = torch.sort(logits_sampling, dim=-1, descending=True)
        cumulative_probs = torch.cumsum(sorted_probs, dim=-1)
        # Gumbel max trick for sampling
        sampled_token_ids = (filtered_logits + gumbel).argmax(dim=-1)
```

**Sources:** [nanorlhf/nanovllm/core/model_runner.py:328-384]()

## Generation Flow

The end-to-end generation process coordinates `LLMEngine`, `Scheduler`, and `ModelRunner`:

```mermaid
sequenceDiagram
    participant User
    participant Engine as "LLMEngine"
    participant Scheduler
    participant MR as "ModelRunner (remote)"
    
    User->>Engine: "generate(prompts, sampling_params)"
    
    loop "for each prompt"
        Engine->>Engine: "tokenize prompt"
        Engine->>Engine: "create Sequence"
        Engine->>Scheduler: "add(sequence)"
        Note over Scheduler: "Round-robin to DP ranks"
    end
    
    loop "while not is_finished()"
        Engine->>Engine: "step()"
        
        loop "for each DP rank"
            Engine->>Scheduler: "schedule()"
            Scheduler-->>Engine: "sequences, is_prefill"
            
            Engine->>MR: "run.remote(sequences, is_prefill)"
            Note over MR: "All TP ranks execute in parallel"
            MR-->>Engine: "token_ids"
            
            Engine->>Scheduler: "postprocess(sequences, token_ids)"
            
            Scheduler->>Scheduler: "Update sequence state<br/>Check finish conditions"
        end
    end
    
    Engine->>Engine: "Collect finished sequences"
    Engine->>Engine: "Decode token_ids to text"
    Engine-->>User: "outputs (text, token_ids, finish_reason)"
```

**Sources:** [nanorlhf/nanovllm/core/llm_engine.py:197-253](), [nanorlhf/nanovllm/core/llm_engine.py:156-186]()

### Request Addition

The `add_request()` method tokenizes prompts and distributes sequences to schedulers:

```python
def add_request(self, prompt, sampling_params):
    if isinstance(prompt, str):
        prompt = self.tokenizer.encode(prompt)
    
    sequence = Sequence(prompt, sampling_params)
    data_parallel_rank = self.round_robin_counter
    self.round_robin_counter = (self.round_robin_counter + 1) % self.data_parallel_size
    self.schedulers[data_parallel_rank].add(sequence)
```

Round-robin distribution ensures balanced load across data parallel groups.

**Sources:** [nanorlhf/nanovllm/core/llm_engine.py:140-154]()

### Step Execution

The `step()` method processes one generation step for all active schedulers:

```python
def step(self):
    all_outputs = []
    total_num_tokens = 0
    
    for data_parallel_rank in range(self.data_parallel_size):
        scheduler = self.schedulers[data_parallel_rank]
        if scheduler.is_finished():
            continue
        
        sequences, is_prefill = scheduler.schedule()
        token_ids = self.run_model(data_parallel_rank, sequences, is_prefill)
        scheduler.postprocess(sequences, token_ids)
        
        outputs = [(sequence.sequence_id, sequence.completion_token_ids, sequence.finish_reason)
                   for sequence in sequences if sequence.is_finished]
        all_outputs.extend(outputs)
```

**Sources:** [nanorlhf/nanovllm/core/llm_engine.py:156-186]()

### Model Execution

The `run_model()` method sends RPC calls to all tensor parallel ranks:

```python
def run_model(self, data_parallel_rank, sequences, is_prefill):
    object_refs = []
    for tensor_parallel_rank in range(self.tensor_parallel_size):
        runner = self.model_runners[data_parallel_rank][tensor_parallel_rank]
        object_refs.append(runner.run.remote(sequences, is_prefill, blocking=False))
    results = nanoray.get(object_refs)
    tokens = results[0]
    return tokens
```

All tensor parallel ranks process the same sequences simultaneously. Only the first TP rank returns sampled tokens (after all_gather of logits).

**Sources:** [nanorlhf/nanovllm/core/llm_engine.py:120-138]()

## Key Classes and Responsibilities

### LLMEngine

**Location:** [nanorlhf/nanovllm/core/llm_engine.py:16-253]()

**Responsibilities:**
- Initialize distributed environment via nanoray
- Create and manage placement groups
- Spawn remote ModelRunner actors
- Maintain one Scheduler per data parallel rank
- Coordinate generation across data parallel groups
- Aggregate outputs and decode to text

**Key Methods:**
| Method | Purpose |
|--------|---------|
| `__init__(model, **kwargs)` | Initialize engine with configuration |
| `init_ray(config)` | Set up nanoray session with node configs |
| `create_placement_groups()` | Create SPREAD placement group for workers |
| `create_model(config)` | Spawn ModelRunner actors in 2D layout |
| `add_request(prompt, sampling_params)` | Add new generation request to scheduler |
| `step()` | Execute one generation step across all DP ranks |
| `run_model(data_parallel_rank, sequences, is_prefill)` | RPC call to ModelRunner actors |
| `generate(prompts, sampling_params)` | Main entry point for text generation |

### ModelRunner

**Location:** [nanorlhf/nanovllm/core/model_runner.py:15-567]()

**Decorator:** `@nanoray.remote` (executed as remote actor)

**Responsibilities:**
- Load and parallelize model with TensorParallel
- Allocate paged KV cache based on GPU memory
- Capture CUDA graphs for decode optimization
- Prepare inputs for prefill and decode phases
- Execute model forward pass with paged attention
- Sample tokens from logits with temperature/top-p
- Coordinate tensor parallel all-gather operations

**Key Methods:**
| Method | Purpose |
|--------|---------|
| `__init__(config, rank, actor_config)` | Initialize model, KV cache, CUDA graphs |
| `warmup_model()` | Run dummy forward pass to allocate caches |
| `allocate_kv_cache()` | Dynamically size and allocate KV cache |
| `capture_decode_cudagraphs()` | Pre-capture graphs for batch size buckets |
| `prepare_prefill(sequences)` | Pack variable-length sequences for prefill |
| `prepare_decode(sequences)` | Prepare fixed-size batch for decode |
| `prepare_block_tables(sequences)` | Build block_tables tensor from sequence state |
| `run_decode_with_graph(sequences)` | Execute decode using captured CUDA graph |
| `sample(logits, sequences)` | Sample tokens with temperature/top-p |
| `run(sequences, is_prefill)` | Main execution method for prefill/decode |

### NanoVLLMConfig

**Location:** [nanorlhf/nanovllm/utils/config.py:12-43]()

**Type:** `@dataclass`

**Configuration Parameters:**

| Parameter | Default | Description |
|-----------|---------|-------------|
| `model` | Required | HuggingFace model name or path |
| `max_num_batched_tokens` | 65536 | Maximum tokens per batch |
| `max_num_seqs` | 1024 | Maximum concurrent sequences |
| `max_model_len` | 8192 | Maximum sequence length |
| `gpu_memory_utilization` | 0.9 | Fraction of GPU memory for KV cache |
| `kvcache_block_size` | 256 | Block size for paged attention |
| `enforce_eager` | False | Disable CUDA graph optimization |
| `tensor_parallel_size` | 1 | Number of GPUs for tensor parallelism |
| `data_parallel_size` | 1 | Number of data parallel groups |
| `host` | "127.0.0.1" | Host for distributed communication |
| `port` | 23333 | Base port for nanoray RPC |
| `backend` | "nccl" | Communication backend |
| `seed` | 42 | Random seed |

**Sources:** [nanorlhf/nanovllm/utils/config.py:12-43]()

## Integration with RL Training

When used for RL rollout generation, the ModelRunner supports integration with actor-critic workers:

```python
if actor_config is not None:
    global_world_size = (config.tensor_parallel_size * config.data_parallel_size) + (
        actor_config.data_parallel_size
        * actor_config.tensor_parallel_size
        * actor_config.pipeline_parallel_size
    )
```

The `actor_config` parameter allows rollout workers to coexist in the same distributed environment as training workers, sharing the same NCCL process group. This enables efficient parameter synchronization from actor to rollout workers during RL training.

**Sources:** [nanorlhf/nanovllm/core/model_runner.py:43-70]()

## Performance Optimizations

The architecture includes several key optimizations:

1. **Paged Attention:** Memory-efficient KV cache with block-level management
2. **CUDA Graphs:** Eliminate Python overhead in decode by replaying captured graphs
3. **Tensor Parallelism:** Distribute model parameters across GPUs with all-gather for logits
4. **Data Parallelism:** Process multiple independent batches concurrently
5. **Variable-Length Batching:** Pack sequences efficiently in prefill with `cu_seq_lens`
6. **Split-K Decode:** Optimized paged attention kernel for decode phase
7. **Kernel Patching:** Replace standard attention with flash attention via `patch_kernel()`

For detailed information on the paged attention implementation, see [Paged KV Cache and Context Management](#6.3). For scheduling algorithms that enable these optimizations, see [Sequence Scheduling and Lifecycle](#6.2).

**Sources:** [nanorlhf/nanovllm/core/model_runner.py:79-91](), [nanorlhf/nanovllm/core/model_runner.py:387-443](), [nanorlhf/nanovllm/core/model_runner.py:557-559]()

---

# Page: Sequence Scheduling and Lifecycle

# Sequence Scheduling and Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nanorlhf/kernels/flash_attn_decode/ops.py](nanorlhf/kernels/flash_attn_decode/ops.py)
- [nanorlhf/kernels/flash_attn_decode/split_k.py](nanorlhf/kernels/flash_attn_decode/split_k.py)
- [nanorlhf/kernels/utils/vllm.py](nanorlhf/kernels/utils/vllm.py)
- [nanorlhf/nanovllm/core/scheduler.py](nanorlhf/nanovllm/core/scheduler.py)
- [nanorlhf/nanovllm/core/sequence.py](nanorlhf/nanovllm/core/sequence.py)

</details>



This document explains how nanovllm manages the lifecycle of generation sequences, from creation through completion. It covers the `Sequence` data structure, the state machine governing sequence status, the `Scheduler` that orchestrates sequence execution, and the `BlockManager` that allocates KV cache resources. For information about the overall LLM engine architecture and model runner setup, see [LLM Engine and Model Runner Architecture](#6.1). For details on paged KV cache implementation, see [Paged KV Cache and Context Management](#6.3).

## Purpose and Scope

The sequence scheduling system is responsible for:
- Tracking individual generation requests as `Sequence` objects
- Managing state transitions between WAITING, RUNNING, and FINISHED
- Scheduling sequences for prefill (prompt processing) and decode (token generation) phases
- Allocating and deallocating KV cache blocks via `BlockManager`
- Preempting sequences when resources are insufficient
- Determining completion via finish reasons (LENGTH, STOP, or NOT_FINISHED)

## Sequence Data Structure

The `Sequence` class represents a single generation request with its token history, status, and sampling parameters.

**Core Attributes:**

| Attribute | Type | Description |
|-----------|------|-------------|
| `sequence_id` | int | Unique identifier assigned via `count()` iterator |
| `status` | SequenceStatus | Current state: WAITING, RUNNING, or FINISHED |
| `token_ids` | list | Complete list of tokens (prompt + generated) |
| `last_token` | int | Most recently generated token ID |
| `num_tokens` | int | Total token count in sequence |
| `num_prompt_tokens` | int | Number of tokens in original prompt |
| `num_cached_tokens` | int | Number of tokens already stored in KV cache |
| `block_table` | list | List of block IDs allocated for KV cache |
| `temperature` | float | Sampling temperature from `SamplingParams` |
| `max_tokens` | int | Maximum completion tokens to generate |
| `ignore_eos` | bool | Whether to ignore end-of-sequence tokens |
| `top_p` | float | Nucleus sampling parameter |
| `finish_reason` | FinishReason | Reason for completion (LENGTH/STOP/NOT_FINISHED) |

**Block-Based Token Organization:**

Tokens are organized into fixed-size blocks for efficient KV cache management. The block size is defined by `KVCACHE_BLOCK_SIZE = 256` [nanorlhf/kernels/flash_attn_decode/ops.py:12]().

```python
# Key properties for block management
num_blocks = (num_tokens + block_size - 1) // block_size
num_cached_blocks = num_cached_tokens // block_size
last_block_num_tokens = num_tokens - (num_blocks - 1) * block_size
```

The `block(i)` method retrieves tokens for the i-th block [nanorlhf/nanovllm/core/sequence.py:154-165]().

**Sources:** [nanorlhf/nanovllm/core/sequence.py:29-214](), [nanorlhf/kernels/flash_attn_decode/ops.py:12]()

## Sequence Status Lifecycle

Each sequence progresses through a well-defined state machine during its lifetime.

```mermaid
stateDiagram-v2
    [*] --> WAITING: "Sequence created"
    WAITING --> RUNNING: "Scheduler allocates blocks"
    RUNNING --> WAITING: "Preempted (resource shortage)"
    RUNNING --> FINISHED: "EOS token generated"
    RUNNING --> FINISHED: "max_tokens reached"
    FINISHED --> [*]
    
    note right of WAITING
        status = SequenceStatus.WAITING
        Queued in scheduler.waiting
        No KV cache allocated
    end note
    
    note right of RUNNING
        status = SequenceStatus.RUNNING
        Queued in scheduler.running
        KV cache blocks allocated
    end note
    
    note right of FINISHED
        status = SequenceStatus.FINISHED
        finish_reason = STOP or LENGTH
        KV cache deallocated
    end note
```

**Status Enum Definitions:**

```python
class SequenceStatus(Enum):
    WAITING = auto()  # Queued, awaiting resources
    RUNNING = auto()  # Active generation
    FINISHED = auto() # Completed
```

**Finish Reason Enum:**

```python
class FinishReason(Enum):
    LENGTH = auto()        # Reached max_tokens
    STOP = auto()          # Generated EOS token
    NOT_FINISHED = auto()  # Still generating
```

**Sources:** [nanorlhf/nanovllm/core/sequence.py:9-27](), [nanorlhf/nanovllm/core/scheduler.py:94-131]()

## Scheduler Architecture

The `Scheduler` class orchestrates sequence execution by maintaining two deques and coordinating with the `BlockManager`.

```mermaid
graph TB
    subgraph "Scheduler State"
        waiting["waiting: deque()<br/>Sequences awaiting resources"]
        running["running: deque()<br/>Sequences actively generating"]
        block_mgr["BlockManager<br/>num_blocks, block_size<br/>Tracks free/allocated blocks"]
    end
    
    subgraph "Scheduler Methods"
        add["add(sequence)<br/>Append to waiting queue"]
        schedule["schedule()<br/>Select sequences for execution<br/>Returns (sequences, is_prefill)"]
        preempt["preempt(sequence)<br/>Move RUNNING → WAITING<br/>Deallocate blocks"]
        postprocess["postprocess(sequences, token_ids)<br/>Append tokens, check finish"]
    end
    
    subgraph "External Callers"
        engine["LLMEngine.generate_step()"]
        model_runner["ModelRunner.execute_model()"]
    end
    
    add --> waiting
    schedule --> waiting
    schedule --> running
    schedule --> block_mgr
    preempt --> waiting
    preempt --> running
    preempt --> block_mgr
    postprocess --> running
    postprocess --> block_mgr
    
    engine --> add
    engine --> schedule
    model_runner --> postprocess
    
    style waiting fill:#e1f5ff
    style running fill:#c8e6c9
    style block_mgr fill:#fff4e1
```

**Configuration Parameters:**

| Parameter | Source | Description |
|-----------|--------|-------------|
| `max_num_seqs` | `NanoVLLMConfig` | Maximum sequences scheduled per step |
| `max_num_batched_tokens` | `NanoVLLMConfig` | Maximum total tokens in a batch |
| `eos` | `NanoVLLMConfig` | End-of-sequence token ID |

**Sources:** [nanorlhf/nanovllm/core/scheduler.py:8-132]()

## Scheduling Algorithm

The `schedule()` method implements a two-phase scheduling strategy that prioritizes prefill over decode.

### Schedule Method Flow

```mermaid
flowchart TD
    start["schedule() called"]
    start --> init["Initialize:<br/>scheduled_sequences = []<br/>num_sequences = 0<br/>num_batched_tokens = 0"]
    
    init --> phase1["Phase 1: Try scheduling from waiting queue"]
    phase1 --> check_waiting{"waiting queue<br/>has sequences?"}
    
    check_waiting -->|Yes| check_limits1{"num_sequences < max_num_seqs<br/>AND<br/>num_batched_tokens + len(seq)<br/>≤ max_num_batched_tokens"}
    
    check_limits1 -->|Yes| check_blocks1{"block_manager.<br/>can_allocate(seq)?"}
    
    check_blocks1 -->|Yes| allocate["block_manager.allocate(seq)<br/>seq.status = RUNNING<br/>waiting.popleft()<br/>running.append(seq)<br/>scheduled_sequences.append(seq)<br/>num_sequences += 1<br/>num_batched_tokens += uncached_tokens"]
    
    allocate --> check_waiting
    
    check_blocks1 -->|No| check_scheduled1{"scheduled_sequences<br/>not empty?"}
    check_limits1 -->|No| check_scheduled1
    check_waiting -->|No| check_scheduled1
    
    check_scheduled1 -->|Yes| return_prefill["Return (scheduled_sequences, True)<br/>True = prefill phase"]
    
    check_scheduled1 -->|No| phase2["Phase 2: Schedule from running queue"]
    
    phase2 --> check_running{"running queue<br/>has sequences?"}
    
    check_running -->|Yes| pop_running["seq = running.popleft()"]
    pop_running --> check_append{"block_manager.<br/>can_append(seq)?"}
    
    check_append -->|Yes| append_block["block_manager.may_append(seq)<br/>scheduled_sequences.append(seq)<br/>num_sequences += 1"]
    
    check_append -->|No| has_other_running{"running queue<br/>has more sequences?"}
    
    has_other_running -->|Yes| preempt_other["preempt(running.pop())<br/>Try again"]
    has_other_running -->|No| preempt_self["preempt(seq)<br/>Break loop"]
    
    preempt_other --> check_append
    
    append_block --> check_running_limits{"num_sequences < max_num_seqs<br/>AND running not empty?"}
    
    check_running_limits -->|Yes| check_running
    check_running_limits -->|No| restore_running
    preempt_self --> restore_running
    check_running -->|No| restore_running
    
    restore_running["running.extendleft(<br/>reversed(scheduled_sequences))"]
    restore_running --> return_decode["Return (scheduled_sequences, False)<br/>False = decode phase"]
    
    return_prefill --> end["End"]
    return_decode --> end
    
    style allocate fill:#c8e6c9
    style preempt_other fill:#ffccbc
    style preempt_self fill:#ffccbc
    style return_prefill fill:#e1f5ff
    style return_decode fill:#fff4e1
```

**Phase 1: Prefill Scheduling (lines 64-76)**

The scheduler first attempts to schedule sequences from the `waiting` queue. These sequences require prefill operations where the entire prompt is processed at once.

Conditions for scheduling from waiting:
1. `num_sequences < max_num_seqs` - batch size limit
2. `num_batched_tokens + len(sequence) <= max_num_batched_tokens` - token budget limit
3. `block_manager.can_allocate(sequence)` - sufficient KV cache blocks available

For each scheduled waiting sequence:
- Call `block_manager.allocate(sequence)` to reserve KV cache blocks
- Update `sequence.status = SequenceStatus.RUNNING`
- Move from `waiting` to `running` queue
- Increment `num_batched_tokens` by uncached tokens only: `len(sequence) - sequence.num_cached_tokens`

If any sequences were scheduled, return `(scheduled_sequences, True)` where `True` indicates prefill phase.

**Phase 2: Decode Scheduling (lines 78-92)**

If no waiting sequences could be scheduled, attempt to schedule sequences from the `running` queue. These sequences need only one token generation (decode).

For each running sequence:
- Check `block_manager.can_append(sequence)` - can allocate one more KV cache block
- If allocation fails, preempt other running sequences to free blocks
- If no sequences remain to preempt, preempt the current sequence and break

The scheduled sequences are then restored to the front of the `running` queue using `extendleft(reversed(...))` to preserve order. Returns `(scheduled_sequences, False)` where `False` indicates decode phase.

**Sources:** [nanorlhf/nanovllm/core/scheduler.py:45-92]()

## Preemption Mechanism

When the scheduler cannot allocate sufficient KV cache blocks for a sequence, it preempts lower-priority running sequences.

**Preemption Process:**

```mermaid
sequenceDiagram
    participant S as Scheduler
    participant Seq as Sequence
    participant BM as BlockManager
    participant WQ as waiting queue
    participant RQ as running queue
    
    Note over S: can_append(seq) returns False
    S->>RQ: pop() lower priority sequence
    S->>Seq: status = WAITING
    S->>BM: deallocate(sequence)
    BM-->>BM: Free blocks back to pool
    S->>WQ: appendleft(sequence)
    Note over WQ: Preempted sequences have<br/>higher priority than new requests
```

**Preempt Method Implementation:**

The `preempt()` method [nanorlhf/nanovllm/core/scheduler.py:94-106]() performs three operations:
1. Set `sequence.status = SequenceStatus.WAITING`
2. Call `block_manager.deallocate(sequence)` to free allocated blocks
3. Insert sequence at the front of `waiting` queue via `appendleft()` for priority

Preempted sequences maintain higher priority than newly added sequences because they use `appendleft()` rather than `append()`.

**Sources:** [nanorlhf/nanovllm/core/scheduler.py:94-106]()

## Postprocessing and Completion

After the model runner executes a batch, the scheduler's `postprocess()` method updates sequences with generated tokens and checks for completion.

**Postprocess Flow:**

```mermaid
flowchart TD
    start["postprocess(sequences, generated_token_ids)"]
    start --> loop["For each (sequence, token_id) pair"]
    
    loop --> append["sequence.append_token(token_id)<br/>Updates: token_ids, last_token, num_tokens"]
    
    append --> check_eos{"!ignore_eos AND<br/>token_id == eos?"}
    
    check_eos -->|Yes| finish_stop["sequence.finish_reason = STOP<br/>finished = True"]
    
    check_eos -->|No| check_length{"num_completion_tokens<br/>≥ max_tokens?"}
    
    check_length -->|Yes| finish_length["sequence.finish_reason = LENGTH<br/>finished = True"]
    
    check_length -->|No| next_seq["Continue to next sequence"]
    
    finish_stop --> finalize
    finish_length --> finalize
    
    finalize["sequence.status = FINISHED<br/>block_manager.deallocate(sequence)<br/>running.remove(sequence)"]
    
    finalize --> next_seq
    next_seq --> loop_check{"More sequences?"}
    loop_check -->|Yes| loop
    loop_check -->|No| end["End"]
    
    style finish_stop fill:#ffccbc
    style finish_length fill:#ffccbc
    style finalize fill:#e1f5ff
```

**Completion Conditions:**

| Condition | Finish Reason | Logic |
|-----------|---------------|-------|
| EOS token generated | `FinishReason.STOP` | `generated_token_id == eos` (unless `ignore_eos=True`) |
| Max length reached | `FinishReason.LENGTH` | `num_completion_tokens >= max_tokens` |

When a sequence finishes:
1. `sequence.status = SequenceStatus.FINISHED`
2. `block_manager.deallocate(sequence)` frees KV cache blocks
3. `running.remove(sequence)` removes from active queue

**Sources:** [nanorlhf/nanovllm/core/scheduler.py:108-131]()

## Prefill vs Decode Phase Execution

The scheduler's return value determines which execution path the model runner follows. The `Context` global state coordinates this behavior.

### Context State Management

The `Context` dataclass [nanorlhf/kernels/utils/vllm.py:14-24]() stores global state for flash attention operations:

| Field | Type | Purpose |
|-------|------|---------|
| `is_prefill` | bool | True for prefill, False for decode |
| `slot_mapping` | Tensor | Maps tokens to KV cache slots |
| `context_lens` | Tensor | Length of context for each sequence |
| `block_tables` | Tensor | Block IDs for each sequence |
| `cu_seq_lens_q` | Tensor | Cumulative query sequence lengths (prefill) |
| `cu_seq_lens_k` | Tensor | Cumulative key sequence lengths (prefill) |
| `max_seq_len_q` | int | Maximum query sequence length (prefill) |
| `max_seq_len_k` | int | Maximum key sequence length (prefill) |

The context is set via `set_context()` [nanorlhf/kernels/utils/vllm.py:33-56]() before model execution and accessed via `get_context()` during attention computation.

### Execution Path Dispatch

```mermaid
flowchart TD
    schedule["scheduler.schedule()"]
    schedule --> check_prefill{"is_prefill?"}
    
    check_prefill -->|True| set_prefill["set_context(<br/>is_prefill=True,<br/>cu_seq_lens_q,<br/>cu_seq_lens_k,<br/>max_seq_len_q,<br/>max_seq_len_k,<br/>slot_mapping)"]
    
    check_prefill -->|False| set_decode["set_context(<br/>is_prefill=False,<br/>block_tables,<br/>context_lens,<br/>slot_mapping)"]
    
    set_prefill --> model_fwd["model.forward()"]
    set_decode --> model_fwd
    
    model_fwd --> attn_layer["Attention Layer"]
    
    attn_layer --> store_cache["store_kv_to_cache(<br/>slot_mapping)"]
    
    store_cache --> check_ctx{"context.is_prefill?"}
    
    check_ctx -->|True| prefill_path["compute_prefill()<br/>• flash_attn_varlen_func<br/>• Variable-length packed batch<br/>• cu_seq_lens for ragged tensors"]
    
    check_ctx -->|False| decode_path["compute_decode()<br/>• flash_attn_decode_paged<br/>• Single token per sequence<br/>• Paged KV cache access"]
    
    prefill_path --> output["Output"]
    decode_path --> output
    
    style set_prefill fill:#e1f5ff
    style set_decode fill:#fff4e1
    style prefill_path fill:#e1f5ff
    style decode_path fill:#fff4e1
```

**Prefill Phase Characteristics:**

- Processes entire prompt tokens at once
- Uses `flash_attn_varlen_func` for variable-length attention [nanorlhf/kernels/utils/vllm.py:156-171]()
- Requires `cu_seq_lens_q` and `cu_seq_lens_k` for ragged tensor indexing
- Stores all prompt KV pairs to cache
- Higher computational cost but amortized across prompt length

**Decode Phase Characteristics:**

- Processes one token per sequence
- Uses `flash_attn_decode_paged` with split-K parallelization [nanorlhf/kernels/utils/vllm.py:220-233]()
- Requires `block_tables` and `context_lens` for paged cache access
- Stores only the new token's KV pair
- Lower per-token cost, executed repeatedly

**Sources:** [nanorlhf/kernels/utils/vllm.py:14-337](), [nanorlhf/kernels/flash_attn_decode/ops.py:42-173]()

## Integration with BlockManager

The scheduler delegates all KV cache block management to the `BlockManager` class. While the `BlockManager` implementation is covered in detail in [Paged KV Cache and Context Management](#6.3), this section explains the scheduler's interface with it.

**BlockManager Interface:**

```python
class BlockManager:
    def __init__(self, num_blocks, block_size):
        # Initialize with total blocks and block size
        pass
    
    def can_allocate(self, sequence) -> bool:
        # Check if enough blocks available for sequence
        pass
    
    def allocate(self, sequence):
        # Allocate blocks and populate sequence.block_table
        pass
    
    def can_append(self, sequence) -> bool:
        # Check if can allocate one more block for new token
        pass
    
    def may_append(self, sequence):
        # Allocate additional block if needed
        pass
    
    def deallocate(self, sequence):
        # Free all blocks in sequence.block_table
        pass
```

**Scheduler Usage Patterns:**

| Scenario | BlockManager Calls | Sequence State Change |
|----------|-------------------|----------------------|
| Schedule waiting sequence | `can_allocate()` → `allocate()` | WAITING → RUNNING |
| Schedule running sequence | `can_append()` → `may_append()` | RUNNING (continues) |
| Preempt sequence | `deallocate()` | RUNNING → WAITING |
| Finish sequence | `deallocate()` | RUNNING → FINISHED |

The `BlockManager` maintains a free block pool and tracks which blocks are allocated to which sequences. The `sequence.block_table` field stores the list of allocated block IDs, which is used by the paged attention kernels to access KV cache.

**Sources:** [nanorlhf/nanovllm/core/scheduler.py:20-23](), [nanorlhf/nanovllm/core/scheduler.py:66-90]()

## Summary

The sequence scheduling system implements a complete lifecycle management system for LLM generation requests:

1. **Sequence Creation:** New requests instantiate `Sequence` objects with WAITING status
2. **Prefill Scheduling:** Scheduler prioritizes waiting sequences, allocates KV cache blocks
3. **Decode Scheduling:** Running sequences generate one token at a time
4. **Resource Management:** BlockManager allocates/deallocates paged KV cache blocks
5. **Preemption:** Resource-starved sequences are paused and re-queued with priority
6. **Completion:** Sequences finish when EOS token generated or max_tokens reached
7. **Cleanup:** Finished sequences have their blocks deallocated

This design enables efficient continuous batching where sequences at different generation stages execute together, maximizing GPU utilization while managing limited KV cache memory.

---

# Page: Paged KV Cache and Context Management

# Paged KV Cache and Context Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nanorlhf/kernels/flash_attn_decode/ops.py](nanorlhf/kernels/flash_attn_decode/ops.py)
- [nanorlhf/kernels/flash_attn_decode/split_k.py](nanorlhf/kernels/flash_attn_decode/split_k.py)
- [nanorlhf/kernels/utils/vllm.py](nanorlhf/kernels/utils/vllm.py)
- [nanorlhf/nanovllm/core/scheduler.py](nanorlhf/nanovllm/core/scheduler.py)
- [nanorlhf/nanovllm/core/sequence.py](nanorlhf/nanovllm/core/sequence.py)

</details>



This page explains the paged memory architecture used by nanovllm for efficient KV cache management during inference. It covers the block-based memory organization, the mapping from logical sequence positions to physical cache slots, the global `Context` state object that coordinates prefill and decode operations, and how the Triton kernels access the paged cache.

For information about the sequence scheduling and lifecycle that determines when sequences are allocated blocks, see [Sequence Scheduling and Lifecycle](#6.2). For details on the attention kernel implementations themselves, see [Flash Attention and Paged Attention](#5.1).

## Paged Memory Architecture

The nanovllm inference engine uses a **paged memory architecture** to manage the key-value cache efficiently. Instead of allocating contiguous memory for each sequence's entire KV cache, memory is divided into fixed-size blocks (pages), and sequences can use any available blocks in a non-contiguous manner.

### Block-Based Organization

The KV cache is organized as follows:

- **Physical Memory**: The entire KV cache is a tensor of shape `(num_blocks, block_size, kv_heads, head_dim)`
- **Block Size**: Fixed at `KVCACHE_BLOCK_SIZE = 256` tokens per block
- **Block Allocation**: Managed by `BlockManager` which tracks free and allocated blocks

**Sources:** [nanorlhf/kernels/flash_attn_decode/ops.py:12](), [nanorlhf/nanovllm/core/sequence.py:49]()

### Memory Efficiency Benefits

```mermaid
graph TB
    subgraph "Contiguous Allocation (Naive)"
        seq1["Sequence 1<br/>50 tokens<br/>wasteful: 206 tokens"]
        seq2["Sequence 2<br/>200 tokens<br/>wasteful: 56 tokens"]
        seq3["Sequence 3<br/>150 tokens<br/>wasteful: 106 tokens"]
    end
    
    subgraph "Paged Allocation (nanovllm)"
        subgraph blocks1["Sequence 1: 1 block"]
            b1["Block 0<br/>50 tokens used<br/>206 tokens free"]
        end
        subgraph blocks2["Sequence 2: 1 block"]
            b2["Block 1<br/>200 tokens used<br/>56 tokens free"]
        end
        subgraph blocks3["Sequence 3: 1 block"]
            b3["Block 2<br/>150 tokens used<br/>106 tokens free"]
        end
        
        shared["Blocks can be<br/>shared across seqs<br/>or freed individually"]
    end
    
    blocks1 --> shared
    blocks2 --> shared
    blocks3 --> shared
```

**Benefits of paging:**
1. **Reduced fragmentation**: Sequences don't need contiguous memory
2. **Dynamic allocation**: Blocks allocated only as sequence grows
3. **Efficient preemption**: Can free individual blocks when preempting sequences
4. **Memory sharing**: Potential for prefix sharing (future optimization)

**Sources:** [nanorlhf/nanovllm/core/scheduler.py:20-23]()

## Sequence Block Management

Each `Sequence` object tracks its block allocation through several key attributes:

| Attribute | Type | Description |
|-----------|------|-------------|
| `block_table` | `list[int]` | List of physical block IDs allocated to this sequence |
| `num_tokens` | `int` | Total number of tokens in the sequence |
| `num_cached_tokens` | `int` | Number of tokens already written to KV cache |
| `block_size` | `int` | Tokens per block (256) |
| `num_blocks` | `int` | Total blocks needed: `ceil(num_tokens / block_size)` |
| `num_cached_blocks` | `int` | Blocks fully written: `num_cached_tokens // block_size` |

**Sources:** [nanorlhf/nanovllm/core/sequence.py:29-64]()

### Block Table and Token Addressing

The `block_table` provides the mapping from logical block indices to physical block IDs:

```mermaid
graph LR
    subgraph "Sequence with 520 tokens (3 blocks needed)"
        logical["Logical blocks:<br/>[0, 1, 2]"]
    end
    
    subgraph "Block Table"
        bt["block_table = [7, 3, 15]"]
    end
    
    subgraph "Physical KV Cache"
        b7["Block 7<br/>tokens 0-255"]
        b3["Block 3<br/>tokens 256-511"]
        b15["Block 15<br/>tokens 512-519"]
    end
    
    logical -->|"maps to"| bt
    bt -->|"Block 0 → 7"| b7
    bt -->|"Block 1 → 3"| b3
    bt -->|"Block 2 → 15"| b15
```

To access token `i` in a sequence:
1. Compute logical block: `block_idx = i // block_size`
2. Lookup physical block: `physical_block = block_table[block_idx]`
3. Compute offset within block: `block_offset = i % block_size`
4. Compute slot in cache: `slot = physical_block * block_size + block_offset`

**Sources:** [nanorlhf/nanovllm/core/sequence.py:115-152]()

### Block Properties

The `Sequence` class provides several computed properties for block management:

```python
# Number of blocks needed for current sequence length
@property
def num_blocks(self):
    return (self.num_tokens + self.block_size - 1) // self.block_size

# Number of fully cached blocks
@property  
def num_cached_blocks(self):
    return self.num_cached_tokens // self.block_size

# Tokens in the last (partial) block
@property
def last_block_num_tokens(self):
    return self.num_tokens - (self.num_blocks - 1) * self.block_size

# Get tokens in a specific block
def block(self, i):
    return self.token_ids[i * self.block_size : (i + 1) * self.block_size]
```

**Sources:** [nanorlhf/nanovllm/core/sequence.py:135-165]()

## Global Context State

The nanovllm system uses a global `Context` object to coordinate KV cache operations between the scheduler, model runner, and attention kernels. This avoids passing numerous parameters through the model forward pass.

### Context Class Definition

```mermaid
classDiagram
    class Context {
        +bool is_prefill
        +Tensor slot_mapping
        +Tensor context_lens
        +Tensor block_tables
        +Tensor cu_seq_lens_q
        +Tensor cu_seq_lens_k
        +int max_seq_len_q
        +int max_seq_len_k
    }
    
    class GLOBAL_CONTEXT {
        <<singleton>>
    }
    
    GLOBAL_CONTEXT --> Context
    
    note for Context "Set by ModelRunner before forward pass<br/>Read by paged_flash_attention_forward<br/>Used by attention kernels"
```

**Sources:** [nanorlhf/kernels/utils/vllm.py:14-26]()

### Context Fields by Phase

The `Context` fields used differ between prefill and decode phases:

| Field | Prefill | Decode | Description |
|-------|---------|--------|-------------|
| `is_prefill` | `True` | `False` | Indicates current execution phase |
| `slot_mapping` | Required | Required | Maps token positions to cache slots |
| `block_tables` | Optional | Required | Maps sequence blocks to physical blocks |
| `context_lens` | Optional | Required | Length of cached context per sequence |
| `cu_seq_lens_q` | Required | - | Cumulative query sequence lengths (packed) |
| `cu_seq_lens_k` | Required | - | Cumulative key sequence lengths (packed) |
| `max_seq_len_q` | Required | - | Maximum query sequence length |
| `max_seq_len_k` | Required | - | Maximum key sequence length |

**Sources:** [nanorlhf/kernels/utils/vllm.py:14-24]()

### Context Management Functions

Three functions manage the global context:

```python
def set_context(is_prefill, slot_mapping=None, context_lens=None, 
                block_tables=None, cu_seq_lens_q=None, ...):
    """Set the global context before model forward pass"""
    
def get_context() -> Context:
    """Retrieve the current global context"""
    
def reset_context():
    """Clear the global context after forward pass"""
```

**Typical usage pattern:**
1. `ModelRunner` calls `set_context()` with batch-specific data
2. Model's attention layers call `get_context()` to access cache info
3. After forward pass, `reset_context()` clears state

**Sources:** [nanorlhf/kernels/utils/vllm.py:29-61]()

## Slot Mapping Computation

The `slot_mapping` tensor maps each token position in the batch to its corresponding slot in the physical KV cache. This is computed differently for prefill and decode phases.

### Prefill Slot Mapping

During prefill, we need to map all tokens in the prompt to cache slots:

```mermaid
graph TB
    subgraph "Batch of 2 sequences"
        seq1["Seq 1: tokens [0,1,2]<br/>block_table=[5]"]
        seq2["Seq 2: tokens [0,1,2,3,4]<br/>block_table=[8]"]
    end
    
    subgraph "Slot Mapping Computation"
        compute["For each token i in sequence:<br/>block_idx = i // 256<br/>block_offset = i % 256<br/>physical_block = block_table[block_idx]<br/>slot = physical_block * 256 + block_offset"]
    end
    
    subgraph "Result"
        slots["slot_mapping = [<br/>  5*256+0, 5*256+1, 5*256+2,<br/>  8*256+0, 8*256+1, 8*256+2, 8*256+3, 8*256+4<br/>]"]
    end
    
    seq1 --> compute
    seq2 --> compute
    compute --> slots
```

The `slot_mapping` has length equal to total tokens in the batch (packed sequences).

**Sources:** [nanorlhf/kernels/utils/vllm.py:75-83]()

### Decode Slot Mapping

During decode, only the newly generated token needs to be written to cache:

```mermaid
graph TB
    subgraph "Batch of 2 sequences"
        seq1["Seq 1: 150 tokens total<br/>new token at position 150<br/>block_table=[5,6]"]
        seq2["Seq 2: 260 tokens total<br/>new token at position 260<br/>block_table=[8,9,10]"]
    end
    
    subgraph "Slot Mapping for New Tokens"
        compute["For new token at position i:<br/>block_idx = i // 256<br/>block_offset = i % 256<br/>physical_block = block_table[block_idx]<br/>slot = physical_block * 256 + block_offset"]
    end
    
    subgraph "Result"
        slots["slot_mapping = [<br/>  5*256+150,  # Seq 1's new token<br/>  10*256+4    # Seq 2's new token (block 2, offset 4)<br/>]"]
    end
    
    seq1 --> compute
    seq2 --> compute
    compute --> slots
```

The `slot_mapping` has length equal to batch size (one token per sequence).

**Sources:** [nanorlhf/kernels/utils/vllm.py:85-93]()

## Paged Attention Kernel Execution

The paged attention kernels use the block table and context lengths to efficiently access KV cache during attention computation.

### Kernel Block Loading

The `flash_attn_decode_kernel_split_k_paged` kernel demonstrates how paged access works:

```mermaid
graph TB
    subgraph "Inputs to Kernel"
        q["Query: (B*H, 1, D)"]
        cache["KV Cache:<br/>(num_blocks, block_size, kv_heads, D)"]
        bt["Block Tables:<br/>(B, max_num_blocks)"]
        cl["Context Lens: (B,)"]
    end
    
    subgraph "Kernel Execution (per sequence)"
        loop["For each KV position in range:"]
        compute_block["block_idx = kv_idx // block_size<br/>block_offset = kv_idx % block_size"]
        lookup["physical_block = block_table[b, block_idx]"]
        compute_slot["slot = physical_block * block_size + block_offset"]
        load["Load K[slot], V[slot] from cache"]
        attn["Compute attention score<br/>Accumulate weighted value"]
    end
    
    q --> loop
    cache --> load
    bt --> lookup
    cl --> loop
    
    loop --> compute_block
    compute_block --> lookup
    lookup --> compute_slot
    compute_slot --> load
    load --> attn
```

**Key kernel operations:**

1. **Block index computation**: `block_idx = kv_idx // kv_block_size` [split_k.py:134]()
2. **Block offset**: `block_off = kv_idx - block_idx * kv_block_size` [split_k.py:135]()
3. **Block table lookup**: `page_id = tl.load(bt_base + block_idx * stride_bt_blk)` [split_k.py:138]()
4. **Slot computation**: `slot = page_id * kv_block_size + block_off` [split_k.py:141]()
5. **KV loading**: `k_ptrs = k_cache_ptr + slot[:, None] * stride_cache_slot + ...` [split_k.py:144-149]()

**Sources:** [nanorlhf/kernels/flash_attn_decode/split_k.py:130-152]()

### Split-K Decoding Strategy

The paged kernel uses split-K parallelization along the KV sequence length dimension:

```mermaid
graph LR
    subgraph "Long KV Context (1024 tokens)"
        ctx["Context Length = 1024"]
    end
    
    subgraph "Split-K Division (split_k=4)"
        s0["Split 0<br/>KV [0:256]"]
        s1["Split 1<br/>KV [256:512]"]
        s2["Split 2<br/>KV [512:768]"]
        s3["Split 3<br/>KV [768:1024]"]
    end
    
    subgraph "Partial Results"
        r0["ez_dot_v[0]<br/>max_q[0]<br/>ez_sum[0]"]
        r1["ez_dot_v[1]<br/>max_q[1]<br/>ez_sum[1]"]
        r2["ez_dot_v[2]<br/>max_q[2]<br/>ez_sum[2]"]
        r3["ez_dot_v[3]<br/>max_q[3]<br/>ez_sum[3]"]
    end
    
    subgraph "Reduce-K Kernel"
        reduce["Combine partial results<br/>with proper exp rescaling"]
    end
    
    final["Final Output"]
    
    ctx --> s0
    ctx --> s1
    ctx --> s2
    ctx --> s3
    
    s0 --> r0
    s1 --> r1
    s2 --> r2
    s3 --> r3
    
    r0 --> reduce
    r1 --> reduce
    r2 --> reduce
    r3 --> reduce
    
    reduce --> final
```

**Why Split-K for decode:**
- Query length is 1 (single token), no parallelism available there
- KV context can be very long (hundreds/thousands of tokens)
- Splitting along KV length provides parallelism
- Each split computes partial attention over a subset of KV positions
- Reduce kernel combines partial results using proper softmax rescaling

**Note:** In current implementation, `split_k=1` for CUDA graph compatibility [ops.py:78]()

**Sources:** [nanorlhf/kernels/flash_attn_decode/split_k.py:46-66](), [nanorlhf/kernels/flash_attn_decode/ops.py:78]()

## Prefill and Decode Execution Paths

The `paged_flash_attention_forward` function routes to different execution paths based on the context state:

### High-Level Routing

```mermaid
graph TB
    entry["paged_flash_attention_forward"]
    get["context = get_context()"]
    store["store_cache(...)"]
    
    check{"context.is_prefill?"}
    
    prefill["compute_prefill(...)"]
    decode["compute_decode(...)"]
    
    prefill_ops["• flash_attn_varlen_func<br/>• Variable-length sequences<br/>• cu_seq_lens_q/k<br/>• Packed batch format"]
    
    decode_ops["• flash_attn_decode_paged<br/>• Split-K parallelization<br/>• Block tables + context_lens<br/>• Paged KV access"]
    
    output["Return attention output"]
    
    entry --> get
    get --> store
    store --> check
    
    check -->|Yes| prefill
    check -->|No| decode
    
    prefill --> prefill_ops
    decode --> decode_ops
    
    prefill_ops --> output
    decode_ops --> output
```

**Sources:** [nanorlhf/kernels/utils/vllm.py:236-337]()

### Prefill Path Details

During prefill, sequences are processed in packed format with variable lengths:

```python
def compute_prefill(context, query_states, key_states, value_states, 
                    key_cache, value_cache, dim, scaling, is_causal):
    # Extract cumulative sequence lengths
    cu_seq_lens_q = context.cu_seq_lens_q
    cu_seq_lens_k = context.cu_seq_lens_k
    max_seq_len_q = context.max_seq_len_q
    max_seq_len_k = context.max_seq_len_k
    
    # Reshape to packed format (remove batch dim)
    q = query_states.reshape(-1, num_heads, dim)
    
    # Optionally load from cache if block_tables present
    if context.block_tables is not None:
        k_bh, v_bh = load_kv_from_cache_prefill(...)
    else:
        k_bh = key_states.reshape(-1, num_heads, dim)
        v_bh = value_states.reshape(-1, num_heads, dim)
    
    # Call variable-length flash attention
    output = flash_attn_varlen_func(q, k_bh, v_bh, 
                                    cu_seq_lens_q, cu_seq_lens_k,
                                    max_seq_len_q, max_seq_len_k,
                                    softmax_scale=scaling, causal=is_causal)
    return output
```

**Sources:** [nanorlhf/kernels/utils/vllm.py:96-171]()

### Decode Path Details

During decode, each sequence generates one token, accessing full cached context:

```python
def compute_decode(context, query_states, key_cache, value_cache,
                   batch_size, seq_len_q, num_heads, dim, scaling, is_causal):
    assert seq_len_q == 1  # Single token decode
    assert context.block_tables is not None
    assert context.context_lens is not None
    
    # Reshape query to (B*H, 1, D)
    q_bh = query_states.permute(0, 2, 1, 3).reshape(
        batch_size * num_heads, seq_len_q, dim)
    
    # Reshape cache to slot format
    num_slots = num_blocks * block_size
    k_slots = key_cache.view(num_slots, kv_heads, dim)
    v_slots = value_cache.view(num_slots, kv_heads, dim)
    
    # Call paged decode attention
    output = flash_attn_decode_paged(
        q_bh=q_bh,
        k_slots=k_slots, 
        v_slots=v_slots,
        block_tables=context.block_tables,
        context_lens=context.context_lens,
        num_heads=num_heads,
        kv_heads=kv_heads,
        causal=is_causal,
        softmax_scale=scaling,
        kv_block_size=block_size,
    )
    return output
```

**Sources:** [nanorlhf/kernels/utils/vllm.py:174-233]()

## KV Cache Store Operations

The `store_cache` function writes new key-value states to the paged cache using the slot mapping:

### Store Logic by Phase

```mermaid
graph TB
    entry["store_cache(context, key_states, value_states, key_cache, value_cache)"]
    
    check{"context.is_prefill?"}
    
    prefill_path["Prefill: Store all tokens<br/>k_for_cache = key_states<br/>v_for_cache = value_states"]
    
    decode_path["Decode: Store only last token<br/>k_for_cache = key_states[:, -1:, :, :]<br/>v_for_cache = value_states[:, -1:, :, :]"]
    
    store["store_kv_to_cache(<br/>  key_states_not_repeated=k_for_cache,<br/>  value_states_not_repeated=v_for_cache,<br/>  key_cache=key_cache,<br/>  value_cache=value_cache,<br/>  slot_mapping=context.slot_mapping<br/>)"]
    
    kernel["Triton kernel:<br/>For each token i:<br/>  slot = slot_mapping[i]<br/>  key_cache[slot] = k_for_cache[i]<br/>  value_cache[slot] = v_for_cache[i]"]
    
    entry --> check
    check -->|Yes| prefill_path
    check -->|No| decode_path
    
    prefill_path --> store
    decode_path --> store
    store --> kernel
```

**Key implementation details:**
- During prefill: All tokens in prompt are stored
- During decode: Only the newly generated token (last position) is stored
- Slot mapping computed by scheduler determines exact cache positions
- Store operation is a simple indexed write using the slot mapping

**Sources:** [nanorlhf/kernels/utils/vllm.py:64-93]()

## Memory Layout Summary

The complete memory layout connects sequences, blocks, and physical cache:

```mermaid
graph TB
    subgraph "Scheduler Layer"
        seqs["Sequences<br/>- token_ids<br/>- block_table<br/>- num_cached_tokens"]
        bm["BlockManager<br/>- Tracks free blocks<br/>- Allocates on demand"]
    end
    
    subgraph "Context Layer"
        ctx["Context (global)<br/>- slot_mapping<br/>- block_tables (batched)<br/>- context_lens<br/>- is_prefill"]
    end
    
    subgraph "Physical Memory"
        kcache["key_cache<br/>(num_blocks, 256, kv_heads, dim)"]
        vcache["value_cache<br/>(num_blocks, 256, kv_heads, dim)"]
    end
    
    subgraph "Kernel Layer"
        splitk["flash_attn_decode_kernel_split_k_paged<br/>- Reads block_tables<br/>- Computes slots on-the-fly<br/>- Loads from k_cache/v_cache"]
        store["store_kv_to_cache<br/>- Uses slot_mapping<br/>- Writes to k_cache/v_cache"]
    end
    
    seqs -->|"provides"| ctx
    bm -->|"allocates"| kcache
    bm -->|"allocates"| vcache
    
    ctx -->|"passed to"| splitk
    ctx -->|"passed to"| store
    
    splitk -->|"reads"| kcache
    splitk -->|"reads"| vcache
    store -->|"writes"| kcache
    store -->|"writes"| vcache
```

**Key data flow:**
1. `BlockManager` allocates physical blocks and updates sequence `block_table`
2. `ModelRunner` constructs batched `block_tables` and `slot_mapping`
3. `set_context()` establishes global state before forward pass
4. Attention layers call `paged_flash_attention_forward` which reads context
5. Store operations write new KV using `slot_mapping`
6. Decode kernels read KV using `block_tables` and `context_lens`

**Sources:** [nanorlhf/nanovllm/core/sequence.py](), [nanorlhf/nanovllm/core/scheduler.py](), [nanorlhf/kernels/utils/vllm.py](), [nanorlhf/kernels/flash_attn_decode/split_k.py]()

---

# Page: nanoverl: RLHF Training Framework

# nanoverl: RLHF Training Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/one_step.png](assets/one_step.png)
- [nanorlhf/nanosets/io/json_io.py](nanorlhf/nanosets/io/json_io.py)
- [nanorlhf/nanosets/utils.py](nanorlhf/nanosets/utils.py)
- [nanorlhf/nanoverl/trainer/rl_trainer.py](nanorlhf/nanoverl/trainer/rl_trainer.py)
- [nanorlhf/nanoverl/trainer/sft_trainer.py](nanorlhf/nanoverl/trainer/sft_trainer.py)

</details>



`nanoverl` is the top-level orchestration framework in nanoRLHF that coordinates all other modules to implement complete RLHF training workflows. It provides trainer implementations for both Supervised Fine-Tuning (SFT) and Reinforcement Learning (RL) using PPO, managing distributed execution, data loading, model parallelism, and evaluation.

This page introduces the overall architecture and integration patterns of `nanoverl`. For detailed information about specific training phases, see:
- [Supervised Fine-Tuning (SFT)](#7.2) for SFT trainer implementation details
- [Reinforcement Learning with PPO](#7.3) for RL trainer and PPO algorithm
- [RL Training Deep Dive: Actors, Critics, and Rollouts](#7.4) for actor-critic architecture and rollout generation

## Module Purpose and Scope

The `nanoverl` module serves as the integration layer that:

1. **Orchestrates distributed training** across multiple GPUs using `nanoray` for worker management
2. **Loads and processes data** from `nanosets` datasets via PyTorch DataLoaders
3. **Coordinates 3D-parallelized models** using `nanotron` for tensor, pipeline, and data parallelism
4. **Manages rollout generation** via `nanovllm` inference engine during RL training
5. **Implements training algorithms** including supervised learning and PPO-based reinforcement learning
6. **Handles checkpointing** for both parallelized and merged model formats

Unlike the lower-level modules which provide foundational capabilities (data handling, distributed runtime, parallelism), `nanoverl` implements the actual training logic and workflow orchestration.

Sources: [README.md:81-87](), [nanorlhf/nanoverl/trainer/sft_trainer.py:1-181](), [nanorlhf/nanoverl/trainer/rl_trainer.py:1-293]()

## High-Level Architecture

```mermaid
graph TB
    subgraph "nanoverl Framework"
        Trainers["Trainers<br/>SFTTrainer<br/>RLTrainer"]
        Workers["Workers<br/>SFTWorker<br/>ActorCriticRefWorker<br/>RolloutWorker"]
        Groups["Worker Groups<br/>SFTWorkerGroup<br/>ActorCriticRefWorkerGroup<br/>RolloutWorkerGroup"]
        Datasets["Datasets<br/>SFTDataset<br/>RLDataset"]
        Configs["Configurations<br/>SFTConfig<br/>RLConfig"]
        Reward["Reward Manager<br/>RewardManager"]
    end
    
    subgraph "External Modules"
        nanosets["nanosets<br/>Dataset loading"]
        nanoray["nanoray<br/>Worker spawning<br/>RPC coordination"]
        nanotron["nanotron<br/>3D Parallelism<br/>Checkpointing"]
        nanovllm["nanovllm<br/>Rollout generation"]
        kernels["kernels<br/>Attention ops"]
    end
    
    Trainers -->|"load config"| Configs
    Trainers -->|"create DataLoader"| Datasets
    Trainers -->|"spawn workers"| nanoray
    Trainers -->|"coordinate"| Groups
    
    Groups -->|"manage"| Workers
    
    Workers -->|"load model with"| nanotron
    Workers -->|"use kernels"| kernels
    
    Datasets -->|"read .nano files"| nanosets
    
    RolloutWorker -->|"inference via"| nanovllm
    
    Reward -->|"compute scores"| Trainers
```

**Diagram: nanoverl Integration Architecture**

The architecture follows a hierarchical pattern where trainers orchestrate worker groups, which in turn manage individual workers. Each worker encapsulates a specific role (SFT training, actor-critic training, or rollout generation) and leverages the appropriate lower-level modules for its functionality.

Sources: [nanorlhf/nanoverl/trainer/sft_trainer.py:16-174](), [nanorlhf/nanoverl/trainer/rl_trainer.py:19-286]()

## Directory Structure

The `nanoverl` module is organized into functional subdirectories:

```
nanoverl/
├── configs/                    # Configuration dataclasses
│   ├── sft_config.py          # SFTConfig
│   └── rl_config.py           # RLConfig
├── dataset/                    # Dataset implementations
│   ├── sft_dataset.py         # SFTDataset
│   └── rl_dataset.py          # RLDataset
├── trainer/                    # Training orchestration
│   ├── base_trainer.py        # BaseTrainer
│   ├── sft_trainer.py         # SFTTrainer
│   ├── rl_trainer.py          # RLTrainer
│   ├── worker/                # Worker implementations
│   │   ├── sft_worker.py      # SFTWorker
│   │   ├── actor_critic_ref_worker.py  # ActorCriticRefWorker
│   │   └── rollout_worker.py  # RolloutWorker
│   └── worker_group/          # Worker group coordinators
│       ├── sft_worker_group.py
│       ├── actor_critic_ref_worker_group.py
│       └── rollout_worker_group.py
├── reward/                     # Reward computation
│   └── reward_manager.py      # RewardManager
└── utils/                      # Utilities
    └── packing_utils.py       # Sequence packing helpers
```

Sources: [nanorlhf/nanoverl/trainer/sft_trainer.py:1-11](), [nanorlhf/nanoverl/trainer/rl_trainer.py:1-16]()

## Core Training Components

### Trainer Classes

```mermaid
classDiagram
    class BaseTrainer {
        +config
        +global_step
        +wandb_run
        +log(metrics)
    }
    
    class SFTTrainer {
        +train_dataloader
        +valid_dataloader
        +sft_worker_group
        +load_dataloader(split)
        +init_ray(config)
        +create_placement_groups()
        +spawn_workers(config)
        +fit()
    }
    
    class RLTrainer {
        +train_dataloader
        +valid_dataloader
        +actor_critic_ref_worker_group
        +rollout_worker_group
        +reward_manager
        +sync_actor_to_rollout()
        +async_generate_next_batch()
        +fit()
    }
    
    BaseTrainer <|-- SFTTrainer
    BaseTrainer <|-- RLTrainer
```

**Diagram: Trainer Class Hierarchy**

| Trainer | Purpose | Key Methods | Worker Types |
|---------|---------|-------------|--------------|
| `BaseTrainer` | Base class with logging and config management | `log()` | N/A |
| `SFTTrainer` | Supervised fine-tuning orchestration | `load_dataloader()`, `spawn_workers()`, `fit()` | `SFTWorker` |
| `RLTrainer` | RL training with PPO orchestration | `sync_actor_to_rollout()`, `async_generate_next_batch()`, `fit()` | `ActorCriticRefWorker`, `RolloutWorker` |

Sources: [nanorlhf/nanoverl/trainer/sft_trainer.py:16-174](), [nanorlhf/nanoverl/trainer/rl_trainer.py:19-286]()

### Worker Types

Workers are `nanoray.remote` actors that encapsulate model initialization, forward/backward passes, and optimization:

```mermaid
graph LR
    subgraph "SFT Training"
        SFTWorker["SFTWorker<br/>@nanoray.remote<br/>- Initialize model<br/>- Forward/backward<br/>- Optimizer step<br/>- Save checkpoint"]
    end
    
    subgraph "RL Training"
        ACRWorker["ActorCriticRefWorker<br/>@nanoray.remote<br/>- Actor model<br/>- Critic model<br/>- Reference model<br/>- Experience buffer<br/>- PPO update"]
        
        RolloutWorker["RolloutWorker<br/>@nanoray.remote<br/>- LLMEngine<br/>- Generate responses<br/>- Sync actor params"]
    end
    
    SFTWorker -->|"3D parallelism"| nanotron_sft["nanotron<br/>TensorParallel<br/>PipelineParallel<br/>DataParallel"]
    ACRWorker -->|"3D parallelism"| nanotron_rl["nanotron<br/>TensorParallel<br/>PipelineParallel<br/>DataParallel"]
    RolloutWorker -->|"inference"| nanovllm_eng["nanovllm<br/>LLMEngine<br/>ModelRunner"]
```

**Diagram: Worker Architecture and Module Integration**

| Worker Class | Remote Actor | Models Managed | Parallelism | Module Dependencies |
|--------------|--------------|----------------|-------------|---------------------|
| `SFTWorker` | Yes (`@nanoray.remote`) | 1 (policy) | TP, PP, DP (ZeRO) | `nanotron`, `kernels` |
| `ActorCriticRefWorker` | Yes (`@nanoray.remote`) | 3 (actor, critic, reference) | TP, PP, DP (ZeRO) | `nanotron`, `kernels` |
| `RolloutWorker` | Yes (`@nanoray.remote`) | 1 (inference copy) | TP, DP | `nanovllm`, `nanotron`, `kernels` |

Sources: [nanorlhf/nanoverl/trainer/sft_trainer.py:110-126](), [nanorlhf/nanoverl/trainer/rl_trainer.py:125-165]()

### Worker Groups

Worker groups provide a unified interface for coordinating multiple workers:

```python
# SFTWorkerGroup manages SFTWorker instances
sft_worker_group.step(batch, train=True)   # Broadcasts batch to all workers
sft_worker_group.save_parallelized(step)    # Saves distributed checkpoints

# ActorCriticRefWorkerGroup manages ActorCriticRefWorker instances
actor_critic_ref_worker_group.sync_actor_to_rollout()     # Syncs actor params
actor_critic_ref_worker_group.make_experience(tokens, rewards)  # Creates RL experience
actor_critic_ref_worker_group.step()                      # PPO update step

# RolloutWorkerGroup manages RolloutWorker instances (TP groups)
rollout_worker_group.async_generate(batch)  # Async generation
rollout_worker_group.generate(batch)        # Sync generation
```

Worker groups handle broadcasting operations, gathering results, and managing placement group coordination via `nanoray`.

Sources: [nanorlhf/nanoverl/trainer/sft_trainer.py:37-38](), [nanorlhf/nanoverl/trainer/rl_trainer.py:43-45]()

## Data Flow Through nanoverl

```mermaid
sequenceDiagram
    participant Config as "YAML Config"
    participant Trainer as "SFTTrainer/RLTrainer"
    participant nanosets as "nanosets<br/>Dataset"
    participant DataLoader as "PyTorch<br/>DataLoader"
    participant nanoray as "nanoray<br/>Session"
    participant WorkerGroup as "Worker Group"
    participant Workers as "Remote Workers"
    participant nanotron as "nanotron<br/>3D Parallel Model"
    
    Config->>Trainer: "SFTConfig.from_yaml()<br/>RLConfig.from_yaml()"
    
    Trainer->>nanosets: "load .nano file"
    nanosets-->>Trainer: "SFTDataset/RLDataset"
    
    Trainer->>DataLoader: "create with dataset"
    
    Trainer->>nanoray: "nanoray.init(nodes)"
    Trainer->>nanoray: "create_placement_group()"
    
    Trainer->>nanoray: "Worker.remote(config, rank)"
    nanoray->>Workers: "spawn on placement group"
    Workers->>nanotron: "initialize 3D parallel model"
    nanoray-->>Trainer: "worker references"
    
    Trainer->>WorkerGroup: "create with workers"
    
    loop Training Loop
        DataLoader->>Trainer: "next batch"
        Trainer->>WorkerGroup: "step(batch, train=True)"
        WorkerGroup->>nanoray: "broadcast to all workers"
        nanoray->>Workers: "RPC: step.remote(batch)"
        Workers->>nanotron: "forward + backward"
        Workers->>nanotron: "optimizer.step()"
        Workers-->>WorkerGroup: "loss, metrics"
        WorkerGroup-->>Trainer: "aggregated output"
        Trainer->>Trainer: "log(metrics)"
    end
    
    Trainer->>WorkerGroup: "save_parallelized(step)"
    WorkerGroup->>Workers: "save checkpoint shards"
```

**Diagram: Data Flow from Configuration to Training**

This sequence illustrates the complete data flow:

1. **Configuration Loading**: YAML config files are parsed into typed configuration dataclasses
2. **Dataset Initialization**: `.nano` files are loaded via `nanosets` and wrapped in PyTorch-compatible dataset classes
3. **Worker Spawning**: `nanoray` spawns remote workers across GPUs with placement groups
4. **Model Initialization**: Each worker initializes 3D-parallelized models via `nanotron`
5. **Training Loop**: Batches flow from DataLoader → Trainer → WorkerGroup → Workers → Models
6. **Checkpointing**: Parallelized checkpoints are saved across workers

Sources: [nanorlhf/nanoverl/trainer/sft_trainer.py:23-174](), [nanorlhf/nanoverl/trainer/rl_trainer.py:26-286]()

## Integration with Other Modules

### nanosets Integration

`nanoverl` uses `nanosets` for efficient data loading:

```python
# SFTDataset and RLDataset load .nano files
dataset = SFTDataset(file_path)  # Loads .nano table
dataset = RLDataset(file_path, max_prompt_length=config.max_prompt_len)

# DataLoader with custom collate function for packed sequences
dataloader = DataLoader(
    dataset,
    batch_size=config.batch_size,
    collate_fn=packed_collate_fn_for_sft,  # Packs sequences efficiently
    num_workers=config.num_workers,
)
```

The `.nano` format provides zero-copy memory-mapped access to tokenized datasets, enabling efficient data loading without redundant deserialization.

Sources: [nanorlhf/nanoverl/trainer/sft_trainer.py:40-65](), [nanorlhf/nanoverl/trainer/rl_trainer.py:47-72]()

### nanoray Integration

`nanoverl` uses `nanoray` for distributed worker management:

```python
# Initialize nanoray session with node configurations
nodes = {
    f"global_rank={rank}": nanoray.NodeConfig(
        cpus=1.0,
        gpus=1.0,
        rpc=True,
        host=config.host,
        port=NANORAY_BASE_PORT + rank,
    )
    for rank in range(global_world_size)
}
session = nanoray.init(nodes, default_node_id="global_rank=0")

# Create placement groups for worker co-location
pg = nanoray.create_placement_group(
    bundles=[Bundle(cpus=1.0, gpus=1.0) for _ in range(global_world_size)],
    strategy=PlacementStrategy.SPREAD,  # Spread across nodes/GPUs
)

# Spawn remote workers
worker_ref = SFTWorker.options(
    placement_group=pg, 
    bundle_index=rank
).remote(config, rank=rank)

# Execute remote methods
results = nanoray.get(worker_group.step(batch))
```

Sources: [nanorlhf/nanoverl/trainer/sft_trainer.py:67-108](), [nanorlhf/nanoverl/trainer/rl_trainer.py:74-123]()

### nanotron Integration

Workers initialize 3D-parallelized models via `nanotron`:

```python
# Within SFTWorker or ActorCriticRefWorker
model = AutoModelForCausalLM.from_pretrained(config.model_name)

# Apply 3D parallelism wrappers
model = TensorParallel(model, tensor_parallel_size=config.tensor_parallel_size)
model = PipelineParallel(model, pipeline_parallel_size=config.pipeline_parallel_size)
model = DataParallel(model, data_parallel_size=config.data_parallel_size, zero_stage=config.zero_stage)

# Save parallelized checkpoints
save_parallelized(model, optimizer, path, global_rank)

# Merge checkpoints after training
merge_model(input_dir, output_dir)  # Combines shards into single checkpoint
```

This enables training models that don't fit on a single GPU by distributing computation and memory across multiple devices.

Sources: [nanorlhf/nanoverl/trainer/sft_trainer.py:29-33](), [nanorlhf/nanoverl/trainer/rl_trainer.py:32-38]()

### nanovllm Integration

During RL training, `RolloutWorker` uses `nanovllm` for efficient rollout generation:

```python
# RolloutWorker initializes LLMEngine
self.llm_engine = LLMEngine(
    model_path=config.model_path,
    tensor_parallel_size=config.tensor_parallel_size,
    data_parallel_size=config.data_parallel_size,
    max_model_len=config.max_model_len,
    block_size=config.block_size,
)

# Generate responses using continuous batching and paged attention
responses = self.llm_engine.generate(
    prompts=prompts,
    max_tokens=config.max_tokens,
    temperature=config.temperature,
)
```

This integration provides high-throughput generation via paged KV cache management, continuous batching, and tensor parallelism.

Sources: [nanorlhf/nanoverl/trainer/rl_trainer.py:194-217]()

### kernels Integration

Both training and inference use optimized Triton kernels:

- **Flash Attention**: Used in both training (forward/backward) and inference (prefill)
- **Paged Attention**: Used in rollout generation for efficient KV cache management
- **KV Cache Operations**: Store/load operations for paged attention

These kernels are integrated transparently through `nanotron` (training) and `nanovllm` (inference).

Sources: [README.md:64-71]()

## Configuration System

`nanoverl` uses typed configuration classes loaded from YAML files:

```mermaid
graph TB
    YAML["YAML Config File<br/>train_sft.yaml<br/>train_rl.yaml"]
    
    YAML -->|"from_yaml()"| SFTConfig["SFTConfig<br/>- data: DataConfig<br/>- model: ModelConfig<br/>- training: TrainingConfig"]
    
    YAML -->|"from_yaml()"| RLConfig["RLConfig<br/>- data: DataConfig<br/>- actor: ModelConfig<br/>- critic: ModelConfig<br/>- reference: ModelConfig<br/>- rollout: RolloutConfig<br/>- training: RLTrainingConfig<br/>- reward: RewardConfig"]
    
    SFTConfig -->|"passed to"| SFTTrainer
    RLConfig -->|"passed to"| RLTrainer
    
    SFTTrainer -->|"distributed to"| SFTWorker["SFTWorker instances"]
    RLTrainer -->|"distributed to"| ACRWorker["ActorCriticRefWorker instances"]
    RLTrainer -->|"distributed to"| RolloutWorker["RolloutWorker instances"]
```

**Diagram: Configuration Flow**

Configuration objects are immutable dataclasses that encapsulate all hyperparameters for training, including:

| Config Section | Parameters | Purpose |
|----------------|------------|---------|
| `DataConfig` | `train_data`, `valid_data`, `train_batch_size`, `valid_batch_size`, `num_workers` | Dataset and DataLoader settings |
| `ModelConfig` | `model_name`, `tensor_parallel_size`, `pipeline_parallel_size`, `data_parallel_size`, `zero_stage` | Model and parallelism configuration |
| `TrainingConfig` | `total_epochs`, `learning_rate`, `weight_decay`, `save_freq`, `test_freq` | Training hyperparameters |
| `RolloutConfig` | `max_prompt_len`, `max_tokens`, `temperature`, `top_p` | Generation settings for RL |
| `RewardConfig` | Reward computation parameters | Math problem verification settings |

Sources: [nanorlhf/nanoverl/trainer/sft_trainer.py:23-24](), [nanorlhf/nanoverl/trainer/rl_trainer.py:26-27]()

## Training Workflow Comparison

| Aspect | SFT Training | RL Training |
|--------|--------------|-------------|
| **Objective** | Minimize cross-entropy loss on supervised data | Maximize expected reward via PPO |
| **Worker Types** | `SFTWorker` (1 model per worker) | `ActorCriticRefWorker` (3 models) + `RolloutWorker` (inference) |
| **Placement Groups** | 1 placement group (all SFT workers) | 2 placement groups (actor/critic separated from rollout) |
| **Data Flow** | Batch → Worker → Forward → Backward → Step | Batch → Rollout → Reward → Experience → PPO Step |
| **Parallelism** | 3D (TP, PP, DP) on training workers | 3D on actor/critic workers, TP+DP on rollout workers |
| **Synchronization** | Per-batch gradient sync via NCCL | Actor → Rollout sync before each generation |
| **Asynchronous** | No | Yes (async generation via `async_generate_next_batch()`) |
| **Validation** | Forward pass on validation set | Generate responses + compute rewards |

Sources: [nanorlhf/nanoverl/trainer/sft_trainer.py:128-174](), [nanorlhf/nanoverl/trainer/rl_trainer.py:219-286]()

## Reward Computation

The `RewardManager` computes rewards for RL training by verifying mathematical problem solutions:

```python
reward_manager = RewardManager(config)
reward_scores = reward_manager.compute_score(
    prompt_tokens_unpacked,    # List of prompt token lists
    response_tokens_unpacked,  # List of response token lists
)
# Returns: List[float] with scores (1.0 for correct, 0.0 for incorrect)
```

For math problems:
- Extracts the answer from model responses
- Compares against ground truth using symbolic math verification
- Returns binary rewards (1.0 for correct, 0.0 for incorrect)

This modular design allows easy replacement with other reward functions for different tasks.

Sources: [nanorlhf/nanoverl/trainer/rl_trainer.py:41-42](), [nanorlhf/nanoverl/trainer/rl_trainer.py:237-239]()

## Checkpointing and Model Merging

`nanoverl` handles both parallelized (training) and merged (inference/deployment) checkpoint formats:

```mermaid
graph LR
    Training["Training with<br/>3D Parallelism"]
    
    Training -->|"save_parallelized()"| Shards["Parallelized Checkpoints<br/>pytorch_model_tp0_pp0.bin<br/>pytorch_model_tp0_pp1.bin<br/>pytorch_model_tp1_pp0.bin<br/>pytorch_model_tp1_pp1.bin<br/>..."]
    
    Shards -->|"merge_model()<br/>scripts/merge_sft_model.sh<br/>scripts/merge_rl_model.sh"| Merged["Merged Checkpoint<br/>pytorch_model.bin<br/>config.json<br/>tokenizer files"]
    
    Merged -->|"Use for"| Inference["Inference<br/>Evaluation<br/>Deployment"]
```

**Diagram: Checkpoint Management**

The parallelized format stores each 3D parallelism shard separately, enabling efficient distributed training. The merged format combines shards into a single checkpoint compatible with standard Hugging Face inference.

Sources: [nanorlhf/nanoverl/trainer/sft_trainer.py:168-173](), [nanorlhf/nanoverl/trainer/rl_trainer.py:282-285](), [README.md:112-119](), [README.md:161-168]()

## Example Usage

### SFT Training

```bash
# 1. Prepare SFT dataset
bash ./scripts/prepare_sft_data.sh

# 2. Train with 3D parallelism
bash ./scripts/train_sft.sh

# 3. Merge parallelized checkpoints
bash ./scripts/merge_sft_model.sh 2000

# 4. Evaluate merged model
bash ./scripts/eval_sft_model.sh 2000
```

The SFT trainer loads configuration from `configs/train_sft.yaml`, spawns `SFTWorker` instances across GPUs via `nanoray`, and trains the model using standard supervised learning.

Sources: [README.md:92-135]()

### RL Training

```bash
# 1. Prepare RL dataset
bash ./scripts/prepare_rl_data.sh

# 2. Train with PPO (uses SFT checkpoint as initial policy)
bash ./scripts/train_rl.sh

# 3. Merge parallelized checkpoints
bash ./scripts/merge_rl_model.sh 150

# 4. Evaluate merged model
bash ./scripts/eval_rl_model.sh 150
```

The RL trainer loads configuration from `configs/train_rl.yaml`, spawns both `ActorCriticRefWorker` and `RolloutWorker` instances, and implements one-step off-policy asynchronous RL with PPO.

Sources: [README.md:137-189]()

## Summary

`nanoverl` serves as the integration and orchestration layer for nanoRLHF, coordinating:

- **Data loading** via `nanosets` for efficient zero-copy dataset access
- **Distributed execution** via `nanoray` for worker spawning and RPC coordination
- **Model parallelism** via `nanotron` for 3D-parallelized training
- **High-performance inference** via `nanovllm` for rollout generation in RL
- **Optimized kernels** transparently through `nanotron` and `nanovllm`

The framework provides clean abstractions (trainers, workers, worker groups) that separate concerns while enabling complex distributed training workflows. For implementation details of specific training phases, refer to the child pages: [SFT Training](#7.2), [RL Training with PPO](#7.3), and [RL Training Deep Dive](#7.4).

Sources: [README.md:81-88](), [nanorlhf/nanoverl/trainer/sft_trainer.py:1-181](), [nanorlhf/nanoverl/trainer/rl_trainer.py:1-293]()

---

# Page: Training Infrastructure and Workers

# Training Infrastructure and Workers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nanorlhf/nanoverl/trainer/rl_trainer.py](nanorlhf/nanoverl/trainer/rl_trainer.py)
- [nanorlhf/nanoverl/trainer/sft_trainer.py](nanorlhf/nanoverl/trainer/sft_trainer.py)

</details>



This page explains the foundational infrastructure used by both SFT and RL trainers in nanoverl. It covers the base trainer architecture, distributed runtime initialization via nanoray, placement group creation for resource allocation, worker spawning patterns, and data loading pipelines. For details on the SFT training implementation, see [Supervised Fine-Tuning (SFT)](#7.2). For RL-specific worker coordination and PPO training, see [Reinforcement Learning with PPO](#7.3).

## Overview of Trainer Architecture

Both `SFTTrainer` and `RLTrainer` share a common infrastructure pattern that orchestrates distributed training across multiple GPUs. The trainers are responsible for:

1. **Distributed runtime setup** - Initializing nanoray workers and RPC communication
2. **Resource allocation** - Creating placement groups for co-location or spreading workers
3. **Worker management** - Spawning remote actor instances via nanoray
4. **Data pipeline** - Loading training/validation data through PyTorch DataLoaders
5. **Training orchestration** - Coordinating the training loop across distributed workers

The following diagram shows the class hierarchy and key components:

```mermaid
graph TB
    BaseTrainer["BaseTrainer<br/>(base_trainer.py)"]
    SFTTrainer["SFTTrainer<br/>(sft_trainer.py)"]
    RLTrainer["RLTrainer<br/>(rl_trainer.py)"]
    
    BaseTrainer --> SFTTrainer
    BaseTrainer --> RLTrainer
    
    subgraph "SFT Components"
        SFTConfig["SFTConfig"]
        SFTDataset["SFTDataset"]
        SFTWorker["SFTWorker"]
        SFTWorkerGroup["SFTWorkerGroup"]
    end
    
    subgraph "RL Components"
        RLConfig["RLConfig"]
        RLDataset["RLDataset"]
        ActorCriticRefWorker["ActorCriticRefWorker"]
        RolloutWorker["RolloutWorker"]
        ActorCriticRefWorkerGroup["ActorCriticRefWorkerGroup"]
        RolloutWorkerGroup["RolloutWorkerGroup"]
        RewardManager["RewardManager"]
    end
    
    SFTTrainer --> SFTConfig
    SFTTrainer --> SFTDataset
    SFTTrainer --> SFTWorkerGroup
    SFTWorkerGroup --> SFTWorker
    
    RLTrainer --> RLConfig
    RLTrainer --> RLDataset
    RLTrainer --> ActorCriticRefWorkerGroup
    RLTrainer --> RolloutWorkerGroup
    RLTrainer --> RewardManager
    ActorCriticRefWorkerGroup --> ActorCriticRefWorker
    RolloutWorkerGroup --> RolloutWorker
```

Sources: [nanorlhf/nanoverl/trainer/sft_trainer.py:16-180](), [nanorlhf/nanoverl/trainer/rl_trainer.py:19-292]()

## Distributed Runtime Initialization

Both trainers initialize the nanoray distributed framework to enable multi-GPU training. The initialization process creates a `Session` with one `NodeConfig` per GPU, establishing RPC communication between nodes.

### SFT Runtime Initialization

The SFT trainer computes `global_world_size` as the product of all parallelism dimensions:

```
global_world_size = data_parallel_size × tensor_parallel_size × pipeline_parallel_size
```

Each global rank gets its own `NodeConfig` with 1 CPU and 1 GPU allocation:

[nanorlhf/nanoverl/trainer/sft_trainer.py:67-99]()

```mermaid
graph LR
    subgraph "init_ray Flow"
        ComputeWorldSize["Compute global_world_size<br/>DP × TP × PP"]
        CreateNodes["Create NodeConfig dict<br/>nodes[f'global_rank={rank}']"]
        NanorayInit["nanoray.init(nodes)<br/>default_node_id='global_rank=0'"]
        ValidateNodes["Validate len(workers)<br/>>= global_world_size"]
        
        ComputeWorldSize --> CreateNodes
        CreateNodes --> NanorayInit
        NanorayInit --> ValidateNodes
    end
    
    subgraph "NodeConfig Structure"
        NodeConfig["nanoray.NodeConfig<br/>cpus=1.0<br/>gpus=1.0<br/>rpc=True<br/>host=config.model.host<br/>port=NANORAY_BASE_PORT+rank"]
    end
    
    CreateNodes --> NodeConfig
```

**Key implementation details:**
- For single-GPU training (`global_world_size == 1`), RPC is disabled (`rpc=False`)
- Port assignment follows the pattern: `NANORAY_BASE_PORT + rank`
- The driver process defaults to `global_rank=0` node

Sources: [nanorlhf/nanoverl/trainer/sft_trainer.py:67-99]()

### RL Runtime Initialization

The RL trainer is more complex because it manages two separate worker groups: actor-critic workers and rollout workers.

[nanorlhf/nanoverl/trainer/rl_trainer.py:74-106]()

The `global_world_size` accounts for both groups:

```
actor_world_size = actor.DP × actor.TP × actor.PP
rollout_world_size = rollout.DP × rollout.TP
global_world_size = actor_world_size + rollout_world_size
```

Node IDs distinguish worker types:
- Actor nodes: `f"actor-global_rank={rank}"`
- Rollout nodes: `f"rollout-global_rank={rank}"`

```mermaid
graph TB
    subgraph "RL init_ray"
        ActorNodes["Actor NodeConfigs<br/>actor-global_rank=0...(actor_world_size-1)<br/>port=NANORAY_BASE_PORT+rank"]
        RolloutNodes["Rollout NodeConfigs<br/>rollout-global_rank=actor_world_size...total<br/>port=NANORAY_BASE_PORT+rank"]
        InitSession["nanoray.init(nodes)<br/>default_node_id='actor-global_rank=0'"]
        
        ActorNodes --> InitSession
        RolloutNodes --> InitSession
    end
```

Sources: [nanorlhf/nanoverl/trainer/rl_trainer.py:74-106]()

## Placement Group Creation

Placement groups control how workers are distributed across the available nodes. Both trainers use `PlacementStrategy.SPREAD` to maximize GPU utilization.

### SFT Placement Groups

The SFT trainer creates a single placement group with one bundle per global rank:

[nanorlhf/nanoverl/trainer/sft_trainer.py:101-108]()

```python
nanoray.create_placement_group(
    bundles=[Bundle(cpus=1.0, gpus=1.0) for _ in range(global_world_size)],
    strategy=PlacementStrategy.SPREAD
)
```

The `SPREAD` strategy ensures workers are distributed across physical nodes when possible, maximizing bandwidth and reducing contention.

### RL Placement Groups

The RL trainer creates **two separate placement groups** to isolate actor-critic training from rollout generation:

[nanorlhf/nanoverl/trainer/rl_trainer.py:108-123]()

| Placement Group | Size | Purpose |
|----------------|------|---------|
| `actor_pg` | `actor_world_size` | Hosts ActorCriticRefWorker instances for PPO training |
| `rollout_pg` | `rollout_world_size` | Hosts RolloutWorker instances for fast inference |

```mermaid
graph LR
    subgraph "Actor Placement Group"
        ActorPG["actor_pg<br/>Bundle(cpus=1.0, gpus=1.0)<br/>× actor_world_size<br/>SPREAD strategy"]
        ACRW0["ActorCriticRefWorker<br/>bundle_index=0"]
        ACRW1["ActorCriticRefWorker<br/>bundle_index=1"]
        ACRWn["ActorCriticRefWorker<br/>bundle_index=n"]
        
        ActorPG --> ACRW0
        ActorPG --> ACRW1
        ActorPG --> ACRWn
    end
    
    subgraph "Rollout Placement Group"
        RolloutPG["rollout_pg<br/>Bundle(cpus=1.0, gpus=1.0)<br/>× rollout_world_size<br/>SPREAD strategy"]
        RW0["RolloutWorker<br/>bundle_index=0"]
        RW1["RolloutWorker<br/>bundle_index=1"]
        RWn["RolloutWorker<br/>bundle_index=n"]
        
        RolloutPG --> RW0
        RolloutPG --> RW1
        RolloutPG --> RWn
    end
```

This separation is critical because:
- **Actor-critic workers** perform backward passes and optimizer updates (compute-intensive)
- **Rollout workers** perform inference with paged KV cache (memory-intensive)

Isolating these workloads prevents resource contention and enables pipeline parallelism.

Sources: [nanorlhf/nanoverl/trainer/rl_trainer.py:108-123]()

## Worker Spawning Patterns

Workers are spawned as remote actors using nanoray's `@remote` decorator pattern. The trainers use the `.options()` API to specify placement group assignments.

### SFT Worker Spawning

[nanorlhf/nanoverl/trainer/sft_trainer.py:110-126]()

The spawning process:

1. Create remote object references for each worker
2. Use `.options(placement_group=pg, bundle_index=rank)` to assign workers to placement group bundles
3. Pass configuration and rank information via `.remote()` call
4. Block until all workers are initialized via `nanoray.get(object_refs)`

```python
object_refs = []
for global_rank in range(global_world_size):
    object_ref = SFTWorker.options(
        placement_group=self.pg, 
        bundle_index=global_rank
    ).remote(
        config, 
        rank=global_rank, 
        total_steps=self.total_steps, 
        blocking=False
    )
    object_refs.append(object_ref)
return nanoray.get(object_refs)
```

The `blocking=False` parameter allows workers to initialize asynchronously, while the final `nanoray.get()` call blocks until all are ready.

Sources: [nanorlhf/nanoverl/trainer/sft_trainer.py:110-126]()

### RL Worker Spawning

The RL trainer spawns two types of workers with different parallelism configurations:

[nanorlhf/nanoverl/trainer/rl_trainer.py:125-165]()

**Actor-Critic Worker Spawning:**

```python
for actor_local_rank in range(actor_world_size):
    actor_ref = ActorCriticRefWorker.options(
        placement_group=self.actor_pg, 
        bundle_index=actor_local_rank
    ).remote(
        config=config, 
        rank=actor_local_rank, 
        total_steps=total_steps, 
        blocking=False
    )
    actor_refs.append(actor_ref)
```

**Rollout Worker Spawning:**

```python
for rollout_dp_rank in range(config.rollout.data_parallel_size):
    for rollout_tp_rank in range(config.rollout.tensor_parallel_size):
        rollout_local_rank = rollout_dp_rank * config.rollout.tensor_parallel_size + rollout_tp_rank
        global_rank = self.actor_world_size + rollout_local_rank
        rollout_ref = RolloutWorker.options(
            placement_group=self.rollout_pg, 
            bundle_index=rollout_local_rank
        ).remote(
            config=config, 
            rank=global_rank, 
            blocking=False
        )
        rollout_refs.append(rollout_ref)
```

The rollout workers are then grouped by data parallelism rank for tensor parallel execution:

```python
rollouts = []
for rollout_dp_rank in range(config.rollout.data_parallel_size):
    tensor_parallel_workers = []
    for rollout_tp_rank in range(config.rollout.tensor_parallel_size):
        rollout_local_rank = rollout_dp_rank * config.rollout.tensor_parallel_size + rollout_tp_rank
        global_rank = self.actor_world_size + rollout_local_rank
        tensor_parallel_workers.append(models[global_rank])
    rollouts.append(tensor_parallel_workers)
```

This grouping structure enables efficient tensor parallel inference within each data parallel replica.

```mermaid
graph TB
    subgraph "spawn_workers Flow"
        SpawnActors["Spawn actor_world_size<br/>ActorCriticRefWorker instances<br/>placement_group=actor_pg"]
        SpawnRollouts["Spawn rollout_world_size<br/>RolloutWorker instances<br/>placement_group=rollout_pg"]
        WaitInit["nanoray.get(actor_refs + rollout_refs)<br/>Wait for initialization"]
        GroupRollouts["Group rollout workers<br/>by TP and DP ranks<br/>rollouts[dp_rank][tp_rank]"]
        
        SpawnActors --> WaitInit
        SpawnRollouts --> WaitInit
        WaitInit --> GroupRollouts
    end
    
    subgraph "Worker Indexing"
        ActorIndices["Actor Workers:<br/>models[0:actor_world_size]"]
        RolloutIndices["Rollout Workers:<br/>models[actor_world_size:total]"]
    end
    
    WaitInit --> ActorIndices
    WaitInit --> RolloutIndices
```

Sources: [nanorlhf/nanoverl/trainer/rl_trainer.py:125-165]()

## Data Loading Pipelines

Both trainers use PyTorch's `DataLoader` to load tokenized data from `.nano` format files. The data loading follows a consistent pattern across SFT and RL training.

### SFT Data Loading

[nanorlhf/nanoverl/trainer/sft_trainer.py:40-65]()

```python
def load_dataloader(self, config, split: str):
    assert split in ["train", "valid"]
    file_path = config.data.train_data if split == "train" else config.data.valid_data
    dataset = SFTDataset(file_path)
    
    batch_size = config.data.train_batch_size if split == "train" else config.data.valid_batch_size
    
    return DataLoader(
        dataset,
        batch_size=batch_size,
        shuffle=True,
        pin_memory=True,
        drop_last=True,
        num_workers=config.data.num_workers,
        collate_fn=packed_collate_fn_for_sft
    )
```

**Key parameters:**
- `shuffle=True` - Randomizes batch order each epoch
- `pin_memory=True` - Enables faster GPU transfer via pinned memory
- `drop_last=True` - Ensures all batches have consistent size
- `collate_fn=packed_collate_fn_for_sft` - Packs sequences efficiently for 3D parallelism

### RL Data Loading

[nanorlhf/nanoverl/trainer/rl_trainer.py:47-72]()

The RL data loader is similar but uses `RLDataset` and a different collate function:

```python
def load_dataloader(self, config, split: str):
    assert split in ["train", "valid"]
    file_path = config.data.train_data if split == "train" else config.data.valid_data
    dataset = RLDataset(file_path, max_prompt_length=config.rollout.max_prompt_len)
    
    batch_size = config.data.train_batch_size if split == "train" else config.data.valid_batch_size
    
    return DataLoader(
        dataset,
        batch_size=batch_size,
        shuffle=True,
        pin_memory=True,
        drop_last=True,
        num_workers=config.data.num_workers,
        collate_fn=packed_collate_fn_for_rl
    )
```

The key difference is `max_prompt_length` which truncates prompts for rollout generation.

### Data Flow Diagram

```mermaid
graph LR
    subgraph "Data Loading Pipeline"
        NanoFile[".nano file<br/>(nanosets format)"]
        Dataset["SFTDataset / RLDataset<br/>load_dataset()"]
        DataLoader["PyTorch DataLoader<br/>batch_size, shuffle<br/>pin_memory"]
        CollateFn["collate_fn<br/>packed_collate_fn_for_sft<br/>packed_collate_fn_for_rl"]
        Batch["Packed Batch<br/>input_ids<br/>loss_mask<br/>position_ids"]
        
        NanoFile --> Dataset
        Dataset --> DataLoader
        DataLoader --> CollateFn
        CollateFn --> Batch
    end
    
    subgraph "Worker Distribution"
        Batch --> WorkerGroup["SFTWorkerGroup<br/>ActorCriticRefWorkerGroup"]
        WorkerGroup --> DistBatch["Distributed to workers<br/>via worker_group.step(batch)"]
    end
```

Sources: [nanorlhf/nanoverl/trainer/sft_trainer.py:40-65](), [nanorlhf/nanoverl/trainer/rl_trainer.py:47-72]()

## Common Infrastructure Patterns

### Total Steps Calculation

Both trainers compute `total_steps` for learning rate scheduling:

```python
total_steps = config.training.total_epochs * len(train_dataloader)
```

This value is passed to workers for scheduler initialization (e.g., cosine annealing LR schedule).

Sources: [nanorlhf/nanoverl/trainer/sft_trainer.py:27](), [nanorlhf/nanoverl/trainer/rl_trainer.py:30]()

### Global Step Tracking

The `global_step` counter (inherited from `BaseTrainer`) tracks progress across all epochs:

```python
self.global_step += 1
```

This counter is used for:
- Logging metrics
- Periodic validation (`global_step % test_freq == 0`)
- Periodic checkpointing (`global_step % save_freq == 0`)

### Worker Group Abstraction

Both trainers wrap worker lists in a `WorkerGroup` class:

| Trainer | Worker Group Class | Purpose |
|---------|-------------------|---------|
| SFT | `SFTWorkerGroup` | Manages SFT workers, provides `step()` and `save_parallelized()` |
| RL | `ActorCriticRefWorkerGroup` | Manages actor-critic workers, provides PPO training methods |
| RL | `RolloutWorkerGroup` | Manages rollout workers, provides `generate()` and `async_generate()` |

The worker groups abstract the details of distributed execution and provide high-level APIs for the trainer.

```mermaid
graph TB
    subgraph "Trainer Orchestration"
        Trainer["SFTTrainer / RLTrainer"]
        LoadData["Load batch from DataLoader"]
        Step["worker_group.step(batch)"]
        Validate["Periodic validation"]
        Save["Periodic save_parallelized()"]
        
        Trainer --> LoadData
        LoadData --> Step
        Step --> Validate
        Validate --> Save
        Save --> LoadData
    end
    
    subgraph "Worker Group Abstraction"
        WorkerGroup["SFTWorkerGroup<br/>ActorCriticRefWorkerGroup<br/>RolloutWorkerGroup"]
        RPC["RPC calls to remote workers"]
        Aggregate["Aggregate results via nanoray.get()"]
        
        WorkerGroup --> RPC
        RPC --> Aggregate
    end
    
    Step --> WorkerGroup
```

Sources: [nanorlhf/nanoverl/trainer/sft_trainer.py:38](), [nanorlhf/nanoverl/trainer/rl_trainer.py:44-45]()

### Configuration Summary Table

| Configuration Aspect | SFT | RL |
|---------------------|-----|-----|
| World size calculation | `DP × TP × PP` | Actor: `DP × TP × PP`<br/>Rollout: `DP × TP`<br/>Total: sum of both |
| Node naming | `global_rank={rank}` | `actor-global_rank={rank}`<br/>`rollout-global_rank={rank}` |
| Placement groups | Single group | Two groups (actor, rollout) |
| Worker types | `SFTWorker` | `ActorCriticRefWorker`<br/>`RolloutWorker` |
| Dataset class | `SFTDataset` | `RLDataset` |
| Collate function | `packed_collate_fn_for_sft` | `packed_collate_fn_for_rl` |

Sources: [nanorlhf/nanoverl/trainer/sft_trainer.py:1-181](), [nanorlhf/nanoverl/trainer/rl_trainer.py:1-293]()

---

# Page: Supervised Fine-Tuning (SFT)

# Supervised Fine-Tuning (SFT)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/train_sft.yaml](configs/train_sft.yaml)
- [data/NuminaMath-CoT-Small-Hard-200k/preprocessed/valid.nano](data/NuminaMath-CoT-Small-Hard-200k/preprocessed/valid.nano)
- [nanorlhf/nanoverl/dataset/sft_dataset.py](nanorlhf/nanoverl/dataset/sft_dataset.py)
- [nanorlhf/nanoverl/trainer/rl_trainer.py](nanorlhf/nanoverl/trainer/rl_trainer.py)
- [nanorlhf/nanoverl/trainer/sft_trainer.py](nanorlhf/nanoverl/trainer/sft_trainer.py)
- [scripts/prepare_sft_dataset.sh](scripts/prepare_sft_dataset.sh)

</details>



The Supervised Fine-Tuning (SFT) phase trains a base language model on instruction-response pairs to learn task-specific behavior. This module implements distributed SFT training with 3D parallelism (tensor, pipeline, data), coordinated via nanoray and nanotron. For reinforcement learning training that follows SFT, see [Reinforcement Learning with PPO](#7.3).

## Configuration and Setup

SFT training is configured via `SFTConfig`, which defines data paths, model parallelism settings, optimizer parameters, and training hyperparameters. The configuration is loaded from a YAML file.

### SFTConfig Structure

| Configuration Section | Key Parameters | Purpose |
|----------------------|----------------|---------|
| `data` | `train_data`, `valid_data`, `train_batch_size`, `train_micro_batch_size_per_gpu` | Dataset paths and batch sizes |
| `model` | `tensor_parallel_size`, `pipeline_parallel_size`, `data_parallel_size`, `zero_stage` | 3D parallelism configuration |
| `optim` | `lr`, `lr_scheduler`, `clip_grad`, `weight_decay` | Optimizer and learning rate settings |
| `training` | `total_epochs`, `save_freq`, `test_freq` | Training duration and checkpointing |

**Example Configuration:**

[configs/train_sft.yaml:1-41]() demonstrates a typical setup:
- Batch size: 256 (global), 32 (micro per GPU)
- 3D parallelism: TP=2, PP=2, DP=2 (8 GPUs total)
- Learning rate: 1e-5 with cosine decay
- Training: 3 epochs with validation every 500 steps

**Sources:** [configs/train_sft.yaml:1-41]()

## SFT Training Architecture

```mermaid
graph TB
    subgraph "Driver Process"
        SFTTrainer["SFTTrainer<br/>(nanorlhf/nanoverl/trainer/sft_trainer.py)"]
        Config["SFTConfig<br/>from_yaml()"]
        TrainLoader["train_dataloader<br/>DataLoader"]
        ValidLoader["valid_dataloader<br/>DataLoader"]
        
        Config --> SFTTrainer
        TrainLoader --> SFTTrainer
        ValidLoader --> SFTTrainer
    end
    
    subgraph "nanoray Distributed Layer"
        Session["nanoray.Session<br/>init()"]
        PG["PlacementGroup<br/>SPREAD strategy<br/>8 bundles"]
        
        SFTTrainer --> Session
        Session --> PG
    end
    
    subgraph "Worker Processes (8 GPUs)"
        SFTWorkerGroup["SFTWorkerGroup<br/>(worker_group/sft_worker_group.py)"]
        
        subgraph "MPU: 3D Parallelism"
            W0["SFTWorker<br/>rank=0"]
            W1["SFTWorker<br/>rank=1"]
            W2["SFTWorker<br/>rank=2"]
            W7["SFTWorker<br/>rank=7"]
            
            Model["Qwen3-0.6B<br/>TensorParallel<br/>PipelineParallel<br/>DataParallel"]
            
            W0 --> Model
            W1 --> Model
            W2 --> Model
            W7 --> Model
        end
        
        PG --> SFTWorkerGroup
        SFTWorkerGroup --> W0
        SFTWorkerGroup --> W1
        SFTWorkerGroup --> W2
        SFTWorkerGroup --> W7
    end
    
    subgraph "Data Layer"
        NanoFile[".nano files<br/>train.nano<br/>valid.nano"]
        SFTDataset["SFTDataset<br/>(dataset/sft_dataset.py)"]
        
        NanoFile --> SFTDataset
        SFTDataset --> TrainLoader
        SFTDataset --> ValidLoader
    end
    
    SFTTrainer -->|"step(batch, train=True)"| SFTWorkerGroup
    SFTWorkerGroup -->|"loss, lr"| SFTTrainer
    SFTTrainer -->|"save_parallelized(step)"| SFTWorkerGroup
```

**Key Components:**

1. **SFTTrainer**: Orchestrates training from the driver process, manages data loading, coordinates workers, and handles logging
2. **SFTWorkerGroup**: Wrapper around multiple `SFTWorker` instances, distributes batches and aggregates results
3. **SFTWorker**: Individual worker process running on each GPU, executes forward/backward passes with 3D parallelism
4. **nanoray Session**: Manages distributed execution and RPC communication between driver and workers
5. **PlacementGroup**: Allocates GPU resources with SPREAD strategy to distribute workers across devices

**Sources:** [nanorlhf/nanoverl/trainer/sft_trainer.py:16-174]()

## SFT Dataset and Data Loading

### Dataset Structure

The `SFTDataset` class loads preprocessed `.nano` files containing tokenized instruction-response pairs.

```mermaid
graph LR
    subgraph "Raw Data"
        JSONL["JSONL files<br/>messages format"]
    end
    
    subgraph "Preprocessing"
        PrepScript["prepare_dataset.py<br/>--training_type=sft"]
        Tokenizer["Qwen3-0.6B tokenizer"]
        
        JSONL --> PrepScript
        PrepScript --> Tokenizer
    end
    
    subgraph "Processed Format"
        NanoFile[".nano file<br/>columnar storage"]
        
        Tokenizer --> NanoFile
    end
    
    subgraph "Training Pipeline"
        SFTDataset["SFTDataset.__getitem__()"]
        Collate["packed_collate_fn_for_sft"]
        DataLoader["torch.utils.data.DataLoader"]
        
        NanoFile --> SFTDataset
        SFTDataset --> Collate
        Collate --> DataLoader
    end
    
    subgraph "Batch Format"
        Batch["input_ids: List[int]<br/>loss_mask: List[int]<br/>position_ids: List[int]<br/>cu_seq_lens_q/k: List[int]"]
        
        DataLoader --> Batch
    end
```

### Data Fields

[nanorlhf/nanoverl/dataset/sft_dataset.py:13-37]() returns batches with:

| Field | Type | Description |
|-------|------|-------------|
| `input_ids` | `List[int]` | Tokenized input sequences (packed) |
| `loss_mask` | `List[int]` | Binary mask (1 for tokens to compute loss on, 0 otherwise) |
| `position_ids` | `List[int]` | Position indices for each token |
| `cu_seq_lens_q` | `List[int]` | Cumulative sequence lengths for queries (flash attention) |
| `cu_seq_lens_k` | `List[int]` | Cumulative sequence lengths for keys (flash attention) |

The `loss_mask` ensures that loss is only computed on the assistant's response tokens, not on the instruction/prompt tokens.

### Data Preparation

[scripts/prepare_sft_dataset.sh:1-63]() demonstrates the preprocessing workflow:
- Reads raw JSONL files with chat message format
- Applies formatting prompt template
- Tokenizes with `max_length=8192`
- Creates `loss_mask` to mask instruction tokens
- Writes to `.nano` format for zero-copy loading

**Sources:** [nanorlhf/nanoverl/dataset/sft_dataset.py:1-38](), [scripts/prepare_sft_dataset.sh:1-63]()

## SFTTrainer Initialization and Worker Spawning

The `SFTTrainer` class initializes the distributed training infrastructure in several stages:

```mermaid
sequenceDiagram
    participant Main as __main__
    participant Trainer as SFTTrainer.__init__()
    participant Ray as nanoray
    participant Workers as SFTWorker instances
    
    Main->>Trainer: config_path
    Trainer->>Trainer: load_dataloader("train")
    Trainer->>Trainer: load_dataloader("valid")
    Trainer->>Trainer: compute total_steps
    Trainer->>Trainer: compute global_world_size<br/>(TP × PP × DP)
    
    Trainer->>Ray: init_ray(config)
    
    loop For each rank
        Ray->>Ray: create NodeConfig<br/>(cpus=1.0, gpus=1.0)
    end
    
    Ray->>Ray: nanoray.init(nodes)
    Ray-->>Trainer: Session
    
    Trainer->>Ray: create_placement_group()
    Ray->>Ray: PlacementGroup<br/>(bundles × world_size)<br/>strategy=SPREAD
    Ray-->>Trainer: PlacementGroup
    
    Trainer->>Ray: spawn_workers(config)
    
    loop For each global_rank
        Ray->>Workers: SFTWorker.options(<br/>placement_group=pg,<br/>bundle_index=rank<br/>).remote()
        Workers->>Workers: initialize model<br/>with 3D parallelism
        Workers->>Workers: initialize optimizer
        Workers->>Workers: initialize lr_scheduler
    end
    
    Ray->>Ray: nanoray.get(object_refs)
    Ray-->>Trainer: List[SFTWorker]
    
    Trainer->>Trainer: create SFTWorkerGroup
```

### Initialization Steps

[nanorlhf/nanoverl/trainer/sft_trainer.py:23-38]() performs the following:

1. **Load Configuration**: Parse YAML config into `SFTConfig` object
2. **Create DataLoaders**: Initialize train and validation `DataLoader` instances with `packed_collate_fn_for_sft`
3. **Compute World Size**: Calculate `global_world_size = TP × PP × DP` (e.g., 2×2×2 = 8)
4. **Initialize nanoray**: [nanorlhf/nanoverl/trainer/sft_trainer.py:67-99]() creates `NodeConfig` for each GPU with RPC enabled
5. **Create Placement Group**: [nanorlhf/nanoverl/trainer/sft_trainer.py:101-108]() allocates resources with `SPREAD` strategy
6. **Spawn Workers**: [nanorlhf/nanoverl/trainer/sft_trainer.py:110-126]() creates remote `SFTWorker` instances on each GPU

### Worker Placement

The `SPREAD` strategy ensures workers are distributed across physical GPUs. For 8 GPUs with TP=2, PP=2, DP=2:

| Global Rank | TP Rank | PP Rank | DP Rank | Physical GPU |
|-------------|---------|---------|---------|--------------|
| 0 | 0 | 0 | 0 | GPU 0 |
| 1 | 1 | 0 | 0 | GPU 1 |
| 2 | 0 | 1 | 0 | GPU 2 |
| 3 | 1 | 1 | 0 | GPU 3 |
| 4 | 0 | 0 | 1 | GPU 4 |
| 5 | 1 | 0 | 1 | GPU 5 |
| 6 | 0 | 1 | 1 | GPU 6 |
| 7 | 1 | 1 | 1 | GPU 7 |

**Sources:** [nanorlhf/nanoverl/trainer/sft_trainer.py:23-126]()

## Training Loop Execution

The `SFTTrainer.fit()` method implements the main training loop:

```mermaid
graph TB
    Start["fit() entry"]
    
    Start --> EpochLoop["for epoch in range(total_epochs)"]
    EpochLoop --> CreatePBar["create tqdm progress bar"]
    CreatePBar --> BatchLoop["for batch in train_dataloader"]
    
    BatchLoop --> IncrStep["global_step += 1"]
    IncrStep --> Forward["sft_worker_group.step(<br/>batch, train=True)"]
    
    Forward --> GetLoss["extract loss, lr"]
    GetLoss --> UpdatePBar["update progress bar"]
    UpdatePBar --> LogMetrics["log train metrics:<br/>loss, epoch, lr, global_step"]
    
    LogMetrics --> CheckTest{global_step %<br/>test_freq == 0?}
    
    CheckTest -->|Yes| ValidLoop["for valid_batch in valid_dataloader"]
    ValidLoop --> ValidForward["sft_worker_group.step(<br/>valid_batch, train=False)"]
    ValidForward --> AccumValid["accumulate valid_losses"]
    AccumValid --> ValidLoop
    ValidLoop --> ComputeMean["mean_valid_loss"]
    ComputeMean --> LogValid["log valid metrics"]
    LogValid --> CheckSave
    
    CheckTest -->|No| CheckSave{global_step %<br/>save_freq == 0?}
    
    CheckSave -->|Yes| SaveCheckpoint["sft_worker_group.<br/>save_parallelized(global_step)"]
    SaveCheckpoint --> NextBatch
    
    CheckSave -->|No| NextBatch["next batch"]
    NextBatch --> BatchLoop
    
    BatchLoop --> EpochDone{epoch done?}
    EpochDone -->|No| BatchLoop
    EpochDone -->|Yes| EpochLoop
    
    EpochLoop --> AllDone{all epochs done?}
    AllDone -->|No| EpochLoop
    AllDone -->|Yes| FinalSave["sft_worker_group.<br/>save_parallelized(global_step)"]
    FinalSave --> End["return"]
```

### Training Loop Details

[nanorlhf/nanoverl/trainer/sft_trainer.py:128-174]() implements:

1. **Epoch Iteration**: Loop over `total_epochs` (default: 3)
2. **Batch Processing**: 
   - Increment `global_step`
   - Call `sft_worker_group.step(batch, train=True)` to execute forward/backward pass
   - Extract `loss` and `lr` from returned dictionary
3. **Progress Tracking**: Update `tqdm` progress bar with loss and learning rate
4. **Logging**: Log training metrics (loss, epoch, lr, global_step) to wandb or local file
5. **Validation**: 
   - Every `test_freq` steps (default: 500), run validation loop
   - Compute mean validation loss across all validation batches
   - Log validation metrics
6. **Checkpointing**:
   - Every `save_freq` steps (default: 500), save parallelized checkpoint
   - Final save at end of training

### Loss Computation

The loss is computed within `SFTWorker` (not shown in provided files, but referenced by the worker group). The loss function:
- Uses cross-entropy loss on next-token prediction
- Applies `loss_mask` to only compute loss on response tokens (not instruction tokens)
- Averages loss across all valid (non-masked) tokens

**Sources:** [nanorlhf/nanoverl/trainer/sft_trainer.py:128-174]()

## SFTWorkerGroup Coordination

The `SFTWorkerGroup` class wraps multiple `SFTWorker` instances and provides a unified interface for distributed operations:

```mermaid
graph TB
    subgraph "SFTTrainer (Driver)"
        Trainer["SFTTrainer.fit()"]
    end
    
    subgraph "SFTWorkerGroup"
        WG["SFTWorkerGroup"]
        
        WG --> Step["step(batch, train)"]
        WG --> Save["save_parallelized(step)"]
    end
    
    subgraph "SFTWorker Instances"
        W0["SFTWorker rank=0<br/>(TP=0, PP=0, DP=0)"]
        W1["SFTWorker rank=1<br/>(TP=1, PP=0, DP=0)"]
        W2["SFTWorker rank=2<br/>(TP=0, PP=1, DP=0)"]
        W7["SFTWorker rank=7<br/>(TP=1, PP=1, DP=1)"]
        
        Step -->|RPC call| W0
        Step -->|RPC call| W1
        Step -->|RPC call| W2
        Step -->|RPC call| W7
        
        Save -->|RPC call| W0
        Save -->|RPC call| W1
        Save -->|RPC call| W2
        Save -->|RPC call| W7
    end
    
    subgraph "Worker Operations"
        Forward["forward(batch)"]
        Backward["backward(loss)"]
        OptimStep["optimizer.step()"]
        Checkpoint["save model shards"]
        
        W0 --> Forward
        W1 --> Forward
        W2 --> Forward
        W7 --> Forward
        
        Forward --> Backward
        Backward --> OptimStep
        
        W0 --> Checkpoint
        W1 --> Checkpoint
        W2 --> Checkpoint
        W7 --> Checkpoint
    end
    
    Trainer --> WG
    
    W0 -.->|return loss, lr| WG
    W1 -.->|return loss, lr| WG
    W2 -.->|return loss, lr| WG
    W7 -.->|return loss, lr| WG
    
    WG -.->|aggregated metrics| Trainer
```

### Key Methods

| Method | Parameters | Returns | Purpose |
|--------|-----------|---------|---------|
| `step(batch, train)` | `batch: Dict`, `train: bool` | `Dict[str, float]` | Execute forward/backward pass on all workers, return aggregated metrics |
| `save_parallelized(step)` | `step: int` | None | Save sharded model checkpoint across all workers |

The `step()` method:
1. Broadcasts batch to all workers via RPC
2. Each worker computes forward pass with 3D parallelism
3. Gradient synchronization occurs automatically via NCCL (for TP/PP) and ZeRO (for DP)
4. Workers return loss and learning rate
5. SFTWorkerGroup aggregates and returns metrics to driver

**Note**: The actual implementation of `SFTWorker` and `SFTWorkerGroup` are not included in the provided files, but their interfaces are clear from how `SFTTrainer` uses them.

**Sources:** [nanorlhf/nanoverl/trainer/sft_trainer.py:38-174]()

## Checkpoint Management

SFT training produces parallelized checkpoints that must be merged for deployment or RL training.

### Checkpoint Workflow

```mermaid
graph LR
    subgraph "Training"
        Worker0["SFTWorker rank=0"]
        Worker1["SFTWorker rank=1"]
        Worker7["SFTWorker rank=7"]
    end
    
    subgraph "Parallelized Checkpoints"
        Shard0["pytorch_model_tp0_pp0_dp0.bin"]
        Shard1["pytorch_model_tp1_pp0_dp0.bin"]
        Shard7["pytorch_model_tp1_pp1_dp1.bin"]
        
        Worker0 --> Shard0
        Worker1 --> Shard1
        Worker7 --> Shard7
    end
    
    subgraph "Merging"
        MergeScript["merge_sft_model.sh<br/>nanotron.from_parallelized()"]
        
        Shard0 --> MergeScript
        Shard1 --> MergeScript
        Shard7 --> MergeScript
    end
    
    subgraph "Merged Checkpoint"
        Final["pytorch_model.bin<br/>config.json<br/>tokenizer files"]
        
        MergeScript --> Final
    end
    
    subgraph "Downstream Use"
        RLTrain["RL Training<br/>(actor init)"]
        Eval["Evaluation<br/>(MATH-500)"]
        
        Final --> RLTrain
        Final --> Eval
    end
```

### Checkpoint Format

Parallelized checkpoints follow this directory structure:

```
checkpoints/math/sft/step_1500/
├── pytorch_model_tp0_pp0_dp0.bin   # TP rank 0, PP rank 0, DP rank 0
├── pytorch_model_tp1_pp0_dp0.bin   # TP rank 1, PP rank 0, DP rank 0
├── pytorch_model_tp0_pp1_dp0.bin   # TP rank 0, PP rank 1, DP rank 0
├── pytorch_model_tp1_pp1_dp0.bin   # TP rank 1, PP rank 1, DP rank 0
├── pytorch_model_tp0_pp0_dp1.bin   # TP rank 0, PP rank 0, DP rank 1
├── pytorch_model_tp1_pp0_dp1.bin   # TP rank 1, PP rank 0, DP rank 1
├── pytorch_model_tp0_pp1_dp1.bin   # TP rank 0, PP rank 1, DP rank 1
├── pytorch_model_tp1_pp1_dp1.bin   # TP rank 1, PP rank 1, DP rank 1
└── training_state.json             # Optimizer states, scheduler, global_step
```

Each shard contains the portion of model parameters corresponding to that worker's TP/PP/DP rank. The merging process:
1. Loads all shards
2. Reconstructs full tensors by concatenating TP shards
3. Combines PP pipeline stages
4. Averages DP replicas (should be identical)
5. Writes merged `pytorch_model.bin`

**Sources:** [nanorlhf/nanoverl/trainer/sft_trainer.py:168-173](), [configs/train_sft.yaml:34-36]()

## Configuration Parameters

### Data Configuration

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `train_data` | `str` | Required | Path to `.nano` training data file |
| `valid_data` | `str` | Required | Path to `.nano` validation data file |
| `train_batch_size` | `int` | 256 | Global training batch size |
| `valid_batch_size` | `int` | 256 | Global validation batch size |
| `train_micro_batch_size_per_gpu` | `int` | 32 | Micro-batch size per GPU (for gradient accumulation) |
| `valid_micro_batch_size_per_gpu` | `int` | 32 | Validation micro-batch size per GPU |
| `num_workers` | `int` | 8 | Number of DataLoader worker processes |

### Model Configuration

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model_name_or_path` | `str` | Required | HuggingFace model identifier or local path |
| `tokenizer_name_or_path` | `str` | Required | Tokenizer identifier or local path |
| `tensor_parallel_size` | `int` | 1 | Number of tensor parallel ranks |
| `pipeline_parallel_size` | `int` | 1 | Number of pipeline parallel ranks |
| `data_parallel_size` | `int` | 1 | Number of data parallel ranks |
| `zero_stage` | `int` | 1 | ZeRO optimizer stage (1, 2, or 3) |
| `gradient_checkpointing_enable` | `bool` | false | Enable activation checkpointing |
| `backend` | `str` | "nccl" | Communication backend (nccl or gloo) |
| `seed` | `int` | 42 | Random seed for reproducibility |

### Optimizer Configuration

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `lr` | `float` | 1e-5 | Initial learning rate |
| `min_lr` | `float` | 1e-6 | Minimum learning rate for scheduler |
| `lr_warmup_steps_ratio` | `float` | 0.1 | Ratio of total steps for warmup |
| `lr_scheduler` | `str` | "cosine" | Learning rate scheduler type |
| `beta1` | `float` | 0.9 | Adam beta1 parameter |
| `beta2` | `float` | 0.95 | Adam beta2 parameter |
| `clip_grad` | `float` | 1.0 | Gradient clipping threshold |
| `weight_decay` | `float` | 1e-3 | Weight decay coefficient |

### Training Configuration

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `total_epochs` | `int` | 3 | Total number of training epochs |
| `save_freq` | `int` | 500 | Save checkpoint every N steps |
| `test_freq` | `int` | 500 | Run validation every N steps |
| `default_local_dir` | `str` | "./checkpoints" | Base directory for checkpoints |
| `project_name` | `str` | Required | Project name for logging |
| `experiment_name` | `str` | Required | Experiment name for logging |
| `wandb` | `bool` | false | Enable Weights & Biases logging |
| `seed` | `int` | 42 | Random seed for data shuffling |

**Sources:** [configs/train_sft.yaml:1-41]()

## Execution Example

### Command-Line Usage

```bash
python3 -m nanorlhf.nanoverl.trainer.sft_trainer \
    --config configs/train_sft.yaml
```

[nanorlhf/nanoverl/trainer/sft_trainer.py:176-180]() provides the entry point. The trainer:
1. Parses config path from command line
2. Initializes `SFTTrainer` instance
3. Calls `fit()` to start training

### Expected Output

During training, the progress bar displays:
```
Epoch 1/3: 100%|████████| 704/704 [12:34<00:00, loss=2.345678, lr=9.5e-06, global_step=704]
[Validation] step 500, loss: 2.123456
```

Training logs include:
- `train/loss`: Cross-entropy loss on training batch
- `train/lr`: Current learning rate
- `train/epoch`: Current epoch number
- `train/global_step`: Global training step
- `valid/loss`: Mean validation loss
- `valid/epoch`, `valid/global_step`: Validation timing

### Performance Characteristics

With the default configuration (TP=2, PP=2, DP=2, batch_size=256):
- Training throughput: ~30-40 steps/minute (depends on hardware)
- Memory usage: ~15-20GB per GPU for Qwen3-0.6B
- Training time: ~3-4 hours for 3 epochs on 180k samples
- Validation time: ~30 seconds for 1k samples

**Sources:** [nanorlhf/nanoverl/trainer/sft_trainer.py:128-180](), [configs/train_sft.yaml:1-41]()

---

# Page: Reinforcement Learning with PPO

# Reinforcement Learning with PPO

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/train_rl.yaml](configs/train_rl.yaml)
- [nanorlhf/nanoverl/configs/rl_config.py](nanorlhf/nanoverl/configs/rl_config.py)
- [nanorlhf/nanoverl/reward/scorer/math_scorer.py](nanorlhf/nanoverl/reward/scorer/math_scorer.py)
- [nanorlhf/nanoverl/trainer/base_trainer.py](nanorlhf/nanoverl/trainer/base_trainer.py)
- [nanorlhf/nanoverl/trainer/rl_trainer.py](nanorlhf/nanoverl/trainer/rl_trainer.py)
- [nanorlhf/nanoverl/trainer/sft_trainer.py](nanorlhf/nanoverl/trainer/sft_trainer.py)
- [nanorlhf/nanoverl/trainer/worker/actor_critic_ref_worker.py](nanorlhf/nanoverl/trainer/worker/actor_critic_ref_worker.py)
- [nanorlhf/nanoverl/trainer/worker_group/actor_critic_ref_worker_group.py](nanorlhf/nanoverl/trainer/worker_group/actor_critic_ref_worker_group.py)
- [nanorlhf/nanoverl/trainer/worker_group/rollout_worker_group.py](nanorlhf/nanoverl/trainer/worker_group/rollout_worker_group.py)

</details>



## Purpose and Scope

This page details the reinforcement learning training infrastructure in nanoverl, focusing on the Proximal Policy Optimization (PPO) algorithm implementation. It covers the `RLConfig` configuration system, the `RLTrainer` orchestration class, the PPO training loop with asynchronous rollout generation, experience buffer management, and the one-step off-policy optimization strategy used in nanoRLHF.

For details on the actor-critic architecture, reference model, and rollout generation mechanics, see [RL Training Deep Dive: Actors, Critics, and Rollouts](#7.4). For the complete end-to-end workflow including data preparation and evaluation, see [RL Training Workflow](#8.2).

---

## Configuration Architecture

The RL training configuration is structured into eight nested dataclasses that define all aspects of the training process. The main configuration class is `RLConfig`, which composes all component configurations.

### RLConfig Structure

The configuration system uses dataclasses to provide type-safe, validated settings for all RL training components:

| Dataclass | Purpose | Key Parameters |
|-----------|---------|----------------|
| `DataConfig` | Batch sizes and data paths | `train_batch_size`, `ppo_mini_batch_size_per_gpu`, `ppo_micro_batch_size_per_gpu`, `ppo_epochs` |
| `ModelConfig` (actor) | Actor model parallelism | `tensor_parallel_size`, `pipeline_parallel_size`, `data_parallel_size`, `zero_stage` |
| `RolloutConfig` | Inference engine settings | `max_num_batched_tokens`, `max_prompt_len`, `max_response_len`, `temperature` |
| `RewardConfig` | Reward function specification | `path`, `name` |
| `AlgorithmConfig` | PPO hyperparameters | `gamma`, `lam`, `clip_ratio_high`, `clip_ratio_low`, `kl_loss_coef`, `vf_loss_coef` |
| `OptimConfig` | Optimizer settings | `lr`, `lr_scheduler`, `clip_grad`, `weight_decay` |
| `TrainingConfig` | Experiment metadata | `total_epochs`, `save_freq`, `test_freq`, `wandb` |

**Sources:** [nanorlhf/nanoverl/configs/rl_config.py:1-205](), [configs/train_rl.yaml:1-73]()

### Configuration Validation

`RLConfig.__post_init__` performs critical validation to ensure configuration consistency:

```python
# Key validations in RLConfig.__post_init__
1. Actor + rollout workers must fit on single node
2. actor.tensor_parallel_size == rollout.tensor_parallel_size (for efficient sync)
3. train_batch_size % ppo_micro_batch_size_per_gpu == 0
4. train_batch_size % rollout.data_parallel_size == 0
5. ppo_mini_batch_size_per_gpu % ppo_micro_batch_size_per_gpu == 0
6. max_prompt_len + max_response_len <= max_model_len
```

**Sources:** [nanorlhf/nanoverl/configs/rl_config.py:104-164]()

### Example Configuration

```yaml
# configs/train_rl.yaml
data:
  train_batch_size: 256
  ppo_mini_batch_size_per_gpu: 32
  ppo_micro_batch_size_per_gpu: 4
  ppo_epochs: 1

actor:
  tensor_parallel_size: 2
  pipeline_parallel_size: 2
  data_parallel_size: 1
  zero_stage: 0

rollout:
  tensor_parallel_size: 2
  data_parallel_size: 2
  max_prompt_len: 1024
  max_response_len: 3072
  temperature: 0.7

algorithm:
  gamma: 1.0
  lam: 1.0
  clip_ratio_high: 0.2
  clip_ratio_low: 0.2
  kl_loss_coef: 0.01
  vf_loss_coef: 0.1
```

**Sources:** [configs/train_rl.yaml:1-73]()

---

## RLTrainer Orchestration

The `RLTrainer` class orchestrates the entire RL training pipeline by coordinating distributed workers, data loading, and the training loop.

### RLTrainer Initialization Flow

```mermaid
graph TB
    Init["RLTrainer.__init__(config)"]
    LoadData["load_dataloader(train/valid)"]
    CalcWorld["Calculate world sizes:<br/>actor_world_size = dp*tp*pp<br/>rollout_world_size = dp*tp"]
    InitRay["init_ray()<br/>Create NodeConfigs<br/>nanoray.init()"]
    CreatePG["create_placement_groups()<br/>actor_pg, rollout_pg"]
    SpawnWorkers["spawn_workers()<br/>ActorCriticRefWorker<br/>RolloutWorker"]
    CreateGroups["Create WorkerGroups:<br/>ActorCriticRefWorkerGroup<br/>RolloutWorkerGroup"]
    RewardMgr["RewardManager(config)"]
    
    Init --> LoadData
    LoadData --> CalcWorld
    CalcWorld --> InitRay
    InitRay --> CreatePG
    CreatePG --> RewardMgr
    RewardMgr --> SpawnWorkers
    SpawnWorkers --> CreateGroups
```

**Sources:** [nanorlhf/nanoverl/trainer/rl_trainer.py:26-46]()

### Worker Spawning and Placement

The trainer spawns two types of workers with separate placement groups:

**Actor Workers:**
- Each worker hosts an `ActorCriticRefWorker` instance
- Total workers = `data_parallel_size * tensor_parallel_size * pipeline_parallel_size`
- Placed using `SPREAD` strategy across GPUs
- Node IDs: `actor-global_rank={0..N-1}`

**Rollout Workers:**
- Each worker hosts a `RolloutWorker` instance (part of nanovllm inference engine)
- Total workers = `data_parallel_size * tensor_parallel_size`
- Placed using `SPREAD` strategy across GPUs
- Node IDs: `rollout-global_rank={N..N+M-1}`

```python
# Worker spawning logic
for actor_local_rank in range(actor_world_size):
    actor_ref = ActorCriticRefWorker.options(
        placement_group=actor_pg, 
        bundle_index=actor_local_rank
    ).remote(config, rank=actor_local_rank, total_steps=total_steps)
    
for rollout_dp_rank in range(rollout.data_parallel_size):
    for rollout_tp_rank in range(rollout.tensor_parallel_size):
        rollout_ref = RolloutWorker.options(
            placement_group=rollout_pg,
            bundle_index=rollout_local_rank
        ).remote(config, rank=global_rank)
```

**Sources:** [nanorlhf/nanoverl/trainer/rl_trainer.py:125-165]()

---

## PPO Training Loop

The RL training loop implements an asynchronous pipeline that overlaps rollout generation with PPO updates to maximize GPU utilization.

### Asynchronous Training Pipeline

```mermaid
sequenceDiagram
    participant RLTrainer
    participant Iterator as "create_continuous_iterator()"
    participant ActorGroup as "ActorCriticRefWorkerGroup"
    participant RolloutGroup as "RolloutWorkerGroup"
    participant RewardMgr as "RewardManager"
    
    Note over RLTrainer: Initialize async pipeline
    RLTrainer->>Iterator: next batch (B1)
    RLTrainer->>ActorGroup: sync_actor_to_rollout()
    RLTrainer->>RolloutGroup: async_generate(B1)
    Note over RolloutGroup: Returns Future[rollout_B1]
    
    loop Training Loop
        Note over RLTrainer: Start processing B1
        RLTrainer->>Iterator: next batch (B2)
        RLTrainer->>ActorGroup: sync_actor_to_rollout()
        RLTrainer->>RolloutGroup: async_generate(B2)
        Note over RolloutGroup: Generating B2 in background
        
        RLTrainer->>RolloutGroup: rollout_future_B1.result()
        Note over RolloutGroup: Wait for B1 completion
        RLTrainer->>RewardMgr: compute_score(B1)
        RLTrainer->>ActorGroup: make_experience(B1)
        RLTrainer->>ActorGroup: step() [PPO update]
        
        Note over RLTrainer: B2 ready, process next
    end
```

**Sources:** [nanorlhf/nanoverl/trainer/rl_trainer.py:219-286]()

### Training Loop Implementation

The main training loop in `RLTrainer.fit()` implements the asynchronous pipeline:

```python
# Simplified training loop structure
def fit(self):
    continuous_iterator = self.create_continuous_iterator()
    batch_data_future = self.async_generate_next_batch(continuous_iterator)
    
    while batch_data_future is not None:
        self.global_step += 1
        rollout_future, batch, pbar, epoch = batch_data_future
        
        # Wait for rollout completion
        total_tokens_repacked, prompt_tokens, response_tokens = rollout_future.result()
        
        # Start generating next batch asynchronously (if not validation step)
        if self.global_step % self.config.training.test_freq != 0:
            batch_data_future = self.async_generate_next_batch(continuous_iterator)
        
        # Compute rewards
        reward_scores = self.reward_manager.compute_score(
            prompt_tokens, response_tokens
        )
        
        # Create experience and compute advantages
        experience_info = self.actor_critic_ref_worker_group.make_experience(
            total_tokens_repacked, reward_scores
        )
        
        # Perform PPO update
        train_step_output = self.actor_critic_ref_worker_group.step()
        
        # Log metrics
        self.log({...})
```

**Sources:** [nanorlhf/nanoverl/trainer/rl_trainer.py:219-286]()

### Parameter Synchronization

Before each rollout generation, actor model parameters must be synchronized to rollout workers:

```python
def sync_actor_to_rollout(self):
    # Actor workers copy params to shared buffers
    actor_object_refs = self.actor_critic_ref_worker_group.sync_actor_to_rollout()
    
    # Rollout workers load params from shared buffers
    rollout_object_refs = self.rollout_worker_group.sync_actor_to_rollout()
    
    return nanoray.get(actor_object_refs + rollout_object_refs)
```

The synchronization happens only for DP rank 0 actors to minimize communication overhead, exploiting the fact that `actor.tensor_parallel_size == rollout.tensor_parallel_size`.

**Sources:** [nanorlhf/nanoverl/trainer/rl_trainer.py:167-176](), [nanorlhf/nanoverl/trainer/worker_group/actor_critic_ref_worker_group.py:113-124](), [nanorlhf/nanoverl/trainer/worker_group/rollout_worker_group.py:224-237]()

---

## Experience Generation and Advantage Computation

Experience generation transforms rollout data into training signals for PPO by computing log probabilities, values, and advantages.

### Experience Generation Flow

```mermaid
graph TB
    Rollout["Rollout tokens<br/>input_ids, position_ids, loss_mask"]
    SplitMicro["split_packed_batch()<br/>Split into micro-batches"]
    
    ActorForward["Actor forward pass<br/>compute_token_logprobs()"]
    RefForward["Reference forward pass<br/>compute_token_logprobs()"]
    CriticForward["Critic forward pass<br/>compute_values()"]
    
    CreateExp["Experience()<br/>old_logprobs<br/>ref_logprobs<br/>old_values"]
    
    AssignRewards["assign_sequence_rewards_to_tokens()<br/>Place reward at last response token"]
    
    ComputeGAE["compute_returns_and_advantages()<br/>GAE-Lambda algorithm"]
    
    WhitenAdv["whiten_advantages()<br/>Normalize advantages"]
    
    BufferPush["experience_buffer.append()<br/>Store on CPU with pin_memory"]
    
    Rollout --> SplitMicro
    SplitMicro --> ActorForward
    SplitMicro --> RefForward
    SplitMicro --> CriticForward
    
    ActorForward --> CreateExp
    RefForward --> CreateExp
    CriticForward --> CreateExp
    
    CreateExp --> AssignRewards
    AssignRewards --> ComputeGAE
    ComputeGAE --> WhitenAdv
    WhitenAdv --> BufferPush
```

**Sources:** [nanorlhf/nanoverl/trainer/worker/actor_critic_ref_worker.py:394-532]()

### Log Probability Computation

The `compute_token_logprobs` method computes log probabilities for each token in the sequence:

```python
def compute_token_logprobs(
    model, input_ids, position_ids, loss_mask, 
    enable_grad, logits=None, temperature=1.0
):
    # Forward pass (if logits not provided from pipeline parallel)
    if logits is None:
        outputs = model(input_ids, position_ids, use_cache=False)
        logits = outputs.logits  # [batch, seq_len, vocab]
    
    # Shift logits and targets for next-token prediction
    logits_shifted = logits[:, :-1, :] / temperature
    targets = input_ids[:, 1:]
    
    # Compute log probabilities
    if tensor_parallel_size <= 1:
        logprobs = F.log_softmax(logits_shifted, dim=-1)
        token_logprobs = logprobs.gather(-1, targets.unsqueeze(-1)).squeeze(-1)
    else:
        # Use VocabParallelCrossEntropyFunction for TP
        nll = VocabParallelCrossEntropyFunction.apply(logits_shifted, targets, mpu)
        token_logprobs = -nll
    
    # Align with input_ids shape and apply masks
    full = torch.zeros((batch_size, seq_len))
    full[:, 1:] = token_logprobs
    full = full.masked_fill(position_ids == 0, 0.0)  # Mask inter-sequence tokens
    full = full * loss_mask  # Apply dataset loss mask
    
    return full
```

**Sources:** [nanorlhf/nanoverl/trainer/worker/actor_critic_ref_worker.py:199-261]()

### Value Computation

The `compute_values` method computes state values from the critic model:

```python
def compute_values(
    input_ids, position_ids, 
    shift_for_actions=True, enable_grad=False, logits=None
):
    # Forward pass through critic
    if logits is None:
        outputs = critic(input_ids, position_ids, use_cache=False)
        logits = outputs.logits  # [batch, seq_len, 1]
    
    raw_values = logits.squeeze(-1).float()  # [batch, seq_len]
    
    # Shift values to align with actions (optional)
    if shift_for_actions:
        values = torch.zeros_like(raw_values)
        if raw_values.size(1) > 1:
            values[:, 1:] = raw_values[:, :-1]
    else:
        values = raw_values
    
    # Mask inter-sequence tokens
    values = values.masked_fill(position_ids == 0, 0.0)
    
    return values
```

**Sources:** [nanorlhf/nanoverl/trainer/worker/actor_critic_ref_worker.py:263-305]()

### GAE Advantage Computation

The `compute_returns_and_advantages` method implements Generalized Advantage Estimation (GAE):

**GAE Formula:**
```
δ_t = r_t + γ * V(s_{t+1}) - V(s_t)
A_t = δ_t + γ * λ * A_{t+1}
Return_t = A_t + V(s_t)
```

```python
def compute_returns_and_advantages(experience):
    gamma = config.algorithm.gamma  # Discount factor
    lam = config.algorithm.lam      # GAE lambda
    
    # Optionally add KL penalty to rewards
    if use_kl_in_reward and kl_loss_coef != 0.0:
        kl = compute_kl_per_token(old_logprobs, ref_logprobs)
        rewards = rewards - (kl_loss_coef * kl * loss_mask)
    
    # Process each sequence independently
    starts = (position_ids == 0).nonzero().flatten().tolist()
    ends = starts[1:] + [position_ids.numel()]
    
    advantages = torch.zeros_like(rewards)
    returns = torch.zeros_like(rewards)
    
    for start, end in zip(starts, ends):
        gae = 0.0
        # Backward pass through time
        for t in range(end - 1, start - 1, -1):
            if not loss_mask[t]:
                gae = 0.0
                continue
            
            v_t = values[t]
            v_next = values[t + 1] if t + 1 < end else 0.0
            r_t = rewards[t]
            
            delta = r_t + gamma * v_next - v_t
            gae = delta + gamma * lam * gae
            advantages[t] = gae
            returns[t] = gae + v_t
    
    # Whiten advantages
    advantages = whiten_advantages(advantages, loss_mask)
    
    experience.advantages = advantages
    experience.returns = returns
    return experience
```

**Sources:** [nanorlhf/nanoverl/trainer/worker/actor_critic_ref_worker.py:339-392]()

### Advantage Whitening

Advantages are whitened (normalized) to stabilize training:

```python
def whiten_advantages(advantages, loss_mask, eps=1e-8):
    # Only consider valid tokens
    masked_advantages = advantages[loss_mask.bool()]
    
    # Compute mean and std
    mean = masked_advantages.mean()
    var = masked_advantages.var(unbiased=True)
    std = torch.sqrt(var + eps)
    
    # Normalize
    whitened = (advantages - mean) / std
    
    # Zero out invalid tokens
    whitened = torch.where(loss_mask.bool(), whitened, torch.zeros_like(whitened))
    
    return whitened
```

**Sources:** [nanorlhf/nanoverl/trainer/worker/actor_critic_ref_worker.py:156-181]()

---

## PPO Update Algorithm

The PPO update implements the clipped surrogate objective for both policy and value functions.

### PPO Training Step Structure

```mermaid
graph TB
    PopExp["experience_buffer.popleft()"]
    SplitMini["Split experience into mini-batches<br/>num_mini = num_sequences / mini_batch_size"]
    
    ShuffleMini["Shuffle mini-batches<br/>(with deterministic RNG)"]
    
    subgraph "PPO Epochs Loop"
        subgraph "Mini-batch Loop"
            subgraph "Micro-batch Loop"
                Forward["Forward actor & critic<br/>new_logprobs, new_values"]
                ComputeLoss["Compute clipped losses<br/>policy_loss, value_loss"]
                Backward["Backward pass<br/>(with gradient accumulation)"]
            end
            ClipGrad["clip_grad_norm_()"]
            OptimStep["optimizer.step()"]
            Scheduler["scheduler.step()"]
        end
    end
    
    AllReduce["all_reduce metrics<br/>(if data parallel)"]
    Return["Return metrics"]
    
    PopExp --> SplitMini
    SplitMini --> ShuffleMini
    ShuffleMini --> Forward
    Forward --> ComputeLoss
    ComputeLoss --> Backward
    Backward --> ClipGrad
    ClipGrad --> OptimStep
    OptimStep --> Scheduler
    Scheduler --> AllReduce
    AllReduce --> Return
```

**Sources:** [nanorlhf/nanoverl/trainer/worker/actor_critic_ref_worker.py:534-742]()

### Clipped Surrogate Loss

The policy loss uses PPO's clipped surrogate objective:

```python
def compute_policy_loss(new_logprobs, old_logprobs, advantages, clip_min, clip_max):
    # Compute importance sampling ratio
    log_ratio = new_logprobs - old_logprobs
    ratio = torch.exp(log_ratio)
    
    # Clip ratio
    ratio_clipped = torch.clamp(ratio, min=clip_min, max=clip_max)
    
    # PPO clipped objective
    pg_loss_1 = -ratio * advantages
    pg_loss_2 = -ratio_clipped * advantages
    policy_loss = torch.maximum(pg_loss_1, pg_loss_2)[loss_mask].mean()
    
    # Optional: add KL penalty
    if not use_kl_in_reward and kl_loss_coef != 0.0:
        kl = compute_kl_per_token(new_logprobs, ref_logprobs)[loss_mask].mean()
        policy_loss = policy_loss + (kl_loss_coef * kl)
    
    return policy_loss
```

**Sources:** [nanorlhf/nanoverl/trainer/worker/actor_critic_ref_worker.py:641-653]()

### Clipped Value Loss

The value loss also uses clipping to prevent large updates:

```python
def compute_value_loss(new_values, old_values, returns, clip_value):
    if clip_value > 0.0:
        # Clip value function updates
        new_values_clipped = old_values + (new_values - old_values).clamp(
            -clip_value, clip_value
        )
        value_loss_1 = (new_values - returns) ** 2
        value_loss_2 = (new_values_clipped - returns) ** 2
        value_loss = 0.5 * torch.maximum(value_loss_1, value_loss_2)[loss_mask].mean()
    else:
        # No clipping
        value_loss = 0.5 * ((new_values - returns) ** 2)[loss_mask].mean()
    
    value_loss = value_loss * vf_loss_coef
    return value_loss
```

**Sources:** [nanorlhf/nanoverl/trainer/worker/actor_critic_ref_worker.py:655-666]()

### Mini-batch and Micro-batch Processing

The training step uses three nested loops for efficiency:

| Loop Level | Purpose | Iteration Count |
|------------|---------|-----------------|
| PPO Epoch | Multiple passes over data | `ppo_epochs` (typically 1) |
| Mini-batch | Gradient accumulation boundary | `num_sequences / mini_batch_size` |
| Micro-batch | Pipeline parallel stages | `mini_batch_size / micro_batch_size` |

**Micro-batch Gradient Contribution:**
```python
# Each micro-batch contributes proportionally to the mini-batch loss
micro_valid_tokens = micro_batch["loss_mask"].sum()
mini_valid_tokens = sum([mb["loss_mask"].sum() for mb in micro_batches])
contribution = micro_valid_tokens / mini_valid_tokens

# Scale loss before backward
(total_loss * contribution).backward()
```

This ensures that each mini-batch gradient is properly averaged across micro-batches, regardless of varying token counts.

**Sources:** [nanorlhf/nanoverl/trainer/worker/actor_critic_ref_worker.py:568-696]()

### Gradient Clipping and Optimization

After accumulating gradients across micro-batches:

```python
# Clip gradients
actor_grad_norm = torch.nn.utils.clip_grad_norm_(
    actor.parameters(),
    config.optim.clip_grad
)
critic_grad_norm = torch.nn.utils.clip_grad_norm_(
    critic.parameters(),
    config.optim.clip_grad
)

# Update parameters
actor_optimizer.step()
critic_optimizer.step()

# Update learning rate
actor_scheduler.step()
critic_scheduler.step()
```

**Sources:** [nanorlhf/nanoverl/trainer/worker/actor_critic_ref_worker.py:703-718]()

---

## One-Step Off-Policy Optimization

nanoRLHF implements a **one-step off-policy** PPO variant, which differs from standard on-policy PPO in experience reuse.

### On-Policy vs Off-Policy Comparison

| Aspect | Standard On-Policy PPO | nanoRLHF One-Step Off-Policy |
|--------|------------------------|------------------------------|
| Experience Buffer | Discard after update | Keep most recent experience |
| Actor-Rollout Sync | Once per batch | Every iteration |
| Staleness | Zero staleness | One-step staleness |
| Sample Efficiency | Lower | Higher |
| Stability | More stable | Requires careful tuning |

### Implementation Details

**Experience Buffer Management:**
```python
# Initialize buffer with maxlen=2
self.experience_buffer = deque(maxlen=2)

# In make_experience():
experience = compute_experience(batch, reward_scores)
self.experience_buffer.append(experience.to("cpu", pin_memory=True))

# In step():
experience = self.experience_buffer.popleft().to("cuda")
# Train on experience (which may be from previous iteration)
```

The `maxlen=2` allows keeping the current and previous experience. During training:
- Iteration N: Generate experience_N, train on experience_{N-1}
- Iteration N+1: Generate experience_{N+1}, train on experience_N

**Sources:** [nanorlhf/nanoverl/trainer/worker/actor_critic_ref_worker.py:135](), [nanorlhf/nanoverl/trainer/worker/actor_critic_ref_worker.py:515](), [nanorlhf/nanoverl/trainer/worker/actor_critic_ref_worker.py:543]()

### Parameter Synchronization Strategy

To minimize staleness, actor parameters are synchronized to rollout workers before each generation:

```mermaid
graph LR
    Actor["Actor Model<br/>(training)"]
    Sync["sync_actor_to_rollout()"]
    Rollout["Rollout Model<br/>(inference)"]
    Gen["generate(batch)"]
    
    Actor -->|"Copy params<br/>TP rank 0 only"| Sync
    Sync -->|"Load params"| Rollout
    Rollout --> Gen
    Gen -->|"responses"| Actor
```

The synchronization only occurs from DP rank 0 actors (since all DP ranks have identical parameters), reducing communication overhead.

**Sources:** [nanorlhf/nanoverl/trainer/rl_trainer.py:167-176](), [nanorlhf/nanoverl/trainer/rl_trainer.py:209-217]()

### Asynchronous Pipeline for Efficiency

The asynchronous generation pipeline compensates for the off-policy approach by overlapping computation:

```
Timeline:
t0: sync(actor→rollout), start_generate(batch_1)
t1: [generate_batch_1 in background] wait_for(batch_0), reward(batch_0), train(batch_0)
t2: sync(actor→rollout), start_generate(batch_2)
t3: [generate_batch_2 in background] wait_for(batch_1), reward(batch_1), train(batch_1)
...
```

This pipeline ensures that GPUs are always busy: rollout workers generate responses while actor workers train on previous experiences.

**Sources:** [nanorlhf/nanoverl/trainer/rl_trainer.py:194-217](), [nanorlhf/nanoverl/trainer/rl_trainer.py:227-235]()

---

## Training Metrics and Logging

The PPO training step returns comprehensive metrics for monitoring:

### Metric Categories

**Rollout Metrics** (from `make_experience`):
- `num_total_tokens`: Total tokens in batch
- `num_response_tokens`: Tokens with loss_mask=1
- `num_sequences`: Number of prompts
- `rollout_approx_kl`: KL(actor || ref) during rollout
- `rollout_mean_logprob`: Mean log probability of responses

**PPO Metrics** (from `step`):
- `policy_loss`: Clipped surrogate loss
- `value_loss`: Clipped value function loss
- `total_loss`: Combined loss
- `approx_kl`: KL divergence during training
- `ratio_mean`: Mean importance sampling ratio
- `ratio_max`: Max clipped ratio
- `actor_grad_norm`: L2 norm of actor gradients
- `critic_grad_norm`: L2 norm of critic gradients
- `actor_lr`: Current actor learning rate
- `critic_lr`: Current critic learning rate
- `explained_variance`: Fraction of value variance explained

**Reward Metrics**:
- `train/reward`: Mean reward score for training batch
- `valid/reward`: Mean reward score for validation batch

**Sources:** [nanorlhf/nanoverl/trainer/worker/actor_critic_ref_worker.py:526-532](), [nanorlhf/nanoverl/trainer/worker/actor_critic_ref_worker.py:732-741](), [nanorlhf/nanoverl/trainer/rl_trainer.py:247-255]()

### Explained Variance

The explained variance metric measures how well the value function predicts returns:

```
EV = 1 - Var(returns - values) / Var(returns)
```

Values near 1.0 indicate the critic accurately predicts returns, while values near 0.0 or negative indicate poor predictions.

**Sources:** [nanorlhf/nanoverl/trainer/worker/actor_critic_ref_worker.py:739]()

---

## Summary

The PPO implementation in nanoRLHF demonstrates several key design patterns:

1. **Distributed Architecture**: Separate placement groups for actor-critic workers and rollout workers enable independent scaling
2. **Asynchronous Pipeline**: Overlapping rollout generation with PPO updates maximizes GPU utilization
3. **One-Step Off-Policy**: Experience reuse improves sample efficiency while maintaining reasonable staleness
4. **Micro-batch Processing**: Gradient accumulation enables large effective batch sizes with limited memory
5. **Clipped Objectives**: Both policy and value losses use clipping for stable training
6. **GAE Advantages**: Generalized Advantage Estimation balances bias-variance tradeoff

The configuration system provides extensive validation and the training loop offers comprehensive metrics for monitoring convergence.

**Sources:** [nanorlhf/nanoverl/trainer/rl_trainer.py:1-293](), [nanorlhf/nanoverl/trainer/worker/actor_critic_ref_worker.py:1-790](), [nanorlhf/nanoverl/configs/rl_config.py:1-205]()

---

# Page: RL Training Deep Dive: Actors, Critics, and Rollouts

# RL Training Deep Dive: Actors, Critics, and Rollouts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/train_rl.yaml](configs/train_rl.yaml)
- [nanorlhf/nanoverl/configs/rl_config.py](nanorlhf/nanoverl/configs/rl_config.py)
- [nanorlhf/nanoverl/reward/scorer/math_scorer.py](nanorlhf/nanoverl/reward/scorer/math_scorer.py)
- [nanorlhf/nanoverl/trainer/base_trainer.py](nanorlhf/nanoverl/trainer/base_trainer.py)
- [nanorlhf/nanoverl/trainer/worker/actor_critic_ref_worker.py](nanorlhf/nanoverl/trainer/worker/actor_critic_ref_worker.py)
- [nanorlhf/nanoverl/trainer/worker_group/actor_critic_ref_worker_group.py](nanorlhf/nanoverl/trainer/worker_group/actor_critic_ref_worker_group.py)
- [nanorlhf/nanoverl/trainer/worker_group/rollout_worker_group.py](nanorlhf/nanoverl/trainer/worker_group/rollout_worker_group.py)

</details>



## Purpose and Scope

This page provides a detailed technical examination of the reinforcement learning training loop in nanoRLHF, focusing on the actor-critic-reference architecture, rollout generation pipeline, experience computation, and PPO optimization. For the high-level RL training workflow and overall framework structure, see [Reinforcement Learning with PPO](#7.3). For information about how workers are spawned and managed, see [Training Infrastructure and Workers](#7.1).

This document covers:
- The three-model architecture (actor, critic, reference) and their roles
- Parameter synchronization between actor and rollout workers
- Rollout generation via nanovllm inference engine
- Experience generation including logprob and value computation
- Reward assignment and advantage computation using GAE
- PPO training step with clipped losses

---

## The Three-Model Architecture

The RL training system maintains three distinct models in the `ActorCriticRefWorker`:

| Model | Type | Training | Purpose |
|-------|------|----------|---------|
| **Actor** | `AutoModelForCausalLM` | Trained | Policy being optimized; generates responses |
| **Critic** | `AutoModelForTokenClassification` | Trained | Value function estimator; predicts expected returns |
| **Reference** | `AutoModelForCausalLM` | Frozen | Fixed policy for KL divergence penalty |

```mermaid
graph TB
    subgraph ActorCriticRefWorker["ActorCriticRefWorker (nanoray.remote)"]
        Actor["<b>actor</b><br/>AutoModelForCausalLM<br/>TP=2, PP=2, DP=1<br/>gradient_checkpointing=true"]
        Critic["<b>critic</b><br/>AutoModelForTokenClassification<br/>num_labels=1<br/>TP=2, PP=2, DP=1"]
        Ref["<b>ref</b><br/>AutoModelForCausalLM<br/>TP=2, PP=2, DP=1<br/>frozen (eval mode)"]
        
        ActorOpt["<b>actor_optimizer</b><br/>AdamW"]
        CriticOpt["<b>critic_optimizer</b><br/>AdamW"]
        
        Actor --> ActorOpt
        Critic --> CriticOpt
        Ref -.->|"no optimizer"| None["∅"]
    end
    
    subgraph Parallelization["3D Parallelization (nanotron)"]
        TP["TensorParallel<br/>split across 2 GPUs"]
        PP["PipelineParallel<br/>split across 2 stages"]
        DP["DataParallel<br/>ZeRO stage 0/3"]
    end
    
    Actor --> TP
    Actor --> PP
    Actor --> DP
    
    SFTCheckpoint["SFT checkpoint<br/>./checkpoints/math/sft/step_2000/merged"] -->|"initialize all 3"| Actor
    SFTCheckpoint --> Critic
    SFTCheckpoint --> Ref
```

**Key Details:**
- **Actor**: The policy being trained. Initialized from SFT checkpoint. Updated during PPO training to maximize expected reward while staying close to reference policy.
- **Critic**: A token classification head predicting scalar values for each token position. Used to estimate state values for advantage computation. Note that dropout is disabled (`model.dropout = torch.nn.Identity()` at [nanorlhf/nanoverl/trainer/worker/actor_critic_ref_worker.py:48]()).
- **Reference**: Frozen copy of the initial policy. Used to compute KL divergence penalty to prevent the actor from deviating too far from the original behavior.

All three models share the same 3D parallelization configuration (TP=2, PP=2, DP=1 in the default config) and are managed by the same `MPU` instance to ensure consistent process group setup.

**Sources:**
- [nanorlhf/nanoverl/trainer/worker/actor_critic_ref_worker.py:25-119]()
- [nanorlhf/nanoverl/configs/rl_config.py:21-33]()
- [configs/train_rl.yaml:11-22]()

---

## Model Initialization and MPU Setup

The `initialize_model()` function creates and parallelizes each model:

```mermaid
sequenceDiagram
    participant Config as RLConfig
    participant Init as initialize_model()
    participant HF as Hugging Face
    participant MPU as MPU
    participant Wrappers as nanotron wrappers
    
    Config->>Init: role="actor"/"critic"/"ref"
    Init->>HF: AutoModelForCausalLM.from_pretrained()<br/>or AutoModelForTokenClassification
    HF-->>Init: model (torch.float32)
    
    alt role == "ref"
        Init->>Init: model.eval()
        Init->>Init: requires_grad_(False)
        Init->>Init: optimizer = None
    else role in ["actor", "critic"]
        Init->>Init: AdamW optimizer
        Init->>Init: model.train()
        opt gradient_checkpointing
            Init->>Init: model.gradient_checkpointing_enable()
        end
    end
    
    Init->>MPU: MPU(rank, world_size,<br/>tp=2, pp=2, dp=1,<br/>rollout_tp=2, rollout_dp=2)
    MPU-->>Init: mpu instance
    
    Init->>Wrappers: TensorParallel(model, mpu)
    Init->>Wrappers: PipelineParallel(model, mpu, micro_batch_size)
    Init->>Wrappers: DataParallel(model, mpu, optimizer, zero_stage)
    Wrappers->>Wrappers: model.parallelize()
    Wrappers->>Wrappers: patch_kernel(model)
    Wrappers-->>Init: parallelized model
```

**Critical Configuration Validation:**

The `RLConfig.__post_init__()` method enforces several constraints:

| Constraint | Validation | Reason |
|------------|------------|--------|
| **Single-node only** | `actor_ws + rollout_ws ≤ num_GPUs` | No multi-node support implemented |
| **TP size match** | `actor.tp == rollout.tp` | Reduces param sync overhead |
| **Batch divisibility** | `train_batch_size % ppo_micro_batch_size == 0` | Ensures even micro-batch splits |
| **DP alignment** | `train_batch_size % rollout.dp == 0` | Avoids dropping sequences |

**Sources:**
- [nanorlhf/nanoverl/trainer/worker/actor_critic_ref_worker.py:25-119]()
- [nanorlhf/nanoverl/configs/rl_config.py:104-165]()
- [configs/train_rl.yaml:11-39]()

---

## Parameter Synchronization Pipeline

The actor model parameters must be synchronized to the rollout workers before each generation step, since the rollout workers run a separate copy of the model for inference.

```mermaid
graph LR
    subgraph ActorWorkers["Actor Workers (DP=1, TP=2, PP=2)"]
        A0["ActorCriticRefWorker rank 0<br/>(DP=0, TP=0, PP=0)"]
        A1["ActorCriticRefWorker rank 1<br/>(DP=0, TP=1, PP=0)"]
        A2["ActorCriticRefWorker rank 2<br/>(DP=0, TP=0, PP=1)"]
        A3["ActorCriticRefWorker rank 3<br/>(DP=0, TP=1, PP=1)"]
    end
    
    subgraph RolloutWorkers["Rollout Workers (DP=2, TP=2)"]
        R0["RolloutWorker [0][0]<br/>(DP=0, TP=0)"]
        R1["RolloutWorker [0][1]<br/>(DP=0, TP=1)"]
        R2["RolloutWorker [1][0]<br/>(DP=1, TP=0)"]
        R3["RolloutWorker [1][1]<br/>(DP=1, TP=1)"]
    end
    
    A0 -->|"ParameterSyncManager<br/>send tensor_shard_0_pp_0"| R0
    A0 -->|"send tensor_shard_0_pp_0"| R2
    A1 -->|"send tensor_shard_1_pp_0"| R1
    A1 -->|"send tensor_shard_1_pp_0"| R3
    A2 -->|"send tensor_shard_0_pp_1"| R0
    A2 -->|"send tensor_shard_0_pp_1"| R2
    A3 -->|"send tensor_shard_1_pp_1"| R1
    A3 -->|"send tensor_shard_1_pp_1"| R3
```

**Synchronization Flow:**

1. **Identify DP=0 actors**: Only DP rank 0 actors send parameters (one copy per TP/PP shard)
2. **Broadcast to rollout DP ranks**: Each TP/PP shard is sent to all rollout DP ranks
3. **Tensor-level synchronization**: Uses `ParameterSyncManager` to match parameter names and shapes
4. **Non-blocking communication**: Returns immediately with futures for async execution

The synchronization is initiated by:
```python
# In RLTrainer (driver)
sync_refs = self.actor_critic_ref_group.sync_actor_to_rollout()
# sync_refs are futures; RLTrainer may continue with other work
```

The `ActorCriticRefWorkerGroup` only calls `sync_actor_to_rollout()` on DP=0 ranks:
```python
for actor_local_rank_dp0 in self.actor_sender_local_ranks:
    object_ref = self.workers[actor_local_rank_dp0].sync_actor_to_rollout.remote(blocking=False)
```

**Sources:**
- [nanorlhf/nanoverl/trainer/worker/actor_critic_ref_worker.py:759-763]()
- [nanorlhf/nanoverl/trainer/worker_group/actor_critic_ref_worker_group.py:113-124]()
- [nanorlhf/nanoverl/trainer/worker_group/rollout_worker_group.py:224-237]()

---

## Rollout Generation Flow

Rollout generation uses the nanovllm inference engine to produce responses for prompts. The flow involves splitting batches across data parallel ranks, unpacking sequences, scheduling generation, and repacking outputs.

```mermaid
graph TB
    Input["<b>Input Batch</b><br/>packed sequences<br/>train_batch_size=256"]
    
    Split["<b>split_data_parallel_batch()</b><br/>Split by DP rank<br/>256 → 128 per DP rank"]
    
    Unpack["<b>unpack_sequences()</b><br/>Separate sequences<br/>using position_ids"]
    
    AddReq["<b>add_request()</b><br/>Create Sequence objects<br/>Add to Scheduler"]
    
    Schedule["<b>Scheduler.schedule()</b><br/>Batch prefill/decode<br/>Return (sequences, is_prefill)"]
    
    Generate["<b>ModelRunner.generate()</b><br/>Run forward pass<br/>Sample next tokens"]
    
    Postprocess["<b>Scheduler.postprocess()</b><br/>Update sequences<br/>Check finish conditions"]
    
    Repack["<b>repack_outputs()</b><br/>Combine prompt + response<br/>Create loss_mask"]
    
    Output["<b>Output</b><br/>total_tokens_repacked<br/>prompt_tokens_unpacked<br/>response_tokens_unpacked"]
    
    Input --> Split
    Split --> Unpack
    Unpack --> AddReq
    AddReq --> Schedule
    Schedule --> Generate
    Generate --> Postprocess
    Postprocess -->|"not finished"| Schedule
    Postprocess -->|"all finished"| Repack
    Repack --> Output
```

**Detailed Steps:**

### Step 1: Batch Splitting
The input batch (256 sequences) is split across 2 data parallel ranks:
- DP rank 0: 128 sequences
- DP rank 1: 128 sequences

This is done using `split_packed_batch()` with `cu_seq_lens_q` to correctly identify sequence boundaries.

### Step 2: Sequence Unpacking
Each packed batch is unpacked into individual sequences:
```python
unpacked_batch = unpack_sequences(
    input_ids=batch["input_ids"],        # shape: [1, total_tokens]
    position_ids=batch["position_ids"],  # shape: [1, total_tokens]
    reward_model_list=batch["reward_model"]
)
# Returns: list of dicts, one per sequence
```

### Step 3: Request Addition
Each unpacked sequence is converted to a `Sequence` object and added to the `Scheduler`:
```python
sequence = Sequence(token_ids, sampling_params=self.sampling_params)
scheduler.add(sequence)
```

The `SamplingParams` are configured from `RolloutConfig`:
```python
SamplingParams(
    top_p=1.0,
    temperature=0.7,  # from config.rollout.temperature
    max_tokens=3072,  # from config.rollout.max_response_len
)
```

### Step 4: Generation Loop
The `run_model()` method iterates until all sequences finish:
1. **Schedule**: Call `scheduler.schedule()` to get next batch and determine if prefill or decode
2. **Generate**: Launch generation on all TP ranks for this DP rank
3. **Postprocess**: Update sequences with new tokens, check completion
4. **Repeat**: Continue until `scheduler.is_finished()` returns `True`

### Step 5: Output Repacking
Generated responses are combined with prompts:
```python
prompt_tokens = {
    "input_ids": prompt["input_ids"],
    "position_ids": prompt["position_ids"],
    "loss_mask": torch.zeros_like(prompt["input_ids"])  # 0 for prompts
}

response_tokens = {
    "input_ids": response_ids,
    "position_ids": response_position_ids + prompt_len,
    "loss_mask": torch.ones_like(response_ids)  # 1 for responses
}

total_tokens = repack_sequences([prompt_tokens, response_tokens])
```

The `loss_mask` is critical: it ensures that only response tokens contribute to the policy gradient.

**Sources:**
- [nanorlhf/nanoverl/trainer/worker_group/rollout_worker_group.py:51-89]()
- [nanorlhf/nanoverl/trainer/worker_group/rollout_worker_group.py:100-148]()
- [nanorlhf/nanoverl/trainer/worker_group/rollout_worker_group.py:150-184]()
- [nanorlhf/nanoverl/trainer/worker_group/rollout_worker_group.py:185-222]()
- [configs/train_rl.yaml:24-38]()

---

## Experience Generation

After rollout generation completes, the `make_experience()` method computes all data needed for PPO training:

```mermaid
graph TB
    Input["<b>Input</b><br/>total_tokens_repacked<br/>reward_scores"]
    
    subgraph Logprobs["Log Probability Computation"]
        ActorLogprobs["<b>compute_token_logprobs(actor)</b><br/>old_logprobs<br/>temperature=0.7"]
        RefLogprobs["<b>compute_token_logprobs(ref)</b><br/>ref_logprobs<br/>temperature=0.7"]
    end
    
    Values["<b>compute_values(critic)</b><br/>old_values<br/>shift_for_actions=True"]
    
    Rewards["<b>assign_sequence_rewards_to_tokens()</b><br/>Place reward at last response token"]
    
    GAE["<b>compute_returns_and_advantages()</b><br/>GAE-Lambda<br/>gamma=1.0, lam=1.0"]
    
    Whiten["<b>whiten_advantages()</b><br/>Normalize by mean/std"]
    
    Buffer["<b>experience_buffer</b><br/>deque(maxlen=2)<br/>Store on CPU with pin_memory"]
    
    Input --> ActorLogprobs
    Input --> RefLogprobs
    Input --> Values
    Input --> Rewards
    ActorLogprobs --> GAE
    RefLogprobs --> GAE
    Values --> GAE
    Rewards --> GAE
    GAE --> Whiten
    Whiten --> Buffer
```

### Log Probability Computation

The `compute_token_logprobs()` method computes log probabilities for each token:

1. **Forward pass**: Run model to get logits (or use pre-computed logits from pipeline parallel)
2. **Temperature scaling**: Divide logits by temperature (0.7 by default)
3. **Log softmax**: Compute log probabilities
4. **Gather target logprobs**: Extract logprobs for actual tokens generated
5. **Shift alignment**: First token has no logprob (position 0 is always 0)
6. **Masking**: Apply position mask and loss mask

Key implementation details:
- For TP > 1, uses `VocabParallelCrossEntropyFunction` to compute cross-entropy across vocab partition without gathering logits
- Inter-sequence tokens (where `position_ids == 0`) are masked to 0
- Loss mask from dataset determines which tokens contribute

**Sources:**
- [nanorlhf/nanoverl/trainer/worker/actor_critic_ref_worker.py:199-261]()

### Value Computation

The `compute_values()` method runs the critic model:

1. **Forward pass**: Run critic to get value predictions (shape: `[batch, seq_len, 1]`)
2. **Squeeze**: Remove last dimension to get `[batch, seq_len]`
3. **Shift**: `values[:, 1:] = raw_values[:, :-1]` to align values with actions
4. **Mask**: Position 0 tokens are set to 0

The shift is necessary because the value at position `t` should estimate the expected return from state `t`, but the model outputs values conditioned on token `t`, so we shift to align with the action at `t`.

**Sources:**
- [nanorlhf/nanoverl/trainer/worker/actor_critic_ref_worker.py:263-305]()

### Reward Assignment

Rewards are assigned only to the last response token of each sequence:

```python
def assign_sequence_rewards_to_tokens(self, experience, reward_scores, num_sequences):
    rewards = torch.zeros_like(loss_mask, dtype=torch.float32)
    starts = (position_ids[0] == 0).nonzero(as_tuple=False).flatten().tolist()
    ends = starts[1:] + [position_ids.size(1)]
    
    for i, (start, end) in enumerate(zip(starts, ends)):
        is_response = loss_mask[0, start:end] == 1
        if is_response.any():
            last_local = int(is_response.nonzero(as_tuple=False).flatten()[-1].item())
            last_idx = start + last_local
            rewards[0, last_idx] += reward_scores[i]
```

This implements a **sparse reward** signal: only the final outcome of the full response receives feedback. All intermediate tokens receive 0 immediate reward but are influenced by the value function and GAE propagation.

**Sources:**
- [nanorlhf/nanoverl/trainer/worker/actor_critic_ref_worker.py:307-337]()

### GAE Advantage Computation

Generalized Advantage Estimation (GAE) computes advantages using the recursive formula:

```
δ_t = r_t + γ * V(s_{t+1}) - V(s_t)
A_t = δ_t + γ * λ * A_{t+1}
```

Implementation details:
1. Iterate backwards through each sequence (identified by `position_ids == 0` boundaries)
2. For each valid token (where `loss_mask == 1`):
   - Compute TD error: `delta = r_t + gamma * v_next - v_t`
   - Update GAE: `gae = delta + gamma * lam * gae`
   - Store advantage and return
3. Reset GAE to 0 at sequence boundaries or invalid tokens
4. Whiten advantages using only valid tokens

With `gamma=1.0` and `lam=1.0` (the default), this simplifies to computing returns and subtracting baselines.

Optional KL penalty: If `use_kl_in_reward=True`, the KL divergence is subtracted from rewards:
```python
kl = compute_kl_per_token(old_logprobs, ref_logprobs)
rewards = rewards - (kl_loss_coef * kl * loss_mask)
```

**Sources:**
- [nanorlhf/nanoverl/trainer/worker/actor_critic_ref_worker.py:339-392]()
- [nanorlhf/nanoverl/trainer/worker/actor_critic_ref_worker.py:156-181]()
- [configs/train_rl.yaml:54-62]()

---

## PPO Training Step

The `step()` method implements the PPO update using experience from the buffer:

```mermaid
graph TB
    Buffer["<b>experience_buffer.popleft()</b><br/>Get oldest experience<br/>Move to GPU"]
    
    Split["<b>split_packed_batch()</b><br/>Split into mini-batches<br/>num_mini_batches = 8"]
    
    subgraph PPOEpochs["PPO Epochs Loop (epochs=1)"]
        Shuffle["<b>torch.randperm()</b><br/>Shuffle mini-batch order<br/>seed-based RNG"]
        
        subgraph MiniBatch["Mini-Batch Loop"]
            SubSplit["<b>split_packed_batch()</b><br/>Split into micro-batches<br/>micro_batch_size=4"]
            
            ZeroGrad["<b>optimizer.zero_grad()</b><br/>Both actor and critic"]
            
            subgraph MicroBatch["Micro-Batch Loop"]
                Forward["<b>Forward Pass</b><br/>compute_token_logprobs(actor)<br/>compute_values(critic)"]
                
                Loss["<b>Compute Losses</b><br/>policy_loss (clipped)<br/>value_loss (clipped)<br/>optional kl_loss"]
                
                Backward["<b>Backward</b><br/>(loss * contribution).backward()"]
            end
            
            Clip["<b>clip_grad_norm_()</b><br/>max_norm=1.0"]
            
            Step["<b>optimizer.step()</b><br/>scheduler.step()"]
        end
    end
    
    Reduce["<b>metrics.all_reduce()</b><br/>Aggregate across DP ranks"]
    
    Buffer --> Split
    Split --> Shuffle
    Shuffle --> SubSplit
    SubSplit --> ZeroGrad
    ZeroGrad --> Forward
    Forward --> Loss
    Loss --> Backward
    Backward --> Clip
    Clip --> Step
    Step --> Reduce
```

### Nested Loop Structure

The PPO training uses a **three-level nested loop**:

1. **PPO Epochs** (outermost): Typically 1 epoch in this implementation
2. **Mini-Batches**: Batch is split into chunks (e.g., 256 sequences → 8 mini-batches of 32)
3. **Micro-Batches** (innermost): Each mini-batch is further split for gradient accumulation (e.g., 32 → 8 micro-batches of 4)

### Policy Loss (Clipped Objective)

The PPO clipped surrogate objective:

```python
log_ratio = new_logprobs - old_logprobs
ratio = torch.exp(log_ratio)
ratio_clipped = torch.clamp(ratio, min=1.0 - clip_ratio_low, max=1.0 + clip_ratio_high)

pg_loss_1 = -ratio * advantages
pg_loss_2 = -ratio_clipped * advantages
policy_loss = torch.maximum(pg_loss_1, pg_loss_2)[loss_mask].mean()
```

With default `clip_ratio_low=0.2` and `clip_ratio_high=0.2`, this clips the probability ratio to `[0.8, 1.2]`.

Optional KL penalty (if not already in reward):
```python
if not use_kl_in_reward and kl_loss_coef != 0.0:
    kl = compute_kl_per_token(new_logprobs, ref_logprobs)[loss_mask].mean()
    policy_loss = policy_loss + (kl_loss_coef * kl)
```

**Sources:**
- [nanorlhf/nanoverl/trainer/worker/actor_critic_ref_worker.py:641-653]()

### Value Loss (Clipped)

The value function loss with optional clipping:

```python
if clip_ratio_value > 0.0:
    new_values_clipped = old_values + (new_values - old_values).clamp(-clip_value, clip_value)
    value_loss_1 = (new_values - returns) ** 2
    value_loss_2 = (new_values_clipped - returns) ** 2
    value_loss = 0.5 * torch.maximum(value_loss_1, value_loss_2)[loss_mask].mean()
else:
    value_loss = 0.5 * ((new_values - returns) ** 2)[loss_mask].mean()

value_loss = value_loss * vf_loss_coef
```

With default `vf_loss_coef=0.1`, the value loss is weighted down relative to the policy loss.

**Sources:**
- [nanorlhf/nanoverl/trainer/worker/actor_critic_ref_worker.py:655-666]()

### Gradient Accumulation

For pipeline parallelism, gradients are accumulated across micro-batches with weighted contributions:

```python
contribution = micro_valid_tokens / mini_valid_tokens

if pipeline_parallel_size > 1:
    policy_loss_pp = actor.convert_tensor_to_micro_loss(policy_loss, micro_idx)
    (policy_loss_pp * contribution).backward()
    
    if vf_loss_coef != 0:
        value_loss_pp = critic.convert_tensor_to_micro_loss(value_loss, micro_idx)
        (value_loss_pp * contribution).backward()
else:
    total_loss = policy_loss + value_loss
    (total_loss * contribution).backward()
```

The contribution weighting ensures that micro-batches with different numbers of valid tokens contribute proportionally to the gradient.

**Sources:**
- [nanorlhf/nanoverl/trainer/worker/actor_critic_ref_worker.py:668-696]()

### Gradient Clipping and Optimization

After accumulating gradients across all micro-batches:

```python
actor_grad_norm = torch.nn.utils.clip_grad_norm_(
    actor.parameters(),
    config.optim.clip_grad,  # 1.0
)
critic_grad_norm = torch.nn.utils.clip_grad_norm_(
    critic.parameters(),
    config.optim.clip_grad,  # 1.0
)

actor_optimizer.step()
critic_optimizer.step()

if actor_scheduler is not None:
    actor_scheduler.step()
if critic_scheduler is not None:
    critic_scheduler.step()
```

Both models use separate optimizers and schedulers, allowing independent learning rates if needed.

**Sources:**
- [nanorlhf/nanoverl/trainer/worker/actor_critic_ref_worker.py:703-718]()

---

## Configuration Deep Dive

### Key Configuration Parameters

| Category | Parameter | Default | Purpose |
|----------|-----------|---------|---------|
| **Data** | `train_batch_size` | 256 | Total sequences per training step |
| | `ppo_mini_batch_size_per_gpu` | 32 | Sequences per mini-batch |
| | `ppo_micro_batch_size_per_gpu` | 4 | Sequences per micro-batch (for grad accum) |
| | `ppo_epochs` | 1 | Number of passes over each experience batch |
| **Actor** | `tensor_parallel_size` | 2 | TP dimension for 3D parallelism |
| | `pipeline_parallel_size` | 2 | PP dimension for 3D parallelism |
| | `data_parallel_size` | 1 | DP dimension (typically 1 for RL) |
| | `zero_stage` | 0 | ZeRO optimizer stage (0-3) |
| | `gradient_checkpointing_enable` | true | Enable activation checkpointing |
| **Rollout** | `max_num_batched_tokens` | 65536 | Max tokens in flight during generation |
| | `max_model_len` | 4096 | Max total sequence length |
| | `max_prompt_len` | 1024 | Max prompt length |
| | `max_response_len` | 3072 | Max response length |
| | `temperature` | 0.7 | Sampling temperature |
| | `tensor_parallel_size` | 2 | Must match actor TP |
| | `data_parallel_size` | 2 | Rollout DP (can differ from actor) |
| **Algorithm** | `gamma` | 1.0 | Discount factor for returns |
| | `lam` | 1.0 | GAE lambda parameter |
| | `use_kl_in_reward` | false | Subtract KL from reward vs loss |
| | `kl_loss_coef` | 0.01 | KL penalty coefficient |
| | `vf_loss_coef` | 0.1 | Value function loss weight |
| | `clip_ratio_high` | 0.2 | Upper bound for ratio clipping |
| | `clip_ratio_low` | 0.2 | Lower bound for ratio clipping |
| | `clip_ratio_value` | 0.2 | Value function clipping threshold |
| **Optimization** | `lr` | 1e-6 | Learning rate |
| | `clip_grad` | 1.0 | Gradient norm clipping threshold |
| | `weight_decay` | 1e-3 | Weight decay for AdamW |

### Batch Size Relationships

The batch sizes must satisfy several divisibility constraints:

```
train_batch_size = 256
├── rollout.data_parallel_size = 2
│   └── per_dp_batch = 128
├── actor.data_parallel_size = 1
│   └── per_dp_batch = 256
├── ppo_mini_batch_size_per_gpu = 32
│   ├── num_mini_batches = 8
│   └── ppo_micro_batch_size_per_gpu = 4
│       └── num_micro_batches = 8
```

Validation checks:
- `train_batch_size % rollout_dp == 0` (avoid dropping sequences)
- `train_batch_size % ppo_mini_batch_size == 0` (even mini-batch split)
- `ppo_mini_batch_size % ppo_micro_batch_size == 0` (even micro-batch split)

**Sources:**
- [configs/train_rl.yaml:1-73]()
- [nanorlhf/nanoverl/configs/rl_config.py:8-164]()

### Temperature and Sampling

The rollout temperature of 0.7 is notable:

> The 0.6B model is often under-confident, the top-1 probability is very low. So we use temperature=0.7 to keep generations stable while still allowing some exploration.

This temperature is used in two places:
1. **During rollout generation**: Controls sampling distribution in nanovllm
2. **During logprob computation**: Both actor and reference logprobs are computed with the same temperature to ensure fair KL divergence computation

The temperature must be passed to `compute_token_logprobs()` to ensure consistency:
```python
micro_old_logprobs = self.compute_token_logprobs(
    self.actor,
    micro_batch["input_ids"],
    micro_batch["position_ids"],
    micro_batch["loss_mask"],
    enable_grad=False,
    logits=actor_logits,
    temperature=self.rollout_temperature,  # 0.7
)
```

**Sources:**
- [configs/train_rl.yaml:36-38]()
- [nanorlhf/nanoverl/trainer/worker/actor_critic_ref_worker.py:466-474]()
- [nanorlhf/nanoverl/trainer/worker/actor_critic_ref_worker.py:623-631]()

---

## Reward Computation

The reward computation uses a custom reward function loaded from the configuration:

```python
# From RLConfig
reward:
  name: compute_score
  path: nanorlhf.nanoverl.reward.custom_reward_fn
```

For the math domain, the reward function is implemented in `math_scorer.py`:

```python
def compute_score(prompt, prediction, reference):
    """
    Computes the reward score by comparing the model's prediction with the reference answer.
    
    Returns:
        reward (float): 1.0 if correct, 0.0 if incorrect
    """
    if "boxed" not in reference:
        gold_answer = parse("\\boxed{" + str(reference) + "}")
    else:
        gold_answer = parse(reference)
    
    model_answer = parse(get_unnormalized_answer(prediction))
    reward = float(verify(gold_answer, model_answer))
    return reward
```

This reward function:
1. Parses the ground truth answer from the reference (expects LaTeX `\boxed{}` format)
2. Extracts the model's answer from the generated response
3. Uses the `math-verify` library to check symbolic equivalence
4. Returns 1.0 for correct answers, 0.0 for incorrect

This is a **binary sparse reward**: the model only receives feedback on whether the final answer is correct, not on intermediate reasoning steps. This makes RL more challenging but reflects the true evaluation metric.

**Sources:**
- [nanorlhf/nanoverl/reward/scorer/math_scorer.py:11-27]()
- [configs/train_rl.yaml:40-42]()

---

# Page: Complete Training Workflows

# Complete Training Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/one_step.png](assets/one_step.png)
- [nanorlhf/nanosets/io/json_io.py](nanorlhf/nanosets/io/json_io.py)
- [nanorlhf/nanosets/utils.py](nanorlhf/nanosets/utils.py)

</details>



## Purpose and Scope

This page provides an overview of the complete RLHF training pipeline, explaining how all modules compose into end-to-end workflows. It covers the overall pipeline architecture, script organization, data transformations, and common execution patterns that apply to both SFT and RL training phases.

For detailed step-by-step instructions on running the SFT training phase, see [SFT Training Workflow](#8.1). For the RL training phase, see [RL Training Workflow](#8.2). For information about individual training components, see [nanoverl: RLHF Training Framework](#7).

## Pipeline Architecture

The complete RLHF training pipeline consists of two major phases, each with its own data preparation, training, checkpoint merging, and evaluation stages. The pipeline transforms a base pretrained model into an RLHF-trained model through supervised fine-tuning followed by reinforcement learning.

### Pipeline Stages Overview

```mermaid
graph TB
    subgraph Phase1["Phase 1: Supervised Fine-Tuning"]
        SFT_Data["prepare_sft_data.sh<br/>NuminaMath-CoT → .nano"]
        SFT_Train["train_sft.sh<br/>SFTTrainer + SFTWorker<br/>3D Parallelism"]
        SFT_Merge["merge_sft_model.sh<br/>from_parallelized()"]
        SFT_Eval["eval_sft_model.sh<br/>MATH-500 benchmark"]
        
        SFT_Data --> SFT_Train
        SFT_Train --> SFT_Merge
        SFT_Merge --> SFT_Eval
    end
    
    subgraph Phase2["Phase 2: Reinforcement Learning"]
        RL_Data["prepare_rl_data.sh<br/>DeepMath-103K → .nano"]
        RL_Train["train_rl.sh<br/>RLTrainer + ActorCriticRefWorker<br/>+ RolloutWorkerGroup"]
        RL_Merge["merge_rl_model.sh<br/>from_parallelized()"]
        RL_Eval["eval_rl_model.sh<br/>MATH-500 benchmark"]
        
        RL_Data --> RL_Train
        RL_Train --> RL_Merge
        RL_Merge --> RL_Eval
    end
    
    Base["Qwen3-0.6B-base<br/>HuggingFace model"] --> SFT_Train
    SFT_Merge --> RL_Train
    
    RefEval["eval_ref_model.sh<br/>Qwen3-0.6B reference"]
```

**Sources:** [README.md:89-189]()

### Script-to-Code Entity Mapping

Each shell script in the pipeline invokes specific Python classes and functions. Understanding this mapping helps trace execution flow and debug issues.

```mermaid
graph LR
    subgraph Scripts["Shell Scripts (scripts/)"]
        PrepSFT["prepare_sft_data.sh"]
        TrainSFT["train_sft.sh"]
        MergeSFT["merge_sft_model.sh"]
        EvalSFT["eval_sft_model.sh"]
        PrepRL["prepare_rl_data.sh"]
        TrainRL["train_rl.sh"]
        MergeRL["merge_rl_model.sh"]
        EvalRL["eval_rl_model.sh"]
    end
    
    subgraph DataPrep["Data Preparation Code"]
        FromList["Table.from_list()"]
        WriteTable["write_table()"]
        Tokenizer["transformers.AutoTokenizer"]
    end
    
    subgraph Training["Training Code"]
        SFTTrainer["SFTTrainer class"]
        SFTWorker["SFTWorker class"]
        RLTrainer["RLTrainer class"]
        ACRWorker["ActorCriticRefWorker class"]
        RolloutGroup["RolloutWorkerGroup class"]
    end
    
    subgraph Checkpoint["Checkpoint Management"]
        SavePara["save_parallelized()"]
        FromPara["from_parallelized()"]
        Merge["merge_model utility"]
    end
    
    subgraph Eval["Evaluation"]
        MathVerify["math-verify parser"]
        MATH500["MATH-500 dataset"]
    end
    
    PrepSFT --> FromList
    PrepSFT --> WriteTable
    PrepSFT --> Tokenizer
    
    TrainSFT --> SFTTrainer
    SFTTrainer --> SFTWorker
    
    MergeSFT --> FromPara
    MergeSFT --> Merge
    
    EvalSFT --> MathVerify
    EvalSFT --> MATH500
    
    PrepRL --> FromList
    PrepRL --> WriteTable
    
    TrainRL --> RLTrainer
    RLTrainer --> ACRWorker
    RLTrainer --> RolloutGroup
    
    MergeRL --> FromPara
    MergeRL --> Merge
    
    EvalRL --> MathVerify
    EvalRL --> MATH500
```

**Sources:** [README.md:89-189]()

## Prerequisites

Before running the complete training workflows, ensure the following prerequisites are met:

### Hardware Requirements

| Resource | Requirement | Notes |
|----------|-------------|-------|
| GPUs | 8 × H200 or A100 80GB | Required for 3D parallelism experiments |
| Node Configuration | Single node only | Multi-node training not supported |
| GPU Memory | 80GB per GPU | Sufficient for Qwen3-0.6B with 3D parallelism |

### Software Environment

The training workflows require:

1. **Python Environment**: Python 3.10 with conda isolation recommended
2. **PyTorch**: CUDA-enabled PyTorch installation (e.g., cu126)
3. **nanoRLHF Installation**: `pip install -e .` from repository root
4. **HuggingFace Access**: For downloading base models and datasets
5. **Wandb Account** (optional): For training monitoring and visualization

**Sources:** [README.md:14-35]()

### Configuration Files

The workflows use YAML configuration files that control hyperparameters and system settings:

| Configuration File | Purpose | Editable Parameters |
|-------------------|---------|---------------------|
| `configs/train_sft.yaml` | SFT training settings | Batch size, learning rate, parallelism degrees, checkpoint intervals |
| `configs/train_rl.yaml` | RL training settings | PPO parameters, rollout batch size, KL penalty, advantage computation |

Users can modify these files to experiment with different hyperparameters without editing code.

**Sources:** [README.md:103-104](), [README.md:150-151]()

## Data Transformation Pipeline

The training workflows transform data through multiple formats, each optimized for different stages of the pipeline. Understanding these transformations helps debug data-related issues and optimize performance.

### Data Format Evolution

```mermaid
graph LR
    Raw["Raw JSONL<br/>HuggingFace format<br/>messages structure"]
    
    Tokenized["Tokenized Sequences<br/>List[Dict]<br/>input_ids + labels"]
    
    Nano["'.nano' Files<br/>Columnar format<br/>mmap-able<br/>zero-copy"]
    
    Batches["RecordBatch<br/>PyTorch tensors<br/>padded + masked"]
    
    Training["Training Loop<br/>input_ids<br/>attention_mask<br/>position_ids<br/>loss_mask"]
    
    Raw -->|"transformers.AutoTokenizer<br/>apply_chat_template"| Tokenized
    Tokenized -->|"Table.from_list()<br/>write_table()"| Nano
    Nano -->|"load_dataset()<br/>SFTDataset/RLDataset"| Batches
    Batches -->|"DataLoader<br/>collate_fn"| Training
```

**Sources:** [README.md:92-99](), [README.md:137-145]()

### Dataset Statistics

The training pipeline uses specific datasets with carefully chosen sizes:

| Dataset | Source | Split | Size | Purpose |
|---------|--------|-------|------|---------|
| NuminaMath-CoT-Small-Hard-200k | HuggingFace | train | 180,000 samples | SFT training |
| NuminaMath-CoT-Small-Hard-200k | HuggingFace | validation | 1,000 samples | SFT validation |
| DeepMath-103K | HuggingFace | train | ~84,000 samples | RL training (filtered) |
| MATH-500 | HuggingFace | test | 500 samples | Final evaluation |

**Note:** DeepMath-103K is filtered to remove samples with simple yes/no/true/false answers, reducing the dataset from 103K to approximately 84K samples.

**Sources:** [README.md:93-94](), [README.md:138-140]()

## Checkpoint Management

The training workflows produce parallelized checkpoints that must be managed carefully to support distributed training and downstream inference.

### Checkpoint Types and Formats

```mermaid
graph TB
    subgraph Training["During Training"]
        TP0PP0["pytorch_model_tp0_pp0.bin"]
        TP0PP1["pytorch_model_tp0_pp1.bin"]
        TP1PP0["pytorch_model_tp1_pp0.bin"]
        TP1PP1["pytorch_model_tp1_pp1.bin"]
        Config["config.json"]
        
        SavePara["save_parallelized()"] --> TP0PP0
        SavePara --> TP0PP1
        SavePara --> TP1PP0
        SavePara --> TP1PP1
        SavePara --> Config
    end
    
    subgraph Merging["After Merging"]
        Merged["pytorch_model.bin<br/>(single file)"]
        MergedConfig["config.json"]
        
        FromPara["from_parallelized()"] --> Merge["Merge Logic"]
        Merge --> Merged
        Config --> MergedConfig
    end
    
    TP0PP0 --> FromPara
    TP0PP1 --> FromPara
    TP1PP0 --> FromPara
    TP1PP1 --> FromPara
    
    Merged --> Inference["Inference/Evaluation<br/>Standard HF format"]
    Merged --> NextPhase["Next Training Phase<br/>(RL from SFT)"]
```

**Sources:** [README.md:112-119](), [README.md:161-168]()

### Checkpoint Lifecycle

The checkpoint lifecycle follows a standard pattern across both SFT and RL phases:

1. **Training**: `save_parallelized()` saves sharded checkpoints at regular intervals
   - File pattern: `pytorch_model_tp{tp_rank}_pp{pp_rank}.bin`
   - Includes ZeRO-3 optimizer states when applicable
   - Saves to `$CHECKPOINT_PATH/step_$STEP/`

2. **Merging**: `from_parallelized()` and merge utilities combine shards
   - Reconstructs full model weights from tensor/pipeline parallel shards
   - Output: `$CHECKPOINT_PATH/step_$STEP/merged/`
   - Compatible with standard HuggingFace format

3. **Usage**: Merged checkpoints can be loaded for:
   - Evaluation scripts (MATH-500 benchmark)
   - Next training phase initialization (SFT → RL)
   - Standard inference via HuggingFace transformers

**Sources:** [README.md:112-168]()

## Performance Expectations

The training workflows produce specific performance improvements that can be used to validate correct execution.

### Benchmark Results

The following table shows expected MATH-500 scores at different stages:

| Stage | Checkpoint | MATH-500 Score | Notes |
|-------|-----------|----------------|-------|
| SFT | step 500 | 40.8% | Early SFT checkpoint |
| SFT | step 1000 | 39.4% | Mid SFT training |
| SFT | step 1500 | 41.2% | Late SFT training |
| SFT | step 2000 | 43.4% | Best SFT checkpoint (used for RL init) |
| SFT | step 2109 | 41.8% | Final SFT checkpoint |
| RL | step 50 | 40.8% | Early RL checkpoint |
| RL | step 100 | 43.8% | Mid RL training |
| RL | step 150 | 46.6% | Best RL checkpoint |
| RL | step 200 | 43.8% | Final RL checkpoint |
| Reference | Qwen3-0.6B | 49.8% | Non-thinking baseline |

**Sources:** [README.md:125-131](), [README.md:175-181]()

### Training Characteristics

The training exhibits specific patterns:

- **SFT Phase**: Scores range from 39-43%, with best performance around step 2000
- **RL Phase**: Scores improve from 40.8% to peak at 46.6% (step 150)
- **Gap to Reference**: Final RL model (46.6%) remains below reference (49.8%)
- **One-step Off-policy**: RL training uses asynchronous generation for efficiency

The gap between the RL-trained model and reference indicates the educational nature of this implementation, prioritizing clarity over state-of-the-art performance.

**Sources:** [README.md:148-155](), [README.md:175-189]()

## Common Execution Patterns

Both SFT and RL workflows follow similar execution patterns that leverage the modular architecture.

### Distributed Execution Pattern

```mermaid
sequenceDiagram
    participant Script as "Shell Script"
    participant Config as "YAML Config"
    participant Trainer as "SFTTrainer/RLTrainer"
    participant Ray as "nanoray.Session"
    participant Worker as "Remote Workers"
    participant Checkpoint as "Checkpoint Dir"
    
    Script->>Config: Load configuration
    Script->>Trainer: Initialize with config
    Trainer->>Ray: nanoray.init(NodeConfig)
    Trainer->>Ray: Create PlacementGroup
    Ray->>Worker: Spawn remote actors
    Worker->>Worker: Initialize 3D parallelism
    
    loop Training Loop
        Trainer->>Worker: Submit training tasks
        Worker->>Worker: Forward/backward passes
        Worker->>Checkpoint: save_parallelized(step)
    end
    
    Trainer->>Ray: Shutdown workers
    Script->>Checkpoint: Trigger merge script
```

**Sources:** README.md and overall system architecture

### Error Handling and Monitoring

The workflows include several mechanisms for monitoring and debugging:

1. **Wandb Integration**: Real-time training metrics visualization
   - Loss curves, learning rate schedules
   - Validation scores, KL divergence (RL)
   - Advantage statistics, reward distributions (RL)

2. **Checkpoint Intervals**: Regular checkpoint saving allows recovery
   - Default: Every N steps (configurable in YAML)
   - Enables resuming from failures
   - Facilitates checkpoint selection based on validation

3. **Validation Splits**: Regular evaluation on held-out data
   - SFT: 1,000 samples from NuminaMath-CoT
   - RL: MATH-500 samples
   - Tracks overfitting and convergence

**Sources:** [README.md:104-106](), [README.md:151-155]()

## Next Steps

After understanding the overall pipeline architecture, proceed to the detailed workflow guides:

- [SFT Training Workflow](#8.1): Complete walkthrough of supervised fine-tuning
- [RL Training Workflow](#8.2): Complete walkthrough of reinforcement learning with PPO

For understanding individual components in depth, refer to the module-specific documentation:

- [nanoverl: RLHF Training Framework](#7): SFT and RL training infrastructure
- [nanovllm: High-Performance Inference Engine](#6): Rollout generation for RL
- [nanotron: 3D Parallelism Engine](#4): Model parallelization
- [nanosets: Zero-Copy Data Handling](#2): Data preparation and loading

---

# Page: SFT Training Workflow

# SFT Training Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/one_step.png](assets/one_step.png)
- [configs/train_sft.yaml](configs/train_sft.yaml)
- [data/NuminaMath-CoT-Small-Hard-200k/preprocessed/valid.nano](data/NuminaMath-CoT-Small-Hard-200k/preprocessed/valid.nano)
- [nanorlhf/nanosets/io/json_io.py](nanorlhf/nanosets/io/json_io.py)
- [nanorlhf/nanosets/utils.py](nanorlhf/nanosets/utils.py)
- [nanorlhf/nanoverl/dataset/sft_dataset.py](nanorlhf/nanoverl/dataset/sft_dataset.py)
- [scripts/prepare_sft_dataset.sh](scripts/prepare_sft_dataset.sh)

</details>



This document provides a complete walkthrough of the Supervised Fine-Tuning (SFT) training workflow in nanoRLHF, covering data preparation, distributed training, checkpoint management, and evaluation. This is the first phase of the RLHF pipeline, preparing a base model for subsequent reinforcement learning. For the RL training phase, see [RL Training Workflow](#8.2). For implementation details of the training infrastructure, see [Supervised Fine-Tuning (SFT)](#7.2).

## Workflow Overview

The SFT training workflow consists of four sequential stages that transform a base language model into a supervised fine-tuned model specialized for mathematical reasoning:

**SFT Training Pipeline**

```mermaid
graph LR
    Raw["Raw JSONL Files<br/>NuminaMath-CoT-Small-Hard-200k<br/>train-0000.jsonl ... train-0005.jsonl<br/>valid.jsonl"]
    
    Prep["prepare_sft_dataset.sh<br/>nanorlhf.nanoverl.dataset.prepare_dataset"]
    
    Nano["Preprocessed .nano Files<br/>train.nano (180k samples)<br/>valid.nano (1k samples)"]
    
    Train["train_sft.sh<br/>SFTTrainer<br/>SFTWorker"]
    
    Ckpt["Parallelized Checkpoints<br/>pytorch_model_tp0_pp0.bin<br/>pytorch_model_tp1_pp1.bin<br/>..."]
    
    Merge["merge_sft_model.sh<br/>nanotron.merge_model"]
    
    Merged["Merged Checkpoint<br/>pytorch_model.bin<br/>config.json"]
    
    Eval["eval_sft_model.sh<br/>MATH-500 Evaluation"]
    
    Score["Accuracy Score<br/>40-43%"]
    
    Raw -->|1. Data Prep| Prep
    Prep --> Nano
    Nano -->|2. Training| Train
    Train --> Ckpt
    Ckpt -->|3. Merge| Merge
    Merge --> Merged
    Merged -->|4. Evaluation| Eval
    Eval --> Score
```

Sources: [README.md:92-135](), [configs/train_sft.yaml:1-41](), [scripts/prepare_sft_dataset.sh:1-63]()

| Stage | Script | Input | Output | Purpose |
|-------|--------|-------|--------|---------|
| Data Preparation | `prepare_sft_data.sh` | Raw JSONL files | `.nano` format datasets | Tokenize and format data for training |
| Training | `train_sft.sh` | `.nano` datasets, base model | Parallelized checkpoints | Fine-tune model with 3D parallelism |
| Checkpoint Merging | `merge_sft_model.sh` | Parallelized checkpoints | Single merged checkpoint | Consolidate distributed model shards |
| Evaluation | `eval_sft_model.sh` | Merged checkpoint | Accuracy metrics | Measure performance on MATH-500 |

## Stage 1: Data Preparation

The data preparation stage converts raw conversational data in JSONL format into tokenized, packed sequences stored in the efficient `.nano` format.

### Input Data Format

The raw dataset consists of conversational exchanges in JSONL format where each line represents a single training example:

```json
{
  "messages": [
    {"role": "system", "content": "..."},
    {"role": "user", "content": "problem text"},
    {"role": "assistant", "content": "solution"}
  ]
}
```

The NuminaMath-CoT-Small-Hard-200k dataset is split into multiple files to avoid size limits:
- Training: 6 files (`train-0000-of-0005.jsonl` through `train-0005-of-0005.jsonl`), 30k samples each
- Validation: 1 file (`valid.jsonl`), 1k samples

Sources: [scripts/prepare_sft_dataset.sh:3-15](), [README.md:93-95]()

### Preprocessing Script

**Data Preprocessing Flow**

```mermaid
graph TB
    Input["Raw JSONL Files<br/>train-0000.jsonl ... train-0005.jsonl"]
    
    Module["nanorlhf.nanoverl.dataset.prepare_dataset<br/>--files (comma-separated)<br/>--tokenizer_name_or_path<br/>--formatting_prompt<br/>--max_length=8192"]
    
    Tokenizer["Qwen/Qwen3-0.6B Tokenizer<br/>AutoTokenizer.from_pretrained"]
    
    Prompt["Formatting Prompt<br/>./data/math_prompt.json<br/>system/user/assistant template"]
    
    Process["Processing<br/>• Apply chat template<br/>• Tokenize with truncation<br/>• Generate loss_mask<br/>• Pack sequences<br/>• Batch size: 256"]
    
    Table["Table.from_list<br/>RecordBatch creation<br/>columns: input_ids, loss_mask"]
    
    Output["Output .nano File<br/>write_table<br/>train.nano / valid.nano"]
    
    Input --> Module
    Module --> Tokenizer
    Module --> Prompt
    Tokenizer --> Process
    Prompt --> Process
    Process --> Table
    Table --> Output
```

Sources: [scripts/prepare_sft_dataset.sh:32-46]()

The preprocessing script [scripts/prepare_sft_dataset.sh:32-63]() invokes the `prepare_dataset` module with the following key parameters:

**Configuration Parameters**

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `--files` | Multiple JSONL files (comma-separated) | Input training/validation data |
| `--output_path` | `./data/.../train.nano` | Output path for preprocessed data |
| `--tokenizer_name_or_path` | `Qwen/Qwen3-0.6B` | Tokenizer for text conversion |
| `--formatting_prompt` | `./data/math_prompt.json` | Chat template for formatting |
| `--max_length` | `8192` | Maximum sequence length (truncation) |
| `--training_type` | `sft` | Training mode (vs. RL) |
| `--messages_key` | `messages` | JSON key for conversation data |
| `--batch_size` | `256` | Batch size for processing |
| `--num_workers` | `32` | Parallel workers for preprocessing |
| `--mp_chunksize` | `512` | Multiprocessing chunk size |

Sources: [scripts/prepare_sft_dataset.sh:17-29]()

### Output Format

The preprocessing produces `.nano` files, which are zero-copy columnar datasets. Each dataset contains:

- **`input_ids`**: Tokenized input sequences (list of int64)
- **`loss_mask`**: Binary mask indicating which tokens to compute loss on (list of int64)
- Organized as `RecordBatch` structures with columnar storage
- Memory-mapped for efficient loading during training

The `SFTDataset` class [nanorlhf/nanoverl/dataset/sft_dataset.py:6-37]() loads these files:

```python
class SFTDataset(Dataset):
    def __init__(self, file_path: str):
        self.dataset = load_dataset(file_path)  # loads .nano file
```

When accessed, it returns packed sequences with position encodings and sequence boundaries for variable-length attention:

```python
{
    "input_ids": [...],
    "loss_mask": [...],
    "position_ids": [0, 1, 2, ...],  # position within each sequence
    "cu_seq_lens_q": [0, len1, len1+len2, ...],  # cumulative sequence lengths
    "cu_seq_lens_k": [0, len1, len1+len2, ...]
}
```

Sources: [nanorlhf/nanoverl/dataset/sft_dataset.py:1-38](), [nanorlhf/nanosets/io/json_io.py:149-181]()

## Stage 2: Training Configuration and Execution

The training stage uses distributed 3D parallelism (Tensor Parallel, Pipeline Parallel, Data Parallel) to fine-tune the base model across 8 GPUs.

### Training Configuration

The configuration is specified in [configs/train_sft.yaml:1-41]():

**Data Configuration**

```yaml
data:
  train_batch_size: 256              # Global batch size
  valid_batch_size: 256
  train_micro_batch_size_per_gpu: 32 # Per-GPU batch size
  valid_micro_batch_size_per_gpu: 32
  train_data: ./data/NuminaMath-CoT-Small-Hard-200k/preprocessed/train.nano
  valid_data: ./data/NuminaMath-CoT-Small-Hard-200k/preprocessed/valid.nano
  num_workers: 8                     # DataLoader workers
```

**Model Configuration**

```yaml
model:
  model_name_or_path: Qwen/Qwen3-0.6B-base
  tokenizer_name_or_path: Qwen/Qwen3-0.6B
  tensor_parallel_size: 2            # TP degree
  pipeline_parallel_size: 2          # PP degree
  data_parallel_size: 2              # DP degree
  zero_stage: 1                      # ZeRO optimizer stage
  host: 127.0.0.1
  port: 23333
  backend: nccl                      # GPU communication
  seed: 42
  gradient_checkpointing_enable: true
```

**Optimizer Configuration**

```yaml
optim:
  lr: 1e-5                          # Learning rate
  min_lr: 1e-6                      # Minimum LR for scheduler
  lr_warmup_steps_ratio: 0.1        # Warmup ratio
  lr_scheduler: cosine              # Cosine annealing
  beta1: 0.9
  beta2: 0.95
  clip_grad: 1.0                    # Gradient clipping
  weight_decay: 1e-3
```

**Training Configuration**

```yaml
training:
  default_local_dir: ./checkpoints
  project_name: math
  experiment_name: sft
  total_epochs: 3
  wandb: true                       # Enable W&B logging
  seed: 42
  save_freq: 500                    # Save checkpoint every 500 steps
  test_freq: 500                    # Validation every 500 steps
```

Sources: [configs/train_sft.yaml:1-41]()

### Distributed Training Architecture

**SFT Distributed Training Setup**

```mermaid
graph TB
    subgraph Driver["Driver Process"]
        Trainer["SFTTrainer<br/>• Load config<br/>• Create placement groups<br/>• Spawn workers<br/>• Orchestrate training loop"]
        
        DataLoader["DataLoader<br/>SFTDataset<br/>batch_size=256<br/>num_workers=8"]
        
        Session["nanoray.Session<br/>• Worker management<br/>• RPC communication"]
    end
    
    subgraph PG1["PlacementGroup 1: SFTWorker 0"]
        Worker0["SFTWorker (remote actor)<br/>• Model parallelism setup<br/>• Training step execution"]
        
        subgraph MPU0["Model Parallel Unit"]
            TP0["Tensor Parallel<br/>rank 0/1"]
            PP0["Pipeline Parallel<br/>stage 0/1"]
            DP0["Data Parallel<br/>ZeRO-1"]
        end
        
        Worker0 --> TP0
        Worker0 --> PP0
        Worker0 --> DP0
    end
    
    subgraph PG2["PlacementGroup 2: SFTWorker 1"]
        Worker1["SFTWorker (remote actor)<br/>• Model parallelism setup<br/>• Training step execution"]
        
        subgraph MPU1["Model Parallel Unit"]
            TP1["Tensor Parallel<br/>rank 0/1"]
            PP1["Pipeline Parallel<br/>stage 0/1"]
            DP1["Data Parallel<br/>ZeRO-1"]
        end
        
        Worker1 --> TP1
        Worker1 --> PP1
        Worker1 --> DP1
    end
    
    NCCL["NCCL Communication<br/>• Within MPU: tensor/pipeline/data parallel<br/>• Cross-GPUs: all-reduce, all-gather"]
    
    Trainer --> DataLoader
    Trainer --> Session
    Session -->|RPC: train_step| Worker0
    Session -->|RPC: train_step| Worker1
    
    TP0 -.-> NCCL
    PP0 -.-> NCCL
    DP0 -.-> NCCL
    TP1 -.-> NCCL
    PP1 -.-> NCCL
    DP1 -.-> NCCL
```

Sources: [configs/train_sft.yaml:10-21](), [README.md:102-109]()

The training uses 8 GPUs total organized as:
- **2 Tensor Parallel (TP)**: Each layer's weights split across 2 GPUs
- **2 Pipeline Parallel (PP)**: Model layers split into 2 stages
- **2 Data Parallel (DP)**: 2 independent replicas process different data
- Total: 2 × 2 × 2 = 8 GPUs

Each `SFTWorker` (created via `@nanoray.remote`) manages one model replica with 3D parallelism (4 GPUs per worker × 2 workers = 8 GPUs).

### Training Loop Execution

**Single Training Iteration**

```mermaid
sequenceDiagram
    participant Driver as SFTTrainer<br/>(driver)
    participant Ray as nanoray.Session
    participant Worker as SFTWorker<br/>(remote actor)
    participant MPU as Model Parallel Unit<br/>(TP+PP+DP)
    participant Dataset as SFTDataset
    
    Note over Driver,Dataset: Training Step
    
    Driver->>Dataset: Load batch
    Dataset-->>Driver: {input_ids, loss_mask, position_ids, cu_seq_lens}
    
    Driver->>Ray: train_step.remote(batch)
    Ray->>Worker: RPC call
    
    Worker->>MPU: Forward pass
    Note over MPU: • TP: split computation<br/>• PP: forward through stages<br/>• Gradient checkpointing
    MPU-->>Worker: logits
    
    Worker->>Worker: Compute loss<br/>• Masked cross-entropy<br/>• Only on loss_mask=1 tokens
    
    Worker->>MPU: Backward pass
    Note over MPU: • Gradient computation<br/>• DP: gradient all-reduce<br/>• ZeRO-1: optimizer state partition
    
    Worker->>Worker: Optimizer step<br/>• Gradient clipping<br/>• Weight update<br/>• LR scheduling
    
    Worker-->>Ray: loss, metrics
    Ray-->>Driver: loss, metrics
    
    opt Every save_freq steps
        Driver->>Ray: save_checkpoint.remote(step)
        Ray->>Worker: Save model shards
        Worker->>Worker: save_parallelized<br/>pytorch_model_tpX_ppY.bin
    end
    
    opt Every test_freq steps
        Driver->>Ray: validate.remote()
        Ray->>Worker: Validation loop
        Worker-->>Driver: validation_loss
    end
```

Sources: [configs/train_sft.yaml:33-41](), [nanorlhf/nanoverl/dataset/sft_dataset.py:13-37]()

Key operations in each training step:

1. **Data Loading**: `SFTDataset.__getitem__` returns packed sequences with variable-length attention metadata
2. **Forward Pass**: 
   - Tensor parallel: computation split across TP ranks
   - Pipeline parallel: forward through PP stages sequentially
   - Flash attention with variable-length support (using `cu_seq_lens`)
3. **Loss Computation**: Cross-entropy loss masked by `loss_mask` (excludes prompt tokens, only trains on completion)
4. **Backward Pass**:
   - Gradient computation through parallelized model
   - Data parallel: gradient all-reduce across DP ranks
   - ZeRO-1: optimizer states partitioned across DP ranks
5. **Optimizer Step**: 
   - Gradient clipping (max_norm=1.0)
   - AdamW update with cosine annealing
   - Learning rate warmup (10% of steps)

### Checkpoint Format

During training, checkpoints are saved in parallelized format every 500 steps:

```
./checkpoints/math_sft/
├── step_500/
│   ├── pytorch_model_tp0_pp0.bin  # TP rank 0, PP stage 0
│   ├── pytorch_model_tp1_pp0.bin  # TP rank 1, PP stage 0
│   ├── pytorch_model_tp0_pp1.bin  # TP rank 0, PP stage 1
│   ├── pytorch_model_tp1_pp1.bin  # TP rank 1, PP stage 1
│   ├── optimizer_tp0_pp0.bin      # ZeRO-1 optimizer states
│   ├── optimizer_tp1_pp0.bin
│   ├── optimizer_tp0_pp1.bin
│   ├── optimizer_tp1_pp1.bin
│   └── config.json                # Model configuration
├── step_1000/
│   └── ...
```

Each shard contains a subset of model parameters based on the parallelism strategy. The shards must be merged for inference.

Sources: [configs/train_sft.yaml:34-40]()

## Stage 3: Checkpoint Merging

After training, the parallelized checkpoints must be merged into a single, inference-ready checkpoint.

### Merging Process

**Checkpoint Merging Flow**

```mermaid
graph LR
    Shards["Parallelized Checkpoints<br/>pytorch_model_tp0_pp0.bin<br/>pytorch_model_tp1_pp0.bin<br/>pytorch_model_tp0_pp1.bin<br/>pytorch_model_tp1_pp1.bin"]
    
    Script["merge_sft_model.sh<br/>nanotron.merge_model<br/>--checkpoint_dir<br/>--step"]
    
    Gather["Gather Shards<br/>• Load all TP/PP shards<br/>• Reconstruct full tensors<br/>• TP: concatenate along partition dim<br/>• PP: concatenate layers"]
    
    Merged["Merged Checkpoint<br/>pytorch_model.bin<br/>config.json<br/>tokenizer files"]
    
    Shards --> Script
    Script --> Gather
    Gather --> Merged
```

Sources: [README.md:112-119]()

The merge script:

```bash
bash ./scripts/merge_sft_model.sh $STEP
```

Where `$STEP` is the checkpoint step number (e.g., 500, 1000, 2000). The script:

1. Locates the parallelized checkpoint directory: `./checkpoints/math_sft/step_$STEP/`
2. Invokes `nanotron.merge_model` utility
3. Loads all TP and PP shards
4. Reconstructs the full model:
   - **Tensor Parallel**: Concatenates weight shards along the split dimension (e.g., for linear layers, concatenate along output dimension)
   - **Pipeline Parallel**: Concatenates layers from different stages in order
5. Saves merged checkpoint to: `./checkpoints/math_sft/step_$STEP/merged/`

The merged checkpoint can be loaded with standard `transformers.AutoModelForCausalLM.from_pretrained()`.

Sources: [README.md:112-119]()

## Stage 4: Evaluation

The final stage evaluates the merged model on the MATH-500 benchmark to measure mathematical reasoning capability.

### Evaluation Setup

**Evaluation Flow**

```mermaid
graph TB
    Model["Merged SFT Model<br/>./checkpoints/.../step_XXXX/merged/<br/>pytorch_model.bin"]
    
    Script["eval_sft_model.sh<br/>--model_path<br/>--dataset MATH-500"]
    
    Dataset["MATH-500 Dataset<br/>500 math problems<br/>from MATH benchmark"]
    
    Inference["Model Inference<br/>• Load with transformers<br/>• Generate solutions<br/>• Temperature sampling"]
    
    Verify["Math-Verify<br/>• Parse model output<br/>• Extract answer<br/>• Compare with ground truth"]
    
    Score["Accuracy Score<br/>% correct out of 500"]
    
    Model --> Script
    Dataset --> Script
    Script --> Inference
    Inference --> Verify
    Verify --> Score
```

Sources: [README.md:121-135]()

The evaluation script loads the merged checkpoint and performs inference on 500 mathematical problems from the MATH dataset. The Math-Verify library is used to:
1. Parse the model's generated text
2. Extract the final numerical or symbolic answer
3. Compare against the ground truth answer
4. Report accuracy percentage

### Expected Results

Training progression with evaluation scores at different checkpoints:

| Checkpoint Step | MATH-500 Accuracy | Notes |
|----------------|-------------------|-------|
| 500  | 40.8% | Early training |
| 1000 | 39.4% | |
| 1500 | 41.2% | |
| 2000 | 43.4% | **Best checkpoint** |
| 2109 | 41.8% | Final (end of epoch 3) |

The best checkpoint (step 2000) achieves 43.4% accuracy on MATH-500. This model serves as the initial policy for the subsequent RL training phase, which further improves performance to 43-47%.

For comparison, the base Qwen3-0.6B model (non-thinking) achieves 49.8% on the same benchmark, indicating that the SFT model has room for improvement through RL fine-tuning.

Sources: [README.md:121-135]()

### Running Evaluation

To evaluate a specific checkpoint:

```bash
bash ./scripts/eval_sft_model.sh $STEP
```

This script:
1. Locates the merged checkpoint at `./checkpoints/math_sft/step_$STEP/merged/`
2. Loads the model with `transformers.AutoModelForCausalLM.from_pretrained()`
3. Loads the MATH-500 dataset from Hugging Face
4. For each problem:
   - Formats the prompt using the same chat template as training
   - Generates a solution (with temperature sampling)
   - Parses and verifies the answer
5. Reports overall accuracy

The evaluation typically takes several minutes depending on generation parameters and GPU availability.

Sources: [README.md:121-135]()

## Summary

The SFT training workflow transforms a base language model into a supervised fine-tuned model through four stages:

1. **Data Preparation**: Converts raw JSONL conversations to tokenized `.nano` format with 180k training and 1k validation samples
2. **Training**: Distributed training with 3D parallelism (TP=2, PP=2, DP=2) across 8 GPUs for 3 epochs
3. **Checkpoint Merging**: Consolidates parallelized model shards into a single inference-ready checkpoint
4. **Evaluation**: Measures MATH-500 accuracy, achieving ~43% at the best checkpoint

The resulting SFT model serves as the initial policy for the RL training phase, where PPO optimization further improves mathematical reasoning performance.

Sources: [README.md:92-135](), [configs/train_sft.yaml:1-41]()

---

# Page: RL Training Workflow

# RL Training Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/one_step.png](assets/one_step.png)
- [configs/train_rl.yaml](configs/train_rl.yaml)
- [nanorlhf/nanosets/io/json_io.py](nanorlhf/nanosets/io/json_io.py)
- [nanorlhf/nanosets/utils.py](nanorlhf/nanosets/utils.py)
- [nanorlhf/nanoverl/configs/rl_config.py](nanorlhf/nanoverl/configs/rl_config.py)
- [nanorlhf/nanoverl/reward/scorer/math_scorer.py](nanorlhf/nanoverl/reward/scorer/math_scorer.py)
- [nanorlhf/nanoverl/trainer/base_trainer.py](nanorlhf/nanoverl/trainer/base_trainer.py)
- [nanorlhf/nanoverl/trainer/worker/actor_critic_ref_worker.py](nanorlhf/nanoverl/trainer/worker/actor_critic_ref_worker.py)
- [nanorlhf/nanoverl/trainer/worker_group/actor_critic_ref_worker_group.py](nanorlhf/nanoverl/trainer/worker_group/actor_critic_ref_worker_group.py)
- [nanorlhf/nanoverl/trainer/worker_group/rollout_worker_group.py](nanorlhf/nanoverl/trainer/worker_group/rollout_worker_group.py)

</details>



## Purpose and Scope

This page describes the complete reinforcement learning (RL) training workflow in nanoRLHF, from data preparation through model evaluation. The workflow implements PPO (Proximal Policy Optimization) with one-step off-policy asynchronous RL, training a policy initialized from a supervised fine-tuned model. This page covers the practical steps to execute RL training and the key systems involved in the process.

For details about the SFT pre-training phase that produces the initial policy, see [SFT Training Workflow](#8.1). For implementation details of the PPO algorithm, actor-critic architecture, and rollout generation, see [Reinforcement Learning with PPO](#7.3) and [RL Training Deep Dive](#7.4).

---

## Overview

The RL training workflow consists of four main phases executed sequentially via shell scripts:

| Phase | Script | Purpose | Output |
|-------|--------|---------|--------|
| Data Preparation | `prepare_rl_data.sh` | Tokenize DeepMath-103K dataset into `.nano` format | `train.nano`, `valid.nano` |
| Training | `train_rl.sh` | Execute PPO training with async rollout generation | Parallelized checkpoints |
| Checkpoint Merging | `merge_rl_model.sh` | Convert parallelized model to single checkpoint | Merged model files |
| Evaluation | `eval_rl_model.sh` | Evaluate on MATH-500 dataset | Accuracy metrics |

The training process uses an actor-critic architecture with a frozen reference model, generates rollouts via `nanovllm`, computes rewards using math verification, and updates the policy and value networks using PPO.

**Sources:** [README.md:137-189]()

---

## Data Preparation

### Dataset Selection

RL training uses the [DeepMath-103K](https://huggingface.co/datasets/zwhe99/DeepMath-103K) dataset, filtered to approximately 84k samples by removing problems with boolean answers ('yes', 'no', 'true', 'false'). Validation uses the [MATH-500](https://huggingface.co/datasets/HuggingFaceH4/MATH-500) dataset.

### Preparation Script

```bash
bash ./scripts/prepare_rl_data.sh
```

This script tokenizes the dataset and saves it in `.nano` format (nanosets' zero-copy IPC format). The tokenization process uses the same tokenizer as the SFT model (`Qwen3-0.6B`), converting each problem into a prompt-only sequence (responses are generated during training).

### Data Format

The prepared dataset contains:
- `input_ids`: Token IDs for problem prompts
- `position_ids`: Position indices for each token
- `loss_mask`: Marks response tokens (all zeros for prompts, filled during rollout)
- `reward_model`: Ground truth answer for reward computation

**Sources:** [README.md:137-145](), [nanorlhf/nanosets/io/json_io.py:184-219]()

---

## Configuration

### Configuration File Structure

RL training is configured via `configs/train_rl.yaml`, which defines six configuration groups:

```mermaid
graph TB
    RLConfig["RLConfig"]
    
    RLConfig --> DataConfig["DataConfig<br/>batch sizes, data paths"]
    RLConfig --> ActorConfig["ModelConfig (actor)<br/>model path, parallelism"]
    RLConfig --> RolloutConfig["RolloutConfig<br/>inference settings"]
    RLConfig --> RewardConfig["RewardConfig<br/>reward function"]
    RLConfig --> OptimConfig["OptimConfig<br/>learning rate, scheduler"]
    RLConfig --> AlgorithmConfig["AlgorithmConfig<br/>PPO hyperparameters"]
    RLConfig --> TrainingConfig["TrainingConfig<br/>logging, checkpointing"]
    
    DataConfig --> train_batch_size["train_batch_size: 256"]
    DataConfig --> ppo_mini_batch["ppo_mini_batch_size_per_gpu: 32"]
    DataConfig --> ppo_micro_batch["ppo_micro_batch_size_per_gpu: 4"]
    DataConfig --> ppo_epochs["ppo_epochs: 1"]
    
    ActorConfig --> model_path["model_name_or_path"]
    ActorConfig --> tp["tensor_parallel_size: 2"]
    ActorConfig --> pp["pipeline_parallel_size: 2"]
    ActorConfig --> dp["data_parallel_size: 1"]
    
    RolloutConfig --> max_tokens["max_num_batched_tokens: 65536"]
    RolloutConfig --> max_seqs["max_num_seqs: 1024"]
    RolloutConfig --> temp["temperature: 0.7"]
    
    AlgorithmConfig --> gamma["gamma: 1.0"]
    AlgorithmConfig --> lam["lam: 1.0"]
    AlgorithmConfig --> clip["clip_ratio_high: 0.2"]
```

**Sources:** [configs/train_rl.yaml:1-73](), [nanorlhf/nanoverl/configs/rl_config.py:1-205]()

### Key Configuration Parameters

#### Batch Size Hierarchy

```
train_batch_size (256)
  └─ per data_parallel_rank → 256 sequences
       └─ split into mini_batches (ppo_mini_batch_size_per_gpu: 32)
            └─ split into micro_batches (ppo_micro_batch_size_per_gpu: 4)
```

The hierarchy enables gradient accumulation and memory-efficient training. Validation ensures divisibility at each level to prevent silent data loss.

**Sources:** [nanorlhf/nanoverl/configs/rl_config.py:126-164]()

#### Actor Model Configuration

- **Model Path**: `./checkpoints/math/sft/step_2000/merged` - uses SFT model at step 2000 as initial policy
- **3D Parallelism**: TP=2, PP=2, DP=1 (8 total GPUs for actor/critic/reference)
- **ZeRO Stage**: 0 (no optimizer state sharding)
- **Gradient Checkpointing**: Enabled to reduce memory usage

**Sources:** [configs/train_rl.yaml:11-22]()

#### Rollout Configuration

- **Tensor Parallel**: Must match actor TP (2) for efficient parameter synchronization
- **Data Parallel**: 2 (divides batch across 2 rollout groups)
- **Total Rollout GPUs**: 4 (2 TP × 2 DP)
- **Max Tokens**: 65536 batched tokens for continuous batching
- **Temperature**: 0.7 (exploration-exploitation balance for 0.6B model)

**Sources:** [configs/train_rl.yaml:24-38](), [nanorlhf/nanoverl/configs/rl_config.py:117-124]()

#### PPO Algorithm Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `gamma` | 1.0 | Discount factor (no discounting for episodic tasks) |
| `lam` | 1.0 | GAE lambda for advantage estimation |
| `clip_ratio_high/low` | 0.2 | PPO clipping range [0.8, 1.2] |
| `clip_ratio_value` | 0.2 | Value function clipping |
| `kl_loss_coef` | 0.01 | KL divergence penalty coefficient |
| `vf_loss_coef` | 0.1 | Value function loss weight |

**Sources:** [configs/train_rl.yaml:54-62]()

---

## Training Components

### Component Architecture

```mermaid
graph TB
    subgraph "Driver Process"
        RLTrainer["RLTrainer<br/>(main orchestrator)"]
        BaseTrainer["BaseTrainer<br/>(logging, wandb)"]
        RLTrainer --> BaseTrainer
    end
    
    subgraph "Actor-Critic Workers (8 GPUs)"
        ACRWorkerGroup["ActorCriticRefWorkerGroup"]
        ACRWorker0["ActorCriticRefWorker[0]<br/>@nanoray.remote"]
        ACRWorker1["ActorCriticRefWorker[1]<br/>@nanoray.remote"]
        ACRWorkerN["ActorCriticRefWorker[7]<br/>@nanoray.remote"]
        
        ACRWorkerGroup --> ACRWorker0
        ACRWorkerGroup --> ACRWorker1
        ACRWorkerGroup --> ACRWorkerN
        
        subgraph "Inside Each ACRWorker"
            Actor["self.actor<br/>TensorParallel ><br/>PipelineParallel ><br/>DataParallel"]
            Critic["self.critic<br/>TensorParallel ><br/>PipelineParallel ><br/>DataParallel"]
            Ref["self.ref<br/>(frozen)"]
            ActorOpt["self.actor_optimizer"]
            CriticOpt["self.critic_optimizer"]
            ExpBuffer["self.experience_buffer<br/>deque(maxlen=2)"]
        end
    end
    
    subgraph "Rollout Workers (4 GPUs)"
        RolloutWorkerGroup["RolloutWorkerGroup"]
        RolloutWorker00["ModelRunner[0][0]<br/>@nanoray.remote"]
        RolloutWorker01["ModelRunner[0][1]<br/>@nanoray.remote"]
        RolloutWorker10["ModelRunner[1][0]<br/>@nanoray.remote"]
        RolloutWorker11["ModelRunner[1][1]<br/>@nanoray.remote"]
        
        RolloutWorkerGroup --> RolloutWorker00
        RolloutWorkerGroup --> RolloutWorker01
        RolloutWorkerGroup --> RolloutWorker10
        RolloutWorkerGroup --> RolloutWorker11
        
        Scheduler0["Scheduler[0]"]
        Scheduler1["Scheduler[1]"]
        RolloutWorkerGroup --> Scheduler0
        RolloutWorkerGroup --> Scheduler1
    end
    
    subgraph "Reward System"
        RewardManager["RewardManager"]
        MathScorer["compute_score()<br/>math_verify.verify()"]
        RewardManager --> MathScorer
    end
    
    RLTrainer --> ACRWorkerGroup
    RLTrainer --> RolloutWorkerGroup
    RLTrainer --> RewardManager
```

**Sources:** [nanorlhf/nanoverl/trainer/base_trainer.py:8-44](), [nanorlhf/nanoverl/trainer/worker/actor_critic_ref_worker.py:122-154](), [nanorlhf/nanoverl/trainer/worker_group/actor_critic_ref_worker_group.py:6-36](), [nanorlhf/nanoverl/trainer/worker_group/rollout_worker_group.py:12-49]()

### ActorCriticRefWorker

Each `ActorCriticRefWorker` manages three models with 3D parallelism:

```python
# Simplified initialization flow
@nanoray.remote
class ActorCriticRefWorker:
    def __init__(self, config, rank, total_steps):
        # Initialize MPU for distributed training
        self.mpu = MPU(rank, world_size, ...)
        
        # Load and parallelize actor
        self.actor = AutoModelForCausalLM.from_pretrained(...)
        self.actor = TensorParallel(self.actor, mpu=self.mpu)
        self.actor = PipelineParallel(self.actor, mpu=self.mpu)
        self.actor = DataParallel(self.actor, mpu=self.mpu)
        
        # Load frozen reference model
        self.ref = AutoModelForCausalLM.from_pretrained(...)
        self.ref.eval()
        for p in self.ref.parameters():
            p.requires_grad_(False)
        
        # Load critic (value network)
        self.critic = AutoModelForTokenClassification.from_pretrained(
            ..., num_labels=1
        )
        
        # Experience buffer for one-step off-policy
        self.experience_buffer = deque(maxlen=2)
```

Key methods:
- `make_experience()`: Generate experience from rollout results and rewards
- `step()`: Perform PPO update on buffered experience
- `sync_actor_to_rollout()`: Copy actor parameters to rollout workers
- `save_parallelized()`: Save checkpoint in parallelized format

**Sources:** [nanorlhf/nanoverl/trainer/worker/actor_critic_ref_worker.py:122-154](), [nanorlhf/nanoverl/trainer/worker/actor_critic_ref_worker.py:25-119]()

### RolloutWorkerGroup

Manages distributed inference for generating responses:

```python
class RolloutWorkerGroup:
    def __init__(self, config, workers):
        # workers: [[ModelRunner[0][0], ModelRunner[0][1]],  # DP rank 0
        #           [ModelRunner[1][0], ModelRunner[1][1]]]  # DP rank 1
        
        # Create scheduler per data parallel rank
        self.schedulers = [Scheduler(...) for _ in range(data_parallel_size)]
        
        # Async executor for non-blocking generation
        self.async_executor = ThreadPoolExecutor(max_workers=1)
        
        self.sampling_params = SamplingParams(
            temperature=0.7,
            max_tokens=max_response_len,
        )
```

Key methods:
- `generate()`: Synchronous rollout generation
- `async_generate()`: Submit generation to executor, returns immediately
- `run_model()`: Execute prefill/decode steps until all sequences finish
- `sync_actor_to_rollout()`: Receive parameters from actor

**Sources:** [nanorlhf/nanoverl/trainer/worker_group/rollout_worker_group.py:12-49]()

---

## Training Loop

### Single RL Iteration Flow

```mermaid
sequenceDiagram
    participant D as "RLTrainer<br/>(driver)"
    participant DS as "Dataset"
    participant ACR as "ActorCriticRefWorker<br/>(nanoray.remote)"
    participant RWG as "RolloutWorkerGroup"
    participant RM as "RewardManager"
    
    Note over D,RM: Step N: Generate Experience
    
    D->>DS: "Load batch (256 prompts)"
    DS-->>D: "packed sequences"
    
    D->>ACR: "sync_actor_to_rollout()"
    Note over ACR,RWG: "Copy actor weights to rollout"
    ACR->>RWG: "Parameter tensors (TP sharded)"
    
    D->>RWG: "async_generate(prompts)<br/>(non-blocking)"
    Note over D: "Continue to next iteration<br/>while generation runs"
    
    Note over D,RM: Step N+1: Process Previous Rollout
    
    D->>RWG: "future.result()<br/>(blocking wait)"
    RWG-->>D: "responses, tokens"
    
    D->>RM: "compute_score(prompts, responses, refs)"
    Note over RM: "math_verify.verify()<br/>per sequence"
    RM-->>D: "reward_scores[256]"
    
    D->>ACR: "make_experience(tokens, rewards)"
    Note over ACR: "compute_token_logprobs (actor, ref)<br/>compute_values (critic)<br/>compute GAE advantages<br/>append to experience_buffer"
    ACR-->>D: "rollout_stats (kl, logprob)"
    
    D->>ACR: "step() - PPO update"
    
    loop "ppo_epochs (1)"
        loop "mini_batches (8)"
            loop "micro_batches (8)"
                Note over ACR: "Forward actor & critic<br/>Compute policy & value loss<br/>Backward & accumulate grads"
            end
            Note over ACR: "Clip gradients<br/>optimizer.step()<br/>scheduler.step()"
        end
    end
    
    ACR-->>D: "ppo_metrics (loss, kl, etc)"
    
    opt "Every save_freq (50) steps"
        D->>ACR: "save_parallelized(global_step)"
    end
```

**Sources:** [README.md:147-159](), [nanorlhf/nanoverl/trainer/worker/actor_critic_ref_worker.py:394-532](), [nanorlhf/nanoverl/trainer/worker/actor_critic_ref_worker.py:534-742]()

### Experience Generation Details

The `make_experience()` method performs several critical computations:

1. **Log Probability Computation** ([actor_critic_ref_worker.py:199-261]()):
   - Computes `log P(token | context)` for actor and reference models
   - Applies temperature from rollout config for consistency
   - Uses `VocabParallelCrossEntropyFunction` for tensor parallel models
   - Masks inter-sequence tokens (where `position_ids == 0`)

2. **Value Estimation** ([actor_critic_ref_worker.py:263-305]()):
   - Critic outputs scalar value per token
   - Shifts values by 1 position for action-value alignment
   - Values represent V(s_t) for computing advantages

3. **Reward Assignment** ([actor_critic_ref_worker.py:307-337]()):
   - Assigns sequence-level reward to last response token
   - Handles packed batch format (multiple sequences in single tensor)
   - Uses `position_ids == 0` to identify sequence boundaries

4. **GAE Computation** ([actor_critic_ref_worker.py:339-392]()):
   - Generalized Advantage Estimation with λ=1.0, γ=1.0
   - Computes advantages backward through each sequence
   - Resets GAE accumulator at sequence boundaries
   - Whitens advantages using valid tokens only

**Sources:** [nanorlhf/nanoverl/trainer/worker/actor_critic_ref_worker.py:394-532]()

### PPO Update Loop

The triple nested loop structure implements PPO mini-batch training:

```python
# Outer loop: PPO epochs
for ppo_epoch in range(ppo_epochs):  # 1 epoch
    # Shuffle mini-batches for randomness
    mini_perm = torch.randperm(num_mini_batches)
    
    # Middle loop: Mini-batches (8 mini-batches of 32 seqs)
    for random_mini_idx in mini_perm:
        mini_batch = mini_batches[random_mini_idx]
        
        self.actor_optimizer.zero_grad()
        self.critic_optimizer.zero_grad()
        
        # Inner loop: Micro-batches (8 micro-batches of 4 seqs)
        for micro_batch in split_into_micros(mini_batch):
            # Forward pass with gradient enabled
            new_logprobs = compute_token_logprobs(actor, micro_batch)
            new_values = compute_values(critic, micro_batch)
            
            # PPO clipped policy loss
            ratio = torch.exp(new_logprobs - old_logprobs)
            ratio_clipped = torch.clamp(ratio, 0.8, 1.2)
            policy_loss = -torch.min(ratio * advantages, 
                                     ratio_clipped * advantages)
            
            # Clipped value loss
            value_loss = 0.5 * (new_values - returns) ** 2
            
            # Backward with gradient accumulation
            (policy_loss + value_loss).backward()
        
        # Update after accumulating micro-batch gradients
        torch.nn.utils.clip_grad_norm_(actor, max_norm=1.0)
        actor_optimizer.step()
        critic_optimizer.step()
```

**Sources:** [nanorlhf/nanoverl/trainer/worker/actor_critic_ref_worker.py:534-742]()

---

## Asynchronous Generation Pattern

### One-Step Off-Policy Optimization

The key efficiency optimization is **one-step off-policy**: while the actor generates experience for step N+1, we perform the PPO update for step N using buffered experience.

```mermaid
graph LR
    subgraph "Step N-1 (Complete)"
        Gen0["Generate<br/>Rollout N-1"]
        Exp0["Make<br/>Experience N-1"]
        PPO0["PPO Update<br/>N-1"]
    end
    
    subgraph "Step N (Current)"
        Gen1["Generate<br/>Rollout N<br/>(async running)"]
        Exp1["Make<br/>Experience N<br/>(waiting)"]
        PPO1["PPO Update<br/>N<br/>(using N-1 data)"]
    end
    
    subgraph "Step N+1 (Next)"
        Gen2["Generate<br/>Rollout N+1<br/>(will be async)"]
        Exp2["Make<br/>Experience N+1<br/>(waiting)"]
        PPO2["PPO Update<br/>N+1<br/>(using N data)"]
    end
    
    Gen0 --> Exp0
    Exp0 --> PPO0
    PPO0 --> Gen1
    
    Gen1 -.->|"async (non-blocking)"| Exp2
    Exp0 -.->|"buffered"| PPO1
    
    Gen1 --> Exp1
    Exp1 --> PPO1
    PPO1 --> Gen2
    
    style Gen1 fill:#e1f5ff
    style PPO1 fill:#f8bbd0
    style Exp0 fill:#c8e6c9
```

### Implementation Details

The pattern relies on:

1. **ThreadPoolExecutor** ([rollout_worker_group.py:29]()):
   ```python
   self.async_executor = ThreadPoolExecutor(max_workers=1)
   ```

2. **Future-based API** ([rollout_worker_group.py:91-98]()):
   ```python
   def async_generate(self, batches):
       return self.async_executor.submit(self.generate, batches)
   ```

3. **Experience Buffer** ([actor_critic_ref_worker.py:135]()):
   ```python
   self.experience_buffer = deque(maxlen=2)
   ```
   - Stores experience from current and previous steps
   - `maxlen=2` ensures automatic cleanup
   - Previous experience is consumed by `step()`, current is being generated

### Timing Diagram

```
Time →
─────────────────────────────────────────────────────────────────
Step N-1:
    [Sync Params] [Generate ████████████] [Compute Reward] [Make Exp]
                                                            [Buffer: N-1]

Step N:
    [Sync Params] [Generate ████████████] [Compute Reward] [Make Exp]
                  ↑ async submit         ↑ blocking wait
                  [PPO Update N-1 ██████]
                  ↑ uses buffered N-1    [Buffer: N-1, N]

Step N+1:
    [Sync Params] [Generate ████████████] [Compute Reward] [Make Exp]
                  [PPO Update N ████████]
                  ↑ uses buffered N      [Buffer: N, N+1]
```

This overlaps generation (inference-bound) with PPO updates (compute-bound), improving GPU utilization.

**Sources:** [README.md:149](), [nanorlhf/nanoverl/trainer/worker_group/rollout_worker_group.py:29](), [nanorlhf/nanoverl/trainer/worker_group/rollout_worker_group.py:91-98](), [nanorlhf/nanoverl/trainer/worker/actor_critic_ref_worker.py:135]()

---

## Checkpoint Management

### Saving Parallelized Checkpoints

During training, checkpoints are saved in parallelized format to avoid gathering all parameters to a single GPU:

```
./checkpoints/math/rl/step_50/
├── pytorch_model_tp0_pp0.bin    # TP rank 0, PP rank 0
├── pytorch_model_tp0_pp1.bin    # TP rank 0, PP rank 1
├── pytorch_model_tp1_pp0.bin    # TP rank 1, PP rank 0
├── pytorch_model_tp1_pp1.bin    # TP rank 1, PP rank 1
├── config.json
└── tokenizer files...
```

The `save_freq` parameter in training config controls checkpoint frequency (default: every 50 steps).

**Sources:** [nanorlhf/nanoverl/trainer/worker/actor_critic_ref_worker.py:744-757](), [nanorlhf/nanoverl/trainer/worker_group/actor_critic_ref_worker_group.py:87-111]()

### Merging Checkpoints

After training, merge the parallelized checkpoint for inference:

```bash
bash ./scripts/merge_rl_model.sh 150
```

This script:
1. Calls `nanotron.checkpoint.merge_model_checkpoints()`
2. Loads each TP/PP shard
3. Combines parameters into single state dict
4. Saves merged checkpoint to `step_N/merged/`

The merged model is a standard Hugging Face checkpoint that can be loaded with:
```python
model = AutoModelForCausalLM.from_pretrained("./checkpoints/math/rl/step_150/merged")
```

**Sources:** [README.md:161-168]()

---

## Evaluation

### Evaluation Script

```bash
bash ./scripts/eval_rl_model.sh 150
```

The evaluation process:
1. Loads merged checkpoint
2. Generates completions for MATH-500 test set
3. Parses answers using `math_verify.parse()`
4. Verifies correctness using `math_verify.verify()`
5. Computes accuracy

### Results

Training results from README show continuous improvement:

| Training Step | MATH-500 Accuracy | Notes |
|--------------|-------------------|-------|
| 0 (SFT init) | ~43% | Starting point (SFT step 2000) |
| 50 | 40.8% | Initial RL checkpoint |
| 100 | 43.8% | Recovers SFT performance |
| 150 | 46.6% | **Best performance** |
| 200 | 43.8% | Slight degradation |

Comparison with reference model:
- **Qwen3-0.6B (non-thinking)**: 49.8%
- **nanoRLHF RL (step 150)**: 46.6%

The gap indicates room for improvement in implementation/hyperparameters, but demonstrates the educational pipeline is functional.

**Sources:** [README.md:170-189]()

### Reward Function

The reward function uses `math-verify` for accurate mathematical verification:

```python
def compute_score(prompt, prediction, reference):
    # Parse ground truth
    if "boxed" not in reference:
        gold_answer = parse("\\boxed{" + str(reference) + "}")
    else:
        gold_answer = parse(reference)
    
    # Parse model's answer
    model_answer = parse(get_unnormalized_answer(prediction))
    
    # Verify (returns 1.0 for correct, 0.0 for incorrect)
    reward = float(verify(gold_answer, model_answer))
    return reward
```

This binary reward (0 or 1) is assigned to the last token of each response sequence.

**Sources:** [nanorlhf/nanoverl/reward/scorer/math_scorer.py:11-27]()

---

## Performance Considerations

### GPU Memory Allocation

With default config (`train_rl.yaml`):

- **Actor/Critic/Reference Workers**: 8 GPUs
  - 3D parallelism: TP=2, PP=2, DP=1
  - Each model split across 4 GPUs (2×2)
  - Actor, critic, and reference share same 8 GPUs via MPU coordination

- **Rollout Workers**: 4 GPUs
  - TP=2, DP=2
  - Each DP group spans 2 GPUs

- **Total**: 12 GPU assignments on 8 physical GPUs
  - Rollout and actor workers use separate GPU sets
  - No GPU is shared between actor and rollout

### Batch Size Tuning

Key constraints:
```python
assert train_batch_size % rollout_data_parallel_size == 0
assert train_batch_size % ppo_mini_batch_size_per_gpu == 0
assert ppo_mini_batch_size_per_gpu % ppo_micro_batch_size_per_gpu == 0
```

Increasing batch sizes improves sample efficiency but requires more memory. The micro-batch size enables gradient accumulation for larger effective mini-batches.

**Sources:** [nanorlhf/nanoverl/configs/rl_config.py:133-164]()

### Parameter Synchronization Overhead

Actor parameters are synchronized to rollout workers at the start of each iteration. With TP=2 matching between actor and rollout, synchronization only requires:
- Sending parameters from DP rank 0 actor workers
- Receiving on all rollout workers
- No need for tensor splitting/merging

This optimization is enforced by the configuration validator.

**Sources:** [nanorlhf/nanoverl/configs/rl_config.py:117-124](), [nanorlhf/nanoverl/trainer/worker/actor_critic_ref_worker.py:759-763]()

### Monitoring

If `wandb: true` in training config, metrics are logged including:
- `rollout_approx_kl`: KL divergence between policy and reference
- `rollout_mean_logprob`: Average log probability of generated tokens
- `ppo_policy_loss`: PPO clipped policy loss
- `ppo_value_loss`: Value function MSE loss
- `ppo_approx_kl`: KL divergence during PPO updates
- `ppo_clipfrac`: Fraction of samples hitting clip boundaries
- `explained_variance`: How well value function predicts returns
- `actor_lr`, `critic_lr`: Current learning rates

**Sources:** [nanorlhf/nanoverl/trainer/base_trainer.py:22-43](), [nanorlhf/nanoverl/trainer/worker/actor_critic_ref_worker.py:526-532](), [nanorlhf/nanoverl/trainer/worker/actor_critic_ref_worker.py:732-741]()