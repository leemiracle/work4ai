<!-- source: DeepWiki mcp.deepwiki.com · repo Lightricks/LTX-2 · extra page Training Loop Architecture · fetched 2026-11-19 -->

# Training Loop Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-trainer/docs/configuration-reference.md](packages/ltx-trainer/docs/configuration-reference.md)
- [packages/ltx-trainer/src/ltx_trainer/config.py](packages/ltx-trainer/src/ltx_trainer/config.py)
- [packages/ltx-trainer/src/ltx_trainer/quantization.py](packages/ltx-trainer/src/ltx_trainer/quantization.py)
- [packages/ltx-trainer/src/ltx_trainer/trainer.py](packages/ltx-trainer/src/ltx_trainer/trainer.py)

</details>



This document describes the main training loop implementation in the LTX-2 trainer, focusing on the iteration structure, gradient accumulation, optimization steps, and control flow within the `LtxvTrainer.train()` method. It also covers the flow matching objective, timestep sampling, and loss tracking via the `SigmaBucketTracker`.

## Training Loop Overview

The training loop in LTX-2 is implemented in the `LtxvTrainer` class [ltx-trainer/src/ltx_trainer/trainer.py:95]() and follows a gradient accumulation pattern to support large effective batch sizes while managing memory constraints. The loop integrates validation sampling, checkpoint saving, progress tracking, and optional Weights & Biases logging.

### Training Loop Execution Flow

The following diagram maps the high-level logic in `LtxvTrainer.train()` to specific code segments.

```mermaid
graph TB
    Start["LtxvTrainer.train()<br/>[ltx_trainer/trainer.py:134]"] --> Init["Initialization Phase"]
    
    subgraph "Initialization Phase"
        Init --> SetSeed["set_seed(cfg.seed)<br/>[ltx_trainer/trainer.py:156]"]
        SetSeed --> InitOpt["_init_optimizer()<br/>[ltx_trainer/trainer.py:159]"]
        InitOpt --> InitData["_init_dataloader()<br/>[ltx_trainer/trainer.py:169]"]
        InitData --> InitTimestep["_init_timestep_sampler()<br/>[ltx_trainer/trainer.py:171]"]
        InitTimestep --> Sync1["accelerator.wait_for_everyone()<br/>[ltx_trainer/trainer.py:174]"]
    end
    
    Sync1 --> SaveCfg["_save_config()<br/>[ltx_trainer/trainer.py:179]"]
    SaveCfg --> CreateProgress["Create TrainingProgress<br/>[ltx_trainer/trainer.py:198]"]
    CreateProgress --> SetTrainMode["transformer.train()<br/>[ltx_trainer/trainer.py:206]"]
    
    subgraph "Main Training Loop"
        MainLoop["for step in range(steps * grad_accum)<br/>[ltx_trainer/trainer.py:221]"]
        MainLoop --> GetBatch["Get next batch<br/>Handle StopIteration<br/>[ltx_trainer/trainer.py:223]"]
        GetBatch --> AccumCtx["with accelerator.accumulate()<br/>[ltx_trainer/trainer.py:230]"]
        
        AccumCtx --> CheckOptStep{"is_optimization_step?<br/>(step + 1) % grad_accum == 0<br/>[ltx_trainer/trainer.py:231]"}
        CheckOptStep -->|Yes| IncrStep["global_step += 1<br/>[ltx_trainer/trainer.py:233]"]
        CheckOptStep -->|No| TrainStep
        IncrStep --> TrainStep
        
        TrainStep["step_output = _training_step(batch)<br/>[ltx_trainer/trainer.py:235]"]
        TrainStep --> Backward["accelerator.backward(step_output.loss)<br/>[ltx_trainer/trainer.py:236]"]
        Backward --> GradClip{"sync_gradients and<br/>max_grad_norm > 0?<br/>[ltx_trainer/trainer.py:238]"}
        
        GradClip -->|Yes| ClipNorm["clip_grad_norm_()<br/>[ltx_trainer/trainer.py:239]"]
        GradClip -->|No| OptStep
        ClipNorm --> OptStep
        
        OptStep["optimizer.step()<br/>[ltx_trainer/trainer.py:244]"]
        OptStep --> ZeroGrad["optimizer.zero_grad()<br/>[ltx_trainer/trainer.py:245]"]
        ZeroGrad --> LRStep{"lr_scheduler exists?<br/>[ltx_trainer/trainer.py:247]"}
        
        LRStep -->|Yes| StepLR["lr_scheduler.step()<br/>[ltx_trainer/trainer.py:248]"]
        LRStep -->|No| CheckVal
        StepLR --> CheckVal
        
        CheckVal{"validation.interval<br/>and step matches?<br/>[ltx_trainer/trainer.py:251]"}
        CheckVal -->|Yes| RunVal["_sample_videos()<br/>[ltx_trainer/trainer.py:259]"]
        CheckVal -->|No| CheckCkpt
        RunVal --> CheckCkpt
        
        CheckCkpt{"checkpoints.interval<br/>and step matches?<br/>[ltx_trainer/trainer.py:269]"}
        CheckCkpt -->|Yes| SaveCkpt["_save_checkpoint()<br/>[ltx_trainer/trainer.py:275]"]
        CheckCkpt -->|No| Sync2
        SaveCkpt --> Sync2
        
        Sync2["accelerator.wait_for_everyone()<br/>[ltx_trainer/trainer.py:277]"]
        Sync2 --> UpdateProgress["progress.update_training()<br/>[ltx_trainer/trainer.py:289]"]
        UpdateProgress --> LogMetrics{"IS_MAIN_PROCESS and<br/>is_optimization_step?<br/>[ltx_trainer/trainer.py:297]"}
        
        LogMetrics -->|Yes| WandBLog["_log_metrics()<br/>[ltx_trainer/trainer.py:298]"]
        LogMetrics -->|No| MemCheck
        WandBLog --> MemCheck
        
        MemCheck{"step % MEMORY_CHECK_INTERVAL == 0?<br/>[ltx_trainer/trainer.py:323]"}
        MemCheck -->|Yes| SampleMem["Update peak_mem_during_training<br/>[ltx_trainer/trainer.py:324]"]
        MemCheck -->|No| LoopContinue
        SampleMem --> LoopContinue
        
        LoopContinue --> MainLoop
    end
    
    MainLoop --> FinalStats["Collect TrainingStats<br/>[ltx_trainer/trainer.py:328]"]
    FinalStats --> FinalCkpt["_save_checkpoint()<br/>[ltx_trainer/trainer.py:347]"]
    FinalCkpt --> HubUpload{"IS_MAIN_PROCESS and<br/>hub.push_to_hub?<br/>[ltx_trainer/trainer.py:349]"}
    HubUpload -->|Yes| PushHub["push_to_hub()<br/>[ltx_trainer/trainer.py:355]"]
    HubUpload -->|No| EndTraining
    PushHub --> EndTraining
    
    EndTraining["accelerator.end_training()<br/>[ltx_trainer/trainer.py:370]"]
    EndTraining --> Return["Return (saved_path, stats)<br/>[ltx_trainer/trainer.py:372]"]
```

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:134-372]()

