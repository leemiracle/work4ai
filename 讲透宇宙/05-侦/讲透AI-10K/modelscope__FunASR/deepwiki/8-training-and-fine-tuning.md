<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/FunASR · page 8 Training and Fine-tuning · fetched 2026-11-19 -->

# Training and Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/images/wechat.png](docs/images/wechat.png)
- [examples/aishell/branchformer/run.sh](examples/aishell/branchformer/run.sh)
- [examples/aishell/conformer/run.sh](examples/aishell/conformer/run.sh)
- [examples/aishell/e_branchformer/run.sh](examples/aishell/e_branchformer/run.sh)
- [examples/aishell/paraformer/run.sh](examples/aishell/paraformer/run.sh)
- [examples/aishell/transformer/run.sh](examples/aishell/transformer/run.sh)
- [funasr/auto/auto_model.py](funasr/auto/auto_model.py)
- [funasr/bin/train.py](funasr/bin/train.py)
- [funasr/bin/train_ds.py](funasr/bin/train_ds.py)
- [funasr/datasets/audio_datasets/espnet_samplers.py](funasr/datasets/audio_datasets/espnet_samplers.py)
- [funasr/datasets/audio_datasets/index_ds.py](funasr/datasets/audio_datasets/index_ds.py)
- [funasr/datasets/audio_datasets/preprocessor.py](funasr/datasets/audio_datasets/preprocessor.py)
- [funasr/datasets/audio_datasets/samplers.py](funasr/datasets/audio_datasets/samplers.py)
- [funasr/datasets/audio_datasets/scp2len.py](funasr/datasets/audio_datasets/scp2len.py)
- [funasr/datasets/audio_datasets/update_jsonl.py](funasr/datasets/audio_datasets/update_jsonl.py)
- [funasr/datasets/dataloader_entry.py](funasr/datasets/dataloader_entry.py)
- [funasr/models/language_model/rnn/decoders.py](funasr/models/language_model/rnn/decoders.py)
- [funasr/train_utils/average_nbest_models.py](funasr/train_utils/average_nbest_models.py)
- [funasr/train_utils/load_pretrained_model.py](funasr/train_utils/load_pretrained_model.py)
- [funasr/train_utils/trainer.py](funasr/train_utils/trainer.py)
- [funasr/train_utils/trainer_ds.py](funasr/train_utils/trainer_ds.py)
- [funasr/utils/misc.py](funasr/utils/misc.py)
- [tests/test_punc_model_none.py](tests/test_punc_model_none.py)
- [tests/test_train_ds_distributed_config.py](tests/test_train_ds_distributed_config.py)
- [tests/test_trainer_ds_unvalidated_ckpt.py](tests/test_trainer_ds_unvalidated_ckpt.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the training and fine-tuning infrastructure within FunASR. It covers the high-level system architecture, training scripts, distributed training strategies, the data pipeline for training, training loops, fine-tuning methodology, checkpoint management, and training monitoring.

This page is a parent page with links to detailed child pages on:

- [Training Configuration](#8.1)
- [Distributed Training](#8.2)
- [Fine-tuning Pre-trained Models](#8.3)
- [Data Preparation](#8.4)

For information on post-training inference, model export, and deployment, please refer to the relevant wiki sections.

---

## Training Architecture Overview

FunASR implements a modular and extensible training architecture supporting various model architectures and distributed computing strategies. The training system centers around two primary training entry points: a standard training script and a DeepSpeed-enabled training script.

```mermaid
title Training Architecture Overview (Natural to Code Entity)

graph TB
  subgraph "Entry Points"
    TrainPy["train.py<br/>Standard Training"]
    TrainDsPy["train_ds.py<br/>DeepSpeed Training"]
  end

  subgraph "Config & Model Initialization"
    HydraMain["@hydra.main<br/>main_hydra()"]
    DownloadModel["download_model()"]
    AutoModelInit["AutoModel.__init__()"]
  end

  subgraph "Trainer Classes"
    TrainerStd["Trainer<br/>funasr/train_utils/trainer.py"]
    TrainerDS["Trainer<br/>funasr/train_utils/trainer_ds.py"]
  end

  subgraph "Model & Optimization"
    ModelClass["tables.model_classes.get()"]
    OptimClasses["optim_classes"]
    SchedulerClasses["scheduler_classes"]
  end

  subgraph "Data Pipeline"
    DataloaderClass["DataloaderMapStyle<br/>from dataloader_entry.py"]
    Dataset["Dataset (AudioDataset / SenseVoiceDataset)"]
    BatchSampler["BatchSampler (various implementations)"]
    IndexDS["IndexDSJsonl (IndexDS)"]
  end

  subgraph "Distributed Strategies"
    DDP["DistributedDataParallel (DDP)"]
    FSDP["FullyShardedDataParallel (FSDP)"]
    DeepSpeed["DeepSpeed Engine"]
  end

  subgraph "Training Loop"
    TrainerLoop["train_epoch(), validate_epoch(), save_checkpoint()"]
  end

  TrainPy --> HydraMain
  TrainDsPy --> HydraMain
  HydraMain --> DownloadModel
  DownloadModel --> AutoModelInit
  AutoModelInit --> ModelClass
  ModelClass --> TrainerStd
  ModelClass --> TrainerDS

  TrainerStd --> TrainerLoop
  TrainerDS --> TrainerLoop

  TrainerLoop --> OptimClasses
  TrainerLoop --> SchedulerClasses

  TrainerStd --> DDP
  TrainerStd --> FSDP
  TrainerDS --> DeepSpeed

  TrainerStd --> DataloaderClass
  TrainerDS --> DataloaderClass
  DataloaderClass --> Dataset
  Dataset --> BatchSampler
  Dataset --> IndexDS
```

**Sources:**  
[funasr/bin/train.py:1-266](), [funasr/bin/train_ds.py:1-245](),  
[funasr/train_utils/trainer.py:39-731](), [funasr/train_utils/trainer_ds.py:45-900]()

---

## Training Entry Points

### Standard Training (`train.py`)

- Utilizes PyTorch DDP and FSDP for distributed training.
- Initializes model via `AutoModel`, supporting model hub downloads.
- Supports freezing parameters and LoRA fine-tuning.
- Wraps model with DDP or FSDP based on configuration.
- Builds optimizer and learning rate scheduler based on configuration.
- Runs structured training loop with checkpoint saving and validation.

```mermaid
title train.py Call Flow (Natural to Code Entity)

graph LR
  main_hydra["@hydra.main main_hydra()"] --> main_fn["main(**kwargs)"]
  main_fn --> set_seed["set_all_random_seed()"]
  main_fn --> dist_init["dist.init_process_group() (if multi-GPU)"]
  main_fn --> automodel["AutoModel(**kwargs)"]
  automodel --> build_model["Build model & tokenizer & frontend"]
  main_fn --> freeze_params["Freeze parameters if configured"]
  main_fn --> wrap_model["Wrap model with DDP or FSDP"]
  main_fn --> build_optim["Create optimizer & scheduler"]
  main_fn --> dataloader["Build dataloader"]
  main_fn --> trainer["Trainer"]
  trainer --> train_loop["Training loop: train_epoch(), validate_epoch()"]
```

**Sources:** [funasr/bin/train.py:41-266]()

---

### DeepSpeed Training (`train_ds.py`)

- Extends standard training with DeepSpeed support for large models.
- Initializes distributed environment including DeepSpeed.
- Wraps model with DeepSpeed engine.
- Uses `Trainer` class tailored for DeepSpeed integration.
- Supports mixed precision and distributed checkpointing.

```mermaid
title train_ds.py Call Flow (Natural to Code Entity)

graph LR
  main_hydra["@hydra.main main_hydra()"] --> main_fn["main(**kwargs)"]
  main_fn --> set_seed["set_all_random_seed()"]
  main_fn --> dist_deepspeed_init["deepspeed.init_distributed() or dist.init_process_group()"]
  main_fn --> automodel["AutoModel(**kwargs)"]
  automodel --> build_model["Build model & tokenizer & frontend"]
  main_fn --> freeze_params["Freeze parameters if configured"]
  main_fn --> mark_lora["Mark LoRA parameters trainable if configured"]
  main_fn --> trainer_ds["Trainer (DeepSpeed version)"]
  trainer_ds --> warp_model["Wrap model with DeepSpeed"]
  trainer_ds --> warp_optim["Wrap optimizer & scheduler with DeepSpeed"]
  trainer_ds --> resume_ckpt["Resume checkpoint"]
  trainer_ds --> train_loop["Training loop"]
```

**Sources:** [funasr/bin/train_ds.py:44-245]()

---

## Data Pipeline for Training

The data pipeline for training is designed to handle large-scale ASR datasets efficiently, supporting distributed data loading and batching strategies.

### Index Dataset (`IndexDSJsonl`)

- Loads and indexes a JSONL dataset for efficient random access.
- Supports splitting large datasets for parallel training shards.

### Dataset Implementations

- **AudioDataset:** Main dataset handling audio and transcriptions, connects with feature frontend and tokenizers.
- **SenseVoiceDataset:** Specialized dataset for multimodal and multi-task training (language id, emotion, events).

### Batch Sampling Strategies

To facilitate efficient batching, several batch sampler classes are registered:

| Sampler Class                      | Batch Type | Description                               | Typical Usage                  |
|-----------------------------------|------------|-------------------------------------------|-------------------------------|
| `CustomDistributedBatchSampler`   | example    | Fixed number of samples per batch         | Simple distributed training   |
| `CustomDistributedDynamicBatchSampler` | token/length | Dynamic batching based on token/frame count | Adaptive GPU memory usage     |
| `CustomDistributedBufferBatchSampler`  | token/length | Buffer-based sorting to batch similar lengths | Better padding efficiency    |
| `EspnetStyleBatchSampler`          | token/length | ESPnet-style batching with length sorting, dynamic batching | ESPnet recipe compatibility |

The **EspnetStyleBatchSampler** batches samples by sorting them based on length and aggregating into batches constrained by target batch size, helping reduce padding and GPU memory waste.

```mermaid
title Data Pipeline Components (Natural to Code Entity)

graph LR
  IndexDS["IndexDSJsonl\n(fun_asr.datasets.audio_datasets.index_ds)"] --> Dataset["AudioDataset / SenseVoiceDataset"]
  Dataset --> BatchSampler["CustomDistributedBatchSampler / EspnetStyleBatchSampler\n(fun_asr.datasets.audio_datasets.samplers)"]
  BatchSampler --> Dataloader["DataloaderMapStyle"]
```

**Sources:** [funasr/datasets/audio_datasets/samplers.py:14-203](), [funasr/datasets/audio_datasets/espnet_samplers.py:13-184](), [funasr/bin/train.py:192-195]()

---

## Training Loop and Components

The core training loop logic is encapsulated in the `Trainer` classes. There are two variants: one for standard training and one for DeepSpeed training.

### Trainer Features:

- Handles **epoch-level training** and validation loops.
- Supports **gradient accumulation** for larger effective batch sizes.
- Implements **mixed precision training** with PyTorch autocast and `GradScaler`.
- Performs **gradient clipping** by norm or value.
- Saves **model checkpoints** periodically.
- Supports **training resume** from checkpoints including optimizer and scheduler state.
- Optionally logs metrics to **TensorBoard** and **Weights & Biases (W&B)**.

### Training and Validation Steps

- `train_epoch()` executes per-batch training, computing loss and gradients, performing optimizer steps.
- `validate_epoch()` runs model evaluation on a validation split without gradient updates.
- Models return a tuple `(loss, stats, weight)` where `stats` contains metrics like accuracy or loss components for logging.

```python
loss, stats, weight = model(**batch)
```

### Checkpointing and Averaging

- Model checkpoints store model, optimizer, scheduler states and tracking metadata.
- Best-N checkpoint averaging is supported via `average_checkpoints()`, saving a smoothed final model improving generalization.

**Sources:** [funasr/train_utils/trainer.py:39-731](), [funasr/train_utils/trainer_ds.py:45-900]()

---

## Fine-tuning Pre-trained Models

Fine-tuning in FunASR integrates smoothly with pretrained models from hubs or local checkpoints.

### Pre-trained Model Loading

- The function `load_pretrained_model()` supports:
  - Flexible key remapping between checkpoint and model state dict keys.
  - Ignoring shape mismatches optionally.
  - Excluding parameters by prefixes.
- Works with local files or OSS buckets transparently.

### Parameter Freezing and LoRA

- Specific parameters or modules can be frozen from training gradients by configuring `freeze_param`.
- LoRA-only fine-tuning is supported by marking only LoRA-related parameters as trainable.

```python
for t in freeze_param:
    for k, p in model.named_parameters():
        if k.startswith(t + ".") or k == t:
            p.requires_grad = False
```

```python
if lora_only:
    mark_only_lora_as_trainable(model, bias=lora_bias)
```

This enables targeted fine-tuning for efficiency or adaptation purposes.

**Sources:** [funasr/bin/train.py:109-126](), [funasr/train_utils/load_pretrained_model.py:14-115]()

---

## Distributed Training

FunASR provides comprehensive distributed training support with the following strategies:

### DistributedDataParallel (DDP)

- Utilizes PyTorch’s built-in DDP.
- Synchronized gradient averaging across GPUs in a single or multiple nodes.
- Default for multi-GPU training when DeepSpeed or FSDP are disabled.

### FullyShardedDataParallel (FSDP)

- For memory-efficient training of large models.
- Automatically shards model parameters and gradients across GPUs.
- Provides customizable wrapping policies.

### DeepSpeed

- Integrates DeepSpeed's ZeRO optimizations for large-scale training.
- Supports mixed precision and optimizer state sharding.
- Configured via JSON config files.
  
```mermaid
title Distributed Training Wrappers (Natural to Code Entity)

graph LR
  TrainerStd["Trainer (funasr/train_utils/trainer.py)"] -->|wrap model| DDP["torch.nn.parallel.DistributedDataParallel"]
  TrainerStd -->|wrap model| FSDP["torch.distributed.fsdp.FullyShardedDataParallel"]
  TrainerDS["Trainer (funasr/train_utils/trainer_ds.py)"] --> DeepSpeed["deepspeed engine"]
```

**Sources:** [funasr/bin/train.py:79-170](), [funasr/bin/train_ds.py:86-99](), [funasr/train_utils/trainer_ds.py:158-160]()

---

## Checkpointing and Model Averaging

FunASR manages checkpoints with sophisticated logic to enhance training robustness:

- Regular checkpoint saving includes model, optimizer, scheduler states.
- Checkpoints are ranked by configured metric (accuracy or loss) to track best models.
- Supports averaging top-N best checkpoints for final deployment.

```mermaid
title Checkpoint Management Flow

graph TB
  Trainer["Trainer"] --> SaveCheckpoint["save_checkpoint()"]
  SaveCheckpoint --> CheckpointFile["Checkpoint File (model.pt)"]
  Trainer --> AverageModels["average_checkpoints()"]
  AverageModels --> AveragedModel["Averaged Model (model.pt.avg)"]
  Trainer --> ResumeCheckpoint["resume_checkpoint()"]
```

**Sources:** [funasr/train_utils/trainer.py:148-333](), [funasr/train_utils/average_nbest_models.py:1-150]()

---

## Training Monitoring

### Logging

- Console logs training metrics every configurable number of steps.
- Metrics include loss, accuracy, GPU memory usage, gradient norms.

### TensorBoard

- Metrics and learning rates are logged with `tensorboardX` to the output directory.

### Weights & Biases (W&B)

- Optional cloud-based monitoring enabled via configuration flags.
- Logs all metrics, gradients, and model checkpoints.

**Sources:** [funasr/train_utils/trainer.py:135-146](), [funasr/train_utils/trainer_ds.py:149-154]()

---

## See Also

- 8.1 [Training Configuration](#8.1)
- 8.2 [Distributed Training](#8.2)
- 8.3 [Fine-tuning Pre-trained Models](#8.3)
- 8.4 [Data Preparation](#8.4)

---

*This page summarizes the training and fine-tuning infrastructure in FunASR, bridging the high-level concepts to specific code entities.*

---

