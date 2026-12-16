<!-- source: DeepWiki mcp.deepwiki.com · repo hyunwoongko/nanoRLHF · page 7 nanoverl: RLHF Training Framework · fetched 2026-12-07 -->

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

