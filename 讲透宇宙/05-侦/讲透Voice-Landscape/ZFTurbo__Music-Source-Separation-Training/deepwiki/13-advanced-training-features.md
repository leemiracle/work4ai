<!-- source: DeepWiki mcp.deepwiki.com · repo ZFTurbo/Music-Source-Separation-Training · page 13 Advanced Training Features · fetched 2026-12-09 -->

# Advanced Training Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train.py](train.py)
- [train_ddp.py](train_ddp.py)
- [utils/model_utils.py](utils/model_utils.py)
- [utils/settings.py](utils/settings.py)
- [valid.py](valid.py)

</details>



This page documents advanced training capabilities that enhance model training beyond the basic training loop. These features improve training stability, reduce memory usage, enable parameter-efficient fine-tuning, and boost inference quality.

For LoRA-based parameter-efficient fine-tuning, see [LoRA Fine-tuning](#13.1). For test-time augmentation strategies during inference, see [Test-Time Augmentation](#13.2). For core training mechanics, see [Core Training System](#4). For distributed training strategies, see [Distributed Training](#12).

---

## Training Enhancement Overview

The system provides multiple advanced training features that can be combined:

| Feature | Purpose | Configuration Key | Default |
|---------|---------|-------------------|---------|
| EMA Weight Averaging | Stabilize training, improve generalization | `training.ema_momentum` | 0 (disabled) |
| Gradient Accumulation | Simulate larger batch sizes | `training.gradient_accumulation_steps` | 1 (disabled) |
| Mixed Precision (AMP) | Reduce memory, accelerate training | `training.use_amp` | True |
| Gradient Clipping | Prevent gradient explosion | `training.grad_clip` | 0 (disabled) |
| Batch Normalization | Normalize inputs during training | `training.normalize` | False |
| Safe Mode | Continue training despite errors | `--safe_mode` flag | False |
| Layer Freezing | Freeze specific parameters | `--freeze_layers` arg | None |

**Sources:** [train.py:42-169](), [utils/settings.py:18-120]()

---

## Advanced Training Flow

The following diagram shows how advanced features integrate into the training loop:

```mermaid
graph TB
    Start["train_one_epoch<br/>(train.py:42)"]
    
    Start --> LoadBatch["Load batch from<br/>train_loader"]
    LoadBatch --> CheckNorm{"`training.normalize?`"}
    
    CheckNorm -->|Yes| NormBatch["normalize_batch()<br/>(model_utils.py:308)"]
    CheckNorm -->|No| CheckSafe
    NormBatch --> CheckSafe{"`args.safe_mode?`"}
    
    CheckSafe -->|Yes| TrySafe["try-except wrapper"]
    CheckSafe -->|No| AMPContext
    TrySafe --> AMPContext["torch.cuda.amp.autocast<br/>(use_amp flag)"]
    
    AMPContext --> Forward["forward_step()<br/>(train.py:30)"]
    Forward --> ScaleLoss["loss /= gradient_accumulation_steps"]
    ScaleLoss --> Backward["scaler.scale(loss).backward()"]
    
    Backward --> CheckAccum{"`(i+1) %<br/>gradient_accumulation_steps<br/>== 0?`"}
    
    CheckAccum -->|Yes| Unscale["scaler.unscale_(optimizer)"]
    CheckAccum -->|No| NextBatch
    
    Unscale --> CheckClip{"`training.grad_clip?`"}
    CheckClip -->|Yes| ClipGrad["nn.utils.clip_grad_norm_<br/>(train.py:130)"]
    CheckClip -->|No| OptStep
    ClipGrad --> OptStep["scaler.step(optimizer)<br/>scaler.update()"]
    
    OptStep --> CheckEMA{"`ema_model<br/>exists?`"}
    CheckEMA -->|Yes| UpdateEMA["ema_model.update_parameters<br/>(train.py:135-139)"]
    CheckEMA -->|No| CheckSched
    UpdateEMA --> CheckSched
    
    CheckSched{"`scheduler.name ==<br/>'linear_scheduler'?`"}
    CheckSched -->|Yes| SchedStep["scheduler.step()"]
    CheckSched -->|No| ZeroGrad
    SchedStep --> ZeroGrad["optimizer.zero_grad()"]
    
    ZeroGrad --> NextBatch
    NextBatch --> MoreBatches{More batches?}
    MoreBatches -->|Yes| LoadBatch
    MoreBatches -->|No| End["End epoch"]
    
    style Start fill:#f9f9f9
    style AMPContext fill:#f9f9f9
    style UpdateEMA fill:#f9f9f9
    style ClipGrad fill:#f9f9f9
```

**Sources:** [train.py:42-169](), [train.py:30-38](), [utils/model_utils.py:308-329]()

---

## Exponential Moving Average (EMA)

EMA maintains a time-averaged version of model weights that often generalizes better than the final trained weights. The averaged model is updated after each optimizer step using exponential decay.

### Configuration

```yaml
training:
  ema_momentum: 0.999  # Common values: 0.999, 0.9999, 0 (disabled)
```

### Implementation

The system uses `torch.optim.swa_utils.AveragedModel` with exponential moving average:

```mermaid
graph LR
    Init["Initialize<br/>AveragedModel<br/>(train.py:343-347)"]
    Update["Update after<br/>optimizer step<br/>(train.py:135-139)"]
    Valid["Use for validation<br/>(train.py:438)"]
    
    Init --> Update
    Update -->|"Every step"| Update
    Update --> Valid
    
    UpdateDetails["ema_model.update_parameters<br/>θ_ema = momentum × θ_ema<br/>+ (1 - momentum) × θ_model"]
    
    Update -.->|Details| UpdateDetails
```

**Key Code Locations:**

- Initialization: [train.py:342-347]()
- Update logic: [train.py:135-139]()
- Validation usage: [train.py:438](), [train.py:350]()

The EMA model is automatically used for validation instead of the base model when enabled. In DDP mode, the update operates on `model.module` rather than the wrapped model.

**Sources:** [train.py:342-347](), [train.py:135-139]()

---

## Gradient Accumulation

Gradient accumulation simulates larger batch sizes by accumulating gradients over multiple mini-batches before performing an optimizer step. This allows training with effective batch sizes larger than GPU memory permits.

### Configuration

```yaml
training:
  batch_size: 8  # Per-GPU batch size
  gradient_accumulation_steps: 4  # Effective batch = 8 × 4 = 32
```

### Effective Batch Size Calculation

| Mode | Formula |
|------|---------|
| Single GPU | `batch_size × gradient_accumulation_steps` |
| Multi-GPU (DDP) | `batch_size × gradient_accumulation_steps × world_size` |
| DataParallel | `(batch_size × num_gpus) × gradient_accumulation_steps` |

**Implementation Details:**

```mermaid
graph TB
    BatchLoop["Batch iteration i"]
    Forward["Forward pass"]
    Scale["loss /= gradient_accumulation_steps<br/>(train.py:122)"]
    Backward["scaler.scale(loss).backward()<br/>(train.py:123)"]
    
    CheckStep{"`(i+1) %<br/>gradient_accumulation_steps<br/>== 0<br/>OR<br/>last batch?`"}
    
    OptUpdate["Unscale + clip + step<br/>(train.py:127-133)"]
    ZeroGrad["optimizer.zero_grad()<br/>(train.py:143)"]
    
    NextIter["Next batch"]
    
    BatchLoop --> Forward
    Forward --> Scale
    Scale --> Backward
    Backward --> CheckStep
    CheckStep -->|Yes| OptUpdate
    CheckStep -->|No| NextIter
    OptUpdate --> ZeroGrad
    ZeroGrad --> NextIter
```

Gradients accumulate in `.grad` attributes over multiple backward passes. The loss is divided by `gradient_accumulation_steps` so that accumulated gradients have the correct magnitude equivalent to a single large batch.

**Sources:** [train.py:122-143](), [train.py:359]()

---

## Mixed Precision Training (AMP)

Automatic Mixed Precision uses FP16 for faster computation and reduced memory usage while maintaining FP32 for numerical stability where needed.

### Configuration

```yaml
training:
  use_amp: true  # Enable AMP (default: true)
```

### Implementation

The system uses PyTorch's native AMP with `GradScaler`:

| Component | Purpose | Code Location |
|-----------|---------|---------------|
| `autocast` context | Enable FP16 ops in forward/backward | [train.py:114](), [train.py:120]() |
| `GradScaler` | Scale gradients to prevent underflow | [train.py:393]() |
| `scaler.scale()` | Scale loss before backward | [train.py:123]() |
| `scaler.unscale_()` | Unscale before gradient clipping | [train.py:127]() |
| `scaler.step()` | Perform optimizer step | [train.py:132]() |
| `scaler.update()` | Update scaler state | [train.py:133]() |

**AMP Workflow:**

```mermaid
sequenceDiagram
    participant Model
    participant Scaler as GradScaler
    participant Optimizer
    
    Note over Model: torch.cuda.amp.autocast(enabled=use_amp)
    Model->>Model: Forward pass (FP16 ops)
    Model->>Model: Compute loss
    
    Model->>Scaler: scaler.scale(loss)
    Scaler->>Scaler: loss *= scale_factor
    Scaler->>Model: .backward()
    
    Note over Model: Gradients in FP16/FP32
    
    Scaler->>Optimizer: scaler.unscale_(optimizer)
    Note over Optimizer: Gradients now in FP32
    
    Optimizer->>Optimizer: Gradient clipping (if enabled)
    
    Scaler->>Optimizer: scaler.step(optimizer)
    Note over Optimizer: Check for infs/nans<br/>Skip step if found
    
    Scaler->>Scaler: scaler.update()
    Note over Scaler: Update scale_factor
```

AMP is also used during inference/validation when configured: [utils/model_utils.py:85-87]()

**Sources:** [train.py:302](), [train.py:114-133](), [train.py:393]()

---

## Gradient Clipping

Gradient clipping prevents gradient explosion by limiting the norm of gradients before optimizer steps.

### Configuration

```yaml
training:
  grad_clip: 5.0  # Maximum gradient norm (0 = disabled)
```

### Implementation

```python
# train.py:129-130
if config.training.grad_clip:
    nn.utils.clip_grad_norm_(model.parameters(), config.training.grad_clip)
```

Clipping occurs after gradient unscaling (in AMP) but before the optimizer step. The L2 norm of all gradients is computed; if it exceeds `grad_clip`, all gradients are scaled down proportionally.

**Typical Values:**

| Task | Recommended Value |
|------|-------------------|
| Stable training | 0 (disabled) |
| RNNs / Transformers | 1.0 - 5.0 |
| Aggressive clipping | 0.5 - 1.0 |

**Sources:** [train.py:129-130]()

---

## Batch Normalization

Batch normalization normalizes input mixtures and target stems using mean and standard deviation, which can improve training stability.

### Configuration

```yaml
training:
  normalize: false  # Enable batch normalization
```

### Implementation

```python
# train.py:110-111
if normalize:
    x, y = normalize_batch(x, y)
```

The `normalize_batch` function ([utils/model_utils.py:308-329]()) computes statistics from the input mixture `x` and applies them to both input and target:

```python
mean = x.mean()
std = x.std()
if std != 0:
    x = (x - mean) / std
    y = (y - mean) / std
```

This ensures consistent scaling between mixture and target stems during training. The normalization is temporary (not persisted for inference).

**Sources:** [train.py:83](), [train.py:110-111](), [utils/model_utils.py:308-329]()

---

## Safe Mode Training

Safe mode wraps the forward pass in a try-except block to continue training even if individual batches cause errors (e.g., NaN losses, OOM).

### Usage

```bash
python train.py --config_path CONFIG --safe_mode
```

### Implementation

```python
# train.py:112-118
if safe_mode:
    try:
        with torch.cuda.amp.autocast(enabled=use_amp):
            loss = forward_step(...)
    except Exception as e:
        print(f'Error: {e}')
        continue
```

When an error occurs:
- The batch is skipped
- Training continues with the next batch
- No gradient update or optimizer step occurs
- The error is logged to stdout

This is useful for:
- Training on potentially corrupted datasets
- Debugging training instability
- Recovering from transient GPU errors

**Sources:** [train.py:112-118](), [train.py:399](), [utils/settings.py:50-51]()

---

## Layer Freezing

Layer freezing allows training only a subset of model parameters by setting `requires_grad=False` on specified layers.

### Usage

```bash
python train.py --config_path CONFIG --freeze_layers layer1 encoder.layer2
```

The `--freeze_layers` argument accepts multiple prefix strings. Any parameter whose name starts with one of these prefixes will be frozen.

### Implementation

```python
# train.py:319-330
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

**Example Freezing Strategies:**

| Strategy | Freeze Prefixes | Use Case |
|----------|----------------|----------|
| Fine-tune head only | `encoder`, `transformer` | Transfer learning |
| Freeze encoder | `encoder` | Fast adaptation |
| Freeze early layers | `layer.0`, `layer.1` | Feature extraction |

The number of trainable and frozen parameters is logged at training start.

**Sources:** [train.py:319-330](), [utils/settings.py:101-103]()

---

## Configuration Example

Complete configuration example combining all advanced features:

```yaml
audio:
  chunk_size: 485100
  sample_rate: 44100

training:
  # Basic training
  batch_size: 4
  lr: 0.0001
  num_epochs: 1000
  optimizer: adamw
  
  # Advanced features
  use_amp: true
  grad_clip: 5.0
  normalize: false
  gradient_accumulation_steps: 4
  ema_momentum: 0.999
  
  # Scheduler
  scheduler: ReduceLROnPlateau
  patience: 20
  reduce_factor: 0.95

# Optional: LoRA configuration (see page 13.1)
lora:
  r: 8
  lora_alpha: 16
```

**Sources:** [train.py:272-476](), [utils/settings.py:18-120]()

---

## Feature Interaction Matrix

| Feature | Compatible With | Considerations |
|---------|----------------|----------------|
| EMA | All | Works seamlessly with all features |
| Gradient Accumulation | All | Adjust effective batch size accordingly |
| AMP | All | May cause numerical instability with very small losses |
| Gradient Clipping | AMP | Must unscale gradients before clipping |
| Batch Normalization | All | Training-only normalization, not applied at inference |
| Safe Mode | All | May hide underlying issues; use for debugging |
| Layer Freezing | LoRA | Can freeze base model, train only adapters |
| LoRA | All | Parameter-efficient; see page [#13.1]() |
| TTA | N/A | Inference-only; see page [#13.2]() |

**Sources:** [train.py:1-480]()

---

