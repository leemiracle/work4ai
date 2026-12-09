<!-- source: DeepWiki mcp.deepwiki.com · repo ZFTurbo/Music-Source-Separation-Training · page 4 Core Training System · fetched 2026-12-09 -->

# Core Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train.py](train.py)
- [train_ddp.py](train_ddp.py)
- [utils/settings.py](utils/settings.py)
- [valid.py](valid.py)

</details>



## Purpose and Scope

This document covers the main training pipeline implemented in `train.py`, which is the primary entry point for single-GPU model training. This includes the training loop structure, epoch management, batch processing, gradient computation, checkpoint saving, and integration with the validation system. 

For multi-GPU distributed training strategies, see [Distributed Training](#12). For validation system details, see [Validation System](#5). For dataset preparation and loading, see [Dataset System](#7).

**Sources:** [train.py:1-480]()

---

## Training System Overview

The training system follows a standard PyTorch training pattern with enhancements for multi-loss composition, automatic mixed precision, gradient accumulation, EMA weight averaging, and tight validation integration.

### High-Level Training Flow

```mermaid
flowchart TD
    Entry["train_model()<br/>[train.py:272]"] --> ParseArgs["parse_args_train()<br/>Parse CLI arguments"]
    ParseArgs --> InitEnv["initialize_environment()<br/>Seed RNG, setup paths"]
    InitEnv --> LoadModel["get_model_from_config()<br/>Instantiate model from config"]
    
    LoadModel --> CheckCP{start_check_point<br/>provided?}
    CheckCP -->|Yes| LoadCP["load_start_checkpoint()<br/>Load weights from checkpoint"]
    CheckCP -->|No| RandomInit["Random weight initialization"]
    
    LoadCP --> LoRACheck{LoRA training?}
    RandomInit --> LoRACheck
    LoRACheck -->|Yes| ApplyLoRA["get_lora()<br/>Apply LoRA adapters"]
    LoRACheck -->|No| PrepData["prepare_data()<br/>Create DataLoader"]
    ApplyLoRA --> PrepData
    
    PrepData --> SetupOpt["get_optimizer()<br/>Setup optimizer"]
    SetupOpt --> SetupSched["get_scheduler()<br/>Setup LR scheduler"]
    SetupSched --> SetupLoss["choice_loss()<br/>Create multi-loss function"]
    SetupLoss --> WandbInit["wandb_init()<br/>Initialize experiment tracking"]
    
    WandbInit --> EpochLoop["Epoch Loop<br/>range(start_epoch, num_epochs)"]
    EpochLoop --> TrainEpoch["train_one_epoch()<br/>Execute batch training"]
    TrainEpoch --> SaveLast["save_last_weights()<br/>Save latest checkpoint"]
    SaveLast --> ValidStep["compute_epoch_metrics()<br/>Run validation & compute metrics"]
    
    ValidStep --> CheckBest{Best metric<br/>improved?}
    CheckBest -->|Yes| SaveBest["save_weights()<br/>Save best checkpoint"]
    CheckBest -->|No| UpdateSched["Update scheduler<br/>Adjust learning rate"]
    SaveBest --> UpdateSched
    
    UpdateSched --> MoreEpochs{More epochs?}
    MoreEpochs -->|Yes| EpochLoop
    MoreEpochs -->|No| End["Training Complete"]
    
    style Entry fill:#f9f9f9
    style TrainEpoch fill:#f9f9f9
    style ValidStep fill:#f9f9f9
```

**Sources:** [train.py:272-476](), [utils/settings.py:18-121]()

---

## Training Entry Point

### `train_model()` Function

The `train_model()` function at [train.py:272-476]() is the main entry point that orchestrates the entire training process. It accepts optional arguments and handles both single-GPU and DDP modes.

**Function Signature:**
```python
def train_model(args: Union[argparse.Namespace, None], rank=None, world_size=None) -> None
```

**Key Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `args` | `argparse.Namespace` or `None` | Configuration arguments; if None, parsed from CLI |
| `rank` | `int` or `None` | Process rank for DDP training (None for single-GPU) |
| `world_size` | `int` or `None` | Total number of processes for DDP (None for single-GPU) |

### Initialization Sequence

```mermaid
flowchart LR
    subgraph "Argument Parsing"
        A1["parse_args_train()<br/>[settings.py:18]"]
    end
    
    subgraph "Environment Setup"
        B1{DDP mode?}
        B2["initialize_environment_ddp()<br/>[settings.py:500]"]
        B3["initialize_environment()<br/>[settings.py:475]"]
    end
    
    subgraph "Model Loading"
        C1["get_model_from_config()<br/>[settings.py:274]"]
        C2["Model instantiation<br/>Based on model_type"]
    end
    
    subgraph "WandB Setup"
        D1{Rank 0 or<br/>not DDP?}
        D2["wandb_init()<br/>[settings.py:553]"]
    end
    
    A1 --> B1
    B1 -->|Yes| B2
    B1 -->|No| B3
    B2 --> C1
    B3 --> C1
    C1 --> C2
    C2 --> D1
    D1 -->|Yes| D2
```

**Sources:** [train.py:293-310](), [utils/settings.py:18-121](), [utils/settings.py:475-529]()

---

## Training Configuration

### Argument Parser

The `parse_args_train()` function defines all training parameters:

**Core Training Arguments:**
| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--model_type` | `str` | `'mdx23c'` | Model architecture identifier |
| `--config_path` | `str` | Required | Path to YAML configuration file |
| `--start_check_point` | `str` | `''` | Checkpoint path for resuming training |
| `--results_path` | `str` | Required | Directory for saving checkpoints/logs |
| `--data_path` | `List[str]` | Required | Training data directory paths |
| `--dataset_type` | `int` | `1` | Dataset organization type (1-7) |
| `--valid_path` | `List[str]` | Required | Validation data directory paths |
| `--device_ids` | `List[int]` | `[0]` | GPU device IDs for training |
| `--seed` | `int` | `0` | Random seed for reproducibility |

**Checkpoint Loading Arguments:**
| Argument | Type | Description |
|----------|------|-------------|
| `--load_optimizer` | `bool` | Load optimizer state from checkpoint |
| `--load_scheduler` | `bool` | Load scheduler state from checkpoint |
| `--load_epoch` | `bool` | Load epoch number from checkpoint |
| `--load_best_metric` | `bool` | Load best metric value from checkpoint |
| `--load_all_metrics` | `bool` | Load full metric history from checkpoint |
| `--load_all_losses` | `bool` | Load full loss history from checkpoint |

**Sources:** [utils/settings.py:18-121]()

---

## Data Preparation

### DataLoader Creation

After initialization, the system prepares training data through `prepare_data()`:

```python
train_loader = prepare_data(config, args, batch_size)
```

**Batch Size Calculation:**
```mermaid
flowchart LR
    CheckDDP{DDP mode?}
    DDPBatch["batch_size = config.training.batch_size<br/>(per-process batch size)"]
    SingleBatch["batch_size = config.training.batch_size × len(device_ids)<br/>(total batch size across GPUs)"]
    
    CheckDDP -->|Yes| DDPBatch
    CheckDDP -->|No| SingleBatch
```

The `prepare_data()` function (defined in [utils/dataset.py]()) creates a `MSSDataset` instance and wraps it in a `DataLoader` with the following characteristics:

- Handles 7 different dataset organization types
- Applies optional augmentations (loudness, mixup, channel operations)
- Returns batches as `(stems, mixture, [active_stem_ids])` tuples

**Sources:** [train.py:304-312](), [utils/dataset.py]()

---

## Training Loop Architecture

### Main Epoch Loop

The core training loop iterates over epochs, calling `train_one_epoch()` for each:

```python
for epoch in range(start_epoch, config.training.num_epochs):
    if ddp:
        train_loader.sampler.set_epoch(epoch)
    
    train_one_epoch(model, config, args, optimizer, device, device_ids, 
                    epoch, use_amp, scaler, scheduler, 
                    gradient_accumulation_steps, train_loader, multi_loss, 
                    all_losses, world_size, ema_model=ema_model, safe_mode=safe_mode)
```

**Sources:** [train.py:430-436]()

### `train_one_epoch()` Function

The `train_one_epoch()` function at [train.py:42-169]() implements the batch iteration loop:

```mermaid
flowchart TD
    Start["train_one_epoch() entry<br/>[train.py:42]"] --> SetMode["model.train()<br/>Set training mode"]
    SetMode --> PrintEpoch["Print epoch info & LR<br/>[train.py:77]"]
    PrintEpoch --> BatchLoop["Iterate over train_loader<br/>[train.py:99]"]
    
    BatchLoop --> UnpackBatch["Unpack batch data<br/>batch, mixes, [active_stem_ids]"]
    UnpackBatch --> ToDevice["Move to device<br/>x = mixes.to(device)<br/>y = batch.to(device)"]
    ToDevice --> NormCheck{normalize<br/>enabled?}
    NormCheck -->|Yes| NormBatch["normalize_batch(x, y)<br/>[train.py:111]"]
    NormCheck -->|No| ForwardPass
    NormBatch --> ForwardPass["forward_step()<br/>[train.py:30]"]
    
    ForwardPass --> ScaleLoss["loss /= gradient_accumulation_steps<br/>[train.py:122]"]
    ScaleLoss --> Backward["scaler.scale(loss).backward()<br/>[train.py:123]"]
    
    Backward --> AccumCheck{Accumulation<br/>step complete?}
    AccumCheck -->|No| LogStep["Log batch loss<br/>[train.py:156-163]"]
    AccumCheck -->|Yes| UnscaleGrad["scaler.unscale_(optimizer)<br/>[train.py:127]"]
    
    UnscaleGrad --> GradClip{grad_clip<br/>enabled?}
    GradClip -->|Yes| ClipNorm["clip_grad_norm_()<br/>[train.py:130]"]
    GradClip -->|No| OptimizerStep
    ClipNorm --> OptimizerStep["scaler.step(optimizer)<br/>scaler.update()<br/>[train.py:132-133]"]
    
    OptimizerStep --> EMACheck{EMA enabled?}
    EMACheck -->|Yes| UpdateEMA["ema_model.update_parameters()<br/>[train.py:135-139]"]
    EMACheck -->|No| SchedStep
    UpdateEMA --> SchedStep{Scheduler:<br/>linear_scheduler?}
    
    SchedStep -->|Yes| StepSched["scheduler.step()<br/>[train.py:141-142]"]
    SchedStep -->|No| ZeroGrad
    StepSched --> ZeroGrad["optimizer.zero_grad()<br/>[train.py:143]"]
    ZeroGrad --> LogStep
    
    LogStep --> MoreBatches{More batches?}
    MoreBatches -->|Yes| BatchLoop
    MoreBatches -->|No| EpochEnd["Log epoch average loss<br/>[train.py:167-168]"]
    EpochEnd --> Return["Return"]
```

**Sources:** [train.py:42-169]()

---

## Forward Pass and Loss Computation

### `forward_step()` Function

The `forward_step()` function handles two different loss computation strategies:

```python
def forward_step(x, y, active_stem_ids, get_internal_loss, model, multi_loss, device_ids):
    if get_internal_loss:
        # For Roformer/Conformer/Mamba models
        loss = model(x, y, active_stem_ids=active_stem_ids)
        if isinstance(device_ids, (list, tuple)):
            loss = loss.mean()  # Average across DataParallel replicas
        return loss
    else:
        # For other models
        y_ = model(x)
        return multi_loss(y_, y, x)
```

**Internal vs External Loss:**

| Model Type | Loss Strategy | Implementation |
|------------|---------------|----------------|
| `mel_band_roformer` | Internal | Loss computed in `model.forward()` |
| `bs_roformer` | Internal | Loss computed in `model.forward()` |
| `bs_mamba2` | Internal | Loss computed in `model.forward()` |
| `mel_band_conformer` | Internal | Loss computed in `model.forward()` |
| `bs_conformer` | Internal | Loss computed in `model.forward()` |
| Other models | External | Loss computed via `multi_loss()` function |

The `get_internal_loss` flag is determined at [train.py:85-91]():

```python
get_internal_loss = (args.model_type in (
    'mel_band_roformer',
    'bs_roformer',
    'bs_mamba2',
    'mel_band_conformer',
    'bs_conformer'
) and not args.use_standard_loss)
```

**Sources:** [train.py:30-38](), [train.py:85-91]()

---

## Gradient Management

### Automatic Mixed Precision (AMP)

The training loop uses PyTorch's automatic mixed precision for efficient training:

```python
with torch.cuda.amp.autocast(enabled=use_amp):
    loss = forward_step(x, y, active_stem_ids, get_internal_loss, model, multi_loss, device_ids)
```

The `use_amp` flag is controlled by the configuration:
```python
use_amp = getattr(config.training, 'use_amp', True)
```

**Sources:** [train.py:114-121](), [train.py:302]()

### Gradient Accumulation

The system supports gradient accumulation to simulate larger batch sizes:

```mermaid
flowchart LR
    Compute["Compute loss<br/>for current batch"] --> Scale["loss /= gradient_accumulation_steps"]
    Scale --> Backward["Scaled backward pass"]
    Backward --> Check{Step counter %<br/>accumulation_steps == 0?}
    Check -->|No| Continue["Continue to next batch"]
    Check -->|Yes| Update["Unscale gradients<br/>Clip gradients<br/>Optimizer step<br/>Zero gradients"]
```

**Effective Batch Size Calculation:**

```
effective_batch_size = batch_size × gradient_accumulation_steps × num_gpus
```

**Sources:** [train.py:122-143](), [train.py:359]()

### Gradient Clipping

When enabled via `config.training.grad_clip`, gradients are clipped before the optimizer step:

```python
if config.training.grad_clip:
    nn.utils.clip_grad_norm_(model.parameters(), config.training.grad_clip)
```

**Sources:** [train.py:129-130]()

---

## Exponential Moving Average (EMA)

### EMA Initialization

If configured, the system maintains an exponentially-weighted moving average of model parameters:

```python
ema_model = None
if hasattr(config.training, 'ema_momentum') and config.training.ema_momentum > 0:
    from torch.optim.swa_utils import AveragedModel, get_ema_multi_avg_fn
    ema_model = AveragedModel(model_module, 
                             multi_avg_fn=get_ema_multi_avg_fn(config.training.ema_momentum))
```

### EMA Updates

After each optimizer step, EMA weights are updated:

```python
if ema_model is not None:
    if ddp:
        ema_model.update_parameters(model.module)
    else:
        ema_model.update_parameters(model)
```

The EMA model is preferred for validation and final checkpoints:

```python
model_to_valid = ema_model if ema_model is not None else model
```

**Sources:** [train.py:342-348](), [train.py:135-139](), [train.py:438]()

---

## Validation Integration

### `compute_epoch_metrics()` Function

After each training epoch, the system runs validation and handles checkpoint saving:

```mermaid
flowchart TD
    Entry["compute_epoch_metrics()<br/>[train.py:171]"] --> RunValid["Run validation"]
    
    RunValid --> DDPCheck{DDP mode?}
    DDPCheck -->|Yes| ValidDDP["valid_multi_gpu()<br/>(already executed in DDP)"]
    DDPCheck -->|No| DeviceCheck{Multiple GPUs?}
    
    DeviceCheck -->|Yes| ValidMulti["valid_multi_gpu()<br/>[valid.py:695]"]
    DeviceCheck -->|No| ValidSingle["valid()<br/>[valid.py:472]"]
    
    ValidDDP --> ExtractMetric
    ValidMulti --> ExtractMetric
    ValidSingle --> ExtractMetric["Extract metric_avg<br/>for scheduler metric"]
    
    ExtractMetric --> CompBest{metric_avg ><br/>best_metric?}
    CompBest -->|Yes| NameCheck{each_metrics_in_name?}
    CompBest -->|No| CheckSaveAll
    
    NameCheck -->|Yes| DetailName["Generate detailed name<br/>with per-stem metrics"]
    NameCheck -->|No| SimpleName["Generate simple name<br/>model_type_ep_metric"]
    
    DetailName --> SaveBest["save_weights()<br/>[model_utils.py]"]
    SimpleName --> SaveBest
    SaveBest --> UpdateBest["best_metric = metric_avg"]
    
    UpdateBest --> CheckSaveAll{save_weights_every_epoch?}
    CheckSaveAll -->|Yes| SaveAll["save_weights()<br/>with all metrics"]
    CheckSaveAll -->|No| UpdateSched
    SaveAll --> UpdateSched
    
    UpdateSched["Update LR scheduler<br/>if ReduceLROnPlateau"] --> LogWandb["Log metrics to wandb"]
    LogWandb --> Return["Return best_metric"]
```

### Validation Modes

The system automatically selects the appropriate validation mode:

| Condition | Validation Function | Description |
|-----------|-------------------|-------------|
| DDP mode | `valid_multi_gpu()` | Already executed; results passed in |
| Multi-GPU (non-DDP) | `valid_multi_gpu()` | Parallel validation across GPUs |
| Single GPU/CPU | `valid()` | Sequential validation |

**Sources:** [train.py:171-269](), [valid.py:472-519](), [valid.py:695-831]()

---

## Checkpoint Management

### Checkpoint Saving Strategy

The system maintains two types of checkpoints:

```mermaid
graph LR
    subgraph "Last Checkpoint"
        L1["save_last_weights()<br/>[train.py:441]"]
        L2["Saved every epoch<br/>last.ckpt"]
        L3["Contains:<br/>- Current weights<br/>- Optimizer state<br/>- Scheduler state<br/>- Epoch number<br/>- All metrics<br/>- All losses"]
    end
    
    subgraph "Best Checkpoint"
        B1["save_weights()<br/>[train.py:229-240]"]
        B2["Saved when metric improves<br/>model_*_ep_*_metric_*.ckpt"]
        B3["Contains same as last"]
    end
    
    L1 --> L2
    L2 --> L3
    B1 --> B2
    B2 --> B3
```

### `save_weights()` Function

The `save_weights()` function stores a complete training snapshot:

```python
def save_weights(store_path, model, device_ids, optimizer, epoch, 
                 all_time_all_metrics, all_losses, best_metric, args, scheduler):
    # Extracts model weights from DataParallel/DDP wrapper if needed
    # Saves state_dict along with training state
```

**Checkpoint Contents:**

| Key | Type | Description |
|-----|------|-------------|
| `state_dict` | `dict` | Model parameters |
| `optimizer_state_dict` | `dict` | Optimizer state |
| `scheduler_state_dict` | `dict` | LR scheduler state |
| `epoch` | `int` | Current epoch number |
| `best_metric` | `float` | Best validation metric achieved |
| `all_metrics` | `dict` | Complete metric history |
| `all_losses` | `dict` | Complete loss history |

**Sources:** [utils/model_utils.py:save_weights](), [train.py:229-259](), [train.py:441]()

### Checkpoint Loading

When resuming training, checkpoints are loaded via `load_start_checkpoint()`:

```python
if args.start_check_point:
    checkpoint = torch.load(args.start_check_point, weights_only=False, map_location='cpu')
    load_start_checkpoint(args, model, checkpoint, type_='train')
```

The function supports tolerant loading (when `--load_only_compatible_weights` is set) to handle architecture changes between checkpoints.

**Optional State Restoration:**

```python
if args.load_optimizer and "optimizer_state_dict" in checkpoint:
    optimizer.load_state_dict(checkpoint["optimizer_state_dict"])

if args.load_scheduler and "scheduler_state_dict" in checkpoint:
    scheduler.load_state_dict(checkpoint["scheduler_state_dict"])

if args.load_epoch and "epoch" in checkpoint:
    start_epoch = checkpoint["epoch"] + 1

if args.load_best_metric and "best_metric" in checkpoint:
    best_metric = checkpoint["best_metric"]
```

**Sources:** [train.py:314-390](), [utils/model_utils.py:load_start_checkpoint]()

---

## Device and Model Placement

### Device Initialization

The system handles device placement differently for DDP and single-GPU modes:

```mermaid
flowchart TD
    Start["Model instantiated"] --> CheckDDP{DDP mode?}
    
    CheckDDP -->|Yes| SetDevice["device = torch.device(f'cuda:{rank}')"]
    SetDevice --> MoveDDP["model.to(device)"]
    MoveDDP --> WrapDDP["model = DistributedDataParallel(<br/>model, device_ids=[rank],<br/>find_unused_parameters=True)"]
    
    CheckDDP -->|No| InitDev["device, model =<br/>initialize_model_and_device(<br/>model, device_ids)"]
    
    WrapDDP --> ExtractModule["model_module = model.module"]
    InitDev --> CheckDP{DataParallel<br/>wrapper?}
    CheckDP -->|Yes| ExtractDP["model_module = model.module"]
    CheckDP -->|No| UseModel["model_module = model"]
```

For single-GPU training, `initialize_model_and_device()` handles:
- CPU-only operation when CUDA is unavailable
- Single-GPU placement
- Multi-GPU DataParallel wrapping

**Sources:** [train.py:332-340](), [utils/model_utils.py:initialize_model_and_device]()

---

## Logging and Monitoring

### Weights & Biases Integration

Training metrics are logged to wandb at multiple levels:

**Batch-Level Logging:**
```python
wandb.log({'loss': 100 * li, 'avg_loss': 100 * loss_val / (i + 1), 'i': i})
```

**Epoch-Level Logging:**
```python
wandb.log({'train_loss': loss_val / total, 
           'epoch': epoch, 
           'learning_rate': optimizer.param_groups[0]['lr']})
```

**Validation Logging:**
```python
wandb.log({'metric_main': metric_avg, 'best_metric': best_metric})
for metric_name in metrics_avg:
    wandb.log({f'metric_{metric_name}': metrics_avg[metric_name]})
```

### Console Output

The system provides detailed console output at each stage:

```python
print(
    f"Instruments: {config.training.instruments}\n"
    f"Metrics for training: {args.metrics}. Metric for scheduler: {args.metric_for_scheduler}\n"
    f"Patience: {config.training.patience} "
    f"Reduce factor: {config.training.reduce_factor}\n"
    f"Batch size: {batch_size} "
    f"Grad accum steps: {gradient_accumulation_steps} "
    f"Num gpus: {num_gpu} "
    f"Effective batch size: {ef_batch_size}\n"
    f"Dataset type: {args.dataset_type}\n"
    f"Optimizer: {config.training.optimizer}"
)
```

**Sources:** [train.py:156-168](), [train.py:264-268](), [train.py:414-428]()

---

## Training State Management

### State Tracking Variables

The training loop maintains several state dictionaries:

```mermaid
graph TD
    subgraph "Epoch State"
        E1["all_losses<br/>Dict[str, List[float]]"]
        E2["Key: 'epoch_{epoch}'<br/>Value: List of batch losses"]
    end
    
    subgraph "Metric State"
        M1["all_time_all_metrics<br/>Dict[str, Dict]"]
        M2["Key: 'epoch_{epoch}'<br/>Value: All metrics dict"]
    end
    
    subgraph "Optimization State"
        O1["best_metric<br/>float"]
        O2["start_epoch<br/>int"]
        O3["optimizer.state_dict()<br/>Dict"]
        O4["scheduler.state_dict()<br/>Dict"]
    end
```

**Initialization:**
```python
if args.start_check_point and "best_metric" in checkpoint and args.load_best_metric:
    best_metric = checkpoint["best_metric"]
else:
    best_metric = float('-inf')

if args.start_check_point and "all_metrics" in checkpoint and args.load_all_metrics:
    all_time_all_metrics = checkpoint["all_metrics"]
else:
    all_time_all_metrics = {}

if args.start_check_point and "all_losses" in checkpoint and args.load_all_losses:
    all_losses = checkpoint["all_losses"]
else:
    all_losses = {}
```

**Sources:** [train.py:377-390](), [train.py:81]()

---

## Safe Mode and Error Handling

### Safe Mode Training

When `--safe_mode` is enabled, the training loop catches and skips batches that cause errors:

```python
if safe_mode:
    try:
        with torch.cuda.amp.autocast(enabled=use_amp):
            loss = forward_step(x, y, active_stem_ids, get_internal_loss, model, multi_loss, device_ids)
    except Exception as e:
        print(f'Error: {e}')
        continue  # Skip this batch
else:
    with torch.cuda.amp.autocast(enabled=use_amp):
        loss = forward_step(x, y, active_stem_ids, get_internal_loss, model, multi_loss, device_ids)
```

This prevents training interruption from corrupted data or edge cases while still logging errors for debugging.

**Sources:** [train.py:112-121](), [train.py:399]()

---

## Memory Management

### Memory Optimization Features

The system provides several options for memory management:

**Memory Fraction Control:**
```python
if args.set_per_process_memory_fraction:
    torch.cuda.set_per_process_memory_fraction(1.0)
torch.cuda.empty_cache()
```

**DataLoader Memory Options:**
- `--pin_memory`: Enables faster data transfer to GPU
- `--num_workers`: Controls parallel data loading processes
- `--persistent_workers`: Keeps workers alive between epochs
- `--prefetch_factor`: Controls how many batches to prefetch

**Sources:** [train.py:395-397](), [utils/settings.py:59-96]()

---

## LoRA Fine-tuning Support

### LoRA Integration

The training system supports Low-Rank Adaptation (LoRA) for parameter-efficient fine-tuning:

```python
model = get_lora(args, config, model)
```

The `get_lora()` function handles two LoRA implementations:

| Implementation | Argument | Description |
|----------------|----------|-------------|
| `peft` (HuggingFace) | `--train_lora_peft` | Uses `peft.get_peft_model()` |
| `loralib` | `--train_lora_loralib` | Uses `bind_lora_to_model()` |

LoRA checkpoints can be loaded separately:
- `--lora_checkpoint_peft`: Load peft LoRA weights
- `--lora_checkpoint_loralib`: Load loralib LoRA weights

**Sources:** [train.py:317](), [utils/model_utils.py:get_lora]()

---

## Layer Freezing

### Selective Layer Training

The system supports freezing specific layers during training:

```python
if args.freeze_layers is not None:
    freeze_layers = []
    train_layers = []
    for name, param in model.named_parameters():
        if any(name.startswith(prefix) for prefix in args.freeze_layers):
            freeze_layers.append(name)
            print('Freezing layer:', name)
            param.requires_grad = False
        else:
            train_layers.append(name)
    print('Trainable layers: {}'.format(len(train_layers)))
    print('Frozen layers: {}'.format(len(freeze_layers)))
```

Example usage:
```bash
python train.py --freeze_layers encoder.layer1 encoder.layer2
```

This freezes all parameters whose names start with "encoder.layer1" or "encoder.layer2".

**Sources:** [train.py:319-330](), [utils/settings.py:101-103]()

---

## Pre-validation

### Initial Validation Run

The system can run validation before training starts:

```python
if args.pre_valid:
    model_to_valid = ema_model if ema_model is not None else model
    if ddp:
        valid_multi_gpu(model_to_valid, args, config, args.device_ids, verbose=False)
    else:
        if torch.cuda.is_available() and len(args.device_ids) > 1:
            valid_multi_gpu(model_to_valid, args, config, args.device_ids, verbose=True)
        else:
            valid(model_to_valid, args, config, device, verbose=True)
```

This is useful for:
- Verifying checkpoint loading correctness
- Establishing baseline metrics
- Testing validation infrastructure

**Sources:** [train.py:349-357](), [utils/settings.py:76]()

---

## Training Loop Summary

### Complete Training Cycle

```mermaid
flowchart TD
    Start([Training Start]) --> Init["1. Initialize environment<br/>2. Load model & config<br/>3. Load checkpoint (optional)<br/>4. Apply LoRA (optional)<br/>5. Prepare data<br/>6. Setup optimizer & scheduler<br/>7. Initialize wandb"]
    
    Init --> PreValid{pre_valid<br/>enabled?}
    PreValid -->|Yes| RunPreValid["Run validation<br/>before training"]
    PreValid -->|No| EpochLoop
    RunPreValid --> EpochLoop["Epoch Loop Start"]
    
    EpochLoop --> SetEpochDDP{DDP mode?}
    SetEpochDDP -->|Yes| SetSampler["Set sampler epoch<br/>for shuffling"]
    SetEpochDDP -->|No| TrainEpoch
    SetSampler --> TrainEpoch["train_one_epoch()"]
    
    TrainEpoch --> BatchIter["Iterate batches:<br/>1. Unpack data<br/>2. Forward pass<br/>3. Loss computation<br/>4. Backward pass<br/>5. Gradient accumulation<br/>6. Optimizer step<br/>7. EMA update<br/>8. Log metrics"]
    
    BatchIter --> SaveLast["save_last_weights()<br/>Latest checkpoint"]
    SaveLast --> RunValid["Run validation:<br/>valid() or valid_multi_gpu()"]
    
    RunValid --> ComputeMetrics["compute_epoch_metrics():<br/>1. Calculate average metrics<br/>2. Compare with best_metric<br/>3. Save best checkpoint<br/>4. Update LR scheduler<br/>5. Log to wandb"]
    
    ComputeMetrics --> CheckEpoch{More epochs<br/>remaining?}
    CheckEpoch -->|Yes| EpochLoop
    CheckEpoch -->|No| Complete([Training Complete])
```

**Sources:** [train.py:272-476]()

---

