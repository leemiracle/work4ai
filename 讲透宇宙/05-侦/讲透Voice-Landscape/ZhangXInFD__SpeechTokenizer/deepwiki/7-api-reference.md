<!-- source: DeepWiki mcp.deepwiki.com · repo ZhangXInFD/SpeechTokenizer · page 7 API Reference · fetched 2026-12-09 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [speechtokenizer/__init__.py](speechtokenizer/__init__.py)
- [speechtokenizer/model.py](speechtokenizer/model.py)
- [speechtokenizer/trainer/trainer.py](speechtokenizer/trainer/trainer.py)

</details>



This document provides comprehensive API documentation for the SpeechTokenizer codebase, covering the main classes and functions used for model inference and training. The API is organized into two primary components: the core `SpeechTokenizer` model for encoding and decoding speech, and the `SpeechTokenizerTrainer` for training new models.

For detailed model usage examples, see [Usage Examples](#6). For configuration options, see [Configuration](#5).

## API Architecture Overview

The SpeechTokenizer API follows a clear separation between inference and training functionality:

```mermaid
graph TB
    subgraph "Core API Entry Points"
        INIT["speechtokenizer.__init__<br/>Package Exports"]
        ST_CLASS["SpeechTokenizer<br/>Main Model Class"]
        STT_CLASS["SpeechTokenizerTrainer<br/>Training Orchestrator"]
    end
    
    subgraph "SpeechTokenizer Model API"
        LOAD_METHOD["load_from_checkpoint()<br/>Class Method"]
        FORWARD_METHOD["forward()<br/>Full Processing"]
        ENCODE_METHOD["encode()<br/>Audio → Tokens"]
        DECODE_METHOD["decode()<br/>Tokens → Audio"]
        FORWARD_FEATURE["forward_feature()<br/>Feature Extraction"]
    end
    
    subgraph "SpeechTokenizerTrainer API"
        INIT_TRAINER["__init__()<br/>Setup Training"]
        TRAIN_METHOD["train()<br/>Main Training Loop"]
        CONTINUE_TRAIN["continue_train()<br/>Resume Training"]
        SAVE_METHOD["save()<br/>Save Checkpoint"]
        LOAD_METHOD["load()<br/>Load Checkpoint"]
    end
    
    subgraph "Supporting Components"
        CONFIG["JSON Configuration<br/>Model Parameters"]
        DATASET["audioDataset<br/>Data Loading"]
        OPTIMIZERS["Optimizers<br/>AdamW Configuration"]
        DISCRIMINATORS["Discriminator Models<br/>MPD, MSD, MSTFTD"]
    end
    
    INIT --> ST_CLASS
    INIT --> STT_CLASS
    
    ST_CLASS --> LOAD_METHOD
    ST_CLASS --> FORWARD_METHOD
    ST_CLASS --> ENCODE_METHOD
    ST_CLASS --> DECODE_METHOD
    ST_CLASS --> FORWARD_FEATURE
    
    STT_CLASS --> INIT_TRAINER
    STT_CLASS --> TRAIN_METHOD
    STT_CLASS --> CONTINUE_TRAIN
    STT_CLASS --> SAVE_METHOD
    STT_CLASS --> LOAD_METHOD
    
    CONFIG --> ST_CLASS
    CONFIG --> STT_CLASS
    DATASET --> STT_CLASS
    OPTIMIZERS --> STT_CLASS
    DISCRIMINATORS --> STT_CLASS
```

Sources: [speechtokenizer/__init__.py:1-4](), [speechtokenizer/model.py:14-184](), [speechtokenizer/trainer/trainer.py:57-429]()

## Code Entity Mapping

This diagram maps the high-level API concepts to specific code entities in the repository:

```mermaid
graph LR
    subgraph "Python Package Structure"
        PKG_INIT["speechtokenizer/__init__.py<br/>from .model import SpeechTokenizer<br/>from .trainer import SpeechTokenizerTrainer"]
        MODEL_FILE["speechtokenizer/model.py<br/>class SpeechTokenizer"]
        TRAINER_FILE["speechtokenizer/trainer/trainer.py<br/>class SpeechTokenizerTrainer"]
    end
    
    subgraph "Core Model Methods"
        ST_FORWARD["SpeechTokenizer.forward()<br/>Line 80-111"]
        ST_ENCODE["SpeechTokenizer.encode()<br/>Line 136-162"]
        ST_DECODE["SpeechTokenizer.decode()<br/>Line 164-184"]
        ST_LOAD["SpeechTokenizer.load_from_checkpoint()<br/>Line 52-77"]
        ST_FORWARD_FEAT["SpeechTokenizer.forward_feature()<br/>Line 113-134"]
    end
    
    subgraph "Training Methods"
        STT_INIT["SpeechTokenizerTrainer.__init__()<br/>Line 58-224"]
        STT_TRAIN["SpeechTokenizerTrainer.train()<br/>Line 302-423"]
        STT_SAVE["SpeechTokenizerTrainer.save()<br/>Line 225-241"]
        STT_LOAD["SpeechTokenizerTrainer.load()<br/>Line 243-264"]
        STT_CONTINUE["SpeechTokenizerTrainer.continue_train()<br/>Line 425-427"]
    end
    
    PKG_INIT --> MODEL_FILE
    PKG_INIT --> TRAINER_FILE
    
    MODEL_FILE --> ST_FORWARD
    MODEL_FILE --> ST_ENCODE
    MODEL_FILE --> ST_DECODE
    MODEL_FILE --> ST_LOAD
    MODEL_FILE --> ST_FORWARD_FEAT
    
    TRAINER_FILE --> STT_INIT
    TRAINER_FILE --> STT_TRAIN
    TRAINER_FILE --> STT_SAVE
    TRAINER_FILE --> STT_LOAD
    TRAINER_FILE --> STT_CONTINUE
```

Sources: [speechtokenizer/__init__.py:1-4](), [speechtokenizer/model.py:52-184](), [speechtokenizer/trainer/trainer.py:58-429]()

## Main API Classes

### SpeechTokenizer

The `SpeechTokenizer` class is the primary interface for speech tokenization operations. It provides methods for encoding audio to discrete tokens and decoding tokens back to audio.

| Method | Purpose | Input | Output |
|--------|---------|-------|--------|
| `load_from_checkpoint()` | Load pre-trained model | config_path, ckpt_path | SpeechTokenizer instance |
| `forward()` | Full encode-decode cycle | audio tensor | reconstructed audio, loss, features |
| `encode()` | Audio to tokens | audio tensor | token indices |
| `decode()` | Tokens to audio | token indices | reconstructed audio |
| `forward_feature()` | Extract quantized features | audio tensor | quantized feature list |

**Key Parameters:**
- Input audio shape: `(batch, channels, timesteps)`
- Token output shape: `(n_q, batch, timesteps)` 
- Supports configurable number of quantization layers via `n_q` parameter

Sources: [speechtokenizer/model.py:14-184]()

### SpeechTokenizerTrainer  

The `SpeechTokenizerTrainer` class orchestrates the adversarial training process for SpeechTokenizer models.

| Method | Purpose | Input | Output |
|--------|---------|-------|--------|
| `__init__()` | Initialize training setup | generator, discriminators, config | trainer instance |
| `train()` | Execute training loop | - | trained model |
| `continue_train()` | Resume from checkpoint | - | continued training |
| `save()` | Save model checkpoint | path, best_loss | saved checkpoint |
| `load()` | Load from checkpoint | path, restore_optimizer | loaded state |

**Key Features:**
- Multi-discriminator adversarial training
- Automatic checkpoint management with configurable retention
- Integrated validation and logging via TensorBoard
- Distributed training support via Accelerate
- Cosine annealing learning rate scheduling

Sources: [speechtokenizer/trainer/trainer.py:57-429]()

## Training Configuration

The trainer accepts a comprehensive configuration dictionary with the following key sections:

| Section | Key Parameters | Purpose |
|---------|----------------|---------|
| Model | `n_filters`, `dimension`, `strides`, `n_q` | Architecture configuration |
| Training | `batch_size`, `learning_rate`, `epochs` | Training hyperparameters |
| Loss Weights | `mel_loss_lambdas`, `commitment_loss_lambda` | Loss function balancing |
| Data | `train_files`, `valid_files`, `segment_size` | Dataset configuration |
| Logging | `log_steps`, `save_model_steps`, `results_folder` | Output and monitoring |

Sources: [speechtokenizer/trainer/trainer.py:68-194]()

## Detailed API Documentation

For comprehensive documentation of individual methods and parameters:

- **SpeechTokenizer Model API**: See [SpeechTokenizer API](#7.1) for detailed method signatures, parameters, and usage examples
- **Training System API**: See [Training API](#7.2) for trainer configuration, loss functions, and training loop details

## Error Handling

The API includes several validation checks:

- Dataset size validation: Ensures sufficient samples for training batches [speechtokenizer/trainer/trainer.py:160-161]()
- Checkpoint path validation: Automatic checkpoint discovery if path not specified [speechtokenizer/trainer/trainer.py:244-246]()
- Configuration validation: Required parameters checked during initialization

Sources: [speechtokenizer/trainer/trainer.py:160-161](), [speechtokenizer/trainer/trainer.py:244-246]()

---