## Training Step and Objective

### Data Flow Through Training Step

The `_training_step()` method encapsulates the forward pass and loss calculation. It uses the `TrainingStrategy` [ltx-trainer/src/ltx_trainer/trainer.py:100]() to prepare model inputs and compute the final loss.

```mermaid
graph LR
    Batch["batch dict"] --> Conditions["conditions dict<br/>[ltx_trainer/trainer.py:375]"]
    Batch --> Latents["latents dict<br/>[ltx_trainer/trainer.py:376]"]
    
    Conditions --> Connectors["text_encoder._run_connectors()<br/>[ltx_trainer/trainer.py:382]"]
    Connectors --> VideoEmb["video_prompt_embeds<br/>[ltx_trainer/trainer.py:385]"]
    Connectors --> AudioEmb["audio_prompt_embeds<br/>[ltx_trainer/trainer.py:386]"]
    Connectors --> AttnMask["prompt_attention_mask<br/>[ltx_trainer/trainer.py:387]"]
    
    VideoEmb --> PrepInputs
    AudioEmb --> PrepInputs
    AttnMask --> PrepInputs
    Latents --> PrepInputs
    
    PrepInputs["training_strategy.prepare_training_inputs()<br/>[ltx_trainer/trainer.py:390]"]
    PrepInputs --> ModelInputs["ModelInputs object"]
    
    ModelInputs --> Forward["transformer(video, audio, perturbations)<br/>[ltx_trainer/trainer.py:393]"]
    Forward --> Preds["Predictions"]
    
    Preds --> ComputeLoss["training_strategy.compute_loss()<br/>[ltx_trainer/trainer.py:400]"]
    ComputeLoss --> Loss["loss Tensor<br/>[ltx_trainer/trainer.py:402]"]
    
    Loss --> StepOutput["TrainingStepOutput<br/>[ltx_trainer/trainer.py:403]"]
```

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:374-403]()

### Flow Matching Objective

LTX-2 utilizes a flow matching objective. During `prepare_training_inputs`, noise is added to the latents based on sampled timesteps (sigmas). The model is trained to predict the velocity (vector field) that transforms noise into data.

