<!-- source: DeepWiki mcp.deepwiki.com · repo ZhangXInFD/SpeechTokenizer · page 3 Training System · fetched 2026-12-09 -->

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [speechtokenizer/trainer/__init__.py](speechtokenizer/trainer/__init__.py)
- [speechtokenizer/trainer/trainer.py](speechtokenizer/trainer/trainer.py)

</details>



This document covers the training infrastructure for the SpeechTokenizer model, including the adversarial training setup, loss functions, optimization strategies, and data processing pipeline. The training system is built around the `SpeechTokenizerTrainer` class which orchestrates the entire training process using multiple discriminators and various loss functions.

For information about the core model architecture being trained, see [Core Architecture](#2). For details about data preprocessing and HuBERT representation extraction, see [Data Processing](#4).

## Training Architecture Overview

The SpeechTokenizer training system employs an adversarial training approach with a generator-discriminator setup. The generator is the `SpeechTokenizer` model itself, while multiple discriminators provide adversarial supervision from different perspectives.

```mermaid
graph TB
    subgraph "Generator Training"
        SpeechTokenizer["SpeechTokenizer<br/>(Generator)"]
        GenOptim["optim_g<br/>(AdamW Optimizer)"]
        GenSched["scheduler_g<br/>(CosineAnnealingLR)"]
    end
    
    subgraph "Discriminator Training"
        MPD["MultiPeriodDiscriminator<br/>(Temporal Analysis)"]
        MSD["MultiScaleDiscriminator<br/>(Multi-Resolution)"]
        MSTFTD["MultiScaleSTFTDiscriminator<br/>(Frequency Domain)"]
        DiscOptim["optim_d<br/>(AdamW Optimizer)"]
        DiscSched["scheduler_d<br/>(CosineAnnealingLR)"]
    end
    
    subgraph "Training Orchestration"
        Trainer["SpeechTokenizerTrainer<br/>(Main Training Loop)"]
        Accelerator["Accelerator<br/>(Distributed Training)"]
        DataLoader["get_dataloader<br/>(Data Pipeline)"]
    end
    
    subgraph "Loss Computation"
        MelLoss["mel_loss<br/>(Perceptual Quality)"]
        ReconLoss["recon_loss<br/>(L1 Waveform)"]
        AdvLoss["adversarial_loss<br/>(Fool Discriminators)"]
        DistillLoss["distill_loss<br/>(Semantic Alignment)"]
        CommitLoss["loss_q<br/>(VQ Commitment)"]
        DiscLoss["discriminator_loss<br/>(Real vs Fake)"]
        FeatLoss["feature_loss<br/>(Intermediate Features)"]
    end
    
    Trainer --> SpeechTokenizer
    Trainer --> MPD
    Trainer --> MSD
    Trainer --> MSTFTD
    Trainer --> Accelerator
    Trainer --> DataLoader
    
    SpeechTokenizer --> MelLoss
    SpeechTokenizer --> ReconLoss
    SpeechTokenizer --> AdvLoss
    SpeechTokenizer --> DistillLoss
    SpeechTokenizer --> CommitLoss
    
    MPD --> DiscLoss
    MSD --> DiscLoss
    MSTFTD --> DiscLoss
    MPD --> FeatLoss
    MSD --> FeatLoss
    MSTFTD --> FeatLoss
    
    GenOptim --> SpeechTokenizer
    GenSched --> GenOptim
    DiscOptim --> MPD
    DiscOptim --> MSD
    DiscOptim --> MSTFTD
    DiscSched --> DiscOptim
```

Sources: [speechtokenizer/trainer/trainer.py:57-429](), [README.md:111-165]()

## Core Training Components

### SpeechTokenizerTrainer

The `SpeechTokenizerTrainer` class serves as the central orchestrator for the entire training process. It manages both generator and discriminator training in an adversarial setup.

| Component | Type | Purpose |
|-----------|------|---------|
| `generator` | `SpeechTokenizer` | The main model being trained |
| `discriminators` | `dict` | Collection of discriminator models |
| `optim_g` | `torch.optim.AdamW` | Generator optimizer |
| `optim_d` | `torch.optim.AdamW` | Discriminator optimizer |
| `scheduler_g` | `CosineAnnealingLR` | Generator learning rate scheduler |
| `scheduler_d` | `CosineAnnealingLR` | Discriminator learning rate scheduler |
| `accelerator` | `Accelerator` | Distributed training support |

The trainer initialization occurs in the `__init__` method which sets up all components, data loaders, optimizers, and training configuration parameters.

Sources: [speechtokenizer/trainer/trainer.py:57-224]()

### Training Loop Workflow

The training process follows a structured adversarial training loop where discriminators and generator are trained alternately:

```mermaid
graph TD
    Start["Training Loop Start"] --> LoadBatch["Load Batch<br/>(x, semantic_feature)"]
    LoadBatch --> GenForward["Generator Forward<br/>x_hat, loss_q, feature = generator(x)"]
    
    GenForward --> DiscTrain["Discriminator Training Phase"]
    
    subgraph "Discriminator Phase"
        DiscTrain --> ZeroDiscGrad["optim_d.zero_grad()"]
        ZeroDiscGrad --> DiscForward["Discriminator Forward<br/>(Real vs Fake Classification)"]
        DiscForward --> DiscLossComp["Compute discriminator_loss"]
        DiscLossComp --> DiscBackward["accelerator.backward(loss_disc_all)"]
        DiscBackward --> DiscStep["optim_d.step()"]
    end
    
    DiscStep --> GenTrain["Generator Training Phase"]
    
    subgraph "Generator Phase"
        GenTrain --> ZeroGenGrad["optim_g.zero_grad()"]
        ZeroGenGrad --> GenLossComp["Compute Combined Loss<br/>mel + recon + adversarial + distill + commit"]
        GenLossComp --> GenBackward["accelerator.backward(loss_generator_all)"]
        GenBackward --> GenStep["optim_g.step()"]
    end
    
    GenStep --> UpdateLR["Update Learning Rate<br/>(Warmup or Cosine Schedule)"]
    UpdateLR --> Validation["Validation & Checkpointing<br/>(Every save_model_steps)"]
    Validation --> NextBatch["Next Batch"]
    NextBatch --> LoadBatch
```

Sources: [speechtokenizer/trainer/trainer.py:302-423]()

## Loss Functions

The training system employs multiple loss functions that work together to train the SpeechTokenizer effectively:

### Generator Losses

| Loss Type | Function | Weight Parameter | Purpose |
|-----------|----------|------------------|---------|
| Mel-Spectrogram Loss | `mel_loss` | `mel_loss_lambdas` | Perceptual audio quality |
| Reconstruction Loss | `recon_loss` | `recon_loss_lambda` | L1 waveform reconstruction |
| Adversarial Loss | `adversarial_loss` | Implicit | Fool discriminators |
| Distillation Loss | `distill_loss` | `distill_loss_lambda` | Semantic alignment with HuBERT |
| Commitment Loss | `loss_q` | `commitment_loss_lambda` | Vector quantization regularization |

### Distillation Loss Types

The system supports two types of distillation loss controlled by the `distill_type` configuration:

```mermaid
graph LR
    subgraph "Distillation Loss Selection"
        Config["distill_type config"] --> DAxis["d_axis_distill_loss<br/>(Default)"]
        Config --> TAxis["t_axis_distill_loss<br/>(Alternative)"]
        
        TAxis --> LambdaSim["lambda_sim parameter<br/>(Similarity weight)"]
    end
    
    subgraph "HuBERT Alignment"
        SemanticFeature["semantic_feature<br/>(HuBERT representations)"] --> DistillLoss["distill_loss function"]
        GeneratorFeature["feature<br/>(Generator output)"] --> DistillLoss
        DistillLoss --> Alignment["Semantic Alignment Loss"]
    end
```

The loss computation occurs in the main training loop where all losses are combined:

```python
loss_generator_all = loss_feature + loss_adversarial + loss_mel + loss_q * self.commitment_loss_lambda + loss_recon * self.recon_loss_lambda + self.distill_loss_lambda * loss_distill
```

Sources: [speechtokenizer/trainer/trainer.py:110-127](), [speechtokenizer/trainer/trainer.py:341-346]()

## Data Loading Pipeline

### Dataset and DataLoader Setup

The training system uses the `audioDataset` class to handle audio file loading and preprocessing:

| Component | Configuration | Purpose |
|-----------|---------------|---------|
| `audioDataset` | Training dataset | Loads audio files and semantic features |
| `get_dataloader` | Batch processing | Creates PyTorch DataLoader with batching |
| `segment_size` | Audio segmentation | Determines input audio length |
| `downsample_rate` | Rate matching | Matches model's expected input rate |

The data loading setup distinguishes between training and validation datasets:

```mermaid
graph TB
    subgraph "Training Data"
        TrainFiles["train_files<br/>(File list)"] --> TrainDataset["audioDataset<br/>(Training)"]
        TrainDataset --> TrainLoader["DataLoader<br/>(Batch training)"]
        TrainLoader --> SegmentSize["segment_size<br/>(Dynamic length)"]
    end
    
    subgraph "Validation Data"
        ValidFiles["valid_files<br/>(File list)"] --> ValidDataset["audioDataset<br/>(Validation)"]
        ValidDataset --> ValidLoader["DataLoader<br/>(Single samples)"]
        ValidLoader --> FixedLength["30 seconds<br/>(Fixed length)"]
    end
    
    subgraph "Data Configuration"
        SampleRate["sample_rate<br/>(Audio sampling rate)"]
        DownsampleRate["downsample_rate<br/>(Model rate matching)"]
        BatchSize["batch_size<br/>(Training batch size)"]
    end
    
    SampleRate --> TrainDataset
    SampleRate --> ValidDataset
    DownsampleRate --> TrainDataset
    DownsampleRate --> ValidDataset
    BatchSize --> TrainLoader
```

Each data file entry follows the format: `"<audio_file_path>\t<semantic_file_path>"` linking audio files with their pre-extracted HuBERT semantic representations.

Sources: [speechtokenizer/trainer/trainer.py:136-167]()

## Optimization and Scheduling

### Optimizer Configuration

Both generator and discriminator use AdamW optimizers with identical hyperparameters:

| Parameter | Configuration Source | Description |
|-----------|---------------------|-------------|
| Learning Rate | `cfg.get("learning_rate")` | Base learning rate |
| Weight Decay | `cfg.get("wd")` | L2 regularization |
| Betas | `cfg.get("betas")` | Adam momentum parameters |

### Learning Rate Scheduling

The system implements a two-phase learning rate schedule:

1. **Warmup Phase**: Linear interpolation from `initial_learning_rate` to `learning_rate`
2. **Cosine Annealing**: Cosine decay over the total training steps

```mermaid
graph LR
    subgraph "Learning Rate Schedule"
        Steps["Training Steps"] --> Warmup["Warmup Phase<br/>(steps < num_warmup_steps)"]
        Steps --> Cosine["Cosine Annealing<br/>(steps >= num_warmup_steps)"]
        
        Warmup --> LinearLR["Linear Interpolation<br/>initial_lr → lr"]
        Cosine --> CosineLR["CosineAnnealingLR<br/>T_max = num_train_steps"]
    end
    
    subgraph "Schedule Application"
        GenScheduler["scheduler_g<br/>(Generator)"] --> UpdateGenLR["Update Generator LR"]
        DiscScheduler["scheduler_d<br/>(Discriminator)"] --> UpdateDiscLR["Update Discriminator LR"]
    end
```

The total number of training steps is calculated as: `epochs * dataset_size // batch_size`

Sources: [speechtokenizer/trainer/trainer.py:169-192](), [speechtokenizer/trainer/trainer.py:285-290](), [speechtokenizer/trainer/trainer.py:409-421]()

## Distributed Training Support

The training system leverages the HuggingFace Accelerate library for distributed training capabilities:

| Component | Purpose |
|-----------|---------|
| `Accelerator` | Distributed training orchestration |
| `DistributedDataParallelKwargs` | DDP configuration |
| `DataLoaderConfiguration` | Data loading for distributed setup |
| `split_batches` | Batch splitting strategy |

All models, optimizers, schedulers, and data loaders are prepared through the accelerator's `prepare()` method to ensure proper distributed training setup.

Sources: [speechtokenizer/trainer/trainer.py:20](), [speechtokenizer/trainer/trainer.py:67-97](), [speechtokenizer/trainer/trainer.py:197-221]()

---

