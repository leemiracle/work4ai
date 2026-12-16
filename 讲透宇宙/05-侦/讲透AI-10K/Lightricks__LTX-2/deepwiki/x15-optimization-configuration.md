<!-- source: DeepWiki mcp.deepwiki.com · repo Lightricks/LTX-2 · extra page Optimization Configuration · fetched 2026-11-19 -->

# Optimization Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-trainer/docs/configuration-reference.md](packages/ltx-trainer/docs/configuration-reference.md)
- [packages/ltx-trainer/src/ltx_trainer/config.py](packages/ltx-trainer/src/ltx_trainer/config.py)
- [packages/ltx-trainer/src/ltx_trainer/quantization.py](packages/ltx-trainer/src/ltx_trainer/quantization.py)
- [packages/ltx-trainer/src/ltx_trainer/trainer.py](packages/ltx-trainer/src/ltx_trainer/trainer.py)

</details>



## Purpose and Scope

This document describes the `OptimizationConfig` component of the LTX-2 trainer configuration system, which controls core training optimization parameters including learning rates, optimizers, batch sizes, gradient accumulation, and gradient checkpointing. These parameters directly affect training convergence, memory usage, and training speed.

For model and LoRA-specific settings, see [Model Configuration](5.3.1) and [LoRA Configuration](5.3.2). For mixed precision and quantization settings, see [Acceleration Configuration](5.3.5). For general training strategy configuration, see [Training Strategy Configuration](5.3.3).

---

## Configuration Structure

The `OptimizationConfig` class defines the core optimization hyperparameters for training the LTX-2 model. It is one of the sub-configurations within the main `LtxTrainerConfig` structure [packages/ltx-trainer/docs/configuration-reference.md:8-21]().

```mermaid
graph TB
    LtxTrainerConfig["LtxTrainerConfig"]
    OptConfig["OptimizationConfig"]
    
    subgraph "OptimizationConfig Parameters"
        LR["learning_rate: float<br/>Learning rate value"]
        Steps["steps: int<br/>Total training steps"]
        BS["batch_size: int<br/>Per-GPU batch size"]
        GradAccum["gradient_accumulation_steps: int<br/>Gradient accumulation"]
        MaxGrad["max_grad_norm: float<br/>Gradient clipping threshold"]
        OptType["optimizer_type: str<br/>adamw or adamw8bit"]
        SchedType["scheduler_type: str<br/>LR scheduler type"]
        SchedParams["scheduler_params: dict<br/>Scheduler configuration"]
        GradCheck["enable_gradient_checkpointing: bool<br/>Memory optimization"]
    end
    
    LtxTrainerConfig --> OptConfig
    OptConfig --> LR
    OptConfig --> Steps
    OptConfig --> BS
    OptConfig --> GradAccum
    OptConfig --> MaxGrad
    OptConfig --> OptType
    OptConfig --> SchedType
    OptConfig --> SchedParams
    OptConfig --> GradCheck
```

**Diagram: OptimizationConfig Parameter Structure**

Sources: [packages/ltx-trainer/docs/configuration-reference.md:8-21](), [packages/ltx-trainer/docs/configuration-reference.md:184-210]()

---

## Parameter Reference

### Core Training Parameters

| Parameter | Type | Description | Typical Range |
|-----------|------|-------------|---------------|
| `learning_rate` | `float` | Base learning rate for optimizer | `1e-5` to `1e-3` |
| `steps` | `int` | Total number of training steps | `1000` to `10000+` |
| `batch_size` | `int` | Batch size per GPU device | `1` to `8` |
| `gradient_accumulation_steps` | `int` | Steps to accumulate gradients before optimizer update | `1` to `16` |
| `max_grad_norm` | `float` | Gradient clipping threshold (L2 norm) | `0.5` to `2.0` |

### Optimizer Configuration

| Parameter | Type | Options | Description |
|-----------|------|---------|-------------|
| `optimizer_type` | `str` | `"adamw"`, `"adamw8bit"` | Optimizer implementation |

