<!-- source: DeepWiki mcp.deepwiki.com · repo Lightricks/LTX-2 · extra page Validation Sampling · fetched 2026-11-19 -->

# Validation Sampling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-trainer/src/ltx_trainer/validation_runner.py](packages/ltx-trainer/src/ltx_trainer/validation_runner.py)

</details>



## Purpose and Scope

Validation sampling is the process of generating sample videos or images during training to monitor model quality and detect training issues early. This page documents the validation system implemented in the `LtxvTrainer` class, which periodically generates outputs from validation prompts and optionally logs them to Weights & Biases.

The system utilizes the `ValidationRunner` class, which bridges the `ltx-trainer` configuration with the `ltx-core` inference components (schedulers, guiders, and patchifiers).

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:98-103](), [packages/ltx-trainer/src/ltx_trainer/validation_runner.py:1-122]()

---

## Validation Architecture Overview

The validation system is designed to minimize memory overhead and maximize efficiency by pre-caching text embeddings and carefully managing GPU resources.

```mermaid
graph TB
    subgraph "Initialization Phase"
        InitRunner["ValidationRunner Initialization<br/>[validation_runner.py:150-186]"]
        LoadGemma["load_text_encoder()<br/>[validation_runner.py:154-157]"]
        ComputeEmbeds["_cache_prompts()<br/>Compute embeddings for all prompts<br/>[validation_runner.py:302-358]"]
        CacheEmbeds["Cache to CPU as<br/>CachedPromptEmbeddings"]
        UnloadGemma["Unload Gemma model<br/>[validation_runner.py:186]"]
    end
    
    subgraph "Training Loop"
        TrainStep["Training Step<br/>[trainer.py:119-200]"]
        CheckInterval{"Global step %<br/>validation.interval == 0?"}
        TriggerVal["Trigger Validation"]
    end
    
    subgraph "Validation Execution"
        RunVal["ValidationRunner.run()<br/>[validation_runner.py:448-525]"]
        FreeMemory["free_gpu_memory_context()<br/>[validation_runner.py:465]"]
        GenerateLoop["For each validation prompt:<br/>Generate video/image<br/>[validation_runner.py:488-511]"]
        SaveOutputs["Save to samples/ directory<br/>[validation_runner.py:513-523]"]
        LogWandB["Log to WandB<br/>(if enabled)"]
    end
    
    subgraph "Distributed Behavior"
        CheckDist{"Distributed<br/>type?"}
        FSDP["FSDP:<br/>All processes participate"]
        DDP["DDP:<br/>Main process only"]
    end
    
    InitRunner --> LoadGemma
    LoadGemma --> ComputeEmbeds
    ComputeEmbeds --> CacheEmbeds
    CacheEmbeds --> UnloadGemma
    
    TrainStep --> CheckInterval
    CheckInterval -->|Yes| TriggerVal
    CheckInterval -->|No| TrainStep
    
    TriggerVal --> CheckDist
    CheckDist --> FSDP
    CheckDist --> DDP
    FSDP --> RunVal
    DDP --> RunVal
    
    RunVal --> FreeMemory
    FreeMemory --> GenerateLoop
    GenerateLoop --> SaveOutputs
    SaveOutputs --> LogWandB
    LogWandB --> TrainStep
    
    UnloadGemma -.->|"Cached embeddings<br/>used during validation"| GenerateLoop
```

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:98-103](), [packages/ltx-trainer/src/ltx_trainer/validation_runner.py:150-186](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:194-200]()

---

## Validation Trigger Points

Validation sampling occurs at three specific points during training:

| Trigger Point | Condition | Configuration | Code Reference |
|--------------|-----------|---------------|----------------|
| **Initial Validation** | Before training starts (step 0) | `validation.skip_initial_validation == False` | [packages/ltx-trainer/src/ltx_trainer/trainer.py:191-193]() |
| **Periodic Validation** | During training loop | `global_step % validation.interval == 0` | [packages/ltx-trainer/src/ltx_trainer/trainer.py:194-200]() |
| **Final Validation** | After training completes | Implicit (checkpoint saved) | [packages/ltx-trainer/src/ltx_trainer/trainer.py:281-289]() |

The validation interval is checked after each optimization step (accounting for gradient accumulation):

```python
if (
    cfg.validation.interval
    and self._global_step > 0
    and self._global_step % cfg.validation.interval == 0
    and is_optimization_step
):
    # Run validation
```

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:194-200]()

---

## Text Embedding and Media Caching Strategy

To avoid keeping large models loaded during training, the `ValidationRunner` pre-computes and caches both text embeddings and conditioning media during initialization.

### Cached Data Structures

| Structure | Code Entity | Description |
|-----------|-------------|-------------|
| **Prompt Embeddings** | `CachedPromptEmbeddings` | Stores video/audio context for positive and negative prompts. [validation_runner.py:108-115]() |
| **Condition Media** | `CachedConditionMedia` | Stores pre-encoded latents and masks for I2V/V2V conditions. [validation_runner.py:118-124]() |
| **Sample Media** | `CachedSampleMedia` | Map of condition indices to their cached media for a specific sample. [validation_runner.py:127-133]() |

