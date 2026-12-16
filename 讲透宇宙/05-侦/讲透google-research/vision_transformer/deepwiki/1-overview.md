<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/vision_transformer · page 1 Overview · fetched 2026-11-24 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [vit_jax.ipynb](vit_jax.ipynb)
- [vit_jax_augreg.ipynb](vit_jax_augreg.ipynb)

</details>



This document provides a comprehensive overview of the Vision Transformer (ViT) JAX repository, which implements state-of-the-art vision models using JAX and Flax. The repository focuses on three main model architectures: Vision Transformer (ViT), MLP-Mixer, and Locked-image text Tuning (LiT). This page introduces the high-level components, architecture, and workflows of the codebase.

For detailed information about installation and setup, see [Installation](#1.1). For specific model architecture details, see [Model Architectures](#2).

## Purpose and Key Features

The Vision Transformer codebase provides:

1. Implementation of transformer-based and MLP-based architectures for computer vision
2. Pre-trained model checkpoints for various model configurations
3. Fine-tuning capabilities for custom datasets
4. Evaluation tools for measuring model performance
5. Support for different hardware accelerators (GPU/TPU)

The repository was originally designed for research purposes but offers production-ready implementations of these architectures with state-of-the-art performance on vision tasks.

Sources: [README.md:3-10](), [README.md:12-15]()

## High-Level Architecture

The repository follows a modular architecture that separates model definitions, training logic, and data processing. The following diagram illustrates the major components and their relationships:

```mermaid
graph TD
    A["User Interface"] --> B["Model System"]
    A --> C["Training System"]
    A --> D["Data Pipeline"]
    
    subgraph "User Interface"
        A1["Jupyter Notebooks"] 
        A2["Command Line Interface"]
        A3["Python API"]
    end
    
    subgraph "Model System"
        B1["Vision Transformer"]
        B2["MLP-Mixer"]
        B3["LiT"]
        B4["Model Configs"]
    end
    
    subgraph "Training System"
        C1["train_and_evaluate"]
        C2["Checkpoint Management"]
        C3["Learning Rate Scheduling"]
    end
    
    subgraph "Data Pipeline"
        D1["TFDS Loaders"]
        D2["Directory Loaders"] 
        D3["Preprocessing"]
        D4["Augmentation"]
    end
    
    E["External Storage"] --> C2
    E --> B
    
    D --> C
    B --> C
```

Sources: [README.md:26-44](), [vit_jax.ipynb:29-39]()

## Main Components

### Model System

The model system implements the core architectures:

1. **Vision Transformer (ViT)**: Splits images into fixed-size patches, linearly embeds them, adds position embeddings, and processes them with a standard Transformer encoder.

2. **MLP-Mixer**: An all-MLP architecture consisting of per-patch linear embeddings, Mixer layers with token-mixing and channel-mixing MLPs.

3. **LiT**: Locked-image text Tuning models that combine image encoders with text encoders for zero-shot capabilities.

4. **Model Configurations**: A registry of pre-defined model configurations for various sizes and use cases.

Sources: [README.md:176-191](), [README.md:262-276](), [README.md:307-326]()

### Data Pipeline

The data pipeline handles loading and preprocessing of input data for both training and evaluation:

1. **Dataset Loaders**: Support for TensorFlow Datasets (TFDS) and custom image directories.

2. **Preprocessing**: Image resizing, normalization, and augmentation functions.

3. **Batching and Sharding**: Handles distribution of data across multiple devices.

Sources: [README.md:114-157]()

### Training System

The training system manages the training and evaluation processes:

1. **Training Loop**: Handles batch processing, gradient computation, and parameter updates.

2. **Evaluation**: Computes metrics on validation/test data.

3. **Checkpoint Management**: Loads pre-trained models and saves model checkpoints.

Sources: [README.md:112-156](), [README.md:348-458]()

## Data Flow Architecture

The following diagram illustrates how data flows through the system during training and evaluation:

```mermaid
flowchart LR
    subgraph "Data Sources"
        tfds["TensorFlow Datasets"]
        dir["Image Directories"]
    end
    
    subgraph "Input Pipeline"
        get_datasets["get_datasets()"]
        preprocess["Preprocessing"]
        batch["Batching"]
        shard["Sharding"]
        prefetch["Prefetching"]
    end
    
    subgraph "Model Processing"
        model["VisionTransformer/MlpMixer/LiT"]
        loss["Loss Calculation"]
        grad["Gradient Computation"]
    end
    
    subgraph "Optimization"
        update["Parameter Updates"]
        lr_schedule["Learning Rate Schedule"]
    end
    
    subgraph "Evaluation"
        infer["Inference"]
        metrics["Metric Calculation"]
    end
    
    tfds --> get_datasets
    dir --> get_datasets
    get_datasets --> preprocess
    preprocess --> batch
    batch --> shard
    shard --> prefetch
    
    prefetch --> model
    model --> loss
    loss --> grad
    grad --> update
    lr_schedule --> update
    
    model --> infer
    infer --> metrics
    
    update --> model
```

Sources: [vit_jax/input_pipeline.py](), [vit_jax/train.py]()

## Configuration System

The configuration system manages model specifications and training parameters:

```mermaid
flowchart TD
    subgraph "Model Configurations"
        MODEL_CONFIGS["MODEL_CONFIGS Dictionary"]
        AUGREG_CONFIGS["AUGREG_CONFIGS Dictionary"]
        register["_register Decorator"]
        
        get_b16_config["get_b16_config()"]
        get_l16_config["get_l16_config()"]
        get_mixer_config["get_mixer_b16_config()"]
        get_lit_config["get_lit_b16b_config()"]
        
        register -->|"decorates"| get_b16_config
        register -->|"decorates"| get_l16_config
        register -->|"decorates"| get_mixer_config
        register -->|"decorates"| get_lit_config
        
        get_b16_config -->|"adds to"| MODEL_CONFIGS
        get_l16_config -->|"adds to"| MODEL_CONFIGS
        get_mixer_config -->|"adds to"| MODEL_CONFIGS
        get_lit_config -->|"adds to"| MODEL_CONFIGS
    end
    
    subgraph "Config Loading"
        get_model["models.get_model()"]
        MODEL_CONFIGS -->|"lookup by name"| get_model
        AUGREG_CONFIGS -->|"lookup by name"| get_model
    end
    
    subgraph "Training Config"
        common_config["common.get_config()"]
        dataset_presets["DATASET_PRESETS"]
        with_dataset["with_dataset()"]
        
        dataset_presets --> with_dataset
        common_config --> with_dataset
        with_dataset --> final_config["Final Configuration"]
    end
    
    get_model --> model_instance["Model Instance"]
    final_config --> train["train_and_evaluate()"]
    model_instance --> train
```

Sources: [vit_jax/configs/models.py](), [vit_jax/configs/common.py](), [vit_jax/models.py]()

## Model Architectures

The repository implements several model architectures with different variants:

```mermaid
graph TD
    VT["Vision Transformer"] --> B16["ViT-B/16"]
    VT --> L16["ViT-L/16"]
    VT --> S32["ViT-S/32"]
    VT --> B32["ViT-B/32"]
    VT --> L32["ViT-L/32"]
    
    Hybrid["Hybrid Models"] --> RB16["R50+ViT-B/16"]
    Hybrid --> RL32["R50+ViT-L/32"]
    Hybrid --> RS32["R26+ViT-S/32"]
    
    M["MLP-Mixer"] --> MB16["Mixer-B/16"]
    M --> ML16["Mixer-L/16"]
    M --> MB32["Mixer-B/32"]
    
    LiT["LiT Models"] --> LB16B["LiT-B16B"]
    LiT --> LL16L["LiT-L16L"]
    LiT --> LL16S["LiT-L16S"]
    LiT --> LL16Ti["LiT-L16Ti"]
```

Sources: [README.md:193-246](), [README.md:290-303](), [README.md:307-347]()

## Available Pre-trained Models

The repository provides numerous pre-trained models organized in different Google Cloud Storage buckets:

| Model Type | Storage Location | Description |
|------------|-----------------|-------------|
| ViT ImageNet-21k | `gs://vit_models/imagenet21k` | Models pre-trained on ImageNet-21k |
| ViT ImageNet-21k+ImageNet | `gs://vit_models/imagenet21k+imagenet2012` | Models pre-trained on ImageNet-21k and fine-tuned on ImageNet |
| ViT AugReg | `gs://vit_models/augreg` | Models pre-trained with varying amounts of data augmentation and regularization |
| MLP-Mixer | `gs://mixer_models/imagenet21k` | MLP-Mixer models pre-trained on ImageNet-21k |
| LiT | `gs://vit_models/lit` | LiT models with zero-shot capabilities |

Sources: [README.md:193-216](), [README.md:284-286](), [README.md:310-313]()

## Checkpoint Management

The checkpoint management system handles loading pre-trained weights and adapting them to different model configurations:

```mermaid
flowchart TD
    subgraph "Checkpoint Operations"
        load["checkpoint.load()"]
        load_pretrained["checkpoint.load_pretrained()"]
        interpolate["interpolate_posembed()"]
        inspect["inspect_params()"]
    end
    
    subgraph "Pre-trained Models"
        augreg["AugReg Models"]
        imagenet21k["ImageNet21k Models"]
        public_models["gs://vit_models"]
    end
    
    load_pretrained -->|"calls"| load
    load_pretrained -->|"calls"| inspect
    load_pretrained -->|"calls"| interpolate
    
    public_models -->|"provides"| load
    
    model_config["Model Config"] --> load_pretrained
    init_params["Initial Parameters"] --> load_pretrained
    pretrained_path["Pretrained Path"] --> load_pretrained
    
    load_pretrained --> trained_params["Adapted Parameters"]
```

Sources: [vit_jax/checkpoint.py](), [README.md:193-246]()

## Usage Workflow

The typical usage workflow consists of:

1. **Choose a model**: Select a pre-trained model from available checkpoints
2. **Configure fine-tuning**: Set dataset, batch size, learning rate, etc.
3. **Run training**: Fine-tune on target dataset
4. **Evaluate**: Measure performance on test data
5. **Deploy**: Use the model for inference

Example command for fine-tuning:

```
python -m vit_jax.main --workdir=/tmp/vit-$(date +%s) \
    --config=$(pwd)/vit_jax/configs/vit.py:b16,cifar10 \
    --config.pretrained_dir='gs://vit_models/imagenet21k'
```

Sources: [README.md:112-126](), [README.md:147-156]()

## Training and Evaluation Pipeline

The following diagram shows the sequence of operations in the training and evaluation pipeline:

```mermaid
sequenceDiagram
    participant User
    participant Main as vit_jax.main
    participant Config as Configuration
    participant Data as Data Pipeline
    participant Training as train_and_evaluate
    participant Checkpoint as Checkpoint System
    participant Eval as Evaluation
    
    User->>Main: Run with --config and --workdir
    Main->>Config: Load configuration
    Main->>Training: Call train_and_evaluate
    
    Training->>Data: get_datasets(config)
    Data-->>Training: ds_train, ds_test
    
    Training->>Training: Initialize model
    
    opt If pretrained_path specified
        Training->>Checkpoint: load_pretrained
        Checkpoint-->>Training: Loaded parameters
    end
    
    Training->>Training: Set up learning rate schedule
    Training->>Training: Set up optimizer
    
    loop For total_steps
        Training->>Data: Get batch
        Data-->>Training: images, labels
        Training->>Training: Update parameters
        
        alt Every eval_every steps
            Training->>Eval: Evaluate on test data
            Eval-->>Training: Metrics
        end
        
        alt Every checkpoint_every steps
            Training->>Checkpoint: Save checkpoint
        end
    end
    
    Training-->>Main: Complete
    Main-->>User: Exit
```

Sources: [vit_jax/train.py](), [README.md:112-171]()

## Summary

The Vision Transformer (ViT) JAX repository provides a comprehensive framework for working with transformer-based and MLP-based vision models. It offers:

1. **Multiple architectures**: ViT, MLP-Mixer, LiT, and hybrid models
2. **Pre-trained checkpoints**: A large collection of pre-trained models
3. **Fine-tuning capabilities**: Easy adaptation to new datasets
4. **Scalable training**: Support for both GPU and TPU training
5. **Extensible design**: Modular architecture for adding new components

The codebase balances research flexibility with production-ready implementations, making it suitable for both exploring new ideas and applying these models to real-world vision tasks.

Sources: [README.md:3-24](), [README.md:505-504]()

---

