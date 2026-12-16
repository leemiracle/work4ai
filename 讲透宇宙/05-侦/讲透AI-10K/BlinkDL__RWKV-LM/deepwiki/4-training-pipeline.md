<!-- source: DeepWiki mcp.deepwiki.com · repo BlinkDL/RWKV-LM · page 4 Training Pipeline · fetched 2026-11-19 -->

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RWKV-v4neo/src/model_img.py](RWKV-v4neo/src/model_img.py)
- [RWKV-v4neo/src/trainer.py](RWKV-v4neo/src/trainer.py)
- [RWKV-v4neo/train.py](RWKV-v4neo/train.py)
- [RWKV-v7/train_temp/demo-training-prepare.sh](RWKV-v7/train_temp/demo-training-prepare.sh)
- [RWKV-v7/train_temp/demo-training-run.sh](RWKV-v7/train_temp/demo-training-run.sh)
- [RWKV-v7/train_temp/src/model.py](RWKV-v7/train_temp/src/model.py)
- [RWKV-v7/train_temp/train.py](RWKV-v7/train_temp/train.py)

</details>



## Purpose and Scope

This document provides an overview of the training infrastructure for RWKV models, built on PyTorch Lightning. The training pipeline orchestrates data loading, model initialization, optimization, checkpointing, and distributed training across multiple GPUs.

