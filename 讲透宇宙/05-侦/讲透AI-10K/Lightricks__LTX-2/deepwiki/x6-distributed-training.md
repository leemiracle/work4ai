<!-- source: DeepWiki mcp.deepwiki.com · repo Lightricks/LTX-2 · extra page Distributed Training · fetched 2026-11-19 -->

# Distributed Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-trainer/docs/configuration-reference.md](packages/ltx-trainer/docs/configuration-reference.md)
- [packages/ltx-trainer/src/ltx_trainer/config.py](packages/ltx-trainer/src/ltx_trainer/config.py)
- [packages/ltx-trainer/src/ltx_trainer/quantization.py](packages/ltx-trainer/src/ltx_trainer/quantization.py)
- [packages/ltx-trainer/src/ltx_trainer/trainer.py](packages/ltx-trainer/src/ltx_trainer/trainer.py)

</details>



This page documents the distributed training infrastructure in the `ltx-trainer` package, which enables training LTX-2 models across multiple GPUs using the HuggingFace Accelerate library. For information about model loading and initialization, see [Model Loading and Initialization](#5.4.2). For information about the main training loop, see [Training Loop Architecture](#5.4.1). For memory optimization strategies, see [Memory Optimization](#5.6).

## Overview

The LTX-Trainer supports multi-GPU training through the **Accelerate** library, which provides a unified interface for both **DistributedDataParallel (DDP)** and **FullyShardedDataParallel (FSDP)** strategies. The distributed configuration is entirely controlled through Accelerate's configuration system (`accelerate config` / `accelerate launch`), with the trainer automatically adapting to the detected distributed type [packages/ltx-trainer/src/ltx_trainer/trainer.py:707-716]().

**Key Features:**
- Automatic detection of distributed mode (DDP/FSDP) via Accelerate [packages/ltx-trainer/src/ltx_trainer/trainer.py:707-716]().
- Process synchronization for collective operations [packages/ltx-trainer/src/ltx_trainer/trainer.py:174]().
- FSDP-specific handling for LoRA training with dtype casting [packages/ltx-trainer/src/ltx_trainer/trainer.py:531-536]().
- Distributed-aware validation sampling [packages/ltx-trainer/src/ltx_trainer/trainer.py:206-215]().
- Collective checkpoint saving with process coordination [packages/ltx-trainer/src/ltx_trainer/trainer.py:877]().

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:15-16](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:108-128](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:174](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:206-215](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:531-536](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:707-716](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:877]()

## Accelerator Initialization

The `Accelerator` is initialized in the `_setup_accelerator` method and serves as the central coordinator for all distributed operations [packages/ltx-trainer/src/ltx_trainer/trainer.py:697](). All distributed setup (number of processes, distributed type, device placement) is controlled by the user's Accelerate configuration, not by trainer parameters.

### Accelerator Configuration

The `Accelerator` is initialized with parameters from `LtxTrainerConfig`, delegating strategy configuration to the Accelerate config file:

```python
self._accelerator = Accelerator(
    mixed_precision=self._config.acceleration.mixed_precision_mode,
    gradient_accumulation_steps=self._config.optimization.gradient_accumulation_steps,
    kwargs_handlers=[DistributedDataParallelKwargs(find_unused_parameters=False)],
)
```
[packages/ltx-trainer/src/ltx_trainer/trainer.py:702-705]()

**Configuration Parameters:**
| Parameter | Source | Purpose |
|-----------|--------|---------|
| `mixed_precision` | `acceleration.mixed_precision_mode` | Controls FP16/BF16/FP8 training |
| `gradient_accumulation_steps` | `optimization.gradient_accumulation_steps` | Simulates larger batch sizes |
| `distributed_type` | Accelerate config | DDP/FSDP/Multi-GPU/TPU |
| `num_processes` | Accelerate config | Number of processes/GPUs |

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:697-705]()

### Distribution Type Detection

After initialization, the `LtxvTrainer` detects the distributed type and logs configuration details:

```python
if self._accelerator.num_processes > 1:
    logger.info(
        f"{self._accelerator.distributed_type.value} distributed training enabled "
        f"with {self._accelerator.num_processes} processes"
    )
    
    local_batch = self._config.optimization.batch_size
    global_batch = self._config.optimization.batch_size * self._accelerator.num_processes
    logger.info(f"Local batch size: {local_batch}, global batch size: {global_batch}")
```
[packages/ltx-trainer/src/ltx_trainer/trainer.py:707-715]()

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:707-715]()

## Distribution Strategies

The trainer supports two primary distributed training strategies, each with different model sharding approaches and memory characteristics.

### DistributedDataParallel (DDP)

DDP replicates the entire model on each GPU and synchronizes gradients across processes during the backward pass.

