<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/ClearerVoice-Studio · page 4 Training Platform · fetched 2026-12-09 -->

# Training Platform

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [clearvoice/samples/test.wav](clearvoice/samples/test.wav)
- [train/speech_enhancement/solver.py](train/speech_enhancement/solver.py)
- [train/speech_separation/solver.py](train/speech_separation/solver.py)

</details>



## Purpose and Scope

The Training Platform provides comprehensive infrastructure for developing and fine-tuning speech processing models within ClearerVoice-Studio. This platform supports training for multiple speech processing tasks including speech enhancement, speech separation, speech super-resolution, and target speaker extraction. It offers both full model training and fine-tuning capabilities with support for distributed training, checkpoint management, and comprehensive monitoring.

For information about using pre-trained models for inference, see [ClearVoice Inference Platform](#3). For evaluating model performance, see [SpeechScore Evaluation Platform](#5). For detailed documentation of specific training tasks, see [Speech Enhancement Training](#4.1), [Speech Separation Training](#4.2), [Speech Super-Resolution Training](#4.3), and [Target Speaker Extraction Training](#4.4).

## Training Architecture Overview

The Training Platform is built around a modular architecture that separates core training infrastructure from task-specific implementations. The system supports multiple speech processing tasks through unified interfaces while allowing task-specific customization.

```mermaid
graph TB
    subgraph "Training Tasks"
        SE["Speech Enhancement<br/>FRCRN_SE_16K<br/>MossFormer2_SE_48K<br/>MossFormerGAN_SE_16K"]
        SS["Speech Separation<br/>MossFormer2_SS_8K<br/>MossFormer2_SS_16K"]
        SR["Speech Super-Resolution<br/>MossFormer2_SR_48K"]
        TSE["Target Speaker Extraction<br/>Audio-Visual & Neuro-steered"]
    end
    
    subgraph "Core Infrastructure"
        SOLVER["Solver Classes<br/>train/*/solver.py"]
        CONFIG["YAML Configurations<br/>Hyperparameters & Settings"]
        DATA["Data Loaders<br/>Dataset Management"]
        LOSS["Loss Functions<br/>losses/loss.py"]
    end
    
    subgraph "Training Components"
        OPT["Optimizers<br/>Adam, AdamW"]
        SCHED["Schedulers<br/>Learning Rate Control"]
        CKPT["Checkpoint Management<br/>Model State Persistence"]
        TB["TensorBoard<br/>Training Visualization"]
        DIST["Distributed Training<br/>Multi-GPU Support"]
    end
    
    subgraph "Model Storage"
        HF["HuggingFace Models<br/>Pretrained Weights"]
        MS["ModelScope Models<br/>Pretrained Weights"]
        LOCAL["Local Checkpoints<br/>Training States"]
    end
    
    SE --> SOLVER
    SS --> SOLVER
    SR --> SOLVER
    TSE --> SOLVER
    
    SOLVER --> CONFIG
    SOLVER --> DATA
    SOLVER --> LOSS
    
    SOLVER --> OPT
    SOLVER --> SCHED
    SOLVER --> CKPT
    SOLVER --> TB
    SOLVER --> DIST
    
    CKPT --> HF
    CKPT --> MS
    CKPT --> LOCAL
```

Sources: [README.md:42-53](), [train/speech_enhancement/solver.py:12-45](), [train/speech_separation/solver.py:9-32]()

## Core Training Infrastructure

The training infrastructure is centered around the `Solver` class pattern, which provides unified training management across different tasks. Each task implements its own solver with task-specific training loops while sharing common infrastructure components.

```mermaid
graph TD
    subgraph "Solver Base Infrastructure"
        INIT["_init()<br/>Training State Initialization"]
        LOAD["_load_model()<br/>Checkpoint Loading"]
        SAVE["save_checkpoint()<br/>Model Persistence"]
        TRAIN["train()<br/>Main Training Loop"]
    end
    
    subgraph "Speech Enhancement Solver"
        SE_SOLVER["train/speech_enhancement/solver.py<br/>Solver"]
        SE_FRCRN["_run_one_epoch_frcrn_se_16k()<br/>FRCRN Training Loop"]
        SE_MOSS["_run_one_epoch_mossformer2_se_48k()<br/>MossFormer2 Training Loop"]
        SE_GAN["_run_one_epoch_mossformergan_se_16k()<br/>GAN Training Loop"]
    end
    
    subgraph "Speech Separation Solver"
        SS_SOLVER["train/speech_separation/solver.py<br/>Solver"]
        SS_EPOCH["_run_one_epoch_mossformer2_ss()<br/>Separation Training Loop"]
    end
    
    subgraph "Training Components"
        DDP["DistributedDataParallel<br/>Multi-GPU Training"]
        WRITER["SummaryWriter<br/>TensorBoard Logging"]
        OPTIM["Optimizer<br/>Parameter Updates"]
        LOSS_FN["Loss Functions<br/>Task-specific Losses"]
    end
    
    INIT --> LOAD
    LOAD --> TRAIN
    TRAIN --> SAVE
    
    SE_SOLVER --> INIT
    SE_SOLVER --> SE_FRCRN
    SE_SOLVER --> SE_MOSS
    SE_SOLVER --> SE_GAN
    
    SS_SOLVER --> INIT
    SS_SOLVER --> SS_EPOCH
    
    SE_SOLVER --> DDP
    SE_SOLVER --> WRITER
    SE_SOLVER --> OPTIM
    SE_SOLVER --> LOSS_FN
    
    SS_SOLVER --> DDP
    SS_SOLVER --> WRITER
    SS_SOLVER --> OPTIM
    SS_SOLVER --> LOSS_FN
```

Sources: [train/speech_enhancement/solver.py:12-73](), [train/speech_separation/solver.py:9-62]()

## Supported Tasks and Models

The Training Platform supports four main categories of speech processing tasks, each with specific model architectures and training requirements:

| Task | Models | Sample Rates | Key Features |
|------|--------|--------------|--------------|
| Speech Enhancement | FRCRN_SE_16K, MossFormer2_SE_48K, MossFormerGAN_SE_16K | 16kHz, 48kHz | Complex mask estimation, GAN-based training |
| Speech Separation | MossFormer2_SS_8K, MossFormer2_SS_16K | 8kHz, 16kHz | Multi-speaker separation |
| Speech Super-Resolution | MossFormer2_SR_48K | 48kHz | Bandwidth extension |
| Target Speaker Extraction | Audio-Visual, Neuro-steered variants | 8kHz, 16kHz | Multi-modal conditioning |

### Task-Specific Training Methods

Each task implements specialized training methods that handle task-specific requirements:

- **Speech Enhancement**: Supports three different architectures with distinct loss functions including complex mask estimation (`loss_frcrn_se_16k`), full-band processing (`loss_mossformer2_se_48k`), and adversarial training (`loss_mossformergan_se_16k`)
- **Speech Separation**: Implements permutation-invariant training with loss thresholding for stable convergence
- **Speech Super-Resolution**: Focuses on bandwidth extension from low-resolution to high-resolution audio
- **Target Speaker Extraction**: Supports multiple conditioning modalities including face recordings, body gestures, and EEG signals

Sources: [README.md:45-52](), [train/speech_enhancement/solver.py:37-44](), [train/speech_separation/solver.py:29-32]()

## Training Workflow

The training workflow follows a consistent pattern across all tasks, managed by the `Solver.train()` method:

```mermaid
graph TD
    START["Training Start"]
    EPOCH["For Each Epoch"]
    
    subgraph "Training Phase"
        TR_MODE["model.train()"]
        TR_LOOP["_run_one_epoch(train_data)"]
        TR_LOSS["Calculate Training Loss"]
    end
    
    subgraph "Validation Phase"
        VAL_MODE["model.eval()"]
        VAL_LOOP["_run_one_epoch(validation_data)"]
        VAL_LOSS["Calculate Validation Loss"]
    end
    
    subgraph "Test Phase (Optional)"
        TEST_MODE["model.eval()"]
        TEST_LOOP["_run_one_epoch(test_data)"]
        TEST_LOSS["Calculate Test Loss"]
    end
    
    subgraph "Model Management"
        BEST_CHECK["Check Best Model"]
        SAVE_CKPT["save_checkpoint()"]
        HALVING["Learning Rate Halving"]
        EARLY_STOP["Early Stopping Check"]
    end
    
    subgraph "Logging"
        TB_LOG["TensorBoard Logging"]
        PRINT_STATS["Print Statistics"]
    end
    
    START --> EPOCH
    EPOCH --> TR_MODE
    TR_MODE --> TR_LOOP
    TR_LOOP --> TR_LOSS
    
    TR_LOSS --> VAL_MODE
    VAL_MODE --> VAL_LOOP
    VAL_LOOP --> VAL_LOSS
    
    VAL_LOSS --> TEST_MODE
    TEST_MODE --> TEST_LOOP
    TEST_LOOP --> TEST_LOSS
    
    TEST_LOSS --> BEST_CHECK
    BEST_CHECK --> SAVE_CKPT
    SAVE_CKPT --> HALVING
    HALVING --> EARLY_STOP
    
    BEST_CHECK --> TB_LOG
    TB_LOG --> PRINT_STATS
    
    EARLY_STOP -->|Continue| EPOCH
    EARLY_STOP -->|Stop| END["Training Complete"]
```

### Key Training Features

The training infrastructure provides several advanced features:

**Gradient Accumulation**: Controlled by `args.accu_grad` and `args.effec_batch_size` to simulate larger batch sizes on limited hardware.

**Distributed Training**: Automatic setup using `DistributedDataParallel` when `args.distributed` is enabled, with proper tensor reduction across processes.

**Adaptive Learning Rate**: Implements learning rate halving when validation loss plateaus for 5 epochs, with early stopping after 10 epochs without improvement.

**Checkpoint Management**: Maintains both latest checkpoints and best model checkpoints, with support for resuming training from any saved state.

Sources: [train/speech_enhancement/solver.py:185-252](), [train/speech_separation/solver.py:164-231]()

## Configuration and Data Management

The training system uses YAML configuration files to manage hyperparameters and training settings. Key configuration categories include:

- **Model Architecture**: Network selection and architecture-specific parameters
- **Training Parameters**: Learning rates, batch sizes, gradient accumulation settings
- **Data Configuration**: Dataset paths, preprocessing parameters, augmentation settings
- **Distributed Training**: Multi-GPU setup and synchronization parameters
- **Checkpoint Management**: Save frequencies and checkpoint directory settings

The data loading infrastructure supports various dataset formats and implements efficient batching strategies optimized for different speech processing tasks. Each task has specialized data loaders that handle task-specific requirements such as multi-speaker mixtures for separation or multi-modal inputs for target speaker extraction.

Sources: [README.md:19-21](), [train/speech_enhancement/solver.py:13-28](), [train/speech_separation/solver.py:10-26]()

---