The `LtxvTrainer` initializes the optimizer in `_init_optimizer()` [packages/ltx-trainer/src/ltx_trainer/trainer.py:159-159](). It defaults to standard `AdamW` from `torch.optim` [packages/ltx-trainer/src/ltx_trainer/trainer.py:23-23]().

**Optimizer Comparison:**

```mermaid
graph LR
    subgraph "AdamW Full Precision"
        AdamW["torch.optim.AdamW"]
        AdamW_State["Optimizer State<br/>2x model parameters<br/>Full precision FP32"]
        AdamW_Mem["Memory: ~100%"]
    end
    
    subgraph "AdamW 8-bit"
        AdamW8["bitsandbytes.optim.AdamW8bit"]
        AdamW8_State["Optimizer State<br/>2x model parameters<br/>Quantized INT8"]
        AdamW8_Mem["Memory: ~25%<br/>75% reduction"]
    end
    
    Choice{"Memory<br/>Constraint?"}
    
    Choice -->|No| AdamW
    Choice -->|Yes| AdamW8
    
    AdamW --> AdamW_State
    AdamW_State --> AdamW_Mem
    
    AdamW8 --> AdamW8_State
    AdamW8_State --> AdamW8_Mem
```

**Diagram: Optimizer Memory Trade-offs**

The `adamw8bit` optimizer (provided by `bitsandbytes`) stores optimizer states (momentum and variance) in 8-bit precision instead of 32-bit, reducing memory consumption by approximately 75% for optimizer states. This is critical for training on GPUs with limited VRAM (32GB or less) and is used in the `t2v_lora_low_vram.yaml` config [packages/ltx-trainer/docs/configuration-reference.md:42-42]().

Sources: [packages/ltx-trainer/docs/configuration-reference.md:184-210](), [packages/ltx-trainer/docs/configuration-reference.md:42-42](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:23-23]()

### Learning Rate Scheduler Configuration

The trainer supports several scheduler types imported from `torch.optim.lr_scheduler` [packages/ltx-trainer/src/ltx_trainer/trainer.py:24-31]().

| Parameter | Type | Options | Description |
|-----------|------|---------|-------------|
| `scheduler_type` | `str` | `"constant"`, `"linear"`, `"cosine"`, `"cosine_with_restarts"`, `"polynomial"` | Learning rate schedule strategy |
| `scheduler_params` | `dict` | Varies by scheduler | Additional scheduler-specific parameters |

Sources: [packages/ltx-trainer/docs/configuration-reference.md:184-210](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:24-31]()

---

## Flow Matching Timestep Sampling

LTX-2 training utilizes Flow Matching. The `FlowMatchingConfig` section defines how timesteps ($\sigma$) are sampled during the training loop. The trainer selects a sampler from the `SAMPLERS` registry during initialization [packages/ltx-trainer/src/ltx_trainer/trainer.py:171-171]().

### Sigma Bucketing and Loss Tracking
The trainer uses the `SigmaBucketTracker` class to monitor loss across different noise levels during the training process. This class partitions the $\sigma$ range $[0, 1]$ into buckets (defaulting to four equal-width buckets: `0.0-0.25`, `0.25-0.5`, `0.5-0.75`, `0.75-1.0`) [packages/ltx-trainer/src/ltx_trainer/sigma_tracker.py:10-33]().

The tracker receives per-element sigmas and losses via the `update()` method and computes the mean loss per bucket, allowing for accurate tracking even with large batches [packages/ltx-trainer/src/ltx_trainer/sigma_tracker.py:41-53]().

```mermaid
graph LR
    subgraph "LtxvTrainer Training Step"
        TimestepSample["LtxvTrainer._init_timestep_sampler()"]
        Forward["Model Forward"]
        LossCalc["Compute Loss"]
        Tracker["SigmaBucketTracker.update()"]
    end

    TimestepSample --> Forward
    Forward --> LossCalc
    LossCalc --> Tracker
    Tracker --> Metrics["WandB Logging"]
```

**Diagram: Sigma Tracking Data Flow**

Sources: [packages/ltx-trainer/src/ltx_trainer/sigma_tracker.py:10-59](), [packages/ltx-trainer/docs/configuration-reference.md:21-21](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:131-131]()