**Characteristics:**
- **Memory:** Each GPU holds a full model replica.
- **Communication:** Gradient all-reduce after backward pass.
- **Best For:** Models that fit in single-GPU memory, maximizing throughput.

**Code to System Mapping: DDP Logic**
```mermaid
graph LR
    subgraph "GPU_0_Process"
        M0["LtxvTrainer._transformer"]
        B0["DataLoader Batch 0"]
        L0["LtxvTrainer._training_step() Loss"]
        G0["Gradients"]
    end
    
    subgraph "GPU_1_Process"
        M1["LtxvTrainer._transformer"]
        B1["DataLoader Batch 1"]
        L1["LtxvTrainer._training_step() Loss"]
        G1["Gradients"]
    end
    
    AllReduce["DistributedDataParallel<br/>Gradient All-Reduce"]
    
    subgraph "Optimizer_Step"
        O0["LtxvTrainer._optimizer.step()"]
    end
    
    B0 --> M0
    M0 --> L0
    L0 --> G0
    
    B1 --> M1
    M1 --> L1
    L1 --> G1
    
    G0 --> AllReduce
    G1 --> AllReduce
    
    AllReduce --> O0
```

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:15-16](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:702-705]()

### FullyShardedDataParallel (FSDP)

FSDP shards model parameters, gradients, and optimizer states across GPUs, enabling training of models larger than single-GPU memory.

**Characteristics:**
- **Memory:** Parameters sharded across GPUs.
- **Communication:** All-gather before forward/backward, reduce-scatter after backward.
- **Best For:** Models too large for single-GPU memory.

**Code to System Mapping: FSDP Logic**
```mermaid
graph TB
    subgraph "GPU_0_Memory"
        S0["LtxvTrainer._transformer Shard 0"]
    end
    
    subgraph "GPU_1_Memory"
        S1["LtxvTrainer._transformer Shard 1"]
    end
    
    AllGather["FSDP All-Gather"]
    
    subgraph "GPU_0_Compute"
        F0["LtxvTrainer._training_step() Forward"]
        B0["LtxvTrainer._training_step() Backward"]
    end
    
    subgraph "GPU_1_Compute"
        F1["LtxvTrainer._training_step() Forward"]
        B1["LtxvTrainer._training_step() Backward"]
    end
    
    ReduceScatter["FSDP Reduce-Scatter"]
    
    subgraph "GPU_0_Update"
        G0["Gradient Shard 0"]
        O0["LtxvTrainer._optimizer.step()"]
    end
    
    S0 --> AllGather
    S1 --> AllGather
    
    AllGather --> F0
    AllGather --> F1
    
    F0 --> B0
    F1 --> B1
    
    B0 --> ReduceScatter
    B1 --> ReduceScatter
    
    ReduceScatter --> G0
    G0 --> O0
    O0 --> S0
```

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:15-16](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:868]()

## Process Synchronization

The trainer uses process synchronization barriers to coordinate operations across distributed processes, preventing race conditions and ensuring consistent state.

### Synchronization Points

```mermaid
graph TB
    Init["LtxvTrainer.__init__"]
    
    SyncInit["accelerator.wait_for_everyone()<br/>Post-Initialization"]
    
    TrainLoop["LtxvTrainer.train() Loop"]
    
    SyncValidation["accelerator.wait_for_everyone()<br/>After ValidationRunner"]
    
    SyncCheckpoint["accelerator.wait_for_everyone()<br/>After _save_checkpoint()"]
    
    SyncCallback["accelerator.wait_for_everyone()<br/>After step_callback"]
    
    EndTrain["accelerator.end_training()<br/>Final Cleanup"]
    
    Init --> SyncInit
    SyncInit --> TrainLoop
    
    TrainLoop --> SyncValidation
    SyncValidation --> SyncCheckpoint
    SyncCheckpoint --> SyncCallback
    SyncCallback --> TrainLoop
    
    TrainLoop --> EndTrain
```

**Key Synchronization Operations:**

| Location | Purpose |
|----------|---------|
| After initialization | Ensure all processes have loaded models and initialized dataloaders [packages/ltx-trainer/src/ltx_trainer/trainer.py:174]() |
| After validation | Prevent FSDP state corruption or hangs [packages/ltx-trainer/src/ltx_trainer/trainer.py:226]() |
| After checkpoint save | Ensure collective gathering operation completes [packages/ltx-trainer/src/ltx_trainer/trainer.py:877]() |
| After step callback | Synchronize external integrations or logging [packages/ltx-trainer/src/ltx_trainer/trainer.py:232]() |
| Training end | Clean shutdown of distributed resources [packages/ltx-trainer/src/ltx_trainer/trainer.py:319]() |

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:174](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:226](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:232](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:319](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:877]()

### Main Process Detection

Many operations (logging, checkpointing, validation) should only execute on the main process to avoid duplication:

```python
IS_MAIN_PROCESS = os.environ.get("LOCAL_RANK", "0") == "0"
```
[packages/ltx-trainer/src/ltx_trainer/trainer.py:65]()

This global flag is checked throughout the trainer:

- **Progress bars disabled** for non-main processes [packages/ltx-trainer/src/ltx_trainer/trainer.py:66-69]().
- **Validation sampling** restricted to main process in DDP mode [packages/ltx-trainer/src/ltx_trainer/trainer.py:212]().
- **Checkpoint file I/O** restricted to main process [packages/ltx-trainer/src/ltx_trainer/trainer.py:880]().
- **W&B logging** restricted to main process [packages/ltx-trainer/src/ltx_trainer/trainer.py:944]().
- **Configuration saving** restricted to main process [packages/ltx-trainer/src/ltx_trainer/trainer.py:933]().

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:65](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:66-69](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:212](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:880](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:933](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:944]()

## FSDP-Specific Considerations

FSDP requires special handling in several areas due to its parameter sharding mechanism and strict dtype requirements.

### Dtype Casting for LoRA

FSDP requires uniform dtype across all parameters within wrapped modules. In LoRA mode, PEFT creates LoRA parameters in FP32 while the base model remains in BF16, causing dtype mismatches. The trainer resolves this by casting the entire model to FP32 when using FSDP + LoRA:

```python
if self._accelerator.distributed_type == DistributedType.FSDP and self._config.model.training_mode == "lora":
    logger.debug("FSDP: casting transformer to FP32 for uniform dtype")
    self._transformer = self._transformer.to(dtype=torch.float32)
```
[packages/ltx-trainer/src/ltx_trainer/trainer.py:531-536]()

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:531-536]()

### Validation in FSDP

FSDP requires all processes to participate in validation sampling to maintain model state consistency across the shard group. In contrast, DDP allows only the main process to perform validation:

```python
if self._accelerator.distributed_type == DistributedType.FSDP:
    # FSDP: All processes must participate in validation
    sampled_videos_paths = self._sample_videos(progress)
    if IS_MAIN_PROCESS and sampled_videos_paths and self._config.wandb.log_validation_videos:
        self._log_validation_samples(sampled_videos_paths, cfg.validation.prompts)
# DDP: Only main process runs validation
elif IS_MAIN_PROCESS:
    sampled_videos_paths = self._sample_videos(progress)
    if sampled_videos_paths and self._config.wandb.log_validation_videos:
        self._log_validation_samples(sampled_videos_paths, cfg.validation.prompts)
```
[packages/ltx-trainer/src/ltx_trainer/trainer.py:206-215]()

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:206-215]()

### torch.compile Compatibility

The trainer detects and logs when `torch.compile` is enabled via Accelerate's dynamo plugin, with special warnings for FSDP:

```python
is_compile_enabled = (
    hasattr(self._accelerator.state, "dynamo_plugin") 
    and self._accelerator.state.dynamo_plugin.backend != "NO"
)
if is_compile_enabled:
    plugin = self._accelerator.state.dynamo_plugin
    logger.info(f"torch.compile enabled via Accelerate: backend={plugin.backend}, mode={plugin.mode}")
    
    if self._accelerator.distributed_type == DistributedType.FSDP:
        logger.warning(
            "FSDP + torch.compile is experimental and may hang on the first training iteration."
        )
```
[packages/ltx-trainer/src/ltx_trainer/trainer.py:718-729]()

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:718-729]()

## Checkpoint Management

Checkpoint saving in distributed training requires collective operations to gather model parameters from all processes.

### State Dictionary Collection

The `accelerator.get_state_dict()` method is a collective operation that all processes must participate in to reconstruct the full model state [packages/ltx-trainer/src/ltx_trainer/trainer.py:878]().

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:865-918](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:878]()

### LoRA State Extraction

For LoRA training, checkpoint saving extracts only adapter weights using `get_peft_model_state_dict()`. In FSDP mode, the full state dict must be passed to the extraction utility since model parameters aren't directly accessible [packages/ltx-trainer/src/ltx_trainer/trainer.py:889-891]().

```python
if is_lora:
    unwrapped = self._accelerator.unwrap_model(self._transformer, keep_torch_compile=False)
    # For FSDP, pass full_state_dict since model params aren't directly accessible
    state_dict = get_peft_model_state_dict(unwrapped, state_dict=full_state_dict if is_fsdp else None)
```
[packages/ltx-trainer/src/ltx_trainer/trainer.py:889-891]()

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:889-891]()

## Seed Synchronization

The trainer ensures deterministic training across processes by setting the same seed for all processes using `accelerate.utils.set_seed`:

```python
set_seed(cfg.seed)
logger.debug(f"Process {self._accelerator.process_index} using seed: {cfg.seed}")
```
[packages/ltx-trainer/src/ltx_trainer/trainer.py:156-157]()

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:156-157]()

---