**Sources:** [packages/ltx-trainer/src/ltx_trainer/validation_runner.py:108-133](), [packages/ltx-trainer/src/ltx_trainer/validation_runner.py:302-446]()

---

## ValidationRunner Implementation

The `ValidationRunner` class provides the interface for generating samples during training, utilizing `ltx-core` components such as `VideoLatentTools`, `AudioLatentTools`, and `LTX2Scheduler`.

### Code Entity Space: ValidationRunner Logic

```mermaid
graph TD
    subgraph "ValidationRunner [validation_runner.py:140]"
        Init["__init__()<br/>Loads encoders and caches media"]
        Run["run(transformer, step, ...)<br/>Main entry point"]
        
        subgraph "Internal Pipeline"
            PrepLatents["Prepare LatentState<br/>(Noise + Conditioning)"]
            GetSched["LTX2Scheduler<br/>(Timestep schedule)"]
            GetGuider["MultiModalGuider<br/>(Guidance logic)"]
            Loop["Denoising Loop<br/>EulerDiffusionStep"]
            Decode["Video/Audio Decoding<br/>(Tiled if configured)"]
        end
    end
    
    Run --> PrepLatents
    PrepLatents --> GetSched
    GetSched --> GetGuider
    GetGuider --> Loop
    Loop --> Decode
```

### Generation Parameters

The validation configuration (defined in `ValidationConfig`) specifies all parameters for generation runs, including Spatio-Temporal Guidance (STG) and tiled decoding settings.

| Parameter | Code Entity / Type | Description |
|-----------|--------------------|-------------|
| `prompts` | `list[str]` | Text prompts for generation |
| `video_dims` | `(H, W, F)` | `height`, `width`, `num_frames` [validation_runner.py:489-491]() |
| `stg_scale` | `float` | STG strength (recommended: 1.0) [validation_runner.py:497]() |
| `stg_mode` | `Literal["stg_av", "stg_v"]` | Guidance mode for audio/video [validation_runner.py:498]() |
| `tiled_decoding` | `bool` | Whether to use memory-efficient VAE decoding [validation_runner.py:509]() |

**Sources:** [packages/ltx-trainer/src/ltx_trainer/validation_runner.py:448-525](), [packages/ltx-trainer/src/ltx_trainer/config.py:182-205]()

---

## Memory Management During Validation

Validation sampling is wrapped with aggressive memory management to reclaim GPU resources before and after generation.

### Tiled Decoding
To handle high-resolution validation samples on limited VRAM, `ValidationRunner` supports tiled decoding through the VAE. The tiling configuration is derived from the VAE config using `diffvae_tiling_geometry_from_vae_config` [validation_runner.py:648-651]().

### Resource Cleanup
The `ValidationRunner` uses the `free_gpu_memory_context` to clear the cache before generation and ensure models are moved back to CPU afterwards:

| Function | Location | Purpose |
|----------|----------|---------|
| `free_gpu_memory_context` | [packages/ltx-trainer/src/ltx_trainer/gpu_utils.py:14]() | Context manager that clears CUDA cache and manages model device placement. |
| `optimizer.zero_grad(set_to_none=True)` | [packages/ltx-trainer/src/ltx_trainer/trainer.py:733]() | Releases gradient buffer memory before validation |

**Sources:** [packages/ltx-trainer/src/ltx_trainer/validation_runner.py:465-474](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:724-734]()

---

## Distributed Training Behavior

Validation execution differs between DDP (DistributedDataParallel) and FSDP (FullyShardedDataParallel) modes to handle parameter sharding.

### Rank Padding and Synchronization
In distributed environments, if the number of validation prompts is not divisible by the number of processes, the system handles padding to ensure all processes remain synchronized during collective communication required by FSDP.

```python
# Pad samples so every rank has the same count for synchronization
num_ranks = accelerator.num_processes
samples_per_rank = (len(self._config.samples) + num_ranks - 1) // num_ranks
padded_samples = self._config.samples + [None] * (samples_per_rank * num_ranks - len(self._config.samples))
```

**Sources:** [packages/ltx-trainer/src/ltx_trainer/validation_runner.py:476-486](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:191-200]()

---

## Output Management and Logging

### Saving Logic
Generated samples are saved locally in the `samples/` directory within the training output folder. The system automatically selects the format based on the frame count:
- **Videos:** Saved as `.mp4` using `save_video` [packages/ltx-trainer/src/ltx_trainer/validation_runner.py:522]().
- **Images:** Saved as `.png` using `save_image` [packages/ltx-trainer/src/ltx_trainer/validation_runner.py:519]() if `num_frames == 1`.

### WandB Integration
If configured, the trainer logs these samples to Weights & Biases using `_log_validation_samples`. It wraps paths in `wandb.Video` or `wandb.Image` objects with the original prompt as the caption.

```python
def _log_validation_samples(self, sample_paths: list[Path], prompts: list[str]) -> None:
    # ... logic to log media_cls(str(path), caption=prompt) ...
```

**Sources:** [packages/ltx-trainer/src/ltx_trainer/validation_runner.py:513-523](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:948-958]()

---

