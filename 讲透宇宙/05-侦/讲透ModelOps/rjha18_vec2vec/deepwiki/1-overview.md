<!-- source: DeepWiki mcp.deepwiki.com · repo rjha18/vec2vec · page 1 Overview · fetched 2026-11-28 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/unsupervised.toml](configs/unsupervised.toml)
- [train.py](train.py)

</details>



This document provides a comprehensive overview of the vec2vec framework, a system for training Generative Adversarial Networks (GANs) to translate embeddings between different latent spaces while preserving semantic relationships. The framework enables transformation of embeddings from unsupervised models (e.g., GTE) to supervised models (e.g., GTR) through adversarial training.

For detailed configuration options, see [Configuration System](#2.1). For training specifics, see [Core Training System](#2). For evaluation methods, see [Evaluation System](#4).

## System Purpose and Architecture

Vec2vec implements a multi-discriminator adversarial training approach that learns mappings between embedding spaces. The system supports various translator architectures, GAN variants, and comprehensive evaluation metrics to ensure quality translations.

### High-Level System Architecture

```mermaid
graph TB
    subgraph "Entry Points"
        TRAIN_PY["train.py"]
        CONFIG_TOML["configs/unsupervised.toml"]
        CLI_ARGS["Command Line Arguments"]
    end
    
    subgraph "Core Training Components"
        TRAINING_LOOP["training_loop_()"]
        GAN_CLASSES["VanillaGAN, LeastSquaresGAN, RelativisticGAN"]
        TRANSLATOR["TransformTranslator"]
        MULTI_DISC["Multiple Discriminators"]
    end
    
    subgraph "Model Loading"
        LOAD_ENCODER["load_encoder()"]
        LOAD_N_TRANSLATOR["load_n_translator()"]
        SENTENCE_EMBS["GTR, GTE, SBERT encoders"]
    end
    
    subgraph "Data Processing"
        MULTIENC_DATASET["MultiencoderTokenizedDataset"]
        TOKENIZED_COLLATOR["TokenizedCollator"]
        STREAMING_UTILS["load_streaming_embeddings()"]
    end
    
    subgraph "Evaluation"
        EVAL_LOOP["eval_loop_()"]
        METRICS["BLEU, F1, Cosine Similarity"]
        VISUALIZATION["TSNE, Heatmaps"]
    end
    
    TRAIN_PY --> TRAINING_LOOP
    CONFIG_TOML --> TRAIN_PY
    CLI_ARGS --> TRAIN_PY
    
    TRAINING_LOOP --> GAN_CLASSES
    TRAINING_LOOP --> TRANSLATOR
    TRAINING_LOOP --> MULTI_DISC
    
    LOAD_ENCODER --> SENTENCE_EMBS
    LOAD_N_TRANSLATOR --> TRANSLATOR
    
    STREAMING_UTILS --> MULTIENC_DATASET
    MULTIENC_DATASET --> TOKENIZED_COLLATOR
    TOKENIZED_COLLATOR --> TRAINING_LOOP
    
    EVAL_LOOP --> METRICS
    EVAL_LOOP --> VISUALIZATION
    TRAINING_LOOP --> EVAL_LOOP
    
    style TRAIN_PY fill:#f9f9f9
    style TRAINING_LOOP fill:#f9f9f9
    style TRANSLATOR fill:#f9f9f9
```

**Sources:** [train.py:29-216](), [configs/unsupervised.toml:1-77](), [README.md:1-63]()

### Translation Pipeline Architecture

```mermaid
graph LR
    subgraph "Input Processing"
        SUP_EMB["sup_emb (GTR)"]
        UNSUP_EMB["unsup_emb (GTE)"]
        PROCESS_BATCH["process_batch()"]
    end
    
    subgraph "Translator Components"
        IN_ADAPTERS["translator.in_adapters"]
        TRANSFORM_MODULE["transform module"]
        OUT_ADAPTERS["translator.out_adapters"]
    end
    
    subgraph "Adversarial Training"
        STANDARD_DISC["Discriminator (standard)"]
        SUP_DISC["sup_disc"]
        LATENT_DISC["latent_disc"]
        SIMILARITY_DISC["similarity_disc"]
    end
    
    subgraph "Outputs"
        RECONS["recons"]
        TRANSLATIONS["translations"]
        REPS["reps (latent representations)"]
    end
    
    SUP_EMB --> PROCESS_BATCH
    UNSUP_EMB --> PROCESS_BATCH
    PROCESS_BATCH --> IN_ADAPTERS
    
    IN_ADAPTERS --> TRANSFORM_MODULE
    TRANSFORM_MODULE --> OUT_ADAPTERS
    TRANSFORM_MODULE --> REPS
    
    OUT_ADAPTERS --> RECONS
    OUT_ADAPTERS --> TRANSLATIONS
    
    TRANSLATIONS --> STANDARD_DISC
    TRANSLATIONS --> SUP_DISC
    REPS --> LATENT_DISC
    TRANSLATIONS --> SIMILARITY_DISC
    
    STANDARD_DISC -.->|"gen_loss, disc_loss"| TRANSFORM_MODULE
    SUP_DISC -.->|"sup_gen_loss"| TRANSFORM_MODULE
    LATENT_DISC -.->|"latent_gen_loss"| TRANSFORM_MODULE
    SIMILARITY_DISC -.->|"similarity_gen_loss"| TRANSFORM_MODULE
    
    style TRANSFORM_MODULE fill:#f9f9f9
    style TRANSLATIONS fill:#f9f9f9
```

**Sources:** [train.py:66-74](), [train.py:76-105](), [train.py:391-436]()

## Core System Components

The vec2vec framework consists of several key subsystems that work together to enable embedding translation:

| Component | Primary Classes/Functions | Purpose |
|-----------|---------------------------|---------|
| **Training Orchestration** | `training_loop_()`, `main()` | Main training pipeline and experiment setup |
| **Translator Models** | `TransformTranslator`, `IdentityBaseline` | Core embedding transformation logic |
| **Adversarial Training** | `VanillaGAN`, `LeastSquaresGAN`, `RelativisticGAN` | Multiple GAN implementations |
| **Discriminators** | `Discriminator` class instances | Standard, supervised, latent, and similarity discriminators |
| **Data Processing** | `MultiencoderTokenizedDataset`, `TokenizedCollator` | Multi-encoder data handling and batching |
| **Model Loading** | `load_encoder()`, `load_n_translator()` | Encoder and translator instantiation |
| **Loss Functions** | `rec_loss_fn()`, `trans_loss_fn()`, `vsp_loss_fn()` | Reconstruction, translation, and VSP losses |
| **Evaluation** | `eval_loop_()` | Comprehensive model evaluation and metrics |

**Sources:** [train.py:1-592](), [utils/collate.py](), [utils/model_utils.py](), [utils/train_utils.py](), [utils/eval_utils.py]()

## Key Configuration Parameters

The system is configured through TOML files that define all aspects of training and evaluation:

### Critical Configuration Sections

```toml
[general]
sup_emb = 'gtr'          # Supervised embedding model
unsup_emb = 'gte'        # Unsupervised embedding model
dataset = "nq"           # Training dataset
normalize_embeddings = true

[translator]
style = 'res_mlp'        # Transform architecture
d_adapter = 1024         # Adapter dimensions
depth = 3                # Translator depth

[discriminator]
gan_style = "least_squares"  # GAN variant
disc_depth = 5              # Discriminator depth
disc_dim = 1024             # Discriminator dimensions

[train]
bs = 256                    # Batch size
lr = 2e-5                   # Learning rate
loss_coefficient_rec = 1.0   # Reconstruction loss weight
loss_coefficient_vsp = 1.0   # VSP loss weight
```

**Sources:** [configs/unsupervised.toml:1-77](), [train.py:220-223]()

## Training Workflow

The training process follows a structured pipeline that alternates between translator optimization and discriminator updates:

### Main Training Steps

1. **Initialization**: Load configuration from TOML, set seeds, initialize accelerator
2. **Model Setup**: Load encoders (`sup_encs`, `unsup_enc`), create translator and discriminators
3. **Data Preparation**: Create `MultiencoderTokenizedDataset` instances for supervised and unsupervised data
4. **Training Loop**: Execute `training_loop_()` with multi-discriminator adversarial training
5. **Evaluation**: Run `eval_loop_()` for validation and early stopping
6. **Model Saving**: Persist trained models and configuration

### Loss Function Composition

The total loss combines multiple objectives:

```
loss = (rec_loss * loss_coefficient_rec) +
       (reverse_rec_loss * loss_coefficient_reverse_rec) +
       (vsp_loss * loss_coefficient_vsp) +
       (gen_loss * loss_coefficient_gen) +
       (sup_gen_loss * loss_coefficient_gen) +
       (latent_gen_loss * loss_coefficient_latent_gen) +
       (similarity_gen_loss * loss_coefficient_similarity_gen) +
       (cc_losses * respective_coefficients)
```

**Sources:** [train.py:143-154](), [train.py:114-142](), [utils/train_utils.py]()

## Usage Patterns

### Basic Training Execution

```bash
# Run with default unsupervised configuration
python train.py unsupervised

# Override specific parameters
python train.py unsupervised --lr=1e-4 --bs=512 --dataset=fineweb
```

### Key Entry Points

- **Main Training**: `train.py` with configuration name
- **Configuration**: TOML files in `configs/` directory  
- **Model Loading**: `load_encoder()` and `load_n_translator()` utilities
- **Evaluation**: `eval_loop_()` function for comprehensive assessment

**Sources:** [README.md:17-21](), [train.py:218-592](), [train.py:220-223]()

---

