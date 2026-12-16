<!-- source: DeepWiki mcp.deepwiki.com · repo hiyouga/EasyR1 · page 8 Model Management · fetched 2026-11-13 -->

# Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/baselines.md](assets/baselines.md)
- [examples/qwen2_5_vl_7b_geo3k_cispo.sh](examples/qwen2_5_vl_7b_geo3k_cispo.sh)
- [examples/qwen2_5_vl_7b_geo3k_gspo.sh](examples/qwen2_5_vl_7b_geo3k_gspo.sh)
- [examples/qwen2_5_vl_7b_geo3k_sapo.sh](examples/qwen2_5_vl_7b_geo3k_sapo.sh)
- [scripts/model_merger.py](scripts/model_merger.py)
- [verl/utils/checkpoint/fsdp_checkpoint_manager.py](verl/utils/checkpoint/fsdp_checkpoint_manager.py)
- [verl/utils/fsdp_utils.py](verl/utils/fsdp_utils.py)
- [verl/workers/actor/__init__.py](verl/workers/actor/__init__.py)
- [verl/workers/config.py](verl/workers/config.py)
- [verl/workers/sharding_manager/fsdp_vllm.py](verl/workers/sharding_manager/fsdp_vllm.py)

</details>



Model Management encompasses the complete lifecycle of models in EasyR1, from initialization through checkpointing, merging, and deployment. This page provides an overview of how models are persisted, merged, and managed throughout the training process, with detailed implementations covered in the child pages.

**Key Components:**

