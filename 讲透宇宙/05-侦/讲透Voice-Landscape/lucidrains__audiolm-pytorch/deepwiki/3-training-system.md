<!-- source: DeepWiki mcp.deepwiki.com · repo lucidrains/audiolm-pytorch · page 3 Training System · fetched 2026-12-09 -->

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [audiolm_pytorch/trainer.py](audiolm_pytorch/trainer.py)

</details>



The AudioLM-PyTorch training system provides the infrastructure for training all components of the AudioLM architecture. This page documents the training classes, their common patterns, and how they work together to train the complete hierarchical audio generation system. For information about the architecture of the core models being trained, see [Architecture](#2).

## Overview

The training system consists of four specialized trainer classes, each responsible for training a specific component of the AudioLM system:

```mermaid
flowchart TB
    subgraph "Trainer Classes"
        SoundStreamTrainer["SoundStreamTrainer"] --> |trains| SoundStream["SoundStream/EncodecWrapper"]
        SemanticTransformerTrainer["SemanticTransformerTrainer"] --> |trains| SemanticTransformer["SemanticTransformer"]
        CoarseTransformerTrainer["CoarseTransformerTrainer"] --> |trains| CoarseTransformer["CoarseTransformer"]
        FineTransformerTrainer["FineTransformerTrainer"] --> |trains| FineTransformer["FineTransformer"]
    end
    
    subgraph "Training Infrastructure"
        Accelerator["🤗 Accelerator"] --- SoundStreamTrainer
        Accelerator --- SemanticTransformerTrainer
        Accelerator --- CoarseTransformerTrainer
        Accelerator --- FineTransformerTrainer
        
        WandB["Weights & Biases"] -.- SoundStreamTrainer
        WandB -.- SemanticTransformerTrainer
        WandB -.- CoarseTransformerTrainer
        WandB -.- FineTransformerTrainer
        
        DatasetHandling["Dataset Handling"] --- SoundStreamTrainer
        DatasetHandling --- SemanticTransformerTrainer
        DatasetHandling --- CoarseTransformerTrainer
        DatasetHandling --- FineTransformerTrainer
    end
```

Sources: [audiolm_pytorch/trainer.py:212-714](), [audiolm_pytorch/trainer.py:717-1006](), [audiolm_pytorch/trainer.py:1010-1308](), [audiolm_pytorch/trainer.py:1312-1605]()

## Common Trainer Architecture

All trainer classes in AudioLM-PyTorch share a common architectural pattern, promoting code reuse and consistency. Each trainer follows this general structure:

```mermaid
classDiagram
    class BaseTrainer {
        +model: Module
        +register_buffer('steps', tensor(0))
        +num_train_steps: int
        +batch_size: int
        +grad_accum_every: int
        +optim: Optimizer
        +max_grad_norm: float
        +dl: DataLoader
        +valid_dl: DataLoader
        +save_model_every: int
        +save_results_every: int
        +results_folder: Path
        +train_step()
        +train()
        +save(path)
        +load(path)
        +print(msg)
        +device: torch.device
        +is_main: bool
    }
    
    class SoundStreamTrainer {
        +soundstream: SoundStream
        +ema_soundstream: EMA
        +multiscale_discriminator_iter()
        +set_model_as_ema_model_()
    }
    
    class SemanticTransformerTrainer {
        +wav2vec: FairseqVQWav2Vec|HubertWithKmeans
        +transformer: SemanticTransformer
        +train_wrapper: SemanticTransformerWrapper
        +generate(*args, **kwargs)
    }
    
    class CoarseTransformerTrainer {
        +transformer: CoarseTransformer
        +codec: SoundStream|EncodecWrapper
        +wav2vec: FairseqVQWav2Vec|HubertWithKmeans
        +train_wrapper: CoarseTransformerWrapper
        +generate(*args, **kwargs)
    }
    
    class FineTransformerTrainer {
        +transformer: FineTransformer
        +codec: SoundStream|EncodecWrapper
        +train_wrapper: FineTransformerWrapper
        +generate(*args, **kwargs)
    }
    
    BaseTrainer <|-- SoundStreamTrainer
    BaseTrainer <|-- SemanticTransformerTrainer
    BaseTrainer <|-- CoarseTransformerTrainer
    BaseTrainer <|-- FineTransformerTrainer
```

Sources: [audiolm_pytorch/trainer.py:212-714](), [audiolm_pytorch/trainer.py:717-1006](), [audiolm_pytorch/trainer.py:1010-1308](), [audiolm_pytorch/trainer.py:1312-1605]()

### Key Shared Components

All trainers incorporate:

1. **Accelerator Integration**: Seamless multi-GPU training through Hugging Face's Accelerator
2. **Optimizer Management**: Handling optimizer state, gradient accumulation, and learning rate scheduling
3. **Checkpointing**: Periodic model saving and loading with version tracking
4. **Validation**: Evaluation on a validation dataset during training
5. **Logging**: Support for console output and optional Weights & Biases integration
6. **Progress Tracking**: Tracking training steps and early stopping

## Trainer Classes

### SoundStreamTrainer

The `SoundStreamTrainer` is responsible for training the neural audio codec (SoundStream or EncodecWrapper), which compresses raw audio into discrete tokens and reconstructs audio from these tokens.

```mermaid
flowchart LR
    subgraph "SoundStreamTrainer"
        direction TB
        Init["Initialize"]
        TrainLoop["Training Loop"]
        Disc["Update Discriminators"]
        Gen["Update Generator"]
        Save["Save Checkpoints"]
        
        Init --> TrainLoop
        TrainLoop --> Gen
        TrainLoop --> Disc
        TrainLoop --> Save
    end
    
    AudioFiles["Audio Files"] --> SoundStreamTrainer
    SoundStreamTrainer --> TrainedCodec["Trained SoundStream/Encodec"]
    
    subgraph "Loss Components"
        ReconLoss["Reconstruction Loss"]
        AdversarialLoss["Adversarial Loss"]
        FeatureLoss["Feature Matching Loss"]
        SpectralLoss["Multi-Spectral Recon Loss"]
        CommitmentLoss["Commitment Loss"]
    end
    
    Gen -.-> ReconLoss & AdversarialLoss & FeatureLoss & SpectralLoss & CommitmentLoss
```

Sources: [audiolm_pytorch/trainer.py:212-714]()

Key features:

- **Dual Optimization**: Manages both generator (encoder/decoder) and discriminator optimizers
- **EMA Support**: Maintains an exponential moving average of model weights
- **Multiple Discriminators**: Handles multiple scale discriminators and STFT discriminator
- **Gradient Penalty**: Applies gradient penalty for improved GAN training stability

### SemanticTransformerTrainer

The `SemanticTransformerTrainer` trains the semantic transformer, which models high-level semantic content from audio extracted by wav2vec or HuBERT.

```mermaid
flowchart LR
    subgraph "SemanticTransformerTrainer"
        direction TB
        Init["Initialize"]
        DataPrep["Data Preparation"]
        TrainLoop["Training Loop"]
        Validate["Validation"]
        Save["Save Checkpoints"]
        
        Init --> DataPrep
        DataPrep --> TrainLoop
        TrainLoop --> Validate
        TrainLoop --> Save
    end
    
    AudioFiles["Audio Files"] --> |extract features| SemanticTransformerTrainer
    SemanticTransformerTrainer --> TrainedModel["Trained SemanticTransformer"]
    
    FeatExtractor["HubertWithKmeans/
    FairseqVQWav2Vec"] --> |used by| SemanticTransformerTrainer
    TextCond["Text Conditioning"] -.-> |optional| SemanticTransformerTrainer
```

Sources: [audiolm_pytorch/trainer.py:717-1006]()

Key features:

- **Feature Extraction**: Integrates with wav2vec or HuBERT for extracting semantic tokens
- **Text Conditioning**: Supports optional text conditioning for text-to-audio generation
- **Dataset Flexibility**: Can work with custom datasets for specialized training

### CoarseTransformerTrainer

The `CoarseTransformerTrainer` trains the coarse transformer, which predicts coarse acoustic tokens based on semantic tokens.

```mermaid
flowchart LR
    subgraph "CoarseTransformerTrainer"
        direction TB
        Init["Initialize"]
        DataPrep["Data Preparation"]
        TrainLoop["Training Loop"]
        GetSemantic["Get Semantic Tokens"]
        PredictCoarse["Predict Coarse Tokens"]
        Validate["Validation"]
        Save["Save Checkpoints"]
        
        Init --> DataPrep
        DataPrep --> TrainLoop
        TrainLoop --> GetSemantic
        GetSemantic --> PredictCoarse
        TrainLoop --> Validate
        TrainLoop --> Save
    end
    
    AudioFiles["Audio Files"] --> CoarseTransformerTrainer
    CoarseTransformerTrainer --> TrainedModel["Trained CoarseTransformer"]
    
    SoundStream["SoundStream/EncodecWrapper"] --> |tokenize audio| CoarseTransformerTrainer
    FeatExtractor["HubertWithKmeans/
    FairseqVQWav2Vec"] --> |extract semantic tokens| CoarseTransformerTrainer
    TextCond["Text Conditioning"] -.-> |optional| CoarseTransformerTrainer
```

Sources: [audiolm_pytorch/trainer.py:1010-1308]()

Key features:

- **Dual Resampling**: Handles different sample rates for semantic and acoustic tokens
- **Transformer Wrapper**: Uses `CoarseTransformerWrapper` to handle the training workflow
- **Codec Integration**: Works with the trained audio codec for acoustic tokenization

### FineTransformerTrainer

The `FineTransformerTrainer` trains the fine transformer, which predicts fine acoustic tokens based on coarse acoustic tokens.

```mermaid
flowchart LR
    subgraph "FineTransformerTrainer"
        direction TB
        Init["Initialize"]
        DataPrep["Data Preparation"]
        TrainLoop["Training Loop"]
        GetCoarse["Get Coarse Tokens"]
        PredictFine["Predict Fine Tokens"]
        Validate["Validation"]
        Save["Save Checkpoints"]
        
        Init --> DataPrep
        DataPrep --> TrainLoop
        TrainLoop --> GetCoarse
        GetCoarse --> PredictFine
        TrainLoop --> Validate
        TrainLoop --> Save
    end
    
    AudioFiles["Audio Files"] --> FineTransformerTrainer
    FineTransformerTrainer --> TrainedModel["Trained FineTransformer"]
    
    SoundStream["SoundStream/EncodecWrapper"] --> |tokenize audio| FineTransformerTrainer
    TextCond["Text Conditioning"] -.-> |optional| FineTransformerTrainer
```

Sources: [audiolm_pytorch/trainer.py:1312-1605]()

Key features:

- **Fine Detail Modeling**: Specialized for modeling the fine-grained acoustic details
- **Token Structure**: Handles the relationship between coarse and fine acoustic tokens
- **Transformer Wrapper**: Uses `FineTransformerWrapper` to handle the training workflow

## Training Process

The training process follows a common pattern across all trainers:

```mermaid
flowchart TD
    subgraph "Training Loop"
        direction LR
        Init["Initialize 
        Trainer & Model"] --> LoadData["Load Data Batch"]
        LoadData --> Forward["Forward Pass"]
        Forward --> CalcLoss["Calculate Loss"]
        CalcLoss --> Backward["Backward Pass"]
        Backward --> GradNorm["Clip Gradient Norm"]
        GradNorm --> OptimStep["Optimizer Step"]
        OptimStep --> Logging["Log Progress"]
        Logging --> Validate["Validate (periodically)"]
        Validate --> Save["Save Checkpoint 
        (periodically)"]
        Save --> |next batch| LoadData
    end
    
    FinishCheck["Check if
    num_train_steps
    reached"] -- "No" --> LoadData
    Save --> FinishCheck
    FinishCheck -- "Yes" --> End["End Training"]
```

Sources: [audiolm_pytorch/trainer.py:555-705](), [audiolm_pytorch/trainer.py:927-998](), [audiolm_pytorch/trainer.py:1222-1307](), [audiolm_pytorch/trainer.py:1526-1603]()

### Data Handling

Data handling involves several key steps:

1. **Dataset Creation**: Audio files are loaded from a folder or a custom dataset is provided
2. **Train/Validation Split**: Data is split into training and validation sets
3. **Batch Preparation**: Data is batched and processed appropriately for each model
4. **Dataloader Cycling**: Infinite data iteration with `cycle()` function

```python
# Dataset creation example for SemanticTransformerTrainer
self.ds = SoundDataset(
    folder,
    max_length = data_max_length,
    target_sample_hz = wav2vec.target_sample_hz,
    seq_len_multiple_of = wav2vec.seq_len_multiple_of
)

# Train/val split
train_size = int((1 - valid_frac) * len(self.ds))
valid_size = len(self.ds) - train_size
self.ds, self.valid_ds = random_split(self.ds, [train_size, valid_size], 
                                      generator = torch.Generator().manual_seed(random_split_seed))

# DataLoader creation
self.dl = get_dataloader(self.ds, batch_size = batch_size, shuffle = True, drop_last = drop_last)
self.valid_dl = get_dataloader(self.valid_ds, batch_size = batch_size, shuffle = True, drop_last = drop_last)

# Cycling
self.dl_iter = cycle(self.dl)
self.valid_dl_iter = cycle(self.valid_dl)
```

Sources: [audiolm_pytorch/trainer.py:795-843]()

### Gradient Accumulation

To effectively increase batch size without increasing memory requirements, all trainers implement gradient accumulation:

```mermaid
flowchart LR
    subgraph "Gradient Accumulation (grad_accum_every=4)"
        direction TB
        Batch1["Process Batch 1"] --> Loss1["Loss/grad_accum_every"]
        Loss1 --> Backward1["backward()"]
        Batch2["Process Batch 2"] --> Loss2["Loss/grad_accum_every"]
        Loss2 --> Backward2["backward()"]
        Batch3["Process Batch 3"] --> Loss3["Loss/grad_accum_every"]
        Loss3 --> Backward3["backward()"]
        Batch4["Process Batch 4"] --> Loss4["Loss/grad_accum_every"]
        Loss4 --> Backward4["backward()"]
        
        Backward1 & Backward2 & Backward3 & Backward4 --> GradClip["Clip Gradients"]
        GradClip --> OptStep["optimizer.step()"]
        OptStep --> ZeroGrad["optimizer.zero_grad()"]
    end
```

Sources: [audiolm_pytorch/trainer.py:940-952](), [audiolm_pytorch/trainer.py:1235-1248](), [audiolm_pytorch/trainer.py:1539-1551]()

### Checkpointing System

The training system implements a robust checkpointing mechanism:

1. **Regular Saving**: Models are saved at intervals defined by `save_model_every`
2. **Version Tracking**: Saved checkpoints include version information
3. **Optimizer State**: Optimizer state is saved for resuming training
4. **Step Counting**: Training step is embedded in the filename for easy tracking
5. **Load Capability**: Models can be loaded from checkpoints with automatic step resumption

```python
# Save method example from SemanticTransformerTrainer
def save(self, path):
    pkg = dict(
        model = self.accelerator.get_state_dict(self.transformer),
        optim = self.optim.state_dict(),
        version = __version__
    )
    torch.save(pkg, path)

# Load method example from SemanticTransformerTrainer
def load(self, path):
    transformer = self.accelerator.unwrap_model(self.transformer)
    pkg = transformer.load(path)
    # trainer-specific things
    self.optim.load_state_dict(pkg['optim'])
    
    # + 1 to start from the next step and avoid overwriting the last checkpoint
    self.steps = torch.tensor([checkpoint_num_steps(path) + 1], device=self.device)
```

Sources: [audiolm_pytorch/trainer.py:862-877](), [audiolm_pytorch/trainer.py:1165-1180](), [audiolm_pytorch/trainer.py:1462-1477]()

## Multi-GPU Training

AudioLM-PyTorch supports distributed training across multiple GPUs through Hugging Face's Accelerator:

```mermaid
flowchart TB
    subgraph "Multi-GPU Training Setup"
        direction LR
        Init["Initialize Accelerator"] --> PrepModels["Prepare Models"]
        PrepModels --> PrepOptim["Prepare Optimizers"]
        PrepOptim --> PrepData["Prepare DataLoaders"]
        
        subgraph "During Training"
            Sync["Synchronization Points"] --> NoSync["No Sync Context"]
            NoSync --> GradAccum["Gradient Accumulation"]
            GradAccum --> WaitForAll["Wait For Everyone"]
        end
        
        PrepData --> Sync
    end
    
    Command["accelerate launch train.py"] --> Init
```

Sources: [audiolm_pytorch/trainer.py:267-280](), [audiolm_pytorch/trainer.py:753-760]()

Key elements of the multi-GPU training system:

1. **Accelerator Configuration**: Users can configure via `accelerate config` command
2. **Model Preparation**: Models, optimizers, and dataloaders are prepared with the accelerator
3. **Gradient Synchronization**: `no_sync` context manages when gradients are synchronized
4. **Process Coordination**: `wait_for_everyone()` ensures all processes are synchronized at key points
5. **Main Process Actions**: `is_main` property determines which process performs actions like saving

To use multi-GPU training, the repo provides simple instructions:

```bash
# At project root
accelerate config

# Then in the same directory
accelerate launch train.py
```

Sources: [README.md:350-358]()

## Experiment Tracking with Weights & Biases

All trainers integrate with Weights & Biases for experiment tracking:

```mermaid
flowchart LR
    subgraph "Weights & Biases Integration"
        direction TB
        SetFlag["use_wandb_tracking = True"] --> InitTracker["Initialize Tracker"]
        InitTracker --> Context["Use wandb_tracker Context"]
        Context --> LogMetrics["Log Metrics"]
        LogMetrics --> SaveModel["Save Models to WandB"]
        SaveModel --> EndTracker["End Tracking"]
    end
    
    Trainer["Trainer Class"] --> SetFlag
    SetFlag --> TrainingLoop["Training Loop with Tracking"]
```

Sources: [audiolm_pytorch/trainer.py:268-275](), [audiolm_pytorch/trainer.py:522-537](), [audiolm_pytorch/trainer.py:910-925]()

Enabling WandB tracking is straightforward:

```python
# Enable WandB tracking
trainer = SoundStreamTrainer(
    soundstream,
    ...,
    use_wandb_tracking = True
)

# Use contextmanager for tracking
with trainer.wandb_tracker(project = 'soundstream', run = 'baseline'):
    trainer.train()
```

Sources: [README.md:138-148]()

## Conclusion

The AudioLM-PyTorch training system provides a comprehensive infrastructure for training all components of the AudioLM architecture. Through the four specialized trainer classes, it manages the complex training process for each component while sharing common patterns and infrastructure. The system supports both single-GPU and multi-GPU training configurations, with robust checkpointing and optional experiment tracking through Weights & Biases.

By following the hierarchical training approach - first training the codec, then the semantic, coarse, and fine transformers - users can train the complete AudioLM system for high-quality audio generation with or without text conditioning.

---

