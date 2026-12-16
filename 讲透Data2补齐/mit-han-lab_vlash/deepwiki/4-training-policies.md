<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/vlash · page 4 Training Policies · fetched 2026-11-22 -->

# Training Policies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [vlash/train.py](vlash/train.py)

</details>



## Purpose and Scope

This page provides a comprehensive guide to training Vision-Language-Action (VLA) policies using the VLASH framework. It covers the complete training pipeline from configuration to checkpointing, including VLASH's core training innovations: temporal delay augmentation for asynchronous inference and parameter-efficient LoRA fine-tuning.

For information about running trained policies on robots, see [Running Inference](#5). For details on specific configuration parameters, see [Training Configuration Reference](#4.5).

## Training Pipeline Architecture

The training system orchestrates dataset loading, policy initialization, optimization, and checkpointing through the `train()` function in [vlash/train.py:285-587]().

```mermaid
graph TB
    subgraph "Configuration Layer"
        Config["VLASHTrainConfig<br/>examples/train/pi05/async.yaml"]
        PolicyCfg["policy config"]
        DatasetCfg["dataset config"]
        LoraCfg["lora config"]
        OptimCfg["optimizer config"]
    end
    
    subgraph "Dataset Pipeline"
        DatasetMeta["LeRobotDatasetMetadata"]
        DeltaTS["resolve_delta_timestamps()"]
        VLASHDataset["VLASHDataset<br/>Temporal Delay Augmentation"]
        DataLoader["torch.utils.data.DataLoader"]
    end
    
    subgraph "Model Pipeline"
        MakePolicy["make_policy()"]
        BasePolicy["PreTrainedPolicy<br/>pi0_base / pi05_base"]
        ApplyLora["apply_lora()"]
        LoraPolicy["Policy + LoRA Adapters"]
    end
    
    subgraph "Optimization Pipeline"
        Optimizer["make_optimizer_and_scheduler()"]
        AdamW["AdamW Optimizer"]
        LRScheduler["Cosine Decay + Warmup"]
    end
    
    subgraph "Training Loop"
        CycleDL["cycle(dataloader)"]
        UpdatePolicy["update_policy()<br/>Forward + Backward"]
        GradAccum["Gradient Accumulation<br/>grad_accum_steps"]
        OptimizerStep["Optimizer Step"]
    end
    
    subgraph "Checkpointing"
        CheckpointSave["save_checkpoint()"]
        MergedModel["Merged Model<br/>(inference-ready)"]
        LoraAdapters["LoRA Adapters<br/>(training resume)"]
    end
    
    Config --> PolicyCfg
    Config --> DatasetCfg
    Config --> LoraCfg
    Config --> OptimCfg
    
    DatasetCfg --> DatasetMeta
    DatasetMeta --> DeltaTS
    DeltaTS --> VLASHDataset
    VLASHDataset --> DataLoader
    
    PolicyCfg --> MakePolicy
    MakePolicy --> BasePolicy
    BasePolicy --> ApplyLora
    LoraCfg --> ApplyLora
    ApplyLora --> LoraPolicy
    
    OptimCfg --> Optimizer
    Optimizer --> AdamW
    Optimizer --> LRScheduler
    
    DataLoader --> CycleDL
    CycleDL --> UpdatePolicy
    LoraPolicy --> UpdatePolicy
    UpdatePolicy --> GradAccum
    GradAccum --> OptimizerStep
    AdamW --> OptimizerStep
    LRScheduler --> OptimizerStep
    
    LoraPolicy --> CheckpointSave
    AdamW --> CheckpointSave
    LRScheduler --> CheckpointSave
    CheckpointSave --> MergedModel
    CheckpointSave --> LoraAdapters
```

**Sources:** [vlash/train.py:285-587]()

## Configuration System

Training configurations are defined in YAML files and parsed into `VLASHTrainConfig` objects. The configuration system provides declarative control over all aspects of training.

```mermaid
graph LR
    subgraph "Configuration Components"
        VLASHTrainConfig["VLASHTrainConfig"]
        
        TrainingParams["Training Parameters<br/>steps, batch_size<br/>grad_accum_steps"]
        DatasetConfig["dataset<br/>repo_id, episodes<br/>video_backend"]
        PolicyConfig["policy<br/>name, pretrained_model<br/>n_action_steps"]
        LoraConfig["lora<br/>enable, r, alpha<br/>target_modules"]
        OptimizerConfig["optimizer<br/>lr, weight_decay<br/>grad_clip_norm"]
        SchedulerConfig["lr_scheduler<br/>warmup_steps<br/>decay_steps"]
        MaxDelay["max_delay_steps<br/>Temporal Offset Range"]
        WandbConfig["wandb<br/>enable, project"]
    end
    
    VLASHTrainConfig --> TrainingParams
    VLASHTrainConfig --> DatasetConfig
    VLASHTrainConfig --> PolicyConfig
    VLASHTrainConfig --> LoraConfig
    VLASHTrainConfig --> OptimizerConfig
    VLASHTrainConfig --> SchedulerConfig
    VLASHTrainConfig --> MaxDelay
    VLASHTrainConfig --> WandbConfig
```

### Key Configuration Parameters

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `steps` | Total optimizer updates | 50000 |
| `batch_size` | Batch size per GPU | 8 |
| `grad_accum_steps` | Gradient accumulation steps | 2 |
| `max_delay_steps` | Temporal delay augmentation range | 8 (async), 0 (sync) |
| `lora.enable` | Enable LoRA fine-tuning | true |
| `lora.r` | LoRA rank | 16 |
| `lora.alpha` | LoRA scaling factor | 16 |
| `save_freq` | Checkpoint save frequency | 10000 |
| `log_freq` | Logging frequency | 100 |

**Sources:** [vlash/train.py:64](), [README.md:54-60]()

## Temporal Delay Augmentation

VLASH's core training innovation is temporal delay augmentation, implemented in `VLASHDataset`. This trains policies to predict future states from stale observations, essential for asynchronous deployment.

### How Temporal Delay Works

```mermaid
sequenceDiagram
    participant Dataset as "VLASHDataset"
    participant Sampler as "Episode Sampler"
    participant Augment as "Temporal Offset"
    participant Policy as "Policy Network"
    
    Note over Dataset,Policy: Training with max_delay_steps=8
    
    Sampler->>Dataset: Request frame idx=100
    Dataset->>Augment: Generate random offset ∈ [0, 8]
    Augment-->>Dataset: offset = 5
    
    Note over Dataset: Original query: [100, 101, ..., 149]<br/>Shifted query: [105, 106, ..., 154]
    
    Dataset->>Dataset: Load observation at idx=100<br/>(stale by 5 steps)
    Dataset->>Dataset: Load actions at [105:155]<br/>(5 steps in the future)
    
    Dataset-->>Policy: batch = {<br/>  obs: frame 100<br/>  actions: frames [105:155]<br/>}
    
    Note over Policy: Learns: "If I see state S₁₀₀,<br/>predict where robot will be<br/>at S₁₀₅, S₁₀₆, ..., S₁₅₄"
```

### Implementation Details

The `make_vlash_dataset()` function creates a dataset with temporal offset augmentation:

```python
# From vlash/train.py:76-137
dataset = VLASHDataset(
    cfg.dataset.repo_id,
    root=cfg.dataset.root,
    episodes=cfg.dataset.episodes,
    delta_timestamps=delta_timestamps,
    image_transforms=image_transforms,
    revision=cfg.dataset.revision,
    video_backend=cfg.dataset.video_backend,
    max_delay_steps=cfg.max_delay_steps,  # Key parameter
)
```

**Behavior:**
- `max_delay_steps = 0`: Synchronous training (no offset)
- `max_delay_steps = 8`: Asynchronous training (random offset ∈ [0, 8])
- Offset randomization happens per-batch, providing diverse training signal
- The policy learns to compensate for observation staleness up to `max_delay_steps`

**Sources:** [vlash/train.py:76-137]()

## Policy Initialization and Architecture

Policies are created via the `make_policy()` function, which loads pretrained base models from LeRobot and prepares them for fine-tuning.

```mermaid
graph TB
    subgraph "Policy Architectures"
        Pi0["π₀ Policy<br/>Base architecture"]
        Pi05["π₀.₅ Policy<br/>State-conditioned"]
    end
    
    subgraph "Base Models"
        HFHub["Hugging Face Hub<br/>lerobot/pi0_base<br/>lerobot/pi05_base"]
    end
    
    subgraph "Policy Components"
        ObsEncoder["Observation Encoder<br/>Vision Transformer"]
        ActionHead["Action Head<br/>Diffusion/Regression"]
        StateProc["State Processor<br/>(π₀.₅ only)"]
        TimeEmbed["Time Embeddings"]
    end
    
    subgraph "Configuration"
        PolicyConfig["policy config<br/>name, pretrained_model<br/>n_action_steps"]
        DatasetMeta["Dataset Metadata<br/>camera_keys, action_dim"]
    end
    
    PolicyConfig --> MakePolicy["make_policy()"]
    DatasetMeta --> MakePolicy
    HFHub --> MakePolicy
    
    MakePolicy --> Pi0
    MakePolicy --> Pi05
    
    Pi0 --> ObsEncoder
    Pi0 --> ActionHead
    Pi0 --> TimeEmbed
    
    Pi05 --> ObsEncoder
    Pi05 --> ActionHead
    Pi05 --> StateProc
    Pi05 --> TimeEmbed
```

### Policy Architecture Differences

| Feature | π₀ | π₀.₅ |
|---------|-----|------|
| State Conditioning | ❌ | ✅ |
| Input | Vision only | Vision + proprioceptive state |
| Config Key | `state_cond: false` | `state_cond: true` |
| Use Case | Vision-only tasks | Tasks requiring joint positions |

**Sources:** [vlash/train.py:364-367]()

## LoRA Fine-Tuning

VLASH uses LoRA (Low-Rank Adaptation) for parameter-efficient fine-tuning, enabling training on consumer GPUs (<12GB memory).

### LoRA Application Pipeline

```mermaid
graph TB
    subgraph "Base Model Components"
        PretrainedPolicy["Pretrained Policy<br/>~5B parameters"]
        Attention["Attention Layers<br/>Q, K, V, O projections"]
        MLP["MLP Layers<br/>Gate, Up, Down"]
        TaskModules["Task-Specific Modules<br/>action_head, time_embed<br/>state_processor"]
    end
    
    subgraph "LoRA Configuration"
        LoraConfig["lora config<br/>r=16, alpha=16"]
        TargetModules["target_modules<br/>q_proj, k_proj, v_proj<br/>o_proj, gate_proj<br/>up_proj, down_proj"]
        ExtraTrainable["extra_trainable_modules<br/>action_head.*<br/>time_cond_encoder.*<br/>state_encoder.*"]
    end
    
    subgraph "Applied LoRA"
        FrozenBase["Frozen Base Weights<br/>~5B parameters"]
        LoraAdapters["LoRA Adapters<br/>r × d matrices<br/>~50M parameters"]
        FullyTrainable["Fully Trainable<br/>Task Heads<br/>~10M parameters"]
    end
    
    PretrainedPolicy --> Attention
    PretrainedPolicy --> MLP
    PretrainedPolicy --> TaskModules
    
    LoraConfig --> TargetModules
    LoraConfig --> ExtraTrainable
    
    Attention --> ApplyLora["apply_lora()"]
    MLP --> ApplyLora
    TargetModules --> ApplyLora
    ApplyLora --> FrozenBase
    ApplyLora --> LoraAdapters
    
    TaskModules --> ExtraTrainable
    ExtraTrainable --> FullyTrainable
```

### LoRA Configuration Details

The `apply_lora()` function modifies the policy in-place:

```python
# From vlash/train.py:370
apply_lora(cfg.lora, policy, verbose=is_main_process)
```

**Key LoRA Parameters:**
- `r=16`: Rank of low-rank matrices (higher = more capacity, more memory)
- `alpha=16`: Scaling factor for LoRA updates (typically matches `r`)
- `target_modules`: Transformer attention and MLP layers receive LoRA adapters
- `extra_trainable_modules`: Task-specific modules remain fully trainable

**Hybrid Approach:**
- **Frozen:** Base vision encoder weights (~5B params)
- **LoRA Adapters:** Attention/MLP projections (~50M params)
- **Fully Trainable:** Action heads, time encoders, state processors (~10M params)

This hybrid strategy balances parameter efficiency with adaptation capability, enabling shared observation encoding (frozen vision encoder) while adapting action prediction to new tasks.

**Sources:** [vlash/train.py:370]()

## Training Loop and Optimization

The main training loop implements gradient accumulation, automatic mixed precision, and periodic checkpointing.

```mermaid
graph TB
    subgraph "Training Iteration"
        StartStep["Start Step i"]
        GradAccumLoop["Gradient Accumulation Loop<br/>j = 0 to grad_accum_steps-1"]
        LoadBatch["Load Batch<br/>next(dl_iter)"]
        Forward["Forward Pass<br/>policy.forward(batch)"]
        Backward["Backward Pass<br/>accelerator.backward(loss)"]
        ScaleLoss["Scale Loss<br/>loss *= 1/grad_accum_steps"]
        
        CheckLastMicro{"j == grad_accum_steps-1?"}
        
        ClipGrad["Clip Gradients<br/>grad_clip_norm"]
        OptimizerStep["optimizer.step()"]
        SchedulerStep["lr_scheduler.step()"]
        ZeroGrad["optimizer.zero_grad()"]
        
        UpdateMetrics["Update MetricsTracker<br/>loss, grad_norm, lr"]
        
        CheckLog{"step % log_freq == 0?"}
        LogWandb["Log to W&B<br/>wandb_logger.log_dict()"]
        
        CheckSave{"step % save_freq == 0?"}
        SaveCheckpoint["save_checkpoint()<br/>Merged Model + Adapters"]
        
        EndStep["End Step i"]
    end
    
    StartStep --> GradAccumLoop
    GradAccumLoop --> LoadBatch
    LoadBatch --> Forward
    Forward --> ScaleLoss
    ScaleLoss --> Backward
    Backward --> CheckLastMicro
    
    CheckLastMicro -->|No| GradAccumLoop
    CheckLastMicro -->|Yes| ClipGrad
    ClipGrad --> OptimizerStep
    OptimizerStep --> SchedulerStep
    SchedulerStep --> ZeroGrad
    ZeroGrad --> UpdateMetrics
    
    UpdateMetrics --> CheckLog
    CheckLog -->|Yes| LogWandb
    CheckLog -->|No| CheckSave
    LogWandb --> CheckSave
    
    CheckSave -->|Yes| SaveCheckpoint
    CheckSave -->|No| EndStep
    SaveCheckpoint --> EndStep
```

### Gradient Accumulation

Gradient accumulation enables large effective batch sizes on limited GPU memory:

| Configuration | Value | Purpose |
|---------------|-------|---------|
| `batch_size` | 8 | Micro-batch size per GPU |
| `grad_accum_steps` | 2 | Number of micro-batches to accumulate |
| Effective batch size | 8 × 2 × num_gpus | Total batch size for optimizer step |

**Implementation in [vlash/train.py:478-500]():**
1. Loop over `grad_accum_steps` micro-batches
2. Scale loss by `1/grad_accum_steps` to normalize gradients
3. Accumulate gradients without stepping optimizer
4. On final micro-batch: clip gradients, step optimizer, step scheduler

### The `update_policy()` Function

The `update_policy()` function performs a single forward-backward pass:

```python
# From vlash/train.py:140-221
def update_policy(
    train_metrics: MetricsTracker,
    policy: PreTrainedPolicy,
    batch: Any,
    optimizer: Optimizer,
    grad_clip_norm: float,
    accelerator: Accelerator,
    lr_scheduler=None,
    lock=None,
    *,
    loss_scale: float = 1.0,  # 1/grad_accum_steps
    do_step: bool = True,     # False for accumulation
) -> tuple[MetricsTracker, dict]:
```

**Key Operations:**
1. **Forward pass** with automatic mixed precision (bfloat16)
2. **Loss scaling** for gradient accumulation
3. **Backward pass** via `accelerator.backward()`
4. **Gradient clipping** (if `do_step=True` and `grad_clip_norm > 0`)
5. **Optimizer step** (if `do_step=True`)
6. **Scheduler step** (if `do_step=True`)
7. **Metrics recording** (loss, grad_norm, learning rate)

**Sources:** [vlash/train.py:140-221](), [vlash/train.py:478-500]()

## Optimizer and Scheduler Configuration

VLASH uses AdamW optimizer with cosine decay learning rate schedule and linear warmup.

### Optimizer Configuration

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `optimizer.name` | `adamw` | AdamW optimizer |
| `optimizer.lr` | `1e-5` | Peak learning rate |
| `optimizer.weight_decay` | `0.01` | L2 regularization |
| `optimizer.grad_clip_norm` | `1.0` | Gradient clipping threshold |
| `optimizer.betas` | `[0.9, 0.999]` | Adam beta parameters |

### Learning Rate Schedule

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `lr_scheduler.name` | `cosine` | Cosine annealing schedule |
| `lr_scheduler.warmup_steps` | `1000` | Linear warmup duration |
| `lr_scheduler.decay_steps` | `50000` | Total training steps |

**Learning Rate Profile:**
```
   1e-5 |         ___________
        |        /           \
        |       /             \
        |      /               \
   0    |_____/                 \___
        0    1k               50k
             warmup          decay
```

**Sources:** [vlash/train.py:375-377]()

## Checkpointing Strategy

VLASH implements dual checkpointing for LoRA models: saving both inference-ready merged models and training-resumable adapters.

```mermaid
graph TB
    subgraph "Checkpoint Trigger"
        TrainingLoop["Training Loop<br/>step % save_freq == 0"]
        GetCheckpointDir["get_step_checkpoint_dir()<br/>output_dir/checkpoints/step_XXXXX"]
    end
    
    subgraph "LoRA Checkpoint Path"
        UnwrapPolicy["accelerator.unwrap_model(policy)"]
        CheckLoRA{"is_lora_policy()?"}
        CloneMerge["clone_and_merge_lora_policy()<br/>Create copy, merge adapters"]
        SaveMerged["save_checkpoint()<br/>Save merged model"]
        SaveAdapters["Save LoRA adapters<br/>pretrained_model/adapter_*"]
    end
    
    subgraph "Full Model Checkpoint Path"
        SaveFull["save_checkpoint()<br/>Save full model"]
    end
    
    subgraph "Checkpoint Contents"
        MergedModel["pretrained_model/<br/>model.safetensors<br/>config.json<br/>train_config.json"]
        LoraFiles["pretrained_model/<br/>adapter_model.safetensors<br/>adapter_config.json"]
        TrainingState["optimizer.pt<br/>scheduler.pt<br/>step.txt"]
    end
    
    subgraph "Post-Save Operations"
        UpdateLast["update_last_checkpoint()<br/>Create 'last' symlink"]
        LogWandB["wandb_logger.log_policy()<br/>Upload as artifact"]
    end
    
    TrainingLoop --> GetCheckpointDir
    GetCheckpointDir --> UnwrapPolicy
    UnwrapPolicy --> CheckLoRA
    
    CheckLoRA -->|"Yes<br/>(LoRA enabled)"| CloneMerge
    CloneMerge --> SaveMerged
    CloneMerge --> SaveAdapters
    SaveMerged --> MergedModel
    SaveAdapters --> LoraFiles
    
    CheckLoRA -->|"No<br/>(Full fine-tuning)"| SaveFull
    SaveFull --> MergedModel
    
    MergedModel --> TrainingState
    LoraFiles --> TrainingState
    
    TrainingState --> UpdateLast
    UpdateLast --> LogWandB
```

### Checkpoint Structure

For LoRA-enabled training:
```
output_dir/checkpoints/step_10000/
├── pretrained_model/
│   ├── model.safetensors          # Merged model (inference-ready)
│   ├── config.json
│   ├── train_config.json
│   ├── adapter_model.safetensors  # LoRA adapters (resume training)
│   └── adapter_config.json
├── optimizer.pt                    # Optimizer state
├── scheduler.pt                    # LR scheduler state
└── step.txt                        # Current step number
```

### Key Checkpointing Functions

**Saving LoRA Checkpoints [vlash/train.py:539-553]():**
```python
if cfg.lora.enable and is_lora_policy(unwrapped_policy):
    # Create merged model for inference
    merged_policy = clone_and_merge_lora_policy(
        unwrapped_policy,
        cfg.lora,
        lora_save_dir=pretrained_dir,  # Also saves adapters here
    )
    save_checkpoint(
        checkpoint_dir=checkpoint_dir,
        step=step,
        cfg=cfg,
        policy=merged_policy,  # Save merged model
        optimizer=optimizer,
        scheduler=lr_scheduler,
    )
```

**Benefits of Dual Checkpointing:**
1. **Inference-ready model:** Merged weights can be loaded directly for deployment
2. **Training resumption:** LoRA adapters preserve efficient training state
3. **Hub compatibility:** Merged model can be pushed to Hugging Face Hub

**Sources:** [vlash/train.py:533-574]()

## Training Resumption

VLASH supports automatic training resumption from checkpoints via the `auto_resume()` function.

### Auto-Resume Logic

```mermaid
graph TB
    Start["auto_resume(cfg)"]
    
    CheckResume{"cfg.resume<br/>already set?"}
    CheckOutputDir{"output_dir<br/>exists?"}
    CheckCheckpointsDir{"checkpoints/<br/>dir exists?"}
    CheckLastCheckpoint{"checkpoints/last<br/>exists?"}
    
    EnableResume["Enable resume<br/>cfg.resume = True"]
    UpdateConfig["Update config_path<br/>to checkpoint's config"]
    PrintResume["Print: Auto-resume enabled"]
    
    CleanCheckpointsDir["Remove output_dir<br/>(no valid checkpoint)"]
    CleanOutputDir["Remove output_dir<br/>(no checkpoints dir)"]
    
    DoNothing["Do nothing"]
    
    Start --> CheckResume
    CheckResume -->|Yes| DoNothing
    CheckResume -->|No| CheckOutputDir
    
    CheckOutputDir -->|No| DoNothing
    CheckOutputDir -->|Yes| CheckCheckpointsDir
    
    CheckCheckpointsDir -->|No| CleanOutputDir
    CheckCheckpointsDir -->|Yes| CheckLastCheckpoint
    
    CheckLastCheckpoint -->|No| CleanCheckpointsDir
    CheckLastCheckpoint -->|Yes| EnableResume
    
    EnableResume --> UpdateConfig
    UpdateConfig --> PrintResume
```

### Loading Checkpoint State

When `cfg.resume=True`, the training pipeline loads checkpoint state [vlash/train.py:383-391]():

```python
if cfg.resume:
    # Load LoRA adapter weights if LoRA is enabled
    if cfg.lora.enable:
        load_lora_adapters(policy, cfg.checkpoint_path)
    
    # Load optimizer, scheduler, and step from checkpoint
    step, optimizer, lr_scheduler = load_training_state(
        cfg.checkpoint_path, optimizer, lr_scheduler
    )
```

**Loaded Components:**
1. **LoRA adapters** (if `lora.enable=True`)
2. **Optimizer state** (momentum, variance buffers)
3. **LR scheduler state** (warmup progress)
4. **Step counter** (for logging and scheduling)

**Sources:** [vlash/train.py:224-282](), [vlash/train.py:383-391]()

## Logging and Monitoring

VLASH integrates with Weights & Biases (W&B) for experiment tracking and model artifact management.

### Metrics Tracked

| Metric | Description | Computed By |
|--------|-------------|-------------|
| `loss` | Training loss | `policy.forward()` |
| `grad_norm` | Gradient L2 norm | `clip_grad_norm_()` |
| `lr` | Current learning rate | `optimizer.param_groups[0]["lr"]` |
| `update_s` | Optimizer step time (seconds) | Timer |
| `dataloading_s` | Data loading time (seconds) | Timer |
| `epoch` | Training epoch | `MetricsTracker` |
| `global_step` | Total optimizer steps | Step counter |

### W&B Integration

```python
# From vlash/train.py:333-338
if cfg.wandb.enable and cfg.wandb.project and is_main_process:
    wandb_logger = WandBLogger(cfg)
```

**Logged Artifacts:**
- **Training metrics** every `log_freq` steps
- **Model checkpoints** as W&B artifacts at each `save_freq`
- **Configuration** (YAML and resolved config)
- **System info** (GPU, Python version, library versions)

**Logging Call [vlash/train.py:514-530]():**
```python
if is_log_step:
    logging.info(train_tracker)
    if wandb_logger:
        wandb_log_dict = train_tracker.to_dict()
        # Merge model-specific outputs
        if output_dict:
            for k, v in output_dict.items():
                wandb_log_dict[k] = v
        wandb_logger.log_dict(wandb_log_dict, step)
```

**Sources:** [vlash/train.py:333-338](), [vlash/train.py:514-530](), [vlash/train.py:569-570]()

## Training Modes: Sync vs Async

VLASH supports two training modes that determine whether temporal delay augmentation is applied.

### Configuration Comparison

| Mode | `max_delay_steps` | Purpose | Example Config |
|------|-------------------|---------|----------------|
| **Synchronous** | 0 | Baseline training without temporal offsets | `examples/train/pi05/sync.yaml` |
| **Asynchronous** | 8 | Train for async inference with stale observations | `examples/train/pi05/async.yaml` |

### When to Use Each Mode

**Synchronous Training (`max_delay_steps=0`):**
- Baseline performance comparison
- Synchronous inference deployment (`inference_overlap_steps=0`)
- Tasks with negligible inference latency
- Maximum accuracy when observations are always fresh

**Asynchronous Training (`max_delay_steps=8`):**
- Asynchronous inference deployment (`inference_overlap_steps > 0`)
- Real-time control at >30Hz
- Compensate for GPU inference latency
- Enable smooth motion with overlapped execution

**Key Insight:** Policies trained with `max_delay_steps=8` learn to predict future robot states from stale observations, making them robust to the temporal delays inherent in asynchronous inference. This enables deployment with `inference_overlap_steps=4` without accuracy degradation.

**Sources:** [vlash/train.py:111-117](), [README.md:54-66]()

## Complete Training Example

```bash
# Train π₀.₅ policy with asynchronous mode and LoRA
vlash train examples/train/pi05/async_lora.yaml
```

**What Happens:**
1. **Config parsing:** Load `async_lora.yaml` into `VLASHTrainConfig`
2. **Auto-resume check:** Look for existing checkpoints
3. **Accelerator setup:** Initialize distributed training
4. **Dataset creation:** Create `VLASHDataset` with `max_delay_steps=8`
5. **Policy initialization:** Load `lerobot/pi05_base` from Hub
6. **LoRA application:** Apply rank-16 adapters to attention/MLP layers
7. **Optimizer creation:** Setup AdamW with cosine schedule
8. **Training loop:** 50,000 steps with gradient accumulation
9. **Checkpointing:** Save merged model + adapters every 10,000 steps
10. **W&B logging:** Track metrics and upload model artifacts

**Outputs:**
- `output_dir/checkpoints/step_XXXXX/`: Checkpoint directories
- `output_dir/checkpoints/last/`: Symlink to latest checkpoint
- W&B run with training curves and model artifacts

**Sources:** [vlash/train.py:285-587](), [README.md:54]()

---

**Sources:** [vlash/train.py](), [README.md]()

---