The `TrainingStepOutput` specifically detaches the `sigma` tensor from the computational graph to ensure it is only used for tracking and logging, not for gradient computation [ltx-trainer/src/ltx_trainer/trainer.py:405]():

```python
return TrainingStepOutput(
    loss=loss,
    sigma=model_inputs.video.timesteps.detach(),
)
```

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:87-93](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:405]()

### Timestep Sampling

Timesteps are sampled according to the strategy defined in the configuration. The trainer initializes a sampler from the `SAMPLERS` registry [ltx-trainer/src/ltx_trainer/trainer.py:51]():

```python
def _init_timestep_sampler(self) -> None:
    sampler_cls = SAMPLERS[self._config.optimization.timestep_sampler]
    self._timestep_sampler = sampler_cls()
```

The sampler is then used by the training strategy to select sigmas for each batch element during input preparation.

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:533-535](), [packages/ltx-trainer/src/ltx_trainer/timestep_samplers.py]()

## Loss Tracking and Bucketing

### SigmaBucketTracker

To provide granular insights into model performance across different noise levels, the trainer uses `SigmaBucketTracker` [ltx-trainer/src/ltx_trainer/trainer.py:50](). This class partitions the sigma range `[0, 1]` into buckets (defaulting to four equal-width buckets: `0.0-0.25`, `0.25-0.5`, `0.5-0.75`, `0.75-1.0`).

| Feature | Description |
|---------|-------------|
| **Update** | Receives per-element sigmas and losses, calculates mean loss per bucket [ltx-trainer/src/ltx_trainer/sigma_tracker.py:41-53](). |
| **Bucketing** | Uses `bisect_right` to efficiently map sigma values to discrete intervals [ltx-trainer/src/ltx_trainer/sigma_tracker.py:36-39](). |
| **Metrics** | Provides a dictionary of bucketed losses for logging to W&B [ltx-trainer/src/ltx_trainer/sigma_tracker.py:55-59](). |

**Sources:** [packages/ltx-trainer/src/ltx_trainer/sigma_tracker.py:10-59]()

### Metric Logging

During the optimization step, the `SigmaBucketTracker` is updated with the results from the training step:

```python
self._sigma_tracker.update(
    sigmas=step_output.sigma.tolist(),
    losses=step_output.loss.tolist(),
)
```

These metrics are then combined with standard training metrics and logged to Weights & Biases via `_log_metrics` [ltx-trainer/src/ltx_trainer/trainer.py:298]().

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:298-305]()

## Gradient Accumulation and Optimization

### Effective Batch Size

The trainer supports gradient accumulation to achieve large effective batch sizes. The logic for determining an optimization step is [ltx-trainer/src/ltx_trainer/trainer.py:231]():

```python
is_optimization_step = (step + 1) % cfg.optimization.gradient_accumulation_steps == 0
```

The global batch size reported in statistics is calculated as:
`cfg.optimization.batch_size * self._accelerator.num_processes` [ltx-trainer/src/ltx_trainer/trainer.py:344]().

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:231-233](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:344]()

### Optimization Sequence

When `is_optimization_step` is true, the following sequence occurs:
1. **Gradient Clipping**: If `max_grad_norm > 0`, gradients are clipped across all trainable parameters using `accelerator.clip_grad_norm_` [ltx-trainer/src/ltx_trainer/trainer.py:238-242]().
2. **Optimizer Step**: Weights are updated using the configured optimizer (e.g., `AdamW`) [ltx-trainer/src/ltx_trainer/trainer.py:244]().
3. **Gradient Zeroing**: `optimizer.zero_grad()` clears the accumulated gradients [ltx-trainer/src/ltx_trainer/trainer.py:245]().
4. **Scheduler Step**: If an LR scheduler is present, it updates the learning rate [ltx-trainer/src/ltx_trainer/trainer.py:248]().

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:238-248]()

## Memory Management

### Peak Memory Tracking

The trainer monitors GPU memory every `MEMORY_CHECK_INTERVAL` (200 steps) [ltx-trainer/src/ltx_trainer/trainer.py:73]():

```python
if step % MEMORY_CHECK_INTERVAL == 0:
    current_mem = get_gpu_memory_gb(device)
    peak_mem_during_training = max(peak_mem_during_training, current_mem)
```

This ensures that memory spikes are captured and reported in the final `TrainingStats` [ltx-trainer/src/ltx_trainer/trainer.py:323-325]().

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:73](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:323-325]()

### Memory Cleanup

The trainer utilizes `free_gpu_memory` [ltx-trainer/src/ltx_trainer/trainer.py:39]() to explicitly clear the cache and collect garbage, which is particularly useful during transitions between training and validation or when handling OOM errors.

**Sources:** [packages/ltx-trainer/src/ltx_trainer/gpu_utils.py]()

---

