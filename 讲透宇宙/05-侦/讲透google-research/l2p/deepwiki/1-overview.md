<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/l2p · page 1 Overview · fetched 2026-11-24 -->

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

