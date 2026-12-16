# Page: Overview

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

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [README.md](README.md)
- [model_cards/lit.md](model_cards/lit.md)
- [setup.py](setup.py)
- [version.py](version.py)
- [vit_jax/requirements-tpu.txt](vit_jax/requirements-tpu.txt)
- [vit_jax/requirements.txt](vit_jax/requirements.txt)

</details>



This guide provides detailed instructions for installing the Vision Transformer (ViT) repository and its dependencies. The repository contains JAX/Flax implementations of Vision Transformer (ViT), MLP-Mixer, and LiT (Locked-image text Tuning) architectures. For information about using these models after installation, see [Fine-tuning a model](#1.2) and [Model Architectures](#2).

## Prerequisites

Before installing the Vision Transformer repository, ensure you have:

- **Python**: Python 3.10 or higher
- **Hardware**: CPU, GPU, or TPU (for accelerated training)
- **Environment**: Standard Linux environment (recommended) or compatible OS

Sources: [README.md:89-90](), [.github/workflows/build.yml:15-16]()

## Installation Options

There are several ways to install the Vision Transformer repository, depending on your hardware setup and preferences.

### Installation Workflow

```mermaid
flowchart TD
    start["Start Installation"]
    check_hardware["Check Hardware Setup"]
    
    cpu["CPU Installation"]
    gpu["GPU Installation"]
    tpu["TPU Installation"]
    
    pip["PIP Installation"]
    source["Installation from Source"]
    
    verify["Verify Installation"]
    
    start --> check_hardware
    
    check_hardware -->|"CPU Only"| cpu
    check_hardware -->|"With GPU"| gpu
    check_hardware -->|"With TPU"| tpu
    
    cpu --> pip
    gpu --> pip
    tpu --> pip
    
    cpu -->|"Advanced Setup"| source
    gpu -->|"Advanced Setup"| source
    tpu -->|"Advanced Setup"| source
    
    pip --> verify
    source --> verify
```

Sources: [README.md:87-109]()

### Method 1: Using pip with Requirements Files

#### For GPU Setup

```bash
pip install -r vit_jax/requirements.txt
```

This installs JAX with CUDA 11 and cuDNN 8.6 support, along with all other required dependencies.

Sources: [README.md:93-96](), [vit_jax/requirements.txt:1-19]()

#### For TPU Setup

```bash
pip install -r vit_jax/requirements-tpu.txt
```

This installs JAX with TPU support and all other required dependencies.

Sources: [README.md:98-99](), [vit_jax/requirements-tpu.txt:1-17]()

### Method 2: Installation from Source

Clone the repository and install the package:

```bash
git clone https://github.com/google-research/vision_transformer.git
cd vision_transformer
pip install .
```

For development or testing:

```bash
pip install .[test]
```

Sources: [setup.py:57-80](), [.github/workflows/build.yml:29-30]()

## Dependencies

The Vision Transformer repository relies on several key dependencies:

### Core Dependencies Structure

```mermaid
graph TD
    subgraph "Vision Transformer Stack"
        vit["Vision Transformer Repository"]
        
        subgraph "Deep Learning Framework"
            jax["JAX"]
            flax["Flax"]
            flaxformer["Flaxformer"]
        end
        
        subgraph "Supporting Libraries"
            ml_collections["ML Collections"]
            tensorflow["TensorFlow CPU/Datasets"]
            numpy["NumPy/SciPy"]
            einops["Einops"]
        end
        
        hardware["Hardware Accelerators"]
    end
    
    vit --> flax
    vit --> flaxformer
    vit --> ml_collections
    vit --> tensorflow
    
    flax --> jax
    flaxformer --> flax
    
    jax --> hardware
```

### Main Dependencies

| Package | Purpose | Version Requirement |
|---------|---------|---------------------|
| JAX | Neural network computations | >=0.4.2 (GPU) or >=0.2.16 (TPU) |
| Flax | Neural network library | >=0.6.4 (GPU) or >=0.4.1 (TPU) |
| Flaxformer | Transformer implementations | (From GitHub) |
| ml-collections | Configuration management | >=0.1.0 |
| TensorFlow | Data loading and processing | >=2.4.0 |
| NumPy | Numerical computations | >=1.19.5 |
| Einops | Tensor operations | >=0.3.0 |

Sources: [vit_jax/requirements.txt:1-19](), [vit_jax/requirements-tpu.txt:1-17](), [setup.py:28-46]()

### Installing Flaxformer

Flaxformer is a key dependency that needs to be installed from GitHub:

```bash
pip install git+https://github.com/google/flaxformer
```

This is included in the requirements files but may need to be installed separately in some cases.

Sources: [README.md:105-106](), [vit_jax/requirements.txt:7]()

## Verifying Installation

After installation, verify that JAX can connect to available accelerators:

```bash
python -c 'import jax; print(jax.devices())'
```

This should display the available devices (CPU, GPU, or TPU). If you have a GPU or TPU setup, make sure they appear in the output.

Sources: [README.md:453-455]()

## Setting Up Cloud Environments

For training large models, you may want to use cloud-based GPUs or TPUs. The repository provides instructions for setting up VMs on Google Cloud.

### Cloud Environment Setup Process

```mermaid
sequenceDiagram
    participant User
    participant GCP as "Google Cloud Platform"
    participant VM as "VM Instance"
    participant Accel as "Accelerators (GPU/TPU)"
    
    User->>GCP: Create VM instance
    Note over User,GCP: gcloud compute instances create
    GCP->>VM: Set up VM
    VM->>Accel: Attach accelerators
    
    User->>VM: SSH into VM
    Note over User,VM: gcloud compute ssh
    
    User->>VM: Clone repository
    Note over User,VM: git clone vision_transformer
    
    User->>VM: Install dependencies
    Note over User,VM: pip install -r requirements.txt
    
    User->>VM: Verify accelerator access
    Note over User,VM: python -c 'import jax; print(jax.devices())'
    
    User->>VM: Run fine-tuning
    Note over User,VM: python -m vit_jax.main
```

### Setting Up VMs with GPUs

For detailed instructions on creating and configuring a GPU-enabled VM on Google Cloud, refer to the "Running on cloud" section in the repository documentation.

Main steps include:
1. Create a VM with appropriate GPU types
2. Set up environment variables and install dependencies
3. Clone the repository and install requirements

Example command for creating a VM with GPUs:

```bash
gcloud compute instances create vit-jax-vm-gpu \
    --project=PROJECT_ID --zone=ZONE \
    --image=c1-deeplearning-tf-2-5-cu110-v20210527-debian-10 \
    --image-project=ml-images --machine-type=n1-standard-96 \
    --scopes=cloud-platform,storage-full --boot-disk-size=256GB \
    --boot-disk-type=pd-ssd --metadata=install-nvidia-driver=True \
    --maintenance-policy=TERMINATE \
    --accelerator=type=nvidia-tesla-v100,count=8
```

Sources: [README.md:349-389]()

### Setting Up VMs with TPUs

For TPU-based training, use the TPU VM setup commands:

```bash
gcloud beta services identity create --service tpu.googleapis.com

gcloud alpha compute tpus tpu-vm create vit-jax-vm-tpu \
    --project=PROJECT_ID --zone=ZONE \
    --accelerator-type v3-8 \
    --version tpu-vm-base
```

Sources: [README.md:391-418]()

## Troubleshooting

### Common Issues

1. **JAX Installation Failures**: For newer versions of JAX, follow the instructions provided in the [JAX repository](https://github.com/google/jax).

2. **GPU Memory Issues**: If using TensorFlow with JAX on GPUs, use `tensorflow-cpu` instead of the standard TensorFlow package to avoid GPU memory conflicts.

3. **Python Version Compatibility**: Ensure you're using Python 3.10 or higher as required by the repository.

Sources: [README.md:100-103](), [vit_jax/requirements.txt:15]()

## Next Steps

After successfully installing the Vision Transformer repository, you can proceed to:

1. Fine-tune a model on your dataset of interest
2. Use pre-trained models for inference
3. Explore the available model architectures and configurations

For detailed instructions on fine-tuning models, see [Fine-tuning a model](#1.2).

Sources: [README.md:112-174]()

---

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [vit_jax/__init__.py](vit_jax/__init__.py)
- [vit_jax/configs/__init__.py](vit_jax/configs/__init__.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the vision_transformer repository structure, organization, and key components. It covers the main directories, files, and their relationships to help users and developers navigate the codebase effectively. For information about specific model architectures, see [Model Architectures](#2), and for details about the training system, see [Training System](#5).

## High-Level Repository Organization

The repository implements Vision Transformer (ViT), MLP-Mixer, and LiT (Locked-image text Tuning) models in JAX/Flax. The codebase is organized to support model definition, configuration, training, evaluation, and checkpoint management.

```mermaid
graph TD
    subgraph "Repository Root"
        README["README.md"]
        NOTEBOOKS["Jupyter Notebooks"]
        VIT_JAX["vit_jax/"]
        MODEL_CARDS["model_cards/"]
    end
    
    subgraph "Core Implementation (vit_jax/)"
        MODELS["models.py"]
        CHECKPOINT["checkpoint.py"]
        TRAIN["train.py"]
        MAIN["main.py"]
        INPUT["input_pipeline.py"]
        FLAGS["flags.py"]
        CONFIGS["configs/"]
    end
    
    subgraph "Configuration (vit_jax/configs/)"
        VIT_CONFIG["vit.py"]
        MIXER_CONFIG["mixer_*.py"]
        COMMON["common.py"]
        MODELS_CONFIG["models.py"]
        AUGREG["augreg.py"]
    end
    
    README --> VIT_JAX
    README --> NOTEBOOKS
    README --> MODEL_CARDS
    
    VIT_JAX --> MODELS
    VIT_JAX --> CHECKPOINT
    VIT_JAX --> TRAIN
    VIT_JAX --> MAIN
    VIT_JAX --> INPUT
    VIT_JAX --> FLAGS
    VIT_JAX --> CONFIGS
    
    CONFIGS --> VIT_CONFIG
    CONFIGS --> MIXER_CONFIG
    CONFIGS --> COMMON
    CONFIGS --> MODELS_CONFIG
    CONFIGS --> AUGREG
```

Sources: [README.md:1-595]()

## Key Directories and Files

The repository contains the following main components:

| Path | Purpose |
|------|---------|
| `/` (root) | Root directory containing README, notebooks, and license information |
| `vit_jax/` | Core implementation of models, training, and evaluation code |
| `vit_jax/configs/` | Configuration files for different models and training setups |
| `model_cards/` | Documentation about specific models (e.g., LiT models) |
| Jupyter notebooks | Interactive demonstrations and examples for different models |

### Root Directory

The root directory contains:

- `README.md`: Comprehensive documentation about the repository, models, and usage instructions
- `vit_jax.ipynb`: Interactive notebook demonstrating JAX code for Vision Transformers and MLP Mixers
- `vit_jax_augreg.ipynb`: Notebook for exploring >50k Vision Transformer and hybrid checkpoints
- `lit.ipynb`: Notebook for using the LiT models with image and text encoders

Sources: [README.md:47-83]()

### Core Implementation (`vit_jax/`)

The `vit_jax/` directory contains the main implementation files:

- `__init__.py`: Package initialization file
- `models.py`: Definitions of all model architectures (ViT, MLP-Mixer, LiT)
- `checkpoint.py`: Utilities for loading, saving, and managing model checkpoints
- `train.py`: Implementation of training and evaluation loops
- `main.py`: Entry point for the training and evaluation process
- `input_pipeline.py`: Data loading and preprocessing pipeline
- `flags.py`: Command-line flags and configuration handling

Sources: [vit_jax/__init__.py:1-15](), [README.md:112-171]()

### Configuration (`vit_jax/configs/`)

The `configs/` directory contains configuration files for different models and training setups:

- `__init__.py`: Package initialization file for configs module
- `common.py`: Common configuration parameters shared across models
- `models.py`: Model architecture configurations and registry
- `vit.py`: Configuration for Vision Transformer models
- `mixer_base16_cifar10.py` and other mixer files: Configurations for MLP-Mixer models
- `augreg.py`: Configurations for AugReg models (improved performance)

Sources: [vit_jax/configs/__init__.py:1-15](), [README.md:136-153]()

## Code Organization by Functionality

The repository code is organized around key functionalities:

```mermaid
flowchart TD
    subgraph "Model System"
        models["models.py"]
        model_config["configs/models.py"]
        vit_config["configs/vit.py"]
        mixer_config["configs/mixer_*.py"]
        lit_config["LiT configurations"]
        
        model_config --> models
        vit_config --> models
        mixer_config --> models
        lit_config --> models
    end
    
    subgraph "Training System"
        train["train.py"]
        main["main.py"]
        common_config["configs/common.py"]
        augreg["configs/augreg.py"]
        
        common_config --> train
        augreg --> train
        train --> main
    end
    
    subgraph "Data Pipeline"
        input["input_pipeline.py"]
        datasets["TensorFlow Datasets"]
        custom_dirs["Custom Image Directories"]
        
        datasets --> input
        custom_dirs --> input
    end
    
    subgraph "Checkpoint System"
        checkpoint["checkpoint.py"]
        pretrained["Pre-trained Models (GCS buckets)"]
        
        pretrained --> checkpoint
    end
    
    models --> train
    input --> train
    checkpoint --> train
```

Sources: [README.md:112-171](), [README.md:176-246](), [README.md:261-303](), [README.md:306-348]()

## Model Configuration System

The repository implements a flexible configuration system that defines and manages model parameters. Model configurations are registered in dictionaries and accessed by name.

```mermaid
flowchart TD
    subgraph "Model Configuration Registry"
        MODEL_CONFIGS["MODEL_CONFIGS Dictionary"]
        AUGREG_CONFIGS["AUGREG_CONFIGS Dictionary"]
        register["_register Decorator"]
        
        get_b16["get_b16_config()"]
        get_l16["get_l16_config()"]
        get_mixer["get_mixer_b16_config()"]
        get_lit["get_lit_b16b_config()"]
        
        register -->|"decorates"| get_b16
        register -->|"decorates"| get_l16
        register -->|"decorates"| get_mixer
        register -->|"decorates"| get_lit
        
        get_b16 -->|"adds to"| MODEL_CONFIGS
        get_l16 -->|"adds to"| MODEL_CONFIGS
        get_mixer -->|"adds to"| MODEL_CONFIGS
        get_lit -->|"adds to"| MODEL_CONFIGS
        
        get_b16 -->|"adds to"| AUGREG_CONFIGS
        get_l16 -->|"adds to"| AUGREG_CONFIGS
    end
    
    subgraph "Model Loading"
        get_model["models.get_model()"]
        MODEL_CONFIGS -->|"lookup by name"| get_model
        AUGREG_CONFIGS -->|"lookup by name"| get_model
        model_name["config.model_name (from command line)"]
        model_name --> get_model
        get_model --> model_instance["Model Instance"]
    end
```

Sources: [README.md:194-224](), [README.md:136-153]()

## Training and Checkpoint System

The training system orchestrates model training, evaluation, and checkpoint management:

```mermaid
sequenceDiagram
    participant CLI as "Command Line"
    participant Main as "main.py"
    participant Config as "Configuration System"
    participant Data as "input_pipeline.py"
    participant Train as "train.py:train_and_evaluate()"
    participant Model as "models.py"
    participant Checkpoint as "checkpoint.py"
    
    CLI->>Main: Run with --config and --workdir
    Main->>Config: Load configuration
    Main->>Train: Call train_and_evaluate
    
    Train->>Data: get_datasets(config)
    Data-->>Train: Return train/test datasets
    
    Train->>Model: Initialize model with config
    
    opt If pretrained_dir specified
        Train->>Checkpoint: load_pretrained()
        Checkpoint-->>Train: Return loaded parameters
    end
    
    Train->>Train: Configure optimizer and learning rate
    
    loop For total_steps
        Train->>Data: Get batch
        Data-->>Train: Return batch
        Train->>Model: Forward pass
        Model-->>Train: Return predictions
        Train->>Train: Compute loss and gradients
        Train->>Model: Update parameters
        
        alt Every eval_every steps
            Train->>Model: Evaluate on test set
            Model-->>Train: Return metrics
        end
        
        alt Every checkpoint_every steps
            Train->>Checkpoint: Save checkpoint
        end
    end
    
    Train-->>Main: Return final model and metrics
```

Sources: [README.md:112-171](), [README.md:349-419]()

## Available Pre-trained Models

The repository provides access to pre-trained models stored in Google Cloud Storage buckets:

| Bucket Path | Description |
|-------------|-------------|
| `gs://vit_models/imagenet21k` | Models pre-trained on ImageNet-21k |
| `gs://vit_models/imagenet21k+imagenet2012` | Models pre-trained on ImageNet-21k and fine-tuned on ImageNet |
| `gs://vit_models/augreg` | Models pre-trained with varying amounts of augmentation and regularization |
| `gs://vit_models/sam` | Models pre-trained with Sharpness-Aware Minimization (SAM) |
| `gs://vit_models/gsam` | Models pre-trained with Surrogate Gap Minimization (GSAM) |
| `gs://mixer_models/imagenet21k` | MLP-Mixer models pre-trained on ImageNet-21k |

Sources: [README.md:194-246](), [README.md:284-303]()

## Requirements and Dependencies

The repository has different requirements for different environments:

- For GPU usage: `vit_jax/requirements.txt`
- For TPU usage: `vit_jax/requirements-tpu.txt`

Key dependencies include:
- JAX/Flax: Core framework for model implementation
- TensorFlow/TensorFlow Datasets: For data loading and preprocessing
- Flaxformer: For transformer model implementation
- ML Collections: For configuration management

Sources: [README.md:87-110](), [README.md:349-458]()

## Repository Usage Flow

The typical flow for using the repository involves:

```mermaid
flowchart TD
    subgraph "Setup Phase"
        install["Install Requirements"]
        download["Download Pre-trained Models (optional)"]
    end
    
    subgraph "Configuration Phase"
        select_model["Select Model (ViT/Mixer/LiT)"]
        config_model["Configure Model Parameters"]
        config_dataset["Configure Dataset"]
        config_training["Configure Training Parameters"]
    end
    
    subgraph "Execution Phase"
        run_main["Run main.py with Configuration"]
        monitor["Monitor Training Progress"]
        evaluate["Evaluate Model Performance"]
    end
    
    install --> download
    download --> select_model
    
    select_model --> config_model
    config_model --> config_dataset
    config_dataset --> config_training
    
    config_training --> run_main
    run_main --> monitor
    monitor --> evaluate
    
    subgraph "Alternative Usage"
        use_notebook["Run Jupyter Notebook"]
        interactive["Interactive Experimentation"]
    end
    
    install --> use_notebook
    use_notebook --> interactive
```

Sources: [README.md:112-171](), [README.md:47-83]()

This document provides a comprehensive overview of the repository structure. For more detailed information about specific components, refer to the other wiki pages linked in the [Table of Contents](#1).

---

# Page: Model Architectures

# Model Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [vit_jax/models.py](vit_jax/models.py)
- [vit_jax/models_test.py](vit_jax/models_test.py)

</details>



This page provides an overview of the different model architectures implemented in the Vision Transformer repository. We cover the core architectures - Vision Transformer (ViT), MLP-Mixer, and Locked-image text Tuning (LiT) - as well as hybrid models that combine convolutional neural networks with transformers.

For details on model configurations and how to customize them, see [Model Configuration System](#3).

## Model Family Overview

The repository implements three primary model architectures and their variants:

```mermaid
flowchart TD
    subgraph "Model Architecture Families"
        VT["VisionTransformer"]
        MM["MlpMixer"]
        LIT["LitModel"]
    end
    
    subgraph "Model Factory"
        GM["get_model(name, **kw)"]
    end
    
    subgraph "Model Configuration System"
        MC["MODEL_CONFIGS Dictionary"]
    end
    
    GM --> VT
    GM --> MM
    GM --> LIT
    MC --> GM
    
    VT --> B16["ViT-B/16"]
    VT --> L16["ViT-L/16"]
    VT --> S32["ViT-S/32"]
    
    MM --> MB16["Mixer-B/16"]
    MM --> ML16["Mixer-L/16"]
    
    LIT --> LB16B["LiT-B16B"]
    LIT --> LL16L["LiT-L16L"]
```

Sources: [vit_jax/models.py:32-40](), [vit_jax/models_test.py:25-54]()

## Model Instantiation

All models in the repository are accessed through the `get_model` function, which selects the appropriate model class based on the name prefix:

```mermaid
flowchart LR
    subgraph "Model Instantiation"
        input["Model Name and Parameters"]
        get_model["get_model(name, **kw)"]
        
        subgraph "Model Types"
            vit["VisionTransformer Models\n(name without prefix)"]
            mixer["MlpMixer Models\n(prefix: 'Mixer-')"]
            lit["LitModel Models\n(prefix: 'LiT-')"]
        end
        
        input --> get_model
        get_model --> vit
        get_model --> mixer
        get_model --> lit
    end
    
    subgraph "Configuration Source"
        configs["MODEL_CONFIGS Dictionary"]
    end
    
    configs --> get_model
```

Sources: [vit_jax/models.py:32-40]()

## Available Models

The repository provides a wide range of pre-trained models with varying parameter counts:

| Model Type | Model Name | Parameters | Description |
|------------|------------|------------|-------------|
| **Vision Transformer** | ViT-Ti_16 | 5.7M | Tiny ViT with patch size 16×16 |
| | ViT-S_16 | 22.1M | Small ViT with patch size 16×16 |
| | ViT-B_16 | 86.6M | Base ViT with patch size 16×16 |
| | ViT-L_16 | 304.3M | Large ViT with patch size 16×16 |
| | ViT-H_14 | 632.0M | Huge ViT with patch size 14×14 |
| **MLP-Mixer** | Mixer-B_16 | 59.9M | Base Mixer with patch size 16×16 |
| | Mixer-L_16 | 208.2M | Large Mixer with patch size 16×16 |
| **Hybrid Models** | R50+ViT-B_16 | 98.7M | ResNet50 + ViT-B/16 |
| | R26+ViT-S_32 | 36.4M | ResNet26 + ViT-S/32 |
| **LiT Models** | LiT-B16B | 195.9M | ViT-B/16 image encoder + BERT-Base text encoder |
| | LiT-L16L | 638.4M | ViT-L/16 image encoder + BERT-Large text encoder |

Sources: [vit_jax/models_test.py:25-54]()

## Vision Transformer (ViT) Architecture

The Vision Transformer (ViT) adapts the transformer architecture from natural language processing to computer vision tasks.

```mermaid
flowchart TD
    subgraph "VisionTransformer Architecture"
        input["Input Image"]
        patches["Patch Extraction"]
        embed["Linear Embedding"]
        pos["Add Position Embeddings\n(AddPositionEmbs)"]
        prepend["Prepend CLS Token"]
        encoder["Transformer Encoder\n(Encoder)"]
        mlp["MLP Head\n(MlpBlock)"]
        output["Class Predictions"]
        
        input --> patches
        patches --> embed
        embed --> pos
        pos --> prepend
        prepend --> encoder
        encoder --> mlp
        mlp --> output
    end
```

The ViT architecture processes images by:
1. Dividing the input image into fixed-size patches (typically 16×16 pixels)
2. Linearly projecting each patch to obtain patch embeddings
3. Adding position embeddings to retain spatial information
4. Prepending a learnable [CLS] token for classification
5. Processing the sequence through a standard Transformer encoder
6. Using the final representation of the [CLS] token for classification

All ViT models follow the same architecture but differ in size (number of layers, hidden dimensions) and patch size, which is denoted in the model name (e.g., B/16 means "Base model with 16×16 patches").

Sources: [README.md:177-190]()

## MLP-Mixer Architecture

MLP-Mixer is an all-MLP architecture for vision that eschews both convolutions and self-attention.

```mermaid
flowchart TD
    subgraph "MLP-Mixer Architecture"
        input["Input Image"]
        patches["Patch Extraction"]
        embed["Linear Embedding"]
        
        subgraph "Mixer Layers (Repeated)"
            token_mix["Token-Mixing MLP\n(across spatial dimension)"]
            channel_mix["Channel-Mixing MLP\n(across feature dimension)"]
            
            token_mix --> channel_mix
        end
        
        classifier["Linear Classifier Head"]
        output["Class Predictions"]
        
        input --> patches
        patches --> embed
        embed --> token_mix
        channel_mix --> classifier
        classifier --> output
    end
```

The key components of MLP-Mixer are:
1. Patch extraction and linear embedding, similar to ViT
2. Alternating MLP layers operating on different dimensions:
   - Token-mixing MLPs operate across the spatial dimension (mixing information between different patches)
   - Channel-mixing MLPs operate across the feature dimension (mixing different channels for each patch)
3. Each MLP block consists of two fully-connected layers with GELU activation
4. Skip connections around each MLP block, similar to residual connections in ResNets
5. A final linear classifier head

Sources: [README.md:262-275]()

## LiT (Locked-image text Tuning) Architecture

LiT (Locked-image text Tuning) is a dual-encoder model that combines a pre-trained vision encoder with a text encoder for zero-shot classification and retrieval tasks.

```mermaid
flowchart TD
    subgraph "LiT Model Architecture"
        subgraph "Image Pathway"
            img_in["Input Image"]
            img_enc["Vision Transformer Encoder\n(frozen during LiT training)"]
            img_proj["Linear Projection"]
            img_norm["L2 Normalization"]
            img_out["Image Embedding"]
            
            img_in --> img_enc
            img_enc --> img_proj
            img_proj --> img_norm
            img_norm --> img_out
        end
        
        subgraph "Text Pathway"
            txt_in["Input Text"]
            txt_tok["Text Tokenization"]
            txt_enc["Transformer Encoder"]
            txt_proj["Linear Projection"]
            txt_norm["L2 Normalization"]
            txt_out["Text Embedding"]
            
            txt_in --> txt_tok
            txt_tok --> txt_enc
            txt_enc --> txt_proj
            txt_proj --> txt_norm
            txt_norm --> txt_out
        end
        
        similarity["Cosine Similarity"]
        
        img_out --> similarity
        txt_out --> similarity
    end
```

The key aspects of LiT architecture:
1. Uses a pre-trained vision transformer as the image encoder
2. Pairs it with a text encoder (typically a BERT-style model)
3. Both encoders project their outputs to a shared embedding space
4. During LiT training, the image encoder weights are "locked" (frozen) while the text encoder is fine-tuned
5. This approach enables zero-shot classification by computing similarity between image embeddings and text embeddings of class descriptions

LiT models in the repository are named according to their encoder sizes, e.g., LiT-B16B uses a ViT-B/16 image encoder and a BERT-Base text encoder.

Sources: [README.md:306-335]()

## Hybrid Models Architecture

Hybrid models combine a convolutional neural network (typically ResNet) with a Vision Transformer.

```mermaid
flowchart TD
    subgraph "Hybrid Model Architecture"
        input["Input Image"]
        stem["ResNet Stem"]
        stages["ResNet Stages\n(reducing spatial dimensions)"]
        patches["Conv-based Patch Extraction"]
        embed["Linear Embedding"]
        pos["Add Position Embeddings"]
        cls["Prepend CLS Token"]
        encoder["Transformer Encoder"]
        mlp["MLP Head"]
        output["Class Predictions"]
        
        input --> stem
        stem --> stages
        stages --> patches
        patches --> embed
        embed --> pos
        pos --> cls
        cls --> encoder
        encoder --> mlp
        mlp --> output
    end
```

The hybrid architecture:
1. Processes the input image through a ResNet backbone first
2. The output feature maps from the ResNet are treated as "patches" for the transformer
3. These patches are linearly embedded and processed by the transformer, similar to the standard ViT
4. Hybrid models (e.g., R50+ViT-B/16) often achieve better performance than pure ViT models with less computational cost

The repository provides several hybrid variants combining different ResNet backbones (R26, R50) with different ViT configurations.

Sources: [README.md:550-556]()

## Model Parameter Overview

Models in the repository are distinguished by their size and architecture characteristics:

| Model Size | Transformer Layers | Hidden Size | MLP Size | Heads | Parameters |
|------------|-------------------|-------------|----------|-------|------------|
| Tiny (Ti)  | 12                | 192         | 768      | 3     | ~6M        |
| Small (S)  | 12                | 384         | 1536     | 6     | ~22M       |
| Base (B)   | 12                | 768         | 3072     | 12    | ~86M       |
| Large (L)  | 24                | 1024        | 4096     | 16    | ~304M      |
| Huge (H)   | 32                | 1280        | 5120     | 16    | ~632M      |

The patch size (e.g., 16×16, 32×32) affects the sequence length processed by the transformer and is denoted in the model name after the size (e.g., B/16, L/32).

For hybrid models, the prefix indicates the ResNet variant (e.g., R50+ViT-B/16 uses ResNet50 backbone with ViT-B/16).

Sources: [README.md:217-226](), [vit_jax/models_test.py:25-54]()

## Model Naming Convention

The models follow a consistent naming pattern:

```
[Prefix-]Size_PatchSize[-Variant]
```

- **Prefix**: Optional indicator of model type (Mixer-, LiT-, R50+)
- **Size**: Model size (Ti, S, B, L, H)
- **PatchSize**: Patch size (8, 16, 32)
- **Variant**: Optional variant indicator (e.g., gap-norep)

Examples:
- `ViT-B_16`: Vision Transformer, Base size, 16×16 patches
- `Mixer-L_16`: MLP-Mixer, Large size, 16×16 patches
- `R50+ViT-B_16`: Hybrid model with ResNet50 backbone and ViT-B/16
- `LiT-B16B`: LiT model with ViT-B/16 image encoder and BERT-Base text encoder

Sources: [vit_jax/models_test.py:25-54]()

---

# Page: Vision Transformer (ViT)

# Vision Transformer (ViT)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vit_jax/configs/models.py](vit_jax/configs/models.py)
- [vit_jax/models_test.py](vit_jax/models_test.py)
- [vit_jax/models_vit.py](vit_jax/models_vit.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the Vision Transformer (ViT) architecture implemented in the repository. It covers the core model structure, variants, key components, and implementation details. Vision Transformer is an image classification architecture that applies transformer models to image processing by splitting images into fixed-size patches.

For information about MLP-Mixer models, see [MLP-Mixer](#2.2). For information about LiT models, see [LiT (Locked-image text Tuning)](#2.3). For hybrid models that combine ResNet with transformers, see [Hybrid Models](#2.4).

## Architecture Overview

Vision Transformer processes images by:
1. Splitting an image into fixed-size patches
2. Linearly embedding each patch
3. Adding position embeddings
4. Passing the sequence of embedded patches through a standard Transformer encoder
5. Using a classification token or pooling to obtain the final representation for classification

### Vision Transformer Architecture

```mermaid
flowchart TD
    subgraph "VisionTransformer"
        A["Input Image"] --> B["Patch Embedding"]
        B --> C["Position Embedding"]
        
        C --> D["Transformer Encoder"]
        
        D --> E["Classification Strategy"]
        
        E -->|"token"| F["CLS Token Output"]
        E -->|"gap"| G["Global Average Pooling"]
        E -->|"unpooled"| H["No Pooling"]
        
        F --> I["Optional Representation Layer"]
        G --> I
        H --> I
        
        I --> J["Classification Head"]
    end
```

Sources: [vit_jax/models_vit.py:211-308]()

### Transformer Encoder

```mermaid
flowchart TD
    subgraph "Encoder"
        A["Embedded Patches + CLS Token"] --> B["Position Embedding"]
        B --> C["Dropout"]
        
        C --> D["Encoder1DBlock × N Layers"]
        
        D --> Z["Layer Normalization"]
    end
    
    subgraph "Encoder1DBlock"
        E["Input"] --> F["Layer Normalization"]
        F --> G["Multi-Head Self Attention"]
        G --> H["Dropout"]
        H --> I["Residual Connection"]
        
        I --> J["Layer Normalization"]
        J --> K["MLP Block"]
        K --> L["Residual Connection"]
    end
    
    subgraph "MlpBlock"
        M["Input"] --> N["Dense Layer"]
        N --> O["GELU Activation"]
        O --> P["Dropout"]
        P --> Q["Dense Layer"]
        Q --> R["Dropout"]
    end
```

Sources: [vit_jax/models_vit.py:66-208]()

## Key Components

### Patch Embedding

The patch embedding layer converts the input image from pixel space to the transformer's embedding dimension:

- Takes an image of shape `[batch_size, height, width, channels]`
- Splits it into non-overlapping patches using a convolution with kernel size and stride equal to the patch size
- Outputs embeddings of shape `[batch_size, num_patches, hidden_size]`

```mermaid
flowchart LR
    A["Image
    (B×H×W×C)"] --> B["Conv2D
    (kernel=patch_size,
    stride=patch_size)"]
    B --> C["Embedded Patches
    (B×(H/P)×(W/P)×hidden_size)"]
    C --> D["Reshape
    (B×N×hidden_size)"]
    
    subgraph "N = (H/P)×(W/P) patches"
        D
    end
```

Sources: [vit_jax/models_vit.py:264-272]()

### Position Embedding

Position embeddings are added to the patch embeddings to retain spatial information:

- Learnable 1D position embeddings of shape `[1, num_patches, hidden_size]`
- Added directly to the patch embeddings

Sources: [vit_jax/models_vit.py:37-63](), [vit_jax/models_vit.py:190-195]()

### Classification Strategies

ViT supports multiple classification strategies:

| Strategy | Description | Implementation |
|----------|-------------|----------------|
| `token` | Uses a special classification token (CLS) | Returns only the first token from the sequence output |
| `gap` | Global Average Pooling | Averages all patch representations |
| `unpooled` | No pooling | Returns all patch representations |
| `token_unpooled` | No pooling, with CLS token | Returns full sequence including CLS token |

Sources: [vit_jax/models_vit.py:287-294]()

## Model Variants

ViT comes in different sizes and configurations:

### Size Variants

| Model | Hidden Size | MLP Dim | Heads | Layers | Parameters |
|-------|-------------|---------|-------|--------|------------|
| ViT-Ti (Tiny) | 192 | 768 | 3 | 12 | 5.7M |
| ViT-S (Small) | 384 | 1536 | 6 | 12 | 22.1M |
| ViT-B (Base) | 768 | 3072 | 12 | 12 | 86.6M |
| ViT-L (Large) | 1024 | 4096 | 16 | 24 | 304.3M |
| ViT-H (Huge) | 1280 | 5120 | 16 | 32 | 632.0M |

Sources: [vit_jax/configs/models.py:77-163](), [vit_jax/models_test.py:39-46]()

### Patch Size Variants

ViT models are also defined by their patch size, typically:
- `/8`: 8×8 pixel patches
- `/16`: 16×16 pixel patches (most common)
- `/32`: 32×32 pixel patches

The patch size affects the sequence length and computational efficiency:
- Smaller patches → longer sequences → higher computational cost but potentially better performance
- Larger patches → shorter sequences → lower computational cost but potentially worse performance

Sources: [vit_jax/configs/models.py:74-228]()

### Special Variants

#### GAP Variants

Global Average Pooling (GAP) variants that replace the CLS token with average pooling:
- `ViT-S/16-gap-norep`: Small ViT with GAP and no representation layer
- `ViT-B/16-gap-norep`: Base ViT with GAP and no representation layer

Sources: [vit_jax/configs/models.py:166-183]()

## Implementation Details

### Class Structure

The Vision Transformer implementation consists of several key classes:

```mermaid
classDiagram
    class VisionTransformer {
        +num_classes: int
        +patches: Any
        +transformer: Any
        +hidden_size: int
        +resnet: Optional[Any]
        +representation_size: Optional[int]
        +classifier: str
        +__call__(inputs, train): Array
    }
    
    class Encoder {
        +num_layers: int
        +mlp_dim: int
        +num_heads: int
        +dropout_rate: float
        +attention_dropout_rate: float
        +add_position_embedding: bool
        +__call__(x, train): Array
    }
    
    class Encoder1DBlock {
        +mlp_dim: int
        +num_heads: int
        +dtype: Dtype
        +dropout_rate: float
        +attention_dropout_rate: float
        +__call__(inputs, deterministic): Array
    }
    
    class MlpBlock {
        +mlp_dim: int
        +dtype: Dtype
        +out_dim: Optional[int]
        +dropout_rate: float
        +__call__(inputs, deterministic): Array
    }
    
    class AddPositionEmbs {
        +posemb_init: Callable
        +__call__(inputs): Array
    }
    
    VisionTransformer --> Encoder : uses
    Encoder --> Encoder1DBlock : uses
    Encoder1DBlock --> MlpBlock : uses
    Encoder --> AddPositionEmbs : uses
```

Sources: [vit_jax/models_vit.py:37-308]()

### Configuration System

The codebase uses a configuration system to define different model variants:

```mermaid
flowchart TD
    A["MODEL_CONFIGS Dictionary"] --> B["Model Name Lookup"]
    
    C["Configuration Functions"] -->|registers| A
    
    C -->|"get_ti16_config()"| D["ViT-Ti/16 Config"]
    C -->|"get_s16_config()"| E["ViT-S/16 Config"]
    C -->|"get_b16_config()"| F["ViT-B/16 Config"]
    C -->|"get_l16_config()"| G["ViT-L/16 Config"]
    C -->|"get_h14_config()"| H["ViT-H/14 Config"]
    
    B --> I["VisionTransformer Instance"]
```

Sources: [vit_jax/configs/models.py:17-163]()

### Key Methods

The main `VisionTransformer.__call__` method handles the forward pass:

1. Optional ResNet processing (for hybrid models)
2. Patch embedding via convolution
3. Flattening to sequence format
4. Adding classification token (if used)
5. Passing through transformer encoder
6. Classification strategy (token, gap, unpooled)
7. Optional representation layer (pre-logits)
8. Classification head

Sources: [vit_jax/models_vit.py:226-308]()

### Notable Design Patterns

1. **Parameter Configuration**: Model variants are defined through configuration objects that specify dimensions, depths, and architectural choices.

2. **Modularity**: The implementation is highly modular, with separate classes for different components of the architecture.

3. **Classifier Flexibility**: Multiple classification strategies are supported through the `classifier` parameter.

4. **Hybrid Architecture Support**: Optional ResNet integration allows for hybrid models that combine convolutional and transformer architectures.

Sources: [vit_jax/models_vit.py:211-308](), [vit_jax/configs/models.py:43-328]()

---

# Page: MLP-Mixer

# MLP-Mixer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vit_jax/configs/models.py](vit_jax/configs/models.py)
- [vit_jax/models_mixer.py](vit_jax/models_mixer.py)
- [vit_jax/models_test.py](vit_jax/models_test.py)

</details>



This document provides technical documentation for the MLP-Mixer architecture implemented in the Vision Transformer repository. MLP-Mixer is an alternative to Vision Transformer (ViT) that relies solely on multi-layer perceptrons (MLPs) for both spatial mixing (across locations) and feature mixing (across channels). For information about Vision Transformer, see [Vision Transformer (ViT)](#2.1).

## Architecture Overview

MLP-Mixer follows a simple design philosophy: replace attention-based mixing operations with MLP-based token and channel mixing operations. This results in a more straightforward architecture that still achieves competitive performance on image classification tasks.

```mermaid
flowchart TB
    subgraph "MLP-Mixer Architecture"
        input["Input Image"] --> patchify["Patchify (Conv)"]
        patchify --> rearrange["Rearrange (n h w c -> n (h w) c)"]
        
        subgraph "MixerBlocks (repeated num_blocks times)"
            ln1["LayerNorm"] --> swap1["Transpose (swap axes 1,2)"]
            swap1 --> token_mlp["Token Mixing MLP"]
            token_mlp --> swap2["Transpose (swap axes 1,2)"]
            swap2 --> skip1["Residual Connection"]
            
            skip1 --> ln2["LayerNorm"]
            ln2 --> channel_mlp["Channel Mixing MLP"]
            channel_mlp --> skip2["Residual Connection"]
        end
        
        rearrange --> MixerBlocks
        MixerBlocks --> ln_final["LayerNorm"]
        ln_final --> global_avg["Global Average Pooling"]
        global_avg --> classifier["Classification Head"]
        classifier --> output["Output"]
    end
```

Sources: [vit_jax/models_mixer.py:22-71]()

## Core Components

### MlpBlock

The fundamental building block of MLP-Mixer is the `MlpBlock` class, which implements a simple multi-layer perceptron with one hidden layer:

```mermaid
flowchart LR
    input["Input (x)"] --> dense1["Dense (mlp_dim)"]
    dense1 --> gelu["GELU Activation"]
    gelu --> dense2["Dense (input dimension)"]
    dense2 --> output["Output"]
```

The MlpBlock consists of:
1. A dense layer that projects the input to a higher dimension (`mlp_dim`)
2. A GELU activation function
3. A second dense layer that projects back to the original input dimension

Sources: [vit_jax/models_mixer.py:22-29]()

### MixerBlock

The `MixerBlock` class is the main building block of the MLP-Mixer architecture. Each MixerBlock contains two MlpBlocks:

1. Token Mixing MLP: Operates across spatial dimensions (tokens)
2. Channel Mixing MLP: Operates across feature dimensions (channels)

```mermaid
flowchart TB
    subgraph "MixerBlock"
        input["Input (x)"] --> ln1["LayerNorm"]
        
        subgraph "Token Mixing"
            ln1 --> swap1["Transpose (1,2)"]
            swap1 --> tokenMlp["MlpBlock (tokens_mlp_dim)"]
            tokenMlp --> swap2["Transpose (1,2)"]
        end
        
        swap2 --> add1["+ (Residual)"]
        input --> add1
        
        subgraph "Channel Mixing"
            add1 --> ln2["LayerNorm"]
            ln2 --> channelMlp["MlpBlock (channels_mlp_dim)"]
        end
        
        channelMlp --> add2["+ (Residual)"]
        add1 --> add2
        add2 --> output["Output"]
    end
```

Key operations:
- Token Mixing: Swaps axes to allow MLPs to operate across tokens, enabling spatial mixing
- Channel Mixing: Operates on feature dimensions, similar to standard MLPs in CNNs
- Both mixing operations use residual connections to facilitate gradient flow

Sources: [vit_jax/models_mixer.py:32-45]()

### MlpMixer

The `MlpMixer` class implements the complete architecture:

```mermaid
classDiagram
    class MlpMixer {
        +patches: Any
        +num_classes: int
        +num_blocks: int
        +hidden_dim: int
        +tokens_mlp_dim: int
        +channels_mlp_dim: int
        +model_name: Optional[str]
        +__call__(inputs, train): output
    }
    
    class MixerBlock {
        +tokens_mlp_dim: int
        +channels_mlp_dim: int
        +__call__(x): output
    }
    
    class MlpBlock {
        +mlp_dim: int
        +__call__(x): output
    }
    
    MlpMixer --> MixerBlock : uses
    MixerBlock --> MlpBlock : uses
```

The MlpMixer architecture processes input images through the following steps:
1. Patchify: Convert the image into patches using a convolutional layer
2. Rearrange: Reshape the patches into a sequence of tokens
3. Process through multiple MixerBlocks
4. Apply final layer normalization
5. Global average pooling across tokens
6. Classification head (optional)

Sources: [vit_jax/models_mixer.py:48-71]()

## Available Configurations

The repository implements three MLP-Mixer variants:

| Model Name | Patch Size | Hidden Dim | Num Blocks | Tokens MLP Dim | Channels MLP Dim | Parameters |
|------------|------------|------------|------------|----------------|------------------|------------|
| Mixer-B_16 | 16×16      | 768        | 12         | 384            | 3072             | 59,880,472 |
| Mixer-B_32 | 32×32      | 768        | 12         | 384            | 3072             | 60,293,428 |
| Mixer-L_16 | 16×16      | 1024       | 24         | 512            | 4096             | 208,196,168 |

```mermaid
flowchart TD
    base["Mixer-B_16
    (Base Model: 16x16 patches)"] --> b32["Mixer-B_32
    (Larger patch size: 32x32)"]
    
    base --> large["Mixer-L_16
    (Larger model: more blocks, 
    wider layers)"]
```

Sources: [vit_jax/configs/models.py:336-367](), [vit_jax/models_test.py:31-33]()

## Configuration Details

The configuration for MLP-Mixer models is defined using `ml_collections.ConfigDict` objects:

### Mixer-B_16 Configuration
```
model_name: 'Mixer-B_16'
patches.size: (16, 16)
hidden_dim: 768
num_blocks: 12
tokens_mlp_dim: 384
channels_mlp_dim: 3072
```

### Mixer-B_32 Configuration
Identical to Mixer-B_16 but with 32×32 patches:
```
model_name: 'Mixer-B_32'
patches.size: (32, 32)
```

### Mixer-L_16 Configuration
Larger variant with more parameters:
```
model_name: 'Mixer-L_16'
patches.size: (16, 16)
hidden_dim: 1024
num_blocks: 24
tokens_mlp_dim: 512
channels_mlp_dim: 4096
```

Sources: [vit_jax/configs/models.py:336-367]()

## Integration with Model Registry

MLP-Mixer models are integrated into the repository's model registry system using the `_register` decorator:

```mermaid
flowchart LR
    subgraph "Model Configuration Registration"
        get_mixer_b16_config["get_mixer_b16_config()"] -->|registers| MODEL_CONFIGS["MODEL_CONFIGS dictionary"]
        get_mixer_b32_config["get_mixer_b32_config()"] -->|registers| MODEL_CONFIGS
        get_mixer_l16_config["get_mixer_l16_config()"] -->|registers| MODEL_CONFIGS
    end
    
    MODEL_CONFIGS -->|lookup by name| get_model["models.get_model()"]
    get_model -->|instantiates| model_instance["MlpMixer instance"]
```

Note that MLP-Mixer models are not registered in the `AUGREG_CONFIGS` dictionary, as indicated in the code:

```python
if 'Mixer' not in name and name not in ('testing', 'ViT-L_32', 'R50+ViT-B_16',
                                       'ViT-H_14'):
  # ...register in AUGREG_CONFIGS
```

Sources: [vit_jax/configs/models.py:29-40](), [vit_jax/configs/models.py:336-367]()

## Usage Example

To instantiate an MLP-Mixer model:

1. Import the necessary modules
2. Use the `get_model` function with the appropriate model name
3. Initialize the model with a random key
4. Apply the model to inputs

Example:
```python
from vit_jax import models
import jax
import jax.numpy as jnp

# Get the model
model = models.get_model('Mixer-B_16', num_classes=1000)

# Initialize with random key
rng = jax.random.PRNGKey(0)
batch_size = 2
images = jnp.ones([batch_size, 224, 224, 3], jnp.float32)
variables = model.init(rng, images, train=False)

# Apply the model
outputs = model.apply(variables, images, train=False)
# outputs shape: (2, 1000)
```

Sources: [vit_jax/models_test.py:62-85]()

## Model Sizes

The table below shows the parameter counts for all MLP-Mixer variants:

| Model Name | Parameter Count |
|------------|----------------|
| Mixer-B_16 | 59,880,472     |
| Mixer-B_32 | 60,293,428     |
| Mixer-L_16 | 208,196,168    |

Sources: [vit_jax/models_test.py:31-33]()

---

# Page: LiT (Locked-image text Tuning)

# LiT (Locked-image text Tuning)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [lit.ipynb](lit.ipynb)
- [model_cards/lit.md](model_cards/lit.md)
- [vit_jax/models_lit.py](vit_jax/models_lit.py)
- [vit_jax/requirements-tpu.txt](vit_jax/requirements-tpu.txt)
- [vit_jax/requirements.txt](vit_jax/requirements.txt)

</details>



LiT (Locked-image text Tuning) is a multimodal model architecture designed to connect image and text modalities by generating embeddings that can be compared across these domains. This page describes the implementation of LiT in the Vision Transformer repository, including its architecture, key components, and usage patterns.

For information about the base Vision Transformer (ViT) model, see [Vision Transformer (ViT)](#2.1). For information about MLP-Mixer, see [MLP-Mixer](#2.2).

## Overview

LiT is a dual-encoder model that processes images and text separately to produce embeddings that exist in the same vector space. This enables powerful zero-shot applications like:

- Classification of images using only text descriptions
- Image-text retrieval (finding images matching a text query or vice versa)
- Cross-modal similarity measurements

The key insight of LiT is to keep the image encoder "locked" (frozen) during training while tuning only the text encoder, allowing the text representations to align with the pretrained image space.

```mermaid
flowchart LR
    img["Images"]
    txt["Text"]
    imgenc["Image Encoder (Locked)"]
    txtenc["Text Encoder (Tuned)"]
    imgemb["Image Embeddings"]
    txtemb["Text Embeddings"]
    sim["Similarity Scores"]

    img --> imgenc
    txt --> txtenc
    imgenc --> imgemb
    txtenc --> txtemb
    imgemb --> sim
    txtemb --> sim
    
    style imgenc fill:#f9f9f9
    style txtenc fill:#f9f9f9
```

Sources: [lit.ipynb:12-13](), [vit_jax/models_lit.py:15-18](), [model_cards/lit.md:1-26]()

## Architecture

LiT consists of two main components: an image tower and a text tower, both implemented as transformer-based architectures.

```mermaid
flowchart TD
    subgraph "LitModel"
        direction TB
        subgraph "Image Tower"
            direction TB
            img["Input Image"] --> preproc["Image Preprocessing"]
            preproc --> VT["VisionTransformer"]
            VT --> imgproj["Optional Linear Projection"]
            imgproj --> imgnorm["L2 Normalization"]
        end
        
        subgraph "Text Tower"
            direction TB
            txt["Input Text"] --> tok["Tokenization"]
            tok --> TM["Text Model (BERT/TextTransformer)"]
            TM --> txtproj["Optional Linear Projection"]
            txtproj --> txtnorm["L2 Normalization"]
        end
        
        imgnorm --> simcalc["Similarity Calculation"]
        txtnorm --> simcalc
        temp["Temperature Parameter"] --> simcalc
    end
    
    style imgnorm fill:#f9f9f9
    style txtnorm fill:#f9f9f9
    style simcalc fill:#f9f9f9
```

Sources: [vit_jax/models_lit.py:109-247](), [model_cards/lit.md:27-37]()

### Image Tower

The image tower is implemented as a Vision Transformer (ViT) model. Key characteristics:

- Takes images of size 224x224x3 as input
- Processes images through a standard ViT architecture (B16 or L16 variants)
- Produces an embedding vector (dimension 768 or 1024)
- The embeddings are L2-normalized
- During contrastive tuning, the image tower parameters are kept frozen ("locked")

### Text Tower

The text tower can be implemented as either:
1. A BERT model (`BertModel` class)
2. A custom text transformer (`TextTransformer` class)

Key characteristics:
- Takes tokenized text inputs (limited to the first 16 tokens)
- For BERT, uses the [CLS] token embedding as the text representation
- For TextTransformer, uses the last token's embedding
- Produces an embedding vector of the same dimension as the image tower
- The embeddings are L2-normalized
- During contrastive tuning, only the text tower is trained

### Temperature Parameter

A learned temperature parameter scales the dot product similarities between image and text embeddings before applying softmax. This is a single trainable parameter that helps calibrate the similarity scores.

Sources: [vit_jax/models_lit.py:38-107](), [vit_jax/models_lit.py:186-247](), [model_cards/lit.md:28-34]()

## Implementation Details

The LiT model is implemented in the `LitModel` class in [vit_jax/models_lit.py](). This class inherits from `flax.linen.Module` and integrates the image and text encoders.

```mermaid
classDiagram
    class LitModel {
        +image: ConfigDict
        +text_model: str
        +text: ConfigDict
        +pp: ConfigDict
        +out_dim: Tuple
        +model_name: str
        +load_variables()
        +get_pp()
        +get_tokenizer()
        +get_image_preprocessing()
        +__call__()
    }
    
    class BertModel {
        +config: str
        +num_classes: Optional[int]
        +__call__()
    }
    
    class TextTransformer {
        +num_classes: int
        +width: int
        +num_layers: int
        +mlp_dim: int
        +num_heads: int
        +dropout_rate: float
        +vocab_size: int
        +__call__()
    }
    
    class VisionTransformer {
        +num_classes: int
        +representation_size: Optional[int]
        +patch_size: int
        +hidden_size: int
        +num_layers: int
        +num_heads: int
        +mlp_dim: int
        +dropout_rate: float
        +attention_dropout_rate: float
        +classifier: str
        +__call__()
    }
    
    LitModel --> BertModel : Uses for text
    LitModel --> TextTransformer : Uses for text
    LitModel --> VisionTransformer : Uses for image
```

Sources: [vit_jax/models_lit.py:38-107](), [vit_jax/models_lit.py:109-247]()

### Key Components

1. **`LitModel` Class**
   - Main class that combines the image and text towers
   - Provides methods for loading pretrained variables and preprocessing inputs

2. **`BertModel` Class**
   - Wraps a BERT encoder from Flaxformer
   - Takes tokenized text as input and outputs embeddings
   - Uses the [CLS] token (first position) as the text representation

3. **`TextTransformer` Class**
   - A simpler alternative to BERT
   - Takes tokenized text as input and outputs embeddings
   - Uses the last token as the text representation

4. **Available Model Variants**
   - `LiT-B16B`: Vision Transformer Base (B16) with BERT Base
   - `LiT-L16L`: Vision Transformer Large (L16) with BERT Large
   - `LiT-L16S`: Vision Transformer Large (L16) with smaller text tower
   - `LiT-L16Ti`: Vision Transformer Large (L16) with tiny text tower

Sources: [lit.ipynb:102-115](), [vit_jax/models_lit.py:35-36](), [model_cards/lit.md:85-92]()

## Model Usage

The LiT model provides several utility methods to simplify its usage:

1. **`load_variables()`**: Loads pretrained model parameters from Cloud Storage or local file
2. **`get_tokenizer()`**: Returns a tokenizer for processing text
3. **`get_image_preprocessing()`**: Returns a function to preprocess images
4. **`get_pp()`**: Returns a preprocessing function for both images and text

The model can be used for various tasks:

### Zero-Shot Classification

For zero-shot classification, you:
1. Create text embeddings for each class using descriptive prompts
2. Compute the image embedding for the target image
3. Calculate similarities between the image and all class embeddings
4. Apply softmax to get class probabilities

### Image-Text Retrieval

For retrieval tasks, you:
1. Compute embeddings for all images in your database
2. Compute the embedding for the text query
3. Find images with embeddings most similar to the text embedding

### Example Workflow

```mermaid
sequenceDiagram
    participant User
    participant LiT as LitModel
    participant Preprocessing
    
    User->>LiT: Initialize model (model_name='LiT-B16B')
    User->>LiT: Load variables from checkpoint
    LiT-->>User: Model variables loaded
    
    User->>LiT: Get tokenizer
    LiT-->>User: Tokenizer function
    User->>LiT: Get image preprocessing function
    LiT-->>User: Image preprocessing function
    
    User->>Preprocessing: Preprocess text
    Preprocessing-->>User: Tokenized text
    User->>Preprocessing: Preprocess images
    Preprocessing-->>User: Preprocessed images
    
    User->>LiT: Feed images and text to model
    LiT-->>User: Image embeddings, text embeddings, and temperature
    
    User->>User: Compute similarities using dot product
    User->>User: Scale by temperature
    User->>User: Apply softmax for probabilities
```

Sources: [lit.ipynb:28-166](), [vit_jax/models_lit.py:133-185]()

## Model Performance and Training

LiT models are pre-trained models that have gone through two stages:

1. **Pre-training**:
   - The image tower is pre-trained on ImageNet-21k
   - The text tower is pre-trained with BERT objectives on BookCorpus and English Wikipedia

2. **Contrastive Tuning**:
   - The image tower is kept "locked" (parameters frozen)
   - Only the text tower is tuned using contrastive learning on image-text pairs
   - Training datasets include CC12M and YFCC100M
   - The objective is to align text representations with the pre-trained image space

### Evaluation Results

LiT models show strong performance on zero-shot classification and image-text retrieval tasks:

| Model | ImageNet Zero-Shot | ImageNet v2 Zero-Shot | CIFAR100 Zero-Shot | MS-COCO Image-to-Text Retrieval |
|-------|-------------------|------------------------|-------------------|---------------------------------|
| B16B_2 | 73.9% | 65.1% | 79.0% | 51.6% |
| L16L | 75.7% | 66.6% | 80.5% | 48.5% |

Sources: [model_cards/lit.md:119-142](), [model_cards/lit.md:76-112]()

## Model Size and Computation Requirements

The published LiT models vary in size and computational requirements:

| Model | Parameters | Size | Inference FLOPS/example |
|-------|------------|------|------------------------|
| B16B_2 | 196M | 474 MB | ~10B |
| L16L | 638M | 2.4 GB | ~30B |

For training, these models required:
- 64 TPUv4 chips
- 0.3-1 days of training time
- 2.7E+19 to 9E+19 total computation (FLOPS)

The models can be deployed on CPU, GPU, or TPU for inference.

Sources: [model_cards/lit.md:85-118]()

## Limitations and Ethical Considerations

When using LiT models, be aware of these limitations:

- The models have only been trained on English text and will fail for most non-English inputs
- The models may replicate biases found in the training datasets
- The models have not been extensively evaluated for fairness across different demographic groups
- The models are primarily intended for research use rather than deployment in production systems

Sources: [model_cards/lit.md:143-172]()

---

# Page: Hybrid Models

# Hybrid Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vit_jax/configs/inference_time.py](vit_jax/configs/inference_time.py)
- [vit_jax/configs/models.py](vit_jax/configs/models.py)
- [vit_jax/inference_time.py](vit_jax/inference_time.py)
- [vit_jax/inference_time_test.py](vit_jax/inference_time_test.py)
- [vit_jax/models_resnet.py](vit_jax/models_resnet.py)
- [vit_jax/models_test.py](vit_jax/models_test.py)

</details>



## Introduction

Hybrid Models in the Vision Transformer (ViT) repository combine Convolutional Neural Networks (specifically ResNet architectures) with Vision Transformers. These models leverage the strengths of both approaches: using convolutional layers to efficiently process and downsample image data, and transformers to model long-range dependencies in the resulting feature maps.

For information about the standard Vision Transformer models, see [Vision Transformer (ViT)](#2.1). For details about other architectures implemented in this repository, see [MLP-Mixer](#2.2) and [LiT](#2.3).

Sources: [vit_jax/configs/models.py:252-300]()

## Architecture Overview

Hybrid models replace the standard patch embedding layer in Vision Transformers with a ResNet-based feature extraction network. Instead of directly splitting the image into patches and linearly projecting them, a ResNet stem and several ResNet stages process the image, producing a downsampled feature map which is then fed into the transformer.

### Hybrid Model Architecture

```mermaid
flowchart LR
    subgraph "Input Processing"
        img["Input Image"]
        conv["Initial Conv + Pool"]
        resnet["ResNet Stages"]
        
        img --> conv --> resnet
    end
    
    subgraph "Transformer Processing"
        reshape["Reshape to Sequence"]
        proj["Linear Projection"]
        pos["Positional Embedding"]
        cls["CLS Token"]
        transformer["Transformer Encoder"]
        
        reshape --> proj
        cls --> concat["Concatenate"]
        proj --> concat
        concat --> pos --> transformer
    end
    
    subgraph "Classification"
        mlp["MLP Head"]
        output["Output"]
        
        transformer --> mlp --> output
    end
    
    resnet --> reshape
```

Sources: [vit_jax/configs/models.py:252-300](), [vit_jax/models_resnet.py:43-106]()

### Detailed Data Flow

```mermaid
flowchart TD
    img["Input Image (H×W×3)"] --> conv1["7×7 Conv, Stride 2"]
    conv1 --> pool["3×3 Max Pool, Stride 2"]
    
    pool --> stage1["ResNet Stage 1: N Bottleneck Blocks"]
    stage1 --> stage2["ResNet Stage 2: N Bottleneck Blocks"]
    stage2 --> stage3["ResNet Stage 3: N Bottleneck Blocks"]
    stage3 -- "Optional" --> stage4["ResNet Stage 4: N Bottleneck Blocks"]
    
    stage3 -- "For 16x downsampling" --> feat16["Feature Maps (H/16×W/16×C)"]
    stage4 -- "For 32x downsampling" --> feat32["Feature Maps (H/32×W/32×C)"]
    
    feat16 & feat32 --> reshape["Reshape to Sequence of Tokens"]
    
    reshape --> proj["Linear Projection to Hidden Size"]
    cls["CLS Token"] --> concat["Concatenate"]
    proj --> concat --> pos["Add Positional Embedding"]
    
    pos --> transformer["Transformer Layers"]
    transformer --> mlp["MLP Head"]
    mlp --> output["Classification Output"]
```

Sources: [vit_jax/models_resnet.py:43-106](), [vit_jax/configs/models.py:252-300]()

## Key Components

### ResNet Stem and Stages

The ResNet portion of hybrid models consists of:

1. **StdConv**: Weight-standardized convolution that subtracts mean and divides by standard deviation
2. **ResidualUnit**: Bottleneck ResNet block with three convolutions and a residual connection
3. **ResNetStage**: Collection of ResidualUnit blocks forming a stage of processing

The downsampling factor of the ResNet component determines the effective patch size:
- For 16x downsampling (e.g., R50+ViT-B_16): Image is reduced to H/16 × W/16
- For 32x downsampling (e.g., R26+ViT-S_32): Image is reduced to H/32 × W/32

Sources: [vit_jax/models_resnet.py:23-106]()

### Configuration Structure

The configuration of a hybrid model includes:

```
config.model_name = 'R50+ViT-B_16'
config.patches.size = (1, 1)  # 1x1 "patches" from ResNet feature maps
config.resnet = {
  num_layers: (3, 4, 9)  # Numbers of blocks in each ResNet stage
  width_factor: 1  # Width multiplier for channels
}
```

Sources: [vit_jax/configs/models.py:273-282]()

## Available Hybrid Models

The repository implements several hybrid models with different configurations:

| Model Name | Description | ResNet Config | Transformer Size | Parameters | Downsampling |
|------------|-------------|---------------|------------------|------------|--------------|
| R+ViT-Ti_16 | ResNet Stem + ViT-Tiny | `()` (stem only) | 192 hidden, 12 layers, 3 heads | 6,337,704 | 16x |
| R50+ViT-B_16 | ResNet50 + ViT-Base | `(3, 4, 9)` | 768 hidden, 12 layers, 12 heads | 98,659,112 | 16x |
| R26+ViT-S_32 | ResNet26 + ViT-Small | `(2, 2, 2, 2)` | 384 hidden, 12 layers, 6 heads | 36,431,912 | 32x |
| R26+ViT-B_32 | ResNet26 + ViT-Base | `(2, 2, 2, 2)` | 768 hidden, 12 layers, 12 heads | 101,383,976 | 32x |
| R50+ViT-L_32 | ResNet50 + ViT-Large | `(3, 4, 6, 3)` | 1024 hidden, 24 layers, 16 heads | 328,994,856 | 32x |

Sources: [vit_jax/configs/models.py:252-328](), [vit_jax/models_test.py:24-54]()

### ResNet Architecture Details

The ResNet architecture options vary by model:

- **ResNet Stem** (R+ViT-Ti_16): Only uses the initial convolution and pooling layers of ResNet
- **ResNet26** (R26+ViT-S_32, R26+ViT-B_32): Uses `(2, 2, 2, 2)` blocks in four stages
- **ResNet50** (R50+ViT-B_16, R50+ViT-L_32): Uses `(3, 4, 9)` or `(3, 4, 6, 3)` blocks

For 16x downsampling models (e.g., R50+ViT-B_16), the configuration uses three ResNet stages for a total downsampling of 2^(1+3)=16x. For 32x downsampling models, four stages are used for 2^(1+4)=32x.

Sources: [vit_jax/configs/models.py:273-328]()

## Implementation Design

The key design elements in the hybrid model implementation include:

### Patch Size and Feature Map Conversion

Unlike standard ViT models which have patch sizes like 16×16 or 32×32, hybrid models set `patches.size = (1, 1)`. This is because the ResNet already downsamples the image, creating feature maps that serve as "pre-processed patches". Each 1×1 patch corresponds to a single spatial location in the ResNet output feature map.

```mermaid
flowchart LR
    subgraph "Standard ViT"
        img1["Image (224×224×3)"] --> patches1["Split into 16×16 Patches\n(14×14×768)"]
        patches1 --> transformer1["Transformer"]
    end
    
    subgraph "Hybrid Model"
        img2["Image (224×224×3)"] --> resnet["ResNet\nDownsampling"]
        resnet --> featmaps["Feature Maps\n(14×14×1024)"]
        featmaps --> project["1×1 Projection\n(14×14×768)"]
        project --> transformer2["Transformer"]
    end
```

Sources: [vit_jax/configs/models.py:275-276](), [vit_jax/configs/models.py:294-295]()

### ResidualUnit Structure

Each ResidualUnit in the ResNet component has the following structure:

```mermaid
flowchart TD
    input["Input"] --> needs_proj{{"Needs Projection?"}}
    
    needs_proj -- "Yes" --> proj_conv["1×1 Conv"]
    proj_conv --> proj_gn["GroupNorm"]
    input --> proj_gn
    
    input --> conv1["1×1 Conv"]
    conv1 --> gn1["GroupNorm"]
    gn1 --> relu1["ReLU"]
    relu1 --> conv2["3×3 Conv"]
    conv2 --> gn2["GroupNorm"]
    gn2 --> relu2["ReLU"]
    relu2 --> conv3["1×1 Conv"]
    conv3 --> gn3["GroupNorm"]
    
    proj_gn -- "Residual" --> add["Add"]
    gn3 --> add
    add --> relu_out["ReLU"]
    relu_out --> output["Output"]
    
    needs_proj -- "No" --> input_residual["Input as Residual"]
    input_residual --> add
```

Sources: [vit_jax/models_resnet.py:43-91]()

## Usage Example

To use a hybrid model, you would select one of the predefined configurations:

```python
# Load the R50+ViT-B_16 hybrid model configuration
from vit_jax.models import get_model

# Create model with 1000 output classes
model = get_model('R50+ViT-B_16', num_classes=1000)
```

Sources: [vit_jax/models_test.py:62-85]()

## Advantages and Use Cases

Hybrid models offer several benefits over pure transformer-based approaches:

1. **Inductive Bias**: The convolutional layers introduce inductive biases about the 2D structure of images
2. **Data Efficiency**: Hybrid models generally require less training data due to the convolutional component
3. **Parameter Efficiency**: For comparable accuracy, hybrid models can use fewer parameters
4. **Feature Extraction**: The ResNet stages act as effective feature extractors before the transformer's global attention

Hybrid models are particularly useful when:
- Training data is limited
- Computational resources are constrained
- Working with high-resolution images where pure attention would be inefficient

Sources: [vit_jax/configs/models.py:252-300]()

## Model Size Comparison

The parameter count of hybrid models can be compared with pure ViT models:

| Model Type | Model Name | Parameters |
|------------|------------|------------|
| Pure ViT | ViT-B_16 | 86,567,656 |
| Hybrid | R50+ViT-B_16 | 98,659,112 |
| Pure ViT | ViT-S_32 | 22,878,952 |
| Hybrid | R26+ViT-S_32 | 36,431,912 |

While hybrid models tend to have more parameters for a comparable variant, they often achieve better performance with less training data.

Sources: [vit_jax/models_test.py:24-54]()

---

# Page: Model Configuration System

# Model Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vit_jax/configs/common.py](vit_jax/configs/common.py)
- [vit_jax/configs/models.py](vit_jax/configs/models.py)
- [vit_jax/models.py](vit_jax/models.py)

</details>



This document provides a technical overview of the model configuration system in the vision_transformer repository. This system enables the creation, registration, and retrieval of configurations for various model architectures including Vision Transformers (ViT), MLP-Mixer, and LiT (Locked-image text Tuning) models.

For information about the model architectures themselves, see [Model Architectures](#2). For details about available model configurations, see [Available Configurations](#3.1).

## Configuration System Overview

The model configuration system is built around two primary configuration dictionaries and a registration mechanism. It provides a framework for defining model architectures with specific parameter sets that can be referenced by name.

```mermaid
flowchart TD
    subgraph "Configuration Registration System"
        RegisterDec["_register Decorator"]
        ConfigFunc["Configuration Functions<br>(get_*_config)"]
        MODEL_CONFIGS["MODEL_CONFIGS Dictionary"]
        AUGREG_CONFIGS["AUGREG_CONFIGS Dictionary"]
        
        ConfigFunc -->|"decorated by"| RegisterDec
        RegisterDec -->|"adds to"| MODEL_CONFIGS
        RegisterDec -->|"adds select configs to"| AUGREG_CONFIGS
    end
    
    subgraph "Model Instantiation"
        GetModel["get_model() Function"]
        ModelClass["Model Classes<br>(VisionTransformer, MlpMixer, LitModel)"]
        
        GetModel -->|"looks up config by name"| MODEL_CONFIGS
        GetModel -->|"instantiates"| ModelClass
        MODEL_CONFIGS -->|"provides parameters to"| ModelClass
    end
```

Sources: [vit_jax/configs/models.py:17-40](), [vit_jax/models.py:33-40]()

## Configuration Storage Mechanisms

The model configuration system maintains two dictionaries:

1. **MODEL_CONFIGS**: Stores configurations for all models, accessible by model name
2. **AUGREG_CONFIGS**: Stores a subset of configurations for AugReg models, with slightly different naming conventions

```mermaid
classDiagram
    class MODEL_CONFIGS {
        "ViT-B_16": ConfigDict
        "ViT-L_16": ConfigDict
        "Mixer-B_16": ConfigDict
        "LiT-B16B": ConfigDict
        ...
    }
    
    class AUGREG_CONFIGS {
        "B_16": ConfigDict
        "L_16": ConfigDict
        ...
    }
    
    class ConfigDict {
        model_name: String
        patches: ConfigDict
        hidden_size: Integer
        transformer: ConfigDict
        ...
    }
    
    MODEL_CONFIGS -- ConfigDict
    AUGREG_CONFIGS -- ConfigDict
```

Sources: [vit_jax/configs/models.py:17-26]()

## Configuration Registration Process

The configuration system uses a decorator pattern to register model configurations:

1. Each configuration function is decorated with the `_register` decorator
2. When the module is imported, the decorator executes and adds the configuration to the appropriate dictionaries
3. The decorator converts the configuration to an immutable (locked) format

```mermaid
sequenceDiagram
    participant ModuleImport as "Module Import"
    participant RegisterDec as "_register Decorator"
    participant ConfigFunc as "get_b16_config()"
    participant ModelConfigs as "MODEL_CONFIGS"
    participant AugregConfigs as "AUGREG_CONFIGS"
    
    ModuleImport->>ConfigFunc: Import triggers execution
    ConfigFunc->>RegisterDec: Decorated function executes
    RegisterDec->>ConfigFunc: Calls the config function
    ConfigFunc-->>RegisterDec: Returns ConfigDict
    RegisterDec->>RegisterDec: Locks the config
    RegisterDec->>ModelConfigs: Adds to MODEL_CONFIGS[name]
    alt not a Mixer and not in exclusion list
        RegisterDec->>RegisterDec: Reformats name
        RegisterDec->>AugregConfigs: Adds to AUGREG_CONFIGS[augreg_name]
    end
```

Sources: [vit_jax/configs/models.py:29-40]()

## Configuration Structure

Model configurations are structured as hierarchical `ConfigDict` objects from the `ml_collections` library. This provides a dictionary-like interface with dot notation access.

### Vision Transformer Configuration Example

```
ConfigDict({
    'model_name': 'ViT-B_16',
    'patches': ConfigDict({'size': (16, 16)}),
    'hidden_size': 768,
    'transformer': ConfigDict({
        'mlp_dim': 3072,
        'num_heads': 12,
        'num_layers': 12,
        'attention_dropout_rate': 0.0,
        'dropout_rate': 0.0
    }),
    'classifier': 'token',
    'representation_size': None
})
```

Sources: [vit_jax/configs/models.py:112-127]()

### MLP-Mixer Configuration Example

```
ConfigDict({
    'model_name': 'Mixer-B_16',
    'patches': ConfigDict({'size': (16, 16)}),
    'hidden_dim': 768,
    'num_blocks': 12,
    'tokens_mlp_dim': 384,
    'channels_mlp_dim': 3072
})
```

Sources: [vit_jax/configs/models.py:336-345]()

### LiT Configuration Example

```
ConfigDict({
    'model_name': 'LiT-B16B',
    'out_dim': (768, 768),
    'image': <ViT-B_16 Config>,
    'text_model': 'bert',
    'text': ConfigDict({'config': 'base'}),
    'pp': ConfigDict({
        'tokenizer_name': 'bert',
        'size': 224,
        'max_len': 16
    })
})
```

Sources: [vit_jax/configs/models.py:374-388]()

## Model Configuration Hierarchies

The configuration system supports inheritance-like relationships where new configurations can be derived from existing ones with modifications.

```mermaid
flowchart TD
    subgraph "Vision Transformer Hierarchies"
        ViT_B16["get_b16_config()<br>ViT-B_16"]
        ViT_B32["get_b32_config()<br>ViT-B_32"]
        ViT_B16_gap["get_b16_gap_norep_config()<br>ViT-B_16-gap-norep"]
        
        ViT_B16 -->|"patch size modified"| ViT_B32
        ViT_B16 -->|"classifier modified"| ViT_B16_gap
    end
    
    subgraph "MLP-Mixer Hierarchies"
        Mixer_B16["get_mixer_b16_config()<br>Mixer-B_16"]
        Mixer_B32["get_mixer_b32_config()<br>Mixer-B_32"]
        
        Mixer_B16 -->|"patch size modified"| Mixer_B32
    end
    
    subgraph "LiT Hierarchies"
        LiT_B16B["get_lit_b16b_config()<br>LiT-B16B"]
        LiT_B16B_2["get_lit_b16b_2_config()<br>LiT-B16B_2"]
        
        LiT_B16B -->|"out_dim modified"| LiT_B16B_2
    end
```

Sources: [vit_jax/configs/models.py:204-209](), [vit_jax/configs/models.py:349-354](), [vit_jax/configs/models.py:392-397]()

## Model Configuration Categories

The configuration system contains definitions for several categories of models:

| Category | Pattern | Examples | Key Parameters |
|----------|---------|----------|----------------|
| Vision Transformers | ViT-{size}_{patch} | ViT-B_16, ViT-L_32 | hidden_size, transformer.num_layers, transformer.num_heads |
| GAP Variants | ViT-{size}_{patch}-gap-norep | ViT-B_16-gap-norep | classifier='gap', representation_size=None |
| Hybrid Models | R{resnet_size}+ViT-{size}_{patch} | R50+ViT-B_16 | patches.size=(1,1), resnet.num_layers |
| MLP-Mixer | Mixer-{size}_{patch} | Mixer-B_16, Mixer-L_16 | hidden_dim, num_blocks, tokens_mlp_dim |
| LiT Models | LiT-{img_size}{text_size} | LiT-B16B, LiT-L16S | image, text_model, text, pp |

Sources: [vit_jax/configs/models.py:73-456]()

## Model Instantiation Process

The `get_model` function in `models.py` handles the instantiation of models using the registered configurations:

```mermaid
flowchart TD
    Start["get_model(name, **kw)"] --> NameCheck{"What's the name<br>prefix?"}
    
    NameCheck -->|"Mixer-"| MixerCreate["MlpMixer(\n  **MODEL_CONFIGS[name],\n  **kw\n)"]
    NameCheck -->|"LiT-"| LitCreate["LitModel(\n  **MODEL_CONFIGS[name],\n  **kw\n)"]
    NameCheck -->|"Other"| VitCreate["VisionTransformer(\n  **MODEL_CONFIGS[name],\n  **kw\n)"]
    
    MixerCreate --> Return["Return Model Instance"]
    LitCreate --> Return
    VitCreate --> Return
```

Sources: [vit_jax/models.py:33-40]()

## Integration with Dataset Configuration

The model configuration system integrates with dataset configurations through the `with_dataset` function in `common.py`:

```mermaid
flowchart LR
    ModelConfig["Model ConfigDict"] --> WithDataset["with_dataset(config, dataset)"]
    DatasetPresets["DATASET_PRESETS"] --> WithDataset
    WithDataset --> CombinedConfig["Final ConfigDict<br>(Model + Dataset Parameters)"]
```

Sources: [vit_jax/configs/common.py:84-115]()

## Key Configuration Parameters

The following table summarizes key configuration parameters used across different model architectures:

| Parameter | Used In | Description |
|-----------|---------|-------------|
| model_name | All | Identifier used as key in MODEL_CONFIGS |
| patches.size | All | Tuple specifying patch dimensions (height, width) |
| hidden_size | ViT | Size of the transformer hidden layer |
| transformer.mlp_dim | ViT | Size of the MLP hidden layer in transformer |
| transformer.num_heads | ViT | Number of attention heads |
| transformer.num_layers | ViT | Number of transformer layers |
| classifier | ViT | Type of classification head ('token' or 'gap') |
| representation_size | ViT | Size of representation layer (None = no layer) |
| hidden_dim | Mixer | Size of the hidden dimension |
| num_blocks | Mixer | Number of MLP-Mixer blocks |
| tokens_mlp_dim | Mixer | MLP dimension for token mixing |
| channels_mlp_dim | Mixer | MLP dimension for channel mixing |
| out_dim | LiT | Output dimensions for image and text encoders |
| text_model | LiT | Type of text encoder ('bert' or 'text_transformer') |

Sources: [vit_jax/configs/models.py:73-456]()

## Conclusion

The Model Configuration System provides a flexible and extensible framework for defining and managing model architectures in the vision_transformer repository. By using a registration-based approach with central configuration dictionaries, the system allows for easy access to predefined model configurations and supports the creation of new configurations through inheritance-like patterns.

For details on the specific configurations available, refer to [Available Configurations](#3.1). For guidance on creating custom configurations, see [Custom Configurations](#3.2).

---

# Page: Available Configurations

# Available Configurations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vit_jax/configs/augreg.py](vit_jax/configs/augreg.py)
- [vit_jax/configs/mixer_base16_cifar10.py](vit_jax/configs/mixer_base16_cifar10.py)
- [vit_jax/configs/models.py](vit_jax/configs/models.py)
- [vit_jax/configs/vit.py](vit_jax/configs/vit.py)

</details>



This page documents all available model configurations in the Vision Transformer (ViT) repository and their parameters. These configurations serve as predefined settings for creating different model architectures including Vision Transformers, MLP-Mixers, and LiT models. For information about creating custom configurations, see [Custom Configurations](#3.2).

## Configuration System Overview

The model configuration system is built around two main dictionaries:

1. `MODEL_CONFIGS`: Contains all model configurations indexed by model name
2. `AUGREG_CONFIGS`: Contains a subset of configurations specifically for models from the AugReg paper

```mermaid
flowchart TD
    subgraph "Configuration System"
        register["_register Decorator"]
        MODEL_CONFIGS["MODEL_CONFIGS Dictionary"]
        AUGREG_CONFIGS["AUGREG_CONFIGS Dictionary"]
        config_funcs["Configuration Functions<br>(get_*_config)"]
        
        register -->|"Decorates"| config_funcs
        config_funcs -->|"Populates"| MODEL_CONFIGS
        config_funcs -->|"Selectively<br>populates"| AUGREG_CONFIGS
    end
    
    subgraph "Model Creation"
        get_model["get_model()"]
        MODEL_CONFIGS -->|"Lookup by name"| get_model
        AUGREG_CONFIGS -->|"Lookup by name"| get_model
        get_model -->|"Creates"| model_instance["Model Instance"]
    end
```

Sources: [vit_jax/configs/models.py:17-26](), [vit_jax/configs/models.py:29-40]()

## Available Model Families

The repository offers configurations for five main model families:

```mermaid
flowchart LR
    subgraph "Model Families"
        direction TB
        vit["Vision Transformer (ViT)"]
        hybrid["Hybrid Models (ResNet+ViT)"]
        gap["GAP Variants"]
        mixer["MLP-Mixer"]
        lit["LiT Models"]
    end
    
    vit -->|"Variants"| vit_variants["ViT-Ti/16<br>ViT-S/16<br>ViT-B/16<br>ViT-L/16<br>ViT-B/32<br>ViT-L/32<br>ViT-B/8<br>ViT-H/14"]
    hybrid -->|"Variants"| hybrid_variants["R+ViT-Ti/16<br>R50+ViT-B/16<br>R26+ViT-B/32<br>R26+ViT-S/32<br>R50+ViT-L/32"]
    gap -->|"Variants"| gap_variants["ViT-S/16-gap-norep<br>ViT-B/16-gap-norep<br>ViT-S/32-gap-norep<br>ViT-B/32-gap-norep"]
    mixer -->|"Variants"| mixer_variants["Mixer-B/16<br>Mixer-B/32<br>Mixer-L/16"]
    lit -->|"Variants"| lit_variants["LiT-B16B<br>LiT-B16B_2<br>LiT-L16L<br>LiT-L16S<br>LiT-L16Ti"]
```

Sources: [vit_jax/configs/models.py:75-456]()

### Naming Convention

Model names follow specific patterns that indicate their architecture and key parameters:

- **ViT models**: `ViT-{size}_{patch_size}`
  - Size: Ti (tiny), S (small), B (base), L (large), H (huge)
  - Patch size: 8, 16, or 32
  
- **Hybrid models**: `R{resnet_layers}+ViT-{size}_{patch_size}`
  - R50 = ResNet50, R26 = ResNet26

- **GAP variants**: `ViT-{size}_{patch_size}-gap-norep`
  - Uses global average pooling instead of class token

- **MLP-Mixer**: `Mixer-{size}_{patch_size}`
  - Size: B (base), L (large)
  
- **LiT models**: `LiT-{image_size}{text_size}`
  - Image size: B (base), L (large)
  - Text size: B (BERT base), L (BERT large), S (small custom), Ti (tiny custom)

Sources: [vit_jax/configs/models.py:75-456]()

## Vision Transformer (ViT) Configurations

### Base ViT Variants

The repository includes various ViT model sizes with different patch sizes:

| Model Name | Patch Size | Hidden Size | MLP Dim | Heads | Layers | Description |
|------------|------------|-------------|---------|-------|--------|-------------|
| ViT-Ti/16  | 16×16      | 192         | 768     | 3     | 12     | Tiny variant |
| ViT-S/16   | 16×16      | 384         | 1536    | 6     | 12     | Small variant |
| ViT-B/16   | 16×16      | 768         | 3072    | 12    | 12     | Base variant |
| ViT-L/16   | 16×16      | 1024        | 4096    | 16    | 24     | Large variant |
| ViT-H/14   | 14×14      | 1280        | 5120    | 16    | 32     | Huge variant |
| ViT-B/8    | 8×8        | 768         | 3072    | 12    | 12     | Base with smaller patches |
| ViT-S/32   | 32×32      | 384         | 1536    | 6     | 12     | Small with larger patches |
| ViT-B/32   | 32×32      | 768         | 3072    | 12    | 12     | Base with larger patches |
| ViT-L/32   | 32×32      | 1024        | 4096    | 16    | 24     | Large with larger patches |

Sources: [vit_jax/configs/models.py:74-228]()

### GAP Variants

These models use global average pooling instead of the class token for classification:

| Model Name | Base Model | Classification Method |
|------------|------------|------------------------|
| ViT-S/16-gap-norep | ViT-S/16 | Global Average Pooling |
| ViT-B/16-gap-norep | ViT-B/16 | Global Average Pooling |
| ViT-S/32-gap-norep | ViT-S/32 | Global Average Pooling |
| ViT-B/32-gap-norep | ViT-B/32 | Global Average Pooling |

Sources: [vit_jax/configs/models.py:166-249]()

## Hybrid Model Configurations

Hybrid models combine a ResNet backbone with a Vision Transformer:

| Model Name | ResNet Layers | Effective Patch Size | ViT Hidden Size |
|------------|---------------|----------------------|-----------------|
| R+ViT-Ti/16 | () (stem only) | 16 (8×8 after stem) | 192 |
| R50+ViT-B/16 | (3, 4, 9) | 16 (1×1 after ResNet) | 768 |
| R26+ViT-B/32 | (2, 2, 2, 2) | 32 (1×1 after ResNet) | 768 |
| R26+ViT-S/32 | (2, 2, 2, 2) | 32 (1×1 after ResNet) | 384 |
| R50+ViT-L/32 | (3, 4, 6, 3) | 32 (1×1 after ResNet) | 1024 |

Sources: [vit_jax/configs/models.py:252-328]()

## MLP-Mixer Configurations

MLP-Mixer models replace attention mechanisms with MLPs:

| Model Name | Patch Size | Hidden Dim | Num Blocks | Tokens MLP Dim | Channels MLP Dim |
|------------|------------|------------|------------|----------------|------------------|
| Mixer-B/16 | 16×16      | 768        | 12         | 384            | 3072             |
| Mixer-B/32 | 32×32      | 768        | 12         | 384            | 3072             |
| Mixer-L/16 | 16×16      | 1024       | 24         | 512            | 4096             |

Sources: [vit_jax/configs/models.py:331-367]()

## LiT Model Configurations

LiT (Locked-image text Tuning) models combine an image tower with a text tower:

| Model Name | Image Tower | Text Tower | Output Dimension | Text Model Type |
|------------|-------------|------------|------------------|-----------------|
| LiT-B16B   | ViT-B/16    | BERT base  | (768, 768)       | bert            |
| LiT-B16B_2 | ViT-B/16    | BERT base  | (None, 768)      | bert            |
| LiT-L16L   | ViT-L/16    | BERT large | (None, 1024)     | bert            |
| LiT-L16S   | ViT-L/16    | Custom small | (None, 1024)   | text_transformer |
| LiT-L16Ti  | ViT-L/16    | Custom tiny | (None, 1024)    | text_transformer |

Sources: [vit_jax/configs/models.py:370-456]()

## Configuration Parameters Reference

Models use `ml_collections.ConfigDict` to define their configurations. Here are the key parameters:

### Common ViT Parameters

- `model_name`: Identifier string for the model
- `patches.size`: Size of image patches (e.g., (16, 16))
- `hidden_size`: Dimension of the transformer embeddings
- `transformer.mlp_dim`: Dimension of the MLP layers in transformer blocks
- `transformer.num_heads`: Number of attention heads
- `transformer.num_layers`: Number of transformer blocks
- `transformer.attention_dropout_rate`: Dropout rate for attention
- `transformer.dropout_rate`: Dropout rate for transformer blocks
- `classifier`: Type of classifier ('token', 'gap', or 'unpooled')
- `representation_size`: If not None, adds a linear layer after the encoder

### Hybrid Model Parameters

- `resnet.num_layers`: Tuple of integers specifying number of blocks per stage
- `resnet.width_factor`: Width multiplier for the ResNet

### MLP-Mixer Parameters

- `hidden_dim`: Dimension of the hidden layers
- `num_blocks`: Number of MLP-Mixer blocks
- `tokens_mlp_dim`: Dimension of token-mixing MLP
- `channels_mlp_dim`: Dimension of channel-mixing MLP

### LiT Parameters

- `out_dim`: Projection dimensions for image and text features
- `image`: Image tower configuration (references a ViT config)
- `text_model`: Type of text model ('bert' or 'text_transformer')
- `text`: Text tower parameters (varies by text_model)
- `pp`: Preprocessing parameters for images and text

Sources: [vit_jax/configs/models.py:43-456]()

## Accessing Configurations

Configurations can be accessed in two main ways:

1. Directly from the `MODEL_CONFIGS` or `AUGREG_CONFIGS` dictionaries:

```python
from vit_jax.configs import models
config = models.MODEL_CONFIGS['ViT-B_16']
```

2. Using the configuration functions:

```python
from vit_jax.configs import models
config = models.get_b16_config()
```

### Usage in Training Scripts

Configurations are used in training scripts to define the model architecture:

```mermaid
flowchart LR
    subgraph "Training Pipeline"
        config_source["Configuration Source<br>(models.py)"]
        config_files["Configuration Files<br>(vit.py, augreg.py, etc.)"]
        main["main.py"]
        train["train_and_evaluate()"]
        
        config_source -->|"Import"| config_files
        config_files -->|"Provide model<br>configuration"| main
        main -->|"Pass configuration"| train
    end
```

Examples of using configurations in training:

1. Fine-tuning a ViT model:
```
python -m vit_jax.main --workdir=/tmp/vit \
    --config=$(pwd)/vit_jax/configs/vit.py:b16,cifar10 \
    --config.pretrained_dir='gs://vit_models/imagenet21k'
```

2. Fine-tuning an AugReg model:
```
python -m vit_jax.main --workdir=/tmp/vit \
    --config=$(pwd)/vit_jax/configs/augreg.py:R_Ti_16 \
    --config.dataset=oxford_iiit_pet \
    --config.base_lr=0.01
```

Sources: [vit_jax/configs/vit.py:15-38](), [vit_jax/configs/augreg.py:15-69](), [vit_jax/configs/mixer_base16_cifar10.py:21-30]()

---

# Page: Custom Configurations

# Custom Configurations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vit_jax/configs/common.py](vit_jax/configs/common.py)
- [vit_jax/configs/mixer_base16_cifar10.py](vit_jax/configs/mixer_base16_cifar10.py)
- [vit_jax/configs/models.py](vit_jax/configs/models.py)

</details>



## Purpose and Scope

This document explains how to create and use custom model configurations in the Vision Transformer (ViT) codebase. It covers the configuration system architecture, how to define custom model architectures, and how to combine these with training parameters for your specific use cases. For information about available pre-defined model configurations, see [Available Configurations](#3.1).

## Configuration System Overview

The ViT codebase uses a hierarchical configuration system built on `ml_collections.ConfigDict` to define model architectures and training parameters. This allows for flexible, modular, and reusable definitions.

### Configuration Types

There are two main types of configurations used in the codebase:

1. **Model Configurations**: Define the architecture and parameters of models (ViT, MLP-Mixer, LiT)
2. **Training Configurations**: Define training parameters, dataset handling, and optimization settings

```mermaid
flowchart TD
    subgraph "Configuration System"
        MODEL_CONFIGS[(MODEL_CONFIGS Dictionary)]
        AUGREG_CONFIGS[(AUGREG_CONFIGS Dictionary)]
        register["_register Decorator"]
        
        model_funcs["Model Config Functions"]
        register -->|"decorates"| model_funcs
        model_funcs -->|"adds to"| MODEL_CONFIGS
        model_funcs -->|"some added to"| AUGREG_CONFIGS
        
        training_config["Common Training Config"]
        dataset_presets["DATASET_PRESETS"]
        
        training_config -.->|"combined via"| with_dataset
        dataset_presets -.->|"used by"| with_dataset
        with_dataset -.->|"produces"| complete_config["Complete Config"]
    end
    
    complete_config -->|"used by"| train["train_and_evaluate()"]
```

Sources: [vit_jax/configs/models.py:17-40](), [vit_jax/configs/common.py:20-81](), [vit_jax/configs/common.py:84-115]()

## Model Configuration System

Model configurations define the architecture of the various supported models. These are stored in dictionaries that serve as registries:

- `MODEL_CONFIGS`: Maps model names to their configurations
- `AUGREG_CONFIGS`: Maps AugReg model names to their configurations

The `_register` decorator automatically adds configurations to these dictionaries when defined.

```mermaid
classDiagram
    class ConfigDict {
        model_name: String
        patches: ConfigDict
        hidden_size: Int
        transformer: ConfigDict
        classifier: String
        representation_size: Int|None
    }
    
    class TransformerConfig {
        mlp_dim: Int
        num_heads: Int
        num_layers: Int
        attention_dropout_rate: Float
        dropout_rate: Float
    }
    
    class PatchConfig {
        size: Tuple(Int, Int)
    }
    
    ConfigDict *-- TransformerConfig: transformer
    ConfigDict *-- PatchConfig: patches
    
    class MODEL_CONFIGS {
        "ViT-B_16": ConfigDict
        "ViT-L_16": ConfigDict
        "Mixer-B_16": ConfigDict
        "LiT-B16B": ConfigDict
        ...
    }
    
    MODEL_CONFIGS o-- ConfigDict: contains
```

Sources: [vit_jax/configs/models.py:17-40](), [vit_jax/configs/models.py:112-127]()

## Creating Custom Model Configurations

### Basic Approach

To create a custom model configuration:

1. Define a function that returns a `ConfigDict` with the required parameters
2. Use the `_register` decorator to register it in the model registries
3. Set a unique `model_name` in the configuration

### Required Parameters for Different Model Types

#### For Vision Transformer (ViT) Models

```
- model_name: Unique identifier
- patches: Size of image patches (e.g., (16, 16))
- hidden_size: Embedding dimension
- transformer:
  - mlp_dim: MLP hidden dimension
  - num_heads: Number of attention heads
  - num_layers: Number of transformer blocks
  - attention_dropout_rate: Dropout rate in attention
  - dropout_rate: Dropout rate
- classifier: Token type ('token', 'gap', or 'unpooled')
- representation_size: Size of representation layer (or None)
```

Sources: [vit_jax/configs/models.py:112-127](), [vit_jax/configs/models.py:74-163]()

#### For MLP-Mixer Models

```
- model_name: Unique identifier
- patches: Size of image patches
- hidden_dim: Hidden dimension
- num_blocks: Number of mixer blocks
- tokens_mlp_dim: Token-mixing MLP dimension
- channels_mlp_dim: Channel-mixing MLP dimension
```

Sources: [vit_jax/configs/models.py:336-345](), [vit_jax/configs/models.py:330-367]()

#### For LiT Models

```
- model_name: Unique identifier
- out_dim: Output dimensions for image and text encoders
- image: Vision model configuration
- text_model: Text model type
- text: Text model configuration
- pp: Preprocessing configuration
```

Sources: [vit_jax/configs/models.py:374-388](), [vit_jax/configs/models.py:370-456]()

### Example: Custom ViT Configuration

Here's an example of creating a custom ViT configuration:

```python
@_register
def get_my_custom_vit_config():
  """Returns my custom ViT configuration."""
  config = ml_collections.ConfigDict()
  config.model_name = 'ViT-Custom'
  config.patches = ml_collections.ConfigDict({'size': (16, 16)})
  config.hidden_size = 512  # Custom embedding dimension
  config.transformer = ml_collections.ConfigDict()
  config.transformer.mlp_dim = 2048
  config.transformer.num_heads = 8
  config.transformer.num_layers = 8
  config.transformer.attention_dropout_rate = 0.1
  config.transformer.dropout_rate = 0.1
  config.classifier = 'token'
  config.representation_size = None
  return config
```

### Deriving from Existing Configurations

A more efficient approach is to modify an existing configuration:

```python
@_register
def get_my_derived_config():
  """Returns a ViT-B/16 with modified dropout rates."""
  config = get_b16_config()  # Start with B/16 configuration
  config.model_name = 'ViT-B_16-custom'  # Change the name
  config.transformer.attention_dropout_rate = 0.2  # Customize parameters
  config.transformer.dropout_rate = 0.2
  return config
```

Sources: [vit_jax/configs/models.py:166-183](), [vit_jax/configs/models.py:194-196]()

## Combining with Training Configuration

To use a custom model configuration for training, you need to combine it with training parameters:

```python
import ml_collections
from vit_jax.configs import common
from vit_jax.configs import models

def get_config():
  """Returns config for training a custom model on CIFAR-10."""
  config = common.get_config()  # Get default training config
  config.model = models.MODEL_CONFIGS['ViT-Custom']  # Use your custom model
  
  # Set training parameters
  config.dataset = 'cifar10'
  config.total_steps = 10_000
  config.batch = 256
  config.base_lr = 0.01
  
  # Set preprocessing parameters
  config.pp = ml_collections.ConfigDict({
      'train': 'train[:98%]',
      'test': 'test',
      'crop': 224
  })
  
  return config
```

Alternatively, you can use the `with_dataset()` helper to apply dataset presets:

```python
def get_config():
  config = common.get_config()
  config.model = models.MODEL_CONFIGS['ViT-Custom']
  return common.with_dataset(config, 'cifar10')
```

Sources: [vit_jax/configs/common.py:20-81](), [vit_jax/configs/common.py:84-115](), [vit_jax/configs/mixer_base16_cifar10.py:21-30]()

## Advanced Configuration Patterns

### Creating Hybrid Models

Hybrid models combine CNN backbones (like ResNet) with transformers. To create a custom hybrid model:

```python
@_register
def get_my_custom_hybrid_config():
  """Returns a custom ResNet + ViT configuration."""
  config = get_b16_config()  # Start with a base ViT config
  config.model_name = 'R18+ViT-B_16-custom'
  config.patches.size = (1, 1)  # Use 1x1 patches with ResNet
  
  # Define the ResNet configuration
  config.resnet = ml_collections.ConfigDict()
  config.resnet.num_layers = (2, 2, 2, 1)  # ~ResNet18 structure
  config.resnet.width_factor = 1
  
  return config
```

Sources: [vit_jax/configs/models.py:252-328]()

### Configuration for Different Input Resolutions

To adapt models for different input resolutions, modify the patch size or add preprocessing parameters:

```python
@_register
def get_high_res_vit_config():
  """Returns a ViT-B/32 configuration for high-resolution images."""
  config = get_b32_config()
  config.model_name = 'ViT-B_32-highres'
  
  # Add preprocessing for high-resolution images
  config.pp = ml_collections.ConfigDict()
  config.pp.size = 448  # Higher resolution input
  
  return config
```

### Configuring a Complete Training Run

```mermaid
flowchart TD
    subgraph "Custom Configuration Process"
        step1["1. Define Custom Model Config"]
        step2["2. Register with _register"]
        step3["3. Create Training Config"]
        step4["4. Combine with Dataset Settings"]
        step5["5. Use in train_and_evaluate"]
        
        step1 --> step2
        step2 --> step3
        step3 --> step4
        step4 --> step5
    end
    
    subgraph "Available Configuration Options"
        model_params["Model Parameters:
        - Architecture (ViT/Mixer/LiT)
        - Sizes (hidden_size, mlp_dim)
        - Depth (num_layers, num_heads)
        - Regularization (dropout_rate)"]
        
        train_params["Training Parameters:
        - Batch size
        - Learning rate
        - Schedule (warmup, decay)
        - Steps (total, eval_every)"]
        
        dataset_params["Dataset Parameters:
        - Source (TFDS/directory)
        - Splits (train/test)
        - Preprocessing (crop, resize)"]
    end
    
    step1 -.-> model_params
    step3 -.-> train_params
    step4 -.-> dataset_params
```

Sources: [vit_jax/configs/models.py:29-40](), [vit_jax/configs/common.py:20-81](), [vit_jax/configs/common.py:84-115]()

## Practical Examples

### Example 1: Custom ViT for Medical Imaging

```python
@_register
def get_medical_vit_config():
  """Returns a ViT for medical images with smaller patches."""
  config = ml_collections.ConfigDict()
  config.model_name = 'ViT-Med'
  config.patches = ml_collections.ConfigDict({'size': (8, 8)})  # Smaller patches
  config.hidden_size = 384
  config.transformer = ml_collections.ConfigDict()
  config.transformer.mlp_dim = 1536
  config.transformer.num_heads = 6
  config.transformer.num_layers = 12
  config.transformer.attention_dropout_rate = 0.0
  config.transformer.dropout_rate = 0.1
  config.classifier = 'token'
  config.representation_size = None
  return config
```

### Example 2: Custom Training Configuration for Limited Resources

```python
def get_efficient_training_config():
  """Returns a config for training with limited compute resources."""
  config = common.get_config()
  config.model = models.MODEL_CONFIGS['ViT-S_16']  # Use smaller model
  
  # Efficient training settings
  config.batch = 64  # Smaller batch size
  config.accum_steps = 4  # Gradient accumulation
  config.base_lr = 0.01
  config.eval_every = 500  # Less frequent evaluation
  config.checkpoint_every = 2000  # Less frequent checkpointing
  
  return common.with_dataset(config, 'cifar10')
```

## Troubleshooting Custom Configurations

| Issue | Possible Solution |
|-------|-------------------|
| Model not found in registry | Ensure your custom config function is decorated with `@_register` |
| Memory errors during training | Reduce batch size, model size, or use gradient accumulation (`accum_steps`) |
| Conflicts with existing model names | Use a unique `model_name` for your custom configuration |
| Training instability | Adjust learning rate, warmup steps, or regularization (dropout rates) |
| Poor convergence | Check preprocessing, adjust model size or depth, modify learning rate schedule |

## Summary

Custom configurations allow you to tailor Vision Transformer models to your specific needs. By leveraging the configuration system in this codebase, you can:

1. Create custom model architectures by defining new configuration functions
2. Modify existing architectures for different use cases
3. Combine model configurations with training parameters for complete experiments
4. Register custom configurations for reuse across experiments

This flexible configuration system is one of the key features of the Vision Transformer implementation, enabling rapid experimentation with different model architectures and training regimes.

---

# Page: Data Pipeline

# Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vit_jax/input_pipeline.py](vit_jax/input_pipeline.py)
- [vit_jax/preprocess.py](vit_jax/preprocess.py)
- [vit_jax/preprocess_test.py](vit_jax/preprocess_test.py)

</details>



This document describes the data pipeline system in the Vision Transformer (ViT) JAX repository. The data pipeline is responsible for loading, preprocessing, and optimizing data for training and evaluation of Vision Transformer, MLP-Mixer, and LiT models. For information about training these models, see [Training System](#5).

## Overview

The data pipeline provides a unified interface for working with different data sources while offering consistent preprocessing, batching, and device distribution capabilities. It supports both TensorFlow Datasets (TFDS) and custom directory-based datasets.

```mermaid
flowchart TD
    subgraph "Data Sources"
        tfds["TensorFlow Datasets"]
        dir["Custom Directories"]
    end
    
    subgraph "Data Loading"
        get_datasets["get_datasets()"]
        get_tfds["get_data_from_tfds()"]
        get_dir["get_data_from_directory()"]
    end
    
    subgraph "Preprocessing"
        preprocessing["Image Preprocessing"]
        augmentation["Data Augmentation"]
    end
    
    subgraph "Optimization"
        batching["Batching"]
        sharding["Device Sharding"]
        prefetching["Prefetching"]
    end
    
    tfds --> get_datasets
    dir --> get_datasets
    
    get_datasets --> |"train data"| get_tfds
    get_datasets --> |"test data"| get_tfds
    get_datasets --> |"train data"| get_dir
    get_datasets --> |"test data"| get_dir
    
    get_tfds --> preprocessing
    get_dir --> preprocessing
    preprocessing --> augmentation
    augmentation --> batching
    batching --> sharding
    sharding --> prefetching
```

Sources: [vit_jax/input_pipeline.py:82-104]()

## Data Sources

The pipeline supports two types of data sources:

1. **TensorFlow Datasets (TFDS)** - Standard datasets accessed through the TFDS API
2. **Custom Directory-based Datasets** - Image datasets organized in directories by class

### TFDS Datasets

TFDS datasets are accessed by name (e.g., "imagenet2012") and are automatically downloaded and prepared if needed.

### Directory-based Datasets

For custom datasets, the pipeline expects a specific directory structure:

```
dataset_root/
├── train/
│   ├── class1/
│   │   ├── image1.jpg
│   │   ├── image2.jpg
│   │   └── ...
│   ├── class2/
│   │   └── ...
│   └── ...
└── test/
    ├── class1/
    │   └── ...
    └── ...
```

Sources: [vit_jax/input_pipeline.py:85-102]()

## Dataset Information Retrieval

The pipeline includes functions to retrieve metadata about datasets:

```mermaid
flowchart TD
    subgraph "Dataset Info API"
        get_dataset_info["get_dataset_info()"]
        get_tfds_info["get_tfds_info()"]
        get_directory_info["get_directory_info()"]
    end
    
    config["Configuration"] --> get_dataset_info
    get_dataset_info --> |"TFDS dataset"| get_tfds_info
    get_dataset_info --> |"Directory dataset"| get_directory_info
    
    get_tfds_info --> info["Dataset Information"]
    get_directory_info --> info
    
    info --> |"Contains"| num_examples["num_examples"]
    info --> |"Contains"| num_classes["num_classes"]
    info --> |"Contains"| int2str["int2str function"]
    info --> |"Contains"| examples_glob["examples_glob"]
```

Sources: [vit_jax/input_pipeline.py:36-79]()

## Data Loading Process

The main entry point for the data pipeline is the `get_datasets()` function, which returns preprocessed training and test datasets based on the provided configuration.

### Loading From TFDS

When loading from TFDS:

1. The function builds the TFDS dataset
2. Downloads and prepares the data if necessary
3. Creates dataset splits based on configuration
4. Processes the data through preprocessing and optimization steps

### Loading From Directories

When loading from directories:

1. The function lists all image files in the specified directories
2. Maps class names to labels
3. Processes the data through preprocessing and optimization steps

Sources: [vit_jax/input_pipeline.py:106-162]()

## Data Preprocessing

The data pipeline includes comprehensive preprocessing for both images and text (for LiT models).

### Image Preprocessing

During training, images undergo the following preprocessing:

1. Random cropping using `sample_distorted_bounding_box`
2. Resize to the specified image size
3. Random horizontal flipping (50% probability)
4. Normalization to the range [-1, 1]

During evaluation:
1. Simple resize to the specified image size
2. Normalization to the range [-1, 1]

```mermaid
flowchart LR
    subgraph "Training Preprocessing"
        train_img["Input Image"]
        random_crop["Random Crop"]
        train_resize["Resize"]
        flip["Random Flip"]
        train_norm["Normalize"]
    end
    
    subgraph "Evaluation Preprocessing"
        eval_img["Input Image"]
        eval_resize["Resize"]
        eval_norm["Normalize"]
    end
    
    train_img --> random_crop
    random_crop --> train_resize
    train_resize --> flip
    flip --> train_norm
    
    eval_img --> eval_resize
    eval_resize --> eval_norm
```

Sources: [vit_jax/input_pipeline.py:164-216]()

### Text Preprocessing (LiT Models)

For LiT models, the pipeline includes text tokenization:

1. **BertTokenizer**: For BERT-based tokenization with CLS token prepending
2. **SentencepieceTokenizer**: For SentencePiece tokenization with EOS token handling

The text preprocessing converts raw text to token IDs suitable for model input.

Sources: [vit_jax/preprocess.py:16-222]()

## Pipeline Optimization

The data pipeline includes several optimizations for efficient training:

### Batching

Data is batched according to the specified batch size in the configuration, with different batch sizes for training and evaluation.

### Device Sharding

The pipeline automatically shards data across available devices:

1. Detects the number of local devices
2. Reshapes the data to match the device configuration
3. Each device receives a portion of the batch

```mermaid
flowchart LR
    batch["Batch (batch_size)"] --> reshape["Reshape for Devices"]
    reshape --> shard1["Device 1\nbatch_size/num_devices"]
    reshape --> shard2["Device 2\nbatch_size/num_devices"]
    reshape --> shardN["Device N\nbatch_size/num_devices"]
```

Sources: [vit_jax/input_pipeline.py:225-238]()

### Prefetching

Data is prefetched to the device to overlap computation with data transfer:

1. `prefetch(1)` at the dataset level keeps one batch ready
2. `prefetch_to_device()` function transfers data to device memory ahead of computation

Sources: [vit_jax/input_pipeline.py:243-250]()

## Configuration Options

The data pipeline is configured through a config object with the following key parameters:

| Parameter | Description |
|-----------|-------------|
| `dataset` | Name of TFDS dataset or path to directory dataset |
| `batch` | Batch size for training |
| `batch_eval` | Batch size for evaluation |
| `pp['crop']` | Target image size after cropping/resizing |
| `pp['train']` | Dataset split for training |
| `pp['test']` | Dataset split for testing |
| `shuffle_buffer` | Size of shuffle buffer |
| `tfds_data_dir` | Directory for TFDS dataset storage |
| `tfds_manual_dir` | Directory for manual TFDS downloads |

Sources: [vit_jax/input_pipeline.py:82-104]()

## Common Use Patterns

### Basic Usage

The typical usage pattern involves:

1. Create a configuration object with dataset and preprocessing parameters
2. Call `get_datasets()` to get training and test datasets
3. Use the datasets for model training and evaluation

```
# Pseudo-code example
config = get_config()
config.dataset = "imagenet2012"
config.batch = 512
config.batch_eval = 512
config.pp = {
    'train': 'train',
    'test': 'validation',
    'crop': 384
}

ds_train, ds_test = get_datasets(config)
```

### Handling Memory Constraints

For large datasets, the pipeline includes memory optimization:

1. TFDS datasets use `SkipDecoding` to defer image decoding until after shuffling
2. A `MAX_IN_MEMORY` constant (default: 200,000) helps manage memory usage
3. Resource limits are adjusted on non-macOS platforms to handle many open files

Sources: [vit_jax/input_pipeline.py:25-33]()

## Complete Data Flow

The complete data flow from source to model input is shown below:

```mermaid
flowchart TD
    subgraph "Configuration"
        config["Configuration Object"]
    end
    
    subgraph "Data Sources"
        tfds["TensorFlow Datasets"]
        dir["Directory Structure"]
    end
    
    subgraph "get_datasets()"
        check["Check Source Type"]
        get_tfds["get_data_from_tfds()"]
        get_dir["get_data_from_directory()"]
    end
    
    subgraph "get_data()"
        decode["Image Decoding"]
        preprocess["Preprocessing"]
        augment["Augmentation"]
        batch["Batching"]
        shard["Device Sharding"]
        prefetch["Prefetching"]
    end
    
    config --> check
    tfds --> check
    dir --> check
    
    check --> |"TFDS dataset"| get_tfds
    check --> |"Directory dataset"| get_dir
    
    get_tfds --> decode
    get_dir --> decode
    
    decode --> preprocess
    preprocess --> augment
    augment --> batch
    batch --> shard
    shard --> prefetch
    
    prefetch --> output["Model Input"]
```

Sources: [vit_jax/input_pipeline.py:164-250]()

## Summary

The data pipeline in the Vision Transformer repository provides a flexible and efficient system for loading and preprocessing image data. It supports both standard TensorFlow Datasets and custom directory-based datasets, with optimizations for training efficiency across multiple devices. The pipeline handles all necessary preprocessing steps, including resizing, cropping, normalization, and device sharding.

Sources: [vit_jax/input_pipeline.py:15-250](), [vit_jax/preprocess.py:16-222]()

---

# Page: Working with TensorFlow Datasets

# Working with TensorFlow Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [vit_jax/input_pipeline.py](vit_jax/input_pipeline.py)

</details>



## Introduction

This document explains how to use TensorFlow Datasets (TFDS) with the Vision Transformer (ViT) codebase. It covers loading datasets, preprocessing, and integrating them with the training pipeline. For working with custom image directories as data sources, see [Working with Custom Datasets](#4.2).

The Vision Transformer codebase uses TensorFlow Datasets as one of the primary ways to access standardized datasets like CIFAR-10, CIFAR-100, and ImageNet.

Sources: [vit_jax/input_pipeline.py:15-23](https://github.com/google-research/vision_transformer/blob/main/vit_jax/input_pipeline.py:15-23)(), [README.md:154-157](https://github.com/google-research/vision_transformer/blob/main/README.md:154-157)()

## Data Pipeline Architecture

### Data Loading Workflow

```mermaid
flowchart LR
    config["Configuration"]
    tfds["TensorFlow Datasets"]
    directory["Image Directories"]

    subgraph "get_datasets"
        load_check["Check if dataset is directory"]
        load_tfds["get_data_from_tfds"]
        load_dir["get_data_from_directory"]
    end

    subgraph "Data Processing"
        decode["Image Decoding"]
        transform["Transforms (crop/resize)"]
        normalize["Normalization"]
        batch["Batching"]
        shard["Sharding"]
        prefetch["Prefetching"]
    end

    config --> get_datasets
    get_datasets --> load_check
    load_check -- "is TFDS dataset" --> load_tfds
    load_check -- "is directory" --> load_dir
    tfds --> load_tfds
    directory --> load_dir
    load_tfds --> Data Processing
    load_dir --> Data Processing
    decode --> transform --> normalize --> batch --> shard --> prefetch
```

Sources: [vit_jax/input_pipeline.py:82-104](https://github.com/google-research/vision_transformer/blob/main/vit_jax/input_pipeline.py:82-104)()

## Using TensorFlow Datasets

### Dataset Loading Process

The `get_datasets` function is the main entry point for loading datasets, returning both training and test datasets:

```mermaid
sequenceDiagram
    participant User
    participant get_datasets as get_datasets()
    participant get_data_from_tfds as get_data_from_tfds()
    participant tfds as TensorFlow Datasets
    participant get_data as get_data()
    participant prefetch as prefetch()

    User->>get_datasets: config
    get_datasets->>get_data_from_tfds: config, mode='train'
    get_data_from_tfds->>tfds: build and download dataset
    tfds-->>get_data_from_tfds: raw dataset
    get_data_from_tfds->>get_data: dataset, preprocessing params
    get_data-->>get_data_from_tfds: processed dataset
    get_data_from_tfds-->>get_datasets: ds_train
    
    get_datasets->>get_data_from_tfds: config, mode='test'
    get_data_from_tfds->>tfds: build and download dataset
    tfds-->>get_data_from_tfds: raw dataset
    get_data_from_tfds->>get_data: dataset, preprocessing params
    get_data-->>get_data_from_tfds: processed dataset
    get_data_from_tfds-->>get_datasets: ds_test
    
    get_datasets-->>User: ds_train, ds_test
    Note over User,prefetch: Optional prefetching to device
    User->>prefetch: dataset, n_prefetch
    prefetch-->>User: prefetched dataset iterator
```

Sources: [vit_jax/input_pipeline.py:82-104](https://github.com/google-research/vision_transformer/blob/main/vit_jax/input_pipeline.py:82-104)(), [vit_jax/input_pipeline.py:138-162](https://github.com/google-research/vision_transformer/blob/main/vit_jax/input_pipeline.py:138-162)()

### Dataset Information

The codebase provides utility functions to retrieve dataset information:

```mermaid
flowchart LR
    subgraph "get_dataset_info"
        input["dataset, split"]
        check["Check if directory"]
        tfds_info["get_tfds_info"]
        dir_info["get_directory_info"]
        output["Dataset Information"]
    end

    input --> check
    check -- "is directory" --> dir_info
    check -- "is TFDS dataset" --> tfds_info
    tfds_info --> output
    dir_info --> output
```

The dataset information includes:
- Number of examples
- Number of classes
- Class name mapping function
- Examples glob pattern (for directory datasets)

Sources: [vit_jax/input_pipeline.py:36-79](https://github.com/google-research/vision_transformer/blob/main/vit_jax/input_pipeline.py:36-79)()

## Dataset Configuration and Preprocessing

### Configuration Parameters

When using TensorFlow Datasets, several important configuration parameters control the data loading behavior:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `config.dataset` | TFDS dataset name (e.g., 'cifar10', 'cifar100') | - |
| `config.tfds_data_dir` | Directory where TFDS datasets are stored | None |
| `config.tfds_manual_dir` | Directory for manual downloads | None |
| `config.pp['train']` | Dataset split for training | 'train' |
| `config.pp['test']` | Dataset split for testing | 'test' |
| `config.pp['crop']` | Image size after cropping/resizing | 384 |
| `config.batch` | Batch size for training | 512 |
| `config.batch_eval` | Batch size for evaluation | 512 |
| `config.shuffle_buffer` | Size of shuffle buffer | 50000 |

Sources: [vit_jax/input_pipeline.py:138-162](https://github.com/google-research/vision_transformer/blob/main/vit_jax/input_pipeline.py:138-162)(), [README.md:171-173](https://github.com/google-research/vision_transformer/blob/main/README.md:171-173)()

### Data Preprocessing Pipeline

```mermaid
flowchart TD
    input["Raw Dataset"] --> repeat["data.repeat(repeats)"]
    
    subgraph "Training Mode Only"
        shuffle["data.shuffle(shuffle_buffer)"]
    end
    
    repeat --> check["mode == 'train'?"]
    check -- "Yes" --> shuffle
    check -- "No" --> preprocess
    shuffle --> preprocess["Optional custom preprocessing"]
    
    preprocess --> pp["Standard preprocessing (_pp)"]
    
    subgraph "Standard Preprocessing (_pp)"
        decode["Decode image"]
        crop["Crop (train) or Resize (test)"]
        norm["Normalize: (im - 127.5) / 127.5"]
        onehot["One-hot encode labels"]
    end
    
    pp --> decode --> check2["mode == 'train'?"]
    check2 -- "Yes" --> distort["Distorted bounding box"]
    check2 -- "No" --> resize["Simple resize"]
    distort --> flip["Random flip (50%)"]
    flip --> norm
    resize --> norm
    norm --> onehot
    
    onehot --> batch["data.batch(batch_size)"]
    batch --> shard["Shard for multi-device"]
    shard --> prefetch["data.prefetch(1)"]
    prefetch --> output["Processed Dataset"]
```

Sources: [vit_jax/input_pipeline.py:165-250](https://github.com/google-research/vision_transformer/blob/main/vit_jax/input_pipeline.py:165-250)()

## Using Datasets in Training

### Example Workflow

The typical workflow for using TFDS datasets in the Vision Transformer codebase involves:

1. Setting up the configuration
2. Calling `get_datasets()` to retrieve training and testing datasets
3. Using the datasets for training and evaluation

For example, to fine-tune on CIFAR-10:

```
python -m vit_jax.main --workdir=/tmp/vit-$(date +%s) \
    --config=$(pwd)/vit_jax/configs/vit.py:b16,cifar10 \
    --config.pretrained_dir='gs://vit_models/imagenet21k'
```

Sources: [README.md:112-126](https://github.com/google-research/vision_transformer/blob/main/README.md:112-126)()

### Supported TFDS Datasets

The repository automatically downloads and works with several datasets:

| Dataset | Description | Classes | Default Splits |
|---------|-------------|---------|---------------|
| cifar10 | CIFAR-10 | 10 | train, test |
| cifar100 | CIFAR-100 | 100 | train, test |
| imagenet2012 | ImageNet | 1000 | train, validation |
| oxford_iiit_pet | Oxford-IIIT Pet Dataset | 37 | train, test |

For other datasets from the TFDS catalog, you will need to update `input_pipeline.py` to specify some dataset-specific parameters.

Sources: [README.md:154-157](https://github.com/google-research/vision_transformer/blob/main/README.md:154-157)()

## Performance Considerations

### Memory Management

When working with TensorFlow Datasets, consider the following performance aspects:

1. **Shuffle Buffer**: The host keeps the shuffle buffer in memory. If you encounter a host out-of-memory error, decrease the `shuffle_buffer` size from the default 50000.

2. **Prefetching**: The `prefetch` function moves data to device memory ahead of computation to overlap data transfer and processing.

3. **Sharding**: Data is automatically sharded for multi-device training, with the batch distributed across available devices.

4. **Decoding Optimization**: Image decoding is performed after shuffling to reduce memory usage during the shuffle operation.

5. **Resource Limits**: The codebase includes a workaround to increase the file descriptor limit on non-macOS platforms, as TFDS may open many files.

Sources: [vit_jax/input_pipeline.py:25-30](https://github.com/google-research/vision_transformer/blob/main/vit_jax/input_pipeline.py:25-30)(), [vit_jax/input_pipeline.py:243-250](https://github.com/google-research/vision_transformer/blob/main/vit_jax/input_pipeline.py:243-250)(), [README.md:171-173](https://github.com/google-research/vision_transformer/blob/main/README.md:171-173)()

## Integration with Model Training

### Data Pipeline in the Overall System

```mermaid
flowchart LR
    subgraph "Config System"
        config["Configuration"]
        dataset_presets["DATASET_PRESETS"]
    end
    
    subgraph "Data Pipeline"
        get_datasets["get_datasets()"]
        tfds["TensorFlow Datasets"]
        preprocessing["Preprocessing & Augmentation"]
    end
    
    subgraph "Training System"
        train["train_and_evaluate()"]
        model["VisionTransformer/MlpMixer"]
        loss["Loss & Metrics"]
    end
    
    config --> get_datasets
    dataset_presets --> config
    get_datasets --> tfds
    tfds --> preprocessing
    preprocessing --> train
    model --> train
    train --> loss
```

The TensorFlow Datasets integration is a key component of the data pipeline that feeds into the training system. The configuration system allows for specifying which dataset to use and how to preprocess it, making it easy to switch between different datasets for experimentation.

Sources: [README.md:154-157](https://github.com/google-research/vision_transformer/blob/main/README.md:154-157)(), [vit_jax/input_pipeline.py:82-104](https://github.com/google-research/vision_transformer/blob/main/vit_jax/input_pipeline.py:82-104)()

## Troubleshooting

### Common Issues

| Issue | Solution |
|-------|----------|
| Out of memory on host | Reduce `shuffle_buffer` size (default: 50000) |
| "Too many open files" error | The codebase includes a workaround for non-macOS systems. On macOS, you may need to manually increase the file descriptor limit |
| Dataset not found | Ensure the dataset name is correct and available in TFDS. Check `tfds_manual_dir` if using manually downloaded data |
| Poor performance | Ensure proper prefetching is enabled. Use appropriate batch sizes for your hardware |

Sources: [vit_jax/input_pipeline.py:25-30](https://github.com/google-research/vision_transformer/blob/main/vit_jax/input_pipeline.py:25-30)(), [README.md:171-173](https://github.com/google-research/vision_transformer/blob/main/README.md:171-173)()

---

# Page: Working with Custom Datasets

# Working with Custom Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [vit_jax/input_pipeline.py](vit_jax/input_pipeline.py)

</details>



This document explains how to use your own image datasets with the Vision Transformer (ViT) codebase. It covers how to structure your custom data directories, configure the data loading pipeline, and how to fine-tune models on your own datasets. For information about using pre-configured TensorFlow Datasets, see [Working with TensorFlow Datasets](#4.1).

## Dataset Directory Structure

The Vision Transformer codebase expects custom datasets to follow a specific directory structure where images are organized into subdirectories by class.

```mermaid
flowchart TD
    dataset_root["dataset_root/"] --- train["train/"]
    dataset_root --- test["test/"]
    
    train --- class1["class1/"]
    train --- class2["class2/"]
    train --- classN["...other classes"]
    
    test --- test_class1["class1/"]
    test --- test_class2["class2/"]
    test --- test_classN["...other classes"]
    
    class1 --- img1["image1.jpg"]
    class1 --- img2["image2.jpg"]
    class1 --- imgN["...other images"]
    
    test_class1 --- test_img1["image1.jpg"]
    test_class1 --- test_img2["image2.jpg"]
    test_class1 --- test_imgN["...other images"]
```

Key requirements:
- The main dataset directory must contain `train` and `test` subdirectories
- Each of these subdirectories contains folders named after each class
- Image files (in JPEG format) are placed within their respective class folders

Sources: [vit_jax/input_pipeline.py:86-98]()

## Custom Dataset Detection

When running the training code, the system automatically detects whether you're using a custom dataset directory or a TensorFlow dataset based on the path provided.

```mermaid
flowchart TD
    start["get_datasets(config)"] --> check{"Is config.dataset\na directory?"}
    check -->|Yes| dirs["Load from directory structure"]
    check -->|No| tfds["Load from TensorFlow Datasets"]
    
    dirs --> train_dir["get_data_from_directory\nfor train/"]
    dirs --> test_dir["get_data_from_directory\nfor test/"]
    
    tfds --> train_tfds["get_data_from_tfds\nfor train"]
    tfds --> test_tfds["get_data_from_tfds\nfor test"]
    
    train_dir --> return["Return ds_train, ds_test"]
    test_dir --> return
    train_tfds --> return
    test_tfds --> return
```

Sources: [vit_jax/input_pipeline.py:82-104]()

## Loading Custom Datasets

The dataset loading logic is implemented in the `input_pipeline.py` file. When working with custom datasets, the following steps occur:

1. The system detects that `config.dataset` points to a directory
2. It looks for `train` and `test` subdirectories
3. It extracts class names from the subdirectory structure
4. It creates a TensorFlow dataset using `tf.data.Dataset.list_files`
5. It builds a preprocessing pipeline for the images

Sources: [vit_jax/input_pipeline.py:107-135]()

## Data Processing Pipeline

When working with custom datasets, each image goes through the following processing steps:

```mermaid
flowchart LR
    files["File paths\nlist_files"] --> preprocess["Custom preprocessing\n(path → class label)"]
    preprocess --> decode["Decode JPEG\ntf.io.read_file + tf.image.decode_jpeg"]
    decode --> augment["Data Augmentation\n(for training mode)"]
    augment --> resize["Resize\nto config.pp['crop']"]
    resize --> normalize["Normalize\n(im-127.5)/127.5"]
    normalize --> batch["Batch\nbatch_size"]
    batch --> shard["Shard for devices"]
    shard --> prefetch["Prefetch\nto device"]
```

Key aspects of the pipeline:
- For training data, random cropping and horizontal flipping are applied
- Images are resized to the configured crop size
- Pixel values are normalized to the range [-1, 1]
- Data is batched and sharded across available devices

Sources: [vit_jax/input_pipeline.py:165-240]()

## Configuration Parameters

When working with custom datasets, the following configuration parameters are important:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `config.dataset` | Path to dataset directory | - |
| `config.batch` | Batch size for training | 512 |
| `config.batch_eval` | Batch size for evaluation | Varies |
| `config.pp['crop']` | Image size after cropping/resizing | Typically 224 or 384 |
| `config.shuffle_buffer` | Size of the shuffle buffer | 50000 |

The shuffle buffer is capped at the number of examples in the dataset to avoid excessive memory usage.

Sources: [vit_jax/input_pipeline.py:126-135](), [README.md:169-173]()

## Running Fine-tuning with Custom Datasets

To fine-tune a model on your custom dataset, use the following command:

```bash
python -m vit_jax.main --workdir=/tmp/vit-$(date +%s) \
    --config=$(pwd)/vit_jax/configs/vit.py:b16,cifar10 \
    --config.dataset=/path/to/your/dataset \
    --config.pretrained_dir='gs://vit_models/imagenet21k'
```

Replace `/path/to/your/dataset` with the path to your dataset directory (containing the `train` and `test` subdirectories).

Note that the `cifar10` configuration is still used as a starting point, but the dataset path is overridden to point to your custom dataset.

Sources: [README.md:112-126]()

## Custom Dataset Internal Processing

The system uses the following steps to process your custom dataset:

```mermaid
flowchart TD
    config["Input: config, directory, mode"] --> info["get_directory_info\nExtracts class names and counts"]
    info --> files["tf.data.Dataset.list_files\nGlob pattern: directory/*/*.jpg"]
    files --> preprocess["Custom preprocessing\nExtract labels from file paths"]
    preprocess --> decoder["Image decoder\ntf.io.read_file + tf.image.decode_jpeg"]
    decoder --> get_data["get_data\nApplies augmentation, batching, etc."]
    get_data --> output["Output: TensorFlow dataset"]
```

Key functions involved:
- `get_directory_info`: Analyzes the directory to determine class names and counts
- `get_data_from_directory`: Sets up the dataset from a directory
- `get_data`: Applies the common data processing pipeline

Sources: [vit_jax/input_pipeline.py:47-58](), [vit_jax/input_pipeline.py:107-135]()

## Memory Considerations

When working with large custom datasets, you may need to consider memory constraints:

- The shuffle buffer keeps examples in memory, which can be a bottleneck
- By default, the shuffle buffer size is limited to 50,000 examples
- If you encounter out-of-memory errors on the host (not the accelerator), you can reduce the shuffle buffer size using `--config.shuffle_buffer=<SIZE>`
- For accelerator out-of-memory errors, you can increase batch accumulation steps with `--config.accum_steps=<STEPS>`

Sources: [README.md:169-173]()

## Example: Converting Your Own Images

If you have a collection of images that aren't already organized in the required directory structure, you'll need to:

1. Create a main dataset directory
2. Create `train` and `test` subdirectories
3. Create a subdirectory for each class inside both `train` and `test`
4. Copy or move your images into the appropriate class subdirectories

This organization is required for the dataset loader to correctly identify class labels from the directory structure.

Sources: [vit_jax/input_pipeline.py:47-58](), [vit_jax/input_pipeline.py:107-122]()

---

# Page: Training System

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vit_jax/train.py](vit_jax/train.py)
- [vit_jax/train_test.py](vit_jax/train_test.py)
- [vit_jax/utils.py](vit_jax/utils.py)

</details>



The Training System in the Vision Transformer (ViT) repository provides a complete framework for training and evaluating ViT, MLP-Mixer, and LiT models. This document explains the architecture of the training system, its components, and the training workflow.

For model architecture details, see [Model Architectures](#2). For data pipeline information, see [Data Pipeline](#4).

## Training System Overview

The training system in ViT JAX enables efficient, distributed training of vision transformer models with optimizations for large-scale training. It manages the complete training process from model initialization through distributed parameter updates to evaluation and checkpointing.

The system is designed to support:
- Data-parallel distributed training across multiple devices
- Multiple model architectures (ViT, MLP-Mixer, LiT)
- Gradient accumulation for memory efficiency
- Pre-trained model loading
- Various learning rate schedules
- Regular evaluation and checkpointing

### Training System Architecture

```mermaid
flowchart TD
    subgraph "Training Pipeline"
        train_and_evaluate["train_and_evaluate()"]
        make_update_fn["make_update_fn()"]
        update_fn["update_fn"]
        infer_fn["infer_fn"]
        
        train_and_evaluate -->|creates| update_fn
        make_update_fn -->|returns| update_fn
        train_and_evaluate -->|creates| infer_fn
    end
    
    subgraph "Model System"
        model_init["model.init()"]
        model_apply["model.apply()"]
    end
    
    subgraph "Learning Rate & Optimization"
        create_lr_schedule["create_learning_rate_schedule()"]
        optax_chain["optax.chain()"]
    end
    
    subgraph "Gradient Processing"
        accumulate_gradient["accumulate_gradient()"]
        clip_by_norm["clip_by_global_norm()"]
    end
    
    subgraph "Checkpointing"
        restore_checkpoint["flax_checkpoints.restore_checkpoint()"]
        save_checkpoint["flax_checkpoints.save_checkpoint()"]
        load_pretrained["checkpoint.load_pretrained()"]
    end
    
    data_pipeline["Data Pipeline"]
    
    train_and_evaluate -->|initializes| model_init
    train_and_evaluate -->|uses| load_pretrained
    train_and_evaluate -->|configures| create_lr_schedule
    train_and_evaluate -->|sets up| optax_chain
    
    update_fn -->|applies| model_apply
    update_fn -->|uses| accumulate_gradient
    
    train_and_evaluate -->|loads| restore_checkpoint
    train_and_evaluate -->|periodically calls| save_checkpoint
    
    data_pipeline -->|provides data to| train_and_evaluate
```

Sources: [vit_jax/train.py:37-70](), [vit_jax/train.py:73-250](), [vit_jax/utils.py:57-96]()

## Training and Evaluation Workflow

The main training function `train_and_evaluate` orchestrates the entire training and evaluation process.

```mermaid
sequenceDiagram
    participant User
    participant train_and_evaluate as "train_and_evaluate()"
    participant DataPipeline as "Data Pipeline"
    participant Model as "ViT/MLP-Mixer/LiT Model"
    participant Update as "update_fn_repl"
    participant Eval as "infer_fn_repl"
    participant Checkpoint as "Checkpointing"
    
    User->>train_and_evaluate: Call with config, workdir
    train_and_evaluate->>DataPipeline: get_datasets(config)
    DataPipeline-->>train_and_evaluate: ds_train, ds_test
    
    train_and_evaluate->>Model: Initialize model
    
    alt If model_or_filename specified
        train_and_evaluate->>Checkpoint: load_pretrained()
        Checkpoint-->>train_and_evaluate: Pretrained parameters
    end
    
    train_and_evaluate->>train_and_evaluate: Create learning rate schedule
    train_and_evaluate->>train_and_evaluate: Setup optimizer
    train_and_evaluate->>Update: Create replicated update function
    train_and_evaluate->>Eval: Create replicated inference function
    
    train_and_evaluate->>Checkpoint: Restore checkpoint if exists
    Checkpoint-->>train_and_evaluate: Restored state
    
    loop For each training step
        train_and_evaluate->>DataPipeline: Get next batch
        DataPipeline-->>train_and_evaluate: images, labels batch
        train_and_evaluate->>Update: Process batch
        Update-->>train_and_evaluate: Updated parameters, loss
        
        alt Every progress_every steps
            train_and_evaluate->>train_and_evaluate: Report training metrics
        end
        
        alt Every eval_every steps
            train_and_evaluate->>Eval: Evaluate on test dataset
            Eval-->>train_and_evaluate: Accuracy
            train_and_evaluate->>train_and_evaluate: Report test metrics
        end
        
        alt Every checkpoint_every steps
            train_and_evaluate->>Checkpoint: Save checkpoint
        end
    end
    
    train_and_evaluate-->>User: Return final parameters
```

Sources: [vit_jax/train.py:73-250]()

## Core Components

### Update Function

The `make_update_fn` function creates the update function for data parallel training. This function:

1. Computes cross-entropy loss
2. Computes gradients with respect to model parameters
3. Accumulates gradients (if using gradient accumulation)
4. Updates parameters using the optimizer

```mermaid
flowchart TD
    subgraph "make_update_fn"
        update_fn["update_fn(params, opt_state, batch, rng)"]
        
        subgraph "Loss Computation"
            cross_entropy["cross_entropy_loss()"]
            loss_fn["loss_fn(params, images, labels)"]
            apply_fn["apply_fn(params, rngs, inputs, train=True)"]
            
            loss_fn -->|calls| apply_fn
            loss_fn -->|calls| cross_entropy
        end
        
        subgraph "Gradient Computation"
            val_grad["jax.value_and_grad(loss_fn)"]
            accum_grad["accumulate_gradient()"]
            
            val_grad -->|passed to| accum_grad
        end
        
        update_fn -->|computes| loss_fn
        update_fn -->|uses| val_grad
        update_fn -->|calls| accum_grad
        
        pmean["jax.lax.pmean()"]
        tx_update["tx.update()"]
        apply_updates["optax.apply_updates()"]
        
        accum_grad -->|produces| pmean
        pmean -->|produces| tx_update
        tx_update -->|produces| apply_updates
        
        apply_updates -->|return| updated_params["Updated params, opt_state, loss"]
    end
    
    make_update_fn -->|"returns jax.pmap(update_fn)"| update_fn_repl["Replicated update_fn"]
```

Sources: [vit_jax/train.py:37-70](), [vit_jax/utils.py:99-119]()

### Learning Rate Scheduling

The `create_learning_rate_schedule` function generates a schedule function that computes the learning rate at each training step. It supports different decay types and warmup periods.

```mermaid
flowchart TD
    subgraph "create_learning_rate_schedule"
        step_fn["step_fn(step)"]
        
        subgraph "Progress Calculation"
            progress["progress = (step - warmup_steps) / (total_steps - warmup_steps)"]
            clip["jnp.clip(progress, 0.0, 1.0)"]
            
            progress --> clip
        end
        
        subgraph "Decay Types"
            decay_choice{"decay_type"}
            linear["lr = linear_end + (lr - linear_end) * (1.0 - progress)"]
            cosine["lr = lr * 0.5 * (1. + jnp.cos(jnp.pi * progress))"]
            
            decay_choice -->|"linear"| linear
            decay_choice -->|"cosine"| cosine
        end
        
        subgraph "Warmup"
            warmup_check{"warmup_steps > 0?"}
            apply_warmup["lr = lr * jnp.minimum(1., step / warmup_steps)"]
            
            warmup_check -->|"yes"| apply_warmup
        end
        
        step_fn -->|computes| progress
        clip -->|feeds into| decay_choice
        linear -->|applies| warmup_check
        cosine -->|applies| warmup_check
        
        apply_warmup -->|return| final_lr["Final learning rate"]
    end
```

Sources: [vit_jax/utils.py:57-96]()

### Gradient Accumulation

The `accumulate_gradient` function enables gradient accumulation over multiple steps, which helps to save memory when training with large batch sizes.

```mermaid
flowchart TD
    subgraph "accumulate_gradient"
        accum_check{"accum_steps > 1?"}
        
        subgraph "Single Step"
            direct_compute["return loss_and_grad_fn(params, images, labels)"]
        end
        
        subgraph "Accumulation"
            step_size["step_size = images.shape[0] // accum_steps"]
            first_step["l, g = loss_and_grad_fn(params, images[:step_size], labels[:step_size])"]
            
            acc_grad_and_loss["acc_grad_and_loss(i, l_and_g)"]
            
            subgraph "acc_grad_and_loss function"
                slice_data["Slice images and labels for step i"]
                compute_loss["li, gi = loss_and_grad_fn(params, imgs, lbls)"]
                add_gradients["Add new gradients to accumulated ones"]
            end
            
            fori_loop["jax.lax.fori_loop(1, accum_steps, acc_grad_and_loss, (l, g))"]
            normalize["Normalize by accum_steps"]
            
            step_size --> first_step
            first_step --> fori_loop
            
            slice_data --> compute_loss
            compute_loss --> add_gradients
            
            fori_loop --> normalize
        end
        
        accum_check -->|"no"| direct_compute
        accum_check -->|"yes"| step_size
        
        normalize -->|return| final_result["Final loss and gradient"]
        direct_compute -->|return| final_result
    end
```

Sources: [vit_jax/utils.py:99-119]()

### Checkpoint Management

The training system uses Flax's checkpoint utilities to save and restore model states. It also provides functionality to load pre-trained model weights.

Key checkpointing operations:
- `flax_checkpoints.restore_checkpoint()`: Loads existing checkpoints to resume training
- `flax_checkpoints.save_checkpoint()`: Periodically saves model state during training
- `checkpoint.load_pretrained()`: Loads pre-trained model weights for fine-tuning

Sources: [vit_jax/train.py:152-155](), [vit_jax/train.py:244-248](), [vit_jax/train.py:128-131]()

## Configuration Options

The training system is configured using a `ml_collections.ConfigDict` object. Here's an overview of key configuration parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `batch` | Batch size for training | Varies |
| `batch_eval` | Batch size for evaluation | Varies |
| `accum_steps` | Number of gradient accumulation steps | 1 |
| `total_steps` | Total number of training steps | Required |
| `progress_every` | Report training metrics every N steps | None |
| `eval_every` | Evaluate model every N steps | None |
| `checkpoint_every` | Save checkpoint every N steps | None |
| `prefetch` | Number of batches to prefetch | Required |
| `base_lr` | Base learning rate | Required |
| `decay_type` | Learning rate decay type ('linear' or 'cosine') | Required |
| `warmup_steps` | Number of warmup steps for learning rate | 0 |
| `grad_norm_clip` | Gradient norm clipping value | Required |
| `pretrained_dir` | Directory containing pre-trained models | None |
| `model_or_filename` | Pre-trained model name or filename | None |

Sources: [vit_jax/train.py:73-250](), [vit_jax/train_test.py:43-49]()

## Training Workflow

The training and evaluation process follows these steps:

1. **Setup Input Pipeline**:
   - Load datasets for training and testing
   - Configure batch sizes and prefetching

2. **Initialize Model**:
   - Create model instance based on configuration
   - Initialize model parameters

3. **Load Pre-trained Weights** (if specified):
   - Locate pre-trained checkpoint
   - Load and adapt weights to model architecture

4. **Configure Training**:
   - Create learning rate schedule
   - Set up optimizer (SGD with momentum)
   - Create update and inference functions
   - Restore checkpoint if resuming training

5. **Training Loop**:
   - For each step:
     - Process batch and update parameters
     - Report training metrics periodically
     - Evaluate model periodically
     - Save checkpoint periodically

6. **Return Final Parameters**:
   - Return the final trained model parameters

Sources: [vit_jax/train.py:73-250]()

## Optimization Techniques

The training system employs several optimization techniques to improve training efficiency:

1. **Gradient Accumulation**: Allows using larger effective batch sizes without increasing memory usage by accumulating gradients over multiple steps.

2. **Learning Rate Scheduling**: Supports different learning rate decay strategies (linear, cosine) with optional warmup periods.

3. **Data Parallelism**: Uses JAX's `pmap` to parallelize training across multiple devices.

4. **Gradient Clipping**: Prevents exploding gradients by clipping gradient norms.

5. **Prefetching**: Overlaps data loading with computation to improve throughput.

6. **BFloat16 Precision**: Uses bfloat16 precision for optimizer accumulators to reduce memory usage.

Sources: [vit_jax/train.py:142-145](), [vit_jax/utils.py:99-119](), [vit_jax/utils.py:57-96](), [vit_jax/train.py:70]()

## Metrics and Monitoring

The training system reports several metrics during training:

1. **Training Metrics**:
   - Training loss
   - Images per second per core
   - Learning rate

2. **Evaluation Metrics**:
   - Test accuracy
   - Images per second per core during evaluation

These metrics are logged to the console and written to disk using the `metric_writers` module.

```mermaid
flowchart TD
    subgraph "Metrics Flow"
        train_step["Training Step"]
        eval_step["Evaluation Step"]
        
        writer["metric_writers.create_default_writer()"]
        
        progress_check{"step % progress_every == 0?"}
        eval_check{"step % eval_every == 0?"}
        
        train_metrics["Compute Training Metrics:
        - Loss
        - img_sec_core_train"]
        
        eval_metrics["Compute Evaluation Metrics:
        - Accuracy
        - img_sec_core_test
        - Current learning rate"]
        
        log_train["Log training metrics to console"]
        log_eval["Log evaluation metrics to console"]
        
        write_train["writer.write_scalars() for training"]
        write_eval["writer.write_scalars() for evaluation"]
        
        train_step --> progress_check
        progress_check -->|"yes"| train_metrics
        train_metrics --> log_train
        train_metrics --> write_train
        
        train_step --> eval_check
        eval_check -->|"yes"| eval_step
        eval_step --> eval_metrics
        eval_metrics --> log_eval
        eval_metrics --> write_eval
    end
```

Sources: [vit_jax/train.py:195-208](), [vit_jax/train.py:214-239]()

---

# Page: Fine-tuning Models

# Fine-tuning Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [vit_jax/configs/augreg.py](vit_jax/configs/augreg.py)
- [vit_jax/configs/vit.py](vit_jax/configs/vit.py)
- [vit_jax/train.py](vit_jax/train.py)

</details>



This document provides a comprehensive guide to fine-tuning pre-trained Vision Transformer (ViT), MLP-Mixer, and LiT models using the JAX/Flax implementation in this repository. Fine-tuning allows you to adapt powerful pre-trained models to your specific datasets with minimal computational resources.

For information about the available pre-trained model checkpoints, see [Pre-trained Model Zoo](#6.1). For details about model architectures, see [Model Architectures](#2).

## Overview of Fine-tuning

Fine-tuning in this repository refers to the process of taking a model pre-trained on a large dataset (typically ImageNet-21k) and adapting it to a specific downstream task or dataset by continuing training with a different learning rate schedule and dataset.

```mermaid
flowchart TD
    subgraph "Fine-tuning Process"
        direction LR
        A["Pre-trained Model"] --> B["Load Checkpoint"]
        B --> C["Initialize Fine-tuning"]
        C --> D["Training Loop"]
        D --> E["Evaluation"]
        D --> F["Checkpoint Saving"]
        
        classDef process fill:#f9f9f9,stroke:#333,stroke-width:1px
        class A,B,C,D,E,F process
    end
    
    subgraph "Configuration"
        G["Config Files"] --> I["Model Config"]
        G --> J["Training Config"]
        G --> K["Dataset Config"]
    end
    
    G --> C
```

Sources: [vit_jax/train.py:73-250](), [README.md:112-126]()

## Key Concepts and Components

Fine-tuning in this repository consists of several key components:

```mermaid
flowchart TD
    A["Pre-trained Model Selection"] --> B["Data Pipeline Setup"]
    B --> C["Learning Rate Schedule"]
    C --> D["Training Loop"]
    D --> E["Evaluation & Metrics"]
    
    A1["MODEL_CONFIGS Dictionary"] --> A
    A2["AUGREG_CONFIGS Dictionary"] --> A
    
    B1["Dataset Configuration"] --> B
    B2["Preprocessing & Augmentation"] --> B
    
    C1["Base Learning Rate"] --> C
    C2["Warmup Steps"] --> C
    C3["Decay Type"] --> C
    
    D1["Gradient Accumulation"] --> D
    D2["JAX pmapped Training"] --> D
    
    E1["Test Dataset Evaluation"] --> E
    E2["Accuracy Measurement"] --> E
    E3["TensorBoard Logging"] --> E
    
    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px
    class A,B,C,D,E component
```

Sources: [vit_jax/train.py:73-250]()

## Available Pre-trained Models for Fine-tuning

The repository provides access to a variety of pre-trained models that can be used as starting points for fine-tuning:

| Model Collection | GCS Path | Description | Model Types |
|------------------|----------|-------------|------------|
| ImageNet-21k | `gs://vit_models/imagenet21k` | Base models pre-trained on ImageNet-21k | ViT-B/16, ViT-B/32, ViT-L/16, ViT-L/32, R50+ViT-B/16 |
| AugReg | `gs://vit_models/augreg` | Models trained with varying augmentation and regularization | 50+ variants of ViT and hybrid models |
| MLP-Mixer | `gs://mixer_models/imagenet21k` | MLP-Mixer models pre-trained on ImageNet-21k | Mixer-B/16, Mixer-L/16 |
| LiT | Refer to [LiT Models](#2.3) | Locked-image text Tuning models | LiT-B16B, LiT-L16L |

Sources: [README.md:178-226](), [README.md:279-289]()

## Fine-tuning Configuration

The repository uses a configuration system based on `ml_collections.ConfigDict`. When fine-tuning models, you can specify configurations through command-line arguments.

### Basic Configuration Parameters

| Parameter | Description | Default Value | Example Values |
|-----------|-------------|---------------|---------------|
| `workdir` | Directory to store checkpoints and logs | Required | `/tmp/vit-$(date +%s)` |
| `config` | Path to configuration file with optional model/dataset specifier | Required | `vit_jax/configs/vit.py:b16,cifar10` |
| `config.pretrained_dir` | Directory containing pre-trained models | Required | `gs://vit_models/imagenet21k` |
| `config.batch` | Batch size per device | 512 | 256, 128 |
| `config.total_steps` | Total number of training steps | Varies by config | 500, 1000, 20000 |
| `config.base_lr` | Base learning rate | Varies by config | 0.01, 0.03, 0.1 |
| `config.warmup_steps` | Learning rate warmup steps | Varies by config | 50, 100, 500 |

Sources: [vit_jax/configs/augreg.py:42-69](), [vit_jax/configs/vit.py:28-38](), [README.md:112-126]()

## Fine-tuning Process in Code

The fine-tuning process is implemented in the `train_and_evaluate` function in `train.py`. Here's a diagram showing the key steps:

```mermaid
sequenceDiagram
    participant Main as main.py
    participant Train as train_and_evaluate
    participant Dataset as input_pipeline
    participant Model as models.py
    participant Checkpoint as checkpoint.py
    
    Main->>Train: Call with config and workdir
    Train->>Dataset: get_datasets(config)
    Dataset-->>Train: ds_train, ds_test
    
    Train->>Model: Initialize model
    
    Train->>Checkpoint: load_pretrained()
    Checkpoint-->>Train: Adapted parameters
    
    Train->>Train: Create learning rate schedule
    Train->>Train: Create optimizer (optax.sgd)
    Train->>Train: Setup update function
    
    loop For total_steps
        Train->>Dataset: Get batch
        Train->>Train: Update parameters
        
        opt Every progress_every steps
            Train->>Main: Report training metrics
        end
        
        opt Every eval_every steps
            Train->>Train: Evaluate on test data
            Train->>Main: Report evaluation metrics
        end
        
        opt Every checkpoint_every steps
            Train->>Checkpoint: Save checkpoint
        end
    end
```

Sources: [vit_jax/train.py:73-250]()

## Loading Pre-trained Models

The repository includes a specialized function for loading pre-trained models that handles parameter adaptation, particularly for different image resolutions:

```mermaid
flowchart LR
    A["checkpoint.load_pretrained()"] --> B["Load Pre-trained Weights"]
    B --> C["Inspect Parameter Shapes"]
    C --> D{{"Need Position\nEmbedding Adaptation?"}}
    
    D -->|"Yes"| E["interpolate_posembed()"]
    D -->|"No"| F["Use Original Weights"]
    
    E --> G["Adapted Parameters"]
    F --> G
    
    G --> H["Return Parameters\nfor Fine-tuning"]
    
    classDef function fill:#f9f9f9,stroke:#333,stroke-width:1px
    class A,B,C,E,F,G,H function
    classDef decision fill:#f9f9f9,stroke:#333,stroke-width:1px
    class D decision
```

Sources: [vit_jax/train.py:128-131](), [README.md:405-456]()

## Example Fine-tuning Scenarios

### 1. Fine-tuning ViT-B/16 on CIFAR-10

This example shows how to fine-tune a ViT-B/16 model (pre-trained on ImageNet-21k) on the CIFAR-10 dataset:

```bash
python -m vit_jax.main --workdir=/tmp/vit-$(date +%s) \
    --config=$(pwd)/vit_jax/configs/vit.py:b16,cifar10 \
    --config.pretrained_dir='gs://vit_models/imagenet21k'
```

Sources: [README.md:112-126]()

### 2. Fine-tuning an AugReg Model on a Custom Dataset

This example shows how to fine-tune a recommended AugReg checkpoint (R_Ti_16) on the Oxford-IIIT Pet dataset:

```bash
python -m vit_jax.main --workdir=/tmp/vit-$(date +%s) \
    --config=$(pwd)/vit_jax/configs/augreg.py:R_Ti_16 \
    --config.dataset=oxford_iiit_pet \
    --config.base_lr=0.01
```

Sources: [vit_jax/configs/augreg.py:1-69](), [README.md:136-151]()

### 3. Fine-tuning MLP-Mixer on CIFAR-10

This example shows how to fine-tune a Mixer-B/16 model (pre-trained on ImageNet-21k) on CIFAR-10:

```bash
python -m vit_jax.main --workdir=/tmp/vit-$(date +%s) \
    --config=$(pwd)/vit_jax/configs/mixer_base16_cifar10.py \
    --config.pretrained_dir='gs://mixer_models/imagenet21k'
```

Sources: [README.md:128-134]()

## Advanced Configuration Options

You can further customize the fine-tuning process with additional configuration options:

| Option | Description | Default | Example Values |
|--------|-------------|---------|---------------|
| `config.accum_steps` | Gradient accumulation steps | 1 | 8, 16 |
| `config.pp.train` | Training data pipeline specification | `'train'` | `'train[:90%]'` |
| `config.pp.test` | Test data pipeline specification | `'test'` | `'validation'`, `'test[:10%]'` |
| `config.pp.resize` | Image resize size | Dataset-dependent | 224, 384, 448 |
| `config.pp.crop` | Image crop size | Dataset-dependent | 224, 384 |
| `config.decay_type` | Learning rate decay type | `'cosine'` | `'linear'` |
| `config.grad_norm_clip` | Gradient norm clipping value | 1.0 | 10.0 |

Sources: [vit_jax/configs/augreg.py:42-69](), [README.md:164-173]()

## Monitoring Fine-tuning Progress

During training, the system will log metrics to help you monitor progress:

1. **Training Loss**: Reported every `config.progress_every` steps
2. **Training Speed**: Images per second per core
3. **Test Accuracy**: Evaluated every `config.eval_every` steps
4. **Learning Rate**: Current learning rate value
5. **ETA**: Estimated time to completion

All these metrics are written to TensorBoard and can be visualized using `tensorboard --logdir=workdir`.

Sources: [vit_jax/train.py:166-233]()

## Memory Considerations

Fine-tuning large models requires significant memory. If you encounter out-of-memory errors, try these solutions:

1. Increase gradient accumulation steps: `--config.accum_steps=8`
2. Decrease batch size: `--config.batch=256`
3. Reduce shuffle buffer size: `--config.shuffle_buffer=10000`

Sources: [README.md:164-173]()

## Typical Fine-tuning Performance

With the default configurations, you can expect the following performance on standard datasets:

| Model | Dataset | Expected Accuracy | Fine-tuning Time |
|-------|---------|------------------|------------------|
| ViT-B/16 | CIFAR-10 | >98% | ~30-60 minutes (GPU) |
| ViT-B/16 | CIFAR-100 | >91% | ~30-60 minutes (GPU) |
| ViT-L/16 | CIFAR-10 | >99% | ~1-2 hours (GPU) |
| ViT-L/16 | CIFAR-100 | >93% | ~1-2 hours (GPU) |
| MLP-Mixer-B/16 | CIFAR-10 | >96% | ~3 hours (GPU) |
| MLP-Mixer-L/16 | CIFAR-10 | >98% | ~10 hours (GPU) |

Note that these performance numbers may vary based on your hardware configuration.

Sources: [README.md:231-258](), [README.md:294-304]()

## Conclusion

Fine-tuning pre-trained Vision Transformer and MLP-Mixer models is a powerful approach to achieving high accuracy on custom image classification tasks with relatively modest computational resources. By following the guidelines in this document, you can effectively adapt these models to your specific needs.

For more advanced usage and customization, refer to the [Data Pipeline](#4) and [Checkpoint Management](#6) pages.

---

# Page: Performance Measurement

# Performance Measurement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vit_jax/configs/inference_time.py](vit_jax/configs/inference_time.py)
- [vit_jax/inference_time.py](vit_jax/inference_time.py)
- [vit_jax/inference_time_test.py](vit_jax/inference_time_test.py)
- [vit_jax/models_resnet.py](vit_jax/models_resnet.py)
- [vit_jax/train.py](vit_jax/train.py)

</details>



This document explains how to measure and analyze performance in the Vision Transformer (ViT) codebase. It covers methods for benchmarking both training and inference performance, along with tools for collecting, logging, and interpreting performance metrics.

For information about the training system in general, see [Training System](#5).

## Performance Metrics Overview

The ViT codebase provides multiple performance metrics to help users understand model efficiency:

1. **Training throughput**: Measured in images/second/core
2. **Inference throughput**: Measured in images/second/core
3. **Evaluation throughput**: Measured during evaluation phases
4. **ETA calculations**: Estimated time remaining for training runs

These metrics are logged to TensorBoard via the CLU (Common Loop Utils) metrics writer, making them easy to visualize and track over time.

Sources: [vit_jax/train.py:195-208](), [vit_jax/inference_time.py:90-103]()

## Training Performance Measurement

During training, the system automatically tracks and reports performance metrics at regular intervals. These metrics are crucial for estimating total training time and identifying performance bottlenecks.

### Training Throughput Calculation

```mermaid
flowchart LR
    subgraph "Performance Measurement"
        direction TB
        t_start["time.time()"] --> training["Training Steps"]
        training --> t_end["time.time()"]
        training --> step_count["Count Steps"]
        t_start & t_end --> time_diff["Time Difference"]
        time_diff & step_count & batch_size & device_count --> calc["Calculate Throughput\n(img/sec/core)"]
        calc --> log["Log to TensorBoard"]
    end
```

The training throughput calculation is performed in the `train_and_evaluate` function using the following formula:

```
img_sec_core_train = (config.batch * (step - lstep)) / (time.time() - lt0) / jax.device_count()
```

Where:
- `config.batch` is the batch size per step
- `step - lstep` is the number of steps since last measurement
- `time.time() - lt0` is the time elapsed since last measurement
- `jax.device_count()` is the number of accelerator cores

The metrics are reported at intervals defined by `config.progress_every` and include:
- Training loss
- Images/second/core
- Estimated time to completion (ETA)

Sources: [vit_jax/train.py:195-208]()

## Inference Performance Measurement

The repository includes a dedicated module for measuring inference performance through the `inference_time.py` script. This provides detailed statistics about model inference speed.

### Inference Performance Workflow

```mermaid
sequenceDiagram
    participant Config as "Configuration"
    participant Model as "VisionTransformer Model"
    participant Warmup as "Warm-up Phase"
    participant Benchmark as "Benchmark Phase"
    participant Stats as "Statistics Calculation"
    participant Writer as "Metric Writer"
    
    Config->>Model: Configure model parameters
    Model->>Warmup: Initialize model
    Warmup->>Warmup: Run initial_steps inferences
    Note over Warmup: "Avoid measuring JIT compilation time"
    Warmup->>Benchmark: Start benchmark phase
    loop For each step
        Benchmark->>Benchmark: Measure single inference time
    end
    Benchmark->>Stats: Collect timing data
    Stats->>Stats: Calculate min/max/mean/std
    Stats->>Writer: Write metrics to TensorBoard
```

The inference benchmark follows these steps:
1. Initialize the model with the specified configuration
2. Run `initial_steps` inferences without measuring (warm-up phase)
3. Run `steps` inferences while measuring time
4. Calculate statistics (min, max, mean, std) for images/second/core
5. Log metrics to TensorBoard

Configuration parameters for inference benchmarking:
- `steps`: Number of inference steps to measure
- `initial_steps`: Number of warm-up steps
- `batch`: Batch size for inference
- `num_classes`: Number of output classes
- `image_size`: Input image dimensions

Sources: [vit_jax/inference_time.py:34-103](), [vit_jax/configs/inference_time.py:18-41]()

## Evaluation Performance Measurement

Performance is also measured during model evaluation phases. These measurements are important for understanding how the model will perform in production inference scenarios.

```mermaid
flowchart LR
    subgraph "Evaluation Performance"
        direction TB
        eval_start["Start Evaluation"] --> t0["Record Start Time"]
        t0 --> eval_loop["Process Test Dataset"]
        eval_loop --> t1["Record End Time"]
        eval_loop --> count["Count Samples"]
        t0 & t1 --> time_diff["Calculate Time Difference"]
        time_diff & count & batch_size & device_count --> calc["Calculate Throughput\n(img/sec/core)"]
        calc & accuracy["Measure Accuracy"] --> log["Log Metrics"]
    end
```

Evaluation performance is calculated using:
```
img_sec_core_test = (config.batch_eval * ds_test.cardinality().numpy()) / (time.time() - lt0) / jax.device_count()
```

Where:
- `config.batch_eval` is the evaluation batch size
- `ds_test.cardinality().numpy()` is the number of batches in the test dataset
- `time.time() - lt0` is the total evaluation time
- `jax.device_count()` is the number of accelerator cores

Sources: [vit_jax/train.py:213-239]()

## Performance Configuration Options

The performance measurement system is configurable through several parameters in the configuration system:

| Configuration Parameter | Purpose | Effect on Performance Measurement |
|------------------------|---------|----------------------------------|
| `config.progress_every` | Controls frequency of training metrics reporting | Lower values give more frequent updates but may impact performance slightly |
| `config.eval_every` | Controls frequency of evaluation runs | Impacts how often evaluation performance is measured |
| `config.batch` | Training batch size | Affects training throughput |
| `config.batch_eval` | Evaluation batch size | Affects evaluation throughput |
| `config.prefetch` | Number of batches to prefetch | Can impact measurement by hiding data loading latency |
| `config.steps` | Number of steps for inference benchmark | More steps give more reliable statistics |
| `config.initial_steps` | Number of warm-up steps | Ensures JIT compilation time doesn't affect measurements |

For inference time measurements, a dedicated configuration is available:

```python
# Example of inference time configuration
config = ml_collections.ConfigDict()
config.model_name = 'ViT-B_32'
config.log_dir = '.'
config.steps = 30
config.initial_steps = 10
config.batch = 64
config.num_classes = 1000
config.image_size = 224
```

Sources: [vit_jax/train.py:133-148](), [vit_jax/configs/inference_time.py:18-41]()

## Running Performance Benchmarks

### Training Performance

Training performance metrics are automatically collected during the training process. To run a training job with performance monitoring:

1. Configure your training run with appropriate batch size and other parameters
2. Set `config.progress_every` to control reporting frequency
3. Run training using the `train_and_evaluate` function
4. Monitor the output logs or TensorBoard for performance metrics

### Inference Performance Benchmarking

To run a dedicated inference performance benchmark:

1. Create a configuration with your desired model and parameters
2. Ensure the configuration includes appropriate values for:
   - `steps`
   - `initial_steps`
   - `batch`
   - `image_size`
   - `num_classes`
3. Run the `inference_time` function with your configuration
4. View the results in the output logs or TensorBoard

```python
# Example code to run inference benchmark
from vit_jax import inference_time
from vit_jax.configs import inference_time as config_lib

config = config_lib.get_config()
config.num_classes = 1000
config.image_size = 224
config.batch = 64
config.model_name = 'ViT-B_16'

inference_time.inference_time(config, workdir='./benchmark_results')
```

Sources: [vit_jax/inference_time.py:34-103](), [vit_jax/inference_time_test.py:26-41]()

## Performance Data Visualization

All performance metrics are written to TensorBoard via the CLU metrics writer. This provides a convenient way to visualize and analyze performance data.

```mermaid
flowchart LR
    subgraph "Performance Data Flow"
        direction TB
        train["Training Loop"] --> metrics["Performance Metrics"]
        infer["Inference Benchmark"] --> metrics
        eval["Evaluation"] --> metrics
        metrics --> writer["CLU Metric Writer"]
        writer --> tb["TensorBoard Files"]
        tb --> viz["TensorBoard Visualization"]
    end
```

Key metrics you can find in TensorBoard:
- `img_sec_core_train`: Training throughput
- `img_sec_core_test`: Evaluation throughput
- `imgs_sec_core_min/max/mean/std`: Inference throughput statistics
- `lr`: Learning rate over time
- `accuracy_test`: Test accuracy

To view these metrics:
1. Run TensorBoard pointing to your experiment directory
2. Navigate to the "Scalars" tab
3. Find the performance-related metrics

Sources: [vit_jax/train.py:166-168](), [vit_jax/train.py:234-239](), [vit_jax/inference_time.py:96-103]()

## Performance Optimization Tips

To get the most accurate and optimal performance measurements:

1. **Warm-up period**: Always include warm-up steps to avoid measuring compilation time
2. **Batch size tuning**: Experiment with different batch sizes to find the optimal throughput
3. **Multiple runs**: Run benchmarks multiple times for more reliable statistics
4. **Hardware consistency**: Compare performance only on the same hardware configuration
5. **Prefetching**: Use appropriate prefetch values to minimize data loading bottlenecks
6. **Device count awareness**: All throughput metrics are normalized by device count, so scale accordingly when comparing across different hardware setups

Sources: [vit_jax/inference_time.py:77-81](), [vit_jax/train.py:181](), [vit_jax/train.py:197-198]()

---

# Page: Checkpoint Management

# Checkpoint Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vit_jax/checkpoint.py](vit_jax/checkpoint.py)
- [vit_jax/checkpoint_test.py](vit_jax/checkpoint_test.py)
- [vit_jax/test_utils.py](vit_jax/test_utils.py)

</details>



This document details the checkpoint management system in the Vision Transformer repository, which provides functionality for loading, saving, inspecting, and converting model checkpoints. This system is essential for leveraging pre-trained models and implementing fine-tuning workflows.

For information on available pre-trained models, see [Pre-trained Model Zoo](#6.1). For detailed instructions on loading and saving models, see [Loading and Saving Models](#6.2).

## Architecture Overview

The checkpoint management system provides utilities for handling model parameters saved as NumPy arrays in `.npz` files. It supports loading pre-trained weights, adapting them to new model configurations, and inspecting parameter structures.

```mermaid
flowchart TD
    subgraph "Checkpoint Management System"
        direction LR
        load["load()"]
        load_pretrained["load_pretrained()"]
        inspect["inspect_params()"]
        interpolate["interpolate_posembed()"]
        augreg_df["get_augreg_df()"]
        
        load_pretrained -->|uses| load
        load_pretrained -->|uses| inspect
        load_pretrained -->|uses| interpolate
    end
    
    pretrained["Pre-trained Checkpoint\n(.npz file)"] -->|input to| load
    model_config["Model Configuration"] -->|input to| load_pretrained
    init_params["Initial Parameters"] -->|input to| load_pretrained
    
    load_pretrained -->|outputs| adapted_params["Adapted Parameters"]
    
    gs_bucket["Google Cloud Storage\ngs://vit_models"] -->|accessed by| load
    augreg_bucket["gs://vit_models/augreg"] -->|accessed by| augreg_df
```

Sources: [vit_jax/checkpoint.py:130-142](), [vit_jax/checkpoint.py:159-206](), [vit_jax/checkpoint.py:48-80](), [vit_jax/checkpoint.py:209-238](), [vit_jax/checkpoint.py:241-288]()

## Core Components and Functions

### Parameter Loading and Inspection

The system provides functions to load parameters from checkpoints and inspect them for compatibility with model expectations.

```mermaid
flowchart LR
    subgraph "Parameter Loading Flow"
        direction TB
        npz_file["NPZ File"] -->|read by| load["load()"]
        load -->|produces| flat_params["Flattened Parameters"]
        flat_params -->|transformed by| recover_tree["recover_tree()"]
        recover_tree -->|produces| param_tree["Parameter Tree"]
        param_tree -->|validated by| inspect_params["inspect_params()"]
        inspect_params -->|returns| validated_params["Validated Parameters"]
    end
```

Sources: [vit_jax/checkpoint.py:130-142](), [vit_jax/checkpoint.py:48-80](), [vit_jax/checkpoint.py:83-109]()

### Load Function

The `load` function reads parameters from a NumPy `.npz` file and reconstructs the parameter tree structure:

1. Reads the `.npz` file using `np.load`
2. Extracts keys and values
3. Reconstructs the parameter tree using `recover_tree`
4. Converts pre-Linen parameters if necessary
5. Fixes GroupNorm parameters for Flax versions ≥ 0.3.6

Sources: [vit_jax/checkpoint.py:130-142](), [vit_jax/checkpoint.py:143-156]()

### Load Pretrained Function

The `load_pretrained` function adapts a pre-trained checkpoint for fine-tuning on a new task:

```mermaid
sequenceDiagram
    participant User
    participant load_pretrained as "load_pretrained()"
    participant load as "load()"
    participant inspect as "inspect_params()"
    participant interpolate as "interpolate_posembed()"
    
    User->>load_pretrained: Call with pretrained_path, init_params, model_config
    load_pretrained->>load: Load parameters from pretrained_path
    load->>load_pretrained: Return loaded parameters
    load_pretrained->>inspect: Validate parameters against init_params
    inspect->>load_pretrained: Return validated parameters
    
    alt representation_size is None
        load_pretrained->>load_pretrained: Drop pre_logits head
    end
    
    load_pretrained->>load_pretrained: Reset head parameters for new task
    
    alt positional embedding size mismatch
        load_pretrained->>interpolate: Rescale position embeddings
        interpolate->>load_pretrained: Return interpolated embeddings
    end
    
    load_pretrained->>User: Return adapted parameters
```

Sources: [vit_jax/checkpoint.py:159-206]()

## Position Embedding Interpolation

When loading a pre-trained model with a different input resolution or patch size, the positional embeddings need to be interpolated to match the new grid size. The `interpolate_posembed` function handles this adaptation:

```mermaid
flowchart TD
    subgraph "Position Embedding Interpolation"
        direction TB
        input["Input Embeddings\n(1, N_old, dim)"] -->|extract| class_token["Class Token\n(if present)"]
        input -->|extract| grid_old["Grid Embeddings\n(gs_old, gs_old, dim)"]
        
        grid_old -->|reshape to 2D grid| grid_2d["Grid as 2D\n(gs_old, gs_old, dim)"]
        grid_2d -->|scipy.ndimage.zoom| grid_new["Interpolated Grid\n(gs_new, gs_new, dim)"]
        grid_new -->|reshape to 1D| grid_1d["Flattened Grid\n(1, gs_new*gs_new, dim)"]
        
        class_token -->|concatenate with| grid_1d
        grid_1d -->|if class token| output["Output Embeddings\n(1, N_new, dim)"]
    end
```

Sources: [vit_jax/checkpoint.py:209-238]()

## Common Operations

### Inspecting Checkpoint Parameters

The `inspect_params` function validates checkpoint parameters against expected model parameters:

1. Flattens both the loaded and expected parameters
2. Identifies missing and extra keys
3. Handles empty dictionaries (common in Flax models)
4. Raises errors if there are missing or extra parameters

Parameters can be validated with different strictness levels using the `fail_if_extra` and `fail_if_missing` arguments.

Sources: [vit_jax/checkpoint.py:48-80]()

### Loading AugReg Models Information

The repository provides access to a dataset of pre-trained models from the "How to train your ViT?" paper using the `get_augreg_df` function. This loads a DataFrame with information about:

- Model names and architectures
- Training datasets and hyperparameters
- Fine-tuning performance
- Checkpoint file locations

Sources: [vit_jax/checkpoint.py:241-288]()

## Checkpoint File Structure

Vision Transformer checkpoints are stored as NumPy `.npz` files containing flattened model parameters. The keys in these files use a path-like structure with `/` separators, representing the nested structure of the parameter tree.

```
Transformer/encoderblock_0/LayerNorm_0/bias
Transformer/encoderblock_0/LayerNorm_0/scale
Transformer/encoderblock_0/MlpBlock_3/Dense_0/bias
Transformer/encoderblock_0/MlpBlock_3/Dense_0/kernel
...
head/kernel
head/bias
```

When loaded, these flat parameters are reconstructed into a nested Python dictionary structure that matches the Flax model's parameter hierarchy.

Sources: [vit_jax/checkpoint.py:83-109]()

## Example Usage

### Loading a Pre-trained Model for Fine-tuning

To load a pre-trained ViT model and adapt it for fine-tuning on a new task:

1. Initialize the model with your target configuration
2. Get the initial parameter structure from the model
3. Use `load_pretrained` to adapt the pre-trained weights

This process is demonstrated in the checkpoint test:

Sources: [vit_jax/checkpoint_test.py:29-42]()

### Accessing Available Pre-trained Models

To get information about available pre-trained models:

```python
# Get DataFrame with information about AugReg models
df = checkpoint.get_augreg_df()

# Find a specific model
model_info = df[(df.name == 'B/16') & (df.ds == 'i21k')]

# Get the checkpoint filename
filename = model_info['filename'].iloc[0]
path = f'gs://vit_models/augreg/{filename}.npz'
```

Sources: [vit_jax/checkpoint.py:241-288]()

## Implementation Details

### Parameter Tree Reconstruction

The checkpoint system uses a specialized tree reconstruction algorithm that:

1. Takes flattened parameters with path-like keys (e.g., `Transformer/posembed_input/pos_embedding`)
2. Recursively builds a nested dictionary structure
3. Preserves the hierarchical organization of the model parameters

This reconstruction is essential for proper parameter loading and model initialization.

Sources: [vit_jax/checkpoint.py:83-109]()

### GroupNorm Parameter Fixing

For Flax versions ≥ 0.3.6, GroupNorm parameters need special handling due to changes in Flax's internal parameter structure. The `_fix_groupnorm` function identifies and processes GroupNorm parameters to ensure compatibility.

Sources: [vit_jax/checkpoint.py:143-156]()

---

# Page: Pre-trained Model Zoo

# Pre-trained Model Zoo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [vit_jax/checkpoint.py](vit_jax/checkpoint.py)
- [vit_jax/configs/augreg.py](vit_jax/configs/augreg.py)
- [vit_jax/configs/vit.py](vit_jax/configs/vit.py)

</details>



This document provides a comprehensive overview of the pre-trained models available in the Vision Transformer repository. It covers how to access, select, and utilize the various model checkpoints across different model architectures including Vision Transformers (ViT), MLP-Mixer, and LiT (Locked-image text Tuning). For information on loading and saving model checkpoints, see [Loading and Saving Models](#6.2).

## Model Storage and Access

All pre-trained models are stored in Google Cloud Storage buckets. Models can be downloaded directly or accessed programmatically.

### Model Buckets

The following diagram illustrates the organization of model storage buckets and their contents:

```mermaid
flowchart TD
    subgraph "Pre-trained Model Storage"
        imagenet21k["gs://vit_models/imagenet21k"]
        imagenet21k_imagenet2012["gs://vit_models/imagenet21k+imagenet2012"]
        augreg["gs://vit_models/augreg"]
        sam["gs://vit_models/sam"]
        gsam["gs://vit_models/gsam"]
        mixer_models["gs://mixer_models/imagenet21k"]
        mixer_sam["gs://mixer_models/sam"]
        mixer_gsam["gs://mixer_models/gsam"]
    end

    subgraph "Model Types"
        VisionTransformer["Vision Transformer (ViT)"]
        MLPMixer["MLP-Mixer"]
        LiT["LiT (Locked-image text Tuning)"]
        Hybrid["Hybrid Models (ResNet+ViT)"]
    end

    subgraph "Training Strategies"
        Base["Base Training"]
        AugReg["Augmentation & Regularization"]
        SAM["Sharpness-Aware Minimization"]
        GSAM["Gap Minimization (GSAM)"]
    end

    imagenet21k --> VisionTransformer
    imagenet21k_imagenet2012 --> VisionTransformer
    augreg --> VisionTransformer
    augreg --> Hybrid
    sam --> VisionTransformer
    gsam --> VisionTransformer
    
    mixer_models --> MLPMixer
    mixer_sam --> MLPMixer
    mixer_gsam --> MLPMixer
    
    augreg --> AugReg
    sam --> SAM
    gsam --> GSAM
    mixer_sam --> SAM
    mixer_gsam --> GSAM
    
    Base -->|Original Training| imagenet21k
    Base -->|Fine-tuned| imagenet21k_imagenet2012
    AugReg -->|Advanced Training| augreg
    SAM -->|Optimization Method| sam
    SAM -->|Optimization Method| mixer_sam
    GSAM -->|Improved SAM| gsam
    GSAM -->|Improved SAM| mixer_gsam
```

Sources: [README.md:204-210]()

### Downloading Models

Models can be downloaded using wget or through programmatic access:

```bash
wget https://storage.googleapis.com/vit_models/imagenet21k/ViT-B_16.npz
```

When using the training scripts, you can access models directly from the GCS buckets by specifying the `pretrained_dir` parameter:

```bash
python -m vit_jax.main --workdir=/tmp/vit-$(date +%s) \
    --config=$(pwd)/vit_jax/configs/vit.py:b16,cifar10 \
    --config.pretrained_dir='gs://vit_models/imagenet21k'
```

Sources: [README.md:196-199](), [README.md:121-126]()

## Model Architecture Types

The following diagram illustrates the relationship between model architectures and their variants:

```mermaid
graph TD
    subgraph "Model Architectures"
        VT["Vision Transformer"]
        MM["MLP-Mixer"]
        LT["LiT"]
        HM["Hybrid Models"]
    end
    
    subgraph "Vision Transformer Variants"
        B16["ViT-B/16"]
        L16["ViT-L/16"]
        B32["ViT-B/32"]
        L32["ViT-L/32"]
        S16["ViT-S/16"]
        S32["ViT-S/32"]
        Ti16["ViT-Ti/16"]
    end
    
    subgraph "MLP-Mixer Variants"
        MB16["Mixer-B/16"]
        ML16["Mixer-L/16"]
        MB32["Mixer-B/32"]
    end
    
    subgraph "Hybrid Variants"
        R50B16["R50+ViT-B/16"]
        R50L32["R50+ViT-L/32"]
        R26S32["R26+ViT-S/32"]
        RTi16["R+Ti/16"]
    end
    
    subgraph "LiT Variants"
        LB16B["LiT-B16B"]
        LL16L["LiT-L16L"]
        LB16B2["LiT-B16B_2"]
    end
    
    VT --> B16
    VT --> L16
    VT --> B32
    VT --> L32
    VT --> S16
    VT --> S32
    VT --> Ti16
    
    MM --> MB16
    MM --> ML16
    MM --> MB32
    
    HM --> R50B16
    HM --> R50L32
    HM --> R26S32
    HM --> RTi16
    
    LT --> LB16B
    LT --> LL16L
    LT --> LB16B2
```

Sources: [README.md:177-245](), [README.md:262-302](), [README.md:307-348]()

## Vision Transformer (ViT) Models

Vision Transformer models are available in different configurations and pre-training settings. The models differ in size (Tiny, Small, Base, Large), patch size (16×16 or 32×32), and whether they're hybrid models with ResNet backbones.

### Recommended ViT Models (AugReg)

These models were trained with the approach described in "How to train your ViT? Data, Augmentation, and Regularization in Vision Transformers" and are recommended for most use cases:

| Model | Pre-trained Checkpoint | Size | Fine-tuned Checkpoint | Resolution | Img/sec | ImageNet Accuracy |
| :--- | :--- | ---: | :--- | ---: | ---: | ---: |
| L/16 | `gs://vit_models/augreg/L_16-i21k-300ep-lr_0.001-aug_strong1-wd_0.1-do_0.0-sd_0.0.npz` | 1243 MiB | `gs://vit_models/augreg/L_16-i21k-300ep-lr_0.001-aug_strong1-wd_0.1-do_0.0-sd_0.0--imagenet2012-steps_20k-lr_0.01-res_384.npz` | 384 | 50 | 85.59% |
| B/16 | `gs://vit_models/augreg/B_16-i21k-300ep-lr_0.001-aug_medium1-wd_0.1-do_0.0-sd_0.0.npz` | 391 MiB | `gs://vit_models/augreg/B_16-i21k-300ep-lr_0.001-aug_medium1-wd_0.1-do_0.0-sd_0.0--imagenet2012-steps_20k-lr_0.03-res_384.npz` | 384 | 138 | 85.49% |
| S/16 | `gs://vit_models/augreg/S_16-i21k-300ep-lr_0.001-aug_light1-wd_0.03-do_0.0-sd_0.0.npz` | 115 MiB | `gs://vit_models/augreg/S_16-i21k-300ep-lr_0.001-aug_light1-wd_0.03-do_0.0-sd_0.0--imagenet2012-steps_20k-lr_0.03-res_384.npz` | 384 | 300 | 83.73% |
| R50+L/32 | `gs://vit_models/augreg/R50_L_32-i21k-300ep-lr_0.001-aug_medium1-wd_0.1-do_0.1-sd_0.1.npz` | 1337 MiB | `gs://vit_models/augreg/R50_L_32-i21k-300ep-lr_0.001-aug_medium1-wd_0.1-do_0.1-sd_0.1--imagenet2012-steps_20k-lr_0.01-res_384.npz` | 384 | 327 | 85.99% |
| R26+S/32 | `gs://vit_models/augreg/R26_S_32-i21k-300ep-lr_0.001-aug_light1-wd_0.1-do_0.0-sd_0.0.npz` | 170 MiB | `gs://vit_models/augreg/R26_S_32-i21k-300ep-lr_0.001-aug_light1-wd_0.1-do_0.0-sd_0.0--imagenet2012-steps_20k-lr_0.01-res_384.npz` | 384 | 560 | 83.85% |
| Ti/16 | `gs://vit_models/augreg/Ti_16-i21k-300ep-lr_0.001-aug_none-wd_0.03-do_0.0-sd_0.0.npz` | 37 MiB | `gs://vit_models/augreg/Ti_16-i21k-300ep-lr_0.001-aug_none-wd_0.03-do_0.0-sd_0.0--imagenet2012-steps_20k-lr_0.03-res_384.npz` | 384 | 610 | 78.22% |
| B/32 | `gs://vit_models/augreg/B_32-i21k-300ep-lr_0.001-aug_light1-wd_0.1-do_0.0-sd_0.0.npz` | 398 MiB | `gs://vit_models/augreg/B_32-i21k-300ep-lr_0.001-aug_light1-wd_0.1-do_0.0-sd_0.0--imagenet2012-steps_20k-lr_0.01-res_384.npz` | 384 | 955 | 83.59% |
| S/32 | `gs://vit_models/augreg/S_32-i21k-300ep-lr_0.001-aug_none-wd_0.1-do_0.0-sd_0.0.npz` | 118 MiB | `gs://vit_models/augreg/S_32-i21k-300ep-lr_0.001-aug_none-wd_0.1-do_0.0-sd_0.0--imagenet2012-steps_20k-lr_0.01-res_384.npz` | 384 | 2154 | 79.58% |
| R+Ti/16 | `gs://vit_models/augreg/R_Ti_16-i21k-300ep-lr_0.001-aug_none-wd_0.03-do_0.0-sd_0.0.npz` | 40 MiB | `gs://vit_models/augreg/R_Ti_16-i21k-300ep-lr_0.001-aug_none-wd_0.03-do_0.0-sd_0.0--imagenet2012-steps_20k-lr_0.03-res_384.npz` | 384 | 2426 | 75.40% |

Sources: [README.md:217-226]()

### Original ViT Models

The original ViT models from the paper "An Image is Worth 16x16 Words: Transformers for Image Recognition at Scale" are available in the following buckets:

- `gs://vit_models/imagenet21k` - Models pre-trained on ImageNet-21k
- `gs://vit_models/imagenet21k+imagenet2012` - Models pre-trained on ImageNet-21k and fine-tuned on ImageNet-2012

Sources: [README.md:204-206]()

### AugReg Model Selection

The repository provides over 50,000 checkpoint variations from the "How to train your ViT?" paper. You can access a dataframe that describes all these models using the `get_augreg_df()` function:

```python
from vit_jax.checkpoint import get_augreg_df
df = get_augreg_df()
```

Each row in the dataframe corresponds to a pre-training checkpoint (column "filename") and a fine-tuning checkpoint (column "adapt_filename"). The dataframe includes details such as:

- Model name (e.g., "B/16" or "R26+S/32")
- Pre-training dataset
- Training hyperparameters (learning rate, augmentation, weight decay, dropout, stochastic depth)
- Validation and test accuracies
- Fine-tuning parameters and results
- Model size and inference speed

Sources: [checkpoint.py:241-288]()

## MLP-Mixer Models

MLP-Mixer models are available in the following configurations:

| Model | Pre-trained Dataset | Checkpoint | CIFAR-10 Accuracy |
| :--- | :--- | :--- | ---: |
| Mixer-B/16 | ImageNet | `gs://mixer_models/imagenet21k/Mixer-B_16.npz` | 96.72% |
| Mixer-L/16 | ImageNet | `gs://mixer_models/imagenet21k/Mixer-L_16.npz` | 96.59% |
| Mixer-B/16 | ImageNet-21k | `gs://mixer_models/imagenet21k/Mixer-B_16.npz` | 96.82% |
| Mixer-L/16 | ImageNet-21k | `gs://mixer_models/imagenet21k/Mixer-L_16.npz` | 98.34% |

These models can be loaded using the same approach as ViT models, specifying the appropriate configuration file:

```bash
python -m vit_jax.main --workdir=/tmp/vit-$(date +%s) \
    --config=$(pwd)/vit_jax/configs/mixer_base16_cifar10.py \
    --config.pretrained_dir='gs://mixer_models/imagenet21k'
```

Sources: [README.md:298-303](), [README.md:130-134]()

## LiT Models

LiT (Locked-image text Tuning) models combine image and text encoders for multimodal tasks. The available models include:

| Model | Image Encoder | Text Encoder | ImageNet Zero-shot | Size |
| :--- | :--- | :--- | ---: | ---: |
| LiT-B16B_2 | ViT-B/16 | BERT base | 73.9% | - |
| LiT-L16L | ViT-L/16 | BERT large | 75.7% | - |

LiT models enable zero-shot classification by comparing image embeddings with text embeddings of possible class names. The performance metrics include:

| Model | ImageNet | ImageNet v2 | CIFAR100 | Pets37 | Resisc45 | MS-COCO (img→text) | MS-COCO (text→img) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| B16B_2 | 73.9% | 65.1% | 79.0% | 83.3% | 25.3% | 51.6% | 31.8% |
| L16L | 75.7% | 66.6% | 80.5% | 83.3% | 25.6% | 48.5% | 31.1% |

Sources: [README.md:339-348]()

## SAM and GSAM Models

SAM (Sharpness-Aware Minimization) and GSAM (Gap Minimization) are optimization techniques that can improve model training. Pre-trained models using these methods are available:

- `gs://vit_models/sam` - ViT models trained with SAM
- `gs://vit_models/gsam` - ViT models trained with GSAM
- `gs://mixer_models/sam` - MLP-Mixer models trained with SAM
- `gs://mixer_models/gsam` - MLP-Mixer models trained with GSAM

Sources: [README.md:208-210]()

## Loading Pre-trained Models

The codebase provides utilities for loading pre-trained models for fine-tuning:

```mermaid
flowchart LR
    subgraph "Model Loading Process"
        direction LR
        A["load_pretrained()"] -->|Loads Checkpoint| B["load()"]
        B -->|Creates Params Dict| C["recover_tree()"]
        A -->|Adapts Head| D["inspect_params()"]
        A -->|Resizes Position Embeddings| E["interpolate_posembed()"]
    end
    
    subgraph "Checkpoint Sources"
        F["GCS Buckets"]
        G["Local Files"]
    end
    
    subgraph "Configuration"
        H["model_config"]
        I["init_params"]
    end
    
    F --> B
    G --> B
    H --> A
    I --> A
    A --> J["Adapted Parameters"]
```

The main function for loading pre-trained models is `load_pretrained()` in [checkpoint.py:159-206](). This function:

1. Loads the checkpoint from the specified path
2. Inspects the parameters to ensure compatibility
3. Adapts the head for the new task (by resetting or dropping it)
4. Resizes position embeddings if needed (when fine-tuning at a different resolution)

For fine-tuning, the configuration can be specified via the command line interface:

```bash
# For ViT models
python -m vit_jax.main --workdir=/tmp/vit-$(date +%s) \
    --config=$(pwd)/vit_jax/configs/vit.py:b16,cifar10 \
    --config.pretrained_dir='gs://vit_models/imagenet21k'

# For AugReg models
python -m vit_jax.main --workdir=/tmp/vit-$(date +%s) \
    --config=$(pwd)/vit_jax/configs/augreg.py:R_Ti_16 \
    --config.dataset=oxford_iiit_pet \
    --config.base_lr=0.01
```

Sources: [checkpoint.py:159-206](), [README.md:121-126](), [vit_jax/configs/augreg.py:18-34]()

## Hybrid Models

Hybrid models combine a CNN backbone (ResNet) with a Vision Transformer. These models provide a good trade-off between performance and computational cost:

| Model | Description | Pre-trained Checkpoint |
| :--- | :--- | :--- |
| R50+ViT-B/16 | ResNet-50 backbone with ViT-B/16 | `gs://vit_models/augreg/R50_B_16-*.npz` |
| R50+ViT-L/32 | ResNet-50 backbone with ViT-L/32 | `gs://vit_models/augreg/R50_L_32-*.npz` |
| R26+ViT-S/32 | ResNet-26 backbone with ViT-S/32 | `gs://vit_models/augreg/R26_S_32-*.npz` |
| R+Ti/16 | ResNet backbone with ViT-Ti/16 | `gs://vit_models/augreg/R_Ti_16-*.npz` |

The hybrid R50+ViT-B/16 model achieves almost the performance of the L/16 model with less than half the computational fine-tuning cost.

Sources: [README.md:548-556]()

## Selecting the Right Model

When choosing a model, consider these trade-offs:

1. **Size vs Performance**: Larger models (L/16) provide better accuracy but require more computation.
2. **Speed vs Accuracy**: Models with larger patch sizes (32×32) are faster but generally less accurate.
3. **Hybrid vs Pure**: Hybrid models can offer better performance/computation trade-offs than pure ViT models.

For most applications, the recommended starting points are:
- For high accuracy: ViT-L/16 (AugReg)
- For balanced performance: ViT-B/16 (AugReg)
- For efficiency: R26+S/32 (AugReg)

Sources: [README.md:217-226]()

---

# Page: Loading and Saving Models

# Loading and Saving Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [vit_jax/checkpoint.py](vit_jax/checkpoint.py)
- [vit_jax/test_utils.py](vit_jax/test_utils.py)

</details>



This document explains how to work with model checkpoints in the Vision Transformer repository. It covers loading pre-trained models, adapting them for fine-tuning, and saving model checkpoints. For information about available pre-trained models and their characteristics, see the [Pre-trained Model Zoo](#6.1).

## Overview

The Vision Transformer repository provides a comprehensive checkpoint management system that enables:

1. Loading pre-trained model parameters from NPZ files
2. Adapting pre-trained models for fine-tuning on new datasets
3. Handling architectural differences between models, including positional embedding interpolation
4. Saving model checkpoints during and after training

## Checkpoint Architecture

The checkpoint system in Vision Transformer uses NumPy's NPZ format to store model parameters as a collection of arrays. Parameter names form a hierarchical structure reflecting the model architecture.

### Checkpoint Structure Diagram

```mermaid
flowchart TD
    subgraph "Checkpoint File (.npz)"
        Arrays["Parameter Arrays"]
    end
    
    subgraph "Parameter Structure"
        Transformer["Transformer Parameters"]
        Head["Classification Head"]
        PosEmbed["Position Embeddings"]
        
        Transformer --> Enc["Encoder Blocks"]
        Transformer --> PosEmbed
        Enc --> Attn["Multi-Head Attention"]
        Enc --> FFN["Feed-Forward Network"]
        Enc --> Norm["Layer Normalization"]
        Head --> PreLogits["Pre-Logits (optional)"]
        Head --> Logits["Logits Layer"]
    end
    
    Arrays --> Transformer
    Arrays --> Head
```

Sources: [vit_jax/checkpoint.py:130-140](). [vit_jax/checkpoint.py:83-109]()

## Loading Pre-trained Models

The repository provides functions to load pre-trained model parameters from checkpoint files. The main function for loading is `load()` which accepts a path to a checkpoint file and returns the model parameters.

### Basic Loading Flow

```mermaid
sequenceDiagram
    participant User
    participant Code as load() function
    participant Storage as GCS/Local Storage
    participant Model as Model Instance
    
    User->>Code: Call load(checkpoint_path)
    Code->>Storage: Read .npz file
    Storage-->>Code: Return parameter arrays
    Code->>Code: Convert to parameter tree
    Note over Code: Use recover_tree() to reconstruct hierarchy
    Code->>Code: Fix Flax version compatibility
    Note over Code: Convert pre-Linen format if needed
    Code-->>User: Return parameter dict
    User->>Model: Initialize with loaded params
```

Sources: [vit_jax/checkpoint.py:130-140](). [vit_jax/checkpoint.py:83-109]()

### Loading Pre-trained Models for Fine-tuning

When loading a pre-trained model for fine-tuning, you typically want to adapt the model for your specific task, which may involve:

1. Replacing the classification head for a different number of classes
2. Resizing positional embeddings if using a different input resolution
3. Handling differences in model architectures

The `load_pretrained()` function handles these adaptations automatically:

```mermaid
flowchart TD
    Start["load_pretrained()"] --> Load["Load checkpoint params"]
    Load --> Inspect["Inspect parameter compatibility"]
    Inspect --> AdaptHead["Adapt classification head"]
    AdaptHead --> CheckPosEmbed["Check positional embeddings"]
    
    CheckPosEmbed -->|"Size mismatch"| Interpolate["Interpolate positional embeddings"]
    CheckPosEmbed -->|"Size matches"| Skip["Skip interpolation"]
    
    Interpolate --> Return["Return adapted parameters"]
    Skip --> Return
    
    subgraph "Parameter Inspection"
        Inspect --> CheckMissing["Check for missing keys"]
        Inspect --> CheckExtra["Check for extra keys"]
    end
    
    subgraph "Head Adaptation"
        AdaptHead -->|"representation_size is None"| DropHead["Drop pre_logits"]
        AdaptHead --> ReplaceLastLayer["Replace final classification layer"]
    end
```

Sources: [vit_jax/checkpoint.py:159-206]()

## Loading Model Code Example

To load a pre-trained model and adapt it for fine-tuning, you would typically use the following approach:

1. Define your model configuration
2. Initialize your model with random parameters
3. Load and adapt pre-trained parameters
4. Update your model with the adapted parameters

The following file paths show where this is typically done in the codebase:

```
vit_jax/main.py: Loads model configuration and initializes model
vit_jax/train.py: Handles loading pre-trained parameters and training
```

## Positional Embedding Interpolation

When loading a pre-trained model with a different input resolution or patch size, the positional embeddings need to be resized. The repository provides the `interpolate_posembed()` function to handle this:

```mermaid
flowchart LR
    Original["Original Positional\nEmbedding Grid (gs_old × gs_old)"] --> Split["Split class token\nfrom grid embeddings"]
    Split --> Reshape["Reshape grid to\n(gs_old, gs_old, dim)"]
    Reshape --> Interpolate["Interpolate to\n(gs_new, gs_new, dim)"]
    Interpolate --> NewShape["Reshape to\n(1, gs_new×gs_new, dim)"]
    NewShape --> Concat["Concatenate with\nclass token"]
    Concat --> Final["Final Positional\nEmbedding"]
```

Sources: [vit_jax/checkpoint.py:209-238]()

## Available Model Collections

The repository provides access to multiple collections of pre-trained models stored in Google Cloud Storage buckets. Each collection corresponds to different pre-training approaches.

| Collection | GCS Path | Description |
|------------|----------|-------------|
| ImageNet21k | `gs://vit_models/imagenet21k` | Models pre-trained on ImageNet-21k |
| ImageNet21k+ImageNet2012 | `gs://vit_models/imagenet21k+imagenet2012` | Models pre-trained on ImageNet-21k and fine-tuned on ImageNet-2012 |
| AugReg | `gs://vit_models/augreg` | Models pre-trained with varying amounts of data augmentation and regularization |
| SAM | `gs://vit_models/sam` | Models pre-trained with Sharpness-Aware Minimization |
| GSAM | `gs://vit_models/gsam` | Models pre-trained with Surrogate Gap Minimization |

Sources: [README.md:193-210]()

### AugReg Model Index

The repository provides a function to access metadata about the AugReg models:

```mermaid
flowchart TD
    Start["get_augreg_df()"] --> ReadCSV["Read index.csv from GCS"]
    ReadCSV --> Parse["Parse CSV into DataFrame"]
    Parse --> Return["Return DataFrame with model metadata"]
    
    subgraph "DataFrame Columns"
        Name["name: Model name (e.g., 'B/16')"]
        PretrainInfo["Pre-training info: ds, lr, aug, wd, do, sd"]
        Metrics["Metrics: best_val, final_val, final_test"]
        FinetuneInfo["Fine-tuning info: adapt_ds, adapt_lr, adapt_steps, adapt_resolution"]
        FinetuneMetrics["Fine-tuning metrics: adapt_final_val, adapt_final_test"]
        ModelInfo["Model info: params, infer_samples_per_sec"]
        Files["Files: filename, adapt_filename"]
    end
```

Sources: [vit_jax/checkpoint.py:241-288]()

## Parameter Inspection

When loading pre-trained models, it's important to ensure that the loaded parameters are compatible with the expected model architecture. The `inspect_params()` function helps with this by:

1. Checking for missing parameters that are expected by the model
2. Checking for extra parameters in the checkpoint that aren't used by the model
3. Handling empty parameter dictionaries (e.g., for layers without weights)

Sources: [vit_jax/checkpoint.py:48-80]()

## Saving Models

While the public API doesn't expose a direct `save()` function, the repository uses Flax's checkpoint system to save model weights during training. Below is a diagram of how checkpointing works in the training loop:

```mermaid
sequenceDiagram
    participant Train as Training Loop
    participant CP as Checkpointing System
    participant Storage as GCS/Local Storage
    
    Train->>Train: Initialize model
    Train->>Train: Train for n steps
    Train->>CP: Save checkpoint
    CP->>CP: Flatten parameter tree
    CP->>Storage: Write .npz file
    
    Note over Train,CP: Periodic checkpointing
    
    Train->>Train: Continue training
    Train->>CP: Save checkpoint
    CP->>Storage: Write .npz file
    
    Note over Train,CP: Final checkpoint
    
    Train->>CP: Save final checkpoint
    CP->>Storage: Write .npz file
```

## Common Use Cases

### Loading a Pre-trained Model for Fine-tuning

To load a pre-trained model for fine-tuning:

1. Initialize your model with random parameters
2. Call `load_pretrained()` with:
   - `pretrained_path`: Path to the pre-trained checkpoint
   - `init_params`: Initial parameters from your model
   - `model_config`: Configuration of your model
3. Update your model with the returned parameters

### Loading a Checkpoint to Resume Training

To load a checkpoint and resume training:

1. Use `load()` to load the checkpoint parameters
2. Initialize your model with these parameters
3. Continue training from the saved state

### Working with Different Model Variants

When working with model variants that have different architectures (e.g., different patch sizes, different input resolutions), the `load_pretrained()` function automatically handles:

1. Replacing the classification head for your specific task
2. Interpolating positional embeddings for different input sizes
3. Dropping or adjusting the pre-logits layer based on your model configuration

## Best Practices

1. **Always verify parameter compatibility**: Use `inspect_params()` to check that loaded parameters match your model's expected structure.
2. **Handle positional embeddings carefully**: If loading a model with different input resolution or patch size, ensure positional embeddings are properly interpolated.
3. **Check model configuration**: Ensure the model configuration used for loading matches the configuration used for training.
4. **Regular checkpointing**: Save checkpoints regularly during training to prevent data loss.

## Conclusion

The checkpoint management system in the Vision Transformer repository provides a flexible way to load pre-trained models, adapt them for fine-tuning, and save model checkpoints. Understanding this system is essential for effectively working with the various model architectures and pre-trained weights available in the repository.

---

# Page: Tutorials and Examples

# Tutorials and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [lit.ipynb](lit.ipynb)
- [vit_jax.ipynb](vit_jax.ipynb)
- [vit_jax_augreg.ipynb](vit_jax_augreg.ipynb)

</details>



This page provides a comprehensive guide to the tutorial notebooks and example code included in the Vision Transformer repository. These tutorials demonstrate how to use the implemented models (ViT, MLP-Mixer, and LiT), explore pre-trained checkpoints, and fine-tune models on custom datasets. For information about model architectures, see [Model Architectures](#2) and for details on checkpoint management, see [Checkpoint Management](#6).

## Available Notebooks

The repository includes three main interactive Colab notebooks that serve as tutorials for different aspects of the codebase:

| Notebook | Description | Target Audience |
|----------|-------------|-----------------|
| vit_jax.ipynb | Demonstrates JAX implementation of Vision Transformers and MLP-Mixers, annotated step-by-step with editable code | Users who want to understand the underlying code |
| vit_jax_augreg.ipynb | For exploring over 50k pre-trained checkpoints, selecting models, and fine-tuning on custom datasets | Users looking for practical model selection and fine-tuning |
| lit.ipynb | Focuses on LiT (Locked-image text Tuning) models with both image and text encoders | Users interested in vision-language models |

Sources: [README.md:46-75]()

## Notebook Workflow Diagram

```mermaid
flowchart TD
    subgraph "Available Tutorials"
        vitJax["vit_jax.ipynb"]
        vitAugreg["vit_jax_augreg.ipynb"]
        litNotebook["lit.ipynb"]
    end

    subgraph "Model Architectures"
        vitModel["Vision Transformer (ViT)"]
        mixerModel["MLP-Mixer"]
        litModel["LiT Models"]
    end

    subgraph "Capabilities"
        understand["Understand Code Implementation"]
        explore["Explore Pre-trained Checkpoints"]
        finetune["Fine-tune Models"]
        customData["Work with Custom Datasets"]
        inference["Run Inference"]
    end

    vitJax --> vitModel
    vitJax --> mixerModel
    vitJax --> understand
    vitJax --> inference
    
    vitAugreg --> vitModel
    vitAugreg --> explore
    vitAugreg --> finetune
    vitAugreg --> customData
    
    litNotebook --> litModel
    litNotebook --> inference
```

Sources: [README.md:46-75](), [vit_jax.ipynb:9-21]()

## Vision Transformer (ViT) and MLP-Mixer Tutorial

The `vit_jax.ipynb` notebook provides an interactive environment for understanding the JAX implementation of Vision Transformers and MLP-Mixer models. This notebook is designed to help users:

1. Understand the code structure and implementation 
2. Set up the development environment
3. Load pre-trained models
4. Process image data
5. Run inference with the models

### Setup and Environment

The notebook begins with setting up the environment, including:

1. Cloning the repository and installing dependencies
2. Downloading pre-trained model checkpoints
3. Setting up JAX to work with available accelerators (GPU/TPU)

Key code areas to review:

- Repository setup: [vit_jax.ipynb:172-175]()
- Dependency installation: [vit_jax.ipynb:182-203]()
- Model checkpoint downloading: [vit_jax.ipynb:321-333]()

### Data Processing Pipeline

The notebook demonstrates how to load and process image data for both inference and fine-tuning:

```mermaid
flowchart LR
    raw["Raw Images"]
    datasets["TFDS Datasets"]
    processed["Processed Data"]
    model["Model Input"]
    
    raw -->|"Load via TFDS"| datasets
    datasets -->|"input_pipeline.get_data_from_tfds()"| processed
    processed -->|"Resizing & Normalization"| model
    
    subgraph "Data Processing Steps"
        resize["Resize (224x224)"]
        normalize["Normalize (-1 to 1)"]
        batch["Batch Formation"]
        augment["Data Augmentation"]
    end
    
    processed --> resize
    resize --> normalize
    normalize --> augment
    augment --> batch
    batch --> model
```

Sources: [vit_jax.ipynb:933-938](), [vit_jax.ipynb:963-971]()

### Model Loading and Inference

The notebook shows how to:

1. Load a pre-trained ViT or MLP-Mixer model
2. Process input images
3. Run inference to get predictions

Key code sections:

- Model loading: [vit_jax.ipynb:321-333]()
- Image preprocessing: [vit_jax.ipynb:593-624]()
- Running inference: [vit_jax.ipynb:974-986]()

## AugReg Checkpoints Tutorial

The `vit_jax_augreg.ipynb` notebook focuses on exploring the over 50,000 Vision Transformer and hybrid checkpoints that were trained with varying degrees of data augmentation and model regularization as described in the "How to train your ViT?" paper.

### Checkpoint Selection Process

```mermaid
flowchart TD
    start["Start"]
    explore["Explore Available Checkpoints"]
    select["Select Checkpoint by Performance"]
    download["Download Selected Checkpoint"]
    finetune["Fine-tune on Target Dataset"]
    evaluate["Evaluate Performance"]
    
    start --> explore
    explore --> select
    select --> download
    download --> finetune
    finetune --> evaluate
    
    subgraph "Checkpoint Filtering Options"
        modelSize["Model Size (Ti/S/B/L)"]
        resolution["Resolution (16/32)"]
        pretraining["Pretraining Dataset"]
        augmentation["Augmentation Strategy"]
    end
    
    select --- modelSize
    select --- resolution
    select --- pretraining
    select --- augmentation
```

Sources: [README.md:146-153](), [README.md:217-226]()

### Fine-tuning on Custom Datasets

The notebook allows users to fine-tune models on:

1. Standard TFDS datasets (CIFAR-10, CIFAR-100, ImageNet, etc.)
2. Custom datasets from Google Drive
3. Datasets with examples in individual JPEG files

The fine-tuning process involves:

1. Selecting an appropriate pre-trained checkpoint
2. Configuring the training parameters
3. Running the fine-tuning process
4. Evaluating the fine-tuned model

Example command for fine-tuning (as shown in the notebook):

```
python -m vit_jax.main --workdir=/tmp/vit-$(date +%s) \
    --config=$(pwd)/vit_jax/configs/augreg.py:R_Ti_16 \
    --config.dataset=oxford_iiit_pet \
    --config.base_lr=0.01
```

Sources: [README.md:146-153](), [README.md:112-129]()

## LiT (Locked-image text Tuning) Tutorial

The `lit.ipynb` notebook demonstrates how to use LiT models, which combine vision and language models for zero-shot transfer capabilities.

### LiT Model Architecture

```mermaid
flowchart TD
    subgraph "LiT Model Structure"
        imageEncoder["Image Encoder (Vision Transformer)"]
        textEncoder["Text Encoder (Transformer)"]
        projection["Projection Layers"]
        similarity["Similarity Computation"]
    end
    
    subgraph "Inputs"
        images["Images"]
        texts["Text Prompts"]
    end
    
    subgraph "Outputs"
        imageEmbeddings["Image Embeddings"]
        textEmbeddings["Text Embeddings"]
        scores["Similarity Scores"]
    end
    
    images --> imageEncoder
    texts --> textEncoder
    
    imageEncoder --> imageEmbeddings
    textEncoder --> textEmbeddings
    
    imageEmbeddings --> projection
    textEmbeddings --> projection
    
    projection --> similarity
    similarity --> scores
```

Sources: [lit.ipynb:5-17](), [README.md:306-335]()

### Using LiT Models

The notebook demonstrates:

1. Loading pre-trained LiT models
2. Processing images with the image encoder
3. Converting text descriptions to tokens with the text encoder
4. Computing similarity between images and text

Key sections in the notebook:

- Model loading: [lit.ipynb:127-164]()
- Image preprocessing: [lit.ipynb:416-454]()
- Text tokenization and processing (not fully shown in the provided excerpts)
- Computing similarities for zero-shot classification or retrieval

Available LiT models include:

- LiT-B16B: Base model with ViT-B/16 image encoder
- LiT-L16L: Large model with ViT-L/16 image encoder
- LiT-L16S: Large image encoder with smaller text encoder
- LiT-L16Ti: Large image encoder with tiny text encoder

Sources: [lit.ipynb:99-114](), [README.md:306-347]()

## Common Usage Patterns

All three notebooks follow similar patterns for setting up the environment and loading models:

1. **Installation and Setup**:
   ```python
   # Clone repository and install dependencies
   git clone --depth=1 https://github.com/google-research/vision_transformer
   pip install -r vit_jax/requirements.txt  # For GPU
   # or
   pip install -r vit_jax/requirements-tpu.txt  # For TPU
   ```

2. **Loading Pre-trained Models**:
   ```python
   # For ViT/MLP-Mixer
   from vit_jax import models
   model = models.get_model('ViT-B_32')  # or other model name
   variables = model.load_variables()
   
   # For LiT
   model_name = 'LiT-B16B'
   lit_model = models.get_model(model_name)
   lit_variables = lit_model.load_variables()
   tokenizer = lit_model.get_tokenizer()
   ```

3. **Data Processing**:
   ```python
   # For image data
   from vit_jax import input_pipeline
   ds_train = input_pipeline.get_data_from_tfds(config=config, mode='train')
   ds_test = input_pipeline.get_data_from_tfds(config=config, mode='test')
   ```

Sources: [vit_jax.ipynb:171-204](), [vit_jax.ipynb:572-579](), [lit.ipynb:65-166]()

## Running the Tutorials on Cloud

For larger datasets or more compute-intensive fine-tuning, the README provides instructions for setting up the tutorials on Google Cloud VMs with GPUs or TPUs.

### VM Setup Process

```mermaid
flowchart TD
    createVM["Create VM with GPU/TPU"]
    setupEnv["Set Up Environment"]
    clone["Clone Repository"]
    install["Install Dependencies"]
    download["Download Pre-trained Models"]
    run["Run Fine-tuning/Inference"]
    
    createVM --> setupEnv
    setupEnv --> clone
    clone --> install
    install --> download
    download --> run
    
    subgraph "GPU Setup"
        gpuImage["Select ML Image"]
        gpuMachine["Choose Machine Type"]
        gpuAccel["Add GPU Accelerators"]
    end
    
    subgraph "TPU Setup"
        tpuIdentity["Set Up Service Identity"]
        tpuVM["Create TPU VM"]
        tpuVersion["Select TPU Version"]
    end
    
    createVM --- gpuImage
    createVM --- gpuMachine
    createVM --- gpuAccel
    
    createVM --- tpuIdentity
    createVM --- tpuVM
    createVM --- tpuVersion
```

Sources: [README.md:356-420](), [README.md:421-458]()

## Expected Results from Tutorials

The README provides expected results for various models on different datasets, which serves as a benchmark for users running the tutorials:

| Model | Dataset | Expected Accuracy | Training Time |
|-------|---------|-------------------|---------------|
| ViT-B/16 | CIFAR-10 | 98.86% | 39 minutes |
| ViT-B/16 | CIFAR-100 | 91.15% | 39 minutes |
| Mixer-B/16 | CIFAR-10 | 96.82% | 9.6 hours |
| Mixer-L/16 | CIFAR-10 | 98.34% | 10.0 hours |
| LiT-B16B | ImageNet zero-shot | 73.9% | - |
| LiT-L16L | ImageNet zero-shot | 75.7% | - |

Sources: [README.md:252-258](), [README.md:298-303](), [README.md:339-347]()

## Extending the Examples

The tutorials are designed to be extended for various purposes:

1. **Custom Datasets**: The `vit_jax_augreg.ipynb` notebook demonstrates how to use custom datasets for fine-tuning
2. **Different Model Configurations**: All notebooks show how to select and configure different model variants
3. **Hyperparameter Tuning**: Examples of adjusting learning rates, batch sizes, and other training parameters
4. **Model Export**: While not explicitly covered, the notebooks show how to load and manipulate model parameters

When extending the examples, users should consider:
- Memory constraints (adjusting batch sizes or using gradient accumulation)
- Dataset size and preprocessing needs
- Training time (TPUs offer significant speedups)
- Checkpoint selection (larger models may give better accuracy but require more compute)

Sources: [README.md:169-173](), [README.md:146-158]()

## Troubleshooting Common Issues

The tutorials include information on handling common issues:

1. **Out-of-memory errors**: Increase `--config.accum_steps` or decrease `--config.batch`
2. **Host OOM errors**: Decrease `--config.shuffle_buffer`
3. **TPU connectivity**: Ensure proper setup with `jax.tools.colab_tpu.setup_tpu()`
4. **Model loading errors**: Verify paths and model names against available checkpoints

Sources: [README.md:169-173](), [vit_jax.ipynb:362-369]()

---

# Page: ViT and AugReg Notebooks

# ViT and AugReg Notebooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [vit_jax.ipynb](vit_jax.ipynb)
- [vit_jax_augreg.ipynb](vit_jax_augreg.ipynb)

</details>



## Purpose and Scope

This page provides documentation for the Jupyter notebooks available in the Vision Transformer repository, specifically focusing on the `vit_jax.ipynb` and `vit_jax_augreg.ipynb` notebooks. These notebooks serve as interactive demonstrations and practical guides for using the Vision Transformer (ViT) and Augmentation & Regularization (AugReg) models implemented in JAX/Flax. While this document focuses on the notebook interfaces, for details on the underlying model architectures, please see [Model Architectures](#2) or for technical implementation details, see [Training System](#5).

## Overview of Notebooks

The repository provides two primary notebooks:

| Notebook | Primary Purpose | Best Used For |
|----------|----------------|---------------|
| `vit_jax.ipynb` | Demonstrates the JAX implementation of Vision Transformer models | Understanding ViT code and fine-tuning models |
| `vit_jax_augreg.ipynb` | Explores >50k pre-trained checkpoints from the AugReg paper | Selecting and using pre-trained models, inference, fine-tuning on custom datasets |

Sources: [README.md:46-72](), [vit_jax.ipynb:1-72]()

## Notebook Architecture and Integration

### Notebook Integration with System Components

```mermaid
flowchart TD
    subgraph "User Interface"
        UI["Jupyter Notebooks"] --> vit["vit_jax.ipynb"] 
        UI --> augreg["vit_jax_augreg.ipynb"]
    end

    subgraph "Model System"
        MS["Model Definitions"]
        CFG["Model Configurations"]
        CHK["Checkpoint Management"]
    end

    subgraph "Data Pipeline"
        DP["Data Loading"]
        PP["Preprocessing"]
    end

    subgraph "Training System"
        TS["Training Loop"]
        EVAL["Evaluation"]
    end

    vit --> MS
    vit --> CFG
    vit --> CHK
    vit --> DP
    vit --> PP
    vit --> TS
    vit --> EVAL

    augreg --> MS
    augreg --> CFG
    augreg --> CHK
    augreg --> DP
    augreg --> PP
    augreg --> TS
    augreg --> EVAL

    subgraph "External Resources"
        GCS["Google Cloud Storage\nPre-trained Checkpoints"]
    end

    GCS --> CHK
```

Sources: [README.md:46-72](), [vit_jax.ipynb:1-22](), [vit_jax_augreg.ipynb]()

## The vit_jax.ipynb Notebook

The `vit_jax.ipynb` notebook provides a hands-on introduction to the JAX implementation of Vision Transformer models. This notebook is designed to help users understand the code structure and allow them to experiment with different model configurations.

### Key Components and Workflow

```mermaid
flowchart TB
    Start["Setup Environment"] --> Clone["Clone Repository"]
    Clone --> Install["Install Dependencies"]
    Install --> Config["Configure JAX and TPU/GPU"]
    Config --> CheckModel["Inspect Model Files"]
    CheckModel --> Download["Download Pre-trained Model"]
    Download --> Load["Load Pre-trained Weights"]
    Load --> LoadData["Load Dataset"]
    LoadData --> Train["Fine-tune Model"]
    Train --> Evaluate["Evaluate Model"]
    
    subgraph "Code Structure"
        direction TB
        configs["configs/"] --> models_py["configs/models.py"]
        configs --> common_py["configs/common.py"]
        root["vit_jax/"] --> checkpoint_py["checkpoint.py"]
        root --> input_pipeline_py["input_pipeline.py"]
        root --> models_py_root["models.py"]
        root --> train_py["train.py"]
    end
```

Sources: [vit_jax.ipynb:72-160](), [vit_jax.ipynb:285-289](), [vit_jax.ipynb:538-548]()

### Setup and Installation

The notebook begins with setting up the environment, including:
1. Downloading code from GitHub repository
2. Installing necessary dependencies
3. Configuring JAX to work with available accelerators (GPU/TPU)
4. Downloading pre-trained model weights

### Model Inspection

The notebook allows users to explore key files in the codebase:
- `configs/common.py`: Common configuration parameters
- `configs/models.py`: Model architecture definitions
- `checkpoint.py`: Functionality for loading/saving checkpoints
- `input_pipeline.py`: Data loading and preprocessing 
- `models.py`: Implementation of the models
- `train.py`: Training and evaluation functions

### Fine-tuning and Evaluation

The notebook demonstrates how to:
- Load pre-trained models
- Set up training and evaluation datasets
- Configure fine-tuning parameters
- Run training and evaluation

Sources: [vit_jax.ipynb:72-289](), [vit_jax.ipynb:538-548]()

## The vit_jax_augreg.ipynb Notebook

The `vit_jax_augreg.ipynb` notebook focuses on exploring and utilizing the >50k Vision Transformer and hybrid checkpoints from the "How to train your ViT?" paper (AugReg). It provides functionality for selecting models, performing inference, and fine-tuning on custom datasets.

### Key Features and Workflow

```mermaid
flowchart TD
    Start["Setup Environment"] --> Download["Download Checkpoint Metadata"]
    Download --> Browse["Browse Available Models"]
    Browse --> Select["Select Model Checkpoint"]
    Select --> Load["Load Model Weights"]
    Load --> Inference["Run Inference"]
    
    Browse --> Filter["Filter Models by Criteria"]
    Filter --> Compare["Compare Model Performance"]
    
    Load --> CustomDS["Load Custom Dataset"]
    CustomDS --> Finetune["Fine-tune on Custom Data"]
    
    subgraph "Model Selection"
        direction LR
        Models["AugReg Model Repository\n>50k models"] -- "Filter by:" --> Criteria
        Criteria -- "Architecture" --> Arch["ViT-B/16, ViT-L/32, etc."]
        Criteria -- "Pre-training" --> Pretrain["ImageNet-21k"]
        Criteria -- "Regularization" --> Reg["Augmentation Level"]
        Criteria -- "Performance" --> Perf["Upstream Accuracy"]
    end
```

Sources: [README.md:56-72](), [vit_jax_augreg.ipynb]()

### AugReg Model Exploration

This notebook allows users to explore and compare over 50,000 model checkpoints with varying:
- Model architectures (ViT-B/16, ViT-L/32, R50+ViT-B_16, etc.)
- Pre-training datasets (primarily ImageNet-21k)
- Regularization and augmentation strategies
- Performance metrics on various downstream tasks

### Inference and Fine-tuning

The notebook provides functionality for:
- Loading pre-trained checkpoints directly from Google Cloud Storage
- Running inference using both JAX code and PyTorch (`timm` library)
- Fine-tuning on standard TFDS datasets
- Fine-tuning on custom datasets (including direct reading from Google Drive)

### Custom Dataset Support

The notebook includes specific support for working with custom datasets:
- Support for datasets in TensorFlow Datasets (TFDS)
- Support for custom datasets with individual JPEG files
- Direct integration with Google Drive for loading personal datasets

Sources: [README.md:56-72](), [vit_jax_augreg.ipynb]()

## Available Pre-trained Models

Both notebooks provide access to a variety of pre-trained model checkpoints. The following table highlights some of the recommended models from the AugReg paper:

| Model | Pre-trained Checkpoint | Size | Fine-tuned Checkpoint | Resolution | Img/sec | ImageNet accuracy |
|-------|------------------------|------|------------------------|------------|---------|-------------------|
| L/16  | gs://vit_models/augreg/L_16-i21k-300ep-lr_0.001-aug_strong1-wd_0.1-do_0.0-sd_0.0.npz | 1243 MiB | gs://vit_models/augreg/L_16-i21k-300ep-lr_0.001-aug_strong1-wd_0.1-do_0.0-sd_0.0--imagenet2012-steps_20k-lr_0.01-res_384.npz | 384 | 50 | 85.59% |
| B/16  | gs://vit_models/augreg/B_16-i21k-300ep-lr_0.001-aug_medium1-wd_0.1-do_0.0-sd_0.0.npz | 391 MiB | gs://vit_models/augreg/B_16-i21k-300ep-lr_0.001-aug_medium1-wd_0.1-do_0.0-sd_0.0--imagenet2012-steps_20k-lr_0.03-res_384.npz | 384 | 138 | 85.49% |
| Ti/16 | gs://vit_models/augreg/Ti_16-i21k-300ep-lr_0.001-aug_none-wd_0.03-do_0.0-sd_0.0.npz | 37 MiB | gs://vit_models/augreg/Ti_16-i21k-300ep-lr_0.001-aug_none-wd_0.03-do_0.0-sd_0.0--imagenet2012-steps_20k-lr_0.03-res_384.npz | 384 | 610 | 78.22% |

Sources: [README.md:212-226]()

## Code Structure and Components

The following diagram shows how the notebooks interact with the codebase components:

```mermaid
classDiagram
    class vit_jax_notebook {
        +Setup()
        +LoadModels()
        +VisualizeData()
        +FineTune()
        +Evaluate()
    }
    
    class vit_jax_augreg_notebook {
        +Setup()
        +BrowseModels()
        +SelectCheckpoint()
        +LoadCustomDataset()
        +FineTune()
        +Inference()
    }
    
    class common_config {
        +get_config()
        +with_dataset()
    }
    
    class models_config {
        +MODEL_CONFIGS
        +AUGREG_CONFIGS
        +get_b16_config()
        +get_l16_config()
    }
    
    class checkpoint {
        +load()
        +load_pretrained()
        +interpolate_posembed()
    }
    
    class input_pipeline {
        +get_datasets()
        +get_data_from_tfds()
        +preprocess_data()
    }
    
    class models {
        +get_model()
        +VisionTransformer
        +MlpMixer
    }
    
    class train {
        +train_and_evaluate()
        +evaluate_model()
    }
    
    vit_jax_notebook --> common_config
    vit_jax_notebook --> models_config
    vit_jax_notebook --> checkpoint
    vit_jax_notebook --> input_pipeline
    vit_jax_notebook --> models
    vit_jax_notebook --> train
    
    vit_jax_augreg_notebook --> common_config
    vit_jax_augreg_notebook --> models_config
    vit_jax_augreg_notebook --> checkpoint
    vit_jax_augreg_notebook --> input_pipeline
    vit_jax_augreg_notebook --> models
    vit_jax_augreg_notebook --> train
```

Sources: [vit_jax.ipynb:538-548](), [vit_jax_augreg.ipynb]()

## Using the Notebooks

### Running the Notebooks

Both notebooks can be run in Google Colab with either GPU or TPU acceleration. The notebooks provide options for:

1. Accessing data:
   - Using ephemeral storage (changes will be lost when the runtime disconnects)
   - Storing data in your personal Google Drive (requires authorization)

2. Compute options:
   - GPU runtime (single Nvidia Tesla T4 in Colab)
   - TPU runtime (TPUv2-8 in Colab, with slower network connectivity)

For serious fine-tuning with substantial data, it's recommended to set up a dedicated machine rather than using Colab. See the section on [Running on cloud](#8) for details.

Sources: [README.md:72-83]()

### Performance Considerations

The notebooks have some limitations when running in Colab:

- Google Colab only supports a single GPU (Nvidia Tesla T4)
- TPUs are attached indirectly with slow network communication
- For non-trivial amounts of data, a dedicated machine is recommended

For memory management, available options include:
- Adjusting `--config.accum_steps` (default 8) to handle memory constraints
- Decreasing batch size with `--config.batch` (default 512)
- Adjusting learning rate accordingly when changing batch size
- Decreasing shuffle buffer size `--config.shuffle_buffer` (default 50000) for host memory issues

Sources: [README.md:72-174]()

## Configuration Options

Both notebooks expose various configuration options:

### Model Configuration

```python
# Model selection
model_name = 'ViT-B_32'  # Options: "ViT-B_32", "ViT-B_16", "ViT-L_16", etc.

# Dataset selection
dataset = 'cifar10'  # Options: "cifar10", "cifar100", "imagenet2012", etc.

# Fine-tuning parameters
config = common_config.with_dataset(common_config.get_config(), dataset)
config.batch = 512
config.pp.crop = 224
```

### AugReg-specific Options

The `vit_jax_augreg.ipynb` notebook provides additional filtering options for the >50k models:

- Filter by model architecture: ViT-B/16, ViT-L/32, hybrid models, etc.
- Filter by pre-training dataset: ImageNet-21k
- Filter by augmentation and regularization strategies
- Sort by upstream validation accuracy

Sources: [vit_jax.ipynb:635-652](), [vit_jax_augreg.ipynb]()

## Conclusion

The `vit_jax.ipynb` and `vit_jax_augreg.ipynb` notebooks provide powerful interfaces for working with Vision Transformer models implemented in JAX. While the first notebook focuses on understanding the code and implementation details, the second notebook offers a more practical approach for exploring pre-trained models and performing inference or fine-tuning on custom datasets.

For users interested in understanding the model architecture in depth, see the [Vision Transformer](#2.1) and [MLP-Mixer](#2.2) documentation pages. For more details on training, see the [Training System](#5) documentation.

---

# Page: LiT Model Notebook

# LiT Model Notebook

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [lit.ipynb](lit.ipynb)
- [vit_jax/models_lit.py](vit_jax/models_lit.py)

</details>



## 1. Purpose and Scope

This document provides a comprehensive guide to using the LiT (Locked-image text Tuning) model notebook, which enables users to perform zero-shot image classification and cross-modal retrieval. The LiT notebook demonstrates how to use pre-trained LiT models that combine a Vision Transformer for image encoding and a BERT/Transformer-based model for text encoding.

For information about the Vision Transformer (ViT) and AugReg notebooks, see [ViT and AugReg Notebooks](#7.1).

Sources: [README.md:307-335](), [lit.ipynb:9-17]()

## 2. What is LiT?

Locked-image text Tuning (LiT) is a technique for training multimodal vision-language models that's described in the paper ["LiT: Zero-Shot Transfer with Locked-image text Tuning"](https://arxiv.org/abs/2111.07991). The key concept in LiT is to keep the image tower "locked" (frozen) while only training the text tower, which simplifies the training process and leads to better zero-shot transfer performance.

LiT models enable:
- Zero-shot image classification
- Image-to-text retrieval
- Text-to-image retrieval

The repository provides evaluation code for pre-trained LiT models with benchmark results including:

| Model | B16B_2 | L16L |
| :--- | ---: | ---: |
| ImageNet zero-shot | 73.9% | 75.7% |
| ImageNet v2 zero-shot | 65.1% | 66.6% |
| CIFAR100 zero-shot | 79.0% | 80.5% |
| Pets37 zero-shot | 83.3% | 83.3% |
| MS-COCO Captions image-to-text retrieval | 51.6% | 48.5% |
| MS-COCO Captions text-to-image retrieval | 31.8% | 31.1% |

Sources: [README.md:306-348]()

## 3. LiT Model Architecture

LiT models combine two main components: an image encoder and a text encoder, which project images and text into a shared embedding space.

```mermaid
flowchart TB
    subgraph "LiT Model Architecture"
        direction TB
        
        subgraph "Image Tower"
            direction TB
            images["Images"]
            vit["Vision Transformer"]
            img_head["Optional Image Head"]
            img_norm["Normalization"]
            images --> vit
            vit --> img_head
            img_head --> img_norm
        end
        
        subgraph "Text Tower"
            direction TB
            text["Text"]
            txt_encoder["BERT or TextTransformer"]
            txt_head["Optional Text Head"]
            txt_norm["Normalization"]
            text --> txt_encoder
            txt_encoder --> txt_head
            txt_head --> txt_norm
        end
        
        img_norm --> embeddings
        txt_norm --> embeddings
        
        embeddings["Normalized Embeddings"]
        similarity["Cosine Similarity"]
        embeddings --> similarity
        
        temperature["Temperature Parameter 't'"]
        temperature --> similarity
        
        similarity --> applications
        applications["Applications: Zero-shot Classification, Image-Text Retrieval"]
    end
```

Sources: [vit_jax/models_lit.py:109-247]()

## 4. Key Components

### 4.1 Image Tower

The image tower in LiT uses a Vision Transformer architecture to encode images. The implementation reuses `VisionTransformer` from the models_vit module. Key characteristics include:

- Input images are resized to a specific size (typically 224×224)
- Vision Transformer processes the images to produce feature vectors
- Optional output head can be added if needed
- Final embeddings are L2-normalized

```mermaid
flowchart LR
    subgraph "Vision Transformer Flow"
        img_input["Input Image"]
        img_preprocess["Preprocessing\n(Resize, Normalize)"]
        img_patching["Image Patching\n& Embedding"]
        img_transformer["Transformer\nLayers"]
        img_cls["CLS Token\nExtraction"]
        img_output["Image\nEmbedding"]
        
        img_input --> img_preprocess
        img_preprocess --> img_patching
        img_patching --> img_transformer
        img_transformer --> img_cls
        img_cls --> img_output
    end
```

Sources: [vit_jax/models_lit.py:232-242]()

### 4.2 Text Tower

LiT supports two types of text encoders:

1. **BERT Model**: Uses the BERT encoder from Flaxformer with either base or large configuration
2. **TextTransformer**: A simpler transformer-based text encoder

Both text encoders:
- Take tokenized text as input
- Process tokens through transformer layers
- Extract a feature vector (CLS token for BERT, last token for TextTransformer)
- Apply optional projection head
- Normalize the embeddings

```mermaid
flowchart LR
    subgraph "Text Encoder Flow"
        txt_input["Input Text"]
        txt_tokenize["Tokenization"]
        txt_embedding["Token\nEmbedding"]
        txt_transformer["Transformer\nLayers"]
        txt_pooling["Feature\nPooling"]
        txt_output["Text\nEmbedding"]
        
        txt_input --> txt_tokenize
        txt_tokenize --> txt_embedding
        txt_embedding --> txt_transformer
        txt_transformer --> txt_pooling
        txt_pooling --> txt_output
    end
```

Sources: [vit_jax/models_lit.py:38-106]()

## 5. Using the LiT Notebook

The LiT notebook provides a simple interface for using pre-trained LiT models. Here's an overview of the workflow:

```mermaid
flowchart TD
    subgraph "LiT Notebook Workflow"
        start["Load LiT Model"]
        load_vars["Load Model Variables"]
        get_tkn["Get Tokenizer"]
        get_img_pp["Get Image Preprocessing"]
        
        prepare_img["Prepare Images"]
        prepare_txt["Prepare Text"]
        
        apply_model["Apply Model to Images/Text"]
        
        embeddings["Get Embeddings"]
        tasks["Perform Tasks\n(Classification, Retrieval)"]
        
        start --> load_vars
        start --> get_tkn
        start --> get_img_pp
        
        get_img_pp --> prepare_img
        get_tkn --> prepare_txt
        
        prepare_img --> apply_model
        prepare_txt --> apply_model
        
        load_vars --> apply_model
        
        apply_model --> embeddings
        embeddings --> tasks
    end
```

Sources: [lit.ipynb:25-166]()

### 5.1 Available LiT Models

Several pre-trained LiT models are available, with the following naming convention:
- **LiT-B16B**: Vision Transformer Base/16 with BERT Base
- **LiT-L16L**: Vision Transformer Large/16 with BERT Large
- **LiT-L16S**: Vision Transformer Large/16 with a small text encoder
- **LiT-L16Ti**: Vision Transformer Large/16 with a tiny text encoder

You can check the available models with:
```python
[name for name in models.model_configs.MODEL_CONFIGS if name.startswith('LiT')]
```

Sources: [lit.ipynb:98-114]()

### 5.2 Model Loading and Setup

To use a LiT model, you first need to load it and its variables:

```python
model_name = 'LiT-B16B'
lit_model = models.get_model(model_name)
lit_variables = lit_model.load_variables()
tokenizer = lit_model.get_tokenizer()
image_preprocessing = lit_model.get_image_preprocessing()
pp = lit_model.get_pp()
```

The model loads its weights from Google Cloud Storage or from a local cache.

Sources: [lit.ipynb:120-165](), [vit_jax/models_lit.py:133-157]()

### 5.3 Processing Images

To process images with LiT:

1. Load images (e.g., from TFDS or files)
2. Apply the image preprocessing function to resize and normalize the images
3. The preprocessing converts the images to float32 tensors with values in the range [-1.0, 1.0]

```python
images_list = [example['image'].numpy() for _, example in zip(range(5), ds)]
images = image_preprocessing(images_list)
```

Sources: [lit.ipynb:414-453]()

### 5.4 Processing Text

To process text with LiT:

1. Prepare your text inputs as strings
2. Use the tokenizer to convert the text to token IDs
3. The tokenizer handles padding and truncation to the model's expected sequence length

```python
# Example (not from the notebook)
text_inputs = ["a photo of a cat", "a drawing of a dog"]
tokens = tokenizer(text_inputs)
```

Sources: [vit_jax/models_lit.py:176-180]()

### 5.5 Applying the Model

Once you have processed images and text, you can apply the model to get embeddings:

```python
zimg, ztxt, out = lit_model.apply({'params': lit_variables['params']}, 
                                  images=images, tokens=tokens)
```

The model returns:
- `zimg`: Normalized image embeddings
- `ztxt`: Normalized text embeddings
- `out`: Dictionary with additional outputs including norms and temperature

Sources: [vit_jax/models_lit.py:187-247]()

## 6. Implementation Details

### 6.1 LitModel Class

The core of the implementation is the `LitModel` class in [vit_jax/models_lit.py:109-247](). This class:

- Defines the overall model architecture
- Handles loading of model variables
- Provides methods for preprocessing and tokenization
- Implements the forward pass that computes embeddings

```mermaid
classDiagram
    class LitModel {
        +image: ConfigDict
        +text_model: str
        +text: ConfigDict
        +pp: ConfigDict
        +out_dim: Tuple
        +model_name: str
        +load_variables(path, cache)
        +get_pp(crop)
        +get_tokenizer()
        +get_image_preprocessing(crop)
        +__call__(images, tokens)
    }
    
    class BertModel {
        +config: str
        +num_classes: Optional[int]
        +__call__(tokens)
    }
    
    class TextTransformer {
        +num_classes: int
        +width: int
        +num_layers: int
        +mlp_dim: int
        +num_heads: int
        +dropout_rate: float
        +vocab_size: int
        +__call__(x)
    }
    
    class VisionTransformer {
        +num_classes: int
        +patches: ConfigDict
        +hidden_size: int
        +...
        +__call__(x, train)
    }
    
    LitModel --> BertModel: uses for text
    LitModel --> TextTransformer: uses for text
    LitModel --> VisionTransformer: uses for images
```

Sources: [vit_jax/models_lit.py:109-247]()

### 6.2 Text Encoders

LiT supports two types of text encoders:

1. **BertModel** [vit_jax/models_lit.py:38-67]():
   - Wraps the BertEncoder from Flaxformer
   - Uses the CLS token as the text representation
   - Supports base and large configurations

2. **TextTransformer** [vit_jax/models_lit.py:70-106]():
   - A simpler transformer implementation
   - Uses the last token as the text representation
   - Has configurable width, depth, and other hyperparameters

The model selection is based on the `text_model` parameter which can be either 'bert' or 'text_transformer'.

Sources: [vit_jax/models_lit.py:38-106]()

### 6.3 Model Outputs and Normalization

The model normalizes both image and text embeddings to enable cosine similarity computations:

```python
out['img/norm'] = jnp.linalg.norm(zimg, axis=1, keepdims=True)
out['img/normalized'] = zimg = zimg / (out['img/norm'] + 1e-8)

out['txt/norm'] = jnp.linalg.norm(ztxt, axis=1, keepdims=True)
out['txt/normalized'] = ztxt = ztxt / (out['txt/norm'] + 1e-8)
```

The model also includes a learnable temperature parameter `t` that scales the dot product similarities:

```python
t = self.param('t', nn.initializers.zeros, (1,), jnp.float32)
out['t'] = jnp.exp(t)
```

Sources: [vit_jax/models_lit.py:229-247]()

## 7. Practical Applications

### 7.1 Zero-Shot Image Classification

LiT models excel at zero-shot image classification where the model classifies images into categories it hasn't explicitly been trained on. The process works by:

1. Creating text embeddings for prompts like "a photo of a {class}"
2. Computing image embeddings for the target images
3. Calculating similarities between image and text embeddings
4. Selecting the class with the highest similarity score

```mermaid
flowchart LR
    subgraph "Zero-shot Classification"
        img["Image"]
        class_names["Class Names\n(cat, dog, etc.)"]
        
        prompts["Text Prompts\n'a photo of a {class}'"]
        
        img_embed["Image\nEmbedding"]
        txt_embed["Text\nEmbeddings"]
        
        sim["Similarity\nScores"]
        
        prediction["Predicted\nClass"]
        
        img --> img_embed
        class_names --> prompts
        prompts --> txt_embed
        
        img_embed --> sim
        txt_embed --> sim
        
        sim --> prediction
    end
```

Sources: [README.md:336-348]()

### 7.2 Image-Text Retrieval

LiT models can be used for cross-modal retrieval tasks:

- **Image-to-text retrieval**: Find the most relevant caption for a given image
- **Text-to-image retrieval**: Find the most relevant image for a given text query

The process involves:
1. Computing embeddings for all images and text
2. Calculating the similarity matrix between all pairs
3. Ranking the results based on similarity scores

Sources: [README.md:336-348]()

## 8. Conclusion

The LiT model notebook provides a practical way to use pre-trained Locked-image text Tuning models for various vision-language tasks. By combining Vision Transformers for images and BERT/Transformer models for text, LiT creates a powerful multimodal system that can perform zero-shot classification and cross-modal retrieval with impressive accuracy.

The notebook demonstrates how to load models, preprocess inputs, and get embeddings that can be used for downstream tasks. For training LiT models, users should refer to the training code in the big_vision repository referenced in the README.

Sources: [README.md:331-335](), [lit.ipynb:9-17]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [vit_jax/main.py](vit_jax/main.py)

</details>



This document explains how to use the command line interface (CLI) for the Vision Transformer (ViT) repository. The CLI provides functionality for training, fine-tuning, and evaluating ViT, MLP-Mixer, and LiT models using JAX/Flax. For information on Python API usage, see [Tutorials and Examples](#7).

## Overview

The command line interface serves as the primary entry point for working with the Vision Transformer models. It allows users to:

1. Fine-tune pre-trained models on custom datasets
2. Measure inference time performance
3. Configure model parameters, training schedules, and evaluation settings

```mermaid
flowchart TD
    subgraph "Command Line Interface"
        CLI["main.py Entry Point"]
        Args["Command Line Arguments"]
        Config["Configuration System"]
    end
    
    subgraph "Core Systems"
        Train["Training System"]
        Infer["Inference System"]
        Models["Model Registry"]
        Data["Data Pipeline"]
    end
    
    CLI -->|"--config flag"| Config
    CLI -->|"--workdir flag"| Train
    CLI -->|"parse arguments"| Args
    
    Args --> Train
    Args --> Infer
    
    Config -->|"load model configuration"| Models
    Config -->|"load dataset configuration"| Data
    
    Models --> Train
    Data --> Train
    Models --> Infer
```

Sources: [vit_jax/main.py:15-78](), [README.md:112-170]()

## Command Structure

The basic structure of the command line interface revolves around the `main.py` entry point, which accepts flags to control its behavior.

### Required Flags

| Flag | Description | Example |
|------|-------------|---------|
| `--workdir` | Directory to store logs and model data | `--workdir=/tmp/vit-run1` |
| `--config` | Path to configuration file with optional parameters | `--config=vit_jax/configs/vit.py:b16,cifar10` |

### Optional Flags

| Flag | Description | Default |
|------|-------------|---------|
| `--jax_backend_target` | JAX backend target | System default |
| `--jax_xla_backend` | JAX XLA backend | System default |

Sources: [vit_jax/main.py:27-38](), [README.md:112-170]()

## Command Line Workflow

This diagram illustrates the control flow when using the command line interface:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "main.py"
    participant Config as "Configuration System"
    participant Trainer as "train_and_evaluate"
    participant InferenceTime as "inference_time"
    
    User->>CLI: python -m vit_jax.main --workdir=X --config=Y
    CLI->>CLI: Process command line arguments
    CLI->>Config: Load configuration file
    
    alt trainer = train
        CLI->>Trainer: Call train_and_evaluate()
        Trainer->>User: Training results and checkpoints
    else trainer = inference_time
        CLI->>InferenceTime: Call inference_time()
        InferenceTime->>User: Performance metrics
    end
```

Sources: [vit_jax/main.py:40-72]()

## Configuration System

The configuration system is a key part of the CLI that determines the model architecture, datasets, and training parameters. Configurations are specified using the `--config` flag with optional parameters.

### Configuration Format

The configuration is specified with a path to a config file and optional parameters:

```
--config=PATH_TO_CONFIG[:PARAM1,PARAM2,...]
```

For example:
```
--config=vit_jax/configs/vit.py:b16,cifar10
```

This loads the `vit.py` configuration file and sets parameters for the ViT-B/16 model and CIFAR-10 dataset.

Sources: [README.md:112-126]()

## Common Command Examples

### Fine-tuning a ViT Model

```bash
python -m vit_jax.main --workdir=/tmp/vit-$(date +%s) \
    --config=$(pwd)/vit_jax/configs/vit.py:b16,cifar10 \
    --config.pretrained_dir='gs://vit_models/imagenet21k'
```

This command:
- Creates a timestamped working directory
- Loads the ViT configuration for B/16 model on CIFAR10
- Uses pretrained weights from the specified Google Cloud Storage bucket

### Fine-tuning an MLP-Mixer Model

```bash
python -m vit_jax.main --workdir=/tmp/vit-$(date +%s) \
    --config=$(pwd)/vit_jax/configs/mixer_base16_cifar10.py \
    --config.pretrained_dir='gs://mixer_models/imagenet21k'
```

### Fine-tuning with AugReg Models

```bash
python -m vit_jax.main --workdir=/tmp/vit-$(date +%s) \
    --config=$(pwd)/vit_jax/configs/augreg.py:R_Ti_16 \
    --config.dataset=oxford_iiit_pet \
    --config.base_lr=0.01
```

Sources: [README.md:112-154]()

## CLI Component Relationship

This diagram shows how the CLI connects to the core components of the Vision Transformer system:

```mermaid
graph TD
    subgraph "Command Line Interface"
        main["vit_jax.main"]
        flags["Command Line Flags"]
    end
    
    subgraph "Configuration System"
        config_files["Configuration Files"]
        model_configs["MODEL_CONFIGS Dictionary"]
        dataset_presets["DATASET_PRESETS"]
    end
    
    subgraph "Training System"
        train_and_evaluate["train_and_evaluate()"]
        checkpoint_mgmt["Checkpoint Management"]
    end
    
    subgraph "Data System"
        get_datasets["get_datasets()"]
        tfds["TensorFlow Datasets"]
        custom_dirs["Custom Image Directories"]
    end
    
    subgraph "Model System"
        ViT["Vision Transformer Models"]
        MLP["MLP-Mixer Models"]
        LiT["LiT Models"]
    end
    
    main -->|"parses"| flags
    flags -->|"specifies"| config_files
    config_files -->|"references"| model_configs
    config_files -->|"references"| dataset_presets
    
    main -->|"calls"| train_and_evaluate
    main -->|"calls"| inference_time["inference_time()"]
    
    train_and_evaluate -->|"uses"| checkpoint_mgmt
    train_and_evaluate -->|"uses"| get_datasets
    
    get_datasets -->|"loads from"| tfds
    get_datasets -->|"loads from"| custom_dirs
    
    model_configs -->|"instantiates"| ViT
    model_configs -->|"instantiates"| MLP
    model_configs -->|"instantiates"| LiT
    
    train_and_evaluate -->|"trains"| ViT
    train_and_evaluate -->|"trains"| MLP
    train_and_evaluate -->|"trains"| LiT
```

Sources: [vit_jax/main.py:15-78](), [README.md:26-45]()

## Memory and Performance Considerations

When using the CLI, consider the following memory and performance tips:

### Memory Management
- If you encounter out-of-memory errors, increase `--config.accum_steps=8`
- Alternatively, decrease the batch size with `--config.batch=512` (and adjust `--config.base_lr` accordingly)
- For host memory issues, decrease the shuffle buffer with `--config.shuffle_buffer=50000`

### Hardware Considerations
- The CLI automatically uses all available GPUs/TPUs for fine-tuning
- TPUs can be significantly faster than GPUs for larger models
- For detailed information on setting up cloud resources for training, see [Running on cloud](#4) section

Sources: [README.md:155-174](), [README.md:349-456]()

## Multi-Host Training

For multi-host training scenarios, the CLI includes flags for configuring JAX's distributed training capabilities:

```mermaid
flowchart LR
    subgraph "Command Line Interface"
        main["vit_jax.main"]
        jax_flags["JAX CLI Flags"]
    end
    
    subgraph "Host 0"
        process0["JAX Process 0"]
        devices0["Local Devices"]
    end
    
    subgraph "Host 1"
        process1["JAX Process 1"]
        devices1["Local Devices"]
    end
    
    subgraph "Host N"
        processN["JAX Process N"]
        devicesN["Local Devices"]
    end
    
    main -->|"configures"| jax_flags
    jax_flags -->|"--jax_backend_target"| backend["JAX Backend"]
    jax_flags -->|"--jax_xla_backend"| xla["XLA Backend"]
    
    backend --> process0
    backend --> process1
    backend --> processN
    
    process0 -->|"controls"| devices0
    process1 -->|"controls"| devices1
    processN -->|"controls"| devicesN
```

The CLI provides system information during startup:
- JAX process index and count
- Available local devices
- XLA backend in use

These details help with debugging distributed training configurations.

Sources: [vit_jax/main.py:50-56](), [README.md:396-418]()

## Summary of CLI Entry Points

The command line interface provides two main entry points based on the configuration's `trainer` parameter:

1. `train` - Calls the `train_and_evaluate` function for model training and evaluation
2. `inference_time` - Calls the `inference_time` function for performance measurement

When not specified, `train` is used as the default trainer.

Sources: [vit_jax/main.py:67-72]()

---

# Page: Development and Contribution

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [README.md](README.md)
- [setup.py](setup.py)
- [version.py](version.py)
- [vit_jax/train_test.py](vit_jax/train_test.py)

</details>



This document provides guidance for developers who want to contribute to the Vision Transformer (ViT) repository. It covers setting up the development environment, understanding the repository structure, testing procedures, and contribution guidelines. For information about using the library for model fine-tuning, see [Training System](#5).

## Development Environment Setup

The Vision Transformer repository requires Python 3.10 or later. The codebase is built on JAX/Flax and supports both GPU and TPU acceleration.

### Prerequisites

Before contributing to the repository, ensure you have the following:

- Python 3.10+
- Git
- Access to TPU or GPU (optional, but recommended for training)

### Setting Up the Environment

1. Clone the repository:
```bash
git clone https://github.com/google-research/vision_transformer.git
cd vision_transformer
```

2. Create a virtual environment:
```bash
python -m venv env
source env/bin/activate  # On Windows: env\Scripts\activate
```

3. Install dependencies based on your hardware:

For GPU:
```bash
pip install -r vit_jax/requirements.txt
```

For TPU:
```bash
pip install -r vit_jax/requirements-tpu.txt
```

4. Install development dependencies:
```bash
pip install -e ".[test]"
```

5. Install Flaxformer (required external dependency):
```bash
pip install git+https://github.com/google/flaxformer
```

Sources: [setup.py:28-46](), [README.md:87-106]()

## Repository Structure

The Vision Transformer repository implements multiple model architectures (ViT, MLP-Mixer, and LiT) with a modular codebase. Understanding the structure is essential for making meaningful contributions.

### Development Workflow Architecture

```mermaid
flowchart TD
    subgraph "Development Environment"
        clone["Clone Repository"]
        setup["Set Up Environment"]
        install["Install Dependencies"]
        branch["Create Feature Branch"]
        develop["Implement Changes"]
        test["Run Tests"]
        pr["Create Pull Request"]
    end

    subgraph "CI/CD Pipeline"
        github["GitHub Actions"]
        build["Build Job"]
        pytest["Run pytest"]
    end

    clone --> setup
    setup --> install
    install --> branch
    branch --> develop
    develop --> test
    test --> pr
    pr --> github
    github --> build
    build --> pytest
```

### Core Code Organization

```mermaid
graph TD
    subgraph "Repository Components"
        main["vit_jax.main"]
        train["vit_jax.train"]
        models["vit_jax.models"]
        input["vit_jax.input_pipeline"]
        checkpoint["vit_jax.checkpoint"]

        subgraph "Model Definitions"
            vit["VisionTransformer"]
            mixer["MlpMixer"] 
            lit["LiT"]
            hybrid["Hybrid Models"]
        end

        subgraph "Configuration System"
            config["vit_jax.configs"]
            common["common.py"]
            model_configs["models.py"]
            augreg["augreg.py"]
        end

        subgraph "Testing Framework"
            test_utils["test_utils.py"]
            train_test["train_test.py"]
        end
    end

    main --> train
    train --> models
    train --> input
    train --> checkpoint
    models --> vit
    models --> mixer
    models --> lit
    models --> hybrid
    train --> config
    config --> common
    config --> model_configs
    config --> augreg
    test_utils --> train_test
```

Sources: [README.md:12-24]()

## Testing

The repository uses pytest for testing. All contributions should include appropriate tests.

### Running Tests

To run all tests:
```bash
pytest vit_jax
```

To run a specific test file:
```bash
pytest vit_jax/train_test.py
```

### Writing Tests

The repository follows standard pytest patterns. Review existing tests in files like [vit_jax/train_test.py:37-76]() to understand the testing structure.

Key points for writing tests:
- Use the `parameterized` library for parametrized tests
- Mock external dependencies when appropriate
- Test both success and failure cases
- Keep tests focused and independent

### Continuous Integration

GitHub Actions automatically runs tests on pull requests to ensure code quality. The workflow is defined in [.github/workflows/build.yml:1-33]().

```mermaid
sequenceDiagram
    participant Developer
    participant GitHub as "GitHub Repository"
    participant CI as "GitHub Actions CI"
    
    Developer->>GitHub: Push code or open PR
    GitHub->>CI: Trigger workflow
    CI->>CI: Install dependencies
    CI->>CI: Run pytest
    CI->>GitHub: Report test results
    GitHub->>Developer: Display test status
```

Sources: [.github/workflows/build.yml:1-33](), [vit_jax/train_test.py:15-80]()

## Contributing Guidelines

### Code Style

The codebase follows Google's Python style guide. Key points:

- Use 2-space indentation
- Maximum line length of 80 characters
- Include type annotations
- Add docstrings for all public functions and classes
- Add copyright headers to new files

### Pull Request Process

1. Create a new branch for your feature or bugfix
2. Implement your changes with appropriate tests
3. Ensure all tests pass locally
4. Submit a pull request to the main branch
5. Address any feedback from reviewers

### Versioning

The repository follows semantic versioning. The current version is defined in [version.py:17]().

Sources: [version.py:15-17]()

## Packaging and Distribution

The repository uses setuptools for packaging. The package configuration is in [setup.py:15-80]().

### Building the Package

To build the package:
```bash
python setup.py sdist bdist_wheel
```

### Dependencies

The package has several dependencies, including:

- JAX and Flax for model implementation
- TensorFlow and TensorFlow Datasets for data loading
- Flaxformer for transformer components
- NumPy, SciPy, and other scientific computing libraries

See [setup.py:28-46]() for the complete list of dependencies.

## Advanced Development Setups

For more intensive development, especially when working with large models or datasets, you may want to set up a cloud environment.

### Cloud VM Setup

The repository provides scripts for setting up cloud VMs with either GPUs or TPUs. For detailed instructions, see [README.md:349-418]().

Key points:
- Use `gcloud` commands to create and manage VMs
- Different configurations are needed for GPU vs TPU setups
- TPU VMs require special setup commands

### Development on TPUs

Working with TPUs requires additional setup:
1. Create a TPU VM using Google Cloud commands
2. Install TPU-specific dependencies
3. Verify JAX can see TPU devices with `python -c 'import jax; print(jax.devices())'`

Sources: [README.md:349-456]()

## Debugging and Troubleshooting

### Common Issues

1. **Out-of-memory errors**: Reduce batch size or increase accumulation steps
```python
# Example config adjustment
config.batch = 256  # Reduced from 512
config.accum_steps = 8  # Increased from 4
```

2. **Host memory issues**: Reduce shuffle buffer size
```python
config.shuffle_buffer = 25000  # Reduced from 50000
```

3. **Import errors**: Ensure all dependencies are installed correctly

Sources: [README.md:165-174]()

## Model Development Guidelines

When developing new models or modifying existing ones:

1. Follow the established pattern in [vit_jax/configs/models.py]()
2. Use the configuration system for hyperparameters
3. Ensure compatibility with the checkpoint system
4. Add appropriate tests for new functionality
5. Document model architecture and performance characteristics

The repository uses a registration pattern for models, allowing them to be referenced by name in configuration files.

Sources: [README.md:25-45]()