For version-specific training procedures, see:
- RWKV-v7 training: [RWKV-v7 Training](#4.1)
- RWKV-v5 training: [RWKV-v5 Training](#4.2)
- RWKV-v4neo training: [RWKV-v4neo Training](#4.3)

For detailed component documentation, see:
- Data preparation and formats: [Data Preparation](#4.4)
- Training hyperparameter configuration: [Training Configuration](#4.5)
- Callback system and monitoring: [Callbacks and Monitoring](#4.6)
- Weight initialization strategies: [Weight Initialization](#4.7)

## Architecture Overview

The training pipeline consists of four primary layers: configuration management, data loading, model training, and optimization/monitoring. The system is designed to support multiple RWKV versions with minimal code changes.

### Training System Components

```mermaid
graph TB
    subgraph "Configuration Layer"
        ArgParser["ArgumentParser<br/>train.py:16-61"]
        ArgsObj["args object<br/>Hyperparameters + paths"]
    end
    
    subgraph "Data Layer"
        MyDataset["MyDataset<br/>src/dataset.py"]
        DataLoader["PyTorch DataLoader<br/>train.py:68"]
        BinIdx["MMapIndexedDataset<br/>binidx format"]
        NumpyData["numpy arrays<br/>.npy files"]
    end
    
    subgraph "Model Layer"
        ModelInit["Model instantiation<br/>train.py:141-155"]
        RWKV["RWKV model<br/>src/model.py"]
        RWKV7["RWKV-v7 Kernel<br/>RWKV7_CLAMPW_CUDA"]
        LoadCheckpoint["Load checkpoint<br/>train.py:111-132"]
    end
    
    subgraph "Training Layer"
        PLTrainer["PyTorch Lightning Trainer<br/>train.py:10"]
        TrainCallback["train_callback<br/>src/trainer.py:25"]
        LRSchedule["Learning rate schedule<br/>trainer.py:36-73"]
        CheckpointSave["my_save<br/>trainer.py:7-23"]
        WandbLog["wandb logging<br/>trainer.py:105-114"]
    end
    
    ArgParser --> ArgsObj
    ArgsObj --> MyDataset
    ArgsObj --> ModelInit
    ArgsObj --> PLTrainer
    
    MyDataset --> DataLoader
    BinIdx --> MyDataset
    NumpyData --> MyDataset
    
    DataLoader --> PLTrainer
    
    ModelInit --> RWKV
    RWKV --> RWKV7
    LoadCheckpoint --> ModelInit
    
    RWKV --> PLTrainer
    
    PLTrainer --> TrainCallback
    TrainCallback --> LRSchedule
    TrainCallback --> CheckpointSave
    TrainCallback --> WandbLog
```

**Sources:** [RWKV-v7/train_temp/train.py:8-155](), [RWKV-v4neo/src/trainer.py:1-244](), [RWKV-v7/train_temp/src/model.py:43-82]()

## Training Entry Point

The main training script `train.py` serves as the entry point for all training runs. It uses Python's `ArgumentParser` to accept extensive configuration options via command line arguments.

### Command Line Configuration

The script accepts parameters organized into categories for model size, optimization, and hardware orchestration:

| Category | Key Parameters | Description |
|----------|---------------|-------------|
| Model Architecture | `n_layer`, `n_embd`, `head_size` | Model size and attention head configuration |
| Training Schedule | `epoch_count`, `epoch_steps`, `epoch_save` | Duration and checkpointing frequency |
| Optimization | `lr_init`, `lr_final`, `warmup_steps`, `beta1`, `beta2` | Adam optimizer and LR schedule settings |
| Hardware | `accelerator`, `devices`, `num_nodes`, `precision`, `strategy` | Distributed strategy (e.g., DeepSpeed Stage 2/3) |
| RWKV Specific | `my_testing`, `kernel`, `magic_prime`, `head_chunk` | Architecture variants and CUDA kernel selection |

**Sources:** [RWKV-v7/train_temp/train.py:16-61](), [RWKV-v4neo/train.py:54-131]()

### Initialization and Execution Sequence

```mermaid
sequenceDiagram
    participant CLI as Shell Script (demo-training-run.sh)
    participant Main as train.py
    participant Model as src/model.py
    participant Trainer as PL Trainer
    participant Kernel as CUDA Kernels
    
    CLI->>Main: python train.py --my_testing x070 ...
    Main->>Main: Calculate real_bsz (nodes * devices * micro_bsz)
    Main->>Main: Find latest .pth in proj_dir (if stage >= 2)
    Main->>Model: Instantiate RWKV Model
    Model->>Kernel: Load CUDA Kernels (e.g., rwkv7_clampw)
    Main->>Trainer: Initialize with DeepSpeedStrategy
    Main->>Trainer: trainer.fit(model, data_loader)
    Trainer->>Kernel: Execute Fwd/Bwd on GPU
```

**Sources:** [RWKV-v7/train_temp/demo-training-run.sh:56-62](), [RWKV-v7/train_temp/train.py:92-132](), [RWKV-v7/train_temp/src/model.py:51-57]()

### Environment Configuration

The script configures critical environment variables that affect model behavior and kernel performance:

```python
os.environ["RWKV_MY_TESTING"] = args.my_testing        # Architecture version (e.g., x070)
os.environ["RWKV_KERNEL"] = args.kernel                # Custom kernel flags (e.g., @rwkv3)
os.environ["RWKV_CTXLEN"] = str(args.ctx_len)           # Context length for training
os.environ["RWKV_HEAD_SIZE"] = str(args.head_size)     # Dimension per head
```

**Sources:** [RWKV-v7/train_temp/train.py:93-97]()

## PyTorch Lightning Integration

The training pipeline uses PyTorch Lightning for training orchestration, providing automatic handling of distributed training, gradient accumulation, and mixed precision.

### Trainer Configuration

The `Trainer` object is configured with specific settings optimized for RWKV training:

- **No validation**: RWKV training typically skips standard validation loops during large-scale pretraining [RWKV-v7/train_temp/train.py:87-88]().
- **Custom Checkpointing**: Default PL checkpointing is disabled (`enable_checkpointing = False`) in favor of the custom `train_callback` logic [RWKV-v7/train_temp/train.py:83]().
- **Gradient Clipping**: Controlled via `args.grad_clip`, typically set to 1.0 or lower for stability [RWKV-v7/train_temp/train.py:86]().

### Strategy Selection

The pipeline supports multiple distributed training strategies, with DeepSpeed being the primary choice for large models:

| Strategy | Use Case |
|----------|----------|
| `deepspeed_stage_2` | standard multi-GPU training with optimizer state sharding [RWKV-v7/train_temp/demo-training-run.sh:62]() |
| `deepspeed_stage_3` | Maximum memory efficiency with parameter sharding [RWKV-v4neo/src/trainer.py:20-21]() |
| `deepspeed_stage_2_offload` | Fine-tuning large models on limited VRAM [RWKV-v4neo/train.py:52]() |

**Sources:** [RWKV-v7/train_temp/train.py:69-70](), [RWKV-v4neo/src/trainer.py:20-21]()

## Training Callback System

The `train_callback` class implements custom training logic that executes at specific points during training. It handles the learning rate schedule, logging, and checkpoint saving.

### Learning Rate Schedule

The callback implements several LR scheduling strategies:
1. **Exponential/Linear Decay**: Controlled by `lr_init` and `lr_final` over `epoch_count` [RWKV-v4neo/src/trainer.py:38-49]().
2. **Cosine Decay**: Activated when `my_exit_tokens != 0`, calculating progress based on total tokens processed [RWKV-v4neo/src/trainer.py:53-63]().
3. **Warmup**: Linear warmup over `warmup_steps` [RWKV-v4neo/src/trainer.py:72-73]().

### Checkpoint Management

Checkpoints are saved via the `my_save` utility function. In DeepSpeed Stage 3, it uses `trainer.save_checkpoint`, while in other modes it uses standard `torch.save` [RWKV-v4neo/src/trainer.py:7-23]().

The system automatically recovers from the latest checkpoint in the project directory if `train_stage >= 2` [RWKV-v7/train_temp/train.py:111-132]().

**Sources:** [RWKV-v4neo/src/trainer.py:7-91](), [RWKV-v7/train_temp/train.py:111-132]()

## Data Loading and Sampling

The training pipeline supports various data formats, with `binidx` being the standard for large-scale training.

- **Binidx**: Memory-mapped binary format for high-performance loading [RWKV-v7/train_temp/demo-training-run.sh:60]().
- **Magic Prime Sampling**: A deterministic sampling strategy using a large prime number to ensure data coverage across GPUs without redundant loading [RWKV-v7/train_temp/demo-training-run.sh:48-50]().

For detailed data preparation, see [Data Preparation](#4.4).

**Sources:** [RWKV-v7/train_temp/demo-training-run.sh:48-60](), [RWKV-v7/train_temp/train.py:55]()

---