---

## Effective Batch Size Calculation

The effective batch size is determined by the interaction between `batch_size`, `gradient_accumulation_steps`, and the number of GPUs:

**Effective Batch Size = `batch_size` × `gradient_accumulation_steps` × Number of GPUs**

### Gradient Accumulation Mechanism

The trainer manages accumulation via the `accelerate` library. Gradients are accumulated over `gradient_accumulation_steps` before an optimizer update is performed.

```mermaid
sequenceDiagram
    participant Data as "DataLoader"
    participant Model as "LTX-2 Model"
    participant Grad as "Gradients"
    participant Opt as "Optimizer"
    
    Note over Data,Opt: gradient_accumulation_steps = 4
    
    loop Accumulation Step 1/4
        Data->>Model: Forward pass (batch 1)
        Model->>Grad: Compute gradients
        Note over Grad: Accumulate (do not update)
    end
    
    loop Accumulation Step 4/4
        Data->>Model: Forward pass (batch 4)
        Model->>Grad: Compute gradients
        Note over Grad: Accumulate
    end
    
    Grad->>Opt: Average accumulated gradients
    Opt->>Model: Update weights
    Grad->>Grad: Zero gradients
```

**Diagram: Gradient Accumulation Workflow**

Sources: [packages/ltx-trainer/docs/configuration-reference.md:184-210]()

---

## Memory Optimization Techniques

### Gradient Checkpointing
The `enable_gradient_checkpointing` flag enables a technique that trades computation for memory by not storing all intermediate activations during the forward pass, recomputing them during the backward pass instead.

### 8-bit Optimizer
As noted in the Optimizer Configuration section, `adamw8bit` reduces the memory footprint of optimizer states by ~75% [packages/ltx-trainer/docs/configuration-reference.md:184-210]().

### Quantization for Training
The trainer supports quantizing the base model using `optimum-quanto` via the `quantize_model` function [packages/ltx-trainer/src/ltx_trainer/quantization.py:52-57](). For large models, a block-by-block approach (`_quantize_blockwise`) is used to minimize peak VRAM usage during the quantization process [packages/ltx-trainer/src/ltx_trainer/quantization.py:110-124]().

**Quantization Exclusions:**
Specific layers are excluded from quantization to maintain numerical stability via `EXCLUDE_PATTERNS` [packages/ltx-trainer/src/ltx_trainer/quantization.py:22-38]():
- `patchify_proj` / `audio_patchify_proj` [packages/ltx-trainer/src/ltx_trainer/quantization.py:24-25]()
- `adaln` layers [packages/ltx-trainer/src/ltx_trainer/quantization.py:30-30]()
- `timestep_embedder` [packages/ltx-trainer/src/ltx_trainer/quantization.py:32-32]()
- Normalization layers (`*norm*`) [packages/ltx-trainer/src/ltx_trainer/quantization.py:37-37]()

Sources: [packages/ltx-trainer/src/ltx_trainer/quantization.py:10-50](), [packages/ltx-trainer/src/ltx_trainer/quantization.py:110-151]()

---

## Configuration Examples

### Standard Configuration (80GB GPU)

```yaml
optimization:
  learning_rate: 1e-4
  steps: 2000
  batch_size: 4
  gradient_accumulation_steps: 2
  max_grad_norm: 1.0
  optimizer_type: "adamw"
  scheduler_type: "cosine"
  scheduler_params: {}
  enable_gradient_checkpointing: false
```

Sources: [packages/ltx-trainer/docs/configuration-reference.md:27-27]()

### Low VRAM Configuration (32GB GPU)

This configuration uses `adamw8bit` and `enable_gradient_checkpointing: true` to fit training into 32GB of VRAM.

```yaml
optimization:
  learning_rate: 1e-4
  steps: 2000
  batch_size: 1
  gradient_accumulation_steps: 8
  max_grad_norm: 1.0
  optimizer_type: "adamw8bit"
  scheduler_type: "linear"
  scheduler_params: {}
  enable_gradient_checkpointing: true
```

Sources: [packages/ltx-trainer/docs/configuration-reference.md:42-42]()

---