| Component | Purpose | Detailed Page |
|-----------|---------|---------------|
| **Checkpointing** | Save/load distributed FSDP model and optimizer states | [Checkpointing](#8.1) |
| **Model Merging** | Consolidate FSDP shards into HuggingFace format | [Model Merging](#8.2) |
| **LoRA Support** | Efficient fine-tuning with adapter weights | [LoRA and PEFT Support](#8.3) |
| **VLM Support** | Special handling for vision-language models | [Vision-Language Model Support](#8.4) |

For details on the FSDP worker implementation that manages models during training, see [Distributed Training Details](#7). For information about the training pipeline that uses these models, see [Training Pipeline](#6).

## System Architecture

Model management in EasyR1 is built around three core subsystems that coordinate to provide efficient model persistence and deployment capabilities.

### Model Management Architecture

```mermaid
graph TB
    subgraph "Training Process"
        FSDPWorker["FSDPWorker<br/>(FSDP-wrapped models)"]
        ShardingMgr["FSDPVLLMShardingManager<br/>(Weight synchronization)"]
        vLLMEngine["vLLM LLM Engine<br/>(Inference)"]
    end
    
    subgraph "Persistence Layer"
        CkptMgr["FSDPCheckpointManager<br/>(Save/load operations)"]
        CkptFiles["Checkpoint Files<br/>(model_world_size_N_rank_M.pt)"]
        HFMeta["HuggingFace Metadata<br/>(config.json, tokenizer)"]
        LoRAAdapter["LoRA Adapter<br/>(adapter_model.safetensors)"]
    end
    
    subgraph "Merge & Deploy"
        Merger["model_merger.py<br/>(Consolidation script)"]
        MergedModel["Merged Model<br/>(HuggingFace format)"]
        HFHub["HuggingFace Hub<br/>(Optional upload)"]
    end
    
    FSDPWorker -->|"save_checkpoint()"| CkptMgr
    CkptMgr --> CkptFiles
    CkptMgr --> HFMeta
    CkptMgr --> LoRAAdapter
    
    ShardingMgr -->|"_sync_weight_to_vllm()"| vLLMEngine
    ShardingMgr -->|"_collect_lora_weights()"| LoRAAdapter
    
    CkptFiles -->|"Load all shards"| Merger
    HFMeta -->|"Load config"| Merger
    Merger --> MergedModel
    MergedModel -->|"Optional"| HFHub
    
    FSDPWorker -->|"load_checkpoint()"| CkptMgr
    CkptFiles -->|"Restore state"| CkptMgr
```

**Sources:** [verl/utils/checkpoint/fsdp_checkpoint_manager.py:37-159](), [verl/workers/sharding_manager/fsdp_vllm.py:44-227](), [scripts/model_merger.py:53-187]()

### Key Code Entities

The following classes and modules implement model management functionality:

```mermaid
graph TB
    subgraph "verl/utils/checkpoint/"
        FSDPCkptMgr["FSDPCheckpointManager<br/>save_checkpoint()<br/>load_checkpoint()"]
        BaseCkptMgr["BaseCheckpointManager<br/>get_rng_state()<br/>load_rng_state()"]
    end
    
    subgraph "verl/workers/sharding_manager/"
        FSDPVLLMShard["FSDPVLLMShardingManager<br/>_sync_weight_to_vllm()<br/>_collect_lora_weights()<br/>load_vllm_and_sync_weights()<br/>offload_vllm()"]
        BaseShard["BaseShardingManager"]
    end
    
    subgraph "scripts/"
        ModelMerger["model_merger.py<br/>merge_by_placement()<br/>upload_model_to_huggingface()"]
    end
    
    subgraph "verl/utils/"
        FSDPUtils["fsdp_utils.py<br/>offload_fsdp_model()<br/>load_fsdp_model()<br/>offload_fsdp_submodule()<br/>load_fsdp_submodule()"]
    end
    
    subgraph "PyTorch FSDP"
        FSDP["FullyShardedDataParallel"]
        DTensor["DTensor<br/>_local_tensor<br/>device_mesh<br/>placements"]
        StateDictAPI["get_model_state_dict()<br/>get_state_dict()<br/>set_state_dict()"]
    end
    
    subgraph "PEFT Library"
        PeftModel["PeftModel"]
        PeftAPI["get_peft_model_state_dict()"]
    end
    
    FSDPCkptMgr -->|"inherits"| BaseCkptMgr
    FSDPVLLMShard -->|"inherits"| BaseShard
    
    FSDPCkptMgr -->|"uses"| StateDictAPI
    FSDPCkptMgr -->|"wraps"| FSDP
    FSDPCkptMgr -->|"handles"| PeftModel
    FSDPCkptMgr -->|"calls"| PeftAPI
    
    FSDPVLLMShard -->|"wraps"| FSDP
    FSDPVLLMShard -->|"uses"| FSDPUtils
    FSDPVLLMShard -->|"uses"| StateDictAPI
    FSDPVLLMShard -->|"uses"| PeftAPI
    
    ModelMerger -->|"loads"| DTensor
    ModelMerger -->|"processes"| StateDictAPI
    
    StateDictAPI -->|"returns"| DTensor
```

**Sources:** [verl/utils/checkpoint/fsdp_checkpoint_manager.py:37-59](), [verl/workers/sharding_manager/fsdp_vllm.py:44-227](), [verl/utils/fsdp_utils.py:1-200](), [scripts/model_merger.py:1-187]()

## Checkpointing Overview

EasyR1 uses a distributed checkpoint format where each FSDP rank saves its own shard of model and optimizer states. This enables scalable checkpointing for large models while maintaining compatibility with the HuggingFace ecosystem.

### Checkpoint Directory Structure

```
checkpoint_dir/
├── model_world_size_8_rank_0.pt          # Model shard for rank 0
├── model_world_size_8_rank_1.pt          # Model shard for rank 1
├── ...
├── model_world_size_8_rank_7.pt          # Model shard for rank 7
├── optim_world_size_8_rank_0.pt          # Optimizer shard for rank 0
├── ...
├── extra_state_world_size_8_rank_0.pt    # Extra state for rank 0
├── ...
├── huggingface/                          # HuggingFace metadata (rank 0 only)
│   ├── config.json
│   ├── generation_config.json
│   └── tokenizer files
└── lora_adapter/                         # LoRA weights (if applicable)
    ├── adapter_model.safetensors
    └── adapter_config.json
```

The `FSDPCheckpointManager` class implements checkpoint save/load operations using PyTorch's distributed checkpoint APIs (`get_state_dict()`, `set_state_dict()`) with CPU offloading support. Model parameters are stored as `DTensor` objects that encode sharding metadata via `device_mesh` and `placements` attributes.

**Key Features:**

- **Distributed Saving**: Each rank saves its shard independently using `model_world_size_N_rank_M.pt` naming convention
- **Extra States**: LR scheduler state and RNG states saved for reproducibility
- **HuggingFace Metadata**: Rank 0 saves config/tokenizer to enable model merging
- **LoRA Support**: Adapter weights collected via `get_peft_model_state_dict()` and saved in SafeTensors format

For detailed implementation, see [Checkpointing](#8.1).

**Sources:** [verl/utils/checkpoint/fsdp_checkpoint_manager.py:37-159]()

## Model Merging Overview

The `scripts/model_merger.py` script consolidates distributed checkpoint shards into a single HuggingFace-compatible model. The merger loads all rank checkpoints, extracts `DTensor` placement metadata from the `device_mesh`, and merges shards according to their placement types.

### Merge Process

```mermaid
graph TB
    Script["python scripts/model_merger.py<br/>--local_dir checkpoint_dir"]
    
    DetectShards["Scan for model_world_size_N_rank_M.pt<br/>Determine world_size and mesh topology"]
    
    LoadParallel["ThreadPoolExecutor:<br/>Load all rank checkpoints in parallel"]
    
    ExtractMetadata["From rank 0 DTensor:<br/>device_mesh.mesh<br/>device_mesh.mesh_dim_names<br/>tensor.placements"]
    
    MergeByPlacement["For each parameter:<br/>merge_by_placement(tensors, placement)"]
    
    Replicate["Replicate() → tensors[0]"]
    Shard["Shard(dim=N) → torch.cat(tensors, dim=N)"]
    
    CreateModel["AutoClass.from_config()<br/>Load HF metadata"]
    
    SaveHF["model.save_pretrained()<br/>checkpoint_dir/huggingface/"]
    
    OptionalUpload["Optional: HfApi.upload_folder()"]
    
    Script --> DetectShards
    DetectShards --> LoadParallel
    LoadParallel --> ExtractMetadata
    ExtractMetadata --> MergeByPlacement
    MergeByPlacement --> Replicate
    MergeByPlacement --> Shard
    Replicate --> CreateModel
    Shard --> CreateModel
    CreateModel --> SaveHF
    SaveHF --> OptionalUpload
```

**Key Functions:**

- `merge_by_placement(tensors, placement)`: Consolidates tensor shards based on `Replicate()` or `Shard(dim=N)` placement [scripts/model_merger.py:33-41]()
- `upload_model_to_huggingface(local_path, remote_path)`: Uploads merged model to HuggingFace Hub [scripts/model_merger.py:44-50]()

For detailed implementation and DTensor handling, see [Model Merging](#8.2).

**Sources:** [scripts/model_merger.py:33-187]()

## LoRA and PEFT Overview

EasyR1 supports LoRA (Low-Rank Adaptation) for parameter-efficient fine-tuning via the PEFT library. When a model is wrapped with `PeftModel`, special handling is required during checkpointing and weight synchronization with vLLM.

### LoRA Checkpoint Handling

LoRA models use a hybrid approach where:
- Base model weights remain frozen and sharded via FSDP
- LoRA adapter weights (A/B matrices) are trainable and also sharded via FSDP
- During checkpointing, adapter weights are collected from all ranks using `get_peft_model_state_dict()`
- DTensors are converted to full tensors via `.full_tensor()` and saved in SafeTensors format

The checkpoint structure includes:
```
checkpoint_dir/
├── model_world_size_N_rank_M.pt    # Contains both base model + LoRA shards
└── lora_adapter/
    ├── adapter_model.safetensors    # Merged LoRA weights (rank 0)
    └── adapter_config.json          # PEFT config
```

### LoRA Weight Synchronization

The `FSDPVLLMShardingManager` handles LoRA weight synchronization to vLLM using `TensorLoRARequest`:

```mermaid
graph LR
    FSDP["FSDP Model<br/>(PeftModel)"]
    
    CollectLoRA["_collect_lora_weights()<br/>Per-layer collection"]
    
    DTensorToFull["DTensor.full_tensor()<br/>.detach().cpu()"]
    
    LoRARequest["TensorLoRARequest<br/>(lora_tensors=weights)"]
    
    vLLMEngine["llm_engine.add_lora()<br/>Load into vLLM"]
    
    FSDP --> CollectLoRA
    CollectLoRA --> DTensorToFull
    DTensorToFull --> LoRARequest
    LoRARequest --> vLLMEngine
```

LoRA synchronization is more efficient than full model sync since only adapter weights (<100MB for typical configs) need to be transferred, compared to ~14GB for a 7B base model.

For detailed implementation, see [LoRA and PEFT Support](#8.3).

**Sources:** [verl/utils/checkpoint/fsdp_checkpoint_manager.py:128-157](), [verl/workers/sharding_manager/fsdp_vllm.py:102-158]()

## Vision-Language Model Support

Vision-language models (VLMs) like Qwen2-VL and Qwen3-VL require special handling during model management due to their vision tower components and multi-modal embeddings.

### VLM-Specific Components

VLMs contain additional components beyond standard language models:

```mermaid
graph TB
    subgraph "VLM Architecture"
        VisionTower["Vision Tower<br/>(Image/Video Encoder)"]
        LanguageModel["Language Model<br/>(Transformer)"]
        ModalityEmbed["Modality Embeddings<br/>(Image/Video/Text)"]
    end
    
    subgraph "Checkpoint Handling"
        AllComponents["All components saved in<br/>model_world_size_N_rank_M.pt"]
        HFConfig["config.json includes<br/>vision_config"]
        Processor["ProcessorMixin saved<br/>for image preprocessing"]
    end
    
    VisionTower --> AllComponents
    LanguageModel --> AllComponents
    ModalityEmbed --> AllComponents
    
    AllComponents --> HFConfig
    AllComponents --> Processor
```

The `FSDPCheckpointManager` automatically handles VLM components:
- Vision tower parameters are included in FSDP shards
- Processor (for image/video preprocessing) is saved alongside tokenizer
- Config includes `vision_config` for vision tower architecture

### VLM Model Merging

The `model_merger.py` script detects VLM architectures via the `architectures` field in `config.json` and uses `AutoModelForImageTextToText` to load the merged model:

```python
# From scripts/model_merger.py:164-173
if "ForTokenClassification" in architectures[0]:
    AutoClass = AutoModelForTokenClassification
elif "ForConditionalGeneration" in architectures[0]:
    AutoClass = AutoModelForImageTextToText
elif "ForCausalLM" in architectures[0]:
    AutoClass = AutoModelForCausalLM
```

For detailed VLM-specific handling including position ID generation and multi-modal embeddings, see [Vision-Language Model Support](#8.4).

**Sources:** [scripts/model_merger.py:163-176](), [verl/utils/checkpoint/fsdp_checkpoint_manager.py:120-126]()

## Model Lifecycle Workflow

The complete model lifecycle from initialization through deployment:

```mermaid
graph TB
    Init["Model Initialization"]
    LoadPretrained["AutoModelForCausalLM.from_pretrained()<br/>or AutoModelForImageTextToText"]
    
    ApplyLoRA{"worker.actor.model.lora.enable?"}
    WrapPEFT["get_peft_model(model, lora_config)"]
    
    WrapFSDP["FSDP(model)<br/>with auto_wrap_policy"]
    
    Training["Training Loop<br/>(RayPPOTrainer)"]
    
    TrainStep["Training Step:<br/>- vLLMRollout.generate_sequences()<br/>- FSDPWorker.update_actor()"]
    
    CheckSave{"global_step % save_freq == 0?"}
    
    SaveCkpt["FSDPCheckpointManager.save_checkpoint():<br/>- Each rank saves model shard<br/>- Rank 0 saves HF metadata<br/>- If LoRA: save adapter weights"]
    
    TrainingDone["Training Complete"]
    
    MergeStep["python scripts/model_merger.py<br/>--local_dir checkpoint_dir"]
    
    MergeProcess["- Load all rank PT files<br/>- Extract DTensor placements<br/>- merge_by_placement()<br/>- AutoClass.from_config()<br/>- model.save_pretrained()"]
    
    Deployment["Deployment Options"]
    
    LocalInference["Local:<br/>AutoModel.from_pretrained(merged_dir)"]
    
    HFUpload["HuggingFace Hub:<br/>python scripts/model_merger.py<br/>--hf_upload_path user/repo"]
    
    Init --> LoadPretrained
    LoadPretrained --> ApplyLoRA
    ApplyLoRA -->|"Yes"| WrapPEFT
    ApplyLoRA -->|"No"| WrapFSDP
    WrapPEFT --> WrapFSDP
    
    WrapFSDP --> Training
    Training --> TrainStep
    TrainStep --> CheckSave
    CheckSave -->|"Yes"| SaveCkpt
    CheckSave -->|"No"| TrainStep
    SaveCkpt --> TrainStep
    
    TrainStep --> TrainingDone
    TrainingDone --> MergeStep
    MergeStep --> MergeProcess
    MergeProcess --> Deployment
    
    Deployment --> LocalInference
    Deployment --> HFUpload
```

**Sources:** [verl/utils/checkpoint/fsdp_checkpoint_manager.py:37-159](), [scripts/model_merger.py:53-187]()

## Configuration

Model management behavior is controlled through the configuration hierarchy:

### Checkpoint Configuration

```yaml
trainer:
  save_freq: 100                    # Save checkpoint every N steps
  experiment_name: qwen2_vl_geo     # Checkpoint directory name
  load_checkpoint_path: null        # Path to resume from (auto-detects latest if null)
```

The checkpoint directory path is constructed as:
```
{trainer.log_dir}/{trainer.experiment_name}/global_step_{step}/
```

**Sources:** [verl/workers/config.py:40-55]() (inferred from configuration structure)

### LoRA Configuration

```yaml
worker:
  actor:
    model:
      lora:
        enable: true
        r: 8                        # LoRA rank
        lora_alpha: 16              # Scaling factor
        target_modules:             # Modules to apply LoRA
          - q_proj
          - v_proj
        lora_dropout: 0.05
```

**Sources:** [verl/workers/actor/config.py:15-25]() (inferred from imports)

### FSDP Configuration

```yaml
worker:
  actor:
    fsdp:
      offload_params: true          # CPU offload for parameters
      offload_optimizer: true       # CPU offload for optimizer states
```

Parameter offloading enables training larger models by moving inactive parameters to CPU memory. The `FSDPVLLMShardingManager` uses these settings during weight synchronization.

**Sources:** [verl/workers/config.py:40-55](), [verl/utils/fsdp_utils.py:96-200]()

## Performance Considerations

Model management operations have significant performance implications:

**Checkpoint I/O:**

- **Parallel Loading**: The merger uses `ThreadPoolExecutor` to load multiple checkpoint shards concurrently [scripts/model_merger.py:111-113]()
- **CPU Offloading**: `StateDictOptions(cpu_offload=True)` reduces GPU memory pressure during checkpoint operations [verl/utils/checkpoint/fsdp_checkpoint_manager.py:99]()
- **Distributed Barriers**: `dist.barrier()` calls ensure synchronization but add latency; placed strategically to minimize wait time [verl/utils/checkpoint/fsdp_checkpoint_manager.py:92]()

**Weight Synchronization:**

- **LoRA Efficiency**: Syncing only LoRA adapter weights (typically <100MB) is much faster than full model sync (7B model = ~14GB) [verl/workers/sharding_manager/fsdp_vllm.py:102-129]()
- **Per-Layer Processing**: Breaking LoRA sync into per-layer operations prevents GPU OOM but increases iteration overhead [verl/workers/sharding_manager/fsdp_vllm.py:106-128]()
- **Cache Management**: Strategic `torch.cuda.empty_cache()` calls enable smooth transitions between FSDP and vLLM memory allocators [verl/workers/sharding_manager/fsdp_vllm.py:163]()

**Model Size Impact:**

From baseline measurements in [assets/baselines.md]():

| Model Size | Checkpoint Size | Merge Time | Peak Memory During Merge |
|------------|-----------------|------------|--------------------------|
| 3B params | ~6GB per rank | ~2 minutes | ~30GB CPU RAM |
| 7B params | ~14GB per rank | ~5 minutes | ~60GB CPU RAM |
| 32B params | ~64GB per rank | ~20 minutes | ~250GB CPU RAM |

**Sources:** [assets/baselines.md:1-79](), [scripts/model_merger.py:111-113](), [verl/workers/sharding_manager/fsdp_vllm.py:163-209]()

---

