# Page: Overview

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

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/unsupervised.toml](configs/unsupervised.toml)
- [environment.yml](environment.yml)

</details>



This guide provides step-by-step instructions for setting up and running your first embedding translation experiment with vec2vec. It covers environment setup, basic configuration, and executing a simple unsupervised translation experiment that converts embeddings from one model space to another using adversarial training.

For detailed information about the system architecture, see [System Architecture](#1.2). For advanced configuration options, see [Configuration System](#2.1). For comprehensive evaluation procedures, see [Evaluation System](#4).

## Environment Setup

### Prerequisites

The vec2vec framework requires Python 3.11 and several machine learning libraries. The complete environment specification is defined in the conda environment file.

**Installation Steps:**

1. **Create the conda environment:**
   ```bash
   conda env create -f environment.yml
   conda activate base
   ```

2. **Verify key dependencies are installed:**
   - PyTorch 2.0.1+ for neural network training
   - HuggingFace Transformers and Datasets for model loading
   - Accelerate for distributed training support
   - WandB for experiment tracking (optional but recommended)

The environment includes critical dependencies like `pytorch`, `transformers`, `datasets`, and `wandb` for experiment tracking, as specified in [environment.yml:380,466,100,71]().

Sources: [environment.yml:1-509](), [README.md:1-63]()

## Configuration Overview

Vec2vec uses TOML-based configuration files to define all experimental parameters. The configuration system is organized into logical sections that control different aspects of the training process.

**Configuration Structure:**

```mermaid
graph TB
    subgraph "TOML Configuration File"
        GENERAL["[general]<br/>Dataset, embeddings, seeds"]
        TRANSLATOR["[translator]<br/>Architecture, depth, dimensions"]
        DISCRIMINATOR["[discriminator]<br/>GAN style, discriminator params"]
        TRAIN["[train]<br/>Learning rates, loss coefficients"]
        GAN["[gan]<br/>Adversarial training params"]
        EVAL["[eval]<br/>Validation settings"]
        LOGGING["[logging]<br/>WandB, save directories"]
    end
    
    subgraph "Core Training Components"
        TRAIN_PY["train.py"]
        TRANSLATOR_MODELS["TransformTranslator<br/>IdentityBaseline<br/>MLPWithResidual"]
        GAN_VARIANTS["VanillaGAN<br/>LeastSquaresGAN<br/>RelativisticGAN"]
        ENCODERS["load_model()<br/>gte, gtr, etc."]
    end
    
    GENERAL --> TRAIN_PY
    TRANSLATOR --> TRANSLATOR_MODELS
    DISCRIMINATOR --> GAN_VARIANTS
    TRAIN --> TRAIN_PY
    GAN --> GAN_VARIANTS
    EVAL --> TRAIN_PY
    LOGGING --> TRAIN_PY
    
    TRAIN_PY --> ENCODERS
    TRAIN_PY --> TRANSLATOR_MODELS
    TRAIN_PY --> GAN_VARIANTS
```

**Key Configuration Sections:**

| Section | Purpose | Key Parameters |
|---------|---------|----------------|
| `[general]` | Dataset and embedding settings | `dataset`, `unsup_emb`, `sup_emb`, `normalize_embeddings` |
| `[translator]` | Neural network architecture | `style`, `depth`, `d_hidden`, `d_adapter` |
| `[discriminator]` | Adversarial training setup | `gan_style`, `disc_depth`, `disc_dim` |
| `[train]` | Training hyperparameters | `bs`, `lr`, `loss_coefficient_*` |
| `[gan]` | GAN-specific settings | `disc_lr`, `loss_coefficient_gen` |
| `[eval]` | Validation parameters | `val_size`, `top_k_size`, `heatmap_size` |

The default configuration in [configs/unsupervised.toml]() translates from GTE (unsupervised) to GTR (supervised) embeddings using a residual MLP translator with least squares GAN training.

Sources: [configs/unsupervised.toml:1-77](), [README.md:11-45]()

## Running Your First Experiment

The main entry point for training is `train.py` with the experiment type specified as a command-line argument. The most common starting point is the unsupervised translation experiment.

**Basic Execution:**

```bash
python train.py unsupervised
```

This command loads the configuration from [configs/unsupervised.toml]() and begins training a GAN to translate between the specified embedding spaces.

**Training Flow:**

```mermaid
graph TD
    START["python train.py unsupervised"] --> LOAD_CONFIG["Load configs/unsupervised.toml"]
    LOAD_CONFIG --> SETUP_ENV["Setup accelerator, mixed precision"]
    SETUP_ENV --> LOAD_DATA["load_streaming_embeddings()<br/>Dataset: nq, max_seq_length: 64"]
    LOAD_DATA --> LOAD_MODELS["Load models:<br/>unsup_emb: gte<br/>sup_emb: gtr"]
    
    LOAD_MODELS --> INIT_TRANSLATOR["Initialize TransformTranslator<br/>style: res_mlp, depth: 3"]
    INIT_TRANSLATOR --> INIT_DISC["Initialize Discriminator<br/>gan_style: least_squares"]
    INIT_DISC --> TRAIN_LOOP["Training Loop<br/>bs: 256, lr: 2e-5"]
    
    TRAIN_LOOP --> FORWARD["Forward pass:<br/>translations & reconstructions"]
    FORWARD --> CALC_LOSSES["Calculate losses:<br/>rec, vsp, cc_trans, cc_rec"]
    CALC_LOSSES --> GAN_STEP["GAN training step<br/>Generator + Discriminator"]
    GAN_STEP --> LOG_METRICS["Log to WandB<br/>project: unsupervised_disc"]
    LOG_METRICS --> EVAL_CHECK{"Evaluation time?"}
    
    EVAL_CHECK -->|Continue| TRAIN_LOOP
    EVAL_CHECK -->|Yes| EVAL_PHASE["eval_loop_()<br/>Calculate metrics, heatmaps"]
    EVAL_PHASE --> EARLY_STOP{"Early stopping?<br/>patience: 20"}
    EARLY_STOP -->|Continue| TRAIN_LOOP
    EARLY_STOP -->|Stop| SAVE_MODEL["Save to save_dir"]
```

**Key Training Parameters (from default config):**

- **Batch size:** 256 with gradient accumulation
- **Learning rates:** Generator 2e-5, Discriminator 1e-5  
- **Loss coefficients:** Reconstruction (1.0), VSP (1.0), Contrastive Translation (10.0)
- **Early stopping:** Patience of 20 epochs, minimum 80 epochs
- **Validation:** 4096 samples evaluated every few epochs

The training process automatically handles model loading, data streaming, loss computation, and evaluation phases as defined in [configs/unsupervised.toml:34-51,53-61,62-69]().

Sources: [README.md:15-21](), [configs/unsupervised.toml:9-12,34-51]()

## Understanding the Output

During training, the system produces several types of output for monitoring progress and evaluating translation quality.

**Logging and Monitoring:**

1. **WandB Integration:** Real-time metrics logged to `wandb_project: unsupervised_disc` 
2. **Loss Tracking:** Generator losses, discriminator losses, reconstruction errors
3. **Evaluation Metrics:** BLEU scores, cosine similarities, top-k accuracies
4. **Visualizations:** t-SNE heatmaps of embedding spaces

**Key Metrics to Monitor:**

| Metric Type | Purpose | Configuration |
|-------------|---------|---------------|
| Reconstruction Loss | Quality of same-space translations | `loss_coefficient_rec: 1.0` |
| Translation Loss | Cross-space translation quality | `loss_coefficient_cc_trans: 10.0` |
| VSP Loss | Vector space preservation | `loss_coefficient_vsp: 1.0` |
| Top-k Accuracy | Retrieval performance | `top_k_size: 1024, k: 16` |

**Model Artifacts:**

The training process saves models and results to the directory specified in `save_dir`. This includes:
- Trained translator and discriminator checkpoints
- Evaluation metrics and visualizations  
- Configuration snapshots for reproducibility

**Evaluation Outputs:**

The system automatically runs comprehensive evaluation using `eval_loop_()` which generates:
- Heatmap visualizations (64x64 samples by default)
- Top-k retrieval metrics on validation sets
- Cosine similarity distributions between translated embeddings

Sources: [configs/unsupervised.toml:70-77,62-69]()

## Next Steps

Once your first experiment completes successfully, you can explore advanced features:

**Configuration Customization:**
- Modify embedding models via `unsup_emb` and `sup_emb` parameters
- Experiment with different translator architectures using `translator.style`
- Adjust loss balance through the various `loss_coefficient_*` parameters

**Advanced Training:**
- Try different GAN variants by changing `discriminator.gan_style` 
- Explore optimal transport baselines - see [Optimal Transport Baseline](#7.1)
- Scale up with larger datasets and batch sizes

**Evaluation and Analysis:**
- Run comprehensive evaluation scripts - see [Evaluation Scripts](#4.1)  
- Generate detailed visualizations - see [Metrics and Visualization](#4.2)
- Create custom datasets - see [Dataset Creation and Custom Data](#5.2)

For detailed explanations of the underlying architecture and training components, see [Core Training System](#2). For advanced usage patterns and specialized applications, see [Advanced Usage and Examples](#7).

Sources: [README.md:25-45](), [configs/unsupervised.toml:17-27,28-33]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train.py](train.py)
- [translators/Discriminator.py](translators/Discriminator.py)
- [utils/gan.py](utils/gan.py)

</details>



This document explains the overall architecture of the vec2vec system, showing how the training pipeline, models, and evaluation components interact to enable translation between different embedding spaces using adversarial training. The system supports multiple GAN variants, translator architectures, and comprehensive evaluation capabilities.

For details about specific model architectures, see [Translator Models](#3.1). For information about the training process and loss functions, see [Core Training System](#2). For evaluation and metrics, see [Evaluation System](#4).

## System Overview

The vec2vec system is built around a central training orchestrator that coordinates multiple components for embedding space translation. The architecture follows a modular design enabling different GAN variants, translator models, and evaluation strategies.

```mermaid
graph TB
    subgraph "Configuration & CLI"
        CONFIG["TOML Config Files"]
        CLI["Command Line Interface"]
    end
    
    subgraph "Core Training Pipeline"
        MAIN["train.py::main()"]
        TRAINING_LOOP["train.py::training_loop_()"]
        OPT["torch.optim.Adam optimizers"]
        SCHED["LambdaLR schedulers"]
    end
    
    subgraph "Model Components"
        TRANSLATOR["Translator Models"]
        ENCODERS["Sentence Encoders"]
        DISCRIMINATORS["Multiple Discriminators"]
    end
    
    subgraph "GAN Framework"
        VANILLA["utils.gan::VanillaGAN"]
        LSGAN["utils.gan::LeastSquaresGAN"] 
        RGAN["utils.gan::RelativisticGAN"]
    end
    
    subgraph "Data Pipeline"
        DATASETS["Streaming Datasets"]
        MULTIENC["utils.collate::MultiencoderTokenizedDataset"]
        COLLATOR["utils.collate::TokenizedCollator"]
    end
    
    subgraph "Evaluation & Logging"
        EVAL["utils.eval_utils::eval_loop_"]
        WANDB["utils.wandb_logger::Logger"]
        EARLY_STOP["utils.eval_utils::EarlyStopper"]
    end
    
    CONFIG --> MAIN
    CLI --> MAIN
    MAIN --> TRAINING_LOOP
    TRAINING_LOOP --> OPT
    TRAINING_LOOP --> SCHED
    
    TRANSLATOR --> TRAINING_LOOP
    ENCODERS --> TRAINING_LOOP
    DISCRIMINATORS --> TRAINING_LOOP
    
    VANILLA --> TRAINING_LOOP
    LSGAN --> TRAINING_LOOP
    RGAN --> TRAINING_LOOP
    
    DATASETS --> MULTIENC
    MULTIENC --> COLLATOR
    COLLATOR --> TRAINING_LOOP
    
    TRAINING_LOOP --> EVAL
    TRAINING_LOOP --> WANDB
    EVAL --> EARLY_STOP
```

**Sources:** [train.py:218-592](), [utils/gan.py:9-183](), [utils/collate.py]()

## Multi-Discriminator Architecture

The system employs four distinct discriminators to enforce different constraints during adversarial training. This multi-discriminator approach enables more sophisticated translation quality control.

```mermaid
graph TB
    subgraph "Input Embeddings"
        SUP_EMB["Supervised Embeddings<br/>(cfg.sup_emb)"]
        UNSUP_EMB["Unsupervised Embeddings<br/>(cfg.unsup_emb)"]
    end
    
    subgraph "Translator"
        TRANSLATOR["Translator Model"]
        RECONS["Reconstructions"]
        TRANS["Translations"]
        REPS["Latent Representations"]
    end
    
    subgraph "Discriminator Network"
        STD_DISC["Standard Discriminator<br/>translators.Discriminator"]
        SUP_DISC["Supervised Discriminator<br/>translators.Discriminator"] 
        LAT_DISC["Latent Discriminator<br/>translators.Discriminator"]
        SIM_DISC["Similarity Discriminator<br/>translators.Discriminator"]
    end
    
    subgraph "GAN Training"
        GAN["Primary GAN"]
        SUP_GAN["Supervised GAN"]
        LAT_GAN["Latent GAN"] 
        SIM_GAN["Similarity GAN"]
    end
    
    SUP_EMB --> TRANSLATOR
    UNSUP_EMB --> TRANSLATOR
    TRANSLATOR --> RECONS
    TRANSLATOR --> TRANS
    TRANSLATOR --> REPS
    
    TRANS --> STD_DISC
    TRANS --> SUP_DISC
    REPS --> LAT_DISC
    TRANS --> SIM_DISC
    
    STD_DISC --> GAN
    SUP_DISC --> SUP_GAN
    LAT_DISC --> LAT_GAN
    SIM_DISC --> SIM_GAN
    
    GAN -.->|"Adversarial Loss"| TRANSLATOR
    SUP_GAN -.->|"Adversarial Loss"| TRANSLATOR
    LAT_GAN -.->|"Adversarial Loss"| TRANSLATOR
    SIM_GAN -.->|"Adversarial Loss"| TRANSLATOR
```

**Sources:** [train.py:391-436](), [train.py:76-112](), [translators/Discriminator.py:5-47]()

## Training Pipeline Flow

The training process follows a structured pipeline that handles multi-encoder data processing, adversarial training, and comprehensive loss computation.

```mermaid
flowchart TD
    START["train.py::main()"] --> SETUP["Environment Setup<br/>Seeds, Accelerator, Mixed Precision"]
    SETUP --> LOAD_CONFIG["Load TOML Configuration"]
    LOAD_CONFIG --> LOAD_ENCODERS["Load Sentence Encoders<br/>utils.model_utils::load_encoder"]
    LOAD_ENCODERS --> INIT_MODELS["Initialize Translator & Discriminators"]
    
    INIT_MODELS --> LOAD_DATA["Load Streaming Data<br/>utils.streaming_utils::load_streaming_embeddings"]
    LOAD_DATA --> CREATE_DATASETS["Create MultiencoderTokenizedDataset"]
    CREATE_DATASETS --> TRAIN_LOOP["training_loop_()"]
    
    TRAIN_LOOP --> PROCESS_BATCH["utils.streaming_utils::process_batch"]
    PROCESS_BATCH --> FORWARD_PASS["Translator Forward Pass<br/>Generate recons, translations, reps"]
    FORWARD_PASS --> DISC_STEPS["Multi-Discriminator Steps<br/>gan.step(), sup_gan.step(), etc."]
    DISC_STEPS --> COMPUTE_LOSSES["Compute Combined Losses<br/>rec_loss_fn, vsp_loss_fn, trans_loss_fn"]
    COMPUTE_LOSSES --> BACKWARD["Backward Pass & Optimization"]
    BACKWARD --> LOG_METRICS["Log to WandB"]
    
    LOG_METRICS --> EVAL_CHECK{Evaluation Time?}
    EVAL_CHECK -->|Yes| EVAL_LOOP["utils.eval_utils::eval_loop_"]
    EVAL_CHECK -->|No| TRAIN_LOOP
    
    EVAL_LOOP --> EARLY_STOP{Early Stopping Check}
    EARLY_STOP -->|Continue| TRAIN_LOOP
    EARLY_STOP -->|Stop| SAVE_MODEL["Save Models & Configuration"]
    SAVE_MODEL --> END["Training Complete"]
```

**Sources:** [train.py:29-216](), [train.py:218-592](), [utils/eval_utils.py]()

## GAN Framework Architecture

The system supports three GAN variants with different loss functions and training strategies, all inheriting from a common base structure.

```mermaid
graph TB
    subgraph "GAN Base Architecture"
        BASE["utils.gan::VanillaGAN"]
        STEP_DISC["_step_discriminator()"]
        STEP_GEN["_step_generator()"] 
        GRAD_PENALTY["compute_gradient_penalty()"]
    end
    
    subgraph "GAN Variants"
        VANILLA["VanillaGAN<br/>Binary Cross-Entropy Loss"]
        LSGAN["LeastSquaresGAN<br/>Least Squares Loss"]
        RGAN["RelativisticGAN<br/>Relativistic Loss"]
    end
    
    subgraph "Discriminator Components"
        DISC_NET["translators.Discriminator::Discriminator"]
        DISC_OPT["torch.optim.Adam"]
        DISC_SCHED["torch.optim.lr_scheduler.LambdaLR"]
    end
    
    subgraph "Training Control"
        ACCELERATOR["accelerate.Accelerator"]
        GRAD_CLIP["Gradient Clipping"]
        REQUIRES_GRAD["set_discriminator_requires_grad()"]
    end
    
    BASE --> VANILLA
    BASE --> LSGAN  
    BASE --> RGAN
    
    STEP_DISC --> GRAD_PENALTY
    STEP_GEN --> VANILLA
    
    DISC_NET --> STEP_DISC
    DISC_OPT --> STEP_DISC
    DISC_SCHED --> STEP_DISC
    
    ACCELERATOR --> GRAD_CLIP
    GRAD_CLIP --> STEP_DISC
    REQUIRES_GRAD --> STEP_DISC
```

**Sources:** [utils/gan.py:9-109](), [utils/gan.py:112-150](), [utils/gan.py:152-183](), [train.py:473-512]()

## Data Processing Architecture

The system handles multiple encoders simultaneously through a sophisticated data collation pipeline that manages tokenization, batching, and embedding generation.

```mermaid
graph LR
    subgraph "Data Sources"
        STREAMING["Streaming Datasets<br/>HuggingFace datasets"]
        DISK["Disk Datasets<br/>Local MIMIC data"]
    end
    
    subgraph "Dataset Processing"
        LOAD_STREAM["utils.streaming_utils::<br/>load_streaming_embeddings"]
        MULTIENC_DATASET["utils.collate::<br/>MultiencoderTokenizedDataset"]
        SPLIT["train_test_split<br/>Supervised/Unsupervised"]
    end
    
    subgraph "Batch Processing"
        COLLATOR["utils.collate::<br/>TokenizedCollator"]
        DATALOADER["torch.utils.data.DataLoader"]
        PROCESS_BATCH["utils.streaming_utils::<br/>process_batch"]
    end
    
    subgraph "Multi-Encoder Handling"
        SUP_ENCS["Supervised Encoders<br/>(cfg.sup_emb)"]
        UNSUP_ENC["Unsupervised Encoder<br/>(cfg.unsup_emb)"]
        NORMALIZE["Embedding Normalization"]
    end
    
    STREAMING --> LOAD_STREAM
    DISK --> MULTIENC_DATASET
    LOAD_STREAM --> MULTIENC_DATASET
    MULTIENC_DATASET --> SPLIT
    SPLIT --> COLLATOR
    COLLATOR --> DATALOADER
    DATALOADER --> PROCESS_BATCH
    
    SUP_ENCS --> PROCESS_BATCH
    UNSUP_ENC --> PROCESS_BATCH
    PROCESS_BATCH --> NORMALIZE
```

**Sources:** [train.py:301-386](), [utils/streaming_utils.py](), [utils/collate.py](), [train.py:65-69]()

## Component Integration

The following table summarizes how major system components interact and their primary responsibilities:

| Component | Primary Class/Function | Responsibility | Integration Points |
|-----------|------------------------|----------------|-------------------|
| Training Orchestrator | `train.py::main()` | Coordinates entire training process | All other components |
| Training Loop | `train.py::training_loop_()` | Executes single training epoch | GAN framework, data pipeline, evaluation |
| GAN Framework | `utils.gan::VanillaGAN` | Adversarial training logic | Discriminators, translator, optimizers |
| Discriminators | `translators.Discriminator::Discriminator` | Real/fake classification | GAN framework, translator outputs |
| Data Pipeline | `utils.collate::MultiencoderTokenizedDataset` | Multi-encoder data handling | Training loop, encoders |
| Evaluation | `utils.eval_utils::eval_loop_` | Model performance assessment | Training loop, early stopping |
| Configuration | TOML configs | System parameterization | All components via `cfg` object |

The system maintains loose coupling between components through the configuration object (`cfg`) and well-defined interfaces, enabling easy experimentation with different GAN variants, translator architectures, and evaluation strategies.

**Sources:** [train.py:1-592](), [utils/gan.py:1-183](), [translators/Discriminator.py:1-48]()

---

# Page: Core Training System

# Core Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train.py](train.py)

</details>



The Core Training System serves as the main orchestrator for adversarial training of embedding translators in the vec2vec framework. This system implements a sophisticated GAN-based approach to learn mappings between different embedding spaces using multiple discriminators and various loss functions. For information about the specific translator architectures, see [Translator Models](#3.1). For GAN implementation details, see [GAN Framework](#2.2). For evaluation components, see [Evaluation System](#4).

## Training Pipeline Overview

The training system follows a multi-stage pipeline that coordinates data loading, model initialization, adversarial training, and evaluation. The main entry point is the `main()` function which orchestrates the entire process.

### Training Pipeline Flow

```mermaid
flowchart TD
    start["main()"] --> config["Load TOML config"]
    config --> setup["Setup accelerator, seeds, mixed precision"]
    setup --> load_encs["Load sup_encs and unsup_enc encoders"]
    load_encs --> load_translator["load_n_translator()"]
    load_translator --> load_data["Load streaming embeddings"]
    load_data --> create_datasets["MultiencoderTokenizedDataset creation"]
    create_datasets --> create_loaders["DataLoader with TokenizedCollator"]
    create_loaders --> setup_discs["Setup 4 discriminators"]
    setup_discs --> setup_gans["Create VanillaGAN/LeastSquaresGAN/RelativisticGAN instances"]
    setup_gans --> training_loop["training_loop_()"]
    training_loop --> eval_phase["eval_loop_() validation"]
    eval_phase --> early_stop{"EarlyStopper check"}
    early_stop -->|continue| training_loop
    early_stop -->|stop| save["save_everything()"]
    save --> end["Training complete"]
    
    subgraph "Config Variables"
        cfg_sup["cfg.sup_emb"]
        cfg_unsup["cfg.unsup_emb"] 
        cfg_bs["cfg.bs"]
        cfg_lr["cfg.lr"]
    end
    
    subgraph "Key Objects"
        translator_obj["translator"]
        disc_obj["disc, sup_disc, latent_disc, similarity_disc"]
        gan_obj["gan, sup_gan, latent_gan, similarity_gan"]
    end
```

Sources: [train.py:218-592]()

## Training Loop Architecture

The core training happens in the `training_loop_()` function, which implements a sophisticated adversarial training process with multiple discriminators and loss components.

### Training Loop Components

```mermaid
graph TB
    subgraph "Input Processing"
        sup_batch["sup_batch"]
        unsup_batch["unsup_batch"]
        process_batch_fn["process_batch()"]
        ins["ins dictionary"]
    end
    
    subgraph "Forward Pass"
        translator_forward["translator(ins, noise_level, include_reps=True)"]
        recons["recons"]
        translations["translations"]
        reps["reps"]
    end
    
    subgraph "GAN Training Steps"
        gan_step["gan.step(real_data, fake_data)"]
        sup_gan_step["sup_gan.step(real_data, fake_data)"]
        latent_gan_step["latent_gan.step(reps[sup_emb], reps[unsup_emb])"]
        similarity_gan_step["similarity_gan.step(real_sims, fake_sims)"]
    end
    
    subgraph "Loss Calculation"
        rec_loss_fn_call["rec_loss_fn(ins, recons)"]
        vsp_loss_fn_call["vsp_loss_fn(ins, recons_as_translations)"]
        cc_losses["Cycle consistency losses"]
        total_loss["Combined weighted loss"]
    end
    
    subgraph "Optimization"
        opt_zero_grad["opt.zero_grad()"]
        accelerator_backward["accelerator.backward(loss)"]
        clip_grad_norm["accelerator.clip_grad_norm_()"]
        opt_step["opt.step()"]
        scheduler_step["scheduler.step()"]
    end
    
    sup_batch --> process_batch_fn
    unsup_batch --> process_batch_fn
    process_batch_fn --> ins
    ins --> translator_forward
    translator_forward --> recons
    translator_forward --> translations
    translator_forward --> reps
    
    translations --> gan_step
    translations --> sup_gan_step
    reps --> latent_gan_step
    translations --> similarity_gan_step
    
    ins --> rec_loss_fn_call
    recons --> rec_loss_fn_call
    ins --> vsp_loss_fn_call
    translations --> cc_losses
    
    rec_loss_fn_call --> total_loss
    vsp_loss_fn_call --> total_loss
    cc_losses --> total_loss
    gan_step --> total_loss
    
    total_loss --> opt_zero_grad
    opt_zero_grad --> accelerator_backward
    accelerator_backward --> clip_grad_norm
    clip_grad_norm --> opt_step
    opt_step --> scheduler_step
```

Sources: [train.py:29-216](), [train.py:64-167]()

## Multiple Discriminator System

The training system employs four different discriminators, each serving a specific purpose in the adversarial training process:

| Discriminator | Purpose | Input Data | Variables |
|---------------|---------|------------|-----------|
| Standard | Distinguish real vs translated embeddings | `ins[cfg.unsup_emb]` vs `translations[cfg.unsup_emb][cfg.sup_emb]` | `disc`, `gan` |
| Supervised | Distinguish real vs translated supervised embeddings | `ins[cfg.sup_emb]` vs `translations[cfg.sup_emb][cfg.unsup_emb]` | `sup_disc`, `sup_gan` |
| Latent | Align latent representations | `reps[cfg.sup_emb]` vs `reps[cfg.unsup_emb]` | `latent_disc`, `latent_gan` |
| Similarity | Preserve similarity structure | `real_sims_A,B` vs `fake_sims_A,B` | `similarity_disc`, `similarity_gan` |

### Discriminator Setup and Configuration

```mermaid
graph LR
    subgraph "Discriminator Creation"
        disc_class["Discriminator(latent_dim, discriminator_dim, depth)"]
        disc_opt["torch.optim.Adam(disc.parameters())"]
        disc_scheduler["LambdaLR(disc_opt)"]
    end
    
    subgraph "GAN Wrapper Creation"
        gan_cls["VanillaGAN/LeastSquaresGAN/RelativisticGAN"]
        gan_init["gan_cls(cfg, translator, disc, disc_opt, disc_scheduler)"]
    end
    
    subgraph "Training Step"
        gan_step_method["gan.step(real_data, fake_data)"]
        outputs["disc_r1_penalty, disc_loss, gen_loss, disc_acc_real, disc_acc_fake, gen_acc"]
    end
    
    disc_class --> disc_opt
    disc_opt --> disc_scheduler
    disc_scheduler --> gan_init
    gan_cls --> gan_init
    gan_init --> gan_step_method
    gan_step_method --> outputs
```

Sources: [train.py:391-512](), [train.py:76-112]()

## Loss Function Composition

The training system combines multiple loss functions with configurable coefficients to achieve effective translation learning:

### Loss Components

| Loss Type | Function | Purpose | Config Variable |
|-----------|----------|---------|-----------------|
| Reconstruction | `rec_loss_fn(ins, recons)` | Ensure same-space translations preserve content | `cfg.loss_coefficient_rec` |
| Reverse Reconstruction | `rec_loss_fn(ins_reversed, translations_as_recons)` | Bidirectional consistency | `cfg.loss_coefficient_reverse_rec` |
| VSP (Vector Space Preservation) | `vsp_loss_fn(ins, recons_as_translations)` | Preserve vector space properties | `cfg.loss_coefficient_vsp` |
| Cycle Consistency | `rec_loss_fn(ins, cc_recons)` | Cross-domain cycle consistency | `cfg.loss_coefficient_cc_rec` |
| Generator Adversarial | `gen_loss` from GAN step | Fool discriminators | `cfg.loss_coefficient_gen` |
| Latent Adversarial | `latent_gen_loss` | Align latent spaces | `cfg.loss_coefficient_latent_gen` |
| Similarity Adversarial | `similarity_gen_loss` | Preserve similarity structure | `cfg.loss_coefficient_similarity_gen` |

### Total Loss Calculation

The final loss combines all components with their respective coefficients:

```python
loss = (
    + (rec_loss * cfg.loss_coefficient_rec)
    + (reverse_rec_loss * cfg.loss_coefficient_reverse_rec)  
    + (vsp_loss * cfg.loss_coefficient_vsp)
    + (cc_vsp_loss * cfg.loss_coefficient_cc_vsp)
    + (cc_rec_loss * cfg.loss_coefficient_cc_rec)
    + (cc_trans_loss * cfg.loss_coefficient_cc_trans)
    + (gen_loss * cfg.loss_coefficient_gen)
    + (sup_gen_loss * cfg.loss_coefficient_gen)
    + (latent_gen_loss * cfg.loss_coefficient_latent_gen)
    + (similarity_gen_loss * cfg.loss_coefficient_similarity_gen)
)
```

Sources: [train.py:114-154](), [train.py:24]()

## Data Processing Pipeline

The training system handles multiple encoders simultaneously through specialized data processing components:

### Data Flow Architecture

```mermaid
graph TB
    subgraph "Data Sources" 
        streaming["load_streaming_embeddings(cfg.dataset)"]
        mimic["load_from_disk('data/mimic')"]
    end
    
    subgraph "Dataset Splitting"
        train_test_split["dset.train_test_split(test_size=cfg.val_size)"]
        supset_select["dset.select(range(cfg.num_points))"]
        unsupset_select["dset.select(range(cfg.num_points, cfg.num_points * 2))"]
    end
    
    subgraph "Tokenized Datasets"
        sup_tokenized["MultiencoderTokenizedDataset(supset, sup_encs)"]
        unsup_tokenized["MultiencoderTokenizedDataset(unsupset, unsup_enc)"]
        val_tokenized["MultiencoderTokenizedDataset(valset, {**unsup_enc, **sup_encs})"]
    end
    
    subgraph "Data Loaders"
        sup_dataloader["DataLoader(sup_tokenized, collate_fn=TokenizedCollator())"]
        unsup_dataloader["DataLoader(unsup_tokenized, collate_fn=TokenizedCollator())"]
        valloader["DataLoader(val_tokenized, collate_fn=TokenizedCollator())"]
    end
    
    streaming --> train_test_split
    mimic --> train_test_split
    train_test_split --> supset_select
    train_test_split --> unsupset_select
    supset_select --> sup_tokenized
    unsupset_select --> unsup_tokenized
    train_test_split --> val_tokenized
    
    sup_tokenized --> sup_dataloader
    unsup_tokenized --> unsup_dataloader  
    val_tokenized --> valloader
```

Sources: [train.py:301-386](), [train.py:329-365]()

## Evaluation and Early Stopping

The training system includes comprehensive evaluation capabilities with early stopping functionality:

### Validation Process

During training, the system periodically evaluates the model using `eval_loop_()` and tracks performance metrics:

- **Reconstruction metrics**: Cosine similarity for same-space translations
- **Translation metrics**: Various metrics for cross-space translations 
- **Visualization**: Heatmaps and t-SNE plots logged to WandB
- **Early stopping**: Based on average top-rank performance across translation tasks

The `EarlyStopper` monitors validation performance and triggers early termination when no improvement is observed for a configurable patience period.

Sources: [train.py:518-560](), [train.py:525-549]()

## Configuration and Environment Setup

The training system is highly configurable through TOML configuration files:

### Key Configuration Categories

| Category | Examples | Purpose |
|----------|----------|---------|
| Model Architecture | `cfg.sup_emb`, `cfg.unsup_emb`, `cfg.d_adapter` | Define encoder types and dimensions |
| Training Hyperparameters | `cfg.lr`, `cfg.disc_lr`, `cfg.bs`, `cfg.epochs` | Control training dynamics |
| Loss Coefficients | `cfg.loss_coefficient_*` | Weight different loss components |
| GAN Configuration | `cfg.gan_style`, `cfg.disc_dim`, `cfg.disc_depth` | Configure adversarial training |
| Data Configuration | `cfg.dataset`, `cfg.num_points`, `cfg.val_size` | Specify data sources and splits |

The system supports mixed precision training via Accelerate and includes comprehensive logging through WandB integration.

Sources: [train.py:220-248](), [train.py:473-512]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/ot.toml](configs/ot.toml)
- [configs/unsupervised.toml](configs/unsupervised.toml)
- [ot_baseline.py](ot_baseline.py)

</details>



## Purpose and Scope

The Configuration System provides a centralized, TOML-based approach for managing all experimental parameters in the vec2vec framework. This system controls every aspect of training, from model architecture to data processing and evaluation metrics. The configuration files define hyperparameters, model selections, training strategies, and logging preferences that drive the entire training pipeline.

For information about the actual training orchestration that uses these configurations, see [Core Training System](#2). For details on model architectures configured through this system, see [Model Architecture](#3).

## Configuration File Structure

The vec2vec system uses TOML configuration files organized into logical sections. Each section controls a specific aspect of the training pipeline, allowing for granular control over experimental parameters.

### Configuration File Hierarchy

```mermaid
graph TD
    CONFIG_DIR["configs/"]
    UNSUP_TOML["unsupervised.toml"]
    OT_TOML["ot.toml"]
    
    CONFIG_DIR --> UNSUP_TOML
    CONFIG_DIR --> OT_TOML
    
    UNSUP_TOML --> GENERAL["[general]<br/>Seeds, dataset, embeddings"]
    UNSUP_TOML --> TRANSLATOR["[translator]<br/>Model architecture"]
    UNSUP_TOML --> DISCRIMINATOR["[discriminator]<br/>GAN components"]
    UNSUP_TOML --> TRAIN["[train]<br/>Training parameters"]
    UNSUP_TOML --> GAN["[gan]<br/>Adversarial settings"]
    UNSUP_TOML --> EVAL["[eval]<br/>Evaluation parameters"]
    UNSUP_TOML --> LOGGING["[logging]<br/>Output and tracking"]
    
    OT_TOML --> OT_GENERAL["[general]<br/>Optimal transport settings"]
```

**Sources:** [configs/unsupervised.toml:1-77](), [configs/ot.toml:1-12]()

### Configuration Loading Process

The system loads configurations through a standardized process that merges TOML files with command-line arguments:

```mermaid
flowchart TD
    CLI_ARGS["Command Line Arguments<br/>argv[1], argv[2:]"]
    TOML_FILE["TOML Configuration File<br/>configs/{name}.toml"]
    LOAD_FUNC["toml.load()"]
    READ_ARGS["read_args()"]
    
    CLI_ARGS --> TOML_FILE
    CLI_ARGS --> READ_ARGS
    TOML_FILE --> LOAD_FUNC
    
    LOAD_FUNC --> MERGE["Configuration Merge"]
    READ_ARGS --> MERGE
    
    MERGE --> NAMESPACE["SimpleNamespace Object<br/>cfg"]
    NAMESPACE --> VALIDATION["Hardware Validation<br/>bf16 → fp16 fallback"]
    VALIDATION --> SEED_SETUP["Seed Configuration<br/>random, torch, numpy, cuda"]
    SEED_SETUP --> ACCELERATOR["Accelerator Setup<br/>mixed_precision, dispatch_batches"]
```

**Sources:** [ot_baseline.py:84-105]()

## Configuration Sections

### General Section

The `[general]` section contains core experimental settings that affect the entire training pipeline:

| Parameter | Purpose | Example Values |
|-----------|---------|----------------|
| `seed` | Base random seed for reproducibility | `5` |
| `sampling_seed` | Seed for data sampling operations | `5` |
| `train_dataset_seed` | Seed for training dataset shuffling | `10` |
| `val_dataset_seed` | Seed for validation dataset creation | `42` |
| `normalize_embeddings` | Whether to L2-normalize embeddings | `true` |
| `mixed_precision` | Precision mode for training | `'fp16'`, `'bf16'` |
| `weight_init` | Weight initialization strategy | `'kaiming'` |
| `dataset` | Dataset selection | `"nq"`, `"fineweb"` |
| `max_seq_length` | Maximum sequence length for tokenization | `64` |
| `unsup_emb` | Unsupervised embedding encoder | `'gte'` |
| `sup_emb` | Supervised embedding encoder | `'gtr'` |

**Sources:** [configs/unsupervised.toml:1-16]()

### Translator Configuration

The `[translator]` section defines the architecture of the translation model:

```mermaid
graph LR
    TRANSLATOR_CONFIG["[translator]"]
    
    TRANSLATOR_CONFIG --> STYLE["style = 'res_mlp'<br/>Architecture type"]
    TRANSLATOR_CONFIG --> NORM["norm_style = 'batch'<br/>Normalization method"]
    TRANSLATOR_CONFIG --> DEPTHS["depth = 3<br/>transform_depth = 4<br/>Layer counts"]
    TRANSLATOR_CONFIG --> DIMS["d_adapter = 1024<br/>d_hidden = 1024<br/>d_transform = 1024<br/>Hidden dimensions"]
    TRANSLATOR_CONFIG --> ADAPTERS["use_small_output_adapters<br/>use_residual_adapters<br/>Adapter configuration"]
```

**Sources:** [configs/unsupervised.toml:17-27]()

### Training and Loss Configuration

The `[train]` section controls training dynamics and loss function weights:

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `bs` | Batch size | `256` |
| `lr` | Learning rate | `2e-5` |
| `loss_coefficient_rec` | Reconstruction loss weight | `1.0` |
| `loss_coefficient_vsp` | VSP loss weight | `1.0` |
| `loss_coefficient_cc_trans` | Contrastive translation loss weight | `10.0` |
| `warmup_length` | Learning rate warmup steps | `2000` |
| `patience` | Early stopping patience | `20` |
| `max_grad_norm` | Gradient clipping threshold | `1000.0` |

**Sources:** [configs/unsupervised.toml:34-51]()

### GAN Configuration

The `[gan]` section specifies adversarial training parameters:

```mermaid
graph TB
    GAN_CONFIG["[gan] Section"]
    
    GAN_CONFIG --> DISC_LR["disc_lr = 1e-5<br/>Discriminator learning rate"]
    GAN_CONFIG --> LOSS_WEIGHTS["loss_coefficient_disc = 1.0<br/>loss_coefficient_gen = 1.0<br/>loss_coefficient_latent_gen = 1.0<br/>Loss balancing"]
    GAN_CONFIG --> TRAINING_PARAMS["eps = 6.25e-10<br/>smooth = 0.9<br/>Training stability"]
```

**Sources:** [configs/unsupervised.toml:53-61]()

### Evaluation Configuration

The `[eval]` section defines evaluation parameters and metrics computation:

| Parameter | Purpose | Value |
|-----------|---------|--------|
| `val_size` | Validation set size | `4096` |
| `val_bs` | Validation batch size | `1024` |
| `top_k_size` | Top-k evaluation corpus size | `1024` |
| `k` | k value for top-k metrics | `16` |
| `heatmap_size` | Size for visualization heatmaps | `64` |

**Sources:** [configs/unsupervised.toml:62-69]()

## Configuration Usage Patterns

### Command-Line Configuration Override

The system supports runtime configuration modification through command-line arguments:

```mermaid
sequenceDiagram
    participant CLI as "Command Line"
    participant LOADER as "Configuration Loader"
    participant TOML as "TOML File"
    participant ARGS as "Argument Parser"
    
    CLI->>LOADER: argv[1] (config name)
    CLI->>ARGS: argv[2:] (overrides)
    
    LOADER->>TOML: Load base configuration
    TOML-->>LOADER: Base config dict
    
    ARGS->>ARGS: Parse override arguments
    ARGS-->>LOADER: Override dict
    
    LOADER->>LOADER: Merge configurations
    LOADER-->>CLI: Final SimpleNamespace config
```

**Sources:** [ot_baseline.py:86-88]()

### Hardware-Specific Adaptations

The configuration system includes automatic hardware compatibility checks:

```python
# Automatic precision fallback
if hasattr(cfg, 'mixed_precision') and cfg.mixed_precision == 'bf16' and not torch.cuda.is_bf16_supported():
    cfg.mixed_precision = 'fp16'
    print("Note: bf16 is not available on this hardware!")
```

**Sources:** [ot_baseline.py:90-93]()

### Configuration-Driven Seed Management

The system uses multiple seeds for different randomization aspects:

```mermaid
graph TD
    BASE_SEED["cfg.seed"]
    RANK["get_rank()"]
    
    BASE_SEED --> RANDOM_SEED["random.seed(cfg.seed + rank)"]
    BASE_SEED --> TORCH_SEED["torch.manual_seed(cfg.seed + rank)"]
    BASE_SEED --> NUMPY_SEED["np.random.seed(cfg.seed + rank)"]
    BASE_SEED --> CUDA_SEED["torch.cuda.manual_seed(cfg.seed + rank)"]
    
    RANK --> RANDOM_SEED
    RANK --> TORCH_SEED
    RANK --> NUMPY_SEED
    RANK --> CUDA_SEED
    
    SAMPLING_SEED["cfg.sampling_seed"] --> DATA_SAMPLING["Data sampling operations"]
    TRAIN_SEED["cfg.train_dataset_seed"] --> TRAIN_SHUFFLE["Training set shuffling"]
    VAL_SEED["cfg.val_dataset_seed"] --> VAL_SPLIT["Validation set creation"]
```

**Sources:** [ot_baseline.py:95-99]()

## Customizing Configurations

### Creating New Configuration Files

To create custom experimental configurations:

1. Copy an existing configuration file from `configs/`
2. Modify the relevant sections for your experiment
3. Ensure all required parameters are present
4. Use the filename (without `.toml`) as the first command-line argument

### Section-Specific Customization Guidelines

**Translator Architecture:**
- `style`: Choose from `'res_mlp'`, `'unet'`, `'linear'`
- Adjust `depth` and `transform_depth` for model complexity
- Scale `d_adapter`, `d_hidden`, `d_transform` based on embedding dimensions

**Loss Function Tuning:**
- Balance reconstruction vs. translation losses through coefficients
- Use `loss_coefficient_cc_trans` for contrastive learning strength
- Adjust `loss_coefficient_vsp` for vector space preservation

**Training Dynamics:**
- Increase `warmup_length` for stable large-scale training
- Tune `patience` and `min_delta` for early stopping sensitivity
- Adjust `max_grad_norm` to prevent gradient explosion

**Sources:** [configs/unsupervised.toml:17-77]()

---

# Page: GAN Framework

# GAN Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train.py](train.py)
- [utils/gan.py](utils/gan.py)

</details>



This document explains the adversarial training framework used in vec2vec for embedding translation. It covers the three GAN variants implemented, the multiple discriminator training strategy, and how these components integrate into the overall training pipeline.

For information about the broader training system that orchestrates the GAN training, see [Core Training System](#2). For details on the discriminator architectures themselves, see [Discriminator Components](#3.2).

## Architecture Overview

The GAN framework in vec2vec implements adversarial training to ensure translated embeddings are indistinguishable from real embeddings in the target space. The system uses a multi-discriminator approach with different GAN variants to enforce various constraints during translation.

### Core GAN Components

```mermaid
graph TB
    subgraph "GAN Base Classes"
        VanillaGAN["VanillaGAN<br/>Binary cross-entropy loss"]
        LeastSquaresGAN["LeastSquaresGAN<br/>Least squares loss"]  
        RelativisticGAN["RelativisticGAN<br/>Relativistic discriminator"]
    end
    
    subgraph "Multiple Discriminators"
        disc["disc<br/>Standard discriminator<br/>unsup_emb → sup_emb"]
        sup_disc["sup_disc<br/>Supervised discriminator<br/>sup_emb → unsup_emb"]
        latent_disc["latent_disc<br/>Latent space discriminator<br/>d_adapter dimension"]
        similarity_disc["similarity_disc<br/>Similarity matrix discriminator<br/>bs × bs dimension"]
    end
    
    subgraph "Training Components"
        translator["translator<br/>Generator"]
        real_data["Real embeddings"]
        fake_data["Translated embeddings"]
    end
    
    VanillaGAN --> disc
    VanillaGAN --> sup_disc
    VanillaGAN --> latent_disc
    VanillaGAN --> similarity_disc
    
    translator --> fake_data
    disc --> real_data
    disc --> fake_data
    sup_disc --> real_data
    sup_disc --> fake_data
    latent_disc --> real_data
    latent_disc --> fake_data
    similarity_disc --> real_data
    similarity_disc --> fake_data
```

Sources: [utils/gan.py:10-183](), [train.py:391-512]()

## GAN Variants

The framework implements three different GAN training strategies, each with distinct loss functions and training dynamics.

### VanillaGAN

The `VanillaGAN` class implements standard adversarial training with binary cross-entropy loss and gradient penalties.

| Component | Implementation |
|-----------|----------------|
| Discriminator Loss | Binary cross-entropy with label smoothing |
| Generator Loss | Binary cross-entropy (inverted labels) |
| Regularization | R1 + R2 gradient penalties |
| Label Smoothing | `cfg.smooth` parameter |

Key methods:
- `_step_discriminator()`: Updates discriminator with real/fake classification
- `_step_generator()`: Updates generator to fool discriminator  
- `compute_gradient_penalty()`: Computes R1/R2 penalties

Sources: [utils/gan.py:10-109]()

### LeastSquaresGAN

The `LeastSquaresGAN` extends `VanillaGAN` but uses least squares loss instead of binary cross-entropy, which can provide more stable training.

```mermaid
graph LR
    real_data["Real Data"] --> d_real["d_real_logits"]
    fake_data["Fake Data"] --> d_fake["d_fake_logits"]
    
    d_real --> disc_loss_real["disc_loss_real = (d_real)²"]
    d_fake --> disc_loss_fake["disc_loss_fake = (d_fake - 1)²"]
    
    disc_loss_real --> disc_loss["disc_loss = (real + fake) / 2"]
    disc_loss_fake --> disc_loss
    
    d_fake --> gen_loss["gen_loss = (d_fake)² × 0.5"]
```

Sources: [utils/gan.py:112-150]()

### RelativisticGAN

The `RelativisticGAN` implements relativistic discriminator training where the discriminator learns to distinguish between real and fake data relatively rather than absolutely.

Key differences:
- Loss uses difference between real and fake predictions: `d_fake_logits - d_real_logits`
- No gradient penalties 
- Simpler training dynamics

Sources: [utils/gan.py:152-183]()

## Multiple Discriminator Strategy

The training system employs four different discriminators to enforce various constraints:

### Discriminator Configuration

```mermaid
graph TB
    subgraph "Discriminator Types"
        disc_main["disc<br/>latent_dim: unsup_emb.in_dim<br/>Purpose: unsup → sup translation quality"]
        sup_disc_main["sup_disc<br/>latent_dim: sup_emb.in_dim<br/>Purpose: sup → unsup translation quality"]
        latent_disc_main["latent_disc<br/>latent_dim: cfg.d_adapter<br/>Purpose: latent space alignment"]
        similarity_disc_main["similarity_disc<br/>latent_dim: cfg.bs<br/>Purpose: similarity matrix preservation"]
    end
    
    subgraph "Optimizers"
        disc_opt["disc_opt<br/>Adam(lr=disc_lr, betas=(0.5, 0.999))"]
        sup_disc_opt["sup_disc_opt<br/>Adam(lr=disc_lr, betas=(0.5, 0.999))"]
        latent_disc_opt["latent_disc_opt<br/>Adam(lr=disc_lr, betas=(0.5, 0.999))"]
        similarity_disc_opt["similarity_disc_opt<br/>Adam(lr=disc_lr, betas=(0.5, 0.999))"]
    end
    
    disc_main --> disc_opt
    sup_disc_main --> sup_disc_opt
    latent_disc_main --> latent_disc_opt
    similarity_disc_main --> similarity_disc_opt
```

Sources: [train.py:391-436]()

### Training Flow

The training loop coordinates all discriminators in each step:

| Discriminator | Real Data | Fake Data | Loss Coefficient |
|---------------|-----------|-----------|------------------|
| `disc` | `ins[cfg.unsup_emb]` + noise | `translations[cfg.unsup_emb][cfg.sup_emb]` + noise | `cfg.loss_coefficient_gen` |
| `sup_disc` | `ins[cfg.sup_emb]` + noise | `translations[cfg.sup_emb][cfg.unsup_emb]` + noise | `cfg.loss_coefficient_gen` |
| `latent_disc` | `reps[cfg.sup_emb]` | `reps[cfg.unsup_emb]` | `cfg.loss_coefficient_latent_gen` |
| `similarity_disc` | Similarity matrices of real embeddings | Similarity matrices of translated embeddings | `cfg.loss_coefficient_similarity_gen` |

Sources: [train.py:76-112]()

## Training Process

### GAN Step Implementation

Each GAN instance follows a two-phase training process implemented in the `step()` method:

```mermaid
sequenceDiagram
    participant TL as "training_loop_"
    participant GAN as "gan.step()"
    participant D as "Discriminator"
    participant G as "Generator (translator)"
    
    TL->>GAN: real_data, fake_data
    
    Note over GAN: Phase 1: Train Discriminator
    GAN->>G: set eval mode
    GAN->>D: set train mode, requires_grad=True
    GAN->>D: step_discriminator()
    D->>D: compute losses, update weights
    
    Note over GAN: Phase 2: Train Generator  
    GAN->>G: set train mode
    GAN->>D: set eval mode, requires_grad=False
    GAN->>D: step_generator()
    D->>G: provide adversarial loss
    
    GAN->>TL: return losses and accuracies
```

Sources: [utils/gan.py:91-108]()

### Loss Integration

The generator losses from all GANs are combined in the main training loss:

```python
loss = (
    + (rec_loss * cfg.loss_coefficient_rec)
    + (reverse_rec_loss * cfg.loss_coefficient_reverse_rec)  
    + (vsp_loss * cfg.loss_coefficient_vsp)
    + (gen_loss * cfg.loss_coefficient_gen)           # Standard GAN
    + (sup_gen_loss * cfg.loss_coefficient_gen)       # Supervised GAN  
    + (latent_gen_loss * cfg.loss_coefficient_latent_gen)    # Latent GAN
    + (similarity_gen_loss * cfg.loss_coefficient_similarity_gen)  # Similarity GAN
    + other_losses...
)
```

Sources: [train.py:143-154]()

## Configuration

### GAN Selection

The GAN variant is selected via the `cfg.gan_style` parameter:

```python
if cfg.gan_style == "vanilla":
    gan_cls = VanillaGAN
elif cfg.gan_style == "least_squares": 
    gan_cls = LeastSquaresGAN
elif cfg.gan_style == "relativistic":
    gan_cls = RelativisticGAN
```

### Key Configuration Parameters

| Parameter | Purpose | Default Location |
|-----------|---------|------------------|
| `cfg.gan_style` | Selects GAN variant | TOML config |
| `cfg.disc_lr` | Discriminator learning rate | TOML config |
| `cfg.disc_dim` | Discriminator hidden dimension | TOML config |
| `cfg.disc_depth` | Discriminator depth | TOML config |
| `cfg.loss_coefficient_*` | Loss weighting coefficients | TOML config |
| `cfg.smooth` | Label smoothing factor | TOML config |
| `cfg.noise_level` | Input noise for robustness | TOML config |

Sources: [train.py:473-512](), [train.py:391-436]()

---

# Page: Loss Functions and Training Utilities

# Loss Functions and Training Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train.py](train.py)
- [utils/train_utils.py](utils/train_utils.py)

</details>



This page documents the loss functions and training utilities that drive the embedding translation training process. These components implement the core objectives for learning effective cross-space translations while preserving semantic relationships.

For information about the GAN framework that provides adversarial losses, see [GAN Framework](#2.2). For details about the overall training pipeline, see [Core Training System](#2).

## Core Loss Functions

The vec2vec system employs multiple complementary loss functions to ensure high-quality embedding translations. All loss functions are implemented in `utils/train_utils.py` and integrated into the training loop in `train.py`.

### Reconstruction Loss Functions

**Reconstruction Loss (`rec_loss_fn`)**
The primary objective function that ensures translated embeddings can be accurately reconstructed back to their original space.

```mermaid
graph LR
    subgraph "Reconstruction Loss Flow"
        INPUT["Original Embeddings<br/>ins[flag]"]
        RECON["Reconstructed Embeddings<br/>recons[flag]"]
        COS["Cosine Similarity<br/>F.cosine_similarity"]
        LOSS["1 - cosine_similarity.mean()"]
        RMSE["RMSE Calculation<br/>rmse(emb, recons[flag])"]
    end
    
    INPUT --> COS
    RECON --> COS
    COS --> LOSS
    INPUT --> RMSE
    RECON --> RMSE
    
    LOSS --> LOG["Logger Output<br/>recons_cos"]
    RMSE --> LOG2["Logger Output<br/>recons_rmse"]
```

Sources: [utils/train_utils.py:7-18](), [train.py:114]()

**Reverse Reconstruction Loss**
Implemented as cycle consistency, this loss ensures that translations from space A→B can be successfully translated back B→A to recover the original embeddings.

Sources: [train.py:115-123]()

### Translation Loss Functions

**Translation Loss (`trans_loss_fn`)**
Measures the quality of cross-space translations by comparing translated embeddings to their expected targets in the destination space.

```mermaid
graph TB
    subgraph "Translation Loss Computation"
        INS["Input Embeddings<br/>ins[target_flag]"]
        TRANS["Translated Embeddings<br/>translations[target_flag][flag]"]
        COSINE["Cosine Similarity Loss<br/>1 - F.cosine_similarity"]
        AGGR["Loss Aggregation<br/>sum / len(ins)"]
    end
    
    INS --> COSINE
    TRANS --> COSINE
    COSINE --> AGGR
    AGGR --> FINAL["Final Translation Loss"]
```

Sources: [utils/train_utils.py:49-63](), [train.py:136]()

### Vector Space Preservation Loss

**VSP Loss (`vsp_loss_fn`)**
Ensures that the geometric relationships between embeddings are preserved across translation spaces by comparing similarity matrices.

The VSP loss computes two components:
- **Direct VSP**: Compares similarity matrices within the same space (`in_sims - out_sims`)
- **Reflected VSP**: Compares cross-space similarity matrices (`in_sims - out_sims_reflected`)

```mermaid
flowchart TD
    subgraph "VSP Loss Computation"
        A["Input Embeddings A<br/>translations[out_name][in_name]"]
        B["Target Embeddings B<br/>ins[out_name].detach()"]
        
        NORM_A["Normalize A<br/>A / A.norm()"]
        NORM_B["Normalize B<br/>B / B.norm()"]
        
        IN_SIMS["Input Similarities<br/>B @ B.T"]
        OUT_SIMS["Output Similarities<br/>A @ A.T"]
        REFLECTED["Reflected Similarities<br/>A @ B.T"]
        
        VSP_DIRECT["VSP Direct<br/>(in_sims - out_sims).abs().mean()"]
        VSP_REFL["VSP Reflected<br/>(in_sims - out_sims_reflected).abs().mean()"]
        
        COMBINE["Combined VSP Loss<br/>vsp_loss + vsp_loss_reflected"]
    end
    
    A --> NORM_A
    B --> NORM_B
    
    NORM_B --> IN_SIMS
    NORM_A --> OUT_SIMS
    NORM_A --> REFLECTED
    NORM_B --> REFLECTED
    
    IN_SIMS --> VSP_DIRECT
    OUT_SIMS --> VSP_DIRECT
    IN_SIMS --> VSP_REFL
    REFLECTED --> VSP_REFL
    
    VSP_DIRECT --> COMBINE
    VSP_REFL --> COMBINE
```

Sources: [utils/train_utils.py:93-117](), [train.py:128]()

### Contrastive Loss Function

**Contrastive Loss (`contrastive_loss_fn`)**
Implements a contrastive learning objective using cross-entropy loss to ensure translated embeddings maintain their relative rankings in the target space.

Sources: [utils/train_utils.py:66-91]()

### Cycle Consistency Losses

The training system implements cycle consistency through multiple mechanisms:

| Loss Type | Purpose | Implementation |
|-----------|---------|----------------|
| CC Reconstruction | Ensures A→B→A recovery | `cc_rec_loss` using detached translations |
| CC Translation | Validates B→A→B consistency | `cc_trans_loss` on round-trip translations |
| CC VSP | Preserves geometry in cycles | `cc_vsp_loss` on cycle translations |

Sources: [train.py:129-141]()

## Training Utilities

### Gradient Monitoring

**Gradient Norm Calculation (`get_grad_norm`)**
Computes the L2 norm of gradients across all model parameters for monitoring training stability.

```python
# Implementation in utils/train_utils.py:120-127
def get_grad_norm(model: torch.nn.Module) -> torch.Tensor:
    total_norm = 0.0
    for param in model.parameters():
        if param.grad is not None:
            param_norm = param.grad.data.norm(2)
            total_norm += param_norm.detach() ** 2
    total_norm = total_norm ** (1. / 2)
    return total_norm
```

The training loop monitors gradient norms for multiple components:
- Generator (translator) gradients
- Main discriminator gradients  
- Supervised discriminator gradients
- Latent discriminator gradients
- Similarity discriminator gradients

Sources: [utils/train_utils.py:120-127](), [train.py:159-163]()

### Loss Composition and Weighting

The total training loss combines multiple objectives with configurable coefficients:

```mermaid
graph TD
    subgraph "Loss Components"
        REC["Reconstruction Loss<br/>rec_loss * cfg.loss_coefficient_rec"]
        REV_REC["Reverse Reconstruction<br/>reverse_rec_loss * cfg.loss_coefficient_reverse_rec"]
        VSP["VSP Loss<br/>vsp_loss * cfg.loss_coefficient_vsp"]
        CC_VSP["CC VSP Loss<br/>cc_vsp_loss * cfg.loss_coefficient_cc_vsp"]
        CC_REC["CC Reconstruction<br/>cc_rec_loss * cfg.loss_coefficient_cc_rec"]
        CC_TRANS["CC Translation<br/>cc_trans_loss * cfg.loss_coefficient_cc_trans"]
        GEN["Generator Loss<br/>gen_loss * cfg.loss_coefficient_gen"]
        SUP_GEN["Supervised Generator<br/>sup_gen_loss * cfg.loss_coefficient_gen"]
        LAT_GEN["Latent Generator<br/>latent_gen_loss * cfg.loss_coefficient_latent_gen"]
        SIM_GEN["Similarity Generator<br/>similarity_gen_loss * cfg.loss_coefficient_similarity_gen"]
    end
    
    subgraph "Total Loss"
        TOTAL["Total Loss = Σ(weighted components)"]
    end
    
    REC --> TOTAL
    REV_REC --> TOTAL
    VSP --> TOTAL
    CC_VSP --> TOTAL
    CC_REC --> TOTAL
    CC_TRANS --> TOTAL
    GEN --> TOTAL
    SUP_GEN --> TOTAL
    LAT_GEN --> TOTAL
    SIM_GEN --> TOTAL
```

Sources: [train.py:143-154]()

## Integration with Training Pipeline

### Training Step Flow

The loss functions integrate seamlessly with the GAN training process through the following sequence:

```mermaid
sequenceDiagram
    participant TL as "Training Loop"
    participant T as "Translator"
    participant GAN as "GAN Framework"
    participant LF as "Loss Functions"
    participant OPT as "Optimizer"
    
    TL->>T: Forward pass with noise
    T->>TL: Return recons, translations, reps
    TL->>GAN: GAN step with real/fake data
    GAN->>TL: Return disc losses & gen losses
    TL->>LF: Calculate reconstruction losses
    LF->>TL: Return weighted rec losses
    TL->>LF: Calculate VSP losses
    LF->>TL: Return VSP losses
    TL->>LF: Calculate cycle consistency losses
    LF->>TL: Return CC losses
    TL->>TL: Combine all losses
    TL->>OPT: Backward pass & optimization
```

Sources: [train.py:64-166]()

### Metrics Logging

The training utilities provide extensive logging for monitoring:

| Metric Category | Examples | Purpose |
|----------------|----------|---------|
| Reconstruction | `{flag}_recons_cos`, `{flag}_recons_rmse` | Monitor reconstruction quality |
| Translation | `{flag}_{target_flag}_trans_cos` | Track translation accuracy |
| VSP | `{in_name}_{out_name}_vsp`, `{in_name}_{out_name}_vsp_reflected` | Measure geometry preservation |
| Gradient Norms | `grad_norm_generator`, `grad_norm_discriminator` | Monitor training stability |
| Discriminator | `disc_acc_real`, `disc_acc_fake` | Track adversarial training |

Sources: [train.py:168-205](), [utils/train_utils.py:12-13,44-45,55-56,84,109-110]()

## Error Handling and Stability

The system includes utilities for maintaining training stability:

- **NaN Detection**: `exit_on_nan(loss)` function prevents training continuation with invalid losses
- **Gradient Clipping**: Configurable via `cfg.max_grad_norm` to prevent exploding gradients
- **Noise Injection**: Controlled noise addition (`cfg.noise_level`) for regularization

Sources: [train.py:155,158]()

---

# Page: Model Architecture

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [translators/Discriminator.py](translators/Discriminator.py)
- [translators/TransformTranslator.py](translators/TransformTranslator.py)

</details>



This document covers the core model components that enable translation between different embedding spaces in the vec2vec framework. The architecture consists of translator models that perform the actual embedding transformations and discriminator components that provide adversarial training signals.

For information about the training process and GAN framework that orchestrates these components, see [Core Training System](#2). For details about specific loss functions and training utilities, see [Loss Functions and Training Utilities](#2.3). For evaluation of these models, see [Evaluation System](#4).

## Architecture Overview

The vec2vec model architecture follows a translator-discriminator paradigm where translator models learn to map embeddings between different encoder spaces while discriminator networks provide adversarial training signals to improve translation quality.

```mermaid
graph TB
    subgraph "Translation Pipeline"
        Input["Input Embeddings<br/>(Various Encoders)"]
        InAdapter["Input Adapters<br/>MLPWithResidual"]
        Transform["Transform Module<br/>UNet/MLP/Linear"]
        OutAdapter["Output Adapters<br/>MLPWithResidual"]
        Output["Output Embeddings<br/>(Target Encoder Space)"]
    end
    
    subgraph "Adversarial Training"
        Disc["Discriminator<br/>Multi-layer Network"]
        Loss["Adversarial Loss<br/>Real vs Generated"]
    end
    
    Input --> InAdapter
    InAdapter --> Transform
    Transform --> OutAdapter
    OutAdapter --> Output
    Output --> Disc
    Disc --> Loss
    Loss -.->|"Gradients"| Transform
    
    Transform --> Latents["Latent Representations<br/>Shared Space"]
    Latents --> OutAdapter
```

The architecture enables translation between any pair of encoder spaces by learning a shared latent representation through adversarial training.

**Sources**: [translators/TransformTranslator.py:10-103](), [translators/Discriminator.py:5-48]()

## Translator Components

### TransformTranslator

The `TransformTranslator` class is the primary translation model that handles mapping between different embedding spaces. It uses a three-stage architecture: input adaptation, transformation, and output projection.

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| Input Adapters | Project encoder-specific embeddings to shared latent space | `MLPWithResidual` networks per encoder |
| Transform Module | Core transformation logic in latent space | Configurable (UNet, MLP, Linear) |
| Output Adapters | Project latent representations to target encoder space | `MLPWithResidual` networks per encoder |

```mermaid
graph LR
    subgraph "TransformTranslator Architecture"
        EncA["Encoder A<br/>Embeddings"]
        EncB["Encoder B<br/>Embeddings"]
        
        AdaptA["in_adapters['A']<br/>MLPWithResidual"]
        AdaptB["in_adapters['B']<br/>MLPWithResidual"]
        
        Latent["transform<br/>Shared Latent Space"]
        
        OutA["out_adapters['A']<br/>MLPWithResidual"]
        OutB["out_adapters['B']<br/>MLPWithResidual"]
        
        ReconA["Reconstruction A"]
        ReconB["Reconstruction B"]
        TransAB["Translation A→B"]
        TransBA["Translation B→A"]
    end
    
    EncA --> AdaptA
    EncB --> AdaptB
    AdaptA --> Latent
    AdaptB --> Latent
    Latent --> OutA
    Latent --> OutB
    
    OutA --> ReconA
    OutB --> ReconB
    OutA --> TransBA
    OutB --> TransAB
```

The `TransformTranslator` supports dynamic encoder addition through the `add_encoders()` method and handles both reconstruction (same-space) and translation (cross-space) tasks.

**Sources**: [translators/TransformTranslator.py:10-58](), [translators/TransformTranslator.py:69-102]()

### Key Methods

The translator provides several core methods for different translation scenarios:

- `translate_embeddings()`: Direct translation between two specific encoder spaces
- `forward()`: Batch processing with configurable input/output encoder sets
- `_get_latents()`: Projects embeddings to shared latent space
- `_out_project()`: Projects latent representations to target encoder space

The forward method returns both reconstructions (same-space mappings) and translations (cross-space mappings), optionally including latent representations for analysis.

**Sources**: [translators/TransformTranslator.py:36-67](), [translators/TransformTranslator.py:69-102]()

## Discriminator Components

### Discriminator Architecture

The `Discriminator` class implements a configurable multi-layer network that distinguishes between real and generated embeddings for adversarial training.

```mermaid
graph TD
    subgraph "Discriminator Network Structure"
        Input["Input Embeddings<br/>(latent_dim)"]
        
        Linear1["Linear Layer<br/>(latent_dim → discriminator_dim)"]
        Dropout1["Dropout(0.0)"]
        
        Hidden["Hidden Layers<br/>(depth-2 layers)"]
        SiLU["SiLU Activation"]
        LayerNorm["LayerNorm"]
        Dropout2["Dropout(0.0)"]
        
        Output["Output Layer<br/>(discriminator_dim → 1)"]
        Score["Discriminator Score<br/>(Real/Fake probability)"]
    end
    
    Input --> Linear1
    Linear1 --> Dropout1
    Dropout1 --> Hidden
    Hidden --> SiLU
    SiLU --> LayerNorm
    LayerNorm --> Dropout2
    Dropout2 --> Output
    Output --> Score
```

### Configuration Options

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `latent_dim` | Input embedding dimension | Required |
| `discriminator_dim` | Hidden layer width | 1024 |
| `depth` | Number of layers | 3 |
| `weight_init` | Weight initialization scheme | 'kaiming' |

The discriminator supports multiple weight initialization strategies (`kaiming`, `xavier`, `orthogonal`) and uses layer normalization for training stability.

**Sources**: [translators/Discriminator.py:6-26](), [translators/Discriminator.py:28-42]()

### Weight Initialization

The discriminator implements careful weight initialization to ensure stable adversarial training:

- **Kaiming Normal**: For ReLU-like activations, initializes weights based on fan-in
- **Xavier Normal**: For sigmoid/tanh activations, maintains variance across layers  
- **Orthogonal**: Ensures orthogonal weight matrices for gradient flow

Layer normalization weights are initialized to 1.0 with zero bias, while linear layer biases are zero-initialized.

**Sources**: [translators/Discriminator.py:28-42]()

## Integration and Data Flow

The translator and discriminator components work together in the adversarial training loop. The translator generates embeddings in target spaces, while the discriminator provides training signals to improve translation quality.

```mermaid
graph TB
    subgraph "Forward Pass Flow"
        RealEmbs["Real Embeddings<br/>(Ground Truth)"]
        InputEmbs["Input Embeddings<br/>(Source Encoder)"]
        
        Translator["TransformTranslator<br/>translate_embeddings()"]
        FakeEmbs["Generated Embeddings<br/>(Target Encoder Space)"]
        
        DiscReal["Discriminator(real)"]
        DiscFake["Discriminator(fake)"]
        
        LossReal["Real Loss<br/>D(real) → 1"]
        LossFake["Fake Loss<br/>D(fake) → 0"]
        LossAdv["Adversarial Loss<br/>D(fake) → 1"]
    end
    
    RealEmbs --> DiscReal
    InputEmbs --> Translator
    Translator --> FakeEmbs
    FakeEmbs --> DiscFake
    
    DiscReal --> LossReal
    DiscFake --> LossFake
    DiscFake --> LossAdv
    
    LossReal -.->|"Update D"| DiscReal
    LossFake -.->|"Update D"| DiscFake
    LossAdv -.->|"Update G"| Translator
```

This adversarial training process enables the translator to learn meaningful mappings between embedding spaces while the discriminator ensures translation quality meets distributional requirements.

**Sources**: [translators/TransformTranslator.py:36-41](), [translators/Discriminator.py:44-47]()

---

# Page: Translator Models

# Translator Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [translators/IdentityBaseline.py](translators/IdentityBaseline.py)
- [translators/MLPWithResidual.py](translators/MLPWithResidual.py)
- [translators/TransformTranslator.py](translators/TransformTranslator.py)
- [utils/model_utils.py](utils/model_utils.py)

</details>



This document covers the translator model architecture in vec2vec, which forms the core of the embedding translation system. Translator models are responsible for learning mappings between different embedding spaces using adversarial training. For information about the adversarial training framework that uses these translators, see [GAN Framework](#2.2). For details about the evaluation of translator performance, see [Evaluation System](#4).

## Architecture Overview

The translator system in vec2vec follows a modular design with three main abstraction layers: base interfaces, core building blocks, and concrete implementations. All translator models inherit from `AbsNTranslator` and implement methods for translating embeddings between different encoder spaces.

```mermaid
graph TB
    subgraph "Abstract Base"
        AbsNTranslator["AbsNTranslator<br/>(Base Class)"]
    end
    
    subgraph "Core Building Blocks"
        MLPWithResidual["MLPWithResidual<br/>Multi-layer perceptron with residuals"]
        add_residual["add_residual()<br/>Dimension-aware residual addition"]
    end
    
    subgraph "Translator Implementations"
        TransformTranslator["TransformTranslator<br/>Full adapter-based translator"]
        IdentityBaseline["IdentityBaseline<br/>Pass-through baseline"]
    end
    
    subgraph "Encoder Integration"
        load_encoder["load_encoder()<br/>Model loading utility"]
        HF_FLAGS["HF_FLAGS<br/>Encoder model mappings"]
        get_sentence_embedding_dimension["get_sentence_embedding_dimension()<br/>Dimension extraction"]
    end
    
    AbsNTranslator --> TransformTranslator
    AbsNTranslator --> IdentityBaseline
    MLPWithResidual --> TransformTranslator
    add_residual --> MLPWithResidual
    load_encoder --> TransformTranslator
    HF_FLAGS --> load_encoder
    get_sentence_embedding_dimension --> TransformTranslator
```

**Sources:** [translators/TransformTranslator.py:1-103](), [translators/IdentityBaseline.py:1-45](), [translators/MLPWithResidual.py:1-105](), [utils/model_utils.py:1-73]()

## Core Building Blocks

### MLPWithResidual

The `MLPWithResidual` class serves as the fundamental building block for translator architectures. It implements a multi-layer perceptron with residual connections and configurable normalization.

```mermaid
graph LR
    subgraph "MLPWithResidual Architecture"
        input["Input<br/>Tensor"]
        layer0["Layer 0<br/>Linear + SiLU"]
        layer1["Layer 1<br/>Linear + SiLU + Norm + Dropout"]
        layerN["Layer N<br/>Linear + Dropout + SiLU + Linear"]
        output["Output<br/>Tensor"]
        
        residual1["add_residual()"]
        residual2["add_residual()"]
        residualN["add_residual()"]
    end
    
    input --> layer0
    layer0 --> residual1
    input --> residual1
    residual1 --> layer1
    layer1 --> residual2
    residual1 --> residual2
    residual2 --> layerN
    layerN --> residualN
    residual2 --> residualN
    residualN --> output
```

Key features of `MLPWithResidual`:

| Parameter | Purpose | Options |
|-----------|---------|---------|
| `depth` | Number of layers | Configurable integer |
| `norm_style` | Normalization type | `'batch'`, `'layer'` |
| `weight_init` | Weight initialization | `'kaiming'`, `'xavier'`, `'orthogonal'` |
| `output_norm` | Final layer normalization | Boolean |

The `add_residual` function handles dimension mismatches between input and residual tensors by padding or truncating as needed [translators/MLPWithResidual.py:5-11]().

**Sources:** [translators/MLPWithResidual.py:14-105]()

## Translator Implementations

### TransformTranslator

The `TransformTranslator` is the primary translator implementation, using an adapter-based architecture to handle multiple encoder spaces simultaneously.

```mermaid
graph TB
    subgraph "TransformTranslator Architecture"
        subgraph "Input Processing"
            emb_gtr["GTR Embeddings<br/>(768d)"]
            emb_gte["GTE Embeddings<br/>(384d)"]
            emb_clip["CLIP Embeddings<br/>(512d)"]
            
            in_adapter_gtr["in_adapters['gtr']<br/>MLPWithResidual"]
            in_adapter_gte["in_adapters['gte']<br/>MLPWithResidual"] 
            in_adapter_clip["in_adapters['clip']<br/>MLPWithResidual"]
        end
        
        subgraph "Core Transform"
            latent_space["Latent Space<br/>(d_adapter dimensions)"]
            transform_module["transform<br/>(Configurable module)"]
        end
        
        subgraph "Output Processing"
            out_adapter_gtr["out_adapters['gtr']<br/>MLPWithResidual"]
            out_adapter_gte["out_adapters['gte']<br/>MLPWithResidual"]
            out_adapter_clip["out_adapters['clip']<br/>MLPWithResidual"]
            
            recon_gtr["GTR Reconstructions"]
            trans_gte["GTE Translations"]
            trans_clip["CLIP Translations"]
        end
    end
    
    emb_gtr --> in_adapter_gtr
    emb_gte --> in_adapter_gte
    emb_clip --> in_adapter_clip
    
    in_adapter_gtr --> latent_space
    in_adapter_gte --> latent_space
    in_adapter_clip --> latent_space
    
    latent_space --> transform_module
    transform_module --> out_adapter_gtr
    transform_module --> out_adapter_gte  
    transform_module --> out_adapter_clip
    
    out_adapter_gtr --> recon_gtr
    out_adapter_gte --> trans_gte
    out_adapter_clip --> trans_clip
```

The `TransformTranslator` maintains separate input and output adapters for each encoder type, allowing it to handle embeddings with different dimensionalities. The core methods include:

- `translate_embeddings()`: Direct translation between two embedding spaces [translators/TransformTranslator.py:36-41]()
- `forward()`: Batch processing with reconstruction and translation outputs [translators/TransformTranslator.py:69-102]()
- `add_encoders()`: Dynamic addition of new encoder support [translators/TransformTranslator.py:43-50]()

**Sources:** [translators/TransformTranslator.py:10-103]()

### IdentityBaseline

The `IdentityBaseline` provides a simple baseline that performs no transformation, useful for comparison and ablation studies.

```mermaid
graph LR
    input_embs["Input Embeddings<br/>ins: dict[str, Tensor]"]
    forward_method["forward()<br/>IdentityBaseline"]
    output_translations["Translation Output<br/>translations: dict[str, dict[str, Tensor]]"]
    
    input_embs --> forward_method
    forward_method --> output_translations
    
    subgraph "Identity Transformation"
        translate_embeddings["translate_embeddings()<br/>return embeddings"]
    end
    
    forward_method --> translate_embeddings
```

The `IdentityBaseline` implements the same interface as `TransformTranslator` but simply returns input embeddings unchanged [translators/IdentityBaseline.py:14-17]().

**Sources:** [translators/IdentityBaseline.py:7-45]()

## Encoder Integration

The translator system integrates with various pre-trained encoder models through the `model_utils` module, which provides standardized loading and dimension extraction.

### Supported Encoder Models

| Model Flag | HuggingFace Path | Typical Use Case |
|------------|------------------|------------------|
| `gtr` | `sentence-transformers/gtr-t5-base` | General text representation |
| `gte` | `thenlper/gte-base` | General text embedding |
| `clip` | `sentence-transformers/clip-ViT-B-32` | Multimodal embeddings |
| `sbert` | `sentence-transformers/all-MiniLM-L12-v2` | Sentence similarity |
| `e5` | `intfloat/e5-base-v2` | Multilingual embeddings |

The `load_encoder()` function handles model initialization with configurable precision settings [utils/model_utils.py:31-62](), while `get_sentence_embedding_dimension()` extracts embedding dimensions for adapter configuration [utils/model_utils.py:65-73]().

### Integration Flow

```mermaid
flowchart TD
    config_encoders["Encoder Configuration<br/>encoder_dims: dict[str, int]"]
    load_models["load_encoder()<br/>for each model flag"]
    extract_dims["get_sentence_embedding_dimension()<br/>Extract dimensions"]
    create_adapters["_make_adapters()<br/>Create MLPWithResidual pairs"]
    register_adapters["Register in_adapters and out_adapters<br/>ModuleDict storage"]
    
    config_encoders --> load_models
    load_models --> extract_dims
    extract_dims --> create_adapters
    create_adapters --> register_adapters
    
    subgraph "Adapter Creation"
        in_adapter["Input Adapter<br/>dims → d_adapter"]
        out_adapter["Output Adapter<br/>d_adapter → dims"]
    end
    
    create_adapters --> in_adapter
    create_adapters --> out_adapter
```

**Sources:** [utils/model_utils.py:10-73](), [translators/TransformTranslator.py:52-57]()

## Configuration and Usage Patterns

### Adapter Configuration

The `TransformTranslator` constructor requires several key parameters for proper adapter configuration:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `encoder_dims` | `dict[str, int]` | Mapping of encoder names to embedding dimensions |
| `d_adapter` | `int` | Latent space dimensionality |
| `d_hidden` | `int` | Hidden layer size in adapters |
| `transform` | `nn.Module` | Core transformation module |
| `depth` | `int` | Number of layers in adapters |

### Forward Pass Behavior

The `forward()` method supports flexible input/output sets and optional noise injection during training [translators/TransformTranslator.py:69-102]():

- **Reconstructions**: Same-space mappings (e.g., GTR → GTR)
- **Translations**: Cross-space mappings (e.g., GTR → GTE)
- **Representations**: Optional latent space outputs
- **Noise Injection**: Training-time regularization

The method returns structured outputs distinguishing between reconstructions and translations, enabling separate loss computation for different training objectives.

**Sources:** [translators/TransformTranslator.py:11-35](), [translators/TransformTranslator.py:69-102]()

---

# Page: Discriminator Components

# Discriminator Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train.py](train.py)
- [translators/Discriminator.py](translators/Discriminator.py)

</details>



This document covers the discriminator components used in the vec2vec adversarial training framework. The discriminators are neural networks that distinguish between real and generated embeddings, enabling adversarial training to improve translation quality between embedding spaces.

For information about the translator models that work alongside these discriminators, see [Translator Models](#3.1). For details about the GAN training framework that orchestrates the discriminator training, see [GAN Framework](#2.2).

## Overview

The vec2vec system employs multiple discriminators simultaneously to enforce different constraints during adversarial training. Each discriminator operates on different aspects of the embedding translation process:

| Discriminator Type | Purpose | Input Data |
|-------------------|---------|------------|
| Main Discriminator | Distinguishes real vs translated unsupervised embeddings | Unsupervised embedding vectors |
| Supervised Discriminator | Distinguishes real vs translated supervised embeddings | Supervised embedding vectors |
| Latent Discriminator | Enforces similarity in latent representations | Latent space representations |
| Similarity Discriminator | Preserves similarity structure | Pairwise similarity matrices |

## Discriminator Architecture

### Basic Structure

The discriminator implementation uses a configurable multi-layer perceptron architecture with the following components:

```mermaid
graph TD
    Input["Input Embeddings<br/>(latent_dim)"] --> FirstLayer["Linear Layer<br/>(latent_dim → discriminator_dim)"]
    FirstLayer --> Dropout1["Dropout(0.0)"]
    Dropout1 --> HiddenLayers["Hidden Layers<br/>(depth-2 layers)"]
    HiddenLayers --> SiLU["SiLU Activation"]
    SiLU --> LayerNorm["LayerNorm"]
    LayerNorm --> Dropout2["Dropout(0.0)"]
    Dropout2 --> FinalLayer["Linear Layer<br/>(discriminator_dim → 1)"]
    FinalLayer --> Output["Output Score"]
    
    HiddenLayers --> HiddenDetail["Each Hidden Layer:<br/>SiLU + Linear + LayerNorm + Dropout"]
```

**Sources:** [translators/Discriminator.py:5-47]()

### Weight Initialization

The `Discriminator` class supports multiple weight initialization schemes:

| Initialization | Method | Use Case |
|---------------|--------|----------|
| `kaiming` | Kaiming normal initialization | Default, good for ReLU-like activations |
| `xavier` | Xavier normal initialization | Alternative for different activation functions |
| `orthogonal` | Orthogonal initialization | Preserves gradient flow |

**Sources:** [translators/Discriminator.py:28-42]()

## Multiple Discriminator Setup

### Discriminator Instantiation

The training script creates four separate discriminator instances, each configured for specific input dimensions:

```mermaid
graph TB
    subgraph "Discriminator Creation"
        MainDisc["Main Discriminator<br/>disc = Discriminator(latent_dim=unsup_emb_dim)"]
        SupDisc["Supervised Discriminator<br/>sup_disc = Discriminator(latent_dim=sup_emb_dim)"]
        LatentDisc["Latent Discriminator<br/>latent_disc = Discriminator(latent_dim=d_adapter)"]
        SimDisc["Similarity Discriminator<br/>similarity_disc = Discriminator(latent_dim=batch_size)"]
    end
    
    subgraph "Optimizer Assignment"
        MainOpt["disc_opt = Adam(disc.parameters())"]
        SupOpt["sup_disc_opt = Adam(sup_disc.parameters())"]
        LatentOpt["latent_disc_opt = Adam(latent_disc.parameters())"]
        SimOpt["similarity_disc_opt = Adam(similarity_disc.parameters())"]
    end
    
    MainDisc --> MainOpt
    SupDisc --> SupOpt
    LatentDisc --> LatentOpt
    SimDisc --> SimOpt
```

**Sources:** [train.py:391-435]()

### Discriminator Dimensions

Each discriminator operates on different dimensional inputs:

- **Main Discriminator**: Input dimension equals `translator.in_adapters[cfg.unsup_emb].in_dim`
- **Supervised Discriminator**: Input dimension equals `translator.in_adapters[cfg.sup_emb].in_dim`
- **Latent Discriminator**: Input dimension equals `cfg.d_adapter` (latent space dimension)
- **Similarity Discriminator**: Input dimension equals `cfg.bs` (batch size for similarity matrices)

**Sources:** [train.py:392, 403, 414, 426]()

## Training Process

### Adversarial Training Steps

During training, each discriminator performs adversarial training steps with specific real and fake data:

```mermaid
sequenceDiagram
    participant TL as "Translator"
    participant MD as "Main Discriminator"
    participant SD as "Supervised Discriminator"  
    participant LD as "Latent Discriminator"
    participant SiD as "Similarity Discriminator"
    
    TL->>TL: "Generate translations + reconstructions"
    TL->>MD: "Real: unsup_embeddings + noise<br/>Fake: translated_embeddings + noise"
    TL->>SD: "Real: sup_embeddings + noise<br/>Fake: translated_embeddings + noise"
    TL->>LD: "Real: sup_latent_reps<br/>Fake: unsup_latent_reps"
    TL->>SiD: "Real: real_similarity_matrices<br/>Fake: fake_similarity_matrices"
    
    MD-->>TL: "disc_loss, gen_loss, accuracies"
    SD-->>TL: "sup_disc_loss, sup_gen_loss, accuracies"
    LD-->>TL: "latent_disc_loss, latent_gen_loss, accuracies"
    SiD-->>TL: "similarity_disc_loss, similarity_gen_loss, accuracies"
```

**Sources:** [train.py:76-112]()

### Loss Computation

Each discriminator contributes to the overall generator loss through weighted combinations:

```
total_loss = (
    + rec_loss * cfg.loss_coefficient_rec
    + gen_loss * cfg.loss_coefficient_gen
    + sup_gen_loss * cfg.loss_coefficient_gen  
    + latent_gen_loss * cfg.loss_coefficient_latent_gen
    + similarity_gen_loss * cfg.loss_coefficient_similarity_gen
    + other_losses...
)
```

**Sources:** [train.py:143-154]()

### Gradient Monitoring

The system tracks gradient norms for each discriminator separately to monitor training stability:

```mermaid
graph LR
    GradNorms["Gradient Norm Tracking"] --> GenNorm["grad_norm_generator"]
    GradNorms --> DiscNorm["grad_norm_discriminator"]
    GradNorms --> SupDiscNorm["grad_norm_sup_discriminator"]
    GradNorms --> LatentDiscNorm["grad_norm_latent_discriminator"]
    GradNorms --> SimDiscNorm["grad_norm_similarity_discriminator"]
```

**Sources:** [train.py:159-163, 188-192]()

## Configuration Options

### Discriminator Parameters

Key configuration parameters for discriminator setup:

| Parameter | Purpose | Default/Example |
|-----------|---------|-----------------|
| `disc_dim` | Hidden layer dimensions | 1024 |
| `disc_depth` | Number of layers | 3 |
| `disc_lr` | Discriminator learning rate | Separate from generator LR |
| `weight_init` | Weight initialization scheme | 'kaiming' |
| `eps` | Optimizer epsilon | For Adam/RMSprop |

**Sources:** [train.py:392-435]()

### Loss Coefficients

Different discriminator losses can be weighted independently:

| Coefficient | Controls | Usage |
|-------------|----------|-------|
| `loss_coefficient_gen` | Main + supervised discriminator influence | Standard adversarial loss |
| `loss_coefficient_latent_gen` | Latent discriminator influence | Latent space alignment |
| `loss_coefficient_similarity_gen` | Similarity discriminator influence | Structure preservation |

**Sources:** [train.py:150-153]()

### GAN Framework Integration

All discriminators are wrapped in the same GAN framework class (VanillaGAN, LeastSquaresGAN, or RelativisticGAN) for consistent training:

```mermaid
graph TB
    GANConfig["cfg.gan_style"] --> GANClass{"GAN Class Selection"}
    GANClass -->|"vanilla"| Vanilla["VanillaGAN"]
    GANClass -->|"least_squares"| LS["LeastSquaresGAN"]
    GANClass -->|"relativistic"| Rel["RelativisticGAN"]
    
    Vanilla --> DiscWrapper["Discriminator Wrapper"]
    LS --> DiscWrapper
    Rel --> DiscWrapper
    
    DiscWrapper --> MainGAN["gan"]
    DiscWrapper --> SupGAN["sup_gan"]
    DiscWrapper --> LatentGAN["latent_gan"]  
    DiscWrapper --> SimGAN["similarity_gan"]
```

**Sources:** [train.py:473-512]()

---

# Page: Encoders and Model Loading

# Encoders and Model Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [translators/IdentityBaseline.py](translators/IdentityBaseline.py)
- [utils/model_utils.py](utils/model_utils.py)
- [utils/utils.py](utils/utils.py)

</details>



This page explains the encoder loading system and model utilities in vec2vec. It covers how to load different sentence encoders (GTR, GTE, SBERT, etc.), the translator loading mechanisms, and supporting utilities for model management. For information about the specific translator architectures and their configurations, see [Translator Models](#3.1). For details about the discriminator components, see [Discriminator Components](#3.2).

## Encoder Loading System

The vec2vec system supports loading a wide variety of pre-trained sentence encoders through a unified interface. The core loading functionality is implemented in the `load_encoder` function, which handles model instantiation, device placement, and precision configuration.

### Model Flag Mappings

The system uses a centralized mapping system to translate human-readable model flags to their corresponding HuggingFace model identifiers:

| Model Flag | HuggingFace Model ID | Type |
|------------|---------------------|------|
| `gtr` | `sentence-transformers/gtr-t5-base` | Supervised |
| `gte` | `thenlper/gte-base` | Unsupervised |
| `sbert` | `sentence-transformers/all-MiniLM-L12-v2` | Supervised |
| `clip` | `sentence-transformers/clip-ViT-B-32` | Multimodal |
| `e5` | `intfloat/e5-base-v2` | Supervised |
| `ember` | `llmrails/ember-v1` | Specialized |
| `snowflake` | `Snowflake/snowflake-arctic-embed-m-long` | Long context |

**Encoder Model Loading Process**
```mermaid
graph TB
    FLAG["Model Flag<br/>(e.g. 'gtr', 'gte')"] --> LOOKUP["HF_FLAGS Lookup<br/>utils/model_utils.py:10-28"]
    LOOKUP --> HFID["HuggingFace Model ID<br/>(e.g. 'sentence-transformers/gtr-t5-base')"]
    
    DEVICE["Device Specification<br/>(cpu/cuda)"] --> KWARGS["Model Kwargs<br/>Precision configuration"]
    PRECISION["Mixed Precision<br/>(bf16/fp16/fp32)"] --> KWARGS
    
    HFID --> LOAD["load_encoder()<br/>utils/model_utils.py:31-62"]
    KWARGS --> LOAD
    
    LOAD --> SPECIAL{"Special Model?<br/>(GPT-2 variants)"}
    SPECIAL -->|Yes| CUSTOM["Custom Module Assembly<br/>Transformer + Pooling + Normalize"]
    SPECIAL -->|No| STANDARD["SentenceTransformer<br/>Standard loading"]
    
    CUSTOM --> ENCODER["Loaded Encoder<br/>.eval() mode"]
    STANDARD --> ENCODER
    
    ENCODER --> DIM["get_sentence_embedding_dimension()<br/>Extract embedding dimension"]
```

Sources: [utils/model_utils.py:10-73]()

### Encoder Loading Implementation

The `load_encoder` function provides flexible loading with support for mixed precision training and special model architectures:

```python
# Key features of the encoder loading system:
# - Mixed precision support (bf16, fp16, fp32)
# - Special handling for GPT-2 variants with custom pooling
# - Automatic device placement
# - Trust remote code for custom models
```

The function handles special cases like GPT-2 models by constructing custom `SentenceTransformer` modules with specific pooling strategies (mean vs last token).

Sources: [utils/model_utils.py:31-62]()

## Translator Loading System

The translator loading system provides a factory pattern for instantiating different translator architectures based on configuration parameters.

### Translator Type Factory

**Translator Loading Factory Pattern**
```mermaid
graph TB
    CFG["Configuration Object<br/>(cfg.style, encoder_dims)"] --> FACTORY["load_n_translator()<br/>utils/utils.py:21-73"]
    
    FACTORY --> IDENTITY{"cfg.style == 'identity'"}
    FACTORY --> LINEAR{"cfg.style == 'linear'"}
    FACTORY --> TRANSFORM{"Transform styles<br/>('res_mlp', 'unet', etc.)"}
    
    IDENTITY -->|Yes| ID_TRANS["IdentityBaseline<br/>Pass-through translator"]
    LINEAR -->|Yes| LIN_TRANS["LinearTranslator<br/>Simple linear mapping"]
    
    TRANSFORM --> TRANS_TYPE{"Transform Type"}
    TRANS_TYPE --> RES_MLP["MLPWithResidual<br/>Multi-layer with residuals"]
    TRANS_TYPE --> UNET["UNetTransform<br/>U-Net architecture"]
    TRANS_TYPE --> SIMPLE["Simple Linear<br/>Single layer"]
    
    RES_MLP --> WRAP["TransformTranslator<br/>Wrapper with adapters"]
    UNET --> WRAP
    SIMPLE --> WRAP
    
    ID_TRANS --> RETURN["Configured Translator"]
    LIN_TRANS --> RETURN
    WRAP --> RETURN
```

Sources: [utils/utils.py:21-73]()

### HuggingFace Model Loading

The system supports loading pre-trained translator models from HuggingFace Hub or local directories:

**HuggingFace Translator Loading Process**
```mermaid
graph TB
    MODEL_ID["Model ID<br/>(HF repo or local path)"] --> CHECK{"Local Directory?"}
    
    CHECK -->|Yes| LOCAL["Local Loading<br/>model.safetensors + config.json"]
    CHECK -->|No| HF["HuggingFace Download<br/>hf_hub_download()"]
    
    LOCAL --> WEIGHTS["Load Weights<br/>load_file(model.safetensors)"]
    HF --> WEIGHTS
    
    LOCAL --> CONFIG["Load Config<br/>json.load(config.json)"]
    HF --> CONFIG
    
    CONFIG --> NAMESPACE["SimpleNamespace<br/>Configuration object"]
    NAMESPACE --> FACTORY["load_n_translator()<br/>Create translator instance"]
    
    WEIGHTS --> STATE["Load State Dict<br/>translator.load_state_dict()"]
    FACTORY --> STATE
    
    STATE --> LOADED["Loaded Translator<br/>Ready for inference"]
```

Sources: [utils/utils.py:126-146]()

## Inversion Models

The system includes support for vec2text inversion models that can convert embeddings back to text for analysis and evaluation purposes.

### Inversion Model Loading

The `get_inverters` function loads pre-trained inversion models for specific encoder types:

```python
# Supported inversion models:
# - GTR: "ielabgroup/vec2text_gtr-base-st_inversion" 
# - GTE: "jxm/gte-32-noise-0.001"
```

**Inversion Model Architecture**
```mermaid
graph LR
    FLAGS["Embedding Flags<br/>['gtr', 'gte']"] --> LOOP["For each flag"]
    
    LOOP --> GTR_CHECK{"flag == 'gtr'"}
    LOOP --> GTE_CHECK{"flag == 'gte'"}
    
    GTR_CHECK -->|Yes| GTR_MODEL["InversionModel.from_pretrained<br/>'ielabgroup/vec2text_gtr-base-st_inversion'"]
    GTE_CHECK -->|Yes| GTE_MODEL["InversionModel.from_pretrained<br/>'jxm/gte-32-noise-0.001'"]
    
    GTR_MODEL --> EVAL["model.eval()<br/>Set to evaluation mode"]
    GTE_MODEL --> EVAL
    
    EVAL --> DEVICE["model.to(device)<br/>Move to specified device"]
    DEVICE --> DICT["inverters[flag] = model<br/>Store in dictionary"]
    
    DICT --> RETURN["Return inverters dict<br/>{flag: model}"]
```

Sources: [utils/utils.py:76-90]()

## Model Utilities

### Embedding Dimension Extraction

The `get_sentence_embedding_dimension` function provides a robust way to extract embedding dimensions from different encoder architectures:

```python
# Primary method: encoder.get_sentence_embedding_dimension()
# Fallback for CLIP: encoder[0].model.text_model.config.hidden_size
```

This utility handles both standard sentence transformers and special cases like CLIP models that require accessing the text model configuration directly.

### Model Saving and Loading

The system provides comprehensive model persistence through the `save_everything` function, which saves:

- Translator state dictionary (`model.pt`)
- Optimizer state dictionary (`opt.pt`) 
- GAN discriminator states (`gan_i.pt`)
- GAN optimizer states (`gan_opt_i.pt`)
- Configuration as JSON (`config.json`)

**Model Persistence Flow**
```mermaid
graph TB
    SAVE_CALL["save_everything()<br/>utils/utils.py:155-162"] --> TRANSLATOR["torch.save(translator.state_dict())<br/>model.pt"]
    SAVE_CALL --> OPTIMIZER["torch.save(opt.state_dict())<br/>opt.pt"]
    SAVE_CALL --> GANS["For each GAN"]
    
    GANS --> DISC_STATE["torch.save(gan.discriminator.state_dict())<br/>gan_i.pt"]
    GANS --> DISC_OPT["torch.save(gan.discriminator_opt.state_dict())<br/>gan_opt_i.pt"]
    
    SAVE_CALL --> CONFIG_JSON["json.dump(cfg.__dict__)<br/>config.json"]
    
    TRANSLATOR --> SAVED["Complete Model<br/>Checkpoint"]
    OPTIMIZER --> SAVED
    DISC_STATE --> SAVED
    DISC_OPT --> SAVED
    CONFIG_JSON --> SAVED
```

Sources: [utils/utils.py:155-162]()

### Mixed Precision Support

The encoder loading system includes comprehensive mixed precision support for efficient training and inference:

- **BF16**: Brain Float 16 for optimal memory/performance balance
- **FP16**: Half precision for maximum memory efficiency  
- **FP32**: Full precision for maximum numerical stability

The precision configuration is passed through `model_kwargs` to the underlying `SentenceTransformer` initialization, ensuring consistent precision handling across all model components.

Sources: [utils/model_utils.py:34-46]()

---

# Page: Evaluation System

# Evaluation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils/eval_utils.py](utils/eval_utils.py)

</details>



The evaluation system provides comprehensive assessment capabilities for embedding translation quality across multiple dimensions. This system measures both embedding-space metrics (cosine similarity, VSP) and text-generation quality (BLEU, F1) to validate translator performance.

For information about the training pipeline that uses these evaluation components, see [Core Training System](#2). For details on specific evaluation scripts and entry points, see [Evaluation Scripts](#4.1). For visualization tools and metrics details, see [Metrics and Visualization](#4.2).

## Core Evaluation Framework

The evaluation system is centered around the `eval_loop_` function which orchestrates comprehensive evaluation across multiple metric types and modalities.

```mermaid
flowchart TD
    eval_loop_["eval_loop_()"] --> process_batch["process_batch()"]
    eval_loop_ --> translator_forward["translator()"]
    translator_forward --> eval_batch["eval_batch()"]
    translator_forward --> text_batch["text_batch()"]
    translator_forward --> classification_batch["classification_batch()"]
    translator_forward --> create_heatmap["create_heatmap()"]
    
    eval_batch --> merge_dicts["merge_dicts()"]
    text_batch --> merge_dicts
    classification_batch --> merge_dicts
    create_heatmap --> merge_dicts
    
    merge_dicts --> mean_dicts["mean_dicts()"]
    mean_dicts --> results["Evaluation Results"]
    
    subgraph "Evaluation Types"
        eval_batch
        text_batch
        classification_batch
        create_heatmap
    end
    
    subgraph "Metrics Computed"
        mse["MSE Loss"]
        cos["Cosine Similarity"]
        vsp["VSP (Vector Space Preservation)"]
        bleu["BLEU Score"]
        f1["F1 Score"]
        topk["Top-k Accuracy"]
    end
    
    eval_batch --> mse
    eval_batch --> cos
    eval_batch --> vsp
    text_batch --> bleu
    text_batch --> f1
    classification_batch --> topk
```

The `eval_loop_` function [utils/eval_utils.py:336-377]() serves as the main evaluation orchestrator, processing batches of data through multiple evaluation modes based on configuration parameters.

| Configuration Parameter | Purpose | Evaluation Type Enabled |
|-------------------------|---------|------------------------|
| `top_k_batches` | Number of batches for heatmap generation | Translation accuracy visualization |
| `text_batches` | Number of batches for text evaluation | BLEU/F1 text quality metrics |
| `top_k_size` | Sample size for accuracy computation | Top-k accuracy and ranking |
| `heatmap_size` | Visualization matrix dimensions | Cosine similarity heatmaps |

Sources: [utils/eval_utils.py:336-377]()

## Embedding-Space Evaluation

The core embedding evaluation computes reconstruction and translation quality metrics in the embedding space directly.

```mermaid
flowchart LR
    subgraph "Input Processing"
        ins["Input Embeddings"]
        recons["Reconstructions"]
        translations["Translations"]
    end
    
    subgraph "eval_batch() Metrics"
        normalize["F.normalize()"]
        distance_calc["Distance Calculations"]
        mse_loss["F.mse_loss()"]
        cos_sim["F.cosine_similarity()"]
        vsp_calc["VSP Calculation"]
        variance["Variance Metrics"]
    end
    
    subgraph "Computed Metrics"
        mse["MSE"]
        cos["Cosine Similarity"]
        std["Standard Deviation"]
        vsp["VSP"]
        cos_var["Cosine Variance"]
        vsp_var["VSP Variance"]
    end
    
    ins --> normalize
    recons --> normalize
    translations --> normalize
    
    normalize --> distance_calc
    distance_calc --> mse_loss
    distance_calc --> cos_sim
    distance_calc --> vsp_calc
    distance_calc --> variance
    
    mse_loss --> mse
    cos_sim --> cos
    variance --> std
    vsp_calc --> vsp
    variance --> cos_var
    variance --> vsp_var
```

The `eval_batch` function [utils/eval_utils.py:96-125]() computes embedding-space metrics by:

1. **Normalization**: All embeddings are L2-normalized for fair comparison
2. **Distance Matrices**: Computes pairwise distances using `1 - (emb @ emb.T)`
3. **VSP Calculation**: Measures preservation of relative distances between original and translated embeddings
4. **Variance Tracking**: Computes variance in cosine similarities and VSP values to assess consistency

The VSP (Vector Space Preservation) metric [utils/eval_utils.py:109, 121]() measures how well the translator preserves the relative structure of the embedding space by comparing distance matrices.

Sources: [utils/eval_utils.py:96-125]()

## Text Generation Evaluation

When inverter models are available, the system evaluates translation quality through text generation and linguistic metrics.

```mermaid
flowchart TD
    subgraph "Text Evaluation Pipeline"
        embedding_input["Input Embeddings"]
        generate_gt["generate_text(inverter, ins)"]
        generate_rec["generate_text(inverter, recons)"]
        generate_trans["generate_text(inverter, translations)"]
    end
    
    subgraph "Text Quality Metrics"
        bleu_calc["calculate_scores('bleu')"]
        f1_calc["calculate_scores('f1')"]
        text_emb["text_to_embedding()"]
        t_cos["Text Cosine Similarity"]
    end
    
    subgraph "Evaluation Functions"
        sacrebleu["evaluate.load('sacrebleu')"]
        token_f1["_calculate_token_f1()"]
        nltk_tokenize["nltk.tokenize.word_tokenize()"]
    end
    
    embedding_input --> generate_gt
    embedding_input --> generate_rec
    embedding_input --> generate_trans
    
    generate_gt --> bleu_calc
    generate_rec --> bleu_calc
    generate_trans --> bleu_calc
    
    generate_gt --> f1_calc
    generate_rec --> f1_calc
    generate_trans --> f1_calc
    
    bleu_calc --> sacrebleu
    f1_calc --> token_f1
    token_f1 --> nltk_tokenize
    
    generate_gt --> text_emb
    generate_rec --> text_emb
    text_emb --> t_cos
```

The text evaluation process [utils/eval_utils.py:128-158]() works by:

1. **Ground Truth Generation**: Using inverters to generate text from original embeddings
2. **Translation Generation**: Generating text from translated embeddings 
3. **BLEU Scoring**: Computing BLEU scores using the SacreBLEU implementation
4. **F1 Scoring**: Token-level F1 using NLTK word tokenization
5. **Text Cosine Similarity**: Re-encoding generated text and computing cosine similarity

The `generate_text` function [utils/eval_utils.py:44-63]() uses beam search with configurable parameters for consistent text generation.

Sources: [utils/eval_utils.py:44-63](), [utils/eval_utils.py:66-93](), [utils/eval_utils.py:128-158]()

## Accuracy and Ranking Metrics

The system computes retrieval-style metrics for assessing translation accuracy through nearest neighbor search.

```mermaid
flowchart LR
    subgraph "Heatmap Evaluation"
        translator["translator.translate_embeddings()"]
        normalize["F.normalize()"]
        similarity["ins_norm @ trans_norm.T"]
        create_heatmap_func["create_heatmap()"]
    end
    
    subgraph "Accuracy Metrics"
        top1_acc["Top-1 Accuracy"]
        topk_acc["Top-k Accuracy"]
        avg_rank["Average Rank"]
        rank_var["Rank Variance"]
    end
    
    subgraph "Accuracy Functions"
        argmax["sims.argmax(axis=1)"]
        top_k_accuracy["top_k_accuracy()"]
        get_avg_rank["get_avg_rank()"]
        argsort["np.argsort(-sims)"]
    end
    
    translator --> normalize
    normalize --> similarity
    similarity --> create_heatmap_func
    
    similarity --> argmax
    similarity --> top_k_accuracy
    similarity --> get_avg_rank
    
    argmax --> top1_acc
    top_k_accuracy --> topk_acc
    get_avg_rank --> avg_rank
    get_avg_rank --> rank_var
    argsort --> get_avg_rank
```

The `create_heatmap` function [utils/eval_utils.py:213-254]() evaluates translation accuracy by:

1. **Cosine Similarity Matrix**: Computing similarities between original and translated embeddings
2. **Top-1 Accuracy**: Checking if the highest similarity corresponds to the correct pairing
3. **Top-k Accuracy**: Allowing for k possible correct matches using `top_k_accuracy` [utils/eval_utils.py:201-204]()
4. **Average Rank**: Computing the mean rank of correct matches using `get_avg_rank` [utils/eval_utils.py:207-210]()

Sources: [utils/eval_utils.py:201-204](), [utils/eval_utils.py:207-210](), [utils/eval_utils.py:213-254]()

## Classification Evaluation

For supervised learning tasks, the system evaluates performance on classification benchmarks using labeled data.

```mermaid
flowchart TD
    subgraph "Classification Pipeline"
        ins_labels["Input Embeddings + Labels"]
        normalize_labels["F.normalize(labels)"]
        similarity_matrix["embeddings @ labels.T"]
        sort_indices["torch.argsort(sims, descending=True)"]
    end
    
    subgraph "Classification Metrics"
        topk_acc["Top-k Accuracy"]
        avg_rank["Average Rank"]
        precision_k["Precision@k"]
        recall_k["Recall@k"]
    end
    
    subgraph "Classification Functions"
        compute_topk_accuracy_and_avg_rank_func["compute_topk_accuracy_and_avg_rank()"]
        top_k_p_r_func["top_k_p_r()"]
        precision_score["precision_score()"]
        recall_score["recall_score()"]
    end
    
    ins_labels --> normalize_labels
    normalize_labels --> similarity_matrix
    similarity_matrix --> sort_indices
    
    sort_indices --> compute_topk_accuracy_and_avg_rank_func
    sort_indices --> top_k_p_r_func
    
    compute_topk_accuracy_and_avg_rank_func --> topk_acc
    compute_topk_accuracy_and_avg_rank_func --> avg_rank
    
    top_k_p_r_func --> precision_score
    top_k_p_r_func --> recall_score
    precision_score --> precision_k
    recall_score --> recall_k
```

The `classification_batch` function [utils/eval_utils.py:300-333]() evaluates classifier performance by:

1. **Label Similarity**: Computing cosine similarities between embeddings and class label embeddings
2. **Multi-label Metrics**: Using `compute_topk_accuracy_and_avg_rank` [utils/eval_utils.py:257-282]() for multi-label classification
3. **Precision/Recall**: Computing precision and recall at k using `top_k_p_r` [utils/eval_utils.py:285-297]()

The function handles both original embeddings and translations, allowing comparison of classification performance before and after translation.

Sources: [utils/eval_utils.py:257-282](), [utils/eval_utils.py:285-297](), [utils/eval_utils.py:300-333]()

## Visualization Components

The evaluation system generates comprehensive visualizations to aid in understanding translation quality.

| Visualization Type | Function | Purpose |
|-------------------|----------|---------|
| Cosine Similarity Heatmap | `create_heatmap()` | Visualize translation accuracy matrix |
| Softmax Heatmap | `create_heatmap()` | Show confidence distributions |
| TSNE Plots | External tools | Dimensionality reduction visualization |

The heatmap generation [utils/eval_utils.py:234-252]() creates two types of visualizations:
- **Raw Similarity Heatmap**: Using `sns.heatmap()` with `coolwarm` colormap
- **Softmax Heatmap**: Applying `F.softmax()` with temperature scaling and `Purples` colormap

Sources: [utils/eval_utils.py:234-252]()

## Utility Functions

The evaluation system includes several utility functions for data processing and result aggregation.

```mermaid
flowchart LR
    subgraph "Data Processing Utilities"
        merge_dicts_func["merge_dicts()"]
        mean_dicts_func["mean_dicts()"]
        text_to_embedding_func["text_to_embedding()"]
    end
    
    subgraph "Early Stopping"
        EarlyStopper["EarlyStopper"]
        early_stop_method["early_stop()"]
        patience["patience"]
        min_delta["min_delta"]
    end
    
    subgraph "Result Processing"
        recursive_merge["recursive_merge()"]
        list_aggregation["List -> Mean"]
        standard_error["Standard Error"]
    end
    
    merge_dicts_func --> recursive_merge
    mean_dicts_func --> list_aggregation
    mean_dicts_func --> standard_error
    
    EarlyStopper --> early_stop_method
    early_stop_method --> patience
    early_stop_method --> min_delta
```

Key utility functions:

- **`merge_dicts`** [utils/eval_utils.py:161-173](): Recursively merges evaluation results across batches
- **`mean_dicts`** [utils/eval_utils.py:176-197](): Converts accumulated lists to means and computes standard errors
- **`text_to_embedding`** [utils/eval_utils.py:17-41](): Converts text back to embeddings for text-based evaluation
- **`EarlyStopper`** [utils/eval_utils.py:380-402](): Implements early stopping with configurable patience and delta thresholds

The `EarlyStopper` class supports both increasing and decreasing metrics, making it suitable for different optimization objectives (e.g., maximizing accuracy vs. minimizing loss).

Sources: [utils/eval_utils.py:17-41](), [utils/eval_utils.py:161-173](), [utils/eval_utils.py:176-197](), [utils/eval_utils.py:380-402]()

---

# Page: Evaluation Scripts

# Evaluation Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/unsup_new.toml](configs/unsup_new.toml)
- [eval.py](eval.py)
- [eval_attribute_extraction.py](eval_attribute_extraction.py)
- [universal.py](universal.py)

</details>



This page covers the evaluation entry points and scripts used to assess the performance of trained translation models in the vec2vec system. These scripts provide comprehensive evaluation capabilities including metric calculation, visualization generation, and specialized tasks like attribute extraction.

For information about the specific metrics and visualization tools used, see [Metrics and Visualization](#4.2). For details about the core training system that these scripts evaluate, see [Core Training System](#2).

## Overview of Evaluation Scripts

The vec2vec repository provides three main evaluation scripts, each serving different evaluation purposes:

```mermaid
graph TB
    subgraph "Evaluation Entry Points"
        EVAL["eval.py<br/>Main Evaluation"]
        ATTR["eval_attribute_extraction.py<br/>Classification Tasks"]
        UNIV["universal.py<br/>Visualization Analysis"]
    end
    
    subgraph "Core Evaluation Infrastructure"
        EVAL_LOOP["eval_loop_<br/>utils.eval_utils"]
        TEXT_EMB["text_to_embedding<br/>utils.eval_utils"]
        PROCESS["process_batch<br/>utils.streaming_utils"]
    end
    
    subgraph "Data Loading"
        STREAM["load_streaming_embeddings<br/>utils.streaming_utils"]
        MULTI["MultiencoderTokenizedDataset<br/>utils.collate"]
        MULTI_CLASS["MultiEncoderClassificationDataset<br/>utils.collate"]
    end
    
    subgraph "Model Components"
        TRANSLATOR["TransformTranslator"]
        ENCODERS["Sentence Encoders"]
        CONFIG["TOML Config"]
    end
    
    subgraph "Output"
        JSON_RESULTS["JSON Results Files"]
        PLOTS["PNG Visualizations"]
        HEATMAPS["TSNE Heatmaps"]
    end
    
    CONFIG --> EVAL
    CONFIG --> ATTR
    CONFIG --> UNIV
    
    EVAL --> EVAL_LOOP
    ATTR --> EVAL_LOOP
    ATTR --> TEXT_EMB
    UNIV --> PROCESS
    
    STREAM --> MULTI
    STREAM --> MULTI_CLASS
    
    MULTI --> EVAL
    MULTI_CLASS --> ATTR
    MULTI --> UNIV
    
    TRANSLATOR --> EVAL_LOOP
    ENCODERS --> EVAL_LOOP
    
    EVAL_LOOP --> JSON_RESULTS
    UNIV --> PLOTS
    EVAL_LOOP --> HEATMAPS
```

**Sources:** [eval.py:1-173](), [eval_attribute_extraction.py:1-228](), [universal.py:1-205]()

## Main Evaluation Script (eval.py)

The primary evaluation script `eval.py` performs comprehensive evaluation of trained translation models on streaming datasets. It supports both standard evaluation and out-of-distribution (OOD) evaluation modes.

### Script Workflow

```mermaid
flowchart TD
    START["Script Start"] --> LOAD_CONFIG["Load TOML Config<br/>toml.load()"]
    LOAD_CONFIG --> SETUP_ENV["Setup Environment<br/>Seeds, Accelerator"]
    SETUP_ENV --> LOAD_DATA["Load Dataset<br/>load_streaming_embeddings()"]
    LOAD_DATA --> SPLIT_DATA["Train/Test Split<br/>train_test_split()"]
    
    SPLIT_DATA --> LOAD_MODELS["Load Models<br/>load_encoder(), load_n_translator()"]
    LOAD_MODELS --> SETUP_EVAL["Setup Evaluation Dataset<br/>MultiencoderTokenizedDataset"]
    SETUP_EVAL --> LOAD_CHECKPOINT["Load Model Checkpoint<br/>model.pt"]
    
    LOAD_CHECKPOINT --> RUN_EVAL["Run Evaluation<br/>eval_loop_()"]
    RUN_EVAL --> PROCESS_RESULTS["Process Results<br/>recons, trans, heatmaps"]
    PROCESS_RESULTS --> SAVE_JSON["Save Results<br/>JSON format"]
    
    style RUN_EVAL fill:#e1f5fe
    style SAVE_JSON fill:#f3e5f5
```

### Key Configuration Parameters

| Parameter | Purpose | Location |
|-----------|---------|----------|
| `sup_emb` | Supervised encoder name | [eval.py:45]() |
| `unsup_emb` | Unsupervised encoder name | [eval.py:49]() |
| `val_size` | Validation set size | [eval.py:68]() |
| `flip` | OOD evaluation mode | [eval.py:84]() |
| `style` | Translator architecture | [eval.py:103]() |

### Data Processing Pipeline

The script uses `MultiencoderTokenizedDataset` to handle multiple encoders simultaneously:

```mermaid
graph LR
    subgraph "Data Loading"
        STREAM_DATA["load_streaming_embeddings<br/>cfg.dataset"]
        SPLIT["train_test_split<br/>test_size=cfg.val_size"]
    end
    
    subgraph "Dataset Creation"
        SELECT["Select Data Points<br/>cfg.num_points or cfg.unsup_points"]
        MULTI_DATASET["MultiencoderTokenizedDataset<br/>n_embs_per_batch=2"]
        COLLATOR["TokenizedCollator<br/>Batching and padding"]
    end
    
    subgraph "Data Loading"
        DATALOADER["DataLoader<br/>batch_size=cfg.val_bs"]
        ACCELERATOR["accelerator.prepare()"]
    end
    
    STREAM_DATA --> SPLIT
    SPLIT --> SELECT
    SELECT --> MULTI_DATASET
    MULTI_DATASET --> COLLATOR
    COLLATOR --> DATALOADER
    DATALOADER --> ACCELERATOR
```

**Sources:** [eval.py:68-101](), [utils/collate.py](), [utils/streaming_utils.py]()

## Attribute Extraction Evaluation (eval_attribute_extraction.py)

This specialized script evaluates translation models on classification tasks using predefined label sets. It supports multiple datasets including tweets, Enron emails, and MIMIC medical data.

### Supported Datasets

| Dataset | Configuration Value | Description |
|---------|-------------------|-------------|
| Tweet Topics | `tweets` | Multi-class topic classification | 
| Enron Emails | `enron` | Email classification with custom labels |
| MIMIC Medical | `mimic`, `mimic_templates` | Medical text classification |

### Label Processing Pipeline

```mermaid
graph TB
    subgraph "Dataset Loading"
        TWEETS["cardiffnlp/tweet_topic_multilingual<br/>cfg.val_dataset == 'tweets'"]
        ENRON["rishi-jha/filtered_enron<br/>cfg.val_dataset == 'enron'"]
        MIMIC["load_from_disk<br/>cfg.val_dataset == 'mimic'"]
    end
    
    subgraph "Label Processing"
        RAW_LABELS["Raw Labels<br/>CSV or JSON"]
        TEXT_TO_EMB["text_to_embedding()<br/>Convert to embeddings"]
        LABEL_DICT["Label Dictionary<br/>{sup_emb: embeddings, unsup_emb: embeddings}"]
    end
    
    subgraph "Evaluation"
        CLASSIFICATION_DATASET["MultiEncoderClassificationDataset"]
        EVAL_WITH_LABELS["eval_loop_()<br/>labels parameter"]
        CLASSIFICATION_RESULTS["Classification Metrics"]
    end
    
    TWEETS --> RAW_LABELS
    ENRON --> RAW_LABELS
    MIMIC --> RAW_LABELS
    
    RAW_LABELS --> TEXT_TO_EMB
    TEXT_TO_EMB --> LABEL_DICT
    LABEL_DICT --> EVAL_WITH_LABELS
    CLASSIFICATION_DATASET --> EVAL_WITH_LABELS
    EVAL_WITH_LABELS --> CLASSIFICATION_RESULTS
```

### Special Dataset Handling

The script includes specialized processing for different dataset types:

- **Enron Emails**: Uses `email_to_index.json` and `email_structure.txt` for label formatting [eval_attribute_extraction.py:78-82]()
- **MIMIC Medical**: Supports one-hot encoding for multi-label classification [eval_attribute_extraction.py:95-110]()
- **Tweet Topics**: Direct label loading from CSV files [eval_attribute_extraction.py:73]()

**Sources:** [eval_attribute_extraction.py:69-114](), [utils/eval_utils.py]()

## Universal Visualization Script (universal.py)

The `universal.py` script creates publication-quality TSNE visualizations comparing input embeddings and learned representations.

### Visualization Pipeline

```mermaid
graph TD
    subgraph "Data Preparation"
        LOAD_BATCH["next(iter(evalloader))<br/>Single batch loading"]
        PROCESS_BATCH["process_batch()<br/>Embedding normalization"]
        FORWARD_PASS["translator()<br/>include_reps=True"]
    end
    
    subgraph "TSNE Analysis"
        INPUT_TSNE["TSNE on Input Embeddings<br/>ins[cfg.sup_emb], ins[cfg.unsup_emb]"]
        REP_TSNE["TSNE on Representations<br/>reps[cfg.sup_emb], reps[cfg.unsup_emb]"]
    end
    
    subgraph "Visualization"
        SUBPLOT1["Subplot 1: Input Space<br/>Scattered points with connections"]
        SUBPLOT2["Subplot 2: Latent Space<br/>Transformed representations"]
        SAVE_PNG["Save PNG<br/>results_universal/"]
    end
    
    LOAD_BATCH --> PROCESS_BATCH
    PROCESS_BATCH --> FORWARD_PASS
    FORWARD_PASS --> INPUT_TSNE
    FORWARD_PASS --> REP_TSNE
    
    INPUT_TSNE --> SUBPLOT1
    REP_TSNE --> SUBPLOT2
    SUBPLOT1 --> SAVE_PNG
    SUBPLOT2 --> SAVE_PNG
```

### Visualization Features

- **Paired Point Connections**: Lines connecting corresponding embeddings [universal.py:144-147]()
- **Dual Subplot Layout**: Side-by-side comparison of input and latent spaces [universal.py:127]()
- **Cosine Similarity Metrics**: Quantitative comparison printed to console [universal.py:120-121]()
- **Publication Quality**: High DPI output with customizable styling [universal.py:199]()

**Sources:** [universal.py:112-201]()

## Common Evaluation Infrastructure

All evaluation scripts share common infrastructure components that handle the core evaluation logic:

### Model Loading Pattern

```mermaid
graph LR
    subgraph "Configuration"
        TOML_CONFIG["TOML Config<br/>config.toml"]
        CMD_ARGS["Command Line Args<br/>read_args()"]
    end
    
    subgraph "Model Setup"
        LOAD_ENCODERS["load_encoder()<br/>sup_emb, unsup_emb"]
        GET_DIMS["get_sentence_embedding_dimension()"]
        LOAD_TRANSLATOR["load_n_translator()"]
        ADD_ENCODERS["translator.add_encoders()"]
    end
    
    subgraph "Checkpoint Loading"
        LOAD_CHECKPOINT["torch.load()<br/>model.pt"]
        PREPARE_MODELS["accelerator.prepare()"]
    end
    
    TOML_CONFIG --> LOAD_ENCODERS
    CMD_ARGS --> LOAD_ENCODERS
    LOAD_ENCODERS --> GET_DIMS
    GET_DIMS --> LOAD_TRANSLATOR
    LOAD_TRANSLATOR --> ADD_ENCODERS
    ADD_ENCODERS --> LOAD_CHECKPOINT
    LOAD_CHECKPOINT --> PREPARE_MODELS
```

### Results Processing

All scripts follow a consistent pattern for processing and saving evaluation results:

| Result Type | Dictionary Key Pattern | Purpose |
|-------------|----------------------|---------|
| Reconstructions | `rec_{flag}_{metric}` | Same-space translation quality |
| Translations | `{source}_{target}_{metric}` | Cross-space translation quality |
| Heatmaps | `{name} (avg. {batches} batches)` | Visualization data |
| Text Metrics | `text_{metric}` | Text-based evaluation |
| Classification | `{metric}` | Classification performance |

**Sources:** [eval.py:124-159](), [eval_attribute_extraction.py:168-210](), [utils/eval_utils.py]()

## Command Line Usage

### Basic Evaluation
```bash
python eval.py experiment_directory/
```

### Attribute Extraction Evaluation  
```bash
python eval_attribute_extraction.py experiment_directory/ --val_dataset tweets
```

### Universal Visualization
```bash
python universal.py experiment_directory/ --use_ood true
```

### Output Files
- **JSON Results**: `results/{dataset}_{unsup_emb}_{sup_emb}.json`
- **Baseline Results**: `results/baseline_{dataset}_{unsup_emb}_{sup_emb}.json`
- **Visualizations**: `results_universal/universal_{unsup_emb}_{sup_emb}.png`

**Sources:** [eval.py:162-169](), [eval_attribute_extraction.py:214-220](), [universal.py:199]()

---

# Page: Metrics and Visualization

# Metrics and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/unsup_new.toml](configs/unsup_new.toml)
- [make_gif.py](make_gif.py)
- [universal.py](universal.py)
- [utils/eval_utils.py](utils/eval_utils.py)

</details>



This document covers the comprehensive evaluation and visualization framework in vec2vec, including embedding-based metrics, text generation evaluation, and visual analysis tools. The system provides multiple evaluation modes to assess translation quality across different dimensions.

For information about running evaluations, see [Evaluation Scripts](#4.1). For details on the core training metrics used during optimization, see [Loss Functions and Training Utilities](#2.3).

## Overview

The metrics and visualization system provides quantitative and qualitative assessment of embedding translation quality. It operates on three primary evaluation modes:

1. **Embedding-based evaluation** - Direct comparison of embeddings using cosine similarity, MSE, and VSP metrics
2. **Text-based evaluation** - Round-trip evaluation through text generation using BLEU and F1 scores  
3. **Classification evaluation** - Assessment of downstream task performance using top-k accuracy

## Core Evaluation Metrics

The system implements several key metrics for measuring translation quality:

### Embedding Distance Metrics

| Metric | Purpose | Implementation |
|--------|---------|----------------|
| `cos` | Cosine similarity between original and translated embeddings | `F.cosine_similarity(emb, trans).mean()` |
| `mse` | Mean squared error between embeddings | `F.mse_loss(emb, trans)` |
| `vsp` | Vector Space Preservation - maintains pairwise distances | `(in_distances - out_distances).abs().mean()` |
| `std` | Standard deviation of translated embeddings | `trans.std(dim=0).mean()` |

### Text Generation Metrics

| Metric | Purpose | Implementation |
|--------|---------|----------------|
| `bleu` | BLEU score using sacrebleu | `evaluate.load("sacrebleu")` |
| `f1` | Token-level F1 score | `_calculate_token_f1()` |
| `t_cos` | Cosine similarity of re-encoded text | Text → embedding → cosine similarity |

### Classification Metrics

| Metric | Purpose | Implementation |
|--------|---------|----------------|
| `top_k_acc` | Top-k accuracy for retrieval tasks | `top_k_accuracy()` |
| `avg_rank` | Average rank of correct labels | `get_avg_rank()` |
| `P@k` / `R@k` | Precision and recall at k | `top_k_p_r()` |

Sources: [utils/eval_utils.py:84-94](), [utils/eval_utils.py:66-81](), [utils/eval_utils.py:96-125]()

## Evaluation Pipeline Architecture

```mermaid
flowchart TD
    subgraph "Input Processing"
        BATCH["batch"] --> PROCESS["process_batch()"]
        ENCODERS["encoders"] --> PROCESS
        PROCESS --> INS["ins: processed embeddings"]
    end
    
    subgraph "Translation"
        INS --> TRANSLATOR["translator()"]
        TRANSLATOR --> RECONS["recons: reconstructions"]
        TRANSLATOR --> TRANS["translations: cross-space translations"]
    end
    
    subgraph "Evaluation Modes"
        EMBEVAL["eval_batch()"]
        TEXTEVAL["text_batch()"]
        CLASSEVAL["classification_batch()"]
        HEATEVAL["create_heatmap()"]
    end
    
    RECONS --> EMBEVAL
    TRANS --> EMBEVAL
    INS --> EMBEVAL
    
    RECONS --> TEXTEVAL
    TRANS --> TEXTEVAL
    INVERTERS["inverters"] --> TEXTEVAL
    
    TRANS --> CLASSEVAL
    LABELS["labels"] --> CLASSEVAL
    
    INS --> HEATEVAL
    TRANSLATOR --> HEATEVAL
    
    subgraph "Results Aggregation"
        EMBEVAL --> MERGE["merge_dicts()"]
        TEXTEVAL --> MERGE
        CLASSEVAL --> MERGE
        HEATEVAL --> MERGE
        MERGE --> MEAN["mean_dicts()"]
    end
```

The evaluation pipeline processes batches through multiple evaluation modes simultaneously, aggregating results using `merge_dicts()` and computing final statistics with `mean_dicts()`.

Sources: [utils/eval_utils.py:336-377](), [utils/eval_utils.py:161-174](), [utils/eval_utils.py:176-197]()

## Heatmap Generation and Visualization

The system generates cosine similarity heatmaps to visualize translation quality:

### Heatmap Generation Process

```mermaid
flowchart LR
    subgraph "Input Preparation"
        INS_TGT["ins[tgt_emb]"] --> NORM1["F.normalize()"]
        TRANSLATOR_FUNC["translator.translate_embeddings()"] --> TRANS_OUT["translations"]
        TRANS_OUT --> NORM2["F.normalize()"]
    end
    
    subgraph "Similarity Computation"
        NORM1 --> MATMUL["@ (matrix multiply)"]
        NORM2 --> MATMUL
        MATMUL --> SIMS["similarity matrix"]
    end
    
    subgraph "Metrics Calculation"
        SIMS --> TOP1["top_1_acc"]
        SIMS --> TOPK["top_k_acc"]
        SIMS --> RANK["avg_rank"]
    end
    
    subgraph "Visualization"
        SIMS --> HEATMAP["sns.heatmap()"]
        SIMS --> SOFTMAX["F.softmax() + heatmap"]
        HEATMAP --> FIG1["similarity heatmap"]
        SOFTMAX --> FIG2["softmax heatmap"]
    end
```

The `create_heatmap()` function generates two types of visualizations:
- **Raw similarity heatmap** - Direct cosine similarities with `coolwarm` colormap
- **Softmax heatmap** - Temperature-scaled softmax similarities with `Purples` colormap

Sources: [utils/eval_utils.py:213-254](), [utils/eval_utils.py:234-252]()

## Text-Based Round-Trip Evaluation

Text evaluation assesses translation quality through a round-trip process:

```mermaid
flowchart TD
    subgraph "Round-Trip Evaluation Process"
        EMB["Input Embeddings"] --> INVERTER1["generate_text()"]
        INVERTER1 --> GT_TEXT["Ground Truth Text"]
        
        EMB --> TRANSLATE["Translation"]
        TRANSLATE --> INVERTER2["generate_text()"]
        INVERTER2 --> TRANS_TEXT["Translated Text"]
        
        GT_TEXT --> ENCODER1["text_to_embedding()"]
        TRANS_TEXT --> ENCODER2["text_to_embedding()"]
        
        ENCODER1 --> GT_EMB["GT Re-encoded"]
        ENCODER2 --> TRANS_EMB["Trans Re-encoded"]
        
        GT_TEXT --> BLEU_CALC["calculate_scores('bleu')"]
        TRANS_TEXT --> BLEU_CALC
        
        GT_TEXT --> F1_CALC["calculate_scores('f1')"]
        TRANS_TEXT --> F1_CALC
        
        GT_EMB --> COS_CALC["F.cosine_similarity()"]
        TRANS_EMB --> COS_CALC
    end
```

This process validates that translations preserve semantic content that can be recovered through text generation.

Sources: [utils/eval_utils.py:128-158](), [utils/eval_utils.py:44-63](), [utils/eval_utils.py:17-39]()

## Advanced Visualization Tools

### t-SNE Visualization

The system includes t-SNE visualization for comparing input and latent spaces:

```mermaid
flowchart LR
    subgraph "Input Space Visualization"
        SUP_IN["ins[sup_emb]"] --> TSNE1["TSNE(n_components=2)"]
        UNSUP_IN["ins[unsup_emb]"] --> TSNE1
        TSNE1 --> SCATTER1["scatter plot with connections"]
    end
    
    subgraph "Latent Space Visualization"
        SUP_REP["reps[sup_emb]"] --> TSNE2["TSNE(n_components=2)"]
        UNSUP_REP["reps[unsup_emb]"] --> TSNE2
        TSNE2 --> SCATTER2["scatter plot with connections"]
    end
    
    SCATTER1 --> SUBPLOT1["Input Space Plot"]
    SCATTER2 --> SUBPLOT2["Latent Space Plot"]
    
    SUBPLOT1 --> COMBINED["Side-by-side Visualization"]
    SUBPLOT2 --> COMBINED
```

Sources: [universal.py:130-188](), [universal.py:160-188]()

### Animated GIF Generation

The `make_gif.py` utility creates animated visualizations from training checkpoints:

- Downloads heatmap images from WandB runs
- Sorts by training step using filename parsing
- Creates GIF animations and MP4 videos
- Supports both regular and softmax heatmap animations

Sources: [make_gif.py:16-43](), [make_gif.py:55-73]()

## Configuration Parameters

Key evaluation configuration parameters:

| Parameter | Purpose | Default/Example |
|-----------|---------|-----------------|
| `val_size` | Validation set size | 4096 |
| `val_bs` | Validation batch size | 1024 |
| `top_k_size` | Size for top-k evaluation | 1024 |
| `top_k_batches` | Number of batches for heatmaps | 4 |
| `k` | Top-k parameter | 16 |
| `heatmap_size` | Heatmap visualization size | 64 |
| `text_batches` | Batches for text evaluation | Configurable |

Sources: [configs/unsup_new.toml:58-64](), [utils/eval_utils.py:346-347]()

## Early Stopping

The system includes an `EarlyStopper` class for training termination based on validation metrics:

```mermaid
stateDiagram-v2
    [*] --> Monitoring
    Monitoring --> Improved: val > opt_val + min_delta
    Monitoring --> NotImproved: val <= opt_val + min_delta
    Improved --> ResetCounter: counter = 0
    ResetCounter --> Monitoring
    NotImproved --> IncrementCounter: counter += 1
    IncrementCounter --> CheckPatience: counter >= patience?
    CheckPatience --> StopTraining: Yes
    CheckPatience --> Monitoring: No
    StopTraining --> [*]
```

The early stopper supports both increasing metrics (accuracy) and decreasing metrics (loss) with configurable patience and minimum delta thresholds.

Sources: [utils/eval_utils.py:380-403]()

---

# Page: Data Processing

# Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils/streaming_utils.py](utils/streaming_utils.py)

</details>



The data processing system handles the loading, preprocessing, and preparation of text datasets for embedding translation training and evaluation. This system supports multiple dataset formats including HuggingFace datasets, BeIR retrieval benchmarks, and streaming data sources. The processing pipeline handles multi-encoder tokenization and embedding generation to prepare data for the GAN-based translation framework.

For information about specific data collation and multi-encoder batching strategies, see [Data Collation and Multi-Encoder Handling](#5.1). For guidance on creating custom datasets and preprocessing pipelines, see [Dataset Creation and Custom Data](#5.2).

## Dataset Loading System

The core dataset loading functionality is provided by the `load_streaming_embeddings()` function, which supports a variety of text datasets commonly used in embedding and retrieval research.

### Supported Datasets

| Dataset Category | Dataset Names | Purpose |
|-----------------|---------------|---------|
| **Retrieval Corpora** | `nq`, `nq-corpus` | Natural Questions corpus for retrieval evaluation |
| **Web Text** | `fineweb`, `fineweb-medium`, `fineweb-tiny` | Large-scale web text from FineWeb |
| **BeIR Benchmarks** | `arguana`, `fiqa`, `quora`, `trec-covid`, `fever`, `scifact`, `msmarco` | Information retrieval evaluation datasets |
| **Specialized** | `retrieval` | Combined supervised/unsupervised retrieval data |

```mermaid
graph TD
    LoadFunc["load_streaming_embeddings()"] --> DatasetSwitch{"Dataset Name"}
    
    DatasetSwitch -->|"nq"| NQ["HuggingFace: jxm/nq_corpus_dpr"]
    DatasetSwitch -->|"fineweb"| FineWeb["HuggingFace: HuggingFaceFW/fineweb"]
    DatasetSwitch -->|"fineweb-medium"| FineWebMed["HuggingFace: fineweb sample-350BT"]
    DatasetSwitch -->|"fineweb-tiny"| FineWebTiny["HuggingFace: fineweb sample-10BT"]
    
    DatasetSwitch -->|"BeIR datasets"| BeirLoad["BeIR corpus/queries loading"]
    BeirLoad --> ArgCorp["BeIR/arguana corpus"]
    BeirLoad --> FiqaCorp["BeIR/fiqa corpus"] 
    BeirLoad --> QuoraCorp["BeIR/quora corpus"]
    BeirLoad --> TrecCorp["BeIR/trec-covid corpus"]
    BeirLoad --> FeverCorp["BeIR/fever corpus"]
    BeirLoad --> ScifactCorp["BeIR/scifact corpus"]
    BeirLoad --> MsmarcoCorp["BeIR/msmarco corpus"]
    
    DatasetSwitch -->|"retrieval"| RetrievalData["_load_retrieval_dataset()"]
    RetrievalData --> SupData["jxm/nomic_embed_supervised"]
    RetrievalData --> UnsupData["jxm/nomic_embed_unsupervised"]
    RetrievalData --> PrepRetrieval["_prepare_retrieval_dataset()"]
    
    NQ --> TorchFormat["with_format('torch')"]
    FineWeb --> TorchFormat
    FineWebMed --> TorchFormat
    FineWebTiny --> TorchFormat
    BeirLoad --> TorchFormat
    PrepRetrieval --> TorchFormat
```

**Dataset Loading Architecture**

The system uses HuggingFace's `datasets` library with streaming support and parallel processing. Most datasets are loaded with `num_proc=8` for efficient parallel processing and `streaming=streaming` to support both streaming and disk-based loading modes.

**Sources:** [utils/streaming_utils.py:37-85]()

## Embedding Generation Pipeline

The embedding generation system processes raw text through encoder models to produce dense vector representations. This pipeline supports both traditional transformer encoders and sentence transformer models.

### Core Embedding Functions

The system provides two main approaches for embedding generation:

```mermaid
graph LR
    TextInput["Text Input"] --> EmbedType{"Embedding Type"}
    
    EmbedType -->|"Standard Transformers"| GetEmb["get_embeddings()"]
    GetEmb --> Tokenize["tokenizer(text, max_length, padding)"]
    Tokenize --> EncoderForward["encoder(**inputs)"]
    EncoderForward --> MeanPool["vec2text.model_utils.mean_pool()"]
    MeanPool --> EmbOut1["Embeddings Output"]
    
    EmbedType -->|"Sentence Transformers"| ForwardST["forward_embedding_sentence_transformers()"]
    ForwardST --> AutocastCtx["torch.autocast context"]
    AutocastCtx --> STForward["enc.forward(features)"]
    STForward --> Normalize["F.normalize(embeddings, p=2, dim=1)"]
    Normalize --> EmbOut2["Normalized Embeddings"]
    
    EmbOut1 --> TorchFloat32["Convert to torch.float32"]
    EmbOut2 --> TorchFloat32
```

**Embedding Generation Pipeline**

The `get_embeddings()` function handles standard transformer models with manual mean pooling, while `forward_embedding_sentence_transformers()` supports sentence transformer models with built-in pooling and normalization. Both functions support mixed precision training with `bf16` and `fp16` modes.

**Sources:** [utils/streaming_utils.py:88-133]()

## Multi-Encoder Processing

The system supports simultaneous processing with multiple encoders through the `process_batch()` function, which is essential for the translation framework that requires embeddings from different encoder models.

### Batch Processing Architecture

```mermaid
graph TD
    BatchInput["Batch Input"] --> ExtractEncoders["Extract encoder names from *_input_ids keys"]
    ExtractEncoders --> EncLoop["For each encoder"]
    
    EncLoop --> MoveDevice["encoders[emb].to(device)"]
    MoveDevice --> ExtractInputs["Extract encoder-specific inputs"]
    ExtractInputs --> CreateInputDict["Create input dict with stripped prefixes"]
    CreateInputDict --> ForwardST["forward_embedding_sentence_transformers()"]
    ForwardST --> StoreResult["ins[emb] = embeddings"]
    
    StoreResult --> MoreEncoders{"More encoders?"}
    MoreEncoders -->|"Yes"| EncLoop
    MoreEncoders -->|"No"| ReturnDict["Return encoder_name -> embeddings dict"]
```

**Multi-Encoder Batch Processing**

The function dynamically identifies encoders based on input key patterns (keys ending with `_input_ids`) and processes each encoder's inputs separately. Each encoder is moved to the specified device before processing, and results are collected in a dictionary mapping encoder names to their respective embeddings.

**Sources:** [utils/streaming_utils.py:135-146]()

## BeIR Dataset Integration

The system includes specialized handling for BeIR (Benchmarking Information Retrieval) datasets, which are standard benchmarks for evaluating retrieval systems.

### BeIR Data Loader Override

```mermaid
graph LR
    BeirLoad["load_beir_style_dataset()"] --> DatasetCheck{"Dataset contains 'nano'?"}
    
    DatasetCheck -->|"Yes"| NanoLoader["NanoBeirHFDataLoaderOverride"]
    DatasetCheck -->|"No"| StandardLoader["HFDataLoader"]
    
    NanoLoader --> NanoRepo["zeta-alpha-ai/{dataset}"]
    StandardLoader --> BeirRepo["BeIR/{dataset}"]
    
    NanoLoader --> LoadQrels["_load_qrels() override"]
    LoadQrels --> AddScores["Add score column with 1s"]
    AddScores --> CastFeatures["Cast to proper Features schema"]
    
    NanoRepo --> ReturnTriple["Return (corpus, queries, qrels)"]
    BeirRepo --> ReturnTriple
    CastFeatures --> ReturnTriple
```

**BeIR Integration Architecture**

The `NanoBeirHFDataLoaderOverride` class extends the standard BeIR data loader to handle nano-sized datasets with modified qrels loading. The override adds a default score of 1 for all query-document pairs and ensures proper feature typing for compatibility with the evaluation pipeline.

**Sources:** [utils/streaming_utils.py:148-179]()

## Data Flow Architecture

The complete data processing pipeline integrates with the broader vec2vec system through a unified interface that supports both training and evaluation workflows.

### System Integration

```mermaid
graph TB
    subgraph "Dataset Sources"
        HF["HuggingFace Datasets<br/>fineweb, nq, retrieval"]
        BeIR["BeIR Benchmarks<br/>arguana, fiqa, quora, etc."]
        Custom["Custom Datasets<br/>nano variants"]
    end
    
    subgraph "Loading Layer"
        StreamUtils["streaming_utils.py"]
        LoadStream["load_streaming_embeddings()"]
        LoadBeir["load_beir_style_dataset()"]
    end
    
    subgraph "Processing Layer"
        GetEmb["get_embeddings()"]
        ProcessBatch["process_batch()"]
        ForwardST["forward_embedding_sentence_transformers()"]
    end
    
    subgraph "Output Interface"
        TorchFormat["torch.format datasets"]
        EmbedDict["encoder -> embeddings mapping"]
        BeirTriple["(corpus, queries, qrels) tuples"]
    end
    
    HF --> LoadStream
    BeIR --> LoadBeir
    Custom --> LoadBeir
    
    LoadStream --> StreamUtils
    LoadBeir --> StreamUtils
    
    StreamUtils --> GetEmb
    StreamUtils --> ProcessBatch
    ProcessBatch --> ForwardST
    
    GetEmb --> TorchFormat
    ProcessBatch --> EmbedDict
    LoadBeir --> BeirTriple
    
    TorchFormat --> TrainingPipeline["Training Pipeline"]
    EmbedDict --> TrainingPipeline
    BeirTriple --> EvaluationPipeline["Evaluation Pipeline"]
```

**Complete Data Processing Flow**

The data processing system serves as the interface between external datasets and the vec2vec training/evaluation pipelines. It handles format conversion, multi-encoder processing, and provides consistent output formats regardless of the input data source.

**Sources:** [utils/streaming_utils.py:1-179]()

### Key Features

- **Streaming Support**: All dataset loading functions support streaming mode for memory-efficient processing of large datasets
- **Parallel Processing**: Uses `num_proc=8` for efficient parallel data loading
- **Mixed Precision**: Supports `bf16` and `fp16` mixed precision for memory optimization
- **Format Consistency**: All outputs use PyTorch tensors through `.with_format("torch")`
- **Multi-Encoder Ready**: Built-in support for processing multiple encoders simultaneously
- **BeIR Compatibility**: Full integration with BeIR evaluation benchmarks including custom nano variants

The data processing system forms the foundation for the embedding translation framework by providing clean, consistent interfaces to diverse text datasets and ensuring compatibility with the multi-encoder adversarial training approach used throughout the vec2vec system.

---

# Page: Data Collation and Multi-Encoder Handling

# Data Collation and Multi-Encoder Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [labels/tweet_topic_multilingual.csv](labels/tweet_topic_multilingual.csv)
- [utils/collate.py](utils/collate.py)
- [utils/streaming_utils.py](utils/streaming_utils.py)

</details>



This document explains how the vec2vec system handles data collation when working with multiple encoders simultaneously. The system supports training and evaluation across different embedding spaces by efficiently batching tokenized inputs from multiple encoders in a single training loop.

For information about dataset creation and custom data preprocessing, see [Dataset Creation and Custom Data](#5.2). For details about the overall training pipeline integration, see [Core Training System](#2).

## Purpose and Architecture Overview

The multi-encoder collation system enables the vec2vec framework to process text data through multiple encoders simultaneously. This is essential for translation between different embedding spaces, as the system needs to generate embeddings from both source and target encoders for the same text samples.

### Multi-Encoder Data Flow

```mermaid
graph TB
    subgraph "Data Loading"
        STREAM["load_streaming_embeddings()"]
        DATASETS["HuggingFace Datasets<br/>fineweb, nq, BeIR"]
    end
    
    subgraph "Multi-Encoder Processing"
        MULTI["MultiencoderTokenizedDataset"]
        TOKENIZERS["Multiple Tokenizers<br/>GTR, GTE, CLIP, etc."]
        SAMPLE["Random Encoder Sampling<br/>n_embs_per_batch"]
    end
    
    subgraph "Batch Collation"
        COLLATE["TokenizedCollator"]
        BATCH["Batched Tensors<br/>input_ids, attention_mask"]
    end
    
    subgraph "Encoder Forward Pass"
        PROCESS["process_batch()"]
        ENCODERS["Sentence Encoders"]
        EMBEDDINGS["Multi-Encoder Embeddings"]
    end
    
    DATASETS --> STREAM
    STREAM --> MULTI
    MULTI --> TOKENIZERS
    TOKENIZERS --> SAMPLE
    SAMPLE --> COLLATE
    COLLATE --> BATCH
    BATCH --> PROCESS
    PROCESS --> ENCODERS
    ENCODERS --> EMBEDDINGS
```

Sources: [utils/collate.py:1-135](), [utils/streaming_utils.py:37-86](), [utils/streaming_utils.py:135-146]()

## Core Collation Components

### TokenizedCollator

The `TokenizedCollator` class handles the batching of tokenized inputs from multiple encoders. It efficiently converts lists of dictionaries into batched tensors while handling different data types appropriately.

| Feature | Implementation |
|---------|----------------|
| **Tensor Conversion** | Automatically converts integer lists to tensors |
| **Batch Stacking** | Stacks compatible tensors using `torch.stack()` |
| **Type Handling** | Gracefully handles non-stackable data (strings, etc.) |
| **Memory Efficiency** | Uses `defaultdict` for efficient data accumulation |

```mermaid
graph LR
    subgraph "Input Features"
        FEAT1["Feature Dict 1<br/>gtr_input_ids, gte_input_ids"]
        FEAT2["Feature Dict 2<br/>gtr_input_ids, gte_input_ids"]
        FEATN["Feature Dict N<br/>gtr_input_ids, gte_input_ids"]
    end
    
    subgraph "TokenizedCollator Processing"
        COLLECT["Collect by Key<br/>defaultdict(list)"]
        CONVERT["Convert Types<br/>int lists → tensors"]
        STACK["Stack Tensors<br/>torch.stack()"]
    end
    
    subgraph "Output Batch"
        BATCH_OUT["Batched Tensors<br/>{encoder}_{key}: Tensor"]
    end
    
    FEAT1 --> COLLECT
    FEAT2 --> COLLECT
    FEATN --> COLLECT
    COLLECT --> CONVERT
    CONVERT --> STACK
    STACK --> BATCH_OUT
```

Sources: [utils/collate.py:15-44]()

### MultiencoderTokenizedDataset

The `MultiencoderTokenizedDataset` class is the core component that manages tokenization across multiple encoders. It randomly samples encoders for each batch and handles the tokenization process.

#### Key Configuration Parameters

| Parameter | Type | Purpose |
|-----------|------|---------|
| `encoders` | `dict[str, Any]` | Dictionary of encoder name to encoder object |
| `n_embs_per_batch` | `int` | Number of encoders to use per batch |
| `batch_size` | `int` | Batch size for grouping samples |
| `max_length` | `int` | Maximum sequence length for tokenization |
| `seed` | `int` | Random seed for reproducible encoder sampling |

#### Encoder Sampling Strategy

The dataset implements a sophisticated encoder sampling strategy where different encoders are randomly selected for each batch:

```mermaid
graph TB
    subgraph "Batch Creation Process"
        INIT["Initialize n_batches<br/>math.ceil(len(dataset) / batch_size)"]
        SAMPLE["For each batch:<br/>random.sample(encoders, n_embs_per_batch)"]
        STORE["Store encoder indices<br/>batch_token_name_idxs"]
    end
    
    subgraph "Runtime Processing"
        LOOKUP["Lookup batch encoder indices<br/>idx // batch_size"]
        SELECT["Select encoder tokenizers<br/>tokenizer_names[indices]"]
        TOKENIZE["Tokenize with selected encoders<br/>max_length = min(limits)"]
    end
    
    INIT --> SAMPLE
    SAMPLE --> STORE
    STORE --> LOOKUP
    LOOKUP --> SELECT
    SELECT --> TOKENIZE
```

Sources: [utils/collate.py:46-110]()

### Special Encoder Handling

The system includes special handling for different encoder types:

#### CLIP Encoder Integration
For CLIP encoders, the system adds an `image_text_info` tensor to indicate text-only processing:

```python
if tok_name == 'clip':
    tt["image_text_info"] = torch.tensor(1)
```

#### Tokenizer Length Constraints
The system respects individual tokenizer maximum lengths:

```python
tokenizer_max_lengths = [
    get_tokenizer_max_length(self.tokenizers[tok_name])
    for tok_name in tok_names
]
max_length = min(*tokenizer_max_lengths, self.max_length)
```

Sources: [utils/collate.py:103-105](), [utils/collate.py:85-89]()

## Batch Processing Pipeline

### Multi-Encoder Batch Processing

The `process_batch()` function in `streaming_utils.py` handles the forward pass through multiple encoders:

```mermaid
graph LR
    subgraph "Batch Input"
        INPUT["Batch Dict<br/>gtr_input_ids, gte_input_ids<br/>gtr_attention_mask, etc."]
    end
    
    subgraph "Encoder Processing"
        EXTRACT["Extract encoder prefixes<br/>k.replace('_input_ids', '')"]
        SEPARATE["Separate inputs by encoder<br/>k.replace(f'{emb}_', '')"]
        FORWARD["Forward pass<br/>forward_embedding_sentence_transformers()"]
    end
    
    subgraph "Output Embeddings"
        EMBEDDINGS["Encoder Embeddings<br/>{encoder_name}: Tensor"]
    end
    
    INPUT --> EXTRACT
    EXTRACT --> SEPARATE
    SEPARATE --> FORWARD
    FORWARD --> EMBEDDINGS
```

#### Embedding Generation Process

The system uses a standardized embedding generation pipeline:

| Step | Function | Purpose |
|------|----------|---------|
| **Input Extraction** | `batch_embs = [k.replace("_input_ids", "") for k in batch.keys()]` | Identify active encoders |
| **Input Separation** | `emb_inputs = {k.replace(f"{emb}_", ""): v for k, v in batch.items()}` | Separate inputs by encoder |
| **Forward Pass** | `forward_embedding_sentence_transformers()` | Generate embeddings |
| **Normalization** | `torch.nn.functional.normalize(embeddings, p=2, dim=1)` | L2 normalize embeddings |

Sources: [utils/streaming_utils.py:135-146](), [utils/streaming_utils.py:114-133]()

## Classification Dataset Extension

### MultiEncoderClassificationDataset

For classification tasks, the `MultiEncoderClassificationDataset` extends the base functionality:

```mermaid
graph TB
    subgraph "Base Functionality"
        BASE["MultiencoderTokenizedDataset<br/>Multi-encoder tokenization"]
    end
    
    subgraph "Classification Extensions"
        LABELS["Label Handling<br/>dataset[idx]['label']"]
        TEXT_OPT["Optional Text Return<br/>return_texts parameter"]
        INHERIT["Inherits encoder sampling<br/>and tokenization logic"]
    end
    
    subgraph "Output Format"
        OUT["Extended Output<br/>base_output + label + text?"]
    end
    
    BASE --> INHERIT
    INHERIT --> LABELS
    LABELS --> TEXT_OPT
    TEXT_OPT --> OUT
```

#### Additional Configuration

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `return_texts` | `bool` | `False` | Whether to include original text in output |

Sources: [utils/collate.py:112-135]()

## Integration with Training System

The collation system integrates seamlessly with the training pipeline by providing consistently formatted batches:

### Data Flow Integration

```mermaid
graph TB
    subgraph "Training Loop"
        LOADER["DataLoader<br/>with TokenizedCollator"]
        BATCH["Collated Batch<br/>Multiple encoder inputs"]
        PROCESS["process_batch()<br/>Generate embeddings"]
        FORWARD["Translator Forward<br/>Translation between spaces"]
    end
    
    subgraph "Encoder Management"
        ENCODERS["Multiple Encoders<br/>GTR, GTE, CLIP, etc."]
        SAMPLE["Random Sampling<br/>n_embs_per_batch"]
        TOKENIZE["Parallel Tokenization<br/>Different vocabularies"]
    end
    
    ENCODERS --> SAMPLE
    SAMPLE --> TOKENIZE
    TOKENIZE --> LOADER
    LOADER --> BATCH
    BATCH --> PROCESS
    PROCESS --> FORWARD
```

This system enables efficient training across multiple embedding spaces while maintaining flexibility in encoder selection and batch composition.

Sources: [utils/collate.py:1-135](), [utils/streaming_utils.py:135-146]()

---

# Page: Dataset Creation and Custom Data

# Dataset Creation and Custom Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [create_enron.py](create_enron.py)
- [create_mimic.py](create_mimic.py)
- [process_for_inversion.py](process_for_inversion.py)

</details>



This document explains how to create custom datasets for the vec2vec embedding translation framework. It covers preprocessing pipelines, data structure requirements, and integration with the training system. For information about how processed datasets are collated and fed into multi-encoder training, see [Data Collation and Multi-Encoder Handling](#5.1).

## Overview and Data Pipeline

The vec2vec system requires datasets with specific structure and format for effective embedding translation training. Custom datasets must be preprocessed into HuggingFace-compatible formats with appropriate text fields, categorical mappings, and train/validation splits.

### Dataset Creation Workflow

```mermaid
flowchart TD
    RAW["Raw Data Sources<br/>(CSV, JSON, databases)"] --> PROCESS["Data Processing<br/>create_mimic.py, create_enron.py"]
    PROCESS --> CLEAN["Text Cleaning<br/>preprocess_email()"]
    CLEAN --> MAP["Create Mappings<br/>Categorical → Index"]
    MAP --> SPLIT["Dataset Splitting<br/>supervised/unsupervised/eval"]
    SPLIT --> HF["HuggingFace Format<br/>DatasetDict with splits"]
    HF --> CACHE["Save to Cache<br/>dataset.save_to_disk()"]
    CACHE --> STREAM["Streaming Utils<br/>load_streaming_embeddings()"]
    STREAM --> TRAIN["Training Pipeline<br/>MultiEncoderClassificationDataset"]
    
    subgraph "Output Formats"
        JSONL["Intermediate JSONL<br/>output_dataset.jsonl"]
        MAPS["Mapping Files<br/>*_mapping.csv"]
    end
    
    PROCESS --> JSONL
    MAP --> MAPS
    JSONL --> HF
```

**Dataset Creation Pipeline**
Sources: [create_mimic.py:1-174](), [create_enron.py:1-91](), [process_for_inversion.py:26-63]()

## Core Dataset Requirements

### Required Data Structure

All custom datasets must include specific fields for integration with the vec2vec training pipeline:

| Field | Type | Description | Example |
|-------|------|-------------|---------|
| `text` | `str` | Primary text content for embedding | "Patient presents with fever and cough" |
| `split` | `str` | Data split identifier | "supervised", "unsupervised", "evaluation" |
| Additional fields | Various | Domain-specific metadata | `first_name_index`, `medcat_indices` |

### Text Processing Requirements

```mermaid
flowchart LR
    INPUT["Raw Text"] --> CLEAN["Text Cleaning<br/>remove_headers()"]
    CLEAN --> TOKENIZE["Tokenization<br/>split(), max_tokens"]
    TOKENIZE --> TRUNCATE["Truncation<br/>trim_text_to_tokens()"]
    TRUNCATE --> NORMALIZE["Normalization<br/>strip(), lowercase"]
    NORMALIZE --> OUTPUT["Processed Text"]
    
    subgraph "Text Processing Functions"
        TRIM["trim_text_to_tokens()<br/>max_tokens=64"]
        EMAIL["preprocess_email()<br/>max_tokens=32"]
    end
```

**Text Processing Pipeline**
Sources: [create_mimic.py:8-11](), [process_for_inversion.py:26-63]()

## Domain-Specific Dataset Examples

### Medical Data (MIMIC Dataset)

The MIMIC dataset creation demonstrates processing structured medical data with multiple categorical variables:

```mermaid
flowchart TD
    subgraph "Input CSV Files"
        NAMES["SUBJECT_ID_to_NAME.csv<br/>Patient demographics"]
        MEDCAT["SUBJECT_ID_to_MedCAT.csv<br/>Medical codes"]
        DESC["MedCAT_Descriptions.csv<br/>Code descriptions"]
        NOTES["SUBJECT_ID_to_NOTES_templates.csv<br/>Clinical notes"]
    end
    
    subgraph "Processing Steps"
        MERGE["pd.merge()<br/>Join on SUBJECT_ID"]
        GROUP["groupby('SUBJECT_ID')<br/>Aggregate codes"]
        MAP["Create Index Mappings<br/>name_to_index dictionaries"]
        SAMPLE["Sample Patients<br/>20k supervised, 20k unsupervised"]
    end
    
    subgraph "Output Mappings"
        FNAME["first_name_mapping.csv"]
        LNAME["last_name_mapping.csv"]
        FULL["full_name_mapping.csv"] 
        MED["medcat_mapping.csv"]
    end
    
    NAMES --> MERGE
    MEDCAT --> GROUP
    DESC --> MAP
    NOTES --> MERGE
    
    MERGE --> MAP
    GROUP --> MERGE
    MAP --> SAMPLE
    SAMPLE --> FNAME
    SAMPLE --> LNAME
    SAMPLE --> FULL
    SAMPLE --> MED
```

**MIMIC Dataset Processing Architecture**
Sources: [create_mimic.py:65-157]()

### Email Data (Enron Dataset)

The Enron dataset demonstrates processing unstructured communication data with pattern matching:

```mermaid
flowchart TD
    RAW["Raw Email Dataset<br/>snoop2head/enron_aeslc_emails"] --> PATTERN["Regex Pattern Matching<br/>email_structure_pattern"]
    PATTERN --> EXTRACT["Extract Email Addresses<br/>From: and To: fields"]
    EXTRACT --> FILTER["Filter @enron.com<br/>Domain-specific filtering"]
    FILTER --> DEDUPE["Deduplicate & Sort<br/>set() and sorted()"]
    DEDUPE --> MAPPING["Create email_to_index<br/>Categorical mapping"]
    MAPPING --> ONEHOT["One-Hot Encoding<br/>np.zeros() + indices"]
    ONEHOT --> UPLOAD["Push to Hub<br/>DatasetDict.push_to_hub()"]
    
    subgraph "Pattern Matching"
        REGEX["email_structure_pattern<br/>re.compile() with groups"]
        GROUPS["Named Groups<br/>(?P<from>) (?P<to>)"]
    end
    
    PATTERN --> REGEX
    REGEX --> GROUPS
```

**Enron Dataset Processing Architecture**
Sources: [create_enron.py:1-91]()

## Implementation Patterns

### Chunked Processing

For large datasets, implement chunked processing to manage memory usage:

```mermaid
flowchart LR
    LARGE["Large CSV File<br/>NOTES.csv"] --> CHUNKS["pd.read_csv()<br/>chunksize=1000"]
    CHUNKS --> PROCESS["process_chunk()<br/>Per-chunk processing"]
    PROCESS --> WRITE["Write JSONL<br/>Incremental output"]
    WRITE --> LOOP["Next Chunk"]
    LOOP --> CHUNKS
    
    subgraph "Chunk Processing"
        MERGE["Merge Operations<br/>pd.merge() per chunk"]
        TRANSFORM["Data Transformation<br/>apply() functions"]
        OUTPUT["Row Generation<br/>List comprehension"]
    end
    
    PROCESS --> MERGE
    MERGE --> TRANSFORM
    TRANSFORM --> OUTPUT
```

**Chunked Processing Pattern**
Sources: [create_mimic.py:13-63](), [create_mimic.py:118-137]()

### Categorical Data Handling

Create consistent mappings for categorical variables:

| Processing Step | Function | Purpose |
|----------------|----------|---------|
| Extract unique values | `sorted(df.column.unique())` | Consistent ordering |
| Create mappings | `{name: idx for idx, name in enumerate()}` | Index assignment |
| Save mappings | `pd.DataFrame().to_csv()` | Persistence |
| Apply mappings | `mapping.get(value, None)` | Safe lookup |

Sources: [create_mimic.py:89-107](), [create_enron.py:49-62]()

### Dataset Splitting Strategy

Implement reproducible data splits for training:

```mermaid
flowchart TD
    PATIENTS["unique_patients<br/>df.SUBJECT_ID.unique()"] --> SEED["Set Random Seed<br/>np.random.seed(42)"]
    SEED --> SHUFFLE["Shuffle Patients<br/>np.random.permutation()"]
    SHUFFLE --> SPLIT1["Supervised Split<br/>shuffled_patients[:20000]"]
    SHUFFLE --> SPLIT2["Unsupervised Split<br/>shuffled_patients[20000:40000]"]
    SHUFFLE --> SPLIT3["Evaluation Split<br/>Remaining patients"]
    
    subgraph "Split Assignment"
        CHECK["Check subject_id<br/>in supervised_patients"]
        ASSIGN["Assign split field<br/>'supervised', 'unsupervised', 'evaluation'"]
    end
    
    SPLIT1 --> CHECK
    SPLIT2 --> CHECK
    SPLIT3 --> CHECK
    CHECK --> ASSIGN
```

**Dataset Splitting Strategy**
Sources: [create_mimic.py:109-116](), [create_mimic.py:46-52]()

## Integration with Training Pipeline

### HuggingFace Dataset Format

Convert processed data to HuggingFace format for seamless integration:

```mermaid
flowchart LR
    JSONL["Processed JSONL<br/>output_dataset.jsonl"] --> LOAD["load_dataset()<br/>'json' format"]
    LOAD --> FILTER["Filter by Split<br/>lambda x: x['split'] == 'supervised'"]
    FILTER --> DICT["Create DatasetDict<br/>{'supervised': ds, 'unsupervised': ds}"]
    DICT --> SAVE["Save to Disk<br/>dataset.save_to_disk()"]
    SAVE --> STREAM["Streaming Utils<br/>load_streaming_embeddings()"]
    
    subgraph "Dataset Splits"
        SUP["Supervised Dataset"]
        UNSUP["Unsupervised Dataset"] 
        EVAL["Evaluation Dataset"]
    end
    
    FILTER --> SUP
    FILTER --> UNSUP
    FILTER --> EVAL
```

**HuggingFace Integration Pattern**
Sources: [create_mimic.py:140-157](), [create_enron.py:66-72]()

### Multi-Encoder Dataset Configuration

The processed datasets integrate with `MultiEncoderClassificationDataset` for training:

| Configuration | Purpose | Example |
|--------------|---------|---------|
| `encoders` | Encoder mapping | `{cfg.sup_emb: encoder, cfg.unsup_emb: encoder}` |
| `n_embs_per_batch` | Embeddings per batch | `2` |
| `max_length` | Token limit | `cfg.max_seq_length` |
| `return_texts` | Include raw text | `True` for evaluation |

Sources: [process_for_inversion.py:116-124]()

## Best Practices

### Text Preprocessing Guidelines

1. **Consistent truncation**: Use `trim_text_to_tokens()` with domain-appropriate limits
2. **Header removal**: Clean structured data headers (emails, documents)
3. **Special character handling**: Preserve or replace newlines consistently
4. **Domain-specific filtering**: Apply relevant filters (email domains, medical codes)

### Memory Management

1. **Chunked processing**: Process large files incrementally
2. **Streaming datasets**: Use HuggingFace streaming for large datasets
3. **Efficient storage**: Convert to appropriate data types before saving

### Reproducibility

1. **Set seeds**: Use consistent random seeds for splitting
2. **Document mappings**: Save categorical mappings for later use
3. **Version control**: Track dataset versions and processing scripts

Sources: [create_mimic.py:1-174](), [create_enron.py:1-91](), [process_for_inversion.py:1-169]()

---

# Page: Utilities and Infrastructure

# Utilities and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils/utils.py](utils/utils.py)

</details>



This section covers the supporting infrastructure and utility functions that enable the vec2vec system to operate effectively. These components handle model management, distributed training coordination, checkpointing, and various helper functions that support the core training and evaluation processes.

For information about logging and experiment tracking with WandB, see [Logging and Experiment Tracking](#6.1). For advanced visualization tools and analysis utilities, see [Advanced Tools and Visualization](#6.2).

## Model Management Infrastructure

The vec2vec system includes comprehensive utilities for loading, saving, and managing models across different scenarios including local development, distributed training, and HuggingFace Hub integration.

### Model Factory and Loading System

```mermaid
graph TB
    subgraph "Model Creation"
        FACTORY["load_n_translator()"]
        STYLE_CFG["cfg.style"]
        ENCODER_DIMS["encoder_dims"]
    end
    
    subgraph "Translator Types"
        IDENTITY["IdentityBaseline"]
        LINEAR["LinearTranslator"] 
        TRANSFORM["TransformTranslator"]
        SIMPLE["n_simple (nn.Linear)"]
        DOUBLE["n_double (Sequential)"]
        RES_MLP["res_mlp (MLPWithResidual)"]
        AE["n_ae (Autoencoder)"]
        UNET["unet (UNetTransform)"]
        UNET1D["unet1d (UNet1dTransform)"]
    end
    
    subgraph "External Loading"
        HF_LOAD["load_translator_from_hf()"]
        LOCAL_DIR["Local Directory"]
        HF_HUB["HuggingFace Hub"]
        SAFETENSORS["model.safetensors"]
        CONFIG_JSON["config.json"]
    end
    
    FACTORY --> STYLE_CFG
    FACTORY --> ENCODER_DIMS
    STYLE_CFG --> IDENTITY
    STYLE_CFG --> LINEAR
    STYLE_CFG --> TRANSFORM
    TRANSFORM --> SIMPLE
    TRANSFORM --> DOUBLE
    TRANSFORM --> RES_MLP
    TRANSFORM --> AE
    TRANSFORM --> UNET
    TRANSFORM --> UNET1D
    
    HF_LOAD --> LOCAL_DIR
    HF_LOAD --> HF_HUB
    LOCAL_DIR --> SAFETENSORS
    LOCAL_DIR --> CONFIG_JSON
    HF_HUB --> SAFETENSORS
    HF_HUB --> CONFIG_JSON
```

The `load_n_translator()` function serves as the central factory for creating translator models based on configuration parameters. It supports multiple architecture styles ranging from simple identity mappings to complex UNet-based transformations.

**Key Model Types:**
- `identity`: Returns `IdentityBaseline` for pass-through translation
- `linear`: Creates `LinearTranslator` with optional normalization
- `res_mlp`: Instantiates `MLPWithResidual` with configurable depth and normalization
- `unet`/`unet1d`: Builds UNet-based transformations for more complex mappings

Sources: [utils/utils.py:21-73]()

### HuggingFace Integration

```mermaid
graph LR
    subgraph "Input Sources"
        MODEL_ID["model_id (str)"]
        LOCAL["Local Directory"]
        REMOTE["HuggingFace Hub"]
    end
    
    subgraph "File Downloads"
        HF_DOWNLOAD["hf_hub_download()"]
        MODEL_FILE["model.safetensors"]
        CONFIG_FILE["config.json"]
    end
    
    subgraph "Loading Process"
        LOAD_FILE["load_file()"]
        JSON_LOAD["json.load()"]
        STATE_DICT["state_dict"]
        CFG_NAMESPACE["SimpleNamespace(cfg)"]
    end
    
    subgraph "Model Reconstruction"
        FACTORY_CALL["load_n_translator()"]
        LOAD_STATE["translator.load_state_dict()"]
        TRANSLATOR["Loaded Translator"]
    end
    
    MODEL_ID --> LOCAL
    MODEL_ID --> REMOTE
    LOCAL --> MODEL_FILE
    LOCAL --> CONFIG_FILE
    REMOTE --> HF_DOWNLOAD
    HF_DOWNLOAD --> MODEL_FILE
    HF_DOWNLOAD --> CONFIG_FILE
    
    MODEL_FILE --> LOAD_FILE
    CONFIG_FILE --> JSON_LOAD
    LOAD_FILE --> STATE_DICT
    JSON_LOAD --> CFG_NAMESPACE
    
    CFG_NAMESPACE --> FACTORY_CALL
    STATE_DICT --> LOAD_STATE
    FACTORY_CALL --> LOAD_STATE
    LOAD_STATE --> TRANSLATOR
```

The `load_translator_from_hf()` function provides seamless loading of pre-trained translators from either local directories or the HuggingFace Hub, automatically handling model weights and configuration reconstruction.

Sources: [utils/utils.py:126-146]()

## Training Infrastructure

### Distributed Training Utilities

The system includes utilities for detecting and managing distributed training environments:

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `get_world_size()` | Determines number of distributed processes | Uses `torch.distributed.get_world_size()` with fallback to 1 |
| `get_num_proc()` | Calculates optimal number of CPU processes | Considers GPU count and CPU affinity scheduling |

```mermaid
graph TB
    subgraph "Environment Detection"
        WORLD_SIZE["get_world_size()"]
        NUM_PROC["get_num_proc()"]
        CUDA_COUNT["torch.cuda.device_count()"]
        SCHED_AFFINITY["os.sched_getaffinity()"]
        CPU_COUNT["multiprocessing.cpu_count()"]
    end
    
    subgraph "Distributed Context"
        TORCH_DIST["torch.distributed"]
        RUNTIME_ERR["RuntimeError"]
        VALUE_ERR["ValueError"]
        FALLBACK["world_size = 1"]
    end
    
    subgraph "CPU Optimization"
        UNIX_PATH["Unix Platforms"]
        GENERIC_PATH["Other Platforms"]
        FINAL_COUNT["cpu_count // world_size"]
    end
    
    WORLD_SIZE --> TORCH_DIST
    TORCH_DIST --> RUNTIME_ERR
    TORCH_DIST --> VALUE_ERR
    RUNTIME_ERR --> FALLBACK
    VALUE_ERR --> FALLBACK
    
    NUM_PROC --> CUDA_COUNT
    NUM_PROC --> SCHED_AFFINITY
    NUM_PROC --> CPU_COUNT
    SCHED_AFFINITY --> UNIX_PATH
    CPU_COUNT --> GENERIC_PATH
    UNIX_PATH --> FINAL_COUNT
    GENERIC_PATH --> FINAL_COUNT
```

Sources: [utils/utils.py:110-124]()

### Training Stability and Checkpointing

```mermaid
graph LR
    subgraph "Stability Monitoring"
        LOSS_TENSOR["loss: torch.Tensor"]
        NAN_CHECK["torch.isnan(loss).any()"]
        EXIT_NAN["exit_on_nan()"]
        SYSTEM_EXIT["exit(1)"]
    end
    
    subgraph "Model Checkpointing"
        SAVE_FUNC["save_everything()"]
        TRANSLATOR_STATE["translator.state_dict()"]
        OPT_STATE["opt.state_dict()"]
        GAN_STATES["gan.discriminator.state_dict()"]
        CONFIG_SAVE["config.json"]
    end
    
    subgraph "Saved Files"
        MODEL_PT["model.pt"]
        OPT_PT["opt.pt"]
        GAN_PT["gan_i.pt"]
        GAN_OPT_PT["gan_opt_i.pt"]
        CONFIG_JSON["config.json"]
    end
    
    LOSS_TENSOR --> NAN_CHECK
    NAN_CHECK --> EXIT_NAN
    EXIT_NAN --> SYSTEM_EXIT
    
    SAVE_FUNC --> TRANSLATOR_STATE
    SAVE_FUNC --> OPT_STATE
    SAVE_FUNC --> GAN_STATES
    SAVE_FUNC --> CONFIG_SAVE
    
    TRANSLATOR_STATE --> MODEL_PT
    OPT_STATE --> OPT_PT
    GAN_STATES --> GAN_PT
    GAN_STATES --> GAN_OPT_PT
    CONFIG_SAVE --> CONFIG_JSON
```

The training infrastructure includes critical stability monitoring through `exit_on_nan()` which immediately terminates training if NaN losses are detected, preventing resource waste and model corruption.

The `save_everything()` function provides comprehensive checkpointing that saves:
- Translator model weights (`model.pt`)
- Optimizer state (`opt.pt`) 
- All GAN discriminator weights (`gan_i.pt`)
- GAN optimizer states (`gan_opt_i.pt`)
- Complete configuration (`config.json`)

Sources: [utils/utils.py:149-162]()

## System Utilities

### Text Inversion Integration

```mermaid
graph TB
    subgraph "Inversion Model Loading"
        GET_INVERTERS["get_inverters()"]
        EMB_FLAGS["emb_flags: list"]
        DEVICE["device='cpu'"]
    end
    
    subgraph "Model Selection"
        GTR_FLAG["'gtr'"]
        GTE_FLAG["'gte'"]
        GTR_MODEL["vec2text_gtr-base-st_inversion"]
        GTE_MODEL["jxm/gte-32-noise-0.001"]
    end
    
    subgraph "Model Loading"
        FROM_PRETRAINED["InversionModel.from_pretrained()"]
        EVAL_MODE["inversion_model.eval()"]
        TO_DEVICE["model.to(device)"]
        INVERTERS_DICT["inverters dict"]
    end
    
    GET_INVERTERS --> EMB_FLAGS
    GET_INVERTERS --> DEVICE
    EMB_FLAGS --> GTR_FLAG
    EMB_FLAGS --> GTE_FLAG
    GTR_FLAG --> GTR_MODEL
    GTE_FLAG --> GTE_MODEL
    
    GTR_MODEL --> FROM_PRETRAINED
    GTE_MODEL --> FROM_PRETRAINED
    FROM_PRETRAINED --> EVAL_MODE
    EVAL_MODE --> TO_DEVICE
    TO_DEVICE --> INVERTERS_DICT
```

The `get_inverters()` function loads pre-trained text inversion models for converting embeddings back to natural language text. This supports evaluation and interpretability by enabling reconstruction of readable text from embedding spaces.

**Supported Models:**
- GTR: `ielabgroup/vec2text_gtr-base-st_inversion`
- GTE: `jxm/gte-32-noise-0.001`

Sources: [utils/utils.py:76-90]()

### Command Line Argument Processing

The `read_args()` function provides flexible command-line argument parsing with automatic type inference:

| Input Type | Detection Method | Example |
|------------|------------------|---------|
| Integer | `int()` conversion succeeds | `--batch_size 32` |
| Float | `float()` conversion succeeds | `--learning_rate 0.001` |
| String | All other cases | `--model_name transformer` |

This utility enables dynamic configuration overrides without modifying TOML configuration files, supporting rapid experimentation and hyperparameter sweeps.

Sources: [utils/utils.py:92-107]()

## Integration with Core Systems

The utilities and infrastructure components integrate seamlessly with the core training pipeline:

- **Model Factory**: Used by training scripts to instantiate translators based on configuration
- **Distributed Utilities**: Enable multi-GPU training coordination
- **Checkpointing**: Supports training resumption and model deployment
- **Text Inversion**: Powers evaluation metrics that require text reconstruction
- **Argument Processing**: Enables flexible configuration management across different execution environments

This infrastructure layer ensures the vec2vec system can scale from single-GPU development to distributed production training while maintaining consistency and reliability.

---

# Page: Logging and Experiment Tracking

# Logging and Experiment Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train.py](train.py)
- [utils/wandb_logger.py](utils/wandb_logger.py)

</details>



This section covers the comprehensive logging and experiment tracking infrastructure in vec2vec, including WandB integration, metrics collection, and configuration management. The system provides detailed monitoring of training progress, model performance, and experimental parameters to enable reproducible research and effective debugging.

For information about evaluation metrics and visualization, see [Metrics and Visualization](#4.2). For configuration management details, see [Configuration System](#2.1).

## WandB Integration and Logger Architecture

The vec2vec system uses Weights & Biases (WandB) as its primary experiment tracking platform, wrapped in a custom `Logger` class that provides distributed training support and metric accumulation capabilities.

```mermaid
graph TB
    subgraph "Training Loop"
        TL["training_loop_"]
        METRICS["metrics dictionary"]
        LOGKV["logger.logkv()"]
        DUMP["logger.dumpkvs()"]
    end
    
    subgraph "Logger System"
        LOGGER["Logger class"]
        TRAV["TensorRunningAverages"]
        STORE["_store_sum / _store_total"]
    end
    
    subgraph "WandB Backend"
        INIT["wandb.init()"]
        LOG["wandb.log()"]
        PROJ["WandB Project"]
    end
    
    subgraph "Configuration"
        CFG["cfg.wandb_project"]
        NAME["cfg.wandb_name"]
        DUMMY["dummy mode"]
    end
    
    TL --> METRICS
    METRICS --> LOGKV
    LOGKV --> TRAV
    TRAV --> STORE
    DUMP --> LOG
    
    CFG --> LOGGER
    NAME --> LOGGER
    DUMMY --> LOGGER
    LOGGER --> INIT
    LOGGER --> TRAV
    
    INIT --> PROJ
    LOG --> PROJ
    
    style LOGGER fill:#e1f5fe
    style TRAV fill:#f3e5f5
    style LOG fill:#e8f5e8
```

**WandB Logger Flow**: This diagram shows how metrics flow from the training loop through the custom Logger to WandB, with intermediate accumulation via TensorRunningAverages.

Sources: [train.py:25](), [train.py:250-255](), [utils/wandb_logger.py:46-70]()

## Logger Implementation

The `Logger` class in [utils/wandb_logger.py]() provides a sophisticated wrapper around WandB with support for metric accumulation and distributed training.

### Core Logger Components

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `Logger` | Main logging interface | `logkv()`, `dumpkvs()` |
| `TensorRunningAverages` | Metric accumulation | `update()`, `get()`, `clear()` |
| WandB Integration | Experiment tracking | `wandb.init()`, `wandb.log()` |

```mermaid
graph LR
    subgraph "TensorRunningAverages"
        SUM["_store_sum[key]"]
        TOTAL["_store_total[key]"]
        UPDATE["update(key, val)"]
        GET["get(key)"]
    end
    
    subgraph "Logger"
        LOGKV["logkv(k, v)"]
        DUMP["dumpkvs(force)"]
        VALS["self.vals"]
        ENABLED["self.enabled"]
    end
    
    subgraph "WandB"
        WINIT["wandb.init()"]
        WLOG["wandb.log()"]
        DISABLED["mode='disabled'"]
    end
    
    LOGKV --> UPDATE
    UPDATE --> SUM
    UPDATE --> TOTAL
    DUMP --> GET
    GET --> WLOG
    
    VALS --> UPDATE
    ENABLED --> WINIT
    ENABLED --> WLOG
    ENABLED --> DISABLED
    
    style UPDATE fill:#e3f2fd
    style DUMP fill:#f1f8e9
    style WLOG fill:#fff3e0
```

**Logger Architecture**: This diagram shows the internal structure of the Logger system with metric accumulation and WandB integration.

Sources: [utils/wandb_logger.py:7-44](), [utils/wandb_logger.py:46-70]()

### Metric Accumulation Strategy

The `TensorRunningAverages` class implements efficient metric accumulation:

- **Running Sums**: Maintains cumulative sums in `_store_sum`
- **Counts**: Tracks number of updates in `_store_total`  
- **Averaging**: Computes running averages during retrieval
- **Memory Management**: Supports selective and bulk clearing

Sources: [utils/wandb_logger.py:7-44]()

## Training Metrics Collection

The training loop logs comprehensive metrics covering all aspects of model performance and training dynamics.

### Primary Metric Categories

```mermaid
graph TB
    subgraph "Loss Components"
        DISC["disc_loss, sup_disc_loss"]
        GEN["gen_loss, sup_gen_loss"]
        REC["rec_loss, reverse_rec_loss"]
        VSP["vsp_loss, cc_vsp_loss"]
        LATENT["latent_disc_loss, latent_gen_loss"]
        SIM["similarity_disc_loss, similarity_gen_loss"]
    end
    
    subgraph "Training Dynamics"
        GRAD["grad_norm_generator"]
        GRADDISC["grad_norm_discriminator"]
        LR["learning_rate"]
        ACC["disc_acc_real, disc_acc_fake"]
    end
    
    subgraph "Regularization"
        R1["disc_r1_penalty"]
        R1SUP["sup_disc_r1_penalty"]
        R1LAT["latent_disc_r1_penalty"]
        R1SIM["similarity_r1_penalty"]
    end
    
    subgraph "Consistency Losses"
        CC["cc_rec_loss, cc_trans_loss"]
        CCVSP["cc_vsp_loss"]
    end
    
    subgraph "Logger Output"
        METRICS["metrics dictionary"]
        LOGKV["logger.logkv()"]
        WANDB["WandB Dashboard"]
    end
    
    DISC --> METRICS
    GEN --> METRICS
    REC --> METRICS
    VSP --> METRICS
    LATENT --> METRICS
    SIM --> METRICS
    
    GRAD --> METRICS
    GRADDISC --> METRICS
    LR --> METRICS
    ACC --> METRICS
    
    R1 --> METRICS
    R1SUP --> METRICS
    R1LAT --> METRICS
    R1SIM --> METRICS
    
    CC --> METRICS
    CCVSP --> METRICS
    
    METRICS --> LOGKV
    LOGKV --> WANDB
    
    style METRICS fill:#e8f5e8
    style WANDB fill:#fff3e0
```

**Training Metrics Flow**: This diagram shows how different categories of training metrics are collected and logged to WandB.

Sources: [train.py:168-210](), [train.py:207-209]()

### Detailed Metrics Logging

The training loop at [train.py:168-210]() constructs a comprehensive metrics dictionary including:

**Discriminator Metrics**:
- `disc_loss`, `sup_disc_loss`, `latent_disc_loss`, `similarity_disc_loss`
- `disc_r1_penalty`, `sup_disc_r1_penalty`, `latent_disc_r1_penalty`, `similarity_r1_penalty`
- `disc_acc_real`, `disc_acc_fake`, `gen_acc` for each discriminator type

**Generator Metrics**:
- `gen_loss`, `sup_gen_loss`, `latent_gen_loss`, `similarity_gen_loss`
- `rec_loss`, `reverse_rec_loss` for reconstruction losses
- `vsp_loss`, `cc_vsp_loss` for Vector Space Projection losses

**Training Dynamics**:
- `grad_norm_generator`, `grad_norm_discriminator` and variants
- `learning_rate` from optimizer state
- `loss` for total combined loss

Sources: [train.py:168-210]()

## Validation and Evaluation Logging

During validation phases, the system logs comprehensive evaluation metrics through the `eval_loop_` function.

### Validation Metrics Structure

The validation logging at [train.py:525-549]() processes evaluation results into structured metrics:

**Reconstruction Metrics**: `val/rec_{flag}_cos` for cosine similarity
**Translation Metrics**: `val/{source_flag}_{target_flag}_{metric}` for cross-space translations  
**Visualization**: `val/heatmap` images and `val/top_rank` metrics

The system uses `wandb.Image()` for heatmap visualizations and aggregates top-k performance metrics for early stopping decisions.

Sources: [train.py:525-549](), [train.py:541-548]()

## Configuration and Model Persistence

### Configuration Logging

The system saves experimental configurations in multiple formats:

**TOML Configuration**: Complete configuration saved at [train.py:212-213]() and [train.py:587-588]()
**WandB Config**: Configuration passed to Logger initialization at [train.py:250-255]()
**Model Parameters**: Automatic tracking of model size at [train.py:288-291]()

### Model Saving Integration

The logging system coordinates with model saving through the `save_everything()` function, ensuring configuration and model state are preserved together for reproducible experiments.

Sources: [train.py:212-214](), [train.py:587-588](), [train.py:559]()

## Distributed Training Support

The Logger class provides distributed training compatibility through rank-based filtering:

- **Rank Detection**: Uses `get_rank()` from `utils.dist` to identify the main process
- **Single Writer**: Only rank 0 writes to WandB to avoid duplicate logs
- **Dummy Mode**: Non-main processes use dummy logging to maintain interface compatibility

This ensures clean experiment tracking in multi-GPU training scenarios without coordination overhead.

Sources: [utils/wandb_logger.py:49](), [utils/wandb_logger.py:5]()

---

# Page: Advanced Tools and Visualization

# Advanced Tools and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [make_gif.py](make_gif.py)
- [universal2.png](universal2.png)

</details>



This page covers specialized visualization tools and utilities beyond the core evaluation metrics. These tools help create animated visualizations of training progress and provide advanced analysis capabilities for understanding model behavior over time.

For basic evaluation metrics and static visualizations, see [Metrics and Visualization](#4.2). For logging and experiment tracking fundamentals, see [Logging and Experiment Tracking](#6.1).

## GIF Creation and Animation Tools

The vec2vec framework provides automated tools for creating animated visualizations of training progress through the `make_gif.py` utility. This tool downloads visualization artifacts from WandB runs and combines them into animated GIFs and MP4 videos.

### Image Processing Pipeline

```mermaid
flowchart TD
    WB["WandB Run Files"] --> DL["download_files()"]
    DL --> FLT["Filter by Extension"]
    FLT --> GRP["Group by Key Pattern"]
    GRP --> SORT["Sort by Step Number"]
    SORT --> LOAD["PIL Image.open()"]
    LOAD --> CHK["Check Size > 1024px?"]
    CHK -->|Yes| RSZ["Resize with BICUBIC"]
    CHK -->|No| ALPHA["Check RGBA Mode?"]
    RSZ --> ALPHA
    ALPHA -->|Yes| BG["Add White Background"]
    ALPHA -->|No| GIF["Create GIF"]
    BG --> GIF
    GIF --> MP4["Convert to MP4 via ffmpeg"]
    
    subgraph "File Organization"
        KEYS["Extract Keys from Filenames"]
        PATTERN["Pattern: {key}_*_step.png"]
    end
    
    FLT --> KEYS
    KEYS --> PATTERN
    PATTERN --> GRP
```

The `images_to_gif` function [make_gif.py:16-36]() handles the core image processing workflow:

| Processing Step | Implementation | Purpose |
|-----------------|----------------|---------|
| Sorting | `sort(key=lambda x: int(x.name.split('_')[-2]))` | Order frames by training step |
| Size Check | `max_x = 1024` threshold | RAM optimization for Colab |
| Transparency | RGBA → RGB conversion with white background | GIF compatibility |
| Compression | `convert('P', palette=Image.ADAPTIVE)` | File size optimization |

Sources: [make_gif.py:16-36]()

### WandB Integration Workflow

```mermaid
flowchart LR
    API["wandb.Api()"] --> RUN["api.run(RUN_PATH)"]
    RUN --> FILES["run.files()"]
    FILES --> FILTER["Filter .png Files"]
    FILTER --> EXTRACT["Extract Key Patterns"]
    
    subgraph "Download Process"
        CHECK["Path.is_file() Check"]
        MATCH["Filename Match Check"]
        DOWNLOAD["file.download()"]
    end
    
    EXTRACT --> CHECK
    CHECK --> MATCH
    MATCH --> DOWNLOAD
    
    subgraph "Pattern Matching"
        KEYS["set([Path(fname).stem.split('_')[0]])"]
        FNMATCH["fnmatch.filter(filenames, f'{key}*{extension}')"]
    end
    
    FILES --> KEYS
    KEYS --> FNMATCH
    FNMATCH --> DOWNLOAD
```

The `download_files` function [make_gif.py:44-53]() manages selective file downloading from WandB:

```python
# Key extraction pattern used in make_gif.py
keys = set([Path(fname).stem.split('_')[0] for fname in all_filenames])
```

Sources: [make_gif.py:44-53](), [make_gif.py:55-73]()

## Command Line Interface

The `make_gif.py` script accepts command line arguments for customization:

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `RUN_PATH` | string | `'jack-morris/unsupervised_disc/10smnre6'` | WandB run identifier |
| `DURATION` | int | `50` | Frame duration in milliseconds |
| `SOFTMAX` | bool | `False` | Include softmax visualizations |

Usage pattern:
```bash
python make_gif.py <run_path> <duration> <softmax_flag>
```

The script supports both regular and softmax visualization modes through the `softmax` parameter in `make_and_display_gifs` [make_gif.py:67-71]().

Sources: [make_gif.py:75-82]()

## File Organization and Naming Conventions

### Directory Structure

```mermaid
graph TD
    ROOT["Project Root"] --> MEDIA["./media/images/val/"]
    ROOT --> RESULTS["./results/"]
    
    MEDIA --> PNG["*.png files"]
    RESULTS --> GIF["*.gif files"]
    RESULTS --> MP4["*.mp4 files"]
    
    subgraph "Naming Pattern"
        PATTERN["{key}_{type}_{step}.png"]
        EXAMPLE["tsne_heatmap_1000.png"]
    end
    
    PNG --> PATTERN
    PATTERN --> EXAMPLE
```

The system expects visualization files to follow the naming pattern `{key}_{descriptor}_{step}.png` where:
- `key`: Visualization type identifier (e.g., "tsne", "heatmap")
- `descriptor`: Additional information (e.g., "softmax")
- `step`: Training step number for chronological ordering

Sources: [make_gif.py:18](), [make_gif.py:58](), [make_gif.py:66-72]()

## Video Format Conversion

The tool automatically converts GIFs to MP4 format using `ffmpeg` for better compression and compatibility:

```bash
ffmpeg -loglevel error -i results/{fname}.gif -vcodec libx264 -crf 25 -pix_fmt yuv420p results/{fname}.mp4
```

Key `ffmpeg` parameters:
- `-vcodec libx264`: H.264 encoding for broad compatibility
- `-crf 25`: Constant Rate Factor for quality/size balance
- `-pix_fmt yuv420p`: Pixel format for universal playback support

The conversion includes error handling to detect failed MP4 creation [make_gif.py:41-42]().

Sources: [make_gif.py:38-42]()

## Integration with Evaluation Pipeline

```mermaid
flowchart TD
    EVAL["eval_loop_ Functions"] --> SAVE["Save Visualization Images"]
    SAVE --> WB["Upload to WandB"]
    WB --> MAKEGIF["make_gif.py"]
    MAKEGIF --> DL["Download Images"]
    DL --> PROCESS["Process & Animate"]
    PROCESS --> OUTPUT["GIF + MP4 Output"]
    
    subgraph "Image Types"
        TSNE["TSNE Plots"]
        HEAT["Heatmaps"]
        SOFT["Softmax Visualizations"]
    end
    
    EVAL --> TSNE
    EVAL --> HEAT
    EVAL --> SOFT
```

This workflow connects the evaluation system's static visualizations with the animation tools, enabling users to observe training dynamics through animated sequences of evaluation plots.

Sources: [make_gif.py:55-73]()

---

# Page: Advanced Usage and Examples

# Advanced Usage and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/ot.toml](configs/ot.toml)
- [configs/unsup_new.toml](configs/unsup_new.toml)
- [ot_baseline.py](ot_baseline.py)
- [universal.py](universal.py)

</details>



This page covers advanced use cases, specialized applications, and alternative approaches within the vec2vec framework. It demonstrates visualization techniques for understanding embedding translations, optimal transport baselines as alternatives to adversarial training, and advanced configuration patterns for specialized scenarios.

For basic training workflows, see [Core Training System](#2). For standard evaluation procedures, see [Evaluation System](#4).

## Advanced Visualization and Analysis

The vec2vec framework includes sophisticated visualization tools for understanding how embedding translations work internally. The `universal.py` script provides deep insights into the translation process by visualizing both input embeddings and their intermediate latent representations.

### Universal Embedding Visualization

The universal visualization system creates side-by-side t-SNE plots comparing input embeddings with their learned latent representations. This helps understand how the translator aligns different embedding spaces.

```mermaid
graph TB
    subgraph "Visualization Pipeline"
        CONFIG["config.toml"] --> LOAD["load_streaming_embeddings"]
        LOAD --> ENCS["Load Encoders<br/>sup_encs + unsup_enc"]
        ENCS --> TRANS["Load Trained Translator<br/>model.pt"]
        TRANS --> EVAL["Create Evaluation Dataset<br/>MultiencoderTokenizedDataset"]
        
        EVAL --> PROCESS["process_batch"]
        PROCESS --> FORWARD["translator(ins, include_reps=True)"]
        FORWARD --> EXTRACT["Extract Representations<br/>reps[sup_emb], reps[unsup_emb]"]
        
        EXTRACT --> TSNE1["t-SNE Input Embeddings<br/>ins[sup_emb] + ins[unsup_emb]"]
        EXTRACT --> TSNE2["t-SNE Latent Representations<br/>reps[sup_emb] + reps[unsup_emb]"]
        
        TSNE1 --> PLOT1["Left Subplot<br/>Input Space Alignment"]
        TSNE2 --> PLOT2["Right Subplot<br/>Latent Space Alignment"]
        
        PLOT1 --> OUTPUT["universal_{unsup_emb}_{sup_emb}.png"]
        PLOT2 --> OUTPUT
    end
    
    subgraph "Analysis Metrics"
        COSINE1["Cosine Similarity<br/>Input Embeddings"]
        COSINE2["Cosine Similarity<br/>Latent Representations"]
    end
    
    PROCESS --> COSINE1
    EXTRACT --> COSINE2
```

**Key Components:**

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `load_streaming_embeddings` | Load evaluation dataset | [universal.py:44]() |
| `MultiencoderTokenizedDataset` | Multi-encoder data processing | [universal.py:81-88]() |
| `translator(include_reps=True)` | Extract latent representations | [universal.py:117]() |
| `TSNE` | Dimensionality reduction for visualization | [universal.py:134-167]() |

The visualization reveals how the translator transforms the embedding spaces. Connected points show paired samples, with gray lines indicating the correspondence between input and latent spaces.

**Sources:** [universal.py:1-204](), [utils/streaming_utils.py](), [utils/collate.py]()

## Optimal Transport Baseline Methods

The framework includes a comprehensive optimal transport baseline system that provides non-adversarial alternatives to GAN-based translation. The `ot_baseline.py` script implements multiple optimal transport methods for embedding alignment.

### Optimal Transport Pipeline

```mermaid
graph TB
    subgraph "OT Methods Configuration"
        DIMS["Check Embedding Dimensions<br/>dA == dB?"]
        EQUAL["Equal Dimensions"] --> METHODS1["hungarian<br/>emd<br/>emd-hungarian<br/>sinkhorn<br/>sinkhorn-hungarian<br/>gromov-wasserstein"]
        UNEQUAL["Unequal Dimensions"] --> METHODS2["gromov-wasserstein"]
    end
    
    subgraph "Transport Computation"
        BATCH["Process Batch<br/>ins[sup_emb], ins[unsup_emb]"]
        BATCH --> COST["Compute Cost Matrix<br/>cdist(A, B, p=2)"]
        COST --> OT_METHOD["Apply OT Method"]
        
        OT_METHOD --> HUNGARIAN["Hungarian Algorithm<br/>linear_sum_assignment"]
        OT_METHOD --> EMD["Earth Mover's Distance<br/>ot.emd"]
        OT_METHOD --> SINKHORN["Sinkhorn Algorithm<br/>ot.sinkhorn"]
        OT_METHOD --> GROMOV["Gromov-Wasserstein<br/>ot.gromov.gromov_wasserstein"]
    end
    
    subgraph "Evaluation Metrics"
        HUNGARIAN --> ACC["Accuracy Computation"]
        EMD --> ACC
        SINKHORN --> ACC
        GROMOV --> ACC
        
        ACC --> RANK["Ranking Statistics<br/>Mean Rank, Variance"]
        RANK --> RESULTS["Save Results<br/>ot_results/{dataset}_{sup}_{unsup}.json"]
    end
    
    DIMS --> EQUAL
    DIMS --> UNEQUAL
```

**Transport Method Implementations:**

| Method | Use Case | Cost Function | Implementation |
|--------|----------|---------------|----------------|
| `hungarian` | Fast assignment | Euclidean distance | [ot_baseline.py:47-48]() |
| `emd` | Exact optimal transport | Euclidean distance | [ot_baseline.py:49-52]() |
| `sinkhorn` | Regularized transport | Euclidean distance + entropy | [ot_baseline.py:56-59]() |
| `gromov-wasserstein` | Structure-preserving | Intra-space distances | [ot_baseline.py:30-39]() |

### Optimal Transport Configuration

The optimal transport baseline uses specialized configuration patterns optimized for transport computation:

```mermaid
graph LR
    subgraph "OT Configuration"
        TOML["ot.toml"]
        PARAMS["Key Parameters<br/>num_points: 1000000<br/>val_size: 65536<br/>val_bs: 8192<br/>sinkhorn_reg: 1e-1"]
    end
    
    subgraph "Method Selection Logic"
        DIM_CHECK["Dimension Check<br/>dA == dB"]
        FULL_METHODS["All Methods Available"]
        GROMOV_ONLY["Gromov-Wasserstein Only"]
    end
    
    subgraph "Results Storage"
        JSON_OUT["JSON Results<br/>acc, rank, variance"]
        STATS["Statistical Measures<br/>Standard Error"]
    end
    
    TOML --> PARAMS
    PARAMS --> DIM_CHECK
    DIM_CHECK --> FULL_METHODS
    DIM_CHECK --> GROMOV_ONLY
    FULL_METHODS --> JSON_OUT
    GROMOV_ONLY --> JSON_OUT
    JSON_OUT --> STATS
```

**Sources:** [ot_baseline.py:1-228](), [configs/ot.toml:1-12]()

## Advanced Configuration Patterns

### Unsupervised Translation Configuration

The framework supports sophisticated unsupervised translation configurations with fine-grained control over training dynamics:

| Configuration Section | Purpose | Key Parameters |
|----------------------|---------|----------------|
| `[translator]` | Model architecture | `style='res_mlp'`, `transform_depth=6`, `d_transform=1024` |
| `[discriminator]` | Adversarial training | `gan_style="least_squares"`, `disc_depth=6`, `use_residual=true` |
| `[train]` | Loss weighting | `loss_coefficient_cc_trans=10.0`, `loss_coefficient_vsp=1.0` |
| `[gan]` | GAN-specific settings | `loss_coefficient_latent_gen=10.0`, `smooth=0.9` |

### Multi-Encoder Processing Configuration

```mermaid
graph TB
    subgraph "Configuration Hierarchy"
        BASE["Base Config<br/>unsup_new.toml"]
        OVERRIDE["CLI Overrides<br/>read_args(argv)"]
        MERGED["Merged Configuration<br/>SimpleNamespace"]
    end
    
    subgraph "Multi-Encoder Setup"
        SUP_ENC["sup_encs[cfg.sup_emb]"]
        UNSUP_ENC["unsup_enc[cfg.unsup_emb]"]
        DIMS["encoder_dims calculation"]
        TRANSLATOR["translator.add_encoders()"]
    end
    
    subgraph "Dataset Configuration"
        DATASET["MultiencoderTokenizedDataset"]
        PARAMS["n_embs_per_batch=2<br/>batch_size=cfg.val_bs<br/>max_length=cfg.max_seq_length"]
        COLLATOR["TokenizedCollator"]
    end
    
    BASE --> MERGED
    OVERRIDE --> MERGED
    MERGED --> SUP_ENC
    MERGED --> UNSUP_ENC
    SUP_ENC --> DIMS
    UNSUP_ENC --> DIMS
    DIMS --> TRANSLATOR
    
    MERGED --> DATASET
    DATASET --> PARAMS
    DATASET --> COLLATOR
```

**Sources:** [universal.py:25-66](), [configs/unsup_new.toml:1-73]()

## Specialized Use Cases

### Cross-Space Similarity Analysis

The universal visualization system computes cross-space similarity metrics to quantify alignment quality:

```python
# Cosine similarity in latent space
latent_similarity = torch.nn.functional.cosine_similarity(
    reps[cfg.sup_emb], 
    reps[cfg.unsup_emb]
).mean()

# Cosine similarity in input space
input_similarity = torch.nn.functional.cosine_similarity(
    ins[cfg.sup_emb], 
    ins[cfg.unsup_emb]
).mean()
```

This analysis helps determine how well the translator preserves semantic relationships across embedding spaces.

### Optimal Transport Ranking Analysis

The optimal transport baseline provides detailed ranking statistics for understanding alignment quality:

```mermaid
graph LR
    subgraph "Ranking Computation"
        COUPLING["Transport Coupling P"]
        SORT["np.argsort(-P[i])"]
        RANK["Rank Calculation<br/>np.where(order == i)[0][0] + 1"]
        STATS["Mean Rank, Variance"]
    end
    
    subgraph "Aggregation"
        BATCH_STATS["Per-Batch Statistics"]
        GLOBAL_STATS["Global Aggregation"]
        SE["Standard Error<br/>sqrt(var) / sqrt(n)"]
    end
    
    COUPLING --> SORT
    SORT --> RANK
    RANK --> STATS
    STATS --> BATCH_STATS
    BATCH_STATS --> GLOBAL_STATS
    GLOBAL_STATS --> SE
```

**Sources:** [ot_baseline.py:72-82](), [ot_baseline.py:201-216]()

## Integration with Main Training Pipeline

These advanced tools integrate seamlessly with the main vec2vec training system:

- **Universal visualization** requires a trained translator model from the main training pipeline
- **Optimal transport baselines** use the same data loading and encoder systems as GAN training
- **Configuration patterns** extend the base TOML configuration system used throughout the framework

The tools provide complementary perspectives on embedding translation quality and can be used together for comprehensive analysis of translation performance.

**Sources:** [universal.py:101-104](), [ot_baseline.py:126-156](), [utils/collate.py](), [utils/model_utils.py]()

---

# Page: Optimal Transport Baseline

# Optimal Transport Baseline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/ot.toml](configs/ot.toml)
- [ot_baseline.py](ot_baseline.py)

</details>



This document covers the optimal transport baseline implementation, which provides an alternative to GAN-based embedding translation using classical optimal transport methods. The optimal transport baseline serves as a benchmark for comparing against the adversarial training approaches described in the [Core Training System](#2).

For information about the main GAN-based translation system, see [Core Training System](#2). For general evaluation methods, see [Evaluation System](#4).

## Purpose and Scope

The optimal transport baseline implements classical optimal transport algorithms to align embeddings between different encoding spaces without requiring neural network training. This approach provides a theoretical foundation and performance benchmark for evaluating the more complex GAN-based translation methods used in the main system.

The baseline supports multiple optimal transport variants including Hungarian algorithm, Earth Mover's Distance (EMD), Sinkhorn regularized transport, and Gromov-Wasserstein optimal transport for handling embeddings with different dimensionalities.

## System Overview

**Optimal Transport Pipeline Architecture**
```mermaid
flowchart TD
    CONFIG["ot.toml Config"] --> LOADER["load_streaming_embeddings()"]
    LOADER --> DATASET["MultiencoderTokenizedDataset"]
    
    DATASET --> SUP_ENC["Supervised Encoder"]
    DATASET --> UNSUP_ENC["Unsupervised Encoder"]
    
    SUP_ENC --> SUP_EMB["Supervised Embeddings A"]
    UNSUP_ENC --> UNSUP_EMB["Unsupervised Embeddings B"]
    
    SUP_EMB --> OT_COMP["compute_plan_and_match()"]
    UNSUP_EMB --> OT_COMP
    
    OT_COMP --> METHODS{{"Method Selection"}}
    
    METHODS --> HUNGARIAN["Hungarian Algorithm"]
    METHODS --> EMD["Earth Mover's Distance"]
    METHODS --> SINKHORN["Sinkhorn Regularized"]
    METHODS --> GROMOV["Gromov-Wasserstein"]
    
    HUNGARIAN --> RESULTS["Accuracy & Rank Metrics"]
    EMD --> RESULTS
    SINKHORN --> RESULTS
    GROMOV --> RESULTS
    
    RESULTS --> JSON["JSON Results Output"]
```

Sources: [ot_baseline.py:84-228](), [configs/ot.toml:1-12]()

## Core Implementation

The optimal transport baseline is implemented in a single script that orchestrates the entire pipeline from data loading to results computation.

### Main Components

| Component | Purpose | Location |
|-----------|---------|----------|
| `compute_plan_and_match()` | Core optimal transport computation | [ot_baseline.py:24-82]() |
| `main()` | Pipeline orchestration and configuration | [ot_baseline.py:84-228]() |
| Configuration | Experimental parameters and settings | [configs/ot.toml:1-12]() |

### Data Processing Pipeline

The system follows a similar data processing approach to the main training system but adapted for optimal transport evaluation:

1. **Dataset Loading**: Uses `load_streaming_embeddings()` to load datasets like NQ, FineWeb, or custom datasets [ot_baseline.py:115-124]()
2. **Encoder Setup**: Loads both supervised and unsupervised encoders using `load_encoder()` [ot_baseline.py:126-134]()
3. **Batch Processing**: Creates `MultiencoderTokenizedDataset` for handling multiple encoders simultaneously [ot_baseline.py:137-155]()

Sources: [ot_baseline.py:107-156]()

## Optimal Transport Methods

**Available Optimal Transport Algorithms**
```mermaid
graph TB
    INPUT_A["Embeddings A (Supervised)"] --> COST_MATRIX["Cost Matrix Computation"]
    INPUT_B["Embeddings B (Unsupervised)"] --> COST_MATRIX
    
    COST_MATRIX --> CONDITION{{"Same Dimensionality?"}}
    
    CONDITION -->|Yes| EUCLIDEAN["Euclidean Distance Matrix M"]
    CONDITION -->|No| GROMOV_COST["Gromov-Wasserstein Cost Matrices C1, C2"]
    
    EUCLIDEAN --> HUNGARIAN_ALG["Hungarian Algorithm linear_sum_assignment()"]
    EUCLIDEAN --> EMD_ALG["EMD ot.emd()"]
    EUCLIDEAN --> SINKHORN_ALG["Sinkhorn ot.sinkhorn()"]
    
    GROMOV_COST --> GROMOV_ALG["Gromov-Wasserstein ot.gromov.gromov_wasserstein()"]
    
    HUNGARIAN_ALG --> MATCHING["Optimal Matching"]
    EMD_ALG --> COUPLING["Transport Plan P"]
    SINKHORN_ALG --> COUPLING
    GROMOV_ALG --> COUPLING
    
    MATCHING --> METRICS["Accuracy, Mean Rank, Rank Variance"]
    COUPLING --> METRICS
```

Sources: [ot_baseline.py:24-82]()

### Method Selection Logic

The system automatically selects appropriate methods based on embedding dimensionality:

- **Same Dimensionality** (`dA == dB`): All methods available [ot_baseline.py:172-180]()
  - `hungarian`: Hungarian algorithm for exact assignment
  - `emd`: Earth Mover's Distance with exact transport
  - `emd-hungarian`: EMD followed by Hungarian assignment
  - `sinkhorn`: Sinkhorn regularized optimal transport
  - `sinkhorn-hungarian`: Sinkhorn followed by Hungarian assignment
  - `gromov-wasserstein`: Gromov-Wasserstein for geometric structure preservation

- **Different Dimensionality** (`dA != dB`): Only Gromov-Wasserstein [ot_baseline.py:181-182]()

### Algorithm Implementations

#### Hungarian Algorithm
The Hungarian algorithm provides exact solutions for the assignment problem using `scipy.optimize.linear_sum_assignment`:

```python
row_ind, col_ind = linear_sum_assignment(M)
```

#### Earth Mover's Distance (EMD)
Uses the POT library's `ot.emd()` function to compute exact optimal transport:

```python
P = ot.emd(a, b, M)
```

#### Sinkhorn Regularized Transport
Applies entropy regularization for computational efficiency:

```python
P = ot.sinkhorn(a, b, M, reg=sinkhorn_reg)
```

#### Gromov-Wasserstein
Handles embeddings with different dimensionalities by comparing geometric structures:

```python
P = ot.gromov.gromov_wasserstein(C1, C2, a, b, loss_fun='square_loss')
```

Sources: [ot_baseline.py:30-64]()

## Configuration and Usage

### Configuration Parameters

The optimal transport baseline uses a dedicated configuration file `configs/ot.toml`:

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `seed` | Random seed for reproducibility | 5 |
| `dataset` | Dataset selection (nq, tweets, mimic_templates) | "nq" |
| `val_size` | Validation set size | 65536 |
| `val_bs` | Validation batch size | 8192 |
| `num_points` | Number of points for computation | 1000000 |
| `normalize_embeddings` | Whether to normalize embeddings | true |
| `max_seq_length` | Maximum sequence length | 64 |

Additional runtime parameters can be specified via command line arguments:
- `sup_emb`: Supervised encoder identifier
- `unsup_emb`: Unsupervised encoder identifier  
- `sinkhorn_reg`: Regularization parameter for Sinkhorn algorithm

Sources: [configs/ot.toml:1-12](), [ot_baseline.py:86-88]()

### Running the Baseline

Execute the optimal transport baseline with:

```bash
python ot_baseline.py ot sup_emb=gtr-base unsup_emb=gte-base
```

The system will:
1. Load the specified encoders
2. Process the validation dataset
3. Run all applicable optimal transport methods
4. Save results to `ot_results/{dataset}_{sup_emb}_{unsup_emb}.json`

Sources: [ot_baseline.py:219-225]()

## Evaluation Metrics

The optimal transport baseline computes three key metrics for each method:

### Accuracy Metric
Measures the percentage of correct 1-to-1 assignments:
```python
acc = (pred == np.arange(n)).mean()
```

### Ranking Metrics
For methods that produce transport plans (coupling matrices), additional ranking statistics are computed:

- **Mean Rank**: Average rank of the true correspondence in the transport plan
- **Rank Variance**: Variance in ranking positions
- **Standard Error**: Statistical significance measure

The ranking computation finds the position of the true correspondence in the sorted transport plan:
```python
for i in range(n):
    order = np.argsort(-P[i])
    rank = np.where(order == i)[0][0] + 1
    ranks.append(rank)
```

Sources: [ot_baseline.py:66-81](), [ot_baseline.py:201-216]()

## Integration with Main System

While the optimal transport baseline operates independently, it shares several components with the main vec2vec system:

- **Data Loading**: Uses the same `load_streaming_embeddings()` function
- **Encoder Management**: Leverages `load_encoder()` utility for consistent model loading
- **Multi-encoder Processing**: Employs `MultiencoderTokenizedDataset` for handling multiple encoders
- **Configuration System**: Follows similar TOML-based configuration patterns

This integration ensures that optimal transport results are directly comparable with GAN-based translation performance on identical datasets and encoder combinations.

Sources: [ot_baseline.py:15-21](), [ot_baseline.py:126-156]()

---

# Page: Environment Setup and Project Structure

# Environment Setup and Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [environment.yml](environment.yml)
- [process_for_inversion.py](process_for_inversion.py)

</details>



This document covers the environment configuration, dependency management, and codebase organization for the vec2vec repository. It provides detailed guidance on setting up the development environment and understanding how the various components of the system are organized and interact.

For information about running experiments and training models, see [Quick Start Guide](#1.1). For details about the configuration parameters themselves, see [Configuration System](#2.1).

## Environment Setup

### Conda Environment Configuration

The vec2vec system uses a comprehensive conda environment specified in `environment.yml`. The environment is built on Python 3.11 and includes all necessary dependencies for machine learning, data processing, and visualization.

```mermaid
graph TB
    subgraph "Environment Setup"
        ENV["environment.yml<br/>Conda Environment Spec"]
        PYTHON["Python 3.11.4"]
        TORCH["PyTorch 2.0.1"]
        HF["HuggingFace Libraries<br/>transformers, datasets, tokenizers"]
    end
    
    subgraph "Core ML Dependencies"
        ACCEL["accelerate<br/>Distributed Training"]
        NUMPY["numpy, scipy<br/>Numerical Computing"]
        PANDAS["pandas<br/>Data Processing"]
    end
    
    subgraph "Visualization & Development"
        VIZ["matplotlib, plotly, seaborn<br/>Plotting Libraries"]
        JUPYTER["jupyter, jupyterlab<br/>Interactive Development"]
        WANDB_DEP["Dependencies for WandB logging"]
    end
    
    ENV --> PYTHON
    ENV --> TORCH
    ENV --> HF
    ENV --> ACCEL
    ENV --> NUMPY
    ENV --> PANDAS
    ENV --> VIZ
    ENV --> JUPYTER
    ENV --> WANDB_DEP
```

**Environment Setup Workflow**

| Step | Command | Purpose |
|------|---------|---------|
| 1 | `conda env create -f environment.yml` | Create the conda environment |
| 2 | `conda activate base` | Activate the environment |
| 3 | `pip install wandb` | Add experiment tracking (if needed) |
| 4 | `pip install accelerate` | Ensure distributed training support |

**Sources:** [environment.yml:1-508]()

### Key Dependencies and Their Roles

The environment includes several categories of dependencies that serve specific purposes in the vec2vec system:

| Category | Libraries | Purpose in vec2vec |
|----------|-----------|-------------------|
| **Deep Learning** | `pytorch=2.0.1`, `transformers=4.29.2` | Core model implementation and pretrained encoders |
| **Data Processing** | `datasets=2.12.0`, `pandas=1.5.3`, `numpy=1.24.3` | Loading and processing embedding datasets |
| **Distributed Training** | `accelerate` (via pip), MPI libraries | Multi-GPU and multi-node training |
| **Experiment Tracking** | WandB dependencies, `plotly=5.9.0` | Logging metrics and visualization |
| **Text Processing** | `tokenizers=0.13.2`, `nltk=3.8.1` | Tokenization and text preprocessing |
| **Scientific Computing** | `scipy=1.10.1`, `scikit-learn=1.3.0` | Mathematical operations and metrics |

**Sources:** [environment.yml:100,304,380,466,459]()

## Project Structure Overview

The vec2vec repository follows a modular structure that separates core training logic, model implementations, evaluation utilities, and configuration management.

### Directory Layout

```mermaid
graph TB
    subgraph "Core Training System"
        TRAIN["train.py<br/>Main Training Script"]
        CONFIG_DIR["configs/<br/>TOML Configuration Files"]
    end
    
    subgraph "Model Implementation"
        MODELS["models/<br/>Translator & Discriminator Classes"]
        UTILS_MODEL["utils/model_utils.py<br/>Model Loading Functions"]
    end
    
    subgraph "Data Processing"
        UTILS_STREAM["utils/streaming_utils.py<br/>Dataset Loading"]
        UTILS_COLLATE["utils/collate.py<br/>Batch Processing"]
    end
    
    subgraph "Evaluation System"
        EVAL["eval_loop_*.py<br/>Evaluation Scripts"]
        UTILS_EVAL["utils/eval_utils.py<br/>Evaluation Utilities"]
    end
    
    subgraph "Infrastructure"
        UTILS_DIST["utils/dist.py<br/>Distributed Training"]
        UTILS_UTILS["utils/utils.py<br/>General Utilities"]
    end
    
    subgraph "Generated/Ignored Files"
        CHECKPOINTS["checkpoints*/<br/>Model Checkpoints"]
        RESULTS["results*/<br/>Experiment Results"]
        WANDB["wandb/<br/>Experiment Logs"]
        EMBEDDINGS["embeddings/<br/>Cached Embeddings"]
    end
```

**Sources:** [.gitignore:1-25](), [process_for_inversion.py:14-18]()

### Key Files and Their Purposes

| File/Directory | Purpose | Key Classes/Functions |
|----------------|---------|----------------------|
| `train.py` | Main training orchestrator | Main training loop, model initialization |
| `process_for_inversion.py` | Model processing script | `preprocess_email()`, model loading workflow |
| `utils/model_utils.py` | Model loading utilities | `load_encoder()`, `get_sentence_embedding_dimension()` |
| `utils/collate.py` | Data collation | `MultiEncoderClassificationDataset`, `TokenizedCollator` |
| `utils/streaming_utils.py` | Dataset processing | `process_batch()` |
| `utils/dist.py` | Distributed training | `get_rank()` |

**Sources:** [process_for_inversion.py:16,89,114]()

## Configuration Management

The vec2vec system uses TOML files for configuration management, allowing for flexible experiment setup and reproducible runs.

### Configuration Loading Workflow

```mermaid
flowchart TD
    START["Script Start"] --> LOAD_TOML["Load TOML Config<br/>toml.load(config_path)"]
    LOAD_TOML --> READ_ARGS["Read Command Line Args<br/>read_args(argv)"]
    READ_ARGS --> MERGE["Merge Configurations<br/>SimpleNamespace(**{**cfg, **unknown_cfg})"]
    MERGE --> VALIDATE["Validate Settings<br/>Check mixed_precision, seeds"]
    VALIDATE --> SETUP["Setup Environment<br/>Seeds, Accelerator, Device"]
    
    subgraph "Configuration Sources"
        TOML_FILE["config.toml<br/>Base Configuration"]
        CMD_ARGS["Command Line<br/>Override Parameters"]
    end
    
    TOML_FILE --> LOAD_TOML
    CMD_ARGS --> READ_ARGS
```

**Configuration Processing Example:**
```python
# From process_for_inversion.py
cfg = toml.load(f'{argv[1]}/config.toml')
unknown_cfg = read_args(argv)
cfg = SimpleNamespace(**{**cfg, **unknown_cfg})
```

**Sources:** [process_for_inversion.py:69-71]()

### Environment Variable Management

The system sets specific environment variables to control behavior:

| Variable | Value | Purpose |
|----------|-------|---------|
| `TOKENIZERS_PARALLELISM` | `"0"` | Disable tokenizer parallelism to avoid conflicts |
| Mixed precision settings | `bf16`/`fp16` | Control automatic mixed precision training |

**Sources:** [process_for_inversion.py:68,73-75]()

## Development Workflow Integration

### Accelerate Integration

The system uses HuggingFace Accelerate for distributed training and mixed precision:

```mermaid
graph LR
    subgraph "Accelerate Setup"
        ACCEL_INIT["accelerator = accelerate.Accelerator()"]
        MIXED_PREC["mixed_precision configuration"]
        DISPATCH["dispatch_batches = False"]
    end
    
    subgraph "Model Preparation"
        PREP_MODEL["accelerator.prepare(translator)"]
        PREP_DATA["accelerator.prepare(dataloader)"]
    end
    
    subgraph "Training Integration"
        DEVICE["accelerator.device"]
        BACKWARD["accelerator.backward()"]
    end
    
    ACCEL_INIT --> PREP_MODEL
    ACCEL_INIT --> PREP_DATA
    MIXED_PREC --> ACCEL_INIT
    PREP_MODEL --> DEVICE
    PREP_DATA --> DEVICE
```

**Sources:** [process_for_inversion.py:83-87,142,147]()

### Reproducibility and Seeding

The system ensures reproducible experiments through comprehensive seeding:

```python
# Seeding strategy from process_for_inversion.py
random.seed(cfg.seed + get_rank())
torch.manual_seed(cfg.seed + get_rank())
np.random.seed(cfg.seed + get_rank())
torch.cuda.manual_seed(cfg.seed + get_rank())
```

**Sources:** [process_for_inversion.py:78-81]()

### Ignored Files and Development Artifacts

The `.gitignore` configuration reveals the development workflow and artifact management:

| Pattern | Purpose |
|---------|---------|
| `checkpoints*`, `final_models/` | Model weight storage |
| `wandb/`, `**results**/` | Experiment tracking and results |
| `embeddings/`, `datasets/`, `data/` | Large data files |
| `*.pkl`, `*.parquet` | Serialized data and results |
| `slurm`, `log_submitit/` | Cluster job management |

**Sources:** [.gitignore:9,12-13,17,21,23]()

This structure supports a research workflow where experiments generate large amounts of data, checkpoints, and logs that need to be managed separately from the source code repository.