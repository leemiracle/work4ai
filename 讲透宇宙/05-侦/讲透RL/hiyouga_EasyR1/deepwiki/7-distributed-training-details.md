<!-- source: DeepWiki mcp.deepwiki.com · repo hiyouga/EasyR1 · page 7 Distributed Training Details · fetched 2026-11-13 -->

# Distributed Training Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [verl/utils/checkpoint/fsdp_checkpoint_manager.py](verl/utils/checkpoint/fsdp_checkpoint_manager.py)
- [verl/utils/fsdp_utils.py](verl/utils/fsdp_utils.py)
- [verl/workers/actor/__init__.py](verl/workers/actor/__init__.py)
- [verl/workers/config.py](verl/workers/config.py)
- [verl/workers/fsdp_workers.py](verl/workers/fsdp_workers.py)
- [verl/workers/sharding_manager/fsdp_vllm.py](verl/workers/sharding_manager/fsdp_vllm.py)

</details>



## Purpose and Scope

This page provides an overview of EasyR1's distributed training infrastructure, which combines PyTorch FSDP (Fully Sharded Data Parallel) for model training with vLLM for efficient sequence generation. The system supports multi-node, multi-GPU training with flexible memory management and sharding strategies.

**Related pages:**
- For detailed implementation of worker roles and lifecycle, see [FSDP Worker Implementation](#7.1)
- For memory offloading strategies and dynamic batching, see [Memory Management and Offloading](#7.2)
- For weight synchronization between FSDP and vLLM, see [FSDP-vLLM Integration](#7.3)
- For performance optimizations including Flash Attention and Ulysses, see [Flash Attention and Optimizations](#7.4)
- For Ray-based orchestration and resource management, see [Ray-Based Distribution](#3.1)
- For checkpoint saving and loading, see [Checkpointing](#8.1)

## Distributed Training Architecture

EasyR1's distributed training uses a hybrid approach that combines FSDP for training with vLLM for inference. The architecture supports multiple sharding strategies, memory offloading, and flexible device mesh configurations.

### FSDP Sharding Strategies

```mermaid
graph TB
    subgraph "Sharding Strategy Selection"
        WorldSize["World Size Check"]
        DeviceMesh["Device Mesh Type"]
        FSDPSize["FSDP Size Config"]
    end
    
    subgraph "Single-Dimension Mesh (FSDP Only)"
        FullShard["FULL_SHARD<br/>ShardingStrategy.FULL_SHARD"]
        ShardGrad["SHARD_GRAD_OP<br/>ShardingStrategy.SHARD_GRAD_OP"]
    end
    
    subgraph "Two-Dimension Mesh (HSDP)"
        HybridShard["HYBRID_SHARD<br/>ShardingStrategy.HYBRID_SHARD"]
        HybridZero2["_HYBRID_SHARD_ZERO2<br/>ShardingStrategy._HYBRID_SHARD_ZERO2"]
    end
    
    WorldSize -->|"fsdp_size <= 0 or<br/>fsdp_size >= world_size"| DeviceMesh
    WorldSize -->|"0 < fsdp_size < world_size"| DeviceMesh
    
    DeviceMesh -->|"ndim == 1"| FullShard
    DeviceMesh -->|"ndim == 1"| ShardGrad
    DeviceMesh -->|"ndim == 2<br/>(DDP, FSDP)"| HybridShard
    DeviceMesh -->|"ndim == 2<br/>(DDP, FSDP)"| HybridZero2
    
    FSDPSize -->|"enable_full_shard=True"| FullShard
    FSDPSize -->|"enable_full_shard=False"| ShardGrad
    FSDPSize -->|"enable_full_shard=True"| HybridShard
    FSDPSize -->|"enable_full_shard=False"| HybridZero2
    
    FullShard -.description.-> FullShardDesc["Shard params, grads,<br/>optimizer states"]
    ShardGrad -.description.-> ShardGradDesc["Shard only grads<br/>and optimizer states"]
    HybridShard -.description.-> HybridShardDesc["FSDP within node,<br/>DDP across nodes"]
    HybridZero2 -.description.-> HybridZero2Desc["ZeRO-2 style sharding<br/>with DDP"]
```

**Sources:** [verl/workers/fsdp_workers.py:118-127](), [verl/workers/fsdp_workers.py:287-296]()

### Device Mesh Configuration

The system supports two types of device meshes depending on the configuration:

| Mesh Type | Configuration | Shape | Dimension Names | Use Case |
|-----------|--------------|-------|-----------------|----------|
| **Single-Dimension** | `fsdp_size <= 0` or `fsdp_size >= world_size` | `(world_size,)` | `("fsdp",)` | Pure FSDP sharding |
| **Two-Dimension (HSDP)** | `0 < fsdp_size < world_size` | `(world_size // fsdp_size, fsdp_size)` | `("ddp", "fsdp")` | Hybrid sharding across nodes |
| **Ulysses Mesh** | `ulysses_size > 1` | `(world_size // ulysses_size, ulysses_size)` | `("dp", "sp")` | Sequence parallelism |

**Sources:** [verl/workers/fsdp_workers.py:118-138]()

### FSDP Worker Initialization Flow

```mermaid
flowchart TD
    Start["FSDPWorker.__init__()"] --> InitDist["Initialize NCCL<br/>dist.init_process_group()"]
    InitDist --> RoleCheck{"Check Role<br/>actor/critic/rollout/ref"}
    
    RoleCheck -->|"has_actor or has_critic"| InitMesh["Initialize Device Mesh<br/>_init_dist_mesh()"]
    RoleCheck -->|"rollout only"| InitModel["init_model()"]
    
    InitMesh --> ValidateConfig["Validate and Normalize Config<br/>global_batch_size_per_device"]
    ValidateConfig --> InitModel
    
    InitModel --> BuildActor{"Build Actor?<br/>_has_actor"}
    InitModel --> BuildCritic{"Build Critic?<br/>_has_critic"}
    InitModel --> BuildRollout{"Build Rollout?<br/>_has_rollout"}
    InitModel --> BuildRef{"Build Ref?<br/>_has_ref"}
    
    BuildActor -->|Yes| ActorBuild["_build_model_optimizer()<br/>role='actor'"]
    BuildCritic -->|Yes| CriticBuild["_build_model_optimizer()<br/>role='critic'"]
    BuildRef -->|Yes| RefBuild["_build_model_optimizer()<br/>role='ref'"]
    BuildRollout -->|Yes| RolloutBuild["_build_rollout()"]
    
    ActorBuild --> WrapActor["Wrap in DataParallelPPOActor"]
    CriticBuild --> WrapCritic["Wrap in DataParallelPPOCritic"]
    RefBuild --> WrapRef["Wrap in DataParallelPPOActor<br/>(no optimizer)"]
    RolloutBuild --> WrapRollout["Create vLLMRollout<br/>+ FSDPVLLMShardingManager"]
    
    WrapActor --> Complete["Initialization Complete"]
    WrapCritic --> Complete
    WrapRef --> Complete
    WrapRollout --> Complete
```

**Sources:** [verl/workers/fsdp_workers.py:72-98](), [verl/workers/fsdp_workers.py:408-477]()

## Code Entity Mapping

### Key Classes and Their Roles

```mermaid
graph LR
    subgraph "Worker Layer"
        FSDPWorker["FSDPWorker<br/>verl/workers/fsdp_workers.py:71"]
        WorkerConfig["WorkerConfig<br/>verl/workers/config.py:41"]
    end
    
    subgraph "FSDP Components"
        FSDPModule["FSDP Module<br/>torch.distributed.fsdp"]
        DeviceMesh["DeviceMesh<br/>torch.distributed.device_mesh"]
        MixedPrecision["MixedPrecision<br/>FSDPConfig.mp_*_dtype"]
        ShardingStrategy["ShardingStrategy<br/>FULL_SHARD/HYBRID_SHARD"]
    end
    
    subgraph "Model and Optimizer"
        PreTrainedModel["PreTrainedModel<br/>HuggingFace"]
        PeftModel["PeftModel<br/>LoRA adapters"]
        AdamW["torch.optim.AdamW<br/>AnyPrecisionAdamW"]
        LRScheduler["LR Scheduler<br/>constant/cosine"]
    end
    
    subgraph "vLLM Components"
        vLLMRollout["vLLMRollout<br/>verl/workers/rollout/vllm.py"]
        LLM["vLLM.LLM<br/>inference engine"]
        ShardingManager["FSDPVLLMShardingManager<br/>verl/workers/sharding_manager/fsdp_vllm.py:44"]
    end
    
    subgraph "Memory Management"
        OffloadModel["offload_fsdp_model()<br/>verl/utils/fsdp_utils.py:96"]
        LoadModel["load_fsdp_model()<br/>verl/utils/fsdp_utils.py:120"]
        OffloadOptim["offload_fsdp_optimizer()<br/>verl/utils/fsdp_utils.py:138"]
        LoadOptim["load_fsdp_optimizer()<br/>verl/utils/fsdp_utils.py:154"]
    end
    
    subgraph "Checkpointing"
        CheckpointManager["FSDPCheckpointManager<br/>verl/utils/checkpoint/fsdp_checkpoint_manager.py:37"]
    end
    
    FSDPWorker --> WorkerConfig
    FSDPWorker --> FSDPModule
    FSDPWorker --> vLLMRollout
    FSDPWorker --> ShardingManager
    FSDPWorker --> CheckpointManager
    
    FSDPModule --> DeviceMesh
    FSDPModule --> MixedPrecision
    FSDPModule --> ShardingStrategy
    FSDPModule --> PreTrainedModel
    FSDPModule --> PeftModel
    
    FSDPWorker --> AdamW
    FSDPWorker --> LRScheduler
    
    vLLMRollout --> LLM
    ShardingManager --> FSDPModule
    ShardingManager --> LLM
    
    FSDPWorker --> OffloadModel
    FSDPWorker --> LoadModel
    FSDPWorker --> OffloadOptim
    FSDPWorker --> LoadOptim
```

**Sources:** [verl/workers/fsdp_workers.py](), [verl/workers/sharding_manager/fsdp_vllm.py](), [verl/utils/fsdp_utils.py]()

### Worker Role Configurations

The `FSDPWorker` supports multiple role combinations, each with different component initialization:

| Role String | `_has_actor` | `_has_critic` | `_has_rollout` | `_has_ref` | Components Initialized |
|-------------|--------------|---------------|----------------|------------|------------------------|
| `"actor"` | ✓ | ✗ | ✗ | ✗ | Actor model, optimizer, scheduler |
| `"critic"` | ✗ | ✓ | ✗ | ✗ | Critic model, optimizer, scheduler |
| `"rollout"` | ✗ | ✗ | ✓ | ✗ | vLLM engine only |
| `"ref"` | ✗ | ✗ | ✗ | ✓ | Reference model (no optimizer) |
| `"actor_rollout"` | ✓ | ✗ | ✓ | ✗ | Actor + vLLM + ShardingManager |
| `"actor_rollout_ref"` | ✓ | ✗ | ✓ | ✓ | Actor + vLLM + Ref + ShardingManager |

**Sources:** [verl/workers/fsdp_workers.py:89-98]()

## FSDP Model Building Process

### Model Initialization Strategies

The system supports two initialization strategies based on `FSDPConfig.enable_rank0_init`:

```mermaid
flowchart TB
    Start["_build_model_optimizer()"] --> RankCheck{"enable_rank0_init?"}
    
    RankCheck -->|Yes| Rank0Check{"FSDP rank == 0?"}
    RankCheck -->|No| AllLoad["All ranks load model<br/>from_pretrained()"]
    
    Rank0Check -->|Yes| LoadModel["Rank 0 loads model<br/>from_pretrained()<br/>device_map='cpu'"]
    Rank0Check -->|No| EmptyWeights["Other ranks use<br/>init_empty_weights()<br/>from_config()"]
    
    LoadModel --> SyncStates["Set sync_module_states=True<br/>param_init_fn for ranks > 0"]
    EmptyWeights --> SyncStates
    AllLoad --> NoSync["Set sync_module_states=False<br/>param_init_fn=None"]
    
    SyncStates --> ApplyLoRA{"Is LoRA enabled?"}
    NoSync --> ApplyLoRA
    
    ApplyLoRA -->|Yes| LoRAConfig["Create LoraConfig<br/>get_peft_model()"]
    ApplyLoRA -->|No| SkipLoRA["Skip LoRA"]
    
    LoRAConfig --> WrapFSDP["Wrap in FSDP<br/>with auto_wrap_policy"]
    SkipLoRA --> WrapFSDP
    
    WrapFSDP --> CreateOptim["Create Optimizer<br/>AdamW or AnyPrecisionAdamW"]
    CreateOptim --> CreateScheduler["Create LR Scheduler<br/>constant or cosine"]
    CreateScheduler --> OffloadCheck{"Offload enabled?"}
    
    OffloadCheck -->|"offload_params"| OffloadParams["offload_fsdp_model()"]
    OffloadCheck -->|"offload_optimizer"| OffloadOptimizer["offload_fsdp_optimizer()"]
    OffloadCheck -->|No| Complete["Model Ready"]
    
    OffloadParams --> Complete
    OffloadOptimizer --> Complete
```

**Sources:** [verl/workers/fsdp_workers.py:159-380]()

### FSDP Wrapping Policy

The auto-wrap policy determines which modules get wrapped with FSDP:

| Policy Type | Condition | Target Modules |
|-------------|-----------|----------------|
| **Transformer Policy** | Always applied | Classes in `model._no_split_modules` (e.g., transformer blocks) |
| **Lambda Policy** | `is_lora_model=True` | Leaf modules with trainable weights (LoRA A/B matrices) |
| **Combined Policy** | Multiple policies | Uses `_or_policy` to combine both |

**Sources:** [verl/utils/fsdp_utils.py:53-92]()

## Mixed Precision Configuration

FSDP supports fine-grained mixed precision control through `FSDPConfig`:

| Config Parameter | Default | Purpose | Common Values |
|-----------------|---------|---------|---------------|
| `mp_param_dtype` | `"bfloat16"` | Parameter storage dtype | `"float32"`, `"bfloat16"`, `"float16"` |
| `mp_reduce_dtype` | `"float32"` | Gradient reduction dtype | `"float32"`, `"bfloat16"` |
| `mp_buffer_dtype` | `"float32"` | Buffer dtype | `"float32"`, `"bfloat16"` |
| `torch_dtype` | `None` | Model initialization dtype | Auto-determined by role |

**Sources:** [verl/workers/fsdp_workers.py:278-283]()

## Training and Inference Lifecycle

### Update Actor Operation Flow

```mermaid
sequenceDiagram
    participant Trainer as RayPPOTrainer
    participant Worker as FSDPWorker
    participant FSDP as FSDP Module
    participant Actor as DataParallelPPOActor
    participant Ulysses as UlyssesShardingManager
    
    Trainer->>Worker: update_actor(data)
    
    Note over Worker: Process multi-modal inputs<br/>_process_multi_modal_inputs()
    Worker->>Worker: data.to(cuda)
    
    alt Param offload enabled
        Worker->>FSDP: load_fsdp_model()
    end
    
    alt Optimizer offload enabled
        Worker->>Worker: load_fsdp_optimizer()
    end
    
    Worker->>Ulysses: __enter__()
    Note over Ulysses: Apply sequence parallelism
    
    Worker->>Ulysses: preprocess_data(data)
    Worker->>Actor: update_policy(data)
    
    Note over Actor: Forward pass<br/>Compute policy loss<br/>Backward pass<br/>Optimizer step
    
    Actor-->>Worker: Return metrics
    
    Worker->>Worker: Compute MFU and memory metrics
    Worker->>Worker: lr_scheduler.step()
    
    Worker->>Ulysses: __exit__()
    
    alt Param offload enabled
        Worker->>FSDP: offload_fsdp_model()
    end
    
    alt Optimizer offload enabled
        Worker->>Worker: offload_fsdp_optimizer()
    end
    
    Worker->>Worker: output.to(cpu)
    Worker-->>Trainer: Return metrics
```

**Sources:** [verl/workers/fsdp_workers.py:550-601]()

### Generate Sequences Operation Flow

```mermaid
sequenceDiagram
    participant Trainer as RayPPOTrainer
    participant Worker as FSDPWorker
    participant ShardMgr as FSDPVLLMShardingManager
    participant vLLM as vLLM Engine
    participant Rollout as vLLMRollout
    
    Trainer->>Worker: prepare_rollout_engine()
    Worker->>ShardMgr: load_vllm_and_sync_weights()
    
    Note over ShardMgr: torch.cuda.empty_cache()
    
    alt Param offload and not LoRA
        ShardMgr->>ShardMgr: load_fsdp_model()
    end
    
    ShardMgr->>vLLM: wake_up(tags=["weights"])
    
    alt LoRA enabled
        ShardMgr->>ShardMgr: _collect_lora_weights()
        ShardMgr->>vLLM: add_lora(TensorLoRARequest)
    else Full model
        ShardMgr->>ShardMgr: get_model_state_dict()
        ShardMgr->>vLLM: model.load_weights()
    end
    
    ShardMgr->>vLLM: wake_up(tags=["kv_cache"])
    
    alt Param offload and not LoRA
        ShardMgr->>ShardMgr: offload_fsdp_model()
    end
    
    Note over ShardMgr: Set generation RNG state
    
    Trainer->>Worker: generate_sequences(prompts)
    Worker->>ShardMgr: preprocess_data(prompts)
    Note over ShardMgr: all_gather_data_proto<br/>across TP group
    
    Worker->>Rollout: generate_sequences(prompts)
    Rollout->>vLLM: generate()
    vLLM-->>Rollout: completions
    Rollout-->>Worker: output DataProto
    
    Worker->>ShardMgr: postprocess_data(output)
    Note over ShardMgr: Chunk by TP rank
    
    Worker-->>Trainer: Return sequences
    
    Trainer->>Worker: release_rollout_engine()
    Worker->>ShardMgr: offload_vllm()
    ShardMgr->>vLLM: sleep(level=1)
    Note over ShardMgr: torch.cuda.empty_cache()
    Note over ShardMgr: Restore training RNG state
```

**Sources:** [verl/workers/fsdp_workers.py:603-630](), [verl/workers/sharding_manager/fsdp_vllm.py:167-228]()

## Memory Management Overview

### Offloading Mechanisms

EasyR1 provides multiple levels of memory offloading:

| Offload Type | Configuration Flag | Affected Component | Trigger Points |
|--------------|-------------------|-------------------|----------------|
| **FSDP CPU Offload** | `FSDPConfig.enable_cpu_offload` | FSDP flat parameters | Automatic by FSDP |
| **Manual Param Offload** | `OffloadConfig.offload_params` | FSDP model parameters | Before/after update/compute |
| **Optimizer Offload** | `OffloadConfig.offload_optimizer` | Optimizer state tensors | Before/after update |
| **vLLM Offload** | Always enabled | vLLM KV cache and weights | Before training, after generation |

**Notes:**
- FSDP CPU offload (`CPUOffload(offload_params=True)`) cannot be used with gradient accumulation
- Manual param offload is implemented through `offload_fsdp_model()` and `load_fsdp_model()`
- vLLM offload uses `inference_engine.sleep(level=1)` to free GPU memory

**Sources:** [verl/workers/fsdp_workers.py:298-301](), [verl/workers/fsdp_workers.py:368-374](), [verl/utils/fsdp_utils.py:96-166]()

### Memory Lifecycle Example

The following shows when parameters are loaded/offloaded during a typical training step:

```mermaid
gantt
    title Actor Update with Offloading
    dateFormat X
    axisFormat %s
    
    section Preparation
    Process multi-modal inputs :0, 1
    Data to GPU :1, 2
    Load FSDP model (if offloaded) :2, 3
    Load optimizer (if offloaded) :3, 4
    
    section Training
    Ulysses preprocessing :4, 5
    Actor forward pass :5, 7
    Compute policy loss :7, 8
    Backward pass :8, 10
    Optimizer step :10, 11
    LR scheduler step :11, 12
    
    section Cleanup
    Offload FSDP model (if enabled) :12, 13
    Offload optimizer (if enabled) :13, 14
    Data to CPU :14, 15
```

**Sources:** [verl/workers/fsdp_workers.py:550-601]()

## Checkpointing in Distributed Setting

### Checkpoint Structure

For FSDP-based training, checkpoints are saved per-rank with the following structure:

```
checkpoint_dir/
├── model_world_size_8_rank_0.pt      # Rank 0 model shard
├── model_world_size_8_rank_1.pt      # Rank 1 model shard
├── ...
├── model_world_size_8_rank_7.pt      # Rank 7 model shard
├── optim_world_size_8_rank_0.pt      # Rank 0 optimizer shard
├── ...
├── optim_world_size_8_rank_7.pt      # Rank 7 optimizer shard
├── extra_state_world_size_8_rank_0.pt  # LR scheduler + RNG state
├── ...
├── extra_state_world_size_8_rank_7.pt
├── huggingface/                       # HF config for merging
│   ├── config.json
│   ├── generation_config.json
│   └── tokenizer files
└── lora_adapter/                      # If LoRA enabled
    ├── adapter_model.safetensors
    └── adapter_config.json
```

**Sources:** [verl/utils/checkpoint/fsdp_checkpoint_manager.py:90-158]()

### Save and Load Operations

| Operation | Performed By | Synchronized | CPU Offload Option |
|-----------|--------------|--------------|-------------------|
| **Save checkpoint** | All ranks independently | `dist.barrier()` before and after | `StateDictOptions(cpu_offload=True)` |
| **Load checkpoint** | All ranks independently | No explicit barrier needed | `StateDictOptions(cpu_offload=True)` |
| **Save HF config** | Rank 0 only | N/A | N/A |
| **Save LoRA adapter** | All ranks gather, rank 0 saves | `dist.barrier()` | LoRA weights converted to full tensors |

**Sources:** [verl/utils/checkpoint/fsdp_checkpoint_manager.py:61-158]()

## Configuration Parameters

### FSDP Configuration

Key parameters in `FSDPConfig` that control distributed behavior:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `fsdp_size` | `int` | `0` | FSDP dimension size for HSDP; 0 means pure FSDP |
| `enable_full_shard` | `bool` | `True` | Use FULL_SHARD vs SHARD_GRAD_OP |
| `enable_cpu_offload` | `bool` | `False` | Use FSDP's built-in CPU offload |
| `enable_rank0_init` | `bool` | `False` | Load model only on rank 0, broadcast to others |
| `use_orig_params` | `bool` | `False` | Preserve original parameter objects |
| `mp_param_dtype` | `str` | `"bfloat16"` | Mixed precision parameter dtype |
| `mp_reduce_dtype` | `str` | `"float32"` | Mixed precision reduce dtype |
| `mp_buffer_dtype` | `str` | `"float32"` | Mixed precision buffer dtype |

**Sources:** [verl/workers/actor/config.py]()

### Worker Configuration

Key parameters in `WorkerConfig` for distributed training:

| Parameter | Component | Default | Description |
|-----------|-----------|---------|-------------|
| `actor.global_batch_size` | Actor | Required | Total batch size across all GPUs |
| `actor.micro_batch_size_per_device_for_update` | Actor | Required | Micro batch size for gradient accumulation |
| `actor.ulysses_size` | Actor | `1` | Sequence parallelism degree |
| `rollout.tensor_parallel_size` | Rollout | `1` | vLLM tensor parallelism degree |
| `rollout.n` | Rollout | `1` | Number of samples per prompt (affects batch size) |

**Sources:** [verl/workers/config.py:40-55](), [verl/workers/fsdp_workers.py:118-158]()

## Summary

EasyR1's distributed training infrastructure combines:

1. **PyTorch FSDP** for efficient model sharding and training across multiple GPUs/nodes
2. **vLLM** for fast sequence generation with tensor parallelism
3. **FSDPVLLMShardingManager** to synchronize weights between FSDP and vLLM
4. **Flexible memory management** through parameter and optimizer offloading
5. **Mixed precision training** with fine-grained dtype control
6. **SPMD checkpointing** with per-rank shards for scalability

The system supports various sharding strategies (FULL_SHARD, HYBRID_SHARD, etc.) and can be configured for different hardware setups through the device mesh and configuration parameters. Memory efficiency is achieved through multiple offloading mechanisms that move parameters between CPU and GPU as needed.

For implementation details on specific components, refer to the child pages of this section.

---

