<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/l2p · page 2 Getting Started · fetched 2026-11-24 -->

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

