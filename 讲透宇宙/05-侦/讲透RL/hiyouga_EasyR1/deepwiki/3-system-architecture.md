<!-- source: DeepWiki mcp.deepwiki.com · repo hiyouga/EasyR1 · page 3 System Architecture · fetched 2026-11-13 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [verl/trainer/ray_trainer.py](verl/trainer/ray_trainer.py)
- [verl/workers/fsdp_workers.py](verl/workers/fsdp_workers.py)

</details>



This page provides a high-level overview of EasyR1's architecture, focusing on how the major components are organized and interact. It covers the distributed system design, the HybridEngine concept, Ray-based orchestration, and the relationships between different worker types.

For detailed information about specific subsystems:
- Ray-based distribution mechanics: see [Ray-Based Distribution](#3.1)
- Individual worker roles and responsibilities: see [Worker Types and Roles](#3.2)
- HybridEngine implementation details: see [Hybrid Engine Architecture](#3.3)
- Configuration structure: see [Configuration System](#4)

## Overview

EasyR1 is a reinforcement learning training framework built as a fork of veRL, designed to support both language models and vision-language models. The architecture is centered around two key design principles:

1. **HybridEngine**: Combines FSDP (Fully Sharded Data Parallel) for efficient training with vLLM for high-throughput inference
2. **Ray-based Distribution**: Uses Ray for orchestrating distributed training across multiple nodes and GPUs

The system follows a single-controller pattern where a driver process (`RayPPOTrainer`) coordinates multiple distributed workers through Ray RPC calls.

**Sources:** [README.md:9-11](), [README.md:78-88]()

## Core Components

### Driver Process: RayPPOTrainer

The `RayPPOTrainer` class serves as the single controller that orchestrates the entire training pipeline. It runs on the driver process (typically on CPU or a single GPU node) and coordinates all distributed workers.

```mermaid
graph TB
    subgraph "Driver Process (Single Node)"
        Trainer["RayPPOTrainer<br/>(ray_trainer.py:158)"]
        ResourceMgr["ResourcePoolManager<br/>(ray_trainer.py:79)"]
        KLCtrl["KLController<br/>(core_algos)"]
        AdvEst["AdvantageEstimator<br/>(core_algos)"]
        Tracker["Tracker<br/>(logger)"]
    end
    
    subgraph "Ray Cluster"
        ActorWG["actor_rollout_ref_wg<br/>RayWorkerGroup"]
        CriticWG["critic_wg<br/>RayWorkerGroup"]
        RMWG["rm_wg<br/>RayWorkerGroup"]
    end
    
    subgraph "External"
        DataLoader["StatefulDataLoader<br/>(train/val)"]
        RewardFn["AutoRewardManager<br/>(reward_fn)"]
    end
    
    Trainer --> ResourceMgr
    Trainer --> KLCtrl
    Trainer --> AdvEst
    Trainer --> Tracker
    
    Trainer --> ActorWG
    Trainer --> CriticWG
    Trainer --> RMWG
    
    Trainer --> DataLoader
    Trainer --> RewardFn
    
    ResourceMgr --> ActorWG
    ResourceMgr --> CriticWG
    ResourceMgr --> RMWG
```

**Key Responsibilities:**
- Initializing resource pools and worker groups
- Orchestrating the training loop (rollout → evaluation → advantage computation → updates)
- Performing lightweight computations on the driver (KL penalty, advantage estimation)
- Managing checkpoints and validation
- Logging metrics

**Sources:** [verl/trainer/ray_trainer.py:158-704]()

### Worker Architecture: FSDPWorker

The `FSDPWorker` class is the core worker implementation that handles model initialization, distributed training, and inference. Each worker can play one or more roles depending on the `role` parameter.

```mermaid
graph LR
    subgraph "FSDPWorker Initialization"
        Init["FSDPWorker.__init__<br/>(fsdp_workers.py:72)"]
        Role["role parameter<br/>actor/critic/rollout/ref/actor_rollout_ref"]
    end
    
    subgraph "Internal Components"
        FSDPModule["fsdp_module<br/>(FSDP-wrapped model)"]
        Optimizer["optimizer<br/>(AdamW/AnyPrecisionAdamW)"]
        LRScheduler["lr_scheduler<br/>(Cosine/Constant)"]
        Actor["DataParallelPPOActor<br/>(actor/dp_actor.py)"]
        Critic["DataParallelPPOCritic<br/>(critic/dp_critic.py)"]
        Rollout["vLLMRollout<br/>(rollout/__init__.py)"]
        RefPolicy["DataParallelPPOActor<br/>(for reference)"]
    end
    
    subgraph "Managers"
        CheckpointMgr["FSDPCheckpointManager"]
        ShardingMgr["FSDPVLLMShardingManager"]
        FlopsCtr["FlopsCounter"]
    end
    
    Init --> Role
    Role --> FSDPModule
    FSDPModule --> Actor
    FSDPModule --> Critic
    FSDPModule --> RefPolicy
    FSDPModule --> Optimizer
    Optimizer --> LRScheduler
    
    Actor --> ShardingMgr
    Rollout --> ShardingMgr
    
    FSDPModule --> CheckpointMgr
    Optimizer --> CheckpointMgr
    FSDPModule --> FlopsCtr
```

**Sources:** [verl/workers/fsdp_workers.py:71-477]()

### Role Enumeration

The system defines different roles that workers can assume. The `Role` enum defines these roles, and the `ResourcePoolManager` maps roles to resource pools.

| Role | Enum Value | Description | Worker Type |
|------|------------|-------------|-------------|
| `Actor` | `Role.Actor` | Policy model for updates | `FSDPWorker` with role="actor" |
| `Critic` | `Role.Critic` | Value model for GAE | `FSDPWorker` with role="critic" |
| `Rollout` | `Role.Rollout` | Sequence generation only | `FSDPWorker` with role="rollout" |
| `RefPolicy` | `Role.RefPolicy` | Reference policy for KL | `FSDPWorker` with role="ref" |
| `ActorRollout` | `Role.ActorRollout` | Combined actor+rollout | `FSDPWorker` with role="actor_rollout" |
| `ActorRolloutRef` | `Role.ActorRolloutRef` | Combined actor+rollout+ref (HybridEngine) | `FSDPWorker` with role="actor_rollout_ref" |
| `RewardModel` | `Role.RewardModel` | Reward scoring | `AutoRewardManager` |

**Sources:** [verl/trainer/ray_trainer.py:64-76]()

### Resource Pool Management

The `ResourcePoolManager` manages Ray resource pools, which define how GPUs are allocated across different worker roles.

```mermaid
graph TB
    subgraph "ResourcePoolManager (ray_trainer.py:79)"
        Spec["resource_pool_spec<br/>dict[str, list[int]]"]
        Mapping["mapping<br/>dict[Role, str]"]
        PoolDict["resource_pool_dict<br/>dict[str, RayResourcePool]"]
    end
    
    subgraph "Example Configuration"
        Pool1["'actor_pool': [8]<br/>8 GPUs on node"]
        Pool2["'critic_pool': [4]<br/>4 GPUs on node"]
        Pool3["'rollout_pool': [4]<br/>4 GPUs on node"]
    end
    
    subgraph "Role Mapping"
        Map1["Role.Actor → 'actor_pool'"]
        Map2["Role.Critic → 'critic_pool'"]
        Map3["Role.Rollout → 'rollout_pool'"]
    end
    
    Spec --> Pool1
    Spec --> Pool2
    Spec --> Pool3
    
    Mapping --> Map1
    Mapping --> Map2
    Mapping --> Map3
    
    Pool1 --> PoolDict
    Pool2 --> PoolDict
    Pool3 --> PoolDict
```

**Key Methods:**

- `create_resource_pool()`: Initializes `RayResourcePool` objects from the specification
- `get_resource_pool(role)`: Returns the resource pool for a given role
- `get_num_gpus()`: Computes total GPU count across all pools

**Sources:** [verl/trainer/ray_trainer.py:79-115]()

## HybridEngine Design

The HybridEngine is EasyR1's efficiency optimization that combines FSDP training with vLLM inference. When `config.worker.hybrid_engine=True`, the system uses the `ActorRolloutRef` role, which colocates the actor, rollout, and reference policy on the same GPU workers.

```mermaid
graph TB
    subgraph "Traditional Separate Workers"
        A1["Actor Workers<br/>(FSDP Training)"]
        R1["Rollout Workers<br/>(vLLM Inference)"]
        Ref1["Reference Workers<br/>(FSDP Inference)"]
        
        A1 -.weight sync.-> R1
        A1 -.weight sync.-> Ref1
    end
    
    subgraph "HybridEngine (Colocated)"
        ARR["ActorRolloutRef Workers<br/>(fsdp_workers.py:76)"]
        
        subgraph "Internal to ARR"
            FSDP["fsdp_module<br/>(Actor Model)"]
            vLLM["vLLMRollout<br/>(Inference Engine)"]
            RefMod["ref_fsdp_module<br/>(Reference Model)"]
            ShardMgr["FSDPVLLMShardingManager<br/>(Weight Sync)"]
            
            FSDP --> ShardMgr
            ShardMgr --> vLLM
            FSDP --> RefMod
        end
    end
    
    style ARR fill:#e6f3ff
```

**Benefits:**
1. **Memory Efficiency**: Eliminates redundant model copies across separate workers
2. **No Cross-Worker Communication**: Weight synchronization happens within the same process
3. **Simplified Resource Management**: Single resource pool handles all three roles

**Implementation Details:**
- Actor updates are performed on `fsdp_module` using FSDP
- Rollout uses `vLLMRollout` with weights synchronized from `fsdp_module` via `FSDPVLLMShardingManager`
- Reference policy uses `ref_fsdp_module` (same as `fsdp_module` for LoRA, separate otherwise)

**Sources:** [verl/workers/fsdp_workers.py:89-98](), [verl/trainer/ray_trainer.py:188](), [verl/trainer/ray_trainer.py:256-263]()

## System Initialization Flow

```mermaid
sequenceDiagram
    participant Main as "verl.trainer.main"
    participant Trainer as "RayPPOTrainer"
    participant ResMgr as "ResourcePoolManager"
    participant Ray as "Ray Cluster"
    participant WG as "RayWorkerGroup"
    participant Worker as "FSDPWorker"
    
    Main->>Trainer: __init__(config, tokenizer, dataloader, ...)
    Trainer->>ResMgr: __init__(resource_pool_spec, mapping)
    
    Main->>Trainer: init_workers()
    Trainer->>ResMgr: create_resource_pool()
    ResMgr->>Ray: create RayResourcePool for each pool
    
    Trainer->>WG: RayWorkerGroup(resource_pool, ray_cls_with_init)
    WG->>Ray: spawn worker actors
    Ray->>Worker: FSDPWorker.__init__(config, role)
    Worker-->>Ray: initialization complete
    
    Trainer->>WG: init_model()
    WG->>Worker: _build_model_optimizer()
    Worker->>Worker: load pretrained model
    Worker->>Worker: wrap with FSDP
    Worker->>Worker: create optimizer & scheduler
    
    alt HybridEngine
        Worker->>Worker: _build_rollout()
        Worker->>Worker: create vLLMRollout
        Worker->>Worker: create FSDPVLLMShardingManager
    end
    
    Worker-->>WG: model initialized
    WG-->>Trainer: all workers ready
```

**Sources:** [verl/workers/fsdp_workers.py:408-477](), [verl/trainer/ray_trainer.py:250-307]()

## Data Flow During Training

The training loop follows a structured data flow where `DataProto` objects pass through different stages:

```mermaid
graph TD
    Start["StatefulDataLoader<br/>(batch_dict)"] --> Proto1["DataProto.from_single_dict()"]
    Proto1 --> Pop1["pop() prompt keys"]
    Pop1 --> Gen["generate_sequences()<br/>(actor_rollout_ref_wg)"]
    
    Gen --> Repeat["repeat() n times"]
    Repeat --> Union1["union() with gen output"]
    
    Union1 --> Filter{Online<br/>Filtering?}
    Filter -->|Yes| Score1["compute_reward()"]
    Score1 --> FilterOp["filter by threshold"]
    FilterOp --> Balance
    Filter -->|No| Balance["_balance_batch()<br/>(seqlen balancing)"]
    
    Balance --> Reward["compute_reward()<br/>(reward_fn)"]
    Reward --> OldLog["compute_log_probs()<br/>(actor_rollout_ref_wg)"]
    
    OldLog --> RefCheck{Use Ref<br/>Policy?}
    RefCheck -->|Yes| RefLog["compute_ref_log_probs()<br/>(actor_rollout_ref_wg)"]
    RefCheck -->|No| CriticCheck
    RefLog --> CriticCheck{Use<br/>Critic?}
    
    CriticCheck -->|Yes| Values["compute_values()<br/>(critic_wg)"]
    CriticCheck -->|No| KL
    Values --> KL["apply_kl_penalty()"]
    
    KL --> Adv["compute_advantage()<br/>(driver process)"]
    
    Adv --> UpdateC{Use<br/>Critic?}
    UpdateC -->|Yes| UpdC["update_critic()<br/>(critic_wg)"]
    UpdateC -->|No| UpdA
    UpdC --> UpdA["update_actor()<br/>(actor_rollout_ref_wg)"]
    
    UpdA --> End["metrics collection"]
```

**Key DataProto Operations:**

| Operation | Method | Purpose |
|-----------|--------|---------|
| Create from dict | `DataProto.from_single_dict()` | Convert batch dict to DataProto |
| Remove keys | `pop()` | Extract subset for specific operations |
| Combine data | `union()` | Merge two DataProto objects |
| Repeat samples | `repeat()` | Duplicate samples for multiple rollouts |
| Reorder | `reorder()` | Balance sequence lengths across devices |
| Concatenate | `DataProto.concat()` | Combine multiple batches |

**Sources:** [verl/trainer/ray_trainer.py:466-559](), [verl/trainer/ray_trainer.py:586-689]()

## Worker Method Registration and Dispatch

Workers use a decorator-based registration system for RPC methods. The `@register` decorator with `dispatch_mode` controls how data is distributed across workers.

```mermaid
graph LR
    subgraph "Dispatch Modes"
        OneToAll["Dispatch.ONE_TO_ALL<br/>(all ranks execute)"]
        DPCompute["Dispatch.DP_COMPUTE_PROTO<br/>(data parallel distribution)"]
    end
    
    subgraph "Example Methods"
        InitModel["@register(ONE_TO_ALL)<br/>init_model()"]
        SaveCkpt["@register(ONE_TO_ALL)<br/>save_checkpoint()"]
        UpdateActor["@register(DP_COMPUTE_PROTO)<br/>update_actor()"]
        GenSeq["@register(DP_COMPUTE_PROTO)<br/>generate_sequences()"]
    end
    
    OneToAll --> InitModel
    OneToAll --> SaveCkpt
    DPCompute --> UpdateActor
    DPCompute --> GenSeq
```

**Dispatch Mode Behaviors:**

| Dispatch Mode | Description | Use Case |
|---------------|-------------|----------|
| `ONE_TO_ALL` | All workers execute, no data distribution | Model initialization, checkpoint save/load |
| `DP_COMPUTE_PROTO` | Data parallel: splits DataProto across workers | Training/inference operations |

**Sources:** [verl/workers/fsdp_workers.py:408-409](), [verl/workers/fsdp_workers.py:550-601](), [verl/workers/fsdp_workers.py:611-630]()

## Memory Management Architecture

EasyR1 implements sophisticated memory management to handle large models efficiently:

```mermaid
graph TB
    subgraph "FSDP Memory Management"
        FSDPParams["FSDP Sharded Parameters"]
        CPUOffload["CPU Offload<br/>(offload_params=True)"]
        GPUActive["GPU Active Parameters"]
        
        FSDPParams --> CPUOffload
        CPUOffload -.load_fsdp_model().-> GPUActive
        GPUActive -.offload_fsdp_model().-> CPUOffload
    end
    
    subgraph "Optimizer Memory Management"
        OptState["Optimizer State"]
        CPUOptOffload["CPU Offload<br/>(offload_optimizer=True)"]
        GPUOptActive["GPU Optimizer State"]
        
        OptState --> CPUOptOffload
        CPUOptOffload -.load_fsdp_optimizer().-> GPUOptActive
        GPUOptActive -.offload_fsdp_optimizer().-> CPUOptOffload
    end
    
    subgraph "vLLM Memory Management"
        vLLMWeights["vLLM Engine Weights"]
        FreeMemory["Freed Memory<br/>(freed_bytes tracked)"]
        
        vLLMWeights -.offload_vllm().-> FreeMemory
        FreeMemory -.load_vllm_and_sync_weights().-> vLLMWeights
    end
    
    subgraph "Worker State Transitions"
        Training["Training Phase"]
        Rollout["Rollout Phase"]
        
        Training -->|"prepare_rollout_engine()"| Rollout
        Rollout -->|"release_rollout_engine()"| Training
    end
    
    Training --> FSDPParams
    Training --> OptState
    Rollout --> vLLMWeights
```

**Key Memory Management Functions:**

- `offload_fsdp_model()` / `load_fsdp_model()`: Move model parameters between CPU and GPU
- `offload_fsdp_optimizer()` / `load_fsdp_optimizer()`: Move optimizer state between CPU and GPU
- `prepare_rollout_engine()`: Load vLLM weights and free FSDP memory
- `release_rollout_engine()`: Offload vLLM weights and restore FSDP memory

**Configuration Flags:**

| Config Path | Type | Description |
|-------------|------|-------------|
| `worker.actor.offload.offload_params` | bool | Enable parameter offloading |
| `worker.actor.offload.offload_optimizer` | bool | Enable optimizer offloading |
| `worker.actor.fsdp.enable_cpu_offload` | bool | Enable FSDP native CPU offload |

**Sources:** [verl/workers/fsdp_workers.py:102-117](), [verl/workers/fsdp_workers.py:368-379](), [verl/workers/fsdp_workers.py:557-599](), [verl/workers/fsdp_workers.py:604-609]()

## Configuration and Worker Initialization

The configuration system controls how workers are initialized and how different components interact:

```mermaid
graph TB
    subgraph "Configuration Hierarchy"
        PPOConfig["PPOConfig"]
        WorkerConfig["WorkerConfig"]
        ActorConfig["ActorConfig"]
        CriticConfig["CriticConfig"]
        RolloutConfig["RolloutConfig"]
        RefConfig["RefConfig"]
    end
    
    subgraph "Worker Initialization Parameters"
        ModelConfig["ModelConfig<br/>(model_path, tokenizer_path, LoRA)"]
        FSDPConfig["FSDPConfig<br/>(sharding, offload, dtype)"]
        OptimConfig["OptimConfig<br/>(lr, scheduler, warmup)"]
        OffloadConfig["OffloadConfig<br/>(params, optimizer)"]
    end
    
    PPOConfig --> WorkerConfig
    WorkerConfig --> ActorConfig
    WorkerConfig --> CriticConfig
    WorkerConfig --> RolloutConfig
    WorkerConfig --> RefConfig
    
    ActorConfig --> ModelConfig
    ActorConfig --> FSDPConfig
    ActorConfig --> OptimConfig
    ActorConfig --> OffloadConfig
    
    CriticConfig --> ModelConfig
    CriticConfig --> FSDPConfig
    CriticConfig --> OptimConfig
```

**Worker Initialization Process:**

1. `FSDPWorker.__init__()` receives `config: WorkerConfig` and `role: str`
2. Based on role, determines which models to build (`_has_actor`, `_has_critic`, `_has_rollout`, `_has_ref`)
3. Initializes device mesh for FSDP and Ulysses parallelism
4. `init_model()` is called via RPC to build models, optimizers, and inference engines
5. `_build_model_optimizer()` constructs FSDP-wrapped models with appropriate configurations

**Sources:** [verl/workers/fsdp_workers.py:72-117](), [verl/workers/fsdp_workers.py:159-380](), [verl/workers/fsdp_workers.py:408-477]()

## Multi-Modal Data Processing

For vision-language models, EasyR1 includes special handling for images and videos:

```mermaid
graph LR
    subgraph "DataProto Structure"
        NonTensor["non_tensor_batch"]
        MultiModal["multi_modal_data<br/>(images/videos)"]
        UID["uid<br/>(sample identifier)"]
    end
    
    subgraph "Processing Pipeline"
        Cache["_cache dict<br/>(per worker)"]
        ProcessImg["process_image()<br/>(resize, convert)"]
        ProcessVid["process_video()<br/>(sample frames)"]
        Processor["processor.image_processor()"]
        Result["multi_modal_inputs<br/>(tensors)"]
    end
    
    NonTensor --> MultiModal
    NonTensor --> UID
    MultiModal --> Cache
    Cache --> ProcessImg
    Cache --> ProcessVid
    ProcessImg --> Processor
    ProcessVid --> Processor
    Processor --> Result
    Result --> NonTensor
```

**Processing Flow:**

1. `_process_multi_modal_inputs()` is called before each forward pass
2. Checks `_cache` using `uid` to avoid reprocessing
3. Processes images with `process_image()` (resize to min/max pixels)
4. Processes videos with `process_video()` (sample frames at fps)
5. Converts to tensors using `processor.image_processor()`
6. Stores processed inputs in `non_tensor_batch["multi_modal_inputs"]`

**Sources:** [verl/workers/fsdp_workers.py:503-548](), [verl/workers/fsdp_workers.py:554](), [verl/workers/fsdp_workers.py:636](), [verl/workers/fsdp_workers.py:672]()

## Checkpoint Management

Checkpointing is coordinated by the driver process and executed across all workers:

```mermaid
sequenceDiagram
    participant Trainer as "RayPPOTrainer"
    participant ActorWG as "actor_rollout_ref_wg"
    participant CriticWG as "critic_wg"
    participant Worker as "FSDPWorker"
    participant CkptMgr as "FSDPCheckpointManager"
    participant FileSystem as "File System"
    
    Trainer->>Trainer: _save_checkpoint()
    Trainer->>ActorWG: save_checkpoint(actor_path)
    ActorWG->>Worker: (all ranks)
    
    Worker->>Worker: load_fsdp_model() if offloaded
    Worker->>CkptMgr: save_checkpoint()
    CkptMgr->>FileSystem: save model shards
    CkptMgr->>FileSystem: save optimizer state
    CkptMgr->>FileSystem: save scheduler state
    CkptMgr->>FileSystem: save RNG state
    Worker->>Worker: offload_fsdp_model() if needed
    
    Trainer->>CriticWG: save_checkpoint(critic_path)
    CriticWG->>Worker: (similar process)
    
    Trainer->>FileSystem: save dataloader state
    Trainer->>FileSystem: save checkpoint_tracker.json
```

**Checkpoint Directory Structure:**

```
save_checkpoint_path/
├── global_step_100/
│   ├── actor/
│   │   ├── rank_0/
│   │   │   ├── model.pt
│   │   │   ├── optimizer.pt
│   │   ├── rank_1/
│   │   ├── ...
│   │   ├── scheduler.pt
│   │   └── processing_class/
│   ├── critic/
│   │   └── (similar structure)
│   └── dataloader.pt
├── global_step_200/
└── checkpoint_tracker.json
```

**checkpoint_tracker.json Contents:**

```json
{
  "best_global_step": 200,
  "best_val_reward_score": 0.85,
  "last_global_step": 300,
  "last_actor_path": "/path/to/global_step_300/actor"
}
```

**Sources:** [verl/trainer/ray_trainer.py:308-340](), [verl/workers/fsdp_workers.py:478-502](), [verl/trainer/ray_trainer.py:342-373]()

---

