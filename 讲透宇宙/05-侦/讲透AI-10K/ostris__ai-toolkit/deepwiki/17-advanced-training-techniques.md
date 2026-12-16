<!-- source: DeepWiki mcp.deepwiki.com · repo ostris/ai-toolkit · page 17 Advanced Training Techniques · fetched 2026-11-19 -->

# Advanced Training Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extensions_built_in/sd_trainer/SDTrainer.py](extensions_built_in/sd_trainer/SDTrainer.py)
- [jobs/process/BaseSDTrainProcess.py](jobs/process/BaseSDTrainProcess.py)
- [toolkit/config_modules.py](toolkit/config_modules.py)
- [toolkit/data_loader.py](toolkit/data_loader.py)
- [toolkit/data_transfer_object/data_loader.py](toolkit/data_transfer_object/data_loader.py)
- [toolkit/dataloader_mixins.py](toolkit/dataloader_mixins.py)
- [toolkit/models/base_model.py](toolkit/models/base_model.py)
- [toolkit/stable_diffusion_model.py](toolkit/stable_diffusion_model.py)

</details>



This page documents advanced training strategies supported by the toolkit that extend beyond the standard fine-tuning loop. These techniques improve memory efficiency, training stability, and model quality, providing fine-grained control over the learning process.

For standard training configuration, see [Configuration System](#2). For loss functions and SNR weighting, see [Loss Functions and Training Techniques](#7). For memory optimizations like quantization and layer offloading, see [Resource Management and Optimization](#6).

---

## Overview: Training Enhancement Systems

Advanced training techniques integrate into the core `BaseSDTrainProcess` and its specialized implementations like `SDTrainer`. These systems are configured via the `TrainConfig`, `NetworkConfig`, and `GuidanceConfig` classes in `toolkit/config_modules.py` [toolkit/config_modules.py:348-560](), [toolkit/config_modules.py:177-196](), [toolkit/config_modules.py:648-670]().

**Diagram: "Advanced Training Integration Points"**
```mermaid
graph TD
    ["TrainConfig"] -- "gradient_checkpointing" --> ["Gradient Checkpointing"]
    ["TrainConfig"] -- "dtype: fp16/bf16" --> ["Mixed Precision"]
    ["TrainConfig"] -- "ema_config" --> ["EMA System"]
    ["TrainConfig"] -- "caption_dropout_rate" --> ["Regularization"]
    ["TrainConfig"] -- "guidance_loss_target" --> ["Differential Guidance"]
    
    ["Gradient Checkpointing"] --> ["BaseSDTrainProcess"]
    ["Mixed Precision"] --> ["SDTrainer"]
    ["EMA System"] --> ["ExponentialMovingAverage"]
    ["Regularization"] --> ["SDTrainer.calculate_loss"]
    ["Differential Guidance"] --> ["toolkit/guidance.py"]
```
**Sources:** [toolkit/config_modules.py:348-558](), [jobs/process/BaseSDTrainProcess.py:81-266](), [extensions_built_in/sd_trainer/SDTrainer.py:50-115]()

---

## Gradient Checkpointing and Mixed Precision

These techniques are essential for fitting large models like FLUX.1, SDXL, or Wan2.1 into consumer VRAM.

### Gradient Checkpointing
Gradient checkpointing reduces memory usage by recomputing intermediate activations during the backward pass instead of storing them. In the toolkit, this is enabled via `train.gradient_checkpointing: true` [toolkit/config_modules.py:389](). It is applied to model components like the UNet/Transformer and Text Encoders during the model preparation phase in `StableDiffusion` using `torch.utils.checkpoint` [toolkit/stable_diffusion_model.py:20-20]().

### Mixed Precision
The toolkit supports `fp16` and `bf16` training. 
- **BF16:** Highly recommended for modern GPUs (Ampere and newer) as it offers better numerical stability. The trainer checks for this via `self.is_bfloat` [extensions_built_in/sd_trainer/SDTrainer.py:65-67]().
- **FP16:** Used for older hardware; the `SDTrainer` automatically manages gradient scaling, though it is often disabled for BFloat16 to maintain stability [extensions_built_in/sd_trainer/SDTrainer.py:68-73]().

For details, see [Gradient Checkpointing and Mixed Precision](#17.1).

---

## EMA and Weight Averaging

Exponential Moving Average (EMA) maintains a smoothed copy of the model weights. This shadow copy often produces higher quality and more stable results than the "live" weights.

- **Implementation:** Managed by the `ExponentialMovingAverage` class [jobs/process/BaseSDTrainProcess.py:33-33]().
- **Workflow:** Weights are updated periodically. During sampling or saving, the toolkit can apply EMA weights for stable inference results.
- **Configuration:** Controlled via `ema_config` with parameters like `ema_decay` (typically 0.999) [toolkit/config_modules.py:499-512]().

For details, see [EMA and Weight Averaging](#17.2).

---

## Regularization Techniques

Regularization prevents the model from "forgetting" its base knowledge (catastrophic forgetting) or overfitting to a small dataset.

- **Caption Dropout:** Randomly dropping captions during training to force the model to rely on visual features, configured via `caption_dropout_rate` [toolkit/config_modules.py:409]().
- **Prior Preservation:** Using the base model's own predictions as a target to preserve original concepts. This is triggered by settings like `blank_prompt_preservation` or `diff_output_preservation` [extensions_built_in/sd_trainer/SDTrainer.py:103-110]().
- **Network Dropout:** Applying dropout within LoRA layers via `NetworkConfig.dropout` [toolkit/config_modules.py:184]().

For details, see [Regularization Techniques](#17.3).

---

## Prompt Engineering and Augmentation

The toolkit dynamically modifies prompts during the training loop to increase data variety and robustness.

- **Trigger Words:** Automatically injecting or replacing trigger placeholders in captions using `inject_trigger_into_prompt` [toolkit/dataloader_mixins.py:29-29]().
- **Shuffling & Replacement:** Shuffling tokens or replacing specific strings via `DatasetConfig.replacements` [toolkit/dataloader_mixins.py:174-179]().
- **Prompt Dropout:** Dropping tokens from the prompt at a specified rate to improve conceptual flexibility [toolkit/config_modules.py:409]().

For details, see [Prompt Engineering and Augmentation](#17.4).

---

## Differential Guidance Training

Differential guidance is an advanced loss strategy that calculates the difference between conditional and unconditional predictions to steer the model toward specific attributes.

- **Logic:** It utilizes `get_guidance_loss` and `get_targeted_guidance_loss` to compute gradients that modify targeted model behaviors [extensions_built_in/sd_trainer/SDTrainer.py:20-20]().
- **Use Cases:** Extensively used in Slider training to create directional concept adjustments (e.g., "more realistic" vs "more stylized").
- **Integration:** The `SDTrainer` calculates this loss based on the `GuidanceConfig` and the `guidance_loss_target` parameter [extensions_built_in/sd_trainer/SDTrainer.py:112-119]().

For details, see [Differential Guidance Training](#17.5).

---

## Configuration-to-Code Mapping

The following diagram maps high-level training features to their configuration parameters and implementation code entities.

**Diagram: "Advanced Features: Config to Code Entity Space"**
```mermaid
graph TD
    subgraph "Config_Space [toolkit/config_modules.py]"
        TC_GC["TrainConfig.gradient_checkpointing"]
        TC_EMA["TrainConfig.ema_config"]
        TC_DTYPE["TrainConfig.dtype"]
        TC_GLT["TrainConfig.guidance_loss_target"]
        TC_CD["TrainConfig.caption_dropout_rate"]
        TC_BPP["TrainConfig.blank_prompt_preservation"]
        TC_DOP["TrainConfig.diff_output_preservation"]
        NC_DO["NetworkConfig.dropout"]
    end

    subgraph "Code_Entity_Space"
        BSDT["BaseSDTrainProcess"]
        EMA["toolkit.ema.ExponentialMovingAverage"]
        SDT["extensions_built_in/sd_trainer/SDTrainer.py"]
        TK_GUIDANCE["toolkit/guidance.py"]
        DL_MIXINS["toolkit/dataloader_mixins.py"]
        STABLE_DIFFUSION["toolkit/stable_diffusion_model.py"]
    end

    TC_GC -->|enables_in| BSDT
    TC_EMA -->|instantiates| EMA
    TC_DTYPE -->|sets_dtype_in| SDT
    TC_GLT -->|configures_loss_in| SDT
    TC_CD -->|influences| DL_MIXINS
    TC_BPP -->|enables_in| SDT
    TC_DOP -->|enables_in| SDT
    NC_DO -->|applies_to| STABLE_DIFFUSION

    EMA -.->|updates_weights_in| SDT
    SDT -.->|calls_loss_functions_in| TK_GUIDANCE
    DL_MIXINS -.->|modifies_prompts_for| SDT
```
**Sources:** [toolkit/config_modules.py:348-560](), [toolkit/config_modules.py:177-196](), [jobs/process/BaseSDTrainProcess.py:81-266](), [extensions_built_in/sd_trainer/SDTrainer.py:50-115](), [toolkit/dataloader_mixins.py:29-29](), [toolkit/stable_diffusion_model.py:20-20]()

---

## Summary Table: Advanced Techniques

| Technique | Config Key | Primary File | Purpose |
| :--- | :--- | :--- | :--- |
| **Grad Checkpointing** | `gradient_checkpointing` | `BaseSDTrainProcess.py` | Drastically reduces VRAM usage. |
| **Mixed Precision** | `dtype` | `SDTrainer.py` | Speeds up training and reduces memory. |
| **EMA** | `ema_config` | `toolkit/ema.py` | Stabilizes weights for better inference. |
| **Guidance Loss** | `guidance_loss_target` | `SDTrainer.py` | Targeted behavior modification. |
| **Caption Dropout** | `caption_dropout_rate` | `dataloader_mixins.py` | Prevents overfitting to text. |
| **Prior Pred** | `diff_output_preservation` | `SDTrainer.py` | Preserves base model knowledge. |

**Sources:** [toolkit/config_modules.py:348-560](), [extensions_built_in/sd_trainer/SDTrainer.py:50-115](), [toolkit/dataloader_mixins.py:130-173]()

---

