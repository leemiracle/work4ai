# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a high-level overview of the L2P/DualPrompt repository, introducing its purpose, architecture, and main components. This overview covers the fundamental design decisions, core methods, repository organization, and supported benchmarks. For detailed setup instructions, see [Getting Started](#2). For in-depth explanations of L2P and DualPrompt mechanisms, see [Core Concepts](#3). For architectural details, see [System Architecture](#4).

**Sources:** [README.md:1-22]()

## Repository Purpose

This repository implements two prompt-based continual learning methods for Vision Transformers:

- **Learning to Prompt (L2P)**: A method that learns to dynamically select prompts from a prompt pool to adapt a frozen pre-trained ViT model to sequential tasks without rehearsal buffers or test-time task identities
- **DualPrompt**: An extension that uses complementary prompting with task-invariant G-Prompts (general) and task-specific E-Prompts (expert) to improve class-incremental continual learning

Both methods address catastrophic forgetting in neural networks by freezing the pre-trained ViT backbone and learning only lightweight prompt parameters. This approach enables efficient continual learning without storing past data or expanding the model architecture per task.

**Sources:** [README.md:3-16]()

## Core Methods Comparison

| Aspect | L2P | DualPrompt |
|--------|-----|------------|
| **Prompt Types** | E-Prompt only (dynamic selection) | G-Prompt (shared) + E-Prompt (task-specific) |
| **Selection Mechanism** | Query-key matching with prompt pool | G-Prompt always active; E-Prompt via query-key matching |
| **Target Setting** | Task-agnostic continual learning | Class-incremental continual learning |
| **Backbone Modification** | Frozen ViT encoder | Frozen ViT encoder with prefix attention layers |
| **Primary Benchmarks** | CIFAR-100, 5-Datasets, CORe50 | Split ImageNet-R, CIFAR-100 |

**Sources:** [README.md:9-16]()

## Repository Structure

The repository is organized into distinct layers separating concerns:

```
l2p/
├── main.py                      # Entry point for experiments
├── train_continual.py           # Continual learning training loop
├── configs/                     # Experiment configurations
│   ├── cifar100_l2p.py
│   ├── imr_dualprompt.py
│   └── ...
├── models/                      # Model architectures
│   ├── vit.py                  # Vision Transformer with prompting
│   ├── prompt.py               # Prompt pool and selection logic
│   ├── prefix_attention.py     # Prefix-tuning attention mechanism
│   └── resnet_v1.py            # ResNet baseline
├── libml/                       # Core utilities
│   ├── input_pipeline.py       # Dataset loading and CL benchmarks
│   └── utils_vit.py            # Checkpoint loading utilities
└── workdir/                     # Output directory for checkpoints and logs
```

**Key Entry Points:**
- `main.py`: Orchestrates configuration loading, model initialization, and training invocation
- `train_continual.py`: Implements the task-sequential training loop with evaluation
- `configs/*.py`: Configuration files defining hyperparameters for each experiment

**Sources:** [README.md:56-84]()

## High-Level System Architecture

The following diagram shows how the major components interact during a typical experiment execution:

```mermaid
graph TB
    subgraph "Entry Point"
        MAIN["main.py<br/>Command line interface"]
    end
    
    subgraph "Configuration Layer"
        CFG_L2P["configs/cifar100_l2p.py<br/>get_config()"]
        CFG_DUAL["configs/imr_dualprompt.py<br/>get_config()"]
    end
    
    subgraph "Training Orchestration"
        TRAIN["train_continual.py<br/>train_and_evaluate()"]
        TASK_LOOP["train_and_evaluate_per_task()"]
        EVAL["evaluate_tasks_till_now()"]
    end
    
    subgraph "Model Layer"
        VIT["models/vit.py<br/>VisionTransformer"]
        PROMPT_MOD["models/prompt.py<br/>Prompt"]
        PREFIX["models/prefix_attention.py<br/>MultiHeadDotProductAttention"]
        RESNET["models/resnet_v1.py<br/>ResNet"]
    end
    
    subgraph "Data Layer"
        INPUT["libml/input_pipeline.py<br/>create_split_imagenet_r()<br/>create_continual_datasets()"]
        TFDS["TensorFlow Datasets"]
    end
    
    subgraph "Utilities"
        UTILS["libml/utils_vit.py<br/>load_pretrained()"]
        CKPT["ViT-B_16.npz<br/>Pretrained checkpoint"]
    end
    
    subgraph "Output"
        WORKDIR["workdir/<br/>Checkpoints + Metrics"]
        TB["TensorBoard logs"]
    end
    
    MAIN --> CFG_L2P
    MAIN --> CFG_DUAL
    CFG_L2P --> TRAIN
    CFG_DUAL --> TRAIN
    
    MAIN --> UTILS
    UTILS --> CKPT
    UTILS --> VIT
    
    TRAIN --> TASK_LOOP
    TASK_LOOP --> VIT
    TASK_LOOP --> RESNET
    TASK_LOOP --> INPUT
    TASK_LOOP --> EVAL
    
    VIT --> PROMPT_MOD
    VIT --> PREFIX
    
    INPUT --> TFDS
    
    TASK_LOOP --> WORKDIR
    WORKDIR --> TB
```

**Architecture Description:**

1. **Entry Point:** `main.py` accepts command-line arguments specifying configuration file and working directory
2. **Configuration Layer:** Config files (e.g., `cifar100_l2p.py`) define all hyperparameters, model settings, and dataset specifications
3. **Training Orchestration:** `train_continual.py` implements the sequential task loop, calling `train_and_evaluate_per_task()` for each task and `evaluate_tasks_till_now()` for continual learning metrics
4. **Model Layer:** `VisionTransformer` class integrates `Prompt` module for E-Prompts and `MultiHeadDotProductAttention` with prefix support for G-Prompts
5. **Data Layer:** `input_pipeline.py` provides functions like `create_split_imagenet_r()` to construct continual learning benchmarks from raw datasets
6. **Utilities:** `utils_vit.py` handles loading pre-trained ViT checkpoints and adapting parameters (e.g., position embedding rescaling)
7. **Output:** Training writes checkpoints and metrics to `workdir/`, which TensorBoard reads for visualization

**Sources:** [README.md:55-84](), Diagram 1 from high-level architecture

## Training Flow: Code Entity Mapping

This diagram traces the execution flow from configuration to trained model, highlighting key function calls:

```mermaid
sequenceDiagram
    participant User
    participant main["main.py"]
    participant config["configs/*.py<br/>get_config()"]
    participant utils["libml/utils_vit.py<br/>load_pretrained()"]
    participant vit_factory["models/vit.py<br/>create_model()"]
    participant input_pipe["libml/input_pipeline.py"]
    participant train["train_continual.py<br/>train_and_evaluate()"]
    participant workdir["workdir/"]
    
    User->>main: python main.py --my_config configs/cifar100_l2p.py
    main->>config: Load configuration
    config-->>main: ConfigDict object
    
    main->>utils: load_pretrained(init_checkpoint)
    utils-->>main: Pretrained ViT parameters
    
    main->>vit_factory: create_model(config)
    vit_factory-->>main: VisionTransformer instance
    
    main->>input_pipe: create_continual_datasets(config)
    input_pipe-->>main: train_ds_list, eval_ds_list,<br/>class_masks, class_stats
    
    main->>train: train_and_evaluate(config, workdir, ...)
    
    loop For each task
        train->>train: train_and_evaluate_per_task(task_id)
        Note over train: Forward pass with prompt selection<br/>Backward pass updating only prompts<br/>ViT backbone remains frozen
        train->>train: evaluate_tasks_till_now()
        train->>workdir: Save checkpoint and metrics
    end
    
    train-->>main: Final evaluation results
    main->>workdir: Write summary
```

**Key Functions and Their Roles:**

| Function | Location | Purpose |
|----------|----------|---------|
| `get_config()` | `configs/*.py` | Returns `ConfigDict` with all experiment parameters |
| `load_pretrained()` | `libml/utils_vit.py` | Loads ViT-B/16 checkpoint and adapts parameters |
| `create_model()` | `models/vit.py` | Factory function instantiating `VisionTransformer` with prompts |
| `create_continual_datasets()` | `libml/input_pipeline.py` | Constructs task-split datasets from CIFAR-100 |
| `create_split_imagenet_r()` | `libml/input_pipeline.py` | Creates 10-task split from ImageNet-R (200 classes) |
| `train_and_evaluate()` | `train_continual.py` | Main continual learning loop iterating through tasks |
| `train_and_evaluate_per_task()` | `train_continual.py` | Trains on a single task with prompt parameter updates |
| `evaluate_tasks_till_now()` | `train_continual.py` | Evaluates accuracy on all tasks seen so far |

**Sources:** [README.md:59-84](), [main.py:1-end](), Diagram 5 from high-level architecture

## Continual Learning Approach

The repository implements **task-incremental** and **class-incremental** continual learning:

### Task-Incremental Learning
- Tasks arrive sequentially (e.g., Task 1: classes 0-9, Task 2: classes 10-19)
- At test time, task identity is provided
- Easier setting, used for initial validation

### Class-Incremental Learning
- Tasks arrive sequentially with disjoint class sets
- At test time, no task identity is provided; model must classify across all seen classes
- More challenging and realistic setting
- Primary evaluation mode for DualPrompt on Split ImageNet-R

### Key Design Principles

| Principle | Implementation |
|-----------|----------------|
| **Frozen Backbone** | Pre-trained ViT encoder parameters remain fixed throughout training |
| **Prompt Learning** | Only prompt parameters are optimized (E-Prompt pool, G-Prompt prefixes) |
| **No Rehearsal** | Primary focus on rehearsal-free methods (optional replay buffer support exists) |
| **Task-Agnostic** | L2P method does not require task identity at test time |
| **Dynamic Selection** | Prompts selected via query-key similarity matching |

### Evaluation Metrics

- **Accuracy (accuracy_n)**: Accuracy on the n-th task after training on all tasks up to n
- **Average Accuracy (avg_acc)**: Mean accuracy across all tasks seen so far
- **Forgetting**: Measures performance degradation on previous tasks after learning new ones

For detailed metric computation, see [Evaluation System](#4.4).

**Sources:** [README.md:9-16](), [README.md:86-92]()

## Supported Benchmarks

The repository provides continual learning benchmarks constructed from standard vision datasets:

```mermaid
graph LR
    subgraph "Dataset Sources"
        CIFAR["CIFAR-100<br/>100 classes"]
        IMR["ImageNet-R<br/>200 classes"]
        CORE["CORe50<br/>50 classes"]
        FIVE["5-Datasets<br/>CIFAR10, MNIST, etc."]
    end
    
    subgraph "CL Benchmark Creation"
        SPLIT_C["create_continual_datasets()<br/>10 tasks × 10 classes"]
        SPLIT_IMR["create_split_imagenet_r()<br/>10 tasks × 20 classes"]
        SPLIT_CORE["create_core50()<br/>Task-based splits"]
        SPLIT_FIVE["create_5datasets()<br/>5 tasks × 1 dataset"]
        GAUSS["create_gaussian_cifar100()<br/>Overlapping class distribution"]
    end
    
    subgraph "Experiment Configs"
        L2P_C["cifar100_l2p.py"]
        DUAL_IMR["imr_dualprompt.py"]
        L2P_CORE["core50_l2p.py"]
        L2P_FIVE["five_datasets_l2p.py"]
        L2P_GAUSS["cifar100_gaussian_l2p.py"]
    end
    
    CIFAR --> SPLIT_C
    CIFAR --> GAUSS
    IMR --> SPLIT_IMR
    CORE --> SPLIT_CORE
    FIVE --> SPLIT_FIVE
    
    SPLIT_C --> L2P_C
    SPLIT_IMR --> DUAL_IMR
    SPLIT_CORE --> L2P_CORE
    SPLIT_FIVE --> L2P_FIVE
    GAUSS --> L2P_GAUSS
```

### Benchmark Details

| Benchmark | Classes | Tasks | Classes/Task | Config File | Creation Function |
|-----------|---------|-------|--------------|-------------|-------------------|
| **Split CIFAR-100** | 100 | 10 | 10 | `cifar100_l2p.py` | `create_continual_datasets()` |
| **Split ImageNet-R** | 200 | 10 | 20 | `imr_dualprompt.py` | `create_split_imagenet_r()` |
| **CORe50** | 50 | Task-based | Varies | `core50_l2p.py` | `create_core50()` |
| **5-Datasets** | Varies | 5 | 1 dataset | `five_datasets_l2p.py` | `create_5datasets()` |
| **Gaussian CIFAR-100** | 100 | 10 | Overlapping | `cifar100_gaussian_l2p.py` | `create_gaussian_cifar100()` |

### Split ImageNet-R: Novel Benchmark

Split ImageNet-R is introduced in the DualPrompt paper as a challenging benchmark for rehearsal-free continual learning:

- **Construction**: 200 ImageNet-R classes divided into 10 sequential tasks with 20 classes each
- **Key Challenge**: High intra-class diversity with different artistic styles (renditions) makes it difficult for rehearsal-based methods with small buffers
- **Fairness**: Avoids using ImageNet classes that overlap with pre-training data
- **Implementation**: `create_split_imagenet_r()` in [libml/input_pipeline.py]()

For detailed benchmark information, see [Benchmarks and Datasets](#6).

**Sources:** [README.md:23-29](), [README.md:59-74](), [libml/input_pipeline.py:1-end]()

## Key Technologies and Dependencies

### JAX Framework
- **Deep Learning Framework**: All models and training implemented in JAX
- **Hardware Support**: Optimized for both GPU and TPU execution
- **Functional Programming**: Uses JAX's functional transformations (jit, grad, vmap)
- **Flax**: Neural network library built on JAX, used for model definitions

### Vision Transformer (ViT)
- **Architecture**: ViT-B/16 (Base model with 16×16 patch size)
- **Pre-trained Checkpoint**: Loaded from `ViT-B_16.npz` trained on ImageNet-21k
- **Frozen Backbone**: Pre-trained parameters remain fixed during continual learning
- **Variants Supported**: Configurable via `config.model_name` in [models/vit.py]()

### TensorFlow Datasets (TFDS)
- **Dataset Format**: All datasets loaded via TFDS API
- **Custom Datasets**: CORe50 and notMNIST require conversion to TFDS format
- **Preprocessing**: Integrated with `input_pipeline.py` for consistent data handling

### Execution Requirements
- **Batch Size**: Default configuration uses 128 total batch size (16 per device × 8 devices)
- **Hardware**: Tested on 8× V100 GPUs and 4× TPUs
- **CUDA**: GPU execution requires CUDA driver compatible with JAX version

**Sources:** [README.md:34-52](), [README.md:60-67]()

## Quick Reference: Running Experiments

### L2P Experiments
```bash
python main.py \
  --my_config configs/cifar100_l2p.py \
  --workdir=./l2p \
  --my_config.init_checkpoint=<path>/ViT-B_16.npz
```

### DualPrompt Experiments
```bash
python main.py \
  --my_config configs/imr_dualprompt.py \
  --workdir=./dualprompt \
  --my_config.init_checkpoint=<path>/ViT-B_16.npz
```

### Monitoring Training
```bash
tensorboard --logdir ./l2p
```

For complete setup instructions, see [Getting Started](#2). For configuration details, see [Configuration Guide](#7).

**Sources:** [README.md:59-84]()

## Design Philosophy

The L2P/DualPrompt codebase follows these architectural principles:

1. **Separation of Concerns**: Data loading (`input_pipeline.py`), model definition (`models/`), and training logic (`train_continual.py`) are cleanly separated
2. **Configuration-Driven**: All experiments configured via Python config files in `configs/`, avoiding hardcoded parameters
3. **Pre-trained Knowledge**: Leverages frozen pre-trained ViT models, learning only lightweight prompt parameters
4. **Modularity**: Prompt mechanisms (`Prompt`, `prefix_attention`) are modular components that can be combined or used independently
5. **Benchmark Flexibility**: Single codebase supports diverse benchmarks through parameterized dataset creation functions
6. **Rehearsal-Free Focus**: Primary emphasis on methods that do not require storing past examples, though replay buffer support exists for comparison

**Sources:** [README.md:1-29](), Diagrams 1-5 from high-level architecture

---

This overview has introduced the L2P/DualPrompt repository's purpose, structure, and key components. Continue to [Getting Started](#2) for installation and your first experiment, or explore [Core Concepts](#3) to understand the continual learning methods in depth.

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This page provides an overview of the setup process and execution flow for running L2P and DualPrompt experiments. For detailed installation instructions, see [Installation](#2.1). For step-by-step examples of running experiments, see [Quick Start](#2.2). For dataset-specific preparation, see [Dataset Preparation](#2.3).

## Prerequisites Overview

Before running experiments, you need:

| Requirement | Description | Reference |
|------------|-------------|-----------|
| **Python Environment** | Python 3.x with JAX, Flax, TensorFlow | [requirements.txt:1-10]() |
| **Hardware** | GPU with CUDA support (8 V100s used in paper) or TPU | [README.md:66]() |
| **Pretrained Model** | ViT-B/16 checkpoint (ViT-B_16.npz) | [README.md:50-52]() |
| **Datasets** | CIFAR-100, ImageNet-R (auto-download) or CORe50, notMNIST (manual) | [README.md:42-48]() |
| **Working Directory** | Directory for checkpoints and logs | [README.md:62-74]() |

The codebase is designed to work with both GPU and TPU environments, though it has been most thoroughly tested on TPU [README.md:40]().

## Setup Workflow

The following diagram shows the complete setup process from environment installation to running your first experiment:

**Setup and Execution Flow**

```mermaid
flowchart TD
    subgraph "Environment Setup"
        START["User starts setup"]
        INSTALL["pip install -r requirements.txt"]
        JAX_CHECK["Verify JAX detects GPU/TPU"]
        JAX_ADJUST["Adjust jaxlib version<br/>for CUDA compatibility"]
    end
    
    subgraph "Model Preparation"
        DL_VIT["Download ViT-B_16.npz<br/>from storage.googleapis.com"]
        VIT_PATH["Save to local path<br/>e.g., ./pretrained/ViT-B_16.npz"]
    end
    
    subgraph "Dataset Preparation"
        AUTO_DS["Auto-download datasets<br/>CIFAR-100, ImageNet-R"]
        MANUAL_DS["Manual preparation<br/>CORe50, notMNIST"]
        TFDS_CONVERT["Convert to TFDS format"]
        UPDATE_PATHS["Update paths in<br/>libml/input_pipeline.py"]
    end
    
    subgraph "Configuration"
        SELECT_CONFIG["Select config file<br/>configs/*.py"]
        CONFIG_OPTIONS["L2P: cifar100_l2p.py,<br/>five_datasets_l2p.py, etc.<br/>DualPrompt: imr_dualprompt.py,<br/>cifar100_dualprompt.py"]
    end
    
    subgraph "Execution"
        RUN_CMD["python main.py<br/>--my_config configs/FILE.py<br/>--workdir=./OUTPUT<br/>--my_config.init_checkpoint=PATH"]
        TRAIN["Training starts<br/>Sequential task learning"]
        MONITOR["Monitor with TensorBoard<br/>tensorboard --logdir ./OUTPUT"]
    end
    
    START --> INSTALL
    INSTALL --> JAX_CHECK
    JAX_CHECK -->|"GPU not detected"| JAX_ADJUST
    JAX_ADJUST --> JAX_CHECK
    JAX_CHECK -->|"Success"| DL_VIT
    
    DL_VIT --> VIT_PATH
    
    VIT_PATH --> AUTO_DS
    AUTO_DS --> SELECT_CONFIG
    
    VIT_PATH --> MANUAL_DS
    MANUAL_DS --> TFDS_CONVERT
    TFDS_CONVERT --> UPDATE_PATHS
    UPDATE_PATHS --> SELECT_CONFIG
    
    SELECT_CONFIG --> CONFIG_OPTIONS
    CONFIG_OPTIONS --> RUN_CMD
    RUN_CMD --> TRAIN
    TRAIN --> MONITOR
```

**Sources:** [README.md:34-84](), [requirements.txt:1-10]()

## Command Execution Flow

When you execute `main.py`, the following sequence of operations occurs:

**Main Execution Pipeline**

```mermaid
sequenceDiagram
    participant User
    participant CLI["Command Line"]
    participant Main["main.py"]
    participant Config["configs/*.py<br/>get_config()"]
    participant Utils["libml/utils_vit.py<br/>load_pretrained()"]
    participant Model["models/vit.py<br/>create_model()"]
    participant InputPipeline["libml/input_pipeline.py<br/>create_split_*()"]
    participant Train["train_continual.py<br/>train_and_evaluate()"]
    participant Workdir["workdir/<br/>Checkpoints & Logs"]
    
    User->>CLI: python main.py --my_config configs/cifar100_l2p.py<br/>--workdir=./l2p<br/>--my_config.init_checkpoint=./pretrained/ViT-B_16.npz
    
    CLI->>Main: Execute with arguments
    Main->>Config: Load configuration
    Config-->>Main: ConfigDict object
    
    Main->>Utils: load_pretrained(init_checkpoint)
    Note over Utils: Loads ViT-B_16.npz<br/>Adapts position embeddings<br/>if needed
    Utils-->>Main: Pretrained parameters
    
    Main->>Model: create_model(config)
    Note over Model: Instantiates VisionTransformer<br/>with prompt/prefix modules
    Model-->>Main: Model with frozen backbone
    
    Main->>InputPipeline: create_continual_datasets(config)<br/>or create_split_imagenet_r(config)
    Note over InputPipeline: Creates task-split datasets<br/>Returns train_ds_list, eval_ds_list
    InputPipeline-->>Main: Dataset lists
    
    Main->>Train: train_and_evaluate(config, workdir, ...)
    Note over Train: Loops through tasks<br/>Trains prompts<br/>Evaluates all tasks
    
    loop For each task
        Train->>Train: train_and_evaluate_per_task(task_id)
        Train->>Workdir: Save checkpoint
        Train->>Workdir: Log metrics
    end
    
    Train-->>Main: Training complete
    Main->>Workdir: Write final summary
    
    User->>CLI: tensorboard --logdir ./l2p
    Note over Workdir: Visualize accuracy_n,<br/>forgetting, avg_acc
```

**Sources:** [README.md:59-84]()

## Quick Reference Commands

### Running L2P Experiments

```bash
# CIFAR-100 with L2P
python main.py \
  --my_config configs/cifar100_l2p.py \
  --workdir=./l2p \
  --my_config.init_checkpoint=./pretrained/ViT-B_16.npz

# Five Datasets with L2P
python main.py \
  --my_config configs/five_datasets_l2p.py \
  --workdir=./l2p_5datasets \
  --my_config.init_checkpoint=./pretrained/ViT-B_16.npz
```

### Running DualPrompt Experiments

```bash
# Split ImageNet-R with DualPrompt
python main.py \
  --my_config configs/imr_dualprompt.py \
  --workdir=./dualprompt \
  --my_config.init_checkpoint=./pretrained/ViT-B_16.npz

# CIFAR-100 with DualPrompt
python main.py \
  --my_config configs/cifar100_dualprompt.py \
  --workdir=./dualprompt_cifar \
  --my_config.init_checkpoint=./pretrained/ViT-B_16.npz
```

### Monitoring Results

```bash
# Launch TensorBoard
tensorboard --logdir ./l2p

# Navigate to http://localhost:6006
```

**Sources:** [README.md:59-84]()

## Configuration File Mapping

The following table maps experiment types to their configuration files:

| Method | Benchmark | Config File | Key Features |
|--------|-----------|-------------|--------------|
| **L2P** | CIFAR-100 | `cifar100_l2p.py` | 10 tasks, 10 classes each |
| **L2P** | CIFAR-100 Gaussian | `cifar100_gaussian_l2p.py` | Overlapping class distributions |
| **L2P** | CORe50 | `core50_l2p.py` | Object recognition, 50 classes |
| **L2P** | 5-Datasets | `five_datasets_l2p.py` | CIFAR10, MNIST, SVHN, notMNIST, Fashion-MNIST |
| **DualPrompt** | Split ImageNet-R | `imr_dualprompt.py` | 10 tasks, 20 classes each, diverse styles |
| **DualPrompt** | CIFAR-100 | `cifar100_dualprompt.py` | 10 tasks, 10 classes each |

**Sources:** [README.md:59-74]()

## Key Metrics to Monitor

TensorBoard logs the following metrics during training:

| Metric | Description | Interpretation |
|--------|-------------|----------------|
| `accuracy_n` | Accuracy on task n | Task-specific performance |
| `forgetting` | Average forgetting across all tasks | Catastrophic forgetting measure (lower is better) |
| `avg_acc` | Average accuracy across all seen tasks | Overall continual learning performance |

**Sources:** [README.md:85-92]()

## File System Organization

After running an experiment, your working directory will contain:

```
workdir/
├── checkpoint_0          # Task 0 checkpoint
├── checkpoint_1          # Task 1 checkpoint
├── ...
├── checkpoint_N          # Task N checkpoint
├── events.out.tfevents.* # TensorBoard event files
└── config.json           # Saved configuration
```

**Sources:** [README.md:80-84]()

## Next Steps

Now that you understand the high-level setup and execution flow:

1. **[Installation](#2.1)** - Follow detailed installation instructions including dependency resolution and JAX/CUDA configuration
2. **[Quick Start](#2.2)** - Run your first L2P or DualPrompt experiment with step-by-step guidance
3. **[Dataset Preparation](#2.3)** - Prepare CORe50 and notMNIST datasets for 5-dataset and CORe50 benchmarks

For understanding the underlying concepts and methods, see [Core Concepts](#3).

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This page covers the installation process for the L2P/DualPrompt continual learning repository, including Python dependencies, JAX/CUDA configuration, and pretrained model acquisition. For information about preparing specific datasets (CORe50, notMNIST, etc.), see [Dataset Preparation](#2.3). For running your first experiment after installation, see [Quick Start](#2.2).

---

## System Requirements

### Hardware Requirements

The codebase is designed to run on GPU or TPU hardware:

| Hardware Type | Recommended Configuration | Notes |
|--------------|---------------------------|-------|
| **GPU** | 8× V100 GPUs (or equivalent) | Experiments use per-device batch size of 16, total batch size 128 |
| **TPU** | 4× TPU cores | Fully tested and verified environment |
| **Memory** | 32GB+ per device | Required for ViT-B/16 with prompts |

The repository has been thoroughly tested in TPU environments with the latest JAX version. GPU environment testing is ongoing ([README.md:40]()).

**Sources:** [README.md:66](), [README.md:40]()

### Software Requirements

| Component | Version Requirement | Purpose |
|-----------|-------------------|---------|
| Python | 3.7+ (implicit) | Base runtime |
| CUDA | Compatible with JAX version | GPU acceleration |
| TensorFlow Datasets | 4.3.0 | Dataset loading and preprocessing |

---

## Installing Python Dependencies

### Installation Diagram: Dependency Hierarchy

```mermaid
graph TB
    subgraph "Core Framework"
        JAX["jax==0.2.17"]
        JAXLIB["jaxlib==0.1.68"]
        FLAX["flax==0.3.5"]
    end
    
    subgraph "Data Pipeline"
        TF["tensorflow-cpu==2.5.0"]
        TFDS["tensorflow-datasets==4.3.0"]
        TFA["tensorflow_addons==0.13.0"]
    end
    
    subgraph "Utilities"
        ABSL["absl-py"]
        CLU["clu==0.0.6"]
        MLC["ml_collections"]
        NUMPY["numpy"]
    end
    
    subgraph "External Dependencies"
        MODELS["Pre-trained ViT Model<br/>ViT-B_16.npz"]
        DATASETS["Raw Datasets<br/>CIFAR-100, ImageNet-R"]
    end
    
    FLAX --> JAX
    FLAX --> JAXLIB
    
    TF --> TFDS
    TFDS --> DATASETS
    
    JAX -.->|"Must match<br/>CUDA version"| JAXLIB
    
    CLU --> JAX
    CLU --> FLAX
    
    style JAX fill:#f9f9f9
    style JAXLIB fill:#f9f9f9
    style FLAX fill:#f9f9f9
```

**Sources:** [requirements.txt:1-10]()

### Step 1: Install Base Dependencies

Install all required Python packages using the provided requirements file:

```bash
pip install -r requirements.txt
```

This installs the following key dependencies from [requirements.txt:1-10]():

| Package | Version | Role in Codebase |
|---------|---------|------------------|
| `jax` | 0.2.17 | Core numerical computation framework |
| `jaxlib` | 0.1.68 | JAX backend with GPU/TPU support |
| `flax` | 0.3.5 | Neural network library (used in `models/vit.py`, `models/prompt.py`) |
| `tensorflow-cpu` | 2.5.0 | Dataset loading backend |
| `tensorflow-datasets` | 4.3.0 | Standardized dataset access (used in `libml/input_pipeline.py`) |
| `tensorflow_addons` | 0.13.0 | Additional preprocessing ops (used in `libml/augment_ops.py`) |
| `clu` | 0.0.6 | Training utilities (metrics, checkpointing) |
| `ml_collections` | (latest) | Configuration management (used in `configs/*.py`) |
| `absl-py` | (latest) | Command-line flag parsing (used in `main.py`) |
| `numpy` | (latest) | Array operations |

**Sources:** [requirements.txt:1-10](), [README.md:35-37]()

---

## JAX and CUDA Configuration

### The JAX-CUDA Version Matching Problem

After installing dependencies, JAX may fail to detect GPUs if the `jaxlib` version does not match your CUDA driver version. This is a known issue in the JAX ecosystem ([README.md:38]()).

### Installation Process Flow

```mermaid
flowchart TD
    START["pip install -r requirements.txt"]
    CHECK["Check GPU Detection:<br/>python -c 'import jax; print(jax.devices())'"]
    GPU_OK{"GPUs<br/>Detected?"}
    CHECK_CUDA["Check CUDA Version:<br/>nvidia-smi"]
    FIND_JAXLIB["Find Compatible jaxlib:<br/>https://github.com/google/jax#installation"]
    INSTALL_JAXLIB["pip install --upgrade jax[cuda11_cudnn82]<br/>or appropriate version"]
    VERIFY["Verify Installation:<br/>Run Quick Start Example"]
    SUCCESS["Installation Complete"]
    
    START --> CHECK
    CHECK --> GPU_OK
    GPU_OK -->|Yes| SUCCESS
    GPU_OK -->|No| CHECK_CUDA
    CHECK_CUDA --> FIND_JAXLIB
    FIND_JAXLIB --> INSTALL_JAXLIB
    INSTALL_JAXLIB --> CHECK
    
    SUCCESS --> VERIFY
```

**Sources:** [README.md:38]()

### Adjusting JAX Version for Your CUDA Installation

1. **Check your CUDA driver version:**
   ```bash
   nvidia-smi
   ```
   Note the CUDA version displayed (e.g., "CUDA Version: 11.2")

2. **Determine the compatible jaxlib version:**
   Visit the [JAX installation guide](https://github.com/google/jax/issues/5231) to find the correct wheel for your CUDA version.

3. **Reinstall jaxlib with CUDA support:**
   ```bash
   # For CUDA 11.1+ with cuDNN 8.2+
   pip install --upgrade "jax[cuda11_cudnn82]" -f https://storage.googleapis.com/jax-releases/jax_cuda_releases.html
   
   # For CUDA 11.1+ with cuDNN 8.0.5+
   pip install --upgrade "jax[cuda11_cudnn805]" -f https://storage.googleapis.com/jax-releases/jax_cuda_releases.html
   ```

4. **Verify GPU detection:**
   ```bash
   python -c "import jax; print(jax.devices())"
   ```
   You should see output like: `[GpuDevice(id=0), GpuDevice(id=1), ...]`

**Important:** The `jaxlib` version in [requirements.txt:5]() (0.1.68) must correspond to your existing CUDA installation. The requirements file serves as a baseline; you may need to adjust it.

**Sources:** [README.md:38](), [requirements.txt:5]()

---

## Pretrained Model Download

The L2P and DualPrompt methods require a pretrained Vision Transformer (ViT) backbone. The model is frozen during continual learning; only the prompts are trained.

### Download ViT-B/16 Checkpoint

```mermaid
flowchart LR
    DOWNLOAD["Download ViT-B_16.npz<br/>from Google Cloud Storage"]
    STORE["Store in Local Directory<br/>e.g., ./pretrained_models/"]
    CONFIG["Reference in Command:<br/>--my_config.init_checkpoint=PATH"]
    LOAD["Loaded by main.py<br/>via utils_vit.load_pretrained()"]
    ADAPT["Parameters Adapted:<br/>Position Embeddings Rescaled"]
    
    DOWNLOAD --> STORE
    STORE --> CONFIG
    CONFIG --> LOAD
    LOAD --> ADAPT
    
    style LOAD fill:#f9f9f9
    style ADAPT fill:#f9f9f9
```

**Sources:** [README.md:50-52]()

### Download Instructions

1. **Download the pretrained checkpoint:**
   ```bash
   mkdir -p pretrained_models
   cd pretrained_models
   wget https://storage.googleapis.com/vit_models/imagenet21k/ViT-B_16.npz
   cd ..
   ```

2. **Verify the download:**
   ```bash
   ls -lh pretrained_models/ViT-B_16.npz
   # Should show a file approximately 330MB in size
   ```

3. **File format:** The checkpoint is in NumPy `.npz` format, containing pretrained weights from ImageNet-21k. The loading and adaptation logic is in `libml/utils_vit.py` (specifically the `load_pretrained` function).

**Sources:** [README.md:50-51]()

### Supported Model Variants

While ViT-B/16 is the default model used in the papers, the codebase supports multiple ViT variants through the `config.model_name` parameter. Valid options are defined in [models/vit.py]() and include:

| Model Name | Description | Typical Use Case |
|------------|-------------|------------------|
| `ViT-B_16` | Base model, 16×16 patches | Standard experiments (L2P, DualPrompt) |
| `ViT-B_32` | Base model, 32×32 patches | Lower resolution inputs |
| `ViT-L_16` | Large model, 16×16 patches | High-capacity experiments |
| `ViT-L_32` | Large model, 32×32 patches | Lower resolution, high capacity |

To use a different variant, download the appropriate checkpoint from the [ViT model repository](https://storage.googleapis.com/vit_models/) and adjust `config.model_name` in your configuration file.

**Sources:** [README.md:52](), [models/vit.py]()

---

## File System Layout After Installation

### Expected Directory Structure

```mermaid
graph TB
    ROOT["l2p/<br/>(Repository Root)"]
    
    subgraph "Code"
        MAIN["main.py"]
        TRAIN["train_continual.py"]
        CONFIGS["configs/"]
        MODELS["models/"]
        LIBML["libml/"]
    end
    
    subgraph "External Assets"
        PRETRAINED["pretrained_models/<br/>ViT-B_16.npz"]
    end
    
    subgraph "Generated Outputs"
        WORKDIR["workdir/<br/>(Created at runtime)"]
    end
    
    ROOT --> MAIN
    ROOT --> TRAIN
    ROOT --> CONFIGS
    ROOT --> MODELS
    ROOT --> LIBML
    ROOT --> PRETRAINED
    ROOT --> WORKDIR
    
    CONFIGS --> C1["cifar100_l2p.py"]
    CONFIGS --> C2["imr_dualprompt.py"]
    CONFIGS --> C3["five_datasets_l2p.py"]
    
    MODELS --> M1["vit.py"]
    MODELS --> M2["prompt.py"]
    MODELS --> M3["prefix_attention.py"]
    
    LIBML --> L1["input_pipeline.py"]
    LIBML --> L2["utils_vit.py"]
    LIBML --> L3["augment_ops.py"]
    
    style PRETRAINED fill:#f9f9f9
    style WORKDIR fill:#f9f9f9
```

**Sources:** [README.md:1-113]()

| Directory/File | Purpose | Created By |
|----------------|---------|------------|
| `pretrained_models/` | Stores downloaded ViT checkpoints | User (manual download) |
| `pretrained_models/ViT-B_16.npz` | Pretrained ViT-B/16 weights | Downloaded from Google Cloud Storage |
| `workdir/` | Runtime output directory | Created by `main.py` based on `--workdir` flag |
| `configs/` | Experiment configurations | Part of repository |
| `models/` | Model implementations | Part of repository |
| `libml/` | Data pipeline and utilities | Part of repository |

---

## Verification

### Quick Verification Test

After completing the installation steps, verify your setup:

```bash
# Test 1: Verify JAX can detect devices
python -c "import jax; print('JAX devices:', jax.devices())"

# Test 2: Verify TensorFlow Datasets is accessible
python -c "import tensorflow_datasets as tfds; print('TFDS version:', tfds.__version__)"

# Test 3: Verify Flax imports
python -c "import flax; print('Flax version:', flax.__version__)"

# Test 4: Check if config loading works
python -c "from configs import cifar100_l2p; print('Config loaded successfully')"
```

Expected output:
```
JAX devices: [GpuDevice(id=0), GpuDevice(id=1), ...]
TFDS version: 4.3.0
Flax version: 0.3.5
Config loaded successfully
```

**Sources:** [README.md:35-40](), [requirements.txt:1-10]()

### Dry-Run Test (Without Training)

Perform a minimal dry-run to ensure all components are accessible:

```bash
python main.py \
  --my_config configs/cifar100_l2p.py \
  --workdir=./test_installation \
  --my_config.init_checkpoint=./pretrained_models/ViT-B_16.npz \
  --my_config.num_train_steps=10
```

This command:
- Loads the configuration from `configs/cifar100_l2p.py`
- Initializes the model using the pretrained checkpoint
- Runs 10 training steps to verify the pipeline works
- Exits early without completing full training

If successful, you should see:
- Model initialization messages
- Dataset loading progress
- Training step outputs
- No error messages

**Sources:** [README.md:62-63](), [main.py]()

---

## Common Installation Issues

### Issue 1: JAX Cannot Detect GPUs

**Symptom:**
```python
>>> import jax
>>> jax.devices()
[CpuDevice(id=0)]
```

**Solution:**
See [JAX and CUDA Configuration](#jax-and-cuda-configuration) section above. Install the correct `jaxlib` version matching your CUDA driver.

**Related:** [README.md:38](), GitHub issue [#5231](https://github.com/google/jax/issues/5231)

### Issue 2: Import Error for TensorFlow Datasets

**Symptom:**
```
ImportError: cannot import name 'feature' from 'tensorflow_datasets'
```

**Solution:**
Ensure `tensorflow-datasets==4.3.0` is installed correctly:
```bash
pip uninstall tensorflow-datasets
pip install tensorflow-datasets==4.3.0
```

**Sources:** [requirements.txt:9]()

### Issue 3: ViT Checkpoint Not Found

**Symptom:**
```
FileNotFoundError: ViT-B_16.npz not found
```

**Solution:**
Verify the checkpoint path matches the command-line argument:
```bash
ls -lh ./pretrained_models/ViT-B_16.npz
```
Ensure the `--my_config.init_checkpoint` flag points to the correct location.

**Sources:** [README.md:50-51]()

### Issue 4: Out of Memory Errors

**Symptom:**
```
RuntimeError: RESOURCE_EXHAUSTED: Out of memory
```

**Solution:**
Reduce the per-device batch size in your configuration file. The default is 16 ([README.md:66]()):
```python
# In configs/cifar100_l2p.py
config.batch_size = 8  # Reduce from 16
```

Or reduce the number of devices used:
```bash
CUDA_VISIBLE_DEVICES=0,1,2,3 python main.py ...  # Use 4 GPUs instead of 8
```

**Sources:** [README.md:66]()

---

## Environment Compatibility Notes

### TPU vs GPU Environments

| Environment | Status | Notes |
|-------------|--------|-------|
| **TPU** | ✅ Fully tested | Codebase thoroughly validated on TPU with latest JAX |
| **GPU** | ⚠️ Verification ongoing | Works but may require JAX version adjustments |

The repository was primarily developed and tested on TPU infrastructure ([README.md:40]()). GPU users should carefully follow the JAX-CUDA configuration steps.

**Sources:** [README.md:40]()

### Python Version Compatibility

While not explicitly specified in [requirements.txt](), the codebase requires Python 3.7+ based on the dependency versions:
- `flax==0.3.5` requires Python 3.7+
- `jax==0.2.17` requires Python 3.7+

### Package Version Pinning

All major dependencies have pinned versions in [requirements.txt:1-10]() to ensure reproducibility:
- **Pinned:** `jax`, `jaxlib`, `flax`, `tensorflow-cpu`, `tensorflow-datasets`, `tensorflow_addons`, `clu`
- **Unpinned:** `absl-py`, `ml_collections`, `numpy` (use latest compatible versions)

This ensures experiments can be reliably reproduced with the exact versions tested by the authors.

**Sources:** [requirements.txt:1-10]()

---

## Next Steps

After completing installation:

1. **Prepare datasets:** Follow [Dataset Preparation](#2.3) to set up CORe50 and notMNIST if needed
2. **Run your first experiment:** See [Quick Start](#2.2) for example commands
3. **Explore configurations:** Review [Configuration Guide](#7) to customize experiments

**Sources:** [README.md:42-47](), [README.md:55-74]()

---

# Page: Quick Start

# Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/cifar100_l2p.py](configs/cifar100_l2p.py)
- [configs/imr_dualprompt.py](configs/imr_dualprompt.py)

</details>



This page provides simple examples for running L2P and DualPrompt experiments. After following these examples, you will have trained a continual learning model and visualized its performance metrics.

**Scope**: This page covers basic command-line usage for running pre-configured experiments. For installation requirements, see [Installation](#2.1). For dataset preparation details, see [Dataset Preparation](#2.3). For detailed configuration options, see [Configuration Guide](#7).

## Prerequisites

Before running experiments, ensure you have:

1. Completed the installation steps from [Installation](#2.1)
2. Downloaded the pretrained ViT-B/16 model from [here](https://storage.googleapis.com/vit_models/imagenet21k/ViT-B_16.npz)
3. Prepared any additional datasets if running 5-datasets or CORe50 benchmarks (see [Dataset Preparation](#2.3))

## Running L2P Experiments

L2P (Learning-to-Prompt) uses a dynamic prompt pool to learn sequential tasks without requiring task identities at test time.

### CIFAR-100 Example

The most basic L2P experiment uses Split CIFAR-100 with 10 tasks (10 classes per task):

```bash
python main.py \
  --my_config configs/cifar100_l2p.py \
  --workdir=./l2p_cifar100 \
  --my_config.init_checkpoint=/path/to/ViT-B_16.npz
```

**Parameter Explanation**:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `--my_config` | Path to configuration file | `configs/cifar100_l2p.py` |
| `--workdir` | Output directory for checkpoints and logs | `./l2p_cifar100` |
| `--my_config.init_checkpoint` | Path to pretrained ViT model | `/path/to/ViT-B_16.npz` |

### Other L2P Benchmarks

L2P supports multiple continual learning benchmarks:

```bash
# 5-Datasets benchmark (CIFAR10, MNIST, SVHN, notMNIST, FashionMNIST)
python main.py \
  --my_config configs/five_datasets_l2p.py \
  --workdir=./l2p_5datasets \
  --my_config.init_checkpoint=/path/to/ViT-B_16.npz

# CORe50 benchmark
python main.py \
  --my_config configs/core50_l2p.py \
  --workdir=./l2p_core50 \
  --my_config.init_checkpoint=/path/to/ViT-B_16.npz

# CIFAR-100 with Gaussian scheduling
python main.py \
  --my_config configs/cifar100_gaussian_l2p.py \
  --workdir=./l2p_gaussian \
  --my_config.init_checkpoint=/path/to/ViT-B_16.npz
```

**Sources**: [README.md:59-64](), [configs/cifar100_l2p.py:1-139]()

---

## Running DualPrompt Experiments

DualPrompt extends L2P by using complementary G-Prompt (task-invariant) and E-Prompt (task-specific) mechanisms.

### ImageNet-R Example

DualPrompt's primary benchmark is Split ImageNet-R with 10 tasks (20 classes per task):

```bash
python main.py \
  --my_config configs/imr_dualprompt.py \
  --workdir=./dualprompt_imr \
  --my_config.init_checkpoint=/path/to/ViT-B_16.npz
```

This configuration uses:
- 50 epochs per task ([imr_dualprompt.py:45]())
- G-Prompt in layers 0-1 ([imr_dualprompt.py:92]())
- E-Prompt in layers 2-4 ([imr_dualprompt.py:97]())
- Prompt pool size of 10 with length 20 ([imr_dualprompt.py:103-104]())

### CIFAR-100 Example

DualPrompt can also be applied to CIFAR-100:

```bash
python main.py \
  --my_config configs/cifar100_dualprompt.py \
  --workdir=./dualprompt_cifar100 \
  --my_config.init_checkpoint=/path/to/ViT-B_16.npz
```

**Sources**: [README.md:69-74](), [configs/imr_dualprompt.py:1-135]()

---

## Command Execution Flow

The following diagram shows how a command invocation flows through the system:

```mermaid
flowchart TD
    CMD["python main.py<br/>--my_config configs/cifar100_l2p.py<br/>--workdir ./l2p<br/>--my_config.init_checkpoint ViT-B_16.npz"]
    
    MAIN["main.py"]
    
    CONFIG["configs/cifar100_l2p.py<br/>get_config()"]
    
    LOAD["libml/utils_vit.py<br/>load_pretrained()"]
    
    MODEL["models/vit.py<br/>create_model()"]
    
    PIPELINE["libml/input_pipeline.py<br/>create_continual_datasets()"]
    
    TRAIN["train_continual.py<br/>train_and_evaluate()"]
    
    subgraph TaskLoop["Task Loop (10 iterations)"]
        TASK["train_and_evaluate_per_task()"]
        STEP["train_step()"]
        EVAL["evaluate_tasks_till_now()"]
    end
    
    WD["workdir/<br/>checkpoints/<br/>tensorboard_logs/"]
    
    CMD --> MAIN
    MAIN --> CONFIG
    MAIN --> LOAD
    MAIN --> MODEL
    MAIN --> PIPELINE
    MAIN --> TRAIN
    TRAIN --> TaskLoop
    TaskLoop --> WD
    
    style CMD fill:#f9f9f9
    style MAIN fill:#e8e8e8
    style TaskLoop fill:#f0f0f0
```

**Sources**: [README.md:59-74](), [main.py]() (inferred from execution flow)

---

## Configuration Override

You can override any configuration parameter from the command line:

```bash
# Override learning rate
python main.py \
  --my_config configs/cifar100_l2p.py \
  --workdir=./l2p \
  --my_config.init_checkpoint=/path/to/ViT-B_16.npz \
  --my_config.learning_rate=0.01

# Override number of epochs and batch size
python main.py \
  --my_config configs/cifar100_l2p.py \
  --workdir=./l2p \
  --my_config.init_checkpoint=/path/to/ViT-B_16.npz \
  --my_config.num_epochs=10 \
  --my_config.per_device_batch_size=32

# Change prompt pool parameters
python main.py \
  --my_config configs/cifar100_l2p.py \
  --workdir=./l2p \
  --my_config.init_checkpoint=/path/to/ViT-B_16.npz \
  --my_config.prompt_pool_param.pool_size=20 \
  --my_config.prompt_pool_param.top_k=5
```

**Sources**: [configs/cifar100_l2p.py:38-51](), [configs/cifar100_l2p.py:99-105]()

---

## Understanding Training Output

### Console Output

During training, you'll see periodic loss logging:

```
Task 1/10 - Step 100/1000 - Loss: 2.345
Task 1/10 - Step 200/1000 - Loss: 1.876
...
Evaluating task 1/1 - Accuracy: 85.3%
Task 2/10 - Step 100/1000 - Loss: 1.654
...
```

### Workdir Structure

The output directory contains checkpoints and TensorBoard logs:

```mermaid
graph TD
    WD["workdir/"]
    
    CKPT["checkpoints/"]
    CKPT_FILES["checkpoint_task_0<br/>checkpoint_task_1<br/>...<br/>checkpoint_task_9"]
    
    TB["tensorboard_logs/"]
    EVENTS["events.out.tfevents.*"]
    
    WD --> CKPT
    WD --> TB
    CKPT --> CKPT_FILES
    TB --> EVENTS
    
    style WD fill:#f9f9f9
    style CKPT fill:#e8e8e8
    style TB fill:#e8e8e8
```

**Checkpoint Files**: Each task's trained parameters are saved separately. For L2P and DualPrompt, these primarily contain prompt parameters since the ViT encoder is frozen ([cifar100_l2p.py:115]()).

**TensorBoard Logs**: All metrics tracked during training and evaluation are written here for visualization.

**Sources**: [README.md:80-92](), [configs/cifar100_l2p.py:36](), [configs/cifar100_l2p.py:115]()

---

## Monitoring with TensorBoard

Launch TensorBoard to visualize results:

```bash
tensorboard --logdir ./l2p_cifar100
```

Then navigate to `http://localhost:6006` in your browser.

### Key Metrics

The following table shows the most important metrics to monitor:

| Metric | Description | Interpretation |
|--------|-------------|----------------|
| `accuracy_0` through `accuracy_9` | Per-task accuracy | Accuracy on each individual task after training all tasks |
| `forgetting` | Average forgetting | How much performance degrades on old tasks (lower is better) |
| `avg_acc` | Average accuracy | Mean accuracy across all tasks seen so far (higher is better) |

### Metric Visualization Flow

```mermaid
flowchart LR
    subgraph Training["Training Process"]
        T1["Task 1<br/>Train"]
        E1["Eval Task 1"]
        T2["Task 2<br/>Train"]
        E2["Eval Tasks 1-2"]
        TN["Task N<br/>Train"]
        EN["Eval Tasks 1-N"]
    end
    
    subgraph Metrics["TensorBoard Metrics"]
        ACC["accuracy_0...accuracy_N<br/>Individual task performance"]
        AVG["avg_acc<br/>Average across tasks"]
        FORGET["forgetting<br/>Performance degradation"]
    end
    
    T1 --> E1
    E1 --> T2
    T2 --> E2
    E2 --> TN
    TN --> EN
    
    EN --> ACC
    EN --> AVG
    EN --> FORGET
    
    style Training fill:#f9f9f9
    style Metrics fill:#e8e8e8
```

**Sources**: [README.md:80-92]()

---

## Hardware Requirements

The codebase is designed for multi-GPU/TPU environments:

- **Default Configuration**: 8 V100 GPUs or 4 TPUs
- **Per-Device Batch Size**: 16 (L2P CIFAR-100) or 24 (DualPrompt ImageNet-R)
- **Total Batch Size**: 128 (16 × 8) or 96 (24 × 4)

For different hardware setups, adjust `per_device_batch_size`:

```bash
# Single GPU with smaller batch size
python main.py \
  --my_config configs/cifar100_l2p.py \
  --workdir=./l2p \
  --my_config.init_checkpoint=/path/to/ViT-B_16.npz \
  --my_config.per_device_batch_size=8
```

**Note**: Batch size affects convergence. If using a smaller total batch size, you may need to adjust learning rate accordingly.

**Sources**: [README.md:66](), [configs/cifar100_l2p.py:25](), [configs/imr_dualprompt.py:25]()

---

## Expected Results

### L2P on CIFAR-100

After running the full 10-task sequence:

- **Average Accuracy**: ~83-85%
- **Forgetting**: ~5-7%
- **Training Time**: ~30-45 minutes per task on 8 V100 GPUs

### DualPrompt on ImageNet-R

After running the full 10-task sequence:

- **Average Accuracy**: ~68-70%
- **Forgetting**: ~3-5%
- **Training Time**: ~2-3 hours per task on 8 V100 GPUs

**Key Observation**: DualPrompt generally shows lower forgetting than L2P due to the complementary G-Prompt and E-Prompt mechanisms (see [DualPrompt](#3.2) for details).

**Sources**: [README.md:1-16]() (based on method descriptions)

---

## Configuration-to-Code Mapping

Understanding how configuration parameters map to code execution:

```mermaid
flowchart TD
    subgraph ConfigFile["Configuration File"]
        MODEL["config.model_name = 'ViT-B_16'"]
        PROMPT["config.use_e_prompt = True<br/>config.prompt_pool = True<br/>config.prompt_pool_param.*"]
        TRAIN["config.num_epochs = 5<br/>config.learning_rate = 0.03<br/>config.freeze_part = [...]"]
        DATA["config.dataset = 'cifar100'<br/>config.continual.num_tasks = 10"]
    end
    
    subgraph CodeExecution["Code Execution"]
        CREATE["models/vit.py<br/>create_model(config)"]
        PROMPT_MOD["models/prompt.py<br/>Prompt module initialization"]
        TRAIN_LOOP["train_continual.py<br/>train_and_evaluate(config)"]
        PIPELINE["libml/input_pipeline.py<br/>create_continual_datasets()"]
    end
    
    MODEL --> CREATE
    PROMPT --> PROMPT_MOD
    TRAIN --> TRAIN_LOOP
    DATA --> PIPELINE
    
    style ConfigFile fill:#f9f9f9
    style CodeExecution fill:#e8e8e8
```

**Key Configuration Parameters**:

| Config Parameter | Default (L2P) | Default (DualPrompt) | Code Location |
|------------------|---------------|----------------------|---------------|
| `model_name` | `"ViT-B_16"` | `"ViT-B_16"` | [models/vit.py]() |
| `num_epochs` | `5` | `50` | [train_continual.py]() |
| `learning_rate` | `0.03` | `0.005` | [train_continual.py]() |
| `use_e_prompt` | `True` | `True` | [models/vit.py]() |
| `use_g_prompt` | `False` | `True` | [models/vit.py]() |
| `prompt_pool_param.pool_size` | `10` | `10` | [models/prompt.py]() |
| `prompt_pool_param.top_k` | `4` | `1` | [models/prompt.py]() |
| `freeze_part` | `["encoder", "embedding", "cls"]` | `["encoder", "embedding", "cls"]` | [train_continual.py]() |

**Sources**: [configs/cifar100_l2p.py:24-115](), [configs/imr_dualprompt.py:24-119]()

---

## Next Steps

After running your first experiment:

1. **Analyze Results**: See [Evaluation System](#4.4) for understanding metrics in detail
2. **Customize Configuration**: See [Configuration Guide](#7) for all available options
3. **Add Custom Datasets**: See [Custom Datasets](#8.2) for creating new benchmarks
4. **Understand Methods**: See [L2P](#3.1) and [DualPrompt](#3.2) for theoretical background

**Sources**: [README.md:1-114]()

---

# Page: Dataset Preparation

# Dataset Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [libml/input_pipeline.py](libml/input_pipeline.py)

</details>



This document explains how to prepare datasets for continual learning experiments in the L2P/DualPrompt repository. Most datasets are automatically downloaded via TensorFlow Datasets (TFDS), but some require manual preparation and conversion. For information about how datasets are loaded and preprocessed during training, see [Data Pipeline](#4.3). For details on specific benchmark configurations, see [Benchmarks and Datasets](#6).

## Overview

The L2P/DualPrompt codebase supports multiple continual learning benchmarks built on various datasets. Dataset preparation follows two paths:

1. **Automatic Download**: Most datasets (CIFAR-100, ImageNet-R, MNIST, Fashion-MNIST, SVHN) are automatically downloaded via TFDS when first accessed
2. **Manual Preparation**: CORe50 and not-MNIST require manual download, TFDS conversion, and path configuration

All dataset preparation logic is centralized in [libml/input_pipeline.py](), which provides specialized functions for creating continual learning benchmarks from standard datasets.

## Dataset Preparation Workflow

```mermaid
flowchart TD
    subgraph "Automatic Datasets"
        AUTO_DS["CIFAR-100<br/>ImageNet-R<br/>MNIST<br/>Fashion-MNIST<br/>SVHN"]
        TFDS_DL["tfds.builder.download_and_prepare()"]
        AUTO_DS --> TFDS_DL
    end
    
    subgraph "Manual Datasets"
        CORE50_DL["Download CORe50<br/>from vlomonaco.github.io"]
        NOTMNIST_DL["Download not-MNIST<br/>from yaroslavvb.com"]
        TFDS_CONV["Convert to TFDS Format<br/>following TF tutorial"]
        UPDATE_PATH["Update paths in<br/>input_pipeline.py"]
        
        CORE50_DL --> TFDS_CONV
        NOTMNIST_DL --> TFDS_CONV
        TFDS_CONV --> UPDATE_PATH
    end
    
    subgraph "Runtime"
        GET_FNS["get_dataset_fns()"]
        CREATE_DS["create_datasets()"]
        CL_SPLITS["Continual Learning Splits:<br/>create_split_imagenet_r()<br/>create_continual_datasets()<br/>create_5datasets()<br/>create_core50()<br/>create_gaussian_cifar100()"]
        
        TFDS_DL --> GET_FNS
        UPDATE_PATH --> GET_FNS
        GET_FNS --> CREATE_DS
        CREATE_DS --> CL_SPLITS
    end
    
    TRAINING["Training Pipeline<br/>train_continual.py"]
    CL_SPLITS --> TRAINING
```

**Sources**: [README.md:42-48](), [libml/input_pipeline.py:78-514]()

## Automatic Dataset Setup

### Supported Automatic Datasets

The following datasets are automatically downloaded and prepared by TFDS:

| Dataset | TFDS Name | Classes | Usage in Benchmarks |
|---------|-----------|---------|---------------------|
| CIFAR-100 | `cifar100` | 100 | Split CIFAR-100, Gaussian CIFAR-100 |
| CIFAR-10 | `cifar10` | 10 | 5-Datasets |
| ImageNet-R | `imagenet_r` | 200 | Split ImageNet-R |
| MNIST | `mnist` | 10 | 5-Datasets |
| Fashion-MNIST | `fashion_mnist` | 10 | 5-Datasets |
| SVHN | `svhn_cropped` | 10 | 5-Datasets |

### Automatic Download Process

For automatic datasets, the `get_dataset_fns` function [libml/input_pipeline.py:78-514]() calls `tfds.builder()` followed by `download_and_prepare()`:

```python
# Example from input_pipeline.py for CIFAR-100
dataset_builder = tfds.builder(config.dataset)
dataset_builder.download_and_prepare()
```

This occurs the first time you run an experiment with a given dataset. The data is cached in the default TFDS directory (typically `~/tensorflow_datasets/`).

**Sources**: [libml/input_pipeline.py:239-251](), [libml/input_pipeline.py:410-411]()

## Manual Dataset Preparation

### CORe50 Dataset

CORe50 (Continuous Recognition of 50 objects) is a video dataset for continual object recognition. It requires manual preparation:

#### Step 1: Download CORe50

Download the CORe50 classification benchmark from the official source:
- **URL**: https://vlomonaco.github.io/core50/
- Download the dataset files according to the instructions on the website

#### Step 2: Convert to TFDS Format

Convert the downloaded CORe50 data to TFDS-compatible format by following the TensorFlow Datasets guide:
- **Tutorial**: https://www.tensorflow.org/datasets/add_dataset
- Create a custom TFDS dataset builder for CORe50
- Generate the TFDS dataset in version `1.0.0`

The conversion should create multiple CORe50 sessions as separate TFDS datasets:
- `core50_s1`, `core50_s2`, `core50_s4`, `core50_s5`, `core50_s6`, `core50_s8`, `core50_s9`, `core50_s11`
- `core50_test` (common test set)

#### Step 3: Configure Path

Update the path placeholder in [libml/input_pipeline.py:161]():

```python
root_path = "PATH_TO_CORE50"  # Replace with your actual path
```

Replace `"PATH_TO_CORE50"` with the directory containing your converted TFDS datasets. For example: `"/home/user/datasets/tfds_core50"`.

**Sources**: [README.md:45-47](), [libml/input_pipeline.py:160-163]()

### not-MNIST Dataset

not-MNIST is a dataset of letters A-J in various fonts, used in the 5-Datasets benchmark.

#### Step 1: Download not-MNIST

Download the not-MNIST dataset:
- **URL**: http://yaroslavvb.com/upload/notMNIST/
- Download the dataset files (typically `notMNIST_large.tar.gz` and/or `notMNIST_small.tar.gz`)

#### Step 2: Convert to TFDS Format

Convert the downloaded not-MNIST data to TFDS-compatible format:
- **Tutorial**: https://www.tensorflow.org/datasets/add_dataset
- Create a custom TFDS dataset builder for not-MNIST
- Generate the TFDS dataset in version `1.0.0`

The dataset should use the `train` split, which will be divided into train/test at runtime [libml/input_pipeline.py:334-342]().

#### Step 3: Configure Path

Update the path placeholder in [libml/input_pipeline.py:326]():

```python
root_path = "PATH_TO_NOT_MNIST"  # Replace with your actual path
```

Replace `"PATH_TO_NOT_MNIST"` with the directory containing your converted TFDS dataset. For example: `"/home/user/datasets/tfds_notmnist"`.

**Sources**: [README.md:45-47](), [libml/input_pipeline.py:322-342]()

## Dataset Loading Functions

The codebase provides specialized functions for creating different continual learning benchmarks from the prepared datasets:

```mermaid
graph TD
    INPUT_PIPELINE["libml/input_pipeline.py"]
    
    subgraph "Core Functions"
        GET_FNS["get_dataset_fns()<br/>Lines 78-514"]
        CREATE_DS["create_datasets()<br/>Lines 516-597"]
    end
    
    subgraph "Benchmark Creation Functions"
        SPLIT_C100["create_continual_datasets()<br/>Lines 615-655<br/>Split CIFAR-100"]
        SPLIT_IMR["create_split_imagenet_r()<br/>Lines 657-692<br/>Split ImageNet-R"]
        FIVE_DS["create_5datasets()<br/>Lines 786-841<br/>5-Datasets"]
        CORE50["create_core50()<br/>Lines 844-892<br/>CORe50"]
        GAUSS["create_gaussian_cifar100()<br/>Lines 942-985<br/>Gaussian CIFAR-100"]
    end
    
    INPUT_PIPELINE --> GET_FNS
    INPUT_PIPELINE --> CREATE_DS
    INPUT_PIPELINE --> SPLIT_C100
    INPUT_PIPELINE --> SPLIT_IMR
    INPUT_PIPELINE --> FIVE_DS
    INPUT_PIPELINE --> CORE50
    INPUT_PIPELINE --> GAUSS
    
    GET_FNS --> CREATE_DS
    CREATE_DS --> SPLIT_C100
    CREATE_DS --> SPLIT_IMR
    CREATE_DS --> FIVE_DS
    CREATE_DS --> CORE50
    CREATE_DS --> GAUSS
```

**Sources**: [libml/input_pipeline.py:78-985]()

### Function Descriptions

| Function | Purpose | Returns |
|----------|---------|---------|
| `get_dataset_fns()` | Determines dataset-specific preprocessing functions, splits, and builders | Dataset builder, train split, preprocess functions |
| `create_datasets()` | Creates training and evaluation datasets with filtering and preprocessing | Dataset info, train dataset, eval dataset |
| `create_continual_datasets()` | Creates a single task from split-style benchmarks (e.g., Split CIFAR-100) | Info, train_ds, eval_ds, class_stats, class_mask |
| `create_split_imagenet_r()` | Creates all 10 tasks for Split ImageNet-R benchmark | List of datasets for all tasks |
| `create_5datasets()` | Creates 5-Datasets benchmark (one dataset per task) | List of datasets for 5 tasks |
| `create_core50()` | Creates CORe50 benchmark (8 sessions as tasks) | List of datasets for 8 tasks |
| `create_gaussian_cifar100()` | Creates Gaussian-scheduled CIFAR-100 tasks | List of datasets with overlapping classes |

**Sources**: [libml/input_pipeline.py:78-985]()

## Dataset-Specific Configuration

Each dataset type has specific configuration requirements in [libml/input_pipeline.py]():

```mermaid
flowchart LR
    subgraph "Dataset Type Detection"
        CONFIG["config.dataset"]
    end
    
    subgraph "ImageNet Family"
        IMN_CHECK["startswith('imagenet')"]
        IMR_SPECIAL["imagenet_r<br/>Lines 413-500"]
        IMN_RESIZE["resize_size<br/>input_size"]
    end
    
    subgraph "CIFAR/SVHN Family"
        CIFAR_CHECK["startswith('cifar')<br/>or startswith('svhn')"]
        CIFAR_MEAN["CIFAR10_MEAN<br/>CIFAR100_MEAN"]
        CIFAR_SIZE["input_size: 32<br/>or resized"]
    end
    
    subgraph "MNIST Family"
        MNIST_CHECK["'mnist' in dataset"]
        MNIST_GRAY["grayscale_to_rgb()<br/>Lines 359-369"]
        MNIST_SIZE["input_size: 28<br/>or resized"]
    end
    
    subgraph "CORe50"
        CORE_CHECK["startswith('core50')"]
        CORE_PATH["PATH_TO_CORE50<br/>Line 161"]
        CORE_SPLIT["split_core50 flag<br/>Lines 164-174"]
    end
    
    CONFIG --> IMN_CHECK
    CONFIG --> CIFAR_CHECK
    CONFIG --> MNIST_CHECK
    CONFIG --> CORE_CHECK
    
    IMN_CHECK --> IMR_SPECIAL
    IMR_SPECIAL --> IMN_RESIZE
    
    CIFAR_CHECK --> CIFAR_MEAN
    CIFAR_MEAN --> CIFAR_SIZE
    
    MNIST_CHECK --> MNIST_GRAY
    MNIST_GRAY --> MNIST_SIZE
    
    CORE_CHECK --> CORE_PATH
    CORE_PATH --> CORE_SPLIT
```

**Sources**: [libml/input_pipeline.py:95-500]()

### ImageNet-R Special Handling

ImageNet-R requires label mapping from the original ImageNet-R labels (1000 classes) to a continuous range (0-199). This is handled using `IR_LABEL_MAP_TF` from [helper/imagenet_r.py]():

- **Label Conversion**: [libml/input_pipeline.py:441-448]() and [libml/input_pipeline.py:457-464]()
- The conversion is applied during both training and evaluation preprocessing
- `IR_LABEL_LIST_NP` provides the mapping for filtering specific tasks

**Sources**: [libml/input_pipeline.py:29-30](), [libml/input_pipeline.py:441-468]()

### CORe50 Special Handling

CORe50 uses a multi-session structure where training happens on 8 different sessions and evaluation uses a common test set:

- **Training Sessions**: `core50_s1`, `core50_s2`, `core50_s4`, `core50_s5`, `core50_s6`, `core50_s8`, `core50_s9`, `core50_s11` [libml/input_pipeline.py:857-858]()
- **Test Set**: `core50_test` loaded separately [libml/input_pipeline.py:865-870]()
- **Split Option**: `config.split_core50` flag allows splitting the training set into train/test [libml/input_pipeline.py:164-174]()

**Sources**: [libml/input_pipeline.py:844-892]()

### not-MNIST Special Handling

not-MNIST does not have a standard train/test split, so the train split is divided at runtime:

- **Train Split**: First 80% of the train set [libml/input_pipeline.py:334]()
- **Test Split**: Last 20% of the train set [libml/input_pipeline.py:337]()
- This split is applied consistently across the 5-Datasets benchmark [libml/input_pipeline.py:823-833]()

**Sources**: [libml/input_pipeline.py:322-342](), [libml/input_pipeline.py:823-833]()

## Preprocessing and Augmentation

Dataset preparation includes configuring preprocessing pipelines that are applied during training:

### Preprocessing Components

1. **Basic Preprocessing**: Resize, crop, decode [libml/preprocess.py]()
2. **Normalization**: Mean/std normalization or 0-1 normalization
3. **Data Augmentation**: Optional custom augmentation via `config.augment` [libml/input_pipeline.py:88-91]()
4. **Batch Augmentation**: Optional Mixup/CutMix via `config.mix` [libml/input_pipeline.py:91]()

### Normalization Constants

Different datasets use different normalization constants defined in [libml/preprocess.py]():

| Dataset Family | Mean | Std | Location in Code |
|----------------|------|-----|------------------|
| ImageNet | `IMAGENET_DEFAULT_MEAN` | `IMAGENET_DEFAULT_STD` | [libml/input_pipeline.py:116-119]() |
| CIFAR-10 | `CIFAR10_MEAN` | `CIFAR10_STD` | [libml/input_pipeline.py:254-261]() |
| CIFAR-100 | `CIFAR100_MEAN` | `CIFAR100_STD` | [libml/input_pipeline.py:256-257]() |

**Sources**: [libml/input_pipeline.py:88-160](), [libml/input_pipeline.py:176-180](), [libml/input_pipeline.py:253-262]()

## Verification

After preparing datasets, verify the setup by attempting to run a simple experiment. For example:

```bash
# Test CIFAR-100 (automatic)
python main.py --my_config configs/cifar100_l2p.py --workdir=./test_cifar100 \
  --my_config.init_checkpoint=<ViT-saved-path/ViT-B_16.npz>

# Test 5-Datasets (requires not-MNIST)
python main.py --my_config configs/five_datasets_l2p.py --workdir=./test_5datasets \
  --my_config.init_checkpoint=<ViT-saved-path/ViT-B_16.npz>

# Test CORe50 (requires CORe50)
python main.py --my_config configs/core50_l2p.py --workdir=./test_core50 \
  --my_config.init_checkpoint=<ViT-saved-path/ViT-B_16.npz>
```

If datasets are properly configured, the experiments will begin training. Otherwise, you'll see TFDS-related errors indicating missing datasets or incorrect paths.

**Sources**: [README.md:59-74]()

## Troubleshooting

### Common Issues

1. **Missing TFDS Dataset**: If automatic download fails, manually download the dataset and place it in `~/tensorflow_datasets/` or specify `TFDS_DATA_DIR` environment variable

2. **Path Not Found for CORe50/not-MNIST**: Ensure paths in [libml/input_pipeline.py:161]() and [libml/input_pipeline.py:326]() point to the directory containing the TFDS dataset version folders (e.g., `/path/to/core50/1.0.0`)

3. **TFDS Version Mismatch**: The code expects specific TFDS dataset versions. For custom datasets, ensure version is `1.0.0` as referenced in [libml/input_pipeline.py:163]() and [libml/input_pipeline.py:328]()

4. **Label Mapping Errors for ImageNet-R**: Ensure `IR_LABEL_MAP_TF` is correctly loaded from [helper/imagenet_r.py]()

**Sources**: [libml/input_pipeline.py:161-163](), [libml/input_pipeline.py:326-328](), [libml/input_pipeline.py:29-30]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [dualprompt_illustration.png](dualprompt_illustration.png)
- [l2p_illustration.png](l2p_illustration.png)

</details>



## Purpose and Scope

This document introduces the fundamental concepts behind prompt-based continual learning as implemented in this repository. It covers the core paradigm of using pre-trained Vision Transformers (ViT) with learnable prompts for sequential task learning, the distinction between different prompting strategies, and the continual learning evaluation framework.

For detailed explanations of specific methods, see [Learning-to-Prompt (L2P)](#3.1) and [DualPrompt](#3.2). For implementation details of the model architecture, see [Model Architecture](#4.1). For dataset-specific configurations, see [Benchmarks and Datasets](#6).

---

## The Continual Learning Problem

Continual learning addresses the challenge of training models on a sequence of tasks without forgetting previously learned knowledge. This repository implements **class-incremental continual learning**, where new classes arrive over time and the model must classify among all seen classes without task identity at test time.

### Task Sequence Structure

The training process divides the full dataset into sequential tasks:

```mermaid
graph LR
    Task1["Task 1<br/>Classes 0-9"]
    Task2["Task 2<br/>Classes 10-19"]
    Task3["Task 3<br/>Classes 20-29"]
    TaskN["Task N<br/>Classes ..."]
    
    Task1 --> Task2
    Task2 --> Task3
    Task3 --> TaskN
```

**Task Sequence Construction**

Each benchmark implements task splitting differently via functions in [libml/input_pipeline.py]():

| Benchmark | Function | Task Structure |
|-----------|----------|----------------|
| CIFAR-100 | `create_continual_datasets` | 10 tasks × 10 classes |
| ImageNet-R | `create_split_imagenet_r` | 10 tasks × 20 classes |
| CORe50 | `create_core50` | 8 or 11 tasks (configurable) |
| 5-Datasets | `create_5datasets` | 5 tasks × 1 dataset each |
| Gaussian CIFAR-100 | `create_gaussian_cifar100` | Overlapping class distributions |

**Sources:** [README.md:8-28](), [libml/input_pipeline.py]()

### Catastrophic Forgetting

The primary challenge in continual learning is **catastrophic forgetting**: when a model learns new tasks, its performance on previous tasks degrades. Traditional fine-tuning approaches suffer from this problem because updating model parameters to fit new data overwrites knowledge from previous tasks.

```mermaid
graph TD
    subgraph "Traditional Fine-tuning"
        T1A["Train on Task 1<br/>Acc T1: 95%"]
        T2A["Train on Task 2<br/>Acc T1: 45%<br/>Acc T2: 93%"]
        T3A["Train on Task 3<br/>Acc T1: 20%<br/>Acc T2: 30%<br/>Acc T3: 92%"]
        
        T1A --> T2A
        T2A --> T3A
    end
    
    subgraph "Prompt-based CL"
        T1B["Train on Task 1<br/>Acc T1: 95%"]
        T2B["Train on Task 2<br/>Acc T1: 93%<br/>Acc T2: 94%"]
        T3B["Train on Task 3<br/>Acc T1: 91%<br/>Acc T2: 92%<br/>Acc T3: 93%"]
        
        T1B --> T2B
        T2B --> T3B
    end
```

**Sources:** [README.md:8-10]()

---

## Prompt-Based Continual Learning Paradigm

This repository implements a novel paradigm that addresses catastrophic forgetting by **freezing a pre-trained Vision Transformer backbone** and learning only small learnable prompt parameters. This approach has three key advantages:

1. **Parameter efficiency**: Only prompts are trained (~0.5% of model parameters)
2. **Knowledge preservation**: Pre-trained features remain intact
3. **Task-agnostic inference**: No task identity required at test time

### Frozen ViT Backbone Architecture

The pre-trained ViT backbone remains frozen throughout all continual learning tasks:

```mermaid
graph TB
    Input["Image Input<br/>224×224×3"]
    
    subgraph "Frozen ViT Backbone"
        Patch["Patch Embedding<br/>frozen parameters"]
        PosEmb["Position Embedding<br/>frozen parameters"]
        
        subgraph "Transformer Encoder"
            Layer1["Encoder1DBlock Layer 1<br/>frozen weights"]
            Layer2["Encoder1DBlock Layer 2<br/>frozen weights"]
            LayerN["Encoder1DBlock Layer N<br/>frozen weights"]
        end
        
        EncOut["Encoder Output"]
    end
    
    subgraph "Learnable Components"
        Prompts["Prompt Tokens<br/>TRAINABLE"]
        Prefixes["Key/Value Prefixes<br/>TRAINABLE (optional)"]
        Classifier["Classification Head<br/>TRAINABLE"]
    end
    
    Input --> Patch
    Patch --> PosEmb
    Prompts -.->|"Prepended to input"| PosEmb
    PosEmb --> Layer1
    Prefixes -.->|"Injected in attention"| Layer1
    Layer1 --> Layer2
    Prefixes -.->|"Injected in attention"| Layer2
    Layer2 --> LayerN
    Prefixes -.->|"Injected in attention"| LayerN
    LayerN --> EncOut
    EncOut --> Classifier
```

The frozen backbone is loaded from a pre-trained checkpoint via [libml/utils_vit.py:load_pretrained]() and its parameters are excluded from gradient updates in [train_continual.py]().

**Sources:** [README.md:51-52](), [models/vit.py](), [libml/utils_vit.py]()

### Two Prompting Strategies

This repository implements two distinct prompting strategies:

#### E-Prompt: Dynamic Selection from a Pool

E-Prompt (Exemplar Prompt) maintains a **pool of learnable prompt tokens** and selects a subset based on input similarity:

```mermaid
graph LR
    Input["Input Image"]
    Query["Query<br/>from input features"]
    
    subgraph "Prompt Pool"
        direction TB
        Key1["Prompt Key 1"]
        Key2["Prompt Key 2"]
        KeyN["Prompt Key N"]
        
        Prompt1["Prompt 1"]
        Prompt2["Prompt 2"]
        PromptN["Prompt N"]
        
        Key1 -.-> Prompt1
        Key2 -.-> Prompt2
        KeyN -.-> PromptN
    end
    
    Selected["Top-K Selected<br/>Prompts"]
    ViT["Vision Transformer"]
    
    Input --> Query
    Query -->|"Similarity matching"| Key1
    Query -->|"Similarity matching"| Key2
    Query -->|"Similarity matching"| KeyN
    
    Prompt1 --> Selected
    Prompt2 --> Selected
    PromptN --> Selected
    
    Selected --> ViT
    Input --> ViT
```

The selection mechanism is implemented in [models/prompt.py:Prompt]() using cosine similarity between query features and prompt keys.

**Sources:** [models/prompt.py]()

#### G-Prompt: Task-Invariant Prefixes

G-Prompt (General Prompt) uses **prefix tuning** to inject learnable key/value pairs into the attention mechanism of each transformer layer. Unlike E-Prompt, G-Prompt is shared across all inputs:

```mermaid
graph TB
    subgraph "Standard Attention"
        Q1["Query"]
        K1["Key"]
        V1["Value"]
        
        Q1 --> Attn1["Attention<br/>QK^T/√d"]
        K1 --> Attn1
        Attn1 --> Out1["Output<br/>Attention(Q,K,V)"]
        V1 --> Out1
    end
    
    subgraph "Prefix Attention (G-Prompt)"
        Q2["Query"]
        K2["Key"]
        V2["Value"]
        GK["G-Prompt Keys<br/>TRAINABLE"]
        GV["G-Prompt Values<br/>TRAINABLE"]
        
        K2 --> Concat1["Concat"]
        GK --> Concat1
        V2 --> Concat2["Concat"]
        GV --> Concat2
        
        Q2 --> Attn2["Attention<br/>Q[K;GK]^T/√d"]
        Concat1 --> Attn2
        Attn2 --> Out2["Output<br/>Attention(Q,[K;GK],[V;GV])"]
        Concat2 --> Out2
    end
```

The prefix attention mechanism is implemented in [models/prefix_attention.py:MultiHeadDotProductAttention]().

**Sources:** [models/prefix_attention.py]()

---

## L2P vs DualPrompt: Method Comparison

The repository implements two methods that differ in their prompting strategy:

```mermaid
graph TB
    subgraph "L2P Method"
        L2P_Input["Input"]
        L2P_EPrompt["E-Prompt Pool<br/>Dynamic Selection"]
        L2P_ViT["Frozen ViT"]
        L2P_Head["Classifier Head"]
        
        L2P_Input --> L2P_EPrompt
        L2P_EPrompt --> L2P_ViT
        L2P_Input --> L2P_ViT
        L2P_ViT --> L2P_Head
    end
    
    subgraph "DualPrompt Method"
        DP_Input["Input"]
        DP_GPrompt["G-Prompt<br/>Prefix (Shared)"]
        DP_EPrompt["E-Prompt Pool<br/>Dynamic Selection"]
        DP_ViT["Frozen ViT"]
        DP_Head["Classifier Head"]
        
        DP_Input --> DP_EPrompt
        DP_Input --> DP_GPrompt
        DP_GPrompt --> DP_ViT
        DP_EPrompt --> DP_ViT
        DP_Input --> DP_ViT
        DP_ViT --> DP_Head
    end
```

| Aspect | L2P | DualPrompt |
|--------|-----|------------|
| **E-Prompt** | ✓ Used | ✓ Used |
| **G-Prompt** | ✗ Not used | ✓ Used |
| **Prompt insertion** | Prepended to input sequence | G: Prefix in attention<br/>E: Prepended to input |
| **Task-invariant component** | None | G-Prompt shared across all tasks |
| **Task-specific component** | E-Prompt pool | E-Prompt pool |
| **Configuration files** | `cifar100_l2p.py`<br/>`five_datasets_l2p.py`<br/>`core50_l2p.py` | `imr_dualprompt.py`<br/>`cifar100_dualprompt.py` |

**Sources:** [README.md:3-16](), [configs/]()

---

## Training State and Parameter Management

### Parameter Partitioning

The training process maintains separate parameter groups with different update behaviors:

```mermaid
graph TB
    subgraph "Model Parameters"
        direction TB
        
        subgraph "Frozen Parameters"
            ViTEmbed["ViT Patch Embedding"]
            ViTPosEmb["ViT Position Embedding"]
            ViTLayers["ViT Encoder Layers"]
            ViTNorm["ViT Normalization"]
        end
        
        subgraph "Trainable Parameters"
            PromptPool["Prompt Pool<br/>shape: [pool_size, length, embed_dim]"]
            PromptKeys["Prompt Keys<br/>shape: [pool_size, embed_dim]"]
            Prefixes["Prefix K/V (if DualPrompt)<br/>shape: [num_layers, 2, heads, prefix_len, head_dim]"]
            ClassHead["Classification Head<br/>shape: [embed_dim, num_classes]"]
        end
    end
    
    subgraph "Gradient Flow"
        GradCalc["Gradient Calculation"]
        GradApply["Gradient Application"]
    end
    
    Trainable --> GradCalc
    Frozen -.->|"No gradients"| GradCalc
    GradCalc --> GradApply
    GradApply --> Trainable
```

In [train_continual.py](), the `create_train_state` function separates parameters into frozen and trainable groups. Only trainable parameters receive gradient updates.

**Sources:** [train_continual.py]()

### TrainState Structure

The training state encapsulates all components needed for optimization:

```mermaid
classDiagram
    class TrainState {
        step: int
        params: PyTree
        opt_state: OptState
        apply_fn: Callable
        tx: GradientTransformation
    }
    
    class Params {
        <<PyTree>>
        prompt_pool
        prompt_keys
        prefix_params (optional)
        classifier
        vit_backbone (frozen)
    }
    
    class Optimizer {
        learning_rate
        weight_decay
        momentum
        gradient_clip_norm
    }
    
    TrainState --> Params
    TrainState --> Optimizer
```

The `TrainState` is created in [train_continual.py:create_train_state]() and updated at each training step via [train_continual.py:train_step]().

**Sources:** [train_continual.py]()

---

## Key Hyperparameters

The following hyperparameters control the behavior of prompt-based continual learning:

### Prompt Pool Configuration

| Parameter | Description | Typical L2P Value | Typical DualPrompt Value |
|-----------|-------------|-------------------|--------------------------|
| `prompt_pool` | Enable prompt pool | `True` | `True` |
| `prompt_pool_size` | Number of prompts in pool | 10-20 | 10-20 |
| `prompt_pool_length` | Length of each prompt (tokens) | 5 | 5 |
| `prompt_pool_top_k` | Number of prompts selected | 5 | 5 |
| `use_prefix_tune_for_g_prompt` | Enable G-Prompt (prefix) | `False` | `True` |
| `prefix_prompt_length` | Length of prefix (if enabled) | N/A | 5 |
| `prefix_num_layers` | Layers with prefix | N/A | 5 (top layers) |

These parameters are defined in configuration files in [configs/]().

### Training Configuration

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `batch_size` | Per-device batch size | 16 |
| `num_train_steps_per_task` | Training steps per task | 20,000 |
| `learning_rate` | Base learning rate | 0.03 |
| `warmup_steps` | Learning rate warmup | 500 |
| `weight_decay` | L2 regularization | 0.0001 |

**Sources:** [configs/cifar100_l2p.py](), [configs/imr_dualprompt.py]()

---

## Task-Agnostic Evaluation

A critical feature of this implementation is **task-agnostic evaluation**: the model does not receive task identity at test time. This is more challenging than task-incremental evaluation where task boundaries are known.

### Evaluation Protocol

```mermaid
sequenceDiagram
    participant Train as Training Loop
    participant Eval as evaluate_tasks_till_now
    participant Model as VisionTransformer
    participant Pool as Prompt Pool
    
    loop For each completed task
        Train->>Eval: Evaluate after task N
        
        loop For each previous task 0..N
            Eval->>Model: Test data from task i
            Model->>Pool: Select prompts (no task id)
            Pool-->>Model: Top-K prompts
            Model-->>Eval: Predictions
            Eval->>Eval: Compute accuracy_i
        end
        
        Eval->>Eval: Compute avg_acc = mean(accuracy_0..N)
        Eval->>Eval: Compute forgetting
        Eval-->>Train: Return metrics
    end
```

The evaluation is implemented in [train_continual.py:evaluate_tasks_till_now]() and computes:

- **accuracy_i**: Accuracy on task i
- **avg_acc**: Average accuracy across all seen tasks
- **forgetting**: Average forgetting = mean(max_acc_i - current_acc_i)

**Sources:** [train_continual.py](), [README.md:85-92]()

---

## Class-Incremental vs Task-Incremental

This implementation focuses on **class-incremental learning**, the more challenging setting:

```mermaid
graph TB
    subgraph "Task-Incremental (Easier)"
        TI_Test["Test Sample"]
        TI_Task["Task ID Provided"]
        TI_Classes["Predict within<br/>task classes only"]
        
        TI_Test --> TI_Task
        TI_Task --> TI_Classes
    end
    
    subgraph "Class-Incremental (Harder)"
        CI_Test["Test Sample"]
        CI_NoTask["No Task ID"]
        CI_AllClasses["Predict among<br/>ALL seen classes"]
        
        CI_Test --> CI_NoTask
        CI_NoTask --> CI_AllClasses
    end
```

| Setting | Task ID at Test | Output Space | Difficulty |
|---------|-----------------|--------------|------------|
| **Task-Incremental** | ✓ Provided | Classes within current task | Easier |
| **Class-Incremental** | ✗ Not provided | All classes seen so far | Harder |

This repository implements class-incremental evaluation, where the output space grows with each task and no task identity is provided at test time.

**Sources:** [README.md:8-10]()

---

## Rehearsal-Free Learning

Unlike many continual learning methods, L2P and DualPrompt are **rehearsal-free**: they do not store examples from previous tasks. This is possible because:

1. The frozen ViT backbone retains general visual knowledge
2. Prompts act as task-specific instructions without modifying the backbone
3. The prompt pool implicitly captures task diversity

However, the codebase does include an optional `ReplayBuffer` implementation for experimental comparison:

```mermaid
graph LR
    subgraph "Rehearsal-Free (Default)"
        RF_Current["Current Task Data"]
        RF_Train["Training Step"]
        
        RF_Current --> RF_Train
    end
    
    subgraph "With Replay (Optional)"
        R_Current["Current Task Data"]
        R_Buffer["ReplayBuffer<br/>Stored Examples"]
        R_Mix["Mix Current + Replay"]
        R_Train["Training Step"]
        
        R_Current --> R_Mix
        R_Buffer --> R_Mix
        R_Mix --> R_Train
    end
```

The replay buffer is implemented in [train_continual.py:ReplayBuffer]() and can be enabled via configuration.

**Sources:** [README.md:9-10](), [train_continual.py]()

---

## Code-to-Concept Mapping

The following table maps core concepts to their primary implementations:

| Concept | Primary Code Location | Key Functions/Classes |
|---------|----------------------|----------------------|
| **Prompt Pool** | [models/prompt.py]() | `Prompt.__call__` |
| **Prompt Selection** | [models/prompt.py]() | `top_k_prompt_selection` |
| **Prefix Attention** | [models/prefix_attention.py]() | `MultiHeadDotProductAttention` |
| **Vision Transformer** | [models/vit.py]() | `VisionTransformer` |
| **Frozen Backbone** | [models/vit.py]() | `create_model` with `use_cls=True/False` |
| **Training Loop** | [train_continual.py]() | `train_and_evaluate` |
| **Task Iteration** | [train_continual.py]() | `train_and_evaluate_per_task` |
| **Evaluation** | [train_continual.py]() | `evaluate_tasks_till_now` |
| **Checkpoint Loading** | [libml/utils_vit.py]() | `load_pretrained` |
| **Dataset Splitting** | [libml/input_pipeline.py]() | `create_split_imagenet_r`<br/>`create_continual_datasets` |
| **Replay Buffer** | [train_continual.py]() | `ReplayBuffer` |

**Sources:** All files listed in table

---

## Summary

This page introduced the core concepts of prompt-based continual learning:

1. **Continual Learning Problem**: Sequential tasks with catastrophic forgetting challenge
2. **Frozen Backbone Paradigm**: Pre-trained ViT remains frozen, only prompts are trained
3. **E-Prompt**: Dynamic selection from a learnable prompt pool
4. **G-Prompt**: Task-invariant prefix tuning in attention layers
5. **L2P vs DualPrompt**: Single vs. dual prompting strategy
6. **Task-Agnostic Evaluation**: No task identity at test time
7. **Class-Incremental Setting**: Growing output space without task boundaries
8. **Rehearsal-Free**: No storage of previous task examples

For detailed explanations of each method and their configurations, see the child pages:
- [Learning-to-Prompt (L2P)](#3.1)
- [DualPrompt](#3.2)
- [Continual Learning Framework](#3.3)
- [Split ImageNet-R Benchmark](#3.4)

**Sources:** [README.md](), [models/vit.py](), [models/prompt.py](), [models/prefix_attention.py](), [train_continual.py](), [libml/input_pipeline.py](), [configs/]()

---

# Page: Learning-to-Prompt (L2P)

# Learning-to-Prompt (L2P)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [l2p_illustration.png](l2p_illustration.png)
- [models/prompt.py](models/prompt.py)

</details>



## Purpose and Scope

This document explains the Learning-to-Prompt (L2P) continual learning method, including its prompt pool architecture, dynamic prompt selection mechanism, and how it enables task-agnostic continual learning. For implementation details of the Vision Transformer model that L2P augments, see [Vision Transformer Module](#5.1). For DualPrompt, which extends L2P with complementary prompts, see [DualPrompt](#3.2). For training pipeline details, see [Training Pipeline](#4.2).

## Overview

Learning-to-Prompt (L2P) is a continual learning technique that learns to dynamically prompt a pre-trained Vision Transformer to learn sequential tasks without requiring rehearsal buffers or test-time task identity. Unlike traditional continual learning methods that modify model architectures or store past examples, L2P freezes the pre-trained backbone and learns only a small set of prompt parameters that are dynamically selected based on the input.

**Key Innovation**: Instead of learning task-specific parameters or storing task identities, L2P maintains a **prompt pool** and learns to select the most relevant prompts for each input through similarity matching. This enables task-agnostic inference where the model automatically determines which prompts to use without explicit task labels.

**Core Principle**: The pre-trained model contains rich, general-purpose features. By learning to condition the model with appropriate prompts, L2P can adapt to new tasks while preserving knowledge from previous tasks, all without modifying the frozen backbone weights.

Sources: [README.md:1-29]()

## Prompt Pool Architecture

The L2P prompt pool consists of multiple learnable prompt vectors stored in a shared repository. Each prompt is a sequence of embedding vectors that can be prepended to the input token sequence of the Vision Transformer.

### Prompt Pool Structure

The prompt pool is parameterized in the `Prompt` class with the following key attributes:

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| `pool_size` | Number of prompts in the pool | 10-100 |
| `length` | Length of each prompt (number of tokens) | 5 |
| `top_k` | Number of prompts to select per input | 5 |
| `num_layers` | Number of transformer layers to add prompts to | 1 or multiple |
| `embedding_key` | Method to compute query from input | "mean", "cls" |

The prompt parameters are initialized and stored as:

```
prompt: [num_layers, pool_size, length, embed_dim]
```

This creates a pool of `pool_size` prompts, each with `length` tokens, for each of `num_layers` transformer layers.

Sources: [models/prompt.py:109-149]()

### Prompt Keys

To enable selection, each prompt in the pool has an associated **key** vector used for matching against input queries. The keys can be:

1. **Learnable keys** (`prompt_key=True`): Separate parameters learned independently
   ```
   key: [pool_size, embed_dim]
   ```
   Initialized as zeros or uniform random values based on `prompt_key_init` parameter.

2. **Derived keys** (`prompt_key=False`): Computed from prompt values
   ```
   prompt_key = mean(prompt, axis=[0, 2])  # Average across layers and length
   ```

Learnable keys provide more flexibility but require additional parameters, while derived keys ensure consistency between prompt content and selection criteria.

Sources: [models/prompt.py:193-202]()

```mermaid
graph TB
    subgraph PromptPool["Prompt Pool Structure"]
        PARAM["prompt parameter<br/>[num_layers, pool_size, length, embed_dim]"]
        KEY_PARAM["key parameter (optional)<br/>[pool_size, embed_dim]"]
    end
    
    subgraph Selection["Selection Mechanism"]
        QUERY["Input Query<br/>from x_embed"]
        SIM["Similarity Computation<br/>l2_normalize + matmul"]
        TOPK["Top-K Selection<br/>jax.lax.top_k"]
    end
    
    subgraph Output["Selected Prompts"]
        BATCH["batched_prompt<br/>[num_layers, bs, top_k*length, embed_dim]"]
        IDX["prompt_idx<br/>[bs, top_k]"]
    end
    
    PARAM -->|derive or use| KEY_PARAM
    KEY_PARAM --> SIM
    QUERY --> SIM
    SIM --> TOPK
    TOPK --> IDX
    IDX -->|gather from pool| PARAM
    PARAM --> BATCH
    
    style PARAM fill:#f9f9f9
    style KEY_PARAM fill:#f9f9f9
    style BATCH fill:#f9f9f9
```

**Diagram: Prompt Pool Architecture and Selection Flow**

Sources: [models/prompt.py:160-241]()

## Dynamic Prompt Selection

The core mechanism of L2P is the dynamic selection of prompts from the pool based on input similarity. This happens at every forward pass, allowing the model to automatically choose task-relevant prompts without explicit task labels.

### Query Computation

For each input batch, L2P computes a **query** vector that represents the input content. The query computation method is controlled by the `embedding_key` parameter:

| Method | Computation | Use Case |
|--------|-------------|----------|
| `"mean"` | Average of all input tokens | Default, general purpose |
| `"max"` | Max pooling across tokens | Focus on most salient features |
| `"mean_max"` | `max + 2*mean` | Combined approach |
| `"cls"` | Use CLS token features | When using classification token |

The query is extracted from the input embeddings after they pass through the initial embedding layer but before transformer blocks:

```
x_embed_mean = mean(x_embed, axis=1)  # [batch_size, embed_dim]
```

Sources: [models/prompt.py:178-191]()

### Similarity Matching

Once queries and keys are computed, L2P performs similarity matching using **L2-normalized cosine similarity**:

1. **Normalize** both keys and queries:
   ```
   prompt_key_norm = l2_normalize(prompt_key, axis=-1)
   x_embed_norm = l2_normalize(x_embed_mean, axis=-1)
   ```

2. **Compute similarity matrix**:
   ```
   sim = matmul(x_embed_norm, transpose(prompt_key_norm))
   # Result: [batch_size, pool_size]
   ```

3. **Select top-k prompts**:
   ```
   (sim_top_k, idx) = jax.lax.top_k(sim, top_k)
   # idx: [batch_size, top_k] - indices of selected prompts
   ```

Each input in the batch can select different prompts based on its content, enabling instance-level adaptation.

Sources: [models/prompt.py:204-216]()

### Batchwise Prompt Selection

Optionally, L2P supports **batchwise prompt selection** (`batchwise_prompt=True`), where all samples in a batch use the same set of prompts determined by majority voting:

1. Collect all selected prompt indices across the batch
2. Count frequency of each prompt
3. Select the top-k most frequent prompts
4. Apply these prompts to all batch samples

This reduces memory overhead during training and can improve stability, though it sacrifices some instance-level flexibility.

Sources: [models/prompt.py:211-216]()

```mermaid
flowchart TD
    INPUT["Input Batch<br/>x_embed [bs, seq_len, embed_dim]"]
    
    QUERY["Compute Query<br/>embedding_key method<br/>x_embed_mean [bs, embed_dim]"]
    
    NORM1["L2 Normalize<br/>l2_normalize()<br/>x_embed_norm"]
    NORM2["L2 Normalize<br/>l2_normalize()<br/>prompt_key_norm"]
    
    KEYS["Prompt Keys<br/>[pool_size, embed_dim]"]
    
    SIM["Compute Similarity<br/>jnp.matmul(x_embed_norm, prompt_key_norm.T)<br/>sim [bs, pool_size]"]
    
    TOPK["Select Top-K<br/>jax.lax.top_k(sim, top_k)<br/>idx [bs, top_k]"]
    
    BATCH_CHECK{"batchwise_prompt?"}
    
    MAJORITY["Majority Voting<br/>jnp.unique + top_k<br/>Use same prompts for batch"]
    
    GATHER["Gather Prompts<br/>jnp.take(prompt, idx, axis=1)<br/>batched_prompt"]
    
    OUTPUT["Output<br/>batched_prompt [num_layers, bs, top_k*length, embed_dim]<br/>prompt_idx [bs, top_k]"]
    
    INPUT --> QUERY
    QUERY --> NORM1
    KEYS --> NORM2
    NORM1 --> SIM
    NORM2 --> SIM
    SIM --> TOPK
    TOPK --> BATCH_CHECK
    BATCH_CHECK -->|Yes| MAJORITY
    BATCH_CHECK -->|No| GATHER
    MAJORITY --> GATHER
    GATHER --> OUTPUT
    
    style INPUT fill:#f9f9f9
    style OUTPUT fill:#f9f9f9
```

**Diagram: Dynamic Prompt Selection Algorithm**

Sources: [models/prompt.py:178-241]()

## Task-Agnostic Learning

L2P achieves task-agnostic continual learning through its selection mechanism. During inference, the model does not need to know which task it is solving. Instead:

1. **Input-driven selection**: The similarity matching automatically routes inputs to appropriate prompts based on content
2. **Implicit task clustering**: Prompts naturally specialize for different tasks during training, as samples from the same task tend to select similar prompts
3. **No task oracle**: Unlike traditional continual learning methods that require task IDs at test time, L2P performs zero-shot task identification through prompt selection

### Pull-Constraint Loss

To encourage prompts to specialize for their selected inputs, L2P employs a **pull constraint** that maximizes similarity between selected keys and input queries:

```
reduce_sim = sum(batched_key_norm * x_embed_norm) / batch_size
```

This auxiliary loss term encourages the selected prompt keys to align with the input embeddings, creating stronger associations between input patterns and prompt specializations.

Sources: [models/prompt.py:246-250]()

## Integration with Vision Transformer

Selected prompts are prepended to the input token sequence before passing through transformer blocks:

### Standard Prompting

For standard prompting (non-prefix), prompts are concatenated to the input:

```
batched_prompt: [num_layers, batch_size, top_k*length, embed_dim]
```

At each transformer layer, the corresponding prompt is prepended to the input token sequence using `prepend_prompt()`:

```python
output = prepend_prompt(batched_prompt[layer_idx], x_embed)
# Result: [batch_size, top_k*length + seq_len, embed_dim]
```

### Prefix-Tuning Style

When `use_prefix_tune_for_e_prompt=True`, prompts are structured as prefix tuning parameters for multi-head attention:

```
prompt: [num_layers, 2, pool_size, length, num_heads, head_dim]
```

The `2` dimension represents separate key and value prefixes. Selected prompts are inserted directly into the attention mechanism's key-value computation (see [Prefix Attention](#5.3) for details).

Sources: [models/prompt.py:161-175](), [models/prompt.py:225-241](), [models/prompt.py:38-48]()

## Implementation Components

### Core Functions and Classes

The following table maps L2P concepts to implementation entities:

| Concept | Implementation | Location |
|---------|----------------|----------|
| Prompt Pool | `Prompt` class | [models/prompt.py:109-271]() |
| Query Computation | `embedding_key` methods | [models/prompt.py:178-191]() |
| L2 Normalization | `l2_normalize()` function | [models/prompt.py:31-35]() |
| Prompt Prepending | `prepend_prompt()` function | [models/prompt.py:38-48]() |
| Prompt Initialization | `reinit_from_sample_of_embeddings()` | [models/prompt.py:51-84]() |
| Batch Expansion | `expand_to_batch()` | [models/prompt.py:87-91]() |
| Key Projection (optional) | `Projection` class | [models/prompt.py:94-106]() |

### Key Hyperparameters

L2P configurations typically include:

```python
prompt_pool: True              # Enable prompt pool
pool_size: 10                  # Number of prompts
prompt_length: 5               # Tokens per prompt
top_k: 5                       # Prompts to select
embedding_key: "mean"          # Query computation method
prompt_key: True               # Use learnable keys
prompt_key_init: "uniform"     # Key initialization
batchwise_prompt: False        # Instance-level selection
```

These are specified in configuration files like [configs/cifar100_l2p.py]() and [configs/five_datasets_l2p.py]().

Sources: [models/prompt.py:109-149]()

```mermaid
graph LR
    subgraph Config["Configuration Files"]
        L2P_CFG["cifar100_l2p.py<br/>five_datasets_l2p.py<br/>core50_l2p.py"]
    end
    
    subgraph PromptModule["models/prompt.py"]
        PROMPT_CLS["Prompt class<br/>__call__()"]
        L2_NORM["l2_normalize()"]
        PREPEND["prepend_prompt()"]
        EXPAND["expand_to_batch()"]
        REINIT["reinit_from_sample_of_embeddings()"]
        PROJ["Projection class"]
    end
    
    subgraph VitModel["models/vit.py"]
        VIT["VisionTransformer"]
        ENC["Encoder"]
    end
    
    subgraph TrainLoop["train_continual.py"]
        TRAIN["train_and_evaluate_per_task()"]
        STEP["train_step()"]
    end
    
    L2P_CFG --> TRAIN
    TRAIN --> VIT
    VIT --> PROMPT_CLS
    
    PROMPT_CLS --> L2_NORM
    PROMPT_CLS --> EXPAND
    PROMPT_CLS --> REINIT
    PROMPT_CLS -.optional.-> PROJ
    
    PROMPT_CLS --> ENC
    PREPEND --> ENC
    
    style PROMPT_CLS fill:#f9f9f9
    style VIT fill:#f9f9f9
    style TRAIN fill:#f9f9f9
```

**Diagram: L2P Implementation Components and Code Flow**

Sources: [models/prompt.py:1-271](), [README.md:55-74]()

## Return Values and Metadata

The `Prompt` module returns a dictionary containing selection metadata useful for monitoring and loss computation:

| Key | Shape | Description |
|-----|-------|-------------|
| `batched_prompt` | `[num_layers, bs, top_k*length, embed_dim]` | Selected prompts for each layer |
| `prompt_idx` | `[bs, top_k]` | Indices of selected prompts |
| `selected_key` | `[bs, top_k, embed_dim]` | Key vectors of selected prompts |
| `prompt_key_norm` | `[pool_size, embed_dim]` | All normalized prompt keys |
| `x_embed_norm` | `[bs, embed_dim]` | Normalized input queries |
| `sim` | `[bs, pool_size]` | Full similarity matrix |
| `reduce_sim` | scalar | Pull constraint loss term |

This metadata enables:
- **Monitoring**: Track which prompts are selected for debugging
- **Pull constraint**: Optimize prompt-input alignment
- **Analysis**: Understand prompt specialization patterns

Sources: [models/prompt.py:158-270]()

## Advantages and Limitations

### Advantages

1. **Parameter efficiency**: Only prompts are learned (~0.5% of model parameters)
2. **Task-agnostic inference**: No task ID required at test time
3. **Scalability**: Constant memory regardless of number of tasks
4. **Forgetting resistance**: Frozen backbone prevents catastrophic forgetting
5. **Transfer learning**: Leverages pre-trained model knowledge

### Limitations

1. **Pre-training dependency**: Requires high-quality pre-trained model
2. **Prompt capacity**: Limited by pool size and prompt length
3. **Selection granularity**: Top-k selection may miss relevant prompts
4. **Distribution shift**: May struggle if new tasks differ significantly from pre-training data

Sources: [README.md:1-29]()

---

# Page: DualPrompt

# DualPrompt

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/imr_dualprompt.py](configs/imr_dualprompt.py)
- [dualprompt_illustration.png](dualprompt_illustration.png)

</details>



This page explains the DualPrompt method, a rehearsal-free continual learning approach that uses complementary prompting mechanisms to learn tasks sequentially. For implementation details of the prompting mechanisms, see [Prompt Module](#5.2) and [Prefix Attention](#5.3). For the L2P method that DualPrompt extends, see [Learning-to-Prompt (L2P)](#3.1).

## Purpose and Scope

DualPrompt addresses continual learning by decomposing the learning objective into two complementary components: task-invariant general knowledge and task-specific expert knowledge. This page covers the conceptual framework of DualPrompt, including:

- The dual prompting architecture with G-Prompt and E-Prompt
- How task-invariant and task-specific knowledge are captured
- The relationship between the two prompt types
- Key configuration parameters that control DualPrompt behavior

For the Split ImageNet-R benchmark specifically designed to evaluate DualPrompt, see [Split ImageNet-R Benchmark](#3.4). For training pipeline details, see [Training Pipeline](#4.2).

## Overview

DualPrompt extends the L2P framework by introducing two types of learnable prompts that are attached to a frozen pre-trained Vision Transformer:

1. **G-Prompt (General Prompt)**: Task-invariant prompts that capture knowledge shared across all tasks
2. **E-Prompt (Expert Prompt)**: Task-specific prompts selected from a pool based on input similarity

The key insight is that continual learning benefits from both stability (via shared general knowledge) and plasticity (via task-specific expertise). By freezing the pre-trained backbone and learning only these two types of prompts, DualPrompt achieves strong performance without catastrophic forgetting or requiring a rehearsal buffer.

### DualPrompt Architecture

```mermaid
graph TB
    subgraph Input
        IMG["Input Image"]
        CLS["[CLS] Token"]
    end
    
    subgraph "G-Prompt System"
        GP["G-Prompt Parameters<br/>(Shared, Always Active)"]
        GPL["Applied to Early Layers<br/>g_prompt_layer_idx"]
    end
    
    subgraph "E-Prompt System"
        EPK["E-Prompt Keys<br/>(Learned Query Vectors)"]
        EPP["E-Prompt Pool<br/>(pool_size × length)"]
        SIM["Similarity Matching<br/>(Cosine/L2)"]
        SEL["Top-K Selection"]
        EPL["Applied to Later Layers<br/>e_prompt_layer_idx"]
    end
    
    subgraph "Vision Transformer"
        EMB["Patch + Position<br/>Embedding"]
        EL0["Encoder Layer 0"]
        EL1["Encoder Layer 1"]
        EL2["Encoder Layer 2"]
        EL3["Encoder Layer 3"]
        EL4["Encoder Layer 4"]
        ELN["... More Layers"]
        HEAD["Classification Head"]
    end
    
    IMG --> EMB
    CLS --> EMB
    
    GP --> GPL
    GPL -.->|Prefix Tuning| EL0
    GPL -.->|Prefix Tuning| EL1
    
    EMB --> EL0
    EL0 --> EL1
    EL1 --> EL2
    
    CLS -.->|Query| EPK
    EPK --> SIM
    EPP --> SIM
    SIM --> SEL
    SEL --> EPL
    
    EPL -.->|Prefix Tuning| EL2
    EPL -.->|Prefix Tuning| EL3
    EPL -.->|Prefix Tuning| EL4
    
    EL2 --> EL3
    EL3 --> EL4
    EL4 --> ELN
    ELN --> HEAD
    HEAD --> OUT["Predictions"]
```

**Sources:** [README.md:13-16](), [configs/imr_dualprompt.py:89-98]()

## G-Prompt: Task-Invariant General Knowledge

G-Prompt (General Prompt) captures knowledge that is shared across all tasks in the continual learning sequence. These prompts are:

- **Always Active**: G-Prompts are applied to every input regardless of task
- **Applied to Early Layers**: Typically attached to the first few transformer layers to establish general feature representations
- **Implemented via Prefix Tuning**: Prepended to key and value tensors in the attention mechanism

### G-Prompt Configuration

The G-Prompt system is controlled by several configuration parameters in [configs/imr_dualprompt.py]():

| Parameter | Default | Description |
|-----------|---------|-------------|
| `use_g_prompt` | `True` | Enable/disable G-Prompt mechanism |
| `g_prompt_length` | `5` | Number of prompt tokens per layer |
| `g_prompt_layer_idx` | `[0, 1]` | Which transformer layers receive G-Prompt |
| `use_prefix_tune_for_g_prompt` | `True` | Use prefix-tuning style insertion |

When `use_prefix_tune_for_g_prompt` is enabled, the G-Prompt parameters are prepended to the key and value tensors in the multi-head attention mechanism, allowing the model to attend to these learned general features.

**Sources:** [configs/imr_dualprompt.py:89-93]()

## E-Prompt: Task-Specific Expert Knowledge

E-Prompt (Expert Prompt) provides task-specific knowledge through a learned pool of prompts that are dynamically selected based on input similarity. This mechanism is inherited from L2P but serves a complementary role to G-Prompt.

### E-Prompt Selection Mechanism

```mermaid
sequenceDiagram
    participant Input as "Input Image"
    participant CLS as "[CLS] Token<br/>Embedding"
    participant Keys as "Prompt Keys<br/>(pool_size vectors)"
    participant Pool as "Prompt Pool<br/>(pool_size × length)"
    participant Layers as "Transformer Layers<br/>e_prompt_layer_idx"
    
    Input->>CLS: Process through<br/>initial layers
    CLS->>Keys: Compute similarity<br/>(cosine or L2)
    Keys->>Keys: Select top_k<br/>most similar
    Keys->>Pool: Retrieve corresponding<br/>prompts
    Pool->>Layers: Insert via<br/>prefix tuning
    Layers->>Layers: Forward pass with<br/>selected prompts
```

### E-Prompt Configuration

The E-Prompt system uses the prompt pool mechanism from L2P with the following configuration:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `use_e_prompt` | `True` | Enable/disable E-Prompt mechanism |
| `e_prompt_layer_idx` | `[2, 3, 4]` | Which transformer layers receive E-Prompt |
| `use_prefix_tune_for_e_prompt` | `True` | Use prefix-tuning style insertion |
| `prompt_pool_param.pool_size` | `10` | Number of expert prompts in the pool |
| `prompt_pool_param.length` | `20` | Number of tokens per prompt |
| `prompt_pool_param.top_k` | `1` | Number of prompts to select per input |
| `prompt_pool_param.embedding_key` | `"cls"` | Use [CLS] token for query |

The E-Prompt pool is shared across all tasks (`shared_prompt_pool=True`), but different prompts specialize for different tasks through the selection mechanism and gradient updates.

**Sources:** [configs/imr_dualprompt.py:95-116]()

## Complementary Prompting Strategy

The power of DualPrompt comes from how G-Prompt and E-Prompt complement each other through layer-wise decomposition:

### Layer Assignment Strategy

```mermaid
graph LR
    subgraph "Early Layers (0-1)"
        L0["Layer 0"]
        L1["Layer 1"]
        GP_ONLY["G-Prompt Only<br/>(General Features)"]
    end
    
    subgraph "Middle Layers (2-4)"
        L2["Layer 2"]
        L3["Layer 3"]
        L4["Layer 4"]
        BOTH["G-Prompt + E-Prompt<br/>(General + Specific)"]
    end
    
    subgraph "Later Layers (5+)"
        L5["Layer 5+"]
        NONE["No Prompts<br/>(Task Head Only)"]
    end
    
    L0 --> L1
    L1 --> L2
    L2 --> L3
    L3 --> L4
    L4 --> L5
    
    GP_ONLY -.-> L0
    GP_ONLY -.-> L1
    BOTH -.-> L2
    BOTH -.-> L3
    BOTH -.-> L4
```

This layer-wise assignment creates a hierarchical knowledge structure:

1. **Early Layers (G-Prompt only)**: Establish general, task-invariant feature representations that benefit all tasks
2. **Middle Layers (Both prompts)**: Combine general features with task-specific adaptations for specialized processing
3. **Later Layers (No prompts)**: Allow the frozen pre-trained features to perform final classification

### Knowledge Complementarity

The two prompt types provide different forms of knowledge:

| Aspect | G-Prompt | E-Prompt |
|--------|----------|----------|
| **Scope** | Global (all tasks) | Local (task-specific) |
| **Stability** | High (always active) | Dynamic (input-dependent) |
| **Capacity** | Limited (5 tokens × 2 layers) | Larger (20 tokens × 3 layers × pool) |
| **Learning** | Slow (shared gradients) | Fast (specialized gradients) |
| **Function** | General feature extraction | Task-specific adaptation |

**Sources:** [configs/imr_dualprompt.py:89-98](), [README.md:13-16]()

## Key Differences from L2P

DualPrompt extends L2P with several important distinctions:

### Architectural Differences

| Feature | L2P | DualPrompt |
|---------|-----|------------|
| **Prompt Types** | E-Prompt only | G-Prompt + E-Prompt |
| **Layer Coverage** | All layers or subset | Decomposed (early vs. middle) |
| **Selection Strategy** | Dynamic (all prompts) | Hybrid (fixed + dynamic) |
| **Knowledge Decomposition** | Task-specific only | General + task-specific |

### Configuration Comparison

**L2P Configuration** typically uses:
- `use_g_prompt = False` (disabled)
- `prompt_pool = True` with E-Prompt parameters
- E-Prompt applied across multiple layers

**DualPrompt Configuration** uses:
- `use_g_prompt = True` with `g_prompt_layer_idx = [0, 1]`
- `use_e_prompt = True` with `e_prompt_layer_idx = [2, 3, 4]`
- Both prompts with prefix tuning enabled

### Performance Implications

The dual prompting strategy provides:

1. **Better Stability**: G-Prompt maintains general knowledge across all tasks, reducing catastrophic forgetting
2. **Better Plasticity**: E-Prompt allows rapid adaptation to new tasks through dynamic selection
3. **No Rehearsal Required**: The complementary structure achieves strong performance without storing past examples
4. **Scalability**: Works effectively on challenging benchmarks like Split ImageNet-R with diverse, high-resolution images

**Sources:** [README.md:13-16](), [configs/imr_dualprompt.py:89-98]()

## Training Dynamics

During continual learning, the two prompt types are trained with different dynamics:

```mermaid
graph TB
    subgraph "Task Sequence"
        T1["Task 1<br/>Classes 1-20"]
        T2["Task 2<br/>Classes 21-40"]
        TN["Task N<br/>Classes 181-200"]
    end
    
    subgraph "G-Prompt Training"
        GP_T1["G-Prompt receives<br/>gradients from all<br/>Task 1 samples"]
        GP_T2["G-Prompt continues<br/>learning from<br/>Task 2 samples"]
        GP_TN["G-Prompt accumulates<br/>knowledge from<br/>all tasks"]
    end
    
    subgraph "E-Prompt Training"
        EP_T1["Selected E-Prompts<br/>specialize for<br/>Task 1 patterns"]
        EP_T2["Different E-Prompts<br/>selected and trained<br/>for Task 2"]
        EP_TN["E-Prompt pool<br/>maintains diverse<br/>task expertise"]
    end
    
    subgraph "Frozen Backbone"
        VIT["ViT Encoder<br/>(No gradient updates)"]
    end
    
    T1 --> GP_T1
    T1 --> EP_T1
    T1 --> VIT
    
    T2 --> GP_T2
    T2 --> EP_T2
    T2 --> VIT
    
    TN --> GP_TN
    TN --> EP_TN
    TN --> VIT
    
    GP_T1 --> GP_T2
    GP_T2 --> GP_TN
    
    EP_T1 -.->|Pool shared| EP_T2
    EP_T2 -.->|Pool shared| EP_TN
```

### Gradient Flow

1. **G-Prompt Gradients**: Flow through G-Prompt parameters for every training sample, causing continuous updates that integrate knowledge across all seen tasks
2. **E-Prompt Gradients**: Flow only through the selected prompts (top-k from pool), causing specialized updates that preserve task-specific patterns
3. **Backbone Frozen**: The ViT encoder parameters remain frozen (specified by `freeze_part = ["encoder", "embedding", "cls"]`), preventing catastrophic forgetting of pre-trained features

### Pull Constraint

DualPrompt uses a pull constraint to encourage prompt key specialization:

- Controlled by `pull_constraint = True` and `pull_constraint_coeff = 1.0`
- Encourages the [CLS] token embedding to be close to the selected prompt keys
- Helps different prompts in the E-Prompt pool to specialize for different task patterns

**Sources:** [configs/imr_dualprompt.py:118-127]()

## Configuration Reference

Complete DualPrompt configuration is available in [configs/imr_dualprompt.py](). Key configuration sections:

### Core DualPrompt Parameters

```
config.use_g_prompt = True
config.g_prompt_length = 5
config.g_prompt_layer_idx = [0, 1]
config.use_prefix_tune_for_g_prompt = True

config.use_e_prompt = True
config.e_prompt_layer_idx = [2, 3, 4]
config.use_prefix_tune_for_e_prompt = True

config.prompt_pool = True
config.prompt_pool_param.pool_size = 10
config.prompt_pool_param.length = 20
config.prompt_pool_param.top_k = 1
```

These parameters control the dual prompting architecture. For a complete reference of all configuration options, see [DualPrompt Configuration Reference](#7.2).

**Sources:** [configs/imr_dualprompt.py:89-116]()

## Usage

To run DualPrompt experiments, use the configuration files provided in the `configs/` directory:

```bash
python main.py --my_config configs/imr_dualprompt.py \
  --workdir=./dualprompt \
  --my_config.init_checkpoint=<path/to/ViT-B_16.npz>
```

Available DualPrompt configurations:
- `imr_dualprompt.py`: Split ImageNet-R with 10 tasks × 20 classes
- `cifar100_dualprompt.py`: CIFAR-100 with 10 tasks × 10 classes

For detailed instructions on running experiments, see [Quick Start](#2.2). For benchmark-specific details, see [ImageNet-R](#6.2) and [CIFAR-100](#6.1).

**Sources:** [README.md:69-74]()

---

# Page: Continual Learning Framework

# Continual Learning Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [train_continual.py](train_continual.py)

</details>



## Purpose

This document describes the continual learning framework implemented in [train_continual.py](train_continual.py), which enables sequential training across multiple tasks while measuring catastrophic forgetting and learning performance. The framework supports both task-incremental and class-incremental evaluation modes, optional experience replay, and comprehensive metrics tracking.

For information about specific continual learning methods (L2P and DualPrompt), see [Learning-to-Prompt (L2P)](#3.1) and [DualPrompt](#3.2). For details on the Split ImageNet-R benchmark, see [Split ImageNet-R Benchmark](#3.4). For training pipeline implementation details, see [Training Pipeline](#4.2).

## Continual Learning Settings

### Task-Incremental vs Class-Incremental Learning

The framework supports two primary evaluation modes that differ in the information available at test time:

**Task-Incremental Learning**: The task identity is provided at test time. The model only needs to distinguish between classes within the current task.

**Class-Incremental Learning**: No task identity is provided at test time. The model must distinguish between all classes seen across all tasks, making this significantly more challenging.

```mermaid
graph LR
    subgraph "Task-Incremental Evaluation"
        TI_INPUT["Test Sample<br/>+ Task ID"]
        TI_MASK["Apply Class Mask<br/>for Current Task"]
        TI_OUTPUT["Predict from<br/>Task Classes Only"]
        
        TI_INPUT --> TI_MASK
        TI_MASK --> TI_OUTPUT
    end
    
    subgraph "Class-Incremental Evaluation"
        CI_INPUT["Test Sample<br/>(No Task ID)"]
        CI_OUTPUT["Predict from<br/>All Seen Classes"]
        
        CI_INPUT --> CI_OUTPUT
    end
```

**Task-Incremental Evaluation Implementation**

Sources: [train_continual.py:338-418](train_continual.py:338-418)

In the `eval_step` function, when `task_inc=True`, a mask is applied to the output logits:

```python
if task_inc:
    # adding mask to output logits
    logits_mask = jnp.ones_like(logits) * (-jnp.inf)
    logits_mask = logits_mask.at[..., class_mask].set(0)
    logits = logits + logits_mask
```

This implementation sets logits for non-current task classes to negative infinity, effectively restricting predictions to the current task's class space.

**Class-Incremental Evaluation Implementation**

When `task_inc=False` (the default), no masking is applied during evaluation, and the model must compete across all learned classes. This is configured via `config.continual.eval_task_inc`.

Sources: [train_continual.py:420-496](train_continual.py:420-496)

### Training with Class Masks

During training, class masks control which classes receive gradient updates:

```mermaid
graph TD
    BATCH["Training Batch"]
    FORWARD["Forward Pass"]
    LOGITS["Full Logits<br/>(All Classes)"]
    MASK_CHECK{"train_mask<br/>enabled?"}
    APPLY_MASK["Set Non-Current<br/>Task Logits to -inf"]
    COMPUTE_LOSS["Compute<br/>Cross-Entropy Loss"]
    BACKWARD["Backward Pass"]
    
    BATCH --> FORWARD
    FORWARD --> LOGITS
    LOGITS --> MASK_CHECK
    MASK_CHECK -->|Yes| APPLY_MASK
    MASK_CHECK -->|No| COMPUTE_LOSS
    APPLY_MASK --> COMPUTE_LOSS
    COMPUTE_LOSS --> BACKWARD
```

The masking mechanism in `train_step` [train_continual.py:272-284](train_continual.py:272-284):

```python
# here is the trick to mask out classes of non-current tasks
if train_mask:
    not_mask = np.setdiff1d(np.arange(num_total_class), class_mask)
    if config.continual.get("replay_no_mask"):
        # Mask only current task samples, not replay samples
        logits = jax.ops.index_update(
            logits, jax.ops.index[:config.per_device_batch_size, not_mask],
            -jnp.inf)
    else:
        logits = logits.at[..., not_mask].set(-jnp.inf)
```

This prevents the model from updating parameters for classes not in the current task, reducing interference with previously learned tasks.

Sources: [train_continual.py:166-336](train_continual.py:166-336)

## Sequential Task Training Structure

### Main Training Loop

The continual learning framework orchestrates training through a hierarchical loop structure:

```mermaid
graph TD
    START["train_and_evaluate"]
    INIT["Initialize Model,<br/>Datasets, Metrics"]
    TASK_LOOP{"For each<br/>task_id"}
    TRAIN_TASK["train_and_evaluate_per_task"]
    SAVE_STATE["Save Final State<br/>for Next Task"]
    NEXT_TASK["task_id++"]
    END["Training Complete"]
    
    START --> INIT
    INIT --> TASK_LOOP
    TASK_LOOP -->|Has tasks| TRAIN_TASK
    TRAIN_TASK --> SAVE_STATE
    SAVE_STATE --> NEXT_TASK
    NEXT_TASK --> TASK_LOOP
    TASK_LOOP -->|No more tasks| END
```

**Diagram: Main Continual Learning Loop**

Sources: [train_continual.py:923-1004](train_continual.py:923-1004)

The `train_and_evaluate` function serves as the entry point:

| Function | Purpose | Key Responsibilities |
|----------|---------|---------------------|
| `train_and_evaluate` | Main orchestrator | Initialize model and datasets, loop through all tasks, maintain global accuracy matrix |
| `train_and_evaluate_per_task` | Per-task training | Train on single task, evaluate all previous tasks, update metrics |
| `evaluate_tasks_till_now` | Multi-task evaluation | Evaluate performance on all tasks seen up to current task |
| `train_step` | Single training step | Forward pass, loss computation, gradient update |
| `eval_step` | Single evaluation step | Inference, metric computation |

### Per-Task Training Process

Each task undergoes its own training cycle with specialized handling:

```mermaid
sequenceDiagram
    participant Main as train_and_evaluate
    participant PerTask as train_and_evaluate_per_task
    participant Optimizer as Optimizer Management
    participant Train as Training Loop
    participant Eval as evaluate_tasks_till_now
    participant Metrics as Metrics & Checkpoints
    
    Main->>PerTask: Start task_id
    
    PerTask->>Optimizer: Reinitialize optimizer<br/>(if task_id > 0)
    PerTask->>Optimizer: Transfer prompt weights<br/>(if shared_prompt_pool)
    
    PerTask->>Train: Enter training loop
    loop Training Steps
        Train->>Train: Get batch from train_ds_list[task_id]
        Train->>Train: Optional: Add to ReplayBuffer
        Train->>Train: Optional: Mix with replay samples
        Train->>Train: Forward + Backward pass
        Train->>Train: Update parameters
        
        alt Evaluation Step
            Train->>Eval: Evaluate all tasks 0 to task_id
            Eval-->>Train: Return accuracy for each task
            Train->>Metrics: Write metrics to TensorBoard
            Train->>Metrics: Update acc_matrix
            Train->>Metrics: Compute forgetting & learning_acc
        end
    end
    
    PerTask->>Metrics: Save checkpoint
    PerTask-->>Main: Return updated state
```

**Diagram: Per-Task Training Sequence**

Sources: [train_continual.py:498-871](train_continual.py:498-871)

### Optimizer Reinitialization

At the start of each task (except task 0), the optimizer can be reinitialized to clear momentum states [train_continual.py:536-548](train_continual.py:536-548):

```python
# Create new optimizer for each task to clear optimizer status
if task_id > 0 and config.reinit_optimizer:
    optimizer = create_optimizer(config, state.optimizer.target)
    state = state.replace(optimizer=optimizer)
```

This prevents momentum from previous tasks from interfering with learning on new tasks.

### Prompt Weight Transfer

For methods using shared prompt pools (L2P, DualPrompt), prompt parameters from the previous task are transferred to initialize the current task's prompts [train_continual.py:551-584](train_continual.py:551-584):

```python
if config.prompt_pool and config.prompt_pool_param.shared_prompt_pool:
    if task_id > 0:
        prev_start = (task_id - 1) * config.prompt_pool_param.top_k
        prev_end = task_id * config.prompt_pool_param.top_k
        cur_start = prev_end
        cur_end = (task_id + 1) * config.prompt_pool_param.top_k
        # ... transfer prompt pool parameters
```

This warm-starts the new task's prompts with learned representations from the previous task.

Sources: [train_continual.py:498-584](train_continual.py:498-584)

## Evaluation and Metrics

### Multi-Task Evaluation

The `evaluate_tasks_till_now` function evaluates the model on all tasks seen up to the current point:

```mermaid
graph TD
    START["evaluate_tasks_till_now<br/>(cur_task_id)"]
    INIT["Initialize<br/>eval_metrics_list = []"]
    TASK_LOOP{"For task_id in<br/>0 to cur_task_id"}
    GET_DS["Get eval_ds_list[task_id]"]
    EVAL_LOOP["Iterate through<br/>evaluation batches"]
    EVAL_STEP["eval_step:<br/>Forward pass + metrics"]
    MERGE["Merge batch metrics"]
    APPEND["Append to<br/>eval_metrics_list"]
    RETURN["Return<br/>eval_metrics_list"]
    
    START --> INIT
    INIT --> TASK_LOOP
    TASK_LOOP -->|Has tasks| GET_DS
    GET_DS --> EVAL_LOOP
    EVAL_LOOP --> EVAL_STEP
    EVAL_STEP --> MERGE
    MERGE -->|More batches| EVAL_LOOP
    MERGE -->|Done| APPEND
    APPEND --> TASK_LOOP
    TASK_LOOP -->|Complete| RETURN
```

**Diagram: Multi-Task Evaluation Flow**

Sources: [train_continual.py:420-496](train_continual.py:420-496)

### Accuracy Matrix and Forgetting Metrics

The framework maintains an accuracy matrix `acc_matrix[i, j]` where:
- Row `i` represents the task being evaluated
- Column `j` represents the current training task
- Value is the accuracy on task `i` after training through task `j`

```mermaid
graph LR
    subgraph "Accuracy Matrix Structure"
        MATRIX["acc_matrix[i, j]<br/>i = evaluated task<br/>j = current task"]
    end
    
    subgraph "Derived Metrics"
        DIAG["diagonal[i]<br/>= acc_matrix[i, i]<br/>(Initial accuracy on task i)"]
        FORGET["forgetting<br/>= mean(max(acc_matrix[i, :]) - acc_matrix[i, cur])<br/>(How much forgotten)"]
        BACKWARD["backward<br/>= mean(acc_matrix[i, cur] - diagonal[i])<br/>(Backward transfer)"]
        LEARNING["learning_acc<br/>= mean(diagonal[0:cur+1])<br/>(Average initial accuracy)"]
    end
    
    MATRIX --> DIAG
    MATRIX --> FORGET
    MATRIX --> BACKWARD
    MATRIX --> LEARNING
```

**Diagram: Accuracy Matrix and Metrics Computation**

The metrics are computed at the end of each task [train_continual.py:842-857](train_continual.py:842-857):

| Metric | Formula | Interpretation |
|--------|---------|----------------|
| `accuracy_i` | `acc_matrix[i, j]` | Accuracy on task `i` after training task `j` |
| `forgetting` | `mean(max(acc_matrix[i, :]) - acc_matrix[i, cur_task])` | Average drop from best accuracy to current accuracy |
| `backward` | `mean(acc_matrix[i, cur_task] - diagonal[i])` | Average change from initial accuracy (negative = forgetting) |
| `learning_acc` | `mean(diagonal[0:cur_task+1])` | Average accuracy when each task was first learned |
| `avg_acc` | `mean(accuracy_0, ..., accuracy_cur)` | Average accuracy across all tasks at current time |

**Forgetting Metric Example**:
```
Task 0 achieves 95% initially, then drops to 85% after task 1
Task 1 achieves 90% initially
Forgetting after task 1 = (95 - 85) / 1 = 10%
```

Sources: [train_continual.py:842-857](train_continual.py:842-857), [README.md:85-92](README.md:85-92)

## Replay Mechanisms

### ReplayBuffer Integration

The framework supports optional experience replay to mitigate catastrophic forgetting:

```mermaid
graph TD
    subgraph "Training Step with Replay"
        CURRENT["Get Current<br/>Task Batch"]
        CHECK_REPLAY{"replay_buffer<br/>enabled?"}
        SAVE_TO_BUFFER["Add batch to<br/>ReplayBuffer"]
        CHECK_TASK{"task_id > 0?"}
        GET_REPLAY["Sample from<br/>ReplayBuffer"]
        CONCAT["Concatenate<br/>Current + Replay"]
        TRAIN["Train on<br/>Combined Batch"]
        
        CURRENT --> CHECK_REPLAY
        CHECK_REPLAY -->|Yes| SAVE_TO_BUFFER
        CHECK_REPLAY -->|No| CHECK_TASK
        SAVE_TO_BUFFER --> CHECK_TASK
        CHECK_TASK -->|Yes| GET_REPLAY
        CHECK_TASK -->|No| TRAIN
        GET_REPLAY --> CONCAT
        CONCAT --> TRAIN
    end
```

**Diagram: Replay Buffer Data Flow**

Implementation in the training loop [train_continual.py:745-762](train_continual.py:745-762):

```python
# Save current batch to replay buffer
if replay_buffer and (relative_step < num_savable_steps):
    replay_buffer.add_example(task_id, relative_step, batch)

# If in 2nd or later task, sample from buffer and concatenate
if replay_buffer and (task_id > 0) and (not review_trick):
    replay_batch = replay_buffer.get_random_batch(
        config.per_device_batch_size,
        config.continual.replay.include_new_task)
    # concatenate them through the batch_size axis
    image_concat = np.concatenate(
        [batch["image"], replay_batch["image"]], axis=1)
    label_concat = np.concatenate(
        [batch["label"], replay_batch["label"]], axis=1)
    batch = {"image": image_concat, "label": label_concat}
```

This creates batches with `per_device_batch_size` samples from the current task and `per_device_batch_size` samples from previous tasks.

### Review Sessions

An alternative to continuous replay is a "review session" that occurs after training on the current task [train_continual.py:616-630](train_continual.py:616-630):

```mermaid
graph LR
    TRAIN_CURRENT["Train on<br/>Current Task<br/>(num_train_steps)"]
    REVIEW["Review Session<br/>on Previous Tasks<br/>(num_review_steps)"]
    NEXT["Next Task"]
    
    TRAIN_CURRENT --> REVIEW
    REVIEW --> NEXT
```

**Diagram: Training with Review Sessions**

During review sessions:
- Class masking is disabled (`train_mask=False`)
- Batches are sampled entirely from the replay buffer
- The model fine-tunes on previously seen data before moving to the next task

Sources: [train_continual.py:696-766](train_continual.py:696-766)

## Core Components

### TrainState

The `TrainState` dataclass maintains the complete training state [train_continual.py:50-55](train_continual.py:50-55):

```python
@flax.struct.dataclass
class TrainState:
  step: int
  optimizer: flax.optim.Optimizer
  model_state: Any
```

| Field | Type | Purpose |
|-------|------|---------|
| `step` | `int` | Global step counter across all tasks |
| `optimizer` | `flax.optim.Optimizer` | Contains parameters and optimizer state (momentum, etc.) |
| `model_state` | `Any` | Auxiliary model state (e.g., BatchNorm statistics) |

The state is passed between tasks and updated after each task completes training.

### Optimizer Creation

The `create_optimizer` function [train_continual.py:57-104](train_continual.py:57-104) supports multiple optimizer types and parameter-specific configurations:

**Supported Optimizers**:
- `adam` / `adamw`: Adam with optional weight decay
- `sgd`: SGD with Nesterov momentum

**Special Configurations**:
- `optim_wd_ignore`: Zero weight decay for specific parameters (e.g., prompts, biases)
- `freeze_part`: Freeze specific parameters by setting their learning rate to 0

```mermaid
graph TD
    CREATE["create_optimizer"]
    CHECK_TYPE{"optimizer<br/>type?"}
    ADAM["Adam/AdamW"]
    SGD["SGD with Momentum"]
    CHECK_FREEZE{"freeze_part<br/>specified?"}
    MULTI_OPT["MultiOptimizer:<br/>Normal LR + Zero LR"]
    SINGLE_OPT["Single Optimizer"]
    RETURN["Return Optimizer"]
    
    CREATE --> CHECK_TYPE
    CHECK_TYPE -->|adam/adamw| ADAM
    CHECK_TYPE -->|sgd| SGD
    ADAM --> CHECK_FREEZE
    SGD --> CHECK_FREEZE
    CHECK_FREEZE -->|Yes| MULTI_OPT
    CHECK_FREEZE -->|No| SINGLE_OPT
    MULTI_OPT --> RETURN
    SINGLE_OPT --> RETURN
```

**Diagram: Optimizer Creation Logic**

Sources: [train_continual.py:50-104](train_continual.py:50-104)

### Dataset Management

The framework uses separate dataset lists for each task:

```python
train_ds_list: List[tf.data.Dataset]  # One dataset per task
eval_ds_list: List[tf.data.Dataset]   # One evaluation set per task
class_stats_list: List[Tuple[int, int]]  # (num_train, num_test) per task
class_mask_list: List[np.ndarray]  # Class indices for each task
```

These are created by dataset-specific functions in `input_pipeline.py`:
- `create_continual_datasets`: CIFAR-100 with standard splits
- `create_split_imagenet_r`: ImageNet-R divided into tasks
- `create_5datasets`: Sequential different datasets
- `create_core50`: CORe50 task splits
- `create_gaussian_cifar100`: CIFAR-100 with Gaussian class overlap

Sources: [train_continual.py:873-921](train_continual.py:873-921)

## Training Configuration

### Key Configuration Parameters

The framework is controlled through configuration parameters:

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `continual.num_tasks` | `int` | - | Number of sequential tasks |
| `continual.eval_task_inc` | `bool` | `False` | Enable task-incremental evaluation |
| `continual.train_mask` | `bool` | - | Enable class masking during training |
| `continual.replay` | `dict` | `None` | Replay buffer configuration |
| `continual.review_trick` | `bool` | `False` | Enable review sessions after each task |
| `reinit_optimizer` | `bool` | - | Reinitialize optimizer between tasks |
| `num_epochs` | `int` | - | Training epochs per task |
| `eval_every_steps` | `int` | - | Evaluation frequency |
| `checkpoint_every_steps` | `int` | - | Checkpoint frequency |

### Learning Rate Scheduling

Each task uses its own learning rate schedule [train_continual.py:640-648](train_continual.py:640-648):

```python
learning_rate_fn = functools.partial(
    utils.get_learning_rate,
    base_learning_rate=base_learning_rate,
    steps_per_epoch=steps_per_epoch,
    num_epochs=config.num_epochs,
    warmup_epochs=config.warmup_epochs,
    schedule=config.learning_rate_schedule,
    min_learning_rate=config.get("min_learning_rate", 0.))
```

The learning rate schedule restarts for each task, ensuring consistent learning across all tasks.

Sources: [train_continual.py:593-648](train_continual.py:593-648)

## Summary

The continual learning framework in `train_continual.py` provides:

1. **Flexible Evaluation Modes**: Task-incremental and class-incremental settings
2. **Comprehensive Metrics**: Accuracy matrix, forgetting, backward transfer, learning accuracy
3. **Sequential Training**: Task-by-task training with optimizer reinitialization
4. **Replay Support**: Optional experience replay and review sessions
5. **State Management**: Persistent `TrainState` across tasks with checkpoint support
6. **Modular Design**: Separate functions for training, evaluation, and per-task logic

This framework enables research on continual learning methods like L2P and DualPrompt by providing standardized task sequences, evaluation protocols, and metric tracking.

Sources: [train_continual.py](train_continual.py), [README.md](README.md)

---

# Page: Split ImageNet-R Benchmark

# Split ImageNet-R Benchmark

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [helper/imagenet_r.py](helper/imagenet_r.py)
- [libml/input_pipeline.py](libml/input_pipeline.py)

</details>



**Purpose**: This document describes the Split ImageNet-R continual learning benchmark, its construction from the ImageNet-R dataset, the label mapping system, and the rationale for its design as a challenging rehearsal-free benchmark. For general continual learning framework concepts, see [3.3](#3.3). For configuration details specific to ImageNet-R experiments, see [6.2](#6.2).

## Overview

Split ImageNet-R is a novel continual learning benchmark introduced in the DualPrompt paper. It divides the 200 classes of ImageNet-R into 10 sequential tasks with 20 classes per task. This benchmark serves three primary purposes:

1. **Real-world complexity**: ImageNet-R contains images with diverse artistic styles (paintings, sketches, sculptures), making it more representative of complicated real-world scenarios than standard classification datasets.

2. **Challenge for rehearsal methods**: The significant intra-class diversity within each style makes it difficult for rehearsal-based methods to work effectively with small buffer sizes, encouraging development of rehearsal-free approaches.

3. **Fair evaluation with pre-trained models**: Since many pre-trained vision models are trained on ImageNet, using ImageNet-R (which contains renditions of ImageNet classes rather than the original images) provides a relatively fair benchmark that leverages pre-trained models without direct train/test overlap.

**Sources**: [README.md:23-28]()

## Benchmark Construction

### Task Division Strategy

```mermaid
graph TB
    subgraph ImageNetR["ImageNet-R Dataset"]
        IR200["200 Classes<br/>(Original ImageNet IDs)"]
    end
    
    subgraph LabelMapping["Label Mapping Layer"]
        IRMAP["IR_LABEL_MAP<br/>Maps original IDs → 0-199"]
        IRLIST["IR_LABEL_LIST<br/>Ordered list of 200 classes"]
    end
    
    subgraph TaskSplit["Split ImageNet-R: 10 Tasks"]
        T0["Task 0<br/>Classes 0-19"]
        T1["Task 1<br/>Classes 20-39"]
        T2["Task 2<br/>Classes 40-59"]
        TDOTS["..."]
        T9["Task 9<br/>Classes 180-199"]
    end
    
    IR200 --> IRMAP
    IR200 --> IRLIST
    
    IRMAP --> T0
    IRMAP --> T1
    IRMAP --> T2
    IRMAP --> TDOTS
    IRMAP --> T9
    
    IRLIST --> T0
    IRLIST --> T1
    IRLIST --> T2
    IRLIST --> TDOTS
    IRLIST --> T9
```

The benchmark is created by dividing the 200 ImageNet-R classes into 10 sequential tasks:

| Task ID | Class Range | Number of Classes |
|---------|-------------|-------------------|
| 0 | 0-19 | 20 |
| 1 | 20-39 | 20 |
| 2 | 40-59 | 20 |
| ... | ... | ... |
| 9 | 180-199 | 20 |

Each task is learned sequentially in the continual learning setup, with the model evaluated on all previously seen tasks after learning each new task.

**Sources**: [README.md:23-28](), [libml/input_pipeline.py:657-691]()

## Label Mapping System

ImageNet-R contains 200 classes that are a subset of the original 1000 ImageNet classes. The codebase implements a mapping system to convert between the original ImageNet label space and a contiguous 0-199 label space.

### Mapping Data Structures

```mermaid
graph LR
    subgraph OriginalSpace["Original ImageNet Labels"]
        ORIG["Sparse IDs<br/>(e.g., 1, 2, 4, 6, 8, ...)"]
    end
    
    subgraph MappingStructures["helper/imagenet_r.py"]
        DICT["IR_LABEL_MAP<br/>Dict[int, int]<br/>Original → Contiguous"]
        NPARRAY["IR_LABEL_MAP_NP<br/>np.ndarray[1000]<br/>-1 for unused classes"]
        TFARRAY["IR_LABEL_MAP_TF<br/>tf.Tensor[1000]<br/>TF version for pipeline"]
        LIST["IR_LABEL_LIST<br/>List of 200 original IDs"]
        LISTNP["IR_LABEL_LIST_NP<br/>np.ndarray[200]"]
    end
    
    subgraph ContiguousSpace["Contiguous Label Space"]
        CONTIG["0-199<br/>Used by model"]
    end
    
    ORIG --> DICT
    DICT --> NPARRAY
    NPARRAY --> TFARRAY
    
    ORIG --> LIST
    LIST --> LISTNP
    
    TFARRAY --> CONTIG
    LISTNP --> CONTIG
```

**IR_LABEL_MAP**: A Python dictionary mapping original ImageNet class IDs to contiguous indices (0-199). For example:
```python
{1: 0, 2: 1, 4: 2, 6: 3, 8: 4, ...}
```

**IR_LABEL_MAP_NP**: A NumPy array of size 1000 where index `i` contains the mapped label if class `i` is in ImageNet-R, otherwise -1.

**IR_LABEL_MAP_TF**: TensorFlow tensor version of `IR_LABEL_MAP_NP` used in the data pipeline for efficient label conversion during preprocessing.

**IR_LABEL_LIST**: An ordered list of the 200 original ImageNet class IDs, defining the canonical ordering for Split ImageNet-R.

**IR_LABEL_LIST_NP**: NumPy array version of `IR_LABEL_LIST` used for task-specific class filtering.

**Sources**: [helper/imagenet_r.py:21-248]()

### Label Conversion in Pipeline

The label conversion happens during dataset preprocessing:

```mermaid
sequenceDiagram
    participant DS as "TFDS ImageNet-R"
    participant Prep as "train_preprocess /<br/>eval_preprocess"
    participant Map as "IR_LABEL_MAP_TF"
    participant Filter as "class_filter"
    participant Train as "Training Pipeline"
    
    DS->>Prep: features["label"]<br/>(original ImageNet ID)
    Prep->>Prep: tf.expand_dims(label, -1)
    Prep->>Map: tf.gather_nd(IR_LABEL_MAP_TF, label)
    Map-->>Prep: converted_label (0-199)
    Prep->>Prep: features["label"] = converted_label
    Prep->>Filter: Check if label in current task
    Filter-->>Train: Filtered dataset for task
```

The conversion occurs in the preprocessing functions at [libml/input_pipeline.py:441-448]() for training and [libml/input_pipeline.py:457-464]() for evaluation:

```python
label_augment_last_dim = tf.expand_dims(features["label"], -1)
converted_label = tf.gather_nd(IR_LABEL_MAP_TF, label_augment_last_dim)
features["label"] = converted_label
```

**Sources**: [libml/input_pipeline.py:437-468](), [helper/imagenet_r.py:225-248]()

## Dataset Split Strategy

### Train/Test Split

ImageNet-R only provides a test split in TFDS. The codebase creates train and validation splits from this test split:

| Configuration | Train Split | Test Split | Purpose |
|---------------|-------------|------------|---------|
| Standard (`imr_eval=False`) | `test[:80%]` | `test[80%:]` | Default 80/20 split |
| Evaluation (`imr_eval=True`) | `test[:64%]` | `test[64%:80%]` | 64/16 split, reserves 20% for final eval |

The split logic is implemented at [libml/input_pipeline.py:413-424]():

```python
if config.get("imr_eval"):
    train_split_name = "test[:64%]"
    test_split_name = "test[64%:80%]"
else:
    train_split_name = "test[:80%]"
    test_split_name = "test[80%:]"
```

**Sources**: [libml/input_pipeline.py:413-424]()

## Implementation Details

### Task Creation Functions

```mermaid
graph TD
    subgraph MainFunction["create_split_imagenet_r()"]
        FUNC["create_split_imagenet_r<br/>libml/input_pipeline.py:657-691"]
    end
    
    subgraph HelperFunctions["Helper Functions"]
        STATS["get_imagenet_r_class_stats()<br/>:694-717"]
        FILTER["class_filter()<br/>:599-612"]
        CREATE["create_datasets()<br/>:516-596"]
    end
    
    subgraph Outputs["Return Values"]
        RNG["Updated RNG"]
        TRAIN["train_ds_list<br/>List[tf.data.Dataset]<br/>10 training datasets"]
        EVAL["eval_ds_list<br/>List[tf.data.Dataset]<br/>10 evaluation datasets"]
        CSTATS["class_stats_list<br/>List[Tuple[int, int]]<br/>Train/test counts per task"]
        CMASK["class_mask_list<br/>List[np.ndarray]<br/>Class indices per task"]
    end
    
    FUNC --> STATS
    FUNC --> FILTER
    FUNC --> CREATE
    
    STATS --> CSTATS
    FILTER --> TRAIN
    FILTER --> EVAL
    CREATE --> TRAIN
    CREATE --> EVAL
    
    FUNC --> RNG
    FUNC --> TRAIN
    FUNC --> EVAL
    FUNC --> CSTATS
    FUNC --> CMASK
```

**`create_split_imagenet_r(config, rng)`**: The primary function that generates all 10 tasks for the Split ImageNet-R benchmark.

Key implementation steps at [libml/input_pipeline.py:657-691]():

1. **Get class statistics**: Calls `get_imagenet_r_class_stats()` to determine the number of training and test examples per task
2. **Initialize lists**: Creates empty lists for datasets and metadata
3. **Iterate through tasks**: For each task (0-9):
   - Computes allowed class indices: `task_id * 20` to `(task_id + 1) * 20`
   - Retrieves original ImageNet class IDs from `IR_LABEL_LIST_NP`
   - Creates filter function using `class_filter` to keep only allowed classes
   - Calls `create_datasets()` with the filter to generate task-specific datasets
4. **Return results**: Returns updated RNG, dataset lists, statistics, and class masks

**`get_imagenet_r_class_stats(config)`**: Computes the number of training and test examples for each task by counting label occurrences in the raw dataset.

Implementation at [libml/input_pipeline.py:694-717]():

```python
def get_stats(split_name):
    stats = []
    ds = dataset_builder.as_dataset(split=split_name)
    label_list = []
    for batch in ds:
        label_list.append(int(batch["label"]))
    label_set = collections.Counter(label_list)
    sorted_keys = sorted(label_set.keys())
    count_map = [label_set[sorted_keys[i]] for i in range(200)]
    for i in range(num_tasks):
        stats.append(sum(count_map[i * 20:(i + 1) * 20]))
    return stats
```

**`class_filter(x, allowed_labels)`**: TensorFlow filter function that keeps only examples whose labels match the allowed set for the current task.

Implementation at [libml/input_pipeline.py:599-612]():

```python
def class_filter(x, allowed_labels):
    label = x["label"]
    isallowed = tf.equal(allowed_labels, tf.cast(label, allowed_labels.dtype))
    reduced = tf.reduce_sum(tf.cast(isallowed, tf.float32))
    return tf.greater(reduced, tf.constant(0.))
```

**Sources**: [libml/input_pipeline.py:599-612](), [libml/input_pipeline.py:657-717]()

### Evaluation Variant

The `create_split_imagenet_r_eval()` function at [libml/input_pipeline.py:720-757]() provides an alternative split strategy:

- Uses `test[:64%]` for training and `test[64%:80%]` for validation
- Otherwise identical to the standard `create_split_imagenet_r()`
- Activated by setting `config.imr_eval = True`

**Sources**: [libml/input_pipeline.py:720-757]()

## Design Rationale

### Why Split ImageNet-R is Challenging

```mermaid
graph TB
    subgraph Properties["Benchmark Properties"]
        STYLE["Diverse Artistic Styles<br/>Paintings, sketches, sculptures"]
        INTRA["High Intra-class Diversity<br/>Same object, many renditions"]
        INTER["Moderate Inter-class Diversity<br/>Different objects, similar styles"]
    end
    
    subgraph Challenges["Challenges for Methods"]
        REPLAY["Rehearsal-based Methods<br/>Need large buffers to<br/>capture diversity"]
        PRETRAIN["Pre-trained Models<br/>Must adapt to<br/>non-photographic styles"]
        FORGET["Catastrophic Forgetting<br/>Style diversity makes<br/>interference more likely"]
    end
    
    subgraph Solution["L2P/DualPrompt Advantages"]
        PROMPT["Prompt-based Learning<br/>No rehearsal buffer needed"]
        FROZEN["Frozen Backbone<br/>Preserves pre-trained<br/>knowledge"]
        SELECT["Dynamic Selection<br/>Task-specific prompts<br/>reduce interference"]
    end
    
    STYLE --> REPLAY
    INTRA --> REPLAY
    STYLE --> PRETRAIN
    INTER --> FORGET
    
    REPLAY -.->|"Addressed by"| PROMPT
    PRETRAIN -.->|"Addressed by"| FROZEN
    FORGET -.->|"Addressed by"| SELECT
```

### Key Differentiators

1. **Intra-class Diversity**: Each class (e.g., "dog") appears in multiple artistic styles. A small rehearsal buffer cannot adequately represent this diversity, making rehearsal-based methods struggle unless they use impractically large buffers.

2. **Pre-trained Model Fairness**: Standard ImageNet-based continual learning benchmarks have train/test overlap when using ImageNet pre-trained models. ImageNet-R uses artistic renditions of ImageNet classes, avoiding direct overlap while still allowing transfer learning.

3. **Realistic Complexity**: The diverse visual styles mimic real-world scenarios where the same semantic concepts appear in different contexts (e.g., photographs vs. technical drawings vs. artistic representations).

4. **Scale**: With 200 classes divided into 10 tasks, Split ImageNet-R provides substantial scale compared to CIFAR-100's 100 classes, making it more challenging and representative of real applications.

**Sources**: [README.md:23-29]()

## Usage in Configuration

Split ImageNet-R is typically used with DualPrompt configurations. The key configuration parameters:

```python
config.dataset = "imagenet_r"
config.continual.num_tasks = 10
config.continual.num_classes_per_task = 20
```

Example from DualPrompt ImageNet-R configuration:
- Dataset: `imagenet_r`
- Input size: 224x224 (resized from original)
- Number of tasks: 10
- Classes per task: 20
- Total classes: 200

The dataset is loaded by calling `create_split_imagenet_r()` in the main training loop, which returns all 10 task datasets that are then processed sequentially.

**Sources**: [README.md:69-74](), [libml/input_pipeline.py:657-691]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [models/vit.py](models/vit.py)
- [train_continual.py](train_continual.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the L2P/DualPrompt system architecture, describing how the major components interact to enable continual learning experiments. This page focuses on the high-level organization of modules, execution flow, and component interactions.

For detailed information about specific subsystems, see:
- Model architecture details: [Model Architecture](#4.1)
- Training loop internals: [Training Pipeline](#4.2)
- Dataset processing: [Data Pipeline](#4.3)
- Evaluation mechanisms: [Evaluation System](#4.4)

## System Overview

The L2P/DualPrompt codebase is organized into five primary layers that separate concerns and enable modular experimentation:

1. **Execution Layer**: Entry point and orchestration ([main.py]())
2. **Configuration Layer**: Experiment parameters ([configs/]() directory)
3. **Data Layer**: Dataset loading and preprocessing ([libml/input_pipeline.py]())
4. **Model Layer**: Vision Transformer with prompting mechanisms ([models/]() directory)
5. **Training Layer**: Continual learning loop and optimization ([train_continual.py]())

### System Component Architecture

```mermaid
graph TB
    subgraph "Execution Layer"
        MAIN[main.py]
    end
    
    subgraph "Configuration Layer"
        CFG_L2P["configs/cifar100_l2p.py<br/>configs/five_datasets_l2p.py<br/>configs/core50_l2p.py"]
        CFG_DUAL["configs/imr_dualprompt.py<br/>configs/cifar100_dualprompt.py"]
    end
    
    subgraph "Data Layer"
        INPUT_PIPE["libml/input_pipeline.py"]
        FUNCS["create_split_imagenet_r()<br/>create_continual_datasets()<br/>create_5datasets()<br/>create_core50()<br/>create_gaussian_cifar100()"]
        AUG["libml/augment_ops.py<br/>AutoAugment, Mixup, CutMix"]
    end
    
    subgraph "Model Layer"
        VIT_MOD["models/vit.py"]
        VIT_CLS["VisionTransformer<br/>Encoder<br/>Encoder1DBlock"]
        PROMPT_MOD["models/prompt.py"]
        PROMPT_CLS["Prompt<br/>expand_to_batch()<br/>prepend_prompt()"]
        PREFIX_MOD["models/prefix_attention.py"]
        PREFIX_CLS["MultiHeadDotProductAttention"]
        RESNET_MOD["models/resnet_v1.py"]
    end
    
    subgraph "Training Layer"
        TRAIN_CONT["train_continual.py"]
        TRAIN_FUNCS["train_and_evaluate()<br/>train_and_evaluate_per_task()<br/>train_step()<br/>eval_step()"]
        TRAIN_STATE["TrainState<br/>create_train_state()<br/>create_optimizer()"]
        REPLAY["libml/continual_buffer.py<br/>ReplayBuffer"]
    end
    
    subgraph "Utilities Layer"
        UTILS_VIT["libml/utils_vit.py<br/>load_pretrained()"]
        UTILS["libml/utils.py<br/>load_and_custom_init_checkpoint()"]
        LOSSES["libml/losses.py<br/>softmax_cross_entropy_loss()"]
    end
    
    MAIN --> CFG_L2P
    MAIN --> CFG_DUAL
    MAIN --> TRAIN_CONT
    
    CFG_L2P --> TRAIN_CONT
    CFG_DUAL --> TRAIN_CONT
    
    TRAIN_CONT --> INPUT_PIPE
    INPUT_PIPE --> FUNCS
    FUNCS --> AUG
    
    TRAIN_CONT --> VIT_MOD
    VIT_MOD --> VIT_CLS
    VIT_CLS --> PROMPT_MOD
    VIT_CLS --> PREFIX_MOD
    PROMPT_MOD --> PROMPT_CLS
    PREFIX_MOD --> PREFIX_CLS
    
    TRAIN_CONT --> TRAIN_FUNCS
    TRAIN_FUNCS --> TRAIN_STATE
    TRAIN_FUNCS --> REPLAY
    
    TRAIN_CONT --> UTILS_VIT
    TRAIN_CONT --> UTILS
    TRAIN_FUNCS --> LOSSES
    
    VIT_MOD -.alternative.-> RESNET_MOD
```

**Sources:** [README.md:1-114](), [main.py](), [train_continual.py:1-1004](), [models/vit.py:1-704]()

## Core Components

### Component Responsibilities

| Component | Primary Module(s) | Key Classes/Functions | Responsibility |
|-----------|-------------------|----------------------|----------------|
| **Entry Point** | `main.py` | `main()` | Parse configuration, initialize system, invoke training |
| **Configuration** | `configs/*.py` | `get_config()` | Define experiment parameters for L2P/DualPrompt |
| **Data Pipeline** | `libml/input_pipeline.py` | `create_split_imagenet_r()`, `create_continual_datasets()` | Load datasets, create task splits, preprocess |
| **Model** | `models/vit.py` | `VisionTransformer`, `Encoder`, `create_model()` | Vision Transformer with prompt integration |
| **Prompting** | `models/prompt.py` | `Prompt` | E-Prompt pool with key-based selection |
| **Prefix Tuning** | `models/prefix_attention.py` | `MultiHeadDotProductAttention` | G-Prompt via prefix tuning |
| **Training Orchestration** | `train_continual.py` | `train_and_evaluate()`, `train_and_evaluate_per_task()` | Task-sequential continual learning loop |
| **Training Step** | `train_continual.py` | `train_step()`, `TrainState` | Single gradient update, optimizer management |
| **Evaluation** | `train_continual.py` | `eval_step()`, `evaluate_tasks_till_now()` | Compute accuracy and forgetting metrics |
| **Replay Buffer** | `libml/continual_buffer.py` | `ReplayBuffer` | Optional experience replay for rehearsal-based methods |
| **Checkpoint Utils** | `libml/utils_vit.py` | `load_pretrained()` | Load pretrained ViT weights, adapt parameters |

**Sources:** [train_continual.py:1-1004](), [models/vit.py:1-704](), [libml/input_pipeline.py]()

## Execution Flow

The system follows a configuration-driven execution model where experiments are defined declaratively in config files and executed through a standardized pipeline.

### End-to-End Execution Sequence

```mermaid
sequenceDiagram
    participant User
    participant main.py
    participant Config as configs/get_config()
    participant create_train_state
    participant utils_vit as libml/utils_vit.py
    participant input_pipeline as libml/input_pipeline.py
    participant train_and_evaluate as train_continual.py
    participant TaskLoop as train_and_evaluate_per_task
    participant TrainStep as train_step()
    participant EvalStep as evaluate_tasks_till_now()
    
    User->>main.py: python main.py --my_config configs/cifar100_l2p.py
    main.py->>Config: Load configuration
    Config-->>main.py: ConfigDict
    
    main.py->>input_pipeline: get_train_eval_components(config, rng)
    input_pipeline-->>main.py: train_ds_list, eval_ds_list,<br/>class_stats_list, class_mask_list
    
    main.py->>create_train_state: create_train_state(config, rng, input_shape)
    create_train_state->>models/vit: create_model(config.model_name, config)
    models/vit-->>create_train_state: VisionTransformer, model_config
    create_train_state->>create_train_state: Initialize parameters
    create_train_state->>create_optimizer: create_optimizer(config, params)
    create_optimizer-->>create_train_state: optimizer
    create_train_state-->>main.py: model, TrainState
    
    main.py->>utils_vit: load_pretrained(init_checkpoint, params)
    utils_vit-->>main.py: Adapted parameters
    
    main.py->>train_and_evaluate: train_and_evaluate(config, workdir)
    
    loop For each task_id in range(num_tasks)
        train_and_evaluate->>TaskLoop: train_and_evaluate_per_task(task_id, ...)
        
        loop For each training step
            TaskLoop->>TrainStep: train_step(model, state, batch, ...)
            TrainStep->>TrainStep: Forward pass with prompts
            TrainStep->>TrainStep: Compute loss + gradients
            TrainStep->>TrainStep: Apply gradient update
            TrainStep-->>TaskLoop: Updated state, metrics
        end
        
        TaskLoop->>EvalStep: evaluate_tasks_till_now(cur_task_id, ...)
        
        loop For each task 0 to cur_task_id
            EvalStep->>eval_step: eval_step(model, state, batch, task_id)
            eval_step-->>EvalStep: EvalMetrics
        end
        
        EvalStep-->>TaskLoop: eval_metrics_list
        TaskLoop->>TaskLoop: Compute forgetting, learning_acc
        TaskLoop->>workdir: Save checkpoint
        TaskLoop-->>train_and_evaluate: Updated state
    end
    
    train_and_evaluate-->>main.py: Final results
```

**Sources:** [main.py](), [train_continual.py:923-1004](), [train_continual.py:107-147](), [train_continual.py:498-871]()

### Initialization Phase

The system initialization occurs in the following order:

1. **Configuration Loading**: [main.py]() loads experiment configuration from `configs/*.py`
2. **Dataset Preparation**: [libml/input_pipeline.py]() creates task-split datasets via functions like `create_split_imagenet_r()` [train_continual.py:873-921]()
3. **Model Creation**: `create_train_state()` [train_continual.py:107-147]() instantiates the model via `vit.create_model()` [models/vit.py:650-694]()
4. **Parameter Initialization**: Model parameters initialized from pretrained checkpoint via `load_pretrained()` [libml/utils_vit.py]()
5. **Optimizer Setup**: `create_optimizer()` [train_continual.py:57-105]() creates optimizer with optional parameter freezing

**Sources:** [train_continual.py:107-147](), [train_continual.py:873-921](), [models/vit.py:650-694]()

### Training Phase

The training phase is organized as a nested loop structure:

```mermaid
graph TD
    START["train_and_evaluate()"] --> TASK_LOOP["Task Loop<br/>for task_id in range(num_tasks)"]
    
    TASK_LOOP --> INIT_TASK["Initialize task:<br/>- Create optimizer (if reinit_optimizer)<br/>- Transfer prompt params (if shared_prompt_pool)<br/>- Setup replay buffer indices"]
    
    INIT_TASK --> STEP_LOOP["Step Loop<br/>for step in range(num_train_steps)"]
    
    STEP_LOOP --> GET_BATCH["Get training batch:<br/>next(train_iter)"]
    
    GET_BATCH --> REPLAY_CHECK{Replay enabled?}
    REPLAY_CHECK -->|Yes| ADD_TO_BUFFER["replay_buffer.add_example()"]
    REPLAY_CHECK -->|No| TRAIN_FORWARD
    ADD_TO_BUFFER --> MIX_CHECK{task_id > 0?}
    MIX_CHECK -->|Yes| MIX_REPLAY["replay_buffer.get_random_batch()<br/>Concatenate with current batch"]
    MIX_CHECK -->|No| TRAIN_FORWARD
    MIX_REPLAY --> TRAIN_FORWARD
    
    TRAIN_FORWARD["train_step():<br/>- Forward pass with prompts<br/>- Compute loss (mask non-current classes)<br/>- Backward pass<br/>- Update parameters"]
    
    TRAIN_FORWARD --> EVAL_CHECK{Eval interval?}
    EVAL_CHECK -->|Yes| EVAL_ALL["evaluate_tasks_till_now():<br/>Evaluate all tasks 0 to cur_task_id"]
    EVAL_CHECK -->|No| STEP_LOOP
    
    EVAL_ALL --> METRICS["Compute metrics:<br/>- avg_acc<br/>- forgetting<br/>- learning_acc"]
    
    METRICS --> CKPT["Save checkpoint"]
    CKPT --> STEP_LOOP
    
    STEP_LOOP --> TASK_COMPLETE{Last step?}
    TASK_COMPLETE -->|Yes| TASK_LOOP
    TASK_COMPLETE -->|No| STEP_LOOP
    
    TASK_LOOP --> END{All tasks done?}
    END -->|No| TASK_LOOP
    END -->|Yes| FINISH["Return final state"]
```

**Sources:** [train_continual.py:498-871](), [train_continual.py:166-336](), [train_continual.py:420-496]()

## Data Flow Architecture

Data flows through the system in a pipeline architecture, with transformations applied at each stage.

### Data Pipeline Stages

```mermaid
graph LR
    subgraph "Raw Data Sources"
        DS_IMR["ImageNet-R<br/>(TFDS)"]
        DS_C100["CIFAR-100<br/>(TFDS)"]
        DS_CORE["CORe50<br/>(Custom)"]
        DS_5D["5-Datasets<br/>(CIFAR10, MNIST, etc.)"]
    end
    
    subgraph "Task Split Creation"
        SPLIT_IMR["create_split_imagenet_r()<br/>10 tasks × 20 classes"]
        SPLIT_C100["create_continual_datasets()<br/>10 tasks × 10 classes"]
        SPLIT_CORE["create_core50()<br/>Task-based splits"]
        SPLIT_5D["create_5datasets()<br/>5 tasks × 1 dataset"]
    end
    
    subgraph "Preprocessing"
        RESIZE["Resize + Normalize"]
        BATCH["Batch + Prefetch"]
    end
    
    subgraph "Augmentation"
        AUG["augment_ops.py:<br/>AutoAugment, Mixup,<br/>CutMix, RandAugment"]
    end
    
    subgraph "Training Consumption"
        TRAIN_ITER["train_iter = iter(train_ds)"]
        BATCH_FETCH["next(train_iter)"]
    end
    
    subgraph "Optional Replay"
        REPLAY_ADD["replay_buffer.add_example()"]
        REPLAY_GET["replay_buffer.get_random_batch()"]
        CONCAT["Concatenate current + replay"]
    end
    
    subgraph "Model Input"
        PMAP["jax.pmap()<br/>Distribute to devices"]
        FORWARD["train_step() forward pass"]
    end
    
    DS_IMR --> SPLIT_IMR
    DS_C100 --> SPLIT_C100
    DS_CORE --> SPLIT_CORE
    DS_5D --> SPLIT_5D
    
    SPLIT_IMR --> RESIZE
    SPLIT_C100 --> RESIZE
    SPLIT_CORE --> RESIZE
    SPLIT_5D --> RESIZE
    
    RESIZE --> BATCH
    BATCH --> AUG
    AUG --> TRAIN_ITER
    TRAIN_ITER --> BATCH_FETCH
    
    BATCH_FETCH --> REPLAY_ADD
    REPLAY_ADD --> REPLAY_GET
    REPLAY_GET --> CONCAT
    CONCAT --> PMAP
    
    BATCH_FETCH -.no replay.-> PMAP
    
    PMAP --> FORWARD
```

**Sources:** [libml/input_pipeline.py](), [train_continual.py:586-765]()

### Task Split Functions

The data pipeline provides specialized functions for creating continual learning task splits:

| Function | Dataset | Task Structure | Key Parameters |
|----------|---------|----------------|----------------|
| `create_split_imagenet_r()` | ImageNet-R | 10 tasks × 20 classes | `num_tasks`, `num_classes_per_task` |
| `create_continual_datasets()` | CIFAR-100 | 10 tasks × 10 classes | `task_id`, class ordering |
| `create_5datasets()` | Mixed | 5 tasks × 1 dataset | Sequential datasets |
| `create_core50()` | CORe50 | 10 tasks (domain-based) | Domain splits |
| `create_gaussian_cifar100()` | CIFAR-100 | Overlapping class distributions | `gaussian_variance` |

**Sources:** [libml/input_pipeline.py](), [train_continual.py:873-921]()

## Model Integration Architecture

The model layer integrates Vision Transformer with prompting mechanisms through a modular design.

### Model Component Integration

```mermaid
graph TB
    subgraph "Model Creation"
        CREATE["vit.create_model(name, config)"]
        FACTORY["MODEL_CONFIGS registry"]
    end
    
    subgraph "VisionTransformer Module"
        VIT["VisionTransformer.__call__()"]
        PATCH["Conv embedding<br/>(patches.size kernel)"]
        CLS_TOKEN["Add cls token<br/>(if use_cls_token)"]
    end
    
    subgraph "G-Prompt (Prefix Tuning)"
        PREFIX_INIT["Initialize prefix params<br/>(n_layers, 2, length, n_heads, emb_size)"]
        PREFIX_EXPAND["expand_to_batch()<br/>Replicate for batch"]
    end
    
    subgraph "E-Prompt (Prompt Pool)"
        PROMPT_MODULE["Prompt.__call__()"]
        POOL["prompt pool<br/>(pool_size, length, hidden_size)"]
        KEYS["prompt keys<br/>(pool_size, embedding_key_dim)"]
        SELECT["Compute similarity<br/>Select top_k prompts"]
    end
    
    subgraph "Encoder"
        ENC["Encoder.__call__()"]
        POS_EMB["AddPositionEmbs"]
        
        subgraph "Layer Loop"
            LAYER_LOOP["for lyr in range(num_layers)"]
            CHECK_G{lyr in<br/>g_prompt_layer_idx?}
            CHECK_E{lyr in<br/>e_prompt_layer_idx?}
            ENC_BLOCK["Encoder1DBlock"]
        end
    end
    
    subgraph "Attention with Prompts"
        ATTN["MultiHeadDotProductAttention"]
        PREFIX_INJECT["Concatenate prefix to K, V"]
        PROMPT_PREPEND["Prepend prompt to input tokens"]
    end
    
    subgraph "Classification"
        EXTRACT["Extract cls token or GAP"]
        HEAD["Dense layer (num_classes)"]
        LOGITS["Return logits"]
    end
    
    CREATE --> FACTORY
    FACTORY --> VIT
    VIT --> PATCH
    PATCH --> PREFIX_INIT
    PATCH --> PROMPT_MODULE
    
    PREFIX_INIT --> PREFIX_EXPAND
    
    PROMPT_MODULE --> POOL
    PROMPT_MODULE --> KEYS
    POOL --> SELECT
    KEYS --> SELECT
    SELECT --> PROMPT_MODULE
    
    PATCH --> CLS_TOKEN
    CLS_TOKEN --> ENC
    ENC --> POS_EMB
    POS_EMB --> LAYER_LOOP
    
    LAYER_LOOP --> CHECK_G
    CHECK_G -->|Yes| PREFIX_EXPAND
    CHECK_G -->|No| CHECK_E
    PREFIX_EXPAND --> CHECK_E
    
    CHECK_E -->|Yes| PROMPT_MODULE
    CHECK_E -->|No| ENC_BLOCK
    PROMPT_MODULE --> ENC_BLOCK
    
    ENC_BLOCK --> ATTN
    ATTN --> PREFIX_INJECT
    ATTN --> PROMPT_PREPEND
    PREFIX_INJECT --> ATTN
    PROMPT_PREPEND --> ENC_BLOCK
    
    ENC_BLOCK --> LAYER_LOOP
    LAYER_LOOP --> EXTRACT
    EXTRACT --> HEAD
    HEAD --> LOGITS
```

**Sources:** [models/vit.py:259-479](), [models/vit.py:162-257](), [models/prompt.py](), [models/prefix_attention.py]()

### Parameter Management

The system maintains different parameter groups with different optimization strategies:

| Parameter Group | Location | Trainable | Weight Decay | Notes |
|----------------|----------|-----------|--------------|-------|
| **ViT Encoder** | `VisionTransformer/Transformer/encoderblock_*` | No (frozen) | N/A | Pretrained weights kept fixed |
| **Patch Embedding** | `VisionTransformer/embedding` | No (frozen) | N/A | Fixed from pretrained model |
| **G-Prompt (Prefix)** | `VisionTransformer/prefix` | Yes | Optional (configurable) | Task-invariant prompts |
| **E-Prompt Pool** | `VisionTransformer/prompt_pool/prompt` | Yes | Optional (configurable) | Task-specific prompt pool |
| **E-Prompt Keys** | `VisionTransformer/prompt_pool/key` | Yes | Optional (configurable) | Keys for prompt selection |
| **Classification Head** | `VisionTransformer/head` | Yes | Yes | Output layer for logits |
| **Position Embeddings** | `VisionTransformer/Transformer/posembed_input/pos_embedding` | No (frozen) | N/A | Loaded from pretrained, may be rescaled |

The `freeze_part` configuration [train_continual.py:85-104]() controls which parameters receive zero gradients, while `optim_wd_ignore` [train_continual.py:68-77]() specifies parameters excluded from weight decay.

**Sources:** [train_continual.py:57-105](), [train_continual.py:166-336](), [models/vit.py:298-479]()

## State Management

The system uses `TrainState` [train_continual.py:50-55]() as the primary container for all training state:

```python
@flax.struct.dataclass
class TrainState:
  step: int                    # Global training step counter
  optimizer: flax.optim.Optimizer  # Contains parameters and optimizer state
  model_state: Any             # BatchNorm statistics (if any)
```

### State Lifecycle

1. **Creation**: `create_train_state()` [train_continual.py:107-147]() initializes parameters and optimizer
2. **Checkpoint Loading**: `load_pretrained()` adapts pretrained ViT parameters [libml/utils_vit.py]()
3. **Task Transition**: Optimizer may be reinitialized via `create_optimizer()` [train_continual.py:536-549]()
4. **Prompt Transfer**: Previous task's prompts copied to new slots [train_continual.py:551-584]()
5. **Replication**: `flax_utils.replicate()` distributes state across devices [train_continual.py:662]()
6. **Update**: `train_step()` returns new state with updated parameters [train_continual.py:324-328]()
7. **Unreplication**: `flax_utils.unreplicate()` collects state for checkpointing [train_continual.py:865-867]()

**Sources:** [train_continual.py:50-55](), [train_continual.py:107-147](), [train_continual.py:498-871]()

## Key Design Patterns

### Configuration-Driven Design

All experiment parameters are specified in configuration files that return a `ConfigDict`:

- **L2P Configs**: `cifar100_l2p.py`, `five_datasets_l2p.py`, `core50_l2p.py`
- **DualPrompt Configs**: `imr_dualprompt.py`, `cifar100_dualprompt.py`

The config controls model architecture, training hyperparameters, prompt parameters, and continual learning settings. See [Configuration Guide](#7) for details.

### Functional Training Loop

Training uses pure functions with JAX transformations:

- `train_step()` [train_continual.py:166-336]() is a pure function wrapped with `jax.pmap()` [train_continual.py:664-682]()
- `eval_step()` [train_continual.py:338-418]() evaluates without side effects
- State updates are explicit through return values, not in-place mutations

### Modular Prompting Architecture

Prompts are injected at specific layers defined by configuration:

- **G-Prompt**: `g_prompt_layer_idx` specifies which layers receive shared prefixes [models/vit.py:212-223]()
- **E-Prompt**: `e_prompt_layer_idx` specifies which layers receive pool-selected prompts [models/vit.py:224-244]()
- Each mechanism can use either prefix-tuning (in attention) or prepending (to input tokens)

**Sources:** [models/vit.py:186-257](), [train_continual.py:664-682]()

---

# Page: Model Architecture

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [models/prefix_attention.py](models/prefix_attention.py)
- [models/prompt.py](models/prompt.py)
- [models/vit.py](models/vit.py)

</details>



This page provides a comprehensive overview of the Vision Transformer (ViT) model architecture with prompt and prefix-tuning mechanisms used in the L2P and DualPrompt methods. It explains how images are processed through the transformer, how G-Prompts and E-Prompts are integrated into specific layers, and how the final classification is performed.

For detailed implementation specifics of individual components, see [Vision Transformer Module](#5.1), [Prompt Module](#5.2), and [Prefix Attention](#5.3). For information on how the model is trained in the continual learning setting, see [Training Pipeline](#4.2).

## Architecture Overview

The model architecture consists of a standard Vision Transformer backbone enhanced with two types of learnable prompts:

1. **G-Prompt (Global/Shared Prompt)**: Task-invariant prompts inserted via prefix-tuning in the attention mechanism
2. **E-Prompt (Expert Prompt)**: Task-specific prompts dynamically selected from a pool and inserted into the input sequence or via prefix-tuning

The base Vision Transformer encoder remains **frozen** during continual learning, with only the prompt parameters being trained. This parameter-efficient approach enables continual learning without catastrophic forgetting.

**Model Architecture Data Flow**

```mermaid
flowchart TD
    Input["Input Image<br/>[B, H, W, C]"]
    
    Patch["Patch Embedding<br/>Conv(kernel=patch_size)<br/>[B, num_patches, hidden_size]"]
    
    CLS["Add CLS Token<br/>[B, 1+num_patches, hidden_size]"]
    
    PromptSelect["E-Prompt Selection<br/>models/prompt.py::Prompt"]
    
    PrefixInit["G-Prompt Initialization<br/>models/vit.py:318-344"]
    
    Encoder["Transformer Encoder<br/>models/vit.py::Encoder<br/>12 Encoder1DBlock layers"]
    
    Block1["Layer 0:<br/>Encoder1DBlock"]
    Block2["Layer 1-10:<br/>Encoder1DBlock"]
    Block3["Layer 11:<br/>Encoder1DBlock"]
    
    Attn["MultiHeadDotProductAttention<br/>with Prefix<br/>models/prefix_attention.py"]
    
    Classifier["Classification Head<br/>Extract CLS token or pool<br/>Dense layer → logits"]
    
    Output["Output<br/>Class logits [B, num_classes]"]
    
    Input --> Patch
    Patch --> CLS
    CLS --> PromptSelect
    CLS --> PrefixInit
    
    PromptSelect -.->|"E-Prompt<br/>(if enabled)"| Encoder
    PrefixInit -.->|"G-Prompt<br/>(if enabled)"| Encoder
    
    Encoder --> Block1
    Block1 --> Block2
    Block2 --> Block3
    
    Block1 --> Attn
    Block2 --> Attn
    Block3 --> Attn
    
    Block3 --> Classifier
    Classifier --> Output
```

**Sources:** [models/vit.py:259-479](), [models/prompt.py:109-272](), [models/prefix_attention.py:41-201]()

## Core Components

### VisionTransformer Class

The main model class `VisionTransformer` in [models/vit.py:259-479]() orchestrates all components:

| Attribute | Type | Purpose |
|-----------|------|---------|
| `num_classes` | int | Number of output classes for classification |
| `patches` | ConfigDict | Patch size configuration (e.g., 16×16) |
| `transformer` | ConfigDict | Encoder parameters (num_layers, num_heads, mlp_dim) |
| `hidden_size` | int | Embedding dimension (e.g., 768 for ViT-B/16) |
| `prompt_params` | dict | E-Prompt configuration (pool size, length, selection) |
| `prefix_params` | dict | G-Prompt configuration (length, layer indices) |
| `classifier` | str | Classification strategy: 'token', 'gap', 'prompt', 'token+prompt' |
| `use_cls_token` | bool | Whether to prepend a CLS token |
| `norm_pre_logits` | bool | Whether to L2-normalize features before classification |
| `temperature` | float | Temperature scaling for logits |

**Sources:** [models/vit.py:259-297]()

### Model Variants

The repository supports multiple ViT variants configured via [models/vit.py:492-648]():

| Variant | Hidden Size | Num Heads | Num Layers | MLP Dim | Patch Size |
|---------|-------------|-----------|------------|---------|------------|
| ViT-B/16 | 768 | 12 | 12 | 3072 | 16×16 |
| ViT-B/32 | 768 | 12 | 12 | 3072 | 32×32 |
| ViT-L/16 | 1024 | 16 | 24 | 4096 | 16×16 |
| ViT-L/32 | 1024 | 16 | 24 | 4096 | 32×32 |
| ViT-S/16 | 384 | 6 | 12 | 1536 | 16×16 |

**Sources:** [models/vit.py:512-648]()

## Image Processing and Embedding

### Patch Embedding

Input images are divided into non-overlapping patches and linearly embedded using a convolutional layer [models/vit.py:310-316]():

```
Input: [batch_size, height, width, channels]
Conv2D (kernel_size=patch_size, stride=patch_size)
Output: [batch_size, num_patches, hidden_size]
```

For a 224×224 image with 16×16 patches:
- `num_patches = (224/16) × (224/16) = 14 × 14 = 196`

The embedding is implemented as:
```python
x = nn.Conv(
    features=self.hidden_size,
    kernel_size=self.patches.size,
    strides=self.patches.size,
    padding='VALID',
    name='embedding')(x)
```

### CLS Token

A learnable CLS token is prepended to the sequence [models/vit.py:424-427]():

```python
cls = self.param('cls', nn.initializers.zeros, (1, 1, hidden_size))
cls = jnp.tile(cls, [batch_size, 1, 1])
x = jnp.concatenate([cls, x], axis=1)
```

After adding the CLS token, the sequence shape becomes `[batch_size, 1 + num_patches, hidden_size]`.

**Sources:** [models/vit.py:306-427]()

## G-Prompt Integration (Prefix-Tuning)

G-Prompts (Global Prompts) are task-invariant prompts inserted into attention layers via prefix-tuning. They are implemented as learnable key-value pairs that are prepended to the attention computation.

### G-Prompt Initialization

G-Prompts are initialized in [models/vit.py:318-344]() based on `prefix_params`:

```python
if self.prefix_params:
    n_layers = self.transformer.num_layers
    n_heads = self.transformer.num_heads
    g_prompt_length = self.prefix_params['g_prompt_length']
    g_prompt_layer_idx = self.prefix_params['g_prompt_layer_idx']
    embedding_size = self.hidden_size // n_heads
    
    if self.prefix_params['same_key_value']:
        # Share same parameters for key and value
        prefix = self.param('prefix', nn.initializers.uniform(),
                          (n_layers, 1, g_prompt_length, n_heads, embedding_size))
        prefix = jnp.tile(prefix, (1, 2, 1, 1, 1))
    else:
        # Separate parameters for key and value
        prefix = self.param('prefix', nn.initializers.uniform(),
                          (n_layers, 2, g_prompt_length, n_heads, embedding_size))
```

**Parameter Shape Explanation:**
- `n_layers`: Number of transformer layers (e.g., 12)
- `2`: Key and value (or 1 if `same_key_value=True`)
- `g_prompt_length`: Length of prefix sequence (e.g., 5)
- `n_heads`: Number of attention heads (e.g., 12)
- `embedding_size`: Dimension per head (`hidden_size / n_heads`)

For ViT-B/16 with `g_prompt_length=5`:
- Shape: `[12, 2, 5, 12, 64]` (total ~92K parameters)

### Prefix Injection in Attention

G-Prompts are injected into specific layers defined by `g_prompt_layer_idx` [models/vit.py:212-221]():

```python
if (self.prefix is not None) and (lyr in self.g_prompt_layer_idx):
    if self.use_prefix_tune_for_g_prompt:
        prefix_layer = self.prefix[lyr]
        # Batch it: [2, length, n_heads, embed_size] → [batch, 2, length, n_heads, embed_size]
        prefix_layer = prompt.expand_to_batch(prefix_layer, batch_size=x.shape[0], axis=1)
```

The prefix is then passed to the attention mechanism [models/prefix_attention.py:132-136]():

```python
if self.prefix is not None:
    key_prefix = self.prefix[0]      # [batch, length, n_heads, head_dim]
    value_prefix = self.prefix[1]    # [batch, length, n_heads, head_dim]
    key = jnp.concatenate([key_prefix, key], axis=-3)     # Prepend to sequence dimension
    value = jnp.concatenate([value_prefix, value], axis=-3)
```

**G-Prompt Architecture Diagram**

```mermaid
flowchart LR
    subgraph "Attention Layer (with G-Prompt)"
        Q["Query<br/>[B, L, H, D]"]
        K["Key<br/>[B, L, H, D]"]
        V["Value<br/>[B, L, H, D]"]
        
        GK["G-Prompt Key<br/>[B, P, H, D]"]
        GV["G-Prompt Value<br/>[B, P, H, D]"]
        
        KC["Concatenated Key<br/>[B, P+L, H, D]"]
        VC["Concatenated Value<br/>[B, P+L, H, D]"]
        
        Attn["Dot Product<br/>Attention"]
        
        Out["Output<br/>[B, L, H, D]"]
    end
    
    GK --> KC
    K --> KC
    GV --> VC
    V --> VC
    
    Q --> Attn
    KC --> Attn
    VC --> Attn
    Attn --> Out
```

**Legend:**
- `B`: Batch size
- `L`: Sequence length (original)
- `P`: Prefix length (G-Prompt length)
- `H`: Number of heads
- `D`: Dimension per head

**Sources:** [models/vit.py:318-344](), [models/vit.py:212-221](), [models/prefix_attention.py:132-136]()

## E-Prompt Integration (Prompt Pool)

E-Prompts (Expert Prompts) are task-specific prompts dynamically selected from a learnable pool. The selection is based on similarity between input features and prompt keys.

### E-Prompt Selection Mechanism

The `Prompt` module [models/prompt.py:109-272]() implements the prompt pool and selection:

**E-Prompt Selection Flow**

```mermaid
flowchart TD
    Input["Input Embeddings<br/>[B, L, H]"]
    
    Key["Compute Embedding Key<br/>mean/max/mean_max/cls"]
    
    Norm1["L2 Normalize<br/>Input Key"]
    Norm2["L2 Normalize<br/>Prompt Keys"]
    
    Pool["Prompt Pool<br/>[pool_size, length, hidden]<br/>or [pool_size, length, heads, dim]"]
    Keys["Prompt Keys<br/>[pool_size, hidden]"]
    
    Sim["Compute Similarity<br/>matmul(prompt_keys, input_keys)"]
    
    TopK["Select Top-K<br/>Get indices of top_k prompts"]
    
    Batch["Batch Selection<br/>Extract selected prompts"]
    
    Reshape["Reshape for Multi-layer<br/>[num_layers, B, K*L, H]"]
    
    Output["Selected Prompts<br/>Ready for injection"]
    
    Input --> Key
    Key --> Norm1
    Pool --> Keys
    Keys --> Norm2
    
    Norm1 --> Sim
    Norm2 --> Sim
    Sim --> TopK
    
    TopK --> Batch
    Pool --> Batch
    Batch --> Reshape
    Reshape --> Output
```

**Sources:** [models/prompt.py:152-241]()

### E-Prompt Configuration

Key parameters in `prompt_pool` configuration:

| Parameter | Purpose | Typical Value |
|-----------|---------|---------------|
| `pool_size` | Number of prompts in pool | 10-100 |
| `length` | Length of each prompt | 5-20 |
| `top_k` | Number of prompts to select | 1-5 |
| `embedding_key` | Feature extraction method | 'mean', 'max', 'cls' |
| `prompt_key` | Use separate learnable keys | True/False |
| `batchwise_prompt` | Use same prompts for batch | True/False |

**E-Prompt Parameter Shapes:**

For prefix-style E-Prompt [models/prompt.py:164-171]():
```python
# Shape: [num_layers, 2, pool_size, length, num_heads, head_dim]
prompt = self.param("prompt", self.prompt_init,
                   (self.num_layers, 2, self.pool_size, self.length,
                    self.num_heads, embed_dim // self.num_heads))
```

For traditional E-Prompt [models/prompt.py:173-175]():
```python
# Shape: [num_layers, pool_size, length, embed_dim]
prompt = self.param("prompt", self.prompt_init,
                   (self.num_layers, self.pool_size, self.length, embed_dim))
```

### Similarity-Based Selection

The selection mechanism [models/prompt.py:178-210]() computes similarity scores:

1. **Extract embedding key** from input:
   - `mean`: Average over sequence dimension
   - `max`: Max over sequence dimension  
   - `mean_max`: Weighted combination
   - `cls`: Use CLS token features

2. **L2 normalize** both input keys and prompt keys [models/prompt.py:31-35]()

3. **Compute similarity** via matrix multiplication [models/prompt.py:207-209]()

4. **Select top-k** prompts with highest similarity [models/prompt.py:210]()

5. **Batch and reshape** selected prompts [models/prompt.py:226-240]()

### Pull Constraint Loss

To encourage selected prompts to better match input features, a pull constraint loss is computed [models/prompt.py:246-250]():

```python
x_embed_norm = x_embed_norm[:, jnp.newaxis, :]  # [B, 1, H]
sim_pull = batched_key_norm * x_embed_norm       # Element-wise product
reduce_sim = jnp.sum(sim_pull) / x_embed.shape[0]  # Average similarity
```

This loss term encourages the selected prompt keys to align with input features.

**Sources:** [models/prompt.py:109-272]()

## Encoder Structure

The `Encoder` class [models/vit.py:162-257]() consists of multiple `Encoder1DBlock` layers that process the input sequence.

### Encoder1DBlock

Each encoder block [models/vit.py:107-160]() implements the standard transformer architecture:

```
Input [B, L, H]
  ↓
LayerNorm
  ↓
MultiHeadAttention (with optional prefix)
  ↓
Dropout + Residual
  ↓
LayerNorm
  ↓
MLP (2-layer with GELU)
  ↓
Dropout + Residual
  ↓
Output [B, L, H]
```

**Encoder1DBlock Implementation Details:**

| Component | Implementation |
|-----------|---------------|
| Attention | `MultiHeadDotProductAttention` with optional `prefix_layer` |
| MLP | 2-layer with expansion factor ~4 (e.g., 768 → 3072 → 768) |
| Activation | GELU |
| Normalization | LayerNorm (pre-norm architecture) |
| Dropout | Applied after attention and MLP |

### Layer-wise Prompt Injection

The encoder iterates through layers and injects prompts at specified indices [models/vit.py:209-253]():

**Prompt Injection Logic**

```mermaid
flowchart TD
    Start["For layer in 0..num_layers-1"]
    
    CheckG{"Is layer in<br/>g_prompt_layer_idx?"}
    
    AddG["Add G-Prompt<br/>(prefix_layer)"]
    
    CheckE{"Is layer in<br/>e_prompt_layer_idx?"}
    
    AddE["Add E-Prompt<br/>(prepend or prefix)"]
    
    Block["Encoder1DBlock<br/>Process with attention"]
    
    Next["Next layer"]
    
    Start --> CheckG
    CheckG -->|Yes| AddG
    CheckG -->|No| CheckE
    AddG --> CheckE
    CheckE -->|Yes| AddE
    CheckE -->|No| Block
    AddE --> Block
    Block --> Next
    Next --> Start
```

**Typical Layer Configuration:**

For DualPrompt on ImageNet-R:
- G-Prompt layers: `[0, 1, 2, 3, 4]` (first 5 layers)
- E-Prompt layers: `[0, 1, 2, 3, 4]` (first 5 layers, same as G-Prompt)

For L2P on CIFAR-100:
- E-Prompt layers: `[0, 1, 2, 3, 4]` (first 5 layers)
- No G-Prompt

This allows different prompting strategies per layer and method.

**Sources:** [models/vit.py:162-257](), [models/vit.py:107-160]()

## Classification Head

After encoding, the model extracts features for classification based on the `classifier` parameter [models/vit.py:440-460]().

### Classification Strategies

| Strategy | Description | Implementation |
|----------|-------------|----------------|
| `'token'` | Use CLS token | Extract token at position 0 (or after prompts) |
| `'gap'` | Global average pooling | Average all tokens |
| `'prompt'` | Use prompt tokens | Average all prompt tokens |
| `'token+prompt'` | Use both | Average CLS + prompt tokens |

**Feature Extraction Logic** [models/vit.py:440-460]():

```python
if self.use_cls_token and self.classifier == 'token':
    if self.prompt_params:
        x = x[:, total_prompt_len]  # Skip prompts, get CLS token
    else:
        x = x[:, 0]  # First token is CLS
elif self.classifier == 'gap':
    x = jnp.mean(x, axis=list(range(1, x.ndim - 1)))
elif self.classifier == 'prompt':
    x = x[:, 0:total_prompt_len]
    x = jnp.mean(x, axis=1)  # Average prompt tokens
elif self.classifier == 'token+prompt':
    x = x[:, 0:total_prompt_len + 1]
    x = jnp.mean(x, axis=1)
```

### Normalization and Temperature Scaling

Before classification [models/vit.py:468-477]():

1. **Optional L2 normalization** (`norm_pre_logits=True`):
   ```python
   x_norm = jnp.linalg.norm(x, ord=2, axis=-1, keepdims=True)
   x = x / (x_norm + eps)
   ```

2. **Linear projection** to class logits:
   ```python
   x = nn.Dense(features=self.num_classes, name='head')(x)
   ```

3. **Temperature scaling**:
   ```python
   x = x / self.temperature
   ```

Temperature scaling is important for continual learning as it affects the sharpness of the probability distribution.

**Sources:** [models/vit.py:440-479]()

## Model Creation and Configuration

### Model Factory Functions

Two factory functions create model instances [models/vit.py:650-704]():

1. **`create_model(name, config)`**: Creates a model with prompts/prefixes based on experiment configuration
2. **`create_original_vit(name)`**: Creates a standard ViT without prompts

**Configuration Mapping to Model Parameters** [models/vit.py:650-693]():

```python
def create_model(name, config):
    model_config = MODEL_CONFIGS[name]  # Base ViT configuration
    
    # Add E-Prompt configuration
    if config.get('use_e_prompt'):
        prompt_params = {
            'e_prompt_layer_idx': config.get('e_prompt_layer_idx'),
            'use_prefix_tune_for_e_prompt': config.get('use_prefix_tune_for_e_prompt'),
            'same_key_value': config.get('same_key_value_for_pool'),
        }
        if config.prompt_pool:
            prompt_params['prompt_pool'] = config.prompt_pool_param
        model_config['prompt_params'] = prompt_params
    
    # Add G-Prompt configuration
    if config.get('use_g_prompt'):
        prefix_params = {
            'g_prompt_length': config.g_prompt_length,
            'g_prompt_layer_idx': config.g_prompt_layer_idx,
            'same_key_value': config.get('same_key_value_for_shared'),
            'use_prefix_tune_for_g_prompt': config.get('use_prefix_tune_for_g_prompt'),
        }
        model_config['prefix_params'] = prefix_params
    
    return functools.partial(VisionTransformer, **model_config), model_config
```

### Example Configurations

**L2P Configuration (E-Prompt only):**
```python
config.use_e_prompt = True
config.e_prompt_layer_idx = [0, 1, 2, 3, 4]
config.use_prefix_tune_for_e_prompt = True
config.prompt_pool = True
config.prompt_pool_param.pool_size = 10
config.prompt_pool_param.length = 5
config.prompt_pool_param.top_k = 5
```

**DualPrompt Configuration (G-Prompt + E-Prompt):**
```python
config.use_g_prompt = True
config.g_prompt_length = 5
config.g_prompt_layer_idx = [0, 1, 2, 3, 4]
config.use_prefix_tune_for_g_prompt = True

config.use_e_prompt = True
config.e_prompt_layer_idx = [0, 1, 2, 3, 4]
config.use_prefix_tune_for_e_prompt = True
config.prompt_pool = True
config.prompt_pool_param.pool_size = 10
config.prompt_pool_param.length = 20
config.prompt_pool_param.top_k = 5
```

**Sources:** [models/vit.py:650-704]()

## Complete Model Data Flow

**End-to-End Model Processing**

```mermaid
flowchart TD
    Input["Image Input<br/>[B, 224, 224, 3]"]
    
    Embed["Patch Embedding<br/>models/vit.py:310-316<br/>[B, 196, 768]"]
    
    CLS["Add CLS Token<br/>models/vit.py:424-427<br/>[B, 197, 768]"]
    
    GInit["G-Prompt Init<br/>models/vit.py:318-344<br/>[12, 2, 5, 12, 64]"]
    
    EInit["E-Prompt Selection<br/>models/prompt.py:152-241"]
    
    EmbedKey["Extract Key<br/>(mean/max/cls)"]
    ESim["Compute Similarity"]
    ETopK["Select Top-K"]
    
    Enc["Encoder Loop<br/>models/vit.py:209-253<br/>12 layers"]
    
    L0["Layer 0"]
    L1["Layer 1-10"]
    L11["Layer 11"]
    
    AttG["Attention with G-Prompt<br/>models/prefix_attention.py:132-136"]
    AttE["Attention with E-Prompt<br/>prepended or prefix"]
    
    MLP["MLP Block<br/>models/vit.py:72-104"]
    
    Extract["Extract Features<br/>models/vit.py:440-460<br/>CLS token or pooling"]
    
    Norm["Optional L2 Norm<br/>models/vit.py:468-471"]
    
    Head["Classification Head<br/>Dense(num_classes)<br/>models/vit.py:472-476"]
    
    Temp["Temperature Scaling<br/>models/vit.py:477"]
    
    Output["Logits<br/>[B, num_classes]"]
    
    Input --> Embed
    Embed --> CLS
    
    CLS --> GInit
    CLS --> EInit
    
    EInit --> EmbedKey
    EmbedKey --> ESim
    ESim --> ETopK
    
    GInit --> Enc
    ETopK --> Enc
    CLS --> Enc
    
    Enc --> L0
    L0 --> L1
    L1 --> L11
    
    L0 --> AttG
    L0 --> AttE
    AttG --> MLP
    AttE --> MLP
    
    L11 --> Extract
    Extract --> Norm
    Norm --> Head
    Head --> Temp
    Temp --> Output
```

**Sources:** [models/vit.py:298-479](), [models/prompt.py:109-272](), [models/prefix_attention.py:82-201]()

## Parameter Efficiency

The prompting approach is highly parameter-efficient compared to fine-tuning the entire ViT:

**Parameter Comparison Table:**

| Component | ViT-B/16 Base | G-Prompt (L=5, 5 layers) | E-Prompt (Pool=10, L=5, K=5) | Total Trainable |
|-----------|---------------|--------------------------|------------------------------|-----------------|
| Frozen Encoder | 86M | - | - | - |
| G-Prompt (prefix) | - | ~92K | - | ~92K |
| E-Prompt Pool | - | - | ~192K | ~192K |
| Classification Head | - | ~768K | ~768K | ~768K |
| **Total** | **86M** | **~860K** | **~960K** | **~960K (~1.1%)** |

The prompting methods train only ~1% of the total parameters while maintaining or improving performance on continual learning tasks.

**Sources:** [models/vit.py:318-344](), [models/prompt.py:164-175]()

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [train_continual.py](train_continual.py)

</details>



This page explains the continual learning training pipeline, including how tasks are processed sequentially, how the optimizer and model state are managed, gradient flow through frozen and trainable parameters, and the integration of evaluation and checkpointing. For details on model architecture, see [Model Architecture](#4.1). For data pipeline specifics, see [Data Pipeline](#4.3). For evaluation metrics, see [Evaluation System](#4.4).

## Overview

The training pipeline orchestrates continual learning by sequentially processing tasks, each containing a subset of classes. The pipeline maintains a `TrainState` that encapsulates the optimizer and model parameters, updates only the trainable parameters (prompts) while keeping the pre-trained Vision Transformer frozen, and periodically evaluates on all tasks seen so far to measure forgetting and learning accuracy.

The main entry point is `train_and_evaluate()` in [train_continual.py:923-1004](), which iterates through tasks and delegates to `train_and_evaluate_per_task()` for each individual task.

**Sources:** [train_continual.py:1-1004](), [README.md:1-114]()

## Training Pipeline Architecture

```mermaid
flowchart TD
    main["train_and_evaluate()<br/>[train_continual.py:923]"]
    setup["get_train_eval_components()<br/>Setup datasets & class masks"]
    create["create_train_state()<br/>Initialize model & optimizer"]
    load["load_and_custom_init_checkpoint()<br/>Load pretrained ViT"]
    
    loop["Task Loop<br/>for task_id in range(num_tasks)"]
    per_task["train_and_evaluate_per_task()<br/>[train_continual.py:498]"]
    
    reinit["Reinitialize Optimizer<br/>if config.reinit_optimizer"]
    transfer["Transfer Prompt Parameters<br/>shared_prompt_pool logic"]
    
    train_loop["Training Loop<br/>for step in range(num_train_steps)"]
    train_step_fn["p_train_step()<br/>pmap(train_step)"]
    eval_fn["evaluate_tasks_till_now()<br/>[train_continual.py:420]"]
    ckpt["Save Checkpoint<br/>ckpt.save()"]
    
    main --> setup
    setup --> create
    create --> load
    load --> loop
    
    loop --> per_task
    per_task --> reinit
    reinit --> transfer
    transfer --> train_loop
    
    train_loop --> train_step_fn
    train_loop --> eval_fn
    train_loop --> ckpt
    
    per_task --> loop
```

**Training Pipeline Flow Diagram**

This diagram shows the hierarchical structure of the training pipeline. The top-level `train_and_evaluate()` function sets up datasets and model state, then iterates through tasks. For each task, `train_and_evaluate_per_task()` optionally reinitializes the optimizer, transfers learned prompt parameters, and runs the training loop with periodic evaluation and checkpointing.

**Sources:** [train_continual.py:923-1004](), [train_continual.py:498-871]()

## TrainState Management

The training state is encapsulated in the `TrainState` dataclass, which is a flax struct containing three fields:

```python
@flax.struct.dataclass
class TrainState:
  step: int                    # Current global training step
  optimizer: flax.optim.Optimizer  # Optimizer with parameters
  model_state: Any             # Model state (e.g., batch norm stats)
```

The `TrainState` is created by `create_train_state()` [train_continual.py:107-146]() and persists across training steps. The optimizer contains the model parameters in `optimizer.target`, while `model_state` holds any stateful components like batch normalization statistics.

### TrainState Lifecycle

| Stage | Function | Description |
|-------|----------|-------------|
| Initialization | `create_train_state()` | Creates model, initializes parameters, creates optimizer |
| Loading | `load_and_custom_init_checkpoint()` | Loads pretrained ViT weights into state |
| Replication | `flax_utils.replicate()` | Replicates state across devices for data parallelism |
| Per-Task Reset | `create_optimizer()` | Optionally reinitializes optimizer for each task |
| Update | `train_step()` | Updates optimizer and model_state during training |
| Unreplication | `flax_utils.unreplicate()` | Converts replicated state back to single copy |
| Checkpointing | `ckpt.save()` | Saves unreplicated state to disk |

**Sources:** [train_continual.py:50-55](), [train_continual.py:107-146](), [train_continual.py:662](), [train_continual.py:867]()

## Task Sequencing

Tasks are processed sequentially in a loop [train_continual.py:987-1003](). Each task contains a disjoint set of classes, and the model must learn new classes without forgetting previously learned ones.

```mermaid
sequenceDiagram
    participant main as train_and_evaluate()
    participant per_task as train_and_evaluate_per_task()
    participant train_step as train_step()
    participant eval as evaluate_tasks_till_now()
    
    loop For each task_id
        main->>per_task: task_id, state, datasets
        
        opt per_task: Reinit Optimizer
            per_task->>per_task: create_optimizer()
        end
        
        opt per_task: Transfer Prompts
            per_task->>per_task: Copy previous task prompts
        end
        
        loop Training Steps
            per_task->>train_step: batch, state, learning_rate_fn
            train_step-->>per_task: updated state, metrics
            
            opt Every eval_every_steps
                per_task->>eval: state, eval_ds_list
                eval-->>per_task: accuracy on all tasks [0..task_id]
            end
        end
        
        per_task-->>main: final state for this task
    end
```

**Task Sequencing Diagram**

### Task-Specific Configurations

For each task, the pipeline maintains:
- **Training dataset**: `train_ds_list[task_id]` - contains examples for current task's classes
- **Evaluation dataset**: `eval_ds_list[task_id]` - test set for current task
- **Class mask**: `class_mask_list[task_id]` - indices of classes belonging to this task
- **Class statistics**: `class_stats_list[task_id]` - number of training/test examples

These are set up by `get_train_eval_components()` [train_continual.py:873-921]() and passed to each task's training loop.

**Sources:** [train_continual.py:987-1003](), [train_continual.py:873-921](), [train_continual.py:498-503]()

## Optimizer Creation and Management

The `create_optimizer()` function [train_continual.py:57-104]() creates optimizers with selective parameter freezing capabilities:

```mermaid
flowchart TD
    start["create_optimizer()"]
    check_optim{"config.optim?"}
    
    adam["Adam/AdamW<br/>with weight decay"]
    sgd["SGD with Momentum<br/>+ Nesterov"]
    
    check_wd{"config.optim_wd_ignore?"}
    multi_wd["MultiOptimizer<br/>Zero WD for specified params"]
    single_wd["Single optimizer<br/>with WD"]
    
    check_freeze{"config.freeze_part?"}
    multi_freeze["MultiOptimizer<br/>Zero LR for frozen params"]
    single_opt["Single optimizer"]
    
    result["Return optimizer"]
    
    start --> check_optim
    check_optim -->|adam/adamw| adam
    check_optim -->|sgd| sgd
    
    adam --> check_wd
    check_wd -->|Yes| multi_wd
    check_wd -->|No| check_freeze
    
    multi_wd --> result
    
    check_freeze -->|Yes| multi_freeze
    check_freeze -->|No| single_opt
    
    single_wd --> result
    single_opt --> result
    multi_freeze --> result
```

**Optimizer Creation Decision Tree**

### Parameter Freezing Mechanisms

The codebase implements parameter freezing through two mechanisms:

1. **Weight Decay Exclusion** [train_continual.py:68-77](): Parameters matching patterns in `config.optim_wd_ignore` (e.g., prompt parameters) receive zero weight decay using `MultiOptimizer`.

2. **Learning Rate Freezing** [train_continual.py:85-103](): Parameters matching patterns in `config.freeze_part` (e.g., Vision Transformer backbone) receive zero learning rate, effectively freezing them.

Example optimizer configuration:
```python
# Freeze ViT backbone, train only prompts
config.freeze_part = ["Transformer"]  # Freezes all Transformer parameters
config.optim_wd_ignore = ["prompt"]   # No weight decay on prompts
```

### Optimizer Reinitialization

When `config.reinit_optimizer` is True, the optimizer is recreated at the start of each task [train_continual.py:537-548]() to clear accumulated gradient statistics (Adam's momentum buffers). This prevents information leakage from previous tasks.

**Sources:** [train_continual.py:57-104](), [train_continual.py:537-548]()

## Training Step Components

The `train_step()` function [train_continual.py:166-335]() implements a single training iteration:

```mermaid
flowchart TD
    start["train_step()"]
    lr["Compute Learning Rate<br/>learning_rate_fn(step)"]
    
    loss_fn["loss_fn(params)"]
    forward["Forward Pass<br/>model.apply()"]
    
    cls_feat{"original_vit_model?"}
    extract["Extract cls features<br/>for prompt selection"]
    skip_extract["cls_features = None"]
    
    mask{"use_prompt_mask?"}
    create_mask["Create prompt_mask<br/>for current task"]
    no_mask["prompt_mask = None"]
    
    res["Get model output<br/>logits, new_model_state"]
    
    train_mask{"train_mask?"}
    apply_mask["Mask non-current classes<br/>logits[not_mask] = -inf"]
    no_train_mask["Use logits as-is"]
    
    compute_loss["Compute CE Loss"]
    wd{"weight_decay > 0?"}
    add_wd["Add L2 penalty"]
    
    pull{"pull_constraint?"}
    add_pull["Add similarity penalty"]
    
    grad["Compute Gradients<br/>jax.value_and_grad()"]
    pmean["Average across devices<br/>jax.lax.pmean()"]
    
    clip{"grad_clip_max_norm?"}
    do_clip["Clip gradients"]
    no_clip["Use raw gradients"]
    
    freeze{"freeze?"}
    apply_freeze["Apply with LR=0 for frozen"]
    apply_normal["Apply gradient normally"]
    
    update["optimizer.apply_gradient()"]
    new_state["Return new TrainState"]
    
    start --> lr
    lr --> loss_fn
    loss_fn --> cls_feat
    
    cls_feat -->|Yes| extract
    cls_feat -->|No| skip_extract
    
    extract --> forward
    skip_extract --> forward
    
    forward --> mask
    mask -->|Yes| create_mask
    mask -->|No| no_mask
    
    create_mask --> res
    no_mask --> res
    
    res --> train_mask
    train_mask -->|Yes| apply_mask
    train_mask -->|No| no_train_mask
    
    apply_mask --> compute_loss
    no_train_mask --> compute_loss
    
    compute_loss --> wd
    wd -->|Yes| add_wd
    wd -->|No| pull
    add_wd --> pull
    
    pull -->|Yes| add_pull
    pull -->|No| grad
    add_pull --> grad
    
    grad --> pmean
    pmean --> clip
    
    clip -->|Yes| do_clip
    clip -->|No| freeze
    do_clip --> freeze
    
    freeze -->|Yes| apply_freeze
    freeze -->|No| apply_normal
    
    apply_freeze --> update
    apply_normal --> update
    
    update --> new_state
```

**Training Step Flow Diagram**

### Key Training Step Operations

| Operation | Lines | Purpose |
|-----------|-------|---------|
| CLS feature extraction | [train_continual.py:250-258]() | Uses original ViT to compute cls token features for prompt selection |
| Prompt masking | [train_continual.py:237-247]() | Restricts prompt selection to current task's prompts during training |
| Class masking | [train_continual.py:272-283]() | Masks logits of non-current classes to prevent interference |
| L2 regularization | [train_continual.py:287-292]() | Adds weight decay penalty to loss |
| Pull constraint | [train_continual.py:294-295]() | Optional similarity penalty for prompt diversity |
| Gradient clipping | [train_continual.py:311-313]() | Clips gradients by norm for stability |
| Multi-device averaging | [train_continual.py:306]() | Averages gradients across devices using `pmean` |

**Sources:** [train_continual.py:166-335]()

## Gradient Flow and Parameter Freezing

The parameter freezing strategy ensures only prompts are trained while the ViT backbone remains frozen:

```mermaid
graph TD
    subgraph "Model Parameters"
        vit_params["ViT Transformer<br/>params['Transformer']<br/>FROZEN"]
        prompt_pool["Prompt Pool<br/>params['prompt_pool']['prompt']<br/>TRAINABLE"]
        prompt_key["Prompt Keys<br/>params['prompt_pool']['key']<br/>TRAINABLE"]
        prefix["Prefix Parameters<br/>params['prefix_*']<br/>TRAINABLE (if used)"]
        head["Classification Head<br/>params['head']<br/>TRAINABLE"]
    end
    
    subgraph "Optimizer Strategy"
        multi_opt["MultiOptimizer"]
        p_normal["Normal Path<br/>LR = config.learning_rate"]
        p_freeze["Frozen Path<br/>LR = 0"]
    end
    
    subgraph "Gradient Application"
        grad["Computed Gradients"]
        apply["apply_gradient()"]
        new_params["Updated Parameters"]
    end
    
    vit_params -.->|freeze_part=['Transformer']| p_freeze
    prompt_pool --> p_normal
    prompt_key --> p_normal
    prefix --> p_normal
    head --> p_normal
    
    p_freeze --> multi_opt
    p_normal --> multi_opt
    
    grad --> apply
    multi_opt --> apply
    apply --> new_params
    
    new_params -.->|No change| vit_params
    new_params -->|Updated| prompt_pool
    new_params -->|Updated| prompt_key
    new_params -->|Updated| prefix
    new_params -->|Updated| head
```

**Parameter Freezing and Gradient Flow Diagram**

### Implementation Details

The freezing mechanism works as follows:

1. **Configuration**: `config.freeze_part = ["Transformer"]` specifies path patterns to freeze [train_continual.py:88-103]()

2. **MultiOptimizer Setup**: Creates two optimizer instances - one with normal learning rate, one with zero learning rate [train_continual.py:90-102]()

3. **Parameter Traversal**: Uses `flax.optim.ModelParamTraversal` to partition parameters by path matching [train_continual.py:90-93]()

4. **Gradient Application**: During `apply_gradient()`, frozen parameters receive updates scaled by zero learning rate [train_continual.py:314-323]()

This approach allows gradients to flow through frozen parameters during backpropagation (needed for prompt training) while preventing their values from changing.

**Sources:** [train_continual.py:85-103](), [train_continual.py:314-323]()

## Learning Rate Scheduling

The learning rate schedule is computed by `utils.get_learning_rate()` and passed as `learning_rate_fn` to the training step [train_continual.py:640-648]():

```mermaid
flowchart LR
    base["Base LR<br/>config.learning_rate × batch_size / 256"]
    
    warmup["Warmup Phase<br/>Linear increase<br/>0 → base_lr"]
    main["Main Schedule<br/>config.learning_rate_schedule"]
    
    cosine["Cosine Decay"]
    constant["Constant LR"]
    steps["Step Decay"]
    
    min_lr["Min LR<br/>config.min_learning_rate"]
    
    base --> warmup
    warmup --> main
    main --> cosine
    main --> constant
    main --> steps
    
    cosine --> min_lr
    steps --> min_lr
```

**Learning Rate Schedule Flow**

The learning rate is scaled by batch size [train_continual.py:639]() following the linear scaling rule: when batch size doubles, learning rate should double to maintain equivalent training dynamics.

Key scheduling parameters:
- `config.learning_rate`: Base learning rate for batch size 256
- `config.warmup_epochs`: Number of warmup epochs
- `config.learning_rate_schedule`: Schedule type (cosine, constant, steps)
- `config.min_learning_rate`: Minimum learning rate after decay

**Sources:** [train_continual.py:638-648]()

## Per-Task Training Loop

The main training loop in `train_and_evaluate_per_task()` [train_continual.py:703-866]() processes training steps and evaluation:

```mermaid
flowchart TD
    setup["Setup: Learning rate, batch size,<br/>num_train_steps calculation"]
    replicate["Replicate state across devices<br/>flax_utils.replicate()"]
    pmap["Create pmapped train_step<br/>jax.pmap(train_step)"]
    
    loop_start["for step in range(num_train_steps)"]
    
    get_batch["Get next batch<br/>next(train_iter)"]
    
    replay{"replay_buffer<br/>and task_id > 0?"}
    add_replay["Add to buffer<br/>Sample from buffer<br/>Concatenate batches"]
    use_current["Use current batch only"]
    
    train["p_train_step(state, batch)"]
    update_metrics["Update train_metrics"]
    
    eval_check{"step % eval_every_steps?"}
    evaluate["evaluate_tasks_till_now()"]
    compute_forget["Compute forgetting metric"]
    write["Write metrics to TensorBoard"]
    
    ckpt_check{"step % checkpoint_every_steps?"}
    save["Save checkpoint"]
    
    next_step["Next step"]
    done["Return updated state"]
    
    setup --> replicate
    replicate --> pmap
    pmap --> loop_start
    
    loop_start --> get_batch
    get_batch --> replay
    
    replay -->|Yes| add_replay
    replay -->|No| use_current
    
    add_replay --> train
    use_current --> train
    
    train --> update_metrics
    update_metrics --> eval_check
    
    eval_check -->|Yes| evaluate
    eval_check -->|No| ckpt_check
    
    evaluate --> compute_forget
    compute_forget --> write
    write --> ckpt_check
    
    ckpt_check -->|Yes| save
    ckpt_check -->|No| next_step
    save --> next_step
    
    next_step --> loop_start
    loop_start -->|Complete| done
```

**Per-Task Training Loop Diagram**

### Training Loop Phases

The training loop [train_continual.py:703-866]() consists of two phases:

1. **Training Phase** [train_continual.py:711-712](): Trains on current task's data for `num_train_steps` steps
2. **Review Phase** [train_continual.py:712-731]() (optional): If `config.continual.review_trick` is enabled, trains additional steps on replay buffer

The number of training steps is calculated based on dataset size and epochs [train_continual.py:600-607]():
```python
num_train_steps = (num_examples * config.num_epochs) // global_batch_size
steps_per_epoch = num_train_steps // config.num_epochs
```

**Sources:** [train_continual.py:498-871](), [train_continual.py:600-614]()

## Evaluation During Training

The `evaluate_tasks_till_now()` function [train_continual.py:420-495]() evaluates the model on all tasks seen up to the current task:

```mermaid
flowchart LR
    start["evaluate_tasks_till_now(cur_task_id)"]
    
    loop["for task_id in 0..cur_task_id"]
    
    create_func["Create pmapped eval_step"]
    
    iter["Iterate over eval_ds[task_id]"]
    
    eval_step["eval_step(model, state, batch)"]
    
    task_inc{"task_inc?"}
    apply_class_mask["Apply class_mask<br/>to logits"]
    no_mask["Use all classes"]
    
    compute["Compute accuracy, loss"]
    merge["Merge metrics"]
    
    collect["Collect metrics for all tasks"]
    
    return["Return eval_metrics_list"]
    
    start --> loop
    loop --> create_func
    create_func --> iter
    iter --> eval_step
    
    eval_step --> task_inc
    task_inc -->|Yes| apply_class_mask
    task_inc -->|No| no_mask
    
    apply_class_mask --> compute
    no_mask --> compute
    compute --> merge
    merge --> iter
    
    iter -->|Next task| loop
    loop -->|All tasks done| collect
    collect --> return
```

**Evaluation Flow Diagram**

### Evaluation Modes

The evaluation system supports two modes controlled by `config.continual.eval_task_inc`:

| Mode | Description | Class Mask Applied |
|------|-------------|-------------------|
| **Class-Incremental** | Model must distinguish all seen classes | No - all seen classes active |
| **Task-Incremental** | Model knows which task it's evaluating | Yes - only current task's classes active |

Class-incremental is more challenging as the model must identify classes across all tasks without task identity information.

### Forgetting Metrics

After each task, the pipeline computes forgetting metrics [train_continual.py:847-857]():

```python
# Forgetting = average of (best_accuracy - current_accuracy) for previous tasks
forgetting = np.mean((np.max(acc_matrix, axis=1) - acc_matrix[:, task_id])[:task_id])

# Backward transfer = average accuracy change on previous tasks
backward = np.mean((acc_matrix[:, task_id] - diagonal)[:task_id])

# Learning accuracy = average diagonal accuracy (end-of-task accuracy)
learning_acc = np.mean(diagonal[:(task_id + 1)])
```

The `acc_matrix` [train_continual.py:957-958]() is a 2D matrix where `acc_matrix[i, j]` represents the accuracy on task `i` after training on task `j`.

**Sources:** [train_continual.py:420-495](), [train_continual.py:847-857]()

## Checkpoint Management

Checkpoints are managed using CLU's `MultihostCheckpoint` [train_continual.py:651-658]():

```mermaid
flowchart TD
    check_config{"save_last_ckpt_only?"}
    
    last_task{"Is last task?"}
    
    create["Create MultihostCheckpoint<br/>checkpoint_dir<br/>max_to_keep=2"]
    skip_create["Skip checkpoint creation"]
    
    restore["ckpt.restore_or_initialize(state)"]
    
    train["Training loop"]
    
    save_check{"step % checkpoint_every_steps<br/>or is_last_step?"}
    save["ckpt.save(unreplicate(state))"]
    continue["Continue training"]
    
    check_config -->|No| create
    check_config -->|Yes| last_task
    
    last_task -->|Yes| create
    last_task -->|No| skip_create
    
    create --> restore
    skip_create --> train
    restore --> train
    
    train --> save_check
    save_check -->|Yes| save
    save_check -->|No| continue
    
    save --> continue
    continue --> train
```

**Checkpoint Management Flow**

### Checkpoint Organization

Checkpoints are organized per-task in subdirectories:
```
workdir/
  checkpoints_task0/
    checkpoint_0
    checkpoint_1
  checkpoints_task1/
    checkpoint_0
    checkpoint_1
  ...
```

The checkpoint directory is created at [train_continual.py:651]():
```python
checkpoint_dir = os.path.join(workdir, f"checkpoints_task{task_id}")
```

When `config.save_last_ckpt_only` is True, checkpoints are only saved for the final task to reduce disk usage [train_continual.py:653-657]().

**Sources:** [train_continual.py:651-658](), [train_continual.py:859-865]()

## Replay Buffer Integration

When `config.continual.replay` is enabled, the pipeline integrates a replay buffer [train_continual.py:961-967]():

```mermaid
flowchart TD
    subgraph "Replay Buffer Operations"
        init["ReplayBuffer.__init__()<br/>Allocate memory"]
        gen["gen_batch_index()<br/>Pre-compute sampling indices"]
        add["add_example()<br/>Store current batch"]
        sample["get_random_batch()<br/>Sample from buffer"]
    end
    
    subgraph "Training Integration"
        task_check{"task_id > 0?"}
        get_current["Get current task batch"]
        add_to_buffer["Add to replay buffer"]
        
        sample_buffer["Sample from replay buffer"]
        concat["Concatenate batches<br/>np.concatenate()"]
        train["Train on combined batch"]
    end
    
    init --> gen
    gen --> task_check
    
    task_check -->|task_id == 0| get_current
    task_check -->|task_id > 0| get_current
    
    get_current --> add_to_buffer
    add_to_buffer --> add
    
    add_to_buffer --> sample_buffer
    sample_buffer --> sample
    sample --> concat
    
    get_current --> concat
    concat --> train
```

**Replay Buffer Integration Diagram**

### Replay Mechanisms

The replay buffer supports mixing current and past task data [train_continual.py:747-762]():

1. **Add to buffer**: Store current task examples during first `num_savable_steps` steps [train_continual.py:749-750]()
2. **Sample from buffer**: On subsequent tasks, sample random examples from buffer [train_continual.py:753-755]()
3. **Concatenate batches**: Combine current and replay batches along batch dimension [train_continual.py:757-762]()

The concatenated batch structure:
```python
batch["image"].shape  # (devices, 2*per_device_batch_size, H, W, C)
batch["label"].shape  # (devices, 2*per_device_batch_size, num_classes)
```

When `config.continual.replay_no_mask` is enabled, class masking is only applied to current task examples [train_continual.py:274-281](), allowing the model to train on all classes in replay examples.

**Sources:** [train_continual.py:696-699](), [train_continual.py:747-762](), [train_continual.py:274-281]()

## Prompt Parameter Transfer

For shared prompt pools, the pipeline transfers learned prompt parameters between tasks [train_continual.py:551-584]():

```mermaid
flowchart TD
    check_shared{"shared_prompt_pool?"}
    check_task{"task_id > 0?"}
    
    compute_indices["prev_start = (task_id-1) × top_k<br/>prev_end = task_id × top_k<br/>cur_start = prev_end<br/>cur_end = (task_id+1) × top_k"]
    
    check_overflow{"cur_end > pool_size?"}
    
    get_params["Get prompt_pool['prompt']<br/>from optimizer.target"]
    
    check_prefix{"use_prefix_tune_for_e_prompt?"}
    
    copy_prefix["prompt[:,:,cur_start:cur_end] =<br/>prompt[:,:,prev_start:prev_end]"]
    copy_normal["prompt[:,cur_start:cur_end] =<br/>prompt[:,prev_start:prev_end]"]
    
    replace["replace_prompt_pool()"]
    update_state["Update state with new params"]
    
    skip["Skip transfer"]
    continue["Continue to training"]
    
    check_shared -->|No| skip
    check_shared -->|Yes| check_task
    check_task -->|No| skip
    check_task -->|Yes| compute_indices
    
    compute_indices --> check_overflow
    check_overflow -->|Yes| skip
    check_overflow -->|No| get_params
    
    get_params --> check_prefix
    check_prefix -->|Yes| copy_prefix
    check_prefix -->|No| copy_normal
    
    copy_prefix --> replace
    copy_normal --> replace
    replace --> update_state
    
    skip --> continue
    update_state --> continue
```

**Prompt Parameter Transfer Diagram**

This mechanism initializes new prompts with weights from the previous task's prompts, providing a warm start for training. The same logic applies to prompt keys when `config.prompt_pool_param.shared_prompt_key` is enabled [train_continual.py:573-584]().

**Sources:** [train_continual.py:551-584]()

---

# Page: Data Pipeline

# Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [augment/augment_ops.py](augment/augment_ops.py)
- [libml/input_pipeline.py](libml/input_pipeline.py)

</details>



## Purpose and Scope

This document describes the data loading, preprocessing, and augmentation pipeline used throughout the L2P/DualPrompt codebase. The data pipeline is responsible for:

- Loading raw datasets from TensorFlow Datasets (TFDS)
- Creating continual learning benchmarks by splitting datasets into sequential tasks
- Applying dataset-specific preprocessing and normalization
- Performing data augmentation during training
- Generating batched iterators for training and evaluation

For information about how the data pipeline integrates with the training loop, see [Training Pipeline](#4.2). For details on supported datasets and their configurations, see [Benchmarks and Datasets](#6). For documentation of the preprocessing module itself, see [Input Pipeline Module](#5.5).

**Sources:** [libml/input_pipeline.py:1-985]()

## Overview

The data pipeline transforms raw datasets into batched tensors suitable for continual learning. The process follows this high-level flow:

```mermaid
flowchart TD
    CONFIG["ConfigDict<br/>(dataset, augmentation, batch size)"]
    BUILDER["TFDS DatasetBuilder"]
    SPLIT["Task Split Creation<br/>create_split_imagenet_r()<br/>create_continual_datasets()<br/>create_5datasets()<br/>create_core50()<br/>create_gaussian_cifar100()"]
    PREPROCESS["Per-Example Preprocessing<br/>Resize, Decode, Normalize"]
    AUGMENT["Data Augmentation<br/>Color Jitter, Cutout, Random Erasing"]
    BATCH_AUG["Batch Augmentation<br/>Mixup, CutMix"]
    ITERATOR["Training/Evaluation Iterator"]
    
    CONFIG --> BUILDER
    CONFIG --> SPLIT
    BUILDER --> SPLIT
    SPLIT --> PREPROCESS
    PREPROCESS --> AUGMENT
    AUGMENT --> BATCH_AUG
    BATCH_AUG --> ITERATOR
    
    style SPLIT fill:#f9f9f9
    style PREPROCESS fill:#f9f9f9
    style BATCH_AUG fill:#f9f9f9
```

**Sources:** [libml/input_pipeline.py:516-597](), Diagram 4 from high-level architecture

## Core Components

### Dataset Loading and TFDS Integration

The pipeline uses TensorFlow Datasets (TFDS) as the primary data source. The `get_dataset_fns()` function returns dataset-specific builders, split instructions, and preprocessing functions.

```mermaid
flowchart LR
    subgraph "Dataset Sources"
        CIFAR["CIFAR-10/100<br/>tfds.builder()"]
        IMR["ImageNet-R<br/>tfds.builder()"]
        MNIST["MNIST variants<br/>tfds.builder()"]
        CORE50["CORe50<br/>tfds.builder_from_directory()"]
        NOTMNIST["notMNIST<br/>tfds.builder_from_directory()"]
    end
    
    subgraph "get_dataset_fns()"
        SELECT["Dataset Type Selection"]
        PREP_FN["Preprocessing Functions<br/>preprocess_fn<br/>eval_preprocess_fn"]
        BATCH_FN["Batch Preprocessing<br/>batch_preprocess_fn"]
    end
    
    CIFAR --> SELECT
    IMR --> SELECT
    MNIST --> SELECT
    CORE50 --> SELECT
    NOTMNIST --> SELECT
    
    SELECT --> PREP_FN
    SELECT --> BATCH_FN
    
    style SELECT fill:#f9f9f9
```

Key datasets and their loading mechanisms:

| Dataset | TFDS Builder | Split Strategy | Special Handling |
|---------|-------------|----------------|------------------|
| CIFAR-10/100 | `tfds.builder("cifar10"/"cifar100")` | Standard train/test | Per-class filtering |
| ImageNet-R | `tfds.builder("imagenet_r:0.2.0")` | test[:80%]/test[80%:] | Label remapping |
| CORe50 | `tfds.builder_from_directory()` | Custom sessions | Shared test set |
| notMNIST | `tfds.builder_from_directory()` | train[:80%]/train[80%:] | Grayscale to RGB |
| SVHN | `tfds.builder("svhn_cropped")` | Standard train/test | Same preprocessing as CIFAR |

**Sources:** [libml/input_pipeline.py:78-514]()

### Preprocessing Pipeline

Preprocessing is applied per-example and consists of decoding, resizing, and normalization. The pipeline adapts based on dataset type and configuration.

```mermaid
flowchart TD
    RAW["Raw Example<br/>{image: encoded_jpeg, label: int}"]
    DECODE["Decode JPEG<br/>tf.io.decode_jpeg()"]
    RESIZE["Resize/Crop"]
    NORM["Normalization"]
    OUTPUT["Preprocessed Tensor<br/>{image: float32, label: int}"]
    
    RAW --> DECODE
    DECODE --> RESIZE
    RESIZE --> NORM
    NORM --> OUTPUT
    
    subgraph "Normalization Options"
        NORM01["[0,1] Normalization<br/>config.norm_01=True"]
        MEANSTD["Mean/Std Normalization<br/>ImageNet: (0.485,0.456,0.406)<br/>CIFAR: (0.4914,0.4822,0.4465)"]
    end
    
    NORM --> NORM01
    NORM --> MEANSTD
```

The preprocessing logic branches based on input size and dataset:

- **Small images (32x32)**: CIFAR-10/100, MNIST variants use `preprocess.train_cifar_preprocess()` [libml/input_pipeline.py:290]()
- **Medium images (128x128)**: CORe50 uses custom preprocessing [libml/input_pipeline.py:183-208]()
- **Large images (224x224+)**: ImageNet variants use `preprocess.train_preprocess()` with configurable crop size [libml/input_pipeline.py:110-159]()

**Sources:** [libml/input_pipeline.py:78-514]()

### Data Augmentation System

The augmentation system has two levels: per-example augmentations and per-batch augmentations.

#### Per-Example Augmentation

Applied when `config.augment`, `config.random_erasing`, or `config.colorjitter` are specified:

```mermaid
flowchart LR
    IMAGE["Preprocessed Image"]
    
    subgraph "Optional Augmentations"
        COLOR["Color Jitter<br/>augment_ops.color_map_fn()"]
        CUTOUT["Cutout<br/>augment_ops.cutout()"]
        RANDERAS["Random Erasing<br/>augment_ops.random_erasing()"]
    end
    
    OUTPUT["Augmented Image"]
    
    IMAGE --> COLOR
    COLOR --> CUTOUT
    CUTOUT --> RANDERAS
    RANDERAS --> OUTPUT
```

**Color Jitter** [augment/augment_ops.py:34-52](): Applies brightness, contrast, saturation, and hue perturbations with configurable strength.

**Cutout** [augment/augment_ops.py:254-291](): Masks out a random rectangular region with a fixed value (128), controlled by `scale` parameter.

**Random Erasing** [augment/augment_ops.py:215-252](): Similar to Cutout but uses Gaussian noise instead of a fixed value, with configurable area and aspect ratio.

**Sources:** [libml/input_pipeline.py:88-91](), [libml/input_pipeline.py:113-128](), [augment/augment_ops.py:34-252]()

#### Per-Batch Augmentation

Applied when `config.mix` is specified, operating on entire batches after initial batching:

```mermaid
flowchart LR
    BATCH["Batched Images<br/>[B, H, W, 3]"]
    
    subgraph "Mix Augmentations"
        MIXUP["Mixup<br/>augment_ops.batch_mixup()"]
        CUTMIX["CutMix<br/>augment_ops.batch_cutmix()"]
    end
    
    MIXED["Mixed Batch<br/>+ Soft Labels"]
    
    BATCH --> MIXUP
    BATCH --> CUTMIX
    MIXUP --> MIXED
    CUTMIX --> MIXED
```

**Mixup** [augment/augment_ops.py:152-182](): Linearly interpolates pairs of images and their labels:
- Samples mixing coefficient from Beta distribution
- Creates soft labels by blending one-hot vectors

**CutMix** [augment/augment_ops.py:102-150](): Cuts and pastes rectangular regions between images:
- Sampling region size from Beta distribution
- Adjusts labels proportionally to the region size

Both augmentations use deterministic RNGs derived from a per-batch seed via `preprocess_with_per_batch_rng()` [libml/input_pipeline.py:43-76]().

**Sources:** [libml/input_pipeline.py:502-509](), [libml/input_pipeline.py:555-562](), [augment/augment_ops.py:102-182]()

### Filter Functions for Continual Learning

Continual learning requires filtering datasets to include only specific classes for each task. The `class_filter()` function implements this:

```mermaid
flowchart LR
    EXAMPLE["{image, label}"]
    ALLOWED["allowed_labels<br/>tf.constant([0,1,2,...])"]
    FILTER["class_filter()<br/>tf.equal() + tf.reduce_sum()"]
    KEEP["Keep: True/False"]
    
    EXAMPLE --> FILTER
    ALLOWED --> FILTER
    FILTER --> KEEP
```

The filter checks if the example's label matches any of the allowed labels for the current task [libml/input_pipeline.py:599-613]().

**Sources:** [libml/input_pipeline.py:599-613]()

## Continual Learning Benchmark Construction

The pipeline provides specialized functions to create continual learning benchmarks, where datasets are split into sequential tasks.

### Split CIFAR-100 and General Continual Datasets

`create_continual_datasets()` creates a single task from datasets like CIFAR-100, splitting classes evenly across tasks.

```mermaid
flowchart TD
    CONFIG["config.continual.num_tasks<br/>config.continual.num_classes_per_task<br/>config.continual.rand_seed"]
    ORDER["Class Order Generation<br/>np.arange() or np.random.permutation()"]
    TASK["Task ID Selection<br/>task_id * num_classes_per_task"]
    MASK["Class Mask Creation<br/>allowed_labels = tf.constant()"]
    FILTER["Filter Dataset<br/>class_filter()"]
    DS["create_datasets()<br/>with filter_fn"]
    OUTPUT["train_ds, eval_ds<br/>class_stats, class_mask"]
    
    CONFIG --> ORDER
    ORDER --> TASK
    TASK --> MASK
    MASK --> FILTER
    FILTER --> DS
    DS --> OUTPUT
```

Example configuration for Split CIFAR-100:
- `num_tasks = 10`
- `num_classes_per_task = 10`
- `rand_seed >= 0` randomizes class order; `rand_seed < 0` uses natural order

**Sources:** [libml/input_pipeline.py:615-655]()

### Split ImageNet-R

`create_split_imagenet_r()` creates all tasks at once for the ImageNet-R benchmark, which has 200 classes.

```mermaid
flowchart TD
    CONFIG["config.continual.num_tasks = 10<br/>config.continual.num_classes_per_task = 20"]
    STATS["get_imagenet_r_class_stats()<br/>Count examples per class"]
    
    subgraph "For each task"
        TASKID["task_id = 0..9"]
        LABELS["allowed_labels = IR_LABEL_LIST_NP<br/>[task_id*20:(task_id+1)*20]"]
        FILTER["class_filter()"]
        CREATE["create_datasets()"]
    end
    
    LISTS["train_ds_list<br/>eval_ds_list<br/>class_stats_list<br/>class_mask_list"]
    
    CONFIG --> STATS
    STATS --> TASKID
    TASKID --> LABELS
    LABELS --> FILTER
    FILTER --> CREATE
    CREATE --> LISTS
```

ImageNet-R requires special handling:
- **Label Remapping**: Original ImageNet-R labels (0-999) are mapped to 0-199 using `IR_LABEL_MAP_TF` [libml/input_pipeline.py:441-448]()
- **Split Strategy**: Uses test[:80%] for training and test[80%:] for evaluation [libml/input_pipeline.py:413-424]()
- **Class Statistics**: Computed by iterating through the dataset and counting examples per class [libml/input_pipeline.py:694-718]()

**Sources:** [libml/input_pipeline.py:657-692](), [libml/input_pipeline.py:694-718](), [helper/imagenet_r.py]()

### 5-Datasets Benchmark

`create_5datasets()` combines five different datasets as sequential tasks, treating each dataset as a single task.

```mermaid
flowchart TD
    DEFAULT["Default Dataset List<br/>['cifar10', 'mnist', 'svhn_cropped',<br/>'not_mnist', 'fashion_mnist']"]
    
    subgraph "For each dataset (i=0..4)"
        CONFIG["config.dataset = dataset_list[i]"]
        OFFSET["label_offset = i * 10"]
        CREATE["create_datasets()<br/>with label_offset"]
        STATS["Extract class_stats from info.splits"]
        MASK["class_mask = np.arange(i*10, (i+1)*10)"]
    end
    
    LISTS["train_ds_list<br/>eval_ds_list<br/>class_stats_list<br/>class_mask_list"]
    
    DEFAULT --> CONFIG
    CONFIG --> OFFSET
    OFFSET --> CREATE
    CREATE --> STATS
    STATS --> MASK
    MASK --> LISTS
```

Key features:
- **Label Offsetting**: Each dataset's labels are shifted by `i * 10` to create a unified label space [libml/input_pipeline.py:810]()
- **Configurable Datasets**: Can override default list via `config.dataset_list` [libml/input_pipeline.py:800]()
- **Subsampling**: Optional `subsample_rate` parameter reduces dataset size [libml/input_pipeline.py:801]()

**Sources:** [libml/input_pipeline.py:786-841]()

### CORe50 Benchmark

`create_core50()` handles the CORe50 dataset's unique structure with multiple training sessions and a shared test set.

```mermaid
flowchart TD
    SESSIONS["Train Sessions<br/>[1,2,4,5,6,8,9,11]"]
    TEST["Create Common Test Set<br/>core50_test dataset"]
    
    subgraph "For each session"
        SESSION["core50_s{i} dataset"]
        TRAIN["Training Dataset"]
    end
    
    EVAL["Shared eval_ds_list<br/>[test_ds]"]
    OUTPUT["train_ds_list<br/>eval_ds_list<br/>class_stats_list"]
    
    SESSIONS --> SESSION
    TEST --> EVAL
    SESSION --> TRAIN
    TRAIN --> OUTPUT
    EVAL --> OUTPUT
```

CORe50 specifics:
- **Session-based splits**: 8 training sessions from CORe50's 11 sessions [libml/input_pipeline.py:857]()
- **Shared test set**: All tasks evaluate on the same `core50_test` dataset [libml/input_pipeline.py:865-871]()
- **All classes per task**: Each session contains examples from all 50 classes [libml/input_pipeline.py:884]()

**Sources:** [libml/input_pipeline.py:844-892]()

### Gaussian CIFAR-100

`create_gaussian_cifar100()` implements a smooth class distribution schedule where classes blend into each other over time.

```mermaid
flowchart TD
    SCHEDULE["gaussian_schedule()<br/>num_tasks, step_per_task"]
    
    subgraph "Gaussian Distribution"
        PEAKS["Class Peaks Spread Evenly<br/>peaks = range(peak_every//2, schedule_length)"]
        GAUSS["Gaussian Probability<br/>exp(-((x-peak)²/(2*width²)))"]
        SAMPLE["Bernoulli Sampling<br/>Include class if random < p"]
    end
    
    EPISODES["List of Episodes<br/>[{label_set: [3,5,7,...], n_batches: 5}, ...]"]
    
    subgraph "For each episode"
        LABELS["allowed_labels from label_set"]
        FILTER["class_filter()"]
        CREATE["create_datasets()"]
    end
    
    OUTPUT["train_ds_list<br/>eval_ds_list (shared)<br/>class_stats_list<br/>class_mask_list"]
    
    SCHEDULE --> PEAKS
    PEAKS --> GAUSS
    GAUSS --> SAMPLE
    SAMPLE --> EPISODES
    EPISODES --> LABELS
    LABELS --> FILTER
    FILTER --> CREATE
    CREATE --> OUTPUT
```

Key characteristics:
- **Overlapping Classes**: Multiple classes are active simultaneously with varying probabilities [libml/input_pipeline.py:896-940]()
- **Gaussian Schedule**: Each class appears according to a Gaussian distribution over time [libml/input_pipeline.py:896-900]()
- **Shared Test Set**: All episodes evaluate on the full CIFAR-100 test set [libml/input_pipeline.py:957-959]()

**Sources:** [libml/input_pipeline.py:896-985]()

## Complete Data Flow

The following diagram shows the end-to-end data flow from configuration to training/evaluation batches:

```mermaid
flowchart TD
    START["main.py invokes<br/>create_split_imagenet_r() or<br/>create_continual_datasets() or<br/>create_5datasets() or<br/>create_core50()"]
    
    CONFIG["Configuration<br/>dataset name, splits,<br/>augmentation params"]
    
    subgraph "get_dataset_fns()"
        BUILDER["TFDS DatasetBuilder<br/>tfds.builder()"]
        SPLITS["Train/Test Split Instructions<br/>deterministic_data.get_read_instruction_for_host()"]
        PREP["Dataset-specific Preprocessing<br/>preprocess_fn, eval_preprocess_fn"]
        BATCH_PREP["Optional Batch Preprocessing<br/>batch_preprocess_fn"]
    end
    
    subgraph "create_datasets()"
        TRAIN_DS["deterministic_data.create_dataset()<br/>training pipeline"]
        EVAL_DS["deterministic_data.create_dataset()<br/>evaluation pipeline"]
    end
    
    subgraph "Training Pipeline"
        DECODE_T["Decode JPEG<br/>SkipDecoding() in builder"]
        FILTER_T["Optional Filter<br/>class_filter()"]
        PREPROCESS_T["Per-Example Preprocessing<br/>preprocess_fn()"]
        SHUFFLE["Shuffle<br/>shuffle_buffer_size"]
        BATCH_T["Batch<br/>[num_devices, per_device_batch_size]"]
        BATCH_AUG_T["Optional Batch Augmentation<br/>Mixup/CutMix"]
        PREFETCH_T["Prefetch"]
    end
    
    subgraph "Evaluation Pipeline"
        DECODE_E["Decode JPEG"]
        FILTER_E["Optional Filter<br/>class_filter()"]
        PREPROCESS_E["Eval Preprocessing<br/>eval_preprocess_fn()"]
        BATCH_E["Batch<br/>[num_devices, per_device_batch_size]"]
        PAD["Optional Pad Last Batch<br/>pad_up_to_batches"]
    end
    
    TRAIN_ITER["Training Iterator<br/>for batch in train_ds"]
    EVAL_ITER["Evaluation Iterator<br/>for batch in eval_ds"]
    
    START --> CONFIG
    CONFIG --> BUILDER
    BUILDER --> SPLITS
    BUILDER --> PREP
    PREP --> BATCH_PREP
    
    SPLITS --> TRAIN_DS
    SPLITS --> EVAL_DS
    PREP --> TRAIN_DS
    PREP --> EVAL_DS
    BATCH_PREP --> TRAIN_DS
    
    TRAIN_DS --> DECODE_T
    DECODE_T --> FILTER_T
    FILTER_T --> PREPROCESS_T
    PREPROCESS_T --> SHUFFLE
    SHUFFLE --> BATCH_T
    BATCH_T --> BATCH_AUG_T
    BATCH_AUG_T --> PREFETCH_T
    PREFETCH_T --> TRAIN_ITER
    
    EVAL_DS --> DECODE_E
    DECODE_E --> FILTER_E
    FILTER_E --> PREPROCESS_E
    PREPROCESS_E --> BATCH_E
    BATCH_E --> PAD
    PAD --> EVAL_ITER
    
    style TRAIN_DS fill:#f9f9f9
    style EVAL_DS fill:#f9f9f9
    style BATCH_AUG_T fill:#f9f9f9
```

**Sources:** [libml/input_pipeline.py:516-597](), [libml/input_pipeline.py:43-76]()

## Key Functions Reference

| Function | Purpose | Returns |
|----------|---------|---------|
| `get_dataset_fns()` | Returns dataset builder and preprocessing functions | `(builder, train_split, preprocess_fn, eval_preprocess_fn, test_split_name, batch_preprocess_fn)` |
| `create_datasets()` | Creates training and evaluation datasets | `(dataset_info, train_ds, eval_ds)` |
| `create_continual_datasets()` | Creates a single task for split-style benchmarks | `(info, train_ds, eval_ds, class_stats, class_mask)` |
| `create_split_imagenet_r()` | Creates all ImageNet-R tasks | `(rng, train_ds_list, eval_ds_list, class_stats_list, class_mask_list)` |
| `create_5datasets()` | Creates 5-dataset benchmark | `(rng, train_ds_list, eval_ds_list, class_stats_list, class_mask_list)` |
| `create_core50()` | Creates CORe50 benchmark | `(rng, train_ds_list, eval_ds_list, class_stats_list, class_mask_list)` |
| `create_gaussian_cifar100()` | Creates Gaussian-scheduled CIFAR-100 | `(rng, train_ds_list, eval_ds_list, class_stats_list, class_mask_list)` |
| `class_filter()` | Filters examples by allowed labels | `bool` (keep or discard) |
| `preprocess_with_per_batch_rng()` | Applies batch preprocessing with deterministic RNG | `tf.data.Dataset` |

**Sources:** [libml/input_pipeline.py:78-985]()

## Dataset Statistics and Metadata

Each benchmark creation function returns class statistics alongside the datasets. These statistics track:

1. **Training examples per task**: Number of examples in the training split
2. **Test examples per task**: Number of examples in the evaluation split
3. **Class masks**: Which class IDs are present in each task

The `class_stats` list contains tuples of `(train_examples, test_examples)` for each task, used by the training loop to determine:
- Steps per epoch: `train_examples / (batch_size * num_devices)`
- Evaluation steps: `test_examples / (batch_size * num_devices)`

Example for Split CIFAR-100 with 10 tasks:
```
class_stats_list = [
  (5000, 1000),  # Task 0: 10 classes
  (5000, 1000),  # Task 1: 10 classes
  ...
]
class_mask_list = [
  [0,1,2,3,4,5,6,7,8,9],      # Task 0
  [10,11,12,13,14,15,16,17,18,19],  # Task 1
  ...
]
```

**Sources:** [libml/input_pipeline.py:647-654](), [helper/class_stats.py]()

## Configuration Parameters

Key configuration parameters that control the data pipeline:

| Parameter | Type | Purpose | Example |
|-----------|------|---------|---------|
| `config.dataset` | str | Dataset name | `"cifar100"`, `"imagenet_r"` |
| `config.per_device_batch_size` | int | Batch size per device | `128` |
| `config.shuffle_buffer_size` | int | Shuffle buffer size | `10000` |
| `config.num_epochs` | int | Training epochs per task | `5` |
| `config.input_size` | int | Input image size | `224`, `384` |
| `config.resize_size` | int | Resize before crop | `448` |
| `config.norm_01` | bool | Use [0,1] normalization | `True` |
| `config.augment` | ConfigDict | Augmentation configuration | `{type: "color", strength: 0.5}` |
| `config.mix` | ConfigDict | Mixup/CutMix configuration | `{type: "mixup", beta: 0.75}` |
| `config.random_erasing` | ConfigDict | Random erasing params | `{prob: 0.25, min_area: 0.02}` |
| `config.colorjitter` | ConfigDict | Color jitter params | `{strength: 0.5}` |
| `config.continual.num_tasks` | int | Number of tasks | `10` |
| `config.continual.num_classes_per_task` | int | Classes per task | `10` |
| `config.continual.rand_seed` | int | Random seed for class order | `1993` |
| `config.subsample_rate` | int | Subsample percentage | `10` |

**Sources:** [libml/input_pipeline.py:78-597]()

---

# Page: Evaluation System

# Evaluation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [libml/eval_metrics.py](libml/eval_metrics.py)
- [train_continual.py](train_continual.py)

</details>



## Purpose and Scope

The Evaluation System is responsible for assessing model performance throughout continual learning training. It evaluates the model on all tasks encountered so far, computes accuracy metrics for each task, and calculates derived metrics such as forgetting, backward transfer, and learning accuracy. The system supports both task-incremental and class-incremental evaluation modes.

For information about the training loop that invokes evaluation, see [Training Pipeline](#4.2). For details on metric visualization, see [Visualization and Monitoring](#8.4).

---

## Evaluation Modes

The system supports two evaluation paradigms:

| Evaluation Mode | Description | Implementation |
|-----------------|-------------|----------------|
| **Class-Incremental** | Model must classify among all classes seen so far without task identity | No masking applied to logits during evaluation |
| **Task-Incremental** | Model knows task identity at test time; only classify within task's classes | Applies `class_mask` to logits, masking out non-task classes [train_continual.py:393-396]() |

The evaluation mode is controlled by the `config.continual.eval_task_inc` parameter. When `task_inc=True`, the system applies a logits mask that sets non-task classes to negative infinity, forcing predictions within the task's class subset.

**Sources:** [train_continual.py:338-417](), [README.md:86-92]()

---

## Core Evaluation Components

### Evaluation Step Function

```mermaid
flowchart TD
    subgraph "eval_step Function"
        INPUT["batch<br/>{image, label}"]
        TASK_ID["task_id<br/>class_mask<br/>task_inc flag"]
        
        CLS_FEAT["Extract cls_features<br/>(if original_vit_model provided)"]
        
        FORWARD["model.apply()<br/>train=False"]
        
        LOGITS["logits from res['logits']"]
        
        MASK_CHECK{"task_inc<br/>mode?"}
        
        APPLY_MASK["Apply class_mask:<br/>logits_mask[..., class_mask].set(0)<br/>logits += logits_mask"]
        
        LOSS["Compute cross_entropy_loss"]
        
        METRICS["EvalMetrics_list[task_id]<br/>.gather_from_model_output"]
        
        OPTIONAL{"return_prompt_id<br/>flag?"}
        
        RETURN_BOTH["Return (metrics, prompt_idx)"]
        RETURN_METRICS["Return metrics only"]
    end
    
    INPUT --> CLS_FEAT
    TASK_ID --> CLS_FEAT
    CLS_FEAT --> FORWARD
    FORWARD --> LOGITS
    LOGITS --> MASK_CHECK
    MASK_CHECK -->|Yes| APPLY_MASK
    MASK_CHECK -->|No| LOSS
    APPLY_MASK --> LOSS
    LOSS --> METRICS
    METRICS --> OPTIONAL
    OPTIONAL -->|Yes| RETURN_BOTH
    OPTIONAL -->|No| RETURN_METRICS
```

The `eval_step` function [train_continual.py:338-417]() performs inference on a single batch. Key features:

- **Optional CLS Features**: If `original_vit_model` is provided, extracts pre-logits features for prompt selection [train_continual.py:375-383]()
- **Task-Incremental Masking**: Creates logits mask initialized to `-inf`, sets valid classes to 0 [train_continual.py:393-397]()
- **Prompt ID Tracking**: Optionally returns selected prompt IDs for histogram visualization [train_continual.py:414-416]()

**Sources:** [train_continual.py:338-417]()

---

### Multi-Task Evaluation Function

```mermaid
flowchart TD
    subgraph "evaluate_tasks_till_now Function"
        START["Input: cur_task_id"]
        
        INIT["Initialize:<br/>eval_metrics_list = []<br/>prompt_idx_list = []"]
        
        LOOP_START{"For task_id in<br/>0..cur_task_id"}
        
        GET_DS["eval_ds = eval_ds_list[task_id]"]
        
        PMAP["Create pmapped eval_func<br/>with partial(eval_step, ...)"]
        
        BATCH_LOOP{"For batch<br/>in eval_ds"}
        
        EVAL_CALL["eval_func(model, state, batch)"]
        
        UNREPLICATE["Unreplicate results<br/>from pmap"]
        
        MERGE["Merge metrics_update<br/>into eval_metrics"]
        
        APPEND["Append to<br/>eval_metrics_list"]
        
        LOOP_END{"More tasks?"}
        
        RETURN["Return (eval_metrics_list,<br/>prompt_idx_list)"]
    end
    
    START --> INIT
    INIT --> LOOP_START
    LOOP_START -->|Yes| GET_DS
    GET_DS --> PMAP
    PMAP --> BATCH_LOOP
    BATCH_LOOP -->|Yes| EVAL_CALL
    EVAL_CALL --> UNREPLICATE
    UNREPLICATE --> MERGE
    MERGE --> BATCH_LOOP
    BATCH_LOOP -->|No| APPEND
    APPEND --> LOOP_END
    LOOP_END -->|Yes| LOOP_START
    LOOP_END -->|No| RETURN
```

The `evaluate_tasks_till_now` function [train_continual.py:420-495]() evaluates all tasks from 0 to `cur_task_id`:

1. **Per-Task Evaluation Loop**: Iterates through tasks 0 to `cur_task_id` [train_continual.py:458]()
2. **Partial Application**: Creates pmapped evaluation function with fixed parameters [train_continual.py:462-472]()
3. **Batch Processing**: Processes all batches in evaluation dataset [train_continual.py:473-487]()
4. **Metric Aggregation**: Merges batch metrics using `.merge()` method [train_continual.py:482-484]()
5. **Early Stopping**: Can limit evaluation to `num_eval_steps` batches if specified [train_continual.py:486-487]()

**Sources:** [train_continual.py:420-495]()

---

## Metrics Collection System

### Metric Data Structures

The system uses two primary metric collection classes defined in `libml/eval_metrics.py`:

```mermaid
classDiagram
    class EvalMetrics {
        +Accuracy accuracy
        +Average eval_loss
        +gather_from_model_output()
        +compute()
        +merge()
    }
    
    class EvalMetrics_i {
        +Accuracy accuracy_i
        +Average eval_loss_i
        +gather_from_model_output()
        +compute()
        +merge()
    }
    
    class TrainMetrics {
        +Accuracy train_accuracy
        +LastValue learning_rate
        +Average loss
        +Std loss_std
        +Average l2_grads
        +gather_from_model_output()
        +compute()
    }
    
    class EvalMetrics_list {
        <<List of EvalMetrics_i>>
        +EvalMetrics_0
        +EvalMetrics_1
        +...
        +EvalMetrics_999
    }
    
    EvalMetrics_list o-- EvalMetrics_i
```

**Dynamic Metric Generation**: The system dynamically creates 1000 task-specific metric classes at import time [libml/eval_metrics.py:22-28]():

```python
for i in range(1000):
  exec(
      f"@flax.struct.dataclass\n"
      f"class EvalMetrics_{i}(metrics.Collection):\n"
      f"  accuracy_{i}: metrics.Accuracy\n"
      f"  eval_loss_{i}: metrics.Average.from_output(\"loss\")")
```

This approach allows each task to have uniquely named metrics (e.g., `accuracy_0`, `accuracy_1`, etc.) that can be independently tracked and logged to TensorBoard.

**Sources:** [libml/eval_metrics.py:1-30](), [train_continual.py:149-154](), [train_continual.py:156-164]()

---

## Accuracy Matrix and Derived Metrics

### Accuracy Matrix Structure

```mermaid
graph LR
    subgraph "Accuracy Matrix (NxN)"
        MAT["acc_matrix[i, j]<br/>= Accuracy of task i<br/>when evaluated after task j"]
    end
    
    subgraph "Matrix Population"
        EVAL["After training task j:<br/>evaluate_tasks_till_now(j)"]
        UPDATE["For each task i in 0..j:<br/>acc_matrix[i, j] =<br/>eval_metrics[i]['accuracy_i']"]
    end
    
    subgraph "Derived Metrics"
        DIAG["diagonal = diag(acc_matrix)<br/>(end-of-task accuracies)"]
        FORGET["forgetting = mean(<br/>max(acc_matrix, axis=1) -<br/>acc_matrix[:, j])"]
        BACKWARD["backward = mean(<br/>acc_matrix[:, j] - diagonal)"]
        LEARNING["learning_acc = mean(<br/>diagonal[:(j+1)])"]
    end
    
    EVAL --> UPDATE
    UPDATE --> MAT
    MAT --> DIAG
    MAT --> FORGET
    MAT --> BACKWARD
    MAT --> LEARNING
```

The accuracy matrix `acc_matrix` [train_continual.py:957-958]() is an `(num_tasks × num_tasks)` numpy array where:
- **Row index `i`**: Task being evaluated
- **Column index `j`**: Current task (after training task `j`)
- **Value `acc_matrix[i, j]`**: Accuracy on task `i` after training through task `j`

### Metric Computation

After completing task `j`, the system computes [train_continual.py:842-857]():

| Metric | Formula | Description |
|--------|---------|-------------|
| **Diagonal** | `np.diag(acc_matrix)` | End-of-task accuracies (immediately after training each task) |
| **Forgetting** | `mean(max(acc_matrix, axis=1) - acc_matrix[:, j])` for tasks `0..j-1` | Average forgetting: how much performance degrades from best-ever to current |
| **Backward Transfer** | `mean(acc_matrix[:, j] - diagonal)` for tasks `0..j-1` | Average performance change relative to end-of-task accuracy |
| **Learning Accuracy** | `mean(diagonal[:(j+1)])` | Average of end-of-task accuracies for all tasks seen so far |
| **Average Accuracy** | `mean(accuracy_i)` for tasks `0..j` | Current average accuracy across all seen tasks |

**Forgetting Metric Details** [train_continual.py:849-850]():
- Computes per-task forgetting as: `max_accuracy - current_accuracy`
- Takes maximum across axis 1 (best performance ever achieved on each task)
- Averages only over previous tasks (excludes current task `j`)

**Sources:** [train_continual.py:842-857](), [README.md:86-92]()

---

## Integration with Training Loop

### Evaluation Trigger Points

```mermaid
sequenceDiagram
    participant TL as train_and_evaluate_per_task
    participant TS as train_step (pmapped)
    participant EVAL as evaluate_tasks_till_now
    participant WRITER as metric_writers
    
    TL->>TL: Initialize eval_every_steps
    
    loop Training Steps
        TL->>TS: p_train_step(state, batch, rng)
        TS-->>TL: (new_state, metrics_update)
        
        alt Step % eval_every_steps == 0
            TL->>TL: Set write_flag = True, summary_step++
            TL->>EVAL: evaluate_tasks_till_now(cur_task_id, ...)
            EVAL-->>TL: eval_metrics_list, prompt_idx_list
            
            loop For each task 0..cur_task_id
                TL->>WRITER: write_scalars(summary_step, {"accuracy_i": ...})
            end
            
            TL->>WRITER: write_scalars(summary_step, {"avg_acc": ...})
            
            alt is_last_step
                TL->>TL: Update acc_matrix[i, task_id]
                TL->>TL: Compute forgetting, backward, learning_acc
                TL->>WRITER: write_scalars({"forgetting": ..., "learning_acc": ...})
            end
        end
    end
```

**Evaluation Schedule** [train_continual.py:608-614]():
- **During Training**: Evaluates every `eval_every_steps` (or every `eval_per_epochs` epochs)
- **At Task End**: Always evaluates after the last training step of each task
- **Summary Step Management**: Uses `summary_step` global variable to maintain consistent x-axis across tasks [train_continual.py:793]()

**Conditional Evaluation** [train_continual.py:811-815]():
- `config.eval_last_only`: Only evaluates after the final task (for faster training)
- `gaussian_schedule`: Special evaluation interval for Gaussian scheduling experiments

**Sources:** [train_continual.py:608-614](), [train_continual.py:789-857]()

---

## Prompt Histogram Tracking

When `config.prompt_histogram=True`, the system tracks which prompts are selected for each example [train_continual.py:825]():

```mermaid
flowchart LR
    subgraph "Prompt Histogram Flow"
        EVAL["evaluate_tasks_till_now<br/>(return_prompt_id=True)"]
        COLLECT["prompt_idx_list[task_i]<br/>= selected prompt IDs"]
        WRITE["writer.write_histograms<br/>(summary_step,<br/>{f'histogram_{i}': prompt_idx},<br/>{f'histogram_{i}': pool_size})"]
    end
    
    EVAL --> COLLECT
    COLLECT --> WRITE
```

The prompt IDs are collected across all batches [train_continual.py:490-491]() and written as histograms [train_continual.py:829-832]() to visualize prompt selection patterns. The histogram bins correspond to prompt pool indices, with bin counts showing how often each prompt was selected.

**Sources:** [train_continual.py:414-416](), [train_continual.py:476-491](), [train_continual.py:829-832]()

---

## Metric Writing and Visualization

### TensorBoard Integration

The evaluation system writes metrics at multiple granularities:

**Per-Step Training Metrics** [train_continual.py:798-802]():
```python
train_summary_step = relative_step // summary_step_div + task_id * config.num_epochs
writer.write_scalars(train_summary_step, train_metrics.compute())
writer.write_scalars(train_summary_step, {"task_id": task_id})
```

**Per-Evaluation Metrics** [train_continual.py:834-840]():
```python
for i, eval_metrics in enumerate(eval_metrics_list):
    res_to_write = eval_metrics.compute()
    writer.write_scalars(summary_step, res_to_write)
    count += 1
    avg_acc += res_to_write[f"accuracy_{i}"]
writer.write_scalars(summary_step, {"avg_acc": avg_acc / count})
```

**End-of-Task Metrics** [train_continual.py:842-857]():
```python
acc_matrix[i, task_id] = res_to_write[f"accuracy_{i}"]
# ... compute forgetting, backward, learning_acc
writer.write_scalars(summary_step, {
    "forgetting": forgetting,
    "backward": backward,
    "learning_acc": learning_acc
})
```

### Key Logged Metrics

| Metric Name | Type | Description | When Logged |
|-------------|------|-------------|-------------|
| `accuracy_n` | Scalar | Accuracy on task n | Every evaluation |
| `avg_acc` | Scalar | Average accuracy across all evaluated tasks | Every evaluation |
| `forgetting` | Scalar | Average forgetting metric | End of task (if task_id > 0) |
| `backward` | Scalar | Backward transfer metric | End of task (if task_id > 0) |
| `learning_acc` | Scalar | Average of diagonal accuracies | End of task |
| `histogram_n` | Histogram | Prompt selection distribution for task n | Every evaluation (if enabled) |
| `task_id` | Scalar | Current task identifier | Every training step |

**Sources:** [train_continual.py:798-857](), [README.md:86-92]()

---

## Evaluation Configuration Parameters

| Parameter | Location | Default | Description |
|-----------|----------|---------|-------------|
| `num_eval_steps` | `config.num_eval_steps` | -1 | Number of evaluation batches per task (-1 = all) |
| `eval_task_inc` | `config.continual.eval_task_inc` | False | Enable task-incremental evaluation mode |
| `eval_every_steps` | `config.eval_every_steps` | -1 | Evaluation frequency in training steps |
| `eval_per_epochs` | `config.eval_per_epochs` | 1 | Evaluation frequency in epochs (if `eval_every_steps=-1`) |
| `eval_last_only` | `config.eval_last_only` | False | Only evaluate after final task |
| `prompt_histogram` | `config.prompt_histogram` | False | Track and log prompt selection histograms |

**Sources:** [train_continual.py:424-427](), [train_continual.py:608-614](), [train_continual.py:811-815]()

---

# Page: Modules and Components

# Modules and Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libml/input_pipeline.py](libml/input_pipeline.py)
- [models/prompt.py](models/prompt.py)
- [models/vit.py](models/vit.py)

</details>



This page provides a comprehensive overview of the individual modules and components that comprise the L2P/DualPrompt system. Each module is documented with its primary classes, functions, and responsibilities. For detailed implementation specifics of each module, refer to the child pages: Vision Transformer Module ([5.1](#5.1)), Prompt Module ([5.2](#5.2)), Prefix Attention ([5.3](#5.3)), ResNet Baseline ([5.4](#5.4)), Input Pipeline ([5.5](#5.5)), Utilities and Helpers ([5.6](#5.6)), and Data Augmentation ([5.7](#5.7)).

## Module Organization

The codebase is organized into three primary component categories: model components (implementing neural network architectures), data processing components (handling dataset loading and augmentation), and utility components (providing helper functions for checkpoints and preprocessing). The following table summarizes the core modules:

| Module Category | File Path | Primary Classes/Functions | Purpose |
|----------------|-----------|---------------------------|---------|
| **Model Components** |
| Vision Transformer | `models/vit.py` | `VisionTransformer`, `Encoder`, `Encoder1DBlock` | Core ViT architecture with prompt integration |
| Prompt System | `models/prompt.py` | `Prompt`, `Projection` | Prompt pool and selection mechanism |
| Prefix Attention | `models/prefix_attention.py` | `MultiHeadDotProductAttention` | Attention with prefix-tuning support |
| ResNet Baseline | `models/resnet_v1.py` | `ResNetV1`, `create_model` | ResNet baseline models |
| **Data Processing** |
| Input Pipeline | `libml/input_pipeline.py` | `create_datasets`, `create_split_imagenet_r`, `create_continual_datasets` | Dataset loading and continual learning splits |
| Preprocessing | `libml/preprocess.py` | `train_preprocess`, `eval_preprocess`, `get_augment_preprocess` | Image preprocessing and normalization |
| Augmentation | `libml/augment_ops.py` | `mixup`, `cutmix`, `random_erasing` | Data augmentation operations |
| **Utilities** |
| ViT Utilities | `libml/utils_vit.py` | `load_pretrained`, `init_vit_model` | Checkpoint loading and adaptation |
| Class Statistics | `helper/class_stats.py` | `get_number_filtered_examples` | Dataset statistics computation |
| ImageNet-R Helpers | `helper/imagenet_r.py` | `IR_LABEL_MAP_TF`, `IR_LABEL_LIST_NP` | ImageNet-R label mapping |

Sources: [models/vit.py:1-704](), [models/prompt.py:1-272](), [libml/input_pipeline.py:1-985]()

## Core Model Architecture

The model components implement the neural network architectures used for continual learning. The central architecture is the Vision Transformer with integrated prompting mechanisms.

### Module Hierarchy and Relationships

```mermaid
graph TD
    subgraph "models/vit.py"
        VIT["VisionTransformer<br/>(main model class)"]
        ENC["Encoder<br/>(transformer encoder)"]
        EB["Encoder1DBlock<br/>(single layer)"]
        APE["AddPositionEmbs<br/>(positional encoding)"]
        MLP["MlpBlock<br/>(feed-forward)"]
        CM["create_model()<br/>(factory function)"]
    end
    
    subgraph "models/prompt.py"
        PROMPT["Prompt<br/>(prompt pool module)"]
        PROJ["Projection<br/>(feature projection)"]
        L2N["l2_normalize()<br/>(similarity computation)"]
        PP["prepend_prompt()<br/>(concatenation)"]
    end
    
    subgraph "models/prefix_attention.py"
        MHPA["MultiHeadDotProductAttention<br/>(attention with prefix)"]
    end
    
    CM --> VIT
    VIT --> ENC
    VIT --> PROMPT
    ENC --> EB
    ENC --> APE
    EB --> MLP
    EB --> MHPA
    PROMPT --> PROJ
    PROMPT --> L2N
    PROMPT --> PP
    
    style VIT fill:#f9f9f9
    style ENC fill:#f9f9f9
    style PROMPT fill:#f9f9f9
    style MHPA fill:#f9f9f9
```

**Module Hierarchy: Core Model Components**

The diagram shows the primary classes and their relationships. `VisionTransformer` is the top-level model class that orchestrates all components. It contains an `Encoder` which consists of multiple `Encoder1DBlock` layers. Each block uses `MultiHeadDotProductAttention` for self-attention and `MlpBlock` for feed-forward computation. The `Prompt` module manages prompt pool and selection, integrating with the transformer through the encoder.

Sources: [models/vit.py:259-480](), [models/prompt.py:109-272](), [models/vit.py:162-257]()

### VisionTransformer Class Structure

The `VisionTransformer` class [models/vit.py:259-480]() is the main model entry point. Key attributes and methods:

**Key Attributes:**
- `num_classes`: Total number of classes for classification
- `patches`: Patch size configuration (e.g., 16x16)
- `transformer`: Transformer configuration (layers, heads, MLP dimension)
- `hidden_size`: Embedding dimension (768 for ViT-B/16)
- `prompt_params`: E-Prompt configuration dictionary
- `prefix_params`: G-Prompt configuration dictionary
- `classifier`: Classification strategy ('token', 'gap', 'prompt', 'token+prompt')

**Key Methods:**
- `__call__(inputs, prompt_mask, task_id, cls_features, label)`: Forward pass that:
  1. Applies patch embedding via convolution [models/vit.py:310-316]()
  2. Initializes G-Prompt (prefix) parameters if configured [models/vit.py:318-344]()
  3. Initializes E-Prompt pool module if configured [models/vit.py:361-406]()
  4. Adds class token [models/vit.py:424-427]()
  5. Passes through encoder [models/vit.py:429-438]()
  6. Extracts features based on classifier type [models/vit.py:440-460]()
  7. Computes logits [models/vit.py:472-477]()

The `create_model()` function [models/vit.py:650-693]() serves as a factory that constructs a `VisionTransformer` instance from configuration, handling the setup of prompt and prefix parameters.

Sources: [models/vit.py:259-480](), [models/vit.py:650-693]()

### Prompt Module Structure

The `Prompt` class [models/prompt.py:109-272]() implements both simple prompting and prompt pool with selection. Key components:

**Attributes:**
- `length`: Length of each prompt vector
- `prompt_pool`: Boolean indicating if using a pool
- `pool_size`: Number of prompts in the pool
- `top_k`: Number of prompts to select per input
- `embedding_key`: Method for computing query keys ('mean', 'max', 'mean_max', 'cls')
- `prompt_key`: Boolean for learnable vs. derived keys
- `use_prefix_tune_for_e_prompt`: Boolean for prefix-style vs. prepend-style prompts
- `num_layers`: Number of layers to add prompts to

**Key Functionality in `__call__()` [models/prompt.py:152-271]():**

1. **Prompt Pool Mode** [models/prompt.py:160-250]():
   - Initializes prompt parameters: shape `(num_layers, pool_size, length, embed_dim)` for standard prompts or `(num_layers, 2, pool_size, length, num_heads, head_dim)` for prefix-style
   - Computes query from input embeddings based on `embedding_key` strategy [models/prompt.py:178-191]()
   - Computes or retrieves prompt keys [models/prompt.py:193-202]()
   - Performs L2-normalized similarity matching [models/prompt.py:204-209]()
   - Selects top-k prompts via `jax.lax.top_k` [models/prompt.py:210]()
   - Optionally uses batchwise selection (majority voting) [models/prompt.py:211-216]()
   - Gathers selected prompts and reshapes for concatenation [models/prompt.py:225-240]()
   - Computes pull constraint loss [models/prompt.py:246-250]()

2. **Simple Prompt Mode** [models/prompt.py:252-268]():
   - Initializes single prompt without selection
   - Expands to batch size

Sources: [models/prompt.py:109-272](), [models/prompt.py:31-36]()

## Data Processing Components

The data processing components handle dataset loading, preprocessing, and creation of continual learning benchmarks.

### Input Pipeline Architecture

```mermaid
graph TD
    subgraph "libml/input_pipeline.py - Main Functions"
        GDF["get_dataset_fns()<br/>lines 78-513"]
        CD["create_datasets()<br/>lines 516-596"]
        CCD["create_continual_datasets()<br/>lines 615-654"]
        CSIR["create_split_imagenet_r()<br/>lines 657-691"]
        C5D["create_5datasets()<br/>lines 786-840"]
        CC50["create_core50()<br/>lines 844-891"]
        CGC["create_gaussian_cifar100()<br/>lines 942-984"]
        CF["class_filter()<br/>lines 599-612"]
    end
    
    subgraph "libml/preprocess.py - Preprocessing"
        TP["train_preprocess()"]
        EP["eval_preprocess()"]
        GAP["get_augment_preprocess()"]
        TCP["train_cifar_preprocess()"]
        CEP["cifar_eval_preprocess()"]
    end
    
    subgraph "TFDS Integration"
        TB["tfds.builder()"]
        DS["tf.data.Dataset"]
    end
    
    GDF --> TP
    GDF --> EP
    GDF --> GAP
    CD --> GDF
    CD --> TB
    CD --> DS
    CCD --> CD
    CCD --> CF
    CSIR --> CD
    CSIR --> CF
    C5D --> CD
    CC50 --> CD
    CGC --> CD
    CGC --> CF
    
    style GDF fill:#f9f9f9
    style CD fill:#f9f9f9
    style CCD fill:#f9f9f9
    style CSIR fill:#f9f9f9
```

**Input Pipeline Function Organization**

The input pipeline is organized around several key functions that handle different aspects of dataset creation. `get_dataset_fns()` is the central function that returns dataset-specific preprocessing functions. Higher-level functions like `create_split_imagenet_r()` and `create_continual_datasets()` use these to construct complete continual learning benchmarks.

Sources: [libml/input_pipeline.py:78-513](), [libml/input_pipeline.py:516-596](), [libml/input_pipeline.py:615-654]()

### Key Input Pipeline Functions

**`get_dataset_fns(config, label_offset, subsample_rate)`** [libml/input_pipeline.py:78-513]()

Returns dataset builder and preprocessing functions for a specific dataset. Handles:
- Dataset builder initialization (TFDS or custom)
- Train/test split determination
- Mean/std normalization constants
- Augmentation configuration
- Batch-level preprocessing (Mixup/CutMix)

Returns tuple: `(dataset_builder, train_split, preprocess_fn, eval_preprocess_fn, test_split_name, batch_preprocess_fn)`

Supports datasets:
- ImageNet variants [libml/input_pipeline.py:95-159]()
- CORe50 [libml/input_pipeline.py:160-237]()
- CIFAR-10/100, SVHN, DomainNet [libml/input_pipeline.py:239-321]()
- MNIST variants [libml/input_pipeline.py:322-407]()
- ImageNet-R [libml/input_pipeline.py:409-500]()

**`create_datasets(config, data_rng, filter_fn, label_offset, subsample_rate)`** [libml/input_pipeline.py:516-596]()

Creates training and evaluation datasets from TFDS. Key steps:
1. Calls `get_dataset_fns()` to get preprocessing functions
2. Uses `deterministic_data.create_dataset()` for deterministic loading [libml/input_pipeline.py:542-553]()
3. Applies optional batch preprocessing (Mixup/CutMix) [libml/input_pipeline.py:555-562]()
4. Creates evaluation dataset with optional padding [libml/input_pipeline.py:569-593]()

**`create_split_imagenet_r(config, rng)`** [libml/input_pipeline.py:657-691]()

Creates the Split ImageNet-R benchmark with 10 tasks of 20 classes each:
1. Gets class statistics via `get_imagenet_r_class_stats()` [libml/input_pipeline.py:694-717]()
2. Iterates through tasks, creating filtered datasets [libml/input_pipeline.py:676-689]()
3. Uses `IR_LABEL_LIST_NP` for label mapping [libml/input_pipeline.py:684]()
4. Returns lists of train/eval datasets, statistics, and class masks

**`create_continual_datasets(config, data_rng, task_id)`** [libml/input_pipeline.py:615-654]()

Creates a single task for class-incremental benchmarks (e.g., Split CIFAR-100):
1. Determines class order (random or sequential) [libml/input_pipeline.py:634-636]()
2. Computes allowed classes for current task [libml/input_pipeline.py:637-640]()
3. Creates filter function for class filtering [libml/input_pipeline.py:641]()
4. Calls `create_datasets()` with filter [libml/input_pipeline.py:646]()
5. Retrieves class statistics [libml/input_pipeline.py:648-653]()

**`create_5datasets(config, rng)`** [libml/input_pipeline.py:786-840]()

Creates the 5-Datasets benchmark where each task is a different dataset:
1. Iterates through dataset list (CIFAR-10, MNIST, SVHN, notMNIST, Fashion-MNIST) [libml/input_pipeline.py:803-838]()
2. Uses `label_offset` to ensure non-overlapping labels [libml/input_pipeline.py:810]()
3. Handles special cases (e.g., notMNIST split) [libml/input_pipeline.py:823-833]()

**`create_gaussian_cifar100(config, rng)`** [libml/input_pipeline.py:942-984]()

Creates CIFAR-100 with Gaussian class overlap schedule:
1. Generates schedule using `gaussian_schedule()` [libml/input_pipeline.py:948-953]()
2. Creates single test set [libml/input_pipeline.py:955-959]()
3. For each episode, filters dataset by label set [libml/input_pipeline.py:960-983]()

**`class_filter(x, allowed_labels)`** [libml/input_pipeline.py:599-612]()

Filter function used with TFDS to keep only specified classes. Uses TensorFlow operations for efficient filtering during dataset iteration.

Sources: [libml/input_pipeline.py:78-513](), [libml/input_pipeline.py:516-596](), [libml/input_pipeline.py:615-654](), [libml/input_pipeline.py:657-691](), [libml/input_pipeline.py:786-840](), [libml/input_pipeline.py:942-984](), [libml/input_pipeline.py:599-612]()

## Module Interaction Patterns

The following diagram illustrates how the main components interact during a typical forward pass:

```mermaid
sequenceDiagram
    participant Input as "Input Images<br/>(batch)"
    participant VIT as "VisionTransformer<br/>models/vit.py"
    participant PROMPT as "Prompt Module<br/>models/prompt.py"
    participant ENC as "Encoder<br/>models/vit.py"
    participant EB as "Encoder1DBlock<br/>models/vit.py"
    participant ATT as "MultiHeadDotProductAttention<br/>models/prefix_attention.py"
    
    Input->>VIT: __call__(inputs, prompt_mask, task_id)
    VIT->>VIT: Patch embedding (Conv2D)
    VIT->>VIT: Initialize G-Prompt prefix params
    
    alt E-Prompt Pool Configured
        VIT->>PROMPT: __call__(x_embed, prompt_mask, task_id)
        PROMPT->>PROMPT: Compute embedding key (mean/max/cls)
        PROMPT->>PROMPT: L2 normalize keys and query
        PROMPT->>PROMPT: Similarity matching (matmul)
        PROMPT->>PROMPT: top_k selection
        PROMPT->>PROMPT: Gather selected prompts
        PROMPT-->>VIT: batched_prompt, prompt_idx, reduce_sim
    end
    
    VIT->>VIT: Add class token
    VIT->>ENC: Encoder.__call__(x, train=True)
    ENC->>ENC: AddPositionEmbs
    
    loop For each layer
        alt Layer has G-Prompt
            ENC->>ENC: Expand prefix to batch
        end
        alt Layer has E-Prompt
            ENC->>ENC: Concatenate/use E-Prompt
        end
        ENC->>EB: Encoder1DBlock.__call__(x)
        EB->>EB: LayerNorm
        EB->>ATT: MultiHeadDotProductAttention(x, x)
        alt Prefix exists
            ATT->>ATT: Concatenate prefix to keys/values
        end
        ATT-->>EB: Attention output
        EB->>EB: MlpBlock (FFN)
        EB-->>ENC: Block output
    end
    
    ENC->>ENC: Final LayerNorm
    ENC-->>VIT: Encoded features
    VIT->>VIT: Extract features (token/gap/prompt)
    VIT->>VIT: Classification head
    VIT-->>Input: logits, prompt_idx, reduce_sim
```

**Forward Pass Sequence**

This sequence diagram shows the interaction between components during a forward pass. The `VisionTransformer` orchestrates the process, optionally querying the `Prompt` module for E-Prompt selection, then passing through the `Encoder` which iterates through blocks. Each `Encoder1DBlock` uses `MultiHeadDotProductAttention` which may incorporate prefix-tuning for G-Prompt.

Sources: [models/vit.py:299-479](), [models/prompt.py:152-271](), [models/vit.py:186-256]()

## Component Dependencies

The following table maps the key dependencies between modules:

| Component | Depends On | Purpose of Dependency |
|-----------|------------|----------------------|
| `VisionTransformer` | `Encoder`, `Prompt`, `prefix_attention` | Integrates prompting into transformer architecture |
| `Encoder` | `Encoder1DBlock`, `AddPositionEmbs`, `Prompt` (utilities) | Stacks transformer blocks with prompt injection |
| `Encoder1DBlock` | `MultiHeadDotProductAttention`, `MlpBlock` | Single transformer layer with attention and FFN |
| `MultiHeadDotProductAttention` | `flax.linen` | Attention mechanism with optional prefix concatenation |
| `Prompt` | `l2_normalize`, `expand_to_batch`, `prepend_prompt` | Prompt selection and manipulation utilities |
| `create_datasets` | `get_dataset_fns`, `deterministic_data`, `preprocess` | Builds datasets with preprocessing |
| `create_split_imagenet_r` | `create_datasets`, `class_filter`, `IR_LABEL_LIST_NP` | Constructs ImageNet-R benchmark |
| `create_continual_datasets` | `create_datasets`, `class_filter`, `get_number_filtered_examples` | Constructs class-incremental benchmarks |

Sources: [models/vit.py:1-30](), [models/prompt.py:1-30](), [libml/input_pipeline.py:1-40]()

## Key Design Patterns

### Factory Pattern

The `create_model()` function [models/vit.py:650-693]() implements a factory pattern for model instantiation:

```python
# Pseudocode representation
def create_model(name, config):
    # 1. Get base model configuration
    model_config = MODEL_CONFIGS[name]  # e.g., 'ViT-B_16'
    
    # 2. Apply configuration overrides
    if config.get('use_e_prompt'):
        prompt_params = {...}  # Extract E-Prompt config
        model_config['prompt_params'] = prompt_params
    
    if config.get('use_g_prompt'):
        prefix_params = {...}  # Extract G-Prompt config
        model_config['prefix_params'] = prefix_params
    
    # 3. Return partial function
    return functools.partial(VisionTransformer, **model_config)
```

This pattern allows flexible configuration while maintaining a clean separation between base model definitions and experiment-specific customizations.

### Strategy Pattern

The `Prompt` module implements a strategy pattern for prompt selection through the `embedding_key` parameter [models/prompt.py:178-191]():

- `'mean'`: Average pooling over sequence dimension
- `'max'`: Max pooling over sequence dimension
- `'mean_max'`: Weighted combination of max and mean
- `'cls'`: Uses cls token features if provided

This allows easy experimentation with different query computation strategies without modifying the core prompt selection logic.

### Functional Composition

The preprocessing pipeline uses functional composition [libml/input_pipeline.py:120-128]():

```python
# Pseudocode
basic_preprocess_fn = functools.partial(preprocess.train_preprocess, crop_size=crop_size)
preprocess_fn = preprocess.get_augment_preprocess(
    config.get(AUGMENT),
    colorjitter_params=config.get(COLORJITTER),
    randerasing_params=config.get(RANDOM_ERASING),
    mean=mean,
    std=std,
    basic_process=basic_preprocess_fn
)
```

This composes preprocessing operations by wrapping the basic preprocessing with optional augmentations, maintaining flexibility and modularity.

Sources: [models/vit.py:650-693](), [models/prompt.py:136-191](), [libml/input_pipeline.py:113-128]()

## Module Configuration

Most modules are configured through `ml_collections.ConfigDict` objects passed from configuration files. Key configuration patterns:

### VisionTransformer Configuration

Configured via `create_model()` which merges:
1. Base model config from `MODEL_CONFIGS` (e.g., ViT-B/16 architecture)
2. Experiment-specific overrides (prompts, prefixes, classifier type)
3. Continual learning parameters (num_tasks, num_classes_per_task)

Example configuration structure:
- `config.model`: Model name ('ViT-B_16')
- `config.use_e_prompt`: Enable E-Prompt
- `config.prompt_pool_param`: E-Prompt pool configuration
- `config.use_g_prompt`: Enable G-Prompt
- `config.g_prompt_length`: G-Prompt length
- `config.vit_classifier`: Classification strategy

### Prompt Module Configuration

Configured through nested dictionary in `prompt_params`:
- `e_prompt_layer_idx`: Layers to add E-Prompt (int or list)
- `use_prefix_tune_for_e_prompt`: Prefix-style vs prepend-style
- `prompt_pool`: Dictionary containing pool configuration
  - `length`: Prompt length
  - `pool_size`: Number of prompts
  - `top_k`: Number to select
  - `embedding_key`: Query computation strategy
  - `prompt_key`: Use learnable keys
  - `batchwise_prompt`: Majority vote selection

### Input Pipeline Configuration

Configured through main config:
- `config.dataset`: Dataset name
- `config.input_size`: Input resolution
- `config.resize_size`: Resize resolution (for upsampling)
- `config.norm_01`: Use 0-1 normalization vs mean/std
- `config.augment`: Augmentation configuration
- `config.continual`: Continual learning parameters
  - `num_tasks`: Number of tasks
  - `num_classes_per_task`: Classes per task
  - `rand_seed`: Random seed for class order

Sources: [models/vit.py:650-693](), [models/prompt.py:109-150](), [libml/input_pipeline.py:78-92]()

## Error Handling and Validation

Key validation patterns in the codebase:

### Model Configuration Validation

`create_model()` validates model existence [models/vit.py:653-654]():
```python
if name not in MODEL_CONFIGS:
    raise ValueError(f'Model {name} does not exist.')
```

### Prompt Initialization Validation

`reinit_from_sample_of_embeddings()` validates shape compatibility [models/prompt.py:70-74]():
```python
if embeddings.shape[-1] != shape[-1]:
    raise ValueError(
        "Shape mismatch between the number of features in the "
        f"embeddings: {embeddings.shape[-1]} and the requested prompt shape "
        f"{shape[-1]}.")
```

### Input Shape Assertions

Throughout the codebase, assertions validate tensor shapes [models/vit.py:140](), [models/prompt.py:66-68]():
```python
assert inputs.ndim == 3, f'Expected (batch, seq, hidden) got {inputs.shape}'
assert len(shape) == 2
assert len(embeddings.shape) == 2
```

These patterns ensure early failure with informative error messages when configuration or data is invalid.

Sources: [models/vit.py:653-654](), [models/prompt.py:66-84](), [models/vit.py:140]()

---

For detailed information about specific modules, refer to the following child pages:
- Vision Transformer implementation details: [5.1](#5.1)
- Prompt pool and selection mechanisms: [5.2](#5.2)
- Prefix-tuning attention: [5.3](#5.3)
- ResNet baseline models: [5.4](#5.4)
- Dataset loading and preprocessing: [5.5](#5.5)
- Checkpoint and utility functions: [5.6](#5.6)
- Data augmentation operations: [5.7](#5.7)

---

# Page: Vision Transformer Module

# Vision Transformer Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libml/utils_vit.py](libml/utils_vit.py)
- [models/vit.py](models/vit.py)

</details>



## Purpose and Scope

This document describes the Vision Transformer (ViT) implementation in [models/vit.py](), which serves as the backbone architecture for both L2P and DualPrompt methods. The module provides a flexible transformer-based image encoder with support for prompt integration, multiple classification strategies, and various model sizes.

For information about prompt-specific mechanisms, see [Prompt Module](#5.2) and [Prefix Attention](#5.3). For checkpoint loading utilities, see [Utilities and Helpers](#5.6).

---

## Architecture Overview

The Vision Transformer implementation follows the standard ViT design but extends it with prompt integration capabilities. Images are divided into fixed-size patches, linearly embedded, and processed through a stack of transformer encoder blocks. The architecture supports both task-invariant prompts (G-Prompt via prefix-tuning) and task-specific prompts (E-Prompt via prompt pooling).

The core transformation pipeline:
1. **Patch Embedding**: Images → Fixed-size patches → Linear projection
2. **Position Embedding**: Add learned positional encodings
3. **Prompt Integration**: Insert G-Prompt and/or E-Prompt at specified layers
4. **Transformer Encoding**: Process through multiple encoder blocks
5. **Classification**: Extract features and compute class logits

Sources: [models/vit.py:259-479]()

---

## Core Components

### VisionTransformer Class

The `VisionTransformer` class [models/vit.py:259-479]() is the main module that orchestrates the entire forward pass.

**Key Attributes:**

| Attribute | Type | Description |
|-----------|------|-------------|
| `num_classes` | int | Total number of output classes |
| `patches` | ConfigDict | Patch size configuration (e.g., 16×16) |
| `transformer` | ConfigDict | Encoder parameters (layers, heads, MLP dim) |
| `hidden_size` | int | Embedding dimension |
| `classifier` | str | Classification mode: 'token', 'gap', 'prompt', 'token+prompt' |
| `use_cls_token` | bool | Whether to use CLS token |
| `prompt_params` | dict | E-Prompt configuration |
| `prefix_params` | dict | G-Prompt configuration |
| `representation_size` | int | Optional pre-logits layer dimension |

**Forward Pass Signature:**
```python
__call__(inputs, prompt_mask=None, task_id=-1, cls_features=None, label=None)
```

Returns a dictionary with keys:
- `'logits'`: Class predictions [batch_size, num_classes]
- `'pre_logits'`: Features before classification head [batch_size, hidden_size]
- Additional prompt-related metadata if prompts are used

Sources: [models/vit.py:259-297](), [models/vit.py:298-479]()

---

### Encoder Structure

```mermaid
graph TD
    Input["Input Patches<br/>[batch, seq_len, hidden_size]"]
    PosEmb["AddPositionEmbs<br/>Add learned position embeddings"]
    Dropout1["Dropout"]
    
    subgraph "Encoder Blocks (12 layers for ViT-B/16)"
        Block0["Encoder1DBlock_0<br/>with optional G-Prompt/E-Prompt"]
        Block1["Encoder1DBlock_1"]
        BlockN["Encoder1DBlock_N"]
    end
    
    LayerNorm["Final LayerNorm"]
    Output["Encoded Output<br/>[batch, seq_len, hidden_size]"]
    
    Input --> PosEmb
    PosEmb --> Dropout1
    Dropout1 --> Block0
    Block0 --> Block1
    Block1 -.-> BlockN
    BlockN --> LayerNorm
    LayerNorm --> Output
```

**Encoder Class** [models/vit.py:162-256]()

The `Encoder` manages a stack of transformer blocks and handles prompt injection at specified layers.

**Key Attributes:**

| Attribute | Type | Description |
|-----------|------|-------------|
| `num_layers` | int | Number of encoder blocks (e.g., 12 for ViT-B) |
| `mlp_dim` | int | Hidden dimension of MLP block |
| `num_heads` | int | Number of attention heads |
| `prefix` | Array | G-Prompt parameters for prefix-tuning |
| `g_prompt_layer_idx` | list | Layers to insert G-Prompt |
| `prompt` | Array | E-Prompt parameters |
| `e_prompt_layer_idx` | list | Layers to insert E-Prompt |

The encoder iterates through layers and conditionally injects prompts:
- **G-Prompt (prefix-tuning)**: Prepended to key/value in attention [models/vit.py:212-221]()
- **E-Prompt (prefix or token)**: Either prefix-style or concatenated tokens [models/vit.py:224-244]()

Sources: [models/vit.py:162-184](), [models/vit.py:186-256]()

---

### Encoder1DBlock

```mermaid
graph LR
    Input["x<br/>[batch, seq_len, hidden]"]
    
    subgraph "Attention Path"
        LN1["LayerNorm"]
        Attn["MultiHeadDotProductAttention<br/>with optional prefix"]
        Drop1["Dropout"]
    end
    
    subgraph "MLP Path"
        LN2["LayerNorm"]
        MLP["MlpBlock<br/>Dense→GELU→Dense"]
        Drop2["Dropout"]
    end
    
    Add1["Residual Add"]
    Add2["Residual Add"]
    Output["x<br/>[batch, seq_len, hidden]"]
    
    Input --> LN1
    LN1 --> Attn
    Attn --> Drop1
    Drop1 --> Add1
    Input --> Add1
    
    Add1 --> LN2
    LN2 --> MLP
    MLP --> Add2
    Add1 --> Add2
    Add2 --> Output
```

**Encoder1DBlock Class** [models/vit.py:107-159]()

Each encoder block implements the standard transformer architecture with pre-norm (LayerNorm before attention/MLP).

**Structure:**
1. **Attention Sub-layer** [models/vit.py:140-151]():
   - LayerNorm → MultiHeadAttention → Dropout → Residual
2. **MLP Sub-layer** [models/vit.py:154-158]():
   - LayerNorm → Dense(mlp_dim) → GELU → Dense(hidden_size) → Dropout → Residual

The `prefix_layer` parameter enables G-Prompt integration via prefix-tuning attention mechanism (see [Prefix Attention](#5.3)).

Sources: [models/vit.py:107-159]()

---

### Helper Components

**MlpBlock** [models/vit.py:72-104]()

Two-layer feed-forward network with GELU activation:
```
Input → Dense(mlp_dim) → GELU → Dropout → Dense(out_dim) → Dropout → Output
```

**AddPositionEmbs** [models/vit.py:41-69]()

Adds learned positional embeddings to input sequence. Initialized with normal distribution (stddev=0.02) following BERT.

**IdentityLayer** [models/vit.py:33-38]()

Pass-through layer used for consistent naming in the computation graph (particularly for the `pre_logits` layer).

Sources: [models/vit.py:33-104]()

---

## Model Variants and Configurations

The repository provides pre-configured ViT variants with different sizes and patch resolutions:

```mermaid
graph TD
    Registry["MODEL_CONFIGS<br/>Registry Dictionary"]
    
    ViT_B16["ViT-B/16<br/>768 dim, 12 layers, 12 heads"]
    ViT_B32["ViT-B/32<br/>768 dim, 12 layers, 12 heads"]
    ViT_L16["ViT-L/16<br/>1024 dim, 24 layers, 16 heads"]
    ViT_L32["ViT-L/32<br/>1024 dim, 24 layers, 16 heads"]
    ViT_H14["ViT-H/14<br/>1280 dim, 32 layers, 16 heads"]
    ViT_S16["ViT-S/16<br/>384 dim, 12 layers, 6 heads"]
    Custom["Custom patch sizes:<br/>ViT-B/16_2X2, ViT-B/16_4X4"]
    
    Registry --> ViT_B16
    Registry --> ViT_B32
    Registry --> ViT_L16
    Registry --> ViT_L32
    Registry --> ViT_H14
    Registry --> ViT_S16
    Registry --> Custom
```

### Model Configuration Table

| Model | Patch Size | Hidden Size | MLP Dim | Heads | Layers | Config Function |
|-------|------------|-------------|---------|-------|--------|----------------|
| ViT-B/16 | 16×16 | 768 | 3072 | 12 | 12 | `get_b16_config()` |
| ViT-B/32 | 32×32 | 768 | 3072 | 12 | 12 | `get_b32_config()` |
| ViT-L/16 | 16×16 | 1024 | 4096 | 16 | 24 | `get_l16_config()` |
| ViT-L/32 | 32×32 | 1024 | 4096 | 16 | 24 | `get_l32_config()` |
| ViT-H/14 | 14×14 | 1280 | 5120 | 16 | 32 | `get_h14_config()` |
| ViT-S/16 | 16×16 | 384 | 1536 | 6 | 12 | `get_s16_config()` |

**Custom variants** with non-standard patch sizes:
- `ViT-B_16_2X2`: 2×2 patches [models/vit.py:532-548]()
- `ViT-B_16_4X4`: 4×4 patches [models/vit.py:551-568]()

Sources: [models/vit.py:492-648]()

---

## Model Factory Functions

### create_model()

```mermaid
graph LR
    Config["Experiment Config<br/>from configs/*.py"]
    
    subgraph "create_model(name, config)"
        Lookup["Lookup MODEL_CONFIGS[name]"]
        BaseConfig["Base model config<br/>(patches, hidden_size, etc.)"]
        AddPrompts["Add prompt_params<br/>if use_e_prompt=True"]
        AddPrefix["Add prefix_params<br/>if use_g_prompt=True"]
        AddClassifier["Add classifier mode,<br/>num_tasks, etc."]
    end
    
    Partial["functools.partial<br/>VisionTransformer"]
    ModelConfig["Final ConfigDict"]
    
    Config --> Lookup
    Lookup --> BaseConfig
    BaseConfig --> AddPrompts
    AddPrompts --> AddPrefix
    AddPrefix --> AddClassifier
    AddClassifier --> Partial
    AddClassifier --> ModelConfig
```

**Function Signature** [models/vit.py:650-693]():
```python
create_model(name, config) -> (partial_model, model_config)
```

**Process:**
1. Retrieve base configuration from `MODEL_CONFIGS[name]`
2. Apply experiment-specific settings from `config`:
   - `norm_pre_logits`: Enable feature normalization
   - `temperature`: Scaling factor for logits
   - `use_e_prompt`: Configure E-Prompt parameters
   - `use_g_prompt`: Configure G-Prompt (prefix) parameters
   - `vit_classifier`: Classification strategy
   - `continual`: Task and class counts
3. Return a `functools.partial` object ready for instantiation

**Example usage:**
```python
model_fn, model_config = create_model('ViT-B_16', experiment_config)
model = model_fn(num_classes=100)
```

Sources: [models/vit.py:650-693]()

---

### create_original_vit()

**Function Signature** [models/vit.py:696-703]():
```python
create_original_vit(name) -> (partial_model, model_config)
```

Creates a vanilla ViT without prompt integration. Used for baseline comparisons.

Sources: [models/vit.py:696-703]()

---

## Prompt Integration Architecture

The ViT implementation supports two types of prompts that are inserted at different stages:

```mermaid
graph TD
    Input["Image Input<br/>[batch, H, W, C]"]
    PatchEmbed["Patch Embedding<br/>Conv2D with patch_size stride"]
    Flatten["Reshape to sequence<br/>[batch, num_patches, hidden_size]"]
    
    subgraph "Prompt Setup Phase"
        GPrepare["G-Prompt Preparation<br/>Initialize prefix parameters<br/>(models/vit.py:318-344)"]
        EPrepare["E-Prompt Selection<br/>Query prompt pool<br/>(models/vit.py:361-406)"]
    end
    
    CLS["Prepend CLS Token<br/>if use_cls_token=True"]
    
    subgraph "Encoder Processing"
        Layer0["Layer 0"]
        Layer1["Layer 1"]
        LayerN["Layer N"]
        
        GInject0["Inject G-Prompt<br/>if lyr in g_prompt_layer_idx"]
        EInject0["Inject E-Prompt<br/>if lyr in e_prompt_layer_idx"]
        
        GInject1["Inject G-Prompt"]
        EInject1["Inject E-Prompt"]
    end
    
    Extract["Extract features<br/>based on classifier mode"]
    
    Input --> PatchEmbed
    PatchEmbed --> Flatten
    Flatten --> GPrepare
    Flatten --> EPrepare
    GPrepare --> CLS
    EPrepare --> CLS
    CLS --> Layer0
    
    GInject0 -.->|optional| Layer0
    EInject0 -.->|optional| Layer0
    Layer0 --> Layer1
    GInject1 -.->|optional| Layer1
    EInject1 -.->|optional| Layer1
    Layer1 -.-> LayerN
    LayerN --> Extract
```

### G-Prompt (Shared/Prefix) Integration

**Initialization** [models/vit.py:318-344]():

G-Prompt parameters are initialized during model setup. Two modes:
1. **Token-style** (deprecated): Shape `[num_layers, length, hidden_size]`
2. **Prefix-tuning** (standard): Shape `[num_layers, 2, length, num_heads, head_dim]`
   - Dimension 1 corresponds to key/value pairs
   - `same_key_value=True` uses same params for key and value

**Injection** [models/vit.py:212-221]():

At specified layers (`g_prompt_layer_idx`), G-Prompt is expanded to batch size and passed to the attention mechanism as `prefix_layer`.

### E-Prompt (Task-Specific) Integration

**Selection** [models/vit.py:375-406]():

E-Prompt is dynamically selected from a pool using the `Prompt` module (see [Prompt Module](#5.2)). The selection process returns:
- `batched_prompt`: Selected prompt parameters for each sample
- Additional metadata (similarity scores, indices)

**Injection** [models/vit.py:224-244]():

At specified layers (`e_prompt_layer_idx`), E-Prompt is either:
1. **Prefix-tuning mode**: Concatenated with G-Prompt in attention key/value
2. **Token mode**: Concatenated to input sequence as additional tokens

Sources: [models/vit.py:318-344](), [models/vit.py:361-406](), [models/vit.py:209-244]()

---

## Classification Strategies

The ViT supports multiple strategies for extracting features and computing class logits:

```mermaid
graph TD
    Encoder["Encoder Output<br/>[batch, total_seq_len, hidden_size]"]
    
    subgraph "Classifier Modes"
        Token["'token' mode<br/>Extract CLS token<br/>x[:, prompt_len]"]
        GAP["'gap' mode<br/>Global Average Pooling<br/>mean(x, axis=1)"]
        Prompt["'prompt' mode<br/>Average prompt tokens<br/>mean(x[:, :prompt_len], axis=1)"]
        TokenPrompt["'token+prompt' mode<br/>Average CLS + prompts<br/>mean(x[:, :prompt_len+1], axis=1)"]
    end
    
    PreLogits["pre_logits features<br/>[batch, hidden_size]"]
    
    Optional["Optional:<br/>Dense(representation_size)<br/>→ tanh"]
    Norm["Optional:<br/>L2 Normalization"]
    Head["Dense(num_classes)<br/>Classification Head"]
    Temperature["Divide by temperature"]
    Logits["Final Logits<br/>[batch, num_classes]"]
    
    Encoder --> Token
    Encoder --> GAP
    Encoder --> Prompt
    Encoder --> TokenPrompt
    
    Token --> PreLogits
    GAP --> PreLogits
    Prompt --> PreLogits
    TokenPrompt --> PreLogits
    
    PreLogits --> Optional
    Optional --> Norm
    Norm --> Head
    Head --> Temperature
    Temperature --> Logits
```

### Classifier Mode Details

**Implemented in** [models/vit.py:440-460]()

| Mode | Code | Description |
|------|------|-------------|
| `'token'` | `x[:, total_prompt_len]` | Use CLS token (after prompts if present) |
| `'gap'` | `jnp.mean(x, axis=1)` | Global average pooling over all tokens |
| `'prompt'` | `jnp.mean(x[:, :total_prompt_len], axis=1)` | Average over prompt tokens only |
| `'token+prompt'` | `jnp.mean(x[:, :total_prompt_len+1], axis=1)` | Average over CLS + prompts |

**Additional Processing:**

1. **Representation Layer** [models/vit.py:463-467](): Optional Dense layer with tanh activation
2. **Pre-logits Normalization** [models/vit.py:468-471](): L2 normalization if `norm_pre_logits=True`
3. **Classification Head** [models/vit.py:472-476](): Linear projection to `num_classes`
4. **Temperature Scaling** [models/vit.py:477](): Divide logits by temperature for calibration

Sources: [models/vit.py:440-478]()

---

## Checkpoint Loading and Adaptation

### Pretrained Weight Loading

```mermaid
sequenceDiagram
    participant Config as "Experiment Config"
    participant Init as "Model Initialization"
    participant Load as "load_pretrained()"
    participant LoadFn as "load(pretrained_path)"
    participant Inspect as "inspect_params()"
    participant Adapt as "Parameter Adaptation"
    
    Config->>Init: Initialize model with<br/>prompt parameters
    Init->>Init: Create init_params
    Init->>Load: load_pretrained(pretrained_path,<br/>init_params, model_config)
    Load->>LoadFn: Load checkpoint from .npz
    LoadFn-->>Load: Pretrained parameters
    Load->>Inspect: Verify parameter compatibility
    Inspect-->>Load: Validated params
    Load->>Adapt: Adapt head, prompts,<br/>position embeddings
    Adapt-->>Load: Final parameters
    Load-->>Init: Frozen parameters
```

**load_pretrained() Function** [libml/utils_vit.py:121-200]()

**Purpose:** Load and adapt pretrained ViT checkpoint for continual learning with prompts.

**Key Adaptation Steps:**

1. **Load Checkpoint** [libml/utils_vit.py:135-139]():
   - Read .npz file using `load()`
   - Convert to Flax format with `inspect_params()`

2. **Head Replacement** [libml/utils_vit.py:146-151]():
   - Always replace classification head with freshly initialized weights
   - Supports both with/without representation layer

3. **Prompt Initialization** [libml/utils_vit.py:153-161]():
   - Initialize `shared_prompt`, `task_specific_prompt`, or `prompt_pool` parameters
   - Copy from `init_params` if not in checkpoint
   - Initialize prompt keys if using key-based selection

4. **Position Embedding Rescaling** [libml/utils_vit.py:163-198]():
   - Handle different input resolutions via bilinear interpolation
   - Account for additional tokens (CLS, prompts)
   - Interpolate grid positions: `gs_old × gs_old` → `gs_new × gs_new`

**Position Embedding Rescaling Algorithm:**

```python
# Separate CLS token(s) and grid
posemb_tok, posemb_grid = posemb[:, :token_len], posemb[0, token_len:]

# Reshape grid to 2D
gs_old = int(sqrt(len(posemb_grid)))
posemb_grid = posemb_grid.reshape(gs_old, gs_old, -1)

# Zoom using bilinear interpolation
zoom = (gs_new/gs_old, gs_new/gs_old, 1)
posemb_grid = scipy.ndimage.zoom(posemb_grid, zoom, order=1)

# Concatenate back
posemb = concatenate([posemb_tok, posemb_grid], axis=1)
```

Sources: [libml/utils_vit.py:121-200]()

---

### Parameter Inspection Utilities

**inspect_params()** [libml/utils_vit.py:46-78]()

Validates checkpoint parameters against expected model structure:
- Identifies missing parameters (not in checkpoint)
- Identifies extra parameters (in checkpoint but not expected)
- Recovers empty dictionaries for layers without weights
- Raises `ValueError` if critical mismatches found

**recover_tree()** [libml/utils_vit.py:81-107]()

Converts flat parameter dictionary with '/' separators to nested tree structure:
```python
{'a/b/c': value} → {'a': {'b': {'c': value}}}
```

Sources: [libml/utils_vit.py:46-107]()

---

## Integration with Training Pipeline

The Vision Transformer module integrates with the continual learning training loop:

```mermaid
graph LR
    Config["Configuration<br/>configs/*.py"]
    Factory["create_model()<br/>models/vit.py"]
    Init["Model Initialization<br/>with prompts"]
    
    Pretrained["Pretrained Checkpoint<br/>ViT-B_16.npz"]
    LoadUtil["load_pretrained()<br/>libml/utils_vit.py"]
    
    subgraph "Training Loop (train_continual.py)"
        Forward["Forward Pass<br/>model(batch, task_id=t)"]
        Loss["Compute Loss<br/>on logits"]
        Grad["Compute Gradients<br/>only for prompts"]
        Update["Update Prompt Params<br/>Freeze ViT backbone"]
    end
    
    Eval["Evaluation<br/>on all tasks"]
    
    Config --> Factory
    Factory --> Init
    Pretrained --> LoadUtil
    LoadUtil --> Init
    Init --> Forward
    Forward --> Loss
    Loss --> Grad
    Grad --> Update
    Update --> Eval
    Eval -.->|Next task| Forward
```

**Key Points:**

1. **Parameter Freezing**: All ViT backbone parameters (patch embedding, encoder blocks, pre-logits) are frozen during training. Only prompt parameters are trainable.

2. **Task-Specific Inference**: The `task_id` parameter enables task-specific prompt selection in DualPrompt scenarios.

3. **Feature Extraction**: The `'pre_logits'` output can be used for prompt selection and similarity computation.

Sources: [models/vit.py:298-479]()

---

## Code Entity Reference

### Primary Classes

- **VisionTransformer** [models/vit.py:259-479](): Main model class
- **Encoder** [models/vit.py:162-256](): Transformer encoder stack
- **Encoder1DBlock** [models/vit.py:107-159](): Single transformer block
- **MlpBlock** [models/vit.py:72-104](): Feed-forward network
- **AddPositionEmbs** [models/vit.py:41-69](): Positional embedding layer
- **IdentityLayer** [models/vit.py:33-38](): Pass-through layer

### Factory Functions

- **create_model()** [models/vit.py:650-693](): Create model with prompts
- **create_original_vit()** [models/vit.py:696-703](): Create vanilla ViT

### Model Configurations

- **get_b16_config()** [models/vit.py:512-528](): ViT-B/16 config
- **get_b32_config()** [models/vit.py:572-577](): ViT-B/32 config
- **get_l16_config()** [models/vit.py:581-597](): ViT-L/16 config
- **get_l32_config()** [models/vit.py:601-609](): ViT-L/32 config
- **get_h14_config()** [models/vit.py:613-629](): ViT-H/14 config
- **get_s16_config()** [models/vit.py:633-647](): ViT-S/16 config

### Checkpoint Utilities

- **load_pretrained()** [libml/utils_vit.py:121-200](): Load and adapt checkpoint
- **inspect_params()** [libml/utils_vit.py:46-78](): Validate parameters
- **recover_tree()** [libml/utils_vit.py:81-107](): Convert flat to nested dict
- **load()** [libml/utils_vit.py:110-118](): Load .npz checkpoint

### Global Registry

- **MODEL_CONFIGS** [models/vit.py:483](): Dictionary mapping model names to configurations

Sources: [models/vit.py:1-704](), [libml/utils_vit.py:1-201]()

---

# Page: Prompt Module

# Prompt Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [models/prefix_attention.py](models/prefix_attention.py)
- [models/prompt.py](models/prompt.py)

</details>



## Purpose and Scope

This document describes the Prompt module implementation located in [models/prompt.py](). The Prompt module is responsible for managing prompt pools, performing key-based prompt selection, and integrating prompts (or prefixes) into the Vision Transformer. This module is central to both the L2P and DualPrompt methods.

For conceptual explanations of how L2P and DualPrompt use prompts, see [Learning-to-Prompt (L2P)](#3.1) and [DualPrompt](#3.2). For details on how prompts integrate with the Vision Transformer architecture, see [Vision Transformer Module](#5.1). For prefix-tuning attention mechanisms, see [Prefix Attention](#5.3).

---

## Module Overview

The Prompt module provides two main classes:

| Class | Purpose | Location |
|-------|---------|----------|
| `Prompt` | Main module for prompt pooling and selection | [models/prompt.py:109-271]() |
| `Projection` | MLP projection layer for prompt features | [models/prompt.py:94-106]() |

The `Prompt` class operates in two modes:
1. **With Prompt Pool**: Dynamically selects top-k prompts from a pool based on input similarity
2. **Without Prompt Pool**: Uses a fixed set of learnable prompts

**Sources:** [models/prompt.py:109-271]()

---

## Prompt Class Architecture

```mermaid
graph TB
    subgraph "Prompt Module Input"
        XEMBED["x_embed<br/>[B, T, H]<br/>Input embeddings"]
        PMASK["prompt_mask<br/>(optional)"]
        CLS["cls_features<br/>(optional)"]
        LABEL["label<br/>(optional)"]
    end
    
    subgraph "Prompt Class"
        INIT["Prompt Initialization<br/>prompt parameter"]
        KEYINIT["Key Initialization<br/>key parameter (optional)"]
        
        subgraph "Key Computation"
            KEYCALC["Embedding Key Calculation<br/>embedding_key: mean/max/mean_max/cls"]
            KEYNORM["L2 Normalize<br/>l2_normalize()"]
        end
        
        subgraph "Selection Logic"
            SIM["Similarity Computation<br/>matmul(prompt_key_norm, x_embed_norm)"]
            TOPK["Top-K Selection<br/>jax.lax.top_k()"]
            BATCH["Batchwise Selection<br/>(optional majority vote)"]
        end
        
        subgraph "Prompt Gathering"
            GATHER["Gather Selected Prompts<br/>jnp.take()"]
            RESHAPE["Reshape for Layers<br/>(num_layers, bs, ...)"]
        end
    end
    
    subgraph "Output Dictionary"
        BPROMPT["batched_prompt<br/>Selected prompts per layer"]
        IDX["prompt_idx<br/>Selected indices"]
        SKEY["selected_key<br/>Selected key vectors"]
        RSIM["reduce_sim<br/>Pull constraint loss"]
    end
    
    XEMBED --> KEYCALC
    CLS --> KEYCALC
    KEYCALC --> KEYNORM
    
    INIT --> SIM
    KEYINIT --> SIM
    KEYNORM --> SIM
    
    SIM --> TOPK
    TOPK --> BATCH
    PMASK --> BATCH
    BATCH --> GATHER
    
    INIT --> GATHER
    GATHER --> RESHAPE
    RESHAPE --> BPROMPT
    
    BATCH --> IDX
    TOPK --> SKEY
    KEYNORM --> RSIM
    
    style INIT fill:#f9f9f9
    style KEYINIT fill:#f9f9f9
    style BPROMPT fill:#e8f5e9
```

**Diagram: Prompt Module Architecture and Data Flow**

The `Prompt` class takes input embeddings and produces a dictionary containing selected prompts and auxiliary information for training.

**Sources:** [models/prompt.py:109-271]()

---

## Key Configuration Parameters

The `Prompt` class is configured with the following attributes:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `length` | int | Required | Length of each prompt (number of tokens) |
| `embedding_key` | str | "mean" | Method for computing embedding keys: "mean", "max", "mean_max", "cls" |
| `prompt_init` | Initializer | `uniform()` | Initializer for prompt parameters |
| `prompt_pool` | bool | False | Whether to use a prompt pool with selection |
| `prompt_key` | bool | False | Whether to use separate learnable key parameters |
| `pool_size` | int | None | Size of the prompt pool (number of prompts) |
| `top_k` | int | None | Number of prompts to select from pool |
| `batchwise_prompt` | bool | False | Use majority vote to select same prompts for entire batch |
| `prompt_key_init` | str | "zero" | Initialization for prompt keys: "zero" or "uniform" |
| `num_layers` | int | 1 | Number of transformer layers to add prompts to |
| `use_prefix_tune_for_e_prompt` | bool | False | Use prefix-tuning format instead of prepending tokens |
| `num_heads` | int | -1 | Number of attention heads (required for prefix-tuning) |
| `same_key_value` | bool | False | Use same parameters for key and value prefixes |

**Sources:** [models/prompt.py:135-149]()

---

## Prompt Pool Architecture

When `prompt_pool=True`, the module maintains a pool of prompts and dynamically selects the most relevant ones based on input similarity.

### Pool Initialization

The prompt pool is stored as a parameter with shape depending on the configuration:

**Standard Prompt Format** (`use_prefix_tune_for_e_prompt=False`):
```
prompt: [num_layers, pool_size, length, embed_dim]
```

**Prefix-Tuning Format** (`use_prefix_tune_for_e_prompt=True`):
```
prompt: [num_layers, 2, pool_size, length, num_heads, embed_dim // num_heads]
```

Where the dimension of size 2 represents separate key and value prefixes.

**Sources:** [models/prompt.py:160-175]()

```mermaid
graph LR
    subgraph "Without Prompt Pool"
        FIXED["Fixed Prompt<br/>[num_layers, length, embed_dim]"]
        EXPAND1["expand_to_batch()"]
        OUT1["batched_prompt<br/>[num_layers, bs, length, embed_dim]"]
        FIXED --> EXPAND1 --> OUT1
    end
    
    subgraph "With Prompt Pool - Standard"
        POOL["Prompt Pool<br/>[num_layers, pool_size, length, embed_dim]"]
        SELECT["Selection Logic<br/>Top-k based on similarity"]
        TAKE["jnp.take()"]
        RESHAPE1["Reshape<br/>[num_layers, bs, top_k*length, embed_dim]"]
        
        POOL --> SELECT
        SELECT --> TAKE
        TAKE --> RESHAPE1
    end
    
    subgraph "With Prompt Pool - Prefix"
        POOLP["Prompt Pool<br/>[num_layers, 2, pool_size, length,<br/>num_heads, head_dim]"]
        SELECTP["Selection Logic<br/>Top-k based on similarity"]
        TAKEP["jnp.take()"]
        RESHAPEP["Reshape<br/>[num_layers, bs, 2, top_k*length,<br/>num_heads, head_dim]"]
        
        POOLP --> SELECTP
        SELECTP --> TAKEP
        TAKEP --> RESHAPEP
    end
```

**Diagram: Prompt Pool Architecture Variants**

**Sources:** [models/prompt.py:160-268]()

---

## Key-Based Selection Mechanism

The prompt selection process uses cosine similarity between input embeddings and prompt keys.

### Embedding Key Calculation

The input embeddings are first reduced to a single vector per batch element using one of four methods:

```mermaid
flowchart TD
    XEMBED["x_embed: [bs, seq_len, embed_dim]"]
    
    MEAN["Mean Pooling<br/>jnp.mean(x_embed, axis=1)"]
    MAX["Max Pooling<br/>jnp.max(x_embed, axis=1)"]
    MEANMAX["Mean-Max Pooling<br/>max + 2*mean"]
    CLS["CLS Token Features<br/>cls_features"]
    
    CHOICE{"embedding_key?"}
    
    XEMBED --> CHOICE
    CHOICE -->|"mean"| MEAN
    CHOICE -->|"max"| MAX
    CHOICE -->|"mean_max"| MEANMAX
    CHOICE -->|"cls"| CLS
    
    MEAN --> OUT["x_embed_mean<br/>[bs, embed_dim]"]
    MAX --> OUT
    MEANMAX --> OUT
    CLS --> OUT
    
    OUT --> NORM["l2_normalize()"]
    NORM --> RESULT["x_embed_norm<br/>[bs, embed_dim]"]
```

**Diagram: Embedding Key Calculation Methods**

**Sources:** [models/prompt.py:178-191]()

### Prompt Key Generation

Prompt keys can be either **learned** or **derived from prompts**:

**Learned Keys** (`prompt_key=True`):
- Shape: `[pool_size, embed_dim]`
- Initialized with zeros or uniform distribution
- Updated during training

**Derived Keys** (`prompt_key=False`):
- Computed as mean of prompts: `jnp.mean(prompt, axis=[0, 2])`
- Only compatible with standard (non-prefix) format
- Not separately updated

**Sources:** [models/prompt.py:193-202]()

### Similarity Computation and Selection

```mermaid
sequenceDiagram
    participant PK as prompt_key<br/>[pool_size, embed_dim]
    participant XE as x_embed_mean<br/>[bs, embed_dim]
    participant Norm as l2_normalize
    participant Sim as Similarity Matrix
    participant TopK as Top-K Selection
    participant BW as Batchwise Vote<br/>(optional)
    participant Idx as Final Indices
    
    PK->>Norm: Normalize keys
    XE->>Norm: Normalize embeddings
    Norm->>Sim: matmul(prompt_key_norm, x_embed_norm.T)
    Note over Sim: Shape: [bs, pool_size]
    
    Sim->>TopK: jax.lax.top_k(sim, top_k)
    TopK->>Idx: idx: [bs, top_k]
    
    alt batchwise_prompt=True
        Idx->>BW: Find unique indices
        BW->>BW: Count occurrences
        BW->>BW: Select top_k most common
        BW->>Idx: Override with majority: [bs, top_k]
    end
    
    alt prompt_mask provided
        Note over Idx: Use prompt_mask instead
    end
```

**Diagram: Similarity-Based Selection Process**

The selection process:
1. L2-normalize both prompt keys and input embeddings [models/prompt.py:204-205]()
2. Compute cosine similarity via matrix multiplication [models/prompt.py:207-209]()
3. Select top-k prompts per batch element [models/prompt.py:210]()
4. Optionally apply batchwise selection (majority vote) [models/prompt.py:211-216]()
5. Allow override with `prompt_mask` if provided [models/prompt.py:218-219]()

**Sources:** [models/prompt.py:204-220]()

---

## Prefix-Tuning Support

When `use_prefix_tune_for_e_prompt=True`, the module generates prompts in a format compatible with prefix-tuning attention (see [Prefix Attention](#5.3)).

### Prefix Format

Instead of prepending tokens to the sequence, prefix-tuning injects learned parameters into the key and value projections of attention layers.

**Standard Format**: Prompts prepended as tokens
```
[B, prompt_length, embed_dim] + [B, seq_length, embed_dim]
→ [B, prompt_length + seq_length, embed_dim]
```

**Prefix Format**: Separate key/value parameters per head
```
[B, 2, prompt_length, num_heads, head_dim]
→ Inserted into attention's key and value tensors
```

**Sources:** [models/prompt.py:161-171](), [models/prompt.py:225-232]()

### Prefix Prompt Shape Transformation

```mermaid
flowchart TD
    subgraph "Initialization"
        PARAM["Prompt Parameter<br/>[num_layers, 2, pool_size, length,<br/>num_heads, head_dim]"]
    end
    
    subgraph "Selection"
        TAKE["jnp.take(prompt, idx, axis=2)<br/>Select based on indices"]
        TAKEN["Selected Prompts<br/>[num_layers, bs, 2, top_k, length,<br/>num_heads, head_dim]"]
    end
    
    subgraph "Reshaping"
        RESHAPE["Reshape<br/>Merge top_k and length"]
        FINAL["batched_prompt<br/>[num_layers, bs, 2, top_k*length,<br/>num_heads, head_dim]"]
    end
    
    subgraph "Usage in Attention"
        SPLIT["Split dimension 2"]
        KEY["Key Prefix<br/>[bs, top_k*length, num_heads, head_dim]"]
        VAL["Value Prefix<br/>[bs, top_k*length, num_heads, head_dim]"]
        CONCAT["Concatenate to attention K/V"]
    end
    
    PARAM --> TAKE
    TAKE --> TAKEN
    TAKEN --> RESHAPE
    RESHAPE --> FINAL
    FINAL --> SPLIT
    SPLIT --> KEY
    SPLIT --> VAL
    KEY --> CONCAT
    VAL --> CONCAT
```

**Diagram: Prefix-Tuning Prompt Transformation Pipeline**

The prefix format is consumed by `MultiHeadDotProductAttention` in [models/prefix_attention.py:131-136](), where key and value prefixes are concatenated to the projected key and value tensors.

**Sources:** [models/prompt.py:225-232](), [models/prefix_attention.py:131-136]()

---

## Output Dictionary

The `Prompt.__call__()` method returns a dictionary containing multiple outputs:

| Key | Shape | Description |
|-----|-------|-------------|
| `batched_prompt` | `[num_layers, bs, ...]` | Selected prompts for each layer and batch element |
| `prompt_idx` | `[bs, top_k]` | Indices of selected prompts |
| `selected_key` | `[bs, top_k, embed_dim]` | Key vectors of selected prompts |
| `prompt_key_norm` | `[pool_size, embed_dim]` | All prompt keys (normalized) |
| `x_embed_norm` | `[bs, embed_dim]` | Input embedding keys (normalized) |
| `sim` | `[bs, pool_size]` | Similarity matrix between inputs and all prompts |
| `reduce_sim` | scalar | Pull constraint loss term for training |

The `reduce_sim` term implements a pull-constraint loss that encourages selected prompts to be similar to the input:

```
reduce_sim = sum(selected_key * x_embed_norm) / batch_size
```

This is typically used as an auxiliary loss during training to improve prompt selection.

**Sources:** [models/prompt.py:158-270](), [models/prompt.py:246-250]()

---

## Helper Functions

The module provides several utility functions:

### l2_normalize

```python
def l2_normalize(x, axis=None, epsilon=1e-12)
```

Performs L2 normalization with numerical stability by using `jax.lax.rsqrt` instead of division.

**Sources:** [models/prompt.py:31-35]()

### prepend_prompt

```python
def prepend_prompt(prompt: Array, x_embed: Array) -> Array
```

Concatenates prompt tokens to the beginning of input embeddings along the sequence dimension.

- Input: `prompt` [B, P, H], `x_embed` [B, T, H]
- Output: [B, P + T, H]

**Sources:** [models/prompt.py:38-48]()

### reinit_from_sample_of_embeddings

```python
def reinit_from_sample_of_embeddings(rng: Array, shape: Sequence[int], embeddings: Array)
```

Initializes prompt parameters by sampling vectors from an embedding table (e.g., token embeddings). Useful for warm-starting prompts.

- Samples without replacement (or with replacement if `shape[0] > embeddings.shape[0]`)
- Validates shape compatibility

**Sources:** [models/prompt.py:51-84]()

### expand_to_batch

```python
def expand_to_batch(x: Array, batch_size: int, axis=0)
```

Expands an unbatched array to the specified batch size by tiling along the batch axis.

**Sources:** [models/prompt.py:87-91]()

---

## Projection Class

The `Projection` class is a simple MLP for transforming prompt features:

```python
class Projection(nn.Module):
  feature_list: Any
  activation: Any = nn.tanh
```

It applies a sequence of dense layers with activation functions. This can be used to project prompt keys or embeddings into a different feature space.

**Usage Example Configuration**:
```python
Projection(feature_list=[512, 256], activation=nn.tanh)
```

This would create a 2-layer MLP: embed_dim → 512 → 256, with tanh activation after each layer.

**Sources:** [models/prompt.py:94-106]()

---

## Integration with Vision Transformer

The `Prompt` module integrates with the Vision Transformer in the following way:

```mermaid
sequenceDiagram
    participant VIT as VisionTransformer
    participant PMod as Prompt Module
    participant Enc as Encoder
    participant Blk as Encoder1DBlock
    participant Attn as Attention
    
    VIT->>VIT: Patch embedding + pos encoding
    VIT->>PMod: __call__(x_embed)
    PMod->>PMod: Select prompts based on x_embed
    PMod-->>VIT: res dict with batched_prompt
    
    loop For each layer
        VIT->>Blk: Forward pass with x_embed
        
        alt Standard Prompt
            VIT->>VIT: Prepend prompt tokens to x_embed
            VIT->>Blk: x_embed with prompts
        end
        
        alt Prefix-Tuning
            VIT->>Attn: Pass prefix as parameter
            Attn->>Attn: Concatenate prefix to K/V
        end
        
        Blk-->>VIT: Updated x_embed
    end
    
    VIT->>VIT: Classification head
```

**Diagram: Prompt Integration in Vision Transformer**

For standard prompts (E-Prompt in L2P), prompt tokens are prepended to the sequence at specific layers. For prefix-tuning (G-Prompt in DualPrompt), prefixes are passed to the attention mechanism and concatenated to key/value tensors.

**Sources:** [models/prompt.py:109-271](), [models/prefix_attention.py:131-136]()

---

## Code Example: Typical Usage

Here's how the `Prompt` module is typically instantiated and used (conceptual example based on configuration):

**L2P Configuration** (E-Prompt only):
```python
prompt_module = Prompt(
    length=5,                    # 5 prompt tokens
    embedding_key='mean',        # Use mean pooling
    prompt_pool=True,           # Enable prompt pool
    pool_size=100,              # 100 prompts in pool
    top_k=5,                    # Select top 5
    prompt_key=True,            # Learnable keys
    num_layers=12,              # Add to all 12 layers
    use_prefix_tune_for_e_prompt=False
)

# During forward pass
res = prompt_module(x_embed=patch_embeddings, 
                   cls_features=cls_token_features)
batched_prompt = res['batched_prompt']  # [12, bs, 5*5, 768]
reduce_sim = res['reduce_sim']          # Pull constraint loss
```

**DualPrompt Configuration** (Prefix-tuning for G-Prompt):
```python
g_prompt = Prompt(
    length=5,
    prompt_pool=False,          # No pool for G-Prompt
    num_layers=12,
    use_prefix_tune_for_e_prompt=True,
    num_heads=12,
    same_key_value=False
)

# Returns prefix-format prompts
res = g_prompt(x_embed=patch_embeddings)
batched_prompt = res['batched_prompt']  # [12, bs, 2, 5, 12, 64]
```

**Sources:** [models/prompt.py:109-271]()

---

## Summary

The Prompt module provides a flexible framework for:
- **Dynamic Prompt Selection**: Using key-based similarity matching to select relevant prompts from a pool
- **Multiple Prompt Formats**: Supporting both token-prepending and prefix-tuning approaches
- **Multi-Layer Integration**: Adding prompts to multiple transformer layers simultaneously
- **Training Constraints**: Computing auxiliary losses (pull constraint) to improve selection quality

This design enables both L2P (single E-Prompt pool) and DualPrompt (G-Prompt + E-Prompt) methods to share the same underlying implementation while supporting different configurations.

**Sources:** [models/prompt.py:1-272]()

---

# Page: Prefix Attention

# Prefix Attention

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [models/prefix_attention.py](models/prefix_attention.py)
- [models/vit.py](models/vit.py)

</details>



## Purpose and Scope

This page documents the prefix-tuning attention mechanism implemented in [models/prefix_attention.py](). Prefix attention enables the insertion of learnable key and value prefixes into the attention mechanism, allowing the model to condition its behavior on task-specific or shared prompt parameters without modifying the input sequence directly.

For information about the prompt pool and E-Prompt selection mechanisms, see [Prompt Module](#5.2). For the overall Vision Transformer architecture, see [Vision Transformer Module](#5.1). For high-level explanations of L2P and DualPrompt methods, see [Learning-to-Prompt](#3.1) and [DualPrompt](#3.2).

---

## Overview

Prefix-tuning is an efficient parameter-tuning method where learnable prefix parameters are prepended to the key and value matrices in the attention mechanism. Unlike traditional prompting that prepends tokens to the input sequence, prefix-tuning directly modifies the attention computation by extending the key-value pairs that queries attend to.

In this codebase, prefix attention is primarily used to implement:
- **G-Prompt (General/Shared Prompt)**: Task-invariant prompts in DualPrompt that are shared across all tasks
- **E-Prompt (Expert Prompt)**: Task-specific prompts when `use_prefix_tune_for_e_prompt` is enabled

**Key Characteristics:**
- Prefixes are inserted at the attention layer level, not the input sequence level
- Prefixes extend the sequence length only within the attention computation
- The output sequence length remains unchanged
- Prefixes can be shared across layers or layer-specific

Sources: [models/prefix_attention.py:1-201](), [models/vit.py:318-344]()

---

## Implementation Details

### The MultiHeadDotProductAttention Class

The core implementation resides in the `MultiHeadDotProductAttention` class, which extends standard multi-head attention with prefix support.

```mermaid
graph TB
    subgraph "MultiHeadDotProductAttention.__call__"
        INPUT["inputs_q, inputs_kv<br/>[batch, seq_len, features]"]
        DENSE["Dense Projections<br/>Query, Key, Value"]
        Q["query<br/>[batch, seq_len, num_heads, head_dim]"]
        K["key<br/>[batch, seq_len, num_heads, head_dim]"]
        V["value<br/>[batch, seq_len, num_heads, head_dim]"]
        
        PREFIX_CHECK{"self.prefix<br/>is not None?"}
        PREFIX_EXTRACT["Extract key_prefix, value_prefix<br/>prefix[0], prefix[1]"]
        CONCAT_K["key = concatenate([key_prefix, key])<br/>axis=-3 (seq dimension)"]
        CONCAT_V["value = concatenate([value_prefix, value])<br/>axis=-3 (seq dimension)"]
        
        K_EXTENDED["extended key<br/>[batch, prefix_len + seq_len, num_heads, head_dim]"]
        V_EXTENDED["extended value<br/>[batch, prefix_len + seq_len, num_heads, head_dim]"]
        
        ATTENTION["dot_product_attention(query, key, value)"]
        OUTPUT["DenseGeneral output projection<br/>[batch, seq_len, features]"]
    end
    
    INPUT --> DENSE
    DENSE --> Q
    DENSE --> K
    DENSE --> V
    
    K --> PREFIX_CHECK
    V --> PREFIX_CHECK
    
    PREFIX_CHECK -->|"Yes"| PREFIX_EXTRACT
    PREFIX_CHECK -->|"No"| ATTENTION
    
    PREFIX_EXTRACT --> CONCAT_K
    PREFIX_EXTRACT --> CONCAT_V
    
    CONCAT_K --> K_EXTENDED
    CONCAT_V --> V_EXTENDED
    
    Q --> ATTENTION
    K_EXTENDED --> ATTENTION
    V_EXTENDED --> ATTENTION
    
    ATTENTION --> OUTPUT
```

**Prefix Concatenation Logic** ([models/prefix_attention.py:131-136]()):

```python
if self.prefix is not None:
    key_prefix = self.prefix[0]
    value_prefix = self.prefix[1]
    key = jnp.concatenate([key_prefix, key], axis=-3)  # seq length dimension
    value = jnp.concatenate([value_prefix, value], axis=-3)
```

The `axis=-3` refers to the sequence length dimension in the tensor with shape `[batch, seq_len, num_heads, head_dim]`.

Sources: [models/prefix_attention.py:41-201](), [models/prefix_attention.py:131-136]()

---

### Prefix Structure and Shape

Prefixes have a specific structure to match the multi-head attention format:

| Component | Shape | Description |
|-----------|-------|-------------|
| **Full Prefix** | `[2, prefix_len, num_heads, head_dim]` | Complete prefix with key and value |
| **Key Prefix** | `[prefix_len, num_heads, head_dim]` | `prefix[0]` - Keys for attention |
| **Value Prefix** | `[prefix_len, num_heads, head_dim]` | `prefix[1]` - Values for attention |
| **After Batch Expansion** | `[batch_size, 2, prefix_len, num_heads, head_dim]` | Prefix repeated for each batch element |
| **Key/Value After Concat** | `[batch_size, prefix_len + seq_len, num_heads, head_dim]` | Extended sequence for attention |

**Initialization in VisionTransformer** ([models/vit.py:332-341]()):

For standard prefix initialization:
```python
prefix = self.param(
    'prefix', nn.initializers.uniform(),
    (n_layers, 2, g_prompt_length, n_heads, embedding_size))
```

For shared key-value prefix (when `same_key_value=True`):
```python
prefix = self.param(
    'prefix', nn.initializers.uniform(),
    (n_layers, 1, g_prompt_length, n_heads, embedding_size))
prefix = jnp.tile(prefix, (1, 2, 1, 1, 1))  # Duplicate for key and value
```

Sources: [models/vit.py:318-344](), [models/prefix_attention.py:41-80]()

---

### Attention Computation with Prefixes

```mermaid
sequenceDiagram
    participant Q as Query Tokens<br/>[B, L, H, D]
    participant K as Key Tokens<br/>[B, L, H, D]
    participant V as Value Tokens<br/>[B, L, H, D]
    participant P as Prefix<br/>[B, 2, P, H, D]
    participant A as Attention Function
    participant O as Output<br/>[B, L, F]
    
    Note over Q,V: Dense Projections
    Q->>A: query [B, L, H, D]
    K->>P: key [B, L, H, D]
    V->>P: value [B, L, H, D]
    
    Note over P: Extract prefix[0] and prefix[1]
    P->>K: Concatenate key_prefix [B, P, H, D]
    P->>V: Concatenate value_prefix [B, P, H, D]
    
    Note over K: Extended key [B, P+L, H, D]
    Note over V: Extended value [B, P+L, H, D]
    
    K->>A: extended_key
    V->>A: extended_value
    
    Note over A: dot_product_attention<br/>Q @ K^T / sqrt(D)<br/>softmax @ V
    Note over A: Query attends to<br/>prefix + tokens
    
    A->>O: attention_output [B, L, H, D]
    O->>O: DenseGeneral projection
    
    Note over O: Final output [B, L, F]<br/>Prefix not in output seq
```

**Legend:**
- B = batch_size
- L = sequence_length
- P = prefix_length
- H = num_heads
- D = head_dim
- F = output_features

The key insight is that queries attend to an extended key-value sequence (prefix + tokens), but the output retains the original sequence length `L`. The prefix provides additional context without modifying the input or output dimensions.

Sources: [models/prefix_attention.py:82-200]()

---

## Integration with Vision Transformer

### Encoder Integration Flow

```mermaid
graph TD
    subgraph "VisionTransformer.__call__"
        INIT_PREFIX["Initialize prefix parameters<br/>shape: [n_layers, 2, prefix_len, n_heads, head_dim]"]
        CONFIG["Check prefix_params config<br/>use_prefix_tune_for_g_prompt"]
    end
    
    subgraph "Encoder.__call__"
        LOOP_START["For each layer (0 to num_layers)"]
        CHECK_G{"Layer in<br/>g_prompt_layer_idx?"}
        EXPAND["expand_to_batch(prefix[layer])<br/>Add batch dimension"]
        PREFIX_LAYER["prefix_layer = expanded prefix<br/>[batch, 2, prefix_len, n_heads, head_dim]"]
        
        CHECK_E{"Layer in<br/>e_prompt_layer_idx?"}
        CONCAT_PREFIX["Concatenate G-Prompt and E-Prompt<br/>along prefix_len dimension"]
        
        ENCODER_BLOCK["Encoder1DBlock(prefix_layer=prefix_layer)"]
    end
    
    subgraph "Encoder1DBlock.__call__"
        MHSA["MultiHeadDotProductAttention<br/>prefix=self.prefix_layer"]
    end
    
    subgraph "MultiHeadDotProductAttention.__call__"
        APPLY_PREFIX["Concatenate prefix to key/value<br/>if prefix is not None"]
    end
    
    INIT_PREFIX --> CONFIG
    CONFIG --> LOOP_START
    LOOP_START --> CHECK_G
    
    CHECK_G -->|"Yes"| EXPAND
    CHECK_G -->|"No"| CHECK_E
    EXPAND --> PREFIX_LAYER
    PREFIX_LAYER --> CHECK_E
    
    CHECK_E -->|"Yes (prefix)"| CONCAT_PREFIX
    CHECK_E -->|"No"| ENCODER_BLOCK
    CONCAT_PREFIX --> ENCODER_BLOCK
    
    ENCODER_BLOCK --> MHSA
    MHSA --> APPLY_PREFIX
```

Sources: [models/vit.py:318-344](), [models/vit.py:209-253](), [models/vit.py:142-149]()

---

### Batch Expansion

Before passing prefixes to the attention layer, they must be expanded to match the batch dimension. This is handled by the `expand_to_batch` utility function.

**Expansion Logic** ([models/prefix_attention.py:35-38]()):

```python
def expand_to_batch(x: Array, batch_size: int):
    """Expand unbatched `x` to the specified batch_size`."""
    return jnp.tile(
        jnp.expand_dims(x, axis=0), [batch_size] + [1 for _ in x.shape])
```

**Usage in Encoder** ([models/vit.py:220-221]()):

```python
prefix_layer = self.prefix[lyr]
# batch it here
prefix_layer = prompt.expand_to_batch(
    prefix_layer, batch_size=x.shape[0], axis=1)
```

| Stage | Shape | Notes |
|-------|-------|-------|
| **Original Prefix** | `[2, P, H, D]` | Layer-specific prefix |
| **After expand_dims** | `[1, 2, P, H, D]` | Add batch dimension |
| **After tile** | `[B, 2, P, H, D]` | Replicated for all batch elements |

This ensures that all examples in a batch share the same prefix parameters, which is appropriate for G-Prompt (task-invariant prompts).

Sources: [models/prefix_attention.py:35-38](), [models/vit.py:218-221]()

---

### Layer-Specific Prefix Assignment

The encoder iterates through layers and selectively applies prefixes based on configuration:

**G-Prompt Application** ([models/vit.py:212-222]()):

```python
if (self.prefix is not None) and (lyr in self.g_prompt_layer_idx):
    if not self.use_prefix_tune_for_g_prompt:
        # Traditional prompting (prepend to sequence)
        batched_prompt = self.prefix[lyr]
        batched_prompt = prompt.expand_to_batch(
            batched_prompt, batch_size=x.shape[0])
    else:
        # Prefix-tuning (insert into attention)
        prefix_layer = self.prefix[lyr]
        prefix_layer = prompt.expand_to_batch(
            prefix_layer, batch_size=x.shape[0], axis=1)
```

**E-Prompt Concatenation** ([models/vit.py:229-235]()):

```python
if self.use_prefix_tune_for_e_prompt:
    if prefix_layer is not None:
        # concatenate shared prompt/prefix with this prefix
        prefix_layer = jnp.concatenate(
            [prefix_layer, self.prompt[prompt_counter]], axis=-3)
    else:
        prefix_layer = self.prompt[prompt_counter]
```

The concatenation along `axis=-3` (prefix_len dimension) allows G-Prompt and E-Prompt to coexist in the same attention computation.

Sources: [models/vit.py:209-245]()

---

## Use Cases

### G-Prompt (Task-Invariant Prompts)

G-Prompt is the primary use case for prefix attention in this codebase. It implements task-invariant prompts that are shared across all tasks in continual learning.

**Configuration Parameters:**
- `use_g_prompt`: Enable G-Prompt
- `g_prompt_length`: Number of prefix tokens (typically 5-20)
- `g_prompt_layer_idx`: List of layer indices to apply G-Prompt (e.g., `[0, 1, 2, 3, 4]`)
- `use_prefix_tune_for_g_prompt`: Use prefix-tuning (True) or sequence prepending (False)
- `same_key_value`: Share the same parameters for key and value prefixes

**Typical Configuration** (from DualPrompt configs):
```python
config.use_g_prompt = True
config.g_prompt_length = 5
config.g_prompt_layer_idx = [0, 1, 2, 3, 4]
config.use_prefix_tune_for_g_prompt = True
config.same_key_value_for_shared = True
```

Sources: [models/vit.py:675-682]()

---

### E-Prompt with Prefix-Tuning

E-Prompt can optionally use prefix-tuning instead of traditional sequence prepending. When enabled, E-Prompt prefixes are concatenated with G-Prompt prefixes.

**Configuration Parameters:**
- `use_e_prompt`: Enable E-Prompt
- `use_prefix_tune_for_e_prompt`: Use prefix-tuning for E-Prompt
- `same_key_value_for_pool`: Share key and value parameters for E-Prompt pool
- `e_prompt_layer_idx`: Layers to apply E-Prompt

**Combined G-Prompt and E-Prompt:**

```mermaid
graph LR
    subgraph "Layer N Attention"
        GP["G-Prompt Prefix<br/>[B, 2, G, H, D]"]
        EP["E-Prompt Prefix<br/>[B, 2, E, H, D]"]
        CONCAT["Concatenated Prefix<br/>[B, 2, G+E, H, D]"]
        K["Key Tokens<br/>[B, L, H, D]"]
        EXTENDED["Extended Key<br/>[B, G+E+L, H, D]"]
    end
    
    GP --> CONCAT
    EP --> CONCAT
    CONCAT --> EXTENDED
    K --> EXTENDED
```

**Legend:**
- G = g_prompt_length
- E = e_prompt_length (from selected pool entries)
- L = sequence_length

The final key/value tensors contain both G-Prompt (shared) and E-Prompt (task-specific) prefixes, followed by the original token representations.

Sources: [models/vit.py:229-235](), [models/vit.py:368-372]()

---

## Configuration Reference

### Prefix Parameters in VisionTransformer

The `VisionTransformer` class accepts `prefix_params` dictionary with the following structure:

| Parameter | Type | Description |
|-----------|------|-------------|
| `g_prompt_length` | int | Number of prefix tokens per layer |
| `g_prompt_layer_idx` | List[int] | Layer indices to apply G-Prompt (0-indexed) |
| `use_prefix_tune_for_g_prompt` | bool | True: use prefix-tuning; False: prepend to sequence |
| `same_key_value` | bool | Share parameters between key and value prefixes |

**Initialization in create_model** ([models/vit.py:675-682]()):

```python
if config.get('use_g_prompt'):
    prefix_params = {}
    prefix_params['g_prompt_length'] = config.g_prompt_length
    prefix_params['g_prompt_layer_idx'] = config.g_prompt_layer_idx
    prefix_params['same_key_value'] = config.get('same_key_value_for_shared')
    prefix_params['use_prefix_tune_for_g_prompt'] = config.get(
        'use_prefix_tune_for_g_prompt')
    model_config['prefix_params'] = prefix_params
```

Sources: [models/vit.py:675-682](), [models/vit.py:291-296]()

---

### MultiHeadDotProductAttention Attributes

| Attribute | Type | Default | Description |
|-----------|------|---------|-------------|
| `num_heads` | int | Required | Number of attention heads |
| `dtype` | Dtype | `jnp.float32` | Computation dtype |
| `qkv_features` | Optional[int] | None | Dimension of Q/K/V (defaults to input dim) |
| `out_features` | Optional[int] | None | Output dimension (defaults to input dim) |
| `dropout_rate` | float | 0.0 | Dropout rate for attention weights |
| `deterministic` | Optional[bool] | None | Disable dropout when True |
| `kernel_init` | Callable | `default_kernel_init` | Kernel initializer |
| `bias_init` | Callable | `zeros` | Bias initializer |
| `use_bias` | bool | True | Use bias in dense layers |
| `prefix` | Any | None | Prefix parameters `[2, prefix_len, num_heads, head_dim]` |

Sources: [models/prefix_attention.py:41-80]()

---

## Key Differences: Prefix-Tuning vs Sequence Prepending

| Aspect | Prefix-Tuning | Sequence Prepending |
|--------|---------------|---------------------|
| **Insertion Point** | Inside attention (K/V tensors) | Before encoder (input sequence) |
| **Output Sequence Length** | Unchanged (still L) | Increased (L + prefix_len) |
| **Parameter Shape** | `[2, prefix_len, num_heads, head_dim]` | `[prefix_len, hidden_size]` |
| **Flexibility** | Key and value can differ | Single representation |
| **Used By** | G-Prompt (default), E-Prompt (optional) | Alternative for both prompts |
| **Config Flag** | `use_prefix_tune_for_g_prompt=True` | `use_prefix_tune_for_g_prompt=False` |

**When to Use Each:**

- **Prefix-Tuning**: Default and recommended. More parameter-efficient and doesn't increase sequence length.
- **Sequence Prepending**: Alternative approach that may be conceptually simpler but less efficient.

Sources: [models/vit.py:212-244](), [models/prefix_attention.py:131-136]()

---

## Implementation Notes

1. **Axis Conventions**: The sequence length dimension is at `axis=-3` in the tensor shape `[batch, seq_len, num_heads, head_dim]`. This is why concatenation uses `axis=-3`.

2. **Batch Sharing**: All examples in a batch share the same prefix parameters. This is appropriate for task-level prompts but means instance-specific conditioning requires different mechanisms.

3. **No Prefix Mask**: Unlike some prefix-tuning implementations, this codebase does not use special attention masks for prefixes. Prefixes attend to themselves and to all tokens.

4. **Layer Selectivity**: Prefixes can be applied to specific layers via `g_prompt_layer_idx` and `e_prompt_layer_idx`. This allows fine-grained control over where conditioning occurs.

5. **Memory Efficiency**: Using `same_key_value=True` reduces parameters by 50% for prefixes, with minimal impact on performance for many tasks.

Sources: [models/prefix_attention.py:131-136](), [models/vit.py:332-341]()

---

# Page: ResNet Baseline

# ResNet Baseline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [models/resnet_v1.py](models/resnet_v1.py)

</details>



## Purpose and Scope

This page documents the ResNet V1 baseline implementation in [models/resnet_v1.py](). ResNet serves as a comparison baseline for evaluating the effectiveness of prompt-based continual learning methods (L2P and DualPrompt). Unlike the Vision Transformer models that use frozen backbones with learnable prompts, the ResNet baseline trains the entire network end-to-end for each task.

For information about the Vision Transformer implementation, see [Vision Transformer Module](#5.1). For details on prompt-based methods, see [Prompt Module](#5.2).

**Sources:** [models/resnet_v1.py:1-221]()

## Overview

The ResNet baseline provides a standard deep learning approach to continual learning without prompt mechanisms. This implementation is based on the original "Deep Residual Learning for Image Recognition" paper by He et al. (2015) and is implemented using Flax (JAX's neural network library).

The baseline serves two purposes:
1. **Performance comparison**: Establishes a reference point for evaluating prompt-based methods
2. **Architecture diversity**: Validates that continual learning improvements are not specific to Vision Transformers

**Sources:** [models/resnet_v1.py:16-19]()

## Architecture Components

### Component Hierarchy

```mermaid
graph TD
    subgraph "Factory Layer"
        CREATE["create_model()<br/>Line 210"]
    end
    
    subgraph "Model Variants"
        R18["ResNet18<br/>Line 188"]
        R18HE["ResNet18_he<br/>Line 190"]
        R34["ResNet34<br/>Line 196"]
        R50["ResNet50<br/>Line 198"]
        R101["ResNet101<br/>Line 200"]
        R152["ResNet152<br/>Line 202"]
        R200["ResNet200<br/>Line 204"]
        SMALL["SmallInput_ResNet18<br/>Line 206"]
    end
    
    subgraph "Core Architecture"
        RESNET["ResNet<br/>Line 111"]
        STAGE["ResNetStage<br/>Line 90"]
        BASIC["ResNetBlock<br/>Line 31"]
        BOTTLE["BottleneckResNetBlock<br/>Line 61"]
    end
    
    subgraph "Building Blocks"
        CONV1["Conv1x1<br/>Line 27"]
        CONV3["Conv3x3<br/>Line 28"]
        BN["BatchNorm"]
    end
    
    CREATE --> R18
    CREATE --> R18HE
    CREATE --> R50
    CREATE --> SMALL
    
    R18 --> RESNET
    R50 --> RESNET
    
    RESNET --> STAGE
    STAGE --> BASIC
    STAGE --> BOTTLE
    
    BASIC --> CONV3
    BASIC --> BN
    BOTTLE --> CONV1
    BOTTLE --> CONV3
    BOTTLE --> BN
```

**Sources:** [models/resnet_v1.py:27-221]()

### ResNetBlock

The `ResNetBlock` class implements the basic residual block without bottleneck, used in ResNet-18 and ResNet-34. This block consists of two 3x3 convolutions with batch normalization and ReLU activations.

**Key features:**
- Two sequential 3x3 convolutions
- Residual connection (skip connection)
- Projection layer when input/output shapes differ
- Zero initialization for final batch norm scale (Fixup initialization)

**Architecture:**
```
Input → Conv3x3 → BatchNorm → ReLU → Conv3x3 → BatchNorm → (+Residual) → ReLU → Output
          ↓                                                      ↑
        (optional projection: Conv1x1 → BatchNorm) ──────────────┘
```

| Component | Configuration | Line Reference |
|-----------|--------------|----------------|
| First convolution | 3x3, stride configurable | [models/resnet_v1.py:42]() |
| Second convolution | 3x3, stride (1,1) | [models/resnet_v1.py:45]() |
| Projection | 1x1 when shapes mismatch | [models/resnet_v1.py:52-55]() |
| Final activation | ReLU(residual + x) | [models/resnet_v1.py:57]() |

**Sources:** [models/resnet_v1.py:31-58]()

### BottleneckResNetBlock

The `BottleneckResNetBlock` extends `ResNetBlock` with a bottleneck design, used in ResNet-50 and larger models. This design reduces computational cost by using 1x1 convolutions to reduce and expand dimensions.

**Architecture:**
```
Input → Conv1x1 → BN → ReLU → Conv3x3 → BN → ReLU → Conv1x1(4x) → BN → (+Residual) → ReLU
          ↓                                                                 ↑
        (optional projection: Conv1x1(4x) → BatchNorm) ───────────────────┘
```

**Key differences from ResNetBlock:**
- Three convolutions instead of two (1x1 → 3x3 → 1x1)
- Output has 4× the filters of intermediate layers
- Reduces parameters while maintaining representational capacity

| Layer | Filter Count | Kernel Size |
|-------|-------------|-------------|
| conv1 | `filters` | 1×1 |
| conv2 | `filters` | 3×3 |
| conv3 | `4 * filters` | 1×1 |

**Sources:** [models/resnet_v1.py:61-87]()

### ResNetStage

The `ResNetStage` class groups multiple residual blocks into a stage. ResNet architectures consist of multiple stages with progressively increasing feature dimensions.

**Implementation details:**
- Accepts `stage_size` parameter defining number of blocks
- First block in each stage (except stage 1) uses stride (2,2) for downsampling
- All subsequent blocks use stride (1,1)
- Stage name pattern: `stage{i+1}` with blocks named `block{j+1}`

```python
# Stage iteration pattern (Line 101-107)
for i in range(self.stage_size):
    x = self.block_cls(
        filters=self.filters,
        norm=self.norm,
        strides=self.first_block_strides if i == 0 else (1, 1),
        name=f"block{i + 1}")(x)
```

**Sources:** [models/resnet_v1.py:90-108]()

### ResNet Main Class

The `ResNet` class constructs the complete ResNet architecture with configurable stages and output classes.

```mermaid
graph LR
    INPUT["Input Image"]
    
    subgraph "Root Block"
        ROOTCONV["init_conv<br/>7x7 or 3x3"]
        ROOTBN["init_bn"]
        MAXPOOL["max_pool<br/>(optional)"]
    end
    
    subgraph "Stages"
        S1["Stage 1<br/>width × 1"]
        S2["Stage 2<br/>width × 2"]
        S3["Stage 3<br/>width × 4"]
        S4["Stage 4<br/>width × 8"]
    end
    
    subgraph "Head"
        GAP["Global Average<br/>Pooling"]
        DENSE["Dense<br/>num_classes"]
    end
    
    OUTPUT["Logits"]
    
    INPUT --> ROOTCONV
    ROOTCONV --> ROOTBN
    ROOTBN --> MAXPOOL
    MAXPOOL --> S1
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> GAP
    GAP --> DENSE
    DENSE --> OUTPUT
```

**Class attributes:**

| Attribute | Type | Purpose |
|-----------|------|---------|
| `num_classes` | int | Output dimension for classification |
| `block_cls` | Type[ResNetBlock] | Block class (ResNetBlock or BottleneckResNetBlock) |
| `stage_sizes` | List[int] | Number of blocks per stage |
| `width_factor` | int | Multiplier for base width (default: 1) |
| `small_input` | bool | Use CIFAR-optimized architecture |
| `train` | bool | Training mode flag for batch normalization |
| `init_head` | str | Head initialization ("zero" or "kaiming") |

**Architecture variations:**

The architecture adapts based on the `small_input` parameter:

| Configuration | Kernel Size | Stride | Max Pool | Use Case |
|--------------|-------------|--------|----------|----------|
| `small_input=False` | 7×7 | (2,2) | Yes (3×3) | ImageNet, large images |
| `small_input=True` | 3×3 | (1,1) | No | CIFAR-100, small images |

**Sources:** [models/resnet_v1.py:111-185]()

## Model Variants

The implementation provides pre-configured ResNet variants using `functools.partial`:

### Available Variants

| Variant | Stage Sizes | Block Type | Special Config | Line Reference |
|---------|-------------|------------|----------------|----------------|
| `ResNet18` | [2,2,2,2] | ResNetBlock | - | [models/resnet_v1.py:188-189]() |
| `ResNet18_he` | [2,2,2,2] | ResNetBlock | Kaiming init | [models/resnet_v1.py:190-194]() |
| `ResNet34` | [3,4,6,3] | ResNetBlock | - | [models/resnet_v1.py:196-197]() |
| `ResNet50` | [3,4,6,3] | BottleneckResNetBlock | - | [models/resnet_v1.py:198-199]() |
| `ResNet101` | [3,4,23,3] | BottleneckResNetBlock | - | [models/resnet_v1.py:200-201]() |
| `ResNet152` | [3,8,36,3] | BottleneckResNetBlock | - | [models/resnet_v1.py:202-203]() |
| `ResNet200` | [3,24,36,3] | BottleneckResNetBlock | - | [models/resnet_v1.py:204-205]() |
| `SmallInput_ResNet18` | [2,2,2,2] | ResNetBlock | small_input=True | [models/resnet_v1.py:206-207]() |

### Depth and Parameter Comparison

```mermaid
graph TD
    subgraph "Lightweight Models"
        R18["ResNet18<br/>18 layers<br/>Basic blocks"]
        R34["ResNet34<br/>34 layers<br/>Basic blocks"]
    end
    
    subgraph "Standard Models"
        R50["ResNet50<br/>50 layers<br/>Bottleneck blocks"]
    end
    
    subgraph "Deep Models"
        R101["ResNet101<br/>101 layers<br/>Bottleneck blocks"]
        R152["ResNet152<br/>152 layers<br/>Bottleneck blocks"]
        R200["ResNet200<br/>200 layers<br/>Bottleneck blocks"]
    end
    
    subgraph "CIFAR Optimized"
        SMALL["SmallInput_ResNet18<br/>18 layers<br/>3x3 initial conv<br/>No max pooling"]
    end
```

**Block type selection rationale:**
- **ResNetBlock** (18, 34): Fewer parameters, suitable for smaller datasets or when computational budget is limited
- **BottleneckResNetBlock** (50+): More efficient for deeper networks, maintains representational capacity while reducing computation

**Sources:** [models/resnet_v1.py:188-207]()

## Factory Function

The `create_model` function provides a unified interface for instantiating ResNet variants based on string identifiers.

```mermaid
graph TD
    CREATE["create_model(model_name, config)"]
    
    R18["model_name == 'resnet18'"]
    R18HE["model_name == 'resnet18_he'"]
    R50["model_name == 'resnet50'"]
    CIFAR["model_name == 'resnet18_cifar'"]
    
    OUT18["ResNet18<br/>class"]
    OUT18HE["ResNet18_he<br/>class"]
    OUT50["ResNet50<br/>class"]
    OUTCIFAR["SmallInput_ResNet18<br/>class"]
    
    CREATE --> R18
    CREATE --> R18HE
    CREATE --> R50
    CREATE --> CIFAR
    
    R18 --> OUT18
    R18HE --> OUT18HE
    R50 --> OUT50
    CIFAR --> OUTCIFAR
```

**Supported model names:**

| Model Name | Returned Class | Primary Use Case |
|------------|----------------|------------------|
| `"resnet18"` | ResNet18 | General purpose baseline |
| `"resnet18_he"` | ResNet18_he | Baseline with Kaiming initialization |
| `"resnet50"` | ResNet50 | Deeper baseline comparison |
| `"resnet18_cifar"` | SmallInput_ResNet18 | CIFAR-100 experiments |

**Usage pattern:**
```python
# In training code
model_cls = create_model("resnet18", config)
model = model_cls(num_classes=100, train=True)
```

**Sources:** [models/resnet_v1.py:210-221]()

## Configuration Options

### Model Instantiation Parameters

When instantiating a ResNet model (after obtaining the class from `create_model`), the following parameters control behavior:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `num_classes` | int | Required | Number of output classes for classification head |
| `train` | bool | False | Controls batch normalization behavior (running avg vs batch stats) |
| `width_factor` | int | 1 | Multiplies base width (64) by this factor |

### Batch Normalization Configuration

The batch normalization layers use the following settings:

```python
# From Line 142-143
norm = functools.partial(
    nn.BatchNorm, use_running_average=not self.train, momentum=0.9)
```

- **Training mode** (`train=True`): Uses batch statistics
- **Evaluation mode** (`train=False`): Uses running averages
- **Momentum**: 0.9 for running average updates

### Head Initialization Options

The classification head supports two initialization strategies:

| Strategy | Initialization | Use Case |
|----------|---------------|----------|
| `"zero"` | All weights initialized to zero | Default, stable training start |
| `"kaiming"` | Kaiming uniform initialization | Used in ResNet18_he variant |

**Sources:** [models/resnet_v1.py:111-185]()

## Integration with Continual Learning

### Role as Baseline

In the continual learning context, ResNet models serve as baselines to validate that:
1. Prompt-based methods (L2P, DualPrompt) provide genuine improvements
2. Benefits are not architecture-specific to Vision Transformers
3. End-to-end training (standard approach) has fundamental limitations in continual scenarios

### Training Characteristics

```mermaid
graph LR
    subgraph "ResNet Baseline"
        TASK1["Task 1:<br/>Train all<br/>parameters"]
        TASK2["Task 2:<br/>Train all<br/>parameters<br/>(overwrites)"]
        TASKN["Task N:<br/>Train all<br/>parameters<br/>(overwrites)"]
    end
    
    subgraph "Prompt Methods (Comparison)"
        FROZEN["Frozen ViT<br/>backbone"]
        PROMPT["Train only<br/>prompts"]
    end
    
    TASK1 --> TASK2
    TASK2 --> TASKN
    
    style TASK1 fill:#f9f9f9
    style TASK2 fill:#f9f9f9
    style TASKN fill:#f9f9f9
```

**Key differences from prompt-based methods:**

| Aspect | ResNet Baseline | Prompt Methods (L2P/DualPrompt) |
|--------|----------------|--------------------------------|
| **Parameters trained** | All network weights | Only prompts (~1-2% of parameters) |
| **Backbone** | Learned from scratch or fine-tuned | Frozen pretrained ViT |
| **Catastrophic forgetting** | High (all parameters modified) | Low (task-specific prompts) |
| **Memory efficiency** | Low (full model per task if using replay) | High (single backbone + small prompts) |
| **Training stability** | May require careful tuning per task | More stable due to frozen backbone |

### Typical Usage in Experiments

ResNet baselines are typically used to establish:
- **Upper bound**: Performance when training from scratch on all tasks simultaneously
- **Lower bound**: Performance with sequential training and no continual learning techniques
- **Comparison point**: How much improvement prompts provide over standard fine-tuning

**Sources:** [models/resnet_v1.py:1-221]()

## Implementation Details

### Residual Connection Pattern

Both block types follow the residual connection pattern with projection when necessary:

```python
# Common pattern in both ResNetBlock and BottleneckResNetBlock
if residual.shape != x.shape:
    residual = Conv1x1(...)(residual)  # Projection
    residual = self.norm(...)(residual)

x = nn.relu(residual + x)  # Add and activate
```

This ensures the skip connection works even when spatial dimensions or channel counts change.

### Fixup Initialization

Both block types initialize the final batch normalization scale to zero:

```python
# Line 49 in ResNetBlock, Line 78 in BottleneckResNetBlock
x = self.norm(scale_init=nn.initializers.zeros, name="bn2/bn3")(x)
```

This technique from "Fixup Initialization: Residual Learning Without Normalization" (Zhang et al., 2019) improves training stability by making residual branches start as identity functions.

### Global Average Pooling

The classification head uses global average pooling instead of flattening:

```python
# Line 183-184
x = jnp.mean(x, axis=(1, 2))  # Global average pooling
x = nn.Dense(self.num_classes, kernel_init=head_init, name="head")(x)
```

This reduces the number of parameters in the final layer and provides some spatial invariance.

**Sources:** [models/resnet_v1.py:31-185]()

## Summary

The ResNet baseline implementation provides:

1. **Multiple variants** (18, 34, 50, 101, 152, 200 layers) for different experimental needs
2. **Optimized configurations** for both large-scale (ImageNet-like) and small-scale (CIFAR-like) images
3. **Clean separation** between block types (basic vs bottleneck) and stage organization
4. **Factory pattern** for easy model instantiation from configuration strings
5. **Standard techniques** including residual connections, batch normalization, and Fixup initialization

This baseline serves as a critical comparison point for evaluating the effectiveness of prompt-based continual learning methods implemented in the repository.

**Sources:** [models/resnet_v1.py:1-221]()

---

# Page: Input Pipeline

# Input Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [helper/class_stats.py](helper/class_stats.py)
- [libml/input_pipeline.py](libml/input_pipeline.py)

</details>



## Purpose and Scope

This document details the **Input Pipeline** module ([libml/input_pipeline.py]()), which provides deterministic data loading and preprocessing for continual learning experiments. The module handles dataset construction, class filtering, augmentation, and the creation of continual learning benchmarks where data is presented as sequential tasks.

For information about the augmentation operations applied during preprocessing, see [Data Augmentation](#5.7). For details on how the input pipeline integrates into the training loop, see [Training Pipeline](#4.2).

---

## Overview

The input pipeline is responsible for:

1. Loading raw datasets from TensorFlow Datasets (TFDS)
2. Applying dataset-specific preprocessing (resize, crop, normalize)
3. Filtering classes to create task boundaries for continual learning
4. Creating complete continual learning benchmarks with multiple tasks
5. Applying data augmentation (both per-example and batch-level)
6. Providing deterministic data streams with proper batching and shuffling

The module supports multiple datasets and multiple continual learning paradigms, including split-style benchmarks (e.g., Split CIFAR-100), multi-dataset benchmarks (e.g., 5-Datasets), and Gaussian-scheduled benchmarks with overlapping class distributions.

**Sources:** [libml/input_pipeline.py:1-40]()

---

## Module Architecture

```mermaid
graph TB
    subgraph "High-Level Functions"
        CREATE_CONT["create_continual_datasets()<br/>Split-style CL"]
        CREATE_IMR["create_split_imagenet_r()<br/>Split ImageNet-R"]
        CREATE_5DS["create_5datasets()<br/>5-Datasets"]
        CREATE_CORE["create_core50()<br/>CORe50"]
        CREATE_GAUSS["create_gaussian_cifar100()<br/>Gaussian Schedule"]
    end
    
    subgraph "Core Functions"
        GET_FNS["get_dataset_fns()<br/>Dataset-specific config"]
        CREATE_DS["create_datasets()<br/>Train/Eval datasets"]
        CLASS_FILT["class_filter()<br/>Class filtering"]
        BATCH_RNG["preprocess_with_per_batch_rng()<br/>Batch augmentation"]
    end
    
    subgraph "External Dependencies"
        TFDS["TensorFlow Datasets"]
        PREPROC["libml/preprocess.py"]
        HELPER["helper/class_stats.py"]
        IMR_HELPER["helper/imagenet_r.py"]
    end
    
    subgraph "Outputs"
        TRAIN_DS["train_ds_list"]
        EVAL_DS["eval_ds_list"]
        CLASS_STATS["class_stats_list"]
        CLASS_MASK["class_mask_list"]
    end
    
    CREATE_CONT --> CREATE_DS
    CREATE_IMR --> CREATE_DS
    CREATE_5DS --> CREATE_DS
    CREATE_CORE --> CREATE_DS
    CREATE_GAUSS --> CREATE_DS
    
    CREATE_DS --> GET_FNS
    CREATE_DS --> CLASS_FILT
    CREATE_DS --> BATCH_RNG
    
    GET_FNS --> PREPROC
    CREATE_DS --> TFDS
    CLASS_FILT --> CREATE_DS
    
    CREATE_CONT --> HELPER
    CREATE_IMR --> IMR_HELPER
    
    CREATE_CONT --> TRAIN_DS
    CREATE_CONT --> EVAL_DS
    CREATE_CONT --> CLASS_STATS
    CREATE_CONT --> CLASS_MASK
    
    CREATE_IMR --> TRAIN_DS
    CREATE_IMR --> EVAL_DS
    CREATE_IMR --> CLASS_STATS
    CREATE_IMR --> CLASS_MASK
```

**Sources:** [libml/input_pipeline.py:78-984]()

---

## Supported Datasets

The input pipeline supports a wide range of datasets for continual learning experiments:

| Dataset Category | Dataset Name | Split | Key Features |
|-----------------|--------------|-------|--------------|
| ImageNet Variants | `imagenet2012` | train/validation | Standard ImageNet, 1000 classes |
| | `imagenet_r` | test | ImageNet Renditions, 200 classes, requires label mapping |
| CIFAR | `cifar10` | train/test | 10 classes, 32×32 images |
| | `cifar100` | train/test | 100 classes, 32×32 images |
| MNIST Variants | `mnist` | train/test | Handwritten digits, 28×28 grayscale |
| | `fashion_mnist` | train/test | Fashion items, 28×28 grayscale |
| | `kmnist` | train/test | Japanese characters, 28×28 grayscale |
| | `not_mnist` | train (split 80/20) | Letters A-J, 28×28 grayscale |
| Other | `svhn_cropped` | train/test | Street View House Numbers, 32×32 |
| | `core50` | train | Object recognition, 50 classes, 128×128 |
| | `domainnet/*` | train/test | Multiple domains (real, painting, etc.) |

**Sources:** [libml/input_pipeline.py:95-244](), [libml/input_pipeline.py:322-410]()

---

## Core Functions

### get_dataset_fns()

Returns dataset-specific configuration including dataset builder, preprocessing functions, and augmentation functions.

```mermaid
graph LR
    CONFIG["config<br/>(ConfigDict)"]
    LABEL_OFF["label_offset<br/>(int)"]
    SUB_RATE["subsample_rate<br/>(int)"]
    
    GET_FNS["get_dataset_fns()"]
    
    BUILDER["dataset_builder<br/>(tfds.DatasetBuilder)"]
    TRAIN_SPLIT["train_split<br/>(ReadInstruction)"]
    PREP_FN["preprocess_fn<br/>(Callable)"]
    EVAL_PREP["eval_preprocess_fn<br/>(Callable)"]
    TEST_SPLIT["test_split_name<br/>(str)"]
    BATCH_PREP["batch_preprocess_fn<br/>(Callable or None)"]
    
    CONFIG --> GET_FNS
    LABEL_OFF --> GET_FNS
    SUB_RATE --> GET_FNS
    
    GET_FNS --> BUILDER
    GET_FNS --> TRAIN_SPLIT
    GET_FNS --> PREP_FN
    GET_FNS --> EVAL_PREP
    GET_FNS --> TEST_SPLIT
    GET_FNS --> BATCH_PREP
```

**Function Signature:**
```python
def get_dataset_fns(
    config: ml_collections.ConfigDict,
    label_offset: int = 0,
    subsample_rate: int = -1
) -> Tuple[tfds.core.DatasetBuilder, tfds.core.ReadInstruction, 
           Callable[[Features], Features], Callable[[Features], Features], 
           str, Union[Callable[[Features], Features], None]]
```

**Key Responsibilities:**

1. **Dataset Builder Selection** - Determines the appropriate TFDS builder based on `config.dataset`
2. **Split Configuration** - Creates train/test split instructions, handling subsampling if specified
3. **Preprocessing Function Creation** - Configures preprocessing based on:
   - Input size and crop size
   - Normalization strategy (mean/std vs. 0-1)
   - Custom augmentation settings (`config.augment`, `config.colorjitter`, `config.random_erasing`)
4. **Batch Augmentation** - Creates batch-level augmentation functions (Mixup/CutMix) if `config.mix` is specified
5. **Special Dataset Handling**:
   - **ImageNet-R**: Applies label mapping from 1000-class to 200-class space
   - **notMNIST** and **CORe50**: Use 80/20 train split instead of separate test set
   - **MNIST variants**: Convert grayscale to RGB when using ImageNet pretrained models

**Sources:** [libml/input_pipeline.py:78-513]()

---

### create_datasets()

Creates training and evaluation datasets with proper preprocessing, batching, and shuffling.

```mermaid
sequenceDiagram
    participant Caller
    participant create_datasets
    participant get_dataset_fns
    participant deterministic_data
    participant preprocess_with_per_batch_rng
    
    Caller->>create_datasets: config, data_rng, filter_fn
    create_datasets->>get_dataset_fns: config, label_offset, subsample_rate
    get_dataset_fns-->>create_datasets: builders, splits, preprocess_fns
    
    create_datasets->>deterministic_data: create train dataset
    Note over deterministic_data: Apply preprocess_fn<br/>Shuffle, batch, decode
    deterministic_data-->>create_datasets: train_ds
    
    alt batch_preprocess_fn exists
        create_datasets->>create_datasets: Batch by per_device_batch_size
        create_datasets->>preprocess_with_per_batch_rng: train_ds, batch_preprocess_fn
        Note over preprocess_with_per_batch_rng: Apply Mixup/CutMix<br/>with deterministic RNG
        preprocess_with_per_batch_rng-->>create_datasets: augmented train_ds
        create_datasets->>create_datasets: Batch by device count
    end
    
    create_datasets->>deterministic_data: create eval dataset
    Note over deterministic_data: Apply eval_preprocess_fn<br/>No shuffle, pad batches
    deterministic_data-->>create_datasets: eval_ds
    
    create_datasets-->>Caller: dataset_info, train_ds, eval_ds
```

**Function Signature:**
```python
def create_datasets(
    config: ml_collections.ConfigDict,
    data_rng,
    filter_fn=None,
    label_offset: int = 0,
    subsample_rate: int = -1
) -> Tuple[tfds.core.DatasetInfo, tf.data.Dataset, tf.data.Dataset]
```

**Key Features:**

- **Deterministic Data Loading**: Uses `clu.deterministic_data` to ensure reproducibility across runs
- **Skip Decoding**: JPEG images are decoded lazily for better performance
- **Shuffling**: Training data is shuffled with configurable buffer size
- **Batching Strategy**:
  - Without batch augmentation: Direct batching by `[local_device_count, per_device_batch_size]`
  - With batch augmentation: Batch → augment → batch devices
- **Evaluation Padding**: Optionally pads evaluation batches to handle incomplete final batches

**Sources:** [libml/input_pipeline.py:516-596]()

---

### class_filter()

Filters dataset examples to keep only specified classes, enabling task-specific data loading.

```python
def class_filter(x, allowed_labels):
  """Filter function to keep only specific classes in a dataset."""
  label = x["label"]
  isallowed = tf.equal(allowed_labels, tf.cast(label, allowed_labels.dtype))
  reduced = tf.reduce_sum(tf.cast(isallowed, tf.float32))
  return tf.greater(reduced, tf.constant(0.))
```

This function is used with `functools.partial` to create task-specific filter functions that are passed to `create_datasets()`.

**Example Usage:**
```python
allowed_labels = tf.constant([0, 1, 2, 3, 4])  # First 5 classes
filter_fn = functools.partial(class_filter, allowed_labels=allowed_labels)
info, train_ds, eval_ds = create_datasets(config, data_rng, filter_fn)
```

**Sources:** [libml/input_pipeline.py:599-612]()

---

### preprocess_with_per_batch_rng()

Applies batch-level augmentation (Mixup/CutMix) with deterministic RNG per batch.

```mermaid
graph TB
    DS_IN["Input Dataset<br/>(batched by per_device_batch_size)"]
    RNG_BASE["Base RNG"]
    PREPROC["preprocess_fn<br/>(batch augmentation)"]
    
    ENUM["Enumerate batches"]
    FOLD["Fold in batch index to RNG"]
    APPLY["Apply preprocess_fn with batch RNG"]
    
    DS_OUT["Output Dataset<br/>(augmented batches)"]
    
    DS_IN --> ENUM
    RNG_BASE --> FOLD
    ENUM --> FOLD
    FOLD --> APPLY
    PREPROC --> APPLY
    APPLY --> DS_OUT
```

**Function Signature:**
```python
def preprocess_with_per_batch_rng(
    ds: tf.data.Dataset,
    preprocess_fn: Callable[[Features], Features],
    *, rng: jnp.ndarray
) -> tf.data.Dataset
```

**Key Details:**

- Each batch receives a unique, deterministic RNG derived from the base RNG and batch index
- The RNG is injected into the features dictionary as `features["rng"]`
- After preprocessing, the RNG is removed from the output
- Enables reproducible batch augmentations like Mixup that require randomness

**Sources:** [libml/input_pipeline.py:43-75]()

---

## Continual Learning Benchmark Creation

The input pipeline provides specialized functions for creating complete continual learning benchmarks. Each function returns lists of datasets, statistics, and class masks for all tasks.

### Common Return Values

All benchmark creation functions return:

```python
(rng, train_ds_list, eval_ds_list, class_stats_list, class_mask_list)
```

| Return Value | Type | Description |
|--------------|------|-------------|
| `rng` | `jnp.ndarray` | Updated RNG after dataset creation |
| `train_ds_list` | `List[tf.data.Dataset]` | Training datasets, one per task |
| `eval_ds_list` | `List[tf.data.Dataset]` | Evaluation datasets, one per task |
| `class_stats_list` | `List[Tuple[int, int]]` | (train_examples, test_examples) per task |
| `class_mask_list` | `List[np.ndarray]` | Class indices included in each task |

---

### create_continual_datasets()

Creates split-style continual learning benchmarks (e.g., Split CIFAR-100, Split MNIST).

```mermaid
graph TD
    CONFIG["config"]
    TASK_ID["task_id"]
    
    NUM_TASKS["config.continual.num_tasks"]
    CLASSES_PER["config.continual.num_classes_per_task"]
    RAND_SEED["config.continual.rand_seed"]
    
    CLASS_ORDER["Determine class_order<br/>(permuted if rand_seed >= 0)"]
    ALLOWED["Extract allowed_classes<br/>for this task"]
    FILTER["Create class_filter<br/>with allowed_labels"]
    
    CREATE["create_datasets()<br/>with filter_fn"]
    STATS["Get class statistics"]
    
    OUTPUT["Return info, train_ds,<br/>eval_ds, class_stats,<br/>class_mask"]
    
    CONFIG --> NUM_TASKS
    CONFIG --> CLASSES_PER
    CONFIG --> RAND_SEED
    TASK_ID --> ALLOWED
    
    NUM_TASKS --> CLASS_ORDER
    CLASSES_PER --> CLASS_ORDER
    RAND_SEED --> CLASS_ORDER
    
    CLASS_ORDER --> ALLOWED
    ALLOWED --> FILTER
    FILTER --> CREATE
    ALLOWED --> STATS
    
    CREATE --> OUTPUT
    STATS --> OUTPUT
```

**Function Signature:**
```python
def create_continual_datasets(
    config: ml_collections.ConfigDict, 
    data_rng, 
    task_id: int
)
```

**Configuration Parameters:**

- `config.continual.num_tasks` - Number of tasks in the sequence
- `config.continual.num_classes_per_task` - Classes per task
- `config.continual.rand_seed` - If >= 0, classes are randomly permuted
- `config.reverse_task` - If True, reverses task order

**Example:** Split CIFAR-100 with 10 tasks, 10 classes per task:
- Task 0: Classes 0-9
- Task 1: Classes 10-19
- ...
- Task 9: Classes 90-99

If `rand_seed >= 0`, classes are shuffled first, so Task 0 might contain classes [23, 7, 91, ...].

**Sources:** [libml/input_pipeline.py:615-654]()

---

### create_split_imagenet_r()

Creates the Split ImageNet-R benchmark with 10 tasks of 20 classes each.

```mermaid
flowchart TD
    START["create_split_imagenet_r(config, rng)"]
    
    STATS["get_imagenet_r_class_stats()<br/>Compute per-task statistics"]
    
    LOOP_START["For each task (0 to num_tasks-1)"]
    
    TASK_ID["Determine task_id<br/>(handle reverse_task)"]
    ALLOWED_ID["allowed_labels_id =<br/>task_id * 20 to (task_id+1) * 20"]
    CONVERT["Convert to ImageNet-R labels<br/>using IR_LABEL_LIST_NP"]
    
    FILTER["Create class_filter<br/>with converted labels"]
    CREATE["create_datasets(config,<br/>data_rng, filter_fn)"]
    
    APPEND["Append to lists:<br/>train_ds_list,<br/>eval_ds_list,<br/>class_mask_list"]
    
    LOOP_END["Next task"]
    
    RETURN["Return rng, train_ds_list,<br/>eval_ds_list,<br/>class_stats_list,<br/>class_mask_list"]
    
    START --> STATS
    STATS --> LOOP_START
    LOOP_START --> TASK_ID
    TASK_ID --> ALLOWED_ID
    ALLOWED_ID --> CONVERT
    CONVERT --> FILTER
    FILTER --> CREATE
    CREATE --> APPEND
    APPEND --> LOOP_END
    LOOP_END -->|More tasks| TASK_ID
    LOOP_END -->|Done| RETURN
```

**Special Considerations:**

- **Label Mapping**: ImageNet-R uses a subset of 200 classes from ImageNet-1000. The mapping is handled via `IR_LABEL_MAP_TF` from `helper/imagenet_r.py`.
- **80/20 Split**: The ImageNet-R "test" split is divided 80% train, 20% eval.
- **Evaluation Mode**: If `config.imr_eval=True`, uses `create_split_imagenet_r_eval()` which provides a 64/16 split for train/validation instead.

**Task Structure:**
- Task 0: ImageNet-R classes 0-19
- Task 1: ImageNet-R classes 20-39
- ...
- Task 9: ImageNet-R classes 180-199

**Sources:** [libml/input_pipeline.py:657-717](), [libml/input_pipeline.py:720-783]()

---

### create_5datasets()

Creates a multi-dataset continual learning benchmark where each task is a different dataset.

```mermaid
graph TB
    DEFAULT["Default dataset_list:<br/>['cifar10', 'mnist', 'svhn_cropped',<br/>'not_mnist', 'fashion_mnist']"]
    
    CONFIG_LIST["config.dataset_list<br/>(optional override)"]
    SUB_RATE["config.subsample_rate<br/>(optional)"]
    
    LOOP["For each dataset in list"]
    
    SET_DS["Set config.dataset<br/>= dataset_list[i]"]
    OFFSET["label_offset = i * 10"]
    CREATE["create_datasets(config,<br/>data_rng,<br/>label_offset,<br/>subsample_rate)"]
    
    MASK["class_mask =<br/>range(i*10, (i+1)*10)"]
    STATS["Extract class_stats<br/>from dataset info"]
    
    APPEND["Append to lists"]
    
    RETURN["Return rng,<br/>train_ds_list,<br/>eval_ds_list,<br/>class_stats_list,<br/>class_mask_list"]
    
    DEFAULT --> CONFIG_LIST
    CONFIG_LIST --> LOOP
    SUB_RATE --> CREATE
    
    LOOP --> SET_DS
    SET_DS --> CREATE
    OFFSET --> CREATE
    CREATE --> STATS
    CREATE --> MASK
    STATS --> APPEND
    MASK --> APPEND
    APPEND --> LOOP
    LOOP --> RETURN
```

**Key Features:**

- **Label Offset**: Each dataset's labels are offset by 10 × task_index to create a unified label space (0-49 across 5 datasets).
- **Flexible Dataset List**: Can customize which datasets to use via `config.dataset_list`.
- **Subsampling**: Optionally subsample each dataset via `config.subsample_rate`.

**Label Space Mapping:**
- Task 0 (CIFAR-10): Labels 0-9
- Task 1 (MNIST): Labels 10-19
- Task 2 (SVHN): Labels 20-29
- Task 3 (notMNIST): Labels 30-39
- Task 4 (Fashion MNIST): Labels 40-49

**Sources:** [libml/input_pipeline.py:786-840]()

---

### create_core50()

Creates the CORe50 benchmark with 8 tasks corresponding to different sessions.

**CORe50 Structure:**
- Dataset contains 50 object classes across 11 sessions
- Training uses 8 sessions: [1, 2, 4, 5, 6, 8, 9, 11]
- All tasks share a common test set (session 3)

```mermaid
graph LR
    subgraph "Training Sessions"
        S1["core50_s1"]
        S2["core50_s2"]
        S4["core50_s4"]
        S5["core50_s5"]
        S6["core50_s6"]
        S8["core50_s8"]
        S9["core50_s9"]
        S11["core50_s11"]
    end
    
    subgraph "Test Session"
        S3["core50_test"]
    end
    
    S1 --> EVAL["Shared eval_ds"]
    S2 --> EVAL
    S4 --> EVAL
    S5 --> EVAL
    S6 --> EVAL
    S8 --> EVAL
    S9 --> EVAL
    S11 --> EVAL
    S3 --> EVAL
```

**Implementation Details:**

1. First loads the test set (`core50_test`) with `num_epochs=1`
2. This test set is reused for all tasks: `eval_ds_list = [train_ds]` (replicated 8 times)
3. Then loads each training session as a separate task
4. All tasks contain all 50 classes (no class filtering): `class_mask = np.arange(50)`

**Sources:** [libml/input_pipeline.py:844-891]()

---

### create_gaussian_cifar100()

Creates a Gaussian-scheduled continual learning benchmark where classes appear with overlapping probability distributions.

```mermaid
sequenceDiagram
    participant create_gaussian_cifar100
    participant gaussian_schedule
    participant create_datasets
    
    create_gaussian_cifar100->>gaussian_schedule: num_classes=100,<br/>num_tasks, step_per_task
    Note over gaussian_schedule: Generate schedule where<br/>each class has Gaussian peak<br/>spread across timeline
    gaussian_schedule-->>create_gaussian_cifar100: schedule (list of episodes)
    
    create_gaussian_cifar100->>create_datasets: No filter_fn<br/>(load full CIFAR-100 test set)
    create_datasets-->>create_gaussian_cifar100: eval_ds
    Note over create_gaussian_cifar100: Reuse eval_ds for all tasks
    
    loop For each episode in schedule
        create_gaussian_cifar100->>create_gaussian_cifar100: Extract allowed_labels<br/>from episode["label_set"]
        create_gaussian_cifar100->>create_datasets: filter_fn=class_filter<br/>(allowed_labels)
        create_datasets-->>create_gaussian_cifar100: train_ds
        create_gaussian_cifar100->>create_gaussian_cifar100: Compute class_stats
        Note over create_gaussian_cifar100: If num_train_steps_per_task > 0:<br/>stats = steps * batch_size * devices<br/>Else: count filtered examples
        create_gaussian_cifar100->>create_gaussian_cifar100: Append to lists
    end
```

**Gaussian Schedule Details:**

The `gaussian_schedule()` function ([libml/input_pipeline.py:896-939]()) creates overlapping class distributions:

- **Schedule Length**: `num_tasks × step_per_task` batches
- **Gaussian Width**: 50 (configurable in code)
- **Peak Distribution**: Each of 100 classes has a Gaussian peak evenly spread across the schedule
- **Episode Sampling**: At each time step, classes are sampled based on their Gaussian probability

**Example Schedule Properties:**
- Early tasks might have classes [3, 17, 42, 88] with high probability
- Middle tasks have different classes dominating
- Late tasks have yet different classes dominating
- Classes overlap across tasks (unlike split-style benchmarks)

**Configuration:**
- `config.continual.num_tasks` - Number of tasks/episodes
- `config.continual.num_train_steps_per_task` - Steps per task (if > 0, determines class_stats)

**Sources:** [libml/input_pipeline.py:942-984](), [libml/input_pipeline.py:896-939]()

---

## Preprocessing Pipeline

The preprocessing pipeline varies by dataset but follows a common pattern:

```mermaid
graph TB
    RAW["Raw Dataset<br/>(TFDS format)"]
    
    DECODE["Decode JPEG<br/>(if not skipped)"]
    
    subgraph "Training Preprocessing"
        TRAIN_AUG["Training Augmentation:<br/>- Random crop<br/>- Random flip<br/>- Optional: AutoAugment<br/>- Optional: Color jitter"]
        TRAIN_NORM["Normalization:<br/>- Mean/Std<br/>or<br/>- [0, 1] range"]
    end
    
    subgraph "Evaluation Preprocessing"
        EVAL_RESIZE["Resize to input_size"]
        EVAL_CROP["Center crop to crop_size"]
        EVAL_NORM["Normalization:<br/>(same as training)"]
    end
    
    subgraph "Optional Batch Augmentation"
        MIX["Mixup or CutMix<br/>(if config.mix enabled)"]
    end
    
    LABEL_PROC["Label Processing:<br/>- ImageNet-R label mapping<br/>- Label offset for multi-dataset"]
    
    BATCHED["Batched Dataset"]
    
    RAW --> DECODE
    DECODE --> LABEL_PROC
    LABEL_PROC -->|Training| TRAIN_AUG
    LABEL_PROC -->|Evaluation| EVAL_RESIZE
    
    TRAIN_AUG --> TRAIN_NORM
    TRAIN_NORM --> BATCHED
    
    EVAL_RESIZE --> EVAL_CROP
    EVAL_CROP --> EVAL_NORM
    EVAL_NORM --> BATCHED
    
    BATCHED -->|Optional| MIX
    MIX --> BATCHED
```

### Dataset-Specific Preprocessing

| Dataset | Input Size | Preprocessing Strategy |
|---------|-----------|------------------------|
| CIFAR-10/100 | 32×32 (default) or 384×384 (ViT) | Small: `train_cifar_preprocess`, `cifar_eval_preprocess`<br/>Large: Resize to 448, crop to 384 |
| MNIST variants | 28×28 (default) or 384×384 (ViT) | Grayscale → RGB conversion<br/>Small: Same as CIFAR<br/>Large: Resize to 448, crop to 384 |
| ImageNet-1000 | 384×384 | Resize to 448, random crop to 384 (train)<br/>Resize to 448, center crop to 384 (eval) |
| ImageNet-R | 384×384 | Same as ImageNet + label mapping (1000→200) |
| CORe50 | 128×128 (default) or 384×384 (ViT) | Same strategy as CIFAR |
| SVHN | 32×32 (default) or 384×384 (ViT) | Same as CIFAR |

**Normalization Values:**

| Dataset | Mean | Std |
|---------|------|-----|
| ImageNet | [0.485, 0.456, 0.406] | [0.229, 0.224, 0.225] |
| CIFAR-10 | [0.4914, 0.4822, 0.4465] | [0.2023, 0.1994, 0.2010] |
| CIFAR-100 | [0.5071, 0.4867, 0.4408] | [0.2675, 0.2565, 0.2761] |

**Sources:** [libml/input_pipeline.py:113-159](), [libml/input_pipeline.py:253-321](), [libml/input_pipeline.py:426-500]()

---

## Integration with Training

The input pipeline integrates with the training loop through the benchmark creation functions. A typical usage pattern:

```mermaid
sequenceDiagram
    participant main.py
    participant train_continual.py
    participant input_pipeline
    
    main.py->>input_pipeline: create_split_imagenet_r(config, rng)
    input_pipeline-->>main.py: rng, train_ds_list,<br/>eval_ds_list,<br/>class_stats_list,<br/>class_mask_list
    
    main.py->>train_continual.py: train_and_evaluate(config, workdir, ...)
    
    loop For each task
        train_continual.py->>train_continual.py: Get train_ds = train_ds_list[task_id]
        train_continual.py->>train_continual.py: Get eval_ds = eval_ds_list[task_id]
        train_continual.py->>train_continual.py: Train on train_ds
        train_continual.py->>train_continual.py: Evaluate on all eval_ds[0:task_id+1]
    end
```

**Key Points:**

1. Benchmark creation happens once at the start of training
2. All task datasets are created upfront and returned as lists
3. Training loop iterates through tasks sequentially
4. Evaluation is performed on all tasks seen so far (backward transfer measurement)
5. Each dataset is already batched, shuffled, and preprocessed

**Sources:** Based on architectural understanding from the high-level diagrams and [libml/input_pipeline.py:657-984]()

---

## ImageNet-R Label Mapping

ImageNet-R requires special label mapping since it contains 200 classes from ImageNet's 1000 classes. The mapping is handled during preprocessing:

```mermaid
graph LR
    ORIG["Original ImageNet-R Label<br/>(0-999 space)"]
    
    EXPAND["Expand dimension:<br/>tf.expand_dims(label, -1)"]
    
    GATHER["tf.gather_nd(IR_LABEL_MAP_TF,<br/>label_augment_last_dim)"]
    
    CONVERTED["Converted Label<br/>(0-199 space)"]
    
    ORIG --> EXPAND
    EXPAND --> GATHER
    GATHER --> CONVERTED
    
    MAP["IR_LABEL_MAP_TF<br/>(from helper/imagenet_r.py)"]
    MAP --> GATHER
```

**Implementation Details:**

- `IR_LABEL_MAP_TF` is a TensorFlow constant that maps original ImageNet class indices to ImageNet-R indices (0-199)
- `IR_LABEL_LIST_NP` is a NumPy array used when filtering tasks by class
- Mapping is applied in both train and eval preprocessing for ImageNet-R
- This conversion is transparent to the rest of the pipeline

**Sources:** [libml/input_pipeline.py:441-448](), [libml/input_pipeline.py:457-464](), [libml/input_pipeline.py:684]()

---

## Class Statistics

The module uses `helper/class_stats.py` to provide accurate per-class example counts:

```python
# From helper/class_stats.py
CLASS_STATS = {}
CLASS_STATS['cifar10'] = {
    'train': {x: 5000 for x in range(10)},
    'test': {x: 1000 for x in range(10)}
}
CLASS_STATS['cifar100'] = {
    'train': {x: 500 for x in range(100)},
    'test': {x: 100 for x in range(100)}
}
```

The `get_number_filtered_examples()` function sums the statistics for specified classes:

```python
def get_number_filtered_examples(dataset, subclasses):
  """Get class stats for the filtered classes."""
  num = [0, 0]
  if dataset.startswith('cifar'):
    phases = ['train', 'test']
  elif dataset.startswith('imagenet'):
    phases = ['train', 'validation']
  else:
    raise NotImplementedError(f'{dataset} does not exist.')
  for i, phase in enumerate(phases):
    for class_label in subclasses:
      num[i] += CLASS_STATS[dataset][phase][class_label]
  return num
```

**Usage:** The `class_stats` returned by benchmark creation functions are used to:
1. Compute the total number of training steps per task
2. Validate dataset filtering correctness
3. Calculate per-task metrics normalization

**Sources:** [helper/class_stats.py:19-43](), [libml/input_pipeline.py:652-653](), [libml/input_pipeline.py:978]()

---

## Configuration Options

Key configuration parameters affecting the input pipeline:

| Parameter | Type | Description |
|-----------|------|-------------|
| `config.dataset` | str | Dataset name (e.g., "cifar100", "imagenet_r") |
| `config.input_size` | int | Target input size for model |
| `config.resize_size` | int | Intermediate resize size before cropping |
| `config.per_device_batch_size` | int | Batch size per device |
| `config.shuffle_buffer_size` | int | Size of shuffle buffer for training data |
| `config.num_epochs` | int | Number of epochs per task |
| `config.norm_01` | bool | If True, normalize to [0,1]; else use mean/std |
| `config.eval_pad_last_batch` | bool | Whether to pad final evaluation batch |
| `config.continual.num_tasks` | int | Number of tasks in CL benchmark |
| `config.continual.num_classes_per_task` | int | Classes per task (split-style) |
| `config.continual.rand_seed` | int | Random seed for class order (-1 = sequential) |
| `config.continual.num_train_steps_per_task` | int | Training steps per task (Gaussian schedule) |
| `config.reverse_task` | bool | If True, reverse task order |
| `config.imr_eval` | bool | Use eval split for ImageNet-R |
| `config.split_core50` | bool | Use 80/20 split for CORe50 |
| `config.augment` | ConfigDict | Augmentation configuration (see [Data Augmentation](#5.7)) |
| `config.colorjitter` | ConfigDict | Color jittering parameters |
| `config.random_erasing` | ConfigDict | Random erasing parameters |
| `config.mix` | ConfigDict | Mixup/CutMix configuration |

**Sources:** [libml/input_pipeline.py:78-513](), [libml/input_pipeline.py:615-984]()

---

## Summary

The Input Pipeline module provides a comprehensive, flexible system for loading and preprocessing data for continual learning experiments. Key features include:

1. **Multiple Dataset Support**: Handles diverse datasets from small (CIFAR, MNIST) to large (ImageNet variants)
2. **Continual Learning Benchmarks**: Creates complete benchmarks with split-style, multi-dataset, or Gaussian-scheduled tasks
3. **Deterministic Processing**: Ensures reproducibility through deterministic data loading and RNG management
4. **Flexible Augmentation**: Supports per-example and batch-level augmentations
5. **Efficient Batching**: Optimizes batching strategy for distributed training
6. **Special Dataset Handling**: Manages quirks like ImageNet-R label mapping, CORe50 shared test sets, and MNIST grayscale conversion

The module serves as the foundation for all data loading in the L2P/DualPrompt repository, providing consistent interfaces across different datasets and benchmarks.

**Sources:** [libml/input_pipeline.py:1-984]()

---

# Page: Utilities and Helpers

# Utilities and Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [helper/class_stats.py](helper/class_stats.py)
- [helper/imagenet_r.py](helper/imagenet_r.py)
- [libml/utils_vit.py](libml/utils_vit.py)

</details>



This document covers utility functions and helper modules that support the core L2P and DualPrompt functionality. These utilities handle checkpoint loading and adaptation, dataset-specific operations, and parameter management. For the main input data pipeline, see [Input Pipeline](#5.5). For checkpoint management strategies during training, see [Checkpoint Management](#8.3).

## Overview

The utilities and helpers system provides three main categories of functionality:

1. **Checkpoint Loading and Adaptation** ([libml/utils_vit.py]()): Functions for loading pretrained ViT checkpoints, adapting them for continual learning (including prompt parameters), and rescaling position embeddings
2. **Dataset-Specific Helpers** ([helper/imagenet_r.py](), [helper/class_stats.py]()): Label mappings for ImageNet-R and class-level statistics for computing dataset sizes
3. **Parameter Tree Utilities** ([libml/utils_vit.py]()): Functions for manipulating nested parameter dictionaries, flattening/recovering trees, and validating parameter structures

These utilities are primarily consumed by [main.py]() during model initialization and by the training pipeline for checkpoint management.

## Checkpoint Loading and Adaptation

### The load_pretrained Workflow

The `load_pretrained()` function in [libml/utils_vit.py:121-200]() is the central utility for initializing models from pretrained checkpoints. It handles the complex task of adapting pretrained ViT parameters for continual learning scenarios where prompts and modified architectures require parameter additions and modifications.

**load_pretrained Workflow Diagram**

```mermaid
flowchart TD
    INPUT["load_pretrained()<br/>pretrained_path, init_params, model_config"]
    
    LOAD["load(pretrained_path)<br/>Lines 111-118<br/>Load .npz checkpoint"]
    
    INSPECT["inspect_params()<br/>Lines 46-78<br/>Validate parameter structure"]
    
    HEAD_CHECK{"representation_size<br/>configuration?"}
    
    DROP_HEAD["Drop pre_logits layer<br/>Lines 147-149"]
    
    RESET_HEAD["Reset head.kernel and head.bias<br/>Lines 150-151<br/>Initialize for new task"]
    
    PROMPT_CHECK{"Prompt parameters<br/>in init_params?"}
    
    ADD_PROMPTS["Add prompt parameters<br/>Lines 153-161<br/>shared_prompt, task_specific_prompt,<br/>prompt_pool, prefix"]
    
    POSEMB_CHECK{"Position embeddings<br/>shape mismatch?"}
    
    RESCALE["Rescale position embeddings<br/>Lines 164-198<br/>Handle CLS token + prompts<br/>Interpolate grid positions"]
    
    RETURN["Return frozen parameters<br/>flax.core.freeze()"]
    
    INPUT --> LOAD
    LOAD --> INSPECT
    INSPECT --> HEAD_CHECK
    HEAD_CHECK -->|"None"| DROP_HEAD
    HEAD_CHECK -->|"Has value"| RESET_HEAD
    DROP_HEAD --> RESET_HEAD
    RESET_HEAD --> PROMPT_CHECK
    PROMPT_CHECK -->|"Yes"| ADD_PROMPTS
    PROMPT_CHECK -->|"No"| POSEMB_CHECK
    ADD_PROMPTS --> POSEMB_CHECK
    POSEMB_CHECK -->|"Yes"| RESCALE
    POSEMB_CHECK -->|"No"| RETURN
    RESCALE --> RETURN
```

Sources: [libml/utils_vit.py:121-200]()

### Parameter Inspection and Validation

The `inspect_params()` function ensures loaded checkpoints are compatible with the model architecture by comparing expected and actual parameter keys.

| Function | Purpose | Key Parameters | Behavior |
|----------|---------|----------------|----------|
| `inspect_params()` | Validates parameter structure | `params`, `expected`, `fail_if_extra`, `fail_if_missing` | Compares flattened parameter keys, handles empty dicts, logs mismatches |
| `_flatten_dict()` | Flattens nested dict | `d`, `parent_key`, `sep` | Converts nested dict to flat keys with '/' separator |
| `recover_tree()` | Reconstructs nested dict | `keys`, `values` | Rebuilds tree structure from flat keys |

**Parameter Inspection Flow**

```mermaid
flowchart LR
    subgraph "inspect_params()"
        FLAT["_flatten_dict()<br/>Lines 29-43<br/>Flatten params and expected"]
        
        DIFF["Compute set differences<br/>Lines 54-55<br/>missing_keys = expected - params<br/>extra_keys = params - expected"]
        
        EMPTY["Handle empty dicts<br/>Lines 59-64<br/>FLAX serialization quirk"]
        
        LOG["Log warnings/info<br/>Lines 66-71"]
        
        CHECK{"fail_if_missing OR<br/>fail_if_extra?"}
        
        RAISE["Raise ValueError<br/>Lines 73-77"]
        
        RETURN["Return params"]
        
        FLAT --> DIFF
        DIFF --> EMPTY
        EMPTY --> LOG
        LOG --> CHECK
        CHECK -->|"Yes + keys found"| RAISE
        CHECK -->|"No or no issues"| RETURN
    end
```

Sources: [libml/utils_vit.py:46-78](), [libml/utils_vit.py:29-43]()

### Position Embedding Rescaling

When fine-tuning on different image resolutions or when adding prompts, position embeddings must be interpolated to match the new spatial dimensions. This is handled in [libml/utils_vit.py:163-198]().

**Position Embedding Rescaling Process**

```mermaid
flowchart TD
    CHECK{"posemb.shape !=<br/>posemb_new.shape?"}
    
    TOKEN_CALC["Calculate token_len<br/>Lines 173-180<br/>CLS token: +1<br/>Prompts: +(length × top_k)"]
    
    SPLIT["Split embeddings<br/>Lines 182-186<br/>posemb_tok: first tokens<br/>posemb_grid: spatial grid"]
    
    TILE["Tile token embeddings<br/>Line 183<br/>Replicate CLS for prompts"]
    
    GRID_SHAPE["Compute grid sizes<br/>Lines 189-191<br/>gs_old = sqrt(len(posemb_grid))<br/>gs_new = sqrt(ntok_new)"]
    
    RESHAPE["Reshape to 2D grid<br/>Line 192<br/>(gs_old, gs_old, -1)"]
    
    ZOOM["Interpolate with scipy.ndimage.zoom<br/>Lines 194-195<br/>Bilinear interpolation<br/>zoom = (gs_new/gs_old, gs_new/gs_old, 1)"]
    
    CONCAT["Concatenate tokens + grid<br/>Lines 196-197<br/>posemb = [posemb_tok, posemb_grid]"]
    
    UPDATE["Update restored_params<br/>Line 198"]
    
    CHECK -->|"No"| DONE["Keep original"]
    CHECK -->|"Yes"| TOKEN_CALC
    TOKEN_CALC --> SPLIT
    SPLIT --> TILE
    TILE --> GRID_SHAPE
    GRID_SHAPE --> RESHAPE
    RESHAPE --> ZOOM
    ZOOM --> CONCAT
    CONCAT --> UPDATE
```

Sources: [libml/utils_vit.py:163-198]()

The rescaling handles three scenarios:
1. **Standard fine-tuning**: Different input resolution requires spatial interpolation
2. **With prompts**: Additional prompt tokens require replicating the CLS token embedding and adjusting spatial grid size
3. **Without CLS token**: All positions are treated as grid positions

**Example Calculation**:
- Original ViT-B/16 on 224×224: 196 spatial patches + 1 CLS = 197 positions
- With 5 prompts of length 5 each: 25 prompt tokens + 1 CLS + 196 patches = 222 positions
- The CLS embedding is replicated 26 times (CLS + prompts), and the 196 spatial positions remain

## Dataset-Specific Helpers

### ImageNet-R Label Mapping

ImageNet-R contains 200 classes selected from the full ImageNet-1K. The [helper/imagenet_r.py]() module provides mappings between original ImageNet class IDs and the continuous 0-199 range used in Split ImageNet-R.

**ImageNet-R Label Mapping Structure**

```mermaid
graph LR
    subgraph "Original ImageNet-1K Space"
        ORIG_IDS["Original Class IDs<br/>e.g., 1, 2, 4, 6, 8...<br/>Non-contiguous, 0-999 range"]
    end
    
    subgraph "ImageNet-R Space"
        MAPPED_IDS["Mapped Class IDs<br/>0-199 contiguous range"]
    end
    
    subgraph "Mapping Structures"
        IR_LABEL_MAP["IR_LABEL_MAP<br/>Lines 21-222<br/>Dict: {orig_id: mapped_id}"]
        
        IR_LABEL_MAP_NP["IR_LABEL_MAP_NP<br/>Lines 225-227<br/>Array[1000]: -1 or mapped_id"]
        
        IR_LABEL_MAP_TF["IR_LABEL_MAP_TF<br/>Line 228<br/>TensorFlow tensor version"]
        
        IR_LABEL_LIST["IR_LABEL_LIST<br/>Lines 231-245<br/>List of 200 original IDs"]
        
        IR_LABEL_LIST_NP["IR_LABEL_LIST_NP<br/>Line 247<br/>NumPy array version"]
    end
    
    ORIG_IDS -->|"Used in<br/>original dataset"| IR_LABEL_MAP
    IR_LABEL_MAP -->|"Maps to"| MAPPED_IDS
    IR_LABEL_MAP --> IR_LABEL_MAP_NP
    IR_LABEL_MAP_NP --> IR_LABEL_MAP_TF
    IR_LABEL_LIST --> IR_LABEL_LIST_NP
```

Sources: [helper/imagenet_r.py:21-247]()

**Usage Pattern**:
- `IR_LABEL_MAP`: Python dict for CPU-based mapping operations
- `IR_LABEL_MAP_NP`: NumPy array indexed by original class ID, returns mapped ID or -1 for classes not in ImageNet-R
- `IR_LABEL_MAP_TF`: TensorFlow tensor for efficient batch mapping in data pipelines
- `IR_LABEL_LIST`: List of the 200 selected class IDs for constructing continual learning task splits

### Class Statistics

The [helper/class_stats.py]() module provides pre-computed class-level statistics for calculating dataset sizes when filtering by class subsets.

**Class Statistics Structure**

```mermaid
graph TD
    subgraph "CLASS_STATS Dictionary"
        ROOT["CLASS_STATS<br/>Lines 34-1049"]
        
        C10["'cifar10'<br/>Lines 35-38"]
        C100["'cifar100'<br/>Lines 40-43"]
        IN["'imagenet2012'<br/>Lines 45-1049"]
        
        ROOT --> C10
        ROOT --> C100
        ROOT --> IN
    end
    
    subgraph "Structure Per Dataset"
        TRAIN["'train': {class_id: num_examples}"]
        TEST_VAL["'test' or 'validation':<br/>{class_id: num_examples}"]
    end
    
    C10 --> TRAIN
    C10 --> TEST_VAL
    
    subgraph "get_number_filtered_examples()"
        FUNC["Function<br/>Lines 19-31"]
        INPUT_FUNC["dataset, subclasses"]
        OUTPUT_FUNC["[train_count, test_count]"]
        
        FUNC --> INPUT_FUNC
        FUNC --> OUTPUT_FUNC
    end
    
    CLASS_STATS --> FUNC
```

Sources: [helper/class_stats.py:19-31](), [helper/class_stats.py:34-1049]()

**Dataset Statistics**:
| Dataset | Train Examples/Class | Test Examples/Class | Total Classes |
|---------|---------------------|---------------------|---------------|
| CIFAR-10 | 5000 | 1000 | 10 |
| CIFAR-100 | 500 | 100 | 100 |
| ImageNet-2012 | ~1300 (varies) | 50 | 1000 |

The `get_number_filtered_examples()` function sums statistics for a given class subset:
```python
# Example: Get counts for CIFAR-100 classes 0-9
train_count, test_count = get_number_filtered_examples('cifar100', range(10))
# Returns: [5000, 1000]  (500 × 10, 100 × 10)
```

## Parameter Tree Utilities

### Dictionary Flattening and Recovery

The parameter tree utilities enable manipulation of nested parameter dictionaries, which is essential for checkpoint inspection and adaptation.

**Parameter Tree Transformation**

```mermaid
flowchart LR
    subgraph "Nested Structure"
        NESTED["{'Transformer':<br/>  {'posembed_input':<br/>    {'pos_embedding': array}}<br/> 'head':<br/>  {'kernel': array,<br/>   'bias': array}}"]
    end
    
    subgraph "Flattened Structure"
        FLAT["{'Transformer/posembed_input/pos_embedding': array,<br/>'head/kernel': array,<br/>'head/bias': array}"]
    end
    
    subgraph "Operations"
        FLATTEN["_flatten_dict()<br/>Lines 29-43<br/>Separator: '/'"]
        
        RECOVER["recover_tree()<br/>Lines 81-107<br/>Split on '/'"]
    end
    
    NESTED -->|"Flatten"| FLATTEN
    FLATTEN --> FLAT
    FLAT -->|"Recover"| RECOVER
    RECOVER --> NESTED
```

Sources: [libml/utils_vit.py:29-43](), [libml/utils_vit.py:81-107]()

**Key Features**:
- **Separator**: Uses '/' as the path separator (e.g., `'Transformer/posembed_input/pos_embedding'`)
- **Empty Dict Handling**: Preserves explicitly set empty dictionaries [libml/utils_vit.py:39-41]()
- **Recursive Recovery**: The `recover_tree()` function recursively rebuilds nested structure by splitting keys on the first '/' [libml/utils_vit.py:96-106]()

### Checkpoint Loading

The `load()` function in [libml/utils_vit.py:110-118]() handles low-level checkpoint loading from `.npz` files:

```mermaid
flowchart LR
    NPZ["Checkpoint File<br/>.npz format"]
    
    LOAD["load()<br/>Lines 110-118"]
    
    UNPACK["Unpack keys and values<br/>Line 114"]
    
    RECOVER["recover_tree()<br/>Reconstruct nested structure"]
    
    CONVERT["convert_pre_linen()<br/>Line 115<br/>FLAX compatibility"]
    
    UNFREEZE["Unfreeze FrozenDict<br/>Lines 116-117"]
    
    PARAMS["Parameter Dictionary"]
    
    NPZ --> LOAD
    LOAD --> UNPACK
    UNPACK --> RECOVER
    RECOVER --> CONVERT
    CONVERT --> UNFREEZE
    UNFREEZE --> PARAMS
```

Sources: [libml/utils_vit.py:110-118]()

The function uses TensorFlow's `gfile` for loading, ensuring compatibility with various file systems (local, GCS, etc.).

## Integration with Main System

**Utilities Usage in System Architecture**

```mermaid
flowchart TD
    subgraph "Initialization Phase"
        MAIN["main.py<br/>Experiment setup"]
        CONFIG["Configuration<br/>init_checkpoint path"]
    end
    
    subgraph "utils_vit.py"
        LOAD_PRETRAINED["load_pretrained()<br/>Adapt checkpoint"]
        LOAD["load()<br/>Read .npz file"]
        INSPECT["inspect_params()<br/>Validate structure"]
    end
    
    subgraph "Model Creation"
        VIT_CREATE["models/vit.py<br/>create_model()"]
        INIT_PARAMS["Initialize model parameters<br/>init_params"]
    end
    
    subgraph "Dataset Helpers"
        IMR_HELPER["helper/imagenet_r.py<br/>Label mapping"]
        STATS_HELPER["helper/class_stats.py<br/>Class statistics"]
    end
    
    subgraph "Input Pipeline"
        INPUT_PIPELINE["libml/input_pipeline.py<br/>Dataset loading"]
    end
    
    MAIN --> CONFIG
    CONFIG --> LOAD_PRETRAINED
    CONFIG --> VIT_CREATE
    VIT_CREATE --> INIT_PARAMS
    INIT_PARAMS --> LOAD_PRETRAINED
    LOAD_PRETRAINED --> LOAD
    LOAD_PRETRAINED --> INSPECT
    
    INPUT_PIPELINE --> IMR_HELPER
    INPUT_PIPELINE --> STATS_HELPER
    
    LOAD_PRETRAINED --> TRAIN["train_continual.py<br/>Training starts with<br/>adapted parameters"]
```

Sources: [libml/utils_vit.py](), [helper/imagenet_r.py](), [helper/class_stats.py]()

The utilities are invoked early in the execution pipeline:
1. **main.py** reads configuration specifying `init_checkpoint` path
2. **create_model()** generates initial parameter structure
3. **load_pretrained()** loads pretrained weights and adapts them for continual learning
4. **Input pipeline** uses dataset helpers for label mapping and statistics
5. Training proceeds with adapted parameters

This design ensures checkpoint loading and adaptation happens once at startup, minimizing overhead during continual learning training loops.

---

# Page: Data Augmentation

# Data Augmentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [augment/augment_ops.py](augment/augment_ops.py)
- [libml/input_pipeline.py](libml/input_pipeline.py)

</details>



## Purpose and Scope

This document describes the data augmentation system used in the L2P/DualPrompt repository. Data augmentation is applied to training data to improve model generalization and prevent overfitting in continual learning scenarios. The system supports both per-image transformations (applied before batching) and batch-level transformations (applied after batching).

For information about the overall data pipeline and dataset loading, see [Input Pipeline](#5.5). For training configuration options related to augmentation, see [Common Configuration Parameters](#7.3).

**Sources:** [libml/input_pipeline.py:37-40](), [augment/augment_ops.py:1-681]()

## Augmentation Architecture

The augmentation system operates in two stages within the data pipeline:

1. **Per-Image Stage**: Individual augmentation operations applied to each image during preprocessing, before batching
2. **Batch Stage**: Augmentation operations that require a batch of images, such as Mixup and CutMix

### Two-Stage Pipeline

```mermaid
flowchart TD
    DS["Dataset Source<br/>(TFDS)"]
    PREP["Basic Preprocessing<br/>decode, resize"]
    
    subgraph "Stage 1: Per-Image Augmentation"
        COLOR["Color Jittering<br/>color_map_fn"]
        RANDERASE["Random Erasing<br/>random_erasing"]
        CUTOUT["Cutout<br/>cutout"]
        GEOMETRIC["Geometric Transforms<br/>rotate, translate, shear"]
        NORM["Normalization<br/>mean/std or 0-1"]
    end
    
    BATCH["Batching<br/>batch_dims"]
    
    subgraph "Stage 2: Batch Augmentation"
        MIXUP["Mixup<br/>batch_mixup"]
        CUTMIX["CutMix<br/>batch_cutmix"]
    end
    
    TRAIN["Training Iterator"]
    
    DS --> PREP
    PREP --> COLOR
    COLOR --> RANDERASE
    RANDERASE --> CUTOUT
    CUTOUT --> GEOMETRIC
    GEOMETRIC --> NORM
    NORM --> BATCH
    BATCH --> MIXUP
    MIXUP --> CUTMIX
    CUTMIX --> TRAIN
```

**Sources:** [libml/input_pipeline.py:43-76](), [libml/input_pipeline.py:502-562]()

### Configuration-Driven Selection

```mermaid
graph TD
    CONFIG["config: ConfigDict"]
    
    subgraph "Augmentation Flags"
        USE_CUSTOM["config.augment<br/>config.colorjitter<br/>config.random_erasing"]
        USE_BATCH["config.mix"]
    end
    
    subgraph "Selection Logic"
        CHECK1["use_custom_process =<br/>augment OR random_erasing<br/>OR colorjitter"]
        CHECK2["use_batch_process =<br/>mix"]
    end
    
    subgraph "Function Selection"
        PREP_FN["preprocess.get_augment_preprocess"]
        BATCH_FN["preprocess.create_mix_augment"]
        NONE["None"]
    end
    
    CONFIG --> USE_CUSTOM
    CONFIG --> USE_BATCH
    USE_CUSTOM --> CHECK1
    USE_BATCH --> CHECK2
    
    CHECK1 -->|True| PREP_FN
    CHECK1 -->|False| NONE
    CHECK2 -->|True| BATCH_FN
    CHECK2 -->|False| NONE
```

**Sources:** [libml/input_pipeline.py:88-92](), [libml/input_pipeline.py:502-509]()

## Per-Image Augmentations

Per-image augmentations are applied individually to each image during the preprocessing stage, before images are batched together. These augmentations are configured through the `config.augment`, `config.colorjitter`, and `config.random_erasing` parameters.

### Color Jittering

The `color_map_fn` function applies color distortions to improve model robustness to color variations.

**Function:** `color_map_fn(image, size, strength=0.5, crop=False)`

**Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `image` | `tf.Tensor` | Input image in uint8 format |
| `size` | `int` | Target size for the image |
| `strength` | `float` | Strength of color jittering (default: 0.5) |
| `crop` | `bool` | Whether to apply cropping (default: False) |

**Implementation details:**
- Converts image to [0,1] range
- Applies color distortions via `color_util.preprocess_for_train`
- Converts back to uint8 format
- Controlled by `config.colorjitter` parameters in configuration

**Sources:** [augment/augment_ops.py:34-51](), [libml/input_pipeline.py:124]()

### Random Erasing

Random erasing masks random rectangular regions of the image with noise, forcing the model to learn from partial information.

**Function:** `random_erasing(rng, image, erase_prob, min_area=0.02, max_area=1/3, min_aspect=0.3, max_aspect=None)`

```mermaid
flowchart LR
    IMG["Input Image"]
    RNG["RNG Seed"]
    
    subgraph "Sampling"
        AREA["Sample target_area<br/>[min_area, max_area]"]
        RATIO["Sample aspect_ratio<br/>[min_aspect, max_aspect]"]
    end
    
    subgraph "Mask Generation"
        BBOX["_rand_bbox_mask<br/>Generate mask"]
    end
    
    subgraph "Erasing"
        NOISE["Generate Gaussian noise"]
        APPLY["Apply mask:<br/>(1-mask)*image + mask*noise"]
    end
    
    subgraph "Decision"
        PROB{"random < erase_prob?"}
    end
    
    OUT["Output Image"]
    
    RNG --> AREA
    RNG --> RATIO
    AREA --> BBOX
    RATIO --> BBOX
    BBOX --> NOISE
    IMG --> APPLY
    NOISE --> APPLY
    APPLY --> PROB
    IMG --> PROB
    PROB -->|Yes| OUT
    PROB -->|No| OUT
```

**Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `erase_prob` | `float` | Probability of applying random erasing |
| `min_area` | `float` | Minimum area ratio to erase (default: 0.02) |
| `max_area` | `float` | Maximum area ratio to erase (default: 1/3) |
| `min_aspect` | `float` | Minimum aspect ratio (default: 0.3) |
| `max_aspect` | `float` | Maximum aspect ratio (default: computed from min) |

**Sources:** [augment/augment_ops.py:215-251](), [augment/augment_ops.py:184-212]()

### Cutout

Cutout masks a fixed-size square region of the image with a constant replacement value (128).

**Function:** `cutout(rng, image, scale=0.5)`

**Implementation:**
- Computes cutout size based on `scale` parameter (default: 50% of image dimensions)
- Randomly samples location for the cutout region
- Fills the region with `REPLACE_VALUE = 128`
- Returns the modified image

**Comparison with Random Erasing:**
| Feature | Cutout | Random Erasing |
|---------|--------|----------------|
| Mask shape | Square | Rectangular (variable aspect ratio) |
| Fill value | Constant (128) | Gaussian noise |
| Region sampling | Random location | Random location and size |
| Deterministic fill | Yes | No (random noise) |

**Sources:** [augment/augment_ops.py:254-290](), [augment/augment_ops.py:31]()

### Geometric Transformations

The repository includes various geometric transformation operations, all available through the `NAME_TO_FUNC` dictionary.

**Available Operations:**

| Operation | Function | Description |
|-----------|----------|-------------|
| `Rotate` | `rotate(image, degrees)` | Rotates image by specified degrees |
| `TranslateX` | `translate_x(image, pixels)` | Translates horizontally |
| `TranslateY` | `translate_y(image, pixels)` | Translates vertically |
| `ShearX` | `shear_x(image, level)` | Shears parallel to x-axis |
| `ShearY` | `shear_y(image, level)` | Shears parallel to y-axis |
| `Rescale` | `rescale(image, level)` | Crops and rescales image |

**Other Transformations:**

| Operation | Function | Description |
|-----------|----------|-------------|
| `AutoContrast` | `autocontrast(image)` | Maximizes contrast by scaling channel values |
| `Equalize` | `equalize(image)` | Equalizes image histogram |
| `Invert` | `invert(image)` | Inverts pixel values (255 - pixel) |
| `Posterize` | `posterize(image, bits)` | Reduces color bit depth |
| `Solarize` | `solarize(image, threshold)` | Inverts pixels above threshold |
| `Color` | `color(image, factor)` | Adjusts color saturation |
| `Contrast` | `contrast(image, factor)` | Adjusts contrast |
| `Brightness` | `brightness(image, factor)` | Adjusts brightness |
| `Sharpness` | `sharpness(image, factor)` | Adjusts sharpness |
| `Blur` | `blur(image, factor)` | Applies blur filter |
| `Smooth` | `smooth(image, factor)` | Applies smoothing filter |

**Sources:** [augment/augment_ops.py:422-467](), [augment/augment_ops.py:469-655](), [augment/augment_ops.py:657-680]()

## Batch Augmentations

Batch augmentations operate on batches of images and their labels simultaneously. These are applied after batching using deterministic per-batch RNG seeds.

### Mixup

Mixup creates virtual training examples by linearly interpolating pairs of images and their labels.

**Function:** `batch_mixup(rng, x, l, beta=0.75, smoothing=0.)`

**Algorithm:**
```mermaid
flowchart TD
    INPUT["Input:<br/>x [batch, H, W, C]<br/>l [batch, num_classes]"]
    
    SMOOTH{"smoothing > 0?"}
    LABEL_SMOOTH["Apply label smoothing"]
    
    SAMPLE["Sample mixing weight:<br/>mix ~ Beta(beta, beta)<br/>mix = max(mix, 1-mix)"]
    
    SHUFFLE["Shuffle batch indices"]
    GATHER["Gather shuffled:<br/>xs = x[indices]<br/>ls = l[indices]"]
    
    MIX_IMG["xmix = x * mix + xs * (1 - mix)"]
    MIX_LABEL["lmix = l * mix + ls * (1 - mix)"]
    
    OUTPUT["Output: xmix, lmix"]
    
    INPUT --> SMOOTH
    SMOOTH -->|Yes| LABEL_SMOOTH
    SMOOTH -->|No| SAMPLE
    LABEL_SMOOTH --> SAMPLE
    SAMPLE --> SHUFFLE
    SHUFFLE --> GATHER
    GATHER --> MIX_IMG
    GATHER --> MIX_LABEL
    MIX_IMG --> OUTPUT
    MIX_LABEL --> OUTPUT
```

**Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `rng` | `tf.Tensor` | Random seed for sampling |
| `x` | `tf.Tensor` | Batch of images [batch_size, H, W, 3] |
| `l` | `tf.Tensor` | Batch of label probabilities [batch_size, num_classes] |
| `beta` | `float` | Beta distribution parameter (default: 0.75) |
| `smoothing` | `float` | Label smoothing parameter (default: 0.0) |

**Returns:** Tuple of mixed images and mixed labels

**Sources:** [augment/augment_ops.py:152-181]()

### CutMix

CutMix combines parts of two images by cutting and pasting rectangular regions, with labels mixed proportionally to the area.

**Function:** `batch_cutmix(rng, images, label_probs, beta=1.0, smoothing=0.)`

**Algorithm:**

```mermaid
flowchart TD
    INPUT["Input:<br/>images [batch, H, W, C]<br/>label_probs [batch, num_classes]"]
    
    SMOOTH{"smoothing > 0?"}
    LABEL_SMOOTH["Apply label smoothing"]
    
    SAMPLE_BETA["Sample mixing weight:<br/>mix_weight ~ Beta(beta, beta)"]
    
    COMPUTE_RATIO["Compute ratio:<br/>ratio = sqrt(mix_weight)"]
    
    COMPUTE_SIZE["Compute mask size:<br/>mask_h = ratio * H<br/>mask_w = ratio * W"]
    
    SAMPLE_MASK["_sample_batch_mask:<br/>Generate boolean masks<br/>with random positions"]
    
    MIX_IMAGES["Mix images:<br/>where(mask, images, images[::-1])"]
    
    MIX_LABELS["Mix labels proportionally:<br/>label_probs * mix_weight +<br/>label_probs[::-1] * (1 - mix_weight)"]
    
    OUTPUT["Output:<br/>mixed images, mixed labels"]
    
    INPUT --> SMOOTH
    SMOOTH -->|Yes| LABEL_SMOOTH
    SMOOTH -->|No| SAMPLE_BETA
    LABEL_SMOOTH --> SAMPLE_BETA
    SAMPLE_BETA --> COMPUTE_RATIO
    COMPUTE_RATIO --> COMPUTE_SIZE
    COMPUTE_SIZE --> SAMPLE_MASK
    SAMPLE_MASK --> MIX_IMAGES
    SAMPLE_BETA --> MIX_LABELS
    MIX_IMAGES --> OUTPUT
    MIX_LABELS --> OUTPUT
```

**Key Differences from Mixup:**

| Aspect | Mixup | CutMix |
|--------|-------|--------|
| Image mixing | Linear interpolation of full images | Cut and paste rectangular regions |
| Label mixing | Based on mixing weight | Based on area proportion |
| Spatial information | Blended throughout | Preserved in regions |
| Visual appearance | Blurred overlay | Sharp boundaries |

**Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `rng` | `tf.Tensor` | Random seed for sampling |
| `images` | `tf.Tensor` | Batch of images [batch_size, H, W, 3] |
| `label_probs` | `tf.Tensor` | Batch of label probabilities [batch_size, num_classes] |
| `beta` | `float` | Beta distribution parameter (default: 1.0) |
| `smoothing` | `float` | Label smoothing parameter (default: 0.0) |

**Sources:** [augment/augment_ops.py:102-149](), [augment/augment_ops.py:54-99]()

### Batch Augmentation Integration

Batch augmentations are applied using deterministic per-batch RNG to ensure reproducibility.

**Function:** `preprocess_with_per_batch_rng(ds, preprocess_fn, rng)`

**Implementation:**
- Takes a dataset and batch preprocessing function
- Enumerates dataset to get batch indices
- For each batch, derives a deterministic RNG by folding in the batch index
- Applies the preprocessing function with the derived RNG
- Removes the RNG from the output features

**Usage in Pipeline:**
```python
# In create_datasets function
if batch_preprocess_fn:
    train_ds = train_ds.batch(batch_dims[-1], drop_remainder=True)
    train_ds = preprocess_with_per_batch_rng(
        train_ds, batch_preprocess_fn, rng=data_rng2)
    for batch_size in reversed(batch_dims[:-1]):
        train_ds = train_ds.batch(batch_size, drop_remainder=True)
    train_ds = train_ds.prefetch(4)
```

**Sources:** [libml/input_pipeline.py:43-76](), [libml/input_pipeline.py:555-562]()

## Configuration and Integration

### Configuration Parameters

Augmentation is controlled through the configuration dictionary passed to dataset creation functions.

**Per-Image Augmentation Configuration:**

| Config Key | Type | Purpose |
|------------|------|---------|
| `config.augment` | `ConfigDict` | Specifies augmentation type and parameters |
| `config.augment.type` | `str` | Type of augmentation (e.g., "autoaugment") |
| `config.augment.size` | `int` | Input size for augmentation operations |
| `config.colorjitter` | `ConfigDict` | Color jittering parameters |
| `config.random_erasing` | `ConfigDict` | Random erasing parameters |

**Batch Augmentation Configuration:**

| Config Key | Type | Purpose |
|------------|------|---------|
| `config.mix` | `ConfigDict` | Mix augmentation parameters |
| `config.mix.type` | `str` | Type of mix ("mixup" or "cutmix") |
| `config.mix.beta` | `float` | Beta parameter for mixing distribution |
| `config.mix.smoothing` | `float` | Label smoothing parameter |

**Normalization Configuration:**

| Config Key | Type | Purpose |
|------------|------|---------|
| `config.norm_01` | `bool` | If True, use [0,1] normalization; if False, use mean/std |

**Sources:** [libml/input_pipeline.py:88-92](), [libml/input_pipeline.py:502-509]()

### Integration with Dataset Types

Different dataset types have slightly different augmentation configurations:

```mermaid
graph TB
    subgraph "ImageNet Datasets"
        IN_CONFIG["config.dataset:<br/>imagenet2012, imagenet"]
        IN_SIZE["Resize: config.resize_size<br/>Crop: config.input_size"]
        IN_MEAN["Mean: IMAGENET_DEFAULT_MEAN<br/>Std: IMAGENET_DEFAULT_STD"]
    end
    
    subgraph "CIFAR/SVHN Datasets"
        CIFAR_CONFIG["config.dataset:<br/>cifar10, cifar100, svhn_cropped"]
        CIFAR_SIZE["Default size: 32<br/>Can resize for ViT: config.resize_size"]
        CIFAR_MEAN["Mean: CIFAR10_MEAN/CIFAR100_MEAN<br/>Std: CIFAR10_STD/CIFAR100_STD"]
    end
    
    subgraph "CORe50 Dataset"
        CORE_CONFIG["config.dataset:<br/>core50_*"]
        CORE_SIZE["Default size: 128<br/>Can resize for ViT: config.resize_size"]
        CORE_MEAN["Mean: CIFAR10_MEAN<br/>Std: CIFAR10_STD"]
    end
    
    subgraph "MNIST Variants"
        MNIST_CONFIG["config.dataset:<br/>mnist, fashion_mnist, not_mnist"]
        MNIST_SIZE["Default size: 28<br/>Convert grayscale to RGB<br/>Can resize for ViT"]
        MNIST_MEAN["Mean: CIFAR10_MEAN<br/>Std: CIFAR10_STD"]
    end
    
    AUGMENT["get_augment_preprocess()"]
    
    IN_MEAN --> AUGMENT
    CIFAR_MEAN --> AUGMENT
    CORE_MEAN --> AUGMENT
    MNIST_MEAN --> AUGMENT
```

**Dataset-Specific Details:**

| Dataset Type | Default Size | Mean/Std | Special Handling |
|--------------|--------------|----------|------------------|
| ImageNet | 224×224 | ImageNet stats | Direct preprocessing |
| CIFAR-10/100 | 32×32 | CIFAR stats | Can resize for ViT pretraining |
| SVHN | 32×32 | CIFAR-10 stats | Same as CIFAR |
| CORe50 | 128×128 | CIFAR-10 stats | JPEG decode required |
| MNIST variants | 28×28 | CIFAR-10 stats | Grayscale to RGB conversion |
| ImageNet-R | Variable | CIFAR-10 stats | Label remapping required |

**Sources:** [libml/input_pipeline.py:95-159](), [libml/input_pipeline.py:160-237](), [libml/input_pipeline.py:239-321](), [libml/input_pipeline.py:322-407]()

### Function Selection Flow

```mermaid
flowchart TD
    START["get_dataset_fns(config)"]
    
    CHECK_CUSTOM{"use_custom_process =<br/>augment OR random_erasing<br/>OR colorjitter?"}
    
    CHECK_NORM{"config.norm_01?"}
    
    CUSTOM_PATH["preprocess_fn =<br/>get_augment_preprocess(<br/>augment, colorjitter,<br/>random_erasing, mean, std)"]
    
    SIMPLE_01["preprocess_fn =<br/>train_preprocess<br/>(0-1 normalization)"]
    
    SIMPLE_MEANSTD["preprocess_fn =<br/>get_augment_preprocess(<br/>None, None, None,<br/>mean, std)"]
    
    EVAL["eval_preprocess_fn =<br/>eval_preprocess<br/>(mean, std, sizes)"]
    
    CHECK_BATCH{"config.mix?"}
    
    BATCH_AUG["batch_preprocess_fn =<br/>create_mix_augment<br/>(num_classes, **config.mix)"]
    
    NO_BATCH["batch_preprocess_fn =<br/>None"]
    
    RETURN["Return:<br/>dataset_builder, train_split,<br/>preprocess_fn, eval_preprocess_fn,<br/>test_split_name, batch_preprocess_fn"]
    
    START --> CHECK_CUSTOM
    CHECK_CUSTOM -->|Yes| CUSTOM_PATH
    CHECK_CUSTOM -->|No| CHECK_NORM
    CHECK_NORM -->|Yes| SIMPLE_01
    CHECK_NORM -->|No| SIMPLE_MEANSTD
    
    CUSTOM_PATH --> EVAL
    SIMPLE_01 --> EVAL
    SIMPLE_MEANSTD --> EVAL
    
    EVAL --> CHECK_BATCH
    CHECK_BATCH -->|Yes| BATCH_AUG
    CHECK_BATCH -->|No| NO_BATCH
    
    BATCH_AUG --> RETURN
    NO_BATCH --> RETURN
```

**Sources:** [libml/input_pipeline.py:78-513]()

## Implementation Details

### Deterministic RNG Management

The augmentation system uses stateless RNG operations to ensure reproducibility across runs.

**Key Functions:**
- `tf.random.experimental.stateless_fold_in(rng, example_index)`: Derives per-example RNG from base RNG and example index
- `tf.random.experimental.stateless_split(rng, n)`: Splits RNG into n independent RNGs
- `tf.random.stateless_uniform(shape, seed, ...)`: Generates random values deterministically

**RNG Flow:**

```mermaid
sequenceDiagram
    participant Main as main.py
    participant Train as train_continual.py
    participant Input as input_pipeline
    participant Batch as Batch Augmentation
    participant Image as Image Augmentation
    
    Main->>Train: data_rng (base seed)
    Train->>Input: create_datasets(config, data_rng)
    Input->>Input: split: data_rng1, data_rng2
    Input->>Image: data_rng1 for per-image
    Input->>Batch: data_rng2 for batch
    
    loop For each example
        Image->>Image: fold_in(data_rng1, example_idx)
        Image->>Image: Apply augmentation with derived RNG
    end
    
    loop For each batch
        Batch->>Batch: fold_in(data_rng2, batch_idx)
        Batch->>Batch: Apply batch augmentation with derived RNG
    end
```

**Sources:** [libml/input_pipeline.py:43-76](), [libml/input_pipeline.py:539-562]()

### Wrap/Unwrap Pattern

Geometric transformations use a wrap/unwrap pattern to handle image boundaries correctly.

**Functions:**
- `wrap(image)`: Adds an alpha channel with all 1s
- `unwrap(image)`: Removes alpha channel and fills empty regions with REPLACE_VALUE (128)

**Purpose:**
- Transformations like rotation and translation create empty regions
- The alpha channel tracks which pixels are valid
- Empty pixels are filled with a neutral gray value (128)

**Usage Example:**
```python
# In rotate function
def rotate(image, degrees):
    radians = degrees * math.pi / 180.0
    image = image_transform.rotate(wrap(image), radians)
    return unwrap(image)
```

**Sources:** [augment/augment_ops.py:316-360](), [augment/augment_ops.py:422-432]()

### Operation Registry

All augmentation operations are registered in the `NAME_TO_FUNC` dictionary for easy lookup.

**Structure:**
```python
NAME_TO_FUNC = {
    'Identity': tf.identity,
    'AutoContrast': autocontrast,
    'Rotate': rotate,
    'Posterize': posterize,
    # ... more operations
}
```

This registry enables:
- Dynamic selection of augmentation operations by name
- AutoAugment and RandAugment policy implementation
- Easy extension with new augmentation types

**Sources:** [augment/augment_ops.py:657-680]()

### Performance Considerations

**Batching Strategy:**
- Per-image augmentations are applied before batching using `map` with `AUTOTUNE` parallelism
- Batch augmentations are applied after batching to avoid redundant computation
- The pipeline uses `prefetch(4)` to overlap data loading with training

**Memory Management:**
- Images are kept as JPEG-encoded bytes during dataset loading (via `SkipDecoding`)
- Decoding happens during preprocessing to save memory
- Augmentation operates on decoded images

**Determinism:**
- All random operations use stateless functions with explicit seeds
- Per-example and per-batch RNGs are derived deterministically
- Ensures reproducibility across runs with the same seed

**Sources:** [libml/input_pipeline.py:542-562]()

---

# Page: Benchmarks and Datasets

# Benchmarks and Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [libml/input_pipeline.py](libml/input_pipeline.py)

</details>



This document provides a comprehensive reference for all continual learning benchmarks and datasets supported by the L2P/DualPrompt repository. It describes the benchmark creation functions in [libml/input_pipeline.py](), the task construction mechanisms, and the data preprocessing pipeline.

For detailed configuration parameters for specific benchmarks, see the Configuration Guide ([#7](#7)). For information about data preprocessing and augmentation operations, see Data Augmentation ([#5.7](#5.7)). For the complete data pipeline architecture, see Data Pipeline ([#4.3](#4.3)).

## Overview of Supported Benchmarks

The repository supports five primary continual learning benchmarks, each designed to evaluate different aspects of continual learning performance. All benchmarks are task-incremental or class-incremental scenarios where a model learns tasks sequentially.

| Benchmark | Tasks | Classes per Task | Total Classes | Dataset Source | Key Function |
|-----------|-------|------------------|---------------|----------------|--------------|
| Split CIFAR-100 | 10 | 10 | 100 | CIFAR-100 | `create_continual_datasets` |
| Gaussian CIFAR-100 | 200 | Variable (overlapping) | 100 | CIFAR-100 | `create_gaussian_cifar100` |
| Split ImageNet-R | 10 | 20 | 200 | ImageNet-R | `create_split_imagenet_r` |
| CORe50 | 8 | 50 (all) | 50 | CORe50 | `create_core50` |
| 5-Datasets | 5 | 10 | 50 | 5 different datasets | `create_5datasets` |

**Sources:** [README.md:23-28](), [libml/input_pipeline.py:615-985]()

## Benchmark Creation Architecture

The following diagram shows how different benchmark creation functions in `input_pipeline.py` construct continual learning scenarios:

```mermaid
graph TB
    subgraph "Core Dataset Functions"
        GDF["get_dataset_fns()<br/>[input_pipeline.py:78-513]"]
        CD["create_datasets()<br/>[input_pipeline.py:516-596]"]
        CF["class_filter()<br/>[input_pipeline.py:599-612]"]
    end
    
    subgraph "Benchmark Creation Functions"
        CCD["create_continual_datasets()<br/>Split CIFAR-100<br/>[input_pipeline.py:615-654]"]
        CSIR["create_split_imagenet_r()<br/>Split ImageNet-R<br/>[input_pipeline.py:657-691]"]
        C5D["create_5datasets()<br/>5-Datasets<br/>[input_pipeline.py:786-840]"]
        CC50["create_core50()<br/>CORe50<br/>[input_pipeline.py:844-891]"]
        CGC["create_gaussian_cifar100()<br/>Gaussian CIFAR-100<br/>[input_pipeline.py:942-984]"]
    end
    
    subgraph "Outputs"
        TDS["train_ds_list<br/>List of training datasets"]
        EDS["eval_ds_list<br/>List of evaluation datasets"]
        CS["class_stats_list<br/>Number of examples per task"]
        CM["class_mask_list<br/>Class indices per task"]
    end
    
    CCD --> CF
    CSIR --> CF
    C5D --> CD
    CC50 --> CD
    CGC --> CF
    
    CF --> CD
    CD --> GDF
    
    CCD --> TDS
    CCD --> EDS
    CCD --> CS
    CCD --> CM
    
    CSIR --> TDS
    CSIR --> EDS
    CSIR --> CS
    CSIR --> CM
    
    C5D --> TDS
    C5D --> EDS
    C5D --> CS
    C5D --> CM
    
    CC50 --> TDS
    CC50 --> EDS
    CC50 --> CS
    CC50 --> CM
    
    CGC --> TDS
    CGC --> EDS
    CGC --> CS
    CGC --> CM
```

**Sources:** [libml/input_pipeline.py:78-985]()

## Dataset Creation Functions

### Core Dataset Functions

#### get_dataset_fns()

Located at [libml/input_pipeline.py:78-513](), this function returns dataset-specific preprocessing functions and builders. It handles:

- Dataset builder initialization (`tfds.builder`)
- Train/test split definition
- Preprocessing function selection based on dataset type
- Optional data augmentation configuration
- Batch-level augmentation (Mixup, CutMix) setup

Supported dataset types include:
- ImageNet and ImageNet-R
- CIFAR-10/100 and SVHN
- MNIST variants (MNIST, Fashion-MNIST, K-MNIST, not-MNIST)
- CORe50
- DomainNet variants

**Key parameters:**
- `label_offset`: Offsets labels for multi-dataset scenarios (e.g., 5-datasets)
- `subsample_rate`: Subsamples dataset by percentage

#### create_datasets()

Located at [libml/input_pipeline.py:516-596](), this function creates TensorFlow datasets for training and evaluation using the CLU `deterministic_data` API.

**Key features:**
- Deterministic data loading with per-example RNG
- Optional class filtering via `filter_fn`
- Configurable batching and shuffling
- Optional batch-level preprocessing (Mixup/CutMix)
- Device sharding for distributed training

#### class_filter()

Located at [libml/input_pipeline.py:599-612](), this function filters dataset examples to include only specified classes. It returns a boolean tensor indicating which samples to keep.

```python
def class_filter(x, allowed_labels):
  """Filter function to keep only specific classes in a dataset."""
  label = x["label"]
  isallowed = tf.equal(allowed_labels, tf.cast(label, allowed_labels.dtype))
  reduced = tf.reduce_sum(tf.cast(isallowed, tf.float32))
  return tf.greater(reduced, tf.constant(0.))
```

**Sources:** [libml/input_pipeline.py:599-612]()

### Benchmark-Specific Creation Functions

#### create_continual_datasets()

Creates split-style continual learning tasks (e.g., Split CIFAR-100). Located at [libml/input_pipeline.py:615-654]().

**Process:**
1. Determines class order (sequential or random based on `config.continual.rand_seed`)
2. Selects classes for the specified `task_id`
3. Creates a filter function for the selected classes
4. Returns training/evaluation datasets and metadata

**Key configuration:**
- `config.continual.num_tasks`: Number of tasks
- `config.continual.num_classes_per_task`: Classes per task
- `config.continual.rand_seed`: Random seed for class ordering (-1 for sequential)
- `config.reverse_task`: Reverses task order if True

#### create_split_imagenet_r()

Creates the Split ImageNet-R benchmark. Located at [libml/input_pipeline.py:657-691]().

**Key features:**
- Divides 200 ImageNet-R classes into 10 tasks with 20 classes each
- Uses `IR_LABEL_LIST_NP` from [helper/imagenet_r.py]() for label mapping
- Returns lists of datasets, one per task
- Supports reverse task ordering

The function iterates through all tasks and creates filtered datasets for each, returning complete lists rather than a single task.

#### create_5datasets()

Creates the 5-datasets continual learning benchmark. Located at [libml/input_pipeline.py:786-840]().

**Default dataset sequence:**
1. CIFAR-10 (classes 0-9)
2. MNIST (classes 10-19)
3. SVHN (classes 20-29)
4. not-MNIST (classes 30-39)
5. Fashion-MNIST (classes 40-49)

**Key features:**
- Uses `label_offset` to shift labels for each dataset (multiples of 10)
- Supports custom dataset lists via `config.dataset_list`
- Supports subsampling via `config.subsample_rate`
- Handles not-MNIST special split (80/20 train/test from single split)

#### create_core50()

Creates the CORe50 continual learning benchmark. Located at [libml/input_pipeline.py:844-891]().

**Structure:**
- 8 training sessions (s1, s2, s4, s5, s6, s8, s9, s11)
- Single shared test set
- All 50 classes present in each task

**Key features:**
- Each task uses a different session of the same 50 objects
- Evaluates domain-incremental learning rather than class-incremental
- Uses `core50_test` as the common evaluation set

#### create_gaussian_cifar100()

Creates CIFAR-100 with Gaussian task scheduling. Located at [libml/input_pipeline.py:942-984]().

**Key features:**
- Classes appear according to Gaussian probability distributions
- Smooth transitions between tasks (overlapping class distributions)
- Uses `gaussian_schedule()` function at [libml/input_pipeline.py:902-939]()
- Creates variable-length tasks based on schedule

**Gaussian schedule parameters:**
- `num_classes`: 100 (CIFAR-100)
- `num_tasks`: Number of tasks (typically 200)
- `step_per_task`: Training steps per task
- `width`: Gaussian width (default 50)

**Sources:** [libml/input_pipeline.py:615-984]()

## Class Filtering and Task Construction

The following diagram illustrates how class filtering constructs continual learning tasks:

```mermaid
graph LR
    subgraph "Input"
        DS["Dataset<br/>(all classes)"]
        CFG["Config<br/>num_tasks<br/>num_classes_per_task<br/>rand_seed"]
    end
    
    subgraph "Class Selection"
        CO["class_order = np.arange(total_classes)<br/>Optional: np.random.permutation"]
        AC["allowed_classes = class_order[<br/>task_id * num_classes_per_task:<br/>(task_id+1) * num_classes_per_task]"]
        CM2["class_mask = allowed_classes"]
    end
    
    subgraph "Filtering"
        AL["allowed_labels = tf.constant(allowed_classes)"]
        FF["filter_fn = functools.partial(<br/>class_filter,<br/>allowed_labels=allowed_labels)"]
        CF2["class_filter()<br/>Compares each example label<br/>with allowed_labels"]
    end
    
    subgraph "Output"
        FDS["Filtered Dataset<br/>(only selected classes)"]
    end
    
    DS --> CF2
    CFG --> CO
    CO --> AC
    AC --> CM2
    AC --> AL
    AL --> FF
    FF --> CF2
    CF2 --> FDS
```

**Sources:** [libml/input_pipeline.py:599-654]()

## Data Preprocessing Pipeline

Each benchmark uses dataset-specific preprocessing defined in `get_dataset_fns()`. The preprocessing varies by dataset type:

### ImageNet/ImageNet-R Preprocessing

- **Input size:** Configurable via `config.resize_size` (default 224)
- **Crop size:** Configurable via `config.input_size`
- **Normalization:** Mean/std normalization using `IMAGENET_DEFAULT_MEAN` and `IMAGENET_DEFAULT_STD`
- **Training:** Random crop, horizontal flip
- **Evaluation:** Resize and center crop

**ImageNet-R specific:** Label mapping from original ImageNet labels to 0-199 range using `IR_LABEL_MAP_TF` from [helper/imagenet_r.py]().

**Sources:** [libml/input_pipeline.py:95-159]()

### CIFAR/SVHN Preprocessing

- **Input size:** 32 (native) or configurable for ViT models
- **Normalization:** CIFAR-10/CIFAR-100 specific mean/std
- **Training:** Random crop with padding, horizontal flip
- **Evaluation:** No augmentation, just normalization
- **ViT mode:** Resizes to `config.resize_size` (e.g., 224) for pretrained ViT

**Sources:** [libml/input_pipeline.py:239-321]()

### MNIST Variants Preprocessing

- **Input size:** 28 (native) or configurable for ViT models
- **Color conversion:** Grayscale to RGB conversion for ViT compatibility
- **Normalization:** Uses CIFAR-10 mean/std after conversion
- **ViT mode:** Resizes and converts to RGB

**Sources:** [libml/input_pipeline.py:322-407]()

### CORe50 Preprocessing

- **Input size:** 128 (native) or configurable for ViT models
- **Normalization:** CIFAR-10 mean/std
- **Split:** 80/20 train/test split when `config.split_core50=True`
- **ViT mode:** Resizes to match ViT input requirements

**Sources:** [libml/input_pipeline.py:160-237]()

## Dataset Statistics and Metadata

Each benchmark creation function returns four key outputs:

```mermaid
graph TD
    subgraph "Benchmark Creation Function"
        BCF["create_continual_datasets()<br/>create_split_imagenet_r()<br/>create_5datasets()<br/>create_core50()<br/>create_gaussian_cifar100()"]
    end
    
    subgraph "Outputs"
        TDL["train_ds_list: List[tf.data.Dataset]<br/>Training dataset for each task"]
        EDL["eval_ds_list: List[tf.data.Dataset]<br/>Evaluation dataset for each task"]
        CSL["class_stats_list: List[Tuple[int, int]]<br/>Format: (num_train_examples, num_test_examples)<br/>per task"]
        CML["class_mask_list: List[np.ndarray]<br/>Class indices present in each task"]
    end
    
    BCF --> TDL
    BCF --> EDL
    BCF --> CSL
    BCF --> CML
```

### class_stats_list Format

The `class_stats_list` contains tuples of `(train_examples, test_examples)` for each task:

- **Split CIFAR-100:** Computed via `get_number_filtered_examples()` from [helper/class_stats.py]()
- **Split ImageNet-R:** Computed via `get_imagenet_r_class_stats()` at [libml/input_pipeline.py:694-717]()
- **5-Datasets:** Extracted from dataset info splits
- **CORe50:** Training examples per session, shared test set size
- **Gaussian CIFAR-100:** Computed from `num_train_steps_per_task * batch_size * device_count`

### class_mask_list Format

The `class_mask_list` contains numpy arrays of class indices for each task:

- **Split CIFAR-100:** Indices from class ordering (e.g., `[0,1,2,...,9]` for task 0)
- **Split ImageNet-R:** Indices 0-199 distributed across 10 tasks
- **5-Datasets:** Sequential ranges `[0-9]`, `[10-19]`, ..., `[40-49]`
- **CORe50:** All 50 classes `[0-49]` for each task
- **Gaussian CIFAR-100:** Variable class sets based on Gaussian schedule

**Sources:** [libml/input_pipeline.py:615-984]()

## Special Dataset Handling

### not-MNIST Dataset

The not-MNIST dataset requires special handling as it's not in the standard TFDS catalog:

1. Manual download from http://yaroslavvb.com/upload/notMNIST/
2. Conversion to TFDS format following https://www.tensorflow.org/datasets/add_dataset
3. Path configuration at `PATH_TO_NOT_MNIST` in [libml/input_pipeline.py:326]()
4. 80/20 train/test split from single "train" split

**Sources:** [README.md:43-47](), [libml/input_pipeline.py:323-342]()

### CORe50 Dataset

CORe50 also requires manual setup:

1. Download from https://vlomonaco.github.io/core50/
2. Conversion to TFDS format
3. Path configuration at `PATH_TO_CORE50` in [libml/input_pipeline.py:161]()
4. Multiple dataset splits: `core50_s1`, `core50_s2`, ..., `core50_test`

**Sources:** [README.md:43-47](), [libml/input_pipeline.py:160-237]()

### ImageNet-R Label Mapping

ImageNet-R uses a subset of 200 classes from ImageNet-21k. The repository provides:

- `IR_LABEL_LIST_NP`: Numpy array mapping sequential indices (0-199) to original ImageNet class IDs
- `IR_LABEL_MAP_TF`: TensorFlow constant for efficient label conversion during preprocessing

Label conversion occurs in `train_preprocess()` and `eval_preprocess()` at [libml/input_pipeline.py:441-448]() and [libml/input_pipeline.py:457-464]().

**Sources:** [libml/input_pipeline.py:29-30](), [libml/input_pipeline.py:437-468]()

## Augmentation and Batch Processing

The data pipeline supports optional augmentation and batch-level processing:

### Per-Example Augmentation

Configured via `config.augment`, `config.colorjitter`, and `config.random_erasing`:

- Applied in `get_augment_preprocess()` from [libml/preprocess.py]()
- Includes: AutoAugment, RandAugment, Color jittering, Random erasing
- See Data Augmentation ([#5.7](#5.7)) for details

### Batch-Level Augmentation

Configured via `config.mix`:

- Applied via `preprocess_with_per_batch_rng()` at [libml/input_pipeline.py:43-75]()
- Includes: Mixup, CutMix
- Uses deterministic RNG per batch for reproducibility
- Created by `create_mix_augment()` from [libml/preprocess.py]()

**Sources:** [libml/input_pipeline.py:43-75](), [libml/input_pipeline.py:88-91](), [libml/input_pipeline.py:502-509]()

## Usage in Training

The benchmark creation functions are called from `main.py` and used in `train_continual.py`:

1. **Configuration:** Benchmark parameters specified in config files (see Configuration Guide [#7](#7))
2. **Creation:** Appropriate function called based on `config.dataset`
3. **Iteration:** `train_continual.py` iterates through `train_ds_list` and `eval_ds_list`
4. **Evaluation:** `class_mask_list` used to mask logits during task-specific evaluation

For complete training pipeline details, see Training Pipeline ([#4.2](#4.2)).

**Sources:** [libml/input_pipeline.py:1-985](), [README.md:1-114]()

---

# Page: CIFAR-100

# CIFAR-100

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/cifar100_dualprompt.py](configs/cifar100_dualprompt.py)
- [configs/cifar100_gaussian_l2p.py](configs/cifar100_gaussian_l2p.py)
- [configs/cifar100_l2p.py](configs/cifar100_l2p.py)

</details>



## Purpose and Scope

This page documents the CIFAR-100 benchmark configurations and experiments in the L2P/DualPrompt repository. CIFAR-100 serves as a fundamental continual learning benchmark, consisting of 100 classes of 32×32 color images divided into sequential learning tasks. This page covers:

- Standard Split CIFAR-100 (10 tasks with 10 classes each)
- Gaussian Scheduled CIFAR-100 (overlapping class distributions)
- L2P and DualPrompt configuration parameters for CIFAR-100
- Training hyperparameters and model settings

For information about the input pipeline and dataset loading mechanisms, see [Input Pipeline](#5.5). For details about the L2P and DualPrompt methods themselves, see [Learning-to-Prompt](#3.1) and [DualPrompt](#3.2).

---

## Dataset Overview

CIFAR-100 is a standard image classification dataset containing 100 classes with 500 training images and 100 test images per class. In this repository, CIFAR-100 is used as a continual learning benchmark where the 100 classes are divided into sequential tasks.

**Key characteristics:**
- **Total classes**: 100
- **Images per class**: 500 (train), 100 (test)
- **Native resolution**: 32×32 pixels
- **Channels**: 3 (RGB)
- **Preprocessing**: Resized to 224×224 to match ImageNet-pretrained ViT input size

### CIFAR-100 Task Structure

```mermaid
graph LR
    subgraph "CIFAR-100 Dataset"
        C100["100 Classes<br/>50,000 train images<br/>10,000 test images"]
    end
    
    subgraph "Standard Split"
        T1["Task 1<br/>Classes 0-9"]
        T2["Task 2<br/>Classes 10-19"]
        T3["Task 3<br/>Classes 20-29"]
        TDOTS["..."]
        T10["Task 10<br/>Classes 90-99"]
    end
    
    subgraph "Gaussian Schedule"
        GT1["Task 1<br/>Overlapping distribution"]
        GT2["Task 2<br/>Overlapping distribution"]
        GTDOTS["..."]
        GT200["Task 200<br/>Overlapping distribution"]
    end
    
    C100 --> T1
    C100 --> T2
    C100 --> T3
    C100 --> TDOTS
    C100 --> T10
    
    C100 -.-> GT1
    C100 -.-> GT2
    C100 -.-> GTDOTS
    C100 -.-> GT200
```

**Diagram: CIFAR-100 Task Splitting Strategies**

Sources: [configs/cifar100_l2p.py:64-71](), [configs/cifar100_gaussian_l2p.py:64-71]()

---

## Standard Split CIFAR-100

The standard split divides CIFAR-100's 100 classes into 10 sequential tasks, each containing 10 classes. This creates a class-incremental continual learning scenario where the model must learn new classes without forgetting previously learned ones.

### Task Configuration

| Parameter | Value | Configuration Field |
|-----------|-------|-------------------|
| Number of tasks | 10 | `config.continual.num_tasks` |
| Classes per task | 10 | `config.continual.num_classes_per_task` |
| Total classes | 100 | Derived |
| Training mask | Enabled | `config.continual.train_mask` |
| Task-incremental eval | Disabled | `config.continual.eval_task_inc` |

The `train_mask` parameter ensures that during training on task *t*, only the logits corresponding to classes seen up to task *t* are used for computing the loss. This is standard practice in class-incremental continual learning.

### Data Preprocessing Pipeline

```mermaid
flowchart TD
    RAW["CIFAR-100 Raw Data<br/>32×32 RGB images"]
    
    RESIZE["Resize to 224×224<br/>config.input_size = 224"]
    
    NORM["Normalize to [0, 1]<br/>config.norm_01 = True"]
    
    SPLIT["create_continual_datasets()<br/>libml/input_pipeline.py"]
    
    TASKS["train_ds_list: List[Dataset]<br/>eval_ds_list: List[Dataset]<br/>class_masks: Array<br/>class_stats: Dict"]
    
    BATCH["Batch and Shuffle<br/>batch_size = 16<br/>shuffle_buffer = 10000"]
    
    TRAIN["Training Iterator"]
    
    RAW --> RESIZE
    RESIZE --> NORM
    NORM --> SPLIT
    SPLIT --> TASKS
    TASKS --> BATCH
    BATCH --> TRAIN
```

**Diagram: CIFAR-100 Data Preprocessing Flow**

The preprocessing resizes images from 32×32 to 224×224 to match the input requirements of the pretrained ViT-B/16 model. The `norm_01` flag normalizes pixel values to [0, 1] range instead of the typical ImageNet normalization.

Sources: [configs/cifar100_l2p.py:56-79]()

---

## Gaussian Scheduled CIFAR-100

The Gaussian schedule variant creates a different continual learning scenario where class distributions overlap across tasks. Instead of disjoint class sets, each task samples from a Gaussian distribution over the class space, creating more realistic and challenging continual learning conditions.

### Gaussian Schedule Configuration

| Parameter | Value | Configuration Field |
|-----------|-------|-------------------|
| Number of tasks | 200 | `config.continual.num_tasks` |
| Classes per task | 100 (all) | `config.continual.num_classes_per_task` |
| Schedule type | Gaussian | `config.gaussian_schedule = True` |
| Gaussian mode | "" (default) | `config.gaussian_mode` |

The Gaussian schedule uses significantly more tasks (200 vs 10) because each task sees a different distribution over all 100 classes rather than a disjoint subset.

```mermaid
graph TD
    subgraph "Standard Split"
        S_T1["Task 1: Classes 0-9"]
        S_T2["Task 2: Classes 10-19"]
        S_T3["Task 3: Classes 20-29"]
    end
    
    subgraph "Gaussian Schedule"
        G_T1["Task 1: Gaussian(μ=5, σ)"]
        G_T2["Task 2: Gaussian(μ=10, σ)"]
        G_T3["Task 3: Gaussian(μ=15, σ)"]
    end
    
    subgraph "Class Space"
        C0_9["Classes 0-9"]
        C10_19["Classes 10-19"]
        C20_29["Classes 20-29"]
        CMORE["..."]
        C90_99["Classes 90-99"]
    end
    
    S_T1 -.->|Disjoint| C0_9
    S_T2 -.->|Disjoint| C10_19
    S_T3 -.->|Disjoint| C20_29
    
    G_T1 -.->|Overlapping| C0_9
    G_T1 -.->|Overlapping| C10_19
    G_T2 -.->|Overlapping| C0_9
    G_T2 -.->|Overlapping| C10_19
    G_T2 -.->|Overlapping| C20_29
    G_T3 -.->|Overlapping| C10_19
    G_T3 -.->|Overlapping| C20_29
```

**Diagram: Standard vs Gaussian Schedule Task Distributions**

Sources: [configs/cifar100_gaussian_l2p.py:27-30](), [configs/cifar100_gaussian_l2p.py:64-68]()

---

## L2P Configuration for CIFAR-100

### Standard L2P Configuration

The `configs/cifar100_l2p.py` configuration implements the L2P (Learning-to-Prompt) method on standard split CIFAR-100. Below are the key configuration groups:

#### Model Configuration

```mermaid
graph TB
    subgraph "Model Architecture"
        MODEL["config.model_name = 'ViT-B_16'"]
        INIT["config.init_checkpoint<br/>Pretrained ViT-B/16"]
    end
    
    subgraph "Frozen Components"
        FREEZE["config.freeze_part = ['encoder', 'embedding', 'cls']"]
        ENC["Encoder Layers<br/>12 Transformer blocks"]
        EMB["Embedding Layer<br/>Patch embedding"]
        CLS["Classification Head<br/>Final linear layer"]
    end
    
    subgraph "Trainable Components"
        EPROMPT["E-Prompt Pool<br/>config.use_e_prompt = True"]
        KEYS["Prompt Keys<br/>config.prompt_pool_param.prompt_key = True"]
    end
    
    subgraph "Classifier Configuration"
        VITCLS["config.vit_classifier = 'prompt'"]
        CLSTOKEN["config.use_cls_token = True"]
    end
    
    MODEL --> FREEZE
    INIT --> ENC
    INIT --> EMB
    INIT --> CLS
    
    FREEZE -.->|Frozen| ENC
    FREEZE -.->|Frozen| EMB
    FREEZE -.->|Frozen| CLS
    
    EPROMPT -.->|Trainable| KEYS
    
    VITCLS --> CLSTOKEN
```

**Diagram: L2P Model Configuration for CIFAR-100**

| Configuration | Value | Location |
|--------------|-------|----------|
| Model name | `"ViT-B_16"` | [configs/cifar100_l2p.py:24]() |
| Classifier type | `"prompt"` | [configs/cifar100_l2p.py:86]() |
| Use CLS token | `True` | [configs/cifar100_l2p.py:82]() |
| Use G-Prompt | `False` | [configs/cifar100_l2p.py:89]() |
| Use E-Prompt | `True` | [configs/cifar100_l2p.py:92]() |
| E-Prompt layers | `[0]` | [configs/cifar100_l2p.py:93]() |
| Prefix tuning for E-Prompt | `False` | [configs/cifar100_l2p.py:94]() |
| Frozen parts | `["encoder", "embedding", "cls"]` | [configs/cifar100_l2p.py:115]() |

Sources: [configs/cifar100_l2p.py:82-116]()

#### Prompt Pool Configuration

The prompt pool is the core component of L2P, enabling dynamic prompt selection based on input queries.

```mermaid
graph LR
    subgraph "Prompt Pool Parameters"
        POOL["prompt_pool = True"]
        SIZE["pool_size = 10"]
        LENGTH["length = 10"]
        TOPK["top_k = 4"]
    end
    
    subgraph "Key Configuration"
        KEY["prompt_key = True"]
        KEYINIT["prompt_key_init = 'uniform'"]
        EMBKEY["embedding_key = 'cls'"]
    end
    
    subgraph "Selection Mechanism"
        BATCH["batchwise_prompt = True"]
        SHARED_POOL["shared_prompt_pool = False"]
        SHARED_KEY["shared_prompt_key = False"]
    end
    
    subgraph "Masking"
        MASK["use_prompt_mask = False"]
        MASKFIRST["mask_first_epoch = False"]
    end
    
    POOL --> SIZE
    POOL --> LENGTH
    POOL --> TOPK
    
    KEY --> KEYINIT
    KEY --> EMBKEY
    
    SIZE -.->|Selection| TOPK
    EMBKEY -.->|Query from| BATCH
```

**Diagram: L2P Prompt Pool Configuration**

| Parameter | Value | Description | Location |
|-----------|-------|-------------|----------|
| `pool_size` | 10 | Total number of prompts in pool | [configs/cifar100_l2p.py:99]() |
| `length` | 10 | Length of each prompt (tokens) | [configs/cifar100_l2p.py:100]() |
| `top_k` | 4 | Number of prompts selected per instance | [configs/cifar100_l2p.py:101]() |
| `initializer` | `"uniform"` | Prompt initialization strategy | [configs/cifar100_l2p.py:102]() |
| `prompt_key` | `True` | Use learnable keys for prompt selection | [configs/cifar100_l2p.py:103]() |
| `prompt_key_init` | `"uniform"` | Key initialization strategy | [configs/cifar100_l2p.py:110]() |
| `embedding_key` | `"cls"` | Use CLS token embedding for query | [configs/cifar100_l2p.py:111]() |
| `batchwise_prompt` | `True` | Select prompts per batch instance | [configs/cifar100_l2p.py:109]() |

Sources: [configs/cifar100_l2p.py:97-112]()

#### Training Hyperparameters

```mermaid
graph TB
    subgraph "Optimizer Configuration"
        OPT["config.optim = 'adam'"]
        LR["config.learning_rate = 0.03"]
        WD["config.weight_decay = 0"]
        CLIP["config.grad_clip_max_norm = 1.0"]
    end
    
    subgraph "Learning Rate Schedule"
        SCHED["config.learning_rate_schedule = 'constant'"]
        WARM["config.warmup_epochs = 0"]
    end
    
    subgraph "Training Loop"
        EPOCHS["config.num_epochs = 5"]
        BATCH["config.per_device_batch_size = 16"]
        REINIT["config.reinit_optimizer = True"]
    end
    
    subgraph "Regularization"
        PULL["config.pull_constraint = True"]
        COEFF["config.pull_constraint_coeff = 1.0"]
    end
    
    OPT --> LR
    OPT --> WD
    OPT --> CLIP
    
    SCHED --> WARM
    
    EPOCHS --> BATCH
    BATCH --> REINIT
    
    PULL --> COEFF
```

**Diagram: L2P Training Configuration**

| Hyperparameter | Value | Purpose | Location |
|----------------|-------|---------|----------|
| Optimizer | `"adam"` | Adaptive learning rate optimizer | [configs/cifar100_l2p.py:39]() |
| Learning rate | 0.03 | Step size for parameter updates | [configs/cifar100_l2p.py:38]() |
| LR schedule | `"constant"` | No learning rate decay | [configs/cifar100_l2p.py:42]() |
| Weight decay | 0 | No L2 regularization | [configs/cifar100_l2p.py:44]() |
| Gradient clipping | 1.0 | Max norm for gradient clipping | [configs/cifar100_l2p.py:41]() |
| Epochs per task | 5 | Training epochs for each task | [configs/cifar100_l2p.py:45]() |
| Batch size | 16 | Per-device batch size | [configs/cifar100_l2p.py:25]() |
| Reinit optimizer | `True` | Reset optimizer state between tasks | [configs/cifar100_l2p.py:34]() |
| Pull constraint | `True` | Encourage prompt diversity | [configs/cifar100_l2p.py:121]() |
| Pull coefficient | 1.0 | Weight for pull constraint loss | [configs/cifar100_l2p.py:122]() |

**Pull Constraint**: The pull constraint is a regularization term that encourages selected prompts to remain close to their corresponding keys in the embedding space, improving prompt selection stability.

Sources: [configs/cifar100_l2p.py:38-51](), [configs/cifar100_l2p.py:121-122]()

### Gaussian L2P Configuration

The Gaussian schedule configuration ([configs/cifar100_gaussian_l2p.py]()) differs from the standard configuration primarily in the continual learning setup:

**Key Differences:**

| Parameter | Standard | Gaussian | Field |
|-----------|----------|----------|-------|
| `num_tasks` | 10 | 200 | `config.continual.num_tasks` |
| `num_classes_per_task` | 10 | 100 | `config.continual.num_classes_per_task` |
| `gaussian_schedule` | `False` | `True` | `config.gaussian_schedule` |
| `reinit_optimizer` | `True` | `False` | `config.reinit_optimizer` |
| `prompt_histogram` | `True` | `False` | `config.prompt_histogram` |

All other parameters (prompt pool, optimizer settings, model architecture) remain identical between the two configurations.

Sources: [configs/cifar100_l2p.py:29](), [configs/cifar100_l2p.py:34](), [configs/cifar100_gaussian_l2p.py:29](), [configs/cifar100_gaussian_l2p.py:34]()

---

## DualPrompt Configuration for CIFAR-100

DualPrompt extends L2P by adding G-Prompt (general, task-invariant prompts) alongside E-Prompt (task-specific prompts). The configuration is defined in [configs/cifar100_dualprompt.py]().

### DualPrompt Architecture

```mermaid
graph TB
    subgraph "Input"
        INPUT["Image Batch<br/>224×224×3"]
        CLS["CLS Token<br/>Query Vector"]
    end
    
    subgraph "G-Prompt (Layers 0-1)"
        GPROMPT["G-Prompt<br/>length = 5"]
        GPREFIX["Prefix Tuning<br/>use_prefix_tune = True"]
        GLAYERS["Layers [0, 1]<br/>g_prompt_layer_idx"]
    end
    
    subgraph "E-Prompt (Layers 2-4)"
        EPOOL["E-Prompt Pool<br/>pool_size = 10"]
        ESELECT["Top-K Selection<br/>top_k = 1"]
        EPREFIX["Prefix Tuning<br/>use_prefix_tune = True"]
        ELAYERS["Layers [2, 3, 4]<br/>e_prompt_layer_idx"]
    end
    
    subgraph "Frozen ViT Encoder"
        LAYER0["Layer 0"]
        LAYER1["Layer 1"]
        LAYER2["Layer 2"]
        LAYER3["Layer 3"]
        LAYER4["Layer 4"]
        LAYERMORE["Layers 5-11"]
    end
    
    subgraph "Classification"
        CLSOUT["config.vit_classifier = 'token'"]
        LOGITS["Class Logits"]
    end
    
    INPUT --> CLS
    CLS -.->|Query| EPOOL
    EPOOL --> ESELECT
    
    GPROMPT --> GPREFIX
    GPREFIX -.->|Inject| LAYER0
    GPREFIX -.->|Inject| LAYER1
    
    ESELECT --> EPREFIX
    EPREFIX -.->|Inject| LAYER2
    EPREFIX -.->|Inject| LAYER3
    EPREFIX -.->|Inject| LAYER4
    
    LAYER0 --> LAYER1
    LAYER1 --> LAYER2
    LAYER2 --> LAYER3
    LAYER3 --> LAYER4
    LAYER4 --> LAYERMORE
    
    LAYERMORE --> CLSOUT
    CLSOUT --> LOGITS
```

**Diagram: DualPrompt Architecture on CIFAR-100**

Sources: [configs/cifar100_dualprompt.py:87-98]()

### Configuration Comparison: L2P vs DualPrompt

| Feature | L2P | DualPrompt | 
|---------|-----|------------|
| **Prompting Strategy** | | |
| G-Prompt | Disabled | Enabled, length 5, layers [0,1] |
| E-Prompt | Enabled, layer [0] | Enabled, layers [2,3,4] |
| Prefix tuning | No | Yes (both G and E) |
| **Prompt Pool** | | |
| Pool size | 10 | 10 |
| Prompt length | 10 | 5 |
| Top-k | 4 | 1 |
| Use prompt mask | `False` | `True` |
| Shared pool | `False` | `True` |
| **Classifier** | | |
| Type | `"prompt"` | `"token"` |
| **Training** | | |
| Batch size | 16 | 24 |

**Key Distinctions:**

1. **Prompt Distribution**: L2P uses E-Prompt only at layer 0, while DualPrompt uses G-Prompt at early layers (0-1) and E-Prompt at middle layers (2-4).

2. **Prefix Tuning**: DualPrompt uses prefix tuning for both prompt types, modifying attention key/value matrices. L2P uses standard prompt prepending.

3. **Prompt Selection**: DualPrompt selects only 1 E-Prompt (`top_k=1`) with masking enabled, while L2P selects 4 prompts without masking.

4. **Classifier**: DualPrompt uses `"token"` classifier (averaging all tokens), while L2P uses `"prompt"` classifier (averaging prompt tokens).

Sources: [configs/cifar100_l2p.py:86-94](), [configs/cifar100_dualprompt.py:87-98](), [configs/cifar100_l2p.py:97-108](), [configs/cifar100_dualprompt.py:100-115]()

---

## Training Configuration Details

### Input and Preprocessing

Both L2P and DualPrompt configurations use identical preprocessing settings for CIFAR-100:

```mermaid
graph LR
    subgraph "Image Parameters"
        INPUT["config.input_size = 224"]
        RESIZE["config.resize_size = 256"]
        NORM["config.norm_01 = True"]
    end
    
    subgraph "Batch Processing"
        BATCH["config.per_device_batch_size"]
        SHUFFLE["config.shuffle_buffer_size = 10000"]
    end
    
    subgraph "Dataset Loading"
        DS["config.dataset = 'cifar100'"]
        SPLIT["create_continual_datasets()<br/>libml/input_pipeline.py"]
    end
    
    INPUT --> RESIZE
    RESIZE --> NORM
    DS --> SPLIT
    SPLIT --> BATCH
    BATCH --> SHUFFLE
```

**Diagram: Input Configuration Mapping**

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `input_size` | 224 | Target image size for ViT input |
| `resize_size` | 256 | Intermediate size for random cropping |
| `norm_01` | `True` | Normalize pixels to [0,1] instead of ImageNet stats |
| `shuffle_buffer_size` | 10000 | TensorFlow Dataset shuffle buffer |

The `resize_size` of 256 is larger than `input_size` (224) to enable random cropping during augmentation, providing spatial data augmentation.

Sources: [configs/cifar100_l2p.py:56-59](), [configs/cifar100_l2p.py:78](), [configs/cifar100_l2p.py:51]()

### Evaluation Configuration

```mermaid
graph TB
    subgraph "Evaluation Modes"
        TASKINC["config.continual.eval_task_inc = False<br/>Class-Incremental Evaluation"]
        OFFLINE["config.offline_eval = False<br/>Evaluate After Each Task"]
    end
    
    subgraph "Checkpoint Management"
        LASTONLY["config.save_last_ckpt_only = True"]
        CKPTFREQ["config.checkpoint_every_steps = 5000"]
    end
    
    subgraph "Logging"
        LOGFREQ["config.log_loss_every_steps = 3"]
        EVALFREQ["config.eval_every_steps = -1<br/>(Disabled)"]
    end
    
    TASKINC -.->|Online| OFFLINE
    LASTONLY --> CKPTFREQ
```

**Diagram: Evaluation and Logging Configuration**

| Parameter | Value | Meaning |
|-----------|-------|---------|
| `eval_task_inc` | `False` | Class-incremental (not task-incremental) evaluation |
| `offline_eval` | `False` | Evaluate after each task during training |
| `eval_last_only` | `False` | Evaluate on all tasks seen so far |
| `save_last_ckpt_only` | `True` | Only keep the most recent checkpoint |
| `log_loss_every_steps` | 3 | Log training loss frequency |
| `eval_every_steps` | -1 | Disabled (use `eval_per_epochs` instead) |

**Class-Incremental vs Task-Incremental**: With `eval_task_inc=False`, the model must predict among all classes seen so far without knowing the task ID. This is more challenging than task-incremental evaluation where the model knows which task's classes to consider.

Sources: [configs/cifar100_l2p.py:32-50](), [configs/cifar100_l2p.py:71]()

---

## Running CIFAR-100 Experiments

### L2P on Standard Split CIFAR-100

```bash
python main.py \
  --my_config configs/cifar100_l2p.py \
  --workdir ./output/cifar100_l2p \
  --my_config.init_checkpoint /path/to/ViT-B_16.npz
```

### DualPrompt on CIFAR-100

```bash
python main.py \
  --my_config configs/cifar100_dualprompt.py \
  --workdir ./output/cifar100_dualprompt \
  --my_config.init_checkpoint /path/to/ViT-B_16.npz
```

### L2P on Gaussian Scheduled CIFAR-100

```bash
python main.py \
  --my_config configs/cifar100_gaussian_l2p.py \
  --workdir ./output/cifar100_gaussian \
  --my_config.init_checkpoint /path/to/ViT-B_16.npz
```

**Command-line Parameters:**
- `--my_config`: Path to configuration file
- `--workdir`: Output directory for checkpoints and logs
- `--my_config.init_checkpoint`: Path to pretrained ViT checkpoint (`.npz` format)

Additional flags can override config values:
- `--my_config.learning_rate 0.01`: Change learning rate
- `--my_config.per_device_batch_size 32`: Change batch size
- `--my_config.num_epochs 10`: Change epochs per task

Sources: [configs/cifar100_l2p.py:61](), [configs/cifar100_dualprompt.py:62](), [configs/cifar100_gaussian_l2p.py:62]()

---

## Configuration Parameter Reference

### Complete L2P Parameter Map

```mermaid
graph TB
    subgraph "configs/cifar100_l2p.py"
        CONFIG["get_config()"]
    end
    
    subgraph "Model Parameters"
        M_NAME["model_name: 'ViT-B_16'"]
        M_INIT["init_checkpoint: FieldReference"]
        M_FREEZE["freeze_part: List[str]"]
    end
    
    subgraph "Continual Learning"
        CL["continual: ConfigDict"]
        CL_TASKS["num_tasks: 10"]
        CL_CLASSES["num_classes_per_task: 10"]
        CL_MASK["train_mask: True"]
    end
    
    subgraph "Prompt Configuration"
        PROMPT["prompt_pool: True"]
        PARAM["prompt_pool_param: ConfigDict"]
        POOL_SIZE["pool_size: 10"]
        LENGTH["length: 10"]
        TOPK["top_k: 4"]
    end
    
    subgraph "Training"
        OPT["optim: 'adam'"]
        LR["learning_rate: 0.03"]
        EPOCHS["num_epochs: 5"]
        BATCH["per_device_batch_size: 16"]
    end
    
    subgraph "Regularization"
        PULL["pull_constraint: True"]
        COEFF["pull_constraint_coeff: 1.0"]
        CLIP["grad_clip_max_norm: 1.0"]
    end
    
    CONFIG --> M_NAME
    CONFIG --> M_INIT
    CONFIG --> M_FREEZE
    CONFIG --> CL
    CL --> CL_TASKS
    CL --> CL_CLASSES
    CL --> CL_MASK
    CONFIG --> PROMPT
    PROMPT --> PARAM
    PARAM --> POOL_SIZE
    PARAM --> LENGTH
    PARAM --> TOPK
    CONFIG --> OPT
    CONFIG --> LR
    CONFIG --> EPOCHS
    CONFIG --> BATCH
    CONFIG --> PULL
    CONFIG --> COEFF
    CONFIG --> CLIP
```

**Diagram: L2P Configuration Structure**

### Essential Configuration Fields

| Field Path | Type | CIFAR-100 L2P | CIFAR-100 DualPrompt |
|------------|------|---------------|----------------------|
| `model_name` | `str` | `"ViT-B_16"` | `"ViT-B_16"` |
| `dataset` | `str` | `"cifar100"` | `"cifar100"` |
| `continual.num_tasks` | `int` | 10 | 10 |
| `continual.num_classes_per_task` | `int` | 10 | 10 |
| `use_g_prompt` | `bool` | `False` | `True` |
| `use_e_prompt` | `bool` | `True` | `True` |
| `vit_classifier` | `str` | `"prompt"` | `"token"` |
| `prompt_pool_param.pool_size` | `int` | 10 | 10 |
| `prompt_pool_param.length` | `int` | 10 | 5 |
| `prompt_pool_param.top_k` | `int` | 4 | 1 |
| `learning_rate` | `float` | 0.03 | 0.03 |
| `num_epochs` | `int` | 5 | 5 |
| `per_device_batch_size` | `int` | 16 | 24 |

Sources: [configs/cifar100_l2p.py:21-131](), [configs/cifar100_dualprompt.py:21-134]()

---

## Implementation Details

### Dataset Creation Flow

```mermaid
sequenceDiagram
    participant Main as main.py
    participant Config as cifar100_l2p.py
    participant Pipeline as libml/input_pipeline.py
    participant TFDS as TensorFlow Datasets
    participant Output as train_ds_list, eval_ds_list
    
    Main->>Config: get_config()
    Config-->>Main: config (ConfigDict)
    
    Main->>Pipeline: create_continual_datasets(config)
    
    Pipeline->>TFDS: Load 'cifar100'
    TFDS-->>Pipeline: Raw CIFAR-100 dataset
    
    Pipeline->>Pipeline: Split into 10 tasks<br/>(10 classes each)
    
    Pipeline->>Pipeline: Apply preprocessing<br/>resize, normalize
    
    Pipeline->>Pipeline: Create train/eval datasets<br/>for each task
    
    Pipeline-->>Output: train_ds_list[10]<br/>eval_ds_list[10]<br/>class_masks, class_stats
    
    Output-->>Main: Dataset iterators ready
```

**Diagram: Dataset Creation Sequence**

The `create_continual_datasets` function in `libml/input_pipeline.py` orchestrates the entire dataset loading and splitting process. It returns:

- **`train_ds_list`**: List of training datasets, one per task
- **`eval_ds_list`**: List of evaluation datasets, one per task
- **`class_masks`**: Binary masks indicating which classes are valid for each task
- **`class_stats`**: Statistics about class distributions

Sources: [configs/cifar100_l2p.py:27]()

### Model Initialization

```mermaid
flowchart TD
    INIT["config.init_checkpoint<br/>ViT-B_16.npz"]
    
    LOAD["libml/utils_vit.py<br/>load_pretrained()"]
    
    ADAPT["Adapt checkpoint:<br/>- Rescale position embeddings<br/>- Filter incompatible parameters"]
    
    MODEL["models/vit.py<br/>create_model(config)"]
    
    VIT["VisionTransformer<br/>with prompt mechanisms"]
    
    FREEZE["Freeze encoder, embedding, cls<br/>config.freeze_part"]
    
    TRAIN["Only prompts and keys trainable"]
    
    INIT --> LOAD
    LOAD --> ADAPT
    ADAPT --> MODEL
    MODEL --> VIT
    VIT --> FREEZE
    FREEZE --> TRAIN
```

**Diagram: Model Initialization Flow**

The model initialization process:
1. Loads pretrained ViT weights from `.npz` checkpoint
2. Adapts parameters (e.g., position embeddings may need rescaling)
3. Creates `VisionTransformer` with prompt modules
4. Freezes specified components based on `config.freeze_part`
5. Only prompt parameters and prompt keys remain trainable

Sources: [configs/cifar100_l2p.py:61](), [configs/cifar100_l2p.py:115]()

---

## Summary

CIFAR-100 serves as a fundamental benchmark in this repository with three configuration variants:

1. **Standard Split L2P** (`configs/cifar100_l2p.py`): 10 tasks, 10 classes each, E-Prompt only
2. **Gaussian Schedule L2P** (`configs/cifar100_gaussian_l2p.py`): 200 tasks with overlapping class distributions
3. **DualPrompt** (`configs/cifar100_dualprompt.py`): 10 tasks with both G-Prompt and E-Prompt

All configurations share:
- Pretrained ViT-B/16 backbone frozen during training
- Image resizing from 32×32 to 224×224
- Adam optimizer with learning rate 0.03
- 5 epochs of training per task
- Class-incremental evaluation mode

Key differences center on the prompting strategy (L2P vs DualPrompt), prompt selection mechanism (top-k selection), and task distribution (disjoint vs overlapping classes).

Sources: [configs/cifar100_l2p.py](), [configs/cifar100_gaussian_l2p.py](), [configs/cifar100_dualprompt.py]()

---

# Page: ImageNet-R

# ImageNet-R

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/imr_dualprompt.py](configs/imr_dualprompt.py)
- [helper/imagenet_r.py](helper/imagenet_r.py)
- [libml/input_pipeline.py](libml/input_pipeline.py)

</details>



This document covers the **ImageNet-R** benchmark and its use in continual learning experiments within this codebase. ImageNet-R is a dataset that contains 200 classes from ImageNet with stylistic variations. The **Split ImageNet-R** benchmark divides these 200 classes into 10 sequential tasks with 20 classes each, providing a challenging continual learning scenario. 

For information about the CIFAR-100 benchmark, see [CIFAR-100](#6.1). For CORe50 benchmark details, see [CORe50](#6.3). For general continual learning concepts and the rationale behind Split ImageNet-R, see [Split ImageNet-R Benchmark](#3.4).

---

## Dataset Overview

ImageNet-R (ImageNet Renditions) is a dataset built upon the original ImageNet that contains images with various artistic styles, renditions, and transformations. The dataset consists of **200 classes** selected from the original 1000 ImageNet classes.

### Key Characteristics

- **200 classes** with significant intra-class diversity
- **Multiple artistic styles** (paintings, sketches, cartoons, etc.)
- **Challenging for rehearsal-based methods** due to diverse visual representations
- **Fair benchmark** for pretrained models since it differs from standard ImageNet
- **No explicit train/test split** - the dataset is split manually in this codebase

The dataset is accessed via TensorFlow Datasets (TFDS) as `imagenet_r:0.2.0`.

**Sources:** [README.md:23-28](), [libml/input_pipeline.py:413-424]()

---

## Split ImageNet-R Construction

The **Split ImageNet-R** benchmark transforms ImageNet-R into a continual learning benchmark by dividing its 200 classes into **10 sequential tasks** with **20 classes per task**.

### Task Structure

```mermaid
graph TD
    IMR["ImageNet-R Dataset<br/>200 classes"]
    
    T0["Task 0<br/>Classes 0-19<br/>(Original IDs: 1,2,4,6,8...)"]
    T1["Task 1<br/>Classes 20-39"]
    T2["Task 2<br/>Classes 40-59"]
    T9["Task 9<br/>Classes 180-199"]
    
    IMR --> T0
    IMR --> T1
    IMR --> T2
    IMR --> T9
    
    T0 --> TRAIN0["Train: 80%<br/>test[:80%]"]
    T0 --> TEST0["Test: 20%<br/>test[80%:]"]
    
    T1 --> TRAIN1["Train: 80%"]
    T1 --> TEST1["Test: 20%"]
```

**Sources:** [README.md:23-28](), [libml/input_pipeline.py:657-691]()

### Data Split Strategy

Since ImageNet-R only provides a "test" split in TFDS, this codebase creates train/validation splits from it:

| Split Type | Train Range | Test Range | Purpose |
|------------|-------------|------------|---------|
| Standard | `test[:80%]` | `test[80%:]` | Default splitting strategy |
| Evaluation Mode | `test[:64%]` | `test[64%:80%]` | When `config.imr_eval=True` |

The evaluation mode uses a smaller validation set (16% vs 20%) to enable a separate held-out test set.

**Sources:** [libml/input_pipeline.py:413-424]()

---

## Label Mapping

ImageNet-R contains 200 classes that are a subset of ImageNet's 1000 classes. The original ImageNet class IDs (e.g., 1, 2, 4, 6...) must be mapped to a contiguous range (0-199) for continual learning.

### Mapping Process

```mermaid
flowchart LR
    subgraph "Original ImageNet Labels"
        OL["Original Labels<br/>1, 2, 4, 6, 8, 9, 11...988<br/>(Non-contiguous, 200 total)"]
    end
    
    subgraph "Mapping Dictionary"
        MAP["IR_LABEL_MAP<br/>{1→0, 2→1, 4→2, 6→3...}"]
        MAP_TF["IR_LABEL_MAP_TF<br/>TensorFlow Tensor"]
    end
    
    subgraph "Mapped Labels"
        ML["Mapped Labels<br/>0, 1, 2, 3...199<br/>(Contiguous)"]
    end
    
    OL --> MAP
    MAP --> MAP_TF
    MAP_TF --> ML
```

**Sources:** [helper/imagenet_r.py:21-228]()

### Mapping Implementation

The label mapping is defined in `helper/imagenet_r.py`:

- **`IR_LABEL_MAP`**: Python dictionary mapping 200 original ImageNet class IDs to 0-199
- **`IR_LABEL_MAP_NP`**: NumPy array version (1000 elements, -1 for unused classes)
- **`IR_LABEL_MAP_TF`**: TensorFlow tensor for efficient lookup during preprocessing
- **`IR_LABEL_LIST`**: List of the 200 original class IDs in order
- **`IR_LABEL_LIST_NP`**: NumPy array version for filtering

The mapping is applied during preprocessing:

```python
# In train_preprocess and eval_preprocess functions
if config.dataset == "imagenet_r":
    label_augment_last_dim = tf.expand_dims(features["label"], -1)
    converted_label = tf.gather_nd(IR_LABEL_MAP_TF, label_augment_last_dim)
    features["label"] = converted_label
```

**Sources:** [helper/imagenet_r.py:1-248](), [libml/input_pipeline.py:441-448](), [libml/input_pipeline.py:457-464]()

---

## Data Pipeline

The ImageNet-R data pipeline consists of several key functions that create the continual learning benchmark.

### Pipeline Architecture

```mermaid
flowchart TD
    subgraph "Entry Points"
        CREATE_SPLIT["create_split_imagenet_r()<br/>libml/input_pipeline.py:657"]
        CREATE_EVAL["create_split_imagenet_r_eval()<br/>libml/input_pipeline.py:720"]
    end
    
    subgraph "Helper Functions"
        GET_STATS["get_imagenet_r_class_stats()<br/>libml/input_pipeline.py:694"]
        GET_STATS_EVAL["get_imagenet_r_class_stats_eval()<br/>libml/input_pipeline.py:760"]
    end
    
    subgraph "Core Functions"
        GET_DATASET_FNS["get_dataset_fns()<br/>Returns preprocessing functions"]
        CREATE_DATASETS["create_datasets()<br/>Creates train/eval datasets"]
        CLASS_FILTER["class_filter()<br/>Filters by allowed labels"]
    end
    
    subgraph "Output"
        TRAIN_DS["train_ds_list<br/>(10 training datasets)"]
        EVAL_DS["eval_ds_list<br/>(10 evaluation datasets)"]
        STATS["class_stats_list<br/>(Sample counts per task)"]
        MASKS["class_mask_list<br/>(Class IDs per task)"]
    end
    
    CREATE_SPLIT --> GET_STATS
    CREATE_SPLIT --> GET_DATASET_FNS
    CREATE_SPLIT --> CLASS_FILTER
    CREATE_SPLIT --> CREATE_DATASETS
    
    GET_STATS --> STATS
    CREATE_DATASETS --> TRAIN_DS
    CREATE_DATASETS --> EVAL_DS
    CREATE_SPLIT --> MASKS
```

**Sources:** [libml/input_pipeline.py:657-783]()

### Function Details

#### `create_split_imagenet_r()`

Creates all 10 tasks for the Split ImageNet-R benchmark.

**Location:** [libml/input_pipeline.py:657-691]()

**Arguments:**
- `config`: Configuration dictionary with continual learning parameters
- `rng`: JAX random number generator

**Returns:**
- `rng`: Updated random number generator
- `train_ds_list`: List of 10 training datasets (one per task)
- `eval_ds_list`: List of 10 evaluation datasets (one per task)
- `class_stats_list`: List of tuples `(train_count, test_count)` per task
- `class_mask_list`: List of class ID arrays per task

**Process:**
1. Gets class statistics for all tasks via `get_imagenet_r_class_stats()`
2. For each task (0-9):
   - Determines allowed class IDs: `[task_id * 20, (task_id + 1) * 20)`
   - Uses `IR_LABEL_LIST_NP` to get original ImageNet class IDs
   - Creates filter function for those classes
   - Calls `create_datasets()` to generate train/eval datasets
3. Returns all datasets and metadata

#### `get_imagenet_r_class_stats()`

Computes the number of training and test examples for each task by counting examples per class.

**Location:** [libml/input_pipeline.py:694-717]()

**Process:**
1. Loads ImageNet-R dataset via TFDS
2. For train split (`test[:80%]`) and test split (`test[80%:]`):
   - Iterates through entire dataset
   - Counts examples per class using `collections.Counter`
   - Sums counts for each 20-class task
3. Returns list of `(train_count, test_count)` tuples

#### `class_filter()`

Filters dataset examples to keep only specific allowed classes.

**Location:** [libml/input_pipeline.py:599-612]()

**Arguments:**
- `x`: Batch of data with "image" and "label" keys
- `allowed_labels`: TensorFlow constant of allowed class IDs

**Returns:**
- Boolean tensor indicating which examples to keep

**Sources:** [libml/input_pipeline.py:599-612](), [libml/input_pipeline.py:657-717]()

---

## Preprocessing and Augmentation

ImageNet-R uses preprocessing similar to standard ImageNet but with label mapping.

### Preprocessing Pipeline

| Step | Operation | Parameters |
|------|-----------|------------|
| 1. Decode | Decode JPEG | - |
| 2. Label Mapping | Apply `IR_LABEL_MAP_TF` | Maps original IDs to 0-199 |
| 3. Resize | Resize to `resize_size` | Default: 256 |
| 4. Random Crop | Crop to `input_size` | Default: 224 (training) |
| 5. Normalize | Mean/Std normalization | CIFAR10 mean/std used |

### Configuration Options

```python
# Image sizing
config.input_size = 224      # Final crop size
config.resize_size = 256     # Initial resize
config.norm_01 = True        # Use [0,1] normalization instead of mean/std
```

**Sources:** [libml/input_pipeline.py:426-500](), [configs/imr_dualprompt.py:58-59]()

---

## DualPrompt Configuration

The DualPrompt method is the primary approach used for Split ImageNet-R experiments. The configuration is defined in `configs/imr_dualprompt.py`.

### Configuration Overview

```mermaid
graph TB
    subgraph "Model Configuration"
        MODEL["ViT-B/16<br/>Frozen backbone"]
        GPROMPT["G-Prompt<br/>Length: 5<br/>Layers: [0,1]<br/>Shared across tasks"]
        EPROMPT["E-Prompt Pool<br/>Size: 10<br/>Length: 20<br/>Top-K: 1<br/>Layers: [2,3,4]"]
    end
    
    subgraph "Training Configuration"
        OPT["Optimizer: Adam<br/>LR: 0.005<br/>Weight Decay: 0"]
        EPOCHS["50 epochs per task"]
        BATCH["Batch Size: 24 per device"]
    end
    
    subgraph "Continual Learning Setup"
        TASKS["10 tasks<br/>20 classes per task"]
        MASK["Train with task mask"]
        EVAL["Class-incremental evaluation"]
    end
    
    MODEL --> GPROMPT
    MODEL --> EPROMPT
    
    OPT --> EPOCHS
    EPOCHS --> BATCH
    
    TASKS --> MASK
    MASK --> EVAL
```

**Sources:** [configs/imr_dualprompt.py:1-134]()

### Key Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `model_name` | `"ViT-B_16"` | Vision Transformer Base with 16x16 patches |
| `per_device_batch_size` | `24` | Batch size per GPU/TPU device |
| `learning_rate` | `0.005` | Learning rate for Adam optimizer |
| `num_epochs` | `50` | Training epochs per task |
| `continual.num_tasks` | `10` | Number of sequential tasks |
| `continual.num_classes_per_task` | `20` | Classes per task |
| `g_prompt_length` | `5` | Length of G-Prompt tokens |
| `g_prompt_layer_idx` | `[0, 1]` | Layers where G-Prompt is inserted |
| `e_prompt_layer_idx` | `[2, 3, 4]` | Layers where E-Prompt is inserted |
| `prompt_pool_param.pool_size` | `10` | Number of prompts in E-Prompt pool |
| `prompt_pool_param.length` | `20` | Length of each E-Prompt |
| `prompt_pool_param.top_k` | `1` | Number of prompts selected per input |

### Freezing Strategy

The following components are frozen during training:

- **Encoder layers**: All transformer blocks (`"encoder"`)
- **Patch embedding**: Initial image tokenization (`"embedding"`)
- **CLS token**: Classification token (`"cls"`)

Only the G-Prompt, E-Prompt pool, and prompt keys are trainable.

**Sources:** [configs/imr_dualprompt.py:21-134]()

---

## Running Experiments

### Basic Usage

To run DualPrompt on Split ImageNet-R:

```bash
python main.py \
  --my_config configs/imr_dualprompt.py \
  --workdir=./dualprompt_imr \
  --my_config.init_checkpoint=<path/to/ViT-B_16.npz>
```

### Required Setup

1. **Pretrained ViT Model**: Download ViT-B/16 checkpoint from the official source
2. **TFDS ImageNet-R**: The dataset will be automatically downloaded via TFDS
3. **Hardware**: The default configuration assumes 8 GPUs or 4 TPUs with batch size 24 per device (total batch size 192)

### Configuration Variants

You can modify the configuration via command-line overrides:

```bash
# Change number of tasks
python main.py --my_config configs/imr_dualprompt.py \
  --my_config.continual.num_tasks=20 \
  --my_config.continual.num_classes_per_task=10

# Reverse task order
python main.py --my_config configs/imr_dualprompt.py \
  --my_config.reverse_task=True

# Use evaluation split
python main.py --my_config configs/imr_dualprompt.py \
  --my_config.imr_eval=True
```

**Sources:** [README.md:69-74](), [configs/imr_dualprompt.py:1-134]()

---

## Evaluation Metrics

After training, the following metrics are available via TensorBoard:

| Metric | Description |
|--------|-------------|
| `accuracy_n` | Accuracy on task n after completing task n |
| `forgetting` | Average forgetting across all completed tasks |
| `avg_acc` | Average accuracy across all tasks seen so far |

The evaluation is performed in **class-incremental mode** by default, where the model must classify among all classes seen so far without knowing the task identity.

**Sources:** [README.md:85-92]()

---

## Implementation Notes

### Label Offset Handling

Unlike CIFAR-100 which uses contiguous labels, ImageNet-R requires explicit label mapping. The mapping is applied in the preprocessing functions rather than using a `label_offset` parameter.

### Memory Considerations

ImageNet-R images are significantly larger than CIFAR-100 (224x224 vs 32x32), requiring more memory:
- Larger batch sizes may require gradient accumulation
- Consider reducing `per_device_batch_size` if running out of memory

### TFDS Version

The codebase uses `imagenet_r:0.2.0`. Ensure this version is available in your TFDS installation.

**Sources:** [libml/input_pipeline.py:413-500](), [helper/imagenet_r.py:1-248]()

---

# Page: CORe50

# CORe50

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/core50_l2p.py](configs/core50_l2p.py)
- [libml/input_pipeline.py](libml/input_pipeline.py)

</details>



This page documents the CORe50 continual learning benchmark and its implementation in the L2P/DualPrompt codebase. CORe50 is a domain-incremental learning benchmark featuring 50 object classes captured in different sessions/environments. This page covers dataset preparation, data loading mechanisms, configuration options, and how CORe50 differs from class-incremental benchmarks like Split CIFAR-100.

For information about other benchmarks, see [CIFAR-100](#6.1), [ImageNet-R](#6.2), and [5-Datasets](#6.4). For general data pipeline architecture, see [Data Pipeline](#4.3).

---

## Dataset Overview

CORe50 (Continual Recognition on 50 objects) is a continual learning benchmark designed for domain-incremental learning scenarios. Unlike class-incremental benchmarks where new classes are introduced over time, CORe50 presents the same 50 classes across different sessions captured in varying environments/conditions.

### Dataset Structure

The benchmark consists of:
- **50 object classes** spanning 10 categories
- **8 training sessions** (domains) with different lighting, backgrounds, and occlusions
- **1 shared test set** used to evaluate all tasks

### Domain-Incremental vs Class-Incremental

```mermaid
graph LR
    subgraph "CORe50 (Domain-Incremental)"
        S1["Session 1<br/>Classes: 0-49<br/>Domain: Indoor 1"]
        S2["Session 2<br/>Classes: 0-49<br/>Domain: Indoor 2"]
        S8["Session 8<br/>Classes: 0-49<br/>Domain: Outdoor"]
    end
    
    subgraph "Split CIFAR-100 (Class-Incremental)"
        T1["Task 1<br/>Classes: 0-9"]
        T2["Task 2<br/>Classes: 10-19"]
        T10["Task 10<br/>Classes: 90-99"]
    end
    
    S1 --> S2
    S2 -.-> S8
    T1 --> T2
    T2 -.-> T10
    
    TEST["Shared Test Set<br/>All 50 Classes<br/>All Domains"]
    S8 --> TEST
```

**Domain-Incremental Learning**: The model learns the same 50 classes repeatedly but in different environmental conditions. This tests the model's ability to adapt to distribution shifts while maintaining performance on all classes.

**Sources:** [libml/input_pipeline.py:844-891](), [configs/core50_l2p.py:27-29]()

---

## Dataset Preparation

CORe50 requires manual preparation before use, as it is not available through TFDS by default.

### Preparation Steps

1. **Download Dataset**
   - Download the CORe50 classification benchmark from: https://vlomonaco.github.io/core50/
   - The dataset contains images organized by session and class

2. **Convert to TFDS Format**
   - Follow the TFDS custom dataset tutorial: https://www.tensorflow.org/datasets/add_dataset
   - Create TFDS-compatible dataset builders for each session:
     - `core50_s1`, `core50_s2`, `core50_s4`, `core50_s5`, `core50_s6`, `core50_s8`, `core50_s9`, `core50_s11`
     - `core50_test` (shared test set)

3. **Configure Dataset Path**
   - Update the path placeholder in [libml/input_pipeline.py:161]()
   - Replace `"PATH_TO_CORE50"` with your dataset directory path

```python
# Example path configuration in input_pipeline.py
root_path = "/path/to/your/core50/tfds/directory"
```

### Session Selection

The codebase uses 8 specific training sessions (not all 11 available sessions):

| Session ID | Dataset Name | Description |
|------------|-------------|-------------|
| 1 | core50_s1 | Session 1 |
| 2 | core50_s2 | Session 2 |
| 4 | core50_s4 | Session 4 |
| 5 | core50_s5 | Session 5 |
| 6 | core50_s6 | Session 6 |
| 8 | core50_s8 | Session 8 |
| 9 | core50_s9 | Session 9 |
| 11 | core50_s11 | Session 11 |

**Sources:** [README.md:43-47](), [libml/input_pipeline.py:161-163](), [libml/input_pipeline.py:857-858]()

---

## Data Loading Pipeline

### create_core50 Function

The `create_core50` function in [libml/input_pipeline.py:844-891]() orchestrates the loading of all CORe50 sessions. Unlike other benchmarks, CORe50 has a unique structure with a shared test set across all tasks.

```mermaid
flowchart TD
    START["create_core50(config, rng)"]
    
    TESTSET["Load Shared Test Set<br/>Dataset: core50_test<br/>num_epochs: 1"]
    
    LOOP["For each session i in [1,2,4,5,6,8,9,11]"]
    
    LOAD["Load Training Session<br/>Dataset: core50_s{i}<br/>num_epochs: config.num_epochs"]
    
    STATS["Collect Statistics<br/>train_examples, test_examples"]
    
    MASK["Create Class Mask<br/>All 50 classes (0-49)"]
    
    APPEND["Append to Lists<br/>train_ds_list, class_stats_list"]
    
    RETURN["Return rng, train_ds_list,<br/>eval_ds_list, class_stats_list,<br/>class_mask_list"]
    
    START --> TESTSET
    TESTSET --> LOOP
    LOOP --> LOAD
    LOAD --> STATS
    STATS --> MASK
    MASK --> APPEND
    APPEND -->|Next Session| LOOP
    LOOP -->|All Sessions Done| RETURN
```

**Key Implementation Details:**

1. **Shared Test Set** [libml/input_pipeline.py:863-870]():
   - Loaded once with `num_epochs=1` (no repetition)
   - Used to evaluate all 8 training sessions
   - Stored as single element in `eval_ds_list`

2. **Training Sessions** [libml/input_pipeline.py:874-888]():
   - Each session loaded with full `config.num_epochs`
   - All sessions contain the same 50 classes
   - Class mask is `[0, 1, 2, ..., 49]` for all sessions

3. **Class Statistics** [libml/input_pipeline.py:881-883]():
   - Tracks number of training examples per session
   - All sessions share the same test set size

**Sources:** [libml/input_pipeline.py:844-891]()

---

## Data Preprocessing

### Image Resizing

CORe50 images are originally 128×128 pixels but are resized to 224×224 for compatibility with pretrained ViT models.

```mermaid
graph LR
    subgraph "Input Processing"
        ORIG["Original Image<br/>128x128<br/>Core50"]
        RESIZE["Resized Image<br/>256x256"]
        CROP["Center Crop<br/>224x224"]
        NORM["Normalization<br/>0-1 or Mean/Std"]
    end
    
    ORIG --> RESIZE
    RESIZE --> CROP
    CROP --> NORM
    
    CONFIG["config.input_size = 224<br/>config.resize_size = 256"]
    CONFIG -.-> RESIZE
    CONFIG -.-> CROP
```

### Preprocessing Configuration

The preprocessing logic is determined in [libml/input_pipeline.py:160-237]():

| Configuration | Value | Purpose |
|--------------|-------|---------|
| `input_size` | 128 (default) or 224 | Target size for model input |
| `resize_size` | 256 | Initial resize before cropping |
| `norm_01` | True | Use 0-1 normalization instead of mean/std |
| `use_custom_process` | Optional | Enable custom augmentation |

### Split Mode

CORe50 supports two modes via `config.split_core50`:

**False (Default - Domain Incremental):**
- Uses full training set for each session
- Split: `train` → training, `core50_test` → testing
- All 50 classes available in each session

**True (Split Mode):**
- Splits each session's training set 80/20 for train/validation
- Split: `train[:80%]` → training, `train[80%:]` → validation
- Used for development/validation purposes

**Sources:** [libml/input_pipeline.py:160-237](), [configs/core50_l2p.py:27-29](), [configs/core50_l2p.py:59-61]()

---

## Configuration Reference

### L2P Configuration for CORe50

The configuration file [configs/core50_l2p.py]() provides the complete setup for running L2P on CORe50.

#### Model Configuration

```python
config.model_name = "ViT-B_16"
config.input_size = 224
config.resize_size = 256
config.norm_01 = True
```

| Parameter | Value | Description |
|-----------|-------|-------------|
| `model_name` | "ViT-B_16" | Vision Transformer Base with 16×16 patches |
| `input_size` | 224 | Input image size after preprocessing |
| `resize_size` | 256 | Intermediate resize before center crop |
| `norm_01` | True | Normalize images to [0,1] range |

#### Continual Learning Configuration

```python
config.continual = ml_collections.ConfigDict()
config.continual.num_tasks = 8
config.continual.num_classes_per_task = 50
config.continual.eval_task_inc = False
```

| Parameter | Value | Description |
|-----------|-------|-------------|
| `num_tasks` | 8 | Number of training sessions |
| `num_classes_per_task` | 50 | All 50 classes in each session |
| `rand_seed` | -1 | No random class permutation (domain-incremental) |
| `eval_task_inc` | False | Class-incremental evaluation (all classes) |

#### Training Configuration

```python
config.per_device_batch_size = 16
config.learning_rate = 0.03
config.optim = "sgd"
config.num_epochs = 5
```

| Parameter | Value | Description |
|-----------|-------|-------------|
| `per_device_batch_size` | 16 | Batch size per device (128 total with 8 GPUs) |
| `learning_rate` | 0.03 | SGD learning rate |
| `optim` | "sgd" | Optimizer type |
| `sgd_momentum` | 0.9 | Momentum for SGD |
| `num_epochs` | 5 | Epochs per session |
| `weight_decay` | 0 | No weight decay |

#### Prompt Pool Configuration

```python
config.prompt_pool = True
config.prompt_pool_param.pool_size = 10
config.prompt_pool_param.length = 5
config.prompt_pool_param.top_k = 4
```

| Parameter | Value | Description |
|-----------|-------|-------------|
| `pool_size` | 10 | Number of prompts in the pool |
| `length` | 5 | Length of each prompt (tokens) |
| `top_k` | 4 | Number of prompts selected per instance |
| `prompt_key` | True | Use learnable keys for selection |
| `embedding_key` | "cls" | Use [CLS] token for similarity matching |

#### L2P-Specific Settings

```python
config.use_g_prompt = False
config.use_e_prompt = True
config.e_prompt_layer_idx = [0]
config.use_prefix_tune_for_e_prompt = False
```

| Parameter | Value | Description |
|-----------|-------|-------------|
| `use_g_prompt` | False | No G-Prompt (L2P uses only E-Prompt) |
| `use_e_prompt` | True | Enable E-Prompt mechanism |
| `e_prompt_layer_idx` | [0] | Insert prompts at first layer only |
| `use_prefix_tune_for_e_prompt` | False | Use basic prompt-tuning (not prefix-tuning) |
| `vit_classifier` | "prompt" | Use prompt-based classification |

**Sources:** [configs/core50_l2p.py]()

---

## Training Pipeline

### Task Iteration Flow

```mermaid
sequenceDiagram
    participant Main as main.py
    participant Train as train_continual.py
    participant Input as create_core50
    participant Session as Session Dataset
    participant Test as Shared Test Set
    
    Main->>Input: create_core50(config, rng)
    Input->>Test: Load core50_test (once)
    
    loop For each session [1,2,4,5,6,8,9,11]
        Input->>Session: Load core50_s{i}
        Input-->>Main: Append to train_ds_list
    end
    
    Input-->>Main: train_ds_list[8], eval_ds_list[1]
    
    Main->>Train: train_and_evaluate(config, workdir)
    
    loop For task_id in range(8)
        Train->>Session: Get train_ds_list[task_id]
        
        loop Training Steps
            Train->>Train: Forward pass with prompts
            Train->>Train: Compute loss + gradients
            Train->>Train: Update prompt parameters only
        end
        
        Train->>Test: evaluate_tasks_till_now()
        Note over Train,Test: Evaluate on shared test set<br/>for all seen sessions
        
        Train->>Train: Save checkpoint
    end
    
    Train-->>Main: Final results
```

### Training Characteristics

**Frozen Components:**
- Vision Transformer backbone (all layers)
- Position embeddings
- Layer normalization parameters

**Trainable Components:**
- Prompt pool (10 prompts × 5 tokens)
- Prompt keys (for similarity-based selection)
- Classification head (if using prompt-based classifier)

**Key Differences from Other Benchmarks:**

1. **Domain-Incremental Nature:**
   - Same 50 classes appear in all sessions
   - Focus on adaptation to domain shifts
   - No class masking during training or evaluation

2. **Shared Test Set:**
   - Single test set used across all sessions
   - Evaluates robustness to all seen domains
   - Test set loaded only once for efficiency

3. **No Class Separation:**
   - `class_mask` is always `[0, 1, ..., 49]` for all sessions
   - All classes available throughout training
   - Challenges model to distinguish domain shifts from class variations

**Sources:** [libml/input_pipeline.py:844-891](), [configs/core50_l2p.py]()

---

## Evaluation

### Evaluation Setup

CORe50 evaluation differs from class-incremental benchmarks:

```mermaid
graph TD
    subgraph "After Each Session"
        TRAIN["Complete Training<br/>Session i"]
        EVAL["Evaluate on Shared Test Set"]
        METRIC["Compute Metrics<br/>accuracy_i"]
    end
    
    subgraph "Metrics Computation"
        ACC["Per-Task Accuracy<br/>accuracy_0...accuracy_7"]
        AVG["Average Accuracy<br/>avg_acc"]
        FORGET["Forgetting Metric<br/>forgetting"]
    end
    
    TRAIN --> EVAL
    EVAL --> METRIC
    METRIC --> ACC
    ACC --> AVG
    ACC --> FORGET
```

### Configuration Parameters

```python
config.continual.eval_task_inc = False
config.eval_last_only = False
config.offline_eval = False
```

| Parameter | Value | Description |
|-----------|-------|-------------|
| `eval_task_inc` | False | Class-incremental evaluation (all 50 classes) |
| `eval_last_only` | False | Evaluate all previous sessions after each task |
| `offline_eval` | False | Online evaluation (during training) |
| `recreate_eval` | False | Reuse evaluation dataset |

### Evaluation Metrics

**Accuracy Metrics:**
- `accuracy_0` through `accuracy_7`: Accuracy on test set after each session
- `avg_acc`: Average accuracy across all completed sessions
- `forgetting`: Backward transfer (performance degradation on earlier sessions)

**Domain-Incremental Characteristics:**
- All 50 classes present in test set from the beginning
- Forgetting metric tracks adaptation quality across domains
- Higher forgetting indicates poor domain adaptation

### Task-Incremental vs Class-Incremental

While CORe50 is domain-incremental by nature, the evaluation mode is controlled by `config.continual.eval_task_inc`:

| Mode | Setting | Evaluation Behavior |
|------|---------|---------------------|
| Class-Incremental | False | Classify among all 50 classes |
| Task-Incremental | True | Not typically used for CORe50 |

**Sources:** [configs/core50_l2p.py:34-38](), [configs/core50_l2p.py:73-74]()

---

## Running Experiments

### Command Line

```bash
python main.py \
  --my_config configs/core50_l2p.py \
  --workdir=./core50_l2p \
  --my_config.init_checkpoint=<path-to-ViT-B_16.npz>
```

### Expected Output Structure

```
workdir/
├── checkpoints/
│   ├── checkpoint_0    # After session 1
│   ├── checkpoint_1    # After session 2
│   └── ...
├── tensorboard/
│   └── events.out.tfevents.*
└── config.json
```

### Monitoring Training

```bash
tensorboard --logdir ./core50_l2p
```

**Key Metrics to Monitor:**
- `accuracy_0` through `accuracy_7`: Per-session accuracy
- `avg_acc`: Average performance across sessions
- `forgetting`: Backward transfer metric
- `prompt_histogram`: (if enabled) Prompt selection frequency

**Sources:** [README.md:59-64](), [README.md:79-92](), [configs/core50_l2p.py]()

---

## Comparison with Other Benchmarks

### Benchmark Characteristics

| Benchmark | Type | Tasks | Classes/Task | Test Set | Key Challenge |
|-----------|------|-------|--------------|----------|---------------|
| **CORe50** | Domain-Inc | 8 | 50 (all) | Shared | Domain shift adaptation |
| CIFAR-100 | Class-Inc | 10 | 10 | Per-task | Catastrophic forgetting |
| ImageNet-R | Class-Inc | 10 | 20 | Per-task | Large-scale, diverse styles |
| 5-Datasets | Dataset-Inc | 5 | 10 | Per-dataset | Cross-dataset transfer |

### Code-Level Differences

**Data Loading:**
```python
# CORe50: Shared test set loaded once
eval_ds_list = [train_ds]  # Single test set for all sessions

# Split CIFAR-100: Per-task test sets
# Each task has its own test split
```

**Class Masking:**
```python
# CORe50: All classes in all sessions
class_mask = np.arange(50)  # Always [0, 1, ..., 49]

# Split CIFAR-100: Disjoint class sets
class_mask = np.arange(task_id * 10, (task_id + 1) * 10)
```

**Sources:** [libml/input_pipeline.py:844-891](), [libml/input_pipeline.py:615-654]()

---

## Troubleshooting

### Common Issues

**Dataset Path Not Found:**
```
FileNotFoundError: [Errno 2] No such file or directory: 'PATH_TO_CORE50/core50_s1/1.0.0'
```
**Solution:** Update `PATH_TO_CORE50` in [libml/input_pipeline.py:161]() with your actual dataset path.

**TFDS Conversion Errors:**
- Ensure all 8 training sessions and test set are properly converted
- Verify session names match: `core50_s1`, `core50_s2`, etc.
- Check TFDS version compatibility

**Memory Issues:**
- Large images (224×224) may require reducing `per_device_batch_size`
- Consider using fewer devices or smaller batch size
- Monitor GPU memory usage during training

**Poor Performance:**
- Verify pretrained ViT checkpoint is loaded correctly
- Check that `norm_01=True` for proper normalization
- Ensure sufficient training epochs (default: 5 per session)
- Consider adjusting learning rate for domain adaptation

**Sources:** [README.md:43-47](), [libml/input_pipeline.py:160-237](), [configs/core50_l2p.py]()

---

# Page: 5-Datasets Benchmark

# 5-Datasets Benchmark

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/five_datasets_l2p.py](configs/five_datasets_l2p.py)
- [libml/input_pipeline.py](libml/input_pipeline.py)

</details>



## Purpose and Scope

This page documents the 5-Datasets continual learning benchmark, which evaluates L2P's ability to learn sequentially across five distinct visual domains. The benchmark concatenates CIFAR-10, MNIST, SVHN, notMNIST, and Fashion-MNIST into a single continual learning scenario where each dataset represents one task. This creates a domain-incremental learning problem with 50 total classes (10 per task).

For other continual learning benchmarks, see [CIFAR-100](#6.1), [ImageNet-R](#6.2), and [CORe50](#6.3). For general continual learning concepts, see [Continual Learning Framework](#3.3).

## Overview

The 5-Datasets benchmark tests continual learning across significant domain shifts by treating each of five different image datasets as a sequential task. Unlike split-dataset benchmarks that partition a single dataset's classes, this benchmark presents fundamentally different visual distributions in each task, making it particularly challenging for methods that rely on shared feature representations.

**Key Characteristics:**
- **5 tasks**, one per dataset
- **10 classes per task** (50 total classes)
- **Domain-incremental learning**: Each task contains images from a different visual domain
- **Task boundaries are known** during training
- **Evaluation**: Class-incremental (no task identity at test time by default)

Sources: [README.md:43-47](), [libml/input_pipeline.py:786-840]()

## Dataset Composition

The benchmark sequences five datasets in a fixed order, with each dataset treated as an independent task:

| Task ID | Dataset | Classes | Original Resolution | Description |
|---------|---------|---------|-------------------|-------------|
| 0 | CIFAR-10 | 0-9 | 32×32 | Natural images (airplane, automobile, bird, etc.) |
| 1 | MNIST | 10-19 | 28×28 | Handwritten digits (0-9) |
| 2 | SVHN | 20-29 | 32×32 | Street view house numbers |
| 3 | notMNIST | 30-39 | 28×28 | Letters A-J from various fonts |
| 4 | Fashion-MNIST | 40-49 | 28×28 | Fashion items (t-shirt, trouser, dress, etc.) |

**Label Space:** Labels are globally remapped so that each task occupies a non-overlapping range (0-9, 10-19, 20-29, 30-39, 40-49). This ensures the model learns a unified 50-class classification space.

Sources: [libml/input_pipeline.py:797-799](), [libml/input_pipeline.py:810](), [libml/input_pipeline.py:834]()

## Benchmark Construction

### Dataset Loading Pipeline

```mermaid
flowchart TD
    subgraph Input
        CFG["config with dataset='5datasets'"]
        RNG["JAX Random Key"]
    end
    
    subgraph "create_5datasets Function"
        DLIST["Default Dataset List:<br/>cifar10, mnist, svhn_cropped,<br/>not_mnist, fashion_mnist"]
        LOOP["For each dataset (i=0..4)"]
    end
    
    subgraph "Per-Task Processing"
        SPLIT["Split RNG"]
        OFFSET["label_offset = i * 10"]
        CREATE["create_datasets()"]
        STATS["Extract class_stats<br/>from dataset info"]
        MASK["class_mask =<br/>np.arange(i*10, (i+1)*10)"]
    end
    
    subgraph Output
        TRAIN_LIST["train_ds_list[5]"]
        EVAL_LIST["eval_ds_list[5]"]
        STATS_LIST["class_stats_list[5]"]
        MASK_LIST["class_mask_list[5]"]
    end
    
    CFG --> DLIST
    RNG --> DLIST
    DLIST --> LOOP
    LOOP --> SPLIT
    SPLIT --> OFFSET
    OFFSET --> CREATE
    CREATE --> STATS
    CREATE --> MASK
    STATS --> STATS_LIST
    MASK --> MASK_LIST
    CREATE --> TRAIN_LIST
    CREATE --> EVAL_LIST
```

Sources: [libml/input_pipeline.py:786-840]()

### Implementation Details

The `create_5datasets` function in [libml/input_pipeline.py:786-840]() implements the benchmark construction:

**Function Signature:**
```python
def create_5datasets(config: ml_collections.ConfigDict, rng)
```

**Process:**

1. **Dataset Selection** [libml/input_pipeline.py:797-800](): 
   - Uses default list or custom list from `config.dataset_list`
   - Default: `["cifar10", "mnist", "svhn_cropped", "not_mnist", "fashion_mnist"]`

2. **Subsampling** [libml/input_pipeline.py:801]():
   - Optional `config.subsample_rate` reduces dataset size proportionally
   - Used for faster prototyping or memory-constrained experiments

3. **Per-Task Iteration** [libml/input_pipeline.py:803-838]():
   - For each dataset `i` in the list:
     - Split RNG for deterministic randomness
     - Set `config.dataset` to current dataset name
     - Apply `label_offset = i * 10` to shift labels into non-overlapping ranges
     - Call `create_datasets()` with the offset
     - Extract statistics from dataset info splits
     - Create `class_mask = np.arange(i * 10, (i + 1) * 10)`

4. **Statistics Handling** [libml/input_pipeline.py:813-833]():
   - For standard datasets: Extract from `info.splits["train"]` and `info.splits["test"]`
   - For notMNIST: Uses 80/20 train split from training set since it lacks a test split
   - Respects subsampling rate when calculating example counts

Sources: [libml/input_pipeline.py:786-840]()

### Dataset-Specific Preprocessing

```mermaid
flowchart LR
    subgraph "Small Images (28x28, 32x32)"
        ORIG["Original Resolution"]
        RESIZE["Resize to 256x256"]
        CROP["Random/Center Crop<br/>to 224x224"]
    end
    
    subgraph "Grayscale Conversion"
        GRAY["MNIST/notMNIST/Fashion-MNIST<br/>(1 channel)"]
        RGB["grayscale_to_rgb()<br/>(3 channels)"]
    end
    
    subgraph "Normalization"
        NORM["0-1 normalization<br/>(config.norm_01=True)"]
    end
    
    ORIG --> RESIZE
    RESIZE --> CROP
    GRAY --> RGB
    RGB --> CROP
    CROP --> NORM
```

**Key Preprocessing Steps:**

1. **Resolution Scaling** [libml/input_pipeline.py:357-364](), [libml/input_pipeline.py:273-279]():
   - All images are resized to `config.resize_size` (typically 256) then center/random cropped to `config.input_size` (typically 224)
   - This accommodates pretrained ViT models that expect 224×224 inputs

2. **Channel Conversion** [libml/input_pipeline.py:359](), [libml/input_pipeline.py:369]():
   - MNIST, notMNIST, and Fashion-MNIST are grayscale (1 channel)
   - Converted to RGB using `tf.image.grayscale_to_rgb()` to match ViT's expected input

3. **Label Offsetting** [libml/input_pipeline.py:810]():
   - Applied during dataset creation: `label_offset=int(i * 10)`
   - Ensures non-overlapping label spaces across tasks

4. **Normalization** [configs/five_datasets_l2p.py:78]():
   - Uses 0-1 normalization (`config.norm_01 = True`)
   - Alternative: Mean/std normalization with CIFAR-10 statistics

Sources: [libml/input_pipeline.py:322-407](), [libml/input_pipeline.py:273-279](), [configs/five_datasets_l2p.py:78]()

## Dataset Preparation Requirements

### notMNIST Setup

The notMNIST dataset requires manual preparation before running experiments:

1. **Download** [README.md:45]():
   - Source: http://yaroslavvb.com/upload/notMNIST/
   
2. **Convert to TFDS Format** [README.md:46]():
   - Follow TFDS tutorial: https://www.tensorflow.org/datasets/add_dataset
   - Create TFDS-compatible dataset structure
   
3. **Update Path** [README.md:47]():
   - Locate placeholder in [libml/input_pipeline.py:326](): `"PATH_TO_NOT_MNIST"`
   - Replace with actual path to the converted TFDS dataset

4. **Train/Test Split** [libml/input_pipeline.py:334-337]():
   - notMNIST has no predefined test split
   - Code uses 80/20 split from training set: `"train[:80%]"` for training, `"train[80%:]"` for testing

**Dataset Recognition:**
The code identifies notMNIST through string matching: `config.dataset == "not_mnist"` [libml/input_pipeline.py:325]()

Sources: [README.md:43-47](), [libml/input_pipeline.py:322-343]()

## Configuration

### L2P Configuration for 5-Datasets

The primary configuration is defined in [configs/five_datasets_l2p.py:1-139]():

```mermaid
graph TD
    subgraph "Model Configuration"
        MODEL["model_name: ViT-B_16"]
        CLS["vit_classifier: prompt"]
        FREEZE["freeze_part:<br/>encoder, embedding, cls"]
    end
    
    subgraph "Continual Learning Setup"
        TASKS["num_tasks: 5"]
        CLASSES["num_classes_per_task: 10"]
        MASK["train_mask: True"]
        EVAL["eval_task_inc: False"]
    end
    
    subgraph "L2P Prompt Configuration"
        EPOOL["E-Prompt Pool<br/>pool_size: 20<br/>length: 10<br/>top_k: 4"]
        LAYER["e_prompt_layer_idx: [0]"]
        KEY["prompt_key: True<br/>embedding_key: cls"]
    end
    
    subgraph "Training Hyperparameters"
        LR["learning_rate: 0.03"]
        OPT["optim: adam"]
        EPOCHS["num_epochs: 5"]
        BATCH["per_device_batch_size: 16"]
    end
    
    MODEL --> EPOOL
    TASKS --> MASK
    EPOOL --> KEY
    LR --> OPT
```

**Key Configuration Parameters:**

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `config.dataset` | `"5datasets"` | Triggers 5-datasets benchmark creation |
| `config.continual.num_tasks` | `5` | Number of sequential tasks |
| `config.continual.num_classes_per_task` | `10` | Classes per task |
| `config.input_size` | `224` | Final image size after cropping |
| `config.resize_size` | `256` | Initial resize before cropping |
| `config.norm_01` | `True` | Use 0-1 normalization instead of mean/std |
| `config.use_e_prompt` | `True` | Enable E-Prompt pool |
| `config.use_g_prompt` | `False` | Disable G-Prompt (not used in L2P) |
| `config.prompt_pool_param.pool_size` | `20` | Total prompts in pool |
| `config.prompt_pool_param.top_k` | `4` | Number of prompts selected per example |
| `config.freeze_part` | `["encoder", "embedding", "cls"]` | Freeze ViT backbone |
| `config.learning_rate` | `0.03` | Learning rate for prompt training |
| `config.optim` | `"adam"` | Optimizer (use SGD if unfreezing backbone) |
| `config.num_epochs` | `5` | Epochs per task |

Sources: [configs/five_datasets_l2p.py:1-139]()

### Customization Options

**Dataset Order** [libml/input_pipeline.py:800]():
```python
dataset_list = config.get("dataset_list", default_dataset_list)
```
Override by setting `config.dataset_list` to a different sequence.

**Subsampling** [libml/input_pipeline.py:801]():
```python
subsample_rate = int(config.get("subsample_rate", -1))
```
Set `config.subsample_rate` to a percentage (1-100) to reduce dataset size.

**Replay Buffer** [configs/five_datasets_l2p.py:130-136]() (commented out by default):
```python
# config.continual.replay = ml_collections.ConfigDict()
# config.continual.replay.num_samples_per_task = 100
# config.continual.replay.include_new_task = True
```
Uncomment and set `config.freeze_part = []` to enable replay with fine-tuning.

Sources: [libml/input_pipeline.py:800-801](), [configs/five_datasets_l2p.py:130-136]()

## Training Workflow

### Execution Flow

```mermaid
sequenceDiagram
    participant Main as main.py
    participant Train as train_continual.py
    participant Input as input_pipeline.py<br/>create_5datasets
    participant Dataset as TFDS Datasets
    
    Main->>Input: create_5datasets(config, rng)
    
    loop For i in [0, 1, 2, 3, 4]
        Input->>Input: Set config.dataset = dataset_list[i]
        Input->>Input: label_offset = i * 10
        Input->>Dataset: create_datasets(config, rng, label_offset)
        Dataset-->>Input: train_ds, eval_ds, info
        Input->>Input: Append to lists
    end
    
    Input-->>Main: train_ds_list, eval_ds_list,<br/>class_stats_list, class_mask_list
    
    Main->>Train: train_and_evaluate(model, train_ds_list, ...)
    
    loop For task_id in [0, 1, 2, 3, 4]
        Train->>Train: train_and_evaluate_per_task(task_id)
        Train->>Train: Train on train_ds_list[task_id]
        Train->>Train: evaluate_tasks_till_now()
        Train->>Train: Save checkpoint
    end
    
    Train-->>Main: Final accuracy matrix
```

**Training Steps:**

1. **Initialization** [main.py]():
   - Load pretrained ViT checkpoint
   - Initialize L2P prompt pool
   - Freeze backbone parameters

2. **Per-Task Training** [train_continual.py]():
   - Select task-specific training dataset
   - Apply class mask for output logits
   - Train only prompt parameters
   - Monitor prompt selection statistics

3. **Evaluation** [train_continual.py]():
   - After each task, evaluate on all tasks seen so far
   - Compute accuracy matrix (task × task)
   - Calculate forgetting metrics

Sources: [libml/input_pipeline.py:786-840]()

## Evaluation Metrics

The 5-Datasets benchmark uses standard continual learning metrics:

**Accuracy Matrix:**
- Rows: Training phase (after task i)
- Columns: Test set (task j)
- Entry (i, j): Accuracy on task j after training through task i

**Key Metrics:**
- **Average Accuracy**: Mean accuracy across all seen tasks after final task
- **Forgetting**: Average decrease in accuracy on previous tasks
- **Final Accuracy**: Per-task accuracy after training on all 5 tasks

**Evaluation Mode** [configs/five_datasets_l2p.py:71]():
- Default: Class-incremental (`config.continual.eval_task_inc = False`)
- Model must classify among all 50 classes without task identity
- Alternative: Task-incremental evaluation provides task identity

Sources: [configs/five_datasets_l2p.py:71]()

## Code-Level Integration

### Key Functions and Their Roles

```mermaid
graph TB
    subgraph "main.py"
        MAIN_ENTRY["Main Entry Point"]
    end
    
    subgraph "input_pipeline.py"
        CREATE_5DS["create_5datasets()<br/>Lines 786-840"]
        CREATE_DS["create_datasets()<br/>Lines 516-596"]
        FILTER["class_filter()<br/>Lines 599-612"]
        GET_FNS["get_dataset_fns()<br/>Lines 78-513"]
    end
    
    subgraph "configs/five_datasets_l2p.py"
        GET_CFG["get_config()<br/>Lines 21-138"]
    end
    
    subgraph "Data Structures"
        DS_LIST["train_ds_list: List[tf.data.Dataset]"]
        STATS["class_stats_list: List[Tuple[int, int]]"]
        MASKS["class_mask_list: List[np.ndarray]"]
    end
    
    MAIN_ENTRY --> GET_CFG
    GET_CFG --> CREATE_5DS
    CREATE_5DS --> CREATE_DS
    CREATE_DS --> GET_FNS
    CREATE_DS --> FILTER
    CREATE_5DS --> DS_LIST
    CREATE_5DS --> STATS
    CREATE_5DS --> MASKS
```

**Function Responsibilities:**

| Function | Location | Purpose |
|----------|----------|---------|
| `create_5datasets()` | [libml/input_pipeline.py:786-840]() | Main benchmark construction function |
| `create_datasets()` | [libml/input_pipeline.py:516-596]() | Creates single dataset with filtering and preprocessing |
| `get_dataset_fns()` | [libml/input_pipeline.py:78-513]() | Returns dataset-specific preprocessing functions |
| `class_filter()` | [libml/input_pipeline.py:599-612]() | Filters examples by label (unused in 5-datasets) |
| `get_config()` | [configs/five_datasets_l2p.py:21-138]() | Returns configuration dictionary |

Sources: [libml/input_pipeline.py:786-840](), [libml/input_pipeline.py:516-596](), [configs/five_datasets_l2p.py:21-138]()

## Running the Benchmark

### Command Line Execution

```bash
python main.py \
  --my_config configs/five_datasets_l2p.py \
  --workdir=./five_datasets_l2p \
  --my_config.init_checkpoint=<ViT-saved-path/ViT-B_16.npz>
```

**Prerequisites:**
1. Install dependencies from [requirements.txt]()
2. Download ViT-B/16 pretrained model from https://storage.googleapis.com/vit_models/imagenet21k/ViT-B_16.npz
3. Prepare notMNIST dataset and update path in [libml/input_pipeline.py:326]()

**Hardware Requirements** [README.md:66]():
- Experiments run with 8 V100 GPUs or 4 TPUs
- Per-device batch size: 16
- Total batch size: 128

**Output:**
- Checkpoints saved to `workdir/checkpoints/`
- TensorBoard logs in `workdir/`
- Metrics: `accuracy_0` through `accuracy_4`, `avg_acc`, `forgetting`

Sources: [README.md:59-66](), [configs/five_datasets_l2p.py:25]()

## Comparison with Other Benchmarks

| Benchmark | Tasks | Classes/Task | Domain Shift | Split Type |
|-----------|-------|-------------|--------------|------------|
| 5-Datasets | 5 | 10 | High | Domain-incremental |
| Split CIFAR-100 | 10 | 10 | Low | Class-incremental |
| Split ImageNet-R | 10 | 20 | Medium | Class-incremental |
| CORe50 | 8 | 50 (shared) | Medium | Domain-incremental |

**Unique Challenges:**
- **Extreme domain shifts**: Natural images → Digits → House numbers → Letters → Fashion
- **Varied resolutions**: 28×28 to 32×32, all upscaled to 224×224
- **Grayscale vs. color**: Mixed input types requiring channel conversion
- **Tests generalization**: Frozen ViT features must adapt across dramatically different visual domains

Sources: [libml/input_pipeline.py:786-840](), [README.md:23-28]()

---

# Page: Configuration Guide

# Configuration Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/cifar100_l2p.py](configs/cifar100_l2p.py)
- [configs/imr_dualprompt.py](configs/imr_dualprompt.py)

</details>



This document explains the configuration system used throughout the L2P/DualPrompt repository. It covers the structure of configuration files, common parameters, and how to create custom experiment configurations. For detailed parameter references, see [L2P Configuration Reference](#7.1), [DualPrompt Configuration Reference](#7.2), and [Common Configuration Parameters](#7.3). For information on running experiments with configurations, see [Quick Start](#2.2).

## Configuration System Overview

All experiments in this repository are controlled through configuration files located in the `configs/` directory. Each configuration file implements a `get_config()` function that returns a `ml_collections.ConfigDict` object containing all parameters needed for an experiment.

The configuration system follows these principles:
- **Single source of truth**: All hyperparameters, model settings, and training options are defined in config files
- **Type safety**: Uses `ml_collections.ConfigDict` for structured, validated configurations
- **Composability**: Configurations can reference pretrained checkpoints and build upon base settings
- **Reproducibility**: Each config file fully specifies an experiment, including random seeds

### Configuration Loading Flow

```mermaid
flowchart TD
    User["User invokes:<br/>python main.py<br/>--my_config configs/cifar100_l2p.py<br/>--workdir ./output"]
    
    Main["main.py"]
    GetConfig["get_config() function"]
    ConfigDict["ml_collections.ConfigDict"]
    
    MainParse["Parse command-line flags"]
    MainLoad["Import config module"]
    MainMerge["Merge with CLI overrides"]
    
    Train["train_continual.py:<br/>train_and_evaluate()"]
    Model["models/vit.py:<br/>create_model()"]
    Data["input_pipeline.py:<br/>create_split_imagenet_r()"]
    
    User --> Main
    Main --> MainParse
    MainParse --> MainLoad
    MainLoad --> GetConfig
    GetConfig --> ConfigDict
    ConfigDict --> MainMerge
    
    MainMerge --> Train
    MainMerge --> Model
    MainMerge --> Data
    
    ConfigDict -.->|"config.model_name"| Model
    ConfigDict -.->|"config.continual.*"| Train
    ConfigDict -.->|"config.dataset"| Data
    ConfigDict -.->|"config.prompt_pool_param.*"| Model
```

**Sources**: [configs/cifar100_l2p.py:21-22](), [configs/imr_dualprompt.py:21-22]()

## Configuration Structure

Each configuration file is organized into logical sections. The following diagram shows the hierarchical structure of configuration parameters:

```mermaid
graph TD
    Config["ConfigDict<br/>(root)"]
    
    Model["Model Settings"]
    ModelName["model_name"]
    InitCkpt["init_checkpoint"]
    InputSize["input_size, resize_size"]
    
    Training["Training Settings"]
    LR["learning_rate"]
    Optim["optim, sgd_momentum"]
    Epochs["num_epochs"]
    GradClip["grad_clip_max_norm"]
    BatchSize["per_device_batch_size"]
    
    Continual["config.continual<br/>(ConfigDict)"]
    NumTasks["num_tasks"]
    ClassesPerTask["num_classes_per_task"]
    TrainMask["train_mask"]
    EvalTaskInc["eval_task_inc"]
    
    PromptPool["config.prompt_pool_param<br/>(ConfigDict)"]
    PoolSize["pool_size"]
    Length["length"]
    TopK["top_k"]
    PromptKey["prompt_key"]
    EmbedKey["embedding_key"]
    
    Prompts["Prompt Settings"]
    UseGPrompt["use_g_prompt"]
    UseEPrompt["use_e_prompt"]
    GLength["g_prompt_length"]
    GLayerIdx["g_prompt_layer_idx"]
    ELayerIdx["e_prompt_layer_idx"]
    
    Freeze["Freezing & Constraints"]
    FreezePart["freeze_part"]
    PullConstraint["pull_constraint"]
    PullCoeff["pull_constraint_coeff"]
    
    Config --> Model
    Model --> ModelName
    Model --> InitCkpt
    Model --> InputSize
    
    Config --> Training
    Training --> LR
    Training --> Optim
    Training --> Epochs
    Training --> GradClip
    Training --> BatchSize
    
    Config --> Continual
    Continual --> NumTasks
    Continual --> ClassesPerTask
    Continual --> TrainMask
    Continual --> EvalTaskInc
    
    Config --> PromptPool
    PromptPool --> PoolSize
    PromptPool --> Length
    PromptPool --> TopK
    PromptPool --> PromptKey
    PromptPool --> EmbedKey
    
    Config --> Prompts
    Prompts --> UseGPrompt
    Prompts --> UseEPrompt
    Prompts --> GLength
    Prompts --> GLayerIdx
    Prompts --> ELayerIdx
    
    Config --> Freeze
    Freeze --> FreezePart
    Freeze --> PullConstraint
    Freeze --> PullCoeff
```

**Sources**: [configs/cifar100_l2p.py:23-138](), [configs/imr_dualprompt.py:23-134]()

### Main Configuration Sections

The following table summarizes the primary configuration sections and their purposes:

| Section | Description | Key Parameters |
|---------|-------------|----------------|
| **Model Settings** | Vision Transformer architecture and initialization | `model_name`, `init_checkpoint`, `model_config` |
| **Training Settings** | Optimizer, learning rate, and training loop control | `learning_rate`, `optim`, `num_epochs`, `per_device_batch_size` |
| **Continual Learning** | Task sequencing and evaluation modes | `config.continual.num_tasks`, `config.continual.eval_task_inc` |
| **Prompt Configuration** | G-Prompt and E-Prompt settings | `use_g_prompt`, `use_e_prompt`, `g_prompt_layer_idx`, `e_prompt_layer_idx` |
| **Prompt Pool** | E-Prompt pool parameters for L2P/DualPrompt | `config.prompt_pool_param.pool_size`, `config.prompt_pool_param.top_k` |
| **Freezing & Constraints** | Which model components to freeze and prompt regularization | `freeze_part`, `pull_constraint`, `pull_constraint_coeff` |
| **Data Processing** | Dataset selection and preprocessing | `dataset`, `input_size`, `norm_01` |
| **Evaluation** | Evaluation frequency and modes | `eval_every_steps`, `offline_eval`, `eval_last_only` |
| **Checkpoint Management** | Saving and loading checkpoints | `checkpoint_every_steps`, `save_last_ckpt_only` |

**Sources**: [configs/cifar100_l2p.py:24-127](), [configs/imr_dualprompt.py:24-131]()

## Creating Custom Configurations

To create a custom configuration, follow this pattern:

### Step 1: Create Configuration File

Create a new file in `configs/` (e.g., `configs/my_experiment.py`):

```python
import ml_collections

def get_config():
    """Return config for custom experiment."""
    config = ml_collections.ConfigDict()
    
    # Model settings
    config.model_name = "ViT-B_16"
    config.init_checkpoint = ml_collections.FieldReference(None, field_type=str)
    
    # Add other required parameters...
    
    return config
```

### Step 2: Specify Core Parameters

Every configuration must define these core parameters:

| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| `model_name` | str | ViT model variant | `"ViT-B_16"` |
| `per_device_batch_size` | int | Batch size per device | `16` |
| `dataset` | str | Dataset name | `"cifar100"`, `"imagenet_r"` |
| `learning_rate` | float | Base learning rate | `0.03` |
| `num_epochs` | int | Epochs per task | `5` |
| `continual` | ConfigDict | Continual learning settings | See below |

### Step 3: Configure Continual Learning

The `config.continual` nested dictionary controls task sequencing:

```python
config.continual = ml_collections.ConfigDict()
config.continual.num_tasks = 10
config.continual.num_classes_per_task = 10
config.continual.train_mask = True
config.continual.eval_task_inc = False
```

**Sources**: [configs/cifar100_l2p.py:64-72](), [configs/imr_dualprompt.py:65-72]()

### Step 4: Configure Prompting Strategy

Choose between L2P (E-Prompt only) or DualPrompt (G-Prompt + E-Prompt):

**L2P Configuration**:
```python
config.use_g_prompt = False
config.use_e_prompt = True
config.e_prompt_layer_idx = [0]
config.use_prefix_tune_for_e_prompt = False
config.vit_classifier = "prompt"
```

**DualPrompt Configuration**:
```python
config.use_g_prompt = True
config.g_prompt_length = 5
config.g_prompt_layer_idx = [0, 1]
config.use_prefix_tune_for_g_prompt = True

config.use_e_prompt = True
config.e_prompt_layer_idx = [2, 3, 4]
config.use_prefix_tune_for_e_prompt = True
config.vit_classifier = "token"
```

**Sources**: [configs/cifar100_l2p.py:86-94](), [configs/imr_dualprompt.py:89-98]()

### Step 5: Configure Prompt Pool

For E-Prompt selection via prompt pooling:

```python
config.prompt_pool = True
config.prompt_pool_param = ml_collections.ConfigDict()
config.prompt_pool_param.pool_size = 10          # Number of prompts in pool
config.prompt_pool_param.length = 10             # Tokens per prompt
config.prompt_pool_param.top_k = 4               # Prompts selected per instance
config.prompt_pool_param.prompt_key = True       # Use learnable keys
config.prompt_pool_param.embedding_key = "cls"   # Key query from [CLS] token
config.prompt_pool_param.batchwise_prompt = True # Select per batch vs per sample
```

**Sources**: [configs/cifar100_l2p.py:97-111](), [configs/imr_dualprompt.py:101-115]()

## Configuration Patterns and Best Practices

### Pattern 1: L2P vs DualPrompt Decision Tree

```mermaid
flowchart TD
    Start["Choose prompting<br/>strategy"]
    
    Method{"Which method?"}
    
    L2P["L2P Configuration"]
    L2PSettings["• use_g_prompt = False<br/>• use_e_prompt = True<br/>• vit_classifier = 'prompt'<br/>• batchwise_prompt = True<br/>• top_k = 4"]
    
    Dual["DualPrompt Configuration"]
    DualSettings["• use_g_prompt = True<br/>• use_e_prompt = True<br/>• vit_classifier = 'token'<br/>• batchwise_prompt = False<br/>• top_k = 1"]
    
    FreezeL2P["freeze_part = <br/>['encoder', 'embedding', 'cls']"]
    FreezeDual["freeze_part = <br/>['encoder', 'embedding', 'cls']"]
    
    Start --> Method
    Method -->|"L2P"| L2P
    Method -->|"DualPrompt"| Dual
    
    L2P --> L2PSettings
    L2PSettings --> FreezeL2P
    
    Dual --> DualSettings
    DualSettings --> FreezeDual
```

**Key Differences**:
- **L2P**: Uses only E-Prompt with multiple selections (`top_k > 1`), batch-wise selection
- **DualPrompt**: Uses G-Prompt + E-Prompt with single selection (`top_k = 1`), instance-wise selection
- **Classifier**: L2P uses `"prompt"` classifier (with E-Prompt), DualPrompt uses `"token"` classifier (standard [CLS])

**Sources**: [configs/cifar100_l2p.py:86-115](), [configs/imr_dualprompt.py:89-115]()

### Pattern 2: Freezing Strategy

The `freeze_part` parameter controls which components are frozen during training:

| Freeze Configuration | Components Frozen | Trainable Parameters |
|---------------------|-------------------|---------------------|
| `["encoder", "embedding", "cls"]` | ViT backbone, patch embedding, [CLS] token | Only prompts |
| `[]` | None | All parameters (for replay) |
| `["encoder"]` | Only transformer blocks | Embedding, prompts, classifier |

```python
# Standard configuration (prompt-only training)
config.freeze_part = ["encoder", "embedding", "cls"]

# With replay buffer (allows adaptation)
# config.freeze_part = []
```

**Sources**: [configs/cifar100_l2p.py:115-116](), [configs/imr_dualprompt.py:119-120]()

### Pattern 3: Key Loss (Pull Constraint)

The pull constraint encourages keys to match their selected prompts:

```python
config.pull_constraint = True
config.pull_constraint_coeff = 1.0  # Weight of pull constraint loss
```

This is critical for learning good prompt selection. Disable only for debugging.

**Sources**: [configs/cifar100_l2p.py:121-122](), [configs/imr_dualprompt.py:125-126]()

### Pattern 4: Task-Incremental vs Class-Incremental Evaluation

```python
# Class-incremental (default, harder)
config.continual.eval_task_inc = False
config.continual.train_mask = True  # Mask during training

# Task-incremental (task ID provided at test time)
config.continual.eval_task_inc = True
config.continual.train_mask = True  # Still mask during training
```

**Sources**: [configs/cifar100_l2p.py:69-71](), [configs/imr_dualprompt.py:70-72]()

### Pattern 5: Optimizer Reinitialization

```python
config.reinit_optimizer = True  # Reinitialize optimizer state between tasks
```

Set to `True` (recommended) to prevent momentum from previous tasks affecting new task training.

**Sources**: [configs/cifar100_l2p.py:34](), [configs/imr_dualprompt.py:34]()

## Configuration Usage in Code

The following diagram shows how configuration parameters flow to different system components:

```mermaid
flowchart LR
    Config["ConfigDict<br/>from get_config()"]
    
    subgraph "Model Creation"
        CreateModel["models/vit.py:<br/>create_model(config)"]
        ModelName["config.model_name<br/>→ ViT variant"]
        Prompts["config.use_g_prompt<br/>config.use_e_prompt<br/>→ Prompt modules"]
        PromptPool["config.prompt_pool_param<br/>→ Prompt pool init"]
    end
    
    subgraph "Data Pipeline"
        InputPipe["input_pipeline.py:<br/>create_*_datasets()"]
        Dataset["config.dataset<br/>→ Dataset selection"]
        Continual["config.continual.*<br/>→ Task splits"]
        InputSize["config.input_size<br/>→ Preprocessing"]
    end
    
    subgraph "Training Loop"
        TrainCont["train_continual.py:<br/>train_and_evaluate()"]
        Optimizer["config.optim, config.learning_rate<br/>→ Optimizer creation"]
        Epochs["config.num_epochs<br/>→ Training steps"]
        Freeze["config.freeze_part<br/>→ Parameter filtering"]
    end
    
    Config --> CreateModel
    Config --> InputPipe
    Config --> TrainCont
    
    CreateModel --> ModelName
    CreateModel --> Prompts
    CreateModel --> PromptPool
    
    InputPipe --> Dataset
    InputPipe --> Continual
    InputPipe --> InputSize
    
    TrainCont --> Optimizer
    TrainCont --> Epochs
    TrainCont --> Freeze
```

**Sources**: [configs/cifar100_l2p.py](), [configs/imr_dualprompt.py]()

## Command-Line Overrides

Configuration parameters can be overridden from the command line:

```bash
# Override learning rate
python main.py --my_config configs/cifar100_l2p.py \
  --config.learning_rate=0.01

# Override multiple parameters
python main.py --my_config configs/cifar100_l2p.py \
  --config.learning_rate=0.01 \
  --config.num_epochs=10 \
  --config.per_device_batch_size=32
  
# Override nested parameters
python main.py --my_config configs/cifar100_l2p.py \
  --config.continual.num_tasks=5 \
  --config.prompt_pool_param.pool_size=20
```

This allows quick experimentation without editing configuration files.

## Common Configuration Templates

### Template: CIFAR-100 L2P

```python
config.model_name = "ViT-B_16"
config.dataset = "cifar100"
config.learning_rate = 0.03
config.num_epochs = 5
config.per_device_batch_size = 16

config.continual.num_tasks = 10
config.continual.num_classes_per_task = 10

config.use_g_prompt = False
config.use_e_prompt = True
config.prompt_pool_param.pool_size = 10
config.prompt_pool_param.top_k = 4
```

**Sources**: [configs/cifar100_l2p.py:24-101]()

### Template: ImageNet-R DualPrompt

```python
config.model_name = "ViT-B_16"
config.dataset = "imagenet_r"
config.learning_rate = 0.005
config.num_epochs = 50
config.per_device_batch_size = 24

config.continual.num_tasks = 10
config.continual.num_classes_per_task = 20

config.use_g_prompt = True
config.g_prompt_length = 5
config.g_prompt_layer_idx = [0, 1]

config.use_e_prompt = True
config.e_prompt_layer_idx = [2, 3, 4]
config.prompt_pool_param.pool_size = 10
config.prompt_pool_param.top_k = 1
```

**Sources**: [configs/imr_dualprompt.py:24-115]()

## Special Configuration Options

### Gaussian Scheduling (Overlapping Tasks)

For experiments with overlapping class distributions:

```python
config.gaussian_schedule = True
config.gaussian_mode = "0.3_0.1"  # 0.3 start std, 0.1 end std
```

This creates tasks with Gaussian-distributed class probabilities instead of uniform splits. See [CIFAR-100](#6.1) for details.

**Sources**: [configs/cifar100_l2p.py:28-30]()

### Replay Buffer Configuration

To enable experience replay (commented out by default):

```python
config.continual.replay = ml_collections.ConfigDict()
config.continual.replay.num_samples_per_task = 100
config.continual.replay.include_new_task = True
config.continual.replay_no_mask = True

# Important: unfreeze model for better adaptation with replay
config.freeze_part = []
```

**Sources**: [configs/cifar100_l2p.py:130-136]()

### Prompt Visualization

```python
config.prompt_histogram = True  # Log prompt selection histograms
config.save_prompts = False      # Save prompt parameters to disk
```

These options enable monitoring of which prompts are selected during training. See [Visualization and Monitoring](#8.4).

**Sources**: [configs/cifar100_l2p.py:125-127](), [configs/imr_dualprompt.py:129-131]()

## Configuration Validation

The `ml_collections.ConfigDict` provides runtime type checking. Use `FieldReference` for nullable fields:

```python
config.init_checkpoint = ml_collections.FieldReference(None, field_type=str)
```

This allows the checkpoint path to be `None` (for training from scratch) or a string path (for loading pretrained weights).

**Sources**: [configs/cifar100_l2p.py:61](), [configs/imr_dualprompt.py:62]()

---

For detailed parameter descriptions and valid values, see:
- [L2P Configuration Reference](#7.1)
- [DualPrompt Configuration Reference](#7.2)  
- [Common Configuration Parameters](#7.3)

For running experiments with these configurations, see [Quick Start](#2.2).

---

# Page: L2P Configuration Reference

# L2P Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/cifar100_gaussian_l2p.py](configs/cifar100_gaussian_l2p.py)
- [configs/cifar100_l2p.py](configs/cifar100_l2p.py)
- [configs/core50_l2p.py](configs/core50_l2p.py)
- [configs/five_datasets_l2p.py](configs/five_datasets_l2p.py)

</details>



This page provides a comprehensive reference for all configuration parameters used in Learning-to-Prompt (L2P) experiments. L2P configurations control model architecture, training hyperparameters, prompt pool settings, and continual learning behavior. All L2P configurations are defined in Python files under the `configs/` directory that implement a `get_config()` function returning an `ml_collections.ConfigDict` object.

For DualPrompt configuration parameters including G-Prompt settings, see [7.2](#7.2). For configuration parameters common to both L2P and DualPrompt (optimizer settings, data augmentation, checkpoint management), see [7.3](#7.3). For conceptual understanding of L2P prompting mechanisms, see [3.1](#3.1).

## Configuration Structure Overview

L2P configurations are organized into logical groups within a hierarchical `ConfigDict` structure. The diagram below maps the high-level configuration sections to their purposes:

```mermaid
graph TD
    CONFIG["ml_collections.ConfigDict<br/>Main Configuration"]
    
    MODEL["Model Parameters<br/>model_name, vit_classifier"]
    DATASET["Dataset Parameters<br/>dataset, input_size, norm_01"]
    TRAIN["Training Parameters<br/>learning_rate, num_epochs, optim"]
    
    CONTINUAL["config.continual<br/>ConfigDict"]
    CONTINUAL_PARAMS["Continual Learning<br/>num_tasks, train_mask"]
    
    EPROMPT["E-Prompt Configuration<br/>use_e_prompt, e_prompt_layer_idx"]
    
    POOL["config.prompt_pool_param<br/>ConfigDict"]
    POOL_PARAMS["Prompt Pool Settings<br/>pool_size, length, top_k"]
    
    FREEZE["Parameter Freezing<br/>freeze_part"]
    LOSS["Loss Configuration<br/>pull_constraint"]
    UTIL["Utilities<br/>prompt_histogram, save_prompts"]
    
    CONFIG --> MODEL
    CONFIG --> DATASET
    CONFIG --> TRAIN
    CONFIG --> CONTINUAL
    CONFIG --> EPROMPT
    CONFIG --> POOL
    CONFIG --> FREEZE
    CONFIG --> LOSS
    CONFIG --> UTIL
    
    CONTINUAL --> CONTINUAL_PARAMS
    POOL --> POOL_PARAMS
```

Sources: [configs/cifar100_l2p.py:21-138](), [configs/cifar100_gaussian_l2p.py:21-131]()

## Model Architecture Parameters

These parameters define the Vision Transformer architecture and classification strategy used by L2P.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model_name` | str | `"ViT-B_16"` | ViT architecture variant. Supports ViT-B_16, ViT-L_16, etc. |
| `model_config` | Optional[str] | `None` | Path to custom model configuration file |
| `init_checkpoint` | str | `None` | Path to pretrained ViT checkpoint (.npz file) |
| `vit_classifier` | str | `"prompt"` | Classification head type. Use `"prompt"` for L2P prompt-based classification |
| `use_cls_token` | bool | `True` | Whether to use [CLS] token in ViT |
| `task_specific_cls_token` | bool | `False` | Whether to maintain separate [CLS] tokens per task |

The `vit_classifier` parameter must be set to `"prompt"` for L2P to enable prompt-based classification. The model architecture is created via `create_model()` in `models/vit.py`.

Sources: [configs/cifar100_l2p.py:24-86](), [configs/core50_l2p.py:24-90]()

## Dataset and Preprocessing Parameters

These parameters control dataset selection and image preprocessing.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `dataset` | str | `"cifar100"` | Dataset name. Options: `"cifar100"`, `"split_imagenet_r"`, `"core50"`, `"5datasets"` |
| `input_size` | int | `224` | Input image resolution (width and height in pixels) |
| `resize_size` | int | `256` | Image size before center crop during preprocessing |
| `norm_01` | bool | `True` | If True, normalize images to [0,1]. If False, use ImageNet statistics |
| `per_device_batch_size` | int | `16` | Batch size per device |
| `shuffle_buffer_size` | int | `10000` | Size of shuffle buffer for training data |
| `gaussian_schedule` | bool | `False` | Enable Gaussian class distribution schedule for CIFAR-100 |
| `gaussian_mode` | str | `""` | Gaussian schedule mode specification |
| `split_core50` | bool | `False` | Use split version vs domain incremental version of CORe50 |

The `norm_01` parameter is critical: when `True`, images are normalized to [0,1] range, which is standard for pretrained ViT models. Dataset creation functions in `libml/input_pipeline.py` use these parameters to construct continual learning benchmarks.

Sources: [configs/cifar100_l2p.py:27-58](), [configs/cifar100_gaussian_l2p.py:27-59](), [configs/core50_l2p.py:27-61]()

## Training Hyperparameters

These parameters control the optimization and training loop behavior.

```mermaid
graph LR
    subgraph "Training Loop Configuration"
        EPOCHS["num_epochs<br/>Training epochs per task"]
        LR["learning_rate<br/>Base learning rate"]
        OPTIM["optim<br/>Optimizer: adam/sgd"]
        
        SCHEDULE["learning_rate_schedule<br/>LR schedule: constant/cosine"]
        WARMUP["warmup_epochs<br/>Warmup period"]
        DECAY["weight_decay<br/>Weight decay coefficient"]
        
        CLIP["grad_clip_max_norm<br/>Gradient clipping threshold"]
        MOMENTUM["sgd_momentum<br/>SGD momentum"]
    end
    
    subgraph "Evaluation Configuration"
        EVAL_STEPS["eval_every_steps<br/>Evaluation frequency"]
        EVAL_EPOCHS["eval_per_epochs<br/>Alternative: eval every N epochs"]
        EVAL_LAST["eval_last_only<br/>Only evaluate on final task"]
    end
    
    subgraph "Checkpoint Configuration"
        CKPT_STEPS["checkpoint_every_steps<br/>Checkpoint save frequency"]
        SAVE_LAST["save_last_ckpt_only<br/>Only save last checkpoint"]
    end
    
    EPOCHS --> LR
    LR --> OPTIM
    OPTIM --> SCHEDULE
    SCHEDULE --> WARMUP
    WARMUP --> DECAY
    DECAY --> CLIP
    CLIP --> MOMENTUM
```

### Core Training Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `learning_rate` | float | `0.03` | Base learning rate |
| `optim` | str | `"adam"` | Optimizer type. Options: `"adam"`, `"sgd"` |
| `sgd_momentum` | float | `0.9` | Momentum coefficient for SGD optimizer |
| `weight_decay` | float | `0` | L2 weight decay coefficient |
| `grad_clip_max_norm` | float | `1.0` | Maximum gradient norm for clipping |
| `num_epochs` | int | `5` | Number of training epochs per task |
| `learning_rate_schedule` | str | `"constant"` | Learning rate schedule. Options: `"constant"`, `"cosine"` |
| `warmup_epochs` | int | `0` | Number of warmup epochs |

### Evaluation and Checkpointing

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `eval_every_steps` | int | `-1` | Evaluate every N steps. -1 to disable |
| `eval_per_epochs` | int | `100` | Alternative: evaluate every N epochs |
| `num_eval_steps` | int | `-1` | Number of evaluation steps. -1 for full evaluation |
| `eval_pad_last_batch` | bool | `False` | Pad last batch during evaluation |
| `eval_last_only` | bool | `False` | Only evaluate on last task |
| `checkpoint_every_steps` | int | `5000` | Save checkpoint every N steps |
| `save_last_ckpt_only` | bool | `True` | Only save checkpoint after last task |
| `log_loss_every_steps` | int | `3` | Log training loss every N steps |

### Optimizer Reinitialization

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `reinit_optimizer` | bool | `True` | Reinitialize optimizer state between tasks |
| `offline_eval` | bool | `False` | Perform offline evaluation mode |
| `recreate_eval` | bool | `False` | Recreate evaluation datasets |

The `reinit_optimizer` parameter is important for L2P: when `True`, the optimizer state is reset between tasks, preventing momentum from previous tasks from affecting new task training.

Sources: [configs/cifar100_l2p.py:32-51](), [configs/core50_l2p.py:34-53](), [configs/five_datasets_l2p.py:32-51]()

## Continual Learning Configuration

The `config.continual` sub-dictionary contains parameters specific to continual learning scenarios. These parameters define the task structure and evaluation mode.

```mermaid
graph TD
    CONTINUAL["config.continual<br/>ConfigDict"]
    
    TASKS["num_tasks<br/>Number of sequential tasks"]
    CLASSES["num_classes_per_task<br/>Classes per task"]
    MASK["train_mask<br/>Use class masking"]
    EVAL_MODE["eval_task_inc<br/>Task-incremental evaluation"]
    
    SEED["rand_seed<br/>Random seed for splits"]
    STEPS["num_train_steps_per_task<br/>Steps per task"]
    
    REPLAY["config.continual.replay<br/>Optional ConfigDict"]
    REPLAY_SAMPLES["num_samples_per_task<br/>Replay buffer size"]
    REPLAY_NEW["include_new_task<br/>Include current task"]
    REPLAY_MASK["replay_no_mask<br/>Disable masking in replay"]
    
    CONTINUAL --> TASKS
    CONTINUAL --> CLASSES
    CONTINUAL --> MASK
    CONTINUAL --> EVAL_MODE
    CONTINUAL --> SEED
    CONTINUAL --> STEPS
    CONTINUAL -.->|Optional| REPLAY
    
    REPLAY --> REPLAY_SAMPLES
    REPLAY --> REPLAY_NEW
    REPLAY --> REPLAY_MASK
```

### Task Structure Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `continual.num_tasks` | int | `10` | Number of sequential tasks in the continual learning scenario |
| `continual.num_classes_per_task` | int | `10` | Number of classes per task |
| `continual.rand_seed` | int | `-1` | Random seed for creating class-to-task splits. -1 for default |
| `continual.num_train_steps_per_task` | int | `-1` | Override number of training steps per task. -1 for epoch-based |

### Evaluation Mode

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `continual.train_mask` | bool | `True` | Apply output masking during training (only current task classes active) |
| `continual.eval_task_inc` | bool | `False` | Task-incremental evaluation (oracle task ID). False for class-incremental |

The `train_mask` parameter controls whether the classifier output is masked during training to only include classes from the current task. This is typically `True` for L2P to prevent interference from unlearned classes.

The `eval_task_inc` parameter determines evaluation mode:
- `False` (default): Class-incremental evaluation - model must distinguish all seen classes without task ID
- `True`: Task-incremental evaluation - task ID is provided as oracle information

### Replay Buffer Configuration (Optional)

L2P supports optional experience replay. To enable, add a `config.continual.replay` sub-dictionary:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `continual.replay.num_samples_per_task` | int | Required | Number of samples to store per task in replay buffer |
| `continual.replay.include_new_task` | bool | `True` | Include current task data in replay batches |
| `continual.replay_no_mask` | bool | Optional | Disable output masking for replay samples |
| `continual.replay_reverse_mask` | bool | Optional | Use reverse masking strategy for replay |

**Note**: When using replay with L2P, the authors recommend setting `config.freeze_part = []` (no freezing) for better adaptation to replayed data.

Sources: [configs/cifar100_l2p.py:63-137](), [configs/cifar100_gaussian_l2p.py:64-131](), [configs/core50_l2p.py:66-140]()

## E-Prompt Configuration

L2P uses E-Prompt (Explicit Prompting) with a learnable prompt pool. These parameters control the prompting mechanism and pool structure.

### E-Prompt Enablement

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `use_g_prompt` | bool | `False` | L2P does not use G-Prompt (general prompts) |
| `use_e_prompt` | bool | `True` | Enable E-Prompt mechanism |
| `e_prompt_layer_idx` | List[int] | `[0]` | Layer indices where E-Prompts are inserted (0-indexed) |
| `use_prefix_tune_for_e_prompt` | bool | `False` | Use prefix-tuning style E-Prompts (key/value insertion) |

L2P uses basic positional E-Prompts by default (`use_prefix_tune_for_e_prompt=False`), meaning prompts are prepended to the input sequence at specified layers. Setting `e_prompt_layer_idx=[0]` inserts prompts only at the first transformer layer.

### Prompt Pool Parameters

The `config.prompt_pool_param` sub-dictionary contains detailed configuration for the L2P prompt pool:

```mermaid
graph TB
    POOL["config.prompt_pool_param<br/>ConfigDict"]
    
    subgraph "Pool Architecture"
        SIZE["pool_size<br/>Number of prompts in pool"]
        LENGTH["length<br/>Tokens per prompt"]
        TOPK["top_k<br/>Prompts selected per input"]
    end
    
    subgraph "Selection Mechanism"
        KEY["prompt_key<br/>Enable key-based selection"]
        KEY_INIT["prompt_key_init<br/>Key initialization: uniform"]
        EMBED_KEY["embedding_key<br/>Query source: cls"]
        BATCH["batchwise_prompt<br/>Select per-batch vs per-sample"]
    end
    
    subgraph "Initialization"
        INIT["initializer<br/>Prompt initialization: uniform"]
    end
    
    subgraph "Masking Strategy"
        USE_MASK["use_prompt_mask<br/>Enable prompt masking"]
        MASK_FIRST["mask_first_epoch<br/>Mask during first epoch"]
    end
    
    subgraph "Sharing Strategy"
        SHARE_POOL["shared_prompt_pool<br/>Share pool across layers"]
        SHARE_KEY["shared_prompt_key<br/>Share keys across layers"]
    end
    
    POOL --> SIZE
    POOL --> LENGTH
    POOL --> TOPK
    POOL --> KEY
    POOL --> KEY_INIT
    POOL --> EMBED_KEY
    POOL --> BATCH
    POOL --> INIT
    POOL --> USE_MASK
    POOL --> MASK_FIRST
    POOL --> SHARE_POOL
    POOL --> SHARE_KEY
```

### Pool Architecture Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `prompt_pool` | bool | `True` | Enable prompt pooling mechanism |
| `prompt_pool_param.pool_size` | int | `10` | Number of prompts in the pool |
| `prompt_pool_param.length` | int | `10` | Number of tokens per prompt (prompt length) |
| `prompt_pool_param.top_k` | int | `4` | Number of prompts to select and prepend per input |
| `prompt_pool_param.initializer` | str | `"uniform"` | Initialization strategy for prompt embeddings |

**Dataset-Specific Defaults**:
- CIFAR-100: `pool_size=10`, `length=10`
- CORe50: `pool_size=10`, `length=5`
- 5-Datasets: `pool_size=20`, `length=10`

### Selection Mechanism Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `prompt_pool_param.prompt_key` | bool | `True` | Enable learnable keys for prompt selection |
| `prompt_pool_param.prompt_key_init` | str | `"uniform"` | Initialization strategy for prompt keys |
| `prompt_pool_param.embedding_key` | str | `"cls"` | Source for query embedding. Options: `"cls"`, `"mean"` |
| `prompt_pool_param.batchwise_prompt` | bool | `True` | Select prompts per batch (True) or per sample (False) |

The `embedding_key` parameter determines what query representation is used for prompt selection:
- `"cls"`: Use [CLS] token embedding as query
- `"mean"`: Use mean-pooled patch embeddings as query

The `batchwise_prompt` parameter controls selection granularity:
- `True`: Select one set of prompts for entire batch (memory efficient, faster)
- `False`: Select different prompts for each sample (more flexible, slower)

### Masking Strategy Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `prompt_pool_param.use_prompt_mask` | bool | `False` | Enable prompt masking to restrict prompt usage by task |
| `prompt_pool_param.mask_first_epoch` | bool | `False` | Apply masking during first training epoch |

Prompt masking can prevent prompts learned for one task from being selected for other tasks. This is typically disabled in standard L2P but can be enabled for 5-Datasets benchmark.

### Sharing Strategy Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `prompt_pool_param.shared_prompt_pool` | bool | `False` | Share prompt embeddings across transformer layers |
| `prompt_pool_param.shared_prompt_key` | bool | `False` | Share prompt keys across transformer layers |

When `shared_prompt_pool=True`, all layers use the same prompt embeddings. When `False`, each layer has its own independent prompt pool.

Sources: [configs/cifar100_l2p.py:87-112](), [configs/core50_l2p.py:89-115](), [configs/five_datasets_l2p.py:86-112]()

## Parameter Freezing Configuration

L2P freezes the pretrained ViT backbone and only trains prompt-related parameters. The `freeze_part` parameter controls which components are frozen.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `freeze_part` | List[str] | `["encoder", "embedding", "cls"]` | List of model components to freeze during training |
| `freeze_bn_stats` | bool | `False` | Freeze batch normalization statistics |

**Freezable Components**:
- `"encoder"`: Freeze all transformer encoder blocks
- `"embedding"`: Freeze patch embedding layers
- `"cls"`: Freeze classification head
- `[]` (empty list): No freezing (train all parameters)

**Standard L2P Configuration**:
- CIFAR-100: `freeze_part = ["encoder", "embedding", "cls"]`
- CORe50: `freeze_part = []` (no freezing for better domain adaptation)
- 5-Datasets: `freeze_part = ["encoder", "embedding", "cls"]`

**Note**: When using replay buffer with L2P, the authors recommend `freeze_part = []` for better adaptation to replayed samples.

The freezing is implemented in the training loop by filtering gradients based on parameter names matching the frozen components.

Sources: [configs/cifar100_l2p.py:114-116](), [configs/core50_l2p.py:117-119](), [configs/five_datasets_l2p.py:114-116]()

## Loss and Regularization Parameters

L2P includes a pull constraint loss that encourages diversity in prompt key usage.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `pull_constraint` | bool | `True` | Enable pull constraint loss on prompt keys |
| `pull_constraint_coeff` | float | `1.0` | Coefficient for pull constraint loss |
| `temperature` | float | `1` | Temperature scaling for logits |
| `norm_pre_logits` | bool | `False` | Normalize pre-logit features |
| `weight_norm` | bool | `False` | Apply weight normalization to classifier |

The pull constraint loss encourages selected prompts to have diverse key representations, preventing mode collapse where all inputs select the same prompts. The loss is computed as:

```
pull_loss = pull_constraint_coeff * pull_constraint_term
total_loss = classification_loss + pull_loss
```

**Dataset-Specific Defaults**:
- CIFAR-100: `pull_constraint_coeff = 1.0`
- CORe50: `pull_constraint_coeff = 1.0`
- 5-Datasets: `pull_constraint_coeff = 0.5`

Sources: [configs/cifar100_l2p.py:118-123](), [configs/core50_l2p.py:121-125](), [configs/five_datasets_l2p.py:118-123]()

## Utility and Debugging Parameters

These parameters control logging, visualization, and debugging features.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `prompt_histogram` | bool | `True` | Log prompt selection frequency histograms to TensorBoard |
| `prompt_mask_mode` | Optional[str] | `None` | Prompt masking mode for debugging |
| `save_prompts` | bool | `False` | Save prompt embeddings to disk for analysis |
| `predefined_key_path` | str | `""` | Path to load predefined prompt keys |
| `subsample_rate` | float | `-1` | Subsample training data. -1 to disable |
| `reverse_task` | bool | `False` | Reverse task order for debugging |
| `seed` | int | `42` | Random seed for reproducibility |
| `trial` | int | `0` | Trial number for multiple runs |

The `prompt_histogram` parameter enables visualization of which prompts are selected during training and evaluation, helping analyze whether prompts specialize to different tasks.

Sources: [configs/cifar100_l2p.py:54-128](), [configs/core50_l2p.py:56-130](), [configs/five_datasets_l2p.py:53-128]()

## Example Configurations by Benchmark

### CIFAR-100 Standard Split

Key parameters for 10-task CIFAR-100 split:

```python
config.dataset = "cifar100"
config.continual.num_tasks = 10
config.continual.num_classes_per_task = 10
config.prompt_pool_param.pool_size = 10
config.prompt_pool_param.length = 10
config.prompt_pool_param.top_k = 4
config.freeze_part = ["encoder", "embedding", "cls"]
config.reinit_optimizer = True
```

Sources: [configs/cifar100_l2p.py:21-138]()

### CIFAR-100 Gaussian Schedule

Key parameters for Gaussian overlapping class distribution:

```python
config.dataset = "cifar100"
config.gaussian_schedule = True
config.continual.num_tasks = 200  # Many overlapping tasks
config.continual.num_classes_per_task = 100  # All classes active
config.prompt_pool_param.pool_size = 10
config.reinit_optimizer = False  # Do not reinit for Gaussian
```

Sources: [configs/cifar100_gaussian_l2p.py:21-131]()

### CORe50 Domain Incremental

Key parameters for CORe50 with domain shift:

```python
config.dataset = "core50"
config.split_core50 = False  # Use domain incremental
config.continual.num_tasks = 8
config.continual.num_classes_per_task = 50  # All classes in all tasks
config.continual.train_mask = False  # No masking for domain incremental
config.prompt_pool_param.pool_size = 10
config.prompt_pool_param.length = 5  # Shorter prompts
config.freeze_part = []  # No freezing for better adaptation
config.optim = "sgd"  # SGD instead of Adam
```

Sources: [configs/core50_l2p.py:21-141]()

### 5-Datasets Benchmark

Key parameters for sequencing 5 different datasets:

```python
config.dataset = "5datasets"
config.continual.num_tasks = 5
config.continual.num_classes_per_task = 10
config.prompt_pool_param.pool_size = 20  # Larger pool
config.prompt_pool_param.length = 10
config.prompt_pool_param.use_prompt_mask = True  # Enable masking
config.prompt_pool_param.shared_prompt_pool = True  # Share across layers
config.pull_constraint_coeff = 0.5  # Lower coefficient
config.freeze_part = ["encoder", "embedding", "cls"]
```

Sources: [configs/five_datasets_l2p.py:21-138]()

## Configuration Loading and Usage

L2P configurations are loaded by `main.py` using the ml_collections library:

```python
# Command line usage
python main.py --my_config configs/cifar100_l2p.py --workdir ./output

# The get_config() function is called to load the configuration
config = get_config()
```

The configuration object is then passed to `train_continual.py` where it controls all aspects of model creation, data loading, and training. Configuration parameters can be overridden via command line flags.

Sources: [configs/cifar100_l2p.py:21-22]()

---

# Page: DualPrompt Configuration Reference

# DualPrompt Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/cifar100_dualprompt.py](configs/cifar100_dualprompt.py)
- [configs/imr_dualprompt.py](configs/imr_dualprompt.py)

</details>



## Purpose and Scope

This document provides a comprehensive reference for all configuration parameters specific to the DualPrompt method. DualPrompt uses two complementary prompting mechanisms: G-Prompt (task-invariant, shared across all tasks) and E-Prompt (task-specific, selected from a pool). 

For configuration parameters shared across all methods (optimizer settings, data augmentation, checkpoint management, etc.), see [Common Configuration Parameters](#7.3). For L2P-specific configuration without G-Prompt, see [L2P Configuration Reference](#7.1). For conceptual explanations of how DualPrompt works, see [DualPrompt](#3.2).

This reference is organized around the two configuration files in the repository:
- [configs/cifar100_dualprompt.py]() - DualPrompt on CIFAR-100 (10 tasks × 10 classes)
- [configs/imr_dualprompt.py]() - DualPrompt on ImageNet-R (10 tasks × 20 classes)

---

## Configuration Structure Overview

DualPrompt configurations extend the base continual learning configuration with prompting-specific parameters. The configuration is structured into several logical groups that control different aspects of the dual-prompting mechanism.

### Configuration Hierarchy

```mermaid
graph TB
    Config["ConfigDict<br/>(get_config)"]
    
    subgraph Model["Model Architecture"]
        ModelName["model_name<br/>'ViT-B_16'"]
        Classifier["vit_classifier<br/>'token'"]
        ClsToken["use_cls_token<br/>task_specific_cls_token"]
    end
    
    subgraph GPrompt["G-Prompt Configuration"]
        UseG["use_g_prompt<br/>True"]
        GLength["g_prompt_length<br/>5"]
        GLayer["g_prompt_layer_idx<br/>[0, 1]"]
        GPrefix["use_prefix_tune_for_g_prompt<br/>True"]
    end
    
    subgraph EPrompt["E-Prompt Configuration"]
        UseE["use_e_prompt<br/>True"]
        ELayer["e_prompt_layer_idx<br/>[2, 3, 4]"]
        EPrefix["use_prefix_tune_for_e_prompt<br/>True"]
    end
    
    subgraph PromptPool["E-Prompt Pool Parameters"]
        Pool["prompt_pool<br/>True"]
        PoolParam["prompt_pool_param<br/>ConfigDict"]
        PoolSize["pool_size"]
        Length["length"]
        TopK["top_k"]
        Keys["prompt_key<br/>embedding_key"]
        Mask["use_prompt_mask"]
    end
    
    subgraph Constraint["Pull Constraint"]
        PullEnable["pull_constraint<br/>True"]
        PullCoeff["pull_constraint_coeff<br/>1.0"]
    end
    
    subgraph Freeze["Model Freezing"]
        FreezePart["freeze_part<br/>['encoder', 'embedding', 'cls']"]
    end
    
    Config --> Model
    Config --> GPrompt
    Config --> EPrompt
    Config --> PromptPool
    Config --> Constraint
    Config --> Freeze
    
    PromptPool --> PoolSize
    PromptPool --> Length
    PromptPool --> TopK
    PromptPool --> Keys
    PromptPool --> Mask
```

**Sources:** [configs/cifar100_dualprompt.py:21-134](), [configs/imr_dualprompt.py:21-134]()

---

## G-Prompt Configuration

G-Prompt (General Prompt) is the task-invariant component of DualPrompt that provides shared knowledge across all tasks. It is implemented using prefix tuning in early transformer layers.

### G-Prompt Parameters

| Parameter | Type | Default (CIFAR-100) | Default (ImageNet-R) | Description |
|-----------|------|---------------------|----------------------|-------------|
| `use_g_prompt` | bool | `True` | `True` | Enable G-Prompt mechanism |
| `g_prompt_length` | int | `5` | `5` | Number of G-Prompt tokens per layer |
| `g_prompt_layer_idx` | list[int] | `[0, 1]` | `[0, 1]` | Transformer layers to insert G-Prompt |
| `use_prefix_tune_for_g_prompt` | bool | `True` | `True` | Use prefix tuning (vs input prepending) |

### G-Prompt Implementation Details

When `use_g_prompt=True` and `use_prefix_tune_for_g_prompt=True`, G-Prompt tokens are inserted as key-value prefixes in the specified transformer layers. This is handled by the `prefix_attention.py` module.

**Configuration Snippet:**
```python
# G-Prompt configuration
config.use_g_prompt = True
config.g_prompt_length = 5
config.g_prompt_layer_idx = [0, 1]
config.use_prefix_tune_for_g_prompt = True
```

**Layer Index Semantics:**
- `[0, 1]` means G-Prompt is inserted in the first two transformer encoder blocks
- G-Prompt provides shared, task-invariant knowledge
- Early layers (0, 1) capture general visual features applicable to all tasks

**Sources:** [configs/cifar100_dualprompt.py:89-93](), [configs/imr_dualprompt.py:89-93]()

---

## E-Prompt Configuration

E-Prompt (Expert Prompt) is the task-specific component implemented as a prompt pool with dynamic selection. It is inserted in deeper transformer layers to capture task-specific knowledge.

### E-Prompt Parameters

| Parameter | Type | Default (CIFAR-100) | Default (ImageNet-R) | Description |
|-----------|------|---------------------|----------------------|-------------|
| `use_e_prompt` | bool | `True` | `True` | Enable E-Prompt mechanism |
| `e_prompt_layer_idx` | list[int] | `[2, 3, 4]` | `[2, 3, 4]` | Transformer layers to insert E-Prompt |
| `use_prefix_tune_for_e_prompt` | bool | `True` | `True` | Use prefix tuning for E-Prompt |

### E-Prompt vs G-Prompt Layer Distribution

```mermaid
graph TB
    subgraph ViT["Vision Transformer Encoder"]
        Input["Input Patches + Position Embedding"]
        
        subgraph Early["Early Layers (General Features)"]
            Block0["Encoder Block 0<br/><b>G-Prompt</b>"]
            Block1["Encoder Block 1<br/><b>G-Prompt</b>"]
        end
        
        subgraph Deep["Deep Layers (Specific Features)"]
            Block2["Encoder Block 2<br/><b>E-Prompt</b>"]
            Block3["Encoder Block 3<br/><b>E-Prompt</b>"]
            Block4["Encoder Block 4<br/><b>E-Prompt</b>"]
        end
        
        subgraph Later["Later Layers (Frozen)"]
            Block5["Encoder Block 5"]
            Block6["Encoder Block 6"]
            BlockN["..."]
            Block11["Encoder Block 11"]
        end
        
        Output["Classification Head"]
    end
    
    Input --> Block0
    Block0 --> Block1
    Block1 --> Block2
    Block2 --> Block3
    Block3 --> Block4
    Block4 --> Block5
    Block5 --> Block6
    Block6 --> BlockN
    BlockN --> Block11
    Block11 --> Output
```

**Configuration Snippet:**
```python
# E-Prompt configuration
config.use_e_prompt = True
config.e_prompt_layer_idx = [2, 3, 4]
config.use_prefix_tune_for_e_prompt = True
```

**Layer Index Semantics:**
- `[2, 3, 4]` means E-Prompt is inserted in transformer blocks 2, 3, and 4
- Deeper layers (2-4) capture task-specific features
- Non-overlapping with G-Prompt layers ensures complementary functionality

**Sources:** [configs/cifar100_dualprompt.py:95-98](), [configs/imr_dualprompt.py:95-98]()

---

## Prompt Pool Parameters

The E-Prompt mechanism uses a prompt pool with key-based selection, similar to L2P. The pool is configured through the `prompt_pool_param` sub-configuration.

### Prompt Pool Core Parameters

| Parameter | Type | CIFAR-100 | ImageNet-R | Description |
|-----------|------|-----------|------------|-------------|
| `prompt_pool` | bool | `True` | `True` | Enable prompt pooling |
| `pool_size` | int | `10` | `10` | Number of prompts in the pool |
| `length` | int | `5` | `20` | Length of each E-Prompt |
| `top_k` | int | `1` | `1` | Number of prompts to select per sample |
| `initializer` | str | `"uniform"` | `"uniform"` | Prompt parameter initialization |

**Key Differences Between Datasets:**
- **ImageNet-R uses longer E-Prompts** (`length=20`) compared to CIFAR-100 (`length=5`)
- This reflects ImageNet-R's higher complexity (200 classes vs 100)
- Pool size remains constant at 10 prompts for both datasets

### Prompt Selection Parameters

| Parameter | Type | CIFAR-100 | ImageNet-R | Description |
|-----------|------|-----------|------------|-------------|
| `prompt_key` | bool | `True` | `True` | Use keys for prompt selection |
| `prompt_key_init` | str | `"uniform"` | `"uniform"` | Key initialization method |
| `embedding_key` | str | `"cls"` | `"cls"` | Which embedding to use for matching |
| `batchwise_prompt` | bool | `True` | `False` | Select same prompts for entire batch |

**Critical Configuration Difference:**
```python
# CIFAR-100: Batchwise selection
config.prompt_pool_param.batchwise_prompt = True

# ImageNet-R: Sample-wise selection
config.prompt_pool_param.batchwise_prompt = False
```

The `batchwise_prompt` difference is significant:
- **CIFAR-100 (`True`)**: All samples in a batch use the same selected prompts
- **ImageNet-R (`False`)**: Each sample independently selects its own prompts

### Prompt Masking Parameters

| Parameter | Type | Value | Description |
|-----------|------|-------|-------------|
| `use_prompt_mask` | bool | `True` | Enable prompt masking during training |
| `mask_first_epoch` | bool | `False` | Whether to apply masking in first epoch |
| `shared_prompt_pool` | bool | `True` | Share prompt pool across tasks |
| `shared_prompt_key` | bool | `False` | Share prompt keys across tasks |

**Prompt Masking Mechanism:**
- When `use_prompt_mask=True`, prompts are masked to prevent interference
- `mask_first_epoch=False` means masking starts from the second epoch
- `shared_prompt_pool=True` but `shared_prompt_key=False` allows tasks to learn different selection patterns while sharing the prompt parameters

### Complete Prompt Pool Configuration

```mermaid
graph TB
    PromptPool["prompt_pool_param<br/>ConfigDict"]
    
    subgraph Pool["Pool Architecture"]
        PoolSize["pool_size: 10<br/>(number of prompts)"]
        Length["length: 5 or 20<br/>(tokens per prompt)"]
        Init["initializer: 'uniform'"]
    end
    
    subgraph Selection["Selection Mechanism"]
        TopK["top_k: 1<br/>(prompts per sample)"]
        PromptKey["prompt_key: True"]
        EmbedKey["embedding_key: 'cls'"]
        KeyInit["prompt_key_init: 'uniform'"]
        Batchwise["batchwise_prompt:<br/>True (CIFAR) / False (IMR)"]
    end
    
    subgraph Masking["Masking & Sharing"]
        UseMask["use_prompt_mask: True"]
        MaskFirst["mask_first_epoch: False"]
        SharedPool["shared_prompt_pool: True"]
        SharedKey["shared_prompt_key: False"]
    end
    
    PromptPool --> Pool
    PromptPool --> Selection
    PromptPool --> Masking
```

**Configuration Snippet:**
```python
config.prompt_pool = True
config.prompt_pool_param = ml_collections.ConfigDict()
config.prompt_pool_param.pool_size = 10
config.prompt_pool_param.length = 5  # or 20 for ImageNet-R
config.prompt_pool_param.top_k = 1
config.prompt_pool_param.initializer = "uniform"
config.prompt_pool_param.prompt_key = True
config.prompt_pool_param.use_prompt_mask = True
config.prompt_pool_param.mask_first_epoch = False
config.prompt_pool_param.shared_prompt_pool = True
config.prompt_pool_param.shared_prompt_key = False
config.prompt_pool_param.batchwise_prompt = True  # False for ImageNet-R
config.prompt_pool_param.prompt_key_init = "uniform"
config.prompt_pool_param.embedding_key = "cls"
```

**Sources:** [configs/cifar100_dualprompt.py:100-116](), [configs/imr_dualprompt.py:100-116]()

---

## Pull Constraint Configuration

The pull constraint is a regularization loss that encourages the model to consistently select appropriate prompts by pulling the query embedding closer to the selected prompt keys.

### Pull Constraint Parameters

| Parameter | Type | Value | Description |
|-----------|------|-------|-------------|
| `pull_constraint` | bool | `True` | Enable pull constraint loss |
| `pull_constraint_coeff` | float | `1.0` | Coefficient for pull constraint loss |

### Pull Constraint Mechanism

```mermaid
graph LR
    subgraph Forward["Forward Pass"]
        Query["Query<br/>(cls token embedding)"]
        Keys["Prompt Keys<br/>(pool_size × embed_dim)"]
        Similarity["Cosine Similarity"]
        Selection["Top-K Selection"]
        SelectedPrompt["Selected Prompt(s)"]
    end
    
    subgraph Loss["Loss Computation"]
        TaskLoss["Task Classification Loss"]
        PullLoss["Pull Constraint Loss"]
        TotalLoss["Total Loss"]
    end
    
    Query --> Similarity
    Keys --> Similarity
    Similarity --> Selection
    Selection --> SelectedPrompt
    
    TaskLoss --> TotalLoss
    PullLoss --> TotalLoss
    
    Query -.->|"Minimize distance"| PullLoss
    Selection -.->|"Selected key"| PullLoss
```

**Loss Formulation:**
```
Total Loss = Classification Loss + pull_constraint_coeff × Pull Constraint Loss

where Pull Constraint Loss encourages:
- Query embedding to be close to selected prompt key
- Consistent prompt selection for similar inputs
```

**Configuration Snippet:**
```python
config.pull_constraint = True
config.pull_constraint_coeff = 1.0
```

**Sources:** [configs/cifar100_dualprompt.py:124-126](), [configs/imr_dualprompt.py:124-126]()

---

## Model Freezing Configuration

DualPrompt freezes most of the pre-trained ViT model and only trains the prompt parameters. This is critical for preventing catastrophic forgetting.

### Freeze Parameters

| Parameter | Type | Value | Description |
|-----------|------|-------|-------------|
| `freeze_part` | list[str] | `["encoder", "embedding", "cls"]` | Model components to freeze |
| `freeze_bn_stats` | bool | `False` | Freeze batch normalization statistics |

### Frozen vs Trainable Components

```mermaid
graph TB
    subgraph Frozen["Frozen Components<br/>(Pre-trained, Not Updated)"]
        Embedding["Patch Embedding<br/>freeze_part: 'embedding'"]
        PosEmbed["Position Embedding"]
        Encoder["Transformer Encoder<br/>freeze_part: 'encoder'"]
        ClsHead["Classification Head<br/>freeze_part: 'cls'"]
    end
    
    subgraph Trainable["Trainable Components<br/>(Updated During Training)"]
        GPromptParams["G-Prompt Parameters<br/>(layers 0, 1)"]
        EPromptPool["E-Prompt Pool<br/>(layers 2, 3, 4)"]
        EPromptKeys["E-Prompt Keys<br/>(for selection)"]
    end
    
    subgraph Training["Training Process"]
        Forward["Forward Pass"]
        Loss["Loss Computation"]
        Backward["Backward Pass"]
        Update["Parameter Update"]
    end
    
    Frozen -.->|"No gradients"| Backward
    Trainable -->|"Compute gradients"| Backward
    Backward --> Update
    Update -->|"Update only"| Trainable
```

**Freezing Rationale:**
- **Encoder frozen**: Preserves pre-trained visual representations
- **Embedding frozen**: Keeps stable input processing
- **Classification head frozen**: Prevents overfitting to recent tasks
- **Only prompts trainable**: Minimizes forgetting while adapting to new tasks

**Configuration Snippet:**
```python
config.freeze_part = ["encoder", "embedding", "cls"]
config.freeze_bn_stats = False
```

**Sources:** [configs/cifar100_dualprompt.py:118-120](), [configs/imr_dualprompt.py:118-120]()

---

## Prompt Utilities Configuration

Additional configuration options for prompt monitoring and debugging.

### Utility Parameters

| Parameter | Type | Value | Description |
|-----------|------|-------|-------------|
| `prompt_histogram` | bool | `True` | Track prompt selection frequency |
| `prompt_mask_mode` | str | `None` | Special masking mode (if any) |
| `save_prompts` | bool | `False` | Save prompt parameters to disk |
| `predefined_key_path` | str | `""` | Path to predefined prompt keys |

**Prompt Histogram Usage:**
- When `prompt_histogram=True`, the system tracks which prompts are selected most frequently
- Useful for analyzing prompt utilization and detecting if certain prompts dominate
- Logged to TensorBoard for visualization

**Configuration Snippet:**
```python
config.prompt_histogram = True
config.prompt_mask_mode = None
config.save_prompts = False
config.predefined_key_path = ""
```

**Sources:** [configs/cifar100_dualprompt.py:128-131](), [configs/imr_dualprompt.py:128-131]()

---

## Configuration Mapping to Code

This diagram shows how configuration parameters flow into the model architecture and training components.

```mermaid
graph TB
    subgraph Config["Configuration Files"]
        C100["configs/cifar100_dualprompt.py<br/>get_config()"]
        IMR["configs/imr_dualprompt.py<br/>get_config()"]
    end
    
    subgraph MainEntry["main.py"]
        LoadConfig["Load Config"]
        CreateModel["create_model(config)"]
    end
    
    subgraph VitModule["models/vit.py"]
        VitClass["VisionTransformer"]
        GPromptInit["Initialize G-Prompt<br/>(if use_g_prompt)"]
        PromptModule["Prompt module<br/>(if use_e_prompt)"]
    end
    
    subgraph PromptModule["models/prompt.py"]
        PromptClass["Prompt class"]
        PoolInit["Initialize pool<br/>(pool_size × length)"]
        KeyInit["Initialize keys<br/>(pool_size × key_dim)"]
    end
    
    subgraph PrefixAttn["models/prefix_attention.py"]
        PrefixClass["MultiHeadDotProductAttention<br/>with prefix support"]
    end
    
    subgraph TrainModule["train_continual.py"]
        TrainLoop["train_and_evaluate"]
        FreezeLogic["Apply freeze_part"]
        PullLoss["Compute pull_constraint"]
    end
    
    C100 --> LoadConfig
    IMR --> LoadConfig
    LoadConfig --> CreateModel
    
    CreateModel --> VitClass
    
    VitClass -->|"config.use_g_prompt<br/>config.g_prompt_length<br/>config.g_prompt_layer_idx"| GPromptInit
    VitClass -->|"config.use_e_prompt<br/>config.e_prompt_layer_idx"| PromptModule
    
    GPromptInit -->|"config.use_prefix_tune_for_g_prompt"| PrefixClass
    
    PromptModule --> PromptClass
    PromptClass -->|"config.prompt_pool_param"| PoolInit
    PromptClass -->|"config.prompt_pool_param.prompt_key"| KeyInit
    
    CreateModel --> TrainLoop
    TrainLoop -->|"config.freeze_part"| FreezeLogic
    TrainLoop -->|"config.pull_constraint"| PullLoss
```

**Sources:** [configs/cifar100_dualprompt.py](), [configs/imr_dualprompt.py]()

---

## Dataset-Specific Configuration Comparison

Key differences between CIFAR-100 and ImageNet-R configurations:

### Training Hyperparameters

| Parameter | CIFAR-100 | ImageNet-R | Rationale |
|-----------|-----------|------------|-----------|
| `learning_rate` | `0.03` | `0.005` | ImageNet-R requires lower LR for stability |
| `num_epochs` | `5` | `50` | ImageNet-R needs more training per task |
| `eval_per_epochs` | Not set | `10` | Periodic evaluation for longer training |
| `continual.num_classes_per_task` | `10` | `20` | ImageNet-R has 200 classes total |

### Prompting Parameters

| Parameter | CIFAR-100 | ImageNet-R | Rationale |
|-----------|-----------|------------|-----------|
| `prompt_pool_param.length` | `5` | `20` | Longer prompts for more complex dataset |
| `prompt_pool_param.batchwise_prompt` | `True` | `False` | Sample-wise selection for diverse ImageNet-R |

### Complete Configuration Comparison Table

```mermaid
graph TB
    subgraph CIFAR100["CIFAR-100 DualPrompt"]
        C_LR["learning_rate: 0.03"]
        C_Epochs["num_epochs: 5"]
        C_Classes["classes_per_task: 10"]
        C_ELength["e_prompt length: 5"]
        C_Batch["batchwise_prompt: True"]
    end
    
    subgraph IMR["ImageNet-R DualPrompt"]
        I_LR["learning_rate: 0.005"]
        I_Epochs["num_epochs: 50"]
        I_Classes["classes_per_task: 20"]
        I_ELength["e_prompt length: 20"]
        I_Batch["batchwise_prompt: False"]
    end
    
    subgraph Common["Common Settings"]
        G_Length["g_prompt_length: 5"]
        G_Layers["g_prompt_layer_idx: [0, 1]"]
        E_Layers["e_prompt_layer_idx: [2, 3, 4]"]
        PoolSize["pool_size: 10"]
        TopK["top_k: 1"]
        Freeze["freeze_part: ['encoder', 'embedding', 'cls']"]
    end
    
    CIFAR100 -.->|"Shares"| Common
    IMR -.->|"Shares"| Common
```

**Sources:** [configs/cifar100_dualprompt.py:38-67](), [configs/imr_dualprompt.py:38-67](), [configs/cifar100_dualprompt.py:100-113](), [configs/imr_dualprompt.py:100-113]()

---

## Configuration File Structure

Both DualPrompt configuration files follow the same structure:

```python
def get_config():
    """Return config files for DualPrompt."""
    config = ml_collections.ConfigDict()
    
    # Model architecture
    config.model_name = "ViT-B_16"
    config.vit_classifier = "token"
    config.use_cls_token = True
    
    # Dataset-specific parameters
    config.dataset = "cifar100"  # or "imagenet_r"
    config.per_device_batch_size = 24
    
    # Training parameters
    config.learning_rate = 0.03  # or 0.005 for ImageNet-R
    config.num_epochs = 5  # or 50 for ImageNet-R
    
    # G-Prompt configuration
    config.use_g_prompt = True
    config.g_prompt_length = 5
    config.g_prompt_layer_idx = [0, 1]
    config.use_prefix_tune_for_g_prompt = True
    
    # E-Prompt configuration
    config.use_e_prompt = True
    config.e_prompt_layer_idx = [2, 3, 4]
    config.use_prefix_tune_for_e_prompt = True
    
    # E-Prompt pool parameters
    config.prompt_pool = True
    config.prompt_pool_param = ml_collections.ConfigDict()
    config.prompt_pool_param.pool_size = 10
    config.prompt_pool_param.length = 5  # or 20 for ImageNet-R
    config.prompt_pool_param.top_k = 1
    # ... additional pool parameters ...
    
    # Pull constraint
    config.pull_constraint = True
    config.pull_constraint_coeff = 1.0
    
    # Model freezing
    config.freeze_part = ["encoder", "embedding", "cls"]
    
    return config
```

**Sources:** [configs/cifar100_dualprompt.py:21-134](), [configs/imr_dualprompt.py:21-134]()

---

## Summary of Critical DualPrompt Parameters

The most important parameters that distinguish DualPrompt from L2P:

1. **`use_g_prompt=True`**: Enables the task-invariant prompting mechanism
2. **`g_prompt_layer_idx=[0, 1]`**: Inserts G-Prompt in early layers
3. **`e_prompt_layer_idx=[2, 3, 4]`**: Inserts E-Prompt in deeper layers
4. **`use_prefix_tune_for_g_prompt=True`**: Uses prefix tuning for G-Prompt
5. **`use_prefix_tune_for_e_prompt=True`**: Uses prefix tuning for E-Prompt
6. **`pull_constraint=True`**: Enables consistent prompt selection

These parameters work together to create the dual-prompting architecture where:
- **G-Prompt** (layers 0-1) learns shared, task-invariant features
- **E-Prompt** (layers 2-4) learns task-specific features via pool selection
- Both use prefix tuning for efficient parameter usage
- Pull constraint ensures stable prompt selection

For running DualPrompt experiments, see [Quick Start](#2.2). For understanding the theoretical foundation, see [DualPrompt](#3.2).

**Sources:** [configs/cifar100_dualprompt.py:89-126](), [configs/imr_dualprompt.py:89-126]()

---

# Page: Common Configuration Parameters

# Common Configuration Parameters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/cifar100_l2p.py](configs/cifar100_l2p.py)
- [configs/imr_dualprompt.py](configs/imr_dualprompt.py)
- [train_continual.py](train_continual.py)

</details>



## Purpose and Scope

This page documents configuration parameters that are common across all experiments in the L2P/DualPrompt repository, including L2P, DualPrompt, and baseline methods. These parameters control fundamental aspects such as model selection, optimizer settings, training schedules, data preprocessing, evaluation, and checkpoint management.

For method-specific parameters related to prompt mechanisms, see:
- [L2P Configuration Reference](#7.1) for L2P-specific prompt pool parameters
- [DualPrompt Configuration Reference](#7.2) for G-Prompt and E-Prompt settings

All configuration files implement a `get_config()` function that returns a `ml_collections.ConfigDict` object consumed by [main.py]() and [train_continual.py]().

Sources: [configs/cifar100_l2p.py:21-138](), [configs/imr_dualprompt.py:21-134](), [train_continual.py:923-1004]()

---

## Configuration Flow

The following diagram shows how configuration parameters flow through the system from definition to consumption:

```mermaid
graph TD
    subgraph "Configuration Files"
        L2P["configs/cifar100_l2p.py<br/>get_config()"]
        DUAL["configs/imr_dualprompt.py<br/>get_config()"]
        OTHER["configs/*.py<br/>Other experiment configs"]
    end
    
    subgraph "Core Execution"
        MAIN["main.py<br/>Loads config via --my_config"]
        CONFIG_OBJ["ml_collections.ConfigDict<br/>config object"]
    end
    
    subgraph "Training Components"
        TRAIN_EVAL["train_continual.py<br/>train_and_evaluate()"]
        CREATE_OPT["create_optimizer()<br/>Lines 57-104"]
        CREATE_STATE["create_train_state()<br/>Lines 107-146"]
        TRAIN_STEP["train_step()<br/>Lines 166-335"]
        TRAIN_PER_TASK["train_and_evaluate_per_task()<br/>Lines 498-870"]
    end
    
    subgraph "Data Pipeline"
        INPUT["input_pipeline.py<br/>create_datasets()"]
    end
    
    subgraph "Model Creation"
        VIT["vit.py<br/>create_model()"]
    end
    
    L2P --> MAIN
    DUAL --> MAIN
    OTHER --> MAIN
    MAIN --> CONFIG_OBJ
    CONFIG_OBJ --> TRAIN_EVAL
    
    TRAIN_EVAL --> CREATE_STATE
    TRAIN_EVAL --> INPUT
    
    CREATE_STATE --> CREATE_OPT
    CREATE_STATE --> VIT
    
    TRAIN_EVAL --> TRAIN_PER_TASK
    TRAIN_PER_TASK --> TRAIN_STEP
```

**Configuration Flow Diagram**: This diagram traces how configuration files provide parameters through `get_config()` to `main.py`, which passes the `ConfigDict` to `train_continual.py`. The training module uses config parameters in multiple functions: `create_optimizer()` for optimizer setup, `create_train_state()` for model initialization, `train_and_evaluate_per_task()` for task-level training control, and `train_step()` for step-level operations.

Sources: [train_continual.py:57-146](), [train_continual.py:498-870]()

---

## Parameter Categories and Code Usage

The following table maps parameter categories to their primary usage locations in the codebase:

| Category | Parameters | Primary Usage Location | Line References |
|----------|-----------|----------------------|-----------------|
| Model Selection | `model_name`, `init_checkpoint`, `model_config` | `create_train_state()` | [train_continual.py:122-146]() |
| Optimizer | `optim`, `learning_rate`, `weight_decay`, `sgd_momentum` | `create_optimizer()` | [train_continual.py:57-104]() |
| Training Schedule | `num_epochs`, `learning_rate_schedule`, `warmup_epochs` | `train_and_evaluate_per_task()` | [train_continual.py:593-648]() |
| Batch Processing | `per_device_batch_size`, `shuffle_buffer_size` | `input_pipeline.py`, training loop | [train_continual.py:594]() |
| Continual Learning | `continual.*` | Task loop, masking logic | [train_continual.py:271-283]() |
| Evaluation | `num_eval_steps`, `eval_every_steps`, `eval_last_only` | Evaluation scheduling | [train_continual.py:608-812]() |
| Checkpointing | `save_last_ckpt_only`, `checkpoint_every_steps` | Checkpoint saving | [train_continual.py:651-865]() |
| Freezing | `freeze_part`, `freeze_bn_stats`, `reinit_optimizer` | Parameter updates | [train_continual.py:88-103](), [train_continual.py:314-323]() |
| Reproducibility | `seed`, `trial` | RNG initialization | [train_continual.py:936]() |

Sources: [train_continual.py:57-870]()

---

## Model Configuration

These parameters control model architecture selection and initialization.

### `model_name`
**Type**: `str`  
**Default**: `"ViT-B_16"`  
**Description**: Specifies the model architecture. Supports Vision Transformer variants (`"ViT-B_16"`, `"ViT-B_32"`, `"ViT-L_16"`, etc.) and ResNet models (`"resnet18"`, `"resnet50"`).

**Usage**: [train_continual.py:122-128]()
```python
if config.model_name.startswith("resnet"):
    model_cls = resnet_v1.create_model(config.model_name, config)
elif config.model_name.startswith("ViT"):
    model_cls, model_config = vit.create_model(config.model_name, config)
```

### `init_checkpoint`
**Type**: `str` (FieldReference)  
**Default**: `None`  
**Description**: Path to pretrained checkpoint file (e.g., `"ViT-B_16.npz"`). When provided, loads pretrained weights for the Vision Transformer backbone.

**Usage**: [train_continual.py:948-950]()
```python
if config.get("init_checkpoint"):
    state = utils.load_and_custom_init_checkpoint(
        config=config, init_state=state)
```

### `model_config`
**Type**: `dict` or `None`  
**Default**: `None`  
**Description**: Model-specific configuration dict populated automatically after model creation. Contains architecture details like hidden size, number of layers, attention heads, etc.

### `input_size`
**Type**: `int`  
**Default**: `224`  
**Description**: Input image size after resizing. Standard ImageNet size is 224×224 pixels.

### `resize_size`
**Type**: `int`  
**Default**: `256`  
**Description**: Image size before center cropping to `input_size`. The resize-then-crop strategy provides data augmentation during training.

Sources: [configs/cifar100_l2p.py:24-61](), [configs/imr_dualprompt.py:24-62](), [train_continual.py:122-146]()

---

## Optimizer Configuration

These parameters control the optimization algorithm and learning rate schedule.

```mermaid
graph TD
    subgraph "Optimizer Parameters"
        OPTIM["config.optim"]
        LR["config.learning_rate"]
        WD["config.weight_decay"]
        MOMENTUM["config.sgd_momentum"]
        SCHEDULE["config.learning_rate_schedule"]
    end
    
    subgraph "create_optimizer()"
        CHECK_OPTIM["Check optimizer type<br/>Lines 67-83"]
        ADAM["flax.optim.Adam<br/>weight_decay parameter"]
        SGD["flax.optim.Momentum<br/>beta parameter"]
        MULTI["MultiOptimizer<br/>for freeze_part"]
    end
    
    subgraph "train_step()"
        LR_FN["learning_rate_fn(step)<br/>Computes current LR"]
        APPLY_GRAD["optimizer.apply_gradient()<br/>Updates parameters"]
    end
    
    OPTIM --> CHECK_OPTIM
    WD --> ADAM
    MOMENTUM --> SGD
    CHECK_OPTIM --> ADAM
    CHECK_OPTIM --> SGD
    CHECK_OPTIM --> MULTI
    
    ADAM --> APPLY_GRAD
    SGD --> APPLY_GRAD
    MULTI --> APPLY_GRAD
    
    SCHEDULE --> LR_FN
    LR --> LR_FN
    LR_FN --> APPLY_GRAD
```

**Optimizer Creation Flow**: This diagram shows how optimizer parameters flow through `create_optimizer()` and `train_step()`. The optimizer type determines whether Adam or SGD is used, weight decay is applied (if not disabled), and the learning rate function computes step-specific learning rates based on the schedule.

Sources: [train_continual.py:57-104](), [train_continual.py:222-326]()

### `optim`
**Type**: `str`  
**Default**: `"adam"` (L2P), `"adam"` (DualPrompt)  
**Options**: `"adam"`, `"adamw"`, `"sgd"`  
**Description**: Optimizer algorithm. Adam is recommended for prompt-based methods. SGD may be used if unfreezing the backbone.

**Usage**: [train_continual.py:67-83]()

### `learning_rate`
**Type**: `float`  
**Default**: `0.03` (L2P on CIFAR-100), `0.005` (DualPrompt on ImageNet-R)  
**Description**: Base learning rate for batch size 256. Automatically scaled based on actual batch size: `base_learning_rate = config.learning_rate * global_batch_size / 256.0`

**Usage**: [train_continual.py:638-639]()

### `weight_decay`
**Type**: `float`  
**Default**: `0`  
**Description**: L2 regularization coefficient applied to model parameters. Set to 0 for prompt-based methods to avoid penalizing prompts.

**Usage**: [train_continual.py:79](), [train_continual.py:287-292]()

### `sgd_momentum`
**Type**: `float`  
**Default**: `0.9`  
**Description**: Momentum coefficient for SGD optimizer. Only used when `optim="sgd"`.

**Usage**: [train_continual.py:81](), [train_continual.py:99]()

### `grad_clip_max_norm`
**Type**: `float` or `None`  
**Default**: `1.0`  
**Description**: Maximum gradient norm for gradient clipping. Prevents gradient explosions during training.

**Usage**: [train_continual.py:311-313]()
```python
if grad_clip_max_norm:
    g_factor = jnp.minimum(1.0, grad_clip_max_norm / (l2_g + 1e-6))
    grad = jax.tree_map(lambda p: g_factor * p, grad)
```

### `learning_rate_schedule`
**Type**: `str`  
**Default**: `"constant"`  
**Options**: `"constant"`, `"cosine"`, `"linear"`, `"exponential"`  
**Description**: Learning rate decay schedule type. Most continual learning experiments use constant learning rate.

**Usage**: [train_continual.py:640-648]()

### `warmup_epochs`
**Type**: `int`  
**Default**: `0`  
**Description**: Number of warmup epochs with linearly increasing learning rate. Set to 0 to disable warmup.

Sources: [configs/cifar100_l2p.py:38-44](), [configs/imr_dualprompt.py:38-44](), [train_continual.py:57-104]()

---

## Training Schedule Configuration

These parameters control the training duration and loop behavior.

### `num_epochs`
**Type**: `int`  
**Default**: `5` (L2P), `50` (DualPrompt)  
**Description**: Number of training epochs per task. DualPrompt typically requires more epochs due to its more complex prompting mechanism.

**Usage**: [train_continual.py:604-607]()
```python
num_train_steps = int(
    class_stats_list[task_id][0] * config.num_epochs) // global_batch_size
steps_per_epoch = num_train_steps // config.num_epochs
```

### `per_device_batch_size`
**Type**: `int`  
**Default**: `16` (L2P), `24` (DualPrompt)  
**Description**: Batch size per device (GPU/TPU). Total batch size is `per_device_batch_size * num_devices`.

**Usage**: [train_continual.py:594]()
```python
global_batch_size = config.per_device_batch_size * jax.device_count()
```

### `shuffle_buffer_size`
**Type**: `int`  
**Default**: `10000`  
**Description**: Size of the shuffle buffer in the data pipeline. Larger values provide better randomization but use more memory.

### `log_loss_every_steps`
**Type**: `int`  
**Default**: `3`  
**Description**: Frequency (in steps) for logging training loss to console.

### `eval_every_steps`
**Type**: `int`  
**Default**: `-1`  
**Description**: Frequency (in steps) for running evaluation. When set to `-1`, uses `eval_per_epochs` instead.

### `eval_per_epochs`
**Type**: `int`  
**Default**: Not set in L2P, `10` in DualPrompt  
**Description**: Frequency (in epochs) for running evaluation. Only used when `eval_every_steps=-1`.

**Usage**: [train_continual.py:608-614]()

Sources: [configs/cifar100_l2p.py:25-51](), [configs/imr_dualprompt.py:25-52](), [train_continual.py:594-614]()

---

## Continual Learning Configuration

The `continual` sub-dictionary contains parameters specific to continual learning scenarios.

```mermaid
graph LR
    subgraph "config.continual"
        NUM_TASKS["num_tasks<br/>Number of sequential tasks"]
        NUM_CLASSES["num_classes_per_task<br/>Classes per task"]
        TRAIN_MASK["train_mask<br/>Mask non-current classes"]
        EVAL_TASK_INC["eval_task_inc<br/>Task-incremental eval"]
        RAND_SEED["rand_seed<br/>Task order randomization"]
    end
    
    subgraph "Task Loop"
        TASK_RANGE["range(num_tasks)<br/>Line 987"]
        TASK_FUNC["train_and_evaluate_per_task()<br/>For each task"]
    end
    
    subgraph "Training Logic"
        MASK_LOGIC["Class masking in loss<br/>Lines 271-283"]
        LOGIT_MASK["Set non-current logits to -inf"]
    end
    
    subgraph "Evaluation Logic"
        EVAL_MASK["Task-incremental masking<br/>Lines 393-397"]
        ACC_MATRIX["Accuracy matrix tracking<br/>Lines 846-857"]
    end
    
    NUM_TASKS --> TASK_RANGE
    TASK_RANGE --> TASK_FUNC
    
    NUM_CLASSES --> MASK_LOGIC
    TRAIN_MASK --> MASK_LOGIC
    MASK_LOGIC --> LOGIT_MASK
    
    EVAL_TASK_INC --> EVAL_MASK
    NUM_TASKS --> ACC_MATRIX
```

**Continual Learning Configuration Flow**: This diagram shows how continual learning parameters control the task loop, class masking during training, and evaluation modes. The `num_tasks` parameter drives the main task loop, while `train_mask` and `eval_task_inc` control whether to mask non-current classes during training and evaluation respectively.

Sources: [train_continual.py:271-283](), [train_continual.py:393-397](), [train_continual.py:987-1003]()

### `continual.num_tasks`
**Type**: `int`  
**Default**: `10`  
**Description**: Number of sequential tasks in the continual learning benchmark. Standard benchmarks use 10 tasks (e.g., Split CIFAR-100, Split ImageNet-R).

**Usage**: [train_continual.py:987]()

### `continual.num_classes_per_task`
**Type**: `int`  
**Default**: `10` (CIFAR-100), `20` (ImageNet-R)  
**Description**: Number of classes introduced per task. For CIFAR-100 with 10 tasks: 10 classes/task × 10 tasks = 100 classes total.

### `continual.train_mask`
**Type**: `bool`  
**Default**: `True`  
**Description**: Whether to mask out logits of non-current classes during training. Prevents the model from making predictions on classes not yet seen.

**Usage**: [train_continual.py:272-283]()
```python
if train_mask:
    not_mask = np.setdiff1d(np.arange(num_total_class), class_mask)
    # ... mask logic ...
    logits = logits.at[..., not_mask].set(-jnp.inf)
```

### `continual.eval_task_inc`
**Type**: `bool`  
**Default**: `False`  
**Description**: Evaluation mode. `False` = class-incremental (predict among all seen classes), `True` = task-incremental (predict among current task's classes only).

**Usage**: [train_continual.py:393-397]()

### `continual.rand_seed`
**Type**: `int`  
**Default**: `-1`  
**Description**: Random seed for task ordering. When `-1`, uses default sequential ordering. Otherwise, randomizes task sequence.

### `continual.num_train_steps_per_task`
**Type**: `int`  
**Default**: `-1`  
**Description**: Fixed number of training steps per task. When `-1`, automatically computed based on dataset size and `num_epochs`.

**Usage**: [train_continual.py:595-607]()

Sources: [configs/cifar100_l2p.py:64-71](), [configs/imr_dualprompt.py:65-72](), [train_continual.py:271-283]()

---

## Data Pipeline Configuration

These parameters control dataset selection and preprocessing.

### `dataset`
**Type**: `str`  
**Default**: `"cifar100"` (L2P), `"imagenet_r"` (DualPrompt)  
**Options**: `"cifar100"`, `"imagenet_r"`, `"core50"`, `"5datasets"`  
**Description**: Dataset name for the continual learning benchmark.

**Usage**: [train_continual.py:876-920]()
```python
if config.dataset == "5datasets":
    rng, train_ds_list, eval_ds_list, class_stats_list, class_mask_list = input_pipeline.create_5datasets(config, rng)
elif config.dataset == "core50":
    # ...
```

### `norm_01`
**Type**: `bool`  
**Default**: `True`  
**Description**: Whether to normalize input images to [0, 1] range. Standard preprocessing for Vision Transformers pretrained on ImageNet.

### `subsample_rate`
**Type**: `float`  
**Default**: `-1`  
**Description**: Dataset subsampling rate. When `-1`, uses full dataset. Values between 0 and 1 subsample the dataset (e.g., `0.5` uses 50% of data).

### `gaussian_schedule`
**Type**: `bool`  
**Default**: `False`  
**Description**: Whether to use Gaussian scheduling for CIFAR-100, where class distributions overlap across tasks rather than being disjoint.

### `gaussian_mode`
**Type**: `str`  
**Default**: `""`  
**Description**: Mode for Gaussian schedule when `gaussian_schedule=True`. Used for creating overlapping class distributions.

Sources: [configs/cifar100_l2p.py:27-30](), [configs/cifar100_l2p.py:57-58](), [configs/cifar100_l2p.py:78-79](), [configs/cifar100_l2p.py:119]()

---

## Evaluation Configuration

These parameters control evaluation frequency and behavior.

### `num_eval_steps`
**Type**: `int`  
**Default**: `-1`  
**Description**: Number of evaluation batches to process. When `-1`, evaluates on the entire evaluation dataset.

**Usage**: [train_continual.py:486-487]()
```python
if num_eval_steps > 0 and step + 1 == num_eval_steps:
    break
```

### `eval_last_only`
**Type**: `bool`  
**Default**: `False`  
**Description**: Whether to evaluate only after the last task. When `True`, skips evaluation for intermediate tasks to save time.

**Usage**: [train_continual.py:811-812]()

### `eval_pad_last_batch`
**Type**: `bool`  
**Default**: `False`  
**Description**: Whether to pad the last evaluation batch to match `per_device_batch_size`. Set to `False` to avoid inflating metrics with padding.

### `offline_eval`
**Type**: `bool`  
**Default**: `False`  
**Description**: Reserved for offline evaluation mode. Currently not actively used in the codebase.

### `recreate_eval`
**Type**: `bool`  
**Default**: `False`  
**Description**: Whether to recreate evaluation datasets for each task. Typically `False` to reuse cached datasets.

Sources: [configs/cifar100_l2p.py:32-36](), [configs/cifar100_l2p.py:46-49](), [train_continual.py:811-827]()

---

## Checkpoint Configuration

These parameters control model checkpoint saving and loading.

### `save_last_ckpt_only`
**Type**: `bool`  
**Default**: `True`  
**Description**: Whether to save checkpoints only for the last task. Saves disk space by not storing intermediate task checkpoints.

**Usage**: [train_continual.py:653-657]()
```python
if (not config.save_last_ckpt_only) or (
    config.save_last_ckpt_only and
    (task_id == (config.continual.num_tasks - 1))):
    ckpt = checkpoint.MultihostCheckpoint(checkpoint_dir, max_to_keep=2)
```

### `checkpoint_every_steps`
**Type**: `int`  
**Default**: `5000`  
**Description**: Frequency (in steps) for saving checkpoints during training.

**Usage**: [train_continual.py:862-865]()
```python
if (step % config.checkpoint_every_steps) == 0 or is_last_step:
    with report_progress.timed("checkpoint"):
        ckpt.save(flax_utils.unreplicate(state))
```

Sources: [configs/cifar100_l2p.py:36](), [configs/cifar100_l2p.py:50](), [train_continual.py:653-865]()

---

## Parameter Freezing Configuration

These parameters control which model components are frozen during training.

```mermaid
graph TD
    subgraph "Freezing Configuration"
        FREEZE_PART["config.freeze_part<br/>['encoder', 'embedding', 'cls']"]
        FREEZE_BN["config.freeze_bn_stats<br/>False"]
        REINIT["config.reinit_optimizer<br/>True"]
    end
    
    subgraph "create_optimizer()"
        CHECK_FREEZE["Check freeze_part<br/>Line 85"]
        MULTI_OPT["MultiOptimizer<br/>Lines 88-103"]
        NORMAL["Normal parameters<br/>learning_rate > 0"]
        FROZEN["Frozen parameters<br/>learning_rate = 0"]
    end
    
    subgraph "train_step()"
        APPLY["apply_gradient()<br/>Lines 316-323"]
        LR_NORMAL["lr for trainable params"]
        LR_FREEZE["0 for frozen params"]
    end
    
    subgraph "Per Task"
        TASK_START["Start of new task<br/>Line 537"]
        RECREATE["Create new optimizer<br/>Clears momentum"]
    end
    
    FREEZE_PART --> CHECK_FREEZE
    CHECK_FREEZE --> MULTI_OPT
    MULTI_OPT --> NORMAL
    MULTI_OPT --> FROZEN
    
    NORMAL --> LR_NORMAL
    FROZEN --> LR_FREEZE
    LR_NORMAL --> APPLY
    LR_FREEZE --> APPLY
    
    REINIT --> TASK_START
    TASK_START --> RECREATE
    RECREATE --> MULTI_OPT
    
    FREEZE_BN --> APPLY
```

**Parameter Freezing Flow**: This diagram shows how freezing parameters are implemented. The `freeze_part` list specifies which model components to freeze (e.g., encoder, embedding, cls token). `create_optimizer()` creates a `MultiOptimizer` that applies zero learning rate to frozen parameters. When `reinit_optimizer=True`, the optimizer is recreated at the start of each task to clear momentum from previous tasks.

Sources: [train_continual.py:85-103](), [train_continual.py:314-323](), [train_continual.py:537-539]()

### `freeze_part`
**Type**: `List[str]`  
**Default**: `["encoder", "embedding", "cls"]`  
**Description**: List of model component names to freeze during training. Typical prompt-based methods freeze the pretrained Vision Transformer backbone.

**Common values**:
- `["encoder", "embedding", "cls"]` - Freeze entire ViT, train only prompts
- `[]` - Train all parameters (used with replay)

**Usage**: [train_continual.py:89-93]()
```python
freeze_part = config.freeze_part
p_normal = flax.optim.ModelParamTraversal(
    lambda path, _: not any([i in path for i in freeze_part]))
p_freeze = flax.optim.ModelParamTraversal(
    lambda path, _: any([i in path for i in freeze_part]))
```

### `freeze_bn_stats`
**Type**: `bool`  
**Default**: `False`  
**Description**: Whether to freeze BatchNorm statistics. Only relevant for ResNet baselines with BatchNorm layers. Vision Transformers use LayerNorm, which doesn't have running statistics.

**Usage**: [train_continual.py:298-299]()

### `reinit_optimizer`
**Type**: `bool`  
**Default**: `True`  
**Description**: Whether to reinitialize the optimizer at the start of each new task. Recommended for continual learning to prevent momentum from previous tasks from interfering.

**Usage**: [train_continual.py:537-539]()
```python
if task_id > 0 and config.reinit_optimizer:
    optimizer = create_optimizer(config, state.optimizer.target)
    state = state.replace(optimizer=optimizer)
```

Sources: [configs/cifar100_l2p.py:34](), [configs/cifar100_l2p.py:115-116](), [train_continual.py:85-103](), [train_continual.py:537-539]()

---

## Reproducibility Configuration

These parameters ensure reproducible experiments.

### `seed`
**Type**: `int`  
**Default**: `42`  
**Description**: Random seed for JAX PRNG initialization. Controls model initialization, data shuffling, and all stochastic operations.

**Usage**: [train_continual.py:936]()
```python
rng = jax.random.PRNGKey(config.seed)
```

### `trial`
**Type**: `int`  
**Default**: `0`  
**Description**: Trial number for running multiple repetitions of the same experiment with different random seeds. Useful for computing mean and standard deviation across runs.

Sources: [configs/cifar100_l2p.py:53-54](), [configs/imr_dualprompt.py:54-55](), [train_continual.py:936]()

---

## Additional Common Parameters

### Classification and Normalization

#### `vit_classifier`
**Type**: `str`  
**Default**: `"prompt"` (L2P), `"token"` (DualPrompt)  
**Options**: `"token"`, `"gap"`, `"prompt"`, `"token+prompt"`  
**Description**: Classification strategy for Vision Transformer. See [Vision Transformer Module](#5.1) for details.

#### `use_cls_token`
**Type**: `bool`  
**Default**: `True`  
**Description**: Whether to use the [CLS] token in the Vision Transformer. Standard for ViT-based models.

#### `task_specific_cls_token`
**Type**: `bool`  
**Default**: `False`  
**Description**: Whether to use separate [CLS] tokens for each task. Typically `False` for prompt-based methods.

#### `norm_pre_logits`
**Type**: `bool`  
**Default**: `False`  
**Description**: Whether to normalize the feature vector before the classification head. Can help stabilize training.

#### `weight_norm`
**Type**: `bool`  
**Default**: `False`  
**Description**: Whether to apply weight normalization to model parameters at each step. Experimental feature.

#### `temperature`
**Type**: `float`  
**Default**: `1`  
**Description**: Temperature scaling for softmax logits. Values > 1 soften the distribution, < 1 sharpen it.

Sources: [configs/cifar100_l2p.py:74-86](), [configs/imr_dualprompt.py:74-87]()

### Task Ordering

#### `reverse_task`
**Type**: `bool`  
**Default**: `False`  
**Description**: Whether to reverse the task order (train from last task to first). Used for ablation studies.

Sources: [configs/cifar100_l2p.py:79](), [configs/imr_dualprompt.py:80]()

---

## Configuration Template

Below is a minimal configuration template showing required common parameters:

```python
import ml_collections

def get_config():
    config = ml_collections.ConfigDict()
    
    # Model
    config.model_name = "ViT-B_16"
    config.init_checkpoint = ml_collections.FieldReference(None, field_type=str)
    config.input_size = 224
    config.resize_size = 256
    
    # Training
    config.per_device_batch_size = 16
    config.num_epochs = 5
    config.learning_rate = 0.03
    config.optim = "adam"
    config.weight_decay = 0
    config.grad_clip_max_norm = 1.0
    config.learning_rate_schedule = "constant"
    config.warmup_epochs = 0
    
    # Continual Learning
    config.continual = ml_collections.ConfigDict()
    config.continual.num_tasks = 10
    config.continual.num_classes_per_task = 10
    config.continual.train_mask = True
    config.continual.eval_task_inc = False
    
    # Dataset
    config.dataset = "cifar100"
    config.norm_01 = True
    
    # Evaluation
    config.num_eval_steps = -1
    config.eval_every_steps = -1
    config.eval_last_only = False
    
    # Checkpointing
    config.save_last_ckpt_only = True
    config.checkpoint_every_steps = 5000
    config.reinit_optimizer = True
    
    # Freezing
    config.freeze_part = ["encoder", "embedding", "cls"]
    config.freeze_bn_stats = False
    
    # Reproducibility
    config.seed = 42
    config.trial = 0
    
    # Classification
    config.use_cls_token = True
    config.vit_classifier = "prompt"
    
    return config
```

Sources: [configs/cifar100_l2p.py:21-138](), [configs/imr_dualprompt.py:21-134]()

---

## Parameter Interaction Matrix

The following table shows how certain parameters interact and their typical configurations:

| Scenario | `freeze_part` | `reinit_optimizer` | `optim` | `learning_rate` | Notes |
|----------|---------------|-------------------|---------|-----------------|-------|
| L2P on CIFAR-100 | `["encoder", "embedding", "cls"]` | `True` | `"adam"` | `0.03` | Train only prompts |
| DualPrompt on ImageNet-R | `["encoder", "embedding", "cls"]` | `True` | `"adam"` | `0.005` | Lower LR for larger dataset |
| ResNet Baseline | `[]` | `True` | `"sgd"` | `0.1` | Train full network |
| With Replay Buffer | `[]` | `True` | `"adam"` | `0.01` | Unfreeze for better adaptation |

Sources: [configs/cifar100_l2p.py:38-39](), [configs/cifar100_l2p.py:115](), [configs/imr_dualprompt.py:38-39]()

---

## Common Configuration Patterns

### Pattern 1: Prompt-Based Methods (L2P, DualPrompt)
```python
config.freeze_part = ["encoder", "embedding", "cls"]  # Freeze backbone
config.optim = "adam"
config.weight_decay = 0  # No weight decay on prompts
config.reinit_optimizer = True  # Reset optimizer per task
config.continual.train_mask = True  # Mask non-current classes
```

### Pattern 2: Full Network Training (Baselines, Replay)
```python
config.freeze_part = []  # Train all parameters
config.optim = "sgd"
config.sgd_momentum = 0.9
config.reinit_optimizer = True
config.continual.train_mask = False  # May use replay buffer
```

### Pattern 3: Fast Experimentation
```python
config.num_epochs = 1  # Quick iteration
config.eval_last_only = True  # Skip intermediate eval
config.save_last_ckpt_only = True  # Save space
config.subsample_rate = 0.1  # Use 10% of data
```

Sources: [configs/cifar100_l2p.py:38-44](), [configs/cifar100_l2p.py:115-116](), [train_continual.py:537-539]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libml/input_pipeline.py](libml/input_pipeline.py)
- [train_continual.py](train_continual.py)

</details>



This page covers advanced usage patterns and customization options for the L2P/DualPrompt repository. These topics are intended for users who want to extend the codebase with custom datasets, utilize experience replay strategies, manage checkpoints across continual learning experiments, or monitor training with advanced visualization techniques.

For basic configuration options, see [Common Configuration Parameters](#7.3). For dataset-specific setup instructions, see [Benchmarks and Datasets](#6).

## Replay Buffer

The replay buffer implements experience replay for continual learning, allowing the model to revisit examples from previous tasks during training on new tasks. This mechanism helps mitigate catastrophic forgetting by maintaining a memory of past experiences.

### Architecture and Integration

```mermaid
graph TD
    subgraph "Training Loop"
        TRAIN["train_and_evaluate_per_task<br/>[train_continual.py:498]"]
        STEP["train_step<br/>[train_continual.py:166]"]
    end
    
    subgraph "Replay Buffer Components"
        RB["ReplayBuffer<br/>[libml.continual_buffer]"]
        GEN["gen_batch_index()<br/>Generate sample indices"]
        ADD["add_example()<br/>Store new examples"]
        GET["get_random_batch()<br/>Retrieve past examples"]
    end
    
    subgraph "Data Flow"
        CURRENT["Current Task Batch"]
        STORED["Stored Examples<br/>from Previous Tasks"]
        MIXED["Mixed Batch:<br/>Current + Past"]
    end
    
    CONFIG["config.continual.replay<br/>Configuration"]
    
    CONFIG --> TRAIN
    TRAIN --> RB
    RB --> GEN
    
    CURRENT --> ADD
    ADD --> RB
    
    RB --> GET
    STORED --> GET
    GET --> MIXED
    CURRENT --> MIXED
    MIXED --> STEP
    
    style RB fill:#f9f9f9
    style TRAIN fill:#f9f9f9
```

**Replay Buffer Integration in Training Pipeline**

The replay buffer is conditionally instantiated based on the `config.continual.replay` setting and integrates directly into the training loop for each task.

**Sources:** [train_continual.py:961-967](), [train_continual.py:696-765]()

### Configuration and Usage

The replay buffer is enabled through configuration parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `config.continual.replay` | dict | Master switch; if present, enables replay |
| `config.continual.replay.include_new_task` | bool | Whether to include current task in replay sampling |
| `config.continual.replay.logits_replay` | bool | Store logits instead of raw examples (optional) |
| `config.continual.replay_no_mask` | bool | Apply class masking only to current task batch |
| `config.continual.replay_reverse_mask` | bool | Apply reverse masking to replay batch |

**Sources:** [train_continual.py:961-967]()

### Buffer Operations During Training

```mermaid
sequenceDiagram
    participant TL as Training Loop
    participant RB as ReplayBuffer
    participant TS as train_step
    
    Note over TL,RB: Task 0 Training
    TL->>RB: gen_batch_index(num_samples, batch_size)
    loop Each Training Step
        TL->>TL: Get current batch
        TL->>RB: add_example(task_id=0, step, batch)
        TL->>TS: Forward/backward with current batch only
    end
    
    Note over TL,RB: Task 1+ Training
    TL->>RB: gen_batch_index(num_samples, batch_size)
    loop Each Training Step
        TL->>TL: Get current batch
        TL->>RB: add_example(task_id, step, batch)
        TL->>RB: get_random_batch(batch_size, include_new_task)
        Note over TL: Concatenate current + replay batches
        TL->>TS: Forward/backward with mixed batch
    end
```

**Replay Buffer Operation Sequence**

The buffer generates batch indices at the start of each task, stores examples during training, and provides random samples from previous tasks when `task_id > 0`.

**Sources:** [train_continual.py:696-765]()

### Buffer Storage and Retrieval

The replay buffer stores examples during the first `num_savable_steps` of each task:

```python
# From train_continual.py:696-700
if replay_buffer:
    replay_buffer.gen_batch_index(
        num_total_samples=class_stats_list[task_id][0],
        per_device_bs=config.per_device_batch_size)
    num_savable_steps = class_stats_list[task_id][0] // global_batch_size
```

Examples are added when `relative_step < num_savable_steps`:

```python
# From train_continual.py:749-750
if replay_buffer and (relative_step < num_savable_steps):
    replay_buffer.add_example(task_id, relative_step, batch)
```

During subsequent tasks, examples are retrieved and concatenated with current task batches:

```python
# From train_continual.py:752-762
if replay_buffer and (task_id > 0) and (not review_trick):
    replay_batch = replay_buffer.get_random_batch(
        config.per_device_batch_size,
        config.continual.replay.include_new_task)
    # concatenate them through the batch_size axis
    image_concat = np.concatenate(
        [batch["image"], replay_batch["image"]], axis=1)
    label_concat = np.concatenate(
        [batch["label"], replay_batch["label"]], axis=1)
```

**Sources:** [train_continual.py:696-762]()

### Review Trick

The repository implements a "review trick" where after training on the current task, the model performs additional training steps using only replay buffer samples:

| Configuration | Purpose |
|---------------|---------|
| `config.continual.review_trick` | Enable post-task review phase |
| `config.continual.num_review_steps` | Number of review steps (-1 for automatic) |
| `config.continual.num_review_epochs` | Number of review epochs |
| `config.review_last_only` | Only review before final task |

The review phase uses a separate training configuration without class masking:

**Sources:** [train_continual.py:616-630](), [train_continual.py:711-731](), [train_continual.py:763-765]()

---

## Custom Datasets

Adding custom datasets to the continual learning pipeline requires implementing dataset loading, preprocessing, and splitting logic. The repository provides multiple strategies for creating continual learning benchmarks from standard datasets.

### Dataset Integration Pipeline

```mermaid
flowchart TD
    subgraph "Dataset Definition"
        TFDS["TFDS Dataset<br/>or Custom Builder"]
        CONFIG["Dataset Config<br/>config.dataset"]
    end
    
    subgraph "Pipeline Functions"
        GET_FNS["get_dataset_fns()<br/>[input_pipeline.py:78]"]
        CREATE_DS["create_datasets()<br/>[input_pipeline.py:516]"]
        FILTER["class_filter()<br/>[input_pipeline.py:599]"]
    end
    
    subgraph "Split Strategies"
        CONT["create_continual_datasets()<br/>[input_pipeline.py:615]<br/>Split by class"]
        SPLIT_IMR["create_split_imagenet_r()<br/>[input_pipeline.py:657]<br/>ImageNet-R splits"]
        FIVE_DS["create_5datasets()<br/>[input_pipeline.py:786]<br/>Different datasets as tasks"]
        CORE["create_core50()<br/>[input_pipeline.py:844]<br/>Session-based splits"]
        GAUSS["create_gaussian_cifar100()<br/>[input_pipeline.py:942]<br/>Overlapping class distribution"]
    end
    
    subgraph "Output"
        TRAIN_LIST["train_ds_list"]
        EVAL_LIST["eval_ds_list"]
        STATS["class_stats_list"]
        MASKS["class_mask_list"]
    end
    
    TFDS --> GET_FNS
    CONFIG --> GET_FNS
    GET_FNS --> CREATE_DS
    
    CREATE_DS --> FILTER
    FILTER --> CONT
    FILTER --> SPLIT_IMR
    
    CONT --> TRAIN_LIST
    SPLIT_IMR --> TRAIN_LIST
    FIVE_DS --> TRAIN_LIST
    CORE --> TRAIN_LIST
    GAUSS --> TRAIN_LIST
    
    TRAIN_LIST --> EVAL_LIST
    EVAL_LIST --> STATS
    STATS --> MASKS
    
    style GET_FNS fill:#f9f9f9
    style CREATE_DS fill:#f9f9f9
```

**Custom Dataset Integration Flow**

The pipeline transforms raw datasets into continual learning benchmarks through filtering, splitting, and preprocessing operations.

**Sources:** [libml/input_pipeline.py:78-513](), [libml/input_pipeline.py:516-597]()

### Adding a New Dataset

To add a new dataset, extend the `get_dataset_fns` function in [libml/input_pipeline.py:78-513](). The function returns preprocessing functions and dataset metadata:

**Key Components to Define:**

1. **Dataset Builder**: TFDS builder or custom builder from directory
2. **Train/Test Splits**: Define split names and read instructions
3. **Preprocessing Functions**: `preprocess_fn` and `eval_preprocess_fn`
4. **Normalization**: Mean/std statistics for the dataset
5. **Image Dimensions**: Input size and crop size
6. **Batch Processing**: Optional mixup/cutmix augmentation

**Example Pattern (MNIST-style datasets):**

```python
# From input_pipeline.py:322-407
elif "mnist" in config.dataset:
    assert config.dataset in ("mnist", "kmnist", "fashion_mnist", "not_mnist")
    # For custom datasets like not_mnist
    if config.dataset == "not_mnist":
        root_path = "PATH_TO_NOT_MNIST"
        dataset_builder = tfds.builder_from_directory(
            os.path.join(root_path, config.dataset, "1.0.0"))
    else:
        dataset_builder = tfds.builder(config.dataset)
        dataset_builder.download_and_prepare()
    
    # Define train/test splits
    train_split_name = f"train[:{subsample_rate}%]" if subsample_rate > 0 else "train"
    train_split = deterministic_data.get_read_instruction_for_host(
        train_split_name, dataset_info=dataset_builder.info)
    test_split_name = f"test[:{subsample_rate}%]" if subsample_rate > 0 else "test"
```

**Sources:** [libml/input_pipeline.py:322-407]()

### Class Filtering for Task Creation

The `class_filter` function enables creating tasks by filtering specific classes:

```python
# From input_pipeline.py:599-612
def class_filter(x, allowed_labels):
    """Filter function to keep only specific classes in a dataset."""
    label = x["label"]
    isallowed = tf.equal(allowed_labels, tf.cast(label, allowed_labels.dtype))
    reduced = tf.reduce_sum(tf.cast(isallowed, tf.float32))
    return tf.greater(reduced, tf.constant(0.))
```

This filter is applied when creating datasets:

```python
# From input_pipeline.py:640-641
allowed_labels = tf.constant(class_order[allowed_classes])
filter_fn = functools.partial(class_filter, allowed_labels=allowed_labels)
```

**Sources:** [libml/input_pipeline.py:599-612](), [libml/input_pipeline.py:640-641]()

### Custom Continual Learning Splits

#### Strategy 1: Class-Based Splits

The `create_continual_datasets` function splits a single dataset by classes:

```python
# From input_pipeline.py:615-654
def create_continual_datasets(config, data_rng, task_id):
    # Determine class order
    class_order = np.arange(num_tasks * num_classes_per_task)
    if rand_seed >= 0:
        class_order = np.random.permutation(class_order)
    
    # Select classes for this task
    allowed_classes = np.arange(task_id * num_classes_per_task,
                                (task_id + 1) * num_classes_per_task)
    class_mask = class_order[allowed_classes]
    allowed_labels = tf.constant(class_order[allowed_classes])
    
    # Create filtered dataset
    filter_fn = functools.partial(class_filter, allowed_labels=allowed_labels)
    info, train_ds, eval_ds = create_datasets(config, data_rng, filter_fn)
```

**Sources:** [libml/input_pipeline.py:615-654]()

#### Strategy 2: Different Datasets as Tasks

The `create_5datasets` function uses different datasets as sequential tasks:

```python
# From input_pipeline.py:786-840
def create_5datasets(config, rng):
    dataset_list = config.get("dataset_list", 
        ["cifar10", "mnist", "svhn_cropped", "not_mnist", "fashion_mnist"])
    
    for i, dataset in enumerate(dataset_list):
        config.dataset = dataset_list[i]
        info, train_ds, eval_ds = create_datasets(
            config, data_rng, 
            label_offset=int(i * 10),  # Offset labels to avoid conflicts
            subsample_rate=subsample_rate)
        
        class_mask = np.arange(i * 10, (i + 1) * 10)
```

**Label offsetting** prevents class conflicts between datasets.

**Sources:** [libml/input_pipeline.py:786-840]()

#### Strategy 3: Gaussian Class Scheduling

The `create_gaussian_cifar100` function creates overlapping tasks with Gaussian class distributions:

```python
# From input_pipeline.py:896-939
def gaussian_schedule(rng, num_classes=100, num_tasks=200, 
                     step_per_task=5, random_label=False):
    # Each class appears according to a Gaussian distribution
    peak_every = schedule_length // num_classes
    width = 50  # Gaussian width
    peaks = range(peak_every // 2, schedule_length, peak_every)
    
    for ep_no in range(0, schedule_length // episode_length):
        lbls = []
        for j in range(len(peaks)):
            peak = peaks[j]
            p = gaussian(peak, width, ep_no * episode_length)
            add = jax.random.bernoulli(rng2, p=p)
            if add:
                lbls.append(int(labels[j]))
        
        episode = {"label_set": np.array(lbls), "n_batches": episode_length}
        schedule.append(episode)
```

Each task contains a subset of classes sampled from Gaussian distributions centered at different points in the schedule.

**Sources:** [libml/input_pipeline.py:896-939](), [libml/input_pipeline.py:942-984]()

### Label Mapping for ImageNet-R

ImageNet-R requires special label mapping because it uses a subset of ImageNet classes:

```python
# From input_pipeline.py:441-448
if config.dataset == "imagenet_r":
    label_augment_last_dim = tf.expand_dims(features["label"], -1)
    converted_label = tf.gather_nd(
        IR_LABEL_MAP_TF,
        label_augment_last_dim)  # Converts to 0-199 range
    features["label"] = converted_label
```

The mapping is defined in `helper/imagenet_r.py` and imported at [libml/input_pipeline.py:29-30]().

**Sources:** [libml/input_pipeline.py:441-448](), [libml/input_pipeline.py:29-30]()

### Custom Dataset Checklist

To add a new dataset to the continual learning pipeline:

| Step | Action | File Location |
|------|--------|---------------|
| 1 | Add dataset case to `get_dataset_fns` | [input_pipeline.py:78-513]() |
| 2 | Define dataset builder (TFDS or custom) | Within `get_dataset_fns` |
| 3 | Specify train/test splits | Within dataset case |
| 4 | Define preprocessing functions | Use existing templates or create new |
| 5 | Set normalization parameters (mean/std) | Within dataset case |
| 6 | Create splitting function if needed | New function like `create_*` |
| 7 | Update `get_train_eval_components` | [train_continual.py:873-921]() |
| 8 | Define `num_total_class` for new dataset | [train_continual.py:914-920]() |

**Sources:** [libml/input_pipeline.py:78-513](), [train_continual.py:873-921]()

---

## Checkpoint Management

Checkpoint management in the L2P/DualPrompt repository handles loading pretrained models, saving intermediate states during continual learning, and adapting parameters across different model architectures.

### Checkpoint Loading Architecture

```mermaid
graph TD
    subgraph "Checkpoint Sources"
        PRETRAIN["Pretrained ViT<br/>config.init_checkpoint<br/>ViT-B_16.npz"]
        TASK_CKPT["Task Checkpoints<br/>workdir/checkpoints_task{i}"]
    end
    
    subgraph "Loading Functions"
        LOAD_PRETRAIN["load_pretrained()<br/>[utils_vit.py]"]
        LOAD_CUSTOM["load_and_custom_init_checkpoint()<br/>[utils.py]"]
        RESTORE["ckpt.restore_or_initialize()<br/>[train_continual.py:657]"]
    end
    
    subgraph "Adaptation Steps"
        RESCALE["rescale_position_embedding()<br/>Adapt to different input sizes"]
        REPLACE["replace_prompt_pool()<br/>Update prompt parameters"]
        TRANSFER["transfer_weights()<br/>Copy learned prompts"]
    end
    
    subgraph "Model State"
        INIT_STATE["Initial TrainState<br/>Random initialization"]
        ADAPTED_STATE["Adapted State<br/>With pretrained weights"]
        TASK_STATE["Task State<br/>Continual learning state"]
    end
    
    PRETRAIN --> LOAD_PRETRAIN
    PRETRAIN --> LOAD_CUSTOM
    TASK_CKPT --> RESTORE
    
    LOAD_PRETRAIN --> RESCALE
    LOAD_CUSTOM --> RESCALE
    RESCALE --> REPLACE
    REPLACE --> TRANSFER
    
    INIT_STATE --> LOAD_PRETRAIN
    INIT_STATE --> LOAD_CUSTOM
    LOAD_PRETRAIN --> ADAPTED_STATE
    LOAD_CUSTOM --> ADAPTED_STATE
    RESTORE --> TASK_STATE
    
    style LOAD_PRETRAIN fill:#f9f9f9
    style LOAD_CUSTOM fill:#f9f9f9
    style RESTORE fill:#f9f9f9
```

**Checkpoint Loading and Adaptation Flow**

The system supports loading pretrained models at initialization and restoring task-specific checkpoints during continual learning.

**Sources:** [train_continual.py:948-950](), [train_continual.py:651-658]()

### Loading Pretrained Models

Pretrained ViT models are loaded at the start of training:

```python
# From train_continual.py:948-950
if config.get("init_checkpoint"):
    state = utils.load_and_custom_init_checkpoint(
        config=config, init_state=state)
```

The `config.init_checkpoint` parameter specifies the path to the pretrained model file (typically `ViT-B_16.npz`).

**Sources:** [train_continual.py:948-950]()

### Position Embedding Rescaling

When using pretrained models with different input sizes, position embeddings must be rescaled. This is handled in `libml/utils_vit.py`:

**Rescaling Logic:**

1. Extract pretrained position embeddings
2. Calculate scaling factor based on grid sizes
3. Reshape to 2D grid
4. Use bilinear interpolation to resize
5. Reshape back to 1D sequence

The position embedding is a tensor of shape `[1, num_patches + 1, hidden_dim]` where the first position is the class token. When input size changes (e.g., from 224×224 to 384×384), the spatial grid changes and embeddings need interpolation.

**Sources:** Referenced in overall checkpoint loading flow

### Task-Specific Checkpoint Saving

Each task creates its own checkpoint directory:

```python
# From train_continual.py:651-658
checkpoint_dir = os.path.join(workdir, f"checkpoints_task{task_id}")

if (not config.save_last_ckpt_only) or (
    config.save_last_ckpt_only and
    (task_id == (config.continual.num_tasks - 1))):
    ckpt = checkpoint.MultihostCheckpoint(checkpoint_dir, max_to_keep=2)
    state = ckpt.restore_or_initialize(state)
```

**Configuration Options:**

| Parameter | Purpose |
|-----------|---------|
| `config.save_last_ckpt_only` | Only save checkpoint for final task |
| `config.checkpoint_every_steps` | Checkpoint frequency |
| `max_to_keep=2` | Keep only last 2 checkpoints |

**Sources:** [train_continual.py:651-658](), [train_continual.py:859-865]()

### Optimizer Reinitialization

Optimizers are reinitialized between tasks when `config.reinit_optimizer` is enabled:

```python
# From train_continual.py:537-548
if task_id > 0 and config.reinit_optimizer:
    optimizer = create_optimizer(config, state.optimizer.target)
    state = state.replace(optimizer=optimizer)
    
    if config.continual.get("weights_transfer"):
        param_dict = state.optimizer.target
        transferred_weights = utils.transfer_weights(
            config, param_dict, task_id,
            kernel_only=config.continual.get("kernel_only"))
        optimizer = optimizer.replace(target=transferred_weights)
        state = state.replace(optimizer=optimizer)
```

This clears optimizer momentum/history when starting a new task.

**Sources:** [train_continual.py:537-548]()

### Prompt Parameter Transfer

When using shared prompt pools, learned prompts are transferred to new prompt slots:

```python
# From train_continual.py:551-570
if config.prompt_pool and config.prompt_pool_param.shared_prompt_pool:
    if task_id > 0:
        prev_start = (task_id - 1) * config.prompt_pool_param.top_k
        prev_end = task_id * config.prompt_pool_param.top_k
        cur_start = prev_end
        cur_end = (task_id + 1) * config.prompt_pool_param.top_k
        
        param_dict = state.optimizer.target
        prompt_pool_para = param_dict["prompt_pool"]["prompt"]
        
        if config.use_prefix_tune_for_e_prompt:
            prompt_pool_para = prompt_pool_para.at[:, :, cur_start:cur_end].set(
                prompt_pool_para[:, :, prev_start:prev_end])
        else:
            prompt_pool_para = prompt_pool_para.at[:, cur_start:cur_end].set(
                prompt_pool_para[:, prev_start:prev_end])
        
        param_dict, _ = utils.replace_prompt_pool(param_dict, prompt_pool_para)
        state = utils.state_with_new_param(state, param_dict)
```

This initialization strategy helps new prompts start from previously learned representations.

**Sources:** [train_continual.py:551-570]()

### Prompt Key Transfer

Similarly, prompt keys are transferred when `shared_prompt_key` is enabled:

```python
# From train_continual.py:573-584
if config.prompt_pool and config.prompt_pool_param.prompt_key and config.prompt_pool_param.shared_prompt_key:
    if task_id > 0:
        param_dict = state.optimizer.target
        prompt_key_para = param_dict["prompt_pool"]["key"]
        prompt_key_para = prompt_key_para.at[cur_start:cur_end].set(
            prompt_key_para[prev_start:prev_end])
        param_dict, _ = utils.replace_prompt_key(param_dict, prompt_key_para)
        state = utils.state_with_new_param(state, param_dict)
```

**Sources:** [train_continual.py:573-584]()

### Parameter Freezing

Certain parameters can be frozen during training using the `freeze_part` configuration:

```python
# From train_continual.py:85-103
if (not config.get("freeze_part")) or config.get("optim_wd_ignore"):
    optimizer = opt_def.create(params)
else:
    freeze_part = config.freeze_part
    p_normal = flax.optim.ModelParamTraversal(
        lambda path, _: not any([i in path for i in freeze_part]))
    p_freeze = flax.optim.ModelParamTraversal(
        lambda path, _: any([i in path for i in freeze_part]))
    
    p_normal_opt = flax.optim.Adam(weight_decay=config.weight_decay)
    p_freeze_opt = flax.optim.Adam(weight_decay=0)
    
    opt_def = flax.optim.MultiOptimizer(
        (p_normal, p_normal_opt),
        (p_freeze, p_freeze_opt))
    optimizer = opt_def.create(params)
```

The MultiOptimizer applies different learning rates to frozen parameters (0 learning rate effectively freezes them).

**Sources:** [train_continual.py:85-103]()

### Checkpoint Loading for CLS Features

When using pretrained CLS features as keys for prompt selection, a separate model instance is loaded:

```python
# From train_continual.py:969-984
if config.get("prompt_pool_param"):
    if config.prompt_pool_param.embedding_key == "cls":
        original_model_cls, original_model_config = vit.create_original_vit(
            config.model_name)
        original_vit_model = functools.partial(
            original_model_cls, num_classes=num_total_class)
        
        original_vit_init_param = original_vit_model(train=False).init(
            model_rng, jnp.ones(train_ds.element_spec["image"].shape[1:]))
        
        original_vit_params = utils_vit.load_pretrained(
            pretrained_path=config.init_checkpoint,
            init_params=original_vit_init_param["params"],
            model_config=original_model_config)
```

This keeps the original ViT frozen for extracting CLS features.

**Sources:** [train_continual.py:969-984]()

---

## Visualization and Monitoring

The repository integrates TensorBoard for comprehensive monitoring of continual learning experiments, tracking metrics across tasks, evaluating forgetting, and visualizing prompt selection patterns.

### Metrics Collection Flow

```mermaid
sequenceDiagram
    participant Train as train_step
    participant Eval as evaluate_tasks_till_now
    participant Metrics as EvalMetrics/TrainMetrics
    participant Writer as metric_writers
    participant TB as TensorBoard
    
    Note over Train,Metrics: Training Phase
    loop Each Step
        Train->>Metrics: gather_from_model_output<br/>(loss, logits, labels, lr)
        Metrics->>Metrics: Accumulate metrics
    end
    
    Train->>Writer: write_scalars<br/>(train_summary_step, train_metrics)
    
    Note over Eval,TB: Evaluation Phase
    loop Each Task (0 to current)
        Eval->>Metrics: eval_step returns<br/>EvalMetrics_list[task_id]
        Metrics->>Metrics: Merge metrics across batches
    end
    
    Eval->>Writer: write_scalars<br/>(accuracy_i for each task)
    Eval->>Writer: write_scalars<br/>(avg_acc, forgetting, backward)
    Eval->>Writer: write_histograms<br/>(prompt_idx distributions)
    
    Writer->>TB: Flush metrics to disk
    TB->>TB: Display in TensorBoard UI
```

**Metrics Collection and Writing Pipeline**

The system collects training and evaluation metrics at different frequencies and aggregates them for TensorBoard visualization.

**Sources:** [train_continual.py:329-335](), [train_continual.py:816-857]()

### Training Metrics

Training metrics are collected and written at each epoch:

**TrainMetrics Collection:**

```python
# From train_continual.py:156-164
@flax.struct.dataclass
class TrainMetrics(metrics.Collection):
    train_accuracy: metrics.Accuracy
    learning_rate: metrics.LastValue.from_output("learning_rate")
    loss: metrics.Average.from_output("loss")
    loss_std: metrics.Std.from_output("loss")
    l2_grads: metrics.Average.from_output("l2_grads")
```

Metrics are gathered from model outputs:

```python
# From train_continual.py:329-335
metrics_update = TrainMetrics.gather_from_model_output(
    loss=loss,
    logits=logits,
    labels=u_labels,
    learning_rate=lr,
    l2_grads=l2_g)
```

**Writing Schedule:**

```python
# From train_continual.py:798-802
if (relative_step % summary_step_div == 0) or is_last_step:
    train_summary_step = relative_step // summary_step_div + task_id * config.num_epochs
    writer.write_scalars(train_summary_step, train_metrics.compute())
    writer.write_scalars(train_summary_step, {"task_id": task_id})
```

**Sources:** [train_continual.py:156-164](), [train_continual.py:329-335](), [train_continual.py:798-802]()

### Evaluation Metrics

Evaluation metrics are collected for all tasks seen so far:

**EvalMetrics Structure:**

```python
# From train_continual.py:149-154
@flax.struct.dataclass
class EvalMetrics(metrics.Collection):
    accuracy: metrics.Accuracy
    eval_loss: metrics.Average.from_output("loss")
```

The system maintains separate metrics for each task using `EvalMetrics_list`:

```python
# From train_continual.py:408-413
metrics_update = EvalMetrics_list[task_id].gather_from_model_output(
    logits=logits,
    labels=batch["label"],
    loss=loss,
    mask=batch.get("mask"),
)
```

**Sources:** [train_continual.py:149-154](), [train_continual.py:408-413]()

### Accuracy Matrix and Forgetting Metrics

The accuracy matrix tracks performance on all previous tasks after each new task:

```python
# From train_continual.py:956-958
acc_matrix = np.zeros(
    (config.continual.num_tasks, config.continual.num_tasks))
```

**Matrix Structure:**

```
       Task 0  Task 1  Task 2  ...  Task N
Task 0  acc00   acc01   acc02  ...  acc0N
Task 1          acc11   acc12  ...  acc1N
Task 2                  acc22  ...  acc2N
...
Task N                              accNN
```

Where `acc_matrix[i, j]` is the accuracy on task `i` after training on task `j`.

**Computing Forgetting Metrics:**

```python
# From train_continual.py:842-857
for i, eval_metrics in enumerate(eval_metrics_list):
    res_to_write = eval_metrics.compute()
    acc_matrix[i, task_id] = res_to_write[f"accuracy_{i}"]

diagonal = np.diag(acc_matrix)
if task_id > 0:
    # Average forgetting: how much accuracy decreased from max
    forgetting = np.mean((np.max(acc_matrix, axis=1) - 
                         acc_matrix[:, task_id])[:task_id])
    
    # Backward transfer: change from diagonal
    backward = np.mean((acc_matrix[:, task_id] - diagonal)[:task_id])
    
    writer.write_scalars(summary_step, {
        "forgetting": forgetting,
        "backward": backward
    })

# Learning accuracy: average diagonal up to current task
learning_acc = np.mean(diagonal[:(task_id + 1)])
writer.write_scalars(summary_step, {"learning_acc": learning_acc})
```

**Metrics Definitions:**

| Metric | Formula | Interpretation |
|--------|---------|----------------|
| **Learning Accuracy** | `mean(diagonal[0:t+1])` | Average end-of-task accuracy |
| **Forgetting** | `mean(max(acc[i,:]) - acc[i,t])` | Average accuracy drop from peak |
| **Backward Transfer** | `mean(acc[:,t] - diagonal)` | Change in past task accuracy after learning new tasks |
| **Average Accuracy** | `mean(acc[:,t])` | Current accuracy across all seen tasks |

**Sources:** [train_continual.py:842-857](), [train_continual.py:956-958]()

### Prompt Selection Histograms

When `config.prompt_histogram` is enabled, the system records which prompts are selected for each example:

```python
# From train_continual.py:414-416
if return_prompt_id:
    return metrics_update, res["prompt_idx"]
```

Histograms are written to TensorBoard:

```python
# From train_continual.py:829-832
for i, prompt_idx in enumerate(prompt_idx_list):
    writer.write_histograms(
        summary_step, {f"histogram_{i}": prompt_idx},
        {f"histogram_{i}": config.prompt_pool_param.pool_size})
```

This visualization shows the distribution of prompt usage across examples, helping identify:
- **Load balancing**: Are all prompts being used?
- **Task separation**: Do different tasks use different prompts?
- **Prompt specialization**: Do certain prompts dominate for specific tasks?

**Sources:** [train_continual.py:414-416](), [train_continual.py:829-832]()

### TensorBoard Configuration

The metric writer is initialized at the start of training:

```python
# From train_continual.py:952-954
writer = metric_writers.create_default_writer(
    workdir, just_logging=jax.process_index() > 0)
```

Hyperparameters are written on the first step:

```python
# From train_continual.py:686-687
if initial_step == 1:
    writer.write_hparams(dict(config))
```

**Viewing Metrics:**

To launch TensorBoard:

```bash
tensorboard --logdir=/path/to/workdir
```

**Sources:** [train_continual.py:952-954](), [train_continual.py:686-687]()

### Metric Writing Schedule

The system uses different writing schedules for training and evaluation:

```python
# From train_continual.py:608-614
if config.eval_every_steps == -1 or config.get("eval_per_epochs"):
    # Epoch-based evaluation
    eval_every_steps = steps_per_epoch * config.get("eval_per_epochs", 1)
    summary_step_div = steps_per_epoch
else:
    # Step-based evaluation
    eval_every_steps = config.eval_every_steps
    summary_step_div = 1
```

**Configuration Options:**

| Parameter | Purpose |
|-----------|---------|
| `config.eval_every_steps` | Steps between evaluations (-1 for epoch-based) |
| `config.eval_per_epochs` | Epochs between evaluations |
| `config.num_eval_steps` | Maximum evaluation steps per task (-1 for full dataset) |
| `config.eval_last_only` | Only evaluate after final task |
| `config.continual.eval_task_inc` | Use task-incremental masking during evaluation |

**Global Summary Step:**

```python
# From train_continual.py:46-47
# global variable for maintaining summary steps
summary_step = 0
```

The global `summary_step` increments at evaluation points to provide a consistent x-axis across tasks:

```python
# From train_continual.py:789-793
if (in_train_session and (step % eval_every_steps == 0)) or \
   (in_review_session and ((step - initial_step - num_train_steps + 1) % 
                           eval_every_review_steps == 0)):
    summary_step += 1
    write_flag = True
```

**Sources:** [train_continual.py:608-614](), [train_continual.py:789-793]()

### Key Visualizations in TensorBoard

**Scalars Tab:**
- `train_accuracy`: Training accuracy per epoch
- `learning_rate`: Current learning rate
- `loss` / `loss_std`: Training loss and standard deviation
- `l2_grads`: Gradient L2 norm
- `accuracy_0`, `accuracy_1`, ...: Accuracy on each task
- `avg_acc`: Average accuracy across all tasks
- `forgetting`: Average forgetting metric
- `backward`: Backward transfer metric
- `learning_acc`: Learning accuracy (diagonal of accuracy matrix)

**Histograms Tab:**
- `histogram_0`, `histogram_1`, ...: Prompt selection distributions per task

**HParams Tab:**
- All configuration parameters for experiment tracking

**Sources:** [train_continual.py:329-335](), [train_continual.py:834-857]()

---

# Page: Replay Buffer

# Replay Buffer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [train_continual.py](train_continual.py)

</details>



## Purpose and Scope

This page documents the replay buffer mechanism used for experience replay in continual learning experiments. The replay buffer stores examples from previous tasks and replays them during training of subsequent tasks to mitigate catastrophic forgetting. 

While L2P and DualPrompt are primarily designed as rehearsal-free methods, the codebase provides optional replay buffer support for comparative analysis and hybrid approaches. For information about the core L2P and DualPrompt methods without replay, see [L2P](#3.1) and [DualPrompt](#3.2). For the overall training pipeline, see [Training Pipeline](#4.2).

---

## Overview

The replay buffer (also known as rehearsal buffer or experience replay) is a continual learning technique that stores a subset of examples from previously learned tasks. During training on new tasks, these stored examples are mixed with current task data to help preserve knowledge of earlier tasks.

**Key characteristics in this codebase:**
- **Optional mechanism**: Replay is disabled by default; L2P and DualPrompt work without it
- **Configurable size**: Buffer size can be adjusted based on memory constraints
- **Task-aware storage**: Examples are organized by task ID
- **Mixed training**: Current and replay batches can be concatenated during training

The replay buffer is particularly useful for comparison against rehearsal-based continual learning methods, though the repository emphasizes that L2P and DualPrompt achieve strong performance without requiring stored examples.

Sources: [README.md:8-13](), [train_continual.py:960-967]()

---

## ReplayBuffer Class

The `ReplayBuffer` class is implemented in `libml/continual_buffer.py` and provides the core replay functionality.

### Initialization

The replay buffer is instantiated during the main training setup:

```python
replay_buffer = ReplayBuffer(
    continual_config=config.continual,
    input_shape=train_ds.element_spec["image"].shape[2:])
```

**Constructor parameters:**
- `continual_config`: Configuration dictionary containing replay settings
- `input_shape`: Shape of input images (height, width, channels)

The buffer is only created when `config.continual.replay` is enabled in the configuration.

Sources: [train_continual.py:960-967]()

---

## ReplayBuffer Interface

### Core Methods

The `ReplayBuffer` class exposes the following interface based on its usage in the training pipeline:

| Method | Purpose | Arguments |
|--------|---------|-----------|
| `gen_batch_index()` | Pre-generates batch indices for efficient sampling | `num_total_samples`, `per_device_bs` |
| `add_example()` | Stores a training example in the buffer | `task_id`, `relative_step`, `batch` |
| `get_random_batch()` | Samples a random batch from stored examples | `per_device_batch_size`, `include_new_task` |

**Properties:**
- `num_samples_per_task`: Returns the number of samples stored per task

### Method Details

**gen_batch_index()**
```python
replay_buffer.gen_batch_index(
    num_total_samples=class_stats_list[task_id][0],
    per_device_bs=config.per_device_batch_size)
```
Called at the beginning of each task to prepare efficient batch sampling. The `num_total_samples` indicates the total number of training examples for the current task.

**add_example()**
```python
replay_buffer.add_example(task_id, relative_step, batch)
```
Called during training to store examples. The `relative_step` parameter tracks the position within the current task's training sequence. Only stores examples up to a configurable limit (`num_savable_steps`).

**get_random_batch()**
```python
replay_batch = replay_buffer.get_random_batch(
    config.per_device_batch_size,
    config.continual.replay.include_new_task)
```
Retrieves a random batch of stored examples. The `include_new_task` flag controls whether to sample from the current task's stored examples or only from previous tasks.

Sources: [train_continual.py:697-700](), [train_continual.py:735-765]()

---

## Integration with Training Pipeline

The following diagram shows how the replay buffer integrates into the continual learning training loop:

### Replay Buffer Training Flow

```mermaid
flowchart TD
    Start["train_and_evaluate_per_task()"]
    Init["Initialize replay buffer"]
    GenIdx["replay_buffer.gen_batch_index()"]
    TrainLoop["Training Loop<br/>(for each step)"]
    
    CheckTask{"task_id > 0?"}
    GetNew["Get current task batch"]
    SaveToBuffer["replay_buffer.add_example()"]
    
    CheckReplay{"Replay enabled<br/>& task_id > 0?"}
    GetReplay["replay_buffer.get_random_batch()"]
    Concat["Concatenate batches:<br/>current + replay"]
    Train["p_train_step()"]
    
    NextStep["Next step"]
    Done["Task complete"]
    
    Start --> Init
    Init --> GenIdx
    GenIdx --> TrainLoop
    TrainLoop --> GetNew
    GetNew --> SaveToBuffer
    SaveToBuffer --> CheckTask
    CheckTask -->|No| Train
    CheckTask -->|Yes| CheckReplay
    CheckReplay -->|No| Train
    CheckReplay -->|Yes| GetReplay
    GetReplay --> Concat
    Concat --> Train
    Train --> NextStep
    NextStep -->|More steps| TrainLoop
    NextStep -->|Complete| Done
```

Sources: [train_continual.py:696-786]()

---

## Replay Modes and Configuration

### Standard Replay Mode

In standard replay mode, examples from the current task are mixed with examples from the replay buffer:

```python
if replay_buffer and (task_id > 0) and (not review_trick):
    replay_batch = replay_buffer.get_random_batch(
        config.per_device_batch_size,
        config.continual.replay.include_new_task)
    # Concatenate through the batch_size axis
    image_concat = np.concatenate(
        [batch["image"], replay_batch["image"]], axis=1)
    label_concat = np.concatenate(
        [batch["label"], replay_batch["label"]], axis=1)
    batch = {"image": image_concat, "label": label_concat}
```

This effectively doubles the batch size: half from the current task, half from the replay buffer.

Sources: [train_continual.py:752-762]()

### Review Trick Mode

The "review trick" is an alternative replay strategy where the model trains on current task data first, then has a separate "review session" training only on replayed examples:

```python
in_train_session = (step < initial_step + num_train_steps)
in_review_session = (step >= initial_step + num_train_steps)
```

**Review session characteristics:**
- Occurs after standard training on current task
- Uses only replayed examples (no current task data mixed in)
- Has separate epoch and step counting
- Class masking is disabled during review

Configuration parameters for review mode:
- `config.continual.num_review_steps`: Total review steps
- `config.continual.num_review_epochs`: Number of review epochs
- Calculated automatically if `num_review_steps == -1`

Sources: [train_continual.py:616-630](), [train_continual.py:711-731](), [train_continual.py:763-765]()

---

## Storage and Sampling Strategy

### Storage Mechanism

Examples are stored during the first `num_savable_steps` of training on each task:

```python
num_savable_steps = class_stats_list[task_id][0] // global_batch_size

if replay_buffer and (relative_step < num_savable_steps):
    replay_buffer.add_example(task_id, relative_step, batch)
```

The buffer stores:
- **Images**: Raw image tensors
- **Labels**: Class labels (one-hot or integer format)
- **Task metadata**: Task ID for each example

Sources: [train_continual.py:700](), [train_continual.py:735-750]()

### Batch Index Pre-generation

Before training each task, the buffer pre-generates batch indices for efficient sampling:

```python
replay_buffer.gen_batch_index(
    num_total_samples=class_stats_list[task_id][0],
    per_device_bs=config.per_device_batch_size)
```

This optimization avoids repeated random sampling overhead during training.

Sources: [train_continual.py:696-699]()

---

## Configuration Reference

### Enabling Replay

Replay is controlled through the continual learning configuration:

```python
config.continual.replay = True  # Enable replay buffer
```

### Replay-Related Configuration Options

| Configuration Parameter | Purpose | Location in Code |
|------------------------|---------|------------------|
| `config.continual.replay` | Enable/disable replay buffer | [train_continual.py:961]() |
| `config.continual.replay.include_new_task` | Whether to sample from current task | [train_continual.py:755]() |
| `config.continual.replay.logits_replay` | Use logits instead of raw examples (not shown in provided code) | Referenced in comments |
| `config.continual.replay_no_mask` | Control class masking behavior | [train_continual.py:274]() |
| `config.continual.replay_reverse_mask` | Reverse masking for replay examples | [train_continual.py:279-281]() |
| `config.continual.num_review_steps` | Steps in review session | [train_continual.py:617]() |
| `config.continual.num_review_epochs` | Epochs in review session | [train_continual.py:618]() |

Sources: [train_continual.py:274-281](), [train_continual.py:616-630](), [train_continual.py:752-765]()

---

## Class Masking with Replay

### Standard Masking

During training with replay, class masking ensures the model only predicts over valid classes. The masking behavior differs for current and replay batches:

```python
if config.continual.get("replay_no_mask"):
    # Mask only for current task examples (first half of batch)
    logits = jax.ops.index_update(
        logits, jax.ops.index[:config.per_device_batch_size, not_mask],
        -jnp.inf)
    if config.continual.get("replay_reverse_mask"):
        # Reverse mask for replay examples (second half of batch)
        logits = logits.at[config.per_device_batch_size:,
                           class_mask].set(-jnp.inf)
```

**Masking strategies:**
1. **Standard**: Mask all non-current classes for entire batch
2. **Replay no mask**: Mask non-current classes only for current task examples
3. **Reverse mask**: Additionally mask current task classes for replay examples

This prevents gradient conflicts when examples from different tasks are mixed.

Sources: [train_continual.py:272-283]()

---

## Replay Buffer Workflow Diagram

The following diagram maps the replay buffer lifecycle to specific code locations:

### Replay Buffer Code Flow

```mermaid
sequenceDiagram
    participant Main as train_and_evaluate()
    participant Task as train_and_evaluate_per_task()
    participant Buffer as ReplayBuffer
    participant Train as p_train_step()
    
    Main->>Main: Check config.continual.replay
    Main->>Buffer: Initialize ReplayBuffer(continual_config, input_shape)
    Note over Main,Buffer: train_continual.py:963-965
    
    loop For each task
        Main->>Task: train_and_evaluate_per_task(task_id, ...)
        Task->>Buffer: gen_batch_index(num_samples, batch_size)
        Note over Task,Buffer: train_continual.py:697-699
        
        loop For each training step
            Task->>Task: Get current batch from train_iter
            
            alt step < num_savable_steps
                Task->>Buffer: add_example(task_id, step, batch)
                Note over Task,Buffer: train_continual.py:750
            end
            
            alt task_id > 0 and replay enabled
                Task->>Buffer: get_random_batch(batch_size, include_new)
                Note over Task,Buffer: train_continual.py:753-755
                Task->>Task: Concatenate current + replay batches
                Note over Task: train_continual.py:757-762
            end
            
            Task->>Train: p_train_step(state, batch, ...)
        end
    end
```

Sources: [train_continual.py:696-786](), [train_continual.py:960-967]()

---

## Design Considerations

### Why Optional Replay?

The replay buffer is optional because:

1. **Primary methods are rehearsal-free**: L2P and DualPrompt are designed to work without stored examples, relying instead on prompt-based parameter isolation
2. **Comparative analysis**: Enables comparison with rehearsal-based baselines
3. **Hybrid approaches**: Allows exploration of combining prompts with replay
4. **Fair benchmarking**: Provides option to evaluate on same data budget as rehearsal methods

### Memory Efficiency

The replay buffer trades memory for performance:
- **Storage overhead**: Stores actual image tensors and labels
- **Per-device batching**: Batch size is per-device, so total memory scales with device count
- **Configurable size**: Buffer size can be adjusted via configuration

### Split ImageNet-R Challenge

The README emphasizes that Split ImageNet-R is particularly challenging for rehearsal-based methods with small buffers due to significant intra-class diversity. This benchmark motivates the development of rehearsal-free methods like L2P and DualPrompt.

Sources: [README.md:23-28]()

---

## No-Train Mode

The codebase supports a special "no-train" mode that populates the replay buffer without actually training:

```python
if config.get("no_train") and in_train_session:
    # Only update replay buffer, do not train
    if replay_buffer and (relative_step < num_savable_steps):
        batch = jax.tree_map(np.asarray, next(train_iter))
        replay_buffer.add_example(task_id, relative_step, batch)
```

This mode is useful for:
- Pre-populating buffers for experiments
- Debugging buffer storage without training overhead
- Analyzing buffer sampling strategies

Sources: [train_continual.py:733-739]()

---

## Integration Points Summary

The replay buffer integrates with the training pipeline at several key points:

| Integration Point | File Location | Purpose |
|-------------------|---------------|---------|
| Buffer initialization | [train_continual.py:961-967]() | Create buffer instance |
| Index pre-generation | [train_continual.py:696-699]() | Optimize sampling |
| Example storage | [train_continual.py:735-750]() | Store training examples |
| Batch sampling | [train_continual.py:752-765]() | Retrieve replay examples |
| Review session | [train_continual.py:763-765]() | Pure replay training |
| Class masking | [train_continual.py:272-283]() | Handle multi-task gradients |

Sources: [train_continual.py]()

---

## Related Components

- **Training Loop**: See [Training Pipeline](#4.2) for the full training loop where replay integrates
- **Configuration**: See [Common Configuration Parameters](#7.3) for replay configuration options
- **Continual Learning Framework**: See [Continual Learning Framework](#3.3) for the broader context of replay in continual learning

---

# Page: Custom Datasets

# Custom Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [helper/class_stats.py](helper/class_stats.py)
- [libml/input_pipeline.py](libml/input_pipeline.py)

</details>



This page provides a comprehensive guide for adding custom datasets and creating custom continual learning benchmarks in the L2P/DualPrompt framework. It explains the dataset pipeline architecture, required components, and step-by-step procedures for integration.

For information about preparing existing datasets (CIFAR-100, ImageNet-R, CORe50), see [Dataset Preparation](#2.3). For detailed documentation of the input pipeline implementation, see [Input Pipeline](#5.5). For benchmark-specific configurations, see pages [6.1](#6.1) through [6.4](#6.4).

## Overview

The L2P/DualPrompt framework supports flexible dataset integration through a modular pipeline design. Custom datasets can be added by implementing dataset-specific preprocessing functions and continual learning split logic. The system supports both TensorFlow Datasets (TFDS) format and custom dataset loaders.

**Key Components:**
- **Dataset Builder**: TFDS builder or custom loader
- **Preprocessing Functions**: Train and evaluation preprocessing pipelines
- **Split Logic**: Functions to divide datasets into continual learning tasks
- **Filter Functions**: Class-based filtering for task creation
- **Configuration**: Dataset-specific parameters in config files

Sources: [libml/input_pipeline.py:1-985]()

## Dataset Pipeline Architecture

The following diagram illustrates the complete flow from raw datasets to continual learning tasks:

```mermaid
flowchart TB
    subgraph "1. Dataset Source Layer"
        TFDS["TFDS Builder<br/>tfds.builder(dataset_name)"]
        CUSTOM["Custom Builder<br/>tfds.builder_from_directory()"]
    end
    
    subgraph "2. Configuration Layer"
        CONFIG["ConfigDict<br/>config.dataset<br/>config.continual.*"]
        PARAMS["Dataset Parameters<br/>num_tasks, num_classes_per_task<br/>input_size, resize_size"]
    end
    
    subgraph "3. Function Selection Layer"
        GDF["get_dataset_fns()"]
        PREP_TRAIN["preprocess_fn<br/>Training preprocessing"]
        PREP_EVAL["eval_preprocess_fn<br/>Evaluation preprocessing"]
        BATCH_PREP["batch_preprocess_fn<br/>Mixup/CutMix (optional)"]
    end
    
    subgraph "4. Dataset Creation Layer"
        CREATE["create_datasets()"]
        FILTER["filter_fn<br/>class_filter()"]
        SPLIT["deterministic_data.create_dataset()"]
    end
    
    subgraph "5. Continual Learning Layer"
        CL_CREATE["create_continual_datasets()<br/>create_split_imagenet_r()<br/>create_5datasets()<br/>create_core50()<br/>create_gaussian_cifar100()"]
        TASK_LOOP["Task Loop<br/>Generate train_ds_list<br/>Generate eval_ds_list"]
    end
    
    subgraph "6. Output Layer"
        TRAIN_DS["train_ds_list<br/>[tf.data.Dataset]"]
        EVAL_DS["eval_ds_list<br/>[tf.data.Dataset]"]
        STATS["class_stats_list<br/>[(train_count, eval_count)]"]
        MASKS["class_mask_list<br/>[[class_ids]]"]
    end
    
    TFDS --> GDF
    CUSTOM --> GDF
    CONFIG --> GDF
    PARAMS --> GDF
    
    GDF --> PREP_TRAIN
    GDF --> PREP_EVAL
    GDF --> BATCH_PREP
    
    PREP_TRAIN --> CREATE
    PREP_EVAL --> CREATE
    BATCH_PREP --> CREATE
    FILTER --> CREATE
    
    CREATE --> CL_CREATE
    CL_CREATE --> TASK_LOOP
    
    TASK_LOOP --> TRAIN_DS
    TASK_LOOP --> EVAL_DS
    TASK_LOOP --> STATS
    TASK_LOOP --> MASKS
```

Sources: [libml/input_pipeline.py:78-514](), [libml/input_pipeline.py:516-597](), [libml/input_pipeline.py:615-985]()

## Dataset Types and Loading

### TFDS-Based Datasets

The framework primarily uses TensorFlow Datasets (TFDS) for standard benchmarks. The `get_dataset_fns()` function handles multiple dataset types:

| Dataset Type | Dataset Names | Split Names | Special Handling |
|-------------|---------------|-------------|------------------|
| ImageNet | `imagenet2012` | `train`, `validation` | Large-scale preprocessing |
| CIFAR | `cifar10`, `cifar100` | `train`, `test` | Small image resizing |
| MNIST Family | `mnist`, `fashion_mnist`, `kmnist` | `train`, `test` | Grayscale to RGB conversion |
| SVHN | `svhn_cropped` | `train`, `test` | Similar to CIFAR |
| ImageNet-R | `imagenet_r` | `test` | Label remapping required |
| CORe50 | `core50_s*`, `core50_test` | `train` | Custom TFDS directory |
| NotMNIST | `not_mnist` | `train` (split 80/20) | Custom TFDS directory |
| DomainNet | `domainnet/*` | `train`, `test` | Multiple domain variants |

Sources: [libml/input_pipeline.py:95-160](), [libml/input_pipeline.py:160-237](), [libml/input_pipeline.py:239-321](), [libml/input_pipeline.py:322-407](), [libml/input_pipeline.py:409-500]()

### Custom Dataset Loaders

For datasets not available in TFDS, use `tfds.builder_from_directory()`:

**CORe50 Example:**
```python
# From libml/input_pipeline.py:161-163
root_path = "PATH_TO_CORE50"
dataset_builder = tfds.core.read_only_builder.builder_from_directory(
    os.path.join(root_path, config.dataset, "1.0.0"))
```

**NotMNIST Example:**
```python
# From libml/input_pipeline.py:326-328
root_path = "PATH_TO_NOT_MNIST"
dataset_builder = tfds.builder_from_directory(
    os.path.join(root_path, config.dataset, "1.0.0"))
```

Sources: [libml/input_pipeline.py:161-163](), [libml/input_pipeline.py:326-328]()

## Adding a New Dataset Type

### Step 1: Prepare Dataset in TFDS Format

If your dataset is not already in TFDS, you need to create a TFDS-compatible directory structure:

1. Create dataset builder following TFDS documentation
2. Generate dataset in read-only builder format
3. Place in accessible directory (e.g., `/path/to/my_dataset/1.0.0/`)

### Step 2: Extend `get_dataset_fns()`

Add handling for your dataset in the `get_dataset_fns()` function. The following diagram shows the decision flow:

```mermaid
flowchart TD
    START["get_dataset_fns(config)"]
    
    CHECK_DS{"Dataset Type?"}
    
    IMAGENET["ImageNet Branch<br/>lines 95-159"]
    CORE50["CORe50 Branch<br/>lines 160-237"]
    CIFAR["CIFAR/SVHN/DomainNet<br/>lines 239-321"]
    MNIST["MNIST Family<br/>lines 322-407"]
    OTHER["Other/ImageNet-R<br/>lines 409-500"]
    
    BUILDER["Create dataset_builder<br/>tfds.builder() or<br/>builder_from_directory()"]
    
    SPLITS["Define train/test splits<br/>deterministic_data.get_read_instruction()"]
    
    NORM["Set mean/std normalization<br/>or use norm_01"]
    
    RESIZE["Define resize logic<br/>input_size, crop_size"]
    
    PREPROCESS["Create preprocessing functions<br/>preprocess_fn<br/>eval_preprocess_fn"]
    
    AUG{"Augmentation?"}
    
    BATCH_AUG{"Batch Aug?"}
    
    CUSTOM_AUG["get_augment_preprocess()<br/>Apply custom augmentation"]
    
    BATCH_FN["create_mix_augment()<br/>Mixup/CutMix"]
    
    RETURN["Return:<br/>(dataset_builder, train_split,<br/>preprocess_fn, eval_preprocess_fn,<br/>test_split_name, batch_preprocess_fn)"]
    
    START --> CHECK_DS
    CHECK_DS -->|"imagenet"| IMAGENET
    CHECK_DS -->|"core50"| CORE50
    CHECK_DS -->|"cifar/svhn"| CIFAR
    CHECK_DS -->|"mnist"| MNIST
    CHECK_DS -->|"other"| OTHER
    
    IMAGENET --> BUILDER
    CORE50 --> BUILDER
    CIFAR --> BUILDER
    MNIST --> BUILDER
    OTHER --> BUILDER
    
    BUILDER --> SPLITS
    SPLITS --> NORM
    NORM --> RESIZE
    RESIZE --> PREPROCESS
    PREPROCESS --> AUG
    
    AUG -->|"Yes"| CUSTOM_AUG
    AUG -->|"No"| BATCH_AUG
    CUSTOM_AUG --> BATCH_AUG
    
    BATCH_AUG -->|"Yes"| BATCH_FN
    BATCH_AUG -->|"No"| RETURN
    BATCH_FN --> RETURN
```

Sources: [libml/input_pipeline.py:78-514]()

### Step 3: Implement Preprocessing Functions

Each dataset requires two preprocessing functions:

**Training Preprocessing:**
- Decode image from JPEG/PNG
- Apply resizing (if needed)
- Apply augmentation
- Normalize with mean/std or 0-1
- Handle label offset (for multi-dataset scenarios)

**Evaluation Preprocessing:**
- Decode and resize image
- Apply normalization (no augmentation)
- Handle label offset

**Example Pattern (CIFAR-style):**

```python
# Lines 273-279 in input_pipeline.py show the pattern:
def train_preprocess(features):
    image = tf.io.decode_jpeg(features["image"])
    image = tf.image.resize(image, (input_size, input_size))
    features["image"] = tf.io.encode_jpeg(tf.cast(image, tf.uint8))
    if label_offset > 0:
        features["label"] = features["label"] + int(label_offset)
    return preprocess.train_preprocess(features, crop_size)

def eval_preprocess(features, mean, std):
    features["image"] = tf.cast(
        tf.image.resize(features["image"], (input_size, input_size)),
        tf.uint8)
    if label_offset > 0:
        features["label"] = features["label"] + int(label_offset)
    return preprocess.eval_preprocess(features, mean, std, input_size, crop_size)
```

Sources: [libml/input_pipeline.py:273-288](), [libml/input_pipeline.py:357-374]()

### Step 4: Define Dataset Statistics

For class-based filtering to work correctly, add class statistics to [helper/class_stats.py:34-1049]():

```python
CLASS_STATS['my_dataset'] = {
    'train': {x: num_train_examples_per_class for x in range(num_classes)},
    'test': {x: num_test_examples_per_class for x in range(num_classes)}
}
```

Sources: [helper/class_stats.py:34-43]()

## Creating Continual Learning Benchmarks

### Split-Style Benchmarks (Standard)

For datasets where classes are divided into sequential tasks, use the `create_continual_datasets()` pattern:

```mermaid
flowchart LR
    subgraph "Input"
        CONFIG_IN["config.continual.num_tasks<br/>config.continual.num_classes_per_task<br/>config.continual.rand_seed<br/>task_id"]
    end
    
    subgraph "Class Assignment"
        ORDER["class_order = np.arange(total_classes)<br/>Optionally permute with rand_seed"]
        ALLOWED["allowed_classes = range(<br/>task_id * classes_per_task,<br/>(task_id + 1) * classes_per_task)"]
        MASK["class_mask = class_order[allowed_classes]"]
    end
    
    subgraph "Filtering"
        FILTER_FN["filter_fn = functools.partial(<br/>class_filter,<br/>allowed_labels=allowed_labels)"]
        CREATE_DS["create_datasets(config, data_rng, filter_fn)"]
    end
    
    subgraph "Output"
        DS_OUT["train_ds, eval_ds<br/>class_stats<br/>class_mask"]
    end
    
    CONFIG_IN --> ORDER
    ORDER --> ALLOWED
    ALLOWED --> MASK
    MASK --> FILTER_FN
    FILTER_FN --> CREATE_DS
    CREATE_DS --> DS_OUT
```

**Implementation Pattern:**

```python
# Pattern from lines 615-654 in input_pipeline.py
def create_continual_datasets(config, data_rng, task_id):
    num_tasks = config.continual.num_tasks
    num_classes_per_task = config.continual.num_classes_per_task
    rand_seed = config.continual.rand_seed
    
    # Determine class order (fixed or random)
    class_order = np.arange(num_tasks * num_classes_per_task)
    if rand_seed >= 0:
        class_order = np.random.permutation(class_order)
    
    # Determine which classes belong to this task
    allowed_classes = np.arange(
        task_id * num_classes_per_task,
        (task_id + 1) * num_classes_per_task
    )
    class_mask = class_order[allowed_classes]
    allowed_labels = tf.constant(class_order[allowed_classes])
    
    # Create filter function
    filter_fn = functools.partial(class_filter, allowed_labels=allowed_labels)
    
    # Create datasets with filtering
    info, train_ds, eval_ds = create_datasets(config, data_rng, filter_fn)
    
    # Get statistics
    class_stats = get_number_filtered_examples(config.dataset, class_mask)
    
    return info, train_ds, eval_ds, class_stats, class_mask
```

Sources: [libml/input_pipeline.py:615-654]()

### Multi-Dataset Benchmarks (5-Datasets Pattern)

For benchmarks combining multiple datasets as sequential tasks:

```mermaid
flowchart TB
    subgraph "Configuration"
        DS_LIST["dataset_list = [<br/>'cifar10', 'mnist', 'svhn_cropped',<br/>'not_mnist', 'fashion_mnist']"]
        SUBSAMPLE["subsample_rate (optional)"]
    end
    
    subgraph "Task Loop"
        LOOP_START["for i, dataset in enumerate(dataset_list):"]
        SET_DS["config.dataset = dataset_list[i]"]
        OFFSET["label_offset = i * 10"]
        CREATE["create_datasets(config, data_rng,<br/>label_offset, subsample_rate)"]
        MASK_CALC["class_mask = np.arange(i*10, (i+1)*10)"]
        STATS["Get class_stats from info.splits"]
        APPEND["Append to lists"]
    end
    
    subgraph "Output"
        OUT["train_ds_list[5]<br/>eval_ds_list[5]<br/>class_stats_list[5]<br/>class_mask_list[5]"]
    end
    
    DS_LIST --> LOOP_START
    SUBSAMPLE --> CREATE
    LOOP_START --> SET_DS
    SET_DS --> OFFSET
    OFFSET --> CREATE
    CREATE --> MASK_CALC
    MASK_CALC --> STATS
    STATS --> APPEND
    APPEND --> OUT
```

**Key Implementation Details:**

1. **Label Offsetting**: Each dataset's labels are offset by `i * 10` to prevent overlap
2. **Independent Preprocessing**: Each dataset gets its own preprocessing configuration
3. **Consistent Class Masks**: Each task has `class_mask = np.arange(i*10, (i+1)*10)`

Sources: [libml/input_pipeline.py:786-840]()

### Domain-Based Benchmarks (CORe50 Pattern)

For datasets with multiple sessions/domains but shared test set:

```mermaid
flowchart TB
    subgraph "Setup"
        SESSIONS["train_list = [1, 2, 4, 5, 6, 8, 9, 11]<br/>dataset_list = ['core50_s' + str(i)]"]
        TEST["Create shared test set:<br/>config.dataset = 'core50_test'<br/>config.num_epochs = 1"]
    end
    
    subgraph "Test Set Creation"
        TEST_DS["info, train_ds, _ = create_datasets()<br/>eval_ds_list = [train_ds]"]
        EVAL_STATS["eval_stats = info.splits[...].num_examples"]
    end
    
    subgraph "Training Set Loop"
        TRAIN_LOOP["for i, _ in enumerate(dataset_list):"]
        SET_TRAIN["config.dataset = dataset_list[i]<br/>config.num_epochs = original_num_epoch"]
        CREATE_TRAIN["create_datasets(config, data_rng, subsample_rate)"]
        CLASS_STATS["class_stats = [train_examples, eval_stats]"]
        MASK["class_mask = np.arange(50)  # All classes"]
    end
    
    subgraph "Output"
        OUT["train_ds_list[8]<br/>eval_ds_list[1]  # Shared test<br/>class_stats_list[8]<br/>class_mask_list[8]"]
    end
    
    SESSIONS --> TEST
    TEST --> TEST_DS
    TEST_DS --> EVAL_STATS
    EVAL_STATS --> TRAIN_LOOP
    TRAIN_LOOP --> SET_TRAIN
    SET_TRAIN --> CREATE_TRAIN
    CREATE_TRAIN --> CLASS_STATS
    CLASS_STATS --> MASK
    MASK --> OUT
```

Sources: [libml/input_pipeline.py:844-891]()

### Gaussian-Scheduled Benchmarks

For smooth class transitions using Gaussian distributions:

```mermaid
flowchart TB
    subgraph "Schedule Generation"
        GAUSS["gaussian_schedule(rng, num_classes=100,<br/>num_tasks=200, step_per_task=5)"]
        PEAKS["peaks = evenly spaced over schedule_length"]
        SAMPLE["For each episode:<br/>Sample classes with Gaussian probability<br/>centered at current position"]
        SCHEDULE["schedule = [{'label_set': lbls, 'n_batches': episode_length}]"]
    end
    
    subgraph "Test Set"
        TEST["Create single test set<br/>with all classes"]
    end
    
    subgraph "Task Loop"
        LOOP["for episode in schedule:"]
        LABELS["allowed_labels = episode['label_set']"]
        FILTER["filter_fn = class_filter(allowed_labels)"]
        CREATE_TASK["create_datasets(config, data_rng, filter_fn)"]
        STATS["class_stats based on:<br/>num_train_steps_per_task or<br/>filtered examples"]
    end
    
    subgraph "Output"
        OUT["train_ds_list[num_tasks]<br/>eval_ds_list[1]  # Shared<br/>class_stats_list[num_tasks]<br/>class_mask_list[num_tasks]"]
    end
    
    GAUSS --> PEAKS
    PEAKS --> SAMPLE
    SAMPLE --> SCHEDULE
    SCHEDULE --> TEST
    TEST --> LOOP
    LOOP --> LABELS
    LABELS --> FILTER
    FILTER --> CREATE_TASK
    CREATE_TASK --> STATS
    STATS --> OUT
```

**Gaussian Function:**

```python
# From lines 896-899
def gaussian(peak, width, x):
    """Gaussian schedule, credit to: https://arxiv.org/abs/2105.13327."""
    out = jnp.exp(-((x - peak)**2 / (2 * width**2)))
    return out
```

Sources: [libml/input_pipeline.py:896-984]()

## Class Filtering Mechanism

The `class_filter()` function is the core mechanism for creating task-specific datasets:

```mermaid
flowchart LR
    subgraph "Input"
        BATCH["x = {'image': ..., 'label': ...}"]
        ALLOWED["allowed_labels = tf.constant([class_ids])"]
    end
    
    subgraph "Filtering Logic"
        EXTRACT["label = x['label']"]
        COMPARE["isallowed = tf.equal(allowed_labels, label)"]
        REDUCE["reduced = tf.reduce_sum(tf.cast(isallowed, float32))"]
        CHECK["return tf.greater(reduced, 0.)"]
    end
    
    subgraph "Output"
        KEEP["True = Keep sample<br/>False = Filter out"]
    end
    
    BATCH --> EXTRACT
    ALLOWED --> COMPARE
    EXTRACT --> COMPARE
    COMPARE --> REDUCE
    REDUCE --> CHECK
    CHECK --> KEEP
```

**Implementation:**

```python
# From lines 599-612
def class_filter(x, allowed_labels):
    """Filter function to keep only specific classes in a dataset.
    
    Args:
        x: A batch of data. Has keys "image" and "label".
        allowed_labels: Specific classes to keep. In the format of tf.constant.
    
    Returns:
        A boolean tf vector indication which samples to keep.
    """
    label = x["label"]
    isallowed = tf.equal(allowed_labels, tf.cast(label, allowed_labels.dtype))
    reduced = tf.reduce_sum(tf.cast(isallowed, tf.float32))
    return tf.greater(reduced, tf.constant(0.))
```

Sources: [libml/input_pipeline.py:599-612]()

## Complete Integration Example

The following diagram shows how to add a complete custom continual learning benchmark:

```mermaid
flowchart TB
    subgraph "1. Dataset Preparation"
        PREPARE["Convert dataset to TFDS format<br/>or use builder_from_directory()"]
    end
    
    subgraph "2. Extend get_dataset_fns()"
        CHECK["Add elif condition for dataset name"]
        BUILDER["Create dataset_builder"]
        SPLITS["Define train/test split logic"]
        PREPROCESS["Define preprocessing functions"]
        MEAN_STD["Set normalization parameters"]
    end
    
    subgraph "3. Add to class_stats.py"
        STATS["CLASS_STATS['my_dataset'] = {<br/>'train': {...},<br/>'test': {...}<br/>}"]
    end
    
    subgraph "4. Create Benchmark Function"
        FUNCTION["def create_my_benchmark(config, rng):"]
        LOOP["Loop over tasks/sessions"]
        FILTER_CREATE["Create filter_fn + create_datasets()"]
        COLLECT["Collect train_ds_list, eval_ds_list,<br/>class_stats_list, class_mask_list"]
        RETURN_DATA["return rng, train_ds_list, eval_ds_list,<br/>class_stats_list, class_mask_list"]
    end
    
    subgraph "5. Configuration File"
        CONFIG["Create configs/my_benchmark.py"]
        SET_DS["config.dataset = 'my_dataset'"]
        SET_CL["config.continual.num_tasks = X<br/>config.continual.num_classes_per_task = Y"]
        SET_SIZES["config.input_size = ...<br/>config.resize_size = ..."]
    end
    
    subgraph "6. Training Integration"
        MAIN["In main.py or train script:<br/>Call create_my_benchmark()"]
        TRAIN["Pass datasets to training loop"]
    end
    
    PREPARE --> CHECK
    CHECK --> BUILDER
    BUILDER --> SPLITS
    SPLITS --> PREPROCESS
    PREPROCESS --> MEAN_STD
    MEAN_STD --> STATS
    STATS --> FUNCTION
    FUNCTION --> LOOP
    LOOP --> FILTER_CREATE
    FILTER_CREATE --> COLLECT
    COLLECT --> RETURN_DATA
    RETURN_DATA --> CONFIG
    CONFIG --> SET_DS
    SET_DS --> SET_CL
    SET_CL --> SET_SIZES
    SET_SIZES --> MAIN
    MAIN --> TRAIN
```

Sources: [libml/input_pipeline.py:78-985](), [helper/class_stats.py:19-31]()

## Special Considerations

### Label Remapping

Some datasets require label remapping, such as ImageNet-R which uses a subset of ImageNet classes:

```python
# Pattern from lines 441-448 and 457-464
if config.dataset == "imagenet_r":
    label_augment_last_dim = tf.expand_dims(features["label"], -1)
    converted_label = tf.gather_nd(IR_LABEL_MAP_TF, label_augment_last_dim)
    features["label"] = converted_label
```

Sources: [libml/input_pipeline.py:441-448](), [libml/input_pipeline.py:457-464]()

### Grayscale to RGB Conversion

MNIST-family datasets require grayscale to RGB conversion when using ImageNet-pretrained models:

```python
# Pattern from lines 357-361
def train_preprocess(features):
    image = tf.io.decode_jpeg(features["image"])
    image = tf.image.grayscale_to_rgb(image)  # Convert to 3 channels
    image = tf.image.resize(image, (input_size, input_size))
    features["image"] = tf.io.encode_jpeg(tf.cast(image, tf.uint8))
    # ...
```

Sources: [libml/input_pipeline.py:357-374]()

### Subsampling Support

All benchmark functions support subsampling for faster experimentation:

```python
# Pattern used throughout
subsample_rate = int(config.get("subsample_rate", -1))
if subsample_rate > 0:
    train_split_name = f"train[:{subsample_rate}%]"
else:
    train_split_name = "train"
```

Sources: [libml/input_pipeline.py:97-98](), [libml/input_pipeline.py:801]()

### Reverse Task Order

Support reverse task ordering for ablation studies:

```python
# Pattern from lines 628-629
if config.reverse_task:
    task_id = config.continual.num_tasks - task_id - 1
```

Sources: [libml/input_pipeline.py:628-629](), [libml/input_pipeline.py:673-678]()

## Testing Your Custom Dataset

After implementing your custom dataset, verify the integration:

1. **Check dataset loading**: Ensure `dataset_builder.info` shows correct number of examples
2. **Verify class filtering**: Confirm correct classes appear in each task
3. **Test preprocessing**: Visualize preprocessed images to ensure correctness
4. **Validate statistics**: Check `class_stats_list` matches expected counts
5. **Run single task**: Train on one task to verify data pipeline works
6. **Run full benchmark**: Execute complete continual learning sequence

## Best Practices

1. **Use deterministic data loading**: Always use `deterministic_data.create_dataset()` to ensure reproducibility
2. **Maintain consistent splits**: Use `deterministic_data.get_read_instruction_for_host()` for distributed training
3. **Handle label offsets**: Apply `label_offset` when combining multiple datasets
4. **Cache appropriately**: Only cache small datasets; avoid caching large ones like ImageNet
5. **Document normalization**: Clearly specify mean/std values used for normalization
6. **Test class filtering**: Verify `class_filter()` returns correct examples
7. **Preserve determinism**: Use configuration RNG seeds, not Python's random module

Sources: [libml/input_pipeline.py:516-597](), [libml/input_pipeline.py:43-76]()

---

# Page: Checkpoint Management

# Checkpoint Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libml/utils_vit.py](libml/utils_vit.py)
- [train_continual.py](train_continual.py)

</details>



This document explains how the L2P/DualPrompt system manages checkpoints, including loading pretrained Vision Transformer models, adapting parameters for continual learning, and saving/restoring task-specific checkpoints. Checkpoint management is critical for enabling continual learning by preserving learned prompts and model state across sequential tasks.

For information about model architecture and initialization, see [Model Architecture](#4.1). For configuration parameters related to checkpoints, see [Common Configuration Parameters](#7.3).

## Overview

The checkpoint management system handles three primary responsibilities:

1. **Pretrained Model Loading**: Loading and adapting pretrained ViT models from `.npz` files
2. **Parameter Adaptation**: Rescaling position embeddings and initializing prompt parameters to match the target model structure
3. **Task Checkpoint Management**: Saving and restoring model state at task boundaries during continual learning

The system uses two checkpoint formats:
- **NumPy `.npz` files**: For pretrained ViT models (e.g., `ViT-B_16.npz`)
- **Flax checkpoints**: For task-specific state saved during continual learning

```mermaid
graph TB
    subgraph "Pretrained Checkpoint Loading"
        NPZ["Pretrained .npz File<br/>(ViT-B_16.npz)"]
        LOAD["load()<br/>libml/utils_vit.py"]
        INSPECT["inspect_params()<br/>Parameter Validation"]
        ADAPT["load_pretrained()<br/>Adaptation Logic"]
    end
    
    subgraph "Parameter Adaptation"
        POSEMB["Position Embedding<br/>Rescaling"]
        PROMPT_INIT["Prompt Parameter<br/>Initialization"]
        HEAD["Classification Head<br/>Reset"]
    end
    
    subgraph "Task Checkpoints"
        CKPT_DIR["checkpoints_task{id}/<br/>Per-Task Directory"]
        SAVE["MultihostCheckpoint.save()<br/>State Persistence"]
        RESTORE["restore_or_initialize()<br/>State Recovery"]
    end
    
    subgraph "Training State"
        STATE["TrainState<br/>step, optimizer, model_state"]
        PARAMS["Model Parameters<br/>Frozen ViT + Learnable Prompts"]
    end
    
    NPZ --> LOAD
    LOAD --> INSPECT
    INSPECT --> ADAPT
    
    ADAPT --> POSEMB
    ADAPT --> PROMPT_INIT
    ADAPT --> HEAD
    
    POSEMB --> PARAMS
    PROMPT_INIT --> PARAMS
    HEAD --> PARAMS
    
    PARAMS --> STATE
    STATE --> SAVE
    SAVE --> CKPT_DIR
    CKPT_DIR --> RESTORE
    RESTORE --> STATE
    
    style ADAPT fill:#e1f5ff
    style STATE fill:#ffe1e1
    style CKPT_DIR fill:#fff4e1
```

**Sources**: [libml/utils_vit.py:1-201](), [train_continual.py:650-658]()

## Loading Pretrained Models

The `load_pretrained()` function in `libml/utils_vit.py` handles loading pretrained ViT checkpoints and adapting them for continual learning tasks.

### Load Process

The loading process follows these steps:

```mermaid
sequenceDiagram
    participant Config as Configuration
    participant Load as load()
    participant Inspect as inspect_params()
    participant Adapt as load_pretrained()
    participant State as TrainState
    
    Config->>Load: pretrained_path
    Load->>Load: Read .npz file
    Load->>Load: recover_tree()<br/>Reconstruct nested dict
    Load-->>Inspect: restored_params
    
    Inspect->>Inspect: _flatten_dict()<br/>Compare keys
    Inspect->>Inspect: Check missing/extra keys
    Inspect-->>Adapt: validated params
    
    Adapt->>Adapt: Reset classification head
    Adapt->>Adapt: Initialize prompt params
    Adapt->>Adapt: Rescale position embeddings
    Adapt-->>State: adapted parameters
```

**Sources**: [libml/utils_vit.py:110-201]()

### Core Loading Functions

| Function | Purpose | Key Operations |
|----------|---------|----------------|
| `load()` | Loads checkpoint from `.npz` file | Reads file, recovers tree structure, converts to Flax format |
| `recover_tree()` | Reconstructs nested dictionary | Splits flat keys on `/`, builds hierarchy |
| `inspect_params()` | Validates parameter consistency | Compares expected vs. loaded keys, handles empty dicts |
| `load_pretrained()` | Main adaptation function | Orchestrates head reset, prompt init, position embedding rescaling |

**Implementation Details**:

The `load()` function reads NumPy checkpoint files and reconstructs the parameter tree:

[libml/utils_vit.py:110-118]()
```
def load(path):
  with gfile.GFile(path, 'rb') as f:
    ckpt_dict = np.load(f, allow_pickle=False)
    keys, values = zip(*list(ckpt_dict.items()))
  params = checkpoints.convert_pre_linen(recover_tree(keys, values))
  if isinstance(params, flax.core.FrozenDict):
    params = params.unfreeze()
  return params
```

The `recover_tree()` function handles hierarchical key reconstruction using `/` as a separator:

[libml/utils_vit.py:81-107]()

**Sources**: [libml/utils_vit.py:110-118](), [libml/utils_vit.py:81-107]()

## Parameter Inspection and Validation

Parameter inspection ensures that loaded checkpoints are compatible with the model architecture, handling cases where parameters may be missing or extra.

### Inspection Process

The `inspect_params()` function compares loaded parameters against expected parameters:

```mermaid
graph LR
    subgraph "Input"
        LOADED["Loaded Parameters<br/>(from checkpoint)"]
        EXPECTED["Expected Parameters<br/>(from model init)"]
    end
    
    subgraph "Flattening"
        FLAT_L["_flatten_dict()<br/>Loaded Keys"]
        FLAT_E["_flatten_dict()<br/>Expected Keys"]
    end
    
    subgraph "Comparison"
        MISSING["Missing Keys<br/>expected - loaded"]
        EXTRA["Extra Keys<br/>loaded - expected"]
        EMPTY["Empty Dict Recovery"]
    end
    
    subgraph "Output"
        VALID["Validated Parameters"]
        ERROR["ValueError<br/>(if fail_if_missing/extra)"]
    end
    
    LOADED --> FLAT_L
    EXPECTED --> FLAT_E
    
    FLAT_L --> MISSING
    FLAT_L --> EXTRA
    FLAT_E --> MISSING
    FLAT_E --> EXTRA
    
    MISSING --> EMPTY
    EMPTY --> VALID
    EXTRA --> VALID
    MISSING --> ERROR
    EXTRA --> ERROR
    
    style ERROR fill:#ffe1e1
    style VALID fill:#e1ffe1
```

**Sources**: [libml/utils_vit.py:46-78]()

### Key Handling Strategies

The inspection system uses flexible strategies for handling parameter mismatches:

| Scenario | Handling | Configuration |
|----------|----------|---------------|
| Missing prompt parameters | Initialize with `init_params` values | `fail_if_missing=False` |
| Extra pretrained parameters | Log and ignore | `fail_if_extra=False` |
| Empty parameter dictionaries | Explicitly reconstruct | FLAX serialization workaround |
| Classification head mismatch | Always reset with `init_params` | Unconditional |

The inspection logic at [libml/utils_vit.py:52-77]() implements these strategies:

- **Missing keys**: Parameters expected but not in checkpoint (e.g., new prompt parameters)
- **Extra keys**: Parameters in checkpoint but not expected (e.g., old classification head)
- **Empty dicts**: Layers without weights that FLAX ignores during serialization

**Sources**: [libml/utils_vit.py:46-78](), [libml/utils_vit.py:29-43]()

## Parameter Adaptation

Parameter adaptation modifies loaded checkpoints to match the target model configuration. The three main adaptation operations are classification head reset, prompt parameter initialization, and position embedding rescaling.

### Classification Head Reset

The classification head is always reset to match the target number of classes:

[libml/utils_vit.py:146-151]()
```
if model_config.get('representation_size') is None:
  if 'pre_logits' in restored_params:
    logging.info('load_pretrained: drop-head variant')
    restored_params.pop('pre_logits')
restored_params['head']['kernel'] = init_params['head']['kernel']
restored_params['head']['bias'] = init_params['head']['bias']
```

This ensures the output layer matches the continual learning task structure (e.g., 100 classes for CIFAR-100, 200 for ImageNet-R).

**Sources**: [libml/utils_vit.py:146-151]()

### Prompt Parameter Initialization

When prompt-based methods are used, prompt parameters are initialized from `init_params` if not present in the checkpoint:

```mermaid
graph TD
    subgraph "Prompt Types"
        SHARED["shared_prompt<br/>G-Prompt in DualPrompt"]
        SPECIFIC["task_specific_prompt<br/>Deprecated"]
        POOL["prompt_pool<br/>E-Prompt Pool"]
    end
    
    subgraph "Initialization Logic"
        CHECK["Check if key in<br/>init_params"]
        EXISTS["Key in restored_params?"]
        INIT["Initialize from init_params"]
        KEEP["Keep restored value"]
    end
    
    subgraph "Prompt Pool Specifics"
        PROMPT_VAL["prompt values<br/>from init_params"]
        KEY_VAL["key values<br/>(if prompt_key=True)"]
    end
    
    SHARED --> CHECK
    SPECIFIC --> CHECK
    POOL --> CHECK
    
    CHECK --> EXISTS
    EXISTS -->|No| INIT
    EXISTS -->|Yes| KEEP
    
    POOL --> PROMPT_VAL
    POOL --> KEY_VAL
    
    style INIT fill:#fff4e1
    style POOL fill:#e1f5ff
```

The initialization code at [libml/utils_vit.py:153-161]() handles three prompt types:

```
for key in ['shared_prompt', 'task_specific_prompt', 'prompt_pool']:
  if key in init_params and (key not in restored_params):
    restored_params[key] = {}
    restored_params[key]['prompt'] = init_params[key]['prompt']
    if key == 'prompt_pool':
      if model_config['prompt_params']['prompt_pool'].prompt_key:
        restored_params[key]['key'] = init_params[key]['key']
```

For prefix-tuning (G-Prompt in DualPrompt), additional initialization:

[libml/utils_vit.py:160-161]()
```
if 'prefix' in init_params and ('reweight' not in restored_params):
  restored_params['prefix'] = init_params['prefix']
```

**Sources**: [libml/utils_vit.py:153-161]()

### Position Embedding Rescaling

Position embeddings must be rescaled when the input image size differs from the pretrained model. This is handled through 2D interpolation:

```mermaid
graph TB
    subgraph "Input Configuration"
        PRETRAIN["Pretrained ViT<br/>posemb shape: (1, N_old, D)"]
        TARGET["Target Model<br/>posemb shape: (1, N_new, D)"]
    end
    
    subgraph "Token Handling"
        CLS["CLS Token<br/>(1, 1, D)"]
        PROMPT["Prompt Tokens<br/>(1, L*K, D)<br/>L=length, K=top_k"]
        GRID["Grid Tokens<br/>(1, gs*gs, D)"]
    end
    
    subgraph "Rescaling Process"
        EXTRACT["Extract grid tokens<br/>posemb[0, 1:]"]
        RESHAPE["Reshape to 2D<br/>(gs_old, gs_old, D)"]
        ZOOM["scipy.ndimage.zoom<br/>zoom factor = gs_new/gs_old"]
        FLATTEN["Flatten to 1D<br/>(gs_new*gs_new, D)"]
    end
    
    subgraph "Reconstruction"
        TILE["Replicate CLS token<br/>for CLS + prompts"]
        CONCAT["Concatenate<br/>[tokens, grid]"]
        FINAL["Final posemb<br/>(1, N_new, D)"]
    end
    
    PRETRAIN --> CLS
    PRETRAIN --> GRID
    TARGET --> PROMPT
    
    GRID --> EXTRACT
    EXTRACT --> RESHAPE
    RESHAPE --> ZOOM
    ZOOM --> FLATTEN
    
    CLS --> TILE
    PROMPT --> TILE
    TILE --> CONCAT
    FLATTEN --> CONCAT
    CONCAT --> FINAL
    
    style ZOOM fill:#fff4e1
    style FINAL fill:#e1ffe1
```

**Position Embedding Rescaling Algorithm**:

The rescaling process at [libml/utils_vit.py:163-198]() follows these steps:

1. **Detect size mismatch**: Compare `posemb.shape` with `posemb_new.shape`
2. **Calculate token count**: Account for CLS token and prompt tokens
3. **Separate tokens**: Split into `posemb_tok` (CLS) and `posemb_grid` (spatial)
4. **Replicate CLS token**: Tile for CLS + prompt tokens if `token_len > 0`
5. **Reshape grid**: Convert to 2D spatial grid `(gs_old, gs_old, D)`
6. **Zoom**: Apply `scipy.ndimage.zoom` with factor `gs_new / gs_old`
7. **Concatenate**: Combine replicated tokens with rescaled grid

Key parameters:
- `gs_old = sqrt(len(posemb_grid))`: Old grid size
- `gs_new = sqrt(ntok_new)`: New grid size  
- `ntok_new`: Adjusted for prompt tokens
- `zoom = (gs_new/gs_old, gs_new/gs_old, 1)`: Preserve embedding dimension

**Example**: If pretrained model uses 14×14 grid (196 patches) and target uses 28×28 grid (784 patches), zoom factor is 2.0.

**Sources**: [libml/utils_vit.py:163-198]()

## Task-Specific Checkpoint Saving

During continual learning, the system saves checkpoints at task boundaries to preserve learned prompt parameters.

### Checkpoint Directory Structure

```
workdir/
├── checkpoints_task0/
│   ├── checkpoint_0
│   ├── checkpoint_1
│   └── ...
├── checkpoints_task1/
│   ├── checkpoint_0
│   ├── checkpoint_1
│   └── ...
└── checkpoints_task{N-1}/
    ├── checkpoint_0
    └── ...
```

Each task gets a separate checkpoint directory created at [train_continual.py:651]():

```
checkpoint_dir = os.path.join(workdir, f"checkpoints_task{task_id}")
```

**Sources**: [train_continual.py:651]()

### Checkpoint Creation and Saving

The checkpoint management uses CLU's `MultihostCheckpoint` for distributed training support:

```mermaid
sequenceDiagram
    participant Task as Task Loop
    participant Config as Configuration
    participant CKPT as MultihostCheckpoint
    participant State as TrainState
    participant Disk as Filesystem
    
    Task->>Config: Check save_last_ckpt_only
    
    alt Save for this task
        Task->>CKPT: MultihostCheckpoint(dir, max_to_keep=2)
        CKPT->>State: restore_or_initialize(state)
        State-->>Task: Restored or fresh state
        
        loop Training Steps
            Task->>Task: train_step()
            
            opt Checkpoint Condition
                Task->>Task: Check step % checkpoint_every_steps<br/>or is_last_step
                Task->>State: unreplicate(state)
                State->>CKPT: save(state)
                CKPT->>Disk: Write checkpoint files
            end
        end
    else Skip checkpoint (not last task)
        Task->>Task: Continue without saving
    end
```

**Checkpoint Saving Logic**:

The code at [train_continual.py:653-658]() conditionally creates checkpoints:

```
if (not config.save_last_ckpt_only) or (
    config.save_last_ckpt_only and
    (task_id == (config.continual.num_tasks - 1))):
  ckpt = checkpoint.MultihostCheckpoint(checkpoint_dir, max_to_keep=2)
  state = ckpt.restore_or_initialize(state)
```

Saving occurs at [train_continual.py:859-865]():

```
if (not config.save_last_ckpt_only) or (
    config.save_last_ckpt_only and
    (task_id == (config.continual.num_tasks - 1))):
  if (step % config.checkpoint_every_steps) == 0 or is_last_step and (
      (task_id + 1) % eval_interval == 0):
    with report_progress.timed("checkpoint"):
      ckpt.save(flax_utils.unreplicate(state))
```

**Configuration Parameters**:

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `save_last_ckpt_only` | Only save checkpoints for final task | False |
| `checkpoint_every_steps` | Save frequency (in steps) | 1000 |
| `max_to_keep` | Number of checkpoints to retain | 2 |

**Sources**: [train_continual.py:653-658](), [train_continual.py:859-865]()

### TrainState Structure

The `TrainState` dataclass contains all information saved in checkpoints:

```mermaid
classDiagram
    class TrainState {
        +int step
        +Optimizer optimizer
        +Any model_state
    }
    
    class Optimizer {
        +target: params
        +state: optimizer_state
        +optimizer_def: definition
    }
    
    class Params {
        +Transformer: ViT parameters
        +head: classification head
        +prompt_pool: E-Prompt pool (if used)
        +shared_prompt: G-Prompt (if used)
        +prefix: prefix parameters (if used)
    }
    
    class ModelState {
        +batch_stats: BatchNorm stats (if used)
    }
    
    TrainState --> Optimizer
    TrainState --> ModelState
    Optimizer --> Params
    
    note for TrainState "Defined at train_continual.py:50-54"
    note for Optimizer "Flax optim.Optimizer"
    note for Params "Frozen ViT + Learnable Prompts"
```

The `TrainState` definition at [train_continual.py:50-54]():

```
@flax.struct.dataclass
class TrainState:
  step: int
  optimizer: flax.optim.Optimizer
  model_state: Any
```

**Key Components**:
- `step`: Current training step (used for resuming)
- `optimizer.target`: Model parameters (frozen ViT + learnable prompts)
- `optimizer.state`: Optimizer state (momentum, Adam moments, etc.)
- `model_state`: Additional state like BatchNorm statistics

**Sources**: [train_continual.py:50-54]()

## Checkpoint Restoration

Checkpoint restoration allows resuming training from a saved state or loading a specific task's learned prompts.

### Restoration Flow

```mermaid
graph TD
    subgraph "Initialization"
        CREATE["create_train_state()<br/>Fresh initialization"]
        INIT_PARAMS["Random init parameters"]
    end
    
    subgraph "Optional Pretrained Loading"
        INIT_CKPT["config.init_checkpoint"]
        LOAD_PRE["utils_vit.load_pretrained()"]
        ADAPTED["Adapted parameters"]
    end
    
    subgraph "Task Checkpoint Restoration"
        CKPT_DIR["checkpoint_dir:<br/>checkpoints_task{id}"]
        RESTORE["ckpt.restore_or_initialize()"]
        CHECK_EXISTS["Checkpoint exists?"]
    end
    
    subgraph "Final State"
        RESTORED["Restored state<br/>(with previous step)"]
        FRESH["Fresh state<br/>(step = 0)"]
    end
    
    CREATE --> INIT_PARAMS
    INIT_PARAMS --> INIT_CKPT
    INIT_CKPT -->|If specified| LOAD_PRE
    LOAD_PRE --> ADAPTED
    ADAPTED --> RESTORE
    INIT_PARAMS -->|No init_checkpoint| RESTORE
    
    RESTORE --> CKPT_DIR
    CKPT_DIR --> CHECK_EXISTS
    CHECK_EXISTS -->|Yes| RESTORED
    CHECK_EXISTS -->|No| FRESH
    
    style RESTORED fill:#e1ffe1
    style FRESH fill:#fff4e1
```

**Restoration Process**:

1. **Initial State Creation**: At [train_continual.py:942-946](), create fresh state:
   ```
   model, state = create_train_state(
       config,
       model_rng,
       input_shape=train_ds.element_spec["image"].shape[1:],
       num_classes=num_total_class)
   ```

2. **Optional Pretrained Loading**: At [train_continual.py:948-950](), load pretrained ViT if specified:
   ```
   if config.get("init_checkpoint"):
     state = utils.load_and_custom_init_checkpoint(
         config=config, init_state=state)
   ```

3. **Task Checkpoint Restoration**: At [train_continual.py:657](), restore or initialize:
   ```
   state = ckpt.restore_or_initialize(state)
   initial_step = int(state.step) + 1
   ```

**Restoration Behavior**:

| Scenario | Result | Use Case |
|----------|--------|----------|
| No checkpoint exists | Uses `state` as-is | First training run |
| Checkpoint exists | Loads saved state | Resume interrupted training |
| `init_checkpoint` specified | Loads pretrained ViT | Start from pretrained model |
| Multiple checkpoints | Loads latest | Automatic recovery |

**Sources**: [train_continual.py:657-658](), [train_continual.py:942-950]()

### Checkpoint Restoration in Practice

**Example 1: Starting from pretrained ViT**
```python
# Configuration
config.init_checkpoint = "path/to/ViT-B_16.npz"
config.save_last_ckpt_only = False

# Step 1: Load pretrained ViT using load_pretrained()
# Step 2: Train task 0, save to checkpoints_task0/
# Step 3: Train task 1, save to checkpoints_task1/
# etc.
```

**Example 2: Resuming interrupted training**
```python
# If training task 2 was interrupted:
# - checkpoints_task0/ contains completed task 0 state
# - checkpoints_task1/ contains completed task 1 state  
# - checkpoints_task2/ contains partial task 2 state

# Restoration automatically:
# - Loads latest checkpoint from checkpoints_task2/
# - Resumes from saved step
# - Continues training task 2
```

**Example 3: Saving only final task**
```python
config.save_last_ckpt_only = True

# Result:
# - Tasks 0 to N-2: No checkpoints saved
# - Task N-1: Checkpoints saved to checkpoints_task{N-1}/
# Useful for: Reducing storage when intermediate states not needed
```

**Sources**: [train_continual.py:653-658]()

## Integration with Training Pipeline

The checkpoint system integrates with the continual learning training loop through several key points:

```mermaid
graph TB
    subgraph "Main Entry Point"
        MAIN["train_and_evaluate()<br/>train_continual.py:923"]
    end
    
    subgraph "Model Initialization"
        CREATE["create_train_state()<br/>Fresh model"]
        INIT["load_pretrained()<br/>If init_checkpoint"]
    end
    
    subgraph "Per-Task Loop"
        TASK["train_and_evaluate_per_task()<br/>train_continual.py:498"]
        CKPT_INIT["MultihostCheckpoint<br/>Create or restore"]
        TRAIN["Training loop"]
        CKPT_SAVE["Save checkpoint<br/>Every N steps or last step"]
    end
    
    subgraph "State Management"
        REPLICATE["flax_utils.replicate()<br/>Distribute across devices"]
        UNREPLICATE["flax_utils.unreplicate()<br/>Gather for saving"]
    end
    
    MAIN --> CREATE
    CREATE --> INIT
    INIT --> TASK
    
    TASK --> CKPT_INIT
    CKPT_INIT --> REPLICATE
    REPLICATE --> TRAIN
    TRAIN --> UNREPLICATE
    UNREPLICATE --> CKPT_SAVE
    CKPT_SAVE --> TASK
    
    style INIT fill:#e1f5ff
    style CKPT_INIT fill:#fff4e1
    style CKPT_SAVE fill:#ffe1e1
```

**Key Integration Points**:

1. **Startup** [train_continual.py:969-984](): Load original ViT for feature extraction (if using CLS embedding key)
2. **Per-Task Entry** [train_continual.py:653-658](): Create checkpoint manager and restore state
3. **Before Distribution** [train_continual.py:662](): Replicate state across devices
4. **During Training** [train_continual.py:862-865](): Periodic checkpoint saves
5. **After Training** [train_continual.py:867](): Unreplicate state for next task

**State Replication**: The system uses `flax_utils.replicate()` and `flax_utils.unreplicate()` to handle multi-device training. Checkpoints are saved in unreplicated form to avoid redundancy.

**Sources**: [train_continual.py:498-870](), [train_continual.py:969-984]()

## Common Checkpoint Operations

### Loading a Saved Task Checkpoint

To load parameters from a previously trained task:

```python
from clu import checkpoint
from libml import utils_vit

# Create checkpoint manager for specific task
checkpoint_dir = "workdir/checkpoints_task2"
ckpt = checkpoint.MultihostCheckpoint(checkpoint_dir)

# Restore state (must have matching model structure)
restored_state = ckpt.restore_or_initialize(initial_state)
```

**Note**: The restored state must match the model structure used during training. Prompts, ViT architecture, and other parameters must be configured identically.

### Extracting Specific Parameters

To extract only certain parameters (e.g., prompt pool):

```python
# Load checkpoint
params = utils_vit.load("workdir/checkpoints_task2/checkpoint_0")

# Extract prompt pool
prompt_pool_params = params['prompt_pool']
# Contains: {'prompt': array(...), 'key': array(...)}

# Extract G-Prompt (if using DualPrompt)
if 'shared_prompt' in params:
    g_prompt = params['shared_prompt']['prompt']
```

### Custom Checkpoint Adaptation

For custom parameter adaptation:

```python
# Load base parameters
restored_params = utils_vit.load(checkpoint_path)

# Custom adaptation
restored_params['custom_layer'] = custom_initialization()

# Inspect against expected structure
adapted_params = utils_vit.inspect_params(
    params=restored_params,
    expected=model_init_params,
    fail_if_extra=False,
    fail_if_missing=False
)
```

**Sources**: [libml/utils_vit.py:46-78](), [libml/utils_vit.py:110-118]()

## Troubleshooting

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| Shape mismatch error | Position embedding size doesn't match | Verify `model_config` image size matches checkpoint |
| Missing prompt keys | Checkpoint doesn't contain prompts | Use `fail_if_missing=False` in `inspect_params()` |
| Out of memory | Too many checkpoints retained | Reduce `max_to_keep` parameter |
| Checkpoint not found | Wrong directory path | Check `checkpoint_dir` construction |

### Debugging Checkpoint Loading

Enable detailed logging to debug checkpoint issues:

```python
from absl import logging
logging.set_verbosity(logging.INFO)

# Will print:
# - "Inspect missing keys: ..."
# - "Inspect extra keys: ..."
# - "load_pretrained: resized variant: X to Y"
# - "load_pretrained: grid-size from X to Y"
```

The logging statements at [libml/utils_vit.py:67-71]() and [libml/utils_vit.py:168-191]() provide detailed information about parameter matching and position embedding rescaling.

**Sources**: [libml/utils_vit.py:67-71](), [libml/utils_vit.py:168-191]()

---

# Page: Visualization and Monitoring

# Visualization and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [train_continual.py](train_continual.py)

</details>



This page covers the visualization and monitoring capabilities in the L2P/DualPrompt codebase, including TensorBoard integration, tracked metrics, and how to interpret the results of continual learning experiments. For general evaluation concepts, see [Evaluation System](#4.4). For configuration of metrics, see [Common Configuration Parameters](#7.3).

## Overview

The codebase uses [CLU (Common Loop Utils)](https://github.com/google/CommonLoopUtils) metric writers to log training and evaluation metrics to TensorBoard. Monitoring occurs at three levels:

1. **Per-step training metrics** - Loss, accuracy, learning rate, gradients
2. **Periodic evaluation metrics** - Accuracy on all tasks seen so far
3. **End-of-task continual learning metrics** - Forgetting, backward transfer, accuracy matrix

All metrics are written to a working directory specified via the `--workdir` flag and can be visualized in real-time using TensorBoard.

**Sources:** [README.md:79-92](), [train_continual.py:25-28]()

---

## TensorBoard Setup

### Launching TensorBoard

After starting a training run with a specified working directory, launch TensorBoard to visualize results:

```bash
# If workdir was ./cifar100_l2p
tensorboard --logdir ./cifar100_l2p
```

The TensorBoard interface will be available at `http://localhost:6006` by default.

### Working Directory Structure

The working directory contains:

- **Checkpoints**: `checkpoints_task{task_id}/` subdirectories for each task
- **TensorBoard logs**: Event files written by the metric writer
- **Hyperparameters**: Logged once at the start of training

**Sources:** [README.md:79-84](), [train_continual.py:651-657](), [train_continual.py:952-954]()

---

## Metrics System Architecture

```mermaid
graph TD
    subgraph "Training Loop"
        TS["train_step()<br/>[train_continual.py:166-335]"]
        TM["TrainMetrics<br/>Collection"]
    end
    
    subgraph "Evaluation Loop"
        ES["eval_step()<br/>[train_continual.py:338-417]"]
        ETN["evaluate_tasks_till_now()<br/>[train_continual.py:420-495]"]
        EM["EvalMetrics<br/>Collection per task"]
    end
    
    subgraph "Metric Writer System"
        MW["metric_writers.create_default_writer()<br/>[train_continual.py:952-954]"]
        WS["writer.write_scalars()"]
        WH["writer.write_histograms()"]
        WHP["writer.write_hparams()"]
    end
    
    subgraph "TensorBoard Output"
        TB["TensorBoard UI"]
        SCALARS["Scalar Metrics"]
        HISTO["Histograms"]
        HPARAMS["Hyperparameters"]
    end
    
    TS --> TM
    TM --> WS
    ES --> EM
    ETN --> ES
    EM --> WS
    
    WS --> MW
    WH --> MW
    WHP --> MW
    
    MW --> TB
    TB --> SCALARS
    TB --> HISTO
    TB --> HPARAMS
```

**Metric Flow Diagram**

This diagram shows how metrics flow from training/evaluation functions through the CLU metric writers to TensorBoard.

**Sources:** [train_continual.py:149-164](), [train_continual.py:338-417](), [train_continual.py:798-857]()

---

## Training Metrics

### TrainMetrics Collection

The `TrainMetrics` class tracks per-step training statistics:

| Metric | Type | Description |
|--------|------|-------------|
| `train_accuracy` | `metrics.Accuracy` | Training accuracy for current batch |
| `learning_rate` | `metrics.LastValue` | Current learning rate |
| `loss` | `metrics.Average` | Average cross-entropy loss |
| `loss_std` | `metrics.Std` | Standard deviation of loss |
| `l2_grads` | `metrics.Average` | L2 norm of gradients |

These metrics are computed in `train_step()` and aggregated across multiple steps before being written to TensorBoard.

**Sources:** [train_continual.py:157-163](), [train_continual.py:329-334]()

### Writing Training Metrics

Training metrics are written to TensorBoard at configurable intervals:

```python
# Write training metrics periodically
if (relative_step % summary_step_div == 0) or is_last_step:
    train_summary_step = relative_step // summary_step_div + task_id * config.num_epochs
    writer.write_scalars(train_summary_step, train_metrics.compute())
    writer.write_scalars(train_summary_step, {"task_id": task_id})
    train_metrics = None
```

The `summary_step_div` controls the granularity of logging. For epoch-based logging, it equals `steps_per_epoch`. For step-based logging, it equals 1.

**Sources:** [train_continual.py:798-802](), [train_continual.py:606-614]()

### Gradient Monitoring

The L2 norm of gradients is always computed for debugging, even if gradient clipping is disabled:

```python
# Compute l2 grad always for training debugging.
grads, _ = jax.tree_flatten(grad)
l2_g = jnp.sqrt(sum([jnp.vdot(p, p) for p in grads]))
```

This metric helps detect gradient explosion or vanishing gradients during training.

**Sources:** [train_continual.py:308-310]()

---

## Evaluation Metrics

### EvalMetrics Collection

The `EvalMetrics` class tracks evaluation statistics per task:

| Metric | Type | Description |
|--------|------|-------------|
| `accuracy` | `metrics.Accuracy` | Evaluation accuracy |
| `eval_loss` | `metrics.Average` | Average evaluation loss |

For continual learning, multiple `EvalMetrics` instances are maintained - one for each task in `EvalMetrics_list`.

**Sources:** [train_continual.py:150-153](), [train_continual.py:408-413]()

### Periodic Evaluation

During training, the system periodically evaluates on all tasks seen so far using `evaluate_tasks_till_now()`:

```python
eval_metrics_list, prompt_idx_list = evaluate_tasks_till_now(
    task_id,
    model,
    state,
    eval_ds_list,
    class_mask_list,
    config.num_eval_steps,
    config.continual.eval_task_inc,
    config.get("prompt_histogram"),
    original_vit_model=original_vit_model,
    original_vit_params=original_vit_params)
```

This returns a list of metrics - one for each task from 0 to `task_id`.

**Sources:** [train_continual.py:817-827](), [train_continual.py:420-495]()

### Writing Evaluation Metrics

Each task's evaluation metrics are written with a unique suffix:

```python
avg_acc, count = 0, 0
for i, eval_metrics in enumerate(eval_metrics_list):
    res_to_write = eval_metrics.compute()
    writer.write_scalars(summary_step, res_to_write)
    count += 1
    avg_acc += res_to_write[f"accuracy_{i}"]
writer.write_scalars(summary_step, {"avg_acc": avg_acc / count})
```

Metrics appear in TensorBoard as `accuracy_0`, `accuracy_1`, etc., where the suffix indicates the task ID.

**Sources:** [train_continual.py:834-840]()

---

## Continual Learning Metrics

### Key Metrics Overview

| Metric | Description | Formula |
|--------|-------------|---------|
| `accuracy_n` | Accuracy on task n after training on task n | Diagonal of accuracy matrix |
| `avg_acc` | Average accuracy across all evaluated tasks | Mean of current column |
| `forgetting` | Average forgetting of previous tasks | `mean(max(acc_matrix[i,:]) - acc_matrix[i,cur_task])` |
| `backward` | Average backward transfer | `mean(acc_matrix[:cur_task, cur_task] - diagonal[:cur_task])` |
| `learning_acc` | Average of diagonal entries | `mean(diagonal[:cur_task+1])` |

These metrics follow the conventions from continual learning literature and are computed from the **accuracy matrix**.

**Sources:** [README.md:85-91](), [train_continual.py:843-857]()

### Accuracy Matrix

The accuracy matrix is a critical data structure for tracking performance across tasks:

```mermaid
graph LR
    subgraph "Accuracy Matrix Structure"
        AM["acc_matrix[i, j]<br/>Shape: [num_tasks, num_tasks]"]
        
        ROW["Row i = Task i<br/>(which task to evaluate)"]
        COL["Column j = After training task j<br/>(when to evaluate)"]
        
        DIAG["Diagonal[i] = accuracy_i<br/>(task i accuracy after training task i)"]
        
        AM --> ROW
        AM --> COL
        AM --> DIAG
    end
    
    subgraph "Initialization and Updates"
        INIT["Initialized as zeros<br/>[train_continual.py:957-958]"]
        UPDATE["Updated end-of-task<br/>[train_continual.py:842-846]"]
    end
    
    INIT --> AM
    UPDATE --> AM
```

**Accuracy Matrix Structure**

**Example:**

After training task 2 (tasks 0, 1, 2 have been seen):

```
acc_matrix = [
    [0.85, 0.80, 0.78],  # Task 0 accuracy: trained on 0, after 1, after 2
    [0.00, 0.90, 0.87],  # Task 1 accuracy: -, trained on 1, after 2
    [0.00, 0.00, 0.92],  # Task 2 accuracy: -, -, trained on 2
]
```

**Sources:** [train_continual.py:957-958](), [train_continual.py:842-846]()

### Computing Forgetting Metrics

Forgetting metrics are computed at the end of each task:

```python
for i, eval_metrics in enumerate(eval_metrics_list):
    res_to_write = eval_metrics.compute()
    # row -> task_id; col -> current task
    acc_matrix[i, task_id] = res_to_write[f"accuracy_{i}"]

diagonal = np.diag(acc_matrix)
if task_id > 0:
    forgetting = np.mean((np.max(acc_matrix, axis=1) - 
                         acc_matrix[:, task_id])[:task_id])
    backward = np.mean((acc_matrix[:, task_id] - diagonal)[:task_id])
    writer.write_scalars(summary_step, {
        "forgetting": forgetting,
        "backward": backward
    })
learning_acc = np.mean(diagonal[:(task_id + 1)])
writer.write_scalars(summary_step, {"learning_acc": learning_acc})
```

- **Forgetting**: How much accuracy dropped from the best performance on previous tasks
- **Backward Transfer**: Whether training on later tasks improved performance on earlier tasks (usually negative, indicating forgetting)
- **Learning Accuracy**: Average of diagonal entries, representing the model's ability to learn new tasks

**Sources:** [train_continual.py:842-857]()

---

## Prompt Selection Histograms

### Enabling Histogram Tracking

To track which prompts are selected during evaluation, set `prompt_histogram: True` in the configuration. This causes `eval_step()` to return prompt indices in addition to metrics.

**Sources:** [train_continual.py:344](), [train_continual.py:414-417]()

### Histogram Collection

When enabled, `evaluate_tasks_till_now()` collects prompt indices for each example:

```python
if return_prompt_id:
    metrics_update = flax_utils.unreplicate(res[0])
    prompt_idx = res[1]
    prompt_idx_cur_task.append(prompt_idx)
else:
    metrics_update = flax_utils.unreplicate(res)
```

These indices are then concatenated across all evaluation batches for each task.

**Sources:** [train_continual.py:476-481](), [train_continual.py:490-491]()

### Writing Histograms to TensorBoard

Prompt histograms are written with task-specific names:

```python
for i, prompt_idx in enumerate(prompt_idx_list):
    writer.write_histograms(
        summary_step, 
        {f"histogram_{i}": prompt_idx},
        {f"histogram_{i}": config.prompt_pool_param.pool_size})
```

In TensorBoard, these appear as `histogram_0`, `histogram_1`, etc., showing the distribution of selected prompts for each task. This helps visualize:

- **Prompt specialization**: Whether certain prompts are used exclusively for specific tasks
- **Prompt sharing**: Whether prompts are shared across tasks
- **Diversity**: Whether the prompt selection is diverse or concentrated

**Sources:** [train_continual.py:829-832]()

---

## Monitoring Configuration

### Evaluation Frequency

Control how often evaluation occurs:

```python
# Configuration options
config.eval_every_steps = -1  # If -1, use eval_per_epochs instead
config.eval_per_epochs = 1    # Evaluate every N epochs

# Computed evaluation interval
if config.eval_every_steps == -1 or config.get("eval_per_epochs"):
    eval_every_steps = steps_per_epoch * config.get("eval_per_epochs", 1)
    summary_step_div = steps_per_epoch
else:
    eval_every_steps = config.eval_every_steps
    summary_step_div = 1
```

Setting `eval_every_steps = -1` and `eval_per_epochs = 1` evaluates once per epoch (recommended for clarity in TensorBoard).

**Sources:** [train_continual.py:608-614]()

### Checkpoint Frequency

Control checkpoint saving with:

```python
config.checkpoint_every_steps = 1000  # Save every N steps
config.save_last_ckpt_only = False    # Only save checkpoint after final task
```

Checkpoints are saved when:
- `(step % checkpoint_every_steps) == 0`, OR
- It's the last step of a task

**Sources:** [train_continual.py:859-865]()

### Summary Step Calculation

The `summary_step` is a global counter that advances only when metrics are written:

```python
if (in_train_session and (step % eval_every_steps == 0)) or \
   (in_review_session and ((step - initial_step - num_train_steps + 1) % 
                           eval_every_review_steps == 0)):
    summary_step += 1
    write_flag = True
```

This ensures that TensorBoard plots show a consistent x-axis across tasks, rather than absolute training steps.

**Sources:** [train_continual.py:789-796](), [train_continual.py:46-47]()

---

## Metric Interpretation Guide

```mermaid
graph TD
    subgraph "TensorBoard Metrics Guide"
        TRAIN["Training Metrics<br/>(logged every epoch)"]
        EVAL["Evaluation Metrics<br/>(logged at eval intervals)"]
        CL["Continual Learning Metrics<br/>(logged end-of-task)"]
    end
    
    subgraph "Training Metrics Details"
        TR_ACC["train_accuracy<br/>Should increase over epochs"]
        TR_LOSS["loss<br/>Should decrease over epochs"]
        TR_LR["learning_rate<br/>Follows schedule"]
        TR_GRAD["l2_grads<br/>Monitor for explosion"]
    end
    
    subgraph "Evaluation Metrics Details"
        EV_ACC["accuracy_0, accuracy_1, ...<br/>Track per-task accuracy"]
        EV_AVG["avg_acc<br/>Average across all tasks"]
    end
    
    subgraph "Continual Learning Details"
        CL_DIAG["accuracy_n (diagonal)<br/>Learning ability on new tasks"]
        CL_FORG["forgetting<br/>Should be minimized"]
        CL_BACK["backward<br/>Negative = forgetting"]
        CL_LEARN["learning_acc<br/>Overall learning capability"]
    end
    
    TRAIN --> TR_ACC
    TRAIN --> TR_LOSS
    TRAIN --> TR_LR
    TRAIN --> TR_GRAD
    
    EVAL --> EV_ACC
    EVAL --> EV_AVG
    
    CL --> CL_DIAG
    CL --> CL_FORG
    CL --> CL_BACK
    CL --> CL_LEARN
```

**TensorBoard Metrics Interpretation Guide**

### Healthy Training Indicators

| Metric | Expected Behavior | Warning Signs |
|--------|-------------------|---------------|
| `train_accuracy` | Steady increase to 70-90% | Stagnation or oscillation |
| `loss` | Steady decrease | Sudden spikes or NaN |
| `l2_grads` | Stable, moderate values | Very large (>100) or very small (<0.001) |
| `learning_rate` | Follows warmup/decay schedule | Unexpected jumps |

### Continual Learning Performance

| Scenario | `forgetting` | `learning_acc` | Interpretation |
|----------|--------------|----------------|----------------|
| Strong baseline | Low (<0.05) | High (>0.85) | Good continual learning |
| Catastrophic forgetting | High (>0.20) | Decreasing | Poor retention of old tasks |
| Poor learning | Low | Low (<0.70) | Can't learn new tasks well |
| Ideal L2P/DualPrompt | Low (<0.10) | High (>0.80) | Successful prompt-based CL |

**Sources:** [README.md:85-91](), [train_continual.py:842-857]()

---

## Advanced Monitoring Features

### Hyperparameter Logging

Hyperparameters are logged once at the start of task 0:

```python
if initial_step == 1:
    writer.write_hparams(dict(config))
```

This allows comparing different experimental configurations in TensorBoard's HPARAMS tab.

**Sources:** [train_continual.py:686-687]()

### Task ID Tracking

Each training metric write includes the current task ID:

```python
writer.write_scalars(train_summary_step, {"task_id": task_id})
```

This helps identify which task was being trained when observing the metrics.

**Sources:** [train_continual.py:801]()

### Replay Buffer Monitoring

When using replay buffers (see [Replay Buffer](#8.1)), training batches are augmented with past examples. The code distinguishes between:

- **Current task samples**: First `per_device_batch_size` examples
- **Replay samples**: Remaining examples in the batch

This is relevant for interpreting training metrics when `config.continual.replay` is enabled.

**Sources:** [train_continual.py:752-762]()

### Review Session Monitoring

When `review_trick` is enabled, there's a review session after regular training:

```python
in_train_session = (step < initial_step + num_train_steps)
in_review_session = (step >= initial_step + num_train_steps)
```

Metrics during review sessions are logged differently to distinguish them from regular training:

**Sources:** [train_continual.py:711-712](), [train_continual.py:616-627]()

---

## Common Monitoring Patterns

### Pattern 1: Epoch-Based Monitoring

```python
# Configuration
config.eval_every_steps = -1
config.eval_per_epochs = 1

# Result: TensorBoard x-axis shows epochs
# Evaluations occur once per epoch
```

### Pattern 2: Step-Based Monitoring

```python
# Configuration
config.eval_every_steps = 500

# Result: TensorBoard x-axis shows steps
# Evaluations occur every 500 steps
```

### Pattern 3: Final Evaluation Only

```python
# Configuration
config.eval_last_only = True

# Result: Only evaluate after final task
# Useful for quick experiments
```

**Sources:** [train_continual.py:608-814]()

---

## Summary

The L2P/DualPrompt monitoring system provides comprehensive tracking of:

1. **Training progress** via per-step metrics (loss, accuracy, gradients)
2. **Task-specific evaluation** via per-task accuracy tracking
3. **Continual learning performance** via forgetting, backward transfer, and learning accuracy
4. **Prompt usage patterns** via histograms (when enabled)

All metrics are accessible through TensorBoard, providing real-time insight into continual learning experiments. The accuracy matrix serves as the foundation for computing continual learning-specific metrics, enabling quantitative assessment of catastrophic forgetting and knowledge retention.

**Sources:** [train_continual.py:1-1004](), [README.md:79-92]()

---

# Page: Contributing and Development

# Contributing and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)

</details>



This page provides an overview of how to contribute to the L2P/DualPrompt repository and guidelines for development work. This repository is a research codebase designed to reproduce published results for Learning-to-Prompt (L2P) and DualPrompt methods. Due to the need to maintain permanent compatibility with pre-trained model files and published results, the scope of contributions is intentionally limited.

For detailed contribution requirements and procedures, see [Contribution Guidelines](#9.1). For licensing terms, see [License](#9.2).

## Repository Nature and Contribution Scope

The L2P/DualPrompt repository is a **research artifact** rather than a general-purpose library. This fundamentally shapes what contributions can be accepted.

### Compatibility Constraints

The repository must maintain permanent compatibility with:
- Pre-trained ViT model checkpoint format ([ViT-B_16.npz]())
- Published experimental configurations in [configs/]()
- Model parameter structures in [models/vit.py](), [models/prompt.py](), and [models/prefix_attention.py]()
- Checkpoint loading logic in [libml/utils_vit.py]()

```mermaid
graph TB
    subgraph "Stable Components (High Compatibility Requirements)"
        PRETRAINED["Pre-trained ViT Checkpoint<br/>ViT-B_16.npz"]
        VIT["models/vit.py<br/>VisionTransformer class"]
        PROMPT["models/prompt.py<br/>Prompt class"]
        PREFIX["models/prefix_attention.py<br/>MultiHeadDotProductAttention"]
        UTILS["libml/utils_vit.py<br/>load_pretrained function"]
        CONFIGS["configs/*.py<br/>Published configurations"]
    end
    
    subgraph "Flexible Components (Can Accept Changes)"
        DOCS["Documentation<br/>README, comments"]
        INPUT["libml/input_pipeline.py<br/>Dataset loading"]
        AUG["libml/augment_ops.py<br/>Data augmentation"]
        HELPERS["Helper utilities<br/>Non-critical functions"]
    end
    
    PRETRAINED -->|"Must load correctly"| UTILS
    UTILS -->|"Must initialize"| VIT
    VIT -->|"Must maintain structure"| PROMPT
    VIT -->|"Must maintain structure"| PREFIX
    CONFIGS -->|"Must reproduce results"| VIT
    
    style PRETRAINED fill:#ffcccc
    style VIT fill:#ffcccc
    style PROMPT fill:#ffcccc
    style PREFIX fill:#ffcccc
    style UTILS fill:#ffcccc
    style CONFIGS fill:#ffcccc
```

**Sources:** [CONTRIBUTING.md:1-2]()

### Acceptable Contribution Types

| Contribution Type | Scope | Example |
|------------------|-------|---------|
| **Documentation** | High | Clarifying code comments, README improvements, wiki pages |
| **Refactoring** | Limited | Code reorganization that maintains API compatibility |
| **Bug Fixes** | Moderate | Fixes that don't alter model behavior or outputs |
| **Configuration Examples** | Moderate | New config files for experiments (non-breaking) |
| **Dataset Support** | Limited | Adding new datasets via [libml/input_pipeline.py]() |
| **Major Features** | Not Accepted | Changes to core model architecture or training algorithms |

**Sources:** [CONTRIBUTING.md:1-2]()

## Contribution Workflow

```mermaid
sequenceDiagram
    participant Contributor
    participant Fork as "Forked Repository"
    participant CLA as "Google CLA System<br/>cla.developers.google.com"
    participant PR as "GitHub Pull Request"
    participant Maintainer as "Repository Maintainer"
    participant Main as "Main Repository"
    
    Contributor->>CLA: 1. Sign Contributor License Agreement
    CLA-->>Contributor: CLA recorded
    
    Contributor->>Fork: 2. Fork repository
    Contributor->>Fork: 3. Create feature branch
    Contributor->>Fork: 4. Make changes<br/>(documentation, refactoring, etc.)
    
    Contributor->>Fork: 5. Test changes locally<br/>Run experiments to verify
    
    Contributor->>PR: 6. Submit Pull Request
    PR->>Maintainer: 7. Notify maintainer
    
    Maintainer->>PR: 8. Review code<br/>Check compatibility
    
    alt Changes requested
        Maintainer->>Contributor: Request modifications
        Contributor->>Fork: Make requested changes
        Contributor->>PR: Update PR
        Maintainer->>PR: Re-review
    end
    
    Maintainer->>Main: 9. Merge approved PR
    Main-->>Contributor: Contribution accepted
```

**Sources:** [CONTRIBUTING.md:4-10]()

### Step-by-Step Process

#### 1. Sign the Contributor License Agreement (CLA)

All contributions require a signed CLA. This legal agreement allows Google to use and redistribute your contributions while you retain copyright.

- Visit https://cla.developers.google.com/
- Sign the CLA (individual or corporate)
- CLA is typically needed only once across all Google projects

**Sources:** [CONTRIBUTING.md:4-7]()

#### 2. Fork and Clone

```bash
# Fork the repository on GitHub, then clone your fork
git clone https://github.com/YOUR_USERNAME/l2p.git
cd l2p

# Add upstream remote
git remote add upstream https://github.com/google-research/l2p.git
```

#### 3. Create a Feature Branch

```bash
git checkout -b feature/improve-documentation
# or
git checkout -b fix/input-pipeline-bug
```

#### 4. Make Changes

Focus on areas that don't affect core compatibility:

**Documentation Changes:**
- Update [README.md]() with clearer examples
- Add comments to complex functions in [train_continual.py]()
- Improve docstrings in [models/vit.py]()

**Refactoring (Carefully):**
- Extract duplicate code into helper functions
- Improve variable naming for clarity
- Maintain exact function signatures for exported APIs

**Bug Fixes:**
- Fix issues in [libml/input_pipeline.py]() that don't alter data distribution
- Correct errors in [libml/augment_ops.py]() that don't change augmentation behavior
- Address edge cases in [libml/utils_vit.py]() checkpoint loading

#### 5. Test Locally

Validate that your changes don't break compatibility:

```bash
# Run a simple CIFAR-100 experiment to verify
python main.py \
  --my_config configs/cifar100_l2p.py \
  --workdir /tmp/test_contribution

# Verify checkpoint loading still works
python main.py \
  --my_config configs/cifar100_l2p.py \
  --workdir /tmp/test_checkpoint_compat \
  --my_config.init_checkpoint pretrained/ViT-B_16.npz
```

For changes to [libml/input_pipeline.py](), verify all datasets load correctly:

```bash
# Test CIFAR-100 loading
python -c "from libml import input_pipeline; input_pipeline.create_continual_datasets({'dataset': 'cifar100', 'class_order': 'icarl'})"

# Test ImageNet-R loading
python -c "from libml import input_pipeline; input_pipeline.create_split_imagenet_r({'dataset': 'imagenet_r'})"
```

#### 6. Submit Pull Request

```bash
# Push to your fork
git push origin feature/improve-documentation

# Create pull request on GitHub
# Title: "[Docs] Improve README examples"
# Description: Explain what changed and why
```

**Pull Request Checklist:**
- [ ] CLA signed
- [ ] Changes are small and focused
- [ ] No modifications to core model architecture
- [ ] Tested locally with at least one experiment
- [ ] Documentation updated if needed
- [ ] Commit messages are clear

#### 7. Code Review

Maintainers will review based on:
- **Compatibility:** Does it maintain checkpoint compatibility?
- **Scope:** Is it within acceptable contribution types?
- **Quality:** Is the code clear and well-documented?
- **Testing:** Have you verified it doesn't break existing functionality?

**Sources:** [CONTRIBUTING.md:9-10]()

## Development Environment Setup

```mermaid
graph LR
    subgraph "Initial Setup"
        CLONE["git clone repository"]
        DEPS["Install dependencies<br/>pip install -r requirements.txt"]
    end
    
    subgraph "Data Preparation"
        TFDS["Download TFDS datasets<br/>CIFAR-100, ImageNet-R"]
        CUSTOM["Prepare custom datasets<br/>CORe50, notMNIST"]
        CONVERT["Convert to TFDS format<br/>tfds build"]
    end
    
    subgraph "Model Preparation"
        DOWNLOAD["Download pre-trained ViT<br/>ViT-B_16.npz"]
        VERIFY["Verify checkpoint loads<br/>libml/utils_vit.py"]
    end
    
    subgraph "Development Workflow"
        EDIT["Edit code"]
        TEST["Run experiments"]
        DEBUG["Check logs in workdir/"]
    end
    
    CLONE --> DEPS
    DEPS --> TFDS
    DEPS --> CUSTOM
    CUSTOM --> CONVERT
    DEPS --> DOWNLOAD
    DOWNLOAD --> VERIFY
    
    VERIFY --> EDIT
    CONVERT --> EDIT
    TFDS --> EDIT
    
    EDIT --> TEST
    TEST --> DEBUG
    DEBUG -.->|"Fix issues"| EDIT
```

For detailed setup instructions, see [Installation](#2.1) and [Dataset Preparation](#2.3).

**Sources:** Multiple repository files

## Areas Open for Contribution

### Documentation Improvements

Documentation is always welcome and has the lowest barrier to entry.

**Examples:**
- Clarifying comments in [train_continual.py:1-500]()
- Improving docstrings in [models/prompt.py]()
- Adding usage examples to [README.md]()
- Creating configuration guides for [configs/]()

### Input Pipeline Enhancements

Contributions to [libml/input_pipeline.py]() are acceptable if they:
- Add new dataset support without breaking existing datasets
- Improve data loading efficiency
- Add new augmentation strategies in [libml/augment_ops.py]()
- Fix bugs in dataset splits (e.g., [create_split_imagenet_r]())

**Key Functions to Understand:**
- `create_continual_datasets()` at [libml/input_pipeline.py:100-200]()
- `create_split_imagenet_r()` at [libml/input_pipeline.py:300-400]()
- `create_5datasets()` at [libml/input_pipeline.py:500-600]()

### Configuration Examples

New configuration files are welcome for:
- Different hyperparameter settings
- Novel dataset combinations
- Ablation studies

**Template Structure:**
```python
# configs/my_experiment.py
import ml_collections

def get_config():
    """Configuration for my experiment."""
    config = ml_collections.ConfigDict()
    
    # Base settings (don't change core parameters)
    config.model_type = 'vit'
    config.model_name = 'ViT-B_16'
    
    # Your custom settings
    config.learning_rate = 0.001  # Your modification
    config.batch_size = 64        # Your modification
    
    return config
```

### Bug Fixes and Edge Cases

Small bug fixes are welcome, especially for:
- Edge cases in [libml/utils_vit.py]() checkpoint loading
- Boundary conditions in [train_continual.py]() evaluation
- Dataset loading issues in [libml/input_pipeline.py]()

**Critical:** Ensure fixes don't alter model behavior on existing benchmarks.

## Areas NOT Open for Contribution

The following changes will **not** be accepted:

### Core Model Architecture

- Changes to [models/vit.py]() `VisionTransformer` class structure
- Modifications to [models/prompt.py]() `Prompt` class prompt selection logic
- Alterations to [models/prefix_attention.py]() attention mechanism
- Changes to layer structure or embedding dimensions

### Training Algorithm

- Modifications to [train_continual.py]() `train_step()` function
- Changes to loss computation or gradient flow
- Alterations to optimizer initialization
- Changes to parameter freezing logic

### Checkpoint Format

- Changes to [libml/utils_vit.py]() `load_pretrained()` that alter parameter naming
- Modifications to checkpoint saving format
- Changes to position embedding rescaling logic

## Testing and Validation

Since this is a research repository without extensive unit tests, validation relies on **experiment reproducibility**.

### Validation Checklist

Before submitting a PR:

| Test | Command | Expected Outcome |
|------|---------|------------------|
| **CIFAR-100 L2P** | `python main.py --my_config configs/cifar100_l2p.py --workdir /tmp/test` | Runs without errors, creates checkpoints |
| **ImageNet-R DualPrompt** | `python main.py --my_config configs/imr_dualprompt.py --workdir /tmp/test` | Runs without errors, loads checkpoint |
| **Checkpoint Loading** | Verify [utils_vit.py:load_pretrained()]() still works | No parameter shape mismatches |
| **Dataset Loading** | Import and call dataset functions | No TFDS errors |

### Manual Testing Example

```python
# Test that your changes don't break model creation
from models import vit
import ml_collections

config = ml_collections.ConfigDict()
config.model_name = 'ViT-B_16'
config.prompt_pool = True
config.prompt_length = 5

# Should succeed without errors
model = vit.create_model(config)
```

**Sources:** Repository structure and common development practices

## Community Guidelines

This project follows [Google's Open Source Community Guidelines](https://opensource.google/conduct/).

**Key Principles:**
- Be respectful and constructive in discussions
- Focus on the technical merits of contributions
- Assume good faith in all interactions
- Help maintain a welcoming environment

**Sources:** [CONTRIBUTING.md:12-13]()

## Additional Resources

- **Contribution Guidelines:** See [Contribution Guidelines](#9.1) for detailed requirements
- **License Information:** See [License](#9.2) for Apache License 2.0 terms
- **Getting Started:** See [Quick Start](#2.2) for running initial experiments
- **Configuration:** See [Configuration Guide](#7) for creating custom configs

## Summary

The L2P/DualPrompt repository accepts **limited contributions** focused on:
1. Documentation improvements
2. Small refactoring that maintains compatibility
3. Bug fixes that don't alter behavior
4. New configuration examples

All contributions require:
1. Signed CLA via https://cla.developers.google.com/
2. GitHub pull request
3. Code review approval
4. Local testing to verify compatibility

The repository prioritizes **reproducibility** over new features, ensuring published results remain verifiable.

**Sources:** [CONTRIBUTING.md:1-13](), [LICENSE:1-171]()

---

# Page: Contribution Guidelines

# Contribution Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This page provides detailed guidelines for contributing to the L2P/DualPrompt repository. It covers the scope of acceptable contributions, the submission process, licensing requirements, and code review procedures. For information about the repository structure and codebase organization, see [Overview](#1). For details on specific implementation modules, see [Modules and Components](#5).

## Purpose and Constraints

The L2P/DualPrompt repository operates under specific constraints that shape its contribution policy. The codebase must maintain permanent compatibility with pre-trained model files, which limits the types of changes that can be accepted.

### Compatibility Requirements

```mermaid
graph TB
    subgraph "External Dependencies"
        PTM["Pre-trained ViT Models<br/>ViT-B_16.npz"]
        CKP["Existing Checkpoints<br/>workdir/*"]
    end
    
    subgraph "Core Code Requiring Stability"
        UTILS["libml/utils_vit.py<br/>load_pretrained()"]
        VIT["models/vit.py<br/>VisionTransformer class"]
        PROMPT["models/prompt.py<br/>Prompt class"]
        PREFIX["models/prefix_attention.py<br/>MultiHeadDotProductAttention"]
    end
    
    subgraph "Acceptable Contribution Areas"
        DOCS["Documentation Files<br/>CONTRIBUTING.md, README.md"]
        REFACTOR["Code Refactoring<br/>Non-breaking changes"]
        COMMENTS["Code Comments<br/>Clarifications"]
    end
    
    subgraph "Restricted Areas"
        ARCH["Architecture Changes"]
        PARAM["Parameter Structure Changes"]
        API["API Breaking Changes"]
    end
    
    PTM --> UTILS
    PTM --> VIT
    CKP --> UTILS
    
    UTILS -.->|"Must remain compatible"| PTM
    VIT -.->|"Must remain compatible"| PTM
    PROMPT -.->|"Must remain compatible"| CKP
    PREFIX -.->|"Must remain compatible"| CKP
    
    DOCS -.->|"Acceptable"| REFACTOR
    DOCS -.->|"Acceptable"| COMMENTS
    
    ARCH -.->|"Blocked by"| PTM
    PARAM -.->|"Blocked by"| PTM
    API -.->|"Blocked by"| CKP
```

**Sources:** [CONTRIBUTING.md:1-2]()

The repository cannot accept major architectural changes due to the requirement for permanent compatibility with pre-trained model files. The checkpoint loading mechanism in [libml/utils_vit.py]() and model definitions in [models/vit.py](), [models/prompt.py](), and [models/prefix_attention.py]() must remain compatible with existing pre-trained weights and saved checkpoints.

## Scope of Acceptable Contributions

### Acceptable Contribution Types

The following categories of contributions are welcome:

| Contribution Type | Examples | Affected Files |
|------------------|----------|----------------|
| **Documentation** | Clarifying comments, README improvements, usage examples | `CONTRIBUTING.md`, `README.md`, inline comments |
| **Refactoring** | Code organization improvements without changing behavior | All Python files (behavior-preserving) |
| **Bug Fixes** | Small fixes that don't change model architecture | Training loops, data pipeline |
| **Performance** | Optimizations that don't affect model outputs | [train_continual.py](), [libml/input_pipeline.py]() |

### Out-of-Scope Contributions

The following are **not** acceptable due to compatibility constraints:

| Contribution Type | Reason |
|------------------|--------|
| **Model Architecture Changes** | Would break compatibility with pre-trained ViT weights |
| **Parameter Structure Changes** | Would invalidate existing checkpoints |
| **New Prompt Mechanisms** | Would require new pre-trained models |
| **API Breaking Changes** | Would break existing experiments and configurations |

**Sources:** [CONTRIBUTING.md:1-2]()

## Contribution Process

### End-to-End Workflow

```mermaid
flowchart TD
    START["Contributor Identifies<br/>Issue or Improvement"]
    
    CHECK_SCOPE{"Is contribution<br/>in acceptable scope?"}
    
    CHECK_CLA{"Has CLA been<br/>signed?"}
    
    SIGN_CLA["Sign CLA at<br/>cla.developers.google.com"]
    
    FORK["Fork Repository<br/>github.com/google-research/l2p"]
    
    BRANCH["Create Feature Branch<br/>git checkout -b feature-name"]
    
    DEVELOP["Make Changes<br/>Following code style"]
    
    TEST["Test Changes<br/>Ensure no breaking changes"]
    
    COMMIT["Commit Changes<br/>git commit -m 'description'"]
    
    PUSH["Push to Fork<br/>git push origin feature-name"]
    
    PR["Create Pull Request<br/>on GitHub"]
    
    REVIEW["Code Review<br/>by Project Members"]
    
    REVISE{"Revisions<br/>needed?"}
    
    MERGE["Merge to Main<br/>by Maintainer"]
    
    REJECT["Contribution Rejected<br/>Close with explanation"]
    
    START --> CHECK_SCOPE
    CHECK_SCOPE -->|"No"| REJECT
    CHECK_SCOPE -->|"Yes"| CHECK_CLA
    
    CHECK_CLA -->|"No"| SIGN_CLA
    CHECK_CLA -->|"Yes"| FORK
    SIGN_CLA --> FORK
    
    FORK --> BRANCH
    BRANCH --> DEVELOP
    DEVELOP --> TEST
    TEST --> COMMIT
    COMMIT --> PUSH
    PUSH --> PR
    PR --> REVIEW
    
    REVIEW --> REVISE
    REVISE -->|"Yes"| DEVELOP
    REVISE -->|"No"| MERGE
```

**Sources:** [CONTRIBUTING.md:1-13]()

### Step-by-Step Process

1. **Verify Scope**: Ensure your contribution fits within acceptable categories (documentation, refactoring, small patches).

2. **Sign CLA**: Complete the Contributor License Agreement if not already done (see next section).

3. **Fork and Branch**: Create a fork of the repository and work on a feature branch.

4. **Implement Changes**: Make your changes following the existing code style and conventions.

5. **Test Thoroughly**: Ensure changes don't break compatibility:
   - Run existing experiments with your changes
   - Verify checkpoint loading still works
   - Test on at least one benchmark (e.g., CIFAR-100)

6. **Submit Pull Request**: Create a PR with a clear description of changes and motivation.

7. **Code Review**: Address feedback from project maintainers.

## Contributor License Agreement

### CLA Requirements

All contributions must be accompanied by a Contributor License Agreement (CLA). The CLA grants Google permission to use and redistribute contributions while you retain copyright.

```mermaid
flowchart LR
    CONTRIBUTOR["Contributor"]
    EMPLOYER["Employer<br/>(if applicable)"]
    CLA["CLA System<br/>cla.developers.google.com"]
    GOOGLE["Google"]
    PROJECT["L2P Repository"]
    
    CONTRIBUTOR -->|"1. Submits CLA"| CLA
    EMPLOYER -.->|"1a. May need to submit<br/>corporate CLA"| CLA
    
    CLA -->|"2. Records agreement"| GOOGLE
    GOOGLE -->|"3. Grants permission<br/>to use contribution"| PROJECT
    
    CONTRIBUTOR -->|"4. Retains copyright"| CONTRIBUTOR
    CONTRIBUTOR -->|"5. Can contribute code"| PROJECT
```

**Sources:** [CONTRIBUTING.md:4-7]()

### CLA Process

1. **Check Existing CLAs**: Visit [https://cla.developers.google.com/](https://cla.developers.google.com/) to check current agreements.

2. **Sign Once**: If you've signed a CLA for any Google project, you typically don't need to sign again.

3. **Corporate CLA**: If contributing as part of employment, your employer may need to sign a corporate CLA.

4. **Copyright Retention**: You or your employer retain copyright to contributions; the CLA only grants usage permission.

**Sources:** [CONTRIBUTING.md:4-7]()

## Code Review Process

### Review Mechanism

All submissions, including those by project members, require code review through GitHub pull requests.

```mermaid
sequenceDiagram
    participant C as Contributor
    participant GH as GitHub
    participant R as Reviewer
    participant M as Maintainer
    
    C->>GH: Create Pull Request
    GH->>R: Notify reviewer
    
    R->>GH: Review code
    
    alt Changes requested
        R->>C: Request changes
        C->>GH: Update PR with revisions
        GH->>R: Notify of updates
        R->>GH: Re-review
    end
    
    R->>GH: Approve PR
    GH->>M: Notify of approval
    M->>GH: Merge to main branch
    GH->>C: Notify of merge
```

**Sources:** [CONTRIBUTING.md:9-10]()

### Review Checklist

Reviewers typically evaluate the following aspects:

| Aspect | Evaluation Criteria |
|--------|---------------------|
| **Scope** | Does contribution fit acceptable categories? |
| **Compatibility** | Are pre-trained model loading and checkpoint compatibility preserved? |
| **Code Quality** | Does code follow existing style and conventions? |
| **Documentation** | Are changes adequately documented? |
| **Testing** | Has contributor verified changes don't break functionality? |
| **Dependencies** | Are no new dependencies introduced unnecessarily? |

### Responding to Review Feedback

1. **Address Comments**: Respond to all reviewer comments, either by making requested changes or explaining why changes aren't appropriate.

2. **Update PR**: Push new commits to the same branch to update the pull request.

3. **Request Re-review**: After addressing feedback, explicitly request re-review from the reviewer.

4. **Be Patient**: Reviews may take time due to maintainer availability and the need to verify compatibility constraints.

**Sources:** [CONTRIBUTING.md:9-10]()

## Community Guidelines

The L2P/DualPrompt project follows [Google's Open Source Community Guidelines](https://opensource.google/conduct/), which establish standards for respectful collaboration.

### Key Principles

| Principle | Description |
|-----------|-------------|
| **Be Respectful** | Treat all community members with respect and professionalism |
| **Be Constructive** | Provide helpful feedback; criticism should be constructive |
| **Be Collaborative** | Work together to improve the project |
| **Be Inclusive** | Welcome contributors from all backgrounds |

### Expected Behavior

Contributors should:

- Focus discussions on technical merits
- Provide clear, actionable feedback in reviews
- Acknowledge and credit others' contributions
- Assume good faith in all interactions
- Report violations of community guidelines to project maintainers

### Enforcement

Project maintainers have the right and responsibility to:

- Remove, edit, or reject comments, commits, and issues that don't align with guidelines
- Ban temporarily or permanently contributors who exhibit inappropriate behavior
- Apply enforcement decisions fairly and consistently

**Sources:** [CONTRIBUTING.md:12-13]()

## Common Contribution Scenarios

### Scenario 1: Improving Documentation

**Acceptable**: Adding clarifying comments to complex functions like `create_model()` in [models/vit.py]() or expanding the README with additional usage examples.

**Process**: 
1. Fork repository
2. Edit documentation files or add inline comments
3. Submit PR with description of improvements
4. Typically quick review and merge

### Scenario 2: Refactoring for Readability

**Acceptable**: Extracting helper functions in [train_continual.py]() to improve code organization, as long as behavior remains identical.

**Process**:
1. Ensure refactoring is behavior-preserving
2. Test with existing configurations to verify no changes in outputs
3. Submit PR with detailed explanation of refactoring rationale
4. May require more thorough review to verify no behavioral changes

### Scenario 3: Bug Fix

**Acceptable**: Fixing a bug in data pipeline logic in [libml/input_pipeline.py]() that doesn't affect model architecture.

**Process**:
1. Identify bug and create minimal reproduction
2. Implement fix
3. Test fix across multiple benchmarks
4. Submit PR with bug description and fix explanation
5. Include test results showing fix works and doesn't break other functionality

### Scenario 4: New Prompt Mechanism

**Not Acceptable**: Implementing a new prompt selection strategy that would require changes to [models/prompt.py]() architecture.

**Reason**: Would break compatibility with existing checkpoints and pre-trained models. Such contributions would need to be maintained in a separate fork.

## Contact and Support

For questions about contribution scope or process:

1. **Check Existing Issues**: Review GitHub issues to see if your question has been addressed
2. **Open Discussion**: Create a GitHub issue with the "question" label
3. **Reference Guidelines**: Always reference these contribution guidelines when in doubt

For CLA-related questions, visit the [Google CLA Help Center](https://cla.developers.google.com/).

**Sources:** [CONTRIBUTING.md:1-13]()

---

# Page: License

# License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This page documents the licensing terms for the L2P/DualPrompt repository, explaining the Apache License 2.0 under which this code is released. This covers the rights granted to users, conditions for use and redistribution, and limitations of liability. For information about contributing code to the repository, see [Contribution Guidelines](#9.1).

## Overview

The L2P/DualPrompt repository is licensed under the **Apache License, Version 2.0** (Apache-2.0). The complete license text is available in [LICENSE:1-171]().

The Apache 2.0 license is a permissive open-source license that allows users to:
- Use the software for any purpose (commercial or non-commercial)
- Modify and create derivative works
- Distribute original and modified versions
- Sublicense the code

The license requires:
- Preservation of copyright and license notices
- Documentation of modifications
- Inclusion of the license text in distributions

**Sources:** [LICENSE:1-171]()

## License Structure

The Apache License 2.0 is organized into nine main sections plus an appendix:

```mermaid
graph TD
    LICENSE["Apache License 2.0<br/>(LICENSE file)"]
    
    DEFS["Section 1: Definitions<br/>Lines 6-53"]
    COPYRIGHT["Section 2: Copyright Grant<br/>Lines 54-59"]
    PATENT["Section 3: Patent Grant<br/>Lines 60-74"]
    REDIST["Section 4: Redistribution<br/>Lines 75-109"]
    CONTRIB["Section 5: Submission of Contributions<br/>Lines 110-116"]
    TRADEMARKS["Section 6: Trademarks<br/>Lines 117-120"]
    WARRANTY["Section 7: Disclaimer of Warranty<br/>Lines 121-129"]
    LIABILITY["Section 8: Limitation of Liability<br/>Lines 130-140"]
    ACCEPTING["Section 9: Accepting Warranty<br/>Lines 141-150"]
    APPENDIX["Appendix: Application Boilerplate<br/>Lines 152-170"]
    
    LICENSE --> DEFS
    LICENSE --> COPYRIGHT
    LICENSE --> PATENT
    LICENSE --> REDIST
    LICENSE --> CONTRIB
    LICENSE --> TRADEMARKS
    LICENSE --> WARRANTY
    LICENSE --> LIABILITY
    LICENSE --> ACCEPTING
    LICENSE --> APPENDIX
```

**Sources:** [LICENSE:1-171]()

## Key Definitions

The license defines several important terms that apply throughout:

| Term | Definition | Reference |
|------|------------|-----------|
| **License** | Terms and conditions for use, reproduction, and distribution | [LICENSE:7-8]() |
| **Work** | The work of authorship made available under the license | [LICENSE:27-30]() |
| **Source Form** | Preferred form for making modifications (e.g., source code) | [LICENSE:20-22]() |
| **Object Form** | Compiled or transformed versions (e.g., binaries) | [LICENSE:23-26]() |
| **Derivative Works** | Works based on or derived from the original Work | [LICENSE:31-37]() |
| **Contribution** | Work submitted to the licensor for inclusion | [LICENSE:38-50]() |
| **Contributor** | Licensor or entity whose contribution was incorporated | [LICENSE:51-53]() |

**Sources:** [LICENSE:6-53]()

## Grant of Rights

The Apache License 2.0 grants two primary types of rights to users:

### Copyright License (Section 2)

```mermaid
graph LR
    CONTRIBUTOR["Contributor"]
    YOU["You (Licensee)"]
    
    RIGHTS["Granted Rights:<br/>- Reproduce<br/>- Prepare Derivative Works<br/>- Publicly display<br/>- Publicly perform<br/>- Sublicense<br/>- Distribute"]
    
    SCOPE["Scope:<br/>- Perpetual<br/>- Worldwide<br/>- Non-exclusive<br/>- No-charge<br/>- Royalty-free<br/>- Irrevocable"]
    
    CONTRIBUTOR -->|"Grants"| RIGHTS
    RIGHTS -->|"To"| YOU
    RIGHTS -.->|"Under terms"| SCOPE
```

The copyright license in [LICENSE:54-59]() grants permission to:
- **Reproduce**: Make copies of the software
- **Prepare Derivative Works**: Create modified versions
- **Publicly display/perform**: Show or run the software publicly
- **Sublicense**: Grant licenses to others
- **Distribute**: Share the Work and Derivative Works in Source or Object form

**Sources:** [LICENSE:54-59]()

### Patent License (Section 3)

The patent license in [LICENSE:60-74]() protects users from patent claims by contributors. Each contributor grants a patent license covering:
- Patent claims necessarily infringed by their contributions
- The right to make, use, sell, and import the Work

**Important limitation**: If you file patent litigation claiming the Work infringes your patents, your patent license terminates.

**Sources:** [LICENSE:60-74]()

## Redistribution Conditions

When distributing the Work or Derivative Works, you must comply with four conditions outlined in [LICENSE:75-109]():

```mermaid
graph TD
    REDIST["Redistributing Work or<br/>Derivative Works"]
    
    COND_A["Condition (a):<br/>Include copy of<br/>Apache License"]
    COND_B["Condition (b):<br/>Mark modified files<br/>with notices"]
    COND_C["Condition (c):<br/>Retain copyright,<br/>patent, trademark<br/>notices"]
    COND_D["Condition (d):<br/>Include readable copy<br/>of NOTICE file<br/>(if present)"]
    
    VALID["Valid<br/>Redistribution"]
    
    REDIST --> COND_A
    REDIST --> COND_B
    REDIST --> COND_C
    REDIST --> COND_D
    
    COND_A --> VALID
    COND_B --> VALID
    COND_C --> VALID
    COND_D --> VALID
```

### Condition Details

| Condition | Requirement | Purpose |
|-----------|-------------|---------|
| **(a)** License inclusion | Provide recipients a copy of the Apache License | Ensure downstream users know their rights |
| **(b)** Modification notices | Mark changed files prominently | Track modifications from original |
| **(c)** Notice retention | Keep copyright, patent, trademark notices from Source form | Preserve attribution |
| **(d)** NOTICE file | Include NOTICE file content if present | Provide additional attribution |

**Note**: The L2P/DualPrompt repository does not include a NOTICE file, so condition (d) does not require action.

**Sources:** [LICENSE:75-109]()

## Contribution Terms

Section 5 [LICENSE:110-116]() specifies that contributions submitted to the repository are automatically licensed under the same Apache 2.0 terms unless explicitly stated otherwise. This means:

- Your contributions become part of the Work
- You grant the same copyright and patent licenses to all users
- No additional terms or conditions apply (unless separately agreed with the licensor)

**Sources:** [LICENSE:110-116]()

## Limitations and Disclaimers

The Apache License 2.0 includes important limitations on liability and warranties:

### Disclaimer of Warranty (Section 7)

```mermaid
graph TD
    WORK["The Work<br/>(L2P/DualPrompt code)"]
    
    PROVIDED["Provided 'AS IS'"]
    
    NO_WARRANTY["NO WARRANTIES:<br/>- Title<br/>- Non-infringement<br/>- Merchantability<br/>- Fitness for purpose"]
    
    RESPONSIBILITY["You are solely responsible for:<br/>- Determining appropriateness<br/>- Assuming risks"]
    
    WORK --> PROVIDED
    PROVIDED --> NO_WARRANTY
    PROVIDED --> RESPONSIBILITY
```

[LICENSE:121-129]() states that the software is provided "AS IS" without warranties of any kind. This means:
- No guarantee the software will meet your needs
- No warranty of non-infringement
- No warranty of merchantability
- You assume all risks of using the software

**Sources:** [LICENSE:121-129]()

### Limitation of Liability (Section 8)

[LICENSE:130-140]() limits contributor liability for damages including:
- Direct or indirect damages
- Loss of goodwill
- Work stoppage
- Computer failure
- Any commercial damages or losses

Contributors are not liable even if advised of the possibility of such damages.

**Sources:** [LICENSE:130-140]()

## Trademark Usage

Section 6 [LICENSE:117-120]() clarifies that the license does NOT grant permission to use:
- Trade names
- Trademarks
- Service marks
- Product names of the licensor

Exception: You may use these for reasonable and customary description of the Work's origin or reproducing the NOTICE file.

**Sources:** [LICENSE:117-120]()

## Practical Use Cases

The following diagram shows how the license applies to different usage scenarios:

```mermaid
graph TD
    USER["User of L2P/DualPrompt"]
    
    USE1["Use Case 1:<br/>Run experiments<br/>for research"]
    USE2["Use Case 2:<br/>Modify code for<br/>custom methods"]
    USE3["Use Case 3:<br/>Distribute modified<br/>version"]
    USE4["Use Case 4:<br/>Include in commercial<br/>product"]
    
    REQ1["Requirements:<br/>None (just use it)"]
    REQ2["Requirements:<br/>None (modifications allowed)"]
    REQ3["Requirements:<br/>(a) Include LICENSE<br/>(b) Mark modifications<br/>(c) Retain notices"]
    REQ4["Requirements:<br/>(a) Include LICENSE<br/>(b) Mark modifications<br/>(c) Retain notices<br/>+ May add own terms<br/>for your additions"]
    
    USER --> USE1
    USER --> USE2
    USER --> USE3
    USER --> USE4
    
    USE1 --> REQ1
    USE2 --> REQ2
    USE3 --> REQ3
    USE4 --> REQ4
```

### Detailed Scenarios

#### Scenario 1: Academic Research
**Action**: Use the code for experiments, publish results in papers

**Requirements**: 
- None specific to the license (cite the paper in your research as academic courtesy)
- No need to distribute LICENSE file if not distributing code

**Sources:** [LICENSE:54-59]()

#### Scenario 2: Internal Modifications
**Action**: Modify code for internal use only, do not distribute

**Requirements**:
- None (license conditions apply only to distribution)
- You may keep modifications private

**Sources:** [LICENSE:54-59]()

#### Scenario 3: Open Source Distribution
**Action**: Fork repository, make modifications, publish modified version

**Requirements** [LICENSE:75-109]():
1. Include copy of [LICENSE:1-171]() in distribution
2. Add prominent notices to modified files (e.g., comments in headers)
3. Retain all copyright notices from original files
4. Do not remove or alter existing license headers

**Optional but recommended**:
- Add your own copyright notice to your modifications [LICENSE:104-109]()
- Create a NOTICE file describing changes

**Sources:** [LICENSE:75-109]()

#### Scenario 4: Commercial Product Integration
**Action**: Integrate L2P/DualPrompt into a commercial product

**Requirements** [LICENSE:75-109]():
1. Include [LICENSE:1-171]() in product distribution
2. Document modifications made to L2P code
3. Retain copyright notices from original code

**Permitted**:
- Charge for your product
- Add additional license terms for your own code [LICENSE:104-109]()
- Keep unmodified portions under Apache 2.0

**Not permitted without permission**:
- Use "L2P" or "DualPrompt" trademarks prominently [LICENSE:117-120]()

**Sources:** [LICENSE:75-120]()

## Accepting Additional Liability

Section 9 [LICENSE:141-150]() allows you to offer additional warranties or support when redistributing, but:
- You act only on your own behalf
- You cannot bind other contributors
- You must indemnify contributors for any liability arising from your additional warranties

**Example**: If you offer commercial support for a modified version, you are liable for support obligations, not the original contributors.

**Sources:** [LICENSE:141-150]()

## License Application Boilerplate

The appendix [LICENSE:152-170]() provides a standard boilerplate notice for applying Apache 2.0 to files. While the L2P/DualPrompt repository includes the LICENSE file, individual source files do not consistently include header notices.

**Standard header format**:
```
Copyright [yyyy] [name of copyright owner]

Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

    http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License.
```

**Sources:** [LICENSE:152-170]()

## Summary of Rights and Obligations

| Your Rights | Your Obligations (when distributing) | Not Granted |
|-------------|--------------------------------------|-------------|
| ✓ Use for any purpose | Must include LICENSE file | ✗ Warranty |
| ✓ Modify code | Must document modifications | ✗ Liability coverage |
| ✓ Create derivatives | Must retain copyright notices | ✗ Trademark usage |
| ✓ Distribute | Must include NOTICE (if present) | |
| ✓ Sublicense | | |
| ✓ Use commercially | | |
| ✓ Grant patent sublicenses | | |

**Sources:** [LICENSE:1-171]()

## Full License Text

The complete, authoritative license text is available in the repository at [LICENSE:1-171](). The version included is Apache License 2.0, dated January 2004.

For the official Apache License 2.0 text and additional information, see: http://www.apache.org/licenses/LICENSE-2.0

**Sources:** [LICENSE:1-171]